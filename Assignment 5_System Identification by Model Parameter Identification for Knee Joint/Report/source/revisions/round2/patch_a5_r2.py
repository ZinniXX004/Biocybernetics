"""Surgical in-place XML patcher for the Assignment 5 Word report (round 2).

Implements ISS-160 to ISS-167 without rebuilding the master report from
scratch: preserves cover, Section 2.1 problem statement, all manual student
screenshots, manual formatting, styles and IEEE references [1]-[14].

Two-step usage (run with Python 3.14 having lxml and Pillow):
    1. python patch_a5_r2.py --prep
       Writes fragments_r2.md in this directory.
    2. pandoc fragments_r2.md -f markdown-implicit_figures -o fragments_r2.docx ^
              --reference-doc="<backup_master.docx>"
    3. python patch_a5_r2.py --apply
       Patches <backup_master.docx> -> <Report/*.docx> and validates XML,
       media relationships, zero em/en dashes, equation tables and line numbers.
"""

from __future__ import annotations

import copy
import csv
import os
import pathlib
import re
import sys
import zipfile
from lxml import etree
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
SOURCE_DIR = HERE.parents[1]
A5_ROOT = HERE.parents[3]
REPO_ROOT = A5_ROOT.parent

sys.path.insert(0, str(SOURCE_DIR))
sys.path.insert(0, str(HERE))
import schemafix  # noqa: E402
import a5_r2_derivations as D  # noqa: E402

DOCX_NAME = "5023231017_Jeremia Christ Immanuel Manalu_Assignment 5_Knee Joint Model Parameter Identification.docx"
BACKUP_DOCX = REPO_ROOT / "Claude outputs" / "a5_r2_backup" / "Report" / DOCX_NAME
TARGET_DOCX = A5_ROOT / "Report" / DOCX_NAME
PROG_DIR = A5_ROOT / "Program"
DATA_DIR = SOURCE_DIR / "data"
FIG_DIR = SOURCE_DIR / "fig"
FRAG_MD = HERE / "fragments_r2.md"
FRAG_DOCX = HERE / "fragments_r2.docx"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"w": W, "m": M, "r": R, "wp": WP, "a": A, "pic": PIC}

TEXT_WIDTH = 9026  # A4 (11906) - 2 * 1440 twips margins
NUM_COL = 964
MID_COL = TEXT_WIDTH - 2 * NUM_COL  # 7098 twips
EMU_PER_CM = 360000


def q(tag: str) -> str:
    p, t = tag.split(":")
    return f"{{{NS[p]}}}{t}"


def wtext(el) -> str:
    return "".join(t.text or "" for t in el.iter(q("w:t")))


def all_text(el) -> str:
    return "".join(el.itertext())


def style_of(p) -> str:
    st = p.find(f"{q('w:pPr')}/{q('w:pStyle')}")
    return "" if st is None else st.get(q("w:val"), "")


def assert_no_dashes(text: str, label: str) -> None:
    if "\u2013" in text or "\u2014" in text:
        raise RuntimeError(f"Em/en dash found in {label}: {text[:100]!r}")


# --------------------------------------------------------------- prose content
FIXED_EQS = {
    "eq15": ("1.5", r"m = 0.061\,BW,\qquad L = 0.246\,BH,\qquad l_c = 0.606\,L,\qquad I = m\,(0.735\,L)^{2}", True),
    "eq16": ("1.6", r"\begin{aligned}&\mathbf{k}_1 = \mathbf{f}(\mathbf{x}_n),\quad "
                    r"\mathbf{k}_2 = \mathbf{f}\!\left(\mathbf{x}_n + \tfrac{h}{2}\mathbf{k}_1\right),\quad "
                    r"\mathbf{k}_3 = \mathbf{f}\!\left(\mathbf{x}_n + \tfrac{h}{2}\mathbf{k}_2\right),\quad "
                    r"\mathbf{k}_4 = \mathbf{f}(\mathbf{x}_n + h\mathbf{k}_3)\\"
                    r"&\mathbf{x}_{n+1} = \mathbf{x}_n + \tfrac{h}{6}(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4)\end{aligned}", True),
    "eq17": ("1.7", r"e_k = \theta_x(t_k) - \theta(t_k),\qquad V_k = e_k^2,\qquad J = \frac{1}{2}\sum_{k=1}^{N} e_k^{2} = \frac{1}{2}\sum_{k=1}^{N} V_k", True),
    "eq18": ("1.8", r"p_i \leftarrow p_i - \mu(k)\,\frac{\partial J}{\partial p_i},\qquad \mu(k) = \frac{\mu_0}{1 + k/\tau}", True),
    "eq25": ("2.5", r"\begin{aligned}&\Delta p_i = -\mu(k)\,D_i\,\frac{\partial J}{\partial p_i},\qquad "
                    r"D_i = \Big(\sum_{k=1}^{N} s_i^{2}(t_k)\Big)^{-1}\ \text{(scaled) or}\ 1\ \text{(plain)}\\"
                    r"&\left|\Delta p_i\right| \le 0.25\max\!\left(\left|p_i\right|,\text{floor}_i\right),\qquad "
                    r"\text{accepted only if } J(\mathbf{p} + \Delta\mathbf{p}) \le J(\mathbf{p})\end{aligned}", True),
    "eq26": ("2.6", r"s_{\varphi_1} = k_1 k_2\,s_{k_1},\qquad s_{\varphi_2} = -k_3 k_4\,s_{k_3}", False),
    "eq27": ("2.7", r"\begin{aligned}&x = \sin 2\pi f_{\mathrm{sys}} t,\quad y = \sin 2\pi f t,\quad "
                    r"\frac{\partial J}{\partial f} = \frac{\partial J}{\partial e}\,\frac{\partial e}{\partial y}\,\frac{\partial y}{\partial f} = -e\,\frac{\partial y}{\partial f}\\"
                    r"&\frac{\partial y}{\partial f} = t\cos 2\pi f t\ \text{(sheet)}\quad\text{or}\quad 2\pi t\cos 2\pi f t\ \text{(exact)}\end{aligned}", True),
    "eq28": ("2.8", r"m g l_c \cos\theta^{*} + k_1 e^{-k_2(\theta^{*} - \varphi_1)} + k_3 e^{\,k_4(\theta^{*} - \varphi_2)} = 0", True),
    "eq29": ("2.9", r"\ddot{\theta} = \frac{m g l_c}{I}\cos\theta + \frac{\tau_p}{I} = "
                    r"\frac{0.606\,g}{0.735^{2}\,L}\cos\theta + \frac{\tau_p}{m(0.735\,L)^{2}}", False),
}

P_FIG11_CAP = (
    "Figure 1.1 Pendulum test as modelled in this report. Because the thigh rests horizontally on the bench, "
    "the horizontal model angle coincides with the neutral-zero clinical knee angle ($\\theta = \\theta_{\\mathrm{clin}}$): "
    "$0^{\\circ}$ is full extension, $\\theta > 0^{\\circ}$ is flexion ($90^{\\circ}$ hanging vertically), and "
    "$\\theta < 0^{\\circ}$ is hyperextension (shaded red, optional stop at $\\theta_{\\min} = -5^{\\circ}$). "
    "The vertical reference of earlier student programs is $\\theta_v = 90^{\\circ} - \\theta$ [4]"
)

P_223_STOP_NOTE = (
    "In revision round 2 I added the angle-convention helpers ClinicalAngleDeg, VerticalAngleDeg and "
    "AngleRegionText, together with the optional rigid inelastic hyperextension stop ApplyHyperStop "
    "(default $\\theta_{\\min} = -5^{\\circ}$, analogous to the trunk contact stop in the Final Project). "
    "After every RK4 sub-step, if $\\theta < \\theta_{\\min}$ the state is clamped to $\\theta_{\\min}$, any "
    "inward velocity ($\\dot{\\theta} < 0$) is set to zero, any sensitivity entering the stop is zeroed on the "
    "boundary, and the contact sub-step counter is incremented. All three measured swings stay above $5.3^{\\circ}$ "
    "and incur zero contacts, while releases near full extension with $k_1 < 0$ are prevented from diverging."
)

P_224_TARGET_NOTE = (
    "Revision round 2 adds two optional settings to TIdentSettings and the optimisation input table: "
    "a target RMSE stopping threshold (Stop: target RMSE (deg), default $0$ disabled, returning status "
    "isTargetReached on the first accepted step with $\\mathrm{RMSE} \\le \\mathrm{RMSE}_{\\mathrm{target}}$ "
    "in both batch Identify and START REAL-TIME), and a physiological extension-resistance bound "
    "(Constrain k1 >= 0, default unticked so trial 1 keeps its unconstrained fit). If identification ends by "
    "relative tolerance, stall or iteration limit while the target RMSE is still above the threshold, the status "
    "message states explicitly that the target was not reached."
)

P_225_UX_NOTE = (
    "In revision round 2 the static torque chart was widened to $[-15^{\\circ},\\,130^{\\circ}]$ (skipping values "
    "beyond $\\pm 200$ N m so steep exponentials cannot cause GDI+ coordinate overflow), the 3D scene gained a "
    "coral-red hyperextension stop line, concise unclipped labels, an unclipped bottom HUD angle legend and softer "
    "measured-leg transparency (alpha $0.28$, toggled via Measured). CLEAR and Load data now reset the start "
    "parameters to defaults to avoid accidental warm starts across runs, Identify logs a warning whenever a warm "
    "start is reused, the top Stop button remains active during START REAL-TIME, and pressing START REAL-TIME from "
    "any tab drives all three tabs simultaneously: the 3D view and knee pendulum charts on tabs 1 and 2 together "
    "with the tab 3 sine-frequency LSE adaptation swept in lockstep on every pass (standalone Run LSE retains an "
    "Animate real-time option at wall-clock Ts). The Free Pascal regression "
    "suite Verification/TestKnee.dpr now runs 20 cases with 56 acceptance checks (adding C18 for angle helpers, "
    "C19 for the $-5^{\\circ}$ stop and $k_1 \\ge 0$, and C20 for target RMSE stopping)."
)

# New Section 2.3.9
P_239_1 = (
    "Every sample of passsive2 (1).DAT lies strictly inside $[2.83^{\\circ},\\,112.27^{\\circ}]$ with zero negative "
    "values, so the measured pendulum test never enters hyperextension. However, examining the identified trial 1 "
    "parameters ($k_1 = -3.3689$ N m, $k_2 = 7.2087$ /rad, $\\varphi_1 = 10^{\\circ}$) on the extended range "
    "$[-15^{\\circ},\\,130^{\\circ}]$ exposes an important extrapolation artefact at full extension (Figure 2.13a). "
    "At $\\theta = 0^{\\circ}$, gravity produces $+9.099$ N m toward flexion, the flexion term gives $-0.271$ N m, "
    "and the unconstrained extension term gives $-3.3689\\,e^{7.2087 \\times 0.17453} = -11.855$ N m toward "
    "extension. The net static torque is therefore $-3.027$ N m (crossing zero unstably between $2^{\\circ}$ at "
    "$-0.412$ N m and $3^{\\circ}$ at $+0.662$ N m), falling to $-13.407$ N m at $-5^{\\circ}$ and $-32.957$ N m "
    "at $-10^{\\circ}$."
)

P_239_2 = (
    "Releasing the model from exact full extension ($\\theta_0 = 0^{\\circ}$, $\\dot{\\theta}_0 = 0$) confirms this "
    "behaviour (Figure 2.13b). Without a hyperextension stop, the unconstrained trial 1 parameter set accelerates "
    "upward into unphysical hyperextension and hits the divergence guard after only 5 samples ($0.23$ s). "
    "Activating the rigid inelastic hyperextension stop at $\\theta_{\\min} = -5^{\\circ}$ (or $0^{\\circ}$) clamps "
    "the limb cleanly on the limit across the entire trajectory (330 contact sub-steps over 4 s, or 1010 over 12 s "
    "at $-5^{\\circ}$, and 340 over 4 s at $0^{\\circ}$) without affecting trials 1 to 3 (0 contacts). "
    "By contrast, constraining $k_1 \\ge 0$ forces $k_1 = 0$ N m on trial 1 (58 iterations), raising the net static "
    "torque at $0^{\\circ}$ to $+8.667$ N m and yielding a smooth physiological swing across "
    "$[0.00^{\\circ},\\,116.28^{\\circ}]$ with zero stop contacts, at the cost of doubling trial 1 RMSE from "
    "$1.5616^{\\circ}$ to $3.4672^{\\circ}$ because the model can no longer absorb the manual hand-release delay "
    "(Section 2.4). A physiological positive parameter set ($k_1 = +1.50$ N m, $k_2 = 6.00$ /rad) supplies "
    "$+13.10$ N m at $0^{\\circ}$ and actively resists hyperextension."
)

CAP_FIG213 = (
    "Figure 2.13 Extended static net torque over $[-15^{\\circ},\\,130^{\\circ}]$ showing the shaded hyperextension "
    "zone and the $-3.03$ N m torque of unconstrained $k_1 < 0$ at $0^{\\circ}$ (a), and simulated trajectories "
    "released from full extension $\\theta_0 = 0^{\\circ}$ with and without the rigid inelastic stop and the "
    "$k_1 \\ge 0$ bound (b)"
)

# New Section 2.3.10
P_2310_1 = (
    "The class revision asks how many iterations are needed to reach tight root-mean-square error targets such as "
    "$0.5^{\\circ}$ and $0.1^{\\circ}$. Before counting iterations, I decomposed the measured residuals across time "
    "windows and measured the sensor noise floor directly from the quiet resting tail (last 2 s, 43 samples) and "
    "the pre-release plateau (11 samples before release) of passsive2 (1).DAT (Table 2.7). "
    "The resting tail standard deviation alone is $0.1181^{\\circ}$ (trial 1), $0.1382^{\\circ}$ (trial 2) and "
    "$0.1254^{\\circ}$ (trial 3). Thus a target of $0.1^{\\circ}$ lies strictly below the measurement noise floor "
    "of the sensor and cannot be reached by any physically valid smooth trajectory without overfitting. "
    "Meanwhile, the $0.5^{\\circ}$ target exceeds the sensor noise floor yet remains unreachable on the measured "
    "data ($1.5616^{\\circ}$ to $1.7808^{\\circ}$ full-trial RMSE) because of structural and initial-condition "
    "mismatch: $2.76^{\\circ}$ to $3.21^{\\circ}$ in the first 2 s from the sub-sample manual release, and "
    "$0.65^{\\circ}$ to $0.98^{\\circ}$ in the last 4 s where the real knee stops dead near $73.1^{\\circ}$ to "
    "$73.2^{\\circ}$ while a pure linear viscous damper $-c\\dot{\\theta}$ still oscillates weakly."
)

P_2310_2 = (
    "To verify the iteration counts when the targets are genuinely reachable, I generated synthetic 256-sample "
    "pendulum datasets from known parameters using KneeModel.pas ($T = 3/64$ s, $\\theta_0 = 7.2252^{\\circ}$, "
    "BW 60 kg, BH 170 cm): one set using the identified trial 1 parameters (Synthetic ID, $\\sigma = 0^{\\circ}$) "
    "and four demo-ready files stored in Data/ using physiological parameters "
    "($c = 0.32$ N m s/rad, $k_1 = 1.50$ N m, $k_2 = 6.00$ /rad, $k_3 = -2.25$ N m, $k_4 = 1.73$ /rad) with "
    "deterministic zero-mean Gaussian noise $\\sigma \\in \\{0,\\,0.05,\\,0.20,\\,0.50\\}^{\\circ}$ "
    "(synth_noise000.DAT to synth_noise050.DAT, each prepended with a 9-sample plateau so DetectTrials locks "
    "automatically onto release sample 9). Table 2.8 summarises every combination of target, trial or dataset, "
    "scaling mode and initial adaptation coefficient $\\mu_0$ (maximum 5000 iterations)."
)

P_2310_3 = (
    "Three clear patterns appear in Table 2.8 and Figure 2.14a. First, on all measured trials neither $0.5^{\\circ}$ "
    "nor $0.1^{\\circ}$ is ever reached at any $\\mu_0$, and the program terminates cleanly at the reachable floor "
    "($1.56^{\\circ}$ to $1.88^{\\circ}$) while stating that the target was not reached. Second, on noiseless "
    "synthetic data with scaled gradient descent, Synthetic ID reaches $0.5^{\\circ}$ in 38 iterations and "
    "$0.1^{\\circ}$ in 102 iterations at $\\mu_0 = 0.5$, while Synthetic Phys reaches $0.5^{\\circ}$ in 32 iterations "
    "and $0.1^{\\circ}$ in 50 iterations at $\\mu_0 = 1.0$ (at $\\mu_0 = 0.5$ it crosses a flat saddle plateau near "
    "$1.05^{\\circ}$ and needs 490 and 590 iterations). Plain unscaled gradient descent at $\\mu_0 = 0.1$ needs "
    "1801 iterations (Synthetic ID) and 1127 iterations (Synthetic Phys) to reach $0.5^{\\circ}$ and fails to reach "
    "$0.1^{\\circ}$ within 5000 iterations ($0.1716^{\\circ}$ and $0.2182^{\\circ}$). Third, non-convexity can block "
    "the $0.1^{\\circ}$ target even at zero noise: Synthetic ID with $\\mu_0 = 1.0$ gets trapped in local minimum A "
    "($k_2 = 71.93$ /rad, stalling at $0.4049^{\\circ}$), and Synthetic Phys with $\\mu_0 = 5.0$ jumps to "
    "$k_2 = 60.13$ /rad (stalling at $0.1527^{\\circ}$)."
)

P_2310_4 = (
    "A finer ten-level noise sweep ($\\sigma = 0.00^{\\circ}$ to $1.50^{\\circ}$, $\\mu_0 = 0.5$, Table 2.9 and "
    "Figure 2.14b) confirms that for an unbiased five-parameter fit over $N = 256$ samples, the achieved RMSE tracks "
    "the theoretical white-noise floor $\\sigma\\sqrt{(N - 5)/N} = 0.9902\\,\\sigma$ closely across the entire range. "
    "Noise-free identification recovers all five true parameters to 0.00% relative error ($\\mathrm{RMSE} < 10^{-4}$ deg). "
    "Target $0.1^{\\circ}$ fails consistently for $\\sigma \\ge 0.15^{\\circ}$ (borderline pass at $\\sigma = 0.10^{\\circ}$ "
    "where the sample draw gave $0.0956^{\\circ}$ against the $0.0990^{\\circ}$ expected floor), and target $0.5^{\\circ}$ "
    "fails for $\\sigma \\ge 1.00^{\\circ}$. Parameter sensitivity to noise is strongly unequal: damping $c$ and "
    "flexion amplitude $k_3$ remain within $2.31\\%$ and $0.98\\%$ of ground truth even at $\\sigma = 1.50^{\\circ}$, "
    "whereas $k_1$ degrades to $47.10\\%$ error and $k_2$ inflates from $6.00$ to $40.52$ /rad because the extension "
    "exponential is excited only during the first $0.2$ s. Plotting the three measured trials against their resting "
    "tail standard deviations ($0.12^{\\circ}$ to $0.14^{\\circ}$) in Figure 2.14b exposes the large vertical gap "
    "($\\approx 1.4^{\\circ}$) attributable to model structure and release uncertainty rather than sensor noise."
)

CAP_FIG214 = (
    "Figure 2.14 RMSE against accepted iteration comparing measured trial 1 with synthetic datasets at four noise "
    "levels against the $0.5^{\\circ}$ and $0.1^{\\circ}$ targets (a), and final RMSE versus additive noise "
    "standard deviation $\\sigma$ showing agreement with $\\sigma\\sqrt{(N-5)/N}$ and the structural mismatch gap "
    "of the measured trials (b)"
)

# New Section 2.3.11
P_2311_1 = (
    "To test anthropometric sensitivity beyond the default ($60$ kg, $170$ cm) and my own values ($74$ kg, $171$ cm), "
    "I repeated trial 1 identification across six body-weight and body-height combinations from $50$ kg / $160$ cm to "
    "$95$ kg / $185$ cm (Table 2.10 and Figure 2.15a). Comparing $60/170$ with $74/170$ (identical height, mass ratio "
    "$74/60 = 1.2333$) reproduces the exact invariance predicted by Equation 2.9: RMSE stays identically "
    "$1.5616^{\\circ}$, $k_2 = 7.2087$ /rad and $k_4 = 1.7307$ /rad stay unchanged, while $c$, $k_1$ and $k_3$ scale "
    "strictly by $1.2333$. Changing body height alters segment length $L$ and therefore the gravitational angular "
    "frequency $\\sqrt{mgl_c / I} \\propto L^{-1/2}$: the shorter $50/160$ subject ($L = 0.3936$ m) lowers the RMSE "
    "to $1.4035^{\\circ}$, whereas $95/185$ ($L = 0.4551$ m) raises it to $1.8861^{\\circ}$. This monotonic trend "
    "indicates that the anonymous recorded subject likely had a slightly shorter effective shank-and-foot length "
    "than the $170$ cm Winter average."
)

P_2311_2 = (
    "Finally, Table 2.11 and Figure 2.15b vary which parameters are fixed versus identified and shift the assumed "
    "release instant by $\\pm 1$ sample ($\\pm 46.9$ ms). Identifying damping $c$ alone reduces RMSE marginally "
    "from $9.12^{\\circ}$ to $8.89^{\\circ}$ because the rest angle remains stuck at $79.56^{\\circ}$. Adding the "
    "flexion parameters $(k_3, k_4)$ corrects the rest angle to $73.52^{\\circ}$ and cuts RMSE to $3.53^{\\circ}$. "
    "Freeing $(k_1, k_2)$ with $k_1 \\ge 0$ yields $k_1 = 0$ and $3.47^{\\circ}$ (identical to fixing $k_1 = 0$); "
    "only allowing $k_1 < 0$ lowers RMSE to $1.56^{\\circ}$, at the price of reversing net static torque at "
    "$0^{\\circ}$ to $-3.03$ N m. Unlocking $\\varphi_1$, $\\varphi_2$ or both leaves RMSE virtually unchanged "
    "($1.5616^{\\circ}$ to $1.5625^{\\circ}$) while inflating iterations up to 5000 and letting the angles drift "
    "along the collinear valley of Equation 2.6. Shifting the release one sample later (sample 71) halves "
    "$|k_1|$ from $3.37$ to $1.60$ N m and restores a positive net torque at $0^{\\circ}$ ($+3.09$ N m), whereas "
    "shifting one sample earlier (sample 69) forces a longer artificial hold and drops the search into the sharp "
    "minimum A ($k_2 = 68.11$ /rad, $-31470$ N m at $0^{\\circ}$). This confirms directly that the negative $k_1$ "
    "is an artefact of manual release timing rather than ligament stiffness."
)

CAP_FIG215 = (
    "Figure 2.15 Scaling of identified parameters $10\\,c$, $|k_1|$ and $|k_3|$ with segment mass $m$ across six "
    "subjects compared with constant-height proportionality dashed lines from Equation 2.9 (a), and final trial 1 "
    "RMSE across ten fixed/identified parameter subsets and $\\pm 1$ sample release shifts (b)"
)

P_24_ADD = (
    "The revision round 2 trials sharpen three conclusions about identifiability and physical validity. First, "
    "although measuring $\\theta$ from the horizontal already matches the neutral-zero clinical convention "
    "($\\theta = \\theta_{\\mathrm{clin}} = 0^{\\circ}$ at full extension, $\\theta < 0^{\\circ}$ in "
    "hyperextension), parameter sets identified from positive-angle pendulum data must be verified at "
    "$\\theta \\le 0^{\\circ}$ before extrapolation: an unconstrained $k_1 < 0$ reverses torque direction below "
    "$2.4^{\\circ}$ and drives runaway hyperextension unless guarded by a physiological stop ($-5^{\\circ}$) or "
    "by enforcing $k_1 \\ge 0$. Second, setting a stopping target such as $0.5^{\\circ}$ or $0.1^{\\circ}$ must be "
    "interpreted against both sensor noise ($\\sigma_{\\mathrm{tail}} \\approx 0.12^{\\circ}$ to $0.14^{\\circ}$) "
    "and structural error: on passsive2 (1).DAT the $1.40^{\\circ}$ to $1.78^{\\circ}$ floor stems mainly from "
    "sub-sample manual release dynamics, unmodelled static friction in the resting tail and average Winter "
    "anthropometry, whereas on well-specified synthetic data the same gradient-descent algorithm crosses "
    "$0.5^{\\circ}$ and $0.1^{\\circ}$ in 32 to 102 iterations once $\\mu_0$ avoids flat saddles and local "
    "minimum A. Third, the height sweep ($50/160$ to $95/185$) and $\\pm 1$ sample release shift demonstrate why "
    "damping $c$ and flexion stiffness $(k_3, k_4)$ are strongly identifiable under noise while the extension pair "
    "$(k_1, k_2)$ remains poorly conditioned without data close to or beyond full extension."
)

P_CONC_1 = (
    "I modelled the shank and foot as a single rigid pendulum rotating about the knee and derived its equation of "
    "motion $I\\ddot{\\theta} = mgl_c\\cos\\theta + \\tau_p$ (equivalently $M\\ddot{\\theta} + C\\dot{\\theta} + "
    "G(\\theta) = \\tau_{\\mathrm{el}}$ with $M = I$, $C = c$ and $G(\\theta) = -mgl_c\\cos\\theta$) step by step "
    "from the centre-of-mass kinematics and the Lagrangian. Because the thigh rests horizontally on the bench, the "
    "horizontal model angle equals the neutral-zero clinical angle ($\\theta = \\theta_{\\mathrm{clin}}$: "
    "$0^{\\circ}$ full extension, $\\theta > 0^{\\circ}$ flexion, $\\theta < 0^{\\circ}$ hyperextension, with "
    "vertical-angle conversion $\\theta_v = 90^{\\circ} - \\theta$). An optional rigid inelastic hyperextension "
    "stop at $\\theta_{\\min} = -5^{\\circ}$ and an optional bound $k_1 \\ge 0$ prevent the runaway hyperextension "
    "that occurs when an unconstrained $k_1 < 0$ is released at full extension ($-3.03$ N m net static torque at "
    "$0^{\\circ}$). Winter anthropometry and RK4 with four sub-steps per $T = 3/64$ s integrate the motion within "
    "$10^{-4\\circ}$ of a fine reference."
)

P_CONC_2 = (
    "From the squared-error objective $V = \\sum(\\theta_x - \\theta)^2$ and the sheet criterion "
    "$J = \\tfrac{1}{2}V$, I derived the exact forward sensitivity ODEs, all seven parameter partial derivatives "
    "and explicit component-wise update rules. Scaled gradient descent identifies trial 1 in 172 iterations with "
    "$c = 0.3137$ N m s/rad, $k_1 = -3.369$ N m, $k_2 = 7.209$ /rad, $k_3 = -2.247$ N m, $k_4 = 1.731$ /rad, "
    "RMSE $1.5616^{\\circ}$ and rest angle $73.88^{\\circ}$ (data $73.23^{\\circ}$). Tight RMSE targets of "
    "$0.5^{\\circ}$ and $0.1^{\\circ}$ are unreachable on passsive2 (1).DAT because the resting tail noise alone "
    "is $0.12^{\\circ}$ to $0.14^{\\circ}$ and release/structural mismatch sets a floor of $1.56^{\\circ}$ to "
    "$1.78^{\\circ}$ (dropping to $1.40^{\\circ}$ at shorter height $160$ cm and rising to $3.47^{\\circ}$ under "
    "$k_1 \\ge 0$). On synthetic data from known parameters the algorithm meets both targets cleanly (38 and 102 "
    "iterations for Synthetic ID at $\\mu_0 = 0.5$, 32 and 50 iterations for Synthetic Phys at $\\mu_0 = 1.0$), "
    "while additive noise follows the theoretical floor $\\sigma\\sqrt{(N-5)/N}$."
)

P_CONC_3 = (
    "The Delphi 13 program integrates simulation, batch identification with stop-at-RMSE-target, unified "
    "real-time animation running all three tabs simultaneously (pendulum trials on tabs 1 and 2 in lockstep with "
    "the sine-frequency LSE adaptation on tab 3), an always-visible "
    "OpenGL 3D view with the hyperextension stop indicator and soft measured-leg overlay, extended "
    "$[-15^{\\circ},\\,130^{\\circ}]$ torque analysis, warm-start and CLEAR/Load parameter reset guards, parameter "
    "file I/O, a flush-right equation sheet (F1) and eight attributed reference figures (F2). Its UI-independent "
    "numerical core is verified in continuous integration by Free Pascal across 20 test cases and 56 passing checks "
    "with zero failures."
)

# Code listings specification (routine -> (unit, routine_name, omits))
EXISTING_LISTINGS = [
    ("MakeAnthro", ("KneeModel.pas", "MakeAnthro", "")),
    ("SafeExp", ("KneeModel.pas", "SafeExp", "")),
    ("PassiveTorque", ("KneeModel.pas", "PassiveTorque", "")),
    ("Deriv", ("KneeModel.pas", "Deriv", "")),
    ("Evaluate", ("KneeModel.pas", "Evaluate", "")),
    ("Simulate", ("KneeModel.pas", "Simulate", "")),
    ("KneePose", ("KneeModel.pas", "KneePose", "")),
    ("TKneeView.DrawShankFoot", ("KneeView.pas", "TKneeView.DrawShankFoot", "")),
    ("TKneeView.Render", ("KneeView.pas", "TKneeView.Render",
                          "if (FRC = 0) or (AWnd <> FWnd) then >> glViewport(0, 0, AWidth, AHeight); >> create the rendering context on first use and make it current")),
    ("PassSampleIndex", ("KneeModel.pas", "PassSampleIndex", "")),
    ("TForm1.tmrRTTimer", ("Unit1.pas", "TForm1.tmrRTTimer", "")),
    ("TForm1.RTAddSample", ("Unit1.pas", "TForm1.RTAddSample", "")),
    ("TKneeIdentifier.Step", ("KneeModel.pas", "TKneeIdentifier.Step", "")),
    ("TForm1.tmrIdentTimer", ("Unit1.pas", "TForm1.tmrIdentTimer", "")),
    ("TForm1.RTEndPass", ("Unit1.pas", "TForm1.RTEndPass", "")),
    ("RunLseDemo", ("LseDemo.pas", "RunLseDemo", "")),
    ("StaticEquilibrium", ("KneeModel.pas", "StaticEquilibrium", "")),
    ("TForm1.StartRealTime", ("Unit1.pas", "TForm1.StartRealTime",
                              "if LUpdate and ((LMask[C_PAR_PHI1] >> StopAnim; >> warning when phi1 with k1 or phi2 with k3 is ticked || if LUpdate then #2 >> tmrRT.Enabled := True; >> log line of the start")),
    ("ParseParamFile", ("KneeModel.pas", "ParseParamFile",
                        "LKey := BareKey(Copy(LLine >> if not TryStrToFloat(LText, LV, Fs) >> map the key to a parameter index: c, k1 to k4, phi1 or phase_1, phi2 or phase_2, body weight and height; other keys are skipped || AFile.HasBody := LHasBW and LHasBH; >> END >> check the body values and build the message")),
]


def extract_code_lines(unit: str, routine: str, omits: str = "") -> list[str]:
    lines = (PROG_DIR / unit).read_text(encoding="utf-8").splitlines()
    impl = next(i for i, ln in enumerate(lines) if ln.strip().lower() == "implementation")
    start = next(
        i for i in range(impl, len(lines))
        if re.match(r"^(function|procedure|constructor|destructor)\s+" + re.escape(routine) + r"\b", lines[i])
    )
    end = next(i for i in range(start, len(lines)) if lines[i] == "end;")
    skip = []
    after = start
    for group in [g for g in omits.split(" || ") if g.strip()]:
        a_mark, b_mark, desc = [x.strip() for x in group.split(">>")]
        nth = 1
        hit = re.match(r"(.*) #(\d+)$", a_mark)
        if hit:
            a_mark, nth = hit.group(1), int(hit.group(2))
        matches = [i for i in range(after, end + 1) if a_mark in lines[i]]
        if len(matches) < nth:
            raise RuntimeError(f"Omit marker {a_mark!r} #{nth} not found in {unit}:{routine}")
        a = matches[nth - 1]
        b = end if b_mark == "END" else next(i for i in range(a + 1, end + 1) if b_mark in lines[i])
        skip.append((a, b - 1, desc))
        after = b
    out = []
    i = start
    while i <= end:
        hit = next((g for g in skip if g[0] == i), None)
        if hit:
            indent = len(lines[i]) - len(lines[i].lstrip())
            out.append(f"      {' ' * indent}{{ lines {hit[0] + 1}-{hit[1] + 1} omitted: {hit[2]} }}")
            i = hit[1] + 1
            continue
        out.append(f"{i + 1:4d}  {lines[i]}")
        i += 1
    return out


def extract_range_lines(unit: str, start_routine: str, end_routine: str) -> list[str]:
    lines = (PROG_DIR / unit).read_text(encoding="utf-8").splitlines()
    impl = next(i for i, ln in enumerate(lines) if ln.strip().lower() == "implementation")
    start = next(
        i for i in range(impl, len(lines))
        if re.match(r"^(function|procedure)\s+" + re.escape(start_routine) + r"\b", lines[i])
    )
    est = next(
        i for i in range(start, len(lines))
        if re.match(r"^(function|procedure)\s+" + re.escape(end_routine) + r"\b", lines[i])
    )
    end = next(i for i in range(est, len(lines)) if lines[i] == "end;")
    return [f"{i + 1:4d}  {lines[i]}" for i in range(start, end + 1)]


# --------------------------------------------------------------- step 1: prep
def build_fragments_md() -> None:
    parts: list[str] = []

    def add(key: str, md: str) -> None:
        assert_no_dashes(md, key)
        parts.append(f"@@K:{key}@@\n\n{md.strip()}\n")

    add("sec11_add", D.SEC11_ANGLE_ADD)
    add("fig11_cap", P_FIG11_CAP)
    for i, item in enumerate(D.SEC12_ITEMS):
        if item[0] == "p":
            add(f"s12_{i}", item[1])
        elif item[0] == "m":
            add(f"s12_{i}", f"$$\n{item[1]}\n$$")
        elif item[0] == "eq":
            add(f"s12_{i}", f"$$\n{item[2]}\n$$")
    for k, (_, latex, _) in FIXED_EQS.items():
        add(k, f"$$\n{latex}\n$$")
    for i, item in enumerate(D.SEC222_DERIV_ITEMS):
        if item[0] == "p":
            add(f"s222_{i}", item[1])
        elif item[0] == "m":
            add(f"s222_{i}", f"$$\n{item[1]}\n$$")
        elif item[0] == "eq":
            add(f"s222_{i}", f"$$\n{item[2]}\n$$")
    for key, txt in [
        ("p223_stop", P_223_STOP_NOTE),
        ("p224_tgt", P_224_TARGET_NOTE),
        ("p225_ux", P_225_UX_NOTE),
        ("p239_1", P_239_1),
        ("p239_2", P_239_2),
        ("cap213", CAP_FIG213),
        ("p2310_1", P_2310_1),
        ("p2310_2", P_2310_2),
        ("p2310_3", P_2310_3),
        ("p2310_4", P_2310_4),
        ("cap214", CAP_FIG214),
        ("p2311_1", P_2311_1),
        ("p2311_2", P_2311_2),
        ("cap215", CAP_FIG215),
        ("p24_add", P_24_ADD),
        ("conc1", P_CONC_1),
        ("conc2", P_CONC_2),
        ("conc3", P_CONC_3),
    ]:
        add(key, txt)

    full = "\n".join(parts)
    assert_no_dashes(full, "fragments_r2.md")
    FRAG_MD.write_text(full, encoding="utf-8", newline="\n")
    print(f"Wrote {FRAG_MD} ({len(parts)} fragments, {len(full)} chars, 0 em/en dashes)")


# --------------------------------------------------------------- xml builders
def load_fragments() -> dict[str, list[etree._Element]]:
    with zipfile.ZipFile(FRAG_DOCX) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    schemafix.schema_fix(root)
    schemafix.drop_empty_separators(root)
    # Also fix m:mcPr child ordering (count before mcJc)
    for mc in root.iter(f"{{{M}}}mcPr"):
        schemafix.reorder(mc, ["count", "mcJc"], M)
    body = root.find(q("w:body"))
    out: dict[str, list[etree._Element]] = {}
    cur = None
    for ch in body:
        if ch.tag == q("w:sectPr"):
            continue
        t = wtext(ch).strip()
        m = re.fullmatch(r"@@K:([A-Za-z0-9_]+)@@", t)
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur is not None:
            out[cur].append(ch)
    return out


def make_ppr(style: str, extra: str = "") -> etree._Element:
    return etree.fromstring(
        f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="{style}"/>{extra}</w:pPr>'
    )


def make_spacer() -> etree._Element:
    p = etree.Element(q("w:p"))
    p.append(make_ppr("BodyText6"))
    return p


def make_plain_p(style: str, text: str, bold: bool = False, italic: bool = False,
                 sz: int | None = None, jc: str | None = None,
                 extra_ppr: str = "") -> etree._Element:
    assert_no_dashes(text, f"plain_p:{text[:30]}")
    p = etree.Element(q("w:p"))
    jc_xml = f'<w:jc w:val="{jc}"/>' if jc else ""
    p.append(make_ppr(style, extra_ppr + jc_xml))
    r = etree.SubElement(p, q("w:r"))
    rpr_parts = ['<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>']
    if bold:
        rpr_parts.append("<w:b/><w:bCs/>")
    if italic:
        rpr_parts.append("<w:i/><w:iCs/>")
    if sz is not None:
        rpr_parts.append(f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>')
    r.append(etree.fromstring(f'<w:rPr xmlns:w="{W}">{"".join(rpr_parts)}</w:rPr>'))
    t = etree.SubElement(r, q("w:t"))
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return p


def styled_para(frag_p: etree._Element, style: str = "BodyText7", jc: str = "both") -> etree._Element:
    p = etree.Element(q("w:p"))
    p.append(make_ppr(style, f'<w:spacing w:before="0" w:after="0" w:line="276" w:lineRule="auto"/><w:jc w:val="{jc}"/>'))
    for ch in frag_p:
        if ch.tag == q("w:pPr"):
            continue
        node = copy.deepcopy(ch)
        if node.tag == q("w:r"):
            rpr = node.find(q("w:rPr"))
            if rpr is None:
                rpr = etree.Element(q("w:rPr"))
                node.insert(0, rpr)
            if rpr.find(q("w:rFonts")) is None:
                rf = etree.fromstring(
                    f'<w:rFonts xmlns:w="{W}" w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
                )
                rpr.insert(0, rf)
        p.append(node)
    return p


def caption_para(frag_p: etree._Element) -> etree._Element:
    p = etree.Element(q("w:p"))
    p.append(make_ppr("CaptionText", '<w:spacing w:before="0" w:after="0" w:line="276" w:lineRule="auto"/>'))
    for ch in frag_p:
        if ch.tag != q("w:pPr"):
            p.append(copy.deepcopy(ch))
    return p


def extract_omath_para(frag_list: list[etree._Element], key: str) -> etree._Element:
    for el in frag_list:
        omp = el.find(q("m:oMathPara"))
        if omp is not None:
            return copy.deepcopy(omp)
        om = el.find(q("m:oMath"))
        if om is not None:
            omp = etree.Element(q("m:oMathPara"))
            omp.append(copy.deepcopy(om))
            return omp
    raise RuntimeError(f"No OMML math element in fragment {key}")


def make_unnumbered_math_p(omp: etree._Element) -> etree._Element:
    p = etree.Element(q("w:p"))
    p.append(make_ppr("FirstParagraph", '<w:spacing w:before="40" w:after="40" w:line="260" w:lineRule="auto"/><w:jc w:val="center"/>'))
    p.append(copy.deepcopy(omp))
    return p


def make_eq_table(omp: etree._Element, num: str, highlight: bool = False) -> etree._Element:
    """Borderless 3-column table (964 | 7098 | 964 twips): centred OMML
    equation in middle cell (yellow #FFF2A8 if implemented), flush-right (n.m)."""
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}">'
        f'<w:tblPr>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
        f'<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblCellMar>'
        f'<w:top w:w="40" w:type="dxa"/><w:left w:w="0" w:type="dxa"/>'
        f'<w:bottom w:w="40" w:type="dxa"/><w:right w:w="0" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0600" w:firstRow="0" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" '
        f'w:noHBand="1" w:noVBand="1"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>'
        f'<w:gridCol w:w="{NUM_COL}"/><w:gridCol w:w="{MID_COL}"/><w:gridCol w:w="{NUM_COL}"/>'
        f'</w:tblGrid>'
        f'</w:tbl>'
    )
    tr = etree.SubElement(tbl, q("w:tr"))
    trpr = etree.SubElement(tr, q("w:trPr"))
    etree.SubElement(trpr, q("w:cantSplit"))

    def cell(width: int, inner_p: etree._Element, fill: str | None = None) -> etree._Element:
        tc = etree.Element(q("w:tc"))
        bdr = (
            '<w:tcBorders>'
            '<w:top w:val="single" w:sz="16" w:space="0" w:color="FFFFFF"/>'
            '<w:bottom w:val="single" w:sz="16" w:space="0" w:color="FFFFFF"/>'
            '</w:tcBorders>'
        ) if fill else ""
        shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
        tcpr = etree.fromstring(
            f'<w:tcPr xmlns:w="{W}"><w:tcW w:w="{width}" w:type="dxa"/>{bdr}{shd}<w:vAlign w:val="center"/></w:tcPr>'
        )
        tc.append(tcpr)
        tc.append(inner_p)
        return tc

    omp_clean = copy.deepcopy(omp)
    for eq_e in omp_clean.iter(q("m:e")):
        par = eq_e.getparent()
        if par is not None and par.tag == q("m:eqArr") and len(eq_e) > 0:
            first_r = eq_e[0]
            if first_r.tag == q("m:r"):
                mt = first_r.find(q("m:t"))
                if mt is not None and mt.text == "&":
                    eq_e.remove(first_r)

    left_p = etree.Element(q("w:p"))
    left_p.append(make_ppr("FirstParagraph", '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'))

    mid_p = etree.Element(q("w:p"))
    mid_p.append(make_ppr("FirstParagraph", '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/>'))
    mid_p.append(omp_clean)

    right_p = make_plain_p("FirstParagraph", f"({num})", sz=22, jc="right",
                           extra_ppr='<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>')

    tr.append(cell(NUM_COL, left_p))
    tr.append(cell(MID_COL, mid_p, "FFF2A8" if highlight else None))
    tr.append(cell(NUM_COL, right_p))
    return tbl


def make_data_table(headers: list[str], rows: list[list[str]], col_widths: list[int],
                    aligns: list[str] | None = None, font_pt: float = 8.5,
                    pad_tb: int = 28, pad_lr: int = 55) -> etree._Element:
    assert sum(col_widths) == TEXT_WIDTH, f"col widths sum {sum(col_widths)} != {TEXT_WIDTH}"
    sz = int(round(font_pt * 2))
    aligns = aligns or ["left"] + ["right"] * (len(headers) - 1)
    grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths)
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}">'
        f'<w:tblPr>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="444444"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="888888"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="444444"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="888888"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblCellMar>'
        f'<w:top w:w="{pad_tb}" w:type="dxa"/><w:left w:w="{pad_lr}" w:type="dxa"/>'
        f'<w:bottom w:w="{pad_tb}" w:type="dxa"/><w:right w:w="{pad_lr}" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0420" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" '
        f'w:noHBand="0" w:noVBand="1"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_xml}</w:tblGrid>'
        f'</w:tbl>'
    )

    def add_row(vals: list[str], is_hdr: bool, zebra: bool = False) -> None:
        tr = etree.SubElement(tbl, q("w:tr"))
        trpr = etree.SubElement(tr, q("w:trPr"))
        etree.SubElement(trpr, q("w:cantSplit"))
        if is_hdr:
            etree.SubElement(trpr, q("w:tblHeader"))
        fill = "BDD7EE" if is_hdr else ("F7F9FC" if zebra else None)
        for j, (val, w, al) in enumerate(zip(vals, col_widths, aligns)):
            assert_no_dashes(val, f"tbl_cell:{val[:30]}")
            tc = etree.SubElement(tr, q("w:tc"))
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
            tc.append(etree.fromstring(
                f'<w:tcPr xmlns:w="{W}"><w:tcW w:w="{w}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
            ))
            jc_use = "center" if is_hdr else al
            p = make_plain_p("FirstParagraph", val, bold=is_hdr, sz=sz, jc=jc_use,
                             extra_ppr='<w:spacing w:before="0" w:after="0" w:line="220" w:lineRule="auto"/>')
            tc.append(p)

    add_row(headers, True)
    for idx, row in enumerate(rows):
        add_row(row, False, zebra=(idx % 2 == 1))
    return tbl


def refill_code_table(tbl: etree._Element, code_lines: list[str]) -> None:
    """Replace the text inside a 1x1 code listing table while keeping its exact borders/shading."""
    tc = tbl.find(f"{q('w:tr')}/{q('w:tc')}")
    tcpr = copy.deepcopy(tc.find(q("w:tcPr")))
    tc.clear()
    tc.append(tcpr)
    for ln in code_lines:
        assert_no_dashes(ln, "code_line")
        p = etree.SubElement(tc, q("w:p"))
        p.append(etree.fromstring(
            f'<w:pPr xmlns:w="{W}">'
            f'<w:spacing w:before="0" w:after="0" w:line="216" w:lineRule="auto"/>'
            f'<w:jc w:val="left"/>'
            f'</w:pPr>'
        ))
        r = etree.SubElement(p, q("w:r"))
        r.append(etree.fromstring(
            f'<w:rPr xmlns:w="{W}">'
            f'<w:rFonts w:ascii="Consolas" w:eastAsia="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
            f'<w:sz w:val="15"/><w:szCs w:val="15"/>'
            f'</w:rPr>'
        ))
        t = etree.SubElement(r, q("w:t"))
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = ln


def make_image_p(rid: str, docpr_id: int, name: str, png_path: pathlib.Path, width_cm: float) -> etree._Element:
    with Image.open(png_path) as im:
        pw, ph = im.size
    cx = int(round(width_cm * EMU_PER_CM))
    cy = int(round(cx * ph / pw))
    xml = (
        f'<w:p xmlns:w="{W}" xmlns:r="{R}" xmlns:wp="{WP}" xmlns:a="{A}" xmlns:pic="{PIC}">'
        f'<w:pPr><w:pStyle w:val="BodyText7"/>'
        f'<w:keepNext/>'
        f'<w:spacing w:before="40" w:after="20" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/></w:pPr>'
        f'<w:r><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="{name}"/>'
        f'<wp:cNvGraphicFramePr>'
        f'<a:graphicFrameLocks noChangeAspect="1"/>'
        f'</wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="{PIC}">'
        f'<pic:pic>'
        f'<pic:nvPicPr><pic:cNvPr id="0" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        f'</pic:pic></a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )
    return etree.fromstring(xml)


def load_csv(name: str) -> list[dict[str, str]]:
    with open(DATA_DIR / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# --------------------------------------------------------------- step 2: apply
def apply_patch() -> None:
    if not BACKUP_DOCX.exists():
        raise FileNotFoundError(f"Backup master missing: {BACKUP_DOCX}")
    if not FRAG_DOCX.exists():
        raise FileNotFoundError(f"Run pandoc first to produce {FRAG_DOCX}")

    frags = load_fragments()

    with zipfile.ZipFile(BACKUP_DOCX, "r") as zin:
        entries = {name: zin.read(name) for name in zin.namelist()}

    root = etree.fromstring(entries["word/document.xml"])
    rels = etree.fromstring(entries["word/_rels/document.xml.rels"])
    body = root.find(q("w:body"))

    def find_p_prefix(prefix: str, style: str | None = None) -> etree._Element:
        hits = [
            c for c in body
            if c.tag == q("w:p")
            and all_text(c).strip().startswith(prefix)
            and (style is None or style_of(c) == style)
        ]
        if len(hits) != 1:
            raise RuntimeError(f"Paragraph prefix {prefix!r} (style={style}) matched {len(hits)} times")
        return hits[0]

    def find_eq_p(num: str) -> etree._Element:
        pat = f"({num})"
        hits = [
            c for c in body
            if c.tag == q("w:p")
            and (c.find(f".//{q('m:oMathPara')}") is not None or c.find(f".//{q('m:oMath')}") is not None)
            and all_text(c).strip().endswith(pat)
        ]
        if len(hits) != 1:
            raise RuntimeError(f"Equation ({num}) matched {len(hits)} times")
        return hits[0]

    def replace_el(old: etree._Element, new_els: list[etree._Element]) -> None:
        idx = list(body).index(old)
        body.remove(old)
        for off, el in enumerate(new_els):
            body.insert(idx + off, el)

    def remove_range(start_excl: etree._Element, end_excl: etree._Element) -> int:
        children = list(body)
        a = children.index(start_excl) + 1
        b = children.index(end_excl)
        for el in children[a:b]:
            body.remove(el)
        return a

    def add_media(png_path: pathlib.Path, arc_name: str) -> str:
        entries[f"word/media/{arc_name}"] = png_path.read_bytes()
        used_nums = [int(m.group(1)) for e in rels for m in [re.fullmatch(r"rId(\d+)", e.get("Id", ""))] if m]
        rid = f"rId{max(used_nums) + 1}"
        rel = etree.SubElement(rels, f"{{{REL_NS}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{arc_name}")
        return rid

    # Next free docPr id
    max_docpr = max((int(e.get("id", "0")) for e in root.iter(q("wp:docPr")) if e.get("id", "").isdigit()), default=100)

    # 1. Replace Figure 1.1 image (word/media/image2.png) with fig1_1_r2.png and update caption
    fig11_path = FIG_DIR / "fig1_1_r2.png"
    entries["word/media/image2.png"] = fig11_path.read_bytes()
    cap11 = find_p_prefix("Figure 1.1", "CaptionText")
    replace_el(cap11, [caption_para(frags["fig11_cap"][0])])

    # 2. Append angle-convention paragraph to end of Section 1.1 (before Heading2 1.2)
    h12 = find_p_prefix("1.2 Lagrangian Model", "Heading2")
    idx12 = list(body).index(h12)
    # Insert before the spacer above 1.2 if present
    ins11 = idx12 - 1 if style_of(body[idx12 - 1]) == "BodyText6" else idx12
    body.insert(ins11, styled_para(frags["sec11_add"][0], "BodyText7"))

    # 3. Replace Section 1.2 body with full Biomodelling Lagrangian derivation (Eq. 1.1-1.4)
    h12 = find_p_prefix("1.2 Lagrangian Model", "Heading2")
    h13 = find_p_prefix("1.3 Anthropometry", "Heading2")
    pos = remove_range(h12, h13)
    s12_nodes = []
    for i, item in enumerate(D.SEC12_ITEMS):
        if item[0] == "p":
            st = "FirstParagraph" if i == 0 else "BodyText7"
            s12_nodes.append(styled_para(frags[f"s12_{i}"][0], st))
        elif item[0] == "m":
            s12_nodes.append(make_unnumbered_math_p(extract_omath_para(frags[f"s12_{i}"], f"s12_{i}")))
        elif item[0] == "eq":
            _, num, _, hl = item
            s12_nodes.append(make_eq_table(extract_omath_para(frags[f"s12_{i}"], f"s12_{i}"), num, hl))
    s12_nodes.append(make_spacer())
    for off, el in enumerate(s12_nodes):
        body.insert(pos + off, el)

    # 4. Replace Section 2.2.2 derivation (between Heading3 2.2.2 and Deriv listing table)
    h222 = find_p_prefix("2.2.2 Problem 2:", "Heading3")
    deriv_tbl = next(
        c for c in body
        if c.tag == q("w:tbl") and re.match(r"^\s*\d+\s+procedure Deriv\b", wtext(c.find(q("w:tr"))))
    )
    pos = remove_range(h222, deriv_tbl)
    s222_nodes = []
    for i, item in enumerate(D.SEC222_DERIV_ITEMS):
        if item[0] == "p":
            st = "FirstParagraph" if i == 0 else "BodyText7"
            s222_nodes.append(styled_para(frags[f"s222_{i}"][0], st))
        elif item[0] == "m":
            s222_nodes.append(make_unnumbered_math_p(extract_omath_para(frags[f"s222_{i}"], f"s222_{i}")))
        elif item[0] == "eq":
            _, num, _, hl = item
            s222_nodes.append(make_eq_table(extract_omath_para(frags[f"s222_{i}"], f"s222_{i}"), num, hl))
    for off, el in enumerate(s222_nodes):
        body.insert(pos + off, el)

    # 5. Convert all remaining numbered display equations (1.5-1.8, 2.5-2.9) into 3-col flush-right tables
    for key, (num, _, hl) in FIXED_EQS.items():
        old_eq = find_eq_p(num)
        omp = extract_omath_para(frags[key], key)
        replace_el(old_eq, [make_eq_table(omp, num, hl)])

    # 6. Insert concise Round 2 implementation notes in 2.2.3, 2.2.4, 2.2.5
    sim_tbl = next(
        c for c in body
        if c.tag == q("w:tbl") and re.match(r"^\s*\d+\s+function Simulate\b", wtext(c.find(q("w:tr"))))
    )
    # Clone sim_tbl styling to add ClinicalAngleDeg..ApplyHyperStop listing right above Simulate
    helpers_tbl = copy.deepcopy(sim_tbl)
    helper_lines = extract_range_lines("KneeModel.pas", "ClinicalAngleDeg", "ApplyHyperStop")
    refill_code_table(helpers_tbl, helper_lines)
    idx_sim = list(body).index(sim_tbl)
    body.insert(idx_sim, make_spacer())
    body.insert(idx_sim, helpers_tbl)
    body.insert(idx_sim, styled_para(frags["p223_stop"][0], "BodyText7"))

    step_tbl = next(
        c for c in body
        if c.tag == q("w:tbl") and re.match(r"^\s*\d+\s+function TKneeIdentifier\.Step\b", wtext(c.find(q("w:tr"))))
    )
    body.insert(list(body).index(step_tbl), styled_para(frags["p224_tgt"][0], "BodyText7"))

    p_err = find_p_prefix("Errors never stop the program.")
    body.insert(list(body).index(p_err) + 1, styled_para(frags["p225_ux"][0], "BodyText7"))

    # 7. Regenerate all 19 existing 1x1 code listings with exact live .pas line numbers
    regen_count = 0
    for key, (unit, routine, omits) in EXISTING_LISTINGS:
        hits = [
            c for c in body
            if c.tag == q("w:tbl")
            and len(c.findall(f"{q('w:tblGrid')}/{q('w:gridCol')}")) == 1
            and re.match(
                r"^\s*\d+\s+(function|procedure|constructor|destructor)\s+" + re.escape(routine) + r"\b",
                wtext(c.find(q("w:tr"))),
            )
        ]
        if len(hits) != 1:
            raise RuntimeError(f"Listing table for {routine} matched {len(hits)} times")
        code_lines = extract_code_lines(unit, routine, omits)
        refill_code_table(hits[0], code_lines)
        regen_count += 1
    print(f"Regenerated {regen_count} existing listings + 1 new helpers/stop listing (total {regen_count + 1}).")

    # 8. Insert Sections 2.3.9, 2.3.10, 2.3.11 before Heading2 2.4
    rid_213 = add_media(FIG_DIR / "fig2_13_hyperext.png", "fig2_13_hyperext.png")
    rid_214 = add_media(FIG_DIR / "fig2_14_rmse_target.png", "fig2_14_rmse_target.png")
    rid_215 = add_media(FIG_DIR / "fig2_15_bwbh_subsets.png", "fig2_15_bwbh_subsets.png")

    new_23: list[etree._Element] = []

    # 2.3.9 Hyperextension Region, Physiological Stop and k1 >= 0
    new_23.append(make_spacer())
    new_23.append(make_plain_p("Heading3", "2.3.9 Hyperextension Region, Physiological Stop and the k1 >= 0 Bound"))
    new_23.append(styled_para(frags["p239_1"][0], "FirstParagraph"))
    new_23.append(styled_para(frags["p239_2"][0], "BodyText7"))
    max_docpr += 1
    new_23.append(make_image_p(rid_213, max_docpr, "fig2_13_hyperext.png", FIG_DIR / "fig2_13_hyperext.png", 15.8))
    new_23.append(caption_para(frags["cap213"][0]))

    # 2.3.10 Target RMSE (0.5 and 0.1 deg)
    new_23.append(make_spacer())
    new_23.append(make_plain_p("Heading3", "2.3.10 Target RMSE (0.5 and 0.1 deg): Measured Floor and Synthetic Iterations"))
    new_23.append(styled_para(frags["p2310_1"][0], "FirstParagraph"))

    # Table 2.7: Segment-wise residual and resting noise floor
    tail_rows = load_csv("r2_tail_residuals")
    t27_data = [
        [r["trial"], r["rmse_all_deg"], r["rmse_0_2s_deg"], r["rmse_2_8s_deg"],
         r["rmse_8_12s_deg"], r["tail_2s_std_deg"], r["pre_plateau_std_deg"]]
        for r in tail_rows
    ]
    new_23.append(make_plain_p("CaptionText",
                               "Table 2.7 Residual RMSE by time window and resting sensor noise floor (deg) of passsive2 (1).DAT",
                               extra_ppr="<w:keepNext/>"))
    new_23.append(make_data_table(
        ["Trial", "Full 0-12 s", "0-2 s (release)", "2-8 s (swing)", "8-12 s (decay)",
         "Tail 2 s std", "Pre-release std"],
        t27_data,
        [826, 1300, 1400, 1350, 1400, 1350, 1400],
        aligns=["center", "right", "right", "right", "right", "right", "right"],
        font_pt=8.5,
    ))
    new_23.append(make_spacer())
    new_23.append(styled_para(frags["p2310_2"][0], "BodyText7"))

    # Table 2.8: Target RMSE x Case x mu0 iteration table (sorted neatly: target 0.5 then 0.1)
    tgt_rows = load_csv("r2_target_rmse")
    # Include mu0 in {0.1, 0.5, 1, 5} scaled + plain 0.1 for comprehensive matrix (curated 48 rows -> compact 7.5 pt)
    keep_rows = []
    for t_val in ("0.5", "0.1"):
        for r in tgt_rows:
            if r["target_deg"] != t_val:
                continue
            # Keep all mu0=0.5, 1, 5 and mu0=0.1 for key cases + plain 0.1 (54 rows -> keep clean 44 rows)
            if r["mu0"] == "0.1" and r["scaling"] == "scaled" and r["case"] in (
                "Synthetic Phys (sigma=0.05)", "Synthetic Phys (sigma=0.20)", "Synthetic Phys (sigma=0.50)"
            ):
                continue
            step_str = f"{'sc' if r['scaling'] == 'scaled' else 'pl'}, {r['mu0']}"
            it_str = f"{r['iter']} ({r['rejected']})"
            st_short = {
                "RMSE target reached": "target hit",
                "converged": "converged",
                "maximum iterations": "max iter",
                "stalled": "stalled",
            }.get(r["status"], r["status"])
            keep_rows.append([
                r["target_deg"],
                r["case"],
                step_str,
                it_str,
                r["final_rmse_deg"],
                st_short,
                r["reached"],
            ])
    new_23.append(make_plain_p("CaptionText",
                               "Table 2.8 Iterations required for target RMSE 0.5 and 0.1 deg across measured and synthetic trials (max 5000, sc = scaled, pl = plain)",
                               extra_ppr="<w:keepNext/>"))
    new_23.append(make_data_table(
        ["Target (deg)", "Trial / Dataset", "Mode, mu0", "Iter (rej.)", "Final RMSE (deg)", "Stop reason", "Reached"],
        keep_rows,
        [900, 2676, 1050, 1100, 1250, 1200, 850],
        aligns=["center", "left", "center", "right", "right", "center", "center"],
        font_pt=7.3,
        pad_tb=16,
        pad_lr=40,
    ))
    new_23.append(make_spacer())
    new_23.append(styled_para(frags["p2310_3"][0], "BodyText7"))
    max_docpr += 1
    new_23.append(make_image_p(rid_214, max_docpr, "fig2_14_rmse_target.png", FIG_DIR / "fig2_14_rmse_target.png", 15.8))
    new_23.append(caption_para(frags["cap214"][0]))
    new_23.append(styled_para(frags["p2310_4"][0], "BodyText7"))

    # Table 2.9: Noise floor sweep
    nf_rows = load_csv("r2_noise_floor")
    t29_data = [
        [r["sigma_deg"], r["theo_floor_deg"], r["final_rmse_deg"],
         f"{r['iter_05']} ({'Y' if r['reached_05']=='Yes' else 'N'})",
         f"{r['iter_01']} ({'Y' if r['reached_01']=='Yes' else 'N'})",
         r["k2"], r["err_c_pct"], r["err_k1_pct"], r["err_k3_pct"]]
        for r in nf_rows
    ]
    new_23.append(make_plain_p("CaptionText",
                               "Table 2.9 Achievable RMSE floor and parameter recovery error under additive Gaussian noise (Synthetic Phys, mu0 = 0.5, N = 256)",
                               extra_ppr="<w:keepNext/>"))
    new_23.append(make_data_table(
        ["sigma (deg)", "Theo. floor", "Final RMSE", "Iter to 0.5", "Iter to 0.1", "k2 (1/rad)", "err c (%)", "err k1 (%)", "err k3 (%)"],
        t29_data,
        [950, 980, 980, 1120, 1120, 996, 960, 960, 960],
        aligns=["right"] * 9,
        font_pt=8.0,
        pad_tb=22,
        pad_lr=36,
    ))

    # 2.3.11 Extended Anthropometry, Parameter Subsets and Release Shift
    new_23.append(make_spacer())
    new_23.append(make_plain_p("Heading3", "2.3.11 Extended Anthropometry, Parameter Subsets and Release-Instant Trials"))
    new_23.append(styled_para(frags["p2311_1"][0], "FirstParagraph"))

    bw_rows = load_csv("r2_bwbh_grid")
    t210_data = [
        [r["label"], r["m_kg"], r["L_m"], r["I_kgm2"], r["iter"], r["rmse_deg"],
         r["c"], r["k1"], r["k2"], r["k3"], r["k4"]]
        for r in bw_rows
    ]
    new_23.append(make_plain_p("CaptionText",
                               "Table 2.10 Trial 1 identification across six body weight (kg) and body height (cm) combinations (default mu0 = 0.5)",
                               extra_ppr="<w:keepNext/>"))
    new_23.append(make_data_table(
        ["Subject (BW/BH)", "m (kg)", "L (m)", "I (kg m2)", "Iter", "RMSE", "c", "k1", "k2", "k3", "k4"],
        t210_data,
        [1786, 680, 690, 790, 560, 740, 740, 790, 750, 780, 720],
        aligns=["left"] + ["right"] * 10,
        font_pt=7.7,
        pad_tb=22,
        pad_lr=32,
    ))
    new_23.append(make_spacer())
    new_23.append(styled_para(frags["p2311_2"][0], "BodyText7"))

    sub_rows = load_csv("r2_param_subsets")
    t211_data = [
        [r["subset"], r["iter"], r["rmse_deg"], r["max_err_deg"],
         r["c"], r["k1"], r["k2"], r["k3"], r["rest_deg"], r["net_tau0_nm"]]
        for r in sub_rows
    ]
    new_23.append(make_plain_p("CaptionText",
                               "Table 2.11 Fixed versus identified parameter subsets and release-sample shifts on trial 1 (BW 60 kg, BH 170 cm)",
                               extra_ppr="<w:keepNext/>"))
    new_23.append(make_data_table(
        ["Trial / Subset", "Iter", "RMSE", "Max |e|", "c", "k1", "k2", "k3", "Rest (deg)", "tau_net(0)"],
        t211_data,
        [2386, 580, 720, 720, 690, 760, 760, 740, 780, 890],
        aligns=["left"] + ["right"] * 9,
        font_pt=7.5,
        pad_tb=22,
        pad_lr=32,
    ))
    new_23.append(make_spacer())
    max_docpr += 1
    new_23.append(make_image_p(rid_215, max_docpr, "fig2_15_bwbh_subsets.png", FIG_DIR / "fig2_15_bwbh_subsets.png", 15.8))
    new_23.append(caption_para(frags["cap215"][0]))
    new_23.append(make_spacer())

    h24 = find_p_prefix("2.4 Evaluation and Discussion", "Heading2")
    idx24 = list(body).index(h24)
    for off, el in enumerate(new_23):
        body.insert(idx24 + off, el)

    # 9. Append Round 2 synthesis paragraph to Section 2.4
    h3 = find_p_prefix("CHAPTER III. CONCLUSION", "Heading1")
    body.insert(list(body).index(h3), styled_para(frags["p24_add"][0], "BodyText7"))

    # 10. Replace Chapter III Conclusion body (strictly 3 paragraphs!)
    h3 = find_p_prefix("CHAPTER III. CONCLUSION", "Heading1")
    href = find_p_prefix("REFERENCES", "Heading1")
    pos3 = remove_range(h3, href)
    conc_nodes = [
        make_spacer(),
        styled_para(frags["conc1"][0], "FirstParagraph"),
        styled_para(frags["conc2"][0], "BodyText7"),
        styled_para(frags["conc3"][0], "BodyText7"),
    ]
    for off, el in enumerate(conc_nodes):
        body.insert(pos3 + off, el)

    # 11. Append REVISION LOG page after REFERENCES (before sectPr)
    sect_pr = body.find(q("w:sectPr"))
    idx_end = list(body).index(sect_pr)
    rev_rows = [
        ["Course lecturer notes (2026-12-06)",
         "Negative knee angle = hyperextension, full extension = 0 deg",
         "Verified theta = theta_clin = 0 deg (full ext.), > 0 flexion, < 0 hyperextension for a horizontal thigh, added theta_v = 90 - theta conversion, extended static torque chart to [-15, 130] deg, updated Figure 1.1, 3D stop and labels and equation sheet (ISS-160).",
         "Sec. 1.1, 1.2, Fig. 1.1, KneeModel.pas, KneeView.pas, Unit1.pas/.dfm, Unit2.dfm"],
        ["Course lecturer notes (2026-12-06)",
         "Hyperextension boundary safety (analogous to shoulder body stop)",
         "Discovered unconstrained k1 = -3.37 N m yields -3.03 N m net torque at 0 deg and diverges if released at 0 deg. Added optional rigid inelastic stop ApplyHyperStop (default -5 deg, contact count) and optional k1 >= 0 bound (ISS-161).",
         "Sec. 1.2, 2.2.3, 2.3.9, Fig. 2.13, KneeModel.pas, Unit1.pas/.dfm, TestKnee C19"],
        ["Course lecturer notes (2026-12-06)",
         "Tidy centred equations with numbers flush right, exam-style derivations",
         "Converted all 17 numbered equations (1.1)-(1.8) and (2.1)-(2.9) into borderless three-column OMML tables (964, 7098, 964 twips) with flush-right numbers and yellow shading for implemented formulas, and regenerated equation sheet PNG flush right (ISS-164).",
         "Chapters I and II (all Eq. 1.1-2.9), sheet_equations.tex/.png, Unit2.dfm"],
        ["Class revision notes (2026-12-07)",
         "Full, long Biomodelling-style derivation (M theta'' + C theta' + G = tau, V = (theta_x - theta)^2, update rules)",
         "Expanded Section 1.2 (COM kinematics, T, V, L, Euler-Lagrange, canonical M/C/G form, vertical transform, hyperextension stop) and Section 2.2.2 (V vs J bridge, sensitivity ODEs, all 7 partial derivatives, explicit update equations for c, k1-k4, phi1-phi2, Eq. 2.6 proof, Gauss-Newton scaling) (ISS-163).",
         "Sec. 1.2, Sec. 2.2.2"],
        ["Class revision notes (2026-12-07)",
         "Iterations required for target RMS 0.5 deg and 0.1 deg",
         "Added Stop: target RMSE (deg) and isTargetReached status to TKneeIdentifier and UI, quantified measured tail noise (0.12-0.14 deg) and structural floor (1.56-1.78 deg), created 4 synthetic .DAT files in Data/ and evaluated full target x trial x mu0 matrix plus 10-level noise sweep (ISS-162).",
         "Sec. 2.2.4, 2.3.10, Tables 2.7-2.9, Fig. 2.14, Data/synth_noise*.DAT, TestKnee C20"],
        ["Class revision notes (2026-12-07)",
         "Comprehensive report (about 30-40 pages) with real trials and Revision Log",
         "Added 6-subject BW/BH matrix (50/160 to 95/185), 10-case parameter subset and +/-1 sample release-shift trials, regenerated all 19 code listings plus helpers/stop listing with exact line numbers, appended this Revision Log (ISS-164), and applied the blank top-right cover attendance box (Kehadiran / Online submission).",
         "Cover header, Sec. 2.3.9-2.3.11, Tables 2.10-2.11, Fig. 2.15, Sec. 2.4, Ch. III, Revision Log"],
        ["Build verification (2026-12-07/08)",
         "3D label clipping, measured-leg blend, parameter carry-over, Stop and unified real-time LSE",
         "Shortened and repositioned 3D labels, added bottom HUD legend, lowered orange measured-leg alpha from 0.40 to 0.28 (ISS-165). Made CLEAR and Load data reset start params, added warm-start log warning, kept top Stop active during real-time (ISS-166). Unified START REAL-TIME across all three tabs so Tab 3 sine LSE runs simultaneously in lockstep with the pendulum pass, while standalone Run LSE keeps wall-clock Animate real-time (ISS-167).",
         "Sec. 2.2.5, KneeView.pas, Unit1.pas/.dfm"],
    ]
    rev_nodes = [
        make_plain_p("Heading1", "REVISION LOG"),
        make_spacer(),
        make_plain_p(
            "FirstParagraph",
            "This log records all revisions applied to Assignment 5 (round 2, 2026-12-07 and 2026-12-08) in response "
            "to the course lecturer notes, the class revision summary and my own Delphi 13 build verification. "
            "Issue identifiers (ISS-160 to ISS-167) refer to ISSUES.md at the repository root. "
            "The blank top-right cover attendance box (Kehadiran and Online submission) is installed in the first-page "
            "header for manual O/X entry after printing.",
            jc="both",
            extra_ppr='<w:spacing w:before="0" w:after="0" w:line="276" w:lineRule="auto"/>',
        ),
        make_spacer(),
        make_plain_p("CaptionText", "Table R.1 Summary of Assignment 5 revision round 2 changes",
                     extra_ppr="<w:keepNext/>"),
        make_data_table(
            ["Source", "Revision Note", "Summary of Changes", "Location"],
            rev_rows,
            [1550, 1950, 3676, 1850],
            aligns=["left", "left", "left", "left"],
            font_pt=8.2,
            pad_tb=42,
            pad_lr=60,
        ),
    ]
    for off, el in enumerate(rev_nodes):
        body.insert(idx_end + off, el)

    # Schema-fix entire document.xml (OMML & WordML element order)
    schemafix.schema_fix(root)
    schemafix.drop_empty_separators(root)
    for mc in root.iter(f"{{{M}}}mcPr"):
        schemafix.reorder(mc, ["count", "mcJc"], M)

    # Validate relationships
    rel_ids = {e.get("Id"): e.get("Target") for e in rels}
    for blip in root.iter(q("a:blip")):
        rid = blip.get(q("r:embed"))
        if rid not in rel_ids:
            raise RuntimeError(f"Dangling blip rId: {rid}")
        target = "word/" + rel_ids[rid].lstrip("/")
        if target not in entries:
            raise RuntimeError(f"Missing zip media target: {target}")

    # Count 3-col equation tables
    eq_tbl_nums = []
    for t in body.findall(q("w:tbl")):
        g = t.findall(f"{q('w:tblGrid')}/{q('w:gridCol')}")
        ws = [x.get(q("w:w")) for x in g]
        if ws == [str(NUM_COL), str(MID_COL), str(NUM_COL)]:
            eq_tbl_nums.append(wtext(t.findall(f"{q('w:tr')}/{q('w:tc')}")[2]).strip())
    print(f"3-col flush-right equation tables ({len(eq_tbl_nums)}): {eq_tbl_nums}")
    expected = {f"({n})" for n in [
        "1.1", "1.2", "1.3", "1.4", "1.5", "1.6", "1.7", "1.8",
        "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9",
    ]}
    if set(eq_tbl_nums) != expected:
        raise RuntimeError(f"Equation table mismatch: got {set(eq_tbl_nums)} vs {expected}")

    # Check Chapter III paragraph count (strictly <= 3 non-empty body paragraphs)
    c3_i = list(body).index(find_p_prefix("CHAPTER III. CONCLUSION", "Heading1"))
    ref_i = list(body).index(find_p_prefix("REFERENCES", "Heading1"))
    c3_paras = [c for c in list(body)[c3_i + 1:ref_i] if c.tag == q("w:p") and all_text(c).strip()]
    assert len(c3_paras) == 3, f"Expected 3 Conclusion paragraphs, got {len(c3_paras)}"

    # Serialize back into zip
    entries["word/document.xml"] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries["word/_rels/document.xml.rels"] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)

    # Verify XML re-parses cleanly
    etree.fromstring(entries["word/document.xml"])
    etree.fromstring(entries["word/_rels/document.xml.rels"])

    tmp_out = TARGET_DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in entries.items():
            zout.writestr(name, data)
    os.replace(tmp_out, TARGET_DOCX)
    print(f"Patched master report -> {TARGET_DOCX} ({TARGET_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    if "--prep" in sys.argv:
        build_fragments_md()
    elif "--apply" in sys.argv:
        apply_patch()
    else:
        print("Usage: patch_a5_r2.py --prep | --apply")
        sys.exit(2)

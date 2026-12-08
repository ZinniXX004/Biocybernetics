"""Text, equation, and table fragments for Revision 3 (round 2, ISS-170 to ISS-176)
of the Final Project report (Shoulder Joint Movement Model Simulation).

Strict rules:
  - English only, first person ("I"), dense technical prose.
  - No em dash and no en dash anywhere (verified by rev3_patch.py).
  - Existing equation numbers (1.1 to 1.17) stay intact; new equations use
    1.8a, 1.9a, and 1.13a in borderless three-column tables.
  - Lecturer, senior students, and classmates stay anonymous in new text.
"""

# --------------------------------------------------------------- Chapter I

EQ18A_LEAD = (
    "In revision round 2 (ISS-170), the rigid body stop at $\\theta = 0^\\circ$ is "
    "generalised with a Newtonian coefficient of restitution $e \\in [0, 1)$ applied "
    "to any inward angular velocity $\\dot\\theta^- < 0$ at contact:"
)

EQ18A = (
    r"\theta < 0 \ \Rightarrow\ \theta = 0,\qquad "
    r"\dot\theta^{+} = -e\,\dot\theta^{-}\ \ (\dot\theta^{-} < 0),\qquad "
    r"e \in [0, 1)"
)

EQ18A_FOLLOW = (
    "The special case $e = 0$ (the default setting) removes the inward velocity completely "
    "($\\dot\\theta^+ = 0$, rigid inelastic contact), so the arm comes to rest on the trunk "
    "without bouncing because both gravity $mg(l/2)\\sin 0 = 0$ and the passive spring torque "
    "$-k(0) = 0$ vanish at $\\theta = 0^\\circ$. For $0 < e < 1$, each impact reverses the "
    "velocity with kinetic energy ratio $T^+/T^- = (\\dot\\theta^+/\\dot\\theta^-)^2 = e^2 < 1$, "
    "producing a finite sequence of decaying rebounds while keeping $\\theta \\ge 0^\\circ$ at "
    "every sample. The identification of Section 1.4 still runs without the stop, because the "
    "logarithmic decrement measures the unconstrained joint dynamics. Based on the normative "
    "shoulder complex range of motion (ROM) published by the American Academy of Orthopaedic "
    "Surgeons (AAOS) [14], the program restricts initial release and active start angles to "
    "$-60^\\circ \\le \\theta \\le 180^\\circ$ in the sagittal plane (extension to full flexion) "
    "and $0^\\circ \\le \\theta \\le 180^\\circ$ in the frontal plane (hanging clear of the trunk "
    "to full abduction). Beyond the horizontal ($|\\theta| > 90^\\circ$), the gravitational "
    "restoring torque $mg(l/2)\\sin\\theta$ passes its maximum at $90^\\circ$ and decreases toward "
    "zero at $180^\\circ$, yet the nonlinear pendulum of Equation 1.8 remains mathematically valid "
    "over the entire interval."
)

EQ19A_DERIV = [
    (
        "p",
        "Solving Equation 1.9 explicitly for the viscous damping coefficient $C$ as a function of "
        "a desired damping ratio $\\zeta$ and stiffness $k$ starts by taking the square root of the "
        "natural frequency relation:",
    ),
    (
        "m",
        r"\omega_n = \sqrt{\frac{k + m g l / 2}{I_o}},"
        r"\qquad C = 2 \zeta \omega_n I_o = 2 \zeta I_o \sqrt{\frac{k + m g l / 2}{I_o}}",
    ),
    (
        "p",
        "Bringing $I_o$ under the square root and combining it with the standard linear second-order "
        "first-peak overshoot formula for a release from rest ($\\dot\\theta(0) = 0$, $0 < \\zeta < 1$) yields:",
    ),
    (
        "eq",
        "1.9a",
        r"C = 2\zeta\sqrt{\left(k + m g \frac{l}{2}\right) I_o},\qquad "
        r"M_p = \frac{|\theta_{\min}|}{\theta(0)} = \exp\!\left(-\frac{\pi\zeta}{\sqrt{1-\zeta^2}}\right)",
    ),
    (
        "p",
        "For the literature damping ratio $\\zeta = 0.76$ [8], substituting into Equation 1.9a gives "
        "$M_p = \\exp(-0.76\\pi / \\sqrt{1 - 0.76^2}) = \\exp(-3.6736) = 0.0254$ (2.54 %). Released "
        "from $30^\\circ$, the first linear undershoot is only $0.76^\\circ$ ($0.75^\\circ$ in the "
        "nonlinear model). In the sagittal plane this dip is barely visible; in the frontal plane "
        "the inelastic stop ($e = 0$) truncates it completely at $0^\\circ$. Dropping $\\zeta$ to "
        "$0.15$ raises the free overshoot to $M_p = \\exp(-0.15\\pi / \\sqrt{1 - 0.15^2}) = 0.6209$ "
        "(62.1 %), while combining $\\zeta = 0.15$ with $e = 0.50$ makes the frontal arm rebound "
        "visibly above $0^\\circ$ without modifying the literature identification targets.",
    ),
]

EQ113_NEW = (
    r"\begin{aligned}"
    r"r_{sag}(t) &= A_{sag}\sin(2\pi f_{sag} t), \qquad \dot r_{\max,p} = 2\pi f_p |A_p| \\ "
    r"r_{fro}(t) &= A_{fro}\bigl(1 - \cos(2\pi f_{fro} t)\bigr) \in [0,\, 2A_{fro}]"
    r"\end{aligned}"
)

EQ113A_DERIV = [
    (
        "p",
        "In revision round 2 (ISS-175), the sagittal and frontal references carry independent "
        "frequencies $f_{sag}$ and $f_{fro}$ (both default to $0.25$ Hz). Because the two planar "
        "models are uncoupled, each joint tracks its own frequency; when $f_{sag} \\ne f_{fro}$, "
        "the transversal phase plot ($\\theta_{sag}$ against $\\theta_{fro}$) transforms from an "
        "ellipse into a Lissajous figure. Furthermore, when the user changes a reference frequency "
        "during a live real-time run at instant $t_0$ (ISS-173), evaluating $2\\pi f_{\\text{new}} t$ "
        "directly introduces a discontinuous phase jump "
        "$\\Delta\\phi = 2\\pi(f_{\\text{new}} - f_{\\text{old}})t_0$ and a large derivative torque "
        "spike. To enforce $C^0$ continuity across every live frequency edit, the stepper anchors the "
        "accumulated phase $\\phi_{\\text{base}}$ at the edit instant $t_0$:",
    ),
    (
        "m",
        r"\phi(t_0^-) = \phi_{\text{prev}} + 2\pi f_{\text{old}}(t_0 - t_{\text{prev}}),"
        r"\qquad \phi(t_0^+) = \phi_{\text{base}} + 2\pi f_{\text{new}}(t_0 - t_0) = \phi_{\text{base}}",
    ),
    (
        "p",
        "Setting $\\phi_{\\text{base}} = \\phi(t_0^-) \\bmod 2\\pi$ guarantees "
        "$\\phi(t_0^+) \\equiv \\phi(t_0^-) \\pmod{2\\pi}$ and hence $r(t_0^+) = r(t_0^-)$ identically:",
    ),
    (
        "eq",
        "1.13a",
        r"\begin{aligned}"
        r"\phi(t) &= \phi_{\text{base}} + 2\pi f_{\text{new}}(t - t_0) \\ "
        r"\phi_{\text{base}} &\leftarrow \bigl[\phi_{\text{prev}} + 2\pi f_{\text{old}}(t_0 - t_{\text{prev}})\bigr] \bmod 2\pi"
        r"\end{aligned}",
    ),
    (
        "p",
        "When the frequency is constant throughout a run, $t_0 = 0$ and $\\phi_{\\text{base}} = 0$, "
        "so Equation 1.13a reduces bit-for-bit to $2\\pi f t$ in Equation 1.13. For a live step in "
        "reference amplitude $A$, the one-sample derivative kick $K_d (\\Delta r / h)$ is suppressed "
        "by setting $e_{n-1} = e_n$ on the update sample (`FResetDeriv`), preserving the pure "
        "proportional step transient $K_p \\Delta r$.",
    ),
]

# --------------------------------------------------------------- Section 2.2

P221_R2_ADD = (
    "In revision round 2, ApplyBodyStop reads the restitution field `Restitution` ($e \\in [0, 0.95]$ "
    "in the UI, default $0$) to implement Equation 1.8a, and PlaneROMDeg provides a single shared "
    "source of truth for the AAOS shoulder ROM limits [14]: $-60^\\circ$ to $180^\\circ$ in the "
    "sagittal plane and $0^\\circ$ to $180^\\circ$ in the frontal plane (ISS-170, ISS-172)."
)

P222_R2_ADD = (
    "To let the user demonstrate clearly decaying passive oscillations without modifying the "
    "literature identification targets, DampingForZeta implements Equation 1.9a directly for any "
    "arm inertia $I_o$, stiffness $k$, and damping ratio $\\zeta$ (ISS-170). The main form binds "
    "it to three passive preset buttons on Tab 1: Low damp. demo ($\\zeta = 0.15$, current $k$, "
    "frontal $e = 0.50$), Codman pendulum ($k = 2.0$ N m/rad, $\\zeta = 0.15$, $e = 0.50$, a slower "
    "relaxed-arm pendulum demo), and Lit. default ($\\zeta = 0.76$, literature $k$, $e = 0$)."
)

P223_R2_ADD = (
    "Three additions support revision round 2 inside the tracking loop while keeping batch and "
    "real-time trajectories identical. First, ReferenceDegAtPhase separates waveform evaluation "
    "from the phase formula so TTrackStepper can evaluate Equation 1.13a after a live frequency "
    "edit. Second, TTrackStepper.Create and SimulateTracking accept an optional starting angle "
    "`AStartDeg` (default $0^\\circ$, clamped at `StopDeg` if negative in the frontal plane) so the "
    "PID transient from a non-zero initial posture is visible in both batch and real-time modes "
    "without a derivative kick at $t = 0$ (ISS-171). Third, UpdatePassive, UpdateReference, and "
    "UpdateGains push validated parameter edits into a running stepper with phase continuity and "
    "single-step derivative reset on amplitude steps (ISS-173). Furthermore, CheckRun was corrected "
    "so that the static holding-torque warning no longer clamps the linear spring term $k\\theta$ "
    "at $90^\\circ$ when a target exceeds the horizontal (ISS-172)."
)

P225_LIVE_R2 = (
    "Passive release angles (`edtRelSag`, `edtRelFro`, default $30^\\circ$), active start angles "
    "(`edtStartSag`, `edtStartFro`, default $0^\\circ$), and reference frequencies (`edtFreqSag`, "
    "`edtFreqFro`, default $0.25$ Hz) are now independent per plane so the user can combine, for "
    "example, a $-30^\\circ$ sagittal extension start with a $+45^\\circ$ frontal abduction start, "
    "or unequal frequencies in a single run (ISS-171, ISS-175). During either Start active or "
    "Start passive, ReadRelease and ReadStartAngle enforce the AAOS ROM limits through "
    "CheckRelease, and ApplyLiveParams updates $C$, $k$, $e$, $A$, $f$, and (when adaptation is "
    "off) $K_p$, $K_i$, $K_d$ whenever the user presses Enter, leaves an edit box (`OnExit`), "
    "clicks Apply live in the left control panel, or presses a passive preset button (ISS-173). "
    "Invalid edits are rejected without modal dialogs via ReadNumberSilent, logged as a WARNING "
    "with the simulation timestamp `[t = x.xxx s]`, and ignored so the real-time loop never stops. "
    "When gradient adaptation is enabled, the six PID gain boxes are locked read-only "
    "(`SetGainEditsLocked`), display the live adapted gains during the run, and revert cleanly to "
    "the pre-run baseline gains on Stop while recording the final adapted gains in the log."
)

P225_CYL_R2 = (
    "Per the class revision notes (ISS-174), the rectangular boxes of the 3D trunk in "
    "ArmView.DrawBody were replaced with closed elliptic cylinders drawn by "
    "TArmView.DrawEllipticCylinder: chest ($R_x = 15.0$ cm, $R_z = 9.0$ cm, height $36.0$ cm, "
    "$y \\in [6, 42]$ cm), abdomen ($13.0 \\times 8.0 \\times 26.0$ cm, $y \\in [-20, 6]$ cm), "
    "pelvis ($15.0 \\times 8.5 \\times 12.0$ cm, $y \\in [-32, -20]$ cm), and a closed circular "
    "neck cylinder ($R = 4.8$ cm, height $7.0$ cm, $y \\in [42, 49]$ cm). The head remains a scaled "
    "ellipsoid (`gluSphere` with radius $10.5$ cm scaled by $0.85, 1.0, 0.95$) and the resting "
    "right arm is unchanged. Because the chest lateral semi-axis at $z = 0$ stays $15.0$ cm while "
    "the left shoulder sits at $x = 21.0$ cm with an upper-arm radius of $4.7$ cm, the exact "
    "$21.0 - 15.0 - 4.7 = 1.3$ cm gap at $0^\\circ$ abduction is preserved. Each cylinder applies "
    "`glRotatef(90, 1, 0, 0)`, which maps the quadric $+z$ axis to world $-y$ (downward) with "
    "determinant $+1$. To satisfy counter-clockwise front-face winding when `GL_CULL_FACE` is "
    "enabled in See-through body mode, the side wall (`gluCylinder`) and bottom cap (`gluDisk` at "
    "$z = H$, normal $-y$) use `GLU_OUTSIDE`, whereas the top cap (`gluDisk` at $z = 0$, normal "
    "$+y$) switches temporarily to `GLU_INSIDE` before restoring `GLU_OUTSIDE`. `GL_NORMALIZE` "
    "re-normalises lighting normals after the non-uniform scale `(ARx, 1, ARz)`."
)

P226_R2 = (
    "TestShoulder.dpr compiles ShoulderModel.pas with Free Pascal (3.2.2) in Delphi mode and "
    "verifies it across fourteen cases (C1 to C14, Table 2.1), printing 69 `[PASS]` lines with "
    "zero failures. On Windows 32-bit, passing `-CfSSE2` matches the 64-bit IEEE-754 double "
    "rounding of the Linux `x86_64` CI runner bit-for-bit across all 111 baseline lines of C1 to "
    "C13 (without `-CfSSE2`, 80-bit x87 extended precision shifts the least significant $10^{-15}$ "
    "digit in C2, C3, C4, and C10). The output is compared against TestShoulder_output.txt with "
    "`diff -u --strip-trailing-cr`, and crosscheck.py then checks 23 selected quantities against an "
    "independent Python classic RK4 implementation (zero failures). For UI form integrity, all "
    "three `.dfm` files pass `checkdfm2.py`, a stricter schema and bounding-box validator "
    "(`checkdfm_strict.py`, checking 4,509+ property value types, unique `TabOrder`, and zero "
    "control overlap, added under ISS-176 after catching two missing `ShowHint = True` lines), "
    "and a Free Pascal `Classes.ObjectTextToBinary` round-trip check."
)

# --------------------------------------------------------------- Section 2.3 (New Trials)

P239_INTRO = (
    "To demonstrate why the default frontal release stops at $0^\\circ$ after $0.428$ s and how "
    "viscous damping, body-stop restitution, and joint stiffness govern free oscillation, I ran a "
    "passive release sweep from $30^\\circ$ ($6$ s, $h = 1$ ms) across "
    "$\\zeta \\in \\{0.10, 0.15, 0.20, 0.40, 0.76, 1.20\\}$ with the identified literature stiffness "
    "($k_{sag} = 17.4001$, $k_{fro} = 30.0001$ N m/rad) plus the relaxed Codman pendulum preset "
    "($k = 2.0$ N m/rad, $\\zeta = 0.15$, $C = 0.8237$ N m s/rad). Table 2.10 summarises the "
    "damping sweep, Table 2.11 varies the frontal restitution coefficient $e$ at $\\zeta = 0.15$, "
    "and Figure 2.16 plots the trajectories."
)

P239_BODY = (
    "Two physical facts stand out in Table 2.10 and Figure 2.16. First, in the sagittal plane "
    "(no body stop), reducing $\\zeta$ from $0.76$ to $0.10$ increases the first undershoot from "
    "$0.75^\\circ$ (2.5 %) to $21.81^\\circ$ (72.7 %) and lengthens the time inside the "
    "$\\pm 0.75^\\circ$ band from $0.466$ s to $4.794$ s, whereas overdamping ($\\zeta = 1.20$) "
    "eliminates oscillation completely and slows settling to $1.021$ s. Second, in the frontal "
    "plane with an inelastic stop ($e = 0$), lowering $\\zeta$ alone does not produce any "
    "oscillation: at $\\zeta = 0.10$ the arm simply hits the trunk earlier ($0.192$ s instead of "
    "$0.428$ s) and remains stuck at $0^\\circ$ with zero bounces. Rebound requires $e > 0$: "
    "at the Low damp. demo preset ($\\zeta = 0.15, e = 0.50$), the frontal arm bounces four times "
    "above $0.2^\\circ$ with peaks $9.26^\\circ, 2.87^\\circ, 0.89^\\circ$ (and a fourth peak of "
    "$0.28^\\circ$), settling at $1.149$ s. In Table 2.11, raising $e$ from $0.20$ to $0.80$ scales "
    "the first bounce linearly with $e$ ($3.70^\\circ$ to $14.82^\\circ$) and increases visible "
    "rebounds from 2 to 7. Finally, lowering joint stiffness in the Codman pendulum preset "
    "($k = 2.0$ N m/rad) lowers $\\omega_n$ from $8.829$ to $5.097$ rad/s (closer to the pure "
    "gravity value $\\sqrt{mgl/(2I_o)} = 4.719$ rad/s), stretching the damped period to $1.247$ s "
    "and extending settling to $4.535$ s (sagittal) and $1.991$ s (frontal) for a natural visual demo."
)

P2310_INTRO = (
    "When active tracking starts from rest at $0^\\circ$, both $r_{sag}(0) = 0^\\circ$ and "
    "$r_{fro}(0) = 0^\\circ$ start with zero initial error, hiding the closed-loop transient "
    "response. Table 2.12 and Figure 2.17 evaluate non-zero starting angles across both planes "
    "($8$ s, $0.25$ Hz, $h = 1$ ms) using the same `AStartDeg` path in SimulateTracking and "
    "TTrackStepper, together with four PID gain sets from fixed starts ($-30^\\circ$ sagittal, "
    "$+45^\\circ$ frontal)."
)

P2310_BODY = (
    "With default gains, the initial torque equals $\\tau(0) = (K_p + K_i h) e(0)$ with zero "
    "derivative kick (verified by test C14). Once the transient decays, the settled RMSE matches "
    "the $0^\\circ$-start baseline ($0.384^\\circ$ to $0.393^\\circ$ sagittal, $0.432^\\circ$ to "
    "$0.491^\\circ$ frontal), showing that the starting posture affects only the initial pull-in. "
    "In the sagittal plane ($K_d = 0.1$), the high integral gain ($K_i = 40$) produces a clear "
    "underdamped overshoot of roughly half the initial step ($14.32^\\circ$ from $-30^\\circ$, "
    "$45.08^\\circ$ from $90^\\circ$) that settles within $0.43$ to $0.73$ s. Removing derivative "
    "damping ($K_d = 0$) from $-30^\\circ$ amplifies overshoot from $14.32^\\circ$ to $22.19^\\circ$ "
    "and more than doubles $t_s$ ($0.426$ to $1.073$ s). In the frontal plane, the larger "
    "derivative gain ($K_d = 1.0$) keeps overshoot small ($1.48^\\circ$ to $3.96^\\circ$); from "
    "$20^\\circ$ and $45^\\circ$ the arm never touches the trunk (`0` contact steps), whereas "
    "from $90^\\circ$ the downward swing meets the body stop for `336` steps without ever going "
    "below $0^\\circ$. Note that unconstrained start errors of $45^\\circ$ to $90^\\circ$ command "
    "instantaneous start torques of $450$ to $904$ N m; in a physical actuator or human joint the "
    "torque-limit setting (`TauLimit`) clamps this peak."
)

P2311_INTRO = (
    "Revision round 2 replaces the ad-hoc $-170^\\circ$ to $170^\\circ$ input check with the AAOS "
    "normative shoulder ROM limits [14]: $-60^\\circ$ to $180^\\circ$ (sagittal) and $0^\\circ$ to "
    "$180^\\circ$ (frontal). Table 2.13 records passive releases across the full ROM at "
    "$\\zeta = 0.15$ (so `MeasureFreeResponse` captures all crossings cleanly), Table 2.14 tests "
    "large-amplitude active tracking at $0.25$ Hz, and Figure 2.18 displays both the large-angle "
    "free responses and the static holding-torque curve."
)

P2311_BODY = (
    "In Table 2.13, the nonlinear pendulum runs smoothly all the way to the vertical overhead "
    "posture ($180^\\circ$). At $180^\\circ$, $\\sin\\pi = 0$ so gravity exerts zero initial "
    "torque, yet the passive elastic torque $-k\\pi$ ($-54.66$ N m sagittal, $-94.25$ N m frontal) "
    "immediately pulls the arm downward. Because $\\sin\\theta < \\theta$ acts as a softening "
    "nonlinearity at large angles, the measured frequency decreases systematically from $7.373$ "
    "to $7.044$ rad/s ($-4.5$ %) in the sagittal plane and from $8.818$ to $8.520$ rad/s ($-3.4$ %) "
    "in the frontal plane as release grows from $30^\\circ$ to $180^\\circ$, and $t_0$ lengthens "
    "correspondingly ($0.238$ to $0.294$ s sagittal). In Table 2.14, tracking errors scale with "
    "amplitude because the peak reference velocity $\\dot r_{\\max} = 2\\pi f A$ increases; at "
    "sagittal $A = 60^\\circ$ the range touches the AAOS extension boundary ($-60^\\circ$) with "
    "RMSE $0.773^\\circ$, and larger symmetric sines ($90^\\circ, 120^\\circ$) trigger the "
    "extension ROM warning while completing cleanly. Comparing the last two columns of Table 2.14 "
    "reveals the significance of the CheckRun fix (ISS-172): the previous $90^\\circ$ clamp "
    "underestimated the required frontal holding torque at $180^\\circ$ ($A = 90^\\circ$) as "
    "$59.12$ N m instead of the exact $94.25$ N m (a $35.13$ N m shortfall), matching the actual "
    "simulated peak torque of $96.35$ N m."
)

P2312_INTRO = (
    "To verify live parameter edits reproducibly outside manual timing jitter, I ran both "
    "TTrackStepper instances synchronously for $16$ s ($h = 1$ ms) starting from the default "
    "active state ($0^\\circ$, $f = 0.25$ Hz, $A_{sag} = 30^\\circ$, $A_{fro} = 10^\\circ$, default "
    "gains, literature $C$ and $k$) and applied four live updates matching the `ApplyLiveParams` "
    "path of `Unit1.pas`. Table 2.15 logs each edit timestamp, the segment RMSE (whole segment "
    "and steady portion omitting the first $0.5$ s transient), and the peak torque; Figure 2.19 "
    "shows the full $16$ s waveforms."
)

P2312_BODY = (
    "At $t = 3.5$ s, doubling $f_{sag}$ to $0.50$ Hz and quadrupling $f_{fro}$ to $1.00$ Hz "
    "produces zero discontinuity in either reference: a naive $2\\pi f_{\\text{new}} t$ formula "
    "would have jumped $r_{sag}$ by $8.79^\\circ$ instantaneously, whereas Equation 1.13a kept "
    "$\\tau_{sag}$ moving smoothly from $-7.03$ to $-7.01$ N m. Steady sagittal RMSE rose from "
    "$0.351^\\circ$ to $0.658^\\circ$ because of the higher speed. At $t = 6.5$ s, stepping the "
    "amplitudes to $45^\\circ$ and $20^\\circ$ instantaneously shifted $r_{sag}$ from "
    "$21.21^\\circ$ to $31.82^\\circ$; without `FResetDeriv`, the backward-difference derivative "
    "term would have fired a $1060.66$ N m impulse spike, whereas the guarded stepper peaked at "
    "$108.98$ N m (pure proportional step pull) and settled onto the larger trajectory inside one "
    "half-second. Raising $K_p$ live from $10$ to $25$ at $t = 9.5$ s cut steady RMSE immediately "
    "from $0.976^\\circ$ to $0.569^\\circ$ (sagittal) and from $1.063^\\circ$ to $0.469^\\circ$ "
    "(frontal), restoring both planes below the $0.75^\\circ$ criterion. Finally, switching $C$ "
    "live to the low-damping preset ($\\zeta = 0.15$) at $t = 12.5$ s reduced resistive viscous "
    "torque, lowering steady RMSE further to $0.465^\\circ$ (sagittal) and $0.209^\\circ$ "
    "(frontal) and reducing peak torques from $23.49$ to $18.19$ N m and from $31.50$ to "
    "$21.85$ N m, with a brief lightly damped ripple visible only during the first $0.3$ s."
)

P2313_INTRO = (
    "Following the class revision note (ISS-175), I held the sagittal frequency fixed at "
    "$f_{sag} = 0.25$ Hz ($A_{sag} = 30^\\circ$) and swept the frontal frequency across "
    "$f_{fro} \\in \\{0.10, 0.25, 0.50, 0.75, 1.00\\}$ Hz ($A_{fro} = 10^\\circ$) using the "
    "default PID gains. Both $8$ s (directly comparable to Table 2.6) and $20$ s windows were "
    "evaluated; $20$ s equals the least common multiple of the $4$ s sagittal period and the "
    "$10$ s frontal period at $0.10$ Hz, so every rational frequency ratio closes completely. "
    "Table 2.16 lists the metrics and Figure 2.20 shows four transversal phase plots."
)

P2313_BODY = (
    "Table 2.16 confirms complete mathematical decoupling between the two planes: across every "
    "frontal frequency from $0.10$ to $1.00$ Hz, the sagittal RMSE remains strictly invariant at "
    "$0.4005^\\circ$ over $8$ s ($0.3986^\\circ$ over $20$ s) with $t_s = 0.089$ s, while the "
    "frontal RMSE reproduces its exact single-plane frequency sweep from Table 2.6 ($0.3965^\\circ$ "
    "to $0.5713^\\circ$). No cross-axis inertial, Coriolis, or muscular coupling exists in the "
    "two independent single-pendulum equations. Geometrically, however, the combined 3D arm "
    "motion changes markedly in Figure 2.20: at $f_{fro} = 0.25$ Hz ($1:1$), the target traces a "
    "single ellipse centred on $\\theta_{fro} = 10^\\circ, \\theta_{sag} = 0^\\circ$; at "
    "$0.10$ Hz ($5:2$), it closes into a multi-crossing $5:2$ Lissajous knot; at $0.50$ Hz ($1:2$), "
    "because $\\cos(2\\pi \\cdot 0.5 t) = 1 - 2\\sin^2(2\\pi \\cdot 0.25 t)$, the target collapses "
    "onto the parabolic branch $\\theta_{fro} = 20(\\theta_{sag}/30)^2$; and at $1.00$ Hz ($1:4$), "
    "it traces a four-lobe Chebyshev polynomial curve. Small phase lags of the closed-loop PID "
    "open the realized parabolic and four-lobe traces slightly around the reference curve, keeping "
    "every case inside the $0.75^\\circ$ RMSE bound."
)

# --------------------------------------------------------------- Section 2.4 & Chapter III

P24_R2_ADD = (
    "The round-2 trials expose three additional modelling insights that matter during live "
    "demonstration. First, the fast passive stopping of the default frontal release ($0.428$ s) "
    "is not a numerical error but a direct consequence of using small-perturbation impedance "
    "literature values for a large-angle release: Zhang et al. [6] measured $k \\approx 30$ "
    "N m/rad using pseudorandom binary sequence perturbations of only $3.4^\\circ$ peak-to-peak, "
    "which capture local short-range joint stiffness and intrinsic damping ($\\zeta = 0.76$ [8]) "
    "rather than the low mid-range stiffness of a fully relaxed $30^\\circ$ Codman pendulum "
    "swing. Even a zero-stiffness gravity pendulum of length $0.6609$ m drops from $30^\\circ$ to "
    "$0^\\circ$ in $0.339$ s. Keeping the literature values as the reproducible default while "
    "offering the Low damp. demo ($\\zeta = 0.15, e = 0.50$) and Codman pendulum ($k = 2.0$ "
    "N m/rad, $\\zeta = 0.15, e = 0.50$) presets separates identification fidelity from visual "
    "oscillation clarity. Second, both Start active and Start passive execute on the exact same "
    "1:1 wall-clock time base ($h = 1$ ms); active tracking looks calmer only because the forced "
    "reference period ($4.0$ s at $0.25$ Hz) is roughly five times slower than the natural "
    "passive period ($0.72$ to $0.86$ s), while the proportional gain $K_p = 10$ N m/deg "
    "($573.0$ N m/rad) is $19.1$ times stiffer than $k_{fro} = 30.0$ N m/rad and dominates joint "
    "stiffness during tracking. Third, the independent-plane assumption produces exact Lissajous "
    "figures without Coriolis or gyroscopic coupling, and above $90^\\circ$ the fixed-shoulder "
    "pendulum remains mathematically well-posed even though real anatomical elevation to "
    "$180^\\circ$ [14] recruits scapulothoracic upward rotation that shifts the instantaneous "
    "joint centre; likewise, the large start-angle torques ($301$ to $904$ N m without saturation) "
    "underline why physiological torque limits must be considered whenever large step errors "
    "occur."
)

P3_3_R2 = (
    "The Delphi 13 program integrates all four problems into one window with a left-column "
    "OpenGL arm whose trunk is constructed from closed elliptic cylinders (verified "
    "counter-clockwise cap winding for back-face culling), a $1.3$ cm resting gap at $0^\\circ$ "
    "abduction, and a see-through body option. Round-2 additions provide elastic body-stop "
    "restitution $e$, Low damp. demo and Codman pendulum presets alongside the untouched "
    "literature defaults, per-plane passive release and active start angles bounded by the AAOS "
    "normative shoulder ROM [14] ($-60^\\circ$ to $180^\\circ$ sagittal, $0^\\circ$ to $180^\\circ$ "
    "frontal), independent sagittal and frontal reference frequencies producing closed Lissajous "
    "transversal plots, and phase-continuous live parameter editing with timestamped non-modal "
    "logging and read-only gain locking during adaptation. Fourteen Free Pascal regression cases "
    "(69 PASS checks, zero failures, matched to Linux `x86_64` via `-CfSSE2`), 23 independent "
    "Python RK4 cross-checks, and strict DFM schema plus RTL binary round-trip validation confirm "
    "that every batch and real-time result is numerically consistent and reproducible."
)

# --------------------------------------------------------------- Tables (all rendered at 11-12 pt!)

# Table 2.1 row C14
T21_ROW_C14 = [
    "C14",
    "Round 2: restitution rebound (e = 0.5, zeta = 0.15), AAOS ROM bounds, active start angles (-30, 45 deg, batch = stepper), live continuous-phase edits, unequal frequencies",
    "Rebound peak 9.26 deg (6 rebounds with omega > 0.1 deg/s, 4 peaks >= 0.2 deg, min 0 deg); start diff 0; phase jump 0; no deriv. spike; RMSE_fro(0.5 Hz) = 0.5538 deg",
]

# Table 2.10: Passive damping ratio sweep + Codman preset (release 30 deg, 6 s, h = 1 ms)
T210_HEADERS = ["Plane / Mode", "k (N m/rad)", "zeta (-)", "C (N m s/rad)", "t to 0 (s)", "t_s band (s)", "Cross / Bnc", "Peak 1 (deg)"]
T210_WIDTHS = [1760, 1020, 820, 1180, 960, 1040, 1020, 1216]  # sum = 9016
T210_ROWS = [
    ["Sagittal (free)", "17.40", "0.10", "0.7959", "0.229", "4.794", "14 cross.", "-21.81"],
    ["Sagittal (demo)", "17.40", "0.15", "1.1938", "0.238", "3.126", "14 cross.", "-18.55"],
    ["Sagittal (free)", "17.40", "0.20", "1.5918", "0.247", "2.304", "14 cross.", "-15.72"],
    ["Sagittal (free)", "17.40", "0.40", "3.1835", "0.296", "1.123", "13 cross.", "-7.55"],
    ["Sagittal (lit.)", "17.40", "0.76", "6.0487", "0.512", "0.466", "9 cross.", "-0.75"],
    ["Sagittal (over.)", "17.40", "1.20", "9.5506", "none", "1.021", "0 cross.", "0.00"],
    ["Sag. Codman", "2.00", "0.15", "0.8237", "0.347", "4.535", "10 cross.", "-18.47"],
    ["Frontal (e = 0)", "30.00", "0.10", "0.9513", "0.192", "0.188", "0 bnc.", "0.00"],
    ["Frontal (e = 0)", "30.00", "0.15", "1.4269", "0.199", "0.195", "0 bnc.", "0.00"],
    ["Frontal (e = 0)", "30.00", "0.40", "3.8052", "0.247", "0.240", "0 bnc.", "0.00"],
    ["Frontal (lit., e=0)", "30.00", "0.76", "7.2298", "0.428", "0.389", "0 bnc.", "0.00"],
    ["Frontal (e = 0.5)", "30.00", "0.10", "0.9513", "0.192", "1.196", "4 bnc.", "+10.89"],
    ["Frontal (demo)", "30.00", "0.15", "1.4269", "0.199", "1.149", "4 bnc.", "+9.26"],
    ["Frontal (e = 0.5)", "30.00", "0.20", "1.9026", "0.206", "0.878", "3 bnc.", "+7.87"],
    ["Frontal (e = 0.5)", "30.00", "0.40", "3.8052", "0.247", "0.589", "2 bnc.", "+3.77"],
    ["Frontal (e = 0.5)", "30.00", "0.76", "7.2298", "0.428", "0.389", "1 bnc.", "+0.37"],
    ["Fro. Codman", "2.00", "0.15", "0.8237", "0.347", "1.991", "4 bnc.", "+9.21"],
]

# Table 2.11: Frontal body-stop restitution sweep (zeta = 0.15, k = 30.00, C = 1.4269)
T211_HEADERS = ["Restitution e (-)", "Bounces >= 0.2 deg", "Peak 1 (deg)", "Peak 2 (deg)", "Peak 3 (deg)", "t_s band (s)", "Contacts"]
T211_WIDTHS = [1420, 1520, 1240, 1240, 1240, 1240, 1116]  # sum = 9016
T211_ROWS = [
    ["0.00 (inelastic)", "0", "0.00", "0.00", "0.00", "0.195", "1"],
    ["0.20", "2", "3.70", "0.46", "0.06", "0.530", "17"],
    ["0.40", "3", "7.41", "1.83", "0.46", "0.862", "17"],
    ["0.50 (demo)", "4", "9.26", "2.87", "0.89", "1.149", "17"],
    ["0.60", "5", "11.11", "4.13", "1.54", "1.211", "17"],
    ["0.80", "7", "14.82", "7.34", "3.64", "1.872", "17"],
]

# Table 2.12: Active start angles & PID gain transients (8 s, 0.25 Hz, h = 1 ms)
T212_HEADERS = ["Plane / Set", "Start (deg)", "Kp, Ki, Kd", "tau(0) (Nm)", "Overshoot (deg)", "t_s (s)", "RMSE (deg)", "RMSE set.", "Contacts"]
T212_WIDTHS = [1296, 780, 1180, 1020, 1180, 760, 920, 880, 1000]  # sum = 9016
T212_ROWS = [
    ["Sag. default", "-60", "10, 40, 0.1", "602.4", "29.15", "0.526", "4.294", "0.385", "0"],
    ["Sag. default", "-30", "10, 40, 0.1", "301.2", "14.32", "0.426", "2.180", "0.384", "0"],
    ["Sag. baseline", "0", "10, 40, 0.1", "0.0", "0.00", "0.089", "0.400", "0.389", "0"],
    ["Sag. default", "+45", "10, 40, 0.1", "-451.8", "22.82", "0.556", "3.211", "0.393", "0"],
    ["Sag. default", "+90", "10, 40, 0.1", "-903.6", "45.08", "0.727", "6.400", "0.393", "0"],
    ["Fro. baseline", "0", "10, 5, 1.0", "0.0", "0.00", "2.168", "0.537", "0.474", "0"],
    ["Fro. default", "+20", "10, 5, 1.0", "-200.1", "1.48", "5.915", "1.817", "0.491", "0"],
    ["Fro. default", "+45", "10, 5, 1.0", "-450.2", "2.23", "6.074", "3.879", "0.468", "0"],
    ["Fro. default", "+90", "10, 5, 1.0", "-900.5", "3.96", "6.255", "7.659", "0.432", "336"],
    ["Sag. low gain", "-30", "2, 5, 0.05", "60.2", "6.54", "none", "3.839", "n/a", "0"],
    ["Sag. Kd = 0", "-30", "10, 40, 0", "301.2", "22.19", "1.073", "3.036", "0.403", "0"],
    ["Sag. high Kp", "-30", "30, 40, 0.1", "901.2", "17.70", "0.355", "1.861", "0.264", "0"],
    ["Fro. low gain", "+45", "2, 2, 0.05", "-90.1", "4.37", "none", "4.472", "n/a", "342"],
    ["Fro. Kd = 0", "+45", "15, 20, 0", "-675.9", "1.59", "1.395", "2.338", "0.303", "297"],
    ["Fro. high Kp", "+45", "30, 5, 1.0", "-1350.2", "0.61", "0.111", "2.400", "0.349", "80"],
]

# Table 2.13: Passive AAOS ROM releases (zeta = 0.15, 6 s; frontal stop e = 0.5)
T213_HEADERS = ["Plane", "Release (deg)", "t to 0 (s)", "t_s (s)", "Peak 1 (deg)", "Meas. wn (rad/s)", "Meas. zeta (-)", "Note"]
T213_WIDTHS = [900, 960, 880, 840, 1020, 1320, 1216, 1880]  # sum = 9016
T213_ROWS = [
    ["Sagittal", "-60", "0.243", "3.936", "+36.65", "7.336", "0.152", "AAOS ext. limit"],
    ["Sagittal", "-30", "0.238", "3.126", "+18.55", "7.373", "0.150", "symmetric"],
    ["Sagittal", "+30", "0.238", "3.126", "-18.55", "7.373", "0.150", "default release"],
    ["Sagittal", "+60", "0.243", "3.936", "-36.65", "7.336", "0.152", "moderate angle"],
    ["Sagittal", "+90", "0.252", "4.027", "-53.90", "7.277", "0.154", "horizontal"],
    ["Sagittal", "+120", "0.264", "4.444", "-69.98", "7.206", "0.157", "past horizontal"],
    ["Sagittal", "+150", "0.278", "4.499", "-84.74", "7.126", "0.160", "past horizontal"],
    ["Sagittal", "+180", "0.294", "4.880", "-98.23", "7.044", "0.163", "AAOS flex. limit"],
    ["Frontal", "+30", "0.199", "1.149", "+9.26", "8.818", "0.150", "4 bounces"],
    ["Frontal", "+90", "0.207", "1.495", "+27.01", "8.736", "0.153", "5 bounces"],
    ["Frontal", "+120", "0.213", "1.551", "+35.26", "8.672", "0.155", "5 bounces"],
    ["Frontal", "+150", "0.220", "1.580", "+43.01", "8.599", "0.157", "5 bounces"],
    ["Frontal", "+180", "0.228", "1.602", "+50.20", "8.520", "0.160", "AAOS abd. limit"],
]

# Table 2.14: Large-ROM active tracking & CheckRun static holding torque comparison
T214_HEADERS = ["Plane", "A (deg)", "Range (deg)", "RMSE (deg)", "t_s (s)", "max |tau| (Nm)", "Exact static (Nm)", "Old 90 deg clamp"]
T214_WIDTHS = [980, 820, 1260, 1020, 860, 1260, 1340, 1476]  # sum = 9016
T214_ROWS = [
    ["Sagittal", "30", "-30 to +30", "0.4005", "0.089", "15.26", "15.11", "15.11"],
    ["Sagittal", "60", "-60 to +60", "0.7732", "none", "29.23", "28.61", "28.61"],
    ["Sagittal", "90", "-90 to +90", "1.0990", "none", "43.35", "39.33", "39.33"],
    ["Sagittal", "120", "-120 to +120", "1.3723", "none", "57.80", "46.83", "39.33"],
    ["Frontal", "10", "0 to +20", "0.5368", "2.168", "14.15", "14.57", "14.57"],
    ["Frontal", "45", "0 to +90", "2.2358", "none", "58.36", "59.12", "59.12"],
    ["Frontal", "60", "0 to +120", "2.8179", "none", "73.18", "73.22", "59.12"],
    ["Frontal", "90", "0 to +180", "3.7307", "none", "96.35", "94.25", "59.12"],
]

# Table 2.15: Deterministic 16 s live parameter edit sequence
T215_HEADERS = ["Window (s)", "Live edit at window start", "Sag. RMSE (steady)", "Fro. RMSE (steady)", "max |tau| sag / fro (N m)", "Spike prevented"]
T215_WIDTHS = [1180, 2320, 1420, 1420, 1420, 1256]  # sum = 9016
T215_ROWS = [
    ["0.0 to 3.5", "Baseline: f = 0.25/0.25 Hz, A = 30/10 deg, Kp = 10/10", "0.389 (0.351)", "0.588 (0.633)", "15.26 / 14.00", "none (start)"],
    ["3.5 to 6.5", "f_sag: 0.25 to 0.50 Hz, f_fro: 0.25 to 1.00 Hz", "0.723 (0.658)", "0.512 (0.509)", "15.92 / 21.17", "8.79 deg jump"],
    ["6.5 to 9.5", "A_sag: 30 to 45 deg, A_fro: 10 to 20 deg", "1.587 (0.976)", "1.071 (1.063)", "108.98 / 30.75", "1060.7 N m kick"],
    ["9.5 to 12.5", "Kp_sag: 10 to 25, Kp_fro: 10 to 25 N m/deg", "0.615 (0.569)", "0.487 (0.469)", "23.49 / 31.50", "smooth gain step"],
    ["12.5 to 16.0", "C_sag to 1.194, C_fro to 1.427 (zeta = 0.15, e = 0.5)", "0.464 (0.465)", "0.215 (0.209)", "18.19 / 21.85", "no restart"],
]

# Table 2.16: Unequal frequencies (f_sag = 0.25 Hz fixed)
T216_HEADERS = ["f_sag (Hz)", "f_fro (Hz)", "Ratio sag:fro", "RMSE sag 8s", "RMSE fro 8s", "t_s fro 8s (s)", "max |tau| fro", "RMSE sag 20s", "RMSE fro 20s"]
T216_WIDTHS = [940, 940, 1080, 1020, 1020, 1020, 1020, 988, 988]  # sum = 9016
T216_ROWS = [
    ["0.25", "0.10", "5 : 2", "0.4005", "0.3965", "0.000", "14.25", "0.3986", "0.4117"],
    ["0.25", "0.25", "1 : 1 (ellipse)", "0.4005", "0.5368", "2.168", "14.15", "0.3986", "0.5035"],
    ["0.25", "0.50", "1 : 2 (parab.)", "0.4005", "0.5538", "4.912", "14.30", "0.3986", "0.5165"],
    ["0.25", "0.75", "1 : 3", "0.4005", "0.5574", "4.614", "14.71", "0.3986", "0.5192"],
    ["0.25", "1.00", "1 : 4 (4-lobe)", "0.4005", "0.5713", "5.437", "15.50", "0.3986", "0.5338"],
]

# Reference [14] (IEEE style, AAOS 1965)
REF14 = (
    '[14] American Academy of Orthopaedic Surgeons, *Joint Motion: Method of Measuring and '
    'Recording*. Chicago, IL, USA: American Academy of Orthopaedic Surgeons, 1965.'
)

# REVISION page (Title MUST be "REVISION", matching other assignments!)
REV_INTRO = (
    "This table records the revisions applied to the Final Project (Shoulder Joint Movement Model "
    "Simulation) in response to the course lecturer notes (2026-12-06), the class revision notes "
    "(2026-12-07), and live program testing (2026-12-07 to 2026-12-08)."
)

REV_HEADERS = ["Source", "Revision Note", "Summary of Changes", "Location / Issue"]
REV_WIDTHS = [1520, 2000, 3896, 1600]  # sum = 9016
REV_ROWS = [
    [
        "Lecturer notes (2026-12-06)",
        "0 deg abduction must clear trunk (negative = body contact); see-through trunk; flush-right equations and exam-style derivation",
        "Added rigid frontal stop at 0 deg, shifted frontal reference to A(1 - cos 2 pi f t), 1.3 cm gap, See-through body mode, 3-column equation tables, and step-by-step Sec. 1.3 derivation.",
        "Sec. 1.3, 1.6, 2.2, 2.3; ISS-116",
    ],
    [
        "Student test (2026-12-07)",
        "Passive swing should visibly oscillate and decay, especially in the frontal plane, without altering literature targets",
        "Added restitution e in ApplyBodyStop (Eq. 1.8a), DampingForZeta (Eq. 1.9a), Low damp. demo (zeta = 0.15, e = 0.5), Codman pendulum (k = 2.0, zeta = 0.15, e = 0.5), and Lit. default presets. Added damping and restitution trials.",
        "Sec. 1.3, 1.4, 2.2.2, 2.3.9; Tables 2.10, 2.11; Fig. 2.16; ISS-170",
    ],
    [
        "Student test (2026-12-07)",
        "Start angle for active mode so the PID transient is visible; frontal non-negative; batch equals real-time",
        "Added optional AStartDeg to TTrackStepper.Create and SimulateTracking (zero derivative kick at t = 0) and split per-plane edtStartSag/edtStartFro plus edtRelSag/edtRelFro. Added start-angle and gain trials.",
        "Sec. 2.2.3, 2.2.5, 2.3.10; Table 2.12; Fig. 2.17; ISS-171",
    ],
    [
        "Student test (2026-12-07)",
        "Release and start angle limits matched to shoulder ROM (not 90 deg) with accurate > 90 deg message",
        "Verified AAOS (1965) ROM [14] (-60 to 180 deg sagittal, 0 to 180 deg frontal) via PlaneROMDeg; updated > 90 deg explanation; fixed CheckRun spring-torque clamp bug (35.1 N m shortfall at 180 deg). Added ROM trials.",
        "Sec. 1.3, 2.2.1, 2.3.11; Tables 2.13, 2.14; Fig. 2.18; Ref. [14]; ISS-172",
    ],
    [
        "Student test (2026-12-07)",
        "Edit C, k, e, PID gains, amplitude, and frequency live during real-time runs with logging and validation",
        "Added UpdatePassive, UpdateReference (phase anchor Eq. 1.13a + FResetDeriv), UpdateGains, Apply live button, Enter/OnExit triggers, non-modal timestamped logging, and read-only gain lock during adaptation. Added 16 s trial.",
        "Sec. 1.6, 2.2.3, 2.2.5, 2.3.12; Table 2.15; Fig. 2.19; ISS-173",
    ],
    [
        "Class revision (2026-12-07)",
        "3D body built from closed cylinders keeping 1.3 cm gap and see-through mode",
        "Replaced trunk boxes with closed elliptic cylinders (TArmView.DrawEllipticCylinder) capped with gluDisk (GLU_INSIDE top cap, GLU_OUTSIDE bottom cap for GL_CULL_FACE) for chest, abdomen, pelvis, and neck.",
        "Sec. 2.2.5; ArmView.pas; Fig. 2.4; ISS-174",
    ],
    [
        "Class revision (2026-12-07)",
        "Trial with different sagittal and frontal frequencies (Lissajous phase plot)",
        "Split edtFreq into edtFreqSag and edtFreqFro (Eq. 1.13), updated peak speed readout and btnUseAdaptedClick, and added f_sag = 0.25 Hz vs f_fro = 0.10 to 1.00 Hz trials proving plane decoupling.",
        "Sec. 1.6, 2.2.5, 2.3.13; Table 2.16; Fig. 2.20; ISS-175",
    ],
    [
        "Build check and report format (2026-12-08)",
        "DFM loading error guard, cover attendance box, Revision page, 11-12 pt table fonts",
        "Fixed two malformed ShowHint lines and a 2 px button overlap in Unit1.dfm; added checkdfm_strict.py and RTL ObjectTextToBinary round-trip check; added blank top-right cover attendance box and this REVISION page.",
        "Cover, REVISION page, Unit1.dfm, Sec. 2.2.6; ISS-176",
    ],
]

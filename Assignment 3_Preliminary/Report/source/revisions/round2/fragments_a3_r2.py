"""Pandoc Markdown fragments (prose and OMML equations) for Assignment 3 round 2.

Every block is tagged with ``@@K:<key>@@`` so ``patch_a3_r2.py`` extracts native
OOXML paragraphs and OMML math produced by pandoc against the master A3 DOCX as
reference document. Strictly ASCII-clean prose (no em dash, no en dash, no
personal names of classmates or the lecturer). Existing equation numbers
(1.1 to 1.17 and 2.1 to 2.15) remain untouched; all added intermediate steps
are unnumbered exam-style derivation lines.
"""

FRAGMENTS = {
    # ------------------------------------------------------------------ 2.2.1
    "d221_laplace_intro": r"""
Apply the unilateral Laplace transform to Equation 1.1 and Equation 1.2 under zero initial conditions ($y(0) = 0$, $\dot{y}(0) = 0$, $x(0) = 0$). Using the standard differentiation property $\mathcal{L}\{\dot{f}(t)\} = s F(s) - f(0) = s F(s)$ and $\mathcal{L}\{\ddot{f}(t)\} = s^2 F(s) - s f(0) - \dot{f}(0) = s^2 F(s)$, move every output term to the left side before collecting factors.

$$\mathcal{L}\{\ddot{y}\} + 0.5\,\mathcal{L}\{\dot{y}\} + \mathcal{L}\{y\} = \mathcal{L}\{x\}$$

$$s^2 Y(s) + 0.5 s Y(s) + Y(s) = X(s)$$

$$(s^2 + 0.5 s + 1)\,Y(s) = X(s)$$

Dividing by $(s^2 + 0.5 s + 1)\,X(s)$ yields the transfer function of plant 1 in Equation 2.1. Applying the same steps to plant 2, where the right side also contains $2\dot{x}(t)$:

$$\mathcal{L}\{\ddot{y}\} + 1.5\,\mathcal{L}\{\dot{y}\} + \mathcal{L}\{y\} = 2\,\mathcal{L}\{\dot{x}\} + \mathcal{L}\{x\}$$

$$(s^2 + 1.5 s + 1)\,Y(s) = (2s + 1)\,X(s)$$

Dividing gives Equation 2.2.
""",

    "d221_canon_check": r"""
To substitute into Equation 1.2 explicitly, differentiate the output equation $y = z + 2\dot{z}$ twice with respect to time (writing $z^{(3)}$ for the third derivative of $z$):

$$\dot{y} = \dot{z} + 2\ddot{z}, \qquad \ddot{y} = \ddot{z} + 2 z^{(3)}$$

Form the left side $\ddot{y} + 1.5\dot{y} + y$ and group the unshifted terms separately from the terms multiplied by $2$:

$$\ddot{y} + 1.5\dot{y} + y = \bigl(\ddot{z} + 2 z^{(3)}\bigr) + 1.5\bigl(\dot{z} + 2\ddot{z}\bigr) + \bigl(z + 2\dot{z}\bigr)$$

$$\ddot{y} + 1.5\dot{y} + y = (\ddot{z} + 1.5\dot{z} + z) + 2\frac{d}{dt}(\ddot{z} + 1.5\dot{z} + z)$$

Substituting $\ddot{z} + 1.5\dot{z} + z = x$ into both groups produces Equation 2.4 directly.
""",

    "d221_helpers_intro": r"""
For completeness, the default simulation settings (`DefaultSettings`), the acceleration selector (`PlantAccel`), and the storage-buffer helpers (`PrepareResponse`, `StoreSample`, `FinishResponse`) of `ZNModel.pas` are listed below with exact source line numbers.
""",

    # ------------------------------------------------------------------ 2.2.2
    "d222_step_deriv": r"""
For a unit step input $x(t) = u_s(t)$, the Laplace transform is $X(s) = 1/s$. Multiplying by $G_1(s)$ from Equation 2.1 gives the output transform:

$$Y(s) = \frac{1}{s(s^2 + 0.5 s + 1)} = \frac{A}{s} + \frac{Bs + C}{s^2 + 0.5 s + 1}$$

Clearing denominators gives $1 = A(s^2 + 0.5 s + 1) + (Bs + C)s = (A + B)s^2 + (0.5 A + C)s + A$. Matching coefficients of powers of $s$ yields:

$$A = 1, \qquad A + B = 0 \implies B = -1, \qquad 0.5 A + C = 0 \implies C = -0.5$$

Substitute $\zeta = 0.25$ and complete the square in the denominator, $s^2 + 0.5 s + 1 = (s + \zeta)^2 + (1 - \zeta^2) = (s + 0.25)^2 + \omega_d^2$, where $\omega_d = \sqrt{1 - 0.25^2} = \sqrt{15}/4 = 0.9682\;\text{rad/s}$. Rewrite the numerator $s + 0.5$ in terms of $(s + 0.25)$:

$$Y(s) = \frac{1}{s} - \frac{s + 0.5}{(s + 0.25)^2 + \omega_d^2} = \frac{1}{s} - \frac{s + \zeta}{(s + \zeta)^2 + \omega_d^2} - \frac{\zeta}{\omega_d}\cdot\frac{\omega_d}{(s + \zeta)^2 + \omega_d^2}$$

Taking the inverse Laplace transform of each term using $\mathcal{L}^{-1}\{1/s\} = 1$, $\mathcal{L}^{-1}\{(s+\zeta)/[(s+\zeta)^2+\omega_d^2]\} = e^{-\zeta t}\cos(\omega_d t)$, and $\mathcal{L}^{-1}\{\omega_d/[(s+\zeta)^2+\omega_d^2]\} = e^{-\zeta t}\sin(\omega_d t)$ yields Equation 2.5.
""",

    # ------------------------------------------------------------------ 2.2.3
    "d223_slope_deriv": r"""
Differentiate Equation 2.5 with respect to $t$ using the product rule:

$$\dot{y}(t) = \zeta e^{-\zeta t}\!\left(\cos\omega_d t + \frac{\zeta}{\omega_d}\sin\omega_d t\right) - e^{-\zeta t}\!\left(-\omega_d\sin\omega_d t + \zeta\cos\omega_d t\right)$$

The two $\zeta\cos(\omega_d t)$ terms cancel identically, and the remaining sine coefficients combine via $\zeta^2 + \omega_d^2 = \omega_n^2 = 1$:

$$\dot{y}(t) = e^{-\zeta t}\!\left(\frac{\zeta^2}{\omega_d} + \omega_d\right)\sin\omega_d t = e^{-\zeta t}\frac{\zeta^2 + \omega_d^2}{\omega_d}\sin\omega_d t = \frac{1}{\omega_d} e^{-\zeta t}\sin\omega_d t$$

This gives Equation 2.6, which equals the impulse response $g_1(t)$ of plant 1. To locate the inflection point $t_m$ where the slope $\dot{y}(t)$ reaches its maximum, differentiate Equation 2.6 once more and set $\ddot{y}(t_m) = 0$:

$$\ddot{y}(t) = \frac{1}{\omega_d}\Bigl(-\zeta e^{-\zeta t}\sin\omega_d t + \omega_d e^{-\zeta t}\cos\omega_d t\Bigr) = \frac{e^{-\zeta t}}{\omega_d}\bigl(\omega_d\cos\omega_d t - \zeta\sin\omega_d t\bigr)$$

Setting the bracket to zero gives $\tan(\omega_d t_m) = \omega_d / \zeta$. On a right triangle with adjacent leg $\zeta$, opposite leg $\omega_d = \sqrt{1 - \zeta^2}$, and hypotenuse $\sqrt{\zeta^2 + \omega_d^2} = 1$, the first positive angle satisfies $\cos(\omega_d t_m) = \zeta$ and $\sin(\omega_d t_m) = \omega_d$, leading directly to Equations 2.7 to 2.10.
""",

    "d223_p2_init": r"""
Evaluate the canonical state of plant 2 right after the unit step switches from $x(0^-) = 0$ to $x(0^+) = 1$ with $\dot{x}(0^+) = 0$ (for $t > 0$). Because a second-order integrator with bounded input has continuous $z$ and $\dot{z}$, we have $z(0^+) = 0$ and $\dot{z}(0^+) = 0$. From $\ddot{z} = -1.5\dot{z} - z + x$ and its time derivative $z^{(3)} = -1.5\ddot{z} - \dot{z} + \dot{x}$:

$$\ddot{z}(0^+) = -1.5(0) - 0 + 1 = 1$$

$$z^{(3)}(0^+) = -1.5\,\ddot{z}(0^+) - \dot{z}(0^+) + \dot{x}(0^+) = -1.5(1) - 0 + 0 = -1.5$$

Substituting these values into $\dot{y} = \dot{z} + 2\ddot{z}$ and $\ddot{y} = \ddot{z} + 2 z^{(3)}$ produces Equation 2.11.
""",

    "d223_delay_intro": r"""
The input dead time $\theta$ is implemented by the ring buffer `TDelayLine` in `ZNModel.pas`, which stores $N = \operatorname{round}(\theta / \Delta t)$ samples and returns the input placed $N$ steps earlier (zero before $t = N\Delta t$). When $\theta = 0$, $N = 0$ and `Push` passes the input through unchanged.
""",

    # ------------------------------------------------------------------ 2.2.4
    "d224_routh_deriv": r"""
Form the unity-feedback characteristic equation $1 + K_p G(s) = 0$ for each plant with zero dead time ($\theta = 0$):

$$1 + K_p\frac{1}{s^2 + 0.5 s + 1} = 0 \implies s^2 + 0.5 s + (1 + K_p) = 0$$

$$1 + K_p\frac{2s + 1}{s^2 + 1.5 s + 1} = 0 \implies s^2 + (1.5 + 2 K_p)s + (1 + K_p) = 0$$

These are the two polynomials of Equation 2.13. The Routh-Hurwitz first-column entries of a monic quadratic $s^2 + a_1 s + a_0$ are $[1,\; a_1,\; a_0]$. For plant 1 these are $[1,\; 0.5,\; 1 + K_p]$, and for plant 2 they are $[1,\; 1.5 + 2 K_p,\; 1 + K_p]$. Every entry is strictly positive for all $K_p > -1$, so neither loop can cross the imaginary axis. Comparing with $s^2 + 2\zeta_{\text{cl}}\omega_{\text{cl}} s + \omega_{\text{cl}}^2$ gives the closed-loop damping ratios:

$$\zeta_{\text{cl},1}(K_p) = \frac{0.25}{\sqrt{1 + K_p}}, \qquad \zeta_{\text{cl},2}(K_p) = \frac{1.5 + 2 K_p}{2\sqrt{1 + K_p}}$$

As $K_p$ grows, $\zeta_{\text{cl},1}$ decreases toward zero (oscillation persists longer, never diverges), whereas $\zeta_{\text{cl},2}$ grows roughly as $\sqrt{K_p}$ because the zero $2s+1$ injects damping into the $s$ term. In terms of frequency response, letting $\omega \to \infty$ gives:

$$\lim_{\omega\to\infty}\angle G_1(j\omega) = -180^\circ \quad (\text{relative degree } 2), \qquad \lim_{\omega\to\infty}\angle G_2(j\omega) = +90^\circ - 180^\circ = -90^\circ \quad (\text{relative degree } 1)$$

Neither plant reaches $-180^\circ$ at any finite $\omega$ without dead time. Adding $e^{-\theta s}$ adds the phase lag $-\omega\theta$, guaranteeing a finite phase-crossover frequency $\omega_u$ and ultimate period $P_u = 2\pi / \omega_u$ (denoted $T_u$ in some textbooks and class notes; this report writes $P_u$ to match the lecture slides [7] and notes $T_u$ alongside it in comparison tables).
""",

    "d224_pi_routh": r"""
The same algebraic test explains why the ZN PI controller destabilises plant 1. Substituting $C_{\text{PI}}(s) = K_p + K_i / s$ into $1 + C_{\text{PI}}(s) G_1(s) = 0$ without delay yields the cubic $s^3 + 0.5 s^2 + (1 + K_p)s + K_i = 0$. The Routh-Hurwitz first-column stability condition $b_1 = (a_1 a_2 - a_0 a_3)/a_1 > 0$ becomes:

$$0.5\,(1 + K_p) - K_i > 0 \iff K_i < 0.5\,(1 + K_p)$$

For Method 1 without delay ($R = 0.7115$, $L = 0.4559\;\text{s}$, $K_p = 2.7743$, $K_i = 1.8255$), $0.5(1 + K_p) = 1.8872$, leaving $b_1 = 0.1233$ and poles at $-0.0077 \pm 1.9408j$ (barely stable). At $\theta = 0.1\;\text{s}$, replacing $e^{-0.1s}$ by the first-order Pade approximation $(1 - 0.05s)/(1 + 0.05s)$ yields a quartic whose dominant conjugate poles cross strictly into the right half plane: $+0.0535 \pm 1.7767j$ for Method 1 PI ($K_p = 2.2753$, $K_i = 1.2278$) and $+0.0271 \pm 1.7747j$ for Method 2 PI ($K_p = 2.2723$, $K_i = 1.0542$). Conversely, for plant 2 with PID control, note the high-frequency magnitude asymptote arising from its relative degree of $1$:

$$\lim_{\omega\to\infty}\bigl|C_{\text{PID}}(j\omega)\,G_2(j\omega)\,e^{-j\omega\theta}\bigr| = \lim_{\omega\to\infty}\left|j\omega K_d \cdot \frac{2j\omega}{(j\omega)^2}\right| = 2 K_d$$

Because the dead time wraps the phase past $-180^\circ$ infinitely often at high frequency, maintaining high-frequency stability on plant 2 requires $2 K_d < 1$, that is, $K_d < 0.5\;\text{s}$. Both ZN rules satisfy this margin at $\theta = 0.1\;\text{s}$ ($K_d = 0.300\;\text{s}$ for Method 1, $K_d = 0.236\;\text{s}$ for Method 2), and Section 2.3.4 verifies that exceeding $K_d = 0.5\;\text{s}$ causes immediate high-frequency divergence.
""",

    "d224_tf_intro": r"""
The open-loop phase and magnitude functions `TransferPhase` and `TransferMagnitude` evaluate $\angle G(j\omega)$ and $|G(j\omega)|$ directly from Equations 1.3 and 1.4 without unwrapping discontinuities, and are called by `CriticalGainAnalytic`.
""",

    "d224_sim_ploop_intro": r"""
Once the bisection locates the simulated critical gain `KuSim`, `SimulatePLoop` runs the proportional closed loop for plotting and measures the oscillation period `PuSim` from linearly interpolated upward mean crossings in the second half of the run.
""",

    # ------------------------------------------------------------------ 2.2.5
    "p225_main_intro": r"""
In the main form each ZN tab follows the experiment of the lecture slides. The Plant 1 and Plant 2 buttons identify the plant, fill $R$ and $L$ (Method 1) or $K_u$ and $P_u$ (Method 2), compute the gains of the selected controller, and run the closed loop. All these values stay editable, so a new $R$, $L$, $K_u$, $P_u$, $K_p$, $K_i$, or $K_d$ can be typed and the closed loop rerun (which also lets the user test manual tuning or different values of $\Delta t$ and $\theta$ live during a demonstration). Below are the complete, untruncated routines from `Unit1.pas` for Method 1 (`ZN1Identify`, `ZN1Gains`, `btnZN1Plant1Click`), Method 2 (`ZN2Identify`, `ZN2Gains`, `btnZN2Plant1Click`, `btnZN2TestKuClick`), the shared closed-loop runner (`RunClosed`), and the global exception handler (`AppException`).
""",

    "p225_m2_intro": r"""
The Method 2 tab follows the same structure, adding `btnZN2TestKuClick` so the user can type any trial proportional gain $K_u$, run the proportional-only closed loop, visually check whether the oscillation decays, remains sustained, or grows, and read the measured ultimate period $P_u$ ($T_u$).
""",

    # ------------------------------------------------------------------ 2.3.2
    "p232_intro_fix": r"""
Table 2.1 collects the values found by both methods (with the ultimate period noted as $P_u$ ($T_u$) to match both the lecture slides [7] and standard class notation). Without dead time the program reproduces the analytic tangent of plant 1 to four digits ($R = 0.7115\;\text{s}^{-1}$, $L = 0.4559\;\text{s}$), and $T$ differs only in the fourth digit because the response has not fully settled after $30\;\text{s}$ ($K = 1.0005$). Plant 2 gives the slope $2$ at $t = 0$ predicted by Equation 2.11 and is rejected by Method 1. Neither plant has a critical gain without dead time. With $\theta = 0.1\;\text{s}$ the simulated critical gains (`5.0270` for plant 1 and `8.1218` for plant 2, aligned with the Free Pascal regression test) agree with Equations 2.14 and 2.15 within $0.5\%$, and the periods within $0.5\%$. The simulated $K_u$ values are slightly lower than the continuous analytic values primarily because holding the control input constant over each step (zero-order hold) introduces an additional effective delay of approximately $h/2 = 0.5\;\text{ms}$ (which alone reduces $K_u$ of plant 1 from $5.0495$ to $5.0247$; the $0.1\%$ quarter-window growth threshold then nudges the bisection root up to $5.0270$), as proved quantitatively in Section 2.3.4. The table of gains therefore uses the analytic values. Figure 2.10 shows the four reaction curves with their tangents and Figure 2.11 the oscillation at $K_p = K_u$. The impulse responses agree with the step responses: the peak of the impulse response of plant 1 is $0.7115$ at $t = 1.362\;\text{s}$ (exactly $R$ and $t_m$), and plant 2 starts at its peak $2$ (the initial slope $\dot{y}(0^+)$ of Equation 2.11).
""",

    # ------------------------------------------------------------------ 2.3.3
    "p233_summary_intro": r"""
To compare plant 1 and plant 2 directly on equal footing, Table 2.3 brings together the plant structural properties, identified ZN quantities ($R$, $L$, $T$, $K_u$, $P_u$ / $T_u$, $\omega_u$), baseline ZN PID gains, time-domain step metrics (including the oscillation peak count $N_{\text{pk}}$ above the $+2\%$ band and the decay ratio $d_2/d_1$), peak control effort $|u|_{\max}$, and continuous frequency-domain stability margins (phase margin PM and gain margin GM of $L(j\omega) = C(j\omega)G(j\omega)e^{-j\omega\theta}$). Figure 2.14 plots the corresponding open-loop Bode magnitude and phase curves for ZN Method 2 controllers on both plants. Extending the proportional-only simulation to $120\;\text{s}$ confirms that plant 1 P control eventually settles at $t_s = 30.80\;\text{s}$ (Method 1, $e_{ss} = 0.2834$, $9$ peaks) and $t_s = 30.81\;\text{s}$ (Method 2, $e_{ss} = 0.2837$, $9$ peaks), whereas plant 2 P control already settles within $2.87\;\text{s}$ to $3.19\;\text{s}$. Note also a minor delayed-derivative ripple on plant 2 Method 1 PID at $t = 0.41\;\text{s}$ ($y = 1.1456$ between two troughs at $1.1428$ and $1.1364$) caused by the transport-delay echo interacting with $K_d = 0.300\;\text{s}$ and the zero $2s+1$; excluding that tiny ripple leaves two main peaks ($1.7442$ at $0.26\;\text{s}$ and $1.1855$ at $0.49\;\text{s}$).
""",

    "p233_ku_bracket_intro": r"""
To verify the sustained-oscillation experiment of Method 2 directly (mirroring the graphical test where $K_p$ is raised until oscillations neither decay nor grow), Table 2.4 and Figure 2.15 bracket the simulated critical gain $K_{u,\text{sim}}$ over a $40\;\text{s}$ run at $\theta = 0.1\;\text{s}$ and $h = 1\;\text{ms}$. Below $K_{u,\text{sim}}$, the oscillation decays ($Q_4/Q_3 < 1$); exactly at $K_{u,\text{sim}}$, the peak-to-peak amplitude stays constant ($Q_4/Q_3 = 1.0010$, matching the $0.1\%$ bisection tolerance `C_GROWTH` in `ZNModel.pas`) with measured period $P_u = 2.5915\;\text{s}$ ($T_u$) for plant 1 and $0.3868\;\text{s}$ for plant 2; above $K_{u,\text{sim}}$, the amplitude diverges. Running at the continuous analytic $K_u$ produces slow growth ($Q_4/Q_3 = 1.0109$ for plant 1 and $1.4018$ for plant 2 across roughly $104$ fast cycles) precisely because the zero-order hold shifts the true discrete stability boundary down by $h/2$.
""",

    # ------------------------------------------------------------------ 2.3.4
    "p234_dt_intro": r"""
All round-2 parameter sweeps below were executed with the standalone Free Pascal driver `trial_a3.dpr` linked directly against the unmodified numerical unit `Program/ZNModel.pas` (`dt` up to $0.05\;\text{s}$, matching the exact UI bound `C_MAX_DT = 0.05` of `Unit1.pas` so every row can be reproduced live in the Delphi program). First, Table 2.5 extends the zero-dead-time ($\theta = 0$) integration-step sweep across two full decades, from $h = \Delta t = 0.5\;\text{ms}$ to $50\;\text{ms}$ ($9$ step sizes per plant). For both plants, the simulated "critical gain" tracks $K_u \approx 1/h$ to within $0.5\%$ ($K_u h = 1.0004$ to $1.0047$ for plant 1; $1.0000$ to $1.0001$ for plant 2). For plant 2 the oscillation period is always exactly $2h$ (a Nyquist-frequency sign flip at every step), confirming that $K_u$ at $\theta = 0$ is purely a sampling artefact rather than a physical plant property.
""",

    "p234_dt_theta01_intro": r"""
Second, Table 2.6 evaluates the effect of the time step $h = \Delta t$ when physical dead time is present ($\theta = 0.1\;\text{s}$), keeping the controller gains fixed at the continuous analytic Method 2 PID values ($K_p = 3.030$, $K_i = 2.343$, $K_d = 0.980$ for plant 1; $K_p = 4.897$, $K_i = 25.439$, $K_d = 0.236$ for plant 2). Two discrete mechanisms act simultaneously: the ring buffer `TDelayLine` quantises $\theta$ to $N = \operatorname{round}(\theta/h)$ steps ($\theta_q = N h$), and the zero-order hold adds an effective half-step phase delay $h/2$, yielding $\theta_{\text{eff}} = \theta_q + h/2$. The analytic prediction $K_{u,\text{ZOH}} = K_u(\theta_q + h/2)$ matches `Ku_sim` to within $0.11\%$ across all $9$ steps on plant 1 and within $0.4\%$ up to $h = 20\;\text{ms}$ on plant 2 (including the non-monotonic jump at $h = 15\;\text{ms}$, where $N = 7$ rounds the delay up to $0.105\;\text{s}$ giving $-10.9\%$ error, and at $h = 30\;\text{ms}$, where $N = 3$ rounds it down to $0.090\;\text{s}$ so $\theta_{\text{eff}} = 0.105\;\text{s}$ matches $h = 10\;\text{ms}$). Figure 2.16 contrasts both effects: plant 1 (slow, $P_u = 2.59\;\text{s}$) tolerates coarse steps with only a mild overshoot rise ($51.1\%$ to $54.5\%$ at $h = 50\;\text{ms}$), whereas plant 2 (fast, $P_u = 0.385\;\text{s}$) degrades severely once $h$ exceeds $P_u/20 \approx 19\;\text{ms}$, reaching $131.0\%$ overshoot and $9.30\;\text{s}$ settling time (a $9\times$ slowdown) at $h = 50\;\text{ms}$ ($P_u/h = 9.55$ steps).
""",

    "p234_theta_intro": r"""
Third, Table 2.7 and Figure 2.17 sweep the input dead time $\theta$ across seven values from $0.02\;\text{s}$ to $1.00\;\text{s}$ ($h = 1\;\text{ms}$, extended run $T_{\text{end}} = 60\;\text{s}$ so slow loops at large $\theta$ can finish settling; note that at $\theta = 0.10\;\text{s}$ plant 1 Method 1 PID yields $63.2\%$ overshoot and $21.52\;\text{s}$ settling at $60\;\text{s}$ versus $63.9\%$ and $21.66\;\text{s}$ at $30\;\text{s}$ because `SimulateClosedLoop` takes $y_{\infty}$ as the mean of the final $5\%$ of the run). As $\theta$ grows, $L = L_0 + \theta$ and the normalized dead-time ratio $L/T$ increase monotonically, $K_u$ falls sharply (nearly as $1/\theta$ for plant 2), and $P_u$ ($T_u$) lengthens. Two regime transitions stand out on plant 1: first, ZN Method 2 PI **becomes stable** for $\theta \ge 0.20\;\text{s}$ because $K_u$ drops and $P_u$ grows quickly enough to reduce $K_i = 0.54 K_u / P_u$, whereas Method 1 PI remains unstable across all seven values; second, at $\theta = 1.00\;\text{s}$ ($L/T = 1.036$), **Method 1 PID itself destabilises** on plant 1 ($\text{PM} = -16.5^\circ$), while Method 2 PID stays stable with zero overshoot ($\text{PM} = 100.1^\circ$). On plant 2, every PI and PID controller stays stable across the entire range, and overshoot falls smoothly with $\theta$ as the lowered gains give larger phase margins ($32^\circ$ to $114^\circ$).
""",

    "p234_tuning_intro": r"""
Fourth, Table 2.8 and Figure 2.18 compare the classic Ziegler-Nichols Method 1 and Method 2 PID settings against conservative ultimate-gain rules (detuned from Method 2 using $K_p = 0.33 K_u$ "some overshoot" and $K_p = 0.20 K_u$ "no overshoot", each with $T_i = 0.5 P_u$ and $T_d = P_u/3$ [2]) and two hand-tuned manual PID sets per plant at $\theta = 0.1\;\text{s}$, $h = 1\;\text{ms}$, $T_{\text{end}} = 30\;\text{s}$. Every row can be reproduced in the Delphi UI by typing $K_p$, $K_i$, and $K_d$ into the green editable fields and clicking Run closed loop. On plant 1, reducing $K_p$ and $K_i$ while raising derivative damping $K_d$ cuts overshoot fourfold (from $51.1\%$ to $12.9\%$ in Manual A and $0.0\%$ in Manual B), halves settling time (from $12.07\;\text{s}$ to $5.75\;\text{s}$), lowers IAE by $40\%$ ($1.273$ vs $2.121$), cuts oscillation peaks from $4$ to $1$ (or $0$), and lifts phase margin from $21.5^\circ$ to $53.3^\circ$ (or $71.5^\circ$). On plant 2, the classic ZN rule pushes $K_i$ to $25.4$ to $30.0\;\text{s}^{-1}$, inflating overshoot and actuator peaks; Manual A ($K_p = 1.80$, $K_i = 4.20$, $K_d = 0.08$) cuts overshoot from $60.8\%$ to $15.6\%$ and peak control effort from $7.47$ to $2.22$ ($\text{PM} = 59.7^\circ$, $\text{GM} = 13.6\;\text{dB}$), trading a moderate rise in settling time ($2.84\;\text{s}$ vs $1.01\;\text{s}$). Finally, the edge-case row for plant 2 tests $K_d = 0.55\;\text{s} > 0.5\;\text{s}$ while keeping Method 2 $K_p$ and $K_i$: because $2 K_d = 1.10 > 1$ ($\text{GM} = -0.8\;\text{dB}$), the loop diverges immediately ($|y| > 1000$, $|u|_{\max} = 19{,}120$), confirming the relative-degree-1 high-frequency stability bound derived in Section 2.2.4.
""",

    # ------------------------------------------------------------------ 2.4
    "p24_verdict": r"""
Directly answering the core comparison question, **plant 2 responds better overall to Ziegler-Nichols PID control than plant 1**, although with an explicit overshoot and actuator-effort trade-off. At $\theta = 0.1\;\text{s}$ (Tables 2.2 and 2.3), plant 2 is stable under all six ZN controllers (P, PI, and PID for both methods), rises $9\times$ to $10\times$ faster ($t_r = 0.058$ to $0.069\;\text{s}$ vs $0.606$ to $0.642\;\text{s}$), settles $12\times$ to $22\times$ faster ($t_s = 0.98$ to $1.01\;\text{s}$ vs $12.07$ to $21.66\;\text{s}$), achieves $7\times$ to $12\times$ smaller integral error ($\text{IAE} = 0.292$ to $0.320$ vs $2.121$ to $3.460$), and damps out in only $1$ peak above $2\%$ (Method 2, decay ratio $0.008$) or $3$ peaks including a minor delay-echo ripple (Method 1, decay ratio $0.196$). By contrast, **plant 1 exhibits sustained, lightly damped oscillation across every ZN controller**: P-only rings past $30\;\text{s}$ (settling at $30.8\;\text{s}$ with $9$ peaks, $d_2/d_1 = 0.66$, $\text{PM} = 10.8^\circ$), **PI oscillates with growing amplitude (unstable)** for both methods ($\text{PM} = -4.9^\circ$ and $-2.5^\circ$), and PID remains stable yet rings for $7$ peaks (Method 1, $t_s = 21.66\;\text{s}$, $\text{PM} = 12.8^\circ$) or $4$ peaks (Method 2, $t_s = 12.07\;\text{s}$, $\text{PM} = 21.5^\circ$). The single area where plant 1 beats plant 2 under raw ZN PID is **percentage overshoot** ($51.1\%$ vs $60.8\%$ for Method 2; $63.9\%$ vs $74.4\%$ for Method 1) and **peak controller output** ($|u|_{\max} = 3.27$ vs $7.47$ for Method 2). That apparent paradox (plant 2 having higher overshoot despite a healthier phase margin of $36.4^\circ$ vs $21.5^\circ$) occurs because plant 2's left-half-plane zero at $s = -0.5$ combines with the two PID zeros to amplify the initial rising transient, creating one tall initial spike that then decays almost immediately.
""",

    "p24_mechanisms": r"""
The physical reasons behind these differences trace directly to plant order, damping, relative degree, dead time, and phase margin (Figure 2.14). Although both plants are second order with $\omega_n = 1\;\text{rad/s}$, plant 1 is strictly proper with relative degree $2$ (two poles, no finite zero) and very light damping ($\zeta_1 = 0.25$), so its phase drops steeply toward $-180^\circ$ right around $\omega = 1\;\text{rad/s}$; adding $0.1\;\text{s}$ dead time yields a low crossover $\omega_u = 2.43\;\text{rad/s}$ and leaves almost no margin for the $-90^\circ$ low-frequency lag of integral action. Derivative action rescues stability on plant 1 by adding phase lead around $\omega_{gc} \approx 2.0\;\text{rad/s}$ and also yields a generous gain margin ($\text{GM} = 22.9$ to $23.8\;\text{dB}$) because $|G_1(j\omega)|$ rolls off as $1/\omega^2$ before the new phase crossover at $\omega_{pc} \approx 13.4$ to $13.9\;\text{rad/s}$. Plant 2 is much better damped ($\zeta_2 = 0.75$) and has relative degree $1$ (zero at $s = -0.5$), which adds up to $+90^\circ$ of phase lead and pushes the bare-plant crossover to $\omega_u = 16.32\;\text{rad/s}$, keeping $\text{PM} \ge 24.4^\circ$ even under PI control. Its structural trade-off is a tighter gain margin ($\text{GM} = 3.0$ to $5.0\;\text{dB}$ for PID) because $|C_{\text{PID}}(j\omega)G_2(j\omega)| \to 2 K_d$ at high frequency, capping allowable derivative gain at $K_d < 0.5\;\text{s}$ (Table 2.8, row 12).
""",

    "p24_sweeps_tuning": r"""
The extended parameter sweeps reinforce three practical lessons for digital PID control. First, the integration step $h = \Delta t$ governs both identification and closed-loop fidelity (Tables 2.5 and 2.6, Figure 2.16): at $\theta = 0$, $K_{u,\text{sim}}$ scales strictly as $1/h$; at $\theta = 0.1\;\text{s}$, the combination of buffer rounding $\theta_q = \operatorname{round}(\theta/h)\,h$ and zero-order hold half-step delay $h/2$ accounts for virtually all deviation between `Ku_sim` and analytic $K_u$ (correcting the misconception that slow decay alone lowers `Ku_sim`). Keeping $h \le P_u / 20$ ($\le 19\;\text{ms}$ for plant 2; the program uses $1\;\text{ms}$) prevents severe overshoot inflation such as the $131.0\%$ peak seen on plant 2 at $h = 50\;\text{ms}$. Second, the dead-time sweep across $0.02$ to $1.00\;\text{s}$ (Table 2.7, Figure 2.17) confirms that Method 2 scales much more safely with large $L/T$ than Method 1, since Method 1 destabilises plant 1 PID at $\theta = 1.00\;\text{s}$ ($\text{PM} = -16.5^\circ$) while Method 2 remains stable across every tested delay and even stabilises plant 1 PI once $\theta \ge 0.20\;\text{s}$. Third, the manual-tuning trial (Table 2.8, Figure 2.18) demonstrates quantitatively that classic ZN rules are only an aggressive starting point aimed at a quarter decay ratio: reducing $K_p$ and $K_i$ and matching $K_d$ to the plant's relative degree lowers overshoot from $51$ to $74\%$ down to $0$ to $16\%$ with zero steady-state error, larger phase margins ($53^\circ$ to $72^\circ$), and substantially lower actuator demand.
""",

    # ------------------------------------------------------------------ Ch III
    "ch3_p3_updated": r"""
Comparing the two plants directly at $\theta = 0.1\;\text{s}$, plant 2 responds better overall to Ziegler-Nichols PID control in stability robustness (P, PI, and PID are all stable), speed ($t_r = 0.058$ to $0.069\;\text{s}$, $t_s = 0.98$ to $1.01\;\text{s}$, $12\times$ to $22\times$ faster than plant 1), integral error ($\text{IAE} = 0.292$ to $0.320$), and oscillation damping ($1$ to $3$ peaks above $2\%$, $\text{PM} \approx 36^\circ$), because its higher damping ($\zeta_2 = 0.75$) and zero $2s+1$ add up to $+90^\circ$ of phase lead; however, that same zero amplifies the initial peak ($60.8\%$ to $74.4\%$ overshoot) and caps derivative gain at $K_d < 0.5\;\text{s}$. Plant 1 oscillates persistently because of its light damping ($\zeta_1 = 0.25$) and relative degree $2$: P settles only at $30.8\;\text{s}$, PI is unstable for both methods ($\text{PM} = -4.9^\circ$ and $-2.5^\circ$), and PID rings over $4$ to $7$ peaks ($t_s = 12.07\;\text{s}$ for Method 2 and $21.66\;\text{s}$ for Method 1, though Method 2 gives lower percentage overshoot, $51.1\%$, and lower control effort). Extended trials confirm that the time step $h$ drives a $1/h$ artefact at $\theta = 0$ and shifts $K_{u,\text{sim}}$ according to the effective delay $\theta_q + h/2$ at $\theta = 0.1\;\text{s}$ (degrading plant 2 severely at $h = 50\;\text{ms}$), that Method 2 outperforms Method 1 across dead times from $0.02$ to $1.00\;\text{s}$ (where Method 1 PID fails on plant 1 at $\theta = 1.00\;\text{s}$), and that manual detuning cuts overshoot from $51$ to $74\%$ down to $0$ to $16\%$ while lifting phase margins above $53^\circ$.
""",

    # ------------------------------------------------------------------ Split wide equations (OMML overrides)
    "eq_1_5": r"""
$$s^2 + 2\zeta\omega_n s + \omega_n^2, \qquad \omega_{n1} = \omega_{n2} = 1\;\text{rad/s}$$

$$\zeta_1 = \frac{0.5}{2} = 0.25, \qquad \zeta_2 = \frac{1.5}{2} = 0.75$$
""",
    "eq_1_11": r"""
$$e_n = r - y_n, \qquad I_n = I_{n-1} + e_n\Delta t, \qquad D_n = \frac{e_n - e_{n-1}}{\Delta t}$$

$$u_n = K_p e_n + K_i I_n + K_d D_n$$
""",
    "eq_1_15": r"""
$$k_1 = \frac{\Delta t}{2}\,f(y,\;\dot{y},\;x)$$

$$k_2 = \frac{\Delta t}{2}\,f\!\left(y + \frac{\Delta t}{2}\!\left(\dot{y} + \frac{k_1}{2}\right),\;\dot{y} + k_1,\;x\right)$$

$$k_3 = \frac{\Delta t}{2}\,f\!\left(y + \frac{\Delta t}{2}\!\left(\dot{y} + \frac{k_1}{2}\right),\;\dot{y} + k_2,\;x\right)$$

$$k_4 = \frac{\Delta t}{2}\,f\!\bigl(y + \Delta t(\dot{y} + k_3),\;\dot{y} + 2 k_3,\;x\bigr)$$
""",
    "eq_1_17": r"""
$$\text{OS} = \frac{y_{\max} - y_\infty}{y_\infty}\times 100\%, \qquad e_{ss} = r - y_\infty$$

$$\text{IAE} = \int_0^{t_f} |e|\,dt, \qquad \text{ISE} = \int_0^{t_f} e^2\,dt$$
""",
    "eq_2_1": r"""
$$s^2 Y + 0.5 s Y + Y = X \implies (s^2 + 0.5 s + 1)Y = X$$

$$G_1(s) = \frac{Y(s)}{X(s)} = \frac{1}{s^2 + 0.5 s + 1}$$
""",
    "eq_2_2": r"""
$$s^2 Y + 1.5 s Y + Y = 2 s X + X \implies (s^2 + 1.5 s + 1)Y = (2s + 1)X$$

$$G_2(s) = \frac{Y(s)}{X(s)} = \frac{2s + 1}{s^2 + 1.5 s + 1}$$
""",
    "eq_2_3": r"""
$$Z(s) = \frac{X(s)}{s^2 + 1.5 s + 1} \iff \ddot{z} = -1.5\dot{z} - z + x$$

$$Y(s) = (2s + 1)\,Z(s) \iff y = z + 2\dot{z}$$
""",
    "eq_2_5": r"""
$$y(t) = 1 - e^{-\zeta t}\!\left(\cos\omega_d t + \frac{\zeta}{\omega_d}\sin\omega_d t\right)$$

$$\zeta = 0.25, \qquad \omega_d = \sqrt{1 - \zeta^2} = 0.9682\;\text{rad/s}$$
""",

    # ------------------------------------------------------------------ Revision Log intro
    "rev_log_intro": r"""
Table R.1 records every revision item issued in the lecturer notes (2026-12-06) and class revision notes (2026-12-07) that applies to Assignment 3, together with the implemented change, the affected report location, and the tracked repository issue identifier.
""",
}


def write_markdown(path):
    """Write all tagged fragments as a single Pandoc Markdown document."""
    lines = []
    for key, body in FRAGMENTS.items():
        lines.append(f"@@K:{key}@@")
        lines.append("")
        lines.append(body.strip())
        lines.append("")
    text = "\n".join(lines) + "\n"
    # Guard against accidental em/en dashes
    assert "\u2014" not in text and "\u2013" not in text, "em/en dash found in fragments!"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return len(FRAGMENTS)

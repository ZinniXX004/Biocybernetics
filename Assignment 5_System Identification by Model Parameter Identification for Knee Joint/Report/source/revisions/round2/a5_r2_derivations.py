"""Markdown/LaTeX fragments for the expanded Biomodelling-style derivations
and angle convention / hyperextension / RMSE target sections of the
Assignment 5 report (revision round 2, ISS-160 to ISS-164).

Rules followed:
- English, British spelling, first person ("I").
- Zero em dashes and zero en dashes anywhere.
- No "|", "&" or ";" in prose (except inside LaTeX math aligned environments).
- Existing equation numbers (1.1)-(1.8) and (2.1)-(2.9) preserved;
  intermediate derivation steps are unnumbered.
"""

SEC11_ANGLE_ADD = (
    "Because the thigh rests fixed and horizontal on the supporting bench during the seated pendulum test, "
    "the horizontal reference line coincides directly with the anatomical axis of the thigh. "
    "The knee angle measured downward from the horizontal therefore equals the standard neutral-zero clinical "
    "knee angle (American Academy of Orthopaedic Surgeons convention): $\\theta = \\theta_{\\mathrm{clin}} = 0^{\\circ}$ "
    "represents full extension (shank collinear with the thigh), $\\theta > 0^{\\circ}$ represents knee flexion "
    "($90^{\\circ}$ hanging straight downward and values above $90^{\\circ}$ swinging backward beneath the bench), "
    "and $\\theta < 0^{\\circ}$ represents knee hyperextension (shank tilted upward above the horizontal line, "
    "Figure 1.1). "
    "In a general multi-segment leg where the thigh is inclined at $\\theta_{\\mathrm{thigh}}$ from the horizontal "
    "(as in the three-link model of the lecture on gait control by functional electrical stimulation), the relative "
    "clinical angle is $\\theta_{\\mathrm{clin}} = \\theta_{\\mathrm{shank}} - \\theta_{\\mathrm{thigh}}$, which "
    "reduces immediately to $\\theta_{\\mathrm{clin}} = \\theta$ when $\\theta_{\\mathrm{thigh}} = 0^{\\circ}$. "
    "For comparison with earlier student programs of this course that measured the angle from the downward vertical "
    "$\\theta_v$, the exact conversion is $\\theta_v = 90^{\\circ} - \\theta$ (so $\\theta_v = 0^{\\circ}$ hangs "
    "vertically, $\\theta_v = 90^{\\circ}$ is full extension, and $\\theta_v > 90^{\\circ}$ is hyperextension)."
)

# Full worked exam-style derivation for Section 1.2 (replaces the old short 1.2 body)
# Tuple kinds: ("p", markdown), ("m", latex_unnumbered), ("eq", num_str, latex, highlight_bool)
SEC12_ITEMS = [
    ("p", (
        "The shank and foot are modelled as a single rigid body rotating in the sagittal plane about a fixed "
        "frictionless hinge at the knee joint, following the single-joint limb formulation of the lecture paper [6]. "
        "I set the origin of the inertial frame at the knee axis with $+x$ pointing horizontally forward along the "
        "extended leg, $+y$ pointing vertically upward, and $+z$ pointing laterally out of the page toward the "
        "viewer. The single generalised coordinate is the clinical knee angle $\\theta(t)$ measured clockwise from "
        "$+x$ ($\\theta = 0$ at full extension, $\\theta > 0$ in flexion, $\\theta < 0$ in hyperextension)."
    )),
    ("p", (
        "Step 1: kinematics of the centre of mass. "
        "Let $m$ denote the combined mass of the shank and foot, $L$ the knee-to-ankle length, and $l_c$ the "
        "distance from the knee axis to the segment centre of mass (COM). At angle $\\theta$, the unit vector "
        "pointing along the shank from the knee toward the ankle is "
        "$\\hat{\\mathbf{u}}(\\theta) = (\\cos\\theta,\\,-\\sin\\theta,\\,0)^T$, so the Cartesian coordinates of the "
        "COM are:"
    )),
    ("m", r"x_c(\theta) = l_c \cos\theta,\qquad y_c(\theta) = -l_c \sin\theta"),
    ("p", (
        "Differentiating both coordinates with respect to time $t$ by the chain rule gives the linear velocity "
        "components of the COM:"
    )),
    ("m", r"\dot{x}_c = \frac{dx_c}{d\theta}\dot{\theta} = -l_c \dot{\theta}\sin\theta,\qquad "
          r"\dot{y}_c = \frac{dy_c}{d\theta}\dot{\theta} = -l_c \dot{\theta}\cos\theta"),
    ("p", (
        "Squaring and summing the two components simplifies by the trigonometric identity "
        "$\\sin^2\\theta + \\cos^2\\theta = 1$:"
    )),
    ("m", r"v_c^2 = \dot{x}_c^2 + \dot{y}_c^2 = l_c^2 \dot{\theta}^2 \left(\sin^2\theta + \cos^2\theta\right) = l_c^2 \dot{\theta}^2"),
    ("p", (
        "Step 2: kinetic energy, potential energy and Lagrangian. "
        "The total kinetic energy $T$ is the sum of translational kinetic energy of the COM and rotational kinetic "
        "energy about the COM with centroidal moment of inertia $I_{\\mathrm{com}}$:"
    )),
    ("m", r"T = T_{\mathrm{trans}} + T_{\mathrm{rot}} = \frac{1}{2} m v_c^2 + \frac{1}{2} I_{\mathrm{com}} \dot{\theta}^2 "
          r"= \frac{1}{2}\left(I_{\mathrm{com}} + m l_c^2\right)\dot{\theta}^2 = \frac{1}{2} I \dot{\theta}^2"),
    ("p", (
        "where $I = I_{\\mathrm{com}} + m l_c^2$ is the moment of inertia about the fixed knee axis by the "
        "parallel-axis theorem (Winter gives $r_{\\mathrm{com}} = 0.416L$ and $l_c = 0.606L$, yielding "
        "$I = m(0.416^2 + 0.606^2)L^2 = 0.5403\\,mL^2 = m(0.735L)^2$). Taking the horizontal plane through the knee "
        "($y = 0$) as the zero-potential datum, the gravitational potential energy is "
        "$V = m g y_c = -m g l_c \\sin\\theta$, which is zero at full extension ($\\theta = 0^{\\circ}$), reaches its "
        "minimum $-mgl_c$ when hanging vertically ($\\theta = 90^{\\circ}$), and becomes positive during "
        "hyperextension ($\\theta < 0^{\\circ}$). Forming the Lagrangian $L = T - V$ gives Equation 1.1 [7]:"
    )),
    ("eq", "1.1", r"T = \frac{1}{2} I \dot{\theta}^{2},\qquad V = -m g l_c \sin\theta,\qquad "
                  r"L = T - V = \frac{1}{2} I \dot{\theta}^{2} + m g l_c \sin\theta", False),
    ("p", (
        "Step 3: Euler-Lagrange equation. "
        "Because the passive joint torque $\\tau_p$ includes non-conservative viscous damping and nonlinear tissue "
        "elasticity, it enters as the generalised force $Q_\\theta = \\tau_p$ acting in the direction of increasing "
        "$\\theta$ (positive toward flexion, negative toward extension), Equation 1.2:"
    )),
    ("eq", "1.2", r"\frac{d}{dt}\!\left(\frac{\partial L}{\partial \dot{\theta}}\right) - \frac{\partial L}{\partial \theta} = \tau_p", False),
    ("p", (
        "Step 4: partial and time derivatives of $L$. "
        "Because $I$ is constant for a rigid segment and $V$ does not depend on $\\dot{\\theta}$, each term of "
        "Equation 1.2 is evaluated in turn:"
    )),
    ("m", r"\frac{\partial L}{\partial \dot{\theta}} = \frac{\partial}{\partial \dot{\theta}}\!\left(\frac{1}{2} I \dot{\theta}^2 + m g l_c \sin\theta\right) = I \dot{\theta}"),
    ("m", r"\frac{d}{dt}\!\left(\frac{\partial L}{\partial \dot{\theta}}\right) = \frac{d}{dt}\!\left(I \dot{\theta}\right) = I \ddot{\theta}"),
    ("m", r"\frac{\partial L}{\partial \theta} = \frac{\partial}{\partial \theta}\!\left(\frac{1}{2} I \dot{\theta}^2 + m g l_c \sin\theta\right) = m g l_c \cos\theta"),
    ("p", (
        "Step 5: substitution and canonical rigid-body form. "
        "Substituting these derivatives into Equation 1.2 gives $I\\ddot{\\theta} - mgl_c\\cos\\theta = \\tau_p$. "
        "Moving the gravity term to the right yields the implemented equation of motion, Equation 1.3:"
    )),
    ("eq", "1.3", r"I\ddot{\theta} = m g l_c \cos\theta + \tau_p", True),
    ("p", (
        "Physical sign check: at full extension ($\\theta = 0^{\\circ}$), $\\cos 0^{\\circ} = +1$, so gravity exerts "
        "$+mgl_c > 0$ and pulls the shank downward into flexion. At the vertical ($\\theta = 90^{\\circ}$), "
        "$\\cos 90^{\\circ} = 0$, so gravity produces zero torque. Beyond the vertical ($\\theta > 90^{\\circ}$), "
        "$\\cos\\theta < 0$, so gravity pulls the shank back toward $90^{\\circ}$. "
        "The problem sheet writes the passive joint torque as the sum of a linear viscous damper and two exponential "
        "elastic stiffness terms, Equation 1.4 [4]:"
    )),
    ("eq", "1.4", r"\tau_p = -c\,\dot{\theta} + k_1 e^{-k_2(\theta - \varphi_1)} + k_3 e^{\,k_4(\theta - \varphi_2)}", True),
    ("p", (
        "Substituting Equation 1.4 into Equation 1.3 relates this one-DOF model directly to the standard "
        "multi-segment biomechanical equation of motion from the lecture slides [14], "
        "$\\mathbf{M}(\\boldsymbol{\\theta})\\ddot{\\boldsymbol{\\theta}} + "
        "\\mathbf{C}(\\boldsymbol{\\theta},\\dot{\\boldsymbol{\\theta}})\\dot{\\boldsymbol{\\theta}} + "
        "\\mathbf{G}(\\boldsymbol{\\theta}) = \\boldsymbol{\\tau}$. "
        "With the hip fixed horizontally ($\\dot{\\theta}_1 = \\ddot{\\theta}_1 = 0$) and the ankle locked "
        "($\\dot{\\theta}_3 = \\ddot{\\theta}_3 = 0$), the inertia scalar $M = I$ is independent of $\\theta$, so "
        "all Coriolis and centrifugal coupling terms vanish identically ($C_{\\mathrm{Coriolis}} = 0$). "
        "Grouping viscous damping on the left-hand side puts the equation into canonical second-order form:"
    )),
    ("m", r"M\,\ddot{\theta} + C\,\dot{\theta} + G(\theta) = \tau_{\mathrm{el}}(\theta)"),
    ("m", r"I\,\ddot{\theta} + c\,\dot{\theta} + \left(-m g l_c \cos\theta\right) = "
          r"k_1 e^{-k_2(\theta - \varphi_1)} + k_3 e^{\,k_4(\theta - \varphi_2)}"),
    ("p", (
        "where $M = I$, $C = c$, $G(\\theta) = -m g l_c \\cos\\theta$, and "
        "$\\tau_{\\mathrm{el}}(\\theta) = k_1 e^{-k_2(\\theta - \\varphi_1)} + k_3 e^{\\,k_4(\\theta - \\varphi_2)}$. "
        "For direct comparison with vertical-angle formulations ($\\theta_v = \\tfrac{\\pi}{2} - \\theta$, giving "
        "$\\dot{\\theta}_v = -\\dot{\\theta}$, $\\ddot{\\theta}_v = -\\ddot{\\theta}$ and "
        "$\\cos\\theta = \\sin\\theta_v$), Equation 1.3 transforms cleanly to "
        "$I\\ddot{\\theta}_v = -mgl_c\\sin\\theta_v - \\tau_p$. "
        "Finally, because ligaments and the posterior joint capsule block excessive backward bending of a human "
        "knee (physiological hyperextension is typically $0^{\\circ}$ to $-5^{\\circ}$, at most $-10^{\\circ}$ in "
        "lax joints), I include an optional rigid inelastic hyperextension stop at $\\theta_{\\min} \\le 0^{\\circ}$ "
        "(default $-5^{\\circ}$), analogous to the trunk contact stop in the Final Project shoulder model:"
    )),
    ("m", r"\text{if }\theta(t^-) < \theta_{\min}:\qquad \theta(t^+) = \theta_{\min},\qquad "
          r"\dot{\theta}(t^+) = \max\!\big(\dot{\theta}(t^-),\,0\big)"),
    ("p", (
        "Any inward angular velocity ($\\dot{\\theta} < 0$) reaching the stop is absorbed completely (coefficient of "
        "restitution $e = 0$, zero rebound), dissipating $\\Delta T = \\tfrac{1}{2}I(\\dot{\\theta}^-)^2$. "
        "The three measured swings stay strictly positive ($\\theta \\ge 5.31^{\\circ}$), so the stop records zero "
        "contacts during standard identification, while protecting the simulation if the leg is released at full "
        "extension with an unconstrained negative $k_1$ (Section 2.3.9)."
    )),
]

# Full Biomodelling-style derivation of V = (theta_x - theta)^2, sensitivity ODEs,
# all 7 partial derivatives, and explicit update rules for Section 2.2.2
SEC222_DERIV_ITEMS = [
    ("p", (
        "The objective measures the discrepancy between the measured knee angle $\\theta_x(t_k) = \\theta_{\\mathrm{data}}(t_k)$ "
        "and the simulated angle $\\theta(t_k; \\mathbf{p})$ over the $N$ samples ($N = 256$ for one trial, or "
        "$N = 768$ for all three trials combined), where the parameter vector is "
        "$\\mathbf{p} = [c,\\, k_1,\\, k_2,\\, k_3,\\, k_4,\\, \\varphi_1,\\, \\varphi_2]^T \\in \\mathbb{R}^7$. "
        "In the squared-error notation used in class, the instantaneous error is $V_k = (\\theta_x(t_k) - \\theta(t_k))^2 = e_k^2$ "
        "and the total squared error is $V(\\mathbf{p}) = \\sum_{k=1}^{N} (\\theta_x(t_k) - \\theta(t_k))^2$. "
        "The problem sheet divides by two so that the factor of $2$ cancels upon differentiation, giving "
        "$J(\\mathbf{p}) = \\tfrac{1}{2} V(\\mathbf{p}) = \\tfrac{1}{2}\\sum_{k=1}^{N} e_k^2$ (Equation 1.7), and the "
        "root-mean-square error is directly linked to both:"
    )),
    ("m", r"e_k = \theta_x(t_k) - \theta(t_k),\qquad V_k = e_k^2 = \big(\theta_x(t_k) - \theta(t_k)\big)^2,\qquad "
          r"V = \sum_{k=1}^{N} V_k = 2 J,\qquad \mathrm{RMSE} = \sqrt{\frac{V}{N}} = \sqrt{\frac{2 J}{N}}"),
    ("p", (
        "Step 1: state-space form of the motion equation. "
        "Because $\\theta(t_k; \\mathbf{p})$ is not an explicit algebraic function of $\\mathbf{p}$ but the solution "
        "of a nonlinear ordinary differential equation, I rewrite Equation 1.3 as a first-order system with angular "
        "acceleration $\\alpha(\\theta, \\omega, \\mathbf{p})$, Equation 2.1:"
    )),
    ("eq", "2.1", r"\dot{\theta} = \omega,\qquad \dot{\omega} = \alpha(\theta,\omega,\mathbf{p}) = "
                  r"\frac{m g l_c \cos\theta - c\,\omega + k_1 e^{-k_2(\theta - \varphi_1)} + k_3 e^{\,k_4(\theta - \varphi_2)}}{I}", True),
    ("p", (
        "Step 2: forward sensitivity differential equations. "
        "To obtain the trajectory angle sensitivity $s_i(t) = \\partial \\theta(t)/\\partial p_i$ and velocity "
        "sensitivity $v_i(t) = \\partial \\omega(t)/\\partial p_i = \\dot{s}_i(t)$ without finite-difference "
        "truncation error, I differentiate Equation 2.1 with respect to $p_i$ [12]. For smooth trajectories away "
        "from the hard hyperextension stop, mixed partial derivatives commute "
        "($\\partial \\dot{\\theta}/\\partial p_i = d(\\partial \\theta/\\partial p_i)/dt$):"
    )),
    ("m", r"\frac{d}{dt}\!\left(\frac{\partial \theta}{\partial p_i}\right) = \frac{\partial \omega}{\partial p_i} \quad\Longrightarrow\quad \dot{s}_i = v_i"),
    ("m", r"\frac{d}{dt}\!\left(\frac{\partial \omega}{\partial p_i}\right) = "
          r"\frac{\partial \alpha}{\partial \theta}\frac{\partial \theta}{\partial p_i} + "
          r"\frac{\partial \alpha}{\partial \omega}\frac{\partial \omega}{\partial p_i} + "
          r"\left.\frac{\partial \alpha}{\partial p_i}\right|_{\theta,\omega\text{ fixed}}"),
    ("p", (
        "Because the initial state $\\theta(0) = \\theta_x(t_{\\mathrm{rel}})$ and $\\omega(0) = 0$ comes from the "
        "measured release and does not depend on $\\mathbf{p}$, both initial sensitivities are zero, yielding "
        "Equation 2.2 (a linear time-varying second-order ODE driven along the nonlinear trajectory $\\theta(t), \\omega(t)$):"
    )),
    ("eq", "2.2", r"\dot{s}_i = v_i,\qquad \dot{v}_i = \alpha_\theta\,s_i + \alpha_\omega\,v_i + \frac{\partial \alpha}{\partial p_i},\qquad "
                  r"s_i(0) = 0,\quad v_i(0) = 0", True),
    ("p", (
        "Step 3: explicit partial derivatives of $\\alpha(\\theta, \\omega, \\mathbf{p})$. "
        "Define the two positive exponential shorthands $E_1 = e^{-k_2(\\theta - \\varphi_1)}$ and "
        "$E_3 = e^{\\,k_4(\\theta - \\varphi_2)}$. Differentiating $\\alpha$ with respect to the states $\\theta$ and "
        "$\\omega$ gives:"
    )),
    ("m", r"\alpha_\theta = \frac{1}{I}\!\left[\frac{\partial}{\partial \theta}(m g l_c \cos\theta) "
          r"+ k_1 E_1 \frac{\partial}{\partial \theta}\big(-k_2(\theta - \varphi_1)\big) "
          r"+ k_3 E_3 \frac{\partial}{\partial \theta}\big(k_4(\theta - \varphi_2)\big)\right] "
          r"= \frac{-m g l_c \sin\theta - k_1 k_2 E_1 + k_3 k_4 E_3}{I}"),
    ("m", r"\alpha_\omega = \frac{1}{I}\frac{\partial}{\partial \omega}(-c\,\omega) = -\frac{c}{I}"),
    ("p", (
        "Holding $\\theta$ and $\\omega$ fixed, differentiating $\\alpha$ step by step with respect to each of the "
        "seven parameters yields the forcing terms $\\partial \\alpha / \\partial p_i$:"
    )),
    ("m", r"p_0 = c:\qquad \frac{\partial \alpha}{\partial c} = \frac{1}{I}\frac{\partial}{\partial c}(-c\,\omega) = -\frac{\omega}{I}"),
    ("m", r"p_1 = k_1:\qquad \frac{\partial \alpha}{\partial k_1} = \frac{1}{I}\frac{\partial}{\partial k_1}(k_1 E_1) = \frac{E_1}{I}"),
    ("m", r"p_2 = k_2:\qquad \frac{\partial \alpha}{\partial k_2} = \frac{k_1 E_1}{I}\frac{\partial}{\partial k_2}\big(-k_2(\theta - \varphi_1)\big) = -\frac{k_1(\theta - \varphi_1)E_1}{I}"),
    ("m", r"p_3 = k_3:\qquad \frac{\partial \alpha}{\partial k_3} = \frac{1}{I}\frac{\partial}{\partial k_3}(k_3 E_3) = \frac{E_3}{I}"),
    ("m", r"p_4 = k_4:\qquad \frac{\partial \alpha}{\partial k_4} = \frac{k_3 E_3}{I}\frac{\partial}{\partial k_4}\big(k_4(\theta - \varphi_2)\big) = \frac{k_3(\theta - \varphi_2)E_3}{I}"),
    ("m", r"p_5 = \varphi_1:\qquad \frac{\partial \alpha}{\partial \varphi_1} = \frac{k_1 E_1}{I}\frac{\partial}{\partial \varphi_1}\big(-k_2(\theta - \varphi_1)\big) = \frac{k_1 k_2 E_1}{I}"),
    ("m", r"p_6 = \varphi_2:\qquad \frac{\partial \alpha}{\partial \varphi_2} = \frac{k_3 E_3}{I}\frac{\partial}{\partial \varphi_2}\big(k_4(\theta - \varphi_2)\big) = -\frac{k_3 k_4 E_3}{I}"),
    ("p", (
        "Collecting all nine partial derivatives compactly gives Equation 2.3, which is evaluated at every RK4 "
        "sub-stage across the $2 + 2 \\times 7 = 16$ state variables "
        "$[\\theta,\\,\\omega,\\,s_0\\dots s_6,\\,v_0\\dots v_6]^T$:"
    )),
    ("eq", "2.3", r"\begin{gathered}"
                  r"\alpha_\theta = \frac{-m g l_c \sin\theta - k_1 k_2 E_1 + k_3 k_4 E_3}{I},\quad \alpha_\omega = -\frac{c}{I},\quad "
                  r"\frac{\partial \alpha}{\partial c} = -\frac{\omega}{I}\\"
                  r"\frac{\partial \alpha}{\partial k_1} = \frac{E_1}{I},\quad "
                  r"\frac{\partial \alpha}{\partial k_2} = -\frac{k_1(\theta - \varphi_1)E_1}{I},\quad "
                  r"\frac{\partial \alpha}{\partial k_3} = \frac{E_3}{I}\\"
                  r"\frac{\partial \alpha}{\partial k_4} = \frac{k_3(\theta - \varphi_2)E_3}{I},\quad "
                  r"\frac{\partial \alpha}{\partial \varphi_1} = \frac{k_1 k_2 E_1}{I},\quad "
                  r"\frac{\partial \alpha}{\partial \varphi_2} = -\frac{k_3 k_4 E_3}{I}"
                  r"\end{gathered}", True),
    ("p", (
        "Step 4: chain rule for the error gradient. "
        "For any single parameter $p_i$, differentiating $V_k = e_k^2$ by the chain rule yields "
        "$\\partial V_k / \\partial e_k = 2 e_k$ and $\\partial e_k / \\partial \\theta_k = "
        "\\partial(\\theta_x(t_k) - \\theta(t_k))/\\partial \\theta(t_k) = -1$. Summing over all $N$ samples with "
        "$s_i(t_k) = \\partial \\theta(t_k)/\\partial p_i$ gives:"
    )),
    ("m", r"\frac{\partial V}{\partial p_i} = \sum_{k=1}^{N} \frac{\partial V_k}{\partial e_k}\,\frac{\partial e_k}{\partial \theta_k}\,\frac{\partial \theta_k}{\partial p_i} "
          r"= \sum_{k=1}^{N} (2 e_k)(-1)\frac{\partial \theta(t_k)}{\partial p_i} = -2\sum_{k=1}^{N} \big(\theta_x(t_k) - \theta(t_k)\big)\,s_i(t_k)"),
    ("p", (
        "Dividing by two yields the gradient of $J$, Equation 2.4 (note that "
        "$p_i \\leftarrow p_i - \\mu_V \\partial V/\\partial p_i$ is identical to "
        "$p_i \\leftarrow p_i - \\mu \\partial J/\\partial p_i$ with $\\mu = 2\\mu_V$):"
    )),
    ("eq", "2.4", r"\frac{\partial J}{\partial p_i} = \frac{1}{2}\frac{\partial V}{\partial p_i} = "
                  r"\sum_{k=1}^{N}\frac{\partial J}{\partial e_k}\,\frac{\partial e_k}{\partial \theta_k}\,\frac{\partial \theta_k}{\partial p_i} "
                  r"= -\sum_{k=1}^{N} e_k\,s_i(t_k)", True),
    ("p", (
        "Step 5: explicit gradient-descent update equations for every parameter. "
        "Substituting Equation 2.4 into the plain adaptation law $p_i \\leftarrow p_i - \\mu(k)\\,\\partial J/\\partial p_i$ "
        "(equivalently $p_i \\leftarrow p_i - \\mu_V(k)\\,\\partial V/\\partial p_i$ with $\\mu = 2\\mu_V$) changes "
        "the minus sign into a plus sign because $\\partial J/\\partial p_i = -\\sum_k e_k s_i(t_k)$. "
        "Including the diagonal Gauss-Newton scale factor $D_i = (\\sum_k s_i^2(t_k) + 10^{-12})^{-1}$ "
        "(obtained by dropping the small second-order residual term in "
        "$\\partial^2 J/\\partial p_i^2 = \\sum_k s_i^2(t_k) - \\sum_k e_k \\partial^2\\theta_k/\\partial p_i^2$, [13]) "
        "or $D_i = 1$ for plain gradient descent, the seven component-wise update rules before the $25\\%$ step cap are:"
    )),
    ("m", r"c^{(m+1)} = \max\!\left(0,\; c^{(m)} - \mu(m)\,D_c\,\frac{\partial J}{\partial c}\right) "
          r"= \max\!\left(0,\; c^{(m)} + \mu(m)\,D_c \sum_{k=1}^{N} e_k\,s_c(t_k)\right)"),
    ("m", r"k_1^{(m+1)} = k_1^{(m)} - \mu(m)\,D_{k_1}\,\frac{\partial J}{\partial k_1} "
          r"= k_1^{(m)} + \mu(m)\,D_{k_1} \sum_{k=1}^{N} e_k\,s_{k_1}(t_k) \quad (\ge 0\text{ if bound ticked})"),
    ("m", r"k_2^{(m+1)} = \max\!\left(0,\; k_2^{(m)} - \mu(m)\,D_{k_2}\,\frac{\partial J}{\partial k_2}\right) "
          r"= \max\!\left(0,\; k_2^{(m)} + \mu(m)\,D_{k_2} \sum_{k=1}^{N} e_k\,s_{k_2}(t_k)\right)"),
    ("m", r"k_3^{(m+1)} = k_3^{(m)} - \mu(m)\,D_{k_3}\,\frac{\partial J}{\partial k_3} "
          r"= k_3^{(m)} + \mu(m)\,D_{k_3} \sum_{k=1}^{N} e_k\,s_{k_3}(t_k)"),
    ("m", r"k_4^{(m+1)} = \max\!\left(0,\; k_4^{(m)} - \mu(m)\,D_{k_4}\,\frac{\partial J}{\partial k_4}\right) "
          r"= \max\!\left(0,\; k_4^{(m)} + \mu(m)\,D_{k_4} \sum_{k=1}^{N} e_k\,s_{k_4}(t_k)\right)"),
    ("m", r"\varphi_1^{(m+1)} = \varphi_1^{(m)} + \mu(m)\,D_{\varphi_1} \sum_{k=1}^{N} e_k\,s_{\varphi_1}(t_k),\qquad "
          r"\varphi_2^{(m+1)} = \varphi_2^{(m)} + \mu(m)\,D_{\varphi_2} \sum_{k=1}^{N} e_k\,s_{\varphi_2}(t_k)"),
    ("p", (
        "where $\\varphi_1$ and $\\varphi_2$ remain fixed by default because their forcing terms satisfy "
        "$\\partial\\alpha/\\partial\\varphi_1 = k_1 k_2\\,\\partial\\alpha/\\partial k_1$ and "
        "$\\partial\\alpha/\\partial\\varphi_2 = -k_3 k_4\\,\\partial\\alpha/\\partial k_3$. "
        "Defining the linear combination $z_1(t) = s_{\\varphi_1}(t) - k_1 k_2 s_{k_1}(t)$ in Equation 2.2 gives the "
        "homogeneous equation $\\ddot{z}_1 - \\alpha_\\omega \\dot{z}_1 - \\alpha_\\theta z_1 = 0$ with "
        "$z_1(0) = \\dot{z}_1(0) = 0$. By uniqueness of solutions for linear ODEs, $z_1(t) \\equiv 0$ for all $t$, "
        "proving $s_{\\varphi_1}(t) = k_1 k_2 s_{k_1}(t)$ (and identically $s_{\\varphi_2}(t) = -k_3 k_4 s_{k_3}(t)$, "
        "Equation 2.6). Because $\\sum_k s_i^2(t_k)$ has units of $(\\mathrm{rad}/[p_i])^2$ while "
        "$\\partial J/\\partial p_i$ has units of $\\mathrm{rad}^2/[p_i]$, multiplying by $D_i$ gives units of $[p_i]$ "
        "directly and makes the adaptation coefficient $\\mu(m)$ dimensionless across all seven parameters."
    )),
    ("p", (
        "Deriv computes the right-hand side of Equations 2.1 to 2.3 for the 16 states. Evaluate simulates every "
        "selected trial from its release with $\\dot{\\theta}_0 = 0$ (passing the optional hyperextension stop), "
        "accumulates $J$, the gradient of Equation 2.4, the diagonal Hessian $\\sum s_i^2$, the RMSE in degrees, "
        "the largest absolute error and the total hyperextension stop contacts, returning $J = \\infty$ if a "
        "simulation fails."
    )),
]

if __name__ == "__main__":
    # Verify zero em/en dashes
    all_texts = [SEC11_ANGLE_ADD]
    for it in SEC12_ITEMS + SEC222_DERIV_ITEMS:
        all_texts.append(it[1] if it[0] in ("p", "m") else it[2])
    for s in all_texts:
        assert "\u2013" not in s and "\u2014" not in s, f"Dash found in: {s[:80]}"
    print(f"OK: {len(SEC12_ITEMS)} SEC12 items, {len(SEC222_DERIV_ITEMS)} SEC222 items, zero em/en dashes.")

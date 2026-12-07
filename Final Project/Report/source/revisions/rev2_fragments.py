"""Text of revision 2 (ISS-116), in pandoc Markdown.

Each entry is converted by pandoc with the student's report as reference
document, so the inline and display equations become native Word equations
of the same style as the rest of the report. rev2_patch.py places them.
"""

# ---------------------------------------------------------------- Chapter I
# Section 1.3, written as a step-by-step derivation (exam style). Numbered
# equations are given as "EQ n.n:" lines and are put into a borderless
# table with the number flush right; "$$" blocks are unnumbered steps.
SEC13 = [
    (
        "p",
        r"The angle $\theta$ is measured from the hanging position, positive for flexion in the sagittal model and for abduction in the frontal model. I derive the motion equation with the Lagrangian method of the lecture [5], step by step. The arm is a rod of length $l$ pivoted at the shoulder O, so its centre of mass G lies $l/2$ from O. With $x$ horizontal and $y$ up, the position of G and its velocity are",
    ),
    ("m", r"x_{G} = \frac{l}{2}\sin\theta,\qquad y_{G} = -\frac{l}{2}\cos\theta"),
    (
        "m",
        r"\dot{x}_{G} = \frac{l}{2}\dot{\theta}\cos\theta,\qquad \dot{y}_{G} = \frac{l}{2}\dot{\theta}\sin\theta",
    ),
    (
        "m",
        r"v_{G}^{2} = \dot{x}_{G}^{2} + \dot{y}_{G}^{2} = \frac{l^{2}}{4}\dot{\theta}^{2}\left( \cos^{2}\theta + \sin^{2}\theta \right) = \frac{l^{2}}{4}\dot{\theta}^{2}",
    ),
    (
        "p",
        r"The kinetic energy is the translation of G plus the rotation of the rod about G. With $I_{g} = ml^{2}/12$ of Equation 1.3 the two terms add up to the moment of inertia about the shoulder of Equation 1.4:",
    ),
    (
        "eq",
        "1.5",
        r"T = \frac{1}{2}mv_{G}^{2} + \frac{1}{2}I_{g}\dot{\theta}^{2} = \frac{1}{2}\left( \frac{ml^{2}}{4} + \frac{ml^{2}}{12} \right)\dot{\theta}^{2} = \frac{1}{2}I_{o}\dot{\theta}^{2}",
    ),
    (
        "p",
        r"I take the potential energy as zero when the arm hangs ($\theta = 0$, $y_{G} = -l/2$). Lifting G to $y_{G} = -\frac{l}{2}\cos\theta$ gives",
    ),
    (
        "eq",
        "1.6",
        r"V = mg\left( y_{G} + \frac{l}{2} \right) = mg\frac{l}{2}\left( 1 - \cos\theta \right)",
    ),
    (
        "p",
        r"The Lagrangian is $L = T - V$. The joint torques do not come from a potential, so they enter the Euler-Lagrange equation as the generalized force $Q$ [5]. The active torque $\tau$ comes from the muscles (the PID controller of Problem 3), and the passive torque of the relaxed joint is a viscous and an elastic term about the rest angle $\theta_{0} = 0$.",
    ),
    (
        "eq",
        "1.7",
        r"\begin{aligned} L &= \frac{1}{2}I_{o}\dot{\theta}^{2} - mg\frac{l}{2}\left( 1 - \cos\theta \right) \\ \frac{d}{dt}\frac{\partial L}{\partial\dot{\theta}} - \frac{\partial L}{\partial\theta} &= Q,\qquad Q = \tau - C\dot{\theta} - k\left( \theta - \theta_{0} \right) \end{aligned}",
    ),
    ("p", r"Now I take the three derivatives one at a time:"),
    (
        "m",
        r"\frac{\partial L}{\partial\dot{\theta}} = I_{o}\dot{\theta},\qquad \frac{d}{dt}\left( \frac{\partial L}{\partial\dot{\theta}} \right) = I_{o}\ddot{\theta},\qquad \frac{\partial L}{\partial\theta} = -mg\frac{l}{2}\sin\theta",
    ),
    ("p", r"Putting them into Equation 1.7 gives"),
    (
        "m",
        r"I_{o}\ddot{\theta} - \left( -mg\frac{l}{2}\sin\theta \right) = \tau - C\dot{\theta} - k\left( \theta - \theta_{0} \right)",
    ),
    (
        "p",
        r"and moving the gravity term to the right side gives the motion equation, Equation 1.8. The same equation describes the sagittal and the frontal pendulum, with its own $C$, $k$ and $\tau$ in each plane. Both models are planar and independent. The program does not couple them, and the 3D view combines them only for the picture.",
    ),
    ("eq18", "1.8", None),
    (
        "p",
        r"The sign of $\theta$ means something different in the two planes. In the sagittal plane a positive angle is flexion and a negative angle is extension, and the arm can swing to both sides of the trunk. In the frontal plane $0^{\circ}$ is the arm hanging just clear of the trunk, and a negative abduction would put the arm inside the body. The trunk is therefore a rigid, inelastic stop at $\theta = 0$ for the frontal model. After every integration step of Equation 1.8 the program applies, in the frontal plane only,",
    ),
    (
        "m",
        r"\theta < 0\quad\Rightarrow\quad\theta = 0,\qquad\dot{\theta} = \max\left( \dot{\theta},\,0 \right)",
    ),
    (
        "p",
        r"The arm then rests against the body without bouncing, and Equation 1.8 holds again as soon as $\theta > 0$. The identification of Section 1.4 measures the free swing of the linear oscillator and therefore runs without the stop.",
    ),
]

SEC16_PARA = r"The arm follows a target movement when the active torque is computed by a controller from the error between the reference and the realized angle [9]. I read the reference from the screenshot of the lecturer program in the handout: flexion follows a sine of $30^{\circ}$ at 0.25 Hz, and abduction swings over $20^{\circ}$ at the same frequency. The screenshot draws the abduction target as $10\cos(2\pi ft)$, which reaches $-10^{\circ}$ in every cycle. By the sign convention of Section 1.3 that is $10^{\circ}$ inside the trunk, so I keep the $20^{\circ}$ swing and shift it to $0^{\circ}$ to $20^{\circ}$, Equation 1.13. The shifted target also starts at the rest angle with zero velocity, so the arm is never asked to jump at $t = 0$. The largest angular velocity $2\pi fA$ is the movement speed of Problem 4 and is the same for both forms of the frontal target. The PID controller of Equation 1.14 adds a term proportional to the error, a term proportional to its integral and a term proportional to its rate [10]. Error and angle are in degrees and $\tau$ in N m, so $K_{p}$ is in N m/deg. The derivative uses $e_{-1} = e_{0}$ at the first sample, so a run that starts with an error does not produce a derivative kick."

EQ113 = r"\begin{aligned} r_{sag}(t) &= A_{sag}\sin(2\pi ft),\qquad r_{fro}(t) = A_{fro}\left( 1 - \cos(2\pi ft) \right),\qquad 0 \leq r_{fro} \leq 2A_{fro} \\ \dot{r}_{\max} &= 2\pi fA \end{aligned}"

# --------------------------------------------------------------- Chapter II
P221_STOP = r"ApplyBodyStop is the body stop of Section 1.3. It is called after every RKN step of the passive test and of the tracking loop, and PlaneHasBodyStop gives the stop to the frontal plane only. The routine clamps the angle to $0^{\circ}$ and removes only a velocity towards the trunk, so the arm can always move away from the body again. Every step that ends on the stop is counted and reported as a contact step of the run (test case C13)."

P222_IDENT_ADD = r" The identification runs the released arm without the body stop, because in the frontal plane the stop would end the swing at $0^{\circ}$ before the second crossing of the rest angle that Equation 1.10 needs."

P223_REF = r"The reference of Equation 1.13 comes from DefaultReference, which holds the sine of the sagittal plane and the shifted cosine $A(1 - \cos 2\pi ft)$ of the frontal plane with $A = 10^{\circ}$. ReferenceDeg evaluates the three kinds of reference at a time $t$, and ReferenceRangeDeg returns the smallest and the largest target angle. The main form uses the range to refuse a negative frontal amplitude, which would move the target into the trunk, and to warn when a target goes beyond $90^{\circ}$."

P223_GRID = r"The handout asks for appropriate $K_{p}$, $K_{i}$ and $K_{d}$ with a low RMSE. GridSearchGains simulates every combination of $K_{p} \in \{ 2,5,10,15,20,30,40\}$, $K_{i} \in \{ 0,5,10,20,40\}$ and $K_{d} \in \{ 0.1,0.25,0.5,1\}$ (140 sets per plane, 8 s each, with the identified $C$ and $k$). A set passes when its RMSE is below ${0.75}^{\circ}$, the error settles inside the band, and the arm never touches the body. Among the passing sets the one with the smallest peak torque is chosen, because a lower torque is a lower muscular effort for the same accuracy. In the sagittal plane 92 sets pass and the choice is $K_{p} = 10$, $K_{i} = 40$, $K_{d} = 0.1$. In the frontal plane 88 sets pass and the choice is $K_{p} = 10$, $K_{i} = 5$, $K_{d} = 1$. These are the default gains of the program (test case C6). Without the condition on the body the frontal choice would be $K_{p} = 15$, $K_{i} = 0$, $K_{d} = 1$, whose peak torque is almost the same. Without an integral term this arm undershoots the troughs of the target and rests on the trunk for 37 steps, so the condition matters."

P225_PASSIVE_ADD = r" A negative release angle is refused for the frontal plane (CheckRelease), because it would start the arm inside the trunk."

P225_3D_ADD = r" The trunk is 30 cm wide and the shoulder joint lies 21 cm from the midline, so at $0^{\circ}$ of abduction the hanging arm is about 1.3 cm clear of the trunk, which shows the zero of the frontal angle in the picture. With See-through body ticked (the default) the trunk, the head and the right arm are drawn transparent after the arm and without writing the depth buffer, so the arm stays visible behind the trunk in extension and during the passive swing from every camera angle (Render)."

P226 = r"TestShoulder.dpr compiles ShoulderModel.pas with Free Pascal and checks it in thirteen cases (Table 2.1). Its output is compared line by line with a golden file, and the exit code is the number of failed checks. crosscheck.py then repeats the model, the identification, the tracking, the body stop and the adaptation with an independent Python implementation using the classic fourth order Runge-Kutta method and compares 19 numbers. A GitHub Actions workflow runs both on every change of the program, so a change of the numerical code that alters a result is noticed before it reaches the report."

P232 = r"Figure 2.5 shows the released arm with the start values and with the identified values. With $C = 0.5$ and $k = 1$ the arm swings with $\omega_{n} = 4.88$ rad/s and $\zeta = 0.096$, far from the targets. After the first correction both errors are below 0.4 %, and the second correction meets the tolerance (Table 2.3). The identified sagittal arm ($C = 6.049$ N m s/rad, $k = 17.400$ N m/rad) returns to rest within about one second with one small undershoot of ${0.748}^{\circ}$, the expected behaviour of $\zeta = 0.76$. The stiffer frontal arm ($C = 7.230$, $k = 30.000$) would undershoot by ${0.752}^{\circ}$ as well (dotted curve), but the trunk stops it at $0^{\circ}$ after 0.428 s. It stays there, because at $\theta = 0$ both the spring and the gravity moment vanish. The identified $k$ equals the target $k_{lit}$ within $10^{-4}$ N m/rad, which shows that the measurement of Equation 1.10 and the correction of Equation 1.11 agree. Figure 2.6 shows the same result on tab 1 of the program."

P233 = r"With the gains of the grid search both planes meet the criterion at the speed of the lecturer screenshot (Figure 2.7, Table 2.4). In the sagittal plane the arm starts at rest on the reference ($r(0) = 0$), the error stays below ${1.26}^{\circ}$ and settles inside the band after 0.089 s, and the RMSE is ${0.400}^{\circ}$. The torque follows a sine of about 15 N m, mostly the gravity moment and the passive spring at $30^{\circ}$. The shifted frontal reference also starts at the rest angle, so $e(0) = 0$ and $\tau(0) = 0$, and the torque rises smoothly to its peak of 14.1 N m at the top of the swing. The error reaches ${0.95}^{\circ}$ during the first rise, while the integral term builds up, and settles inside the band after 2.168 s. The RMSE is ${0.537}^{\circ}$ over the run and ${0.474}^{\circ}$ after $t_{s}$. The arm never reaches the body stop, because at the troughs of the target the integral term holds it about ${0.5}^{\circ}$ above the trunk. The steady error of both planes is a sine that lags the reference, because the integral and proportional terms need an error to produce the torque that moves the arm. Figure 2.8 shows the same run on tab 2."

P234_ADD = r" The lecturer program uses the cosine frontal target that reaches into the trunk, so its frontal number is not directly comparable with mine."

P235 = r"Table 2.6 and Figure 2.9 show the tracking with the fixed gains of Table 2.4 at 0.1 to 1 Hz. The RMSE grows with the speed in both planes, because the lag of the PID loop is almost a constant time, so the error amplitude grows with the angular velocity of the reference. The sagittal plane, whose amplitude is three times larger, is more sensitive. At 0.5 Hz its RMSE of ${0.722}^{\circ}$ still meets the criterion, but the steady error amplitude of about $1^{\circ}$ leaves the ${0.75}^{\circ}$ band every half cycle, so there is no settling time. At 1 Hz the error amplitude is about ${1.8}^{\circ}$ and the RMSE ${1.32}^{\circ}$ (Figure 2.9, right). The frontal RMSE grows much less, from ${0.396}^{\circ}$ at 0.1 Hz to ${0.571}^{\circ}$ at 1 Hz, and meets the criterion at every speed, because its peak speed is three times smaller. Its settling time still grows to 5.44 s at 1 Hz, because the steady error amplitude of ${0.748}^{\circ}$ lies just inside the band. The sagittal plane at 1 Hz is therefore the case that needs the adaptation."

P236 = r"The adaptation runs 20 s at 1 Hz from the gains of Table 2.4 with the default learning rates (Figure 2.10, Table 2.7). In the sagittal plane the cycle RMSE falls from ${1.68}^{\circ}$ in the first cycle to ${0.61}^{\circ}$ in the second and to ${0.345}^{\circ}$ in the last, while $K_{p}$ grows from 10 to 41.8. $K_{i}$ hardly changes, because $\overline{eI}$ averages almost to zero over a cycle of a sine error, and $K_{d}$ settles at 0.14. In the frontal plane the cycle RMSE falls from ${0.763}^{\circ}$ to ${0.497}^{\circ}$ in the second cycle and to ${0.259}^{\circ}$ in the last, while $K_{p}$ grows from 10 to 22.9. $K_{i}$ rises from 5 to 7.3 during the first three cycles, while the error still carries the offset of the start, and $K_{d}$ stays at 1.0. The update after every sample gives almost the same result with a smoother start (Table 2.7). The criterion is met from the second cycle on in both planes. Because $\overline{ee} \geq 0$, $K_{p}$ never decreases (test case C9), so without the upper bound of 60 it would keep growing for as long as any error remains. The freeze threshold of tab 3 stops the update once a cycle meets a chosen RMSE, for example at $K_{p} = 28.7$ with a threshold of ${0.5}^{\circ}$ (Table 2.8). Figure 2.11 shows tab 3 after the sweep and the adaptation."

P237A = r"During the real-time run the 3D arm moves with the clock in the chosen planes, and every chart that belongs to the movement follows it. With one plane chosen the arm moves only in that plane, which shows the flexion and the abduction of Problems 3 and 4 one at a time. At rest the arm hangs with a visible gap to the trunk, and with the see-through body the extension behind the trunk stays visible (Figure 2.4). Tab 4 shows the transversal phase angle, flexion against abduction at the same instant, and the phase plane of each plane (Figure 2.12). With $A_{sag}\sin(2\pi ft)$ against $A_{fro}\left( 1 - \cos(2\pi ft) \right)$ the target is an ellipse with half axes of $30^{\circ}$ and $10^{\circ}$ centred on $10^{\circ}$ of abduction, and the realized points lie on it once the transient has passed. The phase planes are closed loops of a periodic steady state. With the adaptation ticked the same run adapts the gains of both planes cycle by cycle, and tab 3 shows the cycle RMSE falling while $K_{p}$ rises (Figure 2.13). The real-time run gives the same numbers as the batch runs, because both use TTrackStepper (test case C12)."

P237B = r"The running RMSE shows how the RMSE of a run builds up. In the sagittal plane at 0.25 Hz it stays between ${0.39}^{\circ}$ and ${0.42}^{\circ}$ from the first cycle on and ends at ${0.400}^{\circ}$. In the frontal plane it never exceeds ${0.68}^{\circ}$, reached at 2.25 s at the end of the first rise, and ends at ${0.537}^{\circ}$. With the cosine target of the screenshot it started at $10^{\circ}$ and stayed above ${0.75}^{\circ}$ until about 6.7 s, so the shifted target also removes a start transient that only a long run could dilute. Start passive with both planes chosen releases the arm from $30^{\circ}$ in both planes (Figure 2.14). The sagittal arm enters the ${0.75}^{\circ}$ band at 0.47 s with an undershoot of ${0.748}^{\circ}$, and the stiffer frontal arm reaches the trunk at 0.43 s and rests there, the same curves as the batch test of Figure 2.5. In this mode the running RMSE measures the deviation from rest and falls as $1/\sqrt{t}$ once the arm rests, so it has no criterion to meet."

P238 = r"Table 2.8 collects further variations. Halving or doubling the time step changes the RMSE by less than ${0.001}^{\circ}$, so 1 ms is fine enough. Because the frontal target starts at rest, neither plane needs more than about 15 N m at 0.25 Hz, so torque limits of 20 and 30 N m change nothing. A limit of 10 N m lies below the 14.6 N m that holds the frontal arm at $20^{\circ}$ and below the 15 N m that the sagittal arm needs at $30^{\circ}$, so both loops saturate and the RMSE rises to ${5.49}^{\circ}$ and ${2.81}^{\circ}$ (test case C11). A sagittal amplitude of $60^{\circ}$ doubles the peak speed and gives the same picture as 0.5 Hz: an RMSE near the criterion and no settling time. A frontal amplitude of $30^{\circ}$, a target from $0^{\circ}$ to $60^{\circ}$, triples the peak speed and misses the criterion with ${1.56}^{\circ}$. Adaptation at 0.5 Hz lowers the cycle RMSE from ${0.77}^{\circ}$ to ${0.42}^{\circ}$ in the sagittal plane and from ${0.68}^{\circ}$ to ${0.30}^{\circ}$ in the frontal plane. The frontal gains $K_{p} = 15$, $K_{i} = 0$, $K_{d} = 1$ meet the criterion but rest on the trunk for 37 steps, the set that the grid search rejects (Section 2.2.3). Table 2.9 lists my own cases, and Figure 2.15 shows one of them on the program."

P24_TORQUE = r"The PID loop meets the criterion at the reference speed with modest gains, and the choice by the lowest peak torque avoids the large gains that would also pass. Two results need care when they are read. The frontal target of the handout screenshot, $10\cos(2\pi ft)$, asks the arm to go $10^{\circ}$ into the trunk in every cycle and to jump from $0^{\circ}$ to $10^{\circ}$ at $t = 0$, which gave a start torque of 100 N m in my first version. The shifted target $A(1 - \cos 2\pi ft)$ keeps the same $20^{\circ}$ swing inside the physical range, starts at rest and needs at most 14 N m, a realistic value for the shoulder. The body stop makes the same guarantee for any input: a frontal arm that undershoots rests on the trunk instead of passing through it, and the grid search rejects the gain sets that let this happen. The missing settling time of the sagittal plane at 0.5 and 1 Hz does not mean that the loop is unstable. The steady error is a sine whose amplitude grows with the speed, and once it exceeds the band of Equation 1.15 the error leaves the band every half cycle, so the definition gives no settling time although the RMSE at 0.5 Hz still meets the criterion."

P24_ADAPT = r"The gradient adaptation of Equations 1.16 and 1.17 restores the criterion at 1 Hz within two cycles in both planes. Its behaviour follows from the gradients: $\overline{ee}$ is never negative, so $K_{p}$ only grows and the bound is needed; $\overline{eI}$ averages out over a cycle of a sine error, so $K_{i}$ only moves while the error still carries the offset of the start; and $\overline{eD}$ nearly averages out as well, so $K_{d}$ hardly moves. The rule therefore reduces the error mostly by a stiffer proportional action, with larger torques as the price. This matches the MIT rule in the literature, which adapts towards a smaller error without a guarantee of stability for large learning rates [13]. In the real-time run the same stepper gives the same numbers, so the demonstration on the 3D view shows the results of this chapter and not a separate approximation."

P3_1 = r"I modelled the arm of my body (BW = 74 kg, BH = 171 cm, Dempster table) as one uniform rod about a fixed shoulder in each plane, with $m = 3.70$ kg, $l = 0.661$ m and $I_{o} = ml^{2}/3 = 0.539$ kg m², and derived the motion equation $I_{o}\ddot{\theta} = \tau - mg\frac{l}{2}\sin\theta - C\dot{\theta} - k\theta$ from the Lagrangian, with the trunk as a rigid stop at $0^{\circ}$ of abduction. The passive coefficients come from an iterative computational experiment that measures $\omega_{n}$ and $\zeta$ of the released arm and corrects $k$ and $C$ until the literature targets are met: $C = 6.049$ N m s/rad and $k = 17.400$ N m/rad in the sagittal plane and $C = 7.230$ N m s/rad and $k = 30.000$ N m/rad in the frontal plane, values whose sources support only their order of magnitude."

P3_2 = r"A PID controller chosen by a grid search for the lowest peak torque among the gain sets that meet the criterion without touching the body ($K_{p} = 10$, $K_{i} = 40$, $K_{d} = 0.1$ sagittal and $K_{p} = 10$, $K_{i} = 5$, $K_{d} = 1$ frontal) tracks the reference of the lecturer program at 0.25 Hz, with the frontal swing shifted to $0^{\circ}$ to $20^{\circ}$, with an RMSE of ${0.400}^{\circ}$ and ${0.537}^{\circ}$ and settling times of 0.089 s and 2.168 s. With fixed gains the RMSE grows with the movement speed and exceeds ${0.75}^{\circ}$ in the sagittal plane at 1 Hz, where the error leaves the settling band every half cycle. The gradient adaptation $p \leftarrow p - \eta_{p}\,\partial V/\partial p$ after every cycle restores the criterion from the second cycle on, mainly by raising $K_{p}$, which needs an upper bound because its gradient never changes sign."

P3_3 = r"The Delphi program combines the problems in one window with a detailed 3D arm that is visible on every tab, hangs clear of a see-through trunk at rest, and moves in real time in the sagittal plane, the frontal plane or both until Stop is pressed, actively with the PID loop or passively as a released arm, while every chart of the movement, including the running RMSE, follows it. The batch runs and the real-time run use the same numerical stepper, which a Free Pascal test with thirteen cases and an independent Python cross-check verify in continuous integration."

# ------------------------------------------------------------------ tables
# (table caption start, row index (0 = header), column index, Markdown)
CELLS = [
    ("Table 2.1", 6, 2, r"92 and 88 of 140 sets pass; default gains chosen"),
    ("Table 2.1", 7, 2, r"RMSE 0.4005 and 0.5368 deg, frontal $\tau(0) = 0$"),
    (
        "Table 2.1",
        9,
        2,
        r"last cycle RMSE 0.345 and 0.259 deg, $K_{p}$ never decreases",
    ),
    ("Table 2.1", 11, 1, r"Torque limit 10 N m, frontal"),
    ("Table 2.1", 11, 2, r"$|\tau| \leq 10$ N m reached, RMSE 2.809 deg"),
    ("Table 2.2", 1, 5, "0.557"),
    ("Table 2.2", 2, 5, "0.566"),
    ("Table 2.2", 3, 5, "0.537"),
    ("Table 2.2", 4, 5, "0.534"),
    ("Table 2.2", 5, 5, "0.554"),
    ("Table 2.4", 2, 1, "10, 5, 1"),
    ("Table 2.4", 2, 2, "0.5368"),
    ("Table 2.4", 2, 3, "0.4736"),
    ("Table 2.4", 2, 4, "2.168"),
    ("Table 2.4", 2, 5, "0.95"),
    ("Table 2.4", 2, 6, "14.15"),
    ("Table 2.4", 2, 7, "8.69"),
    ("Table 2.5", 4, 1, "0.40 and 0.54"),
    ("Table 2.6", 5, 3, "0.396"),
    ("Table 2.6", 5, 4, "0.396"),
    ("Table 2.6", 5, 5, "0.000"),
    ("Table 2.6", 5, 6, "14.25"),
    ("Table 2.6", 6, 3, "0.537"),
    ("Table 2.6", 6, 4, "0.474"),
    ("Table 2.6", 6, 5, "2.168"),
    ("Table 2.6", 6, 6, "14.15"),
    ("Table 2.6", 7, 3, "0.554"),
    ("Table 2.6", 7, 4, "0.497"),
    ("Table 2.6", 7, 5, "4.912"),
    ("Table 2.6", 7, 6, "14.30"),
    ("Table 2.6", 8, 3, "0.571"),
    ("Table 2.6", 8, 4, "0.511"),
    ("Table 2.6", 8, 5, "5.437"),
    ("Table 2.6", 8, 6, "15.50"),
    ("Table 2.7", 3, 2, "10, 5, 1"),
    ("Table 2.7", 3, 3, "22.95, 7.29, 1.003"),
    ("Table 2.7", 3, 4, "0.763"),
    ("Table 2.7", 3, 5, "0.259"),
    ("Table 2.7", 4, 2, "10, 5, 1"),
    ("Table 2.7", 4, 3, "22.81, 7.20, 1.003"),
    ("Table 2.7", 4, 4, "0.703"),
    ("Table 2.7", 4, 5, "0.261"),
    ("Table 2.8", 1, 2, r"RMSE 0.5366 deg, $t_{s}$ 2.168 s"),
    ("Table 2.8", 2, 2, r"RMSE 0.5368 deg, $t_{s}$ 2.168 s"),
    ("Table 2.8", 3, 2, r"unchanged (max 14.1 N m)"),
    ("Table 2.8", 4, 0, r"Torque limit 10 N m"),
    ("Table 2.8", 4, 1, r"RMSE 5.49 deg, $t_{s}$ 7.53 s (saturated)"),
    ("Table 2.8", 4, 2, r"RMSE 2.809 deg, $t_{s}$ 6.771 s (saturated)"),
    (
        "Table 2.8",
        5,
        2,
        r"$A_{fro} = 30^{\circ}$ (0 to $60^{\circ}$): RMSE 1.558 deg, no $t_{s}$, max 40.9 N m",
    ),
    ("Table 2.8", 6, 2, r"cycle RMSE 0.680 to 0.296 deg, $K_{p}$ 17.7"),
    ("Table 2.8", 7, 2, r"last cycle 0.420 deg, $K_{p}$ frozen at 12.9"),
    ("Table 2.9", 1, 2, "0.3744"),
    ("Table 2.9", 1, 3, "0.5127"),
    ("Table 2.9", 1, 4, "0.079 and 2.109"),
    (
        "Table 2.9",
        1,
        5,
        "Lightest arm, lowest RMSE. Damping ratio 0.88 and 0.87.",
    ),
    ("Table 2.9", 2, 2, "0.4089"),
    ("Table 2.9", 2, 3, "0.5447"),
    ("Table 2.9", 2, 4, "0.091 and 2.185"),
    (
        "Table 2.9",
        2,
        5,
        "RMSE 9.2 % and 6.2 % above case 1. Damping ratio 0.73 and 0.74.",
    ),
    ("Table 2.9", 3, 2, "0.4296"),
    ("Table 2.9", 3, 3, "0.5619"),
    ("Table 2.9", 3, 4, "0.101 and 2.221"),
    (
        "Table 2.9",
        3,
        5,
        "Largest Io (0.686 kg m²), highest RMSE, criterion met. Damping ratio 0.65.",
    ),
]

# new rows: (caption, row to copy, insert after row, [Markdown per cell])
ROWS = [
    (
        "Table 2.1",
        12,
        12,
        [
            "C13",
            "Frontal reference $A(1 - \\cos 2\\pi ft)$ and body stop at $0^{\\circ}$",
            "target 0 to 20 deg, released and tracking arm never below 0 deg, stepper equals SimulatePassive",
        ],
    ),
    (
        "Table 2.8",
        7,
        7,
        [
            "Frontal $K_{i} = 0$ ($K_{p}$ 15, $K_{d}$ 1)",
            "not tested",
            "RMSE 0.569 deg, $t_{s}$ 6.475 s, 37 steps on the body stop",
        ],
    ),
]


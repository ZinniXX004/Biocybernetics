"""Report changes of UI v3.1 (ISS-112): passive real-time run, running RMSE,
reference figures window, captions of the redrawn Figures 1.3 and 2.1.
Every replacement must match exactly once."""

P1, P2, P3 = "report_part1.md", "report_part2.md", "report_part3.md"


def rep(text, old, new, name):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{name}: {n} matches for {old[:70]!r}")
    return text.replace(old, new)


p1 = open(P1, encoding="utf-8").read()
p1 = rep(
    p1,
    "Figure 1.3. Closed loop of Problems 3 and 4: reference, PID controller, arm model and the gradient "
    "adaptation of $K_p$, $K_i$ and $K_d$ after every reference cycle.",
    "Figure 1.3. Closed loop of Problems 3 and 4: reference, PID controller, arm model and the gradient "
    "adaptation of $K_p$, $K_i$ and $K_d$ from the error, after every reference cycle or every sample. The "
    "RMSE and the settling time of Equation 1.15 are computed from the same error.",
    P1,
)
open(P1, "w", encoding="utf-8").write(p1)

p2 = open(P2, encoding="utf-8").read()
p2 = rep(
    p2,
    "ArmView.pas draws the arm with OpenGL, Unit1.pas is the main form and Unit2.pas shows the equation sheet, "
    "on which the equations used by the program are marked in yellow (Figure 2.3).",
    "ArmView.pas draws the arm with OpenGL, Unit1.pas is the main form, Unit2.pas shows the equation sheet, on "
    "which the equations used by the program are marked in yellow (Figure 2.3), and FigureViewer.pas shows the "
    "reference figures.",
    P2,
)
p2 = rep(
    p2,
    "Numerical routines are shown complete, and lines of user interface routines that only fill controls or "
    "write messages are replaced by a comment with their line range.",
    "Numerical routines are shown complete, and lines of user interface routines that only fill controls or "
    "write messages are replaced by a comment with their line range.\n\n"
    "Each part of the program starts from a figure that came with the problem, so the purple Ref. figures "
    "button (F2) opens a window with ten of them, one tab each: the problem text, the single pendulum, the "
    "segment weight and length tables and the screenshot of the lecturer program from the handout [@handout], "
    "and the Lagrangian method, the fourth order Runge-Kutta method, the PID loop, the tracking control code "
    "and the adaptive PID from the controller lecture [@ctrl1]. The figures are cropped from the source and "
    "scaled, not redrawn, and every tab names its source and the tab, equation and routine of the program "
    "that use it. F2 opens the figure of the active tab (the pendulum on tab 1, the PID loop on tab 2, the "
    "adaptive PID on tab 3 and the lecturer program on tab 4), and the same button on the equation sheet opens "
    "the Lagrangian method.",
    P2,
)
p2 = rep(
    p2,
    "Figure 2.1. Units of the program. Unit1 uses ShoulderModel for every computation and ArmView for the 3D "
    "view; the test program uses ShoulderModel alone.",
    "Figure 2.1. Units of the program. Unit1 uses ShoulderModel for every computation, ArmView for the 3D view, "
    "Unit2 for the equation sheet and FigureViewer for the reference figures; the test program uses "
    "ShoulderModel alone.",
    P2,
)
p2 = rep(
    p2,
    "A run is stopped as diverged when $|\\theta|$ exceeds $10^4$ degrees or is not a number.",
    "A run is stopped as diverged when $|\\theta|$ exceeds $10^4$ degrees or is not a number. SetPassive turns "
    "a stepper into the passive release of Problem 2 for the real-time run: it sets $\\theta$ to the release "
    "angle and $\\dot\\theta=0$, switches the adaptation off, and from then on Step applies $\\tau=0$ and "
    "takes the deviation $\\theta_0-\\theta$ from the rest angle as the error, so Equation 1.8 is integrated "
    "with the passive torque alone.",
    P2,
)
p2 = rep(
    p2,
    "@@CODE ShoulderModel.pas TTrackStepper.Step@@",
    "@@CODE ShoulderModel.pas TTrackStepper.SetPassive@@\n\n@@CODE ShoulderModel.pas TTrackStepper.Step@@",
    P2,
)
p2 = rep(
    p2,
    "Test case C12 steps a TTrackStepper sample by sample, as the real-time run does, and obtains the RMSE, the "
    "RMS torque, the largest torque, the settling time and the adapted gains of SimulateTracking exactly.",
    "With every stored sample it also stores the running RMSE, the RMSE of Equation 1.15 over the samples up "
    "to that time, which the error chart of tab 2 draws next to the error. Test case C12 steps a TTrackStepper "
    "sample by sample, as the real-time run does, and obtains the RMSE, the RMS torque, the largest torque, the "
    "settling time, the adapted gains and the stored running RMSE of SimulateTracking exactly, and in the "
    "passive mode the angles of SimulatePassive exactly, with no torque.",
    P2,
)
p2 = rep(
    p2,
    "Start in the root column runs both planes in real time until Stop is pressed. It reads the same inputs as "
    "the batch runs (subject, settings, $C$ and $k$, reference, gains and, if ticked, the adaptation settings "
    "of tab 3), checks them, and creates one TTrackStepper per plane.",
    "The root column has two real-time runs of both planes, which last until Stop is pressed. Start active "
    "tracks the reference with the PID loop; StartLive reads the same inputs as the batch runs (subject, "
    "settings, $C$ and $k$, reference, gains and, if ticked, the adaptation settings of tab 3), checks them, "
    "and creates one TTrackStepper per plane. Start passive is the passive movement test of Problem 2 in real "
    "time: both arms are released from the release angle of tab 1 with $\\tau=0$ and return to rest through "
    "$C\\dot\\theta$ and $k(\\theta-\\theta_0)$ (SetPassive). Its angles also fill the passive chart of tab 1, "
    "and the error chart shows the deviation from rest.",
    P2,
)
p2 = rep(
    p2,
    "Every 10 ms of simulated time a point is added to the charts of tabs 2, 3 and 4, the time axes scroll over "
    "the last 10 s, and each closed cycle adds its RMSE and gains to the cycle charts.",
    "Every 10 ms of simulated time a point is added to the charts of tabs 2, 3 and 4, together with the running "
    "RMSE of each stepper on the error chart, the time axes scroll over the last 10 s, and each closed cycle "
    "adds its RMSE and gains to the cycle charts.",
    P2,
)
p2 = rep(
    p2,
    "@@CODE Unit1.pas TForm1.btnLiveStartClick | if FLiveAdapt then >> END >> message to the log: frequency, "
    "gains, adaptation@@",
    "@@CODE Unit1.pas TForm1.StartLive | if APassive then #3 >> END >> message to the log: release angle or "
    "frequency, gains, adaptation@@\n\n@@CODE Unit1.pas TForm1.AddLivePoint@@",
    P2,
)
p2 = rep(
    p2,
    "| C12  | Sample by sample stepper (real-time run) against SimulateTracking  | RMSE, torques, $t_s$ and adapted "
    "gains equal               |",
    "| C12  | Sample by sample stepper (real-time run) against SimulateTracking and SimulatePassive | RMSE, "
    "running RMSE, torques, $t_s$, adapted gains and passive angles equal |",
    P2,
)
p2 = rep(
    p2,
    "The real-time run gives the same numbers as the batch runs, because both use TTrackStepper (test case "
    "C12).",
    "The real-time run gives the same numbers as the batch runs, because both use TTrackStepper (test case "
    "C12).\n\n"
    "The running RMSE shows how the RMSE of a run builds up. In the sagittal plane at 0.25 Hz it stays between "
    "$0.38^\\circ$ and $0.50^\\circ$ from the first cycle on and ends at $0.400^\\circ$. In the frontal plane "
    "it starts at $10^\\circ$, the initial error of the cosine reference, falls to $1.06^\\circ$ at 3 s and "
    "crosses $0.75^\\circ$ only after about 6.7 s, so the frontal RMSE of $0.703^\\circ$ over 8 s meets the "
    "criterion only because the run is long enough to dilute the start transient. Start passive releases both "
    "arms from $30^\\circ$ (Figure 2.15). The sagittal arm enters the $0.75^\\circ$ band at 0.47 s with an "
    "undershoot of $0.748^\\circ$, and the stiffer frontal arm at 0.56 s after an undershoot of $0.752^\\circ$, "
    "the same curves as the batch test of Figure 2.5. In this mode the running RMSE measures the deviation from "
    "rest and falls as $1/\\sqrt t$ once the arm rests, so it has no criterion to meet.\n\n"
    "![](fig/ph_live_passive.png){width=16cm}\n\n"
    '::: {custom-style="Caption Text"}\n'
    "Figure 2.15. Start passive: both arms released from $30^\\circ$ in real time, tab 1 with the passive chart "
    "and the error chart with the running RMSE.\n"
    ":::",
    P2,
)
open(P2, "w", encoding="utf-8").write(p2)

p3 = open(P3, encoding="utf-8").read()
p3 = rep(
    p3,
    "moves in real time with both planes until Stop is pressed, while every chart of the movement follows it.",
    "moves in real time with both planes until Stop is pressed, actively with the PID loop or passively as a "
    "released arm, while every chart of the movement, including the running RMSE, follows it.",
    P3,
)
open(P3, "w", encoding="utf-8").write(p3)
print("patched")

"""Sources and captions of the 8 reference figures of Assignment 5."""

S_SHEET = (
    'Problem sheet "Knee joint model parameter identification", Biocybernetics (EB234701), '
    "Department of Biomedical Engineering, ITS"
)
S_CE2 = (
    'Course lecture slides "Control Engineering in Biomedical Application 2: Closed Control of '
    'Gait Restoration by Functional Electrical Stimulation (FES)", Biocybernetics (EB234701), '
    "Department of Biomedical Engineering, ITS"
)
EMB = " (picture as embedded in the sheet)."

# file, tab caption, title, use in the program, source
FIGS = [
    (
        "ref01_pendulum_test",
        "R1 Pendulum test",
        "Pendulum test of the knee: the shank and foot swing down from the horizontal, knee angle theta knee",
        "In this program: the 3D view on top of every tab and KneePose (KneeModel.pas). The knee angle is "
        "measured from the horizontal as in this figure, so gravity acts with cos theta in Equation 1.3 and "
        "the leg rests near 73 deg.",
        S_SHEET + EMB + " Report reference [4].",
    ),
    (
        "ref02_knee_angle_data",
        "R2 Knee angle data",
        "Measured knee angle of the pendulum test (deg against s): release, damped swings and rest near 73 deg",
        "In this program: tab 1 (Knee joint identification). Load data reads this kind of record from "
        "passsive2 (1).DAT, DetectTrials finds the three releases, and the measured curve is the system "
        "output x that the model has to follow.",
        S_SHEET + EMB + " Report reference [4].",
    ),
    (
        "ref03_leg_model",
        "R3 Leg model",
        "Musculoskeletal model of the leg (hip, knee, ankle, segment masses, passive torques) and the motion equation",
        "In this program: tab 2 (Torque, phase plane and residual), Deriv and PassiveTorque (KneeModel.pas). "
        "The shank and foot below the knee form the single segment of Equation 1.3; its passive torque tau_p "
        "is Equation 1.4 of the sheet. The same leg diagram is in the sheet.",
        S_CE2 + ", slide 53 (whole slide). Report reference [14].",
    ),
    (
        "ref04_lse_loop",
        "R4 LSE loop",
        "Least Squared Error identification: system and model driven by the same input, squared error, adaptation algorithm",
        "In this program: Identify, START REAL-TIME and TKneeIdentifier.Step (KneeModel.pas). The data file is "
        "the system output x, the simulated knee angle the model output y, J = 1/2 sum e^2 the squared error, "
        "and the gradient step of Equation 2.5 the adaptation algorithm.",
        S_SHEET + EMB + " Report reference [4].",
    ),
    (
        "ref05_error_surface",
        "R5 Gradient descent",
        "Objective function J(w) over two parameters: gradient descent towards the minimum",
        "In this program: tab 1, charts of J and of the parameters per iteration, Evaluate (gradient by "
        "sensitivities) and Equation 1.8. J of the knee model has two minima (ISS-102), so the start values "
        "and mu0 decide where the descent ends.",
        S_SHEET + EMB + " Report reference [4].",
    ),
    (
        "ref06_lse_example",
        "R6 LSE example",
        "LSE example of the sheet: model frequency adapted to a sine of 1.68 Hz, error and adaptation coefficient",
        "In this program: tab 3 (LSE example, sine frequency) and RunLseDemo (LseDemo.pas). The defaults of the "
        "tab reproduce these charts: f reaches 1.68 Hz, the error vanishes and mu(k) = mu0 / (1 + k / tau) "
        "decays.",
        S_SHEET + EMB + " Report reference [4].",
    ),
    (
        "ref07_gradient_adaptation",
        "R7 Gradient rule (add.)",
        "Parameter adaptation by gradient descent: objective V = 1/2 (target - obtained)^2 and update rule",
        "In this program (additional reference): the same objective and update rule as Equations 1.7 and 1.8, "
        "used in the lecture to adapt controller parameters; here they adapt the passive torque parameters.",
        S_CE2 + ", slide 63 (whole slide). Report reference [14].",
    ),
    (
        "ref08_passive_test",
        "R8 Passive test (add.)",
        "Response of the knee and ankle joint during the passive test",
        "In this program (additional reference): the knee response of the lecture shows the same damped swing "
        "to a rest angle as the data of tab 1 (R2).",
        S_CE2 + ", slide 59 (whole slide). Report reference [14].",
    ),
]

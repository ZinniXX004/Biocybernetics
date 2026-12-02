"""Sources and captions of the 14 reference figures of Assignment 4."""

S_MPC = (
    'Course lecture slides "Model Predictive Control", Biocybernetics (EB234701), '
    "Department of Biomedical Engineering, ITS"
)
S_SSR = (
    'Course lecture slides "State Space Model Program: Ho-Kalman Step Response Model '
    'Realization", Biocybernetics (EB234701), Department of Biomedical Engineering, ITS'
)
S_SHEET = (
    'Assignment sheet "MPC Experimental Steps", Biocybernetics (EB234701), Department of '
    "Biomedical Engineering, ITS"
)
S_EXE = (
    'Lecturer program MPC.exe (course material "MPC Simulator"), screenshot of the '
    "running program, window content cropped"
)
MASKED = (
    " The lecturer's initials in the window title are masked, as in the rest of the "
    "repository."
)
ADD = "Additional reference: "

# file, tab caption, title, use in the program, source
FIGS = [
    (
        "ref01_mpc_structure",
        "R1 MPC",
        "Structure of model predictive control: model, observer, control and target calculation",
        "In this program: the three tabs build the parts of this structure. Tab 1 makes the discrete "
        "model, tab 2 identifies a model from step data and tab 3 designs the observer that gives the "
        "state estimate to the control calculation. The control calculation itself is not one of the "
        "assignment problems.",
        S_MPC + ", slide 16 (whole slide). Report reference [1].",
    ),
    (
        "ref02_ss_block",
        "R2 Continuous model",
        "Continuous-time state-space model with the matrices A, B, C and D, given with Problem 1",
        "In this program: tab 1 (Problem 1). The matrices of this block diagram are the editable "
        "continuous model; Discretise turns them into Ad, Bd, Cd and Dd.",
        S_SHEET + ", Problem 1 (picture as embedded in the sheet).",
    ),
    (
        "ref03_bilinear",
        "R3 Bilinear",
        "Discretisation by the bilinear substitution s = (2/T)(z - 1)/(z + 1): Ad, Bd, Cd and Dd",
        "In this program: tab 1, button Discretise. MPCModel.pas evaluates the Ad and Bd formulas of "
        "this slide, which the problem sheet repeats, with T = 0.001 s; Cd = C and Dd = D.",
        S_MPC + ", slide 11 (whole slide). Report reference [1].",
    ),
    (
        "ref04_step_model",
        "R4 Step response",
        "Step response model: the impulse response h(i) = S(i) - S(i-1) of the unit step response S",
        "In this program: tab 2 (and tab 1). The Markov parameters that fill the Hankel matrix are "
        "taken from the step data by this difference; with the pulse option off, the impulse "
        "response of tab 1 is the same sequence.",
        S_MPC + ", slide 12 (whole slide). Report reference [1].",
    ),
    (
        "ref05_ssr_hankel",
        "R5 Hankel",
        "Ho-Kalman step response model realisation, steps 1 to 3: Hankel matrices and the "
        "factors Ok and Cl",
        "In this program: tab 2, button Ho-Kalman (SVD). The Hankel matrix of the Markov "
        "parameters and its factorisation into the extended observability matrix Ok and "
        "controllability matrix Cl are the first steps of the realisation in MPCModel.pas.",
        S_SSR + ", page 1 (whole page). Report reference [5].",
    ),
    (
        "ref06_ssr_svd",
        "R6 SVD",
        "Ho-Kalman step 4: singular value decomposition, shifted Hankel matrix and pseudo-inverse "
        "giving A, B, C and D",
        "In this program: tab 2. The SVD of the Hankel matrix (one-sided Jacobi, MPCModel.pas) gives "
        "Ok and Cl; A follows from the shifted Hankel matrix with the pseudo-inverses, B is the "
        "first block column of Cl, C the first block row of Ok and D = g0. The singular values are "
        "plotted to choose the model order.",
        S_SSR + ", page 2 (whole page). Report reference [5].",
    ),
    (
        "ref07_observer_block",
        "R7 Observer",
        "Observer with gain Kob: plant model corrected by the output error, given with Problem 3",
        "In this program: tab 3 (Problem 3). Compute Kob finds the gain of this diagram by pole "
        "placement; Simulate observer runs the plant and this observer side by side and plots the "
        "estimation error.",
        S_SHEET + ", Problem 3 (picture as embedded in the sheet).",
    ),
    (
        "ref08_observer_error",
        "R8 Error and poles",
        "Observer error against the open-loop prediction, and placement of the eigenvalues of "
        "Am - Kob Cm",
        "In this program: tab 3. The observer error and the open-loop error are the two curves of "
        "the error chart; Compute Kob places the eigenvalues of Am - Kob Cm at the observer poles "
        "of the sheet (0.8 and 0.7) and lists them.",
        S_MPC + ", slide 25 (whole slide). Report reference [1].",
    ),
    (
        "ref09_discrete_ss",
        "R9 Discrete model",
        ADD
        + "state equations of a discrete-time system and the dimensions of A, B, C and D",
        "In this program: tab 1. The step and impulse responses iterate x(k+1) = Ad x(k) + Bd u(k), "
        "y(k) = Cd x(k) + Dd u(k) with the matrices of R3.",
        S_MPC + ", slide 10 (whole slide). Report reference [1].",
    ),
    (
        "ref10_lecturer_discretisation",
        "R10 MPC.exe 1",
        ADD
        + "lecturer program MPC.exe, Discretization page with step and impulse responses",
        "In this program: comparison for tab 1 (report Section 2.3.4). The lecturer program plots "
        "the responses of its own example systems; tab 1 computes the systems of Problem 1."
        + MASKED,
        S_EXE + ".",
    ),
    (
        "ref11_lecturer_ssmodel",
        "R11 MPC.exe 2",
        ADD
        + "lecturer program MPC.exe, State Space Model page (Ho-Kalman realisation)",
        "In this program: comparison for tab 2 (report Section 2.3.4). The step and impulse "
        "responses and the identified matrices correspond to the step data chart, the Markov "
        "parameter chart and the model grid of tab 2." + MASKED,
        S_EXE + ".",
    ),
    (
        "ref12_plant_observer",
        "R12 Plant and observer",
        ADD
        + "the observer receives the input u(t) and the measured output y(t) and gives the "
        "state estimate",
        "In this program: tab 3. The observer gets the same input and output as the plant; the "
        "true state is known here only because the plant is simulated, so the error can be "
        "plotted.",
        S_SHEET + ", Problem 3 (picture as embedded in the sheet).",
    ),
    (
        "ref13_mpc_observer",
        "R13 Observer in MPC",
        ADD + "discrete observer inside the predictive controller",
        "In this program: background for tab 3. The lecturer's design runs the observer of R7 in "
        "discrete form and feeds the estimate to the state feedback; the sheet asks only for the "
        "gain, so tab 3 simulates the observer without the controller.",
        S_MPC + ", slide 21 (whole slide). Report reference [1].",
    ),
    (
        "ref14_lecturer_observer",
        "R14 MPC.exe 3",
        ADD + "lecturer program MPC.exe, Observer page",
        "In this program: comparison for tab 3 (report Section 2.3.4). The lecturer program "
        "prints Kob for its own poles and runs the observer inside the MPC loop; tab 3 places the "
        "poles of Problem 3." + MASKED,
        S_EXE + ".",
    ),
]

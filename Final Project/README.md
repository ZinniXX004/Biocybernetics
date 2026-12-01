<a id="top"></a>

<div align="center">

# Final Project: Shoulder Joint Movement Model Simulation

[![FP regression](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/fp-model-regression.yml/badge.svg)](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/fp-model-regression.yml)
[![Delphi](https://img.shields.io/badge/RAD%20Studio-Delphi%2013%20Florence%20CE-B71C1C)](#build-and-run)
[![Status](https://img.shields.io/badge/status-done-2E7D32)](#overview)

[Overview](#overview) ·
[Problems](#problems-and-where-i-answer-them) ·
[Equations](#the-equations) ·
[Findings](#what-i-found) ·
[Program](#program) ·
[Reference figures](#reference-figures) ·
[Results](#results) ·
[Build](#build-and-run)

</div>

<img alt="Final Project: tracking of the sagittal and frontal references at 0.25 Hz with the PID gains of the grid search, joint torque and error" src="docs/img/track.png" width="100%">

## Overview

|              |                                                                                                                                                           |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Course**   | Biocybernetics (EB234701), Class Q, Department of Biomedical Engineering, ITS                                                                             |
| **Student**  | Jeremia Christ Immanuel Manalu (5023231017)                                                                                                               |
| **Lecturer** | Course lecturer                                                                                                                                           |
| **Task**     | Model the shoulder joint in the sagittal and frontal plane, identify its passive torque, and track a movement with a PID controller that adapts its gains |
| **Subject**  | body weight 74 kg, body height 171 cm                                                                                                                     |
| **Program**  | `Project1`: OpenGL arm in a root column with an active and a passive real-time run in the sagittal plane, the frontal plane or both, four tabs, equation sheet, reference figures |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Problems and where I answer them

| #   | Problem                                                             | Report                               | Code                                                                                    |
| --- | ------------------------------------------------------------------- | ------------------------------------ | --------------------------------------------------------------------------------------- |
| 1   | Motion equation of the shoulder joint (single pendulum, Lagrangian) | Sections 1.2, 1.3 and 2.2.1          | `BuildArm`, `JointAccel`, `RKNStep`                                                     |
| 2   | Passive joint torque by an iterative computational experiment       | Sections 1.4 and 2.2.2, 2.3.2        | `SimulatePassive`, `MeasureFreeResponse`, `IdentifyPassive`, `TTrackStepper.SetPassive` |
| 3   | Active joint torque by PID control                                  | Sections 1.6 and 2.2.3, 2.3.3        | `TTrackStepper.Step`, `SimulateTracking`, `GridSearchGains`                             |
| 4   | Other movement speeds and adaptation of the controller parameters   | Sections 1.7 and 2.2.4, 2.3.5, 2.3.6 | `TTrackStepper.CloseCycle`, `ClampGains`, `SimulateTracking`                            |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## The equations

The arm is one uniform rod per plane, pinned at the shoulder, with the mass and length of upper arm, forearm and hand from the tables of the handout.

```math
m=\frac{(p_{ua}+p_{la}+p_h)\,BW}{100},\qquad l=\frac{(17.20+15.70+5.75)\,BH}{100},\qquad I_o=\frac{ml^2}{3}
```

```math
I_o\ddot\theta=\tau-mg\frac l2\sin\theta-C\dot\theta-k(\theta-\theta_0)
```

The passive test releases the arm without torque. The program measures the damped period and the logarithmic decrement and corrects C and k until the free response has the natural frequency and damping ratio of the literature targets.

```math
k_{j+1}=k_j+I_o\left(\omega_t^2-\omega_{n,j}^2\right),\qquad C_{j+1}=C_j+2I_o\left(\zeta_t\omega_t-\zeta_j\omega_{n,j}\right)
```

The PID controller follows a sine reference in the sagittal plane and a cosine reference in the frontal plane. Its gains move against the gradient of the mean squared error, per cycle or per sample, inside fixed bounds.

```math
\tau_n=K_pe_n+K_i\sum_k e_kh+K_d\frac{e_n-e_{n-1}}h,\qquad p_{c+1}=p_c-\eta_p\frac{\partial V}{\partial p},\qquad V=\frac1{2N}\sum e_n^2
```

The integration is the Runge-Kutta-Nyström method of the lecture with h = 1 ms. The loop of Problems 3 and 4:

<img alt="Closed loop of Problems 3 and 4 with the gradient adaptation of the PID gains" src="docs/img/loop.png" width="85%">

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## What I found

| Finding                                                 | Detail                                                                                                                                                                                                                                             |
| ------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Two corrections identify C and k                        | From C = 0.5 and k = 1 the free response reaches the targets (7.39 and 8.83 rad/s, ζ = 0.76) within 0.3 % after one correction and exactly after two. Sagittal C = 6.05 N m s/rad, k = 17.4 N m/rad. Frontal C = 7.23, k = 30.0.                   |
| The literature only supports C and k                    | The targets come from published shoulder stiffness and damping values. They give a plausible order of magnitude, not a measurement of my own arm.                                                                                                  |
| The frontal start needs 100 N m                         | The cosine reference starts at 10° while the arm rests at 0°. The proportional term turns this step into Kp times 10° at t = 0, so the torque peaks at 100 N m and falls to 8 N m after 0.1 s. A torque limit of 30 N m removes the peak and raises the RMSE to 0.84°. |
| The frontal RMSE meets the criterion only on a long run | The running RMSE of the frontal plane starts at 10° and drops below 0.75° only after about 6.7 s. The 0.703° of the 8 s run is diluted start transient, the RMSE after settling is 0.33°.                                                          |
| No settling time in the sagittal plane above 0.25 Hz    | At 0.5 and 1 Hz the tracking error stays above the 0.75° band, so Equation 1.15 has no settling time. The lag of the loop is almost a constant time, so the error grows with the speed.                                                            |
| Adaptation mostly raises Kp                             | At 1 Hz the last cycle RMSE falls from 1.68° to 0.35° (sagittal) and from 1.89° to 0.19° (frontal). Kp grows to 42 and 32, Ki hardly moves and Kd stays small.                                                                                            |
| The passive real-time run equals the batch test         | Released from 30°, the sagittal arm enters the 0.75° band at 0.47 s and the frontal arm at 0.56 s. Test case C12 shows that the stepper of the real-time run gives the angles of SimulatePassive exactly.                                          |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Program

| Unit                                                                     | Role                                                                                                                            |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| [`ShoulderModel.pas`](Program/ShoulderModel.pas)                         | Numerical unit without UI: arm, RKN step, passive test and identification, PID loop with adaptation, grid search, TTrackStepper |
| [`ArmView.pas`](Program/ArmView.pas)                                     | OpenGL arm with humeral head, elbow, palm, fingers and thumb, joint axes, angle arcs, planes, labels and HUD                    |
| [`Unit1.pas`](Program/Unit1.pas) / `.dfm`                                | Main form: 3D column with the real-time runs, four tabs, message log, export                                                    |
| [`Unit2.pas`](Program/Unit2.pas) / `.dfm`                                | Equation sheet (LaTeX sheet stored in the form, used equations in yellow)                                                       |
| [`FigureViewer.pas`](Program/FigureViewer.pas) / `.dfm`                  | Reference figures of the handout and the controller lecture                                                                     |
| [`Verification/TestShoulder.dpr`](Program/Verification/TestShoulder.dpr) | FPC test of the numerical unit, run by CI (exit code = failed checks), with `crosscheck.py` as independent RK4 reference        |

| Part                          | Controls                                                                                         | Shows                                                                       |
| ----------------------------- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------- |
| 3D column (always visible)    | planes of the run (sagittal only, frontal only, both), Start active, Start passive, Stop, Replay, Pause, adaptation, target arm, planes, labels, camera | the left arm in the chosen planes, target arm, time and run state |
| Tab 1, Model and Passive Test | subject, segment table, release angle, C and k, Identify                                         | arm parameters, free response, iterations of C and k                        |
| Tab 2, PID Tracking           | reference, gains, settings, grid search                                                          | flexion, abduction, joint torque, error with running RMSE, performance card |
| Tab 3, Speed and Adaptation   | speed sweep, adaptation mode, rates, bounds                                                      | RMSE per speed, RMSE and gains per cycle, target and realized angle         |
| Tab 4, Phase Plots            |                                                                                                  | transversal phase angle and phase plane of both planes                      |

Keyboard and mouse. F1 opens the equation sheet. F2 opens the reference figure of the active tab. Over a chart the wheel zooms, a drag pans, and a double click restores the view. Esc closes the equation sheet and the figure window.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Reference figures

The purple **Ref. figures** button of the toolbar, the same button on the equation sheet and F2 open a window with one tab per figure. Each tab shows the figure, the part of the program that uses it and its source. The pictures are stored as PNG in [`Program/FigureViewer.dfm`](Program/FigureViewer.dfm), so they are visible in the Form Designer. They are excerpts reproduced unchanged (cropped and scaled only) for study. In the screenshot of the lecturer program the initials in the window title are masked, as everywhere in this repository (ISS-112). The scripts that cut the figures and write the form are in [`Report/source/revisions/figures`](Report/source/revisions/figures).

| Figure | Content                                        | Source                          | Opened by          |
| ------ | ---------------------------------------------- | ------------------------------- | ------------------ |
| R1     | The four problems of the Final Project         | Handout [1], page 1             |                    |
| R2     | Single pendulum (uniform rod) model of the arm | Handout [1], page 2             | Tab 1, F2          |
| R3     | Segment weights as percentage of body weight   | Handout [1], page 3             |                    |
| R4     | Segment lengths as percentage of body height   | Handout [1], page 3             |                    |
| R5     | Lagrangian method                              | Controller slides [2], slide 19 | Equation sheet, F2 |
| R6     | Fourth-order Runge-Kutta method                | Controller slides [2], slide 20 |                    |
| R7     | PID controller in a closed loop                | Controller slides [2], slide 23 | Tab 2, F2          |
| R8     | Tracking control and discrete PID code         | Controller slides [2], slide 45 |                    |
| R9     | Adaptive PID by gradient descent               | Controller slides [2], slide 47 | Tab 3, F2          |
| R10    | Lecturer program, Sag-Front run                | Handout [1], page 2             | Tab 4, F2          |

[1] Project assignment "Shoulder Joint Movement Model Simulation", Biocybernetics (EB234701), Department of Biomedical Engineering, ITS, 2026.
[2] Lecture slides "Control Engineering in Biomedical Application 1: Controller", Biocybernetics (EB234701), Department of Biomedical Engineering, ITS.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Results

PID tracking at 0.25 Hz, 8 s, h = 1 ms, band 0.75°.

| Plane    | Kp, Ki, Kd   | RMSE (deg) | RMSE after ts (deg) | ts (s) | max torque (N m)        |
| -------- | ------------ | ---------- | ------------------- | ------ | ----------------------- |
| Sagittal | 10, 40, 0.1  | 0.400      | 0.389               | 0.089  | 15.3                    |
| Frontal  | 10, 20, 0.25 | 0.703      | 0.331               | 0.148  | 100.2 (8.0 after 0.1 s) |

Other speeds with the same gains.

| f (Hz) | RMSE sagittal (deg) | RMSE frontal (deg) |
| ------ | ------------------- | ------------------ |
| 0.10   | 0.163               | 0.642              |
| 0.25   | 0.400               | 0.703              |
| 0.50   | 0.722               | 0.775              |
| 1.00   | 1.324               | 0.870              |

Adaptation at 1 Hz, 20 s, per cycle.

| Plane    | End Kp, Ki, Kd      | First cycle RMSE (deg) | Last cycle RMSE (deg) |
| -------- | ------------------- | ---------------------- | --------------------- |
| Sagittal | 41.81, 40.02, 0.140 | 1.678                  | 0.345                 |
| Frontal  | 31.93, 20.02, 0.001 | 1.894                  | 0.191                 |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Build and run

1. Open `Program/Project1.dproj` in RAD Studio Delphi 13 Florence CE.
2. Build (Shift+F9) and run (F9). The program needs OpenGL 1.1, which every Windows graphics driver provides.
3. The numerical test runs without Delphi:

```bash
cd "Final Project/Program/Verification"
fpc -O2 -Fu.. -FU. -FE. TestShoulder.dpr
./TestShoulder > actual.txt
diff --strip-trailing-cr TestShoulder_output.txt actual.txt
python crosscheck.py actual.txt
```

The report is built from Markdown by `Report/source/build_report.py` into the Word file of `Report/`.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Notes and issues

The changes of every session are in [CHANGELOG.md](../CHANGELOG.md) and the problems with their resolution in [ISSUES.md](../ISSUES.md), mainly ISS-111 (3D view at the root and real-time run) and ISS-112 (passive real-time run, running RMSE, reference figures, report fixes).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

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

|              |                                                                                                                                                                                   |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Course**   | Biocybernetics (EB234701), Class Q, Department of Biomedical Engineering, ITS                                                                                                     |
| **Student**  | Jeremia Christ Immanuel Manalu (5023231017)                                                                                                                                       |
| **Lecturer** | Course lecturer                                                                                                                                                                   |
| **Task**     | Model the shoulder joint in the sagittal and frontal plane, identify its passive torque, and track a movement with a PID controller that adapts its gains                         |
| **Subject**  | body weight 74 kg, body height 171 cm                                                                                                                                             |
| **Program**  | `Project1`: OpenGL arm in a left column with closed elliptic-cylinder trunk, active and passive real-time runs with live parameter editing, four tabs, equation sheet, reference figures |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Problems and where I answer them

| #   | Problem                                                             | Report                               | Code                                                                                            |
| --- | ------------------------------------------------------------------- | ------------------------------------ | ----------------------------------------------------------------------------------------------- |
| 1   | Motion equation of the shoulder joint (single pendulum, Lagrangian) | Sections 1.2, 1.3 and 2.2.1          | `BuildArm`, `JointAccel`, `RKNStep`, `ApplyBodyStop`, `PlaneROMDeg`                             |
| 2   | Passive joint torque by an iterative computational experiment       | Sections 1.4 and 2.2.2, 2.3.2, 2.3.9 | `SimulatePassive`, `MeasureFreeResponse`, `IdentifyPassive`, `DampingForZeta`                   |
| 3   | Active joint torque by PID control                                  | Sections 1.6 and 2.2.3, 2.3.3, 2.3.10 to 2.3.13, R.2 | `DefaultReference`, `CenteredFrontalReference`, `FrontalStopDeg`, `ReferenceDegAtPhase`, `TTrackStepper`, `SimulateTracking`, `GridSearchGains` |
| 4   | Other movement speeds and adaptation of the controller parameters   | Sections 1.7 and 2.2.4, 2.3.5, 2.3.6 | `TTrackStepper.CloseCycle`, `ClampGains`, `SimulateTracking`                                    |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## The equations

The arm is one uniform rod per plane, pinned at the shoulder, with the mass and length of upper arm, forearm and hand from the tables of the handout.

```math
m=\frac{(p_{ua}+p_{la}+p_h)\,BW}{100},\qquad l=\frac{(17.20+15.70+5.75)\,BH}{100},\qquad I_o=\frac{ml^2}{3}
```

```math
I_o\ddot\theta=\tau-mg\frac l2\sin\theta-C\dot\theta-k(\theta-\theta_0)
```

The angle is 0 when the arm hangs. In the sagittal plane a negative angle is extension. In the frontal plane the default centered symmetric mode places the rigid body stop at -4.5° (calibrated analytically against the 3D upper limb so the middle finger first touches the trunk at -4.512°, leaving +0.332 cm clearance at -4.0°). The backward-compatible shifted 1-cos mode (ISS-116) keeps the body stop at 0°. The rigid stop is applied after every frontal step with a Newtonian restitution coefficient e in [0, 1) (default e = 0, inelastic). Release and active start angles are bounded by the AAOS (1965) normative shoulder range of motion, from -60° to 180° in the sagittal plane and from the active body stop (-4.5° centered or 0° shifted) to 180° in the frontal plane.

```math
\theta<\theta_{\text{stop}}\ \Rightarrow\ \theta=\theta_{\text{stop}},\quad \dot\theta^{+}=-e\,\dot\theta^{-}\ \ (\dot\theta^{-}<0),\quad e\in[0,1),\quad \theta_{\text{stop}}\in\{-4.5^{\circ},0^{\circ}\}\qquad\text{(frontal plane only)}
```

The passive test releases the arm without torque. The program measures the damped period and the logarithmic decrement and corrects C and k until the free response has the natural frequency and damping ratio of the literature targets. The identification runs without the body stop.

```math
k_{j+1}=k_j+I_o\left(\omega_t^2-\omega_{n,j}^2\right),\qquad C_{j+1}=C_j+2I_o\left(\zeta_t\omega_t-\zeta_j\omega_{n,j}\right)
```

The PID controller follows a sine reference in the sagittal plane with independent frequency f_sag. In the frontal plane I provide two selectable reference modes. The default Centered sym. mode uses a zero-mean sinusoid with editable amplitude A_fro (default 4°, bounded by 4.5°) and phase phi_fro (default 90°, giving a closed 1:1 ellipse centered at the origin (0, 0) of the transversal plot), while automatically synchronising Start front. to r_fro(0) so the run begins with zero torque step. The Shifted 1-cos mode (ISS-116) preserves the earlier 0° to 20° trajectory (A_fro = 10°, StopDeg = 0°). When a frequency is edited during a live run at t0, the stepper anchors the accumulated phase modulo 2π so r(t) stays continuous without a torque spike, and amplitude or phase edits reset the derivative term for one sample. Gains move against the gradient of the mean squared error, per cycle or per sample, inside fixed bounds.

```math
r_{sag}=A_{sag}\sin\bigl(\phi_{sag}(t)\bigr),\qquad r_{fro}=\begin{cases}A_{fro}\sin\bigl(\phi_{fro}(t)+\varphi_{fro}\bigr),&\text{Centered sym. }[-A_{fro},+A_{fro}]\\A_{fro}\bigl(1-\cos\phi_{fro}(t)\bigr),&\text{Shifted 1-cos }[0,2A_{fro}]\end{cases},\qquad \phi(t)=\phi_{\text{base}}+2\pi f_{\text{new}}(t-t_0)
```

```math
\tau_n=K_pe_n+K_i\sum_k e_kh+K_d\frac{e_n-e_{n-1}}h,\qquad p_{c+1}=p_c-\eta_p\frac{\partial V}{\partial p},\qquad V=\frac1{2N}\sum e_n^2
```

The integration is the Runge-Kutta-Nyström method of the lecture with h = 1 ms. The loop of Problems 3 and 4:

<img alt="Closed loop of Problems 3 and 4 with the gradient adaptation of the PID gains" src="docs/img/loop.png" width="85%">

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## What I found

| Finding                                              | Detail                                                                                                                                                                                                                                                  |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Two corrections identify C and k                     | From C = 0.5 and k = 1 the free response reaches the targets (7.39 and 8.83 rad/s, ζ = 0.76) within 0.3 % after one correction and exactly after two. Sagittal C = 6.05 N m s/rad, k = 17.4 N m/rad. Frontal C = 7.23, k = 30.0.                        |
| The literature only supports C and k                 | The targets come from published shoulder stiffness and damping values. They give a plausible order of magnitude, not a measurement of my own arm.                                                                                                       |
| The trunk stops the frontal arm at 0°                | Released from 30°, the free frontal arm would undershoot to −0.75°, inside the trunk. With the body stop it reaches 0° after 0.43 s and rests there, because the spring and the gravity moment both vanish at 0°.                                       |
| The shifted frontal target needs no start peak       | The cosine target of the screenshot started at 10° while the arm rests at 0°, which gave a torque of 100 N m at t = 0. The target 10 (1 − cos 2πft) starts at rest, so τ(0) = 0 and the frontal torque stays below 14.2 N m.                            |
| The grid search must avoid the body                  | Without a rule on body contact the frontal choice would be Kp 15, Ki 0, Kd 1, whose arm rests on the trunk for 37 steps. With the rule the choice is Kp 10, Ki 5, Kd 1 (RMSE 0.537°, ts 2.17 s).                                                        |
| No settling time in the sagittal plane above 0.25 Hz | At 0.5 and 1 Hz the tracking error leaves the 0.75° band every half cycle, so Equation 1.15 has no settling time. The lag of the loop is almost a constant time, so the error grows with the speed. The frontal plane meets the criterion up to 1 Hz.   |
| Adaptation mostly raises Kp                          | At 1 Hz the cycle RMSE falls from 1.68° to 0.35° (sagittal) and from 0.76° to 0.26° (frontal). Kp grows to 42 and 23, Ki only moves during the frontal start, and Kd hardly changes.                                                                    |
| The passive real-time run equals the batch test      | Released from 30°, the sagittal arm enters the 0.75° band at 0.47 s and the frontal arm reaches the trunk at 0.43 s. Test cases C12, C13 and C14 show that the stepper matches SimulatePassive and SimulateTracking exactly, body stop and non-zero start angles included. |
| Default stopping reflects small-perturbation impedance | With ζ = 0.76, linear overshoot is only 2.54 % (0.75° nonlinear), and lowering ζ while e = 0 still hits 0° faster (0.192 s) with zero rebound. Combining ζ = 0.15 with e = 0.50 (Low damp. demo) yields 4 rebounds above 0.2° (peak 9.26°). The Codman pendulum preset (k = 2.0 N m/rad, ζ = 0.15, e = 0.50) extends settling to 4.54 s sagittal and 1.99 s frontal without changing literature defaults. |
| Start angles isolate PID pull-in without deriv. kick | Starting sagittal tracking at −30° gives tau(0) = 301.2 N m, overshoot 14.32° and settling 0.426 s (22.19° and 1.073 s at Kd = 0). Starting frontal tracking at +45° stays clear of the trunk (0 contacts, overshoot 2.23°), while +90° touches the stop for 336 steps. |
| Live edits avoid phase jumps and derivative spikes   | Anchoring phase at t = 3.5 s prevents an 8.79° sagittal jump. Single-step derivative reset at t = 6.5 s suppresses a 1060.7 N m impulse kick on an amplitude step. Raising Kp to 25 at t = 9.5 s restores steady RMSE below 0.75°. |
| Unequal frequencies produce closed Lissajous curves  | Holding f_sag = 0.25 Hz while sweeping f_fro from 0.10 to 1.00 Hz in Shifted 1-cos mode leaves sagittal RMSE strictly invariant (0.4005° over 8 s, 0.3986° over 20 s) because the two planes are uncoupled, while the transversal plot shifts from a 1:1 ellipse to 5:2, 1:2 (parabolic) and 1:4 curves. |
| Centered symmetric mode centres (0, 0) with 0 hits   | Calibrating 3D clearance to StopDeg = -4.5° (trimmed medial elbow pin -3.5 cm, -3°/phalanx finger curl, C_SHOULDER_X = 21.2 cm, pelvis Rx = 14.2 cm) gives +0.332 cm clearance at -4.0° and first contact at -4.512°. Across 9 harmonic ratios (1:1 to 9:8) and a 4-frequency sagittal sweep (0.25 to 1.00 Hz at f_fro = 0.25 Hz), frontal RMSE drops to 0.189° (vs 0.537° shifted), peak torque drops from 14.15 to 2.78 N m, and every run records zero body-stop contacts. |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Program

| Unit                                                                     | Role                                                                                                                                       |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| [`ShoulderModel.pas`](Program/ShoulderModel.pas)                         | Numerical unit without UI: arm, RKN step, body stop, passive test and identification, PID loop with adaptation, grid search, TTrackStepper |
| [`ArmView.pas`](Program/ArmView.pas)                                     | OpenGL arm with closed elliptic-cylinder trunk (chest, abdomen, pelvis, neck), humeral head, elbow, palm, fingers, thumb, joint axes, angle arcs, planes, labels, HUD and see-through body |
| [`Unit1.pas`](Program/Unit1.pas) / `.dfm`                                | Main form: 3D column with the real-time runs, four tabs, message log, export                                                               |
| [`Unit2.pas`](Program/Unit2.pas) / `.dfm`                                | Equation sheet (LaTeX sheet stored in the form, used equations in yellow, numbers flush right)                                             |
| [`FigureViewer.pas`](Program/FigureViewer.pas) / `.dfm`                  | Reference figures of the handout and the controller lecture                                                                                |
| [`Verification/TestShoulder.dpr`](Program/Verification/TestShoulder.dpr) | FPC test of the numerical unit, run by CI (exit code = failed checks), with `crosscheck.py` as independent RK4 reference                   |

| Part                          | Controls                                                                                                                                                                  | Shows                                                                                                      |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| 3D column (always visible)    | planes of the run (sagittal only, frontal only, both), Start active, Start passive, Stop, Replay, Pause, Apply live, adaptation (locks PID boxes read-only), target arm, planes, labels, see-through body, camera | the left arm beside a closed elliptic-cylinder trunk calibrated to -4.5° abduction clearance (+0.821 cm at 0°, +0.332 cm at -4.0°), target arm, time and run state |
| Tab 1, Model and Passive Test | subject, segment table, per-plane release angles (AAOS ROM), restitution e, C and k, Identify, Low damp. demo, Codman pendulum, Lit. default                                                                      | arm parameters, free response, iterations of C and k                                                             |
| Tab 2, PID Tracking           | frontal mode selector (Centered sym. or Shifted 1-cos), per-plane amplitudes, frontal phase phi_fro, independent f_sag and f_fro, auto-synced per-plane start angles (AAOS ROM), gains (editable live), settings, grid search                                                                                | flexion, abduction, joint torque, error with running RMSE, performance card                                      |
| Tab 3, Speed and Adaptation   | speed sweep, adaptation mode, rates, bounds                                                                                                                               | RMSE per speed, RMSE and gains per cycle, target and realized angle                                        |
| Tab 4, Phase Plots            |                                                                                                                                                                           | centered (0, 0) transversal Lissajous phase plot (full-resolution TLineSeries with x = 0 and y = 0 crosshairs) and phase plane of both planes                                                     |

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

| Plane    | Kp, Ki, Kd  | RMSE (deg) | RMSE after ts (deg) | ts (s) | max torque (N m) |
| -------- | ----------- | ---------- | ------------------- | ------ | ---------------- |
| Sagittal | 10, 40, 0.1 | 0.400      | 0.389               | 0.089  | 15.3             |
| Frontal  | 10, 5, 1    | 0.537      | 0.474               | 2.168  | 14.1             |

Other speeds with the same gains.

| f (Hz) | RMSE sagittal (deg) | RMSE frontal (deg) |
| ------ | ------------------- | ------------------ |
| 0.10   | 0.163               | 0.396              |
| 0.25   | 0.400               | 0.537              |
| 0.50   | 0.722               | 0.554              |
| 1.00   | 1.324               | 0.571              |

Adaptation at 1 Hz, 20 s, per cycle.

| Plane    | End Kp, Ki, Kd      | First cycle RMSE (deg) | Last cycle RMSE (deg) |
| -------- | ------------------- | ---------------------- | --------------------- |
| Sagittal | 41.81, 40.02, 0.140 | 1.678                  | 0.345                 |
| Frontal  | 22.95, 7.29, 1.003  | 0.763                  | 0.259                 |

Unequal frequencies with f_sag = 0.25 Hz fixed (default gains, A_sag = 30°, A_fro = 10°).

| f_fro (Hz) | Ratio sag to fro | RMSE sag 8 s (deg) | RMSE fro 8 s (deg) | RMSE sag 20 s (deg) | RMSE fro 20 s (deg) |
| ---------- | ---------------- | ------------------ | ------------------ | ------------------- | ------------------- |
| 0.10       | 5 to 2           | 0.4005             | 0.3965             | 0.3986              | 0.4117              |
| 0.25       | 1 to 1 (ellipse) | 0.4005             | 0.5368             | 0.3986              | 0.5035              |
| 0.50       | 1 to 2 (parab.)  | 0.4005             | 0.5538             | 0.3986              | 0.5165              |
| 0.75       | 1 to 3           | 0.4005             | 0.5574             | 0.3986              | 0.5192              |
| 1.00       | 1 to 4 (4-lobe)  | 0.4005             | 0.5713             | 0.3986              | 0.5338              |

Centered symmetric 4-frequency sagittal sweep with f_fro = 0.25 Hz fixed (A_sag = 30°, A_fro = 4°, StopDeg = -4.5°, Start front. synced to r_fro(0), zero trunk contacts).

| f_sag (Hz) | Ratio sag to fro | Closed phase (deg) | Open phase (deg) | RMSE sag (deg) | RMSE fro (deg) | max torque sag (N m) |
| ---------- | ---------------- | ------------------ | ---------------- | -------------- | -------------- | -------------------- |
| 0.25       | 1 to 1           | 90 (ellipse)       | 0 (line)         | 0.4005         | 0.1890         | 15.26                |
| 0.50       | 2 to 1           | 90 (figure-8)      | 45 (parabola V)  | 0.7217         | 0.1890         | 28.76                |
| 0.75       | 3 to 1           | 90 (3-lobe)        | 0 (cubic S)      | 1.0020         | 0.1890         | 42.75                |
| 1.00       | 4 to 1           | 90 (4-lobe)        | 22.5 (quartic W) | 1.3243         | 0.1890         | 56.45                |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Build and run

1. Open `Program/Project1.dproj` in RAD Studio Delphi 13 Florence CE.
2. Build (Shift+F9) and run (F9). The program needs OpenGL 1.1, which every Windows graphics driver provides.
3. The numerical test runs without Delphi (15 cases C1 to C15, 84 PASS checks, 25 independent RK4 cross-checks, add `-CfSSE2` on 32-bit Windows Free Pascal to match Linux x86_64 double rounding bit-for-bit):

```bash
cd "Final Project/Program/Verification"
fpc -O2 -CfSSE2 -Fu.. -FU. -FE. TestShoulder.dpr
./TestShoulder > actual.txt
diff --strip-trailing-cr TestShoulder_output.txt actual.txt
python crosscheck.py actual.txt
```

The first version of the report was built from Markdown by `Report/source/build_report.py`. Since then the Word file of `Report/` is the master copy, edited by hand, and revisions are patched into it in place by scripts such as `Report/source/revisions/rev2_patch.py`, `rev3_patch.py`, `rev3b_append_screenshots.py`, and `rev3c_patch.py`.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Notes and issues

The changes of every session are in [CHANGELOG.md](../CHANGELOG.md) and the problems with their resolution in [ISSUES.md](../ISSUES.md), mainly ISS-111 (3D view in the left column and real-time run), ISS-112 (passive real-time run, running RMSE, reference figures, report fixes), ISS-116 (lecturer revision with body stop at 0° abduction, shifted frontal target, see-through trunk, equation numbers flush right), ISS-170 to ISS-177 (round 2 revision with passive restitution and oscillation presets, active start angles, AAOS shoulder ROM limits and CheckRun fix, live parameter editing with phase continuity, closed elliptic-cylinder 3D trunk, independent sagittal and frontal frequencies, strict DFM validation, and Section R.1 live screenshots), and ISS-178 to ISS-179 (round 2c centered symmetric frontal mode with calibrated -4.5° 3D trunk clearance, editable frontal phase, auto-synced Start front., centered full-resolution Lissajous phase plots, expanded 23-trial Lissajous sweep, and Section R.2 report addendum).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

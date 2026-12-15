<a id="top"></a>

<div align="center">

# Assignment 5: System Identification by Model Parameter Identification for the Knee Joint

**Pendulum test of the knee, passive joint torque identified by Least Squared Error with forward sensitivities, real-time run with an OpenGL leg, programmed in Delphi 13**

[![Delphi](https://img.shields.io/badge/RAD%20Studio-Delphi%2013%20Florence%20CE-B71C1C)](#build-and-run)
[![Language](https://img.shields.io/badge/Object%20Pascal-VCL%20%2B%20TeeChart%20%2B%20OpenGL-1565C0)](Program/Unit1.pas)
[![Numerics](https://img.shields.io/badge/numerics-RK4%2C%20sensitivities%2C%20scaled%20gradient%20descent-2E7D32)](Program/KneeModel.pas)
[![A5 regression](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/a5-model-regression.yml/badge.svg)](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/a5-model-regression.yml)
[![Report](https://img.shields.io/badge/report-English%2C%20IEEE-455A64)](Report/)

[Overview](#overview) ·
[Problems](#problems-and-where-i-answer-them) ·
[Equations](#the-equations) ·
[Findings](#what-i-found) ·
[Program](#program) ·
[Results](#results) ·
[Build](#build-and-run) ·
[Notes](#notes-and-issues)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/knee-overview-dark.png">
  <img alt="Measured knee angle of trial 1 with the model at the start values and after identification, the objective J per iteration for two adaptation coefficients, and the static torques of the identified model with the rest angle" src="docs/img/knee-overview-light.png" width="100%">
</picture>

<sub>Trial 1, subject BW 60 kg and BH 170 cm, plotted from the output of the numerical unit of my program.</sub>

</div>

## Overview

|              |                                                                                                   |
| ------------ | ------------------------------------------------------------------------------------------------- |
| **Course**   | Biocybernetics (EB234701), Class Q, Department of Biomedical Engineering, ITS                     |
| **Student**  | Jeremia Christ Immanuel Manalu (5023231017)                                                       |
| **Lecturer** | Course lecturer                                                                                   |
| **Task**     | Identify the passive torque of the knee joint from a pendulum test                                |
| **Program**  | `Project1`: 3D leg on top of every tab, Identify with target RMSE stop, unified real-time run across all three tabs, parameter file |

In the pendulum test the shank and foot are lifted to the horizontal and released, and the knee swings until it rests near 73 degrees. I model the leg as a physical pendulum driven by gravity and a passive joint torque with a damping term and two exponential stiffness terms, and I identify the parameters of that torque by minimising the squared error between the measured and the simulated knee angle. The gradient comes from forward sensitivity equations that are integrated together with the motion, so one simulation gives J and all its derivatives.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Problems and where I answer them

| #   | Problem                                                                      | Report                        | Code                                                                |
| --- | ---------------------------------------------------------------------------- | ----------------------------- | ------------------------------------------------------------------- |
| 1   | Motion equation of the knee joint                                            | Sections 1.2, 1.3 and 2.2.1   | `MakeAnthro`, `SafeExp`, `PassiveTorque`                            |
| 2   | Objective function and its gradients                                         | Sections 1.5 and 2.2.2        | `Deriv`, `Evaluate`                                                 |
| 3   | Skeleton program of the movement simulation                                  | Sections 2.2.3 and 2.3.1      | `Simulate`, `KneePose`, `TKneeView.Render`, `PassSampleIndex`       |
| 4   | Optimisation program that identifies the parameters                          | Sections 2.2.4 and 2.3.2 to 2.3.7 | `TKneeIdentifier.Step`, `tmrIdentTimer`, `RTEndPass`, `RunLseDemo` |
| 5   | Integration program (simulation, identification and display in one program)  | Sections 2.2.5 and 2.3.8      | `StaticEquilibrium`, `StartRealTime`, `ParseParamFile`              |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## The equations

The knee angle θ is measured downward from the horizontal. Because the thigh rests horizontally on the bench, θ coincides with the neutral-zero clinical knee angle (θ = θ_clin): 0° is full extension, θ > 0° is flexion (90° hanging vertically), and θ < 0° is hyperextension. For comparison with earlier student programs measured from the downward vertical, θ_v = 90° - θ. The motion equation and the passive torque of the sheet:

```math
I\ddot\theta=mgl_c\cos\theta+\tau_p,\qquad
\tau_p=-c\,\dot\theta+k_1e^{-k_2(\theta-\varphi_1)}+k_3e^{\,k_4(\theta-\varphi_2)}
```

The anthropometry of the shank and foot from body weight BW and body height BH, with I about the knee from the parallel-axis theorem (0.416² + 0.606² = 0.735²):

```math
m=0.061\,BW,\qquad L=0.246\,BH,\qquad l_c=0.606\,L,\qquad I=m\,(0.735\,L)^{2}
```

The Least Squared Error criterion and its gradient from the sensitivities sᵢ = ∂θ/∂pᵢ, which obey a linear equation driven by the motion:

```math
J=\frac12\sum_k e_k^{2},\qquad e_k=\theta_{data}(t_k)-\theta(t_k),\qquad
\frac{\partial J}{\partial p_i}=-\sum_k e_k\,s_i(t_k),\qquad
\ddot s_i=\alpha_\theta\,s_i+\alpha_\omega\,\dot s_i+\frac{\partial\alpha}{\partial p_i}
```

The update with the adaptation coefficient of the sheet, the diagonal scaling and a cap of 25 % per step:

```math
p_i\leftarrow p_i-\mu(k)\,D_i\,\frac{\partial J}{\partial p_i},\qquad
\mu(k)=\frac{\mu_0}{1+k/\tau},\qquad
D_i=\Big(\sum_k s_i^{2}(t_k)\Big)^{-1}
```

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## What I found

| Finding                                                   | Detail                                                                                                                                                                                                                                              |
| --------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The data file holds three trials                          | `passsive2 (1).DAT` has 1192 samples at T = 3/64 s (time stamps rounded to 0.046 or 0.047 s) and three releases at 3.281 s, 23.297 s and 42.656 s. Each trial uses 256 samples (12 s) from its release.                                         |
| The flexion term of the sheet needs k3 < 0                | With θ from the horizontal, k3 e^(k4 (θ - φ2)) grows towards flexion. A positive k3 pushes the leg further into flexion and the simulation leaves the plausible range, so the program stops such a run with a message instead of an exception.   |
| φ1 and φ2 cannot be identified with k1 and k3             | k1 e^(-k2 (θ - φ1)) = (k1 e^(k2 φ1)) e^(-k2 θ), so the sensitivity of φ1 is k1 k2 times that of k1 (and the same for φ2 and k3). I keep φ1 = 10° and φ2 = 70° fixed and identify c, k1, k2, k3 and k4. With all seven ticked the angles drift and the fit does not improve. |
| J has two minima                                          | With μ0 = 0.5 the search ends at k2 = 7.2 (RMSE 1.56°), with μ0 = 5 at k2 = 73 (RMSE 1.72°). Both reproduce the swings, they differ in how the extension term rises near full extension.                                                          |
| Plain gradient descent stalls                             | The sensitivities of the parameters differ by more than two orders of magnitude. Dividing each step by the sum of sᵢ² makes μ0 dimensionless and the search converges in 172 iterations, while the plain form is still at RMSE 1.59° after 5000.    |
| The LSE example of the sheet drops a factor 2π            | The exact derivative of sin(2π f t) with respect to f is 2π t cos(2π f t). The sheet form only rescales μ, so both forms reach 1.68 Hz when μ0 is divided by 2π for the exact form. The program offers both.                                     |
| The parameters scale with the body weight                 | Dividing the motion equation by I shows that c, k1 and k3 scale with m when the leg length stays the same. The test confirms the same J to 1e-11, and across six subjects (50/160 to 95/185) shorter height lowers RMSE to 1.40° while 74/170 reproduces 1.5616° with exact 1.2333x scaling. |
| Negative k1 causes hyperextension runaway at 0°           | Unconstrained trial 1 gives k1 = -3.3689 N m, yielding -3.027 N m net static torque at full extension (0°). Releasing from 0° without a boundary diverges in 5 samples (0.23 s). An optional rigid inelastic stop (default -5°) clamps safely with 0 contacts on trials 1 to 3, while constraining k1 >= 0 forces k1 = 0 (+8.667 N m at 0°) and raises RMSE to 3.47°. |
| Measured RMSE floor blocks 0.5° and 0.1° targets          | Resting tail std is 0.12° to 0.14°, placing 0.1° strictly below sensor noise. Skipping the 0.375 s hand-release transient (Release offset = 8, 1 epoch = N = 248 x 46.875 ms = 11.625 s) lowers Trial 1 RMSE from 1.5616° to 1.0980° (Trial 2: 1.1304°, Trial 3: 1.0622°, All 3: 1.1210°) with physiological k1 > 0, matching the exact 5-parameter Trust-Region Reflective global minimum (1.0979° on T1, 1.0581° on T3). Shifting deeper to Release offset = 60 (N = 196 x 46.875 ms = 9.188 s) reaches 0.7145° under unmodified Eq. (1.3)-(1.4) by trading away the first 2.81 s large-amplitude swings. Residual diagnostics confirm structured dry friction (lag-1 autocorrelation 0.952): adding a single diagnostic Coulomb term outside Eq. (1.4) yields 0.7742° on T1 (0.7372° on T3) with fixed initial conditions, or 0.4877° when also freeing initial state (theta0, omega0), while Equation (1.4) remains faithful to the lecture handout in the Delphi program. On noiseless synthetic data (offset 0), scaled gradient descent hits 0.5° and 0.1° in 32 and 50 iterations (μ0 = 1.0). |
| Earlier programs of this course differ in the model       | They count the inertia twice, scale the torque by π/180, measure θ from the vertical and stop on a signed error sum. One of them, replayed with its reported parameters, misses these data by an RMSE of 10.8°. I used them only for comparison.      |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Program

| Unit                                                             | Role                                                                                                                                 |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| [`KneeModel.pas`](Program/KneeModel.pas)                         | Numerical unit without UI: data file and trials, anthropometry, passive torque, RK4 with 16 states, J and gradient, identifier, rest angle, parameter file, pass timing |
| [`LseDemo.pas`](Program/LseDemo.pas)                             | LSE example of the sheet (frequency of a sine), both forms of the derivative                                                         |
| [`KneeView.pas`](Program/KneeView.pas)                           | OpenGL view of thigh, shank and foot with labels, torque arrows, angle arc, axis cross and a text overlay                           |
| [`Unit1.pas`](Program/Unit1.pas) / `.dfm`                        | Main form: 3D view and run controls above the tabs, input column, three chart tabs, result box, message log                         |
| [`Unit2.pas`](Program/Unit2.pas) / `.dfm`                        | Equation window (LaTeX sheet stored in the form, used equations in yellow)                                                           |
| [`FigureViewer.pas`](Program/FigureViewer.pas) / `.dfm`          | Reference figure window, 8 figures of the given material stored in the form, not auto-created                                       |
| [`Verification/TestKnee.dpr`](Program/Verification/TestKnee.dpr) | FPC test of the numerical units, run by CI (exit code = failed checks)                                                               |

| Part                               | Controls                                                                                                    | Shows                                                                                                                       |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| 3D view (always visible)           | Play, time slider, measured angle, slow playback, yaw, pitch, distance, Reset view, Labels                  | leg in the pose of the present sample, θ arc, coral-red hyperextension stop line, m g and τp arrows, axis cross, HUD legend |
| Run card                           | Simulate, Identify, Stop, START REAL-TIME (STOP while running), speed x1 to x100, update after each pass    | progress and status of the run (top Stop stays active during real time) |
| Input column                       | trial, Load data, subject presets, start values with tick boxes, Save/Load parameters, Target RMSE (row 1), μ0, τ, Release offset, locked iteration counter, scaling, hyperextension stop, k1 >= 0 | the data and the settings of the next run                                                                                   |
| Knee joint identification          |                                                                                                             | measured and simulated angle, J and RMSE per iteration, parameter trajectories, result box                                 |
| Torque, phase plane and residual   |                                                                                                             | static torques over [-15°, 130°] with the present state, phase plane, residual, torques over time |
| LSE example (sine frequency)       | derivative form, Animate real-time, Run LSE, Defaults | system and model output, error and gradient, μ(k), model frequency f(k)                                                           |

Identify runs deep gradient descent in a timer driven strictly by `Target RMSE (deg)` (row 1 of `vleOpt`, default `0.5 deg`) with no editable iteration cap: the read-only `Iterations` caption (`lblIterCount`) counts live passes, full `60 ms` batching runs smoothly across tens of thousands of iterations (verified live past `30,905` iterations), the solver stops automatically only when `RMSE <= Target RMSE`, and on saturated plateau above target it logs a bold orange `WARNING` while continuing live at `250 ms` pace until I press `Stop`. A colour-coded numeric HUD box rendered directly inside the trial chart (`DrawFitHud`) and a dedicated `lblEpochInfo` badge in `cardData` display explicit epoch duration (`1 epoch = N x 46.875 ms`), initial RMSE, live RMSE, Target RMSE, and per-trial `T1 | T2 | T3` RMSE during `Load parameters` (Recall auto-plots immediately), `Simulate`, `Identify`, and `START REAL-TIME`. `Release offset (samples)` accepts `0..100` (default `8` = `0.375 s` on measured data, auto-set to `0` on `synth*` files, and `60` demonstrates `0.7145 deg` under pure Eq. 1.3-1.4). `CLEAR` and `Load data` restore default starting values, and repeated `Identify` runs log an orange warning when reusing a warm start from the previous fit. START REAL-TIME runs all three tabs simultaneously from whichever tab is open: it plays the 3D knee pendulum and the charts of tabs 1 and 2 at the chosen speed in wall-clock time (updating parameters after each pass when ticked) while sweeping the tab 3 (`LSE example`) sine-frequency adaptation in lockstep on every pass until STOP or the top Stop button is pressed (completing the final pass on all charts when stopped). Standalone `Run LSE` also offers wall-clock `Ts` playback when `Animate real-time` is ticked. Four synthetic demo datasets (`Data/synth_noise000.DAT` to `synth_noise050.DAT`) and seven verified parameter presets (`Data/best_measured_trial1_off8.txt`, mirrored to `Data/knee_parameters.txt`, `Data/best_measured_all3_off8.txt`, `Data/best_measured_trial1_off60.txt`, `Data/best_measured_trial1_off0.txt`, `Data/best_synth_target05.txt`, and `Data/best_synth_target01.txt`) are included for one-click loading during demonstration. Save parameters writes c, k1 to k4, φ1, φ2 (in degrees), BW and BH as `key=value` lines with comments, and Load parameters reads that file back and immediately plots the recalled swing. It also reads the `parameter.txt` files of earlier programs of this course (keys `C`, `phase_1`, `phase_2`) and warns that they come from a different model. Wrong inputs stop with a message, and warnings stay in the message log. F1 opens the equations and F2 the reference figures of the active tab. Every tab can be saved as CSV (all chart data, with a result text for the first two tabs) and PNG. My exports of the three tabs, synthetic datasets and saved parameter files are in [`Data/`](Data/).

<p align="center"><img src="Program/Resources/sheet_equations.png" alt="Equation sheet of the program" width="70%"></p>

### Reference figures

The purple Reference figures button in the header and in the equation window, or F2, opens a window with the figures that the program is built on. They are cropped and scaled from the given material, never redrawn, and each page names its source and the part of the program that uses it. R1 to R6 are the primary figures, R7 and R8 additional references for questions.

| #   | Content                                                                 | Source                                  | Opened from                     |
| --- | ----------------------------------------------------------------------- | --------------------------------------- | ------------------------------- |
| R1  | Pendulum test of the knee, angle theta from the horizontal              | Problem sheet                           | 3D view (all tabs)              |
| R2  | Measured knee angle of the pendulum test                                | Problem sheet                           | Knee joint identification (F2)  |
| R3  | Musculoskeletal leg model and motion equation                           | FES gait control lecture, slide 53      | Torque, phase plane and residual (F2) |
| R4  | Least Squared Error loop: system, model, squared error, adaptation      | Problem sheet                           | Equation window (F2)            |
| R5  | Objective function J(w) and gradient descent                            | Problem sheet                           | Knee joint identification       |
| R6  | LSE example of the sheet, f = 1.68 Hz                                   | Problem sheet                           | LSE example (F2)                |
| R7  | Parameter adaptation by gradient descent (additional)                  | FES gait control lecture, slide 63      | Knee joint identification       |
| R8  | Response of the knee in the passive test (additional)                  | FES gait control lecture, slide 59      | Knee joint identification       |

| Key or mouse         | Action                                                   |
| -------------------- | -------------------------------------------------------- |
| F1                   | Equation window                                          |
| F2                   | Reference figures at the figure of the active tab (R4 from the equation window) |
| Left and Right arrow | Previous and next figure (in the figure window)          |
| Wheel, Shift + wheel | Scroll the figure, sideways with Shift                   |
| Esc                  | Close the equation or the figure window                  |

The figures are short attributed excerpts stored in `FigureViewer.dfm` as PNG, so they are visible in the Form Designer. The sheet and the slides themselves stay out of the repository (ISS-115). The window frees itself cleanly at exit (ISS-114). The sources of every figure and the scripts that wrote the form are in [`Report/source/revisions/session3`](Report/source/revisions/session3/).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Results

Subject BW 60 kg and BH 170 cm unless stated, φ1 = 10° and φ2 = 70° fixed, scaled gradient descent with μ0 = 0.5 and τ = 1000 iterations.

| Case                     | c (N m s/rad) | k1 (N m) | k2 (1/rad) | k3 (N m) | k4 (1/rad) | RMSE (deg) | Iterations |
| ------------------------ | ------------- | -------- | ---------- | -------- | ---------- | ---------- | ---------- |
| Start values             | 0.5           | 0.1      | 5          | -1       | 3          | 9.12       |            |
| Trial 1 (offset 8, best phys.) | 0.2942    | +4.654   | 0.3612     | -5.502   | 0.5962     | 1.098      | 1096       |
| Trial 1 (offset 0)       | 0.3137        | -3.369   | 7.209      | -2.247   | 1.731      | 1.56       | 172        |
| Trial 1, μ0 = 5          | 0.3293        | -0.2318  | 72.91      | -2.263   | 1.696      | 1.72       | 278        |
| Trial 2                  | 0.3044        | -3.935   | 8.763      | -2.233   | 1.735      | 1.78       | 126        |
| Trial 3                  | 0.3315        | -3.257   | 5.998      | -2.313   | 1.724      | 1.65       | 775        |
| All three trials         | 0.3149        | -3.381   | 5.611      | -2.253   | 1.747      | 1.75       | 3466       |
| Trial 1, BW 74 kg, BH 171 cm | 0.3913    | -4.160   | 7.262      | -2.780   | 1.758      | 1.58       | 153        |
| Trial 1, k1 >= 0 bound   | 0.3569        | 0.000    | 8.583      | -2.368   | 1.391      | 3.47       | 58         |
| Trial 1, BW 50 kg, BH 160 cm | 0.2321    | -2.750   | 6.587      | -1.810   | 1.458      | 1.40       | 443        |
| Synth. ID (σ = 0°, μ0 = 0.5, target 0.1°) | 0.3173 | -3.234 | 9.800 | -2.255 | 1.715 | 0.10 | 102 |
| Synth. Phys (σ = 0°, μ0 = 1, target 0.1°) | 0.3183 | 1.445 | 8.374 | -2.230 | 1.756 | 0.10 | 50 |

The identified model of trial 1 at offset 0 reaches its first peak at 111.8° (data 110.1°) and rests at 73.9° (data 73.2°), while starting at Release offset 8 (`t = 0.375 s`, `1 epoch = N = 248 x 46.875 ms = 11.625 s`) reduces RMSE to 1.0980° with physiological `k1 = +4.6535 N m > 0` (Trial 2: 1.1304°, Trial 3: 1.0622°, All 3: 1.1210°), and Release offset 60 (`N = 196`) achieves 0.7145° under unmodified Eq. (1.3)-(1.4). RK4 with four steps per sample is accurate to 1e-4 degrees, and the sensitivities agree with finite differences to about 1e-8. The Free Pascal regression suite (`TestKnee.dpr`) covers 23 test cases and 69 checks (0 failures).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Build and run

1. Open [`Program/Project1.dproj`](Program/Project1.dproj) in RAD Studio Delphi 13 Florence (Community Edition is enough).
2. Check that `KneeModel.pas`, `LseDemo.pas`, `KneeView.pas`, `Unit1.pas`, `Unit2.pas` and `FigureViewer.pas` are in the Project Manager.
3. Build and run (Win32 or Win64). TeeChart Standard and the OpenGL headers ship with Delphi. Load data opens the data file, or the program finds `passsive2 (1).DAT` in this folder.

The CI test can be repeated with Free Pascal:

```bash
cd "Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Program/Verification"
fpc -O2 -Fu.. -FU. -FE. TestKnee.dpr
./TestKnee "../../passsive2 (1).DAT" > actual.txt && diff -u --strip-trailing-cr TestKnee_output.txt actual.txt
```

[`Report/source/figdata.dpr`](Report/source/figdata.dpr) writes the CSV files that [`Report/source/figs.py`](Report/source/figs.py) plots for the report, and `python figs.py --readme` draws the picture at the top of this page.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Notes and issues

I checked the model against the problem sheet, the lecture slides, the papers on the pendulum test and the anthropometric tables, and, as references only, against earlier student programs of this course and a classmate's program. No code was copied from them. The findings on the sheet, the data and the earlier programs are ISS-092 to ISS-103 and ISS-105 to ISS-106, the fixes after my tests in Delphi are ISS-104 and ISS-107 to ISS-109, the reference figure window is ISS-115 (with the exit fix ISS-114), and revision round 2, Kloter 2, and Demo-2 (clinical angle convention, hyperextension stop and k1 >= 0 bound, target RMSE stopping with locked iteration counter and live plateau warning, accelerated deep training, live chart-overlay RMSE and Epoch N x T HUD on Recall and Real-Time with per-trial T1/T2/T3 breakdown, 9-point mu0 analysis, full parameter variation tables and 300-DPI training plots, seven saved presets, full Biomodelling derivations, flush-right three-column equations, 3D label fix, warm-start and CLEAR reset, unified real-time run across all three tabs, plus authentic live Delphi 13 CE GUI screenshots in Sections R.1 to R.3 and the updated 7-page Demo Handout PDF) are logged under ISS-160 to ISS-169 and ISS-191 in the [issue log](../ISSUES.md). The changes are in the [changelog](../CHANGELOG.md). The report sources and the scripts that build the Word file and the figures are in [`Report/source`](Report/source/), with the round 2 revision scripts in [`Report/source/revisions/round2`](Report/source/revisions/round2/).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

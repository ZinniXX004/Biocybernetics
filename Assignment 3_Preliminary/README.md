<a id="top"></a>

<div align="center">

# Assignment 3: Ziegler-Nichols PID Parameter Determination

**Preliminary assignment: two second-order plants, RK4 integration and PID tuning with Ziegler-Nichols Method 1 and Method 2, simulated in Delphi 13**

[![Delphi](https://img.shields.io/badge/RAD%20Studio-Delphi%2013%20Florence%20CE-B71C1C)](#build-and-run)
[![Language](https://img.shields.io/badge/Object%20Pascal-VCL%20%2B%20TeeChart-1565C0)](Program/Unit1.pas)
[![Numerics](https://img.shields.io/badge/numerics-RK4%2C%20ZN%20Method%201%20and%202-2E7D32)](Program/ZNModel.pas)
[![A3 regression](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/a3-model-regression.yml/badge.svg)](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/a3-model-regression.yml)
[![Report](https://img.shields.io/badge/report-English%2C%20IEEE-455A64)](Report/)

[Overview](#overview) ·
[Problems](#problems-and-where-i-answer-them) ·
[Plants](#the-plants) ·
[Findings](#what-i-found) ·
[Program](#program) ·
[Results](#results) ·
[Build](#build-and-run) ·
[Notes](#notes-and-issues)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/zn-overview-dark.png">
  <img alt="Method 1 reaction curve of plant 1 with the tangent, and the closed loop of plant 1 with the PID gains of both methods" src="docs/img/zn-overview-light.png" width="100%">
</picture>

<sub>Plant 1 with a dead time of 0.1 s: the tangent of Method 1 (left) and the closed loop with the PID gains of both methods (right), plotted from the output of the numerical unit of my program.</sub>

</div>

## Overview

|              |                                                                               |
| ------------ | ----------------------------------------------------------------------------- |
| **Course**   | Biocybernetics (EB234701), Class Q, Department of Biomedical Engineering, ITS |
| **Student**  | Jeremia Christ Immanuel Manalu (5023231017)                                   |
| **Lecturer** | Course lecturer                                                               |
| **Task**     | Plant functions, an RK4 function and a ZN tuning program for two plants       |
| **Program**  | `Project1`: three tabs (plant model, ZN Method 1, ZN Method 2), editable gains |

I model both plants as second-order differential equations, integrate them with the fourth-order Runge-Kutta(-Nystrom) method of the lecture, determine the P, PI and PID parameters with Ziegler-Nichols Method 1 (reaction curve) and Method 2 (critical gain), and test every controller in a closed-loop simulation.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Problems and where I answer them

| #   | Problem                                                      | Report                | Code                                                    |
| --- | ------------------------------------------------------------ | --------------------- | ------------------------------------------------------- |
| 1   | Function of the second-order equation of each plant          | Section 2.2.1         | `Plant1Accel`, `Plant2Accel`, `PlantOutput`             |
| 2   | Fourth-order Runge-Kutta function                            | Section 2.2.2         | `RK4Step`                                               |
| 3   | Main program for ZN Method 1 and Method 2, outputs and files | Sections 2.2.3 to 2.3 | `ZNMethod1`, `ZNMethod2`, `SimulateClosedLoop`, `Unit1` |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## The plants

```math
\ddot y=-0.5\,\dot y-y+x\quad\Rightarrow\quad G_1(s)=\frac{1}{s^2+0.5s+1},\qquad
\ddot y=-1.5\,\dot y-y+2\dot x+x\quad\Rightarrow\quad G_2(s)=\frac{2s+1}{s^2+1.5s+1}
```

Plant 1 is lightly damped (zeta = 0.25, overshoot 44.4 %). Plant 2 contains the derivative of the input, so I integrate it in controllable canonical form, which never needs that derivative:

```math
\ddot z=-1.5\,\dot z-z+x,\qquad y=z+2\dot z
```

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## What I found

Before writing code I checked whether the two ZN experiments can work on these plants at all.

| Question                       | Plant 1                                              | Plant 2                                               |
| ------------------------------ | ---------------------------------------------------- | ----------------------------------------------------- |
| Method 1: tangent, L and T     | R = 0.7115 1/s, L = 0.4559 s, T = 1.4054 s           | largest slope at t = 0, so L = 0: rule not applicable |
| Method 2: critical gain with P | none, `s^2 + 0.5s + (1+Kp)` is always stable         | none, `s^2 + (1.5+2Kp)s + (1+Kp)` is always stable    |
| "Ku" found by simulation       | about 1/dt (1000 at dt = 1 ms): a numerical artefact | about 1/dt: a numerical artefact                      |

I therefore added an adjustable dead time theta at the plant input (default 0.1 s), which stands for the delay between a stimulation command and muscle force in FES. With it both methods apply, and the analytic critical gain from the phase crossover agrees with the simulated one within 0.5 %. Setting theta = 0 shows the plants exactly as given, and the program then explains why each method does not apply.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Program

| Unit                                                         | Role                                                                                           |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------------------------- |
| [`ZNModel.pas`](Program/ZNModel.pas)                         | Numerical unit without UI: plants, RK4, dead time, ZN Method 1 and 2, closed loop, measures    |
| [`Unit1.pas`](Program/Unit1.pas) / `.dfm` | Main form: three tabs, editable R, L, Ku, Pu, Kp, Ki, Kd, separate charts, message log |
| [`Unit2.pas`](Program/Unit2.pas) / `.dfm`                    | Equation window (LaTeX sheet stored in the form, used equations in yellow)                     |
| [`Verification/TestZN.dpr`](Program/Verification/TestZN.dpr) | FPC test of the numerical unit, run by CI (exit code = failed checks)                          |

| Tab | Buttons | Charts | Values (editable in bold) |
| --- | --- | --- | --- |
| Plant Model and RK4 (Problems 1, 2) | Impulse Response and Step Response, each for Plant 1 and Plant 2 | Runge Kutta Output (impulse response and its peak), step response (y, tangent, L and L + T, MP) | R, L, T, K, MP, %MP |
| ZN Method 1 (Problem 3) | Plant 1, Plant 2, Gains from R and L, Run closed loop | step response with tangent, PID Output ZN1 (y), control signal u | **R, L, Kp, Ki, Kd**, rise time, overshoot, peak value, peak time, settling time, error, IAE, ISE |
| ZN Method 2 (Problem 3) | Plant 1, Plant 2, Test Ku, Gains from Ku and Pu, Run closed loop | P loop at Ku with its peaks, PID Output ZN2 (y), control signal u | **Ku, Pu, Kp, Ki, Kd**, the same eight measures |

The left settings card also includes **Save Params** and **Load Params** buttons (supporting `.txt` and `.dat` preset files) with nine verified one-click demonstration presets stored in [`Data/`](Data/). Loading any preset restores simulation settings, switches tabs, selects the plant and controller, redraws the identification chart, populates the gains, and executes the closed-loop simulation automatically.

The controller (P, PI or PID) is chosen with radio buttons. Buttons and panel headers are painted with gradients, buttons react to hover and click, and the colour of a panel header shows its role (blue actions, green editable inputs, red to orange messages, teal results, slate help, indigo performance); CLEAR resets every output and EXIT closes the program. Over a chart the wheel zooms at the cursor (Shift: time axis only), a drag to the lower right zooms into a box, a right drag pans and a double click restores the full view. Every input is checked: errors stop a run with a message, and warnings (no dead time, an unstable loop, a Pu of a few time steps, very large gains, a response that has not settled) are shown and kept in the message log. Warnings are shown in orange and errors in red in the log. F1 opens the equations (wheel or touchpad to scroll, drag to move, Ctrl + wheel or pinch to zoom), Esc closes them.

<p align="center"><img src="Program/Resources/sheet_equations.png" alt="Equation sheet of the program" width="70%"></p>

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Results

theta = 0.1 s, dt = 1 ms, run 30 s, unit setpoint (`Pu` denotes the ultimate period, also written `Tu` in class notes).

| Plant | Method 1                 | Method 2                   | PID gains (Kp, Ki, Kd), Method 1 | PID gains, Method 2  | PID OS / ts (M2) | PID PM / GM (M2) | Closed loop                                  |
| ----- | ------------------------ | -------------------------- | -------------------------------- | -------------------- | ---------------- | ---------------- | -------------------------------------------- |
| 1     | R = 0.7115, L = 0.5559 s | Ku = 5.0495, Pu = 2.5865 s | 3.034, 2.729, 0.843              | 3.030, 2.343, 0.980  | 51.1 %, 12.07 s  | 21.5 deg, 22.9 dB | P and PID stable, PI unstable (both methods) |
| 2     | R = 2.0000, L = 0.1000 s | Ku = 8.1609, Pu = 0.3850 s | 6.000, 30.000, 0.300             | 4.897, 25.439, 0.236 | 60.8 %, 1.01 s   | 36.4 deg, 5.0 dB  | all stable, fast decay (1 to 3 peaks)        |

Overall, plant 2 responds better to Ziegler-Nichols PID control in stability robustness (every P, PI and PID controller is stable), rise time (0.058 to 0.069 s against 0.606 to 0.642 s), settling time (12 to 22 times faster), integral error (IAE 0.292 to 0.320 against 2.121 to 3.460) and oscillation damping (1 peak above 2 % for Method 2, decay ratio 0.008). Its higher damping (zeta = 0.75) and left-half-plane zero (2s + 1, relative degree 1) supply up to 90 degrees of phase lead, although that same zero amplifies the initial peak (60.8 to 74.4 % overshoot) and caps derivative gain at Kd below 0.5 s. Plant 1 is lightly damped (zeta = 0.25, relative degree 2) and oscillates persistently under every ZN controller (P settles only at 30.8 s, PI is unstable for both methods with negative phase margin, and PID rings over 4 to 7 peaks), though Method 2 PID yields a lower percentage overshoot (51.1 %) and less than half the peak control effort (3.27 against 7.47).

### Round-2 extended trials (`trial_a3.dpr`)

Using the standalone Free Pascal driver [`Report/source/revisions/round2/trial_a3.dpr`](Report/source/revisions/round2/trial_a3.dpr) linked against the unmodified `ZNModel.pas`, I verified three additional parameter sweeps that are all reproducible inside the Delphi interface.

- **Time step `h` (`dt`) from 0.5 ms to 50 ms:** at `theta = 0`, simulated `Ku` scales strictly as `1/h` (`Ku * h = 1.000` to `1.005`) and plant 2 oscillates at `2h`. At `theta = 0.1 s`, deviations between simulated and analytic `Ku` follow the effective delay `round(theta / h) * h + h / 2` (delay-buffer rounding plus zero-order hold half-step lag) within 0.11 % on plant 1, and plant 2 PID overshoot rises from 60.8 % at 1 ms to 131.0 % (settling 9.30 s) at 50 ms.
- **Dead time `theta` from 0.02 s to 1.00 s (60 s runs):** Method 2 PI stabilises on plant 1 once `theta` reaches 0.20 s, whereas Method 1 PI stays unstable everywhere and Method 1 PID destabilises on plant 1 at `theta = 1.00 s` (phase margin -16.5 deg). Plant 2 stays stable across the full sweep.
- **ZN rules versus manual tuning (`theta = 0.1 s` and `theta = 0`):** classic ZN Method 1 and Method 2 alone leave 51.1 % to 74.4 % overshoot on both plants and are not optimal. Retuning manually from the best classic ZN baselines yields a zero-overshoot Plant 1 PID (`Kp = 3.00, Ki = 1.00, Kd = 2.40`: `OS = 0.00 %`, `ts = 2.06 s`, `IAE = 1.000`, `PM = 60.2 deg`, `5.86` times faster settling than ZN2 PID, and `OS = 0.67 %`, `ts = 1.93 s` at `2.80, 1.00, 2.20`) and a fast low-overshoot Plant 2 PID (`Kp = 3.50, Ki = 4.40, Kd = 0.14`: `OS = 4.66 %`, `ts = 0.85 s`, `IAE = 0.270`, peak control effort `3.94`, `PM = 63.8 deg`, `GM = 8.0 dB`, cutting overshoot by 92.3 % and peak control effort by 47.3 % while staying below the `Kd = 0.5 s` bound). Testing `Kd = 0.55 s` on plant 2 confirms immediate divergence above `Kd = 0.5 s`.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Build and run

1. Open [`Program/Project1.dproj`](Program/Project1.dproj) in RAD Studio Delphi 13 Florence (Community Edition is enough).
2. Check that `ZNModel.pas`, `Unit1.pas` and `Unit2.pas` are in the Project Manager.
3. Build and run (Win32 or Win64). TeeChart Standard ships with Delphi.

The CI test can be repeated with Free Pascal:

```bash
cd "Assignment 3_Preliminary/Program/Verification"
fpc -O2 -Fu.. -FU. -FE. TestZN.dpr
./TestZN > actual.txt && diff -u --strip-trailing-cr TestZN_output.txt actual.txt
```

`./TestZN --csv <folder>` also writes the responses that [`Report/source/figs.py`](Report/source/figs.py) plots for the report.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Notes and issues

I checked the formulas against the lecture slides and, as references only, against earlier student programs of this course. The initial findings are ISS-049 to ISS-061, ISS-069 to ISS-072 and ISS-076, the round-2 revision items are ISS-140 to ISS-149, and the Demo 2 revision upgrade is ISS-195 in the [issue log](../ISSUES.md). In round 2b (ISS-146), I replaced all eight Python time-domain figures in Section 2.3 with authentic live Delphi 13 CE screenshots from `Project1.exe` (keeping `Figure 2.14` analytical because `Unit1.dfm` plots time-domain curves only) and added `Section R.1` (`Table R.2`, `Figure R.1`, and `Figure R.2`). In round 2c (ISS-147), I appended `Section R.2` inside `REVISION` only (leaving Chapters I to III and References byte-identical) with explanatory prose on optimal method selection per plant, direct ZN Method 1 versus Method 2 metrics (`tr`, `%OS`, `ess`, and `ts` in `Table R.3`), the single unique `Ku` principle, and two new live captures (`Figure R.3` and `Figure R.4`). In round 2d (ISS-148), I extended `Section R.2` inside `REVISION` only with Subsection `R.2.4` (step-by-step `Ku` and `Pu` acquisition via P-only `Kp` adaptation and transition to stable ZN2 PID in `Table R.4`), Subsection `R.2.5` (four dedicated per-plant and per-method breakdown tables `Tables R.5` to `R.8`), and the final-page best-plant verdict and limitations. In round 2e (ISS-149), I inserted Subsection `R.2.6` (post-ZN manual PID optimization trial tables `Tables R.9` and `R.10` starting from the best classic ZN1 and ZN2 baselines of both plants, plus two live Delphi 13 CE screenshots `Figures R.5` and `R.6`) and updated the final Conclusion Subsection `R.2.7` to state explicitly that classic ZN1 and ZN2 alone do not produce optimal PID responses on either plant and that manual retuning is required. In round 3 (ISS-195, 2026-12-16), I upgraded `ZNModel.pas` (`TParamPreset`, `FormatPresetText`, `ParsePresetText`, tested in `TestZN.dpr CaseC10` with zero failures) and `Unit1.dfm` / `Unit1.pas` (`Peak Time tp` readout, `Save Params` and `Load Params`, nine verified presets in `Data/`), rebuilt `Project1.exe`, appended `Section R.3` on new pages (`Tables R.11` to `R.15`, 4-panel sweep `Figure R.7`, live Delphi captures `Figures R.8` to `R.11`) without altering Chapters I to III, `R.1`, or `R.2`, exported the 82-page report PDF via Microsoft Word, and updated the local 7-page Demo Handout PDF. All changes are recorded in the [changelog](../CHANGELOG.md). The report sources and the in-place patching scripts are in [`Report/source`](Report/source/) and [`Report/source/revisions/round2`](Report/source/revisions/round2/).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

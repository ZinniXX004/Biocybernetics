<a id="top"></a>

<div align="center">

# Assignment 4: MPC Experimental Steps

**Bilinear discretisation, Ho-Kalman realisation with my own Jacobi SVD, and observer design by pole placement, programmed in Delphi 13**

[![Delphi](https://img.shields.io/badge/RAD%20Studio-Delphi%2013%20Florence%20CE-B71C1C)](#build-and-run)
[![Language](https://img.shields.io/badge/Object%20Pascal-VCL%20%2B%20TeeChart-1565C0)](Program/Unit1.pas)
[![Numerics](https://img.shields.io/badge/numerics-Tustin%2C%20Jacobi%20SVD%2C%20Ho--Kalman-2E7D32)](Program/MPCModel.pas)
[![A4 regression](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/a4-model-regression.yml/badge.svg)](https://github.com/ZinniXX004/Biocybernetics/actions/workflows/a4-model-regression.yml)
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
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/mpc-overview-dark.png">
  <img alt="Step response of the undamped system 2, singular values of the Hankel matrix of Problem 2, and the estimation error of the observer against the open-loop model" src="docs/img/mpc-overview-light.png" width="100%">
</picture>

<sub>One panel per problem, plotted from the output of the numerical unit of my program.</sub>

</div>

## Overview

|              |                                                                                   |
| ------------ | --------------------------------------------------------------------------------- |
| **Course**   | Biocybernetics (EB234701), Class Q, Department of Biomedical Engineering, ITS     |
| **Student**  | Jeremia Christ Immanuel Manalu (5023231017)                                       |
| **Lecturer** | Course lecturer                                                                   |
| **Task**     | Three experimental steps towards model predictive control                         |
| **Program**  | `Project1`: one tab per problem, editable models, separate charts, equation sheet |

I discretise two continuous state-space models with the bilinear formula of the lecture, identify a state-space model from discrete step data with the Ho-Kalman method, and design a state observer by pole placement. The three problems turned out to be one chain, since the model that Problem 2 identifies is the plant of Problem 3.

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Problems and where I answer them

| #   | Problem                                                                                         | Report                   | Code                                                |
| --- | ----------------------------------------------------------------------------------------------- | ------------------------ | --------------------------------------------------- |
| 1   | Bilinear discretisation (T = 0.001 s), check against the sheet, second system, step and impulse | Sections 2.2.1 and 2.3.1 | `Discretise`, `Simulate`, `Eigenvalues`             |
| 2   | Ho-Kalman method with the SVD for A, B, C, D from step data (T = 0.1 s), saved process data     | Sections 2.2.2 and 2.3.2 | `MarkovFromStep`, `Hankel`, `SVDJacobi`, `HoKalman` |
| 3   | General observer gain of a 2 x 2 plant and a program for the given plant                        | Sections 2.2.3 and 2.3.3 | `ObserverGain2`, `SimulateObserver`                 |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## The equations

The lecture form of the bilinear transformation, with the factor T / (1 - T/2) in the input matrix that reproduces the sheet:

```math
A_d=\left(I-\tfrac{T}{2}A\right)^{-1}\left(I+\tfrac{T}{2}A\right),\qquad
B_d=\left(I-\tfrac{T}{2}A\right)^{-1}B\,\frac{T}{1-T/2},\qquad C_d=C,\quad D_d=D
```

The Ho-Kalman realisation from the Markov parameters g(k) = S(k) - S(k-1), the Hankel matrix H, its shifted copy H↑ and the SVD H = U Σ Vᵀ, truncated to the order n:

```math
A=\Sigma_1^{-1/2}U_1^{\mathsf T}H^{\uparrow}V_1\Sigma_1^{-1/2},\qquad
B=\text{first column of }\Sigma_1^{1/2}V_1^{\mathsf T},\qquad
C=\text{first row of }U_1\Sigma_1^{1/2},\qquad D=g(0)
```

The observer gain of a 2 x 2 plant with one output, from matching det(λI - A + K C) with (λ - p1)(λ - p2):

```math
K_1=\frac{\alpha m_{22}-C_2\beta}{\det M},\quad
K_2=\frac{C_1\beta-m_{21}\alpha}{\det M},\quad
\alpha=A_{11}+A_{22}-(p_1+p_2),\quad
\beta=\det A-p_1p_2
```

```math
m_{21}=C_1A_{22}-C_2A_{21},\qquad m_{22}=A_{11}C_2-A_{12}C_1,\qquad \det M=C_1m_{22}-C_2m_{21}=-\det\begin{bmatrix}C\\CA\end{bmatrix}
```

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## What I found

| Finding                                               | Detail                                                                                                                                                                                                                     |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The input matrix of the lecture carries T / (1 - T/2) | This form reproduces every printed digit of the sheet, the standard form with T alone misses it by T/2. The factor comes from (z + 1)/2 taken at the image of s = 1 rad/s and raises the input gain by 5.3 % at T = 0.1 s. |
| Problem 3 uses the result of Problem 2                | Lecture-formula data at T = 0.1 s, a 4 x 4 Hankel matrix and the balanced SVD split give A11 = 1.2009, A12 = -0.2486, A21 = 0.2486 and A22 = 0.7407, the plant of Problem 3 to three decimals.                                                    |
| The SVD of the lecture material is unsorted           | I wrote a one-sided Jacobi SVD that sorts the singular values and matches the lecturer's `svdku1.dat` to six decimals.                                                                                                     |
| The observer gain has a closed form                   | Both coefficient equations are linear in K1 and K2, and their determinant is minus the determinant of the observability matrix.                                                                                            |
| The impulse response depends on the pulse convention | The unit pulse u(0) = 1 of the lecture gives the Markov parameters, a pulse of area 1 (u(0) = 1/T) gives the response that matches the continuous impulse response cos 2t. Both differ only by the factor T = 0.001, which explains a factor of 1000 against programs that use the unit pulse. A check box selects the convention.                                     |
| The lecturer's program uses the same method | Its Ad and Bd, its Ho-Kalman plant and its observer gain agree with mine. It discretises system 2 with T = 0.1 s, and three defects change its curves. It resets only two of three states, it feeds the stage time of its Runge-Kutta-Nystrom routine in as the input (data settle at 1.05), and it plots each output one sample early. |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Program

| Unit                                                           | Role                                                                                                         |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| [`MPCModel.pas`](Program/MPCModel.pas)                         | Numerical unit without UI: matrices, discretisation, responses, eigenvalues, Jacobi SVD, Ho-Kalman, observer |
| [`Unit1.pas`](Program/Unit1.pas) / `.dfm`                      | Main form: three tabs, editable model tables, separate charts, result panels, message log                    |
| [`Unit2.pas`](Program/Unit2.pas) / `.dfm`                      | Equation window (LaTeX sheet stored in the form, used equations in yellow)                                   |
| [`FigureViewer.pas`](Program/FigureViewer.pas) / `.dfm`        | Reference figure window, 14 figures of the given material stored in the form, not auto-created               |
| [`Verification/TestMPC.dpr`](Program/Verification/TestMPC.dpr) | FPC test of the numerical unit, run by CI (exit code = failed checks)                                        |

| Tab       | Buttons                                                               | Charts and panels                                                                                                                                  |
| --------- | --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Problem 1 | Discretise, Step and impulse, Reset model                             | Ad, Bd, Cd, Dd with the check against the sheet, eigenvalues of Ad in the z plane, step and impulse response against the exact continuous response |
| Problem 2 | Generate step data, Ho-Kalman (SVD), Save .dat file, Load .dat file, Use in Problem 3 | step data with the identified model, Markov parameters, log10 of the singular values with the order threshold, all matrices of the process         |
| Problem 3 | Compute Kob, Simulate observer                                        | alpha, beta, det O and Kob, estimation error of the observer and of the open-loop model, both states                                               |

The system, the discretisation method (lecture formula, standard bilinear form, zero-order hold), the data source and the plant preset are chosen with radio buttons, and every matrix is an editable row of numbers in a table. Buttons and panel headers are painted with gradients and react to hover and click, CLEAR (green) asks before it resets every output and EXIT (red) closes the program. Over a chart the nearest point shows its values, the wheel zooms at the cursor, a drag zooms into a box, a right drag pans, a double click restores the full view and the legend check boxes hide or show a line. The pole chart opens scaled to the poles, which lie within 0.003 of z = 1 at T = 0.001 s, so the unit circle appears there as an almost vertical line, and a double click switches to the whole circle and back. Wrong inputs stop with a message (wrong row lengths, a singular I - T/2 A, too few samples for the Hankel matrix, an unobservable plant), and warnings such as an unstable pole stay in the message log. F1 opens the equations and F2 the reference figures of the active tab. Every tab can be saved as CSV (all chart data) and PNG, and Problem 2 also writes the whole Ho-Kalman process (data, Hankel matrices, U, Σ, V and the model) into one .dat file and reloads saved .dat files via Load .dat file to restore all Problem 2 inputs, charts, matrices and Problem 3 transfer state cleanly. My exports of the three tabs are in [`Data/`](Data/).

<p align="center"><img src="Program/Resources/sheet_equations.png" alt="Equation sheet of the program" width="70%"></p>

### Reference figures

The purple Reference figures button in the header and in the equation window, or F2, opens a window with the figures that the program is built on. They are cropped and scaled from the given material, never redrawn, and each page names its source and the part of the program that uses it. R1 to R8 are the primary figures, R9 to R14 additional references for questions. In the three screenshots of the lecturer's program the lecturer's initials in the window title are masked.

| #   | Content                                                        | Source                                   | Opened from         |
| --- | -------------------------------------------------------------- | ---------------------------------------- | ------------------- |
| R1  | Structure of model predictive control                          | MPC lecture slides, slide 16             | all tabs (overview) |
| R2  | Continuous state-space block diagram                           | Problem sheet, Problem 1                 | Problem 1 (F2)      |
| R3  | Bilinear discretisation, Ad, Bd, Cd, Dd                        | MPC lecture slides, slide 11             | Problem 1           |
| R4  | Step response model, h(i) = S(i) - S(i-1)                      | MPC lecture slides, slide 12             | Problem 2 (F2)      |
| R5  | Ho-Kalman steps 1 to 3, Hankel matrix, Ok and Cl               | State space model program slides, page 1 | Problem 2           |
| R6  | Ho-Kalman step 4, SVD, shifted Hankel matrix, A, B, C, D       | State space model program slides, page 2 | Problem 2           |
| R7  | Observer with the gain Kob                                     | Problem sheet, Problem 3                 | Problem 3 (F2)      |
| R8  | Observer error, open-loop prediction, pole placement           | MPC lecture slides, slide 25             | Problem 3           |
| R9  | Discrete state equations (additional)                          | MPC lecture slides, slide 10             | Problem 1           |
| R10 | Lecturer program, Discretization page (additional)             | Screenshot of MPC.exe                    | Problem 1           |
| R11 | Lecturer program, State Space Model page (additional)          | Screenshot of MPC.exe                    | Problem 2           |
| R12 | Plant and observer (additional)                                | Problem sheet, Problem 3                 | Problem 3           |
| R13 | Discrete observer inside the predictive controller (additional) | MPC lecture slides, slide 21             | Problem 3           |
| R14 | Lecturer program, Observer page (additional)                   | Screenshot of MPC.exe                    | Problem 3           |

| Key or mouse         | Action                                                   |
| -------------------- | -------------------------------------------------------- |
| F1                   | Equation window                                          |
| F2                   | Reference figures at the first figure of the active tab  |
| Left and Right arrow | Previous and next figure (in the figure window)          |
| Wheel, Shift + wheel | Scroll the figure, sideways with Shift                   |
| Esc                  | Close the equation or the figure window                  |

The figures are short attributed excerpts stored in `FigureViewer.dfm` as PNG, so they are visible in the Form Designer. The slides and the sheet themselves stay out of the repository (ISS-113). The crop boxes and the scripts that wrote the form are in [`Report/source/revisions/session6`](Report/source/revisions/session6/).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Results

| Problem     | Result                                                                                                                                        |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 1, system 1 | Ad and Bd equal to the sheet in all 12 entries (relative difference 2e-15), eigenvalues of Ad 1.002002, 1 and 0.998002, so the responses grow |
| 1, system 2 | poles on the unit circle (abs(z) - 1 = -1e-16), step response 0.5 sin 2t with a peak of 0.50025, impulse response cos 2t (pulse u(0) = 1/T) |
| 2           | singular values 0.1379, 0.0132, 1.5e-17, 4.9e-18, order 2, model reproduces the data within 2e-13, eigenvalues 0.9708 +/- 0.0942j             |
| 3           | det O = -0.010081, K1 = -2.4926 and K2 = -1.7150, error poles 0.8 and 0.7, error below 1 % after 25 samples                                        |
| Round 2     | Sampling-time sweep (T from 0.0001 to 0.5 s), rectangular Hankel duality, 3rd-order plant auto-order 3, Gaussian step noise (20-trial Monte Carlo cuts RMSE 336x from H 4x4 to 16x16 at sigma_n = 1E-4), and 9-regime observer pole plus sensor-noise sweep (2.5x to 25.2x, deadbeat (A - Kob C)^2 = 0 to 1E-16) |
| Batch-2     | Lossless Load .dat file round-trip (`ParseHoKalmanDat` and `btnP2Load`, 49/49 FPC checks, 2.50e-13 fit on H 4x4 and 6.13e-14 on H 10x10) plus 8-size Hankel sweep (2x2 to 10x10, clean eigenvalues invariant within 1.85e-15, and 100-run Monte Carlo at sigma_n = 1E-3 cuts pole error 40.7x and RMSE 109x from 4x4 to 10x10) |

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Build and run

1. Open [`Program/Project1.dproj`](Program/Project1.dproj) in RAD Studio Delphi 13 Florence (Community Edition is enough).
2. Check that `MPCModel.pas`, `Unit1.pas`, `Unit2.pas` and `FigureViewer.pas` are in the Project Manager.
3. Build and run (Win32 or Win64). TeeChart Standard ships with Delphi.

The CI test can be repeated with Free Pascal:

```bash
cd "Assignment 4_MPC Experimental Step/Program/Verification"
fpc -O2 -Fu.. -FU. -FE. TestMPC.dpr
./TestMPC > actual.txt && diff -u --strip-trailing-cr TestMPC_output.txt actual.txt
```

`./TestMPC --csv <folder>` also writes the responses and the Ho-Kalman process data that [`Report/source/figs.py`](Report/source/figs.py) plots for the report. The round-2 trial driver [`trial_a4.dpr`](Report/source/revisions/round2/trial_a4.dpr), figure script [`figs_r2.py`](Report/source/revisions/round2/figs_r2.py), report patchers [`patch_a4_r2.py`](Report/source/revisions/round2/patch_a4_r2.py), [`patch_a4_r2b_screenshots.py`](Report/source/revisions/round2/patch_a4_r2b_screenshots.py) and [`patch_a4_r2c_kloter2.py`](Report/source/revisions/round2/patch_a4_r2c_kloter2.py), and submission zip builder [`make_zip_a4.py`](Report/source/revisions/round2/make_zip_a4.py) keep the program archive separate from the report DOCX and PDF without build intermediates (ISS-150 to ISS-159).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

## Notes and issues

I checked the formulas against the lecture slides and the lecturer's data files and, as references only, against an earlier student program of this course. The first copy of the lecturer's simulator was an empty file, so I compared with its output files first. When the working version arrived without source code, I read its forms, strings and machine code and replayed its numerical parts. The findings are ISS-079 to ISS-084 and ISS-091, and the fixes after my first tests in Delphi are ISS-085 to ISS-090 in the [issue log](../ISSUES.md). The reference figure window is ISS-113, and the exit fix is ISS-114. Revision round 2 covers clean program zip packaging (ISS-150), full untruncated `Unit1.pas` listings and removal of a renumbering script defect (ISS-151), full `MPCModel.pas` numerical helper listings (ISS-152), flush-right three-column equations and exam-style derivations (ISS-153), expanded numerical trials with full OMML matrices (ISS-154), the Revision Log page (ISS-155), the `[Content_Types].xml` duplicate-PNG fix verified via Microsoft Word COM (ISS-156), the blank top-right cover attendance box in the first-page header (ISS-157), eight live Delphi 13 CE GUI screenshots in Section R.1 with the Round-2 Demo Handout PDF (ISS-158), and the Batch-2 demo revision adding `Load .dat file` (`ParseHoKalmanDat`, `btnP2Load`, `CaseC10` 49/49 FPC checks), Section R.2 on the `REVISION` pages (live reload screenshots, 6-step Ho-Kalman walkthrough, 8-size Hankel-matrix sweep with printed OMML matrices and Figure R.11, and consolidated trial summary across all 79 pages), and the refreshed 5-page Demo Handout PDF (ISS-159). The changes are in the [changelog](../CHANGELOG.md). The report sources and the scripts that build the Word file and the figures are in [`Report/source`](Report/source/).

<p align="right"><sub><a href="#top">Back to top</a></sub></p>

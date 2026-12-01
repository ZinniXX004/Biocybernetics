## 2.2 Answer and Code Explanation

The program is written in Delphi 13 (VCL) and is divided by task (Figure 2.1). ShoulderModel.pas holds the whole numerical part (arm model, Equation 1.8, the RKN step, the passive test and its identification, the PID loop with the adaptation, and the grid search) and contains no user interface code, so the same unit is compiled by Free Pascal in the regression test Verification/TestShoulder.dpr. ArmView.pas draws the arm with OpenGL, Unit1.pas is the main form, Unit2.pas shows the equation sheet, on which the equations used by the program are marked in yellow (Figure 2.3), and FigureViewer.pas shows the reference figures. The main window has a root column on the left with the 3D arm and the controls of the real-time run, which stays visible on every tab, and four tabs for the details of the problems (Figure 2.2). Every control, chart, series and legend is designed in the form file, so the layout is visible in the Form Designer. The listings below carry the line numbers of the source files. Numerical routines are shown complete, and lines of user interface routines that only fill controls or write messages are replaced by a comment with their line range.

Each part of the program starts from a figure that came with the problem, so the purple Ref. figures button (F2) opens a window with ten of them, one tab each: the problem text, the single pendulum, the segment weight and length tables and the screenshot of the lecturer program from the handout [@handout], and the Lagrangian method, the fourth order Runge-Kutta method, the PID loop, the tracking control code and the adaptive PID from the controller lecture [@ctrl1]. The figures are cropped from the source and scaled, not redrawn, and every tab names its source and the tab, equation and routine of the program that use it. F2 opens the figure of the active tab (the pendulum on tab 1, the PID loop on tab 2, the adaptive PID on tab 3 and the lecturer program on tab 4), and the same button on the equation sheet opens the Lagrangian method.

![](fig/fig2_1.png){width=15cm}

::: {custom-style="Caption Text"}
Figure 2.1. Units of the program. Unit1 uses ShoulderModel for every computation, ArmView for the 3D view, Unit2 for the equation sheet and FigureViewer for the reference figures; the test program uses ShoulderModel alone.
:::

![](fig/ph_main.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.2. Main window during a real-time run: 3D arm and run controls on the left, tab 2 (PID Tracking) with the scrolling charts on the right.
:::

![](fig/ph_sheet.png){width=13cm}

::: {custom-style="Caption Text"}
Figure 2.3. Equation sheet window with the derivation of Chapter I; the equations used by the program are marked in yellow.
:::

### 2.2.1 Problem 1: Motion Equation of the Shoulder Joint

The arm is one uniform rod with the mass and length of the selected table, and Equation 1.8 is its motion equation in both planes (Section 1.3). For the Dempster table, BW = 74 kg and BH = 171 cm, the arm has $m=3.700$ kg, $l=0.6609$ m and $I_o=ml^2/3=0.5387$ kg m², and the largest gravity moment is $mgl/2=11.99$ N m (Table 1.2). BuildArm evaluates Equations 1.1 to 1.4 for any table and subject. JointAccel is Equation 1.8 solved for $\ddot\theta$, and RKNStep is Equation 1.12 with the torque held over the step. Without damping and torque the total energy $\tfrac12I_o\dot\theta^2+mg\tfrac l2(1-\cos\theta)$ must stay constant. Over 10 s from $30^\circ$ the largest relative drift is $5\times10^{-12}$ with $h=1$ ms, and the error ratio between $h=2$ ms and $h=1$ ms is 16.2, which confirms the fourth order of the method (test case C2).

@@CODE ShoulderModel.pas BuildArm@@

@@CODE ShoulderModel.pas JointAccel@@

@@CODE ShoulderModel.pas RKNStep@@

### 2.2.2 Problem 2: Passive Joint Torque by an Iterative Computational Experiment

The passive test releases the relaxed arm from $30^\circ$ with $\tau=0$ and simulates 6 s with $h=1$ ms. MeasureFreeResponse finds the first three crossings of the rest angle, interpolated between the samples, and the largest deviation between each pair of crossings, refined with a parabola through the largest sample and its neighbours, and returns $\omega_n$ and $\zeta$ of Equation 1.10. The release amplitude itself is not used, because the first swing from $30^\circ$ is not yet in the linear range of $\sin\theta$ and would bias $\zeta$. On an exact damped oscillation with $\omega_n=6$ rad/s and $\zeta=0.3$ the routine returns both values within $5\times10^{-8}$ (test case C4).

IdentifyPassive is the iterative computational experiment of the handout. It starts from $C=0.5$ N m s/rad and $k=1$ N m/rad, simulates the passive test, measures $\omega_n$ and $\zeta$ and corrects $k$ and $C$ with Equation 1.11 until both relative errors are below $10^{-3}$. The targets are $k_{lit}=17.4$ N m/rad in the sagittal plane and 30 N m/rad in the frontal plane with $\zeta_t=0.76$ in both (Section 1.4), which gives $\omega_t=\sqrt{(k_{lit}+mgl/2)/I_o}=7.387$ rad/s and 8.829 rad/s. Because Equation 1.11 is exact for the linear system, the iteration converges in two corrections. The remaining correction compensates the small difference between the nonlinear swing and its linearization. If the arm does not swing through the rest angle twice, $C$ is halved and the test repeated, so an overdamped start value cannot stop the iteration.

@@CODE ShoulderModel.pas LiteratureTargets@@

@@CODE ShoulderModel.pas MeasureFreeResponse@@

@@CODE ShoulderModel.pas IdentifyPassive@@

### 2.2.3 Problem 3: Active Joint Torque by PID Control

The closed loop of Figure 1.3 is implemented once, in the class TTrackStepper, and used by both the batch runs of the tabs and the real-time run of the root column. Step computes the sample at $t=nh$: the reference of Equation 1.13, the error, the PID torque of Equation 1.14 and, when the integration is requested, one RKN step of Equation 1.8 to $t=(n+1)h$. With a torque limit (set in the settings, off by default), the integrator is only updated when the error drives the torque back into the limit (conditional integration), so the integral does not wind up while the torque is saturated. Step also adds up $e^2$ and $\tau^2$ for the RMSE and the RMS torque, keeps the last time at which $|e|$ was outside the band of Equation 1.15, and collects the gradients of the adaptation (Section 2.2.4). A run is stopped as diverged when $|\theta|$ exceeds $10^4$ degrees or is not a number. SetPassive turns a stepper into the passive release of Problem 2 for the real-time run: it sets $\theta$ to the release angle and $\dot\theta=0$, switches the adaptation off, and from then on Step applies $\tau=0$ and takes the deviation $\theta_0-\theta$ from the rest angle as the error, so Equation 1.8 is integrated with the passive torque alone.

@@CODE ShoulderModel.pas TTrackStepper.SetPassive@@

@@CODE ShoulderModel.pas TTrackStepper.Step@@

SimulateTracking runs a stepper over the time of a batch run, stores every sample (or every $k$-th sample of a long run) for the charts, and computes the metrics of Equation 1.15. The settling time is the time after the last sample outside the band, and the RMSE after $t_s$ is computed from the samples after it. With every stored sample it also stores the running RMSE, the RMSE of Equation 1.15 over the samples up to that time, which the error chart of tab 2 draws next to the error. Test case C12 steps a TTrackStepper sample by sample, as the real-time run does, and obtains the RMSE, the RMS torque, the largest torque, the settling time, the adapted gains and the stored running RMSE of SimulateTracking exactly, and in the passive mode the angles of SimulatePassive exactly, with no torque.

@@CODE ShoulderModel.pas SimulateTracking@@

The handout asks for appropriate $K_p$, $K_i$ and $K_d$ with a low RMSE. GridSearchGains simulates every combination of $K_p\in\{2,5,10,15,20,30,40\}$, $K_i\in\{0,5,10,20,40\}$ and $K_d\in\{0.1,0.25,0.5,1\}$ (140 sets per plane, 8 s each, with the identified $C$ and $k$). A set passes when its RMSE is below $0.75^\circ$ and the error settles inside the band. Among the passing sets the one with the smallest peak torque is chosen, because a lower torque is a lower muscular effort for the same accuracy. In the sagittal plane 92 sets pass and the choice is $K_p=10$, $K_i=40$, $K_d=0.1$. In the frontal plane 81 sets pass and the choice is $K_p=10$, $K_i=20$, $K_d=0.25$. These are the default gains of the program (test case C6).

@@CODE ShoulderModel.pas GridSearchGains@@

### 2.2.4 Problem 4: Other Movement Speeds and Adaptation of the Controller Parameters

The speed sweep of tab 3 repeats the tracking run of Section 2.2.3 for a list of frequencies with fixed gains and plots the RMSE against $f$ (Section 2.3.5). The adaptation of Equation 1.16 and 1.17 is part of TTrackStepper. During a cycle Step accumulates $-ee$, $-eI$ and $-eD$, and CloseCycle, called after every reference period, records the RMSE of the cycle and moves each gain by $-\eta_p$ times the mean gradient, limited to $[p_{\min},p_{\max}]$. The default learning rates are $\eta_{K_p}=\eta_{K_i}=5$ and $\eta_{K_d}=0.05$, and the bounds are 60, 80 and 3. With the mode "after every sample" the same gradient of one sample, scaled by $h$, is applied at every step. A freeze threshold stops the adaptation once a cycle RMSE is below it, so the gains do not keep growing when the criterion is already met. RunAdapt of the main form reads the settings of tab 3, runs SimulateTracking at the test frequency and fills the charts.

@@CODE ShoulderModel.pas TTrackStepper.CloseCycle@@

@@CODE Unit1.pas TForm1.RunAdapt | if APlane = plSagittal then >> ClearChart(chtCycle); >> choose the series of the plane, empty the charts || ClearChart(chtCycle); >> edtAdKp.Text >> fill the cycle RMSE, gain and angle charts || Log('INFO', 'Adaptation ' >> END >> messages: start and end gains, bound reached, criterion@@

### 2.2.5 Real-Time Simulation and 3D View

The root column has two real-time runs, which last until Stop is pressed, and a radio group that chooses the sagittal plane only, the frontal plane only or both planes for either run, the same three choices as the Sagittal, Frontal and Sag-Front batch runs of tab 2. Start active tracks the reference with the PID loop; StartLive reads the same inputs as the batch runs (subject, settings, $C$ and $k$, reference, gains and, if ticked, the adaptation settings of tab 3) for the chosen planes, checks them, and creates one TTrackStepper per chosen plane. A plane that is not chosen has no stepper, its arm stays at rest in the 3D view and its curves are not drawn, and the transversal phase angle of tab 4 is only drawn when both planes run. Start passive is the passive movement test of Problem 2 in real time: the arm is released in the chosen planes from the release angle of tab 1 with $\tau=0$ and return to rest through $C\dot\theta$ and $k(\theta-\theta_0)$ (SetPassive). Its angles also fill the passive chart of tab 1, and the error chart shows the deviation from rest. A timer fires about every 15 ms. tmrLiveTimer compares the simulated time with a stopwatch and makes as many steps of 1 ms as are needed to catch up, so the arm moves with the wall clock whatever the timer resolution is. Every 10 ms of simulated time a point is added to the charts of tabs 2, 3 and 4, together with the running RMSE of each stepper on the error chart, the time axes scroll over the last 10 s, and each closed cycle adds its RMSE and gains to the cycle charts. If the computer falls more than 0.25 s behind, the missing time is dropped instead of being simulated in one burst, and the delay is shown under the 3D view. A zoom or a pan of a chart stops its scrolling until a double click restores it, and a divergence or an error stops the run with a message.

@@CODE Unit1.pas TForm1.StartLive | if APassive then #3 >> END >> message to the log: release angle or frequency, gains, adaptation@@

@@CODE Unit1.pas TForm1.AddLivePoint@@

@@CODE Unit1.pas TForm1.tmrLiveTimer@@

The 3D view draws the arm of the model in the root column (Figure 2.4). The moving arm has a humeral head, a tapered upper arm, the elbow with its hinge ring and axis, the forearm, the wrist, the palm, four fingers of three phalanges and a thumb of a metacarpal and two phalanges. The elbow and the fingers do not move, because the model is one rigid segment. DrawArm applies the abduction about $z$ and then the flexion about the turned $x$ axis, so the two independent planar models are combined only for the picture. The target angles are drawn as a transparent red arm that is 6 % thicker, so the two arms never share a surface. The red and blue rods are the flexion and abduction axes, the arcs show both angles from the hanging position, the transparent planes are the sagittal and the frontal plane through the shoulder, and labels name the axes, planes and joints. The camera orbits the shoulder (yaw about $y$, pitch about $x$) by track bars or a drag of the mouse and zooms with the wheel, an axis cross in the lower left corner turns with the camera, and the upper left corner shows the time, both angles with their targets, the camera and the running RMSE.

@@CODE ArmView.pas TArmView.DrawFinger@@

@@CODE ArmView.pas TArmView.DrawArm@@

![](fig/ph_3d.png){width=12cm}

::: {custom-style="Caption Text"}
Figure 2.4. 3D view during a real-time run, with the target arm, the rotation axes, the angle arcs, the planes and the labels.
:::

### 2.2.6 Verification and Continuous Integration

TestShoulder.dpr compiles ShoulderModel.pas with Free Pascal and checks it in twelve cases (Table 2.1). Its output is compared line by line with a golden file, and the exit code is the number of failed checks. crosscheck.py then repeats the model, the identification, the tracking and the adaptation with an independent Python implementation using the classic fourth order Runge-Kutta method and compares 15 numbers. A GitHub Actions workflow runs both on every change of the program, so a change of the numerical code that alters a result is noticed before it reaches the report.

::: {custom-style="Caption Text"}
Table 2.1. Test cases of TestShoulder.dpr (all pass).
:::

| Case | What is checked                                                    | Result                                                     |
|---|---|---|
| C1   | Arm of all five tables; Dempster m, l, $I_o=ml^2/3$, composite COM | m = 3.7000 kg, l = 0.660915 m, $I_o$ = 0.538731 kg m²      |
| C2   | Energy drift without damping, order of the RKN step                | drift $5.0\times10^{-12}$, error ratio 16.2                |
| C3   | Static angle under a constant torque of 5 N m                      | $9.765206^\circ$, error $2\times10^{-15}$                  |
| C4   | $\omega_n$ and $\zeta$ of an exact damped oscillation              | both within $5\times10^{-8}$                               |
| C5   | Passive identification, both planes                                | converged in 3 tests each                                  |
| C6   | Grid search, both planes                                           | 92 and 81 of 140 sets pass; default gains chosen           |
| C7   | Tracking at 0.25 Hz, no derivative kick                            | RMSE 0.4005 and 0.7035 deg, $\tau(0)=100.2$ N m            |
| C8   | Speeds 0.1 to 1 Hz with fixed gains                                | Table 2.6                                                  |
| C9   | Adaptation per cycle at 1 Hz                                       | last cycle RMSE 0.345 and 0.191 deg, $K_p$ never decreases |
| C10  | Another table with $C$, $k$ and gains scaled by the mass ratio     | same trajectory within $1.4\times10^{-14}$ deg             |
| C11  | Torque limit 30 N m, frontal | $\lvert\tau\rvert\le30$ N m, RMSE 0.844 deg |
| C12  | Sample by sample stepper (real-time run) against SimulateTracking and SimulatePassive | RMSE, running RMSE, torques, $t_s$, adapted gains and passive angles equal |

## 2.3 Execution Analysis

All results are for BW = 74 kg, BH = 171 cm, the Dempster table, $h=1$ ms and the default inputs unless stated otherwise. The numbers come from the numerical unit of the program (the test program and a data program for the figures), and the screenshots are runs of the program itself.

### 2.3.1 Arm Model for the Five Tables

Table 2.2 lists the arm for every table of the handout. The mass ranges from 3.63 kg (Clauser et al.) to 4.59 kg (Braune and Fischer), and $I_o$ and the gravity moment scale with it, because all tables share the length percentages. With the $C$, $k$ and gains found for the Dempster arm, a heavier arm tracks slightly worse (RMSE up to 0.434 deg in the sagittal plane) but still meets the criterion. If $C$, $k$ and the gains are scaled with the mass ratio, Equation 1.8 divided by $m$ is the same for every table and the trajectory does not change at all (test case C10), so a new table only needs a new identification.

::: {custom-style="Caption Text"}
Table 2.2. Arm model for the five tables and tracking at 0.25 Hz with the $C$, $k$ and gains of the Dempster arm (not scaled).
:::

| Table              | m (kg) | $I_o$ (kg m²) | $mgl/2$ (N m) | RMSE sagittal (deg) | RMSE frontal (deg) |
| ------------------ | ------ | ------------- | ------------- | ------------------- | ------------------ |
| Harless            | 4.292  | 0.6249        | 13.914        | 0.422               | 0.727              |
| Braune and Fischer | 4.588  | 0.6680        | 14.873        | 0.434               | 0.738              |
| Dempster           | 3.700  | 0.5387        | 11.995        | 0.400               | 0.703              |
| Clauser et al.     | 3.626  | 0.5280        | 11.755        | 0.398               | 0.701              |
| Hall               | 4.218  | 0.6142        | 13.674        | 0.420               | 0.724              |

### 2.3.2 Passive Test and Identification of C and k

Figure 2.5 shows the released arm with the start values and with the identified values. With $C=0.5$ and $k=1$ the arm swings with $\omega_n=4.88$ rad/s and $\zeta=0.096$, far from the targets. After the first correction both errors are below 0.4 %, and the second correction meets the tolerance (Table 2.3). The identified sagittal arm ($C=6.049$ N m s/rad, $k=17.400$ N m/rad) and the stiffer frontal arm ($C=7.230$, $k=30.000$) both return to rest within about one second with one small undershoot, which is the expected behaviour of $\zeta=0.76$. The identified $k$ equals the target $k_{lit}$ within $10^{-4}$ N m/rad, which shows that the measurement of Equation 1.10 and the correction of Equation 1.11 agree. Figure 2.6 shows the same result on tab 1 of the program.

![](fig/fig2_passive.png){width=15cm}

::: {custom-style="Caption Text"}
Figure 2.5. Passive movement test: release from $30^\circ$ with the start values and with the identified $C$ and $k$ of both planes.
:::

::: {custom-style="Caption Text"}
Table 2.3. Iterations of the passive identification (targets $\omega_t$ = 7.3867 and 8.8290 rad/s, $\zeta_t$ = 0.76).
:::

| Plane    | Test | C (N m s/rad) | k (N m/rad) | $\omega_n$ (rad/s) | $\zeta$ | $\omega_n$ error (%) | $\zeta$ error (%) |
| -------- | ---- | ------------- | ----------- | ------------------ | ------- | -------------------- | ----------------- |
| Sagittal | 0    | 0.5000        | 1.0000      | 4.8791             | 0.0956  | -33.95               | -87.42            |
| Sagittal | 1    | 6.0460        | 17.5699     | 7.4080             | 0.7575  | 0.29                 | -0.33             |
| Sagittal | 2    | 6.0487        | 17.4001     | 7.3867             | 0.7600  | 0.00                 | 0.00              |
| Frontal  | 0    | 0.5000        | 1.0000      | 4.8791             | 0.0956  | -44.74               | -87.42            |
| Frontal  | 1    | 7.2271        | 30.1699     | 8.8468             | 0.7582  | 0.20                 | -0.24             |
| Frontal  | 2    | 7.2298        | 30.0001     | 8.8290             | 0.7600  | 0.00                 | 0.00              |

![](fig/ph_tab1.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.6. Tab 1 of the program after the identification of both planes.
:::

### 2.3.3 PID Tracking at 0.25 Hz

With the gains of the grid search both planes meet the criterion at the speed of the lecturer screenshot (Figure 2.7, Table 2.4). In the sagittal plane the arm starts at rest on the reference ($r(0)=0$), the error stays below $1.26^\circ$ and settles inside the band after 0.089 s, and the RMSE is $0.400^\circ$. The torque follows a sine of about 15 N m, mostly the gravity moment and the passive spring at $30^\circ$. In the frontal plane the cosine reference starts at $10^\circ$ while the arm hangs at $0^\circ$, so the first error is $10^\circ$ and the first torque is $K_pe_0+K_ie_0h=100.2$ N m. This peak is the response to the initial step, not to the movement: after 0.1 s the torque stays below 8 N m, the error settles after 0.148 s, and the RMSE after $t_s$ is $0.331^\circ$. The RMSE over the whole run, $0.703^\circ$, contains the transient. The steady error of both planes is a sine that lags the reference, because the integral and proportional terms need an error to produce the torque that moves the arm. Figure 2.8 shows the same run on tab 2.

![](fig/fig2_track.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.7. Tracking at 0.25 Hz with the default gains: target and realized angles, joint torques and tracking errors of both planes.
:::

::: {custom-style="Caption Text"}
Table 2.4. PID performance at 0.25 Hz (8 s run, $h$ = 1 ms, band $0.75^\circ$).
:::

| Plane | $K_p$, $K_i$, $K_d$ | RMSE (deg) | RMSE after $t_s$ (deg) | $t_s$ (s) | max $\lvert e\rvert$ (deg) | max $\lvert\tau\rvert$ (N m) | RMS $\tau$ (N m) |
|---|---|---|---|---|---|---|---|
| Sagittal | 10, 40, 0.1         | 0.4005     | 0.3887                 | 0.089     | 1.26  | 15.26                     | 10.87   |
| Frontal  | 10, 20, 0.25        | 0.7035     | 0.3306                 | 0.148     | 10.00 | 100.20 (7.97 after 0.1 s) | 6.68    |

![](fig/ph_tab2.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.8. Tab 2 of the program after Sag-Front at 0.25 Hz with the default gains.
:::

### 2.3.4 Comparison with the Lecturer Program and Earlier Reports

Table 2.5 compares my program with the lecturer program shown in the handout and with two shoulder reports of earlier students, which I name only by letter. The lecturer program tracks the same reference with an RMSE of about $0.82^\circ$ in its screenshot, slightly above the criterion, while my gains reach $0.40^\circ$ and $0.70^\circ$. Both earlier reports model one rod per plane with fixed $C$ and $k$, compute the RMSE as a running value over the run and set the gains by hand. Report A reports about $2^\circ$ in the sagittal and $3^\circ$ in the frontal plane with fixed gains and $0.734^\circ$ and $1.595^\circ$ after its adaptation. The main differences of my program are the identification of $C$ and $k$ from literature targets instead of fixed values, the systematic choice of the gains, the cycle-wise adaptation with bounds, and the test program that checks the numbers.

::: {custom-style="Caption Text"}
Table 2.5. Comparison with the lecturer program (handout screenshot) and two earlier student reports.
:::

| Aspect                            | My program                                  | Lecturer program                | Earlier report A                       | Earlier report B                      |
| --------------------------------- | ------------------------------------------- | ------------------------------- | -------------------------------------- | ------------------------------------- |
| Model | one rod per plane, Eq. 1.8 | one rod per plane | one rod per plane | one rod per plane |
| C and k | identified from literature targets | not shown | fixed values | fixed values |
| Gains | grid search, lowest peak torque | not shown | by hand ($K_p$ 30, $K_i$ 5, $K_d$ 2) | typed by hand |
| RMSE at the reference speed (deg) | 0.40 and 0.70 | about 0.82 (screenshot) | about 2 and 3; 0.734 and 1.595 adapted | running value over the run |
| Settling time | Eq. 1.15, band 0.75 deg | not shown | not found in the report | not found in the report |
| Adaptation | per cycle or per sample, own gains per plane, bounded | not shown | per sample, decaying learning rate | per sample, one gain set for both planes |
| 3D view | detailed arm, axes, arcs, planes, real time | arm with hand, purple scene | not compared | not compared |

### 2.3.5 Other Movement Speeds

Table 2.6 and Figure 2.9 show the tracking with the fixed gains of Table 2.4 at 0.1 to 1 Hz. The RMSE grows with the speed in both planes, because the lag of the PID loop is almost a constant time, so the error amplitude grows with the angular velocity of the reference. The sagittal plane, whose amplitude is three times larger, is more sensitive. At 0.5 Hz its RMSE of $0.722^\circ$ still meets the criterion, but the steady error amplitude of about $1^\circ$ leaves the $0.75^\circ$ band every half cycle, so there is no settling time. At 1 Hz the error amplitude is about $1.8^\circ$ and the RMSE $1.32^\circ$ (Figure 2.9, right). The frontal RMSE grows less, but it exceeds the criterion from 0.5 Hz on, partly because of the initial $10^\circ$ error, and at 1 Hz the error just stays inside the band after 7.9 s. These are the cases that need the adaptation.

::: {custom-style="Caption Text"}
Table 2.6. Tracking at other movement speeds with fixed gains.
:::

| Plane | f (Hz) | Peak speed (deg/s) | RMSE (deg) | RMSE after $t_s$ (deg) | $t_s$ (s) | max $\lvert\tau\rvert$ after 0.1 s (N m) |
|---|---|---|---|---|---|---|
| Sagittal | 0.10   | 18.8               | 0.163      | 0.163                  | 0.000     | 15.13 |
| Sagittal | 0.25   | 47.1               | 0.400      | 0.389                  | 0.089     | 15.26 |
| Sagittal | 0.50   | 94.2               | 0.722      | none                   | none      | 18.81 |
| Sagittal | 1.00   | 188.5              | 1.324      | none                   | none      | 21.13 |
| Frontal  | 0.10   | 6.3                | 0.642      | 0.159                  | 0.145     | 8.85  |
| Frontal  | 0.25   | 15.7               | 0.703      | 0.331                  | 0.148     | 7.97  |
| Frontal  | 0.50   | 31.4               | 0.775      | 0.466                  | 0.159     | 9.11  |
| Frontal  | 1.00   | 62.8               | 0.870      | 0.559                  | 7.879     | 15.39 |

![](fig/fig2_sweep.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.9. RMSE against the movement speed with fixed gains (left) and the sagittal error at 1 Hz, which leaves the settling band every half cycle (right).
:::

### 2.3.6 Adaptation of the Controller Parameters at 1 Hz

The adaptation runs 20 s at 1 Hz from the gains of Table 2.4 with the default learning rates (Figure 2.10, Table 2.7). In the sagittal plane the cycle RMSE falls from $1.68^\circ$ in the first cycle to $0.61^\circ$ in the second and to $0.345^\circ$ in the last, while $K_p$ grows from 10 to 41.8. $K_i$ hardly changes, because $\overline{eI}$ averages almost to zero over a cycle of a sine error, and $K_d$ settles at 0.14. In the frontal plane the first update raises $K_p$ to 28 and drives $K_d$ to almost zero, after which the cycle RMSE stays near $0.19^\circ$. The update after every sample gives almost the same result with a smoother start (Table 2.7). The criterion is met from the second cycle on in both planes. Because $\overline{ee}\ge0$, $K_p$ never decreases (test case C9), so without the upper bound of 60 it would keep growing for as long as any error remains. The freeze threshold of tab 3 stops the update once a cycle meets a chosen RMSE, for example at $K_p=28.7$ with a threshold of $0.5^\circ$ (Table 2.8). Figure 2.11 shows tab 3 after the sweep and the adaptation.

![](fig/fig2_adapt.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.10. Adaptation at 1 Hz: RMSE of every reference cycle (left) and $K_p$ and $K_d$ after every cycle (right).
:::

::: {custom-style="Caption Text"}
Table 2.7. Adaptation at 1 Hz, 20 s, $\eta$ = 5, 5, 0.05.
:::

| Plane    | Mode       | Start $K_p$, $K_i$, $K_d$ | End $K_p$, $K_i$, $K_d$ | First cycle RMSE (deg) | Last cycle RMSE (deg) |
| -------- | ---------- | ------------------------- | ----------------------- | ---------------------- | --------------------- |
| Sagittal | per cycle  | 10, 40, 0.1               | 41.81, 40.02, 0.140     | 1.678                  | 0.345                 |
| Sagittal | per sample | 10, 40, 0.1               | 39.62, 40.01, 0.131     | 1.24                   | 0.361                 |
| Frontal  | per cycle  | 10, 20, 0.25              | 31.93, 20.02, 0.001     | 1.894                  | 0.191                 |
| Frontal  | per sample | 10, 20, 0.25              | 30.69, 20.01, 0.064     | 1.81                   | 0.199                 |

![](fig/ph_tab3.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.11. Tab 3 of the program after the speed sweep and the adaptation of the sagittal gains at 1 Hz.
:::

### 2.3.7 Real-Time Run, 3D View and Phase Plots

During the real-time run the 3D arm moves with the clock in the chosen planes, and every chart that belongs to the movement follows it. With one plane chosen the arm moves only in that plane, which shows the flexion and the abduction of Problems 3 and 4 one at a time. Tab 4 shows the transversal phase angle, flexion against abduction at the same instant, and the phase plane of each plane (Figure 2.12). With $A_{sag}\sin(2\pi ft)$ against $A_{fro}\cos(2\pi ft)$ the target is an ellipse with half axes of $30^\circ$ and $10^\circ$, and the realized points lie on it once the transient has passed, as in the lecturer screenshot. The phase planes are closed loops of a periodic steady state. With the adaptation ticked the same run adapts the gains of both planes cycle by cycle, and tab 3 shows the cycle RMSE falling while $K_p$ rises (Figure 2.13). The real-time run gives the same numbers as the batch runs, because both use TTrackStepper (test case C12).

The running RMSE shows how the RMSE of a run builds up. In the sagittal plane at 0.25 Hz it stays between $0.38^\circ$ and $0.50^\circ$ from the first cycle on and ends at $0.400^\circ$. In the frontal plane it starts at $10^\circ$, the initial error of the cosine reference, falls to $1.06^\circ$ at 3 s and crosses $0.75^\circ$ only after about 6.7 s, so the frontal RMSE of $0.703^\circ$ over 8 s meets the criterion only because the run is long enough to dilute the start transient. Start passive with both planes chosen releases the arm from $30^\circ$ in both planes (Figure 2.14). The sagittal arm enters the $0.75^\circ$ band at 0.47 s with an undershoot of $0.748^\circ$, and the stiffer frontal arm at 0.56 s after an undershoot of $0.752^\circ$, the same curves as the batch test of Figure 2.5. In this mode the running RMSE measures the deviation from rest and falls as $1/\sqrt t$ once the arm rests, so it has no criterion to meet.

![](fig/ph_live_passive.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.14. Start passive with both planes chosen: the arm released from $30^\circ$ in real time, tab 1 with the passive chart and the error chart with the running RMSE.
:::

![](fig/ph_tab4.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.12. Tab 4 during a real-time run: transversal phase angle and phase planes.
:::

![](fig/ph_live_adapt.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.13. Tab 3 during a real-time run at 1 Hz with the adaptation of both planes.
:::

### 2.3.8 Parameter Variations

Table 2.8 collects further variations. Halving or doubling the time step changes the RMSE by less than $0.001^\circ$, so 1 ms is fine enough. A torque limit of 30 N m cuts the frontal start peak of 100 N m; the arm then reaches the reference later and the RMSE over the run rises to $0.844^\circ$, while the sagittal plane, which never needs more than 15 N m, is not affected. A sagittal amplitude of $60^\circ$ doubles the peak speed and gives the same picture as 0.5 Hz: an RMSE near the criterion and no settling time. Adaptation at 0.5 Hz lowers the sagittal cycle RMSE from $0.77^\circ$ to $0.42^\circ$ with $K_p=24.3$. Table 2.9 lists my own cases run on the program, and Figure 2.15 shows one of them.

::: {custom-style="Caption Text"}
Table 2.8. Parameter variations (other inputs at their defaults).
:::

| Variation                                | Sagittal result                            | Frontal result                 |
| ---------------------------------------- | ------------------------------------------ | ------------------------------ |
| $h$ = 2 ms                               | RMSE 0.4006 deg, $t_s$ 0.090 s             | RMSE 0.7042 deg, $t_s$ 0.146 s |
| $h$ = 0.5 ms                             | RMSE 0.4004 deg, $t_s$ 0.089 s             | RMSE 0.7031 deg, $t_s$ 0.149 s |
| Torque limit 30 N m                      | unchanged (max 15.3 N m)                   | RMSE 0.844 deg, $t_s$ 0.107 s  |
| Torque limit 20 N m                      | unchanged                                  | RMSE 0.931 deg, $t_s$ 0.132 s  |
| Amplitude $60^\circ$ (0.25 Hz)           | RMSE 0.773 deg, no $t_s$, max 29.2 N m     |                                |
| Adaptation at 0.5 Hz, 20 s               | cycle RMSE 0.772 to 0.420 deg, $K_p$ 24.3  |                                |
| Adaptation at 1 Hz, freeze below 0.5 deg | last cycle 0.490 deg, $K_p$ frozen at 28.7 |                                |

::: {custom-style="Caption Text"}
Table 2.9. My own cases run on the program (to be filled from my runs).
:::

| Case | Inputs changed | RMSE sagittal (deg) | RMSE frontal (deg) | $t_s$ (s) | Observation |
| ---- | -------------- | ------------------- | ------------------ | --------- | ----------- |
| 1    | [to fill]      | [to fill]           | [to fill]          | [to fill] | [to fill]   |
| 2    | [to fill]      | [to fill]           | [to fill]          | [to fill] | [to fill]   |
| 3    | [to fill]      | [to fill]           | [to fill]          | [to fill] | [to fill]   |

![](fig/ph_cases.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.15. One of my own cases of Table 2.9 on the program.
:::

## 2.4 Evaluation and Discussion

The single pendulum of Equation 1.8 reproduces the behaviour that Chapter I predicts. The passive test oscillates with the $\omega_n$ and $\zeta$ of Equation 1.9 within 0.3 % before the last correction, the RKN step has the order of Section 1.5, and the energy of the undamped arm is conserved to $10^{-11}$. The model is a strong simplification of the shoulder. The uniform rod places the centre of mass at 0.330 m, while the three segment centres of the Dempster table give 0.276 m, so the gravity moment and $I_o$ are overestimated by about 20 % and 28 %. The two planes are independent, the elbow is locked, and the scapula and the clavicle do not move, so the model is meant for moderate angles. Its torques are therefore of the right order but not those of a real arm.

The passive coefficients rest on literature targets that do not describe this posture (Section 1.4). Zhang et al. measured about the abduction axis, Hwang et al. at $45^\circ$ of flexion in a horizontal direction, and Chang et al. in four directions of a supported arm. The identified $C$ and $k$ are therefore values that give a plausible relaxed swing, and the literature only supports their order of magnitude, not their exact values. The iteration itself is exact for the linear system, so any other targets typed into tab 1 are reached in two or three tests.

The PID loop meets the criterion at the reference speed with modest gains, and the choice by the lowest peak torque avoids the large gains that would also pass. Two results need care when they are read. The frontal torque of 100 N m at $t=0$ is the response to the initial $10^\circ$ step of the cosine reference and is exactly the transient that the settling time measures; after 0.1 s the torque is below 8 N m, a realistic value for the shoulder, and a torque limit of 30 N m removes the peak at the cost of a slower start (Table 2.8). The missing settling time of the sagittal plane at 0.5 and 1 Hz does not mean that the loop is unstable. The steady error is a sine whose amplitude grows with the speed, and once it exceeds the band of Equation 1.15 the error leaves the band every half cycle, so the definition gives no settling time although the RMSE at 0.5 Hz still meets the criterion.

The gradient adaptation of Equations 1.16 and 1.17 restores the criterion at 1 Hz within two cycles in both planes. Its behaviour follows from the gradients: $\overline{ee}$ is never negative, so $K_p$ only grows and the bound is needed; $\overline{eI}$ averages out over a cycle, so $K_i$ stays; and $\overline{eD}$ is negative for a lagging sine error in the frontal plane, so $K_d$ is driven to zero. The rule therefore reduces the error mostly by a stiffer proportional action, with larger torques as the price. This matches the MIT rule in the literature, which adapts towards a smaller error without a guarantee of stability for large learning rates [@astromw]. In the real-time run the same stepper gives the same numbers, so the demonstration on the 3D view shows the results of this chapter and not a separate approximation.

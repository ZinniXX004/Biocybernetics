## 2.2 Answer and Code Explanation

The program is written in Delphi 13 (VCL) and is divided by task. KneeModel.pas holds the whole numerical part (data file, anthropometry, Equations 1.3 to 1.8, RK4 with sensitivities, identification, parameter file) and contains no user-interface code, so the same unit is compiled by Free Pascal in the regression test Verification/TestKnee.dpr. LseDemo.pas computes the sine example of the sheet, KneeView.pas draws the OpenGL scene, Unit1.pas is the main form, Unit2.pas shows the equation sheet with the implemented equations in yellow and FigureViewer.pas shows the reference figures. The listings below carry the line numbers of the source files. Numerical routines are shown complete, and lines of user-interface routines that only fill controls are replaced by a comment with their line range.

The reference figure window FigureViewer.pas shows the figures on which the program is built, so that every core part can be traced to the material given with the assignment. It holds eight figures reproduced unchanged, only cropped and scaled. Five come from the problem sheet [@sheet], namely the pendulum test with the knee angle measured from the horizontal, the measured knee angle of the test, the Least Squared Error loop of system, model, squared error and adaptation algorithm, the error surface with the gradient descent and the charts of the sine example. Three are slides of the lecture on closed control of gait restoration by functional electrical stimulation [@ce2], namely the musculoskeletal leg model with its motion equation, which the sheet also shows, the parameter adaptation by gradient descent and the response of the knee in the passive test. Figures R1 to R6 are the primary figures and R7 and R8 additional references, and each page names its source and the part of the program that uses it. The purple button Reference figures in the header of the main window, or the key F2, opens the window at the figure of the active tab, R2 for the identification, R3 for the torques and R6 for the LSE example, and the same button in the equation window opens R4. The pictures are stored in FigureViewer.dfm, so they are visible in the Form Designer, and the form is created only when it is opened for the first time.

### 2.2.1 Problem 1: Motion Equation of the Knee Joint

I derive the motion equation from the Lagrangian of Equation 1.1, as in Assignment 2. The partial derivatives of $L=\tfrac12I\dot\theta^2+mgl_c\sin\theta$ are

$$\frac{\partial L}{\partial\dot\theta}=I\dot\theta,\qquad \frac{d}{dt}\frac{\partial L}{\partial\dot\theta}=I\ddot\theta,\qquad \frac{\partial L}{\partial\theta}=mgl_c\cos\theta .$$

Inserting them into Equation 1.2 gives $I\ddot\theta-mgl_c\cos\theta=\tau_p$, which is Equation 1.3 after moving the gravity term to the right. The torque $\tau_p$ of Equation 1.4 is written exactly as on the sheet, with the passive joint parameters $c$, $k_1$ to $k_4$, $\varphi_1$ and $\varphi_2$. The moment of inertia must be taken about the knee, because the knee is the fixed axis. Winter gives the radius of gyration about the centre of mass as $0.416L$, and the parallel axis theorem yields the same value as the proximal radius of Equation 1.5 [@winter],

$$I=m(0.416L)^2+m(0.606L)^2=0.5403\,mL^2=m(0.735L)^2 .$$

MakeAnthro evaluates Equation 1.5 together with the thigh and foot sizes that the 3D view needs. PassiveTorque is Equation 1.4. Each exponential passes through SafeExp, which limits its argument to $\pm60$ and counts the limited calls, so a wrong start value or a diverging run can never raise a floating point overflow. With $e^{60}\approx1.1\times10^{26}$ the limited value is still far beyond any plausible torque, and the simulation stops at its range check instead (Section 2.2.3).

@@CODE KneeModel.pas MakeAnthro@@

@@CODE KneeModel.pas SafeExp@@

@@CODE KneeModel.pas PassiveTorque@@

### 2.2.2 Problem 2: Objective Function and Gradients

The objective is the sum of squared errors of Equation 1.7 over the 256 samples of a trial, or of all three trials. Its gradient needs $\partial\theta(t_k)/\partial p_i$, and $\theta(t_k)$ is the solution of a differential equation. I therefore write Equation 1.3 as the state equations of Equation 2.1, with the angular acceleration $\alpha$, and differentiate both equations with respect to each parameter $p_i$. With $s_i=\partial\theta/\partial p_i$ and $v_i=\partial\omega/\partial p_i$ the chain rule turns $\partial\dot\omega/\partial p_i=\partial\alpha(\theta,\omega,\mathbf p)/\partial p_i$ into the sensitivity equations of Equation 2.2 [@khalil]. The release angle comes from the data and does not depend on the parameters, so all sensitivities start at zero.

::: {custom-style="Highlighted Equation"}
$$\dot\theta=\omega,\qquad \dot\omega=\alpha=\frac{mgl_c\cos\theta+\tau_p}{I} \qquad\qquad (2.1)$$
:::

::: {custom-style="Highlighted Equation"}
$$\dot s_i=v_i,\qquad \dot v_i=\alpha_\theta\,s_i+\alpha_\omega\,v_i+\frac{\partial\alpha}{\partial p_i},\qquad s_i(0)=v_i(0)=0 \qquad\qquad (2.2)$$
:::

The partial derivatives follow from Equation 1.4. With $E_1=e^{-k_2(\theta-\varphi_1)}$ and $E_3=e^{k_4(\theta-\varphi_2)}$, differentiating $E_1$ with respect to $k_2$ brings down the factor $-(\theta-\varphi_1)$ and with respect to $\varphi_1$ the factor $k_2$, which gives Equation 2.3.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}&\alpha_\theta=\frac{-mgl_c\sin\theta-k_1k_2E_1+k_3k_4E_3}{I},\quad \alpha_\omega=-\frac{c}{I},\quad \frac{\partial\alpha}{\partial c}=-\frac{\omega}{I},\quad \frac{\partial\alpha}{\partial k_1}=\frac{E_1}{I},\quad \frac{\partial\alpha}{\partial k_2}=-\frac{k_1(\theta-\varphi_1)E_1}{I}\\&\frac{\partial\alpha}{\partial k_3}=\frac{E_3}{I},\quad \frac{\partial\alpha}{\partial k_4}=\frac{k_3(\theta-\varphi_2)E_3}{I},\quad \frac{\partial\alpha}{\partial\varphi_1}=\frac{k_1k_2E_1}{I},\quad \frac{\partial\alpha}{\partial\varphi_2}=-\frac{k_3k_4E_3}{I} \qquad\qquad (2.3)\end{aligned}$$
:::

The chain rule of the sheet then gives the gradient as a sum over the samples, Equation 2.4. Because $\partial J/\partial e_k=e_k$ and $\partial e_k/\partial\theta_k=-1$, each sample contributes $-e_k s_i(t_k)$. The sum $\sum_k s_i^2$ is the diagonal of the Gauss-Newton approximation of $\partial^2J/\partial p_i^2$ and is used to scale the steps (Section 2.2.4) [@nocedal].

::: {custom-style="Highlighted Equation"}
$$\frac{\partial J}{\partial p_i}=\sum_k\frac{\partial J}{\partial e_k}\,\frac{\partial e_k}{\partial\theta_k}\,\frac{\partial\theta_k}{\partial p_i}=-\sum_k e_k\,s_i(t_k) \qquad\qquad (2.4)$$
:::

Deriv is the right-hand side of Equations 2.1 to 2.3 for the 16 states $\theta$, $\omega$, $s_i$ and $v_i$. Evaluate simulates every selected trial from its release with $\dot\theta_0=0$, accumulates $J$, the gradient of Equation 2.4, the diagonal $\sum s_i^2$, the RMSE in degrees and the largest error, and returns $J=\infty$ when a simulation fails.

@@CODE KneeModel.pas Deriv@@

@@CODE KneeModel.pas Evaluate@@

### 2.2.3 Problem 3: Skeleton Program of the Movement Simulation

The data file stores the time with three decimals, and its steps alternate between 0.046 s and 0.047 s (149 and 1042 times). Their mean is 0.0468749 s, which is $T=3/64$ s (21.33 Hz) within $10^{-7}$ s, so I use $T=3/64$ s instead of a fixed 0.047 s. Simulate integrates Equations 2.1 and 2.2 with RK4 (Equation 1.6) and $n$ sub-steps per sample, $h=T/n$, so the model is sampled exactly at the data instants without interpolation. Against a reference with $h=T/64$ the largest angle error is 0.0231° for $h=T$, 0.0015° for $h=T/2$ and $9.5\times10^{-5}$° for $h=T/4$. The ratio of 15.7 between the last two confirms the fourth order of the method, and I chose $h=T/4$ as the default. After every step the state is checked, and a run with $|\theta|>10$ rad, $|\dot\theta|>1000$ rad/s or a value that is not finite stops with a message instead of an exception. Without passive torque the mechanical energy $\tfrac12I\dot\theta^2-mgl_c\sin\theta$ stays constant within $3\times10^{-6}$ of its value over 12 s, which checks Equation 1.3 and the integrator together.

@@CODE KneeModel.pas Simulate@@

The skeleton is drawn from the model itself. KneePose turns $\theta$ into the points of the leg, with the shank along $(\cos\theta,-\sin\theta)$ and the foot at a right angle to it, and the 3D view draws the bench, the thigh, the shank and the foot from these lengths. The model leg is blue, the measured angle of the same instant is a transparent orange copy, the yellow arc is $\theta$, the red point and arrow are the centre of mass and $mg$, and the purple arc is $\tau_p$, whose length is proportional to its magnitude and whose arrow shows its direction. Only the knee angle moves, the camera only orbits (yaw about $y$, pitch about $x$) and zooms, and an axis cross and labels name the axes and values (Figure 2.1).

@@CODE KneeModel.pas KneePose@@

@@CODE KneeView.pas TKneeView.DrawShankFoot@@

@@CODE KneeView.pas TKneeView.Render | if (FRC = 0) or (AWnd <> FWnd) then >> glViewport(0, 0, AWidth, AHeight); >> create the rendering context on first use and make it current@@

![](fig/ph_3d.png){width=12cm}

::: {custom-style="Caption Text"}
Figure 2.1. 3D view of the knee pendulum during a real-time run (trial 1), with the angle, weight and passive torque labelled.
:::

The movement is shown in real time. START REAL-TIME draws the swing sample by sample on the 3D view and on the charts of both tabs, pass after pass, until the same button (then labelled STOP) is pressed. The sample of a pass follows the wall clock, PassSampleIndex, so at speed x1 the 12 s of a trial take 12 s whatever the timer resolution is, and higher speeds (up to x100) make a demonstration of the whole identification practical. The timer adds the new samples of every chart and ends a pass at its last sample or where the model stopped.

@@CODE KneeModel.pas PassSampleIndex@@

@@CODE Unit1.pas TForm1.tmrRTTimer@@

@@CODE Unit1.pas TForm1.RTAddSample@@

### 2.2.4 Problem 4: Optimisation Program to Identify the Parameters

Equation 1.8 with one common $\mu$ moves $c$ (order 0.3 N m s/rad) and $k_2$ (order 7 /rad) by steps of very different relative size. A $\mu_0$ small enough for the most sensitive parameter leaves the others almost frozen, and a larger one makes the sensitive ones overshoot. I therefore keep the adaptation coefficient of the sheet and add three safeguards, Equation 2.5. Each step is divided by the diagonal $\sum_k s_i^2$ of Section 2.2.2 (diagonal scaling), each change is limited to 25 % of $\max(|p_i|,\text{floor}_i)$, and a trial step is accepted only if $J$ does not grow [@nocedal]. A rejected step leaves the parameters unchanged and halves $\mu_0$. The counter $k$ of $\mu(k)$ counts accepted iterations, and $c$, $k_2$ and $k_4$ are kept non-negative because a negative damping or decay rate has no physical meaning. The run stops when the relative decrease of $J$ stays below $10^{-7}$ in 10 accepted iterations in a row (converged), when no step reduces $J$ any more ($\mu_0$ below $10^{-9}$ of its start, stalled), at the iteration limit, or when the user stops it.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}&\Delta p_i=-\mu(k)\,D_i\,\frac{\partial J}{\partial p_i},\qquad D_i=\Big(\sum_k s_i^2(t_k)\Big)^{-1}\ \text{(scaled) or}\ 1\ \text{(plain)}\\&\left|\Delta p_i\right|\le0.25\max\left(\left|p_i\right|,\text{floor}_i\right),\qquad \text{accepted only if } J(\mathbf p+\Delta\mathbf p)\le J(\mathbf p) \qquad\qquad (2.5)\end{aligned}$$
:::

The parameters to optimise are ticked in the program. Equation 2.3 shows why the two angles cannot be identified together with the factors in front of the exponentials. Since $k_1e^{-k_2(\theta-\varphi_1)}=(k_1e^{k_2\varphi_1})e^{-k_2\theta}$, a change of $\varphi_1$ is the same as a change of $k_1$, and the sensitivities are exactly proportional, Equation 2.6. The test confirms $s_{\varphi_1}=k_1k_2s_{k_1}$ and $s_{\varphi_2}=-k_3k_4s_{k_3}$ to $7\times10^{-16}$, so J has a valley of equal values along these directions, and the program identifies $c$ and $k_1$ to $k_4$ with $\varphi_1=10^\circ$ and $\varphi_2=70^\circ$ fixed by default.

$$s_{\varphi_1}=k_1k_2\,s_{k_1},\qquad s_{\varphi_2}=-k_3k_4\,s_{k_3} \qquad\qquad (2.6)$$

TKneeIdentifier.Step makes one iteration of Equation 2.5. Identify runs it in a timer for about 60 ms per tick, so the window stays responsive and the charts of J and of the parameters grow while it works. The real-time run calls the same routine once at the end of every pass, RTEndPass, as the earlier programs update their parameters once per epoch. With the default settings the real-time run at x20 ends with exactly the parameters of Identify after 172 passes (TestKnee C17).

@@CODE KneeModel.pas TKneeIdentifier.Step@@

@@CODE Unit1.pas TForm1.tmrIdentTimer@@

@@CODE Unit1.pas TForm1.RTEndPass@@

The sheet demonstrates the adaptation loop with a sine, Equation 2.7, where $f$ is updated at every sample $t=kT_s$ [@sheet]. The sheet writes $\partial y/\partial f=t\cos2\pi ft$, while the exact derivative of $\sin2\pi ft$ has the factor $2\pi$. The factor only rescales $\mu_0$, so I kept the sheet form as the default and the exact form as an option. RunLseDemo returns all curves of the example.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}&x=\sin2\pi f_{sys}t,\quad y=\sin2\pi ft,\quad \frac{\partial J}{\partial f}=\frac{\partial J}{\partial e}\,\frac{\partial e}{\partial y}\,\frac{\partial y}{\partial f}=-e\,\frac{\partial y}{\partial f}\\&\frac{\partial y}{\partial f}=t\cos2\pi ft\ \text{(sheet)}\quad\text{or}\quad 2\pi t\cos2\pi ft\ \text{(exact)} \qquad\qquad (2.7)\end{aligned}$$
:::

@@CODE LseDemo.pas RunLseDemo@@

### 2.2.5 Problem 5: Integration Program

The form joins the units into one program (Figure 2.2). The left column holds the Run card with Simulate, Identify, Stop and START REAL-TIME with its speed, and below it the inputs of the active tab. These are the data file and the trial, the subject with buttons for BW 60 kg, BH 170 cm and for my own BW 74 kg, BH 171 cm, the seven values of Equation 1.4 with their Identify boxes, Save parameters and Load parameters, and the settings of Equation 2.5. The 3D view is a column outside the tabs, so it stays visible on every tab and follows every run. The first tab shows the angle fit, J with the RMSE and the parameter trajectories, and the second tab the torques against $\theta$ with the present state, the phase plane, the residual and the torques over time (Figure 2.3). The third tab is the LSE example of the sheet. The result box lists the subject, the trial, the parameters, $J$, the RMSE and the rest angle, and the message box logs every step with warnings in orange and errors in red.

![](fig/ph_ident.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.2. Main window after Identify with the default values (trial 1).
:::

![](fig/ph_rt.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.3. Second tab during START REAL-TIME (trial 1, x20, parameters updated after each pass).
:::

The result box and the second tab also report the rest angle $\theta^*$ of the model. It is the root of Equation 1.3 with $\dot\theta=\ddot\theta=0$, Equation 2.8. StaticEquilibrium scans 0° to 150° in steps of 0.5° and refines the first sign change by bisection.

::: {custom-style="Highlighted Equation"}
$$mgl_c\cos\theta^*+k_1e^{-k_2(\theta^*-\varphi_1)}+k_3e^{k_4(\theta^*-\varphi_2)}=0 \qquad\qquad (2.8)$$
:::

@@CODE KneeModel.pas StaticEquilibrium@@

StartRealTime reads and checks every input, starts the identification when the update box is ticked and fixes the axes of the charts to the whole pass, so the curves grow without the axes jumping. Save parameters writes the seven values of Equation 1.4 and the subject as key and value lines (with full precision when the table still shows the last result), and Load parameters reads them back. ParseParamFile also accepts the short names and the keys of the parameter.txt files of the earlier programs (C, phase_1 and phase_2, angles in degrees), keeps the present value of every missing key and refuses a line that is not a number.

@@CODE Unit1.pas TForm1.StartRealTime | if LUpdate and ((LMask[C_PAR_PHI1] >> StopAnim; >> warning when phi1 with k1 or phi2 with k3 is ticked || if LUpdate then #2 >> tmrRT.Enabled := True; >> log line of the start@@

@@CODE KneeModel.pas ParseParamFile | LKey := BareKey(Copy(LLine >> if not TryStrToFloat(LText, LV, Fs) >> map the key to a parameter index: c, k1 to k4, phi1 or phase_1, phi2 or phase_2, body weight and height; other keys are skipped || AFile.HasBody := LHasBW and LHasBH; >> END >> check the body values and build the message@@

Errors never stop the program. Every input is checked before a run, the numerical routines return a status instead of raising, an unexpected exception is caught by the application handler, logged to KneeIdent_error.log and shown at most once every 2 s, and the 3D view falls back to a 2D side view when OpenGL cannot start. The test Verification/TestKnee.dpr runs 17 cases with 42 checks on the numerical unit, and a GitHub workflow compiles it with Free Pascal and compares its output with the stored golden file on every change.

## 2.3 Execution Analysis

### 2.3.1 Data File and Trials

The file passsive2 (1).DAT holds 1192 samples of the knee angle over 55.8 s. It does not contain one swing but three pendulum trials, each starting from a manual lift of the shank to about 5° to 9° and ending at rest (Figure 2.4). DetectTrials finds the releases at samples 70, 497 and 910 as the last plateau sample before the angle rises by more than 1° per sample, and every trial is followed for 256 samples (12 s), which ends before the next lift. Table 2.1 shows that the three swings are nearly the same. The first peak reaches 109° to 112°, which is about 20° past the vertical, the first swing lasts 1.03 s and the shank comes to rest at 73.1° to 73.2°.

![](fig/fig2_data.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.4. Knee angle of the data file with the three releases and the 256 samples used per trial.
:::

::: {custom-style="Caption Text"}
Table 2.1. The three trials of the data file ($T=3/64$ s).
:::

| Trial | Release sample | Release time (s) | $\theta_0$ (deg) | First peak (deg) | First minimum (deg) | First period (s) | Rest, last 2 s (deg) |
|---|---|---|---|---|---|---|---|
| 1 | 70 | 3.281 | 7.23 | 110.1 | 41.0 | 1.031 | 73.23 |
| 2 | 497 | 23.297 | 8.56 | 112.3 | 41.6 | 1.031 | 73.14 |
| 3 | 910 | 42.656 | 5.31 | 109.1 | 42.4 | 1.031 | 73.05 |

### 2.3.2 Identification of Trial 1

With the default subject (BW 60 kg, BH 170 cm) and the start values of Table 2.2, Identify converges after 172 iterations without a rejected step (Figure 2.2). J falls from 3.242 rad² to 0.0951 rad², that is to 2.9 % of its start, and the RMSE from 9.12° to 1.56° (Figure 2.5). The start values swing too fast and come to rest at 79.6°, while the identified model follows the amplitude and the phase of every swing and rests at 73.88° against 73.23° in the data. The largest error of 5.5° occurs in the first second, and the RMSE is 2.76° over the first 2 s and 1.18° afterwards, so most of the remaining error belongs to the first swing.

::: {custom-style="Caption Text"}
Table 2.2. Start values and identified parameters for trial 1 (BW 60 kg, BH 170 cm, $\varphi_1$ and $\varphi_2$ fixed).
:::

| Quantity | Start | Identified |
|---|---|---|
| $c$ (N m s/rad) | 0.5 | 0.3137 |
| $k_1$ (N m) | 0.1 | -3.369 |
| $k_2$ (1/rad) | 5 | 7.209 |
| $k_3$ (N m) | -1 | -2.247 |
| $k_4$ (1/rad) | 3 | 1.731 |
| $\varphi_1$, $\varphi_2$ (deg) | 10, 70 | 10, 70 (fixed) |
| $J$ (rad²) | 3.242 | 0.09508 |
| RMSE, largest $\lvert e\rvert$ (deg) | 9.12, 22.8 | 1.56, 5.55 |
| Rest angle, Equation 2.8 (deg) | 79.6 | 73.88 (data 73.23) |

![](fig/fig2_fit.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.5. Trial 1 with the start values and the identified parameters (a) and the residual of both (b).
:::

The torques of the identified model explain the shape of the swing (Figure 2.6a). The flexion term $k_3e^{k_4(\theta-\varphi_2)}$ is negative everywhere and grows with $\theta$, so it resists flexion and moves the rest angle in front of the vertical, where it balances the remaining gravity torque of about 2.5 N m. The extension term with $k_1<0$ only matters below about 20°, the first 0.2 s after the release. The phase plane of Figure 2.6b shows the model spiral on top of the measured points, with the largest difference in the first half swing. The second tab of the program shows the same curves while a real-time run draws them, with the present state as a point on the torque chart (Figure 2.3).

![](fig/fig2_torque.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.6. Torques of the identified model at $\dot\theta=0$ with the rest angle (a) and phase plane of trial 1 (b).
:::

### 2.3.3 Convergence and the Adaptation Coefficient

Table 2.3 lists the result of trial 1 for different $\mu_0$ with the other settings at their defaults. With diagonal scaling, $\mu_0=0.5$ and $\mu_0=50$ reach the same minimum (B in Figure 2.7), with $k_2\approx7.2$ and an RMSE of 1.5616°, while $\mu_0=5$ and $\mu_0=500$ reach a second minimum (A), with $k_2\approx72$, $k_1\approx-0.23$ and an RMSE of 1.72° (Figure 2.8). J is therefore not convex in $(k_1,k_2)$. In minimum A the extension term is a short and strong pulse that only acts in the very first samples, in minimum B a weaker and wider one. Which minimum is found depends on the size of the first steps, not on $\mu_0$ being large or small. The smallest $\mu_0=0.05$ is too slow and stops at the iteration limit. Without scaling, $\mu_0=0.1$ comes close to minimum B only after 5000 iterations, and smaller values stay far away, which is the slow convergence on badly scaled parameters expected in Section 1.5.

::: {custom-style="Caption Text"}
Table 2.3. Trial 1 for different adaptation coefficients (start values of Table 2.2, $\tau=1000$).
:::

| Step | $\mu_0$ | Result | Iterations (rejected) | $J$ (rad²) | RMSE (deg) | $k_1$ (N m) | $k_2$ (1/rad) |
|---|---|---|---|---|---|---|---|
| scaled | 0.05 | iteration limit | 5000 (0) | 0.1139 | 1.709 | -3.503 | 3.825 |
| scaled | 0.5 (default) | converged, minimum B | 172 (0) | 0.09508 | 1.562 | -3.369 | 7.209 |
| scaled | 5 | converged, minimum A | 278 (4) | 0.1157 | 1.723 | -0.232 | 72.91 |
| scaled | 50 | converged, minimum B | 264 (7) | 0.09508 | 1.562 | -3.369 | 7.210 |
| scaled | 500 | converged, minimum A | 219 (11) | 0.1156 | 1.722 | -0.244 | 71.82 |
| plain | 0.001 | iteration limit | 5000 (0) | 0.4501 | 3.398 | | |
| plain | 0.01 | iteration limit | 5000 (0) | 0.1503 | 1.963 | | |
| plain | 0.1 | iteration limit | 5000 (2) | 0.09909 | 1.594 | | |

![](fig/fig2_conv.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.7. J per iteration for the two minima and for plain gradient descent (a) and the path of $k_1$ and $k_2$ to each minimum (b).
:::

![](fig/ph_mu5.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.8. First tab after Identify with $\mu_0=5$, the second minimum of J.
:::

### 2.3.4 Trials 2 and 3 and All Three Trials

Table 2.4 compares the identification of each trial and of all three together. The RMSE stays between 1.65° and 1.78°, and $c$, $k_3$ and $k_4$ differ by less than 9 % between the trials, so the damping and the flexion term are well defined by the data. $k_1$ and $k_2$ vary more, from -3.26 to -3.93 N m and from 6.0 to 8.8 /rad, because they only shape the first fraction of a second. Fitting all three trials at once takes 3466 iterations, since one parameter set must suit three slightly different releases, and gives values between those of the single trials.

::: {custom-style="Caption Text"}
Table 2.4. Identification of the single trials and of all three trials (BW 60 kg, BH 170 cm, default settings).
:::

| Trials | Iterations | RMSE (deg) | $c$ (N m s/rad) | $k_1$ (N m) | $k_2$ (1/rad) | $k_3$ (N m) | $k_4$ (1/rad) |
|---|---|---|---|---|---|---|---|
| 1 | 172 | 1.562 | 0.3137 | -3.369 | 7.209 | -2.247 | 1.731 |
| 2 | 126 | 1.781 | 0.3044 | -3.935 | 8.763 | -2.233 | 1.735 |
| 3 | 775 | 1.652 | 0.3315 | -3.257 | 5.998 | -2.313 | 1.724 |
| 1, 2 and 3 | 3466 | 1.751 | 0.3149 | -3.381 | 5.611 | -2.253 | 1.747 |

### 2.3.5 My Own Body Weight and Height

The subject only enters Equation 2.1 through $mgl_c$ and $I$. Dividing Equation 1.3 by $I$ with the values of Equation 1.5 gives Equation 2.9. The gravity term depends on $L$ alone, so a heavier subject of the same height moves the same way if every torque in $\tau_p$ grows with $m$. In other words $c$, $k_1$ and $k_3$ scale with the body weight while $k_2$, $k_4$, $J$ and the RMSE stay the same.

$$\ddot\theta=\frac{mgl_c}{I}\cos\theta+\frac{\tau_p}{I}=\frac{0.606\,g}{0.735^2L}\cos\theta+\frac{\tau_p}{m(0.735L)^2} \qquad\qquad (2.9)$$

The test confirms this. With BW 74 kg the parameters of BW 60 kg multiplied by 74/60 give the same J to $10^{-11}$. Identifying trial 1 with my own values, BW 74 kg and BH 171 cm, gives the results of Table 2.5 and Figure 2.9. The ratios of $c$ and $k_3$ are 1.25 and 1.24, close to the mass ratio 1.233, and the slightly larger length $L$ from 1 cm more body height changes $k_4$ by 1.6 % and the RMSE from 1.562° to 1.580°. The body weight therefore changes the size of the identified passive torque, while its shape is fixed by the measured motion.

::: {custom-style="Caption Text"}
Table 2.5. Trial 1 for the default subject and for my own body weight and height.
:::

| Subject | Iterations | RMSE (deg) | $c$ (N m s/rad) | $k_1$ (N m) | $k_2$ (1/rad) | $k_3$ (N m) | $k_4$ (1/rad) |
|---|---|---|---|---|---|---|---|
| BW 60 kg, BH 170 cm | 172 | 1.562 | 0.3137 | -3.369 | 7.209 | -2.247 | 1.731 |
| BW 74 kg, BH 171 cm | 153 | 1.580 | 0.3913 | -4.160 | 7.262 | -2.780 | 1.758 |
| Ratio | | | 1.248 | 1.235 | 1.007 | 1.237 | 1.016 |

![](fig/ph_own.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.9. First tab after Identify with my own body weight and height (BW 74 kg, BH 171 cm).
:::

### 2.3.6 Identifying the Two Angles as Well

When $\varphi_1$ and $\varphi_2$ are also ticked, the run reaches the iteration limit with an RMSE of 1.5625°, no better than the 1.5616° with the angles fixed. The angles drift to 26.9° and 57.1°, while $k_1$ and $k_3$ shrink to -0.457 and -1.520 N m. The products $k_1e^{k_2\varphi_1}$ and $k_3e^{-k_4\varphi_2}$ carry the actual information (Equation 2.6), so the extra freedom only moves the parameters along the valley of J. Fixing the angles is therefore not a loss of model quality but the condition for a unique result.

### 2.3.7 LSE Example of the Sheet

With $f_{sys}=1.68$ Hz, $f_0=1$ Hz, $T_s=0.01$ s, $\mu_0=2.8$ and $\tau=43$ the sheet form of Equation 2.7 reaches 1.68 Hz and stays within 1 % from sample 28, which matches the chart of the problem sheet (Figures 2.10 and 2.11) [@sheet]. With the exact derivative and the same $\mu_0$ every step is $2\pi$ times larger, the frequency overshoots into a neighbouring minimum of J and ends at 17.94 Hz. Dividing $\mu_0$ by $2\pi$ restores the sheet result exactly. The missing $2\pi$ of the sheet is thus absorbed in $\mu_0$, and J of a sine has many local minima in $f$, so the start frequency and $\mu_0$ must be chosen together.

![](fig/fig2_lse.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.10. Model frequency $f(k)$ of the LSE example for the sheet form and the exact form of the derivative.
:::

![](fig/ph_lse.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.11. LSE example tab with the values of the problem sheet.
:::

### 2.3.8 Comparison with the Sheet and the Earlier Programs

The lecturer did not provide a program for this assignment, so I compare my results with the problem sheet and with the knee programs of earlier students (seniors) and of a classmate, which all share one structure. Table 2.6 lists the differences. The earlier programs measure the angle from the vertical, multiply the torque by $\pi/180$ and divide the $k_3$ term by 50, which makes the units of the parameters impossible to interpret. They count the inertia twice ($ml^2/4+I$ with $I=ml^2/3$, that is $7ml^2/12$), use a mass of $0.044BW-1.60$ (1.04 kg at 60 kg) without a traceable source, and step with 0.047 s. Their objective is $\tfrac12(\sum e)^2$ with the signed error, so positive and negative errors cancel and the run can stop at a mean error of 0.001 while the swing is still far off, and their gradient is the derivative of $\ddot\theta$ at the last state of an epoch instead of the sensitivity of the whole trajectory. With the parameters reported by one earlier program, their own formulation reproduces the data with an RMSE of 10.76°, against 1.56° here. Loading such a parameter.txt into my program shows the same incompatibility, because their $k_3>0$ pulls the leg into flexion and every pass stops after 0.8 s (Figure 2.12).

::: {custom-style="Caption Text"}
Table 2.6. Problem sheet, earlier student programs and this program.
:::

| Aspect | Problem sheet | Earlier programs | This program |
|---|---|---|---|
| Angle | from the horizontal | from the vertical ($90^\circ-\theta$), gravity with sin | from the horizontal, Equation 1.3 |
| Inertia about the knee | not given | $ml^2/4+ml^2/3$ (counted twice) | $m(0.735L)^2$, Winter |
| Mass of foot and leg | not given | $0.044BW-1.60$ | $0.061BW$, Winter |
| Torque units | Equation 1.4 | $\times\pi/180$, $k_3$ term $/50$ | SI, Equation 1.4 as written, $k_3<0$ |
| Time step | not given | 0.047 s, one RK step per sample | $T=3/64$ s, $h=T/4$ |
| Objective | $\tfrac12\sum e^2$ | $\tfrac12(\sum e)^2$, stop at mean $e\le0.001$ | $\tfrac12\sum e^2$, RMSE reported |
| Gradient | chain rule of a static model | $\partial\ddot\theta/\partial p$ at the last state | sensitivity equations, Equation 2.4 |
| Step | $\mu(k)=\mu_0/(1+k/\tau)$ | same, per parameter | same, with scaling, limit and rejection |
| Parameters | seven | seven | five, $\varphi_1$ and $\varphi_2$ fixed |
| Data | one swing on the chart | fixed indices 67 to 371 | three trials detected |
| RMSE of trial 1 | | 10.76° (replay) | 1.56° |

![](fig/ph_earlier.png){width=16cm}

::: {custom-style="Caption Text"}
Figure 2.12. Real-time run after loading the parameter.txt of an earlier program (update not ticked).
:::

## 2.4 Evaluation and Discussion

The identified model reproduces all three swings with an RMSE of about 1.6°, and after the first two seconds the RMSE of trial 1 drops to 1.2°. This shows that Equation 1.3 with the passive torque of Equation 1.4 is a sound description of the relaxed knee. The damping $c\approx0.31$ N m s/rad and the flexion term with $k_3\approx-2.25$ N m and $k_4\approx1.73$ /rad are consistent between the trials and set the decay and the rest angle of 73.9°. Their sign agrees with Section 1.1, since a passive torque that resists flexion must point towards extension, so with $\theta$ from the horizontal the sheet formula needs $k_3<0$. The negative $k_1$ is harder to read as tissue stiffness. The release lies somewhere inside one sampling period and the shank was lifted by hand, so the model starts from rest at the last plateau sample while the real leg may already be moving, and starting one sample later changes the fit noticeably. The extension term, which only acts in the first 0.2 s, absorbs this release, which is why $k_1$ and $k_2$ vary most between the trials and why J has two minima that differ only in this short interval. An identification that also estimated the release time and velocity would separate the two effects.

The adaptation loop of the sheet works as the theory of Section 1.5 predicts once its gradient is exact. The sensitivity equations give the derivative of the whole trajectory to $10^{-8}$ of a finite difference, the step of Equation 2.5 keeps the search-then-converge coefficient of the sheet, and the rejection of steps that raise J makes J fall monotonically. Plain gradient descent with the same exact gradient is still very slow because of the parameter scales, which explains why the earlier programs needed hand-made factors such as $\pi/180$ and $/50$. The non-convex J means that any gradient method finds the minimum nearest to its path, so the result has to be checked by its physical sense (rest angle, sign of $k_3$) and by several starts, as in Table 2.3.

The anthropometry links the identified torques to a subject. Winter's coefficients are averages, so the values of Table 1.1 are estimates for an unknown person, and the data file does not say whose leg it is. Equation 2.9 makes this uncertainty explicit, since a wrong body weight only rescales $c$, $k_1$ and $k_3$ and leaves the fit unchanged. The one-segment model also ignores the knee as a sliding joint, the biarticular muscles whose passive force depends on the hip angle [@riener], and any reflex activity, which a pendulum test of a patient with spasticity would show as additional braking [@bajd]. Within these limits the program meets the five problems of the sheet, and it stays robust against inputs that break the earlier programs, such as $k_3>0$, which only shortens each pass with a warning.

# CHAPTER I. FUNDAMENTAL THEORY

## 1.1 Shoulder Joint and Planes of Movement

The shoulder joint (glenohumeral joint) is a ball and socket joint between the head of the humerus and the glenoid of the scapula. It allows rotation about three axes, and movements of the arm are described in the anatomical planes [@enoka]. In the sagittal plane the arm swings forwards (flexion) and backwards (extension) about a medial-lateral axis, and in the frontal plane it moves away from the trunk (abduction) and back towards it (adduction) about an anterior-posterior axis. The handout asks for both movements of the arm, each modelled as a single pendulum hanging from a fixed shoulder [@handout]. Figure 1.1 shows the two planes and the two rotation axes in the geometry of the 3D view of my program, with the axes named as in the program: $x$ lateral, $y$ up and $z$ anterior. Flexion turns the arm about $x$ towards $+z$, and abduction turns it about $z$ towards $+x$. The real shoulder also moves the scapula and the clavicle, so a fixed axis is a simplification that holds best for moderate angles [@winter].

![](fig/fig1_1.png){width=15cm}

::: {custom-style="Caption Text"}
Figure 1.1. Frontal plane with abduction (left, $45^\circ$) and sagittal plane with flexion (right, $50^\circ$) of the arm model, drawn with the geometry of the 3D view of my program. The red rod is the flexion axis ($x$), the blue rod the abduction axis ($z$), and the arcs show the angles from the hanging position.
:::

## 1.2 Anthropometric Model of the Arm

The upper arm, the forearm and the hand are joined into one rigid segment, because the handout asks for one single pendulum per plane and allows the simple rod model [@handout]. The mass is the sum of the three segment percentages of the body weight in the table of the selected investigator, and the length is the sum of the three length percentages of the body height (Table 1.1, Equations 1.1 and 1.2). The segment tables go back to cadaver measurements, of which Dempster's is the most widely used [@dempster], [@winter]. For a uniform rod the centre of mass lies at $l/2$, the moment of inertia about the centre of mass is $ml^2/12$, and the parallel axis theorem gives the moment of inertia about the shoulder, Equations 1.3 and 1.4.

::: {custom-style="Highlighted Equation"}
$$m=\frac{(p_{ua}+p_{la}+p_{h})\,BW}{100} \qquad\qquad (1.1)$$
:::

::: {custom-style="Highlighted Equation"}
$$l=\frac{(17.20+15.70+5.75)\,BH}{100} \qquad\qquad (1.2)$$
:::

::: {custom-style="Highlighted Equation"}
$$I_g=\frac{ml^2}{12} \qquad\qquad (1.3)$$
:::

::: {custom-style="Highlighted Equation"}
$$I_o=I_g+m\left(\frac l2\right)^2=\frac{ml^2}{3} \qquad\qquad (1.4)$$
:::

::: {custom-style="Caption Text"}
Table 1.1. Arm segment percentages of the handout used by the program (weight in % of BW, length in % of BH, centre of gravity in % of the segment length from the proximal end).
:::

| Investigator          | Upper arm (% BW) | Forearm (% BW) | Hand (% BW)      | Arm (% BW) | m for BW = 74 kg (kg)        |
| --------------------- | ---------------- | -------------- | ---------------- | ---------- | ---------------------------- |
| Harless               | 3.2              | 1.7            | 0.9              | 5.8        | 4.292                        |
| Braune and Fischer    | 3.3              | 2.1            | 0.8              | 6.2        | 4.588                        |
| Dempster (default)    | 2.8              | 1.6            | 0.6              | 5.0        | 3.700                        |
| Clauser et al.        | 2.6              | 1.6            | 0.7              | 4.9        | 3.626                        |
| Hall                  | 3.25             | 1.8            | 0.65             | 5.7        | 4.218                        |
| Length (% BH)         | 17.20            | 15.70          | 5.75             | 38.65      | l = 0.6609 m for BH = 171 cm |
| Centre of gravity (%) | 43.6             | 43.0           | 49.4 (Hall 46.8) | rod: 50    | composite: 0.2762 m          |

With my body weight of 74 kg and body height of 171 cm, the Dempster table gives the arm of Table 1.2. The composite centre of gravity, computed with the three segment centres of the table, lies 0.276 m from the shoulder instead of $l/2=0.330$ m, so the uniform rod overestimates the gravity moment by about 20 %. Section 2.4 discusses this simplification.

::: {custom-style="Caption Text"}
Table 1.2. Subject and arm model (Dempster table).
:::

| Quantity                       | Value                                                                | Equation |
| ------------------------------ | -------------------------------------------------------------------- | -------- |
| Subject                        | Jeremia Christ Immanuel Manalu (5023231017), BW = 74 kg, BH = 171 cm |          |
| Mass m                         | 3.7000 kg                                                            | 1.1      |
| Length l                       | 0.660915 m                                                           | 1.2      |
| $I_g$                          | 0.134683 kg m²                                                       | 1.3      |
| $I_o$                          | 0.538731 kg m²                                                       | 1.4      |
| Largest gravity moment $mgl/2$ | 11.9946 N m ($g=9.81$ m/s²)                                          | 1.8      |

## 1.3 Lagrangian Derivation of the Motion Equation

The angle $\theta$ is measured from the hanging position, positive for flexion in the sagittal model and for abduction in the frontal model. The centre of mass moves on a circle of radius $l/2$, so its speed is $\tfrac l2\dot\theta$, and the rod also turns about its centre of mass. The kinetic and potential energies are Equations 1.5 and 1.6, and the Euler-Lagrange equation with the generalized force $Q$ of the joint torques is Equation 1.7 [@lagr]. The active torque $\tau$ comes from the muscles (the PID controller of Problem 3), and the passive torque of the relaxed joint is a viscous and an elastic term about the rest angle $\theta_0=0$.

$$T=\tfrac12m\left(\tfrac l2\dot\theta\right)^2+\tfrac12I_g\dot\theta^2=\tfrac12I_o\dot\theta^2 \qquad\qquad (1.5)$$

$$V=mg\tfrac l2(1-\cos\theta) \qquad\qquad (1.6)$$

$$\begin{aligned}L&=T-V,\qquad \frac{d}{dt}\frac{\partial L}{\partial\dot\theta}-\frac{\partial L}{\partial\theta}=Q\\Q&=\tau-C\dot\theta-k(\theta-\theta_0)\end{aligned} \qquad\qquad (1.7)$$

With $\partial L/\partial\dot\theta=I_o\dot\theta$ and $\partial L/\partial\theta=-mg\tfrac l2\sin\theta$, Equation 1.7 gives the motion equation of both planes, Equation 1.8. The same equation describes the sagittal and the frontal pendulum, with its own $C$, $k$ and $\tau$ in each plane. Both models are planar and independent: the program does not couple them, and the 3D view combines them only for the picture.

::: {custom-style="Highlighted Equation"}
$$I_o\ddot\theta=\tau-mg\frac l2\sin\theta-C\dot\theta-k(\theta-\theta_0) \qquad\qquad (1.8)$$
:::

![](fig/fig1_2.png){width=9cm}

::: {custom-style="Caption Text"}
Figure 1.2. The arm as a uniform rod about the shoulder with the angle $\theta$ from the hanging position, the weight at $l/2$ and the joint torques of Equation 1.8.
:::

## 1.4 Passive Joint Torque and the Passive Movement Test

The passive torque of a relaxed joint comes from ligaments, capsule and the passive properties of the muscles [@enoka]. In the passive movement test the relaxed arm is released from an angle with $\tau=0$ and swings back to rest. Linearized about the rest position ($\sin\theta\approx\theta$), Equation 1.8 becomes a damped oscillator, whose natural frequency and damping ratio are Equation 1.9. Both can be measured from the released response, Equation 1.10: three successive crossings of the rest angle span one damped period $T_d$, and the two extrema $x_1$ and $x_2$ between them are half a period apart, so $\ln(x_1/x_2)$ is the logarithmic decrement of half a period [@winter].

::: {custom-style="Highlighted Equation"}
$$\omega_n^2=\frac{k+mgl/2}{I_o},\qquad 2\zeta\omega_n=\frac{C}{I_o} \qquad\qquad (1.9)$$
:::

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}T_d&=t_{z_2}-t_{z_0},\qquad \delta=\ln\frac{x_1}{x_2}\\\zeta&=\frac{\delta}{\sqrt{\pi^2+\delta^2}},\qquad \omega_n=\frac{2\pi/T_d}{\sqrt{1-\zeta^2}}\end{aligned} \qquad\qquad (1.10)$$
:::

The handout asks for $C$ and $k$ of each axis from an iterative computational experiment [@handout]. I choose target values of the relaxed stiffness and the damping ratio from measurements on human shoulders and correct $C$ and $k$ after every simulated passive test with Equation 1.11, which follows from Equation 1.9: the difference of $\omega_n^2$ times $I_o$ is the missing stiffness, and the difference of $2\zeta\omega_n$ times $I_o$ the missing damping.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}k_{j+1}&=k_j+I_o\left(\omega_t^2-\omega_{n,j}^2\right)\\C_{j+1}&=C_j+2I_o\left(\zeta_t\omega_t-\zeta_j\omega_{n,j}\right)\\\omega_t&=\sqrt{\frac{k_{lit}+mgl/2}{I_o}}\end{aligned} \qquad\qquad (1.11)$$
:::

For the frontal plane, Zhang et al. measured a stiffness of about 30 N m/rad about the glenohumeral abduction axis with relaxed muscles and a damping ratio that stays almost constant over the contraction levels [@zhang]. For the sagittal plane I found no relaxed value about the flexion axis. Hwang et al. report a relaxed stiffness of 17.4 N m/rad as the mean of the $45^\circ$ flexion postures in the horizontal flexion-extension direction, and I use it as a proxy [@hwang]. Chang et al. measured the damping ratio of the relaxed shoulder in four directions with a mean of 0.76, which I use in both planes [@chang]. None of these studies measured a hanging arm about the axes of this model, and their postures, directions and subjects differ from mine. The values therefore only support the order of magnitude of $C$ and $k$. They are not a validation of the model, and the program keeps all four targets editable.

## 1.5 Runge-Kutta-Nyström Integration

Equation 1.8 is a second order equation $\ddot\theta=f(\theta,\dot\theta)$. The controller lecture integrates such an equation with the Runge-Kutta-Nyström form of the fourth order method, Equation 1.12, which updates the angle and the angular velocity together without rewriting the equation as two first order equations [@ctrl1]. The torque $\tau$ is held constant during one step $h$, which is the behaviour of a digital controller with sample time $h$. The local error is of the order $h^5$, so halving $h$ divides the global error by about 16.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}k_1&=\tfrac h2f(\theta,\dot\theta)\\k_2&=\tfrac h2f\!\left(\theta+\tfrac h2(\dot\theta+\tfrac{k_1}2),\,\dot\theta+k_1\right)\\k_3&=\tfrac h2f\!\left(\theta+\tfrac h2(\dot\theta+\tfrac{k_1}2),\,\dot\theta+k_2\right)\\k_4&=\tfrac h2f\!\left(\theta+h(\dot\theta+k_3),\,\dot\theta+2k_3\right)\\\theta_{n+1}&=\theta_n+h\left(\dot\theta_n+\tfrac{k_1+k_2+k_3}3\right)\\\dot\theta_{n+1}&=\dot\theta_n+\tfrac{k_1+2k_2+2k_3+k_4}3\end{aligned} \qquad\qquad (1.12)$$
:::

## 1.6 PID Control and Performance Measures

The arm follows a target movement when the active torque is computed by a controller from the error between the reference and the realized angle [@ctrl1]. I read the reference from the screenshot of the lecturer program in the handout: flexion follows a sine of $30^\circ$ and abduction a cosine of $10^\circ$ at 0.25 Hz, Equation 1.13. The largest angular velocity $2\pi fA$ is the movement speed of Problem 4. The PID controller of Equation 1.14 adds a term proportional to the error, a term proportional to its integral and a term proportional to its rate [@astromh]. Error and angle are in degrees and $\tau$ in N m, so $K_p$ is in N m/deg. The derivative uses $e_{-1}=e_0$ at the first sample, so the step of the frontal reference at $t=0$ does not produce a derivative kick.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}r_{sag}(t)&=A_{sag}\sin(2\pi ft),\qquad r_{fro}(t)=A_{fro}\cos(2\pi ft)\\\dot r_{\max}&=2\pi fA\end{aligned} \qquad\qquad (1.13)$$
:::

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}e_n&=r_n-\theta_n,\qquad I_n=I_{n-1}+e_nh,\qquad D_n=\frac{e_n-e_{n-1}}h\\\tau_n&=K_pe_n+K_iI_n+K_dD_n\end{aligned} \qquad\qquad (1.14)$$
:::

The handout asks for an RMSE below $0.75^\circ$ and for the settling time of the system [@handout]. For a step response the settling time is the time after which the response stays inside a band around its final value [@astromh]. A sine reference has no final value, so I apply the definition to the error: $t_s$ is the time after which $|e|$ stays inside the band $\varepsilon=0.75^\circ$, Equation 1.15. If the error leaves the band again near the end of the run, the system has no settling time at this speed. In Assignment 3 the gains came from the Ziegler-Nichols rules [@zn]. This plant has no dead time and the passive damping keeps it stable for any positive gain, so it has no ultimate gain at which the loop oscillates, and I chose the gains by a simulated grid search instead (Section 2.2.3).

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}\text{RMSE}&=\sqrt{\frac1N\sum_{n=1}^Ne_n^2}<0.75^\circ\\t_s&=\min\{t:|e(t')|\le\varepsilon\ \ \forall\,t'\ge t\}\end{aligned} \qquad\qquad (1.15)$$
:::

## 1.7 Gradient Adaptation of the Controller Parameters

For other movement speeds the handout asks for an adaptation of each controller parameter with $p\leftarrow p-\partial V/\partial p$ and $V=\tfrac12e^2$ [@handout]. This is the gradient rule of the adaptive PID in the second control lecture, also known as the MIT rule [@ctrl2], [@astromw]. I take $V$ as the mean of $\tfrac12e^2$ over one reference cycle of $N$ samples, so the update does not depend on the sample time, and add a learning rate $\eta_p$ for each parameter, Equation 1.16. With the chain rule, $\partial e/\partial p=-(\partial\theta/\partial\tau)(\partial\tau/\partial p)$. The sensitivity $\partial\theta/\partial\tau$ is positive and is absorbed in $\eta_p$, and $\partial\tau/\partial p$ is $e$, $I$ or $D$ of Equation 1.14, which gives Equation 1.17. Each parameter is limited to an interval, because $\overline{ee}\ge0$ lets $K_p$ only grow. Figure 1.3 shows the closed loop with the adaptation.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}p_{c+1}&=p_c-\eta_p\frac{\partial V}{\partial p}\\V&=\frac1{2N}\sum_{n\in c}e_n^2\end{aligned} \qquad\qquad (1.16)$$
:::

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}\frac{\partial V}{\partial K_p}&\approx-\overline{e\,e},\qquad \frac{\partial V}{\partial K_i}\approx-\overline{e\,I},\qquad \frac{\partial V}{\partial K_d}\approx-\overline{e\,D}\\p_{\min}&\le p\le p_{\max}\end{aligned} \qquad\qquad (1.17)$$
:::

![](fig/fig1_3.png){width=15cm}

::: {custom-style="Caption Text"}
Figure 1.3. Closed loop of Problems 3 and 4: reference, PID controller, arm model and the gradient adaptation of $K_p$, $K_i$ and $K_d$ from the error, after every reference cycle or every sample. The RMSE and the settling time of Equation 1.15 are computed from the same error.
:::

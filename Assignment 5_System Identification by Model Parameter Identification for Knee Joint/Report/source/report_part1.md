# CHAPTER I. FUNDAMENTAL THEORY

## 1.1 Knee Joint, Passive Torque and the Pendulum Test

A biological system is described by its inputs, its outputs and its inner parameters, and the outputs depend on the inputs through those parameters [@bio01]. For the knee the inner parameters of interest are the passive properties of the joint, that is the torque produced by ligaments, joint capsule and relaxed muscles when the joint is moved without voluntary activity [@enoka]. They cannot be measured directly in a living subject, so they are identified from a movement that they shape. The pendulum test serves this purpose. The subject sits with the thigh supported, the relaxed shank is lifted close to full extension and released, and the shank and foot swing freely about the knee until they come to rest [@bajd]. The recorded knee angle is the output, the release is the input, and gravity, inertia and the passive torque decide the shape of the damped swing (Figure 1.1).

![](fig/fig1_1.png){width=13cm}

::: {custom-style="Caption Text"}
Figure 1.1. Pendulum test as modelled in this report. The knee angle $\theta$ is measured from the horizontal, so $\theta=0$ is full extension and $\theta=90^\circ$ is the shank hanging straight down, as in the knee angle definition of the problem sheet [@sheet].
:::

The problem sheet gives the passive torque as the sum of a viscous term and two exponential terms, Equation 1.4 [@sheet]. This double exponential form was introduced to describe the passive elastic moments of the lower limb joints, where each exponential grows rapidly as the joint approaches one end of its range [@riener]. With $\theta$ measured from the horizontal, the term with $k_1$ and $k_2$ acts near extension, where $\theta-\varphi_1$ is small or negative, and the term with $k_3$ and $k_4$ acts deep in flexion beyond $\varphi_2$. A torque that resists flexion must have the sign of extension, which is negative in this angle convention, so the flexion term needs $k_3<0$ (Section 2.4).

## 1.2 Lagrangian Model of the Shank and Foot

The shank and foot are treated as one rigid body that rotates about a fixed knee axis, the same single-joint limb that the lecture paper uses for the hip of its locomotion model [@spardy]. With the generalised coordinate $\theta$, the kinetic energy is $\tfrac12 I\dot\theta^2$, where $I$ is the moment of inertia about the knee. The centre of mass lies at the distance $l_c$ from the knee, at the height $-l_c\sin\theta$ relative to the knee, so the potential energy and the Lagrangian are those of Equation 1.1 [@lagr]. The passive torque enters as the generalised force of the Euler-Lagrange equation, Equation 1.2. The derivatives $\partial L/\partial\dot\theta=I\dot\theta$ and $\partial L/\partial\theta=mgl_c\cos\theta$ give the equation of motion, Equation 1.3, which is the limb equation of the lecture paper with its angle also measured from the horizontal [@spardy].

$$T=\tfrac12 I\dot\theta^{2},\qquad V=-mgl_c\sin\theta,\qquad L=T-V \qquad\qquad (1.1)$$

$$\frac{d}{dt}\frac{\partial L}{\partial\dot\theta}-\frac{\partial L}{\partial\theta}=\tau_p \qquad\qquad (1.2)$$

::: {custom-style="Highlighted Equation"}
$$I\ddot\theta=mgl_c\cos\theta+\tau_p \qquad\qquad (1.3)$$
:::

::: {custom-style="Highlighted Equation"}
$$\tau_p=-c\,\dot\theta+k_1e^{-k_2(\theta-\varphi_1)}+k_3e^{\,k_4(\theta-\varphi_2)} \qquad\qquad (1.4)$$
:::

Gravity pulls the shank towards $\theta=90^\circ$, where $\cos\theta$ changes sign, and without $\tau_p$ the shank would swing about the vertical for ever. The damping $c$ removes energy, and the two exponential terms move the rest position away from the vertical. A relaxed knee comes to rest at about $73^\circ$ in the data of this assignment, so the passive torque must hold the shank $17^\circ$ in front of the vertical.

## 1.3 Anthropometry of the Foot and Leg Segment

Mass, length, centre of mass and inertia of the swinging segment are taken from the anthropometric table of Winter for the combined foot and leg segment, Equation 1.5 [@winter]. The segment mass is a fraction of the body weight $BW$, the length from knee to ankle a fraction of the body height $BH$, the centre of mass lies 0.606 of the length from the knee, and the radius of gyration about the knee is 0.735 of the length. Table 1.1 lists the values for the default subject of the earlier programs and for my own body weight and height.

::: {custom-style="Highlighted Equation"}
$$m=0.061\,BW,\qquad L=0.246\,BH,\qquad l_c=0.606\,L,\qquad I=m\,(0.735\,L)^{2} \qquad\qquad (1.5)$$
:::

::: {custom-style="Caption Text"}
Table 1.1. Foot and leg segment from Equation 1.5 ($g=9.81$ m/s²).
:::

| Subject | $m$ (kg) | $L$ (m) | $l_c$ (m) | $I$ (kg m²) | $mgl_c$ (N m) |
|---|---|---|---|---|---|
| BW 60 kg, BH 170 cm (default) | 3.660 | 0.4182 | 0.2534 | 0.3458 | 9.099 |
| BW 74 kg, BH 171 cm (my own values) | 4.514 | 0.4207 | 0.2549 | 0.4315 | 11.289 |

## 1.4 Fourth-Order Runge-Kutta Integration

Equation 1.3 has no closed-form solution, so it is written as two first-order equations for $\theta$ and $\omega=\dot\theta$ and integrated numerically. The classical fourth-order Runge-Kutta method (RK4) evaluates the right-hand side $\mathbf f$ four times per step of length $h$ and combines the four slopes, Equation 1.6 [@nr]. Its error per unit time falls with $h^4$, so halving the step reduces the error sixteen times.

::: {custom-style="Highlighted Equation"}
$$\begin{aligned}&\mathbf k_1=\mathbf f(\mathbf x_n),\quad \mathbf k_2=\mathbf f\!\left(\mathbf x_n+\tfrac h2\mathbf k_1\right),\quad \mathbf k_3=\mathbf f\!\left(\mathbf x_n+\tfrac h2\mathbf k_2\right),\quad \mathbf k_4=\mathbf f(\mathbf x_n+h\mathbf k_3)\\&\mathbf x_{n+1}=\mathbf x_n+\tfrac h6(\mathbf k_1+2\mathbf k_2+2\mathbf k_3+\mathbf k_4) \qquad\qquad (1.6)\end{aligned}$$
:::

## 1.5 Least Squared Error and Gradient Descent

The sheet describes the identification as an adaptation loop. The system (the knee) and the model receive the same input, their outputs $x$ and $y$ are compared, and the parameters of the model are moved so that the error shrinks (Figure 1.2) [@sheet]. With $x_k$ the measured angle and $y_k$ the simulated angle at sample $k$, the error and the objective function are those of Equation 1.7. The objective is reduced by gradient descent, Equation 1.8, where the gradient follows from the chain rule $\partial J/\partial p=\sum_k(\partial J/\partial e_k)(\partial e_k/\partial y_k)(\partial y_k/\partial p)$ [@sheet][@ljung].

![](fig/fig1_2.png){width=14cm}

::: {custom-style="Caption Text"}
Figure 1.2. Least Squared Error adaptation loop, after the block diagram of the problem sheet [@sheet].
:::

::: {custom-style="Highlighted Equation"}
$$e_k=x_k-y_k=\theta_{data}(t_k)-\theta(t_k),\qquad J=\frac12\sum_k e_k^{2} \qquad\qquad (1.7)$$
:::

::: {custom-style="Highlighted Equation"}
$$p\leftarrow p-\mu(k)\,\frac{\partial J}{\partial p},\qquad \mu(k)=\frac{\mu_0}{1+k/\tau} \qquad\qquad (1.8)$$
:::

The adaptation coefficient $\mu(k)$ of the sheet stays near $\mu_0$ for the first $\tau$ iterations and then decays as $1/k$. This search-then-converge schedule lets the parameters travel quickly at first and settle without oscillating later [@darken]. The sheet demonstrates the loop with a sine whose frequency $f$ is identified from $x=\sin2\pi f_{sys}t$ (Section 2.2.2). For the knee the model output is not an explicit function of the parameters but the solution of Equation 1.3, so $\partial y_k/\partial p$ must be obtained from the dynamics themselves (Section 2.2.2) [@khalil]. The ratio of the parameter scales, from $c\approx0.3$ N m s/rad to $k_2\approx7$ /rad, also makes a single $\mu$ for all parameters slow, which is a known weakness of plain gradient descent [@nocedal].

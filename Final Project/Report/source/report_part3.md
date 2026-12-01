# CHAPTER III. CONCLUSION

I modelled the arm of my body (BW = 74 kg, BH = 171 cm, Dempster table) as one uniform rod about a fixed shoulder in each plane, with $m=3.70$ kg, $l=0.661$ m and $I_o=ml^2/3=0.539$ kg m², and derived the motion equation $I_o\ddot\theta=\tau-mg\tfrac l2\sin\theta-C\dot\theta-k\theta$ from the Lagrangian. The passive coefficients come from an iterative computational experiment that measures $\omega_n$ and $\zeta$ of the released arm and corrects $k$ and $C$ until the literature targets are met: $C=6.049$ N m s/rad and $k=17.400$ N m/rad in the sagittal plane and $C=7.230$ N m s/rad and $k=30.000$ N m/rad in the frontal plane, values whose sources support only their order of magnitude.

A PID controller chosen by a grid search for the lowest peak torque among the gain sets that meet the criterion ($K_p=10$, $K_i=40$, $K_d=0.1$ sagittal and $K_p=10$, $K_i=20$, $K_d=0.25$ frontal) tracks the reference of the lecturer program at 0.25 Hz with an RMSE of $0.400^\circ$ and $0.703^\circ$ and settling times of 0.089 s and 0.148 s. With fixed gains the RMSE grows with the movement speed and exceeds $0.75^\circ$ at 1 Hz, where the sagittal error leaves the settling band every half cycle. The gradient adaptation $p\leftarrow p-\eta_p\,\partial V/\partial p$ after every cycle restores the criterion from the second cycle on, mainly by raising $K_p$, which needs an upper bound because its gradient never changes sign.

The Delphi program combines the problems in one window with a detailed 3D arm that is visible on every tab and moves in real time in the sagittal plane, the frontal plane or both until Stop is pressed, actively with the PID loop or passively as a released arm, while every chart of the movement, including the running RMSE, follows it. The batch runs and the real-time run use the same numerical stepper, which a Free Pascal test with twelve cases and an independent Python cross-check verify in continuous integration.

# REFERENCES

::: {custom-style="Reference"}
@@REFS@@
:::

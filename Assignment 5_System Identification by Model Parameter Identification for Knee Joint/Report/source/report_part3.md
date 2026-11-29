# CHAPTER III. CONCLUSION

I modelled the shank and foot as one rigid pendulum about the knee, derived its motion equation $I\ddot\theta=mgl_c\cos\theta+\tau_p$ from the Lagrangian with the knee angle measured from the horizontal, and wrote the passive torque exactly as on the problem sheet. The segment follows from Winter's anthropometry ($m=0.061BW$, $I=m(0.735L)^2$), the sampling period of the data is $3/64$ s, and RK4 with four sub-steps per sample integrates the model to $10^{-4}$° of a fine reference.

The objective $J=\tfrac12\sum e_k^2$ and its exact gradient $-\sum e_ks_i$ come from the sensitivity equations integrated together with the motion. Gradient descent with the adaptation coefficient of the sheet, diagonal scaling and the rejection of steps that raise J identifies trial 1 in 172 iterations, with $c=0.314$ N m s/rad, $k_1=-3.37$ N m, $k_2=7.21$ /rad, $k_3=-2.25$ N m and $k_4=1.73$ /rad, an RMSE of 1.56° and a rest angle of 73.9° against 73.2° in the data. The three trials give consistent values of $c$, $k_3$ and $k_4$, $\varphi_1$ and $\varphi_2$ cannot be identified together with $k_1$ and $k_3$, J has two minima in $(k_1,k_2)$, and my own body weight only scales $c$, $k_1$ and $k_3$. The sine example of the sheet reaches 1.68 Hz from sample 28.

The Delphi program joins these parts in one window, with a real-time run of the swing on the 3D view and on the charts of every tab until STOP is pressed, parameter files, and guards that keep it running for any input. Its numerical unit is checked by a Free Pascal test with 42 checks in continuous integration.

# REFERENCES

::: {custom-style="Reference"}
@@REFS@@
:::

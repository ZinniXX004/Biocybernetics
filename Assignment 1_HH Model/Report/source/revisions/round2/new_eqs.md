EQ_2_6a
$$\frac{\partial}{\partial x}\!\left(\frac{\partial v}{\partial x}\right) = -(r_o + r_i)\frac{\partial i}{\partial x} = -(r_o + r_i)\left[-\left(c_m\frac{\partial v}{\partial t} + i_{\mathrm{ion}}\right)\right]$$

EQ_2_7a
$$c_m\frac{\partial v}{\partial t} + i_{\mathrm{ion}} = \frac{1}{r_o + r_i}\frac{\partial^2 v}{\partial x^2} \;\;\Longrightarrow\;\; \frac{\partial v}{\partial t} = \frac{1}{(r_o + r_i)c_m}\frac{\partial^2 v}{\partial x^2} - \frac{i_{\mathrm{ion}}}{c_m}$$

EQ_2_7b1
$$\frac{i_{\mathrm{ion}}}{c_m} = \frac{2\pi a\,J_{\mathrm{ion}}}{2\pi a\,C_m} = \frac{J_{\mathrm{ion}}}{C_m}$$

EQ_2_7b2
$$D = \frac{1}{(r_o + r_i)c_m}\;\left[\frac{\mathrm{cm}^2}{\Omega\cdot\mu\mathrm{F}} = \frac{\mathrm{cm}^2}{\mu\mathrm{s}}\right] = \frac{1000}{(r_o + r_i)c_m}\;\frac{\mathrm{cm}^2}{\mathrm{ms}}$$

EQ_2_10a
$$v_{j+1}^n + v_{j-1}^n = 2v_j^n + (h - h)v_x + h^2 v_{xx} + \frac{h^3}{6}(1 - 1)v_{xxx} + \frac{h^4}{12}v_{xxxx} + O(h^6)$$

EQ_2_11a
$$h^2 v_{xx} = v_{j+1}^n - 2v_j^n + v_{j-1}^n - \frac{h^4}{12}v_{xxxx} + O(h^6)$$

EQ_2_13a
$$v_j^{n+1} - v_j^n = k\,v_t + \frac{k^2}{2}v_{tt} + O(k^3) \;\;\Longrightarrow\;\; \frac{v_j^{n+1}-v_j^n}{k} = v_t + \frac{k}{2}v_{tt} + O(k^2)$$

EQ_2_15a
$$v_j^{n+1} - v_j^n = \frac{Dk}{h^2}\left(v_{j+1}^n - 2v_j^n + v_{j-1}^n\right) + \frac{k}{C_m}\left(J_{\mathrm{in},j}^n - J_{\mathrm{ion},j}^n\right)$$

EQ_2_18a
$$\left.\frac{\partial v}{\partial x}\right|_{x=0} \approx \frac{v_1^n - v_{-1}^n}{2h} = 0 \;\Rightarrow\; v_{-1}^n = v_1^n \;\Rightarrow\; v_1^n - 2v_0^n + v_{-1}^n = 2(v_1^n - v_0^n)$$

EQ_2_18b
$$\left.\frac{\partial v}{\partial x}\right|_{x=L} \approx \frac{v_N^n - v_{N-2}^n}{2h} = 0 \;\Rightarrow\; v_N^n = v_{N-2}^n \;\Rightarrow\; v_N^n - 2v_{N-1}^n + v_{N-2}^n = 2(v_{N-2}^n - v_{N-1}^n)$$

EQ_2_19a
$$\xi^{n+1} e^{i\beta j h} = \xi^n e^{i\beta j h} + r\,\xi^n e^{i\beta j h}\!\left(e^{i\beta h} - 2 + e^{-i\beta h}\right)$$

EQ_2_20a
$$e^{i\beta h} + e^{-i\beta h} = 2\cos(\beta h), \qquad 2\cos(\beta h) - 2 = -2\bigl(1 - \cos(\beta h)\bigr) = -4\sin^2\!\left(\frac{\beta h}{2}\right)$$

EQ_2_21a_step
$$\frac{v_j^{n+1}-v_j^n}{k} = \frac{D}{2}\!\left(\delta_x^2 v_j^{n+1} + \delta_x^2 v_j^n\right) + \frac{J_{\mathrm{in},j}^n - J_{\mathrm{ion},j}^n}{C_m}, \quad \delta_x^2 v_j = \frac{v_{j+1}-2v_j+v_{j-1}}{h^2}$$

EQ_2_21b_step
$$\xi\left[1 + 2r\sin^2\!\left(\frac{\beta h}{2}\right)\right] = 1 - 2r\sin^2\!\left(\frac{\beta h}{2}\right)$$

EQ_2_21c_step
$$0 = \frac{1}{(r_o + r_i)c_m}\frac{d^2 v}{dx^2} - \frac{g_m}{C_m}v \;\;\Longrightarrow\;\; \frac{d^2 v}{dx^2} - (r_o + r_i)(2\pi a\,g_m)\,v = 0$$

EQ_2_21c
$$\frac{d^2 v}{dx^2} - \frac{v}{\lambda^2} = 0, \qquad \lambda = \sqrt{\frac{r_m}{r_o + r_i}} = \sqrt{\frac{1}{2\pi a\,g_m\,(r_o + r_i)}} \;\xrightarrow{r_o = 0}\; \sqrt{\frac{a}{2 R_i g_m}}$$

EQ_2_21d_step
$$v(x) = C_1 e^{-x/\lambda} + C_2 e^{+x/\lambda}, \qquad v(0) = v_0, \qquad \left.\frac{dv}{dx}\right|_{x=L} = 0 \;\Rightarrow\; C_2 = C_1 e^{-2L/\lambda}$$

EQ_2_21d
$$v_{\infty}(x) = v_0\,e^{-x/\lambda}, \qquad v_{\mathrm{sealed}}(x) = v_0\,\frac{\cosh\!\bigl((L - x)/\lambda\bigr)}{\cosh(L/\lambda)}$$

EQ_2_21e_step1
$$v_{\mathrm{imp}}(x,t) \propto \frac{1}{\sqrt{4\pi D t}}\exp\!\left(-\frac{x^2}{4Dt} - \frac{t}{\tau_m}\right), \qquad \tau_m = \frac{C_m}{g_m}$$

EQ_2_21e_step2
$$t_{\mathrm{peak}}(x) = \frac{\tau_m}{4}\!\left(\sqrt{1 + 4(x/\lambda)^2} - 1\right)$$

EQ_2_21e
$$v_{\infty} = \lim_{x/\lambda \to \infty}\left(\frac{dt_{\mathrm{peak}}}{dx}\right)^{-1} = \frac{2\lambda}{\tau_m} = 2\sqrt{\frac{D}{\tau_m}}$$

EQ_2_23
$$v_j = \frac{\Delta x}{\Delta t_{\mathrm{peak}}} = \frac{x_{j+1} - x_j}{t_{\mathrm{peak},j+1} - t_{\mathrm{peak},j}}\cdot 10\;\mathrm{m/s} \qquad (x\ \mathrm{in\ cm},\; t\ \mathrm{in\ ms})$$

EQ_2_24
$$\delta = \frac{y_{p-1} - y_{p+1}}{2\,(y_{p-1} - 2y_p + y_{p+1})} \in \left[-\tfrac{1}{2},\,\tfrac{1}{2}\right], \qquad t_{\mathrm{peak}} = (p + \delta)\,k$$

EQ_2_25
$$A(x) = \frac{V_{\mathrm{peak}}(x) - V_{\mathrm{rest}}}{V_{\mathrm{peak}}(0) - V_{\mathrm{rest}}}\times 100\%, \qquad g_j = \frac{V_{\mathrm{peak},j+1} - V_{\mathrm{peak},j}}{x_{j+1} - x_j}\;\left[\frac{\mathrm{mV}}{\mathrm{mm}}\right]$$

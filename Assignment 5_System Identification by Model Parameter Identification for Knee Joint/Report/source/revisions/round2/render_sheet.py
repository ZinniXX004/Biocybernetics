"""Render Program/Resources/sheet_equations.png with STIX math fonts, yellow
highlight boxes (#FFF2A8) and flush-right equation numbers, then update the
TPngImage Picture.Data block inside Program/Unit2.dfm.

Usage:
    python render_sheet.py [--embed]
"""

import pathlib
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT_PNG = ROOT / "Program" / "Resources" / "sheet_equations.png"
UNIT2_DFM = ROOT / "Program" / "Unit2.dfm"

HL = "#FFF2A8"
INK = "#1A1A1A"
MUTED = "#333333"


def build_sheet(out_path: pathlib.Path) -> tuple[int, int]:
    plt.rcParams.update({
        "font.family": "STIXGeneral",
        "mathtext.fontset": "stix",
        "text.color": INK,
    })
    # 914 x 1380 px at 100 dpi (matches original 914 px width in Unit2.dfm)
    fig = plt.figure(figsize=(9.14, 14.20), dpi=100, facecolor="white")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    lm = 0.028
    rm = 0.972
    cx = 0.485
    y = 0.984

    def heading(text, dy=0.017):
        nonlocal y
        ax.text(lm, y, text, fontsize=11.3, fontweight="bold", va="top", ha="left", color=INK)
        y -= dy

    def note(text, dy=0.014, fs=9.0):
        nonlocal y
        ax.text(lm, y, text, fontsize=fs, va="top", ha="left", color=MUTED)
        y -= dy

    def eq_row(expr, tag, highlight=False, dy=0.030, fs=11.2, box_pad=0.0042):
        nonlocal y
        dy_s = dy * 0.96
        ym = y - 0.46 * dy_s
        t = ax.text(cx, ym, expr, fontsize=fs, va="center", ha="center", color=INK, zorder=3)
        if highlight:
            fig.canvas.draw()
            bb = t.get_window_extent(renderer=fig.canvas.get_renderer())
            inv = ax.transData.inverted()
            (x0, y0) = inv.transform((bb.x0, bb.y0))
            (x1, y1) = inv.transform((bb.x1, bb.y1))
            pad_x = 0.010
            rect = FancyBboxPatch(
                (x0 - pad_x, y0 - box_pad),
                (x1 - x0) + 2 * pad_x,
                (y1 - y0) + 2 * box_pad,
                boxstyle="square,pad=0",
                facecolor=HL,
                edgecolor="none",
                zorder=1,
            )
            ax.add_patch(rect)
        if tag:
            ax.text(rm, ym, tag, fontsize=10.2, va="center", ha="right", color=INK, zorder=3)
        y -= dy_s

    # Title and angle convention banner
    ax.text(lm, y, "Knee joint model parameter identification: equations",
            fontsize=14.8, fontweight="bold", va="top", ha="left", color=INK)
    y -= 0.022
    note(r"Yellow = equations implemented in the program. Equation numbers are flush right and refer to the report.",
         dy=0.0145, fs=9.2)
    note(r"Angle convention (horizontal thigh): $\theta = \theta_{\mathrm{clin}}$: $0^\circ$ = full extension, "
         r"$\theta > 0$ = flexion ($90^\circ$ = hanging vertical), $\theta < 0$ = hyperextension; "
         r"$\theta_v = 90^\circ - \theta$; $\dot{\theta} = \omega$.",
         dy=0.020, fs=9.2)

    # Subtle separator line
    ax.plot([lm, rm], [y + 0.004, y + 0.004], color="#CCCCCC", lw=0.8)
    y -= 0.005

    # Section 1
    heading(r"1. Shank and foot as one pendulum (Lagrangian, $M\ddot{\theta} + C\dot{\theta} + G(\theta) = \tau$)", dy=0.018)
    eq_row(r"$T = \frac{1}{2} I \dot{\theta}^{2},\qquad V = -m g l_c \sin\theta,\qquad L = T - V$",
           "(1.1)", highlight=False, dy=0.032, fs=11.4)
    eq_row(r"$\frac{d}{dt}\left(\frac{\partial L}{\partial \dot{\theta}}\right) - \frac{\partial L}{\partial \theta} = \tau_p$",
           "(1.2)", highlight=False, dy=0.036, fs=11.8)
    eq_row(r"$I\ddot{\theta} = m g l_c \cos\theta + \tau_p \quad \Longleftrightarrow \quad "
           r"I\ddot{\theta} + c\dot{\theta} - m g l_c \cos\theta = \tau_{\mathrm{el}}(\theta)$",
           "(1.3)", highlight=True, dy=0.031, fs=11.3)
    eq_row(r"$\tau_p = -c\,\dot{\theta} + k_1 e^{-k_2(\theta - \phi_1)} + k_3 e^{\,k_4(\theta - \phi_2)}$",
           "(1.4)", highlight=True, dy=0.031, fs=11.3)
    note(r"Optional rigid inelastic hyperextension stop (default $\theta_{\min} = -5^\circ$): "
         r"if $\theta < \theta_{\min}$ then $\theta \leftarrow \theta_{\min}$ and $\dot{\theta} \leftarrow \max(\dot{\theta}, 0)$.",
         dy=0.014, fs=8.9)
    note(r"With $\theta$ from the horizontal, $k_3 < 0$ resists flexion beyond $\phi_2$; "
         r"optional $k_1 \geq 0$ enforces passive resistance against hyperextension.",
         dy=0.019, fs=8.9)

    # Section 2
    heading("2. Anthropometry of the foot and leg segment (Winter)", dy=0.018)
    eq_row(r"$m = 0.061\,BW,\qquad L = 0.246\,BH,\qquad l_c = 0.606\,L,\qquad I = m\,(0.735\,L)^{2}$",
           "(1.5)", highlight=True, dy=0.031, fs=11.1)
    y -= 0.004

    # Section 3
    heading(r"3. Classical Runge-Kutta (RK4), $h = T/n$, $\mathbf{x} = [\theta,\ \omega,\ s_i,\ v_i]$", dy=0.018)
    eq_row(r"$\mathbf{k}_1 = \mathbf{f}(\mathbf{x}_n),\ \ \mathbf{k}_2 = \mathbf{f}(\mathbf{x}_n + \frac{h}{2}\mathbf{k}_1),\ \ "
           r"\mathbf{k}_3 = \mathbf{f}(\mathbf{x}_n + \frac{h}{2}\mathbf{k}_2),\ \ \mathbf{k}_4 = \mathbf{f}(\mathbf{x}_n + h\mathbf{k}_3)$",
           "", highlight=True, dy=0.029, fs=10.8)
    eq_row(r"$\mathbf{x}_{n+1} = \mathbf{x}_n + \frac{h}{6}(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4)$",
           "(1.6)", highlight=True, dy=0.030, fs=10.9)
    y -= 0.004

    # Section 4
    heading(r"4. Least Squared Error and gradient descent ($V_k = (\theta_x(t_k) - \theta(t_k))^2 = e_k^2$)", dy=0.018)
    eq_row(r"$e_k = \theta_{\mathrm{data}}(t_k) - \theta(t_k),\qquad J = \frac{1}{2}\sum_{k=1}^{N} e_k^{2} = \frac{1}{2}\sum_{k=1}^{N} V_k,\qquad "
           r"\mathrm{RMSE} = \sqrt{\frac{1}{N}\sum_{k=1}^{N} e_k^{2}}$",
           "(1.7)", highlight=True, dy=0.043, fs=10.9)
    eq_row(r"$p_i \leftarrow p_i - \mu(k)\,\frac{\partial J}{\partial p_i},\qquad \mu(k) = \frac{\mu_0}{1 + k/\tau}$",
           "(1.8)", highlight=True, dy=0.035, fs=11.4)
    y -= 0.004

    # Section 5
    heading(r"5. Gradient by forward sensitivities ($p_i \in \{c, k_1, k_2, k_3, k_4, \phi_1, \phi_2\}$, "
            r"$s_i = \partial\theta/\partial p_i$, $v_i = \dot{s}_i$)", dy=0.018)
    eq_row(r"$\dot{\theta} = \omega,\qquad \dot{\omega} = \alpha(\theta, \omega, \mathbf{p}) = \frac{m g l_c \cos\theta + \tau_p}{I}$",
           "(2.1)", highlight=True, dy=0.036, fs=11.3)
    eq_row(r"$\dot{s}_i = v_i,\qquad \dot{v}_i = \alpha_\theta\,s_i + \alpha_\omega\,v_i + \frac{\partial\alpha}{\partial p_i},\qquad "
           r"s_i(0) = v_i(0) = 0$",
           "(2.2)", highlight=True, dy=0.034, fs=11.2)
    note(r"With $E_1 = e^{-k_2(\theta - \phi_1)}$ and $E_3 = e^{\,k_4(\theta - \phi_2)}$:", dy=0.015, fs=9.2)
    eq_row(r"$\alpha_\theta = \frac{-m g l_c \sin\theta - k_1 k_2 E_1 + k_3 k_4 E_3}{I},\quad "
           r"\alpha_\omega = -\frac{c}{I},\quad \frac{\partial\alpha}{\partial c} = -\frac{\omega}{I},\quad "
           r"\frac{\partial\alpha}{\partial k_1} = \frac{E_1}{I},\quad "
           r"\frac{\partial\alpha}{\partial k_2} = -\frac{k_1(\theta - \phi_1)E_1}{I}$",
           "", highlight=True, dy=0.036, fs=10.5)
    eq_row(r"$\frac{\partial\alpha}{\partial k_3} = \frac{E_3}{I},\qquad "
           r"\frac{\partial\alpha}{\partial k_4} = \frac{k_3(\theta - \phi_2)E_3}{I},\qquad "
           r"\frac{\partial\alpha}{\partial \phi_1} = \frac{k_1 k_2 E_1}{I},\qquad "
           r"\frac{\partial\alpha}{\partial \phi_2} = -\frac{k_3 k_4 E_3}{I}$",
           "(2.3)", highlight=True, dy=0.036, fs=10.8)
    eq_row(r"$\frac{\partial J}{\partial p_i} = \sum_{k=1}^{N} \frac{\partial J}{\partial e_k}\frac{\partial e_k}{\partial \theta_k}\frac{\partial \theta_k}{\partial p_i} "
           r"= -\sum_{k=1}^{N} e_k\,s_i(t_k) = \frac{1}{2}\sum_{k=1}^{N}\frac{\partial V_k}{\partial p_i}$",
           "(2.4)", highlight=True, dy=0.042, fs=10.9)
    eq_row(r"$\Delta p_i = -\mu(k)\,D_i\,\frac{\partial J}{\partial p_i},\qquad "
           r"D_i = \left(\sum_{k=1}^{N} s_i^{2}(t_k)\right)^{-1}\ \mathrm{(scaled)}\ \ \mathrm{or}\ \ 1\ \mathrm{(plain)}$",
           "(2.5)", highlight=True, dy=0.042, fs=10.9)
    note(r"Step accepted only if $J_{\mathrm{trial}} \leq J$; else rejected and $\mu_0$ halved. "
         r"$|\Delta p_i| \leq \mathrm{cap}\cdot\max(|p_i|, \mathrm{floor}_i)$; $c, k_2, k_4 \geq 0$ (optional $k_1 \geq 0$).",
         dy=0.0135, fs=8.9)
    note(r"Stops on relative $\Delta J < \mathrm{RelTol}$ for calm iterations, or immediately when "
         r"$\mathrm{RMSE} \leq \mathrm{RMSE}_{\mathrm{target}}$ (if target $> 0$).",
         dy=0.019, fs=8.9)

    # Section 6
    heading(r"6. Identifiability of $\phi_1, \phi_2$", dy=0.018)
    eq_row(r"$k_1 e^{-k_2(\theta - \phi_1)} = \left(k_1 e^{k_2 \phi_1}\right) e^{-k_2 \theta}\ \ \Longrightarrow\ \ "
           r"s_{\phi_1} = k_1 k_2\,s_{k_1},\qquad s_{\phi_2} = -k_3 k_4\,s_{k_3}$",
           "(2.6)", highlight=False, dy=0.031, fs=10.9)
    note(r"Because the sensitivity columns are parallel, $\phi_1$ ($\phi_2$) and $k_1$ ($k_3$) cannot be "
         r"identified together: $\phi_1, \phi_2$ are fixed by default.", dy=0.019, fs=8.9)

    # Section 7
    heading(r"7. LSE example of the sheet (one sample per update, $t = k T_s$)", dy=0.018)
    eq_row(r"$x = \sin 2\pi f_{\mathrm{sys}} t,\ \ y = \sin 2\pi f t,\ \ e = x - y,\ \ "
           r"\frac{\partial J}{\partial f} = -e\,\frac{\partial y}{\partial f},\ \ "
           r"\frac{\partial y}{\partial f} = t\cos 2\pi f t\ \mathrm{(sheet)}\ \mathrm{or}\ 2\pi t\cos 2\pi f t$",
           "(2.7)", highlight=True, dy=0.035, fs=10.2)
    y -= 0.004

    # Section 8
    heading("8. Rest angle and mass scaling", dy=0.018)
    eq_row(r"$m g l_c \cos\theta^{*} + k_1 e^{-k_2(\theta^{*} - \phi_1)} + k_3 e^{\,k_4(\theta^{*} - \phi_2)} = 0$",
           "(2.8)", highlight=True, dy=0.031, fs=11.0)
    eq_row(r"$\frac{m g l_c}{I} = \frac{0.606\,g}{0.735^{2}\,L}\ \ \Longrightarrow\ \ "
           r"\mathrm{for\ the\ same\ motion:}\ \ c,\,k_1,\,k_3 \propto m$",
           "(2.9)", highlight=False, dy=0.034, fs=11.2)
    print(f"Final y = {y:.4f}")
    assert y > 0.015, f"Bottom overflow: y={y:.4f}"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out_path), dpi=100, facecolor="white")
    plt.close(fig)

    from PIL import Image
    im = Image.open(out_path)
    # Trim excess bottom whitespace cleanly while keeping balanced margin
    w, h = im.size
    return w, h


def embed_in_unit2_dfm(png_path: pathlib.Path, dfm_path: pathlib.Path, width: int, height: int) -> None:
    png_bytes = png_path.read_bytes()
    header = b"\x09TPngImage"
    payload = (header + png_bytes).hex().upper()
    lines = ["        " + payload[i:i + 64] for i in range(0, len(payload), 64)]
    block = "      Picture.Data = {\r\n" + "\r\n".join(lines) + "}\r\n"

    raw = dfm_path.read_bytes().decode("utf-8")
    # Update Width and Height inside object imgSheet: TImage
    raw_new = re.sub(
        r"(object imgSheet: TImage\r\n\s+Left = \d+\r\n\s+Top = \d+\r\n\s+Width = )\d+(\r\n\s+Height = )\d+",
        rf"\g<1>{width}\g<2>{height}",
        raw,
        count=1,
    )
    m = re.search(r"      Picture\.Data = \{\r\n(?:        [0-9A-F]+\r\n)*        [0-9A-F]+\}\r\n", raw_new)
    if not m:
        raise RuntimeError("Could not locate Picture.Data block in Unit2.dfm")
    raw_new = raw_new[:m.start()] + block + raw_new[m.end():]
    dfm_path.write_bytes(raw_new.encode("utf-8"))
    print(f"Embedded {len(png_bytes)} bytes ({width}x{height}) into {dfm_path}")


if __name__ == "__main__":
    w, h = build_sheet(OUT_PNG)
    print(f"Rendered {OUT_PNG}: {w}x{h} px, {OUT_PNG.stat().st_size} bytes")
    if "--embed" in sys.argv:
        embed_in_unit2_dfm(OUT_PNG, UNIT2_DFM, w, h)

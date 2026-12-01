"""One equation per number in report_part1.md (user feedback 2026-12-01):
equations that shared a line with two numbers are split, and long groups
become aligned rows with the number on the last row, so that no equation is
wider than the text width. Run once on the version before the split."""

import sys

P = sys.argv[1] if len(sys.argv) > 1 else "report_part1.md"
N = r"\qquad\qquad "
BR = "\\" + "\\"


def one(tex, num):
    return "$$" + tex + " " + N + "(" + num + ")$$"


def al(rows, num):
    return (
        "$$"
        + r"\begin{aligned}"
        + BR.join(rows)
        + r"\end{aligned}"
        + " "
        + N
        + "("
        + num
        + ")$$"
    )


EQ = {
    18: [
        one(r"m=\frac{(p_{ua}+p_{la}+p_{h})\,BW}{100}", "1.1"),
        one(r"l=\frac{(17.20+15.70+5.75)\,BH}{100}", "1.2"),
    ],
    22: [
        one(r"I_g=\frac{ml^2}{12}", "1.3"),
        one(r"I_o=I_g+m\left(\frac l2\right)^2=\frac{ml^2}{3}", "1.4"),
    ],
    58: [
        one(
            r"T=\tfrac12m\left(\tfrac l2\dot\theta\right)^2+\tfrac12I_g\dot\theta^2=\tfrac12I_o\dot\theta^2",
            "1.5",
        ),
        one(r"V=mg\tfrac l2(1-\cos\theta)", "1.6"),
    ],
    60: [
        al(
            [
                r"L&=T-V,\qquad \frac{d}{dt}\frac{\partial L}{\partial\dot\theta}-\frac{\partial L}{\partial\theta}=Q",
                r"Q&=\tau-C\dot\theta-k(\theta-\theta_0)",
            ],
            "1.7",
        )
    ],
    83: [
        al(
            [
                r"T_d&=t_{z_2}-t_{z_0},\qquad \delta=\ln\frac{x_1}{x_2}",
                r"\zeta&=\frac{\delta}{\sqrt{\pi^2+\delta^2}},\qquad \omega_n=\frac{2\pi/T_d}{\sqrt{1-\zeta^2}}",
            ],
            "1.10",
        )
    ],
    89: [
        al(
            [
                r"k_{j+1}&=k_j+I_o\left(\omega_t^2-\omega_{n,j}^2\right)",
                r"C_{j+1}&=C_j+2I_o\left(\zeta_t\omega_t-\zeta_j\omega_{n,j}\right)",
                r"\omega_t&=\sqrt{\frac{k_{lit}+mgl/2}{I_o}}",
            ],
            "1.11",
        )
    ],
    99: [
        al(
            [
                r"k_1&=\tfrac h2f(\theta,\dot\theta)",
                r"k_2&=\tfrac h2f\!\left(\theta+\tfrac h2(\dot\theta+\tfrac{k_1}2),\,\dot\theta+k_1\right)",
                r"k_3&=\tfrac h2f\!\left(\theta+\tfrac h2(\dot\theta+\tfrac{k_1}2),\,\dot\theta+k_2\right)",
                r"k_4&=\tfrac h2f\!\left(\theta+h(\dot\theta+k_3),\,\dot\theta+2k_3\right)",
                r"\theta_{n+1}&=\theta_n+h\left(\dot\theta_n+\tfrac{k_1+k_2+k_3}3\right)",
                r"\dot\theta_{n+1}&=\dot\theta_n+\tfrac{k_1+2k_2+2k_3+k_4}3",
            ],
            "1.12",
        )
    ],
    107: [
        al(
            [
                r"r_{sag}(t)&=A_{sag}\sin(2\pi ft),\qquad r_{fro}(t)=A_{fro}\cos(2\pi ft)",
                r"\dot r_{\max}&=2\pi fA",
            ],
            "1.13",
        )
    ],
    111: [
        al(
            [
                r"e_n&=r_n-\theta_n,\qquad I_n=I_{n-1}+e_nh,\qquad D_n=\frac{e_n-e_{n-1}}h",
                r"\tau_n&=K_pe_n+K_iI_n+K_dD_n",
            ],
            "1.14",
        )
    ],
    117: [
        al(
            [
                r"\text{RMSE}&=\sqrt{\frac1N\sum_{n=1}^Ne_n^2}<0.75^\circ",
                r"t_s&=\min\{t:|e(t')|\le\varepsilon\ \ \forall\,t'\ge t\}",
            ],
            "1.15",
        )
    ],
    125: [
        al(
            [
                r"p_{c+1}&=p_c-\eta_p\frac{\partial V}{\partial p}",
                r"V&=\frac1{2N}\sum_{n\in c}e_n^2",
            ],
            "1.16",
        )
    ],
    129: [
        al(
            [
                r"\frac{\partial V}{\partial K_p}&\approx-\overline{e\,e},\qquad "
                r"\frac{\partial V}{\partial K_i}\approx-\overline{e\,I},\qquad "
                r"\frac{\partial V}{\partial K_d}\approx-\overline{e\,D}",
                r"p_{\min}&\le p\le p_{\max}",
            ],
            "1.17",
        )
    ],
}

L = open(P, encoding="utf-8").read().split("\n")
for k in sorted(EQ):
    old = L[k - 1]
    num = EQ[k][0].rsplit("(", 1)[1].rstrip(")$")
    assert old.startswith("$$") and ("(" + num) in old, (k, old[:60])
out = []
for i, line in enumerate(L, 1):
    if i not in EQ:
        out.append(line)
        continue
    new = EQ[i]
    hl = L[i - 2].startswith('::: {custom-style="Highlighted Equation"}')
    out.append(new[0])
    for extra in new[1:]:
        if hl:
            out += [":::", "", '::: {custom-style="Highlighted Equation"}', extra]
        else:
            out += ["", extra]
open(P, "w", encoding="utf-8").write("\n".join(out))
print("split", len(EQ), "equation lines")

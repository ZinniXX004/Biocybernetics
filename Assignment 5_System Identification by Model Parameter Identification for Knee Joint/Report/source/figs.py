"""Figures of the Assignment 5 report.

Figures 1.1 (pendulum test) and 1.2 (adaptation loop) are drawn here. The
result figures are plotted from the CSV files that figdata.dpr writes with
the numerical units of the program (KneeModel.pas, LseDemo.pas):

    fpc -Mdelphi -Fu../../Program figdata.dpr
    ./figdata "../../passsive2 (1).DAT" data
    python figs.py

The screenshot figures are placeholders that I replace with screenshots of
my own runs of the program. Colours follow the program (Okabe-Ito).
"""

from pathlib import Path
import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Arc, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DATA = Path(ARGS[0]) if ARGS else HERE / "data"
FIG = HERE / "fig"
IMG = HERE.parent.parent / "docs" / "img"

BLUE, VERM, ORANGE, SKY, GREEN, PURPLE, BLACK, GREY = (
    "#0072B2", "#D55E00", "#E69F00", "#56B4E9", "#009E73", "#CC79A7", "#000000", "#8c8c8c")


def style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "TeX Gyre Termes", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 10, "axes.titlesize": 10.5, "axes.labelsize": 10, "legend.fontsize": 8.5,
        "xtick.labelsize": 9, "ytick.labelsize": 9, "lines.linewidth": 1.5,
        "axes.grid": True, "grid.color": "#e4e3df", "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "axes.edgecolor": "#52514e",
    })


def load(tag):
    rows = list(csv.DictReader(open(DATA / f"{tag}.csv", encoding="utf-8")))
    out = {}
    for k in rows[0]:
        out[k] = np.array([float(r[k]) if r[k] not in ("", "NAN", "Nan", "nan") else np.nan for r in rows])
    return out


def save(fig, name, folder=None):
    folder = folder or FIG
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / name, dpi=300 if folder == FIG else 200, bbox_inches="tight")
    plt.close(fig)


def fig1_1():
    """Pendulum test: thigh on the bench, shank and foot at theta from the
    horizontal, centre of mass at lc, weight and passive torque."""
    style()
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ax.set_aspect("equal")
    ax.axis("off")
    th = np.radians(55)
    L, lc = 1.0, 0.606
    # bench and thigh
    ax.add_patch(Rectangle((-1.25, -0.16), 1.17, 0.07, fc="#b08d6a", ec="#6d5640"))
    ax.add_patch(Rectangle((-1.15, -0.62), 0.06, 0.46, fc="#8c6d50", ec="none"))
    ax.add_patch(Rectangle((-0.25, -0.62), 0.06, 0.46, fc="#8c6d50", ec="none"))
    ax.plot([-1.1, 0], [0, 0], color="#c9a58a", lw=14, solid_capstyle="round", zorder=2)
    # shank and foot
    kx, ky = 0, 0
    ax_, ay_ = L * np.cos(th), -L * np.sin(th)
    ax.plot([kx, ax_], [ky, ay_], color=BLUE, lw=9, solid_capstyle="round", zorder=3)
    fdx, fdy = np.sin(th), np.cos(th)
    ax.plot([ax_ - 0.08 * fdx, ax_ + 0.32 * fdx], [ay_ - 0.08 * fdy, ay_ + 0.32 * fdy], color=BLUE, lw=7,
            solid_capstyle="round", zorder=3)
    ax.add_patch(plt.Circle((0, 0), 0.06, fc="#e6e6e0", ec="#555", zorder=4))
    # references
    ax.plot([0, 1.25], [0, 0], ls=":", color=GREY, lw=1)
    ax.plot([0, 0], [0, -1.1], ls=":", color=GREY, lw=1)
    ax.text(1.27, 0.0, r"$\theta=0$ (extended)", va="center", fontsize=9, color="#404040")
    ax.text(0.03, -1.14, r"$\theta=90^\circ$", va="top", fontsize=9, color="#404040")
    ax.add_patch(Arc((0, 0), 0.62, 0.62, theta1=-55, theta2=0, color=ORANGE, lw=1.8))
    ax.text(0.36, -0.14, r"$\theta$", color=ORANGE, fontsize=12)
    # centre of mass and weight
    cx, cy = lc * np.cos(th), -lc * np.sin(th)
    ax.add_patch(plt.Circle((cx, cy), 0.035, fc=VERM, ec="none", zorder=5))
    ax.annotate("", xy=(cx, cy - 0.42), xytext=(cx, cy), arrowprops=dict(arrowstyle="-|>", color=VERM, lw=1.8))
    ax.text(cx - 0.17, cy - 0.38, r"$mg$", color=VERM, fontsize=11)
    ax.text(cx - 0.24, cy + 0.02, r"$l_c$", color=VERM, fontsize=11)
    # passive torque
    ax.add_patch(Arc((0, 0), 1.0, 1.0, theta1=-50, theta2=-12, color=PURPLE, lw=1.8))
    ax.annotate("", xy=(0.49 * np.cos(np.radians(-12)), 0.49 * np.sin(np.radians(-12))),
                xytext=(0.49 * np.cos(np.radians(-16)), 0.49 * np.sin(np.radians(-16))),
                arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.6))
    ax.text(0.56, -0.12, r"$\tau_p<0$ (towards extension)", color=PURPLE, fontsize=9)
    ax.text(-1.1, 0.12, "thigh fixed on the bench", fontsize=9, color="#404040")
    ax.text(0.75, -0.95, "shank and foot\n" r"($m$, $I$ about the knee)", fontsize=9, color=BLUE)
    ax.set_xlim(-1.3, 2.0)
    ax.set_ylim(-1.25, 0.3)
    save(fig, "fig1_1.png")


def box(ax, x, y, w, h, text, fc="#ffffff", ec=BLACK):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02", fc=fc, ec=ec, lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=9)


def arrow(ax, p, q, text=None, off=(0, 0.1), color=BLACK):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, color=color, lw=1.2))
    if text:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center", fontsize=9)


def fig1_2():
    """Least Squared Error adaptation loop."""
    style()
    fig, ax = plt.subplots(figsize=(6.6, 2.9))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.4)
    box(ax, 1.0, 2.2, 1.6, 0.8, "release\n" r"$\theta_0,\ \dot\theta_0=0$")
    box(ax, 4.0, 3.4, 2.4, 0.8, "knee joint (data)\n" r"$x_k=\theta_{data}(t_k)$", fc="#eef5fb")
    box(ax, 4.0, 1.0, 2.4, 0.9, "model, RK4\n" r"$y_k=\theta(t_k;\mathbf{p})$", fc="#eef5fb")
    ax.add_patch(plt.Circle((6.4, 2.2), 0.22, fc="white", ec=BLACK, lw=1.2))
    ax.text(6.4, 2.2, "+", ha="center", va="center", fontsize=10)
    ax.text(6.22, 2.48, "+", fontsize=8)
    ax.text(6.05, 1.85, "-", fontsize=10)
    box(ax, 8.6, 2.2, 2.2, 1.1, r"$J=\frac{1}{2}\sum e_k^2$" "\n" r"$\mathbf{p}\leftarrow\mathbf{p}-\mu(k)\,\nabla J$",
        fc="#fff7e0")
    arrow(ax, (1.8, 2.4), (2.8, 3.3))
    arrow(ax, (1.8, 2.0), (2.8, 1.1))
    arrow(ax, (5.2, 3.4), (6.3, 2.4), r"$x_k$", off=(0.2, 0.12))
    arrow(ax, (5.2, 1.0), (6.3, 2.0), r"$y_k$", off=(0.25, -0.25))
    arrow(ax, (6.62, 2.2), (7.5, 2.2), r"$e_k$", off=(0, 0.12))
    ax.add_patch(FancyArrowPatch((8.6, 1.65), (5.25, 0.75), connectionstyle="arc3,rad=-0.25", arrowstyle="-|>",
                                 mutation_scale=12, color=VERM, lw=1.3))
    ax.text(7.3, 0.35, r"new parameters $\mathbf{p}=(c,k_1,k_2,k_3,k_4)$", color=VERM, fontsize=9, ha="center")
    save(fig, "fig1_2.png")


def fig_data():
    style()
    d = load("data_all")
    r = load("releases")
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    ax.plot(d["t_s"], d["theta_deg"], color=BLACK, lw=0.9, label="knee angle (data file)")
    for i, (t, th) in enumerate(zip(r["t_s"], r["theta0_deg"])):
        ax.axvspan(t, t + 256 * 3 / 64, color=SKY, alpha=0.15, lw=0)
        ax.plot(t, th, "o", color=VERM, ms=4)
        ax.text(t + 0.3, 118, f"trial {i + 1}", fontsize=9, color=BLUE)
    ax.plot([], [], "o", color=VERM, ms=4, label="release (start of a trial)")
    ax.fill_between([], [], color=SKY, alpha=0.3, label="256 samples used (12 s)")
    ax.set_xlabel("t (s)")
    ax.set_ylabel(r"$\theta$ (deg)")
    ax.set_ylim(-2, 128)
    ax.legend(loc="lower right", ncol=3)
    save(fig, "fig2_data.png")


def fig_fit():
    style()
    f = load("fit_trial1")
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.0, 4.4), sharex=True, gridspec_kw={"height_ratios": [2, 1.1]})
    a1.plot(f["t_s"], f["data_deg"], ".", color=BLACK, ms=3, label="data")
    a1.plot(f["t_s"], f["start_deg"], "--", color=ORANGE, lw=1.2, label="model, start values")
    a1.plot(f["t_s"], f["model_deg"], color=BLUE, label="model, identified")
    a1.set_ylabel(r"$\theta$ (deg)")
    a1.legend(loc="lower right", ncol=3)
    a1.set_title("(a) knee angle of trial 1", loc="left")
    a2.plot(f["t_s"], f["e_start_deg"], "--", color=ORANGE, lw=1.0, label="start values")
    a2.plot(f["t_s"], f["e_model_deg"], color=VERM, label="identified")
    a2.axhline(0, color=GREY, lw=0.8)
    a2.set_xlabel("t (s)")
    a2.set_ylabel(r"$e$ (deg)")
    a2.set_title(r"(b) residual $e=\theta_{data}-\theta_{model}$", loc="left")
    a2.legend(loc="lower right", ncol=2)
    save(fig, "fig2_fit.png")


def fig_conv():
    style()
    hb, ha, hp = load("hist_default"), load("hist_mu5"), load("hist_plain")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.8))
    a1.semilogy(hb["J"], color=BLUE, label=r"scaled, $\mu_0=0.5$ (minimum B)")
    a1.semilogy(ha["J"], color=ORANGE, label=r"scaled, $\mu_0=5$ (minimum A)")
    a1.semilogy(hp["J"], color=GREY, label=r"plain, $\mu_0=0.1$")
    a1.set_xscale("log")
    a1.set_xlabel("iteration $k$ (log scale)")
    a1.set_ylabel(r"$J$ (rad$^2$)")
    a1.set_title("(a) objective per iteration", loc="left")
    a1.legend(loc="upper right")
    a2.plot(hb["k2"], color=BLUE, label=r"$k_2$, minimum B")
    a2.plot(ha["k2"], color=ORANGE, label=r"$k_2$, minimum A")
    a2.plot(hb["k1"], "--", color=BLUE, label=r"$k_1$, minimum B")
    a2.plot(ha["k1"], "--", color=ORANGE, label=r"$k_1$, minimum A")
    a2.set_xscale("symlog", linthresh=10)
    a2.set_xlabel("iteration $k$")
    a2.set_ylabel("parameter value")
    a2.set_title(r"(b) extension term, $k_1$ (N m) and $k_2$ (1/rad)", loc="left")
    a2.legend(loc="center right", fontsize=8)
    save(fig, "fig2_conv.png")


def fig_torque():
    style()
    t = load("torque_static")
    eq = load("rest_angle")["theta_deg"][0]
    f = load("fit_trial1")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 3.5))
    a1.plot(t["theta_deg"], t["gravity_nm"], color=BLACK, label=r"$mgl_c\cos\theta$")
    a1.plot(t["theta_deg"], t["ext_nm"], color=ORANGE, label=r"$k_1e^{-k_2(\theta-\varphi_1)}$")
    a1.plot(t["theta_deg"], t["flex_nm"], color=VERM, label=r"$k_3e^{k_4(\theta-\varphi_2)}$")
    a1.plot(t["theta_deg"], t["sum_nm"], color=BLUE, lw=2, label="sum")
    a1.plot([eq], [0], "o", color=GREEN, ms=6, label=f"rest angle {eq:.1f}°")
    a1.set_ylim(-12, 10)
    a1.set_xlabel(r"$\theta$ (deg)")
    a1.set_ylabel("torque (N m)")
    a1.set_title(r"(a) torques at $\dot\theta=0$", loc="left")
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=7.5)
    a2.plot(f["data_deg"], f["omega_data_dps"], ".", color=BLACK, ms=3, label="data (central difference)")
    a2.plot(f["model_deg"], f["omega_model_dps"], color=BLUE, lw=1.2, label="model, identified")
    a2.set_xlabel(r"$\theta$ (deg)")
    a2.set_ylabel(r"$\dot\theta$ (deg/s)")
    a2.set_title("(b) phase plane, trial 1", loc="left")
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1, fontsize=7.5)
    save(fig, "fig2_torque.png")


def fig_lse():
    style()
    s = load("lse")
    k = np.arange(len(s["f_sheet"]))
    fig, a1 = plt.subplots(figsize=(7.0, 2.9))
    a1.plot(k, s["f_sheet"], color=BLUE, label=r"sheet form $t\cos(2\pi ft)$, $\mu_0=2.8$")
    a1.plot(k, s["f_exact"], color=VERM, label=r"exact form $2\pi t\cos(2\pi ft)$, $\mu_0=2.8$")
    a1.plot(k, s["f_exact_scaled"], "--", color=GREEN, label=r"exact form, $\mu_0=2.8/(2\pi)$")
    a1.axhline(1.68, color=BLACK, lw=0.8, ls=":", label=r"$f_{sys}=1.68$ Hz")
    a1.set_xlabel("sample $k$")
    a1.set_ylabel("$f$ (Hz)")
    a1.set_ylim(0, 20)
    a1.legend(loc="upper left", framealpha=0.9, frameon=True)
    save(fig, "fig2_lse.png")


def placeholder(name, text):
    style()
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.04), 0.96, 0.92, boxstyle="round,pad=0.01", fc="#f2f2f2", ec=GREY, lw=1.5,
                                ls="--", transform=ax.transAxes))
    ax.text(0.5, 0.5, "SCREENSHOT PLACEHOLDER\n\n" + text, ha="center", va="center", fontsize=11,
            transform=ax.transAxes, color="#404040")
    save(fig, name)


def overview(dark=False):
    """README picture: fit of trial 1, convergence of J and the torques, light and dark theme."""
    style()
    ink, sub, bg = ("#f0efec", "#c3c2b7", "#1a1a19") if dark else ("#0b0b0b", "#52514e", "#ffffff")
    plt.rcParams.update({"text.color": ink, "axes.labelcolor": ink, "xtick.color": sub, "ytick.color": sub,
                         "axes.edgecolor": sub, "figure.facecolor": bg, "axes.facecolor": bg,
                         "savefig.facecolor": bg, "grid.color": "#383835" if dark else "#e4e3df"})
    blue = SKY if dark else BLUE
    data_c = "#d9d8d4" if dark else BLACK
    f = load("fit_trial1")
    hb, ha = load("hist_default"), load("hist_mu5")
    t = load("torque_static")
    eq = load("rest_angle")["theta_deg"][0]
    fig, ax = plt.subplots(1, 3, figsize=(10, 2.9))
    a = ax[0]
    tt = f["t_s"] - f["t_s"][0]
    a.plot(tt, f["data_deg"], ".", color=data_c, ms=2.5, label="data")
    a.plot(tt, f["start_deg"], "--", color=ORANGE, lw=1.0, label="start values")
    a.plot(tt, f["model_deg"], color=blue, lw=1.6, label="identified")
    a.set_title("Knee angle of trial 1")
    a.set_xlabel("t (s)")
    a.set_ylabel(r"$\theta$ (deg)")
    a.legend(loc="lower right", fontsize=8)
    a = ax[1]
    a.semilogy(hb["J"], color=blue, lw=1.6, label=r"$\mu_0=0.5$ (minimum B)")
    a.semilogy(ha["J"], color=ORANGE, lw=1.2, label=r"$\mu_0=5$ (minimum A)")
    a.set_xscale("log")
    a.set_title("Objective J per iteration")
    a.set_xlabel("iteration k")
    a.legend(loc="upper right", fontsize=8)
    a = ax[2]
    a.plot(t["theta_deg"], t["gravity_nm"], color=data_c, lw=1.1, label="gravity")
    a.plot(t["theta_deg"], t["ext_nm"], color=ORANGE, lw=1.1, label="extension term")
    a.plot(t["theta_deg"], t["flex_nm"], color=VERM, lw=1.1, label="flexion term")
    a.plot(t["theta_deg"], t["sum_nm"], color=blue, lw=2.0, label="sum")
    a.plot([eq], [0], "o", color=GREEN, ms=5)
    a.set_ylim(-12, 10)
    a.set_title(r"Static torques, rest at %.1f$\degree$" % eq)
    a.set_xlabel(r"$\theta$ (deg)")
    a.set_ylabel("N m")
    a.legend(loc="lower left", fontsize=7.5, ncol=2)
    fig.tight_layout()
    save(fig, "knee-overview-dark.png" if dark else "knee-overview-light.png", IMG)
    plt.rcdefaults()


PLACEHOLDERS = {
    "ph_3d.png": "3D view during START REAL-TIME (trial 1, x1 or x5), Labels ticked,\n"
                 "leg about 50 deg on the first downswing (theta arc, m g and tau_p visible)",
    "ph_ident.png": "Whole window, first tab, after Identify with the default values (trial 1):\n"
                    "angle fit, J and RMSE, parameter trajectories, result box",
    "ph_rt.png": "Whole window, second tab, during START REAL-TIME (trial 1, x20,\n"
                 "update ticked): torques with the present state, phase plane, residual, torques over time",
    "ph_mu5.png": "First tab after Identify with mu0 = 5 (other values default):\n"
                  "the second minimum (k2 about 73, RMSE 1.72 deg)",
    "ph_own.png": "First tab after Identify with BW 74 kg, BH 171 cm (button of my own values),\n"
                  "result box with c, k1, k3 and the anthropometry",
    "ph_lse.png": "LSE example tab after Defaults and Run LSE (f_sys = 1.68 Hz, f0 = 1 Hz,\n"
                  "Ts = 0.01 s, mu0 = 2.8, tau = 43, derivative of the sheet)",
    "ph_earlier.png": "After Load parameters with a parameter.txt of the earlier programs\n"
                      "and START REAL-TIME (update unticked): warning in the log, short passes",
}


if __name__ == "__main__" and "--readme" in sys.argv:
    overview(False)
    overview(True)
elif __name__ == "__main__":
    fig1_1()
    fig1_2()
    fig_data()
    fig_fit()
    fig_conv()
    fig_torque()
    fig_lse()
    for n, t in PLACEHOLDERS.items():
        placeholder(n, t)
    print("figures written to", FIG)

"""Revision round 2 figures for the Assignment 5 report (ISS-160 to ISS-164).

Reads CSV files written by trials_a5.dpr from Report/source/data/ and saves
300 dpi figures into Report/source/fig/ using the Okabe-Ito palette and
Times New Roman / STIX styling of figs.py.
"""

from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch, Rectangle, Wedge

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "Report" / "source" / "data"
FIG = ROOT / "Report" / "source" / "fig"

BLUE, VERM, ORANGE, SKY, GREEN, PURPLE, BLACK, GREY = (
    "#0072B2", "#D55E00", "#E69F00", "#56B4E9", "#009E73", "#CC79A7", "#000000", "#8c8c8c"
)


def style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "TeX Gyre Termes", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 10,
        "axes.titlesize": 10.5,
        "axes.labelsize": 10,
        "legend.fontsize": 8.2,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "lines.linewidth": 1.6,
        "axes.grid": True,
        "grid.color": "#e4e3df",
        "grid.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "axes.edgecolor": "#52514e",
    })


def load_csv(name):
    with open(DATA / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def col(rows, key):
    return np.array([float(r[key]) if r[key].strip() not in ("", "NAN", "NaN", "nan") else np.nan for r in rows])


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / name, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {FIG / name}")


def draw_fig1_1_r2():
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-0.52, 0.72)
    ax.set_ylim(-0.46, 0.22)

    # Bench
    ax.add_patch(Rectangle((-0.47, -0.095), 0.43, 0.048, facecolor="#9c7a5b", edgecolor="#6e533a", lw=1.0))
    ax.add_patch(Rectangle((-0.42, -0.35), 0.04, 0.255, facecolor="#826347", edgecolor="none"))
    ax.add_patch(Rectangle((-0.12, -0.35), 0.04, 0.255, facecolor="#826347", edgecolor="none"))

    # Fixed horizontal thigh
    ax.plot([-0.42, 0.0], [0.0, 0.0], color="#c7a386", lw=17, solid_capstyle="round", zorder=2)
    ax.text(-0.26, 0.065, "thigh fixed on the bench\n(horizontal)", ha="center", va="bottom", fontsize=9)

    # Shaded hyperextension zone (0 to -15 deg above horizontal)
    ax.add_patch(Wedge((0, 0), 0.44, 0, 15, facecolor="#f4c7c3", alpha=0.55, edgecolor="none", zorder=0))
    # Stop line at -5 deg (i.e. +5 deg in standard math coords)
    a_stop = np.deg2rad(5.0)
    ax.plot([0, 0.47 * np.cos(a_stop)], [0, 0.47 * np.sin(a_stop)],
            color=VERM, ls="--", lw=1.2, zorder=1)
    ax.text(0.475 * np.cos(a_stop), 0.475 * np.sin(a_stop) + 0.012,
            r"stop $\theta_{\min}=-5^\circ$", color=VERM, fontsize=8.3, va="bottom")
    ax.text(0.24, 0.095, r"hyperextension ($\theta < 0$)", color="#a6261b", fontsize=8.4,
            style="italic", ha="center")

    # Horizontal and vertical reference lines
    ax.plot([0, 0.49], [0, 0], color="#707070", ls=":", lw=1.3, zorder=1)
    ax.plot([0, 0], [0, -0.42], color="#707070", ls=":", lw=1.3, zorder=1)
    ax.text(0.50, -0.004, r"$\theta = \theta_{\mathrm{clin}} = 0^\circ$" + "\n(full extension)",
            va="center", ha="left", fontsize=8.8)
    ax.text(0.015, -0.415, r"$\theta = 90^\circ$ ($\theta_v = 0^\circ$, vertical)",
            va="top", ha="left", fontsize=8.8)

    # Shank and foot at theta = 56 deg (flexion)
    th = np.deg2rad(56.0)
    L = 0.36
    lc = 0.606 * L
    ax_x, ax_y = L * np.cos(th), -L * np.sin(th)
    fx, fy = np.sin(th), np.cos(th)
    ax.plot([0, ax_x], [0, ax_y], color=BLUE, lw=10, solid_capstyle="round", zorder=3)
    ax.plot([ax_x - 0.03 * fx, ax_x + 0.11 * fx], [ax_y - 0.03 * fy, ax_y + 0.11 * fy],
            color=BLUE, lw=8, solid_capstyle="round", zorder=3)
    # Knee joint circle
    ax.scatter([0], [0], s=190, facecolor="#e6e5dc", edgecolor="#52514e", lw=1.3, zorder=5)

    # COM and gravity arrow
    cx, cy = lc * np.cos(th), -lc * np.sin(th)
    ax.scatter([cx], [cy], s=55, color=VERM, zorder=6)
    ax.annotate("", xy=(cx, cy - 0.13), xytext=(cx, cy),
                arrowprops=dict(arrowstyle="-|>", color=VERM, lw=1.8), zorder=6)
    ax.text(cx - 0.025, cy - 0.095, r"$mg$", color=VERM, fontsize=10, ha="right")
    ax.text(0.78 * cx - 0.015, 0.78 * cy - 0.025, r"$l_c$", color=VERM, fontsize=9.5, ha="right")

    # Angle arc theta (from horizontal, positive downward = flexion)
    ax.add_patch(Arc((0, 0), 0.25, 0.25, angle=0, theta1=-56, theta2=0, color=ORANGE, lw=2.1, zorder=4))
    ax.text(0.135, -0.045, r"$\theta = \theta_{\mathrm{clin}} > 0$", color="#b87800", fontsize=8.9, va="center")

    # Complementary vertical angle theta_v = 90 - theta
    ax.add_patch(Arc((0, 0), 0.19, 0.19, angle=0, theta1=-90, theta2=-56, color=GREY, lw=1.4, ls="--", zorder=4))
    ax.text(0.025, -0.155, r"$\theta_v$", color="#555555", fontsize=8.8)

    # Passive torque arrow tau_p < 0 (toward extension)
    arr = FancyArrowPatch((0.23 * np.cos(np.deg2rad(50)), -0.23 * np.sin(np.deg2rad(50))),
                          (0.23 * np.cos(np.deg2rad(24)), -0.23 * np.sin(np.deg2rad(24))),
                          connectionstyle="arc3,rad=0.25", arrowstyle="-|>",
                          mutation_scale=12, color=PURPLE, lw=1.8, zorder=4)
    ax.add_patch(arr)
    ax.text(0.235, -0.135, r"$\tau_p < 0$ (extension)", color="#9c4874", fontsize=8.4, va="center")

    ax.text(ax_x + 0.055, ax_y - 0.04, "shank and foot\n" + r"($m,\,I$ about knee)",
            color=BLUE, fontsize=8.6, va="top")

    save(fig, "fig1_1_r2.png")


def draw_fig2_13_hyperext():
    rt = load_csv("r2_torque_ext")
    rh = load_csv("r2_hyper_stop")

    th = col(rt, "theta_deg")
    t_grav = col(rt, "grav_nm")
    t_id = col(rt, "sum_id_nm")
    t_k1 = col(rt, "sum_k1ge0_nm")
    t_ph = col(rt, "sum_phys_nm")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.6, 3.0))
    fig.subplots_adjust(wspace=0.28)

    # (a) Extended static torques [-15, 130] deg
    ax1.axvspan(-15, 0, color="#f4c7c3", alpha=0.45, label=r"hyperext. ($\theta<0$)")
    ax1.axvline(0, color="#666666", ls=":", lw=1.0)
    ax1.axvline(-5, color=VERM, ls="--", lw=1.0, label=r"stop $-5^\circ$")
    ax1.axhline(0, color="#444444", lw=0.7)
    ax1.plot(th, t_grav, color=BLACK, lw=1.2, ls="--", label=r"gravity $mgl_c\cos\theta$")
    ax1.plot(th, t_id, color=BLUE, lw=1.7, label=r"net, $k_1=-3.37$ (T1)")
    ax1.plot(th, t_k1, color=GREEN, lw=1.6, label=r"net, $k_1\geq 0$ ($k_1=0$)")
    ax1.plot(th, t_ph, color=ORANGE, lw=1.5, label=r"net, phys. $k_1=+1.5$")
    ax1.scatter([0], [-3.027], color=VERM, s=26, zorder=5)
    ax1.annotate(r"$-3.03$ N m", xy=(0, -3.027), xytext=(12, -6.2),
                 arrowprops=dict(arrowstyle="->", color=VERM, lw=0.9), fontsize=7.8, color=VERM)
    ax1.set_xlim(-15, 130)
    ax1.set_ylim(-35, 22)
    ax1.set_xlabel(r"$\theta = \theta_{\mathrm{clin}}$ (deg)")
    ax1.set_ylabel("Static torque (N m)")
    ax1.set_title(r"(a) Net static torque ($\dot{\theta}=0$)")
    ax1.legend(loc="lower center", bbox_to_anchor=(0.54, 0.02), fontsize=6.9, ncol=1,
               frameon=True, facecolor="white", framealpha=0.88, edgecolor="#cccccc")

    # (b) Release from theta0 = 0 deg
    t = col(rh, "t_s")
    ax2.axhspan(-22, 0, color="#f4c7c3", alpha=0.45)
    ax2.axhline(0, color="#666666", ls=":", lw=1.0)
    ax2.axhline(-5, color=VERM, ls="--", lw=0.9)
    ax2.plot(t, col(rh, "free_k1neg_deg"), color=VERM, lw=1.8, label=r"$k_1=-3.37$, no stop (div.)")
    ax2.plot(t, col(rh, "stop_m5_deg"), color=BLUE, lw=1.6, label=r"$k_1=-3.37$, stop $-5^\circ$")
    ax2.plot(t, col(rh, "stop_0_deg"), color=SKY, lw=1.4, ls="--", label=r"$k_1=-3.37$, stop $0^\circ$")
    ax2.plot(t, col(rh, "k1ge0_deg"), color=GREEN, lw=1.6, label=r"$k_1\geq 0$ ($k_1=0$)")
    ax2.plot(t, col(rh, "phys_k1pos_deg"), color=ORANGE, lw=1.4, ls="-.", label=r"phys. $k_1=+1.5$")
    ax2.set_xlim(0, 4.0)
    ax2.set_ylim(-22, 125)
    ax2.set_xlabel(r"$t$ (s)")
    ax2.set_ylabel(r"$\theta = \theta_{\mathrm{clin}}$ (deg)")
    ax2.set_title(r"(b) Release from $\theta_0 = 0^\circ$")
    ax2.legend(loc="upper right", fontsize=7.0)

    save(fig, "fig2_13_hyperext.png")


def draw_fig2_14_rmse_target():
    rc = load_csv("r2_conv_synth")
    rm = load_csv("r2_conv_mu1")
    rn = load_csv("r2_noise_floor")

    it = col(rc, "iter")
    itm = col(rm, "acc_iter")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.6, 3.05))
    fig.subplots_adjust(wspace=0.28)

    # (a) RMSE vs iteration (log y)
    ax1.axhspan(0.1181, 0.1382, color=GREY, alpha=0.25, label="tail std (0.12-0.14°)")
    ax1.axhline(0.5, color=VERM, ls="--", lw=1.0, label="target 0.5°")
    ax1.axhline(0.1, color=PURPLE, ls=":", lw=1.2, label="target 0.1°")
    ax1.plot(it, col(rc, "meas_t1"), color=BLACK, lw=1.8, label=r"Meas. T1 ($\mu_0=0.5$)")
    ax1.plot(itm, col(rm, "ph050"), color=ORANGE, lw=1.4, label=r"Synth. $\sigma=0.50^\circ$")
    ax1.plot(itm, col(rm, "ph020"), color=SKY, lw=1.4, label=r"Synth. $\sigma=0.20^\circ$")
    ax1.plot(itm, col(rm, "ph005"), color=GREEN, lw=1.4, label=r"Synth. $\sigma=0.05^\circ$")
    ax1.plot(itm, col(rm, "ph0"), color=BLUE, lw=1.6, label=r"Synth. Phys $\sigma=0^\circ$")
    ax1.plot(it, col(rc, "syn_id_0"), color=BLUE, lw=1.2, ls="--", label=r"Synth. ID $\sigma=0^\circ$")
    ax1.set_yscale("log")
    ax1.set_xlim(0, 210)
    ax1.set_ylim(0.004, 14)
    ax1.set_xlabel(r"Accepted iteration $k$ (-)")
    ax1.set_ylabel("RMSE (deg, log scale)")
    ax1.set_title(r"(a) RMSE vs iteration (Synth. Phys: $\mu_0=1$)")
    ax1.legend(loc="lower left", fontsize=6.4, ncol=2, frameon=True,
               facecolor="white", framealpha=0.88, edgecolor="#cccccc")

    # (b) Noise floor curve
    sig = col(rn, "sigma_deg")
    theo = col(rn, "theo_floor_deg")
    fin = col(rn, "final_rmse_deg")
    ax2.plot(sig, theo, color=GREY, ls="--", lw=1.3, label=r"$\sigma\sqrt{(N-5)/N}$")
    ax2.plot(sig, fin, "o-", color=BLUE, ms=4.5, lw=1.6, label="Synth. final RMSE")
    ax2.axhline(0.5, color=VERM, ls="--", lw=0.9, label="target 0.5°")
    ax2.axhline(0.1, color=PURPLE, ls=":", lw=1.1, label="target 0.1°")
    # Plot measured Trials 1-3 at their resting tail std
    ax2.scatter([0.1181, 0.1382, 0.1254], [1.5616, 1.7808, 1.6515],
                color=VERM, marker="s", s=38, zorder=5, label="Measured T1-T3")
    ax2.annotate("model & release\nmismatch gap", xy=(0.13, 1.56), xytext=(0.35, 1.48),
                 arrowprops=dict(arrowstyle="->", color=VERM, lw=0.9), fontsize=7.4, color=VERM)
    ax2.set_xlim(-0.04, 1.56)
    ax2.set_ylim(-0.05, 1.92)
    ax2.set_xlabel(r"Noise std $\sigma$ (deg)")
    ax2.set_ylabel("Final RMSE (deg)")
    ax2.set_title("(b) Achievable RMSE floor vs noise")
    ax2.legend(loc="lower right", fontsize=7.0)

    save(fig, "fig2_14_rmse_target.png")


def draw_fig2_15_bwbh_subsets():
    rb = load_csv("r2_bwbh_grid")
    rs = load_csv("r2_param_subsets")

    m = col(rb, "m_kg")
    c = col(rb, "c")
    k1 = np.abs(col(rb, "k1"))
    k3 = np.abs(col(rb, "k3"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.6, 3.05))
    fig.subplots_adjust(wspace=0.40)

    # (a) Mass scaling (Equation 2.9)
    m_line = np.linspace(2.9, 6.0, 50)
    m0 = m[1]  # 60/170 default
    ax1.plot(m_line, c[1] * m_line / m0 * 10.0, color=GREEN, ls="--", lw=1.0, alpha=0.7)
    ax1.plot(m_line, k1[1] * m_line / m0, color=ORANGE, ls="--", lw=1.0, alpha=0.7)
    ax1.plot(m_line, k3[1] * m_line / m0, color=BLUE, ls="--", lw=1.0, alpha=0.7)
    ax1.plot(m, c * 10.0, "o", color=GREEN, ms=5.5, label=r"$10\,c$ (N m s/rad)")
    ax1.plot(m, k1, "s", color=ORANGE, ms=5.0, label=r"$|k_1|$ (N m)")
    ax1.plot(m, k3, "^", color=BLUE, ms=5.5, label=r"$|k_3|$ (N m)")
    ax1.set_xlabel(r"Shank + foot mass $m = 0.061\,BW$ (kg)")
    ax1.set_ylabel("Parameter magnitude")
    ax1.set_title("(a) Anthropometry scaling (Eq. 2.9)")
    ax1.legend(loc="upper left", fontsize=7.5)

    # (b) Parameter subset RMSE bar chart
    short_labels = [
        "c only (1)", "c, k3, k4 (3)", "5 par default", "5 par k1>=0",
        "k1=0 fixed (4)", "6 par +phi1", "6 par +phi2", "7 par all",
        "rel. -1 (69)", "rel. +1 (71)"
    ]
    rmses = col(rs, "rmse_deg")
    y_pos = np.arange(len(short_labels))
    colors = [GREY if v > 4 else (ORANGE if v > 2.5 else (BLUE if i == 2 else SKY))
              for i, v in enumerate(rmses)]
    bars = ax2.barh(y_pos, rmses, color=colors, height=0.68, edgecolor="#444444", lw=0.4)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(short_labels, fontsize=7.6)
    ax2.invert_yaxis()
    ax2.axvline(1.5616, color=BLUE, ls=":", lw=0.9)
    ax2.set_xlabel("Final RMSE (deg)")
    ax2.set_title("(b) Subset & release trials (T1)")
    for b, v in zip(bars, rmses):
        ax2.text(v + 0.12, b.get_y() + b.get_height() / 2, f"{v:.2f}°", va="center", fontsize=6.9)
    ax2.set_xlim(0, max(rmses) * 1.24)

    save(fig, "fig2_15_bwbh_subsets.png")


if __name__ == "__main__":
    style()
    draw_fig1_1_r2()
    draw_fig2_13_hyperext()
    draw_fig2_14_rmse_target()
    draw_fig2_15_bwbh_subsets()

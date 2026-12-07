"""Figures of the Final Project report (Shoulder Joint Movement Model Simulation).

Figure 1.1 is put together from two renders of the 3D view geometry
(ArmView.pas). Figures 1.2, 1.3 and 2.1 are drawn here. The result figures
are plotted from the CSV files that figdata.dpr writes with the numerical
unit of the program (ShoulderModel.pas):

    fpc -Mdelphi -Fu../../Program figdata.dpr
    ./figdata data
    python figs.py

The screenshot figures are placeholders that I replace with screenshots of
my own runs of the program. Colours follow the charts of the program.
"""

from pathlib import Path
import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Arc, FancyArrowPatch, FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIG = HERE / "fig"

BLUE, GREEN, RED, ORANGE, PURPLE, TEAL, GREY, BLACK = (
    "#1565C0",
    "#2E7D32",
    "#C62828",
    "#EF6C00",
    "#6A1B9A",
    "#00838F",
    "#78909C",
    "#000000",
)


def style():
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "TeX Gyre Termes", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 10,
            "axes.titlesize": 10.5,
            "axes.labelsize": 10,
            "legend.fontsize": 8.5,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "lines.linewidth": 1.5,
            "axes.grid": True,
            "grid.color": "#e4e3df",
            "grid.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": False,
            "axes.edgecolor": "#52514e",
        }
    )


def load(tag):
    rows = list(csv.DictReader(open(DATA / f"{tag}.csv", encoding="utf-8")))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / name, dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig1_1():
    """Front view (abduction) and side view (flexion) of the 3D model."""
    a = Image.open(HERE / "f11a.png").crop((60, 40, 880, 900))
    b = Image.open(HERE / "f11b.png").crop((60, 40, 880, 900))
    out = Image.new("RGB", (a.width + b.width + 20, a.height), "white")
    out.paste(a, (0, 0))
    out.paste(b, (a.width + 20, 0))
    FIG.mkdir(parents=True, exist_ok=True)
    out.save(FIG / "fig1_1.png")


def fig1_2():
    """Uniform rod about the shoulder with the torques of Equation 1.8."""
    style()
    fig, ax = plt.subplots(figsize=(5.6, 4.0))
    ax.set_aspect("equal")
    ax.axis("off")
    th = np.radians(35)
    L = 3.0
    ax.plot([-0.9, 0.9], [0.18, 0.18], color=BLACK, lw=1.2)
    for x in np.linspace(-0.85, 0.85, 9):
        ax.plot([x, x + 0.15], [0.18, 0.36], color=BLACK, lw=0.8)
    ax.plot([0, 0], [0, -L - 0.4], "--", color=GREY, lw=1.0)
    end = np.array([L * np.sin(th), -L * np.cos(th)])
    ax.plot([0, end[0]], [0, end[1]], color=BLUE, lw=6, solid_capstyle="round")
    ax.plot(0, 0, "o", ms=12, color="#cfd8dc", mec=BLACK)
    g = end / 2
    ax.plot(*g, "o", ms=8, color=RED)
    ax.annotate(
        "",
        xy=(g[0], g[1] - 1.0),
        xytext=(g[0], g[1]),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.6),
    )
    ax.text(g[0] + 0.12, g[1] - 0.9, r"$m\,g$", color=RED)
    ax.text(g[0] + 0.15, g[1] + 0.05, r"$G$ at $l/2$", color=RED)
    ax.add_patch(
        Arc((0, 0), 1.6, 1.6, theta1=-90, theta2=-90 + 35, color=BLACK, lw=1.2)
    )
    ax.text(0.22, -1.05, r"$\theta$", fontsize=12)
    ax.add_patch(
        FancyArrowPatch(
            (-0.55, -0.35),
            (0.35, -0.6),
            connectionstyle="arc3,rad=0.6",
            arrowstyle="-|>",
            mutation_scale=12,
            color=GREEN,
            lw=1.5,
        )
    )
    ax.text(
        -1.95, -0.85, r"$\tau-C\dot\theta-k(\theta-\theta_0)$", color=GREEN, fontsize=10
    )
    ax.text(end[0] + 0.1, end[1] - 0.1, r"$l$, $m$, $I_o=ml^2/3$", fontsize=10)
    ax.text(-0.75, 0.42, "shoulder (fixed axis)", fontsize=9)
    ax.set_xlim(-2.1, 2.9)
    ax.set_ylim(-3.6, 0.8)
    save(fig, "fig1_2.png")


def box(ax, x, y, w, h, text, fc="#ffffff", ec=BLACK, fs=9):
    """Square box with its lower left corner at (x, y); returns the centres of
    its four sides so that every line starts and ends exactly on an edge."""
    ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.1, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, zorder=3)
    return {
        "l": (x, y + h / 2),
        "r": (x + w, y + h / 2),
        "t": (x + w / 2, y + h),
        "b": (x + w / 2, y),
    }


def line(ax, pts, color=BLACK, ls="-", head=True):
    """Orthogonal polyline through pts; the last segment ends in an arrow head
    whose tip lies exactly on the last point."""
    xs, ys = zip(*pts)
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=1.1, ls=ls, zorder=1, solid_capstyle="butt")
    if head:
        ax.annotate(
            "",
            xy=pts[-1],
            xytext=pts[-2],
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, ls=ls, shrinkA=0, shrinkB=0,
                            mutation_scale=11),
            zorder=4,
        )
    else:
        ax.plot(xs[-2:], ys[-2:], color=color, lw=1.1, ls=ls, zorder=1)


def label(ax, x, y, text, color=BLACK, ha="center", va="bottom", fs=9):
    ax.text(x, y, text, ha=ha, va=va, fontsize=fs, color=color, zorder=5)


def fig1_3():
    """Closed loop of Problems 3 and 4 with the gradient adaptation. The
    lines are orthogonal and every arrow tip sits on the edge it enters."""
    style()
    fig, ax = plt.subplots(figsize=(7.4, 3.0))
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.85, 4.5)
    y = 2.4
    ref = box(ax, 0.1, y - 0.4, 1.6, 0.8, "reference\n" + r"$r(t)$, Eq. 1.13", "#fff8e1")
    cx, rad = 2.35, 0.2
    ax.add_patch(plt.Circle((cx, y), rad, fc="white", ec=BLACK, lw=1.1, zorder=2))
    label(ax, cx, y, r"$\Sigma$", va="center")
    pid = box(ax, 3.3, y - 0.4, 2.1, 0.8, "PID\n" + r"$K_p,K_i,K_d$, Eq. 1.14", "#e3f2fd")
    arm = box(ax, 6.1, y - 0.4, 2.4, 0.8, "arm with passive torque\nEq. 1.8, RKN Eq. 1.12", "#e8f5e9",
              fs=8.5)
    ada = box(ax, 3.4, 3.55, 1.9, 0.8, "gradient adaptation\n" + r"$p\leftarrow p-\eta_p\,\partial V/\partial p$",
              "#f3e5f5", fs=8.5)
    # forward path
    line(ax, [ref["r"], (cx - rad, y)])
    label(ax, cx - rad - 0.12, y + 0.04, r"$+$", ha="right", fs=10)
    line(ax, [(cx + rad, y), pid["l"]])
    label(ax, 2.95, y + 0.06, r"$e$")
    line(ax, [pid["r"], arm["l"]])
    label(ax, (pid["r"][0] + arm["l"][0]) / 2, y + 0.06, r"$\tau$")
    tap = 9.1
    line(ax, [arm["r"], (10.0, y)])
    label(ax, 9.6, y + 0.06, r"$\theta$")
    # feedback below the forward path
    ax.plot(tap, y, "o", ms=3.5, color=BLACK, zorder=5)
    line(ax, [(tap, y), (tap, 1.05), (cx, 1.05), (cx, y - rad)])
    label(ax, cx + 0.1, y - rad - 0.1, r"$-$", ha="left", va="top", fs=11)
    # adaptation: error tap up into the left side, new gains down into the PID
    etap = 2.85
    ax.plot(etap, y, "o", ms=3.5, color=PURPLE, zorder=5)
    line(ax, [(etap, y), (etap, ada["l"][1]), ada["l"]], color=PURPLE)
    line(ax, [ada["b"], pid["t"]], color=PURPLE)
    label(ax, ada["b"][0] + 0.08, (ada["b"][1] + pid["t"][1]) / 2, r"$K_p,K_i,K_d$", PURPLE, ha="left",
          va="center", fs=8.5)
    label(ax, ada["r"][0] + 0.1, ada["r"][1], "per cycle or per sample\n(Eq. 1.16, 1.17)", PURPLE, ha="left",
          va="center", fs=8.5)
    save(fig, "fig1_3.png")


def fig2_1():
    """Units of the program: arrows point from a unit to the units it uses."""
    style()
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.05, 5.0)
    w, h = 2.1, 0.95
    prj = box(ax, 5.0 - 1.3, 4.0, 2.6, 0.75, "Project1.dpr\nmain program", "#eceff1")
    u1 = box(ax, 5.0 - 1.9, 2.75, 3.8, 0.85, "Unit1.pas / .dfm\nmain form: 3D column, real-time run, tabs",
             "#e3f2fd")
    xs = [1.25, 3.75, 6.25, 8.75]
    kids = [
        ("Unit2.pas / .dfm\nequation sheet", "#fff8e1"),
        ("FigureViewer.pas / .dfm\nreference figures", "#f3e5f5"),
        ("ShoulderModel.pas\narm, RKN, passive test,\nPID, TTrackStepper", "#e8f5e9"),
        ("ArmView.pas\nOpenGL arm, axes,\nplanes, labels", "#ede7f6"),
    ]
    ky = 1.35
    k = [box(ax, x - w / 2, ky, w, h, t, c, fs=8.5) for x, (t, c) in zip(xs, kids)]
    line(ax, [prj["b"], u1["t"]])
    bus = 2.4
    ax.plot([xs[0], xs[-1]], [bus, bus], color=BLACK, lw=1.1, zorder=1)
    ax.plot([u1["b"][0], u1["b"][0]], [u1["b"][1], bus], color=BLACK, lw=1.1, zorder=1)
    ax.plot(u1["b"][0], bus, "o", ms=3.5, color=BLACK, zorder=5)
    for kb in k:
        line(ax, [(kb["t"][0], bus), kb["t"]])
    # Unit2 opens the reference figures as well
    line(ax, [k[0]["r"], k[1]["l"]])
    tst = box(ax, xs[2] - 0.95, 0.05, 1.9, 0.85, "TestShoulder.dpr\nFree Pascal test", "#fbe9e7", fs=8.5)
    line(ax, [tst["t"], k[2]["b"]])
    chk = box(ax, xs[3] - 0.95, 0.05, 1.9, 0.85, "crosscheck.py\nindependent RK4", "#fbe9e7", fs=8.5)
    line(ax, [chk["l"], tst["r"]], ls="--")
    label(ax, (chk["l"][0] + tst["r"][0]) / 2, chk["l"][1] + 0.08, "checks", fs=8)
    label(ax, 0.1, 0.45, "Arrow: the unit at the tail\nuses the unit at the head.", GREY, ha="left",
          va="center", fs=8.5)
    save(fig, "fig2_1.png")


def fig_passive():
    style()
    s = load("passive_start")
    a = load("passive_0")
    b = load("passive_1")
    bf = load("passive_1_free")
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    ax.plot(
        s["t_s"],
        s["theta_deg"],
        color=GREY,
        lw=1.0,
        ls="--",
        label=r"start values $C=0.5$, $k=1$",
    )
    ax.plot(
        a["t_s"], a["theta_deg"], color=BLUE, label=r"sagittal, $C=6.049$, $k=17.400$"
    )
    ax.plot(
        bf["t_s"],
        bf["theta_deg"],
        color=GREEN,
        lw=1.0,
        ls=":",
        label="frontal without the body (identification)",
    )
    ax.plot(
        b["t_s"],
        b["theta_deg"],
        color=GREEN,
        label=r"frontal, $C=7.230$, $k=30.000$, body stop at 0 deg",
    )
    ax.axhline(0.0, color=BLACK, lw=0.6)
    ax.set_xlabel("t (s)")
    ax.set_ylabel(r"$\theta$ (deg)")
    ax.set_xlim(0, 6)
    ax.legend(loc="upper right")
    save(fig, "fig2_passive.png")


def fig_track():
    style()
    a = load("track_0")
    b = load("track_1")
    fig, ax = plt.subplots(2, 2, figsize=(7.4, 5.0))
    p = ax[0, 0]
    p.plot(a["t_s"], a["ref_deg"], "--", color=RED, label="target")
    p.plot(a["t_s"], a["theta_deg"], color=BLUE, lw=1.2, label="realized")
    p.set_title("Flexion/extension (sagittal)")
    p.set_ylabel(r"$\theta$ (deg)")
    p.legend(loc="lower left", fontsize=8)
    p = ax[0, 1]
    p.plot(b["t_s"], b["ref_deg"], "--", color=RED, label="target")
    p.plot(b["t_s"], b["theta_deg"], color=GREEN, lw=1.2, label="realized")
    p.set_title("Abduction/adduction (frontal)")
    p.legend(loc="lower left", fontsize=8)
    p = ax[1, 0]
    p.plot(a["t_s"], a["tau_Nm"], color=BLUE, label="sagittal")
    p.plot(b["t_s"], b["tau_Nm"], color=GREEN, label="frontal")
    p.set_title("Joint torque")
    p.set_xlabel("t (s)")
    p.set_ylabel(r"$\tau$ (N m)")
    p.legend(loc="lower right", fontsize=8)
    p = ax[1, 1]
    p.plot(a["t_s"], a["err_deg"], color=BLUE, label="sagittal")
    p.plot(b["t_s"], b["err_deg"], color=GREEN, label="frontal")
    p.axhline(0.75, color=GREY, ls="--", lw=1.0, label=r"$\pm0.75$ deg band")
    p.axhline(-0.75, color=GREY, ls="--", lw=1.0)
    p.set_ylim(-1.5, 1.5)
    p.set_title("Tracking error")
    p.set_xlabel("t (s)")
    p.set_ylabel("e (deg)")
    p.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    save(fig, "fig2_track.png")


def fig_sweep():
    style()
    s = load("sweep")
    a = load("track1hz_0")
    fig, ax = plt.subplots(1, 2, figsize=(7.4, 2.8))
    p = ax[0]
    for plane, col, lab in ((0, BLUE, "sagittal"), (1, GREEN, "frontal")):
        m = s["plane"] == plane
        p.plot(s["f_hz"][m], s["rmse_deg"][m], "o-", color=col, label=lab)
    p.axhline(0.75, color=RED, ls="--", lw=1.0, label="criterion 0.75 deg")
    p.set_xlabel("f (Hz)")
    p.set_ylabel("RMSE (deg)")
    p.set_title("RMSE against movement speed")
    p.legend(loc="upper left", fontsize=8)
    p = ax[1]
    p.plot(a["t_s"], a["err_deg"], color=BLUE, lw=1.0, label="sagittal, 1 Hz")
    p.axhline(0.75, color=GREY, ls="--", lw=1.0)
    p.axhline(-0.75, color=GREY, ls="--", lw=1.0)
    p.set_xlim(0, 8)
    p.set_ylim(-3, 3)
    p.set_xlabel("t (s)")
    p.set_ylabel("e (deg)")
    p.set_title("Error at 1 Hz leaves the band every half cycle")
    p.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    save(fig, "fig2_sweep.png")


def fig_adapt():
    style()
    c = load("adapt_cycles")
    fig, ax = plt.subplots(1, 2, figsize=(7.4, 2.9))
    for plane, col, lab in ((0, BLUE, "sagittal"), (1, GREEN, "frontal")):
        m = (c["plane"] == plane) & (c["mode"] == 1)
        n = (c["plane"] == plane) & (c["mode"] == 2)
        ax[0].plot(
            c["cycle"][m],
            c["rmse"][m],
            "o-",
            ms=3,
            color=col,
            label=lab + ", per cycle",
        )
        ax[0].plot(
            c["cycle"][n],
            c["rmse"][n],
            "--",
            color=col,
            lw=1.0,
            label=lab + ", per sample",
        )
        ax[1].plot(
            c["cycle"][m], c["kp"][m], "o-", ms=3, color=col, label=r"$K_p$ " + lab
        )
        ax[1].plot(
            c["cycle"][m],
            c["ki"][m],
            "--",
            color=col,
            lw=1.0,
            label=r"$K_i$ " + lab,
        )
    ax[0].axhline(0.75, color=RED, ls="--", lw=1.0)
    ax[0].set_xlabel("cycle")
    ax[0].set_ylabel("cycle RMSE (deg)")
    ax[0].set_title("Cycle RMSE at 1 Hz")
    ax[0].legend(loc="upper right", fontsize=7.5)
    ax[1].set_xlabel("cycle")
    ax[1].set_ylabel("gain")
    ax[1].set_title(r"$K_p$ and $K_i$ per cycle ($K_d$ in Table 2.7)")
    ax[1].set_ylim(0, 56)
    ax[1].legend(loc="upper center", fontsize=7.5, ncol=2)
    fig.tight_layout()
    save(fig, "fig2_adapt.png")


def placeholder(name, text):
    style()
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.axis("off")
    ax.add_patch(
        FancyBboxPatch(
            (0.02, 0.04),
            0.96,
            0.92,
            boxstyle="round,pad=0.01",
            fc="#f2f2f2",
            ec=GREY,
            lw=1.5,
            ls="--",
            transform=ax.transAxes,
        )
    )
    ax.text(
        0.5,
        0.5,
        "SCREENSHOT PLACEHOLDER\n\n" + text,
        ha="center",
        va="center",
        fontsize=11,
        transform=ax.transAxes,
        color="#404040",
    )
    save(fig, name)


PLACEHOLDERS = {
    "ph_main.png": "Whole window during Start active, defaults, about 20 s after Start,\n"
    "tab 2 (PID Tracking) open: 3D arm on the left, four charts scrolling",
    "ph_sheet.png": "Equation sheet window (button Equations or F1),\n"
    "derivation with the used equations in yellow",
    "ph_tab1.png": "Tab 1 after Identify sagittal and Identify frontal (defaults):\n"
    "release responses and the iteration table",
    "ph_tab2.png": "Tab 2 after Sag-Front (batch, 0.25 Hz, default gains):\n"
    "four charts, performance card with RMSE 0.4005 and 0.7035",
    "ph_tab3.png": "Tab 3 after Run speed sweep and Adapt sagittal (1 Hz, 20 s, per cycle):\n"
    "RMSE against f, cycle RMSE, gains, target and realized angle",
    "ph_tab4.png": "Tab 4 (Phase Plots) during Start active after at least one cycle:\n"
    "transversal phase angle and phase planes",
    "ph_3d.png": "3D view during Start active, Target, Planes and Labels ticked,\n"
    "arm moved by both planes (flexion and abduction arcs visible)",
    "ph_cases.png": "One of my own cases of Table 2.9 on the program\n"
                    "(the inputs of the case visible in the cards)",
    "ph_live_passive.png": "Both planes chosen, Start passive (release 30 deg on tab 1),\n"
    "tab 1 visible with the passive chart,\n"
    "then tab 2 with the error chart and the running RMSE (purple, orange)",
    "ph_live_adapt.png": "Tab 3 during Start active with Adapt Kp, Ki, Kd while running ticked\n"
    "(reference 1 Hz on tab 2): cycle RMSE falling, Kp rising",
}


if __name__ == "__main__":
    fig1_1()
    fig1_2()
    fig1_3()
    fig2_1()
    fig_passive()
    fig_track()
    fig_sweep()
    fig_adapt()
    for n, t in PLACEHOLDERS.items():
        placeholder(n, t)
    print("figures written to", FIG)

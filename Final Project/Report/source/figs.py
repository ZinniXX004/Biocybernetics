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


def fig_r2_passive_damp():
    """Round 2 Trial A: damping ratio sweep, restitution rebound, and Codman preset."""
    style()
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.2))
    p = ax[0]
    curves = [
        ("r3_pas_sag_z10", BLUE, "-", 1.1, r"$\zeta=0.10$"),
        ("r3_pas_sag_z20", TEAL, "-", 1.1, r"$\zeta=0.20$"),
        ("r3_pas_sag_z40", ORANGE, "-", 1.2, r"$\zeta=0.40$"),
        ("r3_pas_sag_z76", BLACK, "-", 1.6, r"$\zeta=0.76$ (lit.)"),
        ("r3_pas_sag_z120", GREY, "--", 1.2, r"$\zeta=1.20$"),
        ("r3_pas_codman_sag", PURPLE, ":", 1.5, r"Codman ($k=2, \zeta=0.15$)"),
    ]
    for tag, col, ls, lw, lab in curves:
        d = load(tag)
        p.plot(d["t_s"], d["theta_deg"], color=col, ls=ls, lw=lw, label=lab)
    p.axhline(0.0, color=BLACK, lw=0.6)
    p.set_xlim(0, 4.5)
    p.set_xlabel("t (s)")
    p.set_ylabel(r"$\theta$ (deg)")
    p.set_title("(a) Sagittal release (30 deg, no stop)")
    p.legend(loc="upper right", fontsize=7.3, ncol=2)

    p = ax[1]
    fcurves = [
        ("r3_pas_fro_e0_z76", BLACK, "-", 1.6, r"$\zeta=0.76, e=0$ (lit.)"),
        ("r3_pas_fro_e0_z15", GREY, "--", 1.2, r"$\zeta=0.15, e=0$"),
        ("r3_pas_fro_e40", ORANGE, "-", 1.1, r"$\zeta=0.15, e=0.4$"),
        ("r3_pas_fro_e50", GREEN, "-", 1.4, r"$\zeta=0.15, e=0.5$ (demo)"),
        ("r3_pas_fro_e80", RED, "-", 1.1, r"$\zeta=0.15, e=0.8$"),
        ("r3_pas_codman_fro", PURPLE, ":", 1.5, r"Codman ($k=2, e=0.5$)"),
    ]
    for tag, col, ls, lw, lab in fcurves:
        d = load(tag)
        p.plot(d["t_s"], d["theta_deg"], color=col, ls=ls, lw=lw, label=lab)
    p.axhline(0.0, color=BLACK, lw=0.6)
    p.set_xlim(0, 2.8)
    p.set_ylim(-1.0, 31.5)
    p.set_xlabel("t (s)")
    p.set_title("(b) Frontal release (30 deg, stop at 0 deg)")
    p.legend(loc="upper right", fontsize=7.3)
    fig.tight_layout()
    save(fig, "fig2_r2_passive_damp.png")


def fig_r2_start_angle():
    """Round 2 Trial B: active start angles and PID gain transients."""
    style()
    fig, ax = plt.subplots(2, 2, figsize=(7.6, 4.8))
    p = ax[0, 0]
    ref = load("r3_start_sag_0")
    p.plot(ref["t_s"], ref["ref_deg"], "--", color=RED, lw=1.2, label="target")
    for st, col in [(-60, PURPLE), (-30, BLUE), (45, TEAL), (90, ORANGE)]:
        d = load(f"r3_start_sag_{st}")
        p.plot(d["t_s"], d["theta_deg"], color=col, lw=1.2, label=f"start {st} deg")
    p.set_xlim(0, 1.5)
    p.set_ylabel(r"$\theta$ (deg)")
    p.set_title("(a) Sagittal start angles (default gains)")
    p.legend(loc="upper right", fontsize=7.5, ncol=2)

    p = ax[0, 1]
    ref = load("r3_start_fro_0")
    p.plot(ref["t_s"], ref["ref_deg"], "--", color=RED, lw=1.2, label="target")
    for st, col in [(0, BLACK), (20, TEAL), (45, GREEN), (90, ORANGE)]:
        d = load(f"r3_start_fro_{st}")
        p.plot(d["t_s"], d["theta_deg"], color=col, lw=1.2, label=f"start {st} deg")
    p.axhline(0.0, color=GREY, lw=0.6)
    p.set_xlim(0, 1.5)
    p.set_title("(b) Frontal start angles (default gains)")
    p.legend(loc="upper right", fontsize=7.5, ncol=2)

    p = ax[1, 0]
    dref = load("r3_gain_sag_default")
    p.plot(dref["t_s"], dref["ref_deg"], "--", color=RED, lw=1.2, label="target")
    for tag, col, lab in [
        ("low", GREY, "low (2, 5, 0.05)"),
        ("kd0", ORANGE, "Kd=0 (10, 40, 0)"),
        ("default", BLUE, "default (10, 40, 0.1)"),
        ("high", PURPLE, "high Kp (30, 40, 0.1)"),
    ]:
        d = load(f"r3_gain_sag_{tag}")
        p.plot(d["t_s"], d["theta_deg"], color=col, lw=1.2, label=lab)
    p.set_xlim(0, 1.5)
    p.set_xlabel("t (s)")
    p.set_ylabel(r"$\theta$ (deg)")
    p.set_title("(c) Sagittal gains from -30 deg")
    p.legend(loc="lower right", fontsize=7.5)

    p = ax[1, 1]
    dref = load("r3_gain_fro_default")
    p.plot(dref["t_s"], dref["ref_deg"], "--", color=RED, lw=1.2, label="target")
    for tag, col, lab in [
        ("low", GREY, "low (2, 2, 0.05)"),
        ("kd0", ORANGE, "Kd=0 (15, 20, 0)"),
        ("default", GREEN, "default (10, 5, 1)"),
        ("high", PURPLE, "high Kp (30, 5, 1)"),
    ]:
        d = load(f"r3_gain_fro_{tag}")
        p.plot(d["t_s"], d["theta_deg"], color=col, lw=1.2, label=lab)
    p.axhline(0.0, color=GREY, lw=0.6)
    p.set_xlim(0, 1.5)
    p.set_xlabel("t (s)")
    p.set_title("(d) Frontal gains from +45 deg")
    p.legend(loc="upper right", fontsize=7.5)
    fig.tight_layout()
    save(fig, "fig2_r2_start_angle.png")


def fig_r2_rom():
    """Round 2 Trial C: full AAOS ROM passive releases and exact static holding torque."""
    style()
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.1))
    p = ax[0]
    for rel, col in [(-60, PURPLE), (30, TEAL), (90, BLUE), (120, GREEN), (150, ORANGE), (180, RED)]:
        d = load(f"r3_rom_sag_{rel}")
        p.plot(d["t_s"], d["theta_deg"], color=col, lw=1.2, label=f"{rel} deg")
    p.axhline(90.0, color=GREY, ls=":", lw=0.8)
    p.axhline(0.0, color=BLACK, lw=0.6)
    p.set_xlim(0, 4.0)
    p.set_xlabel("t (s)")
    p.set_ylabel(r"$\theta$ (deg)")
    p.set_title(r"(a) Sagittal AAOS ROM releases ($\zeta=0.15$)")
    p.legend(loc="upper right", fontsize=7.5, ncol=2)

    p = ax[1]
    ang = np.linspace(0, 180, 361)
    rad = np.radians(ang)
    gm = 3.7 * 9.81 * 0.660915 / 2.0
    ks, kf = 17.4001, 30.0001
    p.plot(ang, gm * np.sin(rad), "--", color=GREY, lw=1.2, label=r"gravity $mgl/2 \sin\theta$")
    p.plot(ang, gm * np.sin(rad) + ks * rad, color=BLUE, lw=1.5, label="sagittal exact (fixed)")
    p.plot(ang, gm * np.sin(rad) + kf * rad, color=GREEN, lw=1.5, label="frontal exact (fixed)")
    cl = np.minimum(rad, np.pi / 2.0)
    p.plot(ang, gm * np.sin(cl) + kf * cl, ":", color=RED, lw=1.4, label="frontal old 90 deg clamp")
    p.axvline(90.0, color=GREY, ls=":", lw=0.8)
    p.set_xlim(0, 180)
    p.set_xlabel(r"$\theta$ (deg)")
    p.set_ylabel(r"static torque $\tau_{eq}$ (N m)")
    p.set_title("(b) Static holding torque across 0 to 180 deg")
    p.legend(loc="upper left", fontsize=7.5)
    fig.tight_layout()
    save(fig, "fig2_r2_rom.png")


def fig_r2_live_edits():
    """Round 2 Trial D: deterministic 16 s live parameter edit sequence."""
    style()
    d = load("r3_live_seq")
    t = d["t_s"]
    marks = [
        (3.5, "f: 0.25->0.5/1 Hz"),
        (6.5, "A: 30/10->45/20"),
        (9.5, "Kp: 10->25"),
        (12.5, "C -> zeta=0.15"),
    ]
    fig, ax = plt.subplots(3, 1, figsize=(7.6, 5.4), sharex=True)
    ax[0].plot(t, d["ref_sag"], "--", color=RED, lw=0.9, label="sag. target")
    ax[0].plot(t, d["th_sag"], color=BLUE, lw=1.2, label="sag. realized")
    ax[0].plot(t, d["ref_fro"], ":", color=ORANGE, lw=1.0, label="fro. target")
    ax[0].plot(t, d["th_fro"], color=GREEN, lw=1.2, label="fro. realized")
    ax[0].set_ylabel(r"$\theta$ (deg)")
    ax[0].set_title("Live parameter edits during a 16 s real-time run (phase continuous)")
    ax[0].legend(loc="lower left", fontsize=7.5, ncol=4, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")

    ax[1].plot(t, d["err_sag"], color=BLUE, lw=1.0, label="sagittal e")
    ax[1].plot(t, d["err_fro"], color=GREEN, lw=1.0, label="frontal e")
    ax[1].axhline(0.75, color=GREY, ls="--", lw=0.8)
    ax[1].axhline(-0.75, color=GREY, ls="--", lw=0.8)
    ax[1].set_ylim(-6, 6)
    ax[1].set_ylabel("e (deg)")
    ax[1].legend(loc="upper right", fontsize=7.5, ncol=2)

    ax[2].plot(t, d["tau_sag"], color=BLUE, lw=1.0, label="sagittal tau")
    ax[2].plot(t, d["tau_fro"], color=GREEN, lw=1.0, label="frontal tau")
    ax[2].set_ylim(-60, 120)
    ax[2].set_xlabel("t (s)")
    ax[2].set_ylabel(r"$\tau$ (N m)")
    ax[2].legend(loc="upper right", fontsize=7.5, ncol=2)

    for tx, txt in marks:
        for a in ax:
            a.axvline(tx, color=PURPLE, ls="--", lw=0.9, alpha=0.85)
        ax[0].text(tx + 0.12, 60, txt, color=PURPLE, fontsize=7.3, va="top",
                   bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax[0].set_ylim(-58, 64)
    ax[2].set_xlim(0, 16)
    fig.tight_layout()
    save(fig, "fig2_r2_live_edits.png")


def fig_r2_lissajous():
    """Round 2 Trial E: transversal phase angle Lissajous curves for unequal f_sag and f_fro."""
    style()
    fig, ax = plt.subplots(2, 2, figsize=(7.4, 5.2), sharex=True, sharey=True)
    specs = [
        ("r3_liss_10", ax[0, 0], r"$f_{sag}=0.25$, $f_{fro}=0.10$ Hz (5:2)"),
        ("r3_liss_25", ax[0, 1], r"$f_{sag}=0.25$, $f_{fro}=0.25$ Hz (1:1 ellipse)"),
        ("r3_liss_50", ax[1, 0], r"$f_{sag}=0.25$, $f_{fro}=0.50$ Hz (1:2)"),
        ("r3_liss_100", ax[1, 1], r"$f_{sag}=0.25$, $f_{fro}=1.00$ Hz (1:4)"),
    ]
    for tag, p, title in specs:
        d = load(tag)
        p.plot(d["ref_fro"], d["ref_sag"], "--", color=RED, lw=1.0, label="target")
        p.plot(d["th_fro"], d["th_sag"], color=BLUE, lw=1.1, alpha=0.9, label="realized")
        p.set_title(title)
        p.set_xlim(-1, 21)
        p.set_ylim(-33, 33)
        p.legend(loc="center right" if tag in ("r3_liss_50", "r3_liss_100") else "upper right",
                 fontsize=7.5, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")
    ax[1, 0].set_xlabel(r"abduction $\theta_{fro}$ (deg)")
    ax[1, 1].set_xlabel(r"abduction $\theta_{fro}$ (deg)")
    ax[0, 0].set_ylabel(r"flexion $\theta_{sag}$ (deg)")
    ax[1, 0].set_ylabel(r"flexion $\theta_{sag}$ (deg)")
    fig.tight_layout()
    save(fig, "fig2_r2_lissajous.png")


def _load_r3c_summary():
    rows = {}
    with open(DATA / "r3c_lissajous_summary.csv", encoding="utf-8") as h:
        hdr = h.readline().strip().split(",")
        for line in h:
            parts = line.strip().split(",")
            if len(parts) == len(hdr):
                r = dict(zip(hdr, parts))
                rows[r["tag"]] = r
    return rows


def fig_r2c_lissajous_grid():
    """Round 2c (ISS-179): 3x3 harmonic Lissajous grid in centered symmetric mode (maximally closed)."""
    style()
    meta = _load_r3c_summary()
    specs = [
        ("r3c_h_1_1", r"1:1 (0.25:0.25 Hz, $\phi=90^\circ$)"),
        ("r3c_h_2_1", r"2:1 (0.50:0.25 Hz, $\phi=90^\circ$)"),
        ("r3c_h_3_2", r"3:2 (0.30:0.20 Hz, $\phi=0^\circ$)"),
        ("r3c_h_4_3", r"4:3 (0.20:0.15 Hz, $\phi=90^\circ$)"),
        ("r3c_h_5_3", r"5:3 (0.25:0.15 Hz, $\phi=90^\circ$)"),
        ("r3c_h_5_4", r"5:4 (0.25:0.20 Hz, $\phi=0^\circ$)"),
        ("r3c_h_6_5", r"6:5 (0.30:0.25 Hz, $\phi=90^\circ$)"),
        ("r3c_h_8_5", r"8:5 (0.40:0.25 Hz, $\phi=90^\circ$)"),
        ("r3c_h_9_8", r"9:8 (0.45:0.40 Hz, $\phi=0^\circ$)"),
    ]
    fig, axes = plt.subplots(3, 3, figsize=(7.6, 6.9), sharex=True, sharey=True)
    for ax, (tag, ttl) in zip(axes.flat, specs):
        d = load(tag)
        r = meta[tag]
        ax.axhline(0.0, color=GREY, lw=0.65, zorder=1)
        ax.axvline(0.0, color=GREY, lw=0.65, zorder=1)
        ax.axvline(-4.5, color=ORANGE, ls=":", lw=0.85, zorder=1)
        ax.plot(d["ref_fro"], d["ref_sag"], "--", color=RED, lw=0.85, alpha=0.82, label="target", zorder=2)
        ax.plot(d["th_fro"], d["th_sag"], color=BLUE, lw=0.95, alpha=0.92, label="realized", zorder=3)
        ax.set_xlim(-4.8, 4.8)
        ax.set_ylim(-39, 34)
        ax.set_title(ttl, fontsize=8.0)
        rs = float(r["rmse_sag"])
        rf = float(r["rmse_fro"])
        ax.text(
            0.50, 0.02, f"RMSE {rs:.2f} / {rf:.2f} deg",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=6.7,
            color="#333333", bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88),
        )
    axes[0, 0].legend(loc="upper right", fontsize=7.0, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")
    for c in range(3):
        axes[2, c].set_xlabel(r"abduction $\theta_{fro}$ (deg)")
    for row in range(3):
        axes[row, 0].set_ylabel(r"flexion $\theta_{sag}$ (deg)")
    fig.suptitle(r"Centered symmetric harmonic Lissajous figures ($A_{sag}=30^\circ$, $A_{fro}=4^\circ$, stop $-4.5^\circ$)",
                 fontsize=9.5, y=0.992)
    fig.tight_layout(rect=[0, 0, 1, 0.972])
    save(fig, "fig2_r2c_lissajous_grid.png")


def fig_r2c_lissajous_sweep():
    """Round 2c (ISS-179): 2x4 sagittal frequency sweep (0.25..1.00 Hz) at fixed f_fro=0.25 Hz, closed vs open."""
    style()
    meta = _load_r3c_summary()
    freqs = [
        (25, "0.25 Hz (1:1)", r"$\phi=90^\circ$", r"$\phi=0^\circ$"),
        (50, "0.50 Hz (2:1)", r"$\phi=90^\circ$", r"$\phi=45^\circ$"),
        (75, "0.75 Hz (3:1)", r"$\phi=90^\circ$", r"$\phi=0^\circ$"),
        (100, "1.00 Hz (4:1)", r"$\phi=90^\circ$", r"$\phi=22.5^\circ$"),
    ]
    fig, axes = plt.subplots(2, 4, figsize=(7.8, 4.5), sharex=True, sharey=True)
    for col, (ftag, flab, ph_c, ph_o) in enumerate(freqs):
        for row, (ptag, plab, ph_txt) in enumerate([
            ("sw90", "Closed loop", ph_c),
            ("sw0", "Open curve", ph_o),
        ]):
            tag = f"r3c_{ptag}_{ftag}"
            ax = axes[row, col]
            d = load(tag)
            r = meta[tag]
            ax.axhline(0.0, color=GREY, lw=0.6, zorder=1)
            ax.axvline(0.0, color=GREY, lw=0.6, zorder=1)
            ax.axvline(-4.5, color=ORANGE, ls=":", lw=0.8, zorder=1)
            ax.plot(d["ref_fro"], d["ref_sag"], "--", color=RED, lw=0.9, alpha=0.84, label="target", zorder=2)
            ax.plot(d["th_fro"], d["th_sag"], color=BLUE, lw=1.05, alpha=0.93, label="realized", zorder=3)
            ax.set_xlim(-4.8, 4.8)
            ax.set_ylim(-39, 34)
            if row == 0:
                ax.set_title(f"$f_{{sag}}$ = {flab}", fontsize=8.2)
            rs = float(r["rmse_sag"])
            rf = float(r["rmse_fro"])
            ax.text(
                0.50, 0.02, f"{ph_txt} | {rs:.2f}/{rf:.2f}",
                transform=ax.transAxes, ha="center", va="bottom", fontsize=6.5,
                color="#333333", bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.88),
            )
            if col == 0:
                ax.set_ylabel(f"{plab}\n" + r"$\theta_{sag}$ (deg)", fontsize=8.0)
            if row == 1:
                ax.set_xlabel(r"$\theta_{fro}$ (deg)")
    axes[0, 0].legend(loc="upper right", fontsize=6.8, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")
    fig.suptitle(r"Sagittal frequency sweep ($f_{sag}=0.25, 0.50, 0.75, 1.00$ Hz, fixed $f_{fro}=0.25$ Hz): closed vs degenerate open phase",
                 fontsize=9.2, y=0.992)
    fig.tight_layout(rect=[0, 0, 1, 0.962])
    save(fig, "fig2_r2c_lissajous_sweep.png")


def fig_r2c_lissajous_modes():
    """Round 2c (ISS-179): 2x3 comparison of Centered symmetric (-4..+4 deg) vs Shifted 1-cos (0..20 deg)."""
    style()
    meta = _load_r3c_summary()
    cols = [("1_1", "1:1 (0.25 : 0.25 Hz)"), ("2_1", "2:1 (0.50 : 0.25 Hz)"), ("1_2", "1:2 (0.25 : 0.50 Hz)")]
    fig, axes = plt.subplots(2, 3, figsize=(7.6, 4.6), sharey=True)
    for c, (rtag, ttl) in enumerate(cols):
        # Row 0: centered symmetric
        ax = axes[0, c]
        tag = f"r3c_sym_{rtag}"
        d = load(tag)
        r = meta[tag]
        ax.axhline(0.0, color=GREY, lw=0.65, zorder=1)
        ax.axvline(0.0, color=GREY, lw=0.65, zorder=1)
        ax.axvline(-4.5, color=ORANGE, ls=":", lw=0.85, zorder=1)
        ax.plot(d["ref_fro"], d["ref_sag"], "--", color=RED, lw=0.95, alpha=0.85, label="target", zorder=2)
        ax.plot(d["th_fro"], d["th_sag"], color=BLUE, lw=1.1, alpha=0.92, label="realized", zorder=3)
        ax.set_xlim(-4.8, 4.8)
        ax.set_ylim(-35, 35)
        ax.set_title(ttl, fontsize=8.4)
        ax.text(
            0.97, 0.04, f"RMSE {float(r['rmse_sag']):.2f}/{float(r['rmse_fro']):.2f} deg",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=6.8,
            color="#333333", bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82),
        )
        # Row 1: shifted 1-cos (ISS-116)
        ax2 = axes[1, c]
        tag2 = f"r3c_shf_{rtag}"
        d2 = load(tag2)
        r2 = meta[tag2]
        ax2.axhline(0.0, color=GREY, lw=0.65, zorder=1)
        ax2.axvline(0.0, color=ORANGE, ls=":", lw=0.85, zorder=1)
        ax2.axvline(10.0, color=GREY, ls="--", lw=0.6, alpha=0.6, zorder=1)
        ax2.plot(d2["ref_fro"], d2["ref_sag"], "--", color=RED, lw=0.95, alpha=0.85, label="target", zorder=2)
        ax2.plot(d2["th_fro"], d2["th_sag"], color=GREEN, lw=1.1, alpha=0.92, label="realized", zorder=3)
        ax2.set_xlim(-1.5, 21.5)
        ax2.set_ylim(-35, 35)
        ax2.set_xlabel(r"abduction $\theta_{fro}$ (deg)")
        ax2.text(
            0.97, 0.04, f"RMSE {float(r2['rmse_sag']):.2f}/{float(r2['rmse_fro']):.2f} deg",
            transform=ax2.transAxes, ha="right", va="bottom", fontsize=6.8,
            color="#333333", bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82),
        )
    axes[0, 0].set_ylabel("Centered sym. [-4, +4]\n" + r"$\theta_{sag}$ (deg)", fontsize=8.0)
    axes[1, 0].set_ylabel("Shifted 1-cos [0, 20]\n" + r"$\theta_{sag}$ (deg)", fontsize=8.0)
    axes[0, 0].legend(loc="upper right", fontsize=6.9, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")
    axes[1, 0].legend(loc="upper right", fontsize=6.9, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")
    fig.suptitle("Centered symmetric mode (origin at 0, 0) vs shifted 1-cos mode (offset +10 deg, ISS-116)",
                 fontsize=9.3, y=0.992)
    fig.tight_layout(rect=[0, 0, 1, 0.962])
    save(fig, "fig2_r2c_lissajous_modes.png")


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


def fig_r2d_unstopped_ck():
    """Round 2d (ISS-190): Unstopped passive frontal clearance governed purely by C and k."""
    style()
    fig, axes = plt.subplots(1, 3, figsize=(8.2, 2.95))

    # Panel (a): zeta sweep (incl. C=0, k=0) at release 30 deg, no body stop
    ax = axes[0]
    ax.axhspan(-34, -4.5, color=RED, alpha=0.09, zorder=0)
    ax.axhline(-4.5, color=RED, ls="--", lw=1.0, label="trunk (-4.5 deg)")
    ax.axhline(0.0, color=GREY, ls=":", lw=0.8)
    z_specs = [
        ("r3d_ck0", RED, "C=0, k=0 (-30.0 deg)"),
        ("r3d_z_015", ORANGE, r"$\zeta=0.15$ (C=1.43)"),
        ("r3d_z_050", PURPLE, r"$\zeta=0.50$ (C=4.76)"),
        ("r3d_z_076", BLUE, r"$\zeta=0.76$ (Lit., 7.23)"),
        ("r3d_z_100", GREEN, r"$\zeta=1.00$ (Crit., 9.51)"),
    ]
    for tag, col, lbl in z_specs:
        d = load(tag)
        ls = "-." if tag == "r3d_ck0" else "-"
        ax.plot(d["t_s"], d["th_deg"], color=col, ls=ls, lw=1.2, label=lbl)
    ax.set_xlim(0, 1.8)
    ax.set_ylim(-33, 33)
    ax.set_xlabel("t (s)")
    ax.set_ylabel(r"abduction $\theta_{fro}$ (deg)")
    ax.set_title("(a) Vary C (and C=0, k=0)", fontsize=8.5)
    ax.legend(loc="upper right", fontsize=5.8, frameon=True, facecolor="white", framealpha=0.92, edgecolor="none")

    # Panel (b): k sweep at fixed C = 7.23 N m s/rad, release 30 deg, no body stop
    ax = axes[1]
    ax.axhspan(-8, -4.5, color=RED, alpha=0.09, zorder=0)
    ax.axhline(-4.5, color=RED, ls="--", lw=1.0, label="trunk (-4.5 deg)")
    ax.axhline(0.0, color=GREY, ls=":", lw=0.8)
    k_specs = [
        ("r3d_k_10", GREEN, r"k=10 ($\zeta=1.05$)"),
        ("r3d_k_30", BLUE, r"k=30 ($\zeta=0.76$)"),
        ("r3d_k_50", PURPLE, r"k=50 ($\zeta=0.63$)"),
        ("r3d_k_80", ORANGE, r"k=80 ($\zeta=0.51$)"),
    ]
    for tag, col, lbl in k_specs:
        d = load(tag)
        ax.plot(d["t_s"], d["th_deg"], color=col, lw=1.25, label=lbl)
    ax.set_xlim(0, 1.8)
    ax.set_ylim(-7.5, 32)
    ax.set_xlabel("t (s)")
    ax.set_title("(b) Vary k (C = 7.23 fixed)", fontsize=8.5)
    ax.legend(loc="upper right", fontsize=6.4, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

    # Panel (c): (k, C) clearance design map without body stop
    ax = axes[2]
    b = load("r3d_boundary")
    kv = b["k_Nm_rad"]
    ax.fill_between(kv, 0.0, b["C_min_30"], color=RED, alpha=0.11, label="penetrates at 30 deg")
    ax.fill_between(kv, b["C_min_180"], b["C_crit"], color=BLUE, alpha=0.10, label="clear 30..180 deg")
    ax.fill_between(kv, b["C_crit"], 21.0, color=GREEN, alpha=0.10, label=r"$\theta\geq 0^\circ$ ($\zeta\geq 1$)")
    ax.plot(kv, b["C_min_30"], color=ORANGE, ls="--", lw=1.1, label="min C (30 deg)")
    ax.plot(kv, b["C_min_180"], color=BLUE, lw=1.2, label="min C (180 deg)")
    ax.plot(kv, b["C_crit"], color=GREEN, lw=1.2, label=r"$C_{crit}$ ($\zeta=1$)")
    ax.scatter([30.0, 30.0, 30.0, 80.0], [7.2298, 9.5129, 1.4269, 7.2298],
               c=[BLUE, GREEN, ORANGE, RED], s=26, zorder=5, edgecolors="white", linewidths=0.5)
    ax.annotate("Lit.", (30.0, 7.23), xytext=(36, 6.0), fontsize=6.8, color=BLUE, fontweight="bold")
    ax.annotate("Crit.", (30.0, 9.51), xytext=(36, 9.1), fontsize=6.8, color=GREEN, fontweight="bold")
    ax.annotate("Low", (30.0, 1.43), xytext=(36, 1.1), fontsize=6.8, color=ORANGE, fontweight="bold")
    ax.annotate("k=80", (80.0, 7.23), xytext=(84, 5.5), fontsize=6.8, color=RED, fontweight="bold")
    ax.set_xlim(2, 122)
    ax.set_ylim(0, 20.5)
    ax.set_xlabel("stiffness k (N m/rad)")
    ax.set_ylabel("damping C (N m s/rad)")
    ax.set_title("(c) Stop-free (k, C) safe map", fontsize=8.5)
    ax.legend(loc="upper left", fontsize=5.5, frameon=True, facecolor="white", framealpha=0.92, edgecolor="none")

    fig.suptitle("Unstopped passive frontal clearance governed purely by damping C and stiffness k (ISS-190)",
                 fontsize=9.2, y=0.97)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "fig2_r2d_unstopped_ck.png")


def fig_r2d_liss_fro_sweep():
    """Round 2d (ISS-190): Frontal-frequency Lissajous sweep (f_sag = 0.25 Hz fixed,
    f_fro = 0.25, 0.50, 0.75, 1.00 Hz) comparing Phase front. = 0 deg vs 90 deg."""
    style()
    fig, axes = plt.subplots(2, 4, figsize=(8.2, 4.35), sharex=True, sharey=True)
    rows = [
        (0, [
            ("r3d_fsw0_25", "1:1 (0.25 Hz) OPEN"),
            ("r3d_fsw0_50", "1:2 (0.50 Hz) CLOSED"),
            ("r3d_fsw0_75", "1:3 (0.75 Hz) OPEN"),
            ("r3d_fsw0_100", "1:4 (1.00 Hz) CLOSED"),
        ], r"Phase front. = 0 deg"),
        (1, [
            ("r3d_fsw90_25", "1:1 (0.25 Hz) CLOSED"),
            ("r3d_fsw90_50", "1:2 (0.50 Hz) OPEN"),
            ("r3d_fsw90_75", "1:3 (0.75 Hz) CLOSED"),
            ("r3d_fsw90_100", "1:4 (1.00 Hz) OPEN"),
        ], r"Phase front. = 90 deg"),
    ]
    for r_idx, specs, row_lbl in rows:
        for c_idx, (tag, title) in enumerate(specs):
            ax = axes[r_idx, c_idx]
            d = load(tag)
            is_closed = "CLOSED" in title
            ax.axhline(0.0, color=GREY, ls=":", lw=0.7)
            ax.axvline(0.0, color=GREY, ls=":", lw=0.7)
            ax.axvline(-4.5, color=RED, ls="--", lw=0.7, alpha=0.55)
            ax.plot(d["ref_fro"], d["ref_sag"], color=GREY, ls="--", lw=0.85, label="target")
            ax.plot(d["th_fro"], d["th_sag"], color=BLUE if is_closed else ORANGE, lw=1.15, label="realized")
            ax.set_xlim(-4.8, 4.8)
            ax.set_ylim(-34, 34)
            ax.set_title(title, fontsize=7.6, color=BLUE if is_closed else "#9A4A00",
                         fontweight="bold" if is_closed else "normal")
            if r_idx == 1:
                ax.set_xlabel(r"$\theta_{fro}$ (deg)", fontsize=7.6)
            if c_idx == 0:
                ax.set_ylabel(row_lbl + "\n" + r"$\theta_{sag}$ (deg)", fontsize=7.6)
            if r_idx == 0 and c_idx == 0:
                ax.legend(loc="upper left", fontsize=6.0, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")
    fig.suptitle(r"Frontal-frequency Lissajous sweep ($f_{sag}=0.25$ Hz fixed, $A_{sag}=30^\circ$, $A_{fro}=4^\circ$, no stop)",
                 fontsize=9.0, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "fig2_r2d_liss_fro_sweep.png")


def fig_r3_exp_k2_sweep():
    """Round 3 (ISS-192/193): 2x2 analysis of k2 in exponential passive frontal resistance
    tau_pas = -C*omega + k1*exp(-k2*(theta - theta_lim)) for 90 deg drop."""
    style()
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 5.4))
    k2_list = [(5, "#1f77b4"), (10, "#2ca02c"), (20, "#ff7f0e"), (45, "#9467bd"), (60, "#d62728")]

    # (a) Angle response vs time at C = 3.5 (smooth literature-like regime)
    ax = axes[0, 0]
    ax.axhline(-10.5, color=RED, ls="--", lw=0.9, label="3D trunk (-10.5 deg)")
    ax.axhline(0.0, color=GREY, ls=":", lw=0.7)
    for k2, col in k2_list:
        d = load(f"r3e_exp_c35_k{k2}")
        ax.plot(d["t_s"], d["th_deg"], color=col, lw=1.25, label=f"k2 = {k2} 1/rad")
    ax.set_xlim(0, 3.0)
    ax.set_ylim(-14, 94)
    ax.set_xlabel("t (s)")
    ax.set_ylabel(r"abduction $\theta_{fro}$ (deg)")
    ax.set_title("(a) 90 deg drop angle (C = 3.5, k1 = 10, lim = -5 deg)", fontsize=8.0)
    ax.legend(loc="upper right", fontsize=6.0, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

    # (b) Passive joint torque vs time: C = 3.5 (solid) vs C = 2.0 (dashed) for k2 = 5, 20, 60
    ax = axes[0, 1]
    ax.axhline(0.0, color=GREY, ls=":", lw=0.7)
    for k2, col in [(5, "#1f77b4"), (20, "#ff7f0e"), (60, "#d62728")]:
        d35 = load(f"r3e_exp_c35_k{k2}")
        d20 = load(f"r3e_exp_c20_k{k2}")
        ax.plot(d35["t_s"], d35["tau_pas"], color=col, lw=1.3, label=f"C=3.5, k2={k2}")
        ax.plot(d20["t_s"], d20["tau_pas"], color=col, ls="--", lw=1.05, alpha=0.85, label=f"C=2.0, k2={k2}")
    ax.set_xlim(0, 2.5)
    ax.set_ylim(-6, 82)
    ax.set_xlabel("t (s)")
    ax.set_ylabel(r"passive torque $\tau_{pas}$ (N m)")
    ax.set_title("(b) Passive joint torque rise & decay (C=3.5 solid, C=2.0 dashed)", fontsize=8.0)
    ax.legend(loc="upper right", ncol=2, fontsize=5.7, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

    # (c) Static exponential torque curve vs gravity moment (equilibrium intersection)
    ax = axes[1, 0]
    th_deg = np.linspace(-8.5, 22.0, 400)
    th_rad = np.radians(th_deg)
    g_mom = 3.7 * 9.81 * 0.660915 / 2.0
    ax.plot(th_deg, g_mom * np.sin(th_rad), color="black", lw=1.6, ls="-.", label=r"gravity $mgl/2 \sin\theta$")
    for k2, col in k2_list:
        texp = 10.0 * np.exp(np.clip(-k2 * (th_rad - np.radians(-5.0)), -40, 40))
        ax.plot(th_deg, texp, color=col, lw=1.2, label=f"k2 = {k2} 1/rad")
    ax.axvline(-5.0, color=GREY, ls="--", lw=0.8, label=r"$\theta_{lim}=-5^\circ$")
    ax.set_xlim(-8, 20)
    ax.set_ylim(-2, 22)
    ax.set_xlabel(r"abduction $\theta_{fro}$ (deg)")
    ax.set_ylabel("static moment (N m)")
    ax.set_title(r"(c) Static barrier $k_1 e^{-k_2(\theta-\theta_{lim})}$ vs gravity", fontsize=8.0)
    ax.legend(loc="upper right", fontsize=5.7, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

    # (d) Summary metrics vs k2 (min angle, equilibrium angle, and peak torque)
    ax = axes[1, 1]
    rows = []
    with (DATA / "r3e_k2_summary.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append(r)
    c35 = [r for r in rows if r["regime"] == "C35"]
    c20 = [r for r in rows if r["regime"] == "C20"]
    k2v = [float(r["k2_invrad"]) for r in c35]
    eq35 = [float(r["end_deg"]) for r in c35]
    min35 = [float(r["min_deg"]) for r in c35]
    min20 = [float(r["min_deg"]) for r in c20]
    pk35 = [float(r["peak_tau_Nm"]) for r in c35]
    pk20 = [float(r["peak_tau_Nm"]) for r in c20]
    l1, = ax.plot(k2v, eq35, "o-", color=GREEN, lw=1.25, ms=3.5, label=r"rest $\theta_{eq}$ (deg)")
    l2, = ax.plot(k2v, min35, "s-", color=BLUE, lw=1.25, ms=3.5, label=r"$\theta_{min}$ (C=3.5)")
    l3, = ax.plot(k2v, min20, "^--", color=ORANGE, lw=1.1, ms=3.5, label=r"$\theta_{min}$ (C=2.0)")
    ax.axhline(-10.5, color=RED, ls=":", lw=0.8)
    ax.set_xlabel(r"exponential rate $k_2$ (1/rad)")
    ax.set_ylabel("angle (deg)")
    ax.set_ylim(-12, 18)
    ax2 = ax.twinx()
    l4, = ax2.plot(k2v, pk35, "d-", color=PURPLE, lw=1.2, ms=3.5, label=r"peak $\tau_{pas}$ (C=3.5)")
    l5, = ax2.plot(k2v, pk20, "v--", color=RED, lw=1.2, ms=3.5, label=r"peak $\tau_{pas}$ (C=2.0)")
    ax2.set_ylabel(r"peak $\tau_{pas}$ (N m)", color=RED)
    ax2.tick_params(axis="y", colors=RED, labelsize=7.5)
    ax2.set_ylim(0, 96)
    ax.set_title("(d) Sensitivity of rest angle, min angle & peak torque to k2", fontsize=8.0)
    lines_all = [l1, l2, l3, l4, l5]
    ax.legend(lines_all, [x.get_label() for x in lines_all], loc="upper center",
              bbox_to_anchor=(0.50, 0.99), ncol=2,
              fontsize=5.4, frameon=True, facecolor="white", framealpha=0.92, edgecolor="none")

    fig.suptitle(r"Analysis of exponential stiffness rate $k_2$ in passive frontal drop from $90^\circ$ (ISS-192/193)",
                 fontsize=9.2, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "fig2_r3_exp_k2_sweep.png")


def fig_r3_passive_compare():
    """Round 3 (ISS-192/193): Direct comparison of passive frontal 90 deg drop angle and
    passive joint torque across linear literature, exponential C=3.5, exponential C=2.0, and C=k=0."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.15))
    specs = [
        ("r3e_pas_lit90", BLUE, "-", "Linear lit. (k=30, C=7.23)"),
        ("r3e_exp_c35_k20", GREEN, "-", "Exp. smooth (C=3.5, k2=20)"),
        ("r3e_exp_c20_k20", ORANGE, "--", "Exp. underdamped (C=2.0, k2=20)"),
        ("r3e_pas_ck0_90", RED, "-.", "Undamped gravity (C=0, k=0)"),
    ]
    ax = axes[0]
    ax.axhspan(-95, -10.5, color=RED, alpha=0.07, zorder=0)
    ax.axhline(-10.5, color=RED, ls="--", lw=0.9, label="3D trunk (-10.5 deg)")
    ax.axhline(0.0, color=GREY, ls=":", lw=0.7)
    for tag, col, ls, lbl in specs:
        d = load(tag)
        ax.plot(d["t_s"], d["th_deg"], color=col, ls=ls, lw=1.25, label=lbl)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(-95, 95)
    ax.set_xlabel("t (s)")
    ax.set_ylabel(r"abduction $\theta_{fro}$ (deg)")
    ax.set_title("(a) Joint angle after 90 deg passive release", fontsize=8.4)
    ax.legend(loc="lower right", fontsize=6.0, frameon=True, facecolor="white", framealpha=0.92, edgecolor="none")

    ax = axes[1]
    ax.axhline(0.0, color=GREY, ls=":", lw=0.7)
    for tag, col, ls, lbl in specs:
        d = load(tag)
        ax.plot(d["t_s"], d["tau_pas"], color=col, ls=ls, lw=1.25, label=lbl)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(-52, 30)
    ax.set_xlabel("t (s)")
    ax.set_ylabel(r"passive joint torque $\tau_{pas}$ (N m)")
    ax.set_title(r"(b) Passive joint torque $\tau_{pas}(t)$", fontsize=8.4)
    ax.legend(loc="lower right", fontsize=6.0, frameon=True, facecolor="white", framealpha=0.92, edgecolor="none")

    fig.suptitle(r"Passive frontal $90^\circ$ release: exponential barrier vs linear literature and zero-resistance collision",
                 fontsize=9.0, y=0.97)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "fig2_r3_passive_compare.png")


def fig_r3_wide_lissajous():
    """Round 3 (ISS-192/193): Wide centered active Lissajous gallery (A_fro = 10 deg, A_sag = 30 deg)
    with every run starting strictly from (0, 0) and clearing the -10.5 deg 3D trunk boundary."""
    style()
    fig, axes = plt.subplots(2, 3, figsize=(8.2, 4.8), sharex=True, sharey=True)
    specs = [
        ("r3e_wliss_1_1_90", "1:1 (ph = 90 deg, ellipse)"),
        ("r3e_wliss_2_1_90", "2:1 (ph = 90 deg, figure-8)"),
        ("r3e_wliss_1_2_0",  "1:2 (ph = 0 deg, bow-tie)"),
        ("r3e_wliss_3_2_0",  "3:2 (ph = 0 deg, pretzel)"),
        ("r3e_wliss_1_3_90", "1:3 (ph = 90 deg, 3-lobe)"),
        ("r3e_wliss_1_4_0",  "1:4 (ph = 0 deg, 4-lobe)"),
    ]
    for idx, (tag, title) in enumerate(specs):
        ax = axes[idx // 3, idx % 3]
        d = load(tag)
        ax.axhline(0.0, color=GREY, ls=":", lw=0.7)
        ax.axvline(0.0, color=GREY, ls=":", lw=0.7)
        ax.axvline(-10.5, color=RED, ls="--", lw=0.8, alpha=0.65, label="3D trunk (-10.5 deg)")
        ax.plot(d["ref_fro"], d["ref_sag"], color=GREY, ls="--", lw=0.85, label="target")
        ax.plot(d["th_fro"], d["th_sag"], color=BLUE, lw=1.15, label="realized (from 0,0)")
        ax.scatter([0.0], [0.0], color=ORANGE, s=34, zorder=6, edgecolors="black", linewidths=0.5, label="start (0, 0)")
        ax.set_xlim(-11.4, 11.4)
        ax.set_ylim(-34, 34)
        ax.set_title(title, fontsize=7.8, fontweight="bold", color=BLUE)
        if idx // 3 == 1:
            ax.set_xlabel(r"abduction $\theta_{fro}$ (deg)", fontsize=7.8)
        if idx % 3 == 0:
            ax.set_ylabel(r"flexion $\theta_{sag}$ (deg)", fontsize=7.8)
        if idx == 0:
            ax.legend(loc="lower right", fontsize=5.5, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")
    fig.suptitle(r"Wide centered active tracking ($A_{fro}=10^\circ$, $A_{sag}=30^\circ$, 3D rest offset $+6^\circ$) starting strictly at $(0,0)$",
                 fontsize=9.0, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "fig2_r3_wide_lissajous.png")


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
    if (DATA / "r3_live_seq.csv").exists():
        fig_r2_passive_damp()
        fig_r2_start_angle()
        fig_r2_rom()
        fig_r2_live_edits()
        fig_r2_lissajous()
    if (DATA / "r3c_lissajous_summary.csv").exists():
        fig_r2c_lissajous_grid()
        fig_r2c_lissajous_sweep()
        fig_r2c_lissajous_modes()
    if (DATA / "r3d_unstopped_summary.csv").exists():
        fig_r2d_unstopped_ck()
    if (DATA / "r3d_liss_fro_summary.csv").exists():
        fig_r2d_liss_fro_sweep()
    if (DATA / "r3e_k2_summary.csv").exists():
        fig_r3_exp_k2_sweep()
        fig_r3_passive_compare()
    if (DATA / "r3e_wide_liss_summary.csv").exists():
        fig_r3_wide_lissajous()
    for n, t in PLACEHOLDERS.items():
        placeholder(n, t)
    print("figures written to", FIG)

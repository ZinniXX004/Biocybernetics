"""Generate round-2 300-DPI Okabe-Ito figures for Assignment 3 report.

Reads CSV files written by trial_a3.dpr (compiled against unmodified
Program/ZNModel.pas) in Report/source/data/ and saves five figures into
Report/source/fig/:
  - fig2_r2_bode_margins.png     (Figure 2.14)
  - fig2_r2_ku_bracket.png       (Figure 2.15)
  - fig2_r2_dt_sweep.png         (Figure 2.16)
  - fig2_r2_theta_sweep.png      (Figure 2.17)
  - fig2_r2_tuning_compare.png   (Figure 2.18)
"""

from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent
DATA = SOURCE / "data"
FIG = SOURCE / "fig"

# Okabe-Ito colorblind-safe palette matching figs.py
PAL = {
    "blue": "#0072B2",
    "vermillion": "#D55E00",
    "green": "#009E73",
    "orange": "#E69F00",
    "sky": "#56B4E9",
    "purple": "#CC79A7",
    "ink": "#0b0b0b",
    "ink2": "#52514e",
    "grid": "#e4e3df",
    "grey": "#7f7f7f",
}


def apply_style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 9.5,
        "axes.titlesize": 10.0,
        "axes.labelsize": 9.5,
        "legend.fontsize": 7.8,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "lines.linewidth": 1.55,
        "figure.facecolor": "#ffffff",
        "axes.facecolor": "#ffffff",
        "savefig.facecolor": "#ffffff",
        "text.color": PAL["ink"],
        "axes.labelcolor": PAL["ink"],
        "axes.edgecolor": PAL["ink2"],
        "xtick.color": PAL["ink2"],
        "ytick.color": PAL["ink2"],
        "axes.grid": True,
        "grid.color": PAL["grid"],
        "grid.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": True,
        "legend.facecolor": "#ffffff",
        "legend.edgecolor": "#dcdbd6",
        "legend.framealpha": 0.9,
    })


def load_rows(filename):
    with open(DATA / filename, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_cols(filename):
    rows = load_rows(filename)
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def save_fig(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    out = FIG / name
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {out.name}")


def plant_tf(plant, w):
    s = 1j * w
    if plant == 1:
        return 1.0 / (s**2 + 0.5 * s + 1.0)
    return (2.0 * s + 1.0) / (s**2 + 1.5 * s + 1.0)


def fig_bode_margins():
    """Figure 2.14: Open-loop Bode plots and phase margins (P1 vs P2, theta=0.1 s)."""
    apply_style()
    w = np.logspace(-1, 2, 4000)
    s = 1j * w
    base = load_rows("r2_baseline.csv")
    gains = {}
    for r in base:
        if r["method"] == "M2":
            gains[(int(r["plant"]), r["controller"])] = (
                float(r["Kp"]), float(r["Ki"]), float(r["Kd"]),
                float(r["w_gc"]), float(r["PM_deg"]),
            )

    fig, axs = plt.subplots(2, 2, figsize=(7.3, 5.2), sharex="col")
    for col, plant in enumerate((1, 2)):
        amag, aph = axs[0, col], axs[1, col]
        G0 = plant_tf(plant, w)
        Gth = G0 * np.exp(-s * 0.1)

        # Bare plant without & with dead time
        amag.semilogx(w, 20 * np.log10(np.abs(G0)), color=PAL["grey"], ls=":", lw=1.2,
                      label=r"$G(j\omega)$, $\theta=0$")
        ph0 = np.degrees(np.unwrap(np.angle(G0)))
        aph.semilogx(w, ph0, color=PAL["grey"], ls=":", lw=1.2)

        phth = np.degrees(np.unwrap(np.angle(G0)) - 0.1 * w)
        aph.semilogx(w, phth, color=PAL["blue"], ls="--", lw=1.2,
                     label=r"$G(j\omega)e^{-0.1j\omega}$")

        # ZN Method 2 controllers
        specs = [
            ("P", PAL["orange"], "-"),
            ("PI", PAL["sky"], "-"),
            ("PID", PAL["green"], "-"),
        ]
        for ctrl, color, ls in specs:
            Kp, Ki, Kd, wgc, pm = gains[(plant, ctrl)]
            C = Kp + (Ki / s if Ki > 0 else 0.0) + Kd * s
            L = C * Gth
            mag_db = 20 * np.log10(np.abs(L))
            ph_c = np.arctan2(np.imag(C), np.real(C))
            ph_l = np.degrees(ph_c + np.unwrap(np.angle(G0)) - 0.1 * w)
            tag = f"M2 {ctrl} (PM = {pm:.1f} deg)"
            amag.semilogx(w, mag_db, color=color, ls=ls, lw=1.8 if ctrl == "PID" else 1.4,
                          label=tag)
            aph.semilogx(w, ph_l, color=color, ls=ls, lw=1.8 if ctrl == "PID" else 1.4,
                         label=f"M2 {ctrl}")
            if wgc > 0:
                amag.plot(wgc, 0.0, "o", color=color, ms=4.2, zorder=5)
                aph.plot(wgc, -180.0 + pm, "o", color=color, ms=4.2, zorder=5)
                aph.plot([wgc, wgc], [-180.0, -180.0 + pm], color=color, lw=1.1, ls="-")

        # High-frequency asymptote for Plant 2 M2 PID: 2*Kd
        if plant == 2:
            kd2 = gains[(2, "PID")][2]
            asym_db = 20 * np.log10(2.0 * kd2)
            amag.axhline(asym_db, color=PAL["purple"], ls="-.", lw=1.0,
                         label=f"HF floor $2K_d$ = {2*kd2:.3f} ({asym_db:.1f} dB)")
            wu = 16.3216
        else:
            wu = 2.4293

        amag.axhline(0.0, color=PAL["ink"], ls="--", lw=0.8)
        aph.axhline(-180.0, color=PAL["vermillion"], ls="--", lw=0.9, label=r"$-180^\circ$")
        aph.axvline(wu, color=PAL["blue"], ls=":", lw=0.9, alpha=0.8)
        amag.axvline(wu, color=PAL["blue"], ls=":", lw=0.9, alpha=0.8)
        amag.set_ylim(-45, 38)
        aph.set_ylim(-270, 20)
        aph.set_yticks([-270, -225, -180, -135, -90, -45, 0])
        amag.set_title(f"({'ab'[col]}) Plant {plant}: open-loop magnitude")
        aph.set_title(f"({'cd'[col]}) Plant {plant}: open-loop phase ($\\omega_u$ = {wu:.2f} rad/s)")
        aph.set_xlabel(r"Frequency $\omega$ (rad/s)")
        amag.legend(loc="lower left" if plant == 1 else "upper right", fontsize=7.0)

    # Highlight negative PM on Plant 1 M2 PI
    axs[1, 0].annotate(
        "PI unstable\n(PM = -2.5 deg)",
        xy=(1.78, -182.5),
        xytext=(0.14, -238),
        fontsize=7.3,
        color=PAL["vermillion"],
        arrowprops=dict(arrowstyle="->", color=PAL["vermillion"], lw=0.9),
    )
    axs[1, 1].legend(loc="lower left", fontsize=7.0)
    axs[0, 0].set_ylabel(r"Magnitude $|L(j\omega)|$ (dB)")
    axs[1, 0].set_ylabel(r"Phase $\angle L(j\omega)$ (deg)")
    fig.tight_layout()
    save_fig(fig, "fig2_r2_bode_margins.png")


def fig_ku_bracket():
    """Figure 2.15: P-only closed loop around Ku_sim showing sustained oscillation Pu (Tu)."""
    apply_style()
    fig, axs = plt.subplots(1, 2, figsize=(7.3, 3.0))
    cfg = [
        (0, 1, 22.0, "0.85", "1.00", "1.10", 5.0270, 2.5915, (0.0, 2.5)),
        (1, 2, 5.0, "0.90", "1.00", "1.05", 8.1218, 0.3868, (-0.3, 2.5)),
    ]
    for col, plant, xmax, fl, fm, fh, kusim, pusim, ylim in cfg:
        ax = axs[col]
        dl = load_cols(f"r2_curve_ku_p{plant}_low.csv")
        dm = load_cols(f"r2_curve_ku_p{plant}_sim.csv")
        dh = load_cols(f"r2_curve_ku_p{plant}_high.csv")
        for d, lbl, c, ls, lw in (
            (dl, f"{fl} $K_{{u,sim}}$ (decaying)", PAL["green"], "-", 1.3),
            (dm, f"1.00 $K_{{u,sim}}$ = {kusim:.3f} (sustained)", PAL["blue"], "-", 1.7),
            (dh, f"{fh} $K_{{u,sim}}$ (growing)", PAL["vermillion"], "--", 1.2),
        ):
            m = (d["t_s"] <= xmax) & (np.abs(d["y"]) <= 3.0)
            ax.plot(d["t_s"][m], d["y"][m], color=c, ls=ls, lw=lw, label=lbl)
        ax.axhline(1.0, color=PAL["ink"], ls=":", lw=0.8)

        # Annotate one ultimate period Pu (Tu) between two late peaks of dm
        mm = dm["t_s"] <= xmax
        tt, yy = dm["t_s"][mm], dm["y"][mm]
        pks = [i for i in range(1, len(yy) - 1) if yy[i] > yy[i - 1] and yy[i] >= yy[i + 1] and tt[i] > xmax * 0.45]
        if len(pks) >= 2:
            i1, i2 = pks[0], pks[1]
            ypk = max(yy[i1], yy[i2]) + 0.14
            ax.plot([tt[i1], tt[i2]], [yy[i1], yy[i2]], "o", color=PAL["ink"], ms=3.5, zorder=6)
            ax.annotate("", xy=(tt[i1], ypk), xytext=(tt[i2], ypk),
                        arrowprops=dict(arrowstyle="<->", color=PAL["ink"], lw=1.0))
            ax.text(0.5 * (tt[i1] + tt[i2]), ypk + 0.06,
                    f"$P_u (T_u)$ = {pusim:.3f} s", ha="center", va="bottom", fontsize=7.6,
                    bbox=dict(boxstyle="round,pad=0.15", fc="#ffffff", ec="none", alpha=0.9),
                    zorder=8)

        ax.set_xlim(0, xmax)
        ax.set_ylim(*ylim)
        ax.set_xlabel("$t$ (s)")
        ax.set_title(f"({'ab'[col]}) Plant {plant}: P loop around $K_{{u,sim}}$ ($\\theta=0.1$ s)")
        ax.legend(loc="lower right", fontsize=7.1)
    axs[0].set_ylabel("Output $y(t)$")
    fig.tight_layout()
    save_fig(fig, "fig2_r2_ku_bracket.png")


def fig_dt_sweep():
    """Figure 2.16: Time-step h (Delta t) sweep at theta=0 and theta=0.1 s."""
    apply_style()
    r0 = load_rows("r2_dt_theta0.csv")
    r1 = load_rows("r2_dt_theta01.csv")

    fig, axs = plt.subplots(2, 2, figsize=(7.3, 5.4))

    # (a) theta = 0 log-log Ku_sim vs h
    ax = axs[0, 0]
    for p, col, mk in ((1, PAL["blue"], "o"), (2, PAL["vermillion"], "s")):
        sub = [x for x in r0 if int(x["plant"]) == p]
        hs = np.array([float(x["h_s"]) * 1000.0 for x in sub])
        ku = np.array([float(x["Ku_sim"]) for x in sub])
        ax.loglog(hs, ku, mk + "-", color=col, ms=4.5, lw=1.4, label=f"Plant {p} simulated $K_u$")
    href = np.logspace(np.log10(0.5), np.log10(50.0), 100)
    ax.loglog(href, 1000.0 / href, "k--", lw=1.0, label=r"Reference $1/h$")
    ax.set_xlabel(r"Time step $h = \Delta t$ (ms)")
    ax.set_ylabel(r"Simulated $K_u$ ($\theta=0$)")
    ax.set_title(r"(a) Numerical artefact at $\theta=0$: $K_u h \approx 1$")
    ax.legend(loc="upper right", fontsize=7.3)

    # (b) theta = 0.1 s: % deviation of Ku_sim vs analytic + ZOH prediction
    ax = axs[0, 1]
    for p, col, mk in ((1, PAL["blue"], "o"), (2, PAL["vermillion"], "s")):
        sub = [x for x in r1 if int(x["plant"]) == p]
        hs = np.array([float(x["h_s"]) * 1000.0 for x in sub])
        err_sim = np.array([float(x["Ku_err_pct"]) for x in sub])
        ku_an = float(sub[0]["Ku_an"])
        err_zoh = np.array([(float(x["Ku_zoh"]) / ku_an - 1.0) * 100.0 for x in sub])
        ax.plot(hs, err_sim, mk + "-", color=col, ms=4.5, lw=1.4, label=f"Plant {p} $K_{{u,sim}}$ error")
        ax.plot(hs, err_zoh, "--", color=col, lw=1.0, alpha=0.8, label=f"Plant {p} ZOH $\\theta_q + h/2$")
    ax.axhline(0.0, color=PAL["ink"], ls=":", lw=0.8)
    ax.annotate("non-integer $N$\n(15 ms: 7, 30 ms: 3)",
                xy=(15.0, -10.94), xytext=(22.0, -16.8),
                fontsize=6.9, color=PAL["ink2"],
                arrowprops=dict(arrowstyle="->", color=PAL["ink2"], lw=0.8))
    ax.set_xlabel(r"Time step $h = \Delta t$ (ms)")
    ax.set_ylabel(r"$(K_u / K_{u,\mathrm{analytic}} - 1)$ (%)")
    ax.set_title(r"(b) $K_u$ drift at $\theta=0.1$ s (ZOH + rounding)")
    ax.legend(loc="lower left", fontsize=6.8)

    # (c) & (d) Fixed M2 PID step responses across h
    h_tags = [
        ("0001", "h = 1 ms", PAL["blue"], "-", 1.7),
        ("0010", "h = 10 ms", PAL["green"], "--", 1.3),
        ("0020", "h = 20 ms", PAL["orange"], "-.", 1.3),
        ("0050", "h = 50 ms", PAL["vermillion"], "-", 1.4),
    ]
    for col, plant, xmax in ((0, 1, 18.0), (1, 2, 4.5)):
        ax = axs[1, col]
        ax.axhline(1.0, color=PAL["ink"], ls=":", lw=0.8)
        for tag, lbl, color, ls, lw in h_tags:
            d = load_cols(f"r2_curve_dt_p{plant}_h{tag}.csv")
            m = d["t_s"] <= xmax
            ax.plot(d["t_s"][m], d["y"][m], color=color, ls=ls, lw=lw, label=lbl)
        ax.set_xlim(0, xmax)
        ax.set_xlabel("$t$ (s)")
        ax.set_title(f"({'cd'[col]}) Plant {plant}: fixed M2 PID across $h$")
        ax.legend(loc="upper right", fontsize=7.2)
    axs[1, 0].set_ylabel("Output $y(t)$")
    axs[1, 1].set_ylim(-0.05, 2.45)
    fig.tight_layout()
    save_fig(fig, "fig2_r2_dt_sweep.png")


def fig_theta_sweep():
    """Figure 2.17: Dead-time theta sweep (0.02 to 1.00 s)."""
    apply_style()
    rows = load_rows("r2_theta_sweep.csv")
    p1 = [r for r in rows if int(r["plant"]) == 1]
    p2 = [r for r in rows if int(r["plant"]) == 2]
    th = np.array([float(r["theta_s"]) for r in p1])

    fig, axs = plt.subplots(2, 2, figsize=(7.3, 5.4))

    # (a) Ku (log) vs theta with twin Pu
    ax = axs[0, 0]
    ax.semilogy(th, [float(r["Ku_an"]) for r in p1], "o-", color=PAL["blue"], ms=4.2, label="Plant 1 $K_u$")
    ax.semilogy(th, [float(r["Ku_an"]) for r in p2], "s-", color=PAL["vermillion"], ms=4.2, label="Plant 2 $K_u$")
    ax.set_xlabel(r"Dead time $\theta$ (s)")
    ax.set_ylabel(r"Critical gain $K_u$ (log)")
    ax.set_title(r"(a) Analytic $K_u$ and $P_u (T_u)$ vs $\theta$")
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(th, [float(r["Pu_an"]) for r in p1], "o--", color=PAL["sky"], ms=3.5, lw=1.1, label="Plant 1 $P_u$")
    ax2.plot(th, [float(r["Pu_an"]) for r in p2], "s--", color=PAL["orange"], ms=3.5, lw=1.1, label="Plant 2 $P_u$")
    ax2.set_ylabel(r"Ultimate period $P_u$ (s)")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    leg = ax2.legend(h1 + h2, l1 + l2, loc="center", bbox_to_anchor=(0.66, 0.62), fontsize=6.7)
    leg.set_zorder(10)

    # (b) PID phase margin vs theta (M1 vs M2)
    ax = axs[0, 1]
    ax.plot(th, [float(r["m1_PM"]) for r in p1], "o--", color=PAL["blue"], ms=4.0, label="Plant 1 M1 PID")
    ax.plot(th, [float(r["m2_PM"]) for r in p1], "o-", color=PAL["sky"], ms=4.2, label="Plant 1 M2 PID")
    ax.plot(th, [float(r["m1_PM"]) for r in p2], "s--", color=PAL["vermillion"], ms=4.0, label="Plant 2 M1 PID")
    ax.plot(th, [float(r["m2_PM"]) for r in p2], "s-", color=PAL["green"], ms=4.2, label="Plant 2 M2 PID")
    ax.axhline(0.0, color=PAL["ink"], ls=":", lw=0.9)
    ax.annotate("P1 M1 PID unstable\n(PM = -16.5 deg)",
                xy=(1.0, -16.5), xytext=(0.48, -22.0),
                fontsize=6.9, color=PAL["vermillion"],
                arrowprops=dict(arrowstyle="->", color=PAL["vermillion"], lw=0.8))
    ax.set_xlabel(r"Dead time $\theta$ (s)")
    ax.set_ylabel("Phase margin PM (deg)")
    ax.set_title(r"(b) PID phase margin vs dead time $\theta$")
    ax.set_ylim(-30, 125)
    ax.legend(loc="upper left", fontsize=6.9)

    # (c) & (d) M2 PID step responses for theta = 0.05, 0.10, 0.20, 0.50 s
    th_tags = [
        ("005", r"$\theta=0.05$ s", PAL["vermillion"], "-", 1.3),
        ("010", r"$\theta=0.10$ s (default)", PAL["blue"], "-", 1.7),
        ("020", r"$\theta=0.20$ s", PAL["green"], "--", 1.4),
        ("050", r"$\theta=0.50$ s", PAL["purple"], "-.", 1.4),
    ]
    for col, plant, xmax in ((0, 1, 22.0), (1, 2, 7.0)):
        ax = axs[1, col]
        ax.axhline(1.0, color=PAL["ink"], ls=":", lw=0.8)
        for tag, lbl, color, ls, lw in th_tags:
            d = load_cols(f"r2_curve_th_p{plant}_m2_{tag}.csv")
            m = d["t_s"] <= xmax
            ax.plot(d["t_s"][m], d["y"][m], color=color, ls=ls, lw=lw, label=lbl)
        ax.set_xlim(0, xmax)
        ax.set_xlabel("$t$ (s)")
        ax.set_title(f"({'cd'[col]}) Plant {plant}: M2 PID response across $\\theta$")
        ax.legend(loc="upper right", fontsize=7.1)
    axs[1, 0].set_ylabel("Output $y(t)$")
    fig.tight_layout()
    save_fig(fig, "fig2_r2_theta_sweep.png")


def fig_tuning_compare():
    """Figure 2.18: ZN classic vs modified ZN and manual tuning (theta=0.1 s)."""
    apply_style()
    fig, axs = plt.subplots(2, 2, figsize=(7.3, 5.4), sharex="col")

    p1_specs = [
        ("p1_zn1", "ZN M1 (OS 63.9%)", PAL["orange"], ":", 1.3),
        ("p1_zn2", "ZN M2 (OS 51.1%)", PAL["vermillion"], "--", 1.4),
        ("p1_zn2_so", "Mod-ZN 0.33 $K_u$ (19.1%)", PAL["sky"], "-.", 1.3),
        ("p1_zn2_no", "Mod-ZN 0.20 $K_u$ (11.9%)", PAL["purple"], "-.", 1.2),
        ("p1_man_bal", "Manual A (12.9%, 5.75 s)", PAL["green"], "-", 1.75),
        ("p1_man_low", "Manual B (0.0%, 7.12 s)", PAL["blue"], "-", 1.6),
    ]
    p2_specs = [
        ("p2_zn1", "ZN M1 (OS 74.4%)", PAL["orange"], ":", 1.3),
        ("p2_zn2", "ZN M2 (OS 60.8%)", PAL["vermillion"], "--", 1.4),
        ("p2_zn2_so", "Mod-ZN 0.33 $K_u$ (42.0%)", PAL["sky"], "-.", 1.3),
        ("p2_man_bal", "Manual A (15.6%, 2.84 s)", PAL["green"], "-", 1.75),
        ("p2_man_low", "Manual B (3.2%, 5.00 s)", PAL["blue"], "-", 1.6),
    ]

    for col, plant, specs, xmax in ((0, 1, p1_specs, 18.0), (1, 2, p2_specs, 5.5)):
        ay, au = axs[0, col], axs[1, col]
        ay.axhline(1.0, color=PAL["ink"], ls=":", lw=0.8)
        ay.axhspan(0.98, 1.02, color="#e8f5e9", alpha=0.6, zorder=0)
        for tag, lbl, c, ls, lw in specs:
            d = load_cols(f"r2_curve_tune_{tag}.csv")
            m = d["t_s"] <= xmax
            ay.plot(d["t_s"][m], d["y"][m], color=c, ls=ls, lw=lw, label=lbl)
            au.plot(d["t_s"][m], d["u"][m], color=c, ls=ls, lw=lw)
        ay.set_xlim(0, xmax)
        ay.set_title(f"({'ab'[col]}) Plant {plant}: output $y(t)$ ($\\theta=0.1$ s)")
        au.set_title(f"({'cd'[col]}) Plant {plant}: controller signal $u(t)$")
        au.set_xlabel("$t$ (s)")
        ay.legend(loc="upper right", fontsize=6.7)

    axs[0, 0].set_ylabel("Output $y(t)$")
    axs[1, 0].set_ylabel("Control $u(t)$")
    axs[1, 1].set_ylim(-5.0, 9.8)
    fig.tight_layout()
    save_fig(fig, "fig2_r2_tuning_compare.png")


if __name__ == "__main__":
    fig_bode_margins()
    fig_ku_bracket()
    fig_dt_sweep()
    fig_theta_sweep()
    fig_tuning_compare()
    print("all round-2 figures completed")

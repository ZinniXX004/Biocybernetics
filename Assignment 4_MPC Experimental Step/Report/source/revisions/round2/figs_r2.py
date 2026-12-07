"""Round 2 trial figures for Assignment 4 (MPC Experimental Steps).

Reads CSV datasets written by trial_a4.dpr (compiled against Program/MPCModel.pas)
under Report/source/data/ and saves four 300-DPI PNG figures into Report/source/fig/.
Uses the same Times New Roman / STIX styling and Okabe-Ito palette as Report/source/figs.py.
"""

from pathlib import Path
import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SOURCE_DIR = HERE.parent.parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE_DIR / "data"
FIG = SOURCE_DIR / "fig"

BLUE, VERM, ORANGE, SKY, GREEN, PURPLE, BLACK, GREY = (
    "#0072B2",
    "#D55E00",
    "#E69F00",
    "#56B4E9",
    "#009E73",
    "#CC79A7",
    "#000000",
    "#6e6e6e",
)


def set_style():
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 9.5,
            "axes.titlesize": 10.0,
            "axes.labelsize": 9.5,
            "legend.fontsize": 8.0,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "lines.linewidth": 1.5,
            "axes.grid": True,
            "grid.color": "#e4e3df",
            "grid.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": True,
            "legend.facecolor": "#ffffff",
            "legend.framealpha": 0.88,
            "legend.edgecolor": "#d8d6d0",
            "axes.edgecolor": "#52514e",
        }
    )


def load_rows(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    out = FIG / name
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {out.name} ({out.stat().st_size:,} B)")


def make_p1_tsweep():
    set_style()
    r1 = load_rows("trial_p1_tsweep_sys1.csv")
    r2 = load_rows("trial_p1_tsweep_sys2.csv")
    w2 = load_rows("trial_p1_sys2_wave_T02.csv")

    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.1))

    # (a) System 1 relative step error at t = 3 s
    a = ax[0, 0]
    for method, label, col, mk in (
        ("lecture", "lecture bilinear", VERM, "o"),
        ("standard", "standard bilinear", BLUE, "s"),
    ):
        sub = [r for r in r1 if r["method"] == method]
        ts = np.array([float(r["T_s"]) for r in sub])
        es = np.array([float(r["rel_err_step_3s"]) for r in sub])
        a.loglog(ts, es, mk + "-", color=col, ms=4.5, label=label)
    tref = np.array([1e-4, 0.2])
    a.loglog(tref, 0.5 * tref, ":", color=GREY, lw=1.0, label="$T/2$ slope ($O(T)$)")
    a.loglog(tref, 2.0 * tref**2, "--", color=BLACK, lw=0.9, label="$2T^2$ slope ($O(T^2)$)")
    a.set_title("(a) System 1, step rel. error at $t=3$ s")
    a.set_xlabel("sampling time $T$ (s)")
    a.set_ylabel("$|y - y_{\\mathrm{exact}}| / |y_{\\mathrm{exact}}|$ (-)")
    a.text(
        0.96,
        0.06,
        "ZOH exact (error = 0)",
        transform=a.transAxes,
        ha="right",
        fontsize=7.8,
        color=GREEN,
        bbox=dict(boxstyle="round,pad=0.2", fc="#eef7f3", ec=GREEN, lw=0.6),
    )
    a.legend(loc="upper left", fontsize=7.6)

    # (b) System 2 max step error over 10 s
    a = ax[0, 1]
    for method, label, col, mk in (
        ("lecture", "lecture bilinear", VERM, "o"),
        ("standard", "standard bilinear", BLUE, "s"),
    ):
        sub = [r for r in r2 if r["method"] == method]
        ts = np.array([float(r["T_s"]) for r in sub])
        es = np.array([float(r["max_err_step"]) for r in sub])
        a.loglog(ts, es, mk + "-", color=col, ms=4.5, label=label)
    tref2 = np.array([2e-4, 0.5])
    a.loglog(tref2, 0.25 * tref2, ":", color=GREY, lw=1.0, label="$0.25\\,T$ ($O(T)$)")
    a.set_title("(b) System 2, max step error over 10 s")
    a.set_xlabel("sampling time $T$ (s)")
    a.set_ylabel("$\\max |y - 0.5\\sin 2t|$ (-)")
    a.legend(loc="upper left", fontsize=7.6)

    # (c) System 2 frequency warping
    a = ax[1, 0]
    sub_b = [r for r in r2 if r["method"] == "lecture"]
    sub_z = [r for r in r2 if r["method"] == "zoh"]
    ts = np.array([float(r["T_s"]) for r in sub_b])
    wd_b = np.array([float(r["omega_d"]) for r in sub_b])
    wd_z = np.array([float(r["omega_d"]) for r in sub_z])
    t_dense = np.linspace(1e-4, 0.52, 200)
    a.plot(t_dense, 2.0 * np.arctan(t_dense) / t_dense, "-", color=BLUE, lw=1.3, label="$2\\arctan(\\omega T/2)/T$")
    a.plot(ts, wd_b, "o", color=VERM, ms=4.5, label="bilinear (both forms)")
    a.plot(ts, wd_z, "s--", color=GREEN, ms=4.0, lw=1.1, label="ZOH ($\\omega_d = 2$ rad/s)")
    a.set_title("(c) System 2, discrete frequency warping")
    a.set_xlabel("sampling time $T$ (s)")
    a.set_ylabel("$\\omega_d = \\angle z / T$ (rad/s)")
    a.set_ylim(1.82, 2.03)
    a.legend(loc="lower left", fontsize=7.6)

    # (d) System 2 waveform at T = 0.2 s
    a = ax[1, 1]
    tw = np.array([float(r["t_s"]) for r in w2])
    tc = np.linspace(0.0, 10.0, 500)
    a.plot(tc, 0.5 * np.sin(2.0 * tc), "-", color=BLACK, lw=1.1, label="$0.5\\sin 2t$ (exact)")
    a.plot(tw, [float(r["step_lecture"]) for r in w2], "o-", color=VERM, ms=2.8, lw=1.1, label="lecture (+11.1% peak)")
    a.plot(tw, [float(r["step_standard"]) for r in w2], "s--", color=BLUE, ms=2.5, lw=1.0, label="standard bilinear")
    a.plot(tw, [float(r["step_zoh"]) for r in w2], "^", color=GREEN, ms=3.0, label="ZOH (exact samples)")
    a.set_title("(d) System 2, step response at $T=0.2$ s")
    a.set_xlabel("$t = kT$ (s)")
    a.set_ylabel("$y$ (-)")
    a.set_ylim(-0.72, 0.72)
    a.legend(loc="lower center", ncol=2, fontsize=6.9)

    fig.tight_layout()
    save(fig, "fig2_r2_p1_tsweep.png")


def make_p2_methods_plants():
    set_style()
    rp = load_rows("trial_p2_plants.csv")
    rh = load_rows("trial_p2_hankel_size.csv")

    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 2.95))

    # (a) Singular values of 5 continuous plants (H6x6, lecture, T=0.1 s)
    styles = [
        ("Underdamped", "underdamped ($n=2$)", BLUE, "o-"),
        ("Undamped", "undamped Sys. 2 ($n=2$)", ORANGE, "s-"),
        ("Critically", "critically damped ($n=2$)", GREEN, "^-"),
        ("Overdamped", "overdamped ($n=2$)", PURPLE, "d-"),
        ("Third-order", "third-order ($n=3$)", VERM, "v-"),
    ]
    for prefix, label, col, fmt in styles:
        row = next(r for r in rp if r["plant"].startswith(prefix) and r["method"] == "lecture")
        vals = np.array([float(row[f"sigma{i}"]) for i in (1, 2, 3, 4)])
        a.semilogy([1, 2, 3, 4], np.maximum(vals, 1e-20), fmt, color=col, ms=5, label=label)
    a.axhline(1e-8 * 0.289, color=GREY, ls="--", lw=0.9, label="tol $\\approx 10^{-8}\\sigma_1$")
    a.set_xticks([1, 2, 3, 4])
    a.set_ylim(1e-18, 2.0)
    a.set_title("(a) Singular values by plant ($H_{6,6}$, $T=0.1$ s)")
    a.set_xlabel("singular value index $i$ (-)")
    a.set_ylabel("$\\sigma_i$ (-)")
    a.legend(loc="lower left", fontsize=7.2)

    # (b) Growth of sigma_1, sigma_2, sigma_3 with square Hankel size k=l
    sq = [r for r in rh if r["shape"] == "square"]
    ks = np.array([int(r["k"]) for r in sq])
    s1 = np.array([float(r["sigma1"]) for r in sq])
    s2 = np.array([float(r["sigma2"]) for r in sq])
    ks3 = np.array([int(r["k"]) for r in sq if r["sigma3"]])
    s3 = np.array([float(r["sigma3"]) for r in sq if r["sigma3"]])
    b.semilogy(ks, s1, "o-", color=BLUE, ms=5, label="$\\sigma_1$ (square $k=l$)")
    b.semilogy(ks, s2, "s-", color=VERM, ms=5, label="$\\sigma_2$ (square $k=l$)")
    b.semilogy(ks3, s3, "^--", color=GREY, ms=4.5, lw=1.1, label="$\\sigma_3$ (rounding floor)")
    # Rectangular points at geometric mean sqrt(k*l)
    rec = [r for r in rh if r["shape"] == "wide"]
    kg = np.array([np.sqrt(int(r["k"]) * int(r["l"])) for r in rec])
    b.semilogy(kg, [float(r["sigma1"]) for r in rec], "D", color=ORANGE, ms=5.5, label="rect. $4\\times6, 4\\times8$ ($\\sqrt{kl}$)")
    b.semilogy(kg, [float(r["sigma2"]) for r in rec], "D", color=ORANGE, ms=5.5)
    b.set_title("(b) Singular values vs Hankel size (clean)")
    b.set_xlabel("Hankel dimension $k$ (or $\\sqrt{kl}$)")
    b.set_ylabel("$\\sigma_i$ (-)")
    b.set_ylim(1e-19, 3.0)
    b.set_xticks([2, 4, 6, 8, 12, 16])
    b.legend(loc="center right", fontsize=7.2)

    fig.tight_layout()
    save(fig, "fig2_r2_p2_methods_plants.png")


def make_p2_noise():
    set_style()
    rsv = load_rows("trial_p2_noise_sv.csv")
    rmc = load_rows("trial_p2_noise_mc.csv")
    rw = load_rows("trial_p2_noise_wave.csv")

    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.15))

    # (a) H8x8 singular value spectra across noise levels
    a = ax[0, 0]
    levels = [
        (0.0, "clean ($\\sigma_n=0$)", BLACK, "o-"),
        (1e-6, "$\\sigma_n = 10^{-6}$", SKY, "s-"),
        (1e-4, "$\\sigma_n = 10^{-4}$", GREEN, "^-"),
        (1e-3, "$\\sigma_n = 10^{-3}$", BLUE, "d-"),
        (1e-2, "$\\sigma_n = 10^{-2}$", ORANGE, "v-"),
        (5e-2, "$\\sigma_n = 5\\times10^{-2}$", VERM, "x-"),
    ]
    for sig, label, col, fmt in levels:
        sub = [
            r
            for r in rsv
            if int(r["k_hankel"]) == 8 and abs(float(r["sigma_n"]) - sig) <= 1e-12
        ]
        idx = [int(r["idx"]) for r in sub]
        vals = np.maximum([float(r["sigma"]) for r in sub], 1e-19)
        a.semilogy(idx, vals, fmt, color=col, ms=3.8, lw=1.2, label=label)
    a.axhline(1e-8 * 0.4605, color=GREY, ls="--", lw=0.9, label="$10^{-8}\\sigma_1$")
    a.axhline(0.05 * 0.4605, color=PURPLE, ls=":", lw=1.1, label="$0.05\\,\\sigma_1$")
    a.set_xticks(range(1, 9))
    a.set_ylim(1e-19, 2.0)
    a.set_title("(a) Singular values of $H_{8,8}$ under noise")
    a.set_xlabel("index $i$ (-)")
    a.set_ylabel("$\\sigma_i$ (-)")
    a.legend(loc=(0.03, 0.21), ncol=2, fontsize=6.4)

    # (b) 20-trial Monte Carlo clean-step RMSE vs Hankel size
    a = ax[0, 1]
    for sig, label, col, mk in (
        (1e-4, "$\\sigma_n = 10^{-4}$", GREEN, "^"),
        (1e-3, "$\\sigma_n = 10^{-3}$", BLUE, "o"),
        (1e-2, "$\\sigma_n = 10^{-2}$", VERM, "s"),
    ):
        sub = [r for r in rmc if abs(float(r["sigma_n"]) - sig) <= 1e-12]
        ks = np.array([int(r["k_hankel"]) for r in sub])
        mu = np.array([float(r["mean_rmse_clean"]) for r in sub])
        sd = np.array([float(r["sd_rmse_clean"]) for r in sub])
        lo = np.maximum(mu - sd, mu * 0.25)
        a.semilogy(ks, mu, mk + "-", color=col, ms=5, label=label)
        a.fill_between(ks, lo, mu + sd, color=col, alpha=0.14)
    a.set_xticks([4, 8, 12, 16])
    a.set_title("(b) Clean-step RMSE (20-trial MC, $n=2$)")
    a.set_xlabel("square Hankel size $k=l$ (-)")
    a.set_ylabel("mean RMSE vs clean $S(k)$ (-)")
    a.set_ylim(2e-4, 2e6)
    a.legend(loc="upper right", fontsize=7.6)

    # (c) Step waveform at sigma_n = 1e-3
    a = ax[1, 0]
    t = np.array([float(r["t_s"]) for r in rw])
    clean = np.array([float(r["clean"]) for r in rw])
    a.plot(t, [float(r["noisy_1e3"]) for r in rw], ".", color=GREY, ms=2.8, label="noisy data")
    a.plot(t, clean, "-", color=BLACK, lw=1.7, label="clean $S(k)$")
    a.plot(t, [float(r["fit_1e3_h4_n2"]) for r in rw], "--", color=VERM, lw=1.3, label="$H_{4,4}, n=2$")
    a.plot(t, [float(r["fit_1e3_h12_n2"]) for r in rw], "-", color=BLUE, lw=1.2, label="$H_{12,12}, n=2$")
    a.plot(t, [float(r["fit_1e3_h8_n4"]) for r in rw], ":", color=ORANGE, lw=1.3, label="$H_{8,8}, n=4$")
    a.set_title("(c) Fits at $\\sigma_n = 10^{-3}$ (seed 20261207)")
    a.set_xlabel("$t = kT$ (s)")
    a.set_ylabel("$S(k)$ (-)")
    a.set_ylim(-0.1, 2.2)
    a.legend(loc="upper left", ncol=2, fontsize=6.7)

    # (d) Step waveform at sigma_n = 1e-2
    a = ax[1, 1]
    a.plot(t, [float(r["noisy_1e2"]) for r in rw], ".", color=GREY, ms=2.8, label="noisy data")
    a.plot(t, clean, "-", color=BLACK, lw=1.7, label="clean $S(k)$")
    y_h4 = np.array([float(r["fit_1e2_h4_n2"]) for r in rw])
    a.plot(t, np.clip(y_h4, -1.0, 4.0), "--", color=VERM, lw=1.2, label="$H_{4,4}, n=2$ (div.)")
    a.plot(t, [float(r["fit_1e2_h12_n2"]) for r in rw], "-", color=BLUE, lw=1.3, label="$H_{12,12}, n=2$")
    a.set_title("(d) Fits at $\\sigma_n = 10^{-2}$ (seed 20261207)")
    a.set_xlabel("$t = kT$ (s)")
    a.set_ylabel("$S(k)$ (-)")
    a.set_ylim(-0.2, 2.2)
    a.legend(loc="upper left", fontsize=7.0)

    fig.tight_layout()
    save(fig, "fig2_r2_p2_noise.png")


def make_p3_poles_noise():
    set_style()
    rp = load_rows("trial_p3_poles.csv")
    rw = load_rows("trial_p3_poles_wave.csv")

    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.05))

    # (a) Error norm convergence for selected pole pairs (k = 0..45)
    k = np.array([int(r["k"]) for r in rw[:46]])
    curves = [
        ("open_loop", "open-loop model", GREY, "--"),
        ("slow", "(0.95, 0.90) slow", PURPLE, "-"),
        ("lecturer", "(0.872, 0.851) ref. exe", SKY, "-"),
        ("sheet", "(0.80, 0.70) sheet", BLUE, "-"),
        ("fast", "(0.50, 0.40) fast", GREEN, "-"),
        ("alternating", "(-0.40, -0.50) alt.", ORANGE, "-."),
        ("deadbeat", "(0, 0) deadbeat", VERM, "o-"),
    ]
    for colname, label, col, fmt in curves:
        vals = np.maximum([float(r[colname]) for r in rw[:46]], 1e-16)
        a.semilogy(k, vals, fmt, color=col, lw=1.25, ms=2.6 if "o" in fmt else 0, label=label)
    a.axhline(0.01, color=BLACK, ls=":", lw=0.8)
    a.text(44.5, 0.014, "1%", ha="right", fontsize=7.5, color=BLACK)
    a.set_title("(a) Estimation error $\\|x(k)-\\hat{x}(k)\\|$")
    a.set_xlabel("sample $k$ (-)")
    a.set_ylabel("error norm (-)")
    a.set_ylim(1e-16, 10.0)
    a.set_xlim(0, 45)
    a.legend(loc=(0.04, 0.14), fontsize=6.5)

    # (b) Settling speed vs pure sensor-noise amplification (sigma_v = 1e-3, zero IC)
    show = [
        ("lecturer_exe", "(0.872, 0.851)", (-18, 9)),
        ("sheet", "(0.8, 0.7)", (5, 4)),
        ("repeated", "(0.75, 0.75)", (-45, -13)),
        ("fast", "(0.5, 0.4)", (6, -3)),
        ("very_fast", "(0.3, 0.2)", (6, 3)),
        ("deadbeat", "(0, 0)", (6, 2)),
        ("alternating", "(-0.4, -0.5)", (6, -3)),
    ]
    xs, ys, cs = [], [], []
    for key, lbl, off in show:
        row = next(r for r in rp if r["label"] == key)
        x = int(row["first_lt_001"])
        y = float(row["noise_ss_rmse_1e3"]) / 1e-3  # amplification ratio RMSE / sigma_v
        xs.append(x)
        ys.append(y)
        col = VERM if key == "deadbeat" else (ORANGE if key == "alternating" else BLUE)
        cs.append(col)
        b.plot(x, y, "o", color=col, ms=6.2, zorder=4)
        b.annotate(
            f"{lbl}",
            (x, y),
            xytext=off,
            textcoords="offset points",
            fontsize=7.3,
            color="#222222",
        )
    # Connect monotonic positive-pole Pareto front
    pos_idx = [0, 1, 2, 3, 4, 5]
    b.plot([xs[i] for i in pos_idx], [ys[i] for i in pos_idx], "-", color=BLUE, lw=1.0, alpha=0.55, zorder=2)
    b.set_yscale("log")
    b.set_title("(b) Speed vs sensor-noise amplification")
    b.set_xlabel("first sample $k$ with $\\|e(k)\\| < 0.01$")
    b.set_ylabel("steady-state $\\mathrm{RMSE} / \\sigma_v$ (-)")
    b.set_xlim(0, 62)
    b.set_ylim(1.5, 130)

    fig.tight_layout()
    save(fig, "fig2_r2_p3_poles_noise.png")


if __name__ == "__main__":
    make_p1_tsweep()
    make_p2_methods_plants()
    make_p2_noise()
    make_p3_poles_noise()
    print("all round-2 figures generated.")

"""Generate the four 300-DPI Demo-2 Revision (ISS-191) analytical figures for
Assignment 5 Section R.3 from Free Pascal deep-training CSVs in
Claude outputs/a5_kloter3/data/:
  - fig2_r3_training_curves.png  (Figure R.15)
  - fig2_r3_mu0_analysis.png     (Figure R.16)
  - fig2_r3_trials_rmse_hud.png  (Figure R.17)
  - fig2_r3_floor_window_diag.png (Figure R.18)
"""
import csv
import os
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(r"C:\Users\Sem 7\Biocybernetics")
DATA_DIR = ROOT / "Claude outputs" / "a5_kloter3" / "data"
FIG_DIR = ROOT / "Assignment 5_System Identification by Model Parameter Identification for Knee Joint" / "Report" / "source" / "fig"

# Okabe-Ito colorblind-safe palette
OI = [
    "#0072B2",  # blue
    "#D55E00",  # vermillion
    "#009E73",  # bluish green
    "#CC79A7",  # reddish purple
    "#E69F00",  # orange
    "#56B4E9",  # sky blue
    "#000000",  # black
    "#7F7F7F",  # grey
    "#8C564B",  # brown
]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.5,
    "legend.fontsize": 7.2,
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "axes.grid": True,
    "grid.alpha": 0.28,
    "grid.linestyle": "--",
})


def read_summary(path):
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["case_id"]] = r
    return rows


def read_curves(path):
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cid = r["case_id"]
            if cid not in out:
                out[cid] = {"iter": [], "J": [], "rmse": [], "mu": []}
            out[cid]["iter"].append(int(r["iter"]))
            out[cid]["J"].append(float(r["J"]))
            out[cid]["rmse"].append(float(r["rmse_deg"]))
            out[cid]["mu"].append(float(r["mu"]))
    for cid in out:
        for k in out[cid]:
            out[cid][k] = np.array(out[cid][k])
    return out


def read_trial_fit(path):
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cid = r["case_id"]
            if cid not in out:
                out[cid] = {"t": [], "data": [], "init": [], "fit": []}
            out[cid]["t"].append(float(r["t_s"]))
            out[cid]["data"].append(float(r["data_deg"]))
            out[cid]["init"].append(float(r["init_deg"]))
            out[cid]["fit"].append(float(r["fit_deg"]))
    for cid in out:
        for k in out[cid]:
            out[cid][k] = np.array(out[cid][k])
    return out


def make_fig_r15_training_curves(ps_sum, tr_sum, curves):
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 7.6), dpi=300)
    fig.suptitle(
        "Deep-Training Convergence Curves Across All Parameter Variations and Trials (up to 10,000 Iterations)",
        fontsize=11, fontweight="bold", y=0.985,
    )

    # Panel (a): c, k1, k2 variations
    ax = axes[0, 0]
    grp_a = [
        ("P_BASE_TUNED", "Tuned base", OI[0], "-"),
        ("P_BASE_DEF", "Default start", OI[6], "--"),
        ("P_C_010", "c0 = 0.10", OI[1], "-"),
        ("P_C_150", "c0 = 1.50", OI[2], "-"),
        ("P_K1_M2", "k1_0 = -2.0", OI[3], "-."),
        ("P_K1_10", "k1_0 = 10.0", OI[4], "-."),
        ("P_K2_50", "k2_0 = 5.0", OI[5], ":"),
        ("P_K2_12", "k2_0 = 12.0", OI[8], ":"),
    ]
    for cid, lbl, col, ls in grp_a:
        if cid in curves:
            x = np.maximum(curves[cid]["iter"], 1)
            ax.plot(x, curves[cid]["rmse"], color=col, linestyle=ls, linewidth=1.4, label=lbl)
    ax.axhline(1.0979, color="#333333", ls=":", lw=1.0, label="5p floor (1.098 deg)")
    ax.axhline(0.5, color="#B71C1C", ls="--", lw=1.0, label="Target 0.5 deg")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(0.4, 35)
    ax.set_title("(a) Initial c, k1, k2 Variations (Trial 1, off=8, N=248)")
    ax.set_xlabel("Iteration (log scale)")
    ax.set_ylabel("RMSE (deg, log scale)")
    ax.legend(ncol=2, loc="upper right", framealpha=0.92)

    # Panel (b): k3, k4, phi1, phi2, 7p, tau, unscaled
    ax = axes[0, 1]
    grp_b = [
        ("P_K3_M05", "k3_0 = -0.5", OI[0], "-"),
        ("P_K3_M10", "k3_0 = -10.0", OI[1], "-"),
        ("P_K4_30", "k4_0 = 3.0", OI[2], "-"),
        ("P_K4_60", "k4_0 = 6.0", OI[3], "-."),
        ("P_PHI1_0", "phi1 = 0 deg", OI[4], "--"),
        ("P_PHI2_60", "phi2 = 60 deg", OI[5], "--"),
        ("P_7P_FREE", "All 7p unlocked", OI[6], "-"),
        ("P_UNSCALED", "Unscaled GD", OI[7], ":"),
    ]
    for cid, lbl, col, ls in grp_b:
        if cid in curves:
            x = np.maximum(curves[cid]["iter"], 1)
            ax.plot(x, curves[cid]["rmse"], color=col, linestyle=ls, linewidth=1.4, label=lbl)
    ax.axhline(1.0979, color="#333333", ls=":", lw=1.0, label="5p floor (1.098 deg)")
    ax.axhline(0.5, color="#B71C1C", ls="--", lw=1.0, label="Target 0.5 deg")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(0.4, 30)
    ax.set_title("(b) Initial k3, k4, phi1/phi2, 7p & Unscaled GD (T1, off=8)")
    ax.set_xlabel("Iteration (log scale)")
    ax.set_ylabel("RMSE (deg, log scale)")
    ax.legend(ncol=2, loc="upper right", framealpha=0.92)

    # Panel (c): Trial 1, 2, 3, All-3, off=0, off=60, Synthetic
    ax = axes[1, 0]
    grp_c = [
        ("TR_T1_off8", "Trial 1 (off=8, N=248)", OI[0], "-"),
        ("TR_T2_off8", "Trial 2 (off=8, N=248)", OI[1], "-"),
        ("TR_T3_off8", "Trial 3 (off=8, N=248)", OI[2], "-"),
        ("TR_ALL3_off8", "All 3 combined (N=744)", OI[6], "--"),
        ("TR_T1_off0", "Trial 1 (off=0, N=256)", OI[3], "-."),
        ("TR_T1_off60", "Trial 1 (off=60, N=196)", OI[4], "-"),
        ("P_SYN_01", "Synth. target 0.1 (mu0=1)", OI[5], "-"),
    ]
    for cid, lbl, col, ls in grp_c:
        if cid in curves:
            x = np.maximum(curves[cid]["iter"], 1)
            fin = curves[cid]["rmse"][-1]
            ax.plot(x, curves[cid]["rmse"], color=col, linestyle=ls, linewidth=1.6, label=f"{lbl} -> {fin:.2f} deg")
    ax.axhline(0.5, color="#B71C1C", ls="--", lw=1.0, label="Target 0.5 deg")
    ax.axhline(0.1, color="#1B5E20", ls=":", lw=1.0, label="Target 0.1 deg")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(0.08, 15)
    ax.set_title("(c) Trials 1, 2, 3, All-3 Combined, off=0/60, and Synthetic")
    ax.set_xlabel("Iteration (log scale)")
    ax.set_ylabel("RMSE (deg, log scale)")
    ax.legend(loc="lower left", fontsize=6.9, framealpha=0.92)

    # Panel (d): Objective J(rad^2) decay
    ax = axes[1, 1]
    grp_d = [
        ("TR_T1_off8", "Trial 1 off=8 (default start)", OI[0], "-"),
        ("P_BASE_TUNED", "Trial 1 off=8 (tuned start)", OI[2], "--"),
        ("TR_ALL3_off8", "All 3 combined off=8 (3x N)", OI[6], "-."),
        ("TR_T1_off60", "Trial 1 off=60 (N=196)", OI[4], "-"),
        ("P_TAU_300", "Fast decay tau=300", OI[3], ":"),
        ("P_TAU_10K", "Slow decay tau=10,000", OI[1], ":"),
        ("P_SYN_01", "Synthetic target 0.1 deg", OI[5], "-"),
    ]
    for cid, lbl, col, ls in grp_d:
        if cid in curves:
            x = np.maximum(curves[cid]["iter"], 1)
            ax.plot(x, curves[cid]["J"], color=col, linestyle=ls, linewidth=1.5, label=lbl)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("(d) Objective Function J = (1/2) sum e^2 (rad^2) Trajectories")
    ax.set_xlabel("Iteration (log scale)")
    ax.set_ylabel("J (rad^2, log scale)")
    ax.legend(loc="lower left", fontsize=7.0, framealpha=0.92)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_p = FIG_DIR / "fig2_r3_training_curves.png"
    fig.savefig(out_p, dpi=300)
    plt.close(fig)
    print(f"SAVED {out_p}")


def make_fig_r16_mu0_analysis(mu_sum, mu_curves):
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 7.6), dpi=300)
    fig.suptitle(
        "Detailed Analysis of Adaptation Gain mu0 and Backtracking Schedule mu(k) (mu0 = 0.01 to 10.0)",
        fontsize=11, fontweight="bold", y=0.985,
    )
    mu_vals = [0.01, 0.05, 0.10, 0.20, 0.50, 1.00, 2.00, 5.00, 10.00]

    # (a) Measured T1 off=8 RMSE vs iter
    ax = axes[0, 0]
    for idx, mv in enumerate(mu_vals):
        cid = f"MU_OFF8_{mv:.2f}"
        if cid in mu_curves:
            x = np.maximum(mu_curves[cid]["iter"], 1)
            fin = mu_curves[cid]["rmse"][-1]
            rej = int(mu_sum[cid]["rejected"])
            ax.plot(x, mu_curves[cid]["rmse"], color=OI[idx % len(OI)], lw=1.4,
                    label=f"mu0={mv:g} (fin={fin:.4f}, rej={rej})")
    ax.set_xscale("log")
    ax.set_ylim(1.08, 1.32)
    ax.set_title("(a) Measured Trial 1 (off=8): RMSE Convergence vs mu0")
    ax.set_xlabel("Iteration (log scale)")
    ax.set_ylabel("RMSE (deg)")
    ax.legend(loc="upper right", fontsize=6.7, framealpha=0.92)

    # (b) Effective mu(k) schedule on T1 off=8
    ax = axes[0, 1]
    for idx, mv in enumerate([0.01, 0.10, 0.50, 1.00, 2.00, 5.00, 10.00]):
        cid = f"MU_OFF8_{mv:.2f}"
        if cid in mu_curves:
            x = np.maximum(mu_curves[cid]["iter"], 1)
            ax.plot(x, mu_curves[cid]["mu"], color=OI[idx % len(OI)], lw=1.5, label=f"mu0={mv:g}")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("(b) Effective mu(k) Showing Automatic Backtracking Halving")
    ax.set_xlabel("Iteration (log scale)")
    ax.set_ylabel("Effective mu(k) (log scale)")
    ax.legend(loc="lower left", ncol=2, fontsize=7.0, framealpha=0.92)

    # (c) Basin switching on Measured T1 off=0 (RMSE and k2 vs mu0)
    ax = axes[1, 0]
    xs, rmses, k2s = [], [], []
    for mv in mu_vals:
        cid = f"MU_OFF0_{mv:.2f}"
        if cid in mu_sum:
            xs.append(mv)
            rmses.append(float(mu_sum[cid]["rmse_final"]))
            k2s.append(float(mu_sum[cid]["k2"]))
    ax2 = ax.twinx()
    l1, = ax.plot(xs, rmses, "o-", color=OI[0], lw=1.8, ms=6, label="Final RMSE (deg, left)")
    l2, = ax2.plot(xs, k2s, "s--", color=OI[1], lw=1.6, ms=5.5, label="Final k2 (1/rad, right)")
    ax.set_xscale("log")
    ax.set_title("(c) Trial 1 (off=0): Two-Basin Sensitivity to Initial mu0")
    ax.set_xlabel("Initial mu0 (log scale)")
    ax.set_ylabel("Final RMSE (deg)", color=OI[0])
    ax2.set_ylabel("Final k2 (1/rad)", color=OI[1])
    ax.legend([l1, l2], [l1.get_label(), l2.get_label()], loc="upper left", framealpha=0.92)
    ax.grid(True, alpha=0.28)
    ax2.grid(False)

    # (d) Synthetic noiseless target 0.1 deg convergence vs mu0
    ax = axes[1, 1]
    for idx, mv in enumerate([0.05, 0.10, 0.20, 0.50, 1.00, 2.00, 5.00, 10.00]):
        cid = f"MU_SYN_{mv:.2f}"
        if cid in mu_curves:
            x = np.maximum(mu_curves[cid]["iter"], 1)
            it_f = int(mu_sum[cid]["iter"])
            rf = float(mu_sum[cid]["rmse_final"])
            ax.plot(x, mu_curves[cid]["rmse"], color=OI[idx % len(OI)], lw=1.4,
                    label=f"mu0={mv:g} ({it_f} it, {rf:.3f} deg)")
    ax.axhline(0.5, color="#B71C1C", ls="--", lw=1.0, label="Target 0.5 deg")
    ax.axhline(0.1, color="#1B5E20", ls=":", lw=1.0, label="Target 0.1 deg")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(0.08, 10)
    ax.set_title("(d) Synthetic Noiseless (Target 0.1 deg): Optimal mu0 = 1.0 to 2.0")
    ax.set_xlabel("Iteration (log scale)")
    ax.set_ylabel("RMSE (deg, log scale)")
    ax.legend(loc="lower left", fontsize=6.7, framealpha=0.92)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_p = FIG_DIR / "fig2_r3_mu0_analysis.png"
    fig.savefig(out_p, dpi=300)
    plt.close(fig)
    print(f"SAVED {out_p}")


def make_fig_r17_trials_hud(tr_sum, tr_fit):
    fig, axes = plt.subplots(2, 2, figsize=(11.4, 7.6), dpi=300)
    fig.suptitle(
        "Measured Trial Fits with Explicit Initial/Realized RMSE, Target RMSE, and Epoch N x T (off = 8)",
        fontsize=11, fontweight="bold", y=0.985,
    )
    specs = [
        ("TR_T1_off8", axes[0, 0], "(a) Trial 1 (passsive2 (1).DAT, Release offset = 8)"),
        ("TR_T2_off8", axes[0, 1], "(b) Trial 2 (passsive2 (1).DAT, Release offset = 8)"),
        ("TR_T3_off8", axes[1, 0], "(c) Trial 3 (passsive2 (1).DAT, Release offset = 8)"),
        ("TR_ALL3_off8", axes[1, 1], "(d) All 3 Trials Combined (Back-to-Back, Release offset = 8)"),
    ]
    for cid, ax, title in specs:
        d = tr_fit[cid]
        r = tr_sum[cid]
        ax.plot(d["t"], d["data"], ".", color="#333333", ms=2.4, alpha=0.75, label="Measured data")
        ax.plot(d["t"], d["init"], "--", color=OI[4], lw=1.1, alpha=0.85, label=f"Initial (RMSE0={float(r['rmse0']):.2f} deg)")
        ax.plot(d["t"], d["fit"], "-", color=OI[0], lw=1.5, label=f"Deep fit (RMSE={float(r['rmse_final']):.4f} deg)")
        ax.set_title(title)
        ax.set_xlabel("Time t (s)" if cid != "TR_ALL3_off8" else "Concatenated time t (s), 3 trials back-to-back")
        ax.set_ylabel("Knee angle theta (deg)")
        ax.set_ylim(25, 132)
        n_val = int(r["N"])
        dur_s = float(r["dur_s"])
        epoch_str = (
            f"Epoch: N = {n_val} (3x248) x 46.875 ms = {dur_s:.3f} s"
            if cid == "TR_ALL3_off8"
            else f"Epoch: N = {n_val} x 46.875 ms = {dur_s:.3f} s"
        )
        hud_lines = [
            epoch_str,
            f"RMSE init: {float(r['rmse0']):.4f} -> Final: {float(r['rmse_final']):.4f} deg",
            f"Target: 0.500 deg (floor > 0.5) | Iter: {int(r['iter'])}",
            f"c={float(r['c']):.3f}, k1=+{float(r['k1']):.2f}, k2={float(r['k2']):.2f}, k3={float(r['k3']):.2f}, k4={float(r['k4']):.2f}",
        ]
        if cid == "TR_ALL3_off8":
            hud_lines.append(
                f"Per-trial: T1={float(r['rmse_t1']):.3f}, T2={float(r['rmse_t2']):.3f}, T3={float(r['rmse_t3']):.3f} deg"
            )
        ax.text(
            0.985, 0.97, "\n".join(hud_lines),
            transform=ax.transAxes, ha="right", va="top", fontsize=6.7,
            family="monospace",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF8E1", edgecolor="#E65100", lw=1.1, alpha=0.95),
        )
        ax.legend(loc="lower right", fontsize=6.8, framealpha=0.9)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_p = FIG_DIR / "fig2_r3_trials_rmse_hud.png"
    fig.savefig(out_p, dpi=300)
    plt.close(fig)
    print(f"SAVED {out_p}")


def make_fig_r18_floor_diag(win_sum):
    fig, axes = plt.subplots(1, 3, figsize=(11.8, 4.2), dpi=300)
    fig.suptitle(
        "Lowest-Achievable RMSE Diagnosis: Release Offset, Epoch Length N x T, and Structural Model Floor",
        fontsize=10.5, fontweight="bold", y=0.99,
    )

    # (a) Offset sweep 0..60
    ax = axes[0]
    off_rows = sorted(
        [r for r in win_sum.values() if r["group"] == "Offset"],
        key=lambda r: int(r["offset"]),
    )
    offs = [int(r["offset"]) for r in off_rows]
    ys = [float(r["rmse_final"]) for r in off_rows]
    ax.plot(offs, ys, "o-", color=OI[0], lw=1.8, ms=5.5, label="FPC Eq. (1.3)-(1.4) pure")
    ax.axhline(0.7, color="#E65100", ls="--", lw=1.0, label="0.70 deg benchmark")
    ax.axhline(0.5, color="#B71C1C", ls=":", lw=1.0, label="0.50 deg target")
    ax.annotate("off=8 (1.098 deg)\nfull free swing", xy=(8, ys[2]), xytext=(14, 1.38),
                arrowprops=dict(arrowstyle="->", lw=0.9), fontsize=7.0, fontweight="bold")
    ax.annotate(f"off=60 ({ys[-1]:.3f} deg)\nskips 2.81 s", xy=(60, ys[-1]), xytext=(31, 0.57),
                arrowprops=dict(arrowstyle="->", lw=0.9), fontsize=7.0, color="#0D47A1")
    ax.set_title("(a) RMSE vs Release Offset (0..60)")
    ax.set_xlabel("Release offset (samples, T = 46.875 ms)")
    ax.set_ylabel("Final RMSE (deg)")
    ax.set_ylim(0.42, 1.72)
    ax.legend(loc="upper right", fontsize=6.8)

    # (b) Epoch length N sweep at off=8
    ax = axes[1]
    win_rows = sorted(
        [r for r in win_sum.values() if r["group"] == "Window"],
        key=lambda r: int(r["N"]),
    )
    ns_actual = [int(r["N"]) for r in win_rows]
    ys_n = [float(r["rmse_final"]) for r in win_rows]
    ax.plot(ns_actual, ys_n, "s-", color=OI[2], lw=1.8, ms=5.5, label="Trial 1 (off=8)")
    ax.axhline(0.5, color="#B71C1C", ls=":", lw=1.0, label="0.50 deg target")
    ax.annotate(f"N={ns_actual[0]} ({ns_actual[0]*0.046875:.2f}s)\n{ys_n[0]:.2f} deg (overfit)",
                xy=(ns_actual[0], ys_n[0]), xytext=(55, 0.28),
                arrowprops=dict(arrowstyle="->", lw=0.9), fontsize=7.0)
    ax.set_title("(b) RMSE vs Epoch Size N (N x 46.875 ms)")
    ax.set_xlabel("Samples per epoch N (at T = 46.875 ms)")
    ax.set_ylabel("Final RMSE (deg)")
    ax.set_ylim(0.05, 1.45)
    ax.legend(loc="lower right", fontsize=7.0)

    # (c) Structural floor comparison bar chart (off=8, N=248)
    ax = axes[2]
    labels = [
        "Eq.(1.4) 5p\n(FPC/TRF)",
        "Eq.(1.4) 9p\n(free IC/phi)",
        "Power-law\n(alpha=0.77)",
        "Coulomb\n(fixed IC)",
        "Coulomb +\nfree IC",
        "Tail noise\n(last 2 s)",
    ]
    vals = [1.0979, 1.0946, 0.8647, 0.7742, 0.4877, 0.1181]
    cols = [OI[0], OI[5], OI[4], OI[1], OI[2], OI[7]]
    ypos = np.arange(len(labels))
    bars = ax.barh(ypos, vals, color=cols, height=0.62, edgecolor="#333333", lw=0.6)
    ax.invert_yaxis()
    ax.axvline(0.5, color="#B71C1C", ls="--", lw=1.0, label="0.5 deg target")
    ax.axvline(0.1, color="#1B5E20", ls=":", lw=1.0, label="0.1 deg target")
    for b, v in zip(bars, vals):
        ax.text(v + 0.025, b.get_y() + b.get_height()/2, f"{v:.3f}", va="center", fontsize=7.2, fontweight="bold")
    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=7.2)
    ax.set_xlim(0, 1.38)
    ax.set_xlabel("RMSE (deg) on T1 off=8 (N=248)")
    ax.set_title("(c) Structural Floor Diagnosis")
    ax.legend(loc="lower right", fontsize=6.6)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out_p = FIG_DIR / "fig2_r3_floor_window_diag.png"
    fig.savefig(out_p, dpi=300)
    plt.close(fig)
    print(f"SAVED {out_p}")


def main():
    tr_sum = read_summary(DATA_DIR / "r3_trials_summary.csv")
    tr_fit = read_trial_fit(DATA_DIR / "r3_trials_fit.csv")
    mu_sum = read_summary(DATA_DIR / "r3_mu0_sweep.csv")
    mu_curves = read_curves(DATA_DIR / "r3_mu0_curves.csv")
    ps_sum = read_summary(DATA_DIR / "r3_param_sweep.csv")
    ps_curves = read_curves(DATA_DIR / "r3_param_curves.csv")
    win_sum = read_summary(DATA_DIR / "r3_offset_window.csv")

    make_fig_r15_training_curves(ps_sum, tr_sum, ps_curves)
    make_fig_r16_mu0_analysis(mu_sum, mu_curves)
    make_fig_r17_trials_hud(tr_sum, tr_fit)
    make_fig_r18_floor_diag(win_sum)
    print("ALL_4_R3_FIGURES_OK")


if __name__ == "__main__":
    main()

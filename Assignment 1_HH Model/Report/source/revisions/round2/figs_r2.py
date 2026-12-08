"""Generate publication-quality round-2 propagation trial figures for A1.

Reads CSV files written by trial_a1.dpr under Report/source/data/ and writes
four 300-DPI PNG figures to Report/source/fig/. Uses the Okabe-Ito colour-blind
safe palette and avoids em/en dashes.
"""

import csv
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..")
)
DATA_DIR = os.path.join(BASE, "source", "data")
FIG_DIR = os.path.join(BASE, "source", "fig")

# Okabe-Ito palette
COL_BLACK = "#1A1A1A"
COL_ORANGE = "#E69F00"
COL_SKY = "#56B4E9"
COL_GREEN = "#009E73"
COL_BLUE = "#0072B2"
COL_VERM = "#D55E00"
COL_PURPLE = "#CC79A7"
COL_GREY = "#6B7280"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9.2,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.8,
    "ytick.labelsize": 7.8,
    "legend.fontsize": 7.3,
    "axes.grid": True,
    "grid.color": "#E2E6EA",
    "grid.linewidth": 0.65,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.08,
})


def load_csv(name):
    path = os.path.join(DATA_DIR, name)
    with open(path, newline="", encoding="ascii") as fh:
        return list(csv.DictReader(fh))


def fval(s):
    return float(s) if s not in ("", None) else float("nan")


def make_fig2_11():
    rows = load_csv("r2_profiles.csv")
    by_case = {}
    for r in rows:
        by_case.setdefault(r["case"], []).append(r)

    def cols(case):
        rs = by_case[case]
        return {
            "x": np.array([fval(r["x_mm"]) for r in rs]),
            "pk": np.array([fval(r["first_peak_mV"]) for r in rs]),
            "tp": np.array([fval(r["t_peak_ms"]) for r in rs]),
            "vs": np.array([fval(r["v_seg_ms"]) for r in rs]),
            "lam": fval(rs[0]["lambda_mm"]),
        }

    p2 = cols("passive_lec_2mm_ftcs")
    p2f = cols("passive_lec_2mm_cn_fine")
    p6 = cols("passive_lec_6mm_ftcs")
    a2 = cols("active_lec_2mm_cn")
    asq = cols("active_squid_60mm_ftcs")
    psq = cols("passive_squid_60mm_pulse")
    ssq = cols("active_squid_subthresh")

    fig, axes = plt.subplots(2, 2, figsize=(9.4, 6.2))
    fig.subplots_adjust(hspace=0.38, wspace=0.33)

    # (a) V_peak(x) on lecturer 2 mm scale
    ax = axes[0, 0]
    xd = np.linspace(0, 2.0, 200)
    lam = p2["lam"]
    v_exp = -70.0 + (p2["pk"][0] + 70.0) * np.exp(-xd / lam)
    ax.plot(a2["x"], a2["pk"], color=COL_VERM, lw=2.0, label="Active HH (L=2 mm, CN, h=0.1 mm)")
    ax.plot(p2f["x"], p2f["pk"], color=COL_SKY, lw=2.2, alpha=0.85, label="Passive (L=2 mm, CN, h=0.1 mm)")
    ax.plot(p2["x"], p2["pk"], "o-", color=COL_BLUE, lw=1.4, ms=5.0, label="Passive (L=2 mm, FTCS, h=0.4 mm)")
    m6 = p6["x"] <= 2.01
    ax.plot(p6["x"][m6], p6["pk"][m6], "s--", color=COL_GREEN, lw=1.4, ms=4.2, label="Passive long (L=6 mm, FTCS)")
    ax.plot(xd, v_exp, ":", color=COL_GREY, lw=1.3, label=f"Steady DC exp(-x/lambda), lambda={lam:.2f} mm")
    ax.axhline(0.0, color="#999999", lw=0.7, ls="-.")
    ax.set_title("(a) Peak Voltage vs Position (a = 5 um, APG drive)")
    ax.set_xlabel("Position x (mm)")
    ax.set_ylabel("Peak Vm (mV)")
    ax.set_xlim(-0.05, 2.08)
    ax.set_ylim(-75, 45)
    ax.legend(loc="center right", frameon=True, framealpha=0.9, fontsize=6.7)
    ax.annotate("Sealed end:\n-51.9 vs -60.9 mV", xy=(2.0, -51.9), xytext=(1.12, -67),
                arrowprops=dict(arrowstyle="->", color=COL_BLUE, lw=0.9), fontsize=6.9, color=COL_BLUE)

    # (b) Local segment velocity v_seg = dx / dt_peak on 0..2 mm
    ax = axes[0, 1]
    xm_p2 = 0.5 * (p2["x"][:-1] + p2["x"][1:])
    ax.plot(xm_p2, p2["vs"][1:], "o-", color=COL_BLUE, lw=1.8, ms=5.2, label="Passive L=2 mm (FTCS, h=0.4 mm)")
    # Group fine CN at 0, 0.4, 0.8, 1.2, 1.6, 2.0 mm for matched 0.4 mm spans
    idx_f = [0, 4, 8, 12, 16, 20]
    vs_f = [0.4 / (p2f["tp"][idx_f[i+1]] - p2f["tp"][idx_f[i]]) for i in range(5)]
    ax.plot(xm_p2, vs_f, "x--", color=COL_SKY, lw=1.3, ms=6.0, label="Passive L=2 mm (CN, 0.4 mm span)")
    idx6 = np.arange(0, 6)
    xm_p6 = 0.5 * (p6["x"][idx6[:-1]] + p6["x"][idx6[1:]])
    ax.plot(xm_p6, p6["vs"][1:6], "s-", color=COL_GREEN, lw=1.6, ms=4.5, label="Passive long L=6 mm (no reflection)")
    v_asym = 2.0 * lam / (1.0 / 0.6773)
    ax.axhline(v_asym, color=COL_GREY, lw=1.2, ls=":", label=f"2*lambda/tau_m = {v_asym:.2f} m/s")
    ax.set_title("(b) Segment Peak Velocity v = dx/dt_peak (Passive)")
    ax.set_xlabel("Segment midpoint x (mm)")
    ax.set_ylabel("Local velocity v (m/s)")
    ax.set_xlim(0.05, 1.98)
    ax.set_ylim(0.7, 4.15)
    ax.legend(loc="upper left", frameon=True, framealpha=0.9, fontsize=6.8)
    ax.annotate("Sealed-end\nreflection: 3.60 m/s", xy=(1.8, 3.605), xytext=(1.08, 2.22),
                arrowprops=dict(arrowstyle="->", color=COL_BLUE, lw=0.9), fontsize=6.9, color=COL_BLUE)
    ax.annotate("Dip 1.12 m/s\n(delayed sum)", xy=(1.0, 1.117), xytext=(0.45, 0.80),
                arrowprops=dict(arrowstyle="->", color=COL_BLUE, lw=0.8), fontsize=6.6, color=COL_BLUE)

    # (c) Squid axon 0..60 mm peak voltage
    ax = axes[1, 0]
    ax.plot(asq["x"], asq["pk"], color=COL_VERM, lw=2.0, label="Active HH, Jin = -150 uA/cm2 (suprathreshold)")
    ax.plot(psq["x"], psq["pk"], "--", color=COL_BLUE, lw=1.8, label="Passive RC, Jin = -150 uA/cm2")
    ax.plot(ssq["x"], ssq["pk"], "-.", color=COL_PURPLE, lw=1.6, label="Active HH, Jin = -30 uA/cm2 (subthreshold)")
    ax.axhline(0.0, color="#999999", lw=0.7, ls=":")
    ax.set_title("(c) Peak Voltage: Squid Axon (a=238 um)")
    ax.set_xlabel("Position x (mm)")
    ax.set_ylabel("Peak Vm (mV)")
    ax.set_xlim(-1, 61)
    ax.set_ylim(-75, 45)
    ax.legend(loc="center right", frameon=True, framealpha=0.9, fontsize=6.8)
    ax.annotate("Interior flat:\n33.03 mV", xy=(30, 33.03), xytext=(22, 12),
                arrowprops=dict(arrowstyle="->", color=COL_VERM, lw=0.8), fontsize=6.9, color=COL_VERM)
    ax.annotate("Sealed end:\n37.32 mV", xy=(60, 37.32), xytext=(43, 18),
                arrowprops=dict(arrowstyle="->", color=COL_VERM, lw=0.8), fontsize=6.9, color=COL_VERM)

    # (d) Squid axon local velocity (5 mm spans to keep finite differences smooth)
    ax = axes[1, 1]
    sp_idx = list(range(5, 61, 5))
    xm_a = [0.5 * (asq["x"][sp_idx[i]] + asq["x"][sp_idx[i+1]]) for i in range(len(sp_idx)-1)]
    va = [5.0 / (asq["tp"][sp_idx[i+1]] - asq["tp"][sp_idx[i]]) for i in range(len(sp_idx)-1)]
    sp_p = list(range(5, 36, 5))
    xm_p = [0.5 * (psq["x"][sp_p[i]] + psq["x"][sp_p[i+1]]) for i in range(len(sp_p)-1)]
    vp = [5.0 / (psq["tp"][sp_p[i+1]] - psq["tp"][sp_p[i]]) for i in range(len(sp_p)-1)]
    ax.plot(xm_a, va, "o-", color=COL_VERM, lw=1.8, ms=4.5, label="Active HH (5 mm span)")
    ax.plot(xm_p, vp, "s--", color=COL_BLUE, lw=1.6, ms=4.5, label="Passive short pulse (5 mm span)")
    v_asym_sq = 2.0 * psq["lam"] / (1.0 / 0.6773)
    ax.axhline(v_asym_sq, color=COL_GREY, lw=1.2, ls=":", label=f"Passive 2*lambda/tau_m = {v_asym_sq:.2f} m/s")
    ax.axvspan(15, 45, color=COL_ORANGE, alpha=0.10, label="25%-75% measurement window")
    ax.set_title("(d) Segment Velocity: Squid Axon (L=60 mm)")
    ax.set_xlabel("Segment midpoint x (mm)")
    ax.set_ylabel("Local velocity v (m/s)")
    ax.set_xlim(5, 60)
    ax.set_ylim(7, 46)
    ax.legend(loc="upper left", frameon=True, framealpha=0.9, fontsize=6.7)
    ax.annotate("41.6 m/s\n(sealed end)", xy=(57.5, va[-1]), xytext=(40.0, 23.0),
                arrowprops=dict(arrowstyle="->", color=COL_VERM, lw=0.8), fontsize=6.8, color=COL_VERM)

    out = os.path.join(FIG_DIR, "fig2_11_r2_atten_vel.png")
    fig.savefig(out)
    plt.close(fig)
    print("Saved", out)


def make_fig2_12():
    ra = load_csv("r2_trial1a_amp.csv")
    rf = load_csv("r2_trial1b_freq.csv")
    rw = load_csv("r2_trial1_waves.csv")

    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.35))
    fig.subplots_adjust(wspace=0.33)

    # (a) Amplitude sweep (active squid)
    ax = axes[0]
    jabs = np.array([abs(fval(r["stim_amp_uA_cm2"])) for r in ra])
    pk0 = np.array([fval(r["peak_x0_mV"]) for r in ra])
    pk30 = np.array([fval(r["peak_x30_mV"]) for r in ra])
    tp15 = np.array([fval(r["tp15_ms"]) for r in ra])
    ax.plot(jabs, pk0, "o--", color=COL_ORANGE, lw=1.4, ms=4.5, label="Peak Vm at x = 0 mm")
    ax.plot(jabs, pk30, "s-", color=COL_VERM, lw=1.8, ms=4.8, label="Peak Vm at x = 30 mm")
    ax.axvline(65, color=COL_GREY, lw=1.0, ls=":")
    ax.set_xscale("log")
    ax.set_title("(a) Pulse Amplitude Sweep")
    ax.set_xlabel("|Jin| (uA/cm2, log scale)")
    ax.set_ylabel("First-wave peak Vm (mV)")
    ax.set_ylim(-76, 56)
    ax.text(23, -40, "Subthreshold\n(passive decay)", fontsize=6.5, color=COL_GREY)
    ax.text(105, -20, "All-or-none:\n33.03 mV\n12.04 m/s", fontsize=6.6, color=COL_VERM)
    ax.legend(loc="upper left", fontsize=6.6, frameon=True, framealpha=0.9)

    # (b) Pulse train interval / frequency sweep (active squid)
    ax = axes[1]
    for pid, col, mk, lbl in [
        (1, COL_BLACK, "o", "Pulse 1 (rested)"),
        (2, COL_BLUE, "s", "Pulse 2"),
        (3, COL_VERM, "^", "Pulse 3"),
    ]:
        sub = [r for r in rf if int(r["pulse"]) == pid]
        iv = np.array([fval(r["interval_ms"]) for r in sub])
        vp = np.array([fval(r["v_peak_ms"]) for r in sub])
        ok = ~np.isnan(vp)
        ax.plot(iv[ok], vp[ok], mk + "-", color=col, lw=1.5, ms=4.8, label=lbl)
    ax.axvspan(4.5, 8.5, color=COL_VERM, alpha=0.10, label="Pulse 2 blocked (2:1)")
    ax.axhline(12.037, color=COL_GREY, lw=0.8, ls=":")
    ax.set_title("(b) 3-Pulse Train Interval Sweep")
    ax.set_xlabel("Inter-pulse interval (ms)")
    ax.set_ylabel("Conduction velocity v_peak (m/s)")
    ax.set_xlim(4.5, 31)
    ax.set_ylim(9.3, 12.75)
    ax.annotate("Supernormal\n12.23 m/s", xy=(20, 12.23), xytext=(20.2, 11.15),
                arrowprops=dict(arrowstyle="->", color=COL_BLUE, lw=0.8), fontsize=6.5, color=COL_BLUE)
    ax.legend(loc="lower right", fontsize=6.4, frameon=True, framealpha=0.9)

    # (c) Multi-wave attenuation in lecturer passive 2 mm cable (APG Jin = -10)
    ax = axes[2]
    for w, col, ls, mk in [
        (1, COL_BLUE, "-", "o"),
        (2, COL_GREEN, "--", "s"),
        (4, COL_PURPLE, ":", "^"),
    ]:
        sub = [r for r in rw if int(r["wave"]) == w]
        xw = np.array([fval(r["x_mm"]) for r in sub])
        pkw = np.array([fval(r["peak_vm_mV"]) for r in sub])
        ax.plot(xw, pkw, mk + ls, color=col, lw=1.5, ms=4.5, label=f"Wave {w} (x=0: {pkw[0]:.1f} mV)")
    ax.set_title("(c) Successive APG Waves (Passive)")
    ax.set_xlabel("Position x (mm)")
    ax.set_ylabel("Wave peak Vm (mV)")
    ax.set_xlim(-0.05, 2.08)
    ax.set_ylim(-65, 42)
    ax.legend(loc="upper right", fontsize=6.6, frameon=True, framealpha=0.9)

    out = os.path.join(FIG_DIR, "fig2_12_r2_stim_trials.png")
    fig.savefig(out)
    plt.close(fig)
    print("Saved", out)


def make_fig2_13():
    rg = load_csv("r2_trial2_geom_ri.csv")
    rt = load_csv("r2_trial3_temp.csv")

    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.0))
    fig.subplots_adjust(hspace=0.36, wspace=0.32)

    # (a) Active radius scaling v vs sqrt(a)
    ax = axes[0, 0]
    sub = [r for r in rg if r["group"] == "active_radius"]
    rad = np.array([fval(r["radius_um"]) for r in sub])
    vp = np.array([fval(r["v_peak_ms"]) for r in sub])
    lam = np.array([fval(r["lambda_mm"]) for r in sub])
    srad = np.sqrt(rad)
    slope = float(np.mean(vp / srad))
    ax.plot(srad, slope * srad, "--", color=COL_GREY, lw=1.3, label=f"Fit v = {slope:.4f} * sqrt(a)")
    ax.plot(srad, vp, "o", color=COL_VERM, ms=5.5, label="Active HH v_peak (CN)")
    ax.set_title("(a) Radius Scaling: v proportional to sqrt(a)")
    ax.set_xlabel("sqrt(a)  (um^(1/2))")
    ax.set_ylabel("Conduction velocity v_peak (m/s)", color=COL_VERM)
    ax.tick_params(axis="y", labelcolor=COL_VERM)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(srad, lam, "s:", color=COL_BLUE, ms=4.0, lw=1.1, label="Length constant lambda (mm)")
    ax2.set_ylabel("Length constant lambda (mm)", color=COL_BLUE)
    ax2.tick_params(axis="y", labelcolor=COL_BLUE)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=6.6, frameon=True, framealpha=0.9)

    # (b) Ri sweep: active velocity & passive amplitude retention
    ax = axes[0, 1]
    sa = [r for r in rg if r["group"] == "active_Ri"]
    sp = [r for r in rg if r["group"] == "passive_Ri"]
    ri_a = np.array([fval(r["Ri_ohm_cm"]) for r in sa])
    vp_a = np.array([fval(r["v_peak_ms"]) for r in sa])
    ret_p = np.array([fval(r["amp_ret_pct"]) for r in sp])
    ri_grid = np.linspace(17.7, 141.6, 100)
    k_ri = float(vp_a[1] * math.sqrt(ri_a[1]))
    ax.plot(ri_grid, k_ri / np.sqrt(ri_grid), "--", color=COL_GREY, lw=1.2, label="1/sqrt(Ri) scaling")
    ax.plot(ri_a, vp_a, "o-", color=COL_VERM, ms=5.5, lw=1.6, label="Active squid v_peak (m/s)")
    ax.set_title("(b) Axoplasmic Resistivity Ri Sweep")
    ax.set_xlabel("Resistivity Ri (ohm*cm)")
    ax.set_ylabel("Active velocity v_peak (m/s)", color=COL_VERM)
    ax.tick_params(axis="y", labelcolor=COL_VERM)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(ri_a, ret_p, "s-", color=COL_BLUE, ms=5.0, lw=1.6, label="Passive 2 mm amp retention (%)")
    ax2.set_ylabel("Passive amp(2 mm)/amp(0) (%)", color=COL_BLUE)
    ax2.tick_params(axis="y", labelcolor=COL_BLUE)
    ax2.set_ylim(0, 40)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=6.6, frameon=True, framealpha=0.9)

    # (c) Temperature sweep on active squid
    ax = axes[1, 0]
    ta = [r for r in rt if r["group"] == "active_squid"]
    tc = np.array([fval(r["temp_C"]) for r in ta])
    vp_t = np.array([fval(r["v_peak_ms"]) for r in ta])
    vc_t = np.array([fval(r["v_cross_ms"]) for r in ta])
    pk_t = np.array([fval(r["peak_mid_mV"]) for r in ta])
    ax.plot(tc, vp_t, "o-", color=COL_VERM, lw=1.8, ms=5.2, label="v_peak (m/s)")
    okc = ~np.isnan(vc_t)
    ax.plot(tc[okc], vc_t[okc], "x", color=COL_BLACK, ms=6.0, label="v_cross (0 mV, NaN at 28 C)")
    ax.plot([18.5], [18.8], "^", color=COL_GREEN, ms=6.5, label="HH (1952) calc 18.8 m/s")
    ax.plot([18.5], [21.2], "v", color=COL_GREEN, ms=6.5, label="HH (1952) meas 21.2 m/s")
    ax.set_title("(c) Temperature Effect: Active Squid Axon")
    ax.set_xlabel("Temperature T (deg C)")
    ax.set_ylabel("Velocity (m/s)", color=COL_VERM)
    ax.tick_params(axis="y", labelcolor=COL_VERM)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(tc, pk_t, "s--", color=COL_BLUE, lw=1.5, ms=4.5, label="Mid-axon peak Vm (mV)")
    ax2.axhline(0.0, color=COL_BLUE, lw=0.7, ls=":")
    ax2.set_ylabel("Mid-axon peak Vm (mV)", color=COL_BLUE)
    ax2.tick_params(axis="y", labelcolor=COL_BLUE)
    ax2.set_ylim(-8, 40)
    ax.set_ylim(10.5, 25.5)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", ncol=1, fontsize=5.8, frameon=True, framealpha=0.92)

    # (d) Temperature sweep on passive 2 mm cable (fixed gm, hotter APG drive)
    ax = axes[1, 1]
    tp_rows = [r for r in rt if r["group"] == "passive_lec_apg"]
    tc_p = np.array([fval(r["temp_C"]) for r in tp_rows])
    vp_p = np.array([fval(r["v_peak_ms"]) for r in tp_rows])
    ret_t = np.array([fval(r["amp_ret_pct"]) for r in tp_rows])
    ax.plot(tc_p, vp_p, "o-", color=COL_VERM, lw=1.8, ms=5.2, label="Passive v_peak (25%-75%)")
    ax.set_title("(d) Temperature Effect: Passive Cable (fixed gm)")
    ax.set_xlabel("APG Temperature T (deg C)")
    ax.set_ylabel("Passive v_peak (m/s)", color=COL_VERM)
    ax.tick_params(axis="y", labelcolor=COL_VERM)
    ax.set_ylim(1.05, 3.05)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(tc_p, ret_t, "s--", color=COL_BLUE, lw=1.6, ms=4.8, label="Amp retention at 2 mm (%)")
    ax2.set_ylabel("amp(2 mm) / amp(0) (%)", color=COL_BLUE)
    ax2.tick_params(axis="y", labelcolor=COL_BLUE)
    ax2.set_ylim(4, 21)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center", fontsize=6.4, frameon=True, framealpha=0.92)

    out = os.path.join(FIG_DIR, "fig2_13_r2_geom_ri_temp.png")
    fig.savefig(out)
    plt.close(fig)
    print("Saved", out)


def make_fig2_14():
    rs = load_csv("r2_trial4a_schemes.csv")
    rl = load_csv("r2_trial4b_length_bc.csv")

    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6))
    fig.subplots_adjust(wspace=0.29)

    # (a) Cable length sweep proving sealed-end jump migrates with L
    ax = axes[0]
    L = np.array([fval(r["L_mm"]) for r in rl])
    v04 = np.array([fval(r["v_seg_04_08_ms"]) for r in rl])
    vpen = np.array([fval(r["v_seg_penult_ms"]) for r in rl])
    vlast = np.array([fval(r["v_seg_last_ms"]) for r in rl])
    ax.plot(L, vlast, "o-", color=COL_VERM, lw=1.9, ms=5.5, label="Terminal segment [L-0.4, L] mm")
    ax.plot(L, vpen, "s--", color=COL_ORANGE, lw=1.5, ms=4.8, label="Penultimate [L-0.8, L-0.4] mm")
    ax.plot(L, v04, "^-", color=COL_BLUE, lw=1.6, ms=5.0, label="Fixed interior [0.4, 0.8] mm")
    ax.axhline(1.422, color=COL_GREY, lw=1.0, ls=":", label="Long-cable [0.4, 0.8] limit (1.42 m/s)")
    ax.set_title("(a) Sealed-End Velocity Jump vs Cable Length L")
    ax.set_xlabel("Passive axon length L (mm), h = 0.4 mm")
    ax.set_ylabel("Segment peak velocity v_seg (m/s)")
    ax.set_xlim(1.0, 6.2)
    ax.set_ylim(0.8, 4.25)
    ax.legend(loc="center right", fontsize=6.7, frameon=True, framealpha=0.9)

    # (b) FTCS vs Crank-Nicolson accuracy & stability boundary (ISS-012)
    ax = axes[1]
    sq_ftcs = [r for r in rs if r["case"] == "squid_active" and r["scheme"] == "FTCS"]
    sq_cn = [r for r in rs if r["case"] == "squid_active" and r["scheme"] == "CN"]
    r_cn = np.array([fval(r["r_diff"]) for r in sq_cn])
    v_cn = np.array([fval(r["v_peak_ms"]) for r in sq_cn])
    r_f_ok = np.array([fval(r["r_diff"]) for r in sq_ftcs if r["stable"] == "1"])
    v_f_ok = np.array([fval(r["v_peak_ms"]) for r in sq_ftcs if r["stable"] == "1"])
    r_f_no = np.array([fval(r["r_diff"]) for r in sq_ftcs if r["stable"] == "0"])
    ax.plot(r_cn, v_cn, "s-", color=COL_BLUE, lw=1.8, ms=5.5, label="Crank-Nicolson (unconditionally stable)")
    ax.plot(r_f_ok, v_f_ok, "o-", color=COL_GREEN, lw=1.8, ms=5.5, label="Explicit FTCS (stable, r <= 0.5)")
    ax.scatter(r_f_no, [11.90] * len(r_f_no), marker="x", s=70, color=COL_VERM, lw=2.2,
               label="FTCS refused (r > 0.5, ISS-012)", zorder=5)
    ax.axvline(0.5, color=COL_VERM, lw=1.3, ls="--", label="Stability limit r = 0.5")
    ax.axvspan(0.5, 8.0, color=COL_VERM, alpha=0.08)
    for row in sq_cn:
        rv = fval(row["r_diff"])
        vv = fval(row["v_peak_ms"])
        dx = row["dx_mm"]
        xoff = 12 if dx == "2.00" else 0
        ax.annotate(f"h={dx} mm", xy=(rv, vv), xytext=(xoff, 7),
                    textcoords="offset points", ha="center", fontsize=6.5, color=COL_BLUE)
    ax.set_xscale("log")
    ax.set_title("(b) FTCS vs Crank-Nicolson (Squid Active, k = 0.01 ms)")
    ax.set_xlabel("Diffusion number r = D*k / h^2 (log scale)")
    ax.set_ylabel("Peak velocity v_peak (m/s)")
    ax.set_xlim(0.055, 8.5)
    ax.set_ylim(11.84, 12.27)
    ax.legend(loc="upper left", fontsize=6.1, frameon=True, framealpha=0.92)

    out = os.path.join(FIG_DIR, "fig2_14_r2_bc_schemes.png")
    fig.savefig(out)
    plt.close(fig)
    print("Saved", out)


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    make_fig2_11()
    make_fig2_12()
    make_fig2_13()
    make_fig2_14()

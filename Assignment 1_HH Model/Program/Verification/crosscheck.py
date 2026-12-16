"""Cross-check of the Free Pascal harness against the independent Python
references (run in CI after the golden-file comparison).

The golden file only proves that HHModel.pas did not change its output; this
script proves that the output agrees with a second implementation written
from the equations. Each check prints PASS or FAIL; the exit code is the
number of failures.

Usage: python crosscheck.py [TestHH_output.txt]
"""

import re
import sys

import numpy as np

import cable_drive_reference as cdr
import hh_reference_apg as apg
import hh_reference_app as app

GOLDEN = sys.argv[1] if len(sys.argv) > 1 else "TestHH_output.txt"
FAILURES = []


def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok:
        FAILURES.append(name)


def golden_lines():
    with open(GOLDEN, encoding="utf-8") as handle:
        return [line.strip() for line in handle]


def number(pattern, text):
    match = re.search(pattern, text)
    if match is None:
        raise ValueError(f"pattern {pattern!r} not found in {text!r}")
    return float(match.group(1))


lines = golden_lines()
method0 = lines[lines.index("--- method 0") + 1 : lines.index("--- method 1")]

# APG: spike count, last inter-spike interval and first peak (coupled RK4)
for line in method0:
    if not line.startswith("J="):
        continue
    jin = int(number(r"J=(-?\d+)", line))
    count = int(number(r"spikes=(\d+)", line))
    out = apg.run(apg.step(jin), 100)
    times = apg.spikes(out)
    check(
        f"APG J={jin} spike count",
        len(times) == count,
        f"FPC {count}, Python {len(times)}",
    )
    if "lastISI=" in line:
        isi_fpc = number(r"lastISI=([\d.]+)", line)
        isi_py = float(np.diff(times)[-1])
        check(
            f"APG J={jin} last ISI",
            abs(isi_fpc - isi_py) <= 0.02,
            f"FPC {isi_fpc:.3f} ms, Python {isi_py:.3f} ms (tol 0.02)",
        )
    if "peak1=" in line:
        peak_fpc = number(r"peak1=(-?[\d.]+)", line)
        peak_py = float(out[:, 1].max()) if jin != -100 else None
        if peak_py is not None and count > 0:
            check(
                f"APG J={jin} peak",
                abs(peak_fpc - peak_py) <= 0.05,
                f"FPC {peak_fpc:.2f} mV, Python {peak_py:.2f} mV (tol 0.05)",
            )

stair_fpc = [
    float(t)
    for t in lines[[l.startswith("staircase") for l in lines].index(True)]
    .split(":")[1]
    .split()
]
stair_py = [float(t) for t in apg.spikes(apg.run(apg.staircase, 61))]
check(
    "APG lecturer staircase spike times",
    len(stair_fpc) == len(stair_py)
    and max(abs(a - b) for a, b in zip(stair_fpc, stair_py)) <= 0.02,
    f"FPC {stair_fpc}, Python {[round(t, 2) for t in stair_py]}",
)

# APP: conduction velocity of the active squid cable (explicit FTCS). The
# Python reference takes the crossing time on the time grid, the harness
# interpolates, so 1 % is allowed.
active = [l for l in lines if l.startswith("cable active:")][0]
vel_fpc = number(r"vel=([\d.]+)", active)
vel_py = float(app.cable(dx=0.1, dt=0.01)["vel"])
check(
    "APP squid velocity (FTCS, h = 1 mm)",
    abs(vel_py - vel_fpc) / vel_fpc <= 0.01,
    f"FPC {vel_fpc:.3f} m/s, Python {vel_py:.3f} m/s (tol 1 %)",
)

# APP: lecturer passive cable driven by the APG waveform, both schemes
drive = cdr.apg_trace(-10.0, 1.0, 61.0, 60.0, 0.01)
for scheme_id, scheme in ((0, "ftcs"), (1, "cn")):
    line = [
        l
        for l in lines
        if l.startswith(f"lecturer passive APG drive scheme {scheme_id}")
    ][0]
    peaks_fpc = [float(p) for p in line.split("peaks")[1].split()]
    _, peaks_py = cdr.cable(5.0, 0.2, 0.04, 0.01, drive, False, scheme)
    diff = max(abs(a - b) for a, b in zip(peaks_fpc, peaks_py))
    check(
        f"APP lecturer passive APG drive ({scheme})",
        diff <= 0.15,
        f"FPC {peaks_fpc}, Python {[float(p) for p in peaks_py]} (max diff {diff:.2f} mV, tol 0.15)",
    )

# Round 2 (ISS-120): passive and active peak-arrival velocities (v = dx / dt_peak)
r2_squid = [l for l in lines if l.startswith("r2 squid active ")][0]
pvel_squid = number(r"peakVel=([\d.]+)", r2_squid)
check(
    "APP squid peak velocity matches crossing velocity",
    abs(pvel_squid - vel_fpc) <= 0.05,
    f"peakVel {pvel_squid:.3f} m/s, crossVel {vel_fpc:.3f} m/s (tol 0.05)",
)

r2_train = [l for l in lines if l.startswith("r2 squid pulse x3 ")][0]
pvel_train = number(r"peakVel=([\d.]+)", r2_train)
check(
    "APP squid pulse x3 first-wave lock",
    abs(pvel_train - pvel_squid) <= 0.02,
    f"train {pvel_train:.3f} m/s, single {pvel_squid:.3f} m/s (tol 0.02)",
)

# Independent FTCS peak times on lecturer passive preset (wave 1, t <= 14 ms)
def passive_wave1_tpeaks(drive_v, length_cm=0.2, dx_cm=0.04, dt=0.01, a_um=5.0, gm=0.6773):
    a = a_um * 1e-4
    ri = 35.4 / (np.pi * a * a)
    cml = 2.0 * np.pi * a
    D = 1000.0 / (ri * cml)
    r = D * dt / (dx_cm ** 2)
    N = int(round(length_cm / dx_cm)) + 1
    nsteps = int(round(14.0 / dt))
    v = np.zeros(N)
    hist = np.empty((nsteps + 1, N))
    v[0] = drive_v[0]
    hist[0] = -(v + 70.0)
    for k in range(nsteps):
        vg = np.concatenate(([v[1]], v, [v[-2]]))
        lap = vg[:-2] - 2.0 * v + vg[2:]
        v = v + r * lap - dt * gm * v
        v[0] = drive_v[k + 1]
        hist[k + 1] = -(v + 70.0)
    tps = []
    for j in range(N):
        y = hist[:, j]
        i = int(np.argmax(y))
        if 0 < i < nsteps:
            den = y[i - 1] - 2.0 * y[i] + y[i + 1]
            delta = 0.5 * (y[i - 1] - y[i + 1]) / den if den < -1e-15 else 0.0
            tps.append((i + delta) * dt)
        else:
            tps.append(i * dt)
    return tps

r2_lec = [l for l in lines if l.startswith("r2 lecturer passive peakVel=")][0]
tp_fpc = [float(x) for x in r2_lec.split("tpeaks")[1].split("vsegs")[0].split()]
tp_py = passive_wave1_tpeaks(drive, 0.2)
tp_diff = max(abs(a - b) for a, b in zip(tp_fpc, tp_py))
check(
    "APP lecturer passive wave-1 parabolic t_peak",
    tp_diff <= 0.005,
    f"max diff {tp_diff:.5f} ms (tol 0.005)",
)
pvel_lec_fpc = number(r"peakVel=([\d.]+)", r2_lec)
pvel_lec_py = 10.0 * (0.16 - 0.04) / (tp_py[4] - tp_py[1])
check(
    "APP lecturer passive peakVel (25%-75%)",
    abs(pvel_lec_fpc - pvel_lec_py) <= 0.02,
    f"FPC {pvel_lec_fpc:.3f} m/s, Python {pvel_lec_py:.3f} m/s (tol 0.02)",
)

# Round 2c (ISS-125): exact-divisor dx sweeps and delay curve consistency
expected_sweeps = {
    "r2c sweep lec ftcs:": "0.20 0.25 0.40 0.50 1.00",
    "r2c sweep lec cn:": "0.10 0.20 0.25 0.40 0.50 1.00",
    "r2c sweep squid ftcs:": "1.00 1.50 2.00 3.00",
    "r2c sweep squid cn:": "0.50 1.00 1.50 2.00 3.00",
}
for prefix, exp in expected_sweeps.items():
    hit = [l for l in lines if l.startswith(prefix)]
    got = hit[0].split(":", 1)[1].strip() if hit else ""
    check(f"APP dx sweep list ({prefix[:-1]})", got == exp, f"got {got!r}, exp {exp!r}")

# Verify sum(dt_seg) == dt_tot and independent Python check on dx=0.20 & 0.40 mm
for dx_str, dx_cm in (("0.20", 0.02), ("0.40", 0.04)):
    r2c_line = [l for l in lines if l.startswith(f"r2c lec dx={dx_str} ")][0]
    dt_tot_fpc = number(r"dtTot=([\d.]+)", r2c_line)
    sum_dt_fpc = number(r"sumDt=([\d.]+)", r2c_line)
    dt_end_fpc = number(r"dtEnd=([\d.]+)", r2c_line)
    check(
        f"APP lecturer dx={dx_str} sum(dt_seg) == dt_tot",
        abs(sum_dt_fpc - dt_tot_fpc) <= 0.0005,
        f"sumDt {sum_dt_fpc:.4f} ms, dtTot {dt_tot_fpc:.4f} ms",
    )
    tp_dx_py = passive_wave1_tpeaks(drive, 0.2, dx_cm=dx_cm)
    dt_tot_py = tp_dx_py[-1] - tp_dx_py[0]
    dt_end_py = tp_dx_py[-1] - tp_dx_py[-2]
    check(
        f"APP lecturer dx={dx_str} dtTot & dtEnd vs Python",
        abs(dt_tot_fpc - dt_tot_py) <= 0.006 and abs(dt_end_fpc - dt_end_py) <= 0.006,
        f"FPC ({dt_tot_fpc:.4f}, {dt_end_fpc:.4f}), Py ({dt_tot_py:.4f}, {dt_end_py:.4f})",
    )

# Verify active squid dx sweep consistency (sum(dt_seg) == dt_tot and ret > 100%)
for r2c_sq in [l for l in lines if l.startswith("r2c squid dx=")]:
    dx_s = r2c_sq.split("dx=")[1].split()[0]
    dt_tot_s = number(r"dtTot=([\d.]+)", r2c_sq)
    sum_dt_s = number(r"sumDt=([\d.]+)", r2c_sq)
    ret_s = number(r"ret=([\d.]+)", r2c_sq)
    pvel_s = number(r"peakVel=([\d.]+)", r2c_sq)
    check(
        f"APP squid dx={dx_s} delay consistency & regeneration",
        abs(sum_dt_s - dt_tot_s) <= 0.0005 and ret_s > 100.0 and 10.5 <= pvel_s <= 13.0,
        f"sumDt={sum_dt_s:.4f}, dtTot={dt_tot_s:.4f}, ret={ret_s:.2f}%, v={pvel_s:.3f} m/s",
    )

# Round 2d (ISS-126): passive 5 mm & 50 mm sweeps and 50 mm node probe verification
expected_r2d = {
    "r2d sweep len5 ftcs:": "0.25 0.50 1.00 1.25 2.50",
    "r2d sweep len5 cn:": "0.20 0.25 0.50 1.00 1.25 2.50",
    "r2d sweep len50 ftcs:": "1.00 2.00 2.50 5.00 10.00",
    "r2d sweep len50 cn:": "0.50 1.00 2.00 2.50 5.00 10.00",
}
for prefix, exp in expected_r2d.items():
    hit = [l for l in lines if l.startswith(prefix)]
    got = hit[0].split(":", 1)[1].strip() if hit else ""
    check(f"APP passive dx sweep list ({prefix[:-1]})", got == exp, f"got {got!r}, exp {exp!r}")

tp50_py = passive_wave1_tpeaks(drive, 5.0, dx_cm=0.1, a_um=238.0)
probe_xs = [0, 1, 10, 20, 30, 40, 50]
probe_lines = [l for l in lines if l.startswith("r2d passive50 probe ")]
check("APP passive 50 mm probe count", len(probe_lines) == 7, f"got {len(probe_lines)}")
prev_t = -1.0
prev_dt = -1.0
prev_vp = 1e9
max_tp50_err = 0.0
mono_ok = True
for idx, pl in zip(probe_xs, probe_lines):
    vp = number(r"Vpeak=(-?[\d.]+)", pl)
    amp = number(r"amp=(-?[\d.]+)", pl)
    tp = number(r"tpeak=([\d.]+)", pl)
    dt_c = number(r"dtcum=([\d.]+)", pl)
    err = abs(tp - tp50_py[idx])
    max_tp50_err = max(max_tp50_err, err)
    if not (vp < prev_vp and amp > 0.05 and tp > prev_t and dt_c > prev_dt and abs((tp - tp50_py[0]) - dt_c) <= 0.006):
        mono_ok = False
    prev_vp, prev_t, prev_dt = vp, tp, dt_c
check(
    "APP passive 50 mm probes monotonic & match Python FTCS",
    mono_ok and max_tp50_err <= 0.006,
    f"monotonic={mono_ok}, max |dt_peak|={max_tp50_err:.5f} ms (tol 0.006)",
)

# Round 2f (ISS-128): passive 10 mm (26 nodes) & 20 mm (51 nodes) sweeps and 10 mm probes
expected_r2f = {
    "r2f sweep len10 ftcs:": "0.40 0.50 1.00 2.00",
    "r2f sweep len10 cn:": "0.20 0.40 0.50 1.00 2.00",
    "r2f sweep len20 ftcs:": "0.40 0.50 1.00 2.00 4.00",
    "r2f sweep len20 cn:": "0.20 0.40 0.50 1.00 2.00 4.00",
}
for prefix, exp in expected_r2f.items():
    hit = [l for l in lines if l.startswith(prefix)]
    got = hit[0].split(":", 1)[1].strip() if hit else ""
    check(f"APP passive dx sweep list ({prefix[:-1]})", got == exp, f"got {got!r}, exp {exp!r}")

r2f_sum = [l for l in lines if l.startswith("r2f passive10 summary:")][0]
dt_tot_10 = number(r"dtTot=([\d.]+)", r2f_sum)
sum_dt_10 = number(r"sumDt=([\d.]+)", r2f_sum)
ret_10 = number(r"ret=([\d.]+)", r2f_sum)
check(
    "APP passive 10 mm sum(dt_seg) == dt_tot & attenuation",
    abs(sum_dt_10 - dt_tot_10) <= 0.0005 and 4.0 <= ret_10 <= 5.5,
    f"sumDt={sum_dt_10:.4f}, dtTot={dt_tot_10:.4f}, ret={ret_10:.2f}%",
)

tp10_py = passive_wave1_tpeaks(drive, 1.0, dx_cm=0.04, a_um=50.0)
probe10_idxs = [0, 5, 10, 15, 20, 25]
probe10_lines = [l for l in lines if l.startswith("r2f passive10 probe ")]
check("APP passive 10 mm probe count", len(probe10_lines) == 6, f"got {len(probe10_lines)}")
prev_t10, prev_dt10, prev_vp10, max_tp10_err, mono10_ok = -1.0, -1.0, 1e9, 0.0, True
for idx, pl in zip(probe10_idxs, probe10_lines):
    vp = number(r"Vpeak=(-?[\d.]+)", pl)
    amp = number(r"amp=(-?[\d.]+)", pl)
    tp = number(r"tpeak=([\d.]+)", pl)
    dt_c = number(r"dtcum=([\d.]+)", pl)
    max_tp10_err = max(max_tp10_err, abs(tp - tp10_py[idx]))
    if not (vp < prev_vp10 and amp > 0.05 and tp > prev_t10 and dt_c > prev_dt10 and abs((tp - tp10_py[0]) - dt_c) <= 0.006):
        mono10_ok = False
    prev_vp10, prev_t10, prev_dt10 = vp, tp, dt_c
check(
    "APP passive 10 mm probes monotonic & match Python FTCS",
    mono10_ok and max_tp10_err <= 0.006,
    f"monotonic={mono10_ok}, max |dt_peak|={max_tp10_err:.5f} ms (tol 0.006)",
)

print(f"\n{len(FAILURES)} failure(s)")
sys.exit(len(FAILURES))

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

print(f"\n{len(FAILURES)} failure(s)")
sys.exit(len(FAILURES))

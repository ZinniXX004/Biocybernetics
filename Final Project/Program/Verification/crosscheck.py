"""Cross-check of the Free Pascal harness against an independent Python
implementation (run in CI after the golden-file comparison).

The golden file only proves that ShoulderModel.pas did not change its output.
This script rebuilds the model from the equations of the report with a
different integrator (classic fourth-order Runge-Kutta on the state vector
[theta, omega] instead of the Runge-Kutta-Nystroem form) and compares the
numbers printed by TestShoulder. Each check prints PASS or FAIL. The exit
code is the number of failures.

Usage: python crosscheck.py [TestShoulder_output.txt]
"""

import math
import re
import sys

GOLDEN = sys.argv[1] if len(sys.argv) > 1 else "TestShoulder_output.txt"
FAILURES = []

G = 9.81
BW, BH = 74.0, 1.71
MASS_PERCENT = 2.8 + 1.6 + 0.6  # Dempster, upper arm + lower arm + hand
LENGTH_PERCENT = 17.20 + 15.70 + 5.75
TARGETS = {"Sagittal": (17.4, 0.76), "Frontal": (30.0, 0.76)}
# Frontal reference r = A (1 - cos 2 pi f t) stays in 0..2A, so it never
# asks the arm to cross the body (ISS-116).
REFERENCES = {
    "Sagittal": (math.sin, 30.0),
    "Frontal": (lambda x: 1.0 - math.cos(x), 10.0),
}
# Rigid inelastic body stop: only the frontal plane meets the trunk, at 0 deg.
BODY_STOP_DEG = {"Sagittal": None, "Frontal": 0.0}


def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok:
        FAILURES.append(name)


def text():
    with open(GOLDEN, encoding="utf-8") as handle:
        return handle.read()


def number(pattern, source):
    match = re.search(pattern, source)
    if match is None:
        raise ValueError(f"pattern {pattern!r} not found")
    return float(match.group(1))


class Arm:
    def __init__(self):
        self.m = MASS_PERCENT * BW / 100.0
        self.l = LENGTH_PERCENT * BH / 100.0
        self.io = self.m * self.l**2 / 3.0
        self.gm = self.m * G * self.l / 2.0

    def accel(self, theta, omega, tau, c, k):
        return (tau - self.gm * math.sin(theta) - c * omega - k * theta) / self.io

    def rk4(self, theta, omega, tau, c, k, dt):
        """Classic RK4 on the first-order system, torque held over the step."""

        def f(th, om):
            return om, self.accel(th, om, tau, c, k)

        a1, b1 = f(theta, omega)
        a2, b2 = f(theta + 0.5 * dt * a1, omega + 0.5 * dt * b1)
        a3, b3 = f(theta + 0.5 * dt * a2, omega + 0.5 * dt * b2)
        a4, b4 = f(theta + dt * a3, omega + dt * b3)
        return (
            theta + dt / 6.0 * (a1 + 2 * a2 + 2 * a3 + a4),
            omega + dt / 6.0 * (b1 + 2 * b2 + 2 * b3 + b4),
        )


def free_response_wn_zeta(arm, c, k, release_deg=30.0, dt=1.0e-4, t_end=6.0):
    """Release test, then wn from the period between two successive peaks
    (not from the crossings used in Pascal) and zeta from their ratio."""
    theta, omega = math.radians(release_deg), 0.0
    peaks = []
    prev_omega = omega
    t = 0.0
    while t < t_end and len(peaks) < 2:
        theta_new, omega_new = arm.rk4(theta, omega, 0.0, c, k, dt)
        t += dt
        if prev_omega != 0.0 and omega_new * omega < 0.0:
            frac = omega / (omega - omega_new)
            peaks.append(
                (
                    t - dt + frac * dt,
                    abs(math.degrees(theta + frac * (theta_new - theta))),
                )
            )
        prev_omega = omega
        theta, omega = theta_new, omega_new
    (t1, x1), (t2, x2) = peaks
    # t1: first extremum beyond rest (half a damped period), t2: next one
    td = 2.0 * (t2 - t1)
    delta = math.log(x1 / x2)  # decrement over half a period
    zeta = delta / math.sqrt(math.pi**2 + delta**2)
    wd = 2.0 * math.pi / td
    return wd / math.sqrt(1.0 - zeta**2), zeta


def track(
    arm,
    c,
    k,
    plane,
    gains,
    freq=0.25,
    t_end=8.0,
    dt=1.0e-3,
    adapt=False,
    eta=(5.0, 5.0, 0.05),
    gmin=(0.0, 0.0, 0.0),
    gmax=(60.0, 80.0, 3.0),
    start_deg=0.0,
    ref_override=None,
    stop_override=None,
):
    func, amp = REFERENCES[plane] if ref_override is None else ref_override
    stop_deg = BODY_STOP_DEG[plane] if stop_override is None else stop_override
    stop = None if stop_deg is None else math.radians(stop_deg)
    contacts = 0
    kp, ki, kd = gains
    theta = math.radians(start_deg)
    if stop is not None and theta < stop:
        theta = stop
    omega = ie = 0.0
    steps = round(t_end / dt)
    cycle_steps = max(1, round(1.0 / (freq * dt)))
    sum_e2 = 0.0
    e_old = None
    gkp = gki = gkd = 0.0
    n_in = 0
    for i in range(steps + 1):
        t = i * dt
        e = amp * func(2.0 * math.pi * freq * t) - math.degrees(theta)
        if e_old is None:
            e_old = e
        de = (e - e_old) / dt
        e_old = e
        ie += e * dt
        tau = kp * e + ki * ie + kd * de
        sum_e2 += e * e
        gkp -= e * e
        gki -= e * ie
        gkd -= e * de
        n_in += 1
        if n_in >= cycle_steps or (i == steps and 2 * n_in >= cycle_steps):
            if adapt:
                kp = min(max(kp - eta[0] * gkp / n_in, gmin[0]), gmax[0])
                ki = min(max(ki - eta[1] * gki / n_in, gmin[1]), gmax[1])
                kd = min(max(kd - eta[2] * gkd / n_in, gmin[2]), gmax[2])
            gkp = gki = gkd = 0.0
            n_in = 0
        if i < steps:
            theta, omega = arm.rk4(theta, omega, tau, c, k, dt)
            if stop is not None and theta < stop:
                theta = stop
                omega = max(omega, 0.0)
                contacts += 1
    return math.sqrt(sum_e2 / (steps + 1)), (kp, ki, kd), contacts


def passive_lowest(arm, c, k, stop_deg, release_deg=30.0, dt=1.0e-3, t_end=6.0):
    """Passive release from rest; returns the lowest angle (deg) and the
    number of steps clamped by the body stop (stop_deg None = no stop)."""
    theta = math.radians(release_deg)
    omega = 0.0
    lowest = theta
    contacts = 0
    stop = None if stop_deg is None else math.radians(stop_deg)
    for _ in range(round(t_end / dt)):
        theta, omega = arm.rk4(theta, omega, 0.0, c, k, dt)
        if stop is not None and theta < stop:
            theta = stop
            omega = max(omega, 0.0)
            contacts += 1
        lowest = min(lowest, theta)
    return math.degrees(lowest), contacts


def passive_rebound_peak(arm, c, k, stop_deg, e, release_deg=30.0, dt=1.0e-3, t_end=6.0):
    """Passive release with restitution e at stop_deg; returns first bounce peak (deg)
    and lowest angle (deg)."""
    theta = math.radians(release_deg)
    omega = 0.0
    lowest = theta
    stop = math.radians(stop_deg)
    waiting = False
    first_peak = 0.0
    for _ in range(round(t_end / dt)):
        theta, omega = arm.rk4(theta, omega, 0.0, c, k, dt)
        if theta < stop:
            theta = stop
            if omega < 0.0:
                omega = -e * omega
                if not waiting and first_peak == 0.0 and omega > 0.0:
                    waiting = True
        elif waiting:
            deg = math.degrees(theta)
            if deg > first_peak:
                first_peak = deg
            if omega <= 0.0:
                waiting = False
        lowest = min(lowest, theta)
    return first_peak, math.degrees(lowest)


def static_angle(arm, k, tau):
    theta = 0.0
    for _ in range(50):
        f = arm.gm * math.sin(theta) + k * theta - tau
        theta -= f / (arm.gm * math.cos(theta) + k)
    return math.degrees(theta)


def main():
    out = text()
    arm = Arm()
    check(
        "arm mass",
        abs(arm.m - number(r"C1 Dempster: m = ([\d.]+)", out)) < 5e-5,
        f"{arm.m:.6f} kg",
    )
    check(
        "arm Io",
        abs(
            arm.io
            - number(r"C1 Dempster: m = [\d.]+ kg, Ig = [\d.]+, Io = ([\d.]+)", out)
        )
        < 5e-7,
        f"{arm.io:.6f} kg m^2",
    )
    params = {}
    for plane, (k_lit, zeta_lit) in TARGETS.items():
        c = number(rf"C5 {plane} result: C = ([\d.]+)", out)
        k = number(rf"C5 {plane} result: C = [\d.]+ N m s/rad, k = ([\d.]+)", out)
        params[plane] = (c, k)
        wn_target = math.sqrt((k_lit + arm.gm) / arm.io)
        wn_lin = math.sqrt((k + arm.gm) / arm.io)
        zeta_lin = c / (2.0 * math.sqrt((k + arm.gm) * arm.io))
        check(
            f"{plane} linearised wn of the identified C, k",
            abs(wn_lin - wn_target) / wn_target < 2e-3,
            f"{wn_lin:.5f} (target {wn_target:.5f})",
        )
        check(
            f"{plane} linearised zeta of the identified C, k",
            abs(zeta_lin - zeta_lit) < 2e-3,
            f"{zeta_lin:.5f} (target {zeta_lit})",
        )
        wn, zeta = free_response_wn_zeta(arm, c, k)
        check(
            f"{plane} identified C, k reproduce wn",
            abs(wn - wn_target) / wn_target < 2e-3,
            f"wn = {wn:.5f} (target {wn_target:.5f})",
        )
        check(
            f"{plane} identified C, k reproduce zeta",
            abs(zeta - zeta_lit) < 2e-3,
            f"zeta = {zeta:.5f} (target {zeta_lit})",
        )
    c, k = params["Sagittal"]
    st = static_angle(arm, k, 5.0)
    check(
        "static angle under 5 N m",
        abs(st - number(r"static solution = ([\d.]+)", out)) < 1e-5,
        f"{st:.6f} deg",
    )
    defaults = {"Sagittal": (10.0, 40.0, 0.1), "Frontal": (10.0, 5.0, 1.0)}
    for plane, gains in defaults.items():
        c, k = params[plane]
        rmse, _, contacts = track(arm, c, k, plane, gains)
        ref = number(rf"C7 {plane} 0.25 Hz: RMSE = ([\d.]+)", out)
        check(
            f"{plane} tracking RMSE at 0.25 Hz",
            abs(rmse - ref) < 1e-4,
            f"{rmse:.6f} vs {ref:.6f} deg",
        )
        check(
            f"{plane} tracking at 0.25 Hz never reaches the body stop",
            contacts == 0,
            f"{contacts} contact steps",
        )
        _, end_gains, _ = track(
            arm, c, k, plane, gains, freq=1.0, t_end=20.0, adapt=True
        )
        ref_kp = number(rf"C9 {plane} end gains Kp = ([\d.]+)", out)
        check(
            f"{plane} adapted Kp after 20 s at 1 Hz",
            abs(end_gains[0] - ref_kp) < 2e-3 * ref_kp,
            f"{end_gains[0]:.4f} vs {ref_kp:.4f}",
        )
    c, k = params["Frontal"]
    free_low, _ = passive_lowest(arm, c, k, None)
    ref_low = -number(r"lowest angle without stop = -([\d.]+)", out)
    check(
        "Frontal free release from 30 deg undershoots 0 deg",
        free_low < 0.0 and abs(free_low - ref_low) < 1e-3,
        f"{free_low:.6f} vs {ref_low:.6f} deg",
    )
    stop_low, stop_hits = passive_lowest(arm, c, k, BODY_STOP_DEG["Frontal"])
    check(
        "Frontal release with the body stop never goes below 0 deg",
        stop_low == 0.0 and stop_hits > 0,
        f"lowest {stop_low:.6f} deg, {stop_hits} steps on the stop",
    )
    # Round 2 cross-checks (C14, ISS-170..175)
    c_low = 2.0 * 0.15 * math.sqrt((k + arm.gm) * arm.io)
    peak_py, low_py = passive_rebound_peak(arm, c_low, k, 0.0, 0.50)
    ref_peak = number(r"first bounce peak = ([\d.]+)", out)
    check(
        "Frontal rebound peak (zeta=0.15, e=0.50)",
        low_py >= 0.0 and abs(peak_py - ref_peak) < 5e-3,
        f"{peak_py:.6f} vs {ref_peak:.6f} deg",
    )
    cs, ks = params["Sagittal"]
    rmse_s_st, _, _ = track(arm, cs, ks, "Sagittal", defaults["Sagittal"], start_deg=-30.0)
    ref_s_st = number(r"C14 start angle sagittal -30 deg: RMSE = ([\d.]+)", out)
    check(
        "Sagittal tracking RMSE from start -30 deg",
        abs(rmse_s_st - ref_s_st) < 5e-4,
        f"{rmse_s_st:.6f} vs {ref_s_st:.6f} deg",
    )
    rmse_f_st, _, _ = track(arm, c, k, "Frontal", defaults["Frontal"], start_deg=45.0)
    ref_f_st = number(r"C14 start angle frontal 45 deg: RMSE = ([\d.]+)", out)
    check(
        "Frontal tracking RMSE from start 45 deg",
        abs(rmse_f_st - ref_f_st) < 5e-4,
        f"{rmse_f_st:.6f} vs {ref_f_st:.6f} deg",
    )
    rmse_f_05, _, _ = track(arm, c, k, "Frontal", defaults["Frontal"], freq=0.50)
    ref_f_05 = number(r"C14 unequal freq frontal f = 0.50 Hz RMSE = ([\d.]+)", out)
    check(
        "Frontal independent frequency 0.50 Hz RMSE",
        abs(rmse_f_05 - ref_f_05) < 1e-4,
        f"{rmse_f_05:.6f} vs {ref_f_05:.6f} deg",
    )
    # C15 (ISS-178): centered symmetric frontal reference with phase shift and -4.5 deg stop
    rmse_c90, _, cnt_c90 = track(
        arm, c, k, "Frontal", defaults["Frontal"],
        start_deg=4.0,
        ref_override=(lambda ph: math.sin(ph + math.pi / 2.0), 4.0),
        stop_override=-4.5,
    )
    ref_c90 = number(r"C15 centered frontal 90 deg .*?: RMSE = ([\d.]+)", out)
    check(
        "Centered frontal 90 deg (A=4, stop=-4.5) RMSE",
        abs(rmse_c90 - ref_c90) < 1e-4 and cnt_c90 == 0,
        f"{rmse_c90:.6f} vs {ref_c90:.6f} deg, contacts={cnt_c90}",
    )
    rmse_c0, _, cnt_c0 = track(
        arm, c, k, "Frontal", defaults["Frontal"],
        start_deg=0.0,
        ref_override=(math.sin, 4.0),
        stop_override=-4.5,
    )
    ref_c0 = number(r"C15 centered frontal 0 deg .*?: RMSE = ([\d.]+)", out)
    check(
        "Centered frontal 0 deg (A=4, stop=-4.5) RMSE",
        abs(rmse_c0 - ref_c0) < 1e-4 and cnt_c0 == 0,
        f"{rmse_c0:.6f} vs {ref_c0:.6f} deg, contacts={cnt_c0}",
    )
    # C16 (ISS-190): unstopped passive frontal clearance governed purely by C and k
    lit180_low, _ = passive_lowest(arm, c, k, None, release_deg=180.0)
    ref_lit180 = -number(r"C16 unstopped lit .*?min\(180\) = -([\d.]+)", out)
    check(
        "Unstopped frontal lit 180 deg clears -4.5 deg",
        lit180_low > -4.5 and abs(lit180_low - ref_lit180) < 1e-3,
        f"{lit180_low:.6f} vs {ref_lit180:.6f} deg",
    )
    c_crit = 2.0 * 1.0 * math.sqrt((k + arm.gm) * arm.io)
    crit30_low, _ = passive_lowest(arm, c_crit, k, None, release_deg=30.0)
    check(
        "Unstopped frontal critical damping (zeta=1.0) stays >= 0 deg",
        crit30_low >= -1e-6,
        f"{crit30_low:.6f} deg",
    )
    # C17 (ISS-192): independent RK4 cross-check of exponential passive frontal drop (90 deg)
    # and wide centered active tracking (A_fro = 10 deg) from (0, 0)
    th = math.radians(90.0)
    om = 0.0
    th_lim = math.radians(-5.0)
    c_exp, k1_exp, k2_exp = 2.0, 10.0, 20.0
    dt = 1.0e-3
    def exp_tau(tr, wr):
        ex = max(-60.0, min(60.0, -k2_exp * (tr - th_lim)))
        return -c_exp * wr + k1_exp * math.exp(ex)
    def exp_rhs(tr, wr):
        return wr, (-arm.gm * math.sin(tr) + exp_tau(tr, wr)) / arm.io
    min_exp_deg = 90.0
    peak_exp_tau = -1e9
    for step_i in range(6001):
        min_exp_deg = min(min_exp_deg, math.degrees(th))
        peak_exp_tau = max(peak_exp_tau, exp_tau(th, om))
        if step_i < 6000:
            k1t, k1w = exp_rhs(th, om)
            k2t, k2w = exp_rhs(th + 0.5 * dt * k1t, om + 0.5 * dt * k1w)
            k3t, k3w = exp_rhs(th + 0.5 * dt * k2t, om + 0.5 * dt * k2w)
            k4t, k4w = exp_rhs(th + dt * k3t, om + dt * k3w)
            th += dt * (k1t + 2.0 * k2t + 2.0 * k3t + k4t) / 6.0
            om += dt * (k1w + 2.0 * k2w + 2.0 * k3w + k4w) / 6.0
    ref_exp_peak = number(r"C17 exp frontal 90 deg drop \(C=2\.0.*?peak tau_pas = ([\d.]+)", out)
    ref_exp_min = -number(r"C17 exp frontal 90 deg drop \(C=2\.0.*?min angle = -([\d.]+)", out)
    check(
        "Exponential frontal 90 deg drop peak passive torque (k2=20)",
        abs(peak_exp_tau - ref_exp_peak) < 5e-3,
        f"{peak_exp_tau:.4f} vs {ref_exp_peak:.4f} N m",
    )
    check(
        "Exponential frontal 90 deg drop min angle clears -10.5 deg",
        min_exp_deg > -10.5 and abs(min_exp_deg - ref_exp_min) < 5e-3,
        f"{min_exp_deg:.4f} vs {ref_exp_min:.4f} deg",
    )
    rmse_w0, _, _ = track(
        arm, c, k, "Frontal", defaults["Frontal"],
        start_deg=0.0,
        ref_override=(math.sin, 10.0),
        stop_override=-10.5,
    )
    ref_w0 = number(r"C17 wide active A=10 start=0: ph0 RMSE = ([\d.]+)", out)
    check(
        "Wide centered active frontal A=10 ph=0 start=0 RMSE",
        abs(rmse_w0 - ref_w0) < 2e-4 and rmse_w0 < 0.75,
        f"{rmse_w0:.6f} vs {ref_w0:.6f} deg",
    )
    print(f"Failures: {len(FAILURES)}")
    return len(FAILURES)


if __name__ == "__main__":
    sys.exit(main())

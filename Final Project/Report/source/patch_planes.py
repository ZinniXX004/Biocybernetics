"""Report changes for the plane choice of the real-time runs (sagittal only,
frontal only or both, user feedback 2026-12-01). Each replacement must
match once."""

P2, P3, PF = "report_part2.md", "report_part3.md", "figs.py"


def rep(text, old, new, name):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{name}: {n} matches for {old[:70]!r}")
    return text.replace(old, new)


p2 = open(P2, encoding="utf-8").read()
p2 = rep(
    p2,
    "The root column has two real-time runs of both planes, which last until Stop is pressed. Start active tracks "
    "the reference with the PID loop; StartLive reads the same inputs as the batch runs (subject, settings, $C$ "
    "and $k$, reference, gains and, if ticked, the adaptation settings of tab 3), checks them, and creates one "
    "TTrackStepper per plane. Start passive is the passive movement test of Problem 2 in real time: both arms "
    "are released from the release angle of tab 1",
    "The root column has two real-time runs, which last until Stop is pressed, and a radio group that chooses "
    "the sagittal plane only, the frontal plane only or both planes for either run, the same three choices as "
    "the Sagittal, Frontal and Sag-Front batch runs of tab 2. Start active tracks the reference with the PID "
    "loop; StartLive reads the same inputs as the batch runs (subject, settings, $C$ and $k$, reference, gains "
    "and, if ticked, the adaptation settings of tab 3) for the chosen planes, checks them, and creates one "
    "TTrackStepper per chosen plane. A plane that is not chosen has no stepper, its arm stays at rest in the 3D "
    "view and its curves are not drawn, and the transversal phase angle of tab 4 is only drawn when both planes "
    "run. Start passive is the passive movement test of Problem 2 in real time: the arm is released in the "
    "chosen planes from the release angle of tab 1",
    P2,
)
p2 = rep(
    p2,
    "During the real-time run the 3D arm moves with the clock, both planes together, and every chart that belongs "
    "to the movement follows it.",
    "During the real-time run the 3D arm moves with the clock in the chosen planes, and every chart that belongs "
    "to the movement follows it. With one plane chosen the arm moves only in that plane, which shows the "
    "flexion and the abduction of Problems 3 and 4 one at a time.",
    P2,
)
p2 = rep(
    p2,
    "Start passive releases both arms from $30^\\circ$ (Figure 2.14).",
    "Start passive with both planes chosen releases the arm from $30^\\circ$ in both planes (Figure 2.14).",
    P2,
)
p2 = rep(
    p2,
    "Figure 2.14. Start passive: both arms released from $30^\\circ$ in real time, tab 1 with the passive chart "
    "and the error chart with the running RMSE.",
    "Figure 2.14. Start passive with both planes chosen: the arm released from $30^\\circ$ in real time, tab 1 "
    "with the passive chart and the error chart with the running RMSE.",
    P2,
)
open(P2, "w", encoding="utf-8").write(p2)

p3 = open(P3, encoding="utf-8").read()
p3 = rep(
    p3,
    "moves in real time with both planes until Stop is pressed, actively with the PID loop or passively as a "
    "released arm,",
    "moves in real time in the sagittal plane, the frontal plane or both until Stop is pressed, actively with the "
    "PID loop or passively as a released arm,",
    P3,
)
open(P3, "w", encoding="utf-8").write(p3)

pf = open(PF, encoding="utf-8").read()
pf = rep(
    pf,
    '"ph_live_passive.png": "Start passive (release 30 deg on tab 1), tab 1 visible with the passive chart,\\n"',
    '"ph_live_passive.png": "Both planes chosen, Start passive (release 30 deg on tab 1),\\n"\n'
    '    "tab 1 visible with the passive chart,\\n"',
    PF,
)
open(PF, "w", encoding="utf-8").write(pf)
print("patched")

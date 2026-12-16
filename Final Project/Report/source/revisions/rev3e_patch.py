"""Revision 3e of the Final Project report (Round 3, 14/12/2026 feedback, ISS-192 & ISS-193),
patched into the student's Word master copy in place.

Workflow:
  1. python revisions/rev3e_patch.py --gen-md "<out.md>"
       extracts all 39 existing Section 2.2 Pascal code listings at exact current
       line numbers from Program/{ShoulderModel,Unit1,ArmView}.pas.
  2. pandoc "<out.md>" -f markdown-implicit_figures -o "<out.docx>" \
       --reference-doc="<master.docx>"
  3. python revisions/rev3e_patch.py --apply "<master.docx>" "<out.docx>" "<patched.docx>"
       updates all 39 Section 2.2 listings to current line numbers, appends the
       ISS-192 and ISS-193 rows to Table R.1, preserves Sections R.1 through R.4
       (including the student's manual Section R.4 and Figures R.29 to R.31)
       byte-for-byte untouched, and appends Section R.5 (explanatory prose,
       Tables R.6 and R.7 at 11 pt TNR, Figures R.32 to R.39, and a dedicated
       explanatory paragraph for every figure).

Strict constraints:
  - All data tables at 11 pt Times New Roman (w:sz="22").
  - Zero em dash (U+2014) and zero en dash (U+2013) anywhere.
  - Strict ECMA-376 element ordering, unique wp:docPr and pic:cNvPr IDs.
"""
import csv
import os
import shutil
import sys
import zipfile
from lxml import etree

REV_DIR = os.path.dirname(os.path.abspath(__file__))
if REV_DIR not in sys.path:
    sys.path.insert(0, REV_DIR)

import rev3c_patch as r3c  # noqa: E402

W = r3c.W
WP = r3c.WP
PIC = r3c.PIC
NSMAP_ATTRS = r3c.NSMAP_ATTRS
SRC_DIR = r3c.SRC_DIR
FIG_DIR = r3c.FIG_DIR
DATA_DIR = r3c.DATA_DIR
q = r3c.q
wtext = r3c.wtext
fail = r3c.fail
xml_el = r3c.xml_el
check_no_dashes = r3c.check_no_dashes


REV_ROWS_R3 = [
    [
        "ISS-192",
        "Exponential passive frontal torque k1*exp(-k2*(theta-theta_lim)), non-zero passive torque plot, wide [-10, +10] deg frontal active from (0, 0), and real-time 3D transversal plot",
        "ShoulderModel.pas (PassiveTorque, TauPas, UseExp/K1/K2/ThetaLimDeg, C_FRO_AMP_WIDE=10, C_FRO_REST_OFFSET=6); ArmView.pas (+6 deg anatomical rest offset); Unit1.dfm/pas (chtPasTorque, cbExpFro, Exp. drop C=3.5 preset, serPhaseNow live & Replay sync); CaseC17 + crosscheck (30/30 PASS)",
        "Section R.5, Tables R.6-R.7, Figs. R.32-R.39",
    ],
    [
        "ISS-193",
        "Analysis of exponential stiffness rate k2, passive torque validation, wide centered Lissajous trials, Section R.5 addendum, and Round-3 Demo Handout PDF",
        "figdata.dpr (Revision3e) + figs.py (3x 300-DPI plots); 5 authentic Delphi 13 CE captures; rev3e_patch.py (Section R.5 + 39 resynced listings); Word COM PDF export + Demo Handout PDF",
        "Section R.5, Tables R.6-R.7, Figs. R.32-R.39",
    ],
]

R5_INTRO_PARAGRAPHS = [
    (
        "The second demonstration evaluation (14 December 2026) raised six targeted revisions for the Final "
        "Project: (1) ensure the joint torque graph rises naturally during passive motion instead of staying "
        "flat at zero, (2) model the passive frontal elastic resistance with an exponential barrier "
        "k1 * exp(-k2 * (theta - theta_lim)), (3) analyze the physical effect of the exponential rate k2, "
        "(4) start every active tracking run strictly from the resting origin (0, 0), (5) enlarge the frontal "
        "oscillation amplitude to at least 10 deg ([-10, +10] deg) so 3D motion is clearly visible without "
        "trunk penetration, and (6) draw the transversal plane angle chart in real time alongside the 3D arm "
        "model. All six items were implemented in ShoulderModel.pas, ArmView.pas, Unit1.pas, and Unit1.dfm "
        "while preserving all 16 prior CI regression cases (C1 to C16) bit-for-bit identical and adding "
        "CaseC17 (103 PASS checks, 30/30 independent Python RK4 cross-checks)."
    ),
    (
        "Previously, the Joint Torque chart remained zero during passive tests because both SimulatePassive "
        "and TTrackStepper.Step stored only the active muscle torque tau_act = 0. To reflect physical passive "
        "joint mechanics without altering active torque metrics, a dedicated PassiveTorque function and TauPas "
        "channel were added to TResponse and TTrackSample. During passive frontal drops (cbExpFro checked by "
        "default, release angle 90 deg), the constant linear spring is replaced by the biomechanics lower-ROM "
        "exponential moment of Davy and Audu (1987): tau_pas(theta, omega) = -C * omega + k1 * exp(-k2 * "
        "(theta - theta_lim)), acting positively in the abduction direction inside I_o * theta'' = -m g (l/2) "
        "sin(theta) + tau_pas. Tab 1 now displays chtPasTorque directly beneath the angle chart, and Tab 2 "
        "chtTorque switches automatically to display tau_pas during Start passive live runs. Released from "
        "90 deg, tau_pas(0) starts near 0.000 N m so gravity alone initiates the drop; as the arm accelerates "
        "downward and approaches theta_lim = -5 deg, passive viscous and exponential resistance rises to arrest "
        "the arm before the trunk boundary and then decays smoothly toward static equilibrium."
    ),
    (
        "Table R.6 and Figure R.32 analyze the exponential decay rate k2 across 5 to 60 1/rad (k1 = 10 N m, "
        "theta_lim = -5 deg, 90 deg frontal release) in two damping regimes: moderate literature-like damping "
        "(C = 3.5 N m s/rad, default Exp. frontal drop demo preset) and underdamped impact (C = 2.0 N m s/rad). "
        "Physically, k2 controls the spatial sharpness (1/k2 characteristic angular width) of the passive tissue "
        "barrier. Small k2 (5 1/rad, width 11.5 deg) creates a broad compliant cushion whose exponential tail "
        "persists well above 0 deg, lifting the static resting angle where k1 * exp(-k2 * (theta_eq - theta_lim)) "
        "= (m g l/2) sin(theta_eq) up to 11.45 deg. Raising k2 compresses the barrier sharply around theta_lim: "
        "theta_eq drops monotonically from 11.45 deg (k2 = 5) to 2.96 deg (k2 = 20) and 0.21 deg (k2 = 60). "
        "At moderate damping (C = 3.5), viscous braking absorbs most drop kinetic energy before impact, keeping "
        "peak passive torque smooth and nearly constant near 9.69 N m (matching the clean single-hump literature "
        "shape, min angle -0.71 deg at k2 = 20). At low damping (C = 2.0), the arm strikes the exponential wall "
        "with high downward speed, so raising k2 drives a dramatic monotonic surge in peak torque from 10.60 N m "
        "(k2 = 5) to 25.67 N m (k2 = 20) and 76.48 N m (k2 = 60), approaching a stiff rigid-wall impulse."
    ),
    (
        "To enlarge centered frontal excursion from [-4, +4] deg to [-10, +10] deg without chest or pelvis "
        "penetration, ArmView.pas introduces an anatomical resting abduction offset of +6.0 deg (matching "
        "natural deltoid resting clearance and mirrored symmetrically on the right resting arm). Model abduction "
        "-10.0 deg therefore renders at geometric angle -4.0 deg (+0.332 cm clearance from the trunk), placing "
        "first 3D trunk contact at model angle -10.512 deg (StopDeg = -10.5 deg). All active defaults now set "
        "Start sag. = 0 deg, Start front. = 0 deg, and A_fro = 10 deg so every active run departs visibly from "
        "(0, 0). On Tab 4, a new live marker series serPhaseNow (Current arm (3D), orange dot) updates in lockstep "
        "with RenderView during both live Start active runs and progressive Replay batch playback, synchronizing "
        "the transversal plane angle curve directly with the 3D arm."
    ),
]


def load_table_r6_rows():
    path = os.path.join(DATA_DIR, "r3e_k2_summary.csv")
    rows = []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            reg = "Smooth (C=3.5)" if r["regime"] == "C35" else "Underdamped (C=2.0)"
            rows.append([
                reg,
                f"{float(r['k2_invrad']):.0f}",
                f"{float(r['min_deg']):.2f}",
                f"{float(r['rebound_deg']):.2f}",
                f"{float(r['end_deg']):.2f}",
                f"{float(r['peak_tau_Nm']):.2f}",
                f"{float(r['peak_exp_Nm']):.2f}",
            ])
    return rows


def load_table_r7_rows():
    path = os.path.join(DATA_DIR, "r3e_wide_liss_summary.csv")
    rows = []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append([
                r["ratio"],
                f"{float(r['f_sag']):.3g} / {float(r['f_fro']):.3g}",
                f"{float(r['phase_deg']):.0f}",
                f"{float(r['rmse_sag']):.4f} / {float(r['rmse_fro']):.4f}",
                f"{float(r['rmse_fro_settled']):.4f}",
                f"{float(r['min_fro']):.2f}..{float(r['max_fro']):.2f}",
                f"{float(r['max_tau_fro']):.2f}",
            ])
    return rows


# (label, src_fn, dst_fn, caption, alt_short, max_w_in, max_h_in, border, new_page, explain_para)
R5_FIGURES = [
    (
        "Figure R.32",
        "fig2_r3_exp_k2_sweep.png",
        "image_r3e_exp_k2_sweep.png",
        "Analysis of exponential stiffness rate k2 (5 to 60 1/rad, k1 = 10 N m, theta_lim = -5 deg) for a 90 deg passive frontal drop: (a) abduction angle at moderate damping C = 3.5 N m s/rad, (b) passive joint torque rise and decay comparing C = 3.5 (solid) and C = 2.0 (dashed), (c) static exponential barrier versus gravity moment defining resting equilibrium theta_eq, and (d) sensitivity of theta_eq, theta_min, and peak passive torque to k2",
        "Exponential passive frontal k2 sensitivity analysis",
        6.25,
        3.50,
        False,
        False,
        (
            "Figure R.32 synthesizes the physical role of k2 across all four panels. Panel (a) confirms that "
            "at moderate damping C = 3.5 N m s/rad every k2 value from 5 to 60 1/rad produces a clean, "
            "literature-like single-undershoot descent well above the -10.5 deg 3D trunk boundary. Panel (b) "
            "contrasts the two damping regimes: at C = 3.5 (solid) passive torque rises smoothly from 0 N m "
            "to 9.69 N m and settles without sharp spikes, whereas at C = 2.0 (dashed) increasing k2 from 5 "
            "to 60 1/rad transforms the barrier reaction from a mild 10.60 N m hump into a sharp 76.48 N m "
            "impulse. Panel (c) illustrates the exact static balance k1 * exp(-k2 * (theta - theta_lim)) = "
            "(m g l / 2) sin(theta), showing why higher k2 moves the intersection monotonically downward from "
            "11.45 deg to 0.21 deg. Panel (d) summarizes both curves together, proving that k2 = 20 1/rad "
            "offers the best compromise between near-zero resting posture (2.96 deg) and moderate peak tissue "
            "torque without numerical stiffness."
        ),
    ),
    (
        "Figure R.33",
        "fig2_r3_passive_compare.png",
        "image_r3e_passive_compare.png",
        "Direct comparison of passive frontal 90 deg drop across four passive formulations: linear literature (k = 30, C = 7.23), smooth exponential barrier (C = 3.5, k1 = 10, k2 = 20, theta_lim = -5 deg), underdamped exponential barrier (C = 2.0), and zero-resistance gravity collision (C = 0, k = 0): (a) abduction angle and (b) passive joint torque tau_pas(t)",
        "Comparison of passive frontal 90 deg drop formulations",
        6.25,
        2.55,
        False,
        True,
        (
            "Figure R.33 explains why the exponential passive formulation resolves the initial torque artefact "
            "of the linear spring during large-angle drops. In Panel (b), the linear literature spring (blue, "
            "k = 30 N m/rad) immediately exerts -47.12 N m at t = 0 (90 deg) pulling the arm aggressively "
            "downward before viscous damping reverses the torque to +16.99 N m. By contrast, both exponential "
            "curves (green C = 3.5 and dashed orange C = 2.0) begin at tau_pas(0) = 0.000 N m so gravity alone "
            "accelerates the hanging drop, then generate purely resisting positive passive torque as the arm "
            "approaches the torso, before decaying back toward equilibrium. Meanwhile the zero-resistance "
            "baseline (red dash-dot, C = k = 0) maintains tau_pas = 0 identically and plunges to -90 deg inside "
            "the trunk."
        ),
    ),
    (
        "Figure R.34",
        "fig2_r3_wide_lissajous.png",
        "image_r3e_wide_lissajous.png",
        "Wide centered active tracking gallery (A_fro = 10 deg, A_sag = 30 deg, 3D anatomical rest offset +6 deg) across six closed Lissajous ratios (1:1, 2:1, 1:2, 3:2, 1:3, 1:4) with every trajectory starting strictly from the origin (0, 0) (orange dot) and remaining clear of the -10.5 deg 3D trunk boundary",
        "Wide centered active Lissajous gallery starting at (0, 0)",
        6.25,
        3.65,
        False,
        True,
        (
            "Figure R.34 verifies the enlarged [-10, +10] deg frontal active range combined with mandatory "
            "(0, 0) startup across six harmonic frequency ratios. For zero-phase sine ratios (1:2, 3:2, and 1:4), "
            "both reference and realized trajectories depart smoothly from (0, 0) with zero initial position "
            "error, achieving whole-run frontal RMSE of 0.466 to 0.509 deg (< 0.75 deg criterion). For 90 deg "
            "cosine ratios (1:1, 2:1, and 1:3), the arm visibly departs from (0, 0) along a brief pull-in arc "
            "into the centered loop, after which settled frontal RMSE stays between 0.479 and 0.499 deg. Every "
            "case remains strictly inside [-9.42, +9.64] deg, preserving more than 1 deg of safety margin above "
            "the -10.5 deg 3D trunk contact limit."
        ),
    ),
    (
        "Figure R.35",
        "fig2_r3_gui_tab1_exp_c35.png",
        "image_r3e_gui_tab1_exp_c35.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 1): default Exp. frontal drop demo (90 deg, C = 3.5 N m s/rad, k1 = 10 N m, k2 = 20 1/rad, theta_lim = -5 deg, Rigid body stop unchecked), showing smooth literature-like angle decay (top chart) and non-zero rising/decaying Passive joint torque chart chtPasTorque (bottom chart)",
        "Delphi GUI Tab 1 exponential frontal drop C=3.5 smooth",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.35 documents the redesigned Tab 1 interface in the rebuilt Delphi 13 CE executable. "
            "The Passive torque card now exposes the exponential frontal checkbox (checked by default), editable "
            "k1, k2, and theta_lim boxes, and the one-click Exp. frontal drop demo (90 deg, C=3.5) preset button. "
            "On the right, the top chart shows the smooth literature-like descent from 90 deg to a minimum of "
            "-0.71 deg (well clear of the -10.5 deg 3D trunk boundary) and resting angle 2.96 deg, while the new "
            "Passive joint torque chart directly below displays tau_pas rising cleanly from 0.00 N m to a smooth "
            "9.69 N m peak and decaying back to 0.62 N m without artificial spikes."
        ),
    ),
    (
        "Figure R.36",
        "fig2_r3_gui_tab1_exp_k2_high.png",
        "image_r3e_gui_tab1_exp_k2_high.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 1): interactive k2 sensitivity demonstration with C frontal = 2.0 N m s/rad and k2 raised to 45 1/rad (k1 = 10 N m, theta_lim = -5 deg), illustrating the sharp 56.78 N m exponential passive torque spike, underdamped rebound, and reduced resting angle (0.59 deg)",
        "Delphi GUI Tab 1 high k2=45 exponential torque spike",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.36 validates interactive tuning of k2 directly inside the Delphi 13 CE GUI. Lowering "
            "damping to C = 2.0 N m s/rad and increasing Exp. rate k2 from 20 to 45 1/rad produces an unmistakable "
            "stiff-wall signature in both Tab 1 charts: the angle drops to -7.21 deg (still clear of the -10.5 deg "
            "3D trunk boundary) and rebounds visibly to +13.5 deg before settling at 0.59 deg, while the Passive "
            "joint torque chart jumps sharply to +56.78 N m at the bottom of the swing and drops to -3.46 N m "
            "during upward rebound. This live contrast makes the physical role of k2 immediately demonstrable "
            "during examiner questioning."
        ),
    ),
    (
        "Figure R.37",
        "fig2_r3_gui_tab2_passive_torque.png",
        "image_r3e_gui_tab2_passive_torque.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 2 during live Start passive, Frontal only, 90 deg drop, C = 3.5 exponential mode): confirms that chtTorque automatically switches title and plots the rising and decaying passive joint torque (peak 9.69 N m) instead of staying flat at zero",
        "Delphi GUI Tab 2 non-zero passive joint torque live",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.37 directly addresses the observation that the Tab 2 Joint Torque plot previously stayed "
            "identically zero during live passive runs. Running Start passive (Frontal only, 90 deg drop, C = 3.5 "
            "exponential barrier) automatically updates the lower-left Tab 2 chart title to Passive joint torque "
            "(active tau = 0; showing passive resistance) and plots tau_pas in real time: zero at release, climbing "
            "smoothly to +9.69 N m as gravity accelerates the arm toward the trunk, dipping slightly near -0.08 N m "
            "on gentle rebound, and settling at +0.62 N m to balance gravity at the 2.965 deg resting pose shown "
            "simultaneously in the 3D OpenGL viewport."
        ),
    ),
    (
        "Figure R.38",
        "fig2_r3_gui_tab4_wide_1_1.png",
        "image_r3e_gui_tab4_wide_1_1.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4 during live Start active, Both planes, A_fro = 10 deg, A_sag = 30 deg, Phase = 90 deg, Start = (0, 0)): shows the realized curve starting strictly at (0, 0), expanding into the wide [-10, +10] deg ellipse, and the orange Current arm (3D) marker at (-4.27, +26.48) deg synchronized with the 3D arm",
        "Delphi GUI Tab 4 live real-time wide 1:1 from (0, 0)",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.38 captures a live Start active run on Tab 4 using the new wide default settings "
            "(A_fro = 10 deg, A_sag = 30 deg, Start sag. = 0 deg, Start front. = 0 deg). The green realized trace "
            "clearly originates from the exact center (0, 0) and pulls smoothly into the full [-10, +10] deg "
            "by [-30, +30] deg ellipse without hitting the torso (min frontal angle -9.21 deg > -10.5 deg). "
            "Paused at t = 5.322 s, the orange Current arm (3D) dot sits precisely at (-4.27, +26.48) deg on "
            "the upper-left ellipse arc, matching the OpenGL arm readout (Flexion +26.48 deg, Abduction -4.27 deg) "
            "on the left panel in real time."
        ),
    ),
    (
        "Figure R.39",
        "fig2_r3_gui_tab4_wide_1_2_0.png",
        "image_r3e_gui_tab4_wide_1_2_0.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4 mid-Replay at t = 2.52 s of Sag-Front batch 1:2 at Phase = 0 deg, A_fro = 10 deg, Start = (0, 0)): proves progressive real-time drawing of the closed horizontal bow-tie curve alongside the orange Current arm (3D) dot at (+9.38, -21.46) deg matching the 3D arm",
        "Delphi GUI Tab 4 progressive Replay 1:2 wide Lissajous",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.39 demonstrates real-time transversal synchronization during Replay batch playback as well. "
            "After running Sag-Front with f_sag = 0.25 Hz, f_fro = 0.50 Hz, Phase front. = 0 deg, A_fro = 10 deg, "
            "and Start = (0, 0) (sagittal RMSE 0.4005 deg, frontal RMSE 0.4884 deg, zero initial step), pressing "
            "Replay redraws the green realized trajectory progressively from (0, 0) against the dashed red 1:2 "
            "bow-tie target. Paused mid-replay at t = 2.520 s, the partially traced curve terminates at the orange "
            "Current arm (3D) marker (+9.38, -21.46) deg, matching the left 3D viewport (Flexion -21.46 deg, "
            "Abduction +9.38 deg) frame for frame."
        ),
    ),
]


def apply_patch(in_docx, frag_docx, out_docx):
    work = os.path.join(SRC_DIR, "rev3e_unpacked")
    if os.path.isdir(work):
        shutil.rmtree(work)
    with zipfile.ZipFile(in_docx) as z:
        z.extractall(work)

    frags = r3c.load_fragments(frag_docx)
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    doc_path = os.path.join(work, "word", "document.xml")
    tree = etree.parse(doc_path, parser)
    root = tree.getroot()
    body = root.find(q(W, "body"))

    if any(c.tag == q(W, "p") and "R.5 Exponential Passive Frontal" in wtext(c) for c in body):
        fail("DOCX already contains Section R.5; run on clean pre-rev3e DOCX")

    # 1. Regenerate all 39 existing Section 2.2 code listings to exact current line numbers
    for key in r3c.ALL_LISTINGS:
        if key not in frags or not frags[key]:
            fail(f"missing fragment for listing {key!r}")
        tbl = r3c.find_listing(body, key)
        r3c.set_listing(tbl, frags[key])
    print(f"Updated all {len(r3c.ALL_LISTINGS)} Section 2.2 code listings to exact current line numbers.")

    # 2. Append ISS-192 and ISS-193 rows to Table R.1
    cap_r1 = next(
        (c for c in body if c.tag == q(W, "p") and wtext(c).strip().startswith("Table R.1 ")),
        None,
    )
    if cap_r1 is None:
        fail("Caption 'Table R.1 ' not found")
    tbl_r1 = cap_r1.getnext()
    while tbl_r1 is not None and tbl_r1.tag != q(W, "tbl"):
        tbl_r1 = tbl_r1.getnext()
    if tbl_r1 is None:
        fail("Table R.1 not found")
    r3c.append_rows_to_table_r1(tbl_r1, REV_ROWS_R3)

    # 3. Locate anchor immediately after the last non-empty element of Section R.4 (Figure R.31)
    anchor = next(
        (c for c in body if c.tag == q(W, "p") and wtext(c).strip().startswith("Figure R.31 ")),
        None,
    )
    if anchor is None:
        fail("Caption 'Figure R.31 ' (end of student's Section R.4) not found")

    # Remove trailing empty spacer paragraphs after Figure R.31 before sectPr to avoid blank page
    nxt = anchor.getnext()
    removed_empty = 0
    while nxt is not None and nxt.tag == q(W, "p") and not wtext(nxt).strip() and nxt.find(f".//{q(WP, 'inline')}") is None:
        after = nxt.getnext()
        body.remove(nxt)
        removed_empty += 1
        nxt = after
    if removed_empty:
        print(f"Cleaned {removed_empty} trailing empty paragraph(s) after Figure R.31 before inserting Section R.5.")

    # 4. Register 8 new PNGs in word/media and word/_rels/document.xml.rels
    rels_path = os.path.join(work, "word", "_rels", "document.xml.rels")
    rels_tree = etree.parse(rels_path, parser)
    rels_root = rels_tree.getroot()
    rel_ns = rels_root.tag.split("}")[0][1:]
    max_rid = max(
        int(e.get("Id")[3:])
        for e in rels_root
        if (e.get("Id") or "").startswith("rId") and e.get("Id")[3:].isdigit()
    )
    used_ids = {
        int(e.get("id"))
        for e in root.iter(q(WP, "docPr"))
        if (e.get("id") or "").isdigit()
    }
    used_pic_ids = {
        int(e.get("id"))
        for e in root.iter(q(PIC, "cNvPr"))
        if (e.get("id") or "").isdigit()
    }
    next_id = max([98000] + list(used_ids) + list(used_pic_ids)) + 1

    added_zip = []
    fig_map = {}
    for label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, bdr, new_pg, exp_p in R5_FIGURES:
        src_p = os.path.join(FIG_DIR, src_fn)
        if not os.path.isfile(src_p):
            fail(f"missing figure: {src_p}")
        dst_p = os.path.join(work, "word", "media", dst_fn)
        shutil.copyfile(src_p, dst_p)
        added_zip.append(f"word/media/{dst_fn}")
        max_rid += 1
        rid = f"rId{max_rid}"
        rel = etree.SubElement(rels_root, f"{{{rel_ns}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{dst_fn}")
        fig_map[src_fn] = (rid, src_p)
    rels_tree.write(rels_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    # Ensure png default exists in [Content_Types].xml
    ct_path = os.path.join(work, "[Content_Types].xml")
    ct_tree = etree.parse(ct_path, parser)
    ct_root = ct_tree.getroot()
    if not any((e.get("Extension") or "").lower() == "png" for e in ct_root if e.tag.endswith("Default")):
        ct_ns = ct_root.tag.split("}")[0][1:]
        d_el = etree.SubElement(ct_root, f"{{{ct_ns}}}Default")
        d_el.set("Extension", "png")
        d_el.set("ContentType", "image/png")
        ct_tree.write(ct_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    # 5. Build Section R.5 elements
    elems = []
    elems.append(
        r3c.make_para(
            "Heading2",
            r3c.make_run_xml(
                "R.5 Exponential Passive Frontal Resistance (k2 Analysis), Non-Zero Passive Torque, "
                "Wide [-10, +10] deg Active Tracking from (0, 0), and Real-Time Transversal Plot (Round 3)",
                sz_halfpt=26,
                bold=True,
            ),
            extra_ppr='<w:pageBreakBefore/><w:keepNext/><w:spacing w:before="0" w:after="120"/>',
        )
    )
    for para_txt in R5_INTRO_PARAGRAPHS:
        elems.append(r3c.make_body_para(para_txt))

    # Table R.6 (11 pt TNR, widths sum = 9016)
    elems.append(
        r3c.make_caption(
            "Table R.6",
            "Sensitivity of exponential passive frontal drop from 90 deg (k1 = 10 N m, theta_lim = -5 deg, HasStop = False) to stiffness rate k2 across moderate (C = 3.5) and underdamped (C = 2.0) regimes",
            keep_next=True,
            space_before=80,
            space_after=60,
        )
    )
    t6_headers = [
        "Damping Regime",
        "k2 (1/rad)",
        "min theta (deg)",
        "Rebound (deg)",
        "Rest theta_eq (deg)",
        "Peak tau_pas (N m)",
        "Peak tau_exp (N m)",
    ]
    t6_widths = [1840, 960, 1220, 1200, 1340, 1240, 1216]  # sum = 9016
    t6_rows = load_table_r6_rows()
    elems.append(r3c.make_data_table(t6_headers, t6_rows, t6_widths, sz_halfpt=22, left_cols=(0,)))

    # Table R.7 (11 pt TNR, widths sum = 9016) starts cleanly on a new page, paired with Figure R.32 below
    cap_t7 = r3c.make_caption(
        "Table R.7",
        "Wide centered active Lissajous trials (A_fro = 10 deg, A_sag = 30 deg, +6 deg 3D rest offset, StopDeg = -10.5 deg) starting strictly from (0, 0)",
        keep_next=True,
        space_before=0,
        space_after=60,
    )
    cap_t7_ppr = cap_t7.find(q(W, "pPr"))
    if cap_t7_ppr is not None:
        cap_t7_ppr.insert(0, xml_el(f'<w:pageBreakBefore {NSMAP_ATTRS}/>'))
    elems.append(cap_t7)
    t7_headers = [
        "Ratio",
        "f_sag / f_fro (Hz)",
        "Phase (deg)",
        "RMSE sag / fro (deg)",
        "Settled RMSE fro",
        "Abduction range (deg)",
        "max |tau_fro| (N m)",
    ]
    t7_widths = [720, 1400, 900, 1740, 1260, 1660, 1336]  # sum = 9016
    t7_rows = load_table_r7_rows()
    elems.append(r3c.make_data_table(t7_headers, t7_rows, t7_widths, sz_halfpt=22, left_cols=()))

    # Figures R.32 to R.39 + dedicated explanatory paragraphs
    for label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, bdr, new_pg, exp_p in R5_FIGURES:
        rid, src_p = fig_map[src_fn]
        if not new_pg:
            elems.append(r3c.make_spacer(before=40, after=50, sz=8))
        img_p = r3c.make_image_para(
            rid,
            next_id,
            next_id + 1,
            src_p,
            f"{label}: {short_desc}",
            max_w_in=mw,
            max_h_in=mh,
            border=bdr,
        )
        if new_pg:
            pPr = img_p.find(q(W, "pPr"))
            if pPr is not None:
                pPr.insert(0, xml_el(f'<w:pageBreakBefore {NSMAP_ATTRS}/>'))
        elems.append(img_p)
        next_id += 2
        elems.append(r3c.make_caption(label, cap_txt, keep_next=bool(exp_p), space_before=40, space_after=70))
        if exp_p:
            elems.append(r3c.make_body_para(exp_p, space_after=90))

    cur = anchor
    for el in elems:
        cur.addnext(el)
        cur = el

    full_txt = "".join(wtext(el) for el in elems)
    check_no_dashes(full_txt, "Section R.5 XML")

    tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    if os.path.exists(out_docx):
        os.remove(out_docx)
    with zipfile.ZipFile(in_docx) as zsrc, zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as zout:
        written = set()
        for item in zsrc.infolist():
            if item.is_dir():
                continue
            fp = os.path.join(work, item.filename)
            with open(fp, "rb") as fh:
                zout.writestr(item, fh.read())
            written.add(item.filename)
        for rel_name in added_zip:
            if rel_name not in written:
                fp = os.path.join(work, rel_name)
                with open(fp, "rb") as fh:
                    zout.writestr(rel_name, fh.read())

    shutil.rmtree(work)
    print(
        f"OK: updated {len(r3c.ALL_LISTINGS)} listings, appended ISS-192/193 to Table R.1, "
        f"preserved Sections R.1..R.4, appended Section R.5 (Table R.6 [{len(t6_rows)} rows], "
        f"Table R.7 [{len(t7_rows)} rows], Figures R.32..R.39) -> {out_docx}"
    )


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--gen-md":
        r3c.generate_md(sys.argv[2])
    elif len(sys.argv) == 5 and sys.argv[1] == "--apply":
        apply_patch(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print("Usage:")
        print("  rev3e_patch.py --gen-md <listings.md>")
        print("  rev3e_patch.py --apply <in.docx> <listings.docx> <out.docx>")
        sys.exit(2)


if __name__ == "__main__":
    main()

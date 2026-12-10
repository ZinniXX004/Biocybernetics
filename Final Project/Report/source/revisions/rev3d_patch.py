"""Revision 3d of the Final Project report (Round 2d, ISS-190),
patched into the student's Word master copy in place.

Workflow:
  1. python revisions/rev3d_patch.py --gen-md "<out.md>"
       extracts all 39 existing Section 2.2 Pascal code listings at exact current
       line numbers from Program/{ShoulderModel,Unit1,ArmView}.pas.
  2. pandoc "<out.md>" -f markdown-implicit_figures -o "<out.docx>" \
       --reference-doc="<master.docx>"
  3. python revisions/rev3d_patch.py --apply "<master.docx>" "<out.docx>" "<patched.docx>"
       updates all 39 Section 2.2 listings to current line numbers, appends the
       ISS-190 tracking row to Table R.1, preserves Section R.1 (Table R.2,
       Figures R.1 to R.11) and Section R.2 (Table R.3, Figures R.12 to R.20)
       untouched, and appends Section R.3 (explanatory prose, Tables R.4 and R.5
       at 11 pt TNR, Figures R.21 to R.28, and a dedicated explanatory paragraph
       for every real Delphi 13 CE GUI screenshot).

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


REV_ROWS_R2D = [
    [
        "ISS-190",
        "Optional stop-free frontal mode (C, k tuning), C=0 k=0 trunk collision, and frontal Lissajous sweep",
        "Unit1.dfm/pas: cbBodyStop (unchecked default), Crit. damp (z=1) preset, non-clamping WARNING/INFO diagnostics; CaseC16 + crosscheck; Section R.3 (Tables R.4-R.5, Figs. R.21-R.28)",
        "Section R.3, Tables R.4-R.5, Figs. R.21-R.28",
    ],
]

R3_INTRO_PARAGRAPHS = [
    (
        "To satisfy the second demonstration revision without imposing an artificial hard barrier on the "
        "frontal plane, the rigid body stop was converted into an optional legacy toggle (cbBodyStop on "
        "Tab 1, unchecked by default) while leaving ShoulderModel.pas and ArmView.pas numerically unchanged. "
        "With the stop disabled, passive and active frontal motion is governed strictly by joint viscous "
        "damping C, joint stiffness k, and gravity: I_o theta'' + C theta' + k theta + (m g l / 2) sin(theta) = 0. "
        "Because the linearised damping ratio follows zeta = C / (2 sqrt((k + m g l / 2) I_o)) with "
        "I_o = 0.538731 kg m^2 and m g l / 2 = 11.9946 N m for the 74 kg, 171 cm Dempster arm, trunk "
        "clearance against the calibrated -4.512 deg 3D torso boundary is controlled directly through the "
        "physical (C, k) pair. At the literature frontal default (k = 30.0001 N m/rad, C = 7.2298 N m s/rad, "
        "zeta = 0.76), a free passive drop clears the -4.5 deg trunk threshold across the full AAOS abduction "
        "range: -0.752 deg from 30 deg, -2.049 deg from 90 deg, and -3.184 deg from 180 deg. Pressing the "
        "new Crit. damp (z=1) preset button computes C_crit = 2 sqrt((k + m g l / 2) I_o) = 9.5129 N m s/rad "
        "at k = 30 N m/rad, yielding a strictly non-negative monotonic return (theta_min = 0.000 deg) from "
        "every release angle without any artificial stop."
    ),
    (
        "Table R.4 quantifies both the damping sweep at k = 30 N m/rad and the stiffness sweep at fixed "
        "C = 7.2298 N m s/rad, together with the unrestrained zero-parameter limit (C = 0, k = 0). Two "
        "physical trends govern tuning. First, lowering C below the safe boundary (C_min = 4.904 N m s/rad "
        "for 30 deg release, 6.462 N m s/rad for 90 deg, and 6.943 N m s/rad for 180 deg at k = 30 N m/rad) "
        "allows increasingly deep negative adduction undershoot: -4.858 deg at zeta = 0.50, -18.573 deg at "
        "zeta = 0.15, and a symmetric perpetual -30.000 deg collision into the trunk at C = 0, k = 0 (or "
        "-90.000 deg from a 90 deg drop; a 180 deg drop with C = k = 0 remains stationary at the unstable "
        "upright equilibrium sin(180 deg) = 0). Second, raising k at fixed C decreases zeta and shortens "
        "the natural period, causing the passive arm to penetrate the -4.5 deg trunk boundary once k exceeds "
        "78.6 N m/rad (-4.563 deg at k = 80 N m/rad, -6.744 deg at k = 120 N m/rad), whereas lowering k to "
        "10 N m/rad raises zeta to 1.050 and eliminates undershoot completely. Whenever cbBodyStop is unchecked "
        "and frontal theta_min falls below -4.5 deg, RunPassive and StopLive emit a red non-clamping WARNING "
        "rather than overriding the physics."
    ),
    (
        "To complement the sagittal-frequency Lissajous sweep of Section R.2 (f_fro = 0.25 Hz fixed, "
        "f_sag = 0.25 to 1.00 Hz), Table R.5 and Figures R.25 to R.28 evaluate the reciprocal frontal-frequency "
        "sweep (f_sag = 0.25 Hz fixed, f_fro = 0.25, 0.50, 0.75, and 1.00 Hz, giving ratios 1:1, 1:2, 1:3, and "
        "1:4) in the stop-free centered symmetric mode (A_sag = 30 deg, A_fro = 4 deg). Because the sagittal "
        "reference phase is fixed at 0 deg (y = A_sag sin(u)) while the frontal reference uses editable "
        "Phase front. (x = A_fro sin(n u + phi_fro)), an exact parity rule governs loop closure: even ratios "
        "1:2 and 1:4 form closed symmetric Lissajous figures at phi_fro = 0 deg (and degenerate into open "
        "Chebyshev curves at 90 deg), whereas odd ratios 1:1 and 1:3 form closed figures at phi_fro = 90 deg "
        "(and open curves at 0 deg). Across all eight runs, frontal excursion stays within [-3.79, +4.00] deg "
        "with zero trunk penetration (RMSE_fro = 0.187 to 0.204 deg). Changing phi_fro from 90 deg to 0 deg "
        "also introduces a nonzero initial frontal reference velocity dr_fro/dt(0) = 2 pi f_fro A_fro, which "
        "raises peak startup PID torque max |tau_fro| linearly with frequency from 6.35 N m (0.25 Hz) to "
        "25.38 N m (1.00 Hz), compared with 2.78 to 3.29 N m at phi_fro = 90 deg where dr_fro/dt(0) = 0."
    ),
]


def load_table_r4_rows():
    """Select key rows from r3d_unstopped_summary.csv for compact, high-density Table R.4."""
    path = os.path.join(DATA_DIR, "r3d_unstopped_summary.csv")
    rows = []
    with open(path, encoding="utf-8") as fh:
        all_r = list(csv.DictReader(fh))
    keep = {
        ("ck_zero", "0.000000", "30.000000"),
        ("ck_zero", "0.000000", "90.000000"),
        ("zeta_sweep", "0.150000", "30.000000"),
        ("zeta_sweep", "0.300000", "30.000000"),
        ("zeta_sweep", "0.500000", "30.000000"),
        ("zeta_sweep", "0.550000", "30.000000"),
        ("zeta_sweep", "0.760000", "30.000000"),
        ("zeta_sweep", "0.760000", "90.000000"),
        ("zeta_sweep", "0.760000", "180.000000"),
        ("zeta_sweep", "1.000000", "30.000000"),
        ("zeta_sweep", "1.000000", "180.000000"),
        ("k_sweep", "10.000000", "30.000000"),
        ("k_sweep", "20.000000", "30.000000"),
        ("k_sweep", "50.000000", "30.000000"),
        ("k_sweep", "80.000000", "30.000000"),
        ("k_sweep", "120.000000", "30.000000"),
    }
    labels = {
        "ck_zero": "C=0, k=0 (no damp)",
        "zeta_sweep": "Vary C (k=30)",
        "k_sweep": "Vary k (C=7.23)",
    }
    for r in all_r:
        key_val = r["k_Nm_rad"] if r["group"] == "k_sweep" else r["zeta_lin"]
        if (r["group"], key_val, r["rel_deg"]) not in keep:
            continue
        ts = float(r["t_settle_s"])
        ts_str = ">3.00" if ts >= 3.0 else f"{ts:.3f}"
        status = "Clear" if r["clear_neg45"] == "1" else "Penetrates"
        rows.append([
            labels[r["group"]],
            f"{float(r['k_Nm_rad']):.1f} / {float(r['C_Nms_rad']):.2f}",
            f"{float(r['zeta_lin']):.2f}",
            f"{float(r['rel_deg']):.0f}",
            f"{float(r['min_deg']):.3f}",
            ts_str,
            status,
        ])
    return rows


def load_table_r5_rows():
    path = os.path.join(DATA_DIR, "r3d_liss_fro_summary.csv")
    rows = []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            shape = "Closed loop" if r["closed"] == "1" else "Open curve"
            rows.append([
                r["ratio"],
                f"{float(r['f_sag']):.2f} / {float(r['f_fro']):.2f}",
                f"{float(r['phase_deg']):.0f}",
                shape,
                f"{float(r['rmse_sag']):.4f} / {float(r['rmse_fro']):.4f}",
                f"{float(r['min_fro']):.2f}..{float(r['max_fro']):.2f}",
                f"{float(r['max_tau_fro']):.2f}",
            ])
    return rows


# (label, src_fn, dst_fn, caption, alt_short, max_w_in, max_h_in, border, new_page, explain_para)
R3_FIGURES = [
    (
        "Figure R.21",
        "fig2_r2d_unstopped_ck.png",
        "image_r3d_unstopped_ck.png",
        "Stop-free passive frontal clearance governed purely by damping C and stiffness k (ISS-190, HasStop = False): (a) damping sweep at k = 30 N m/rad together with the undamped C = 0, k = 0 gravity pendulum (-30.0 deg), (b) stiffness sweep at fixed C = 7.23 N m s/rad showing penetration above k = 78.6 N m/rad, and (c) the (k, C) safe design map separating penetration, full-ROM clearance, and monotonic theta >= 0 deg regions",
        "Stop-free passive frontal C and k design map",
        6.25,
        2.55,
        False,
        True,
        None,
    ),
    (
        "Figure R.22",
        "fig2_r2d_gui_tab1_safe.png",
        "image_r3d_gui_tab1_safe.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 1): Rigid body stop unchecked by default (Stop restitution e disabled), after applying the Crit. damp (z=1) preset (C frontal = 9.5129 N m s/rad, k = 30.0001 N m/rad) and running Passive test front. and Passive test sag.",
        "Delphi GUI Tab 1 stop-free critical damping safe return",
        6.20,
        3.40,
        True,
        False,
        (
            "Figure R.22 verifies the default stop-free configuration directly inside the compiled Delphi 13 CE "
            "application. On the Passive torque in use card, the Rigid body stop (frontal, optional) checkbox is "
            "unchecked by default and the Stop restitution e field is visually dimmed and read-only, confirming "
            "that no artificial clamping barrier is active. Pressing Crit. damp (z=1) populates C sagittal = "
            "7.9589 N m s/rad and C frontal = 9.5129 N m s/rad directly from Equation (1.9a) for zeta = 1.0. Both "
            "the sagittal (blue) and frontal (green) release curves decay monotonically from 30 deg to 0.000 deg "
            "within 1.0 s with zero negative undershoot, and the log panel reports INFO confirmation that the "
            "lowest frontal angle is 0.000 deg (>= -4.5 deg trunk contact), proving zero trunk penetration "
            "purely through physical damping and stiffness."
        ),
    ),
    (
        "Figure R.23",
        "fig2_r2d_gui_tab1_lowdamp_warn.png",
        "image_r3d_gui_tab1_lowdamp_warn.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 1): Rigid body stop unchecked with Low damp. demo (C frontal = 1.4269 N m s/rad, k = 30.0001 N m/rad, measured zeta = 0.1503), showing underdamped overshoot to -18.573 deg and the red non-clamping WARNING diagnostic in the log",
        "Delphi GUI Tab 1 low damping non-clamping trunk warning",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.23 demonstrates the deliberate non-clamping diagnostic behavior when physical damping is "
            "set too low while the optional body stop remains off. Selecting Low damp. demo sets C frontal = "
            "1.4269 N m s/rad at k = 30.0001 N m/rad (measured wn = 8.8179 rad/s, zeta = 0.1503). Upon running "
            "Passive test front., the green frontal response swings past 0 deg to a minimum angle of -18.573 deg "
            "and oscillates through several underdamped cycles before settling near 4 s. Rather than clamping the "
            "curve artificially, the program flags the physical violation with a highlighted WARNING stating that "
            "the unstopped arm reached -18.57 deg (< -4.5 deg trunk contact) and advises raising C frontal or "
            "lowering k frontal (such as Lit. default zeta = 0.76 or Crit. damp zeta = 1.0)."
        ),
    ),
    (
        "Figure R.24",
        "fig2_r2d_gui_tab1_ck0_collision.png",
        "image_r3d_gui_tab1_ck0_collision.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 1 and 3D OpenGL view): Unstopped frontal passive release with C frontal = 0 and k frontal = 0 (undamped pure gravity pendulum), showing the 3D arm visibly penetrating inside the see-through torso at -29.86 deg (peak -30.00 deg) alongside the perpetual +30 to -30 deg oscillation and dual red warnings",
        "Delphi GUI C=0 k=0 undamped 3D trunk collision",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.24 illustrates the extreme zero-resistance collision case (C frontal = 0, k frontal = 0, "
            "Rigid body stop unchecked) requested to visualize unrestrained trunk penetration. With both viscous "
            "damping and elastic stiffness removed, only gravity acts on the arm (I_o theta'' + (m g l / 2) "
            "sin(theta) = 0), so a 30 deg passive drop swings symmetrically and perpetually between +30.00 deg "
            "and -30.00 deg with period 1.354 s. In the left OpenGL viewport (See-through body enabled, Frontal "
            "only real-time passive run stopped near the first trough at t = 0.70 s, abduction -29.86 deg), the "
            "upper arm, forearm, and hand visibly pass straight through the translucent chest and pelvis. The log "
            "panel confirms both the undamped condition (C frontal = 0) and the severe trunk penetration warning "
            "(-30.00 deg < -4.5 deg), visually motivating why adequate physical (C, k) tuning is essential once "
            "artificial joint stops are removed."
        ),
    ),
    (
        "Figure R.25",
        "fig2_r2d_liss_fro_sweep.png",
        "image_r3d_liss_fro_sweep.png",
        "Frontal-frequency Lissajous sweep at fixed f_sag = 0.25 Hz (f_fro = 0.25, 0.50, 0.75, 1.00 Hz; A_sag = 30 deg, A_fro = 4 deg, no body stop): top row at Phase front. = 0 deg closes even ratios (1:2, 1:4) while bottom row at Phase front. = 90 deg closes odd ratios (1:1, 1:3); dashed grey = target, solid = PID realized",
        "Frontal-frequency Lissajous sweep comparing 0 deg and 90 deg phase",
        6.25,
        3.35,
        False,
        True,
        (
            "Figure R.25 maps all eight combinations of the frontal-frequency sweep (f_sag = 0.25 Hz fixed, "
            "f_fro varied from 0.25 to 1.00 Hz) across Phase front. = 0 deg (top row) and 90 deg (bottom row). "
            "The grid verifies the exact closure parity rule: changing Phase front. from 90 deg to 0 deg converts "
            "the open 1:2 parabola and open 1:4 Chebyshev curve into clean closed multi-lobed Lissajous figures, "
            "while simultaneously collapsing the closed 1:1 ellipse and closed 1:3 three-lobe figure into open "
            "diagonal and cubic trajectories. In every panel, the PID realized curve stays centered around (0, 0) "
            "and remains well inside the dashed red -4.5 deg trunk boundary without relying on any body stop."
        ),
    ),
    (
        "Figure R.26",
        "fig2_r2d_gui_liss_1_2_0.png",
        "image_r3d_gui_liss_1_2_0.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): Frontal-frequency sweep 1:2 closed horizontal figure-8 Lissajous curve (f_sag = 0.25 Hz, f_fro = 0.50 Hz, Phase front. = 0 deg, Start front. = 0 deg, stop-free Centered sym. mode)",
        "Delphi GUI Tab 4 frontal sweep 1:2 closed figure-8 at 0 deg",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.26 shows the real Delphi 13 CE Tab 4 output for the 1:2 frontal-frequency ratio "
            "(f_sag = 0.25 Hz, f_fro = 0.50 Hz) with Phase front. changed from 90 deg to 0 deg and Start front. "
            "aligned to r_fro(0) = 0 deg. Setting phi_fro = 0 deg closes the horizontal figure-8 loop symmetrically "
            "around the origin (0, 0) with two vertical lobes spanning [-30, +30] deg in flexion and [-3.74, +3.78] "
            "deg in abduction. Because the frontal axis oscillates twice as fast as the sagittal axis, the realized "
            "green loop exhibits a slight inward amplitude attenuation and phase lag relative to the red target "
            "(frontal RMSE = 0.1955 deg, sagittal RMSE = 0.4005 deg), while the phase plane below confirms stable "
            "periodic limit cycles for both planes and peak startup frontal torque of 12.69 N m."
        ),
    ),
    (
        "Figure R.27",
        "fig2_r2d_gui_liss_1_3_90.png",
        "image_r3d_gui_liss_1_3_90.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): Frontal-frequency sweep 1:3 closed three-lobe horizontal Lissajous curve (f_sag = 0.25 Hz, f_fro = 0.75 Hz, Phase front. = 90 deg, Start front. = 4 deg, stop-free Centered sym. mode)",
        "Delphi GUI Tab 4 frontal sweep 1:3 closed three-lobe at 90 deg",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.27 captures the odd 1:3 frontal-frequency ratio (f_sag = 0.25 Hz, f_fro = 0.75 Hz) at "
            "Phase front. = 90 deg and Start front. = 4 deg. As predicted by the parity law in Figure R.25, an "
            "odd 1:n frequency ratio requires phi_fro = 90 deg rather than 0 deg to open into a full closed "
            "three-lobe Lissajous figure instead of retracing a single open cubic S-curve. The realized green "
            "trajectory closely tracks all three horizontal lobes around (0, 0) with frontal RMSE = 0.1952 deg "
            "and excursion [-3.77, +4.00] deg. Because cosine starts with zero initial reference velocity "
            "(dr_fro/dt(0) = 0), the peak frontal control torque stays low at only 2.99 N m, less than one "
            "quarter of the 1:2 zero-phase startup torque despite the higher 0.75 Hz frontal frequency."
        ),
    ),
    (
        "Figure R.28",
        "fig2_r2d_gui_liss_1_4_0.png",
        "image_r3d_gui_liss_1_4_0.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): Frontal-frequency sweep 1:4 closed four-lobe horizontal Lissajous curve (f_sag = 0.25 Hz, f_fro = 1.00 Hz, Phase front. = 0 deg, Start front. = 0 deg, stop-free Centered sym. mode)",
        "Delphi GUI Tab 4 frontal sweep 1:4 closed four-lobe at 0 deg",
        6.20,
        3.40,
        True,
        True,
        (
            "Figure R.28 presents the highest-frequency even ratio in the frontal sweep (1:4, f_sag = 0.25 Hz, "
            "f_fro = 1.00 Hz) with Phase front. = 0 deg and Start front. = 0 deg. Consistent with the even-parity "
            "rule, phi_fro = 0 deg produces a complete four-lobe closed Lissajous figure centered at (0, 0), "
            "mirroring the vertical 4:1 sagittal sweep of Figure R.19 with the lobes rotated into the horizontal "
            "axis. At f_fro = 1.00 Hz, the frontal PID controller still tracks within RMSE = 0.2037 deg and "
            "keeps abduction strictly inside [-3.77, +3.78] deg (zero trunk contact without any body stop), "
            "while the larger initial sine slope demands a peak startup frontal torque of 25.38 N m, well "
            "within the 100 N m actuator saturation bound."
        ),
    ),
]


def apply_patch(in_docx, frag_docx, out_docx):
    work = os.path.join(SRC_DIR, "rev3d_unpacked")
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

    if any(c.tag == q(W, "p") and "R.3 Stop-Free Passive Frontal Clearance" in wtext(c) for c in body):
        fail("DOCX already contains Section R.3; run on clean pre-rev3d DOCX")

    # 1. Regenerate all 39 existing Section 2.2 code listings to exact current line numbers
    for key in r3c.ALL_LISTINGS:
        if key not in frags or not frags[key]:
            fail(f"missing fragment for listing {key!r}")
        tbl = r3c.find_listing(body, key)
        r3c.set_listing(tbl, frags[key])
    print(f"Updated all {len(r3c.ALL_LISTINGS)} Section 2.2 code listings to exact current line numbers.")

    # 2. Append ISS-190 row to Table R.1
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
    r3c.append_rows_to_table_r1(tbl_r1, REV_ROWS_R2D)

    # 3. Locate anchor immediately after Figure R.20 caption (end of Section R.2)
    anchor = next(
        (c for c in body if c.tag == q(W, "p") and wtext(c).strip().startswith("Figure R.20 ")),
        None,
    )
    if anchor is None:
        fail("Caption 'Figure R.20 ' not found")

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
    next_id = max([97000] + list(used_ids) + list(used_pic_ids)) + 1

    added_zip = []
    fig_map = {}
    for label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, bdr, new_pg, exp_p in R3_FIGURES:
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

    # 5. Build Section R.3 elements
    elems = []
    elems.append(
        r3c.make_para(
            "Heading2",
            r3c.make_run_xml(
                "R.3 Stop-Free Passive Frontal Clearance (C, k Tuning), Undamped Trunk Collision, "
                "and Frontal-Frequency Lissajous Sweep (Round 2d)",
                sz_halfpt=26,
                bold=True,
            ),
            extra_ppr='<w:pageBreakBefore/><w:keepNext/><w:spacing w:before="0" w:after="120"/>',
        )
    )
    for para_txt in R3_INTRO_PARAGRAPHS:
        elems.append(r3c.make_body_para(para_txt))

    # Table R.4 (11 pt TNR, widths sum = 9016)
    elems.append(
        r3c.make_caption(
            "Table R.4",
            "Stop-free passive frontal clearance trials (HasStop = False, Dempster 74 kg / 171 cm arm, 3D trunk boundary at -4.512 deg)",
            keep_next=True,
            space_before=80,
            space_after=60,
        )
    )
    t4_headers = [
        "Trial Group",
        "k / C (N m/rad, N m s/rad)",
        "zeta",
        "Rel. (deg)",
        "min theta (deg)",
        "t_settle (s)",
        "Clear -4.5?",
    ]
    t4_widths = [1820, 1980, 740, 960, 1280, 1080, 1156]  # sum = 9016
    t4_rows = load_table_r4_rows()
    elems.append(r3c.make_data_table(t4_headers, t4_rows, t4_widths, sz_halfpt=22, left_cols=(0,)))

    # Table R.5 (11 pt TNR, widths sum = 9016)
    elems.append(r3c.make_spacer(before=60, after=40, sz=8))
    elems.append(
        r3c.make_caption(
            "Table R.5",
            "Frontal-frequency Lissajous sweep (f_sag = 0.25 Hz fixed, A_sag = 30 deg, A_fro = 4 deg, HasStop = False) comparing Phase front. = 0 deg and 90 deg",
            keep_next=True,
            space_before=60,
            space_after=60,
        )
    )
    t5_headers = [
        "Ratio",
        "f_sag / f_fro (Hz)",
        "Phase (deg)",
        "Topology",
        "RMSE sag / fro (deg)",
        "Abduction range (deg)",
        "max |tau_fro| (N m)",
    ]
    t5_widths = [720, 1340, 900, 1240, 1780, 1680, 1356]  # sum = 9016
    t5_rows = load_table_r5_rows()
    elems.append(r3c.make_data_table(t5_headers, t5_rows, t5_widths, sz_halfpt=22, left_cols=(3,)))

    # Figures R.21 to R.28 + dedicated explanatory paragraphs
    for label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, bdr, new_pg, exp_p in R3_FIGURES:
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
    check_no_dashes(full_txt, "Section R.3 XML")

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
        f"OK: updated {len(r3c.ALL_LISTINGS)} listings, appended ISS-190 to Table R.1, "
        f"appended Section R.3 (Table R.4 [{len(t4_rows)} rows], Table R.5 [{len(t5_rows)} rows], "
        f"Figures R.21..R.28) -> {out_docx}"
    )


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--gen-md":
        r3c.generate_md(sys.argv[2])
    elif len(sys.argv) == 5 and sys.argv[1] == "--apply":
        apply_patch(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print("Usage:")
        print("  rev3d_patch.py --gen-md <listings.md>")
        print("  rev3d_patch.py --apply <in.docx> <listings.docx> <out.docx>")
        sys.exit(2)


if __name__ == "__main__":
    main()

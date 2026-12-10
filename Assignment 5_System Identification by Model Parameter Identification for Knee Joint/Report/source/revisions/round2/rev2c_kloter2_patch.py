"""Patch rev2c (Kloter 2, ISS-169): append strictly inside the REVISION section of
the Assignment 5 master report:
  - 1 tracking row (ISS-169) appended to Table R.1
  - Section R.2 (Subsections R.2.1 to R.2.4 substantive prose, explicit 11 pt
    comparison Tables R.3, R.4, and R.5, plus framed live Delphi 13 CE GUI
    screenshots Figures R.11 to R.14, 2 per page) placed immediately after
    Figure R.10 caption on a new page.

Guarantees:
- Preserves Chapters I to III, References, word/header1.xml (blank cover
  attendance box), and Section R.1 (Table R.2 and Figures R.1 to R.10) untouched,
  verified via SHA-256 digest of everything before REVISION AND of Section R.1.
- Keeps the revision page heading strictly "REVISION".
- Uses explicit 11 pt Times New Roman (w:sz="22") on Tables R.3, R.4, and R.5.
- Follows strict ECMA-376 CT_TcPrInner child ordering (tcW, tcBorders, shd, tcMar, vAlign).
- Uses strictly unique positive 32-bit wp:docPr/@id and pic:cNvPr/@id values.
- Asserts zero duplicate [Content_Types].xml entries, zero broken rIds, and zero
  em dashes or en dashes across the entire document.
"""
import copy
import hashlib
import os
import shutil
import sys
import tempfile
import zipfile
from collections import Counter
from lxml import etree
from PIL import Image

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
FIG_DIR = os.path.join(SOURCE_DIR, "fig")
EMU_PER_INCH = 914400
TEXT_WIDTH = 9026
EXPECTED_PREFIX_SHA16 = "1d6c36c255929b97"


def q(ns, tag):
    return f"{{{ns}}}{tag}"


def wtext(el):
    return "".join(t.text or "" for t in el.iter(q(W, "t")))


def fail(msg):
    print("ERROR:", msg, file=sys.stderr)
    sys.exit(1)


def xml_el(s):
    return etree.fromstring(s.encode("utf-8"))


def esc(s):
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def make_run_xml(text, sz_halfpt=22, bold=False, italic=False, font="Times New Roman", color="000000"):
    b_tag = "<w:b/><w:bCs/>" if bold else ""
    i_tag = "<w:i/><w:iCs/>" if italic else ""
    return (
        f'<w:r><w:rPr>'
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
        f'{b_tag}{i_tag}'
        f'<w:color w:val="{color}"/>'
        f'<w:sz w:val="{sz_halfpt}"/><w:szCs w:val="{sz_halfpt}"/>'
        f'</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>'
    )


def make_para(style_id, runs_xml, extra_ppr=""):
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="{style_id}"/>{extra_ppr}</w:pPr>'
        f'{runs_xml}</w:p>'
    )


def make_body_para(text, space_after=110):
    return make_para(
        "FirstParagraph",
        make_run_xml(text, sz_halfpt=24),
        extra_ppr=f'<w:jc w:val="both"/><w:spacing w:before="0" w:after="{space_after}" w:line="276" w:lineRule="auto"/>',
    )


def make_subhead(text, space_before=160, space_after=80, page_break=False):
    pb = "<w:pageBreakBefore/>" if page_break else ""
    return make_para(
        "Heading3",
        make_run_xml(text, sz_halfpt=24, bold=True),
        extra_ppr=f'{pb}<w:keepNext/><w:spacing w:before="{space_before}" w:after="{space_after}"/>',
    )


def make_spacer(before=0, after=60, sz=8):
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr>'
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="120" w:lineRule="auto"/>'
        f'</w:pPr><w:r><w:rPr><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
        f'<w:t xml:space="preserve"></w:t></w:r></w:p>'
    )


def make_caption(label, text, keep_next=False, space_before=50, space_after=80):
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=20, bold=True, italic=True)
        + make_run_xml(text, sz_halfpt=20, bold=False, italic=True)
    )
    return make_para(
        "CaptionText",
        runs,
        extra_ppr=(
            f'<w:jc w:val="center"/>{kn}'
            f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="240" w:lineRule="auto"/>'
        ),
    )


def make_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.20, max_h_in=3.40):
    with Image.open(img_path) as im:
        pw, ph = im.size
    aspect = ph / float(pw)
    w_in = max_w_in
    h_in = w_in * aspect
    if h_in > max_h_in:
        h_in = max_h_in
        w_in = h_in / aspect
    cx = int(round(w_in * EMU_PER_INCH))
    cy = int(round(h_in * EMU_PER_INCH))
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:jc w:val="center"/><w:keepNext/>'
        f'<w:spacing w:before="50" w:after="26"/></w:pPr>'
        f'<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="Picture {docpr_id}" descr="{esc(descr)}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="{PIC}">'
        f'<pic:pic>'
        f'<pic:nvPicPr>'
        f'<pic:cNvPr id="{pic_id}" name="{esc(os.path.basename(img_path))}"/>'
        f'<pic:cNvPicPr><a:picLocks noChangeAspect="1"/></pic:cNvPicPr>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill>'
        f'<pic:spPr>'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:ln w="9525"><a:solidFill><a:srgbClr val="9AA5B1"/></a:solidFill></a:ln>'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )


def make_table(headers, rows, widths, aligns=None, sz_halfpt=22, bold_rows=None, pad_tb=52):
    assert sum(widths) == TEXT_WIDTH, f"widths sum {sum(widths)} != {TEXT_WIDTH}"
    if aligns is None:
        aligns = ["left"] * len(headers)
    if bold_rows is None:
        bold_rows = set()
    total_w = sum(widths)
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = []
    h_cells = []
    for w, h, al in zip(widths, headers, aligns):
        h_cells.append(
            f'<w:tc><w:tcPr>'
            f'<w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:tcBorders>'
            f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
            f'</w:tcBorders>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="BDD7EE"/>'
            f'<w:tcMar><w:top w:w="65" w:type="dxa"/><w:bottom w:w="65" w:type="dxa"/>'
            f'<w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tcMar>'
            f'<w:vAlign w:val="center"/>'
            f'</w:tcPr>'
            f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:jc w:val="{al}"/>'
            f'<w:spacing w:before="0" w:after="0" w:line="228" w:lineRule="auto"/></w:pPr>'
            f'{make_run_xml(h, sz_halfpt=sz_halfpt, bold=True)}</w:p></w:tc>'
        )
    trs.append(f'<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>{"".join(h_cells)}</w:tr>')
    for idx, rdata in enumerate(rows):
        is_last = idx == len(rows) - 1
        bot = (
            '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            if is_last
            else '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        )
        shd = '<w:shd w:val="clear" w:color="auto" w:fill="F7F9FC"/>' if (idx % 2 == 1) else ""
        is_bold = idx in bold_rows
        d_cells = []
        for w, val, al in zip(widths, rdata, aligns):
            d_cells.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:tcBorders>{bot}</w:tcBorders>'
                f'{shd}'
                f'<w:tcMar><w:top w:w="{pad_tb}" w:type="dxa"/><w:bottom w:w="{pad_tb}" w:type="dxa"/>'
                f'<w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="top"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:jc w:val="{al}"/>'
                f'<w:spacing w:before="0" w:after="0" w:line="228" w:lineRule="auto"/></w:pPr>'
                f'{make_run_xml(val, sz_halfpt=sz_halfpt, bold=is_bold)}</w:p></w:tc>'
            )
        trs.append(f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(d_cells)}</w:tr>')
    return xml_el(
        f'<w:tbl {NSMAP_ATTRS}>'
        f'<w:tblPr>'
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        f'<w:left w:val="none"/>'
        f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblLook w:val="0420" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        f'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


REV_ROW_169 = [
    "Batch-2 demo revision (2026-12-10)",
    "Drive training strictly by Target RMSE (0.5 and 0.1 deg) with locked iteration counter and live plateau warning; vary c, k1 to k4, phi1, phi2, mu0; prepare pre-saved presets",
    "Promoted Target RMSE (deg) to row 1 of vleOpt (default 0.5 deg), removed the editable iteration cap completely, and added a locked read-only live counter caption (lblIterCount). With Target RMSE > 0, TKneeIdentifier (MaxIter = 0, StopOnPlateau = False) stops automatically only when RMSE <= Target RMSE; on plateau above target it logs a bold orange WARNING and keeps running live (250 ms pace in Identify and across passes in START REAL-TIME) until manual Stop. Added Release offset (samples) in vleData (default 8 = 0.375 s, auto-0 on synth_*.DAT) with central-difference omega0, cutting Trial 1 RMSE from 1.5616 to 1.0980 deg with physiological k1 = +4.6535 N m > 0. Added full 48-run parameter-variation comparison tables (c, k1 to k4, phi1, phi2, mu0, tau), global TRF floor (1.0979 deg) and Coulomb proof (0.4878 deg), TestKnee C21 to C22 (66 PASS, 0 FAIL), 5 presets in Data/, and 4 live captures (ISS-169).",
    "Sec. R.2, Tables R.3 to R.7, Figs. R.11 to R.14, ISS-169",
]

SHOTS_R2C = [
    (
        "Figure R.11",
        "fig2_r2c_gui_measured_off8_top.png",
        "image_r2c_11_meas_off8_top.png",
        "(Kloter 2 revision, ISS-169) Live capture of Tab 1 on passsive2 (1).DAT with Release offset (samples) = 8 "
        "(t0 = 3.656 s, theta0 = 67.58 deg, omega0 = 4.863 rad/s, N = 248) while Identify is running live past the "
        "convergence plateau (iter 360, Stop button active): the fit locks onto the physiological global minimum "
        "(RMSE = 1.0980 deg, k1 = +4.6657 N m > 0, rest angle 73.48 deg) and displays a bold orange WARNING in "
        "Messages and warnings stating that plateau was reached above Target RMSE = 0.5 deg while keeping the "
        "solver live until manual Stop",
        "Measured T1 off=8 live plateau + orange WARNING",
    ),
    (
        "Figure R.12",
        "fig2_r2c_gui_measured_off8_analysis.png",
        "image_r2c_12_meas_off8_analysis.png",
        "(Kloter 2 revision, ISS-169) Live capture of Tab 2 (Torque, phase plane and residual) during the same "
        "plateau run (iter 366), with the left column scrolled to Gradient descent confirming that the editable "
        "iteration cap has been removed (7 rows in vleOpt, Target RMSE (deg) = 0.5 in row 1) and replaced by the "
        "locked bold orange live caption Iterations (locked): 366 | PLATEAU > target (press Stop). The extension "
        "torque k1 exp(-k2(theta - phi1)) stays strictly positive (+5 N m near 0 deg) with max |e| = 2.517 deg",
        "Tab 2 positive k1 torque + locked lblIterCount",
    ),
    (
        "Figure R.13",
        "fig2_r2c_gui_synth_target05.png",
        "image_r2c_13_synth_target05.png",
        "(Kloter 2 revision, ISS-169) Tab 1 on Data/synth_noise000.DAT (auto-switched to Release offset = 0, "
        "Target RMSE = 0.5 deg, mu0 = 1, default start parameters): stops automatically upon meeting the error "
        "goal with green caption Iterations (locked): 32 | TARGET REACHED (0.473 deg) after 32 iterations "
        "(31 accepted, 1 rejected, J = 0.008706 rad^2, final RMSE = 0.4725 deg <= 0.5 deg, max |e| = 2.165 deg)",
        "Synthetic noiseless hits 0.5 deg target (32 iter)",
    ),
    (
        "Figure R.14",
        "fig2_r2c_gui_synth_target01.png",
        "image_r2c_14_synth_target01.png",
        "(Kloter 2 revision, ISS-169) Tab 1 on Data/synth_noise000.DAT scrolled to the top to confirm automatic "
        "Release offset (samples) = 0 with Target RMSE = 0.1 deg and mu0 = 1: stops automatically with status "
        "RMSE target reached after 50 iterations (49 accepted, 1 rejected, J = 0.000376 rad^2, final RMSE = "
        "0.0982 deg <= 0.1 deg, max |e| = 0.302 deg), with measured and model curves visually indistinguishable",
        "Synthetic noiseless hits 0.1 deg target (50 iter)",
    ),
]


def digest_elements(els):
    h = hashlib.sha256()
    for el in els:
        h.update(etree.tostring(el, encoding="utf-8"))
    return h.hexdigest()


def apply(in_docx, out_docx):
    # Collect all prose and table text first to enforce zero em/en dashes
    p_intro = (
        "Following the second-batch demonstration feedback (ISS-169), I revised Assignment 5 strictly inside "
        "this addendum and the Delphi program while keeping Chapters I to III, References, and Section R.1 "
        "byte-identical. Two concrete requirements motivated the revision: first, training termination must be "
        "driven by a target angular error (Target RMSE = 0.5 deg and 0.1 deg) rather than an iteration count, "
        "so any convergence above the target is flagged explicitly as a diagnostic warning rather than treated "
        "as a completed fit; second, all passive-torque parameters (c, k1 to k4, phi1, phi2) and the adaptation "
        "gain mu0 must be tuned systematically to approach 0.5 deg and 0.1 deg as closely as the physical model "
        "permits, with the best verified parameter sets pre-saved in Data/ for immediate recall during the live "
        "demonstration."
    )

    p_r21 = (
        "In earlier workflows, displaying an editable maximum-iteration input (even when relabelled as a safety "
        "cap) gave the impression that training still terminates on an iteration limit rather than on the error "
        "goal. In Program/Unit1.dfm and Program/Unit1.pas, I therefore removed the editable iteration-cap row "
        "completely from vleOpt (leaving 7 configuration rows with Target RMSE (deg) = 0.5 in row 1 and plateau "
        "detection thresholds Plateau detect: rel. dJ and Plateau detect: calm iters in rows 4 and 5) and added "
        "a locked read-only live caption lblIterCount directly beneath vleOpt. Inside Program/KneeModel.pas, "
        "TIdentSettings now accepts MaxIter = 0 (unlimited) and StopOnPlateau: Boolean, while TKneeIdentifier "
        "exposes read-only PlateauReached, PlateauIter, and PlateauMsg properties. Whenever Target RMSE > 0 is "
        "active in the GUI (MaxIter = 0, StopOnPlateau = False), the solver stops automatically if and only if "
        "RMSE <= Target RMSE (turning lblIterCount bold green with TARGET REACHED and logging a clean INFO "
        "confirmation). If convergence plateau is reached while RMSE still exceeds Target RMSE (either relative "
        "dJ < RelTol for Patience accepted iterations or step-scale reduction reaching 1e-9), TKneeIdentifier "
        "keeps running live without stopping, logs a single bold orange WARNING in Messages and warnings, turns "
        "lblIterCount bold orange (PLATEAU > target (press Stop)), and continues updating the real-time charts "
        "and 3D OpenGL view (paced at 250 ms per step during Identify, or pass-by-pass during START REAL-TIME) "
        "until the operator explicitly presses Stop. This coupling makes plateau behavior immediately visible "
        "on the live curves instead of hiding behind an automatic iteration cutoff."
    )

    p_r22 = (
        "Inspecting the initial samples of Trial 1 in passsive2 (1).DAT explains why starting the ODE simulation "
        "directly at the detected release sample (index 70, t = 3.281 s, theta0 = 7.23 deg, omega0 = 0) yields "
        "a 1.5616 deg floor with a non-physical negative extension parameter (k1 = -3.3689 N m). Computing the "
        "measured angular acceleration from central second differences reveals only +6.35 rad/s^2 at sample 70, "
        "compared with +26.10 rad/s^2 predicted by gravity alone (m g lc cos(theta) / I for BW = 60 kg, "
        "BH = 170 cm). Measured acceleration remains well below the gravitational free-fall acceleration across "
        "samples 70 through 77 (+10.21 to +18.21 rad/s^2 versus +25.79 to +15.33 rad/s^2) because the examiner's "
        "hand still supports and decelerates the shank during manual release. To compensate for that unmodelled "
        "upward hand force near 0 deg, unconstrained optimisation drives k1 negative; conversely, enforcing "
        "k1 >= 0 from t = 0 forces k1 = 0 and degrades RMSE to 3.4672 deg. I therefore added a Release offset "
        "(samples) row to vleData (default 8 samples = 0.375 s for measured files, automatically switched to 0 "
        "when loading synth_*.DAT) and updated DetectTrials in KneeModel.pas to estimate the initial angular "
        "velocity omega0 at the shifted start index via a central finite difference, (theta[s+1] - theta[s-1]) / "
        "(t[s+1] - t[s-1]). For Trial 1 at offset 8 (sample 78, t = 3.656 s, N = 248), the free-swing initial "
        "state is theta0 = 67.58 deg and omega0 = +4.8630 rad/s. Eliminating this 0.375 s hand-release transient "
        "immediately lowers Trial 1 RMSE from 1.5616 deg (or 3.4672 deg with k1 >= 0) to 1.0980 deg while "
        "naturally recovering a physiologically valid positive extension stiffness k1 = +4.6535 N m > 0 without "
        "requiring artificial parameter clamping."
    )

    p_r23a = (
        "To evaluate systematically how every starting parameter and adaptation hyperparameter affects "
        "convergence and target-RMSE attainment, I compiled a 48-run Free Pascal sweep directly against "
        "Program/KneeModel.pas varying all eight inputs: damping c (0.10 to 1.50), extension stiffness k1 "
        "(-2.0 to 10.0, plus k1 >= 0 bound), extension rate k2 (0.35 to 12.0), flexion stiffness k3 (-0.50 to "
        "-10.0), flexion rate k4 (0.58 to 6.00), phase offsets phi1 (0, 10, 20 deg) and phi2 (60, 70, 80 deg) "
        "in both 5-parameter fixed and 7-parameter unlocked modes, adaptation gain mu0 (0.05 to 5.00), decay "
        "constant tau (300, 1000, 3000), diagonal scaling versus unscaled gradient descent, and all measured "
        "trials (Trial 1 at offset 0 and 8, Trial 2, Trial 3, and All-3 combined). Table R.3 summarizes the "
        "measured-data variations and Table R.4 summarizes the matched-model synthetic variations on "
        "Data/synth_noise000.DAT. Across all 38 measured combinations (Table R.3), every convergent start "
        "reaches the exact same 1.0979 to 1.0987 deg plateau at offset 8 (with far starts in k1 to k4 gliding "
        "monotonically down the curved exponential valley to 1.0982 to 1.1121 deg by 5000 iterations), and zero "
        "of 38 measured runs reach 0.5 deg. Varying phi1 or phi2 in 5-parameter mode (or unlocking all 7 "
        "parameters) produces the same 1.0979 to 1.0981 deg floor because k1 and k3 automatically rescale to "
        "absorb phase shifts (s_phi1 = k1 k2 s_k1, s_phi2 = -k3 k4 s_k3). By contrast, on the matched synthetic "
        "plant (Table R.4), 9 of 10 variations reach <= 0.5 deg (in 29 to 718 iterations) or <= 0.1 deg (in 50 "
        "to 1706 iterations), while setting mu0 = 0.1 too small stalls at 1.0892 deg, cleanly illustrating the "
        "difference between a fixable hyperparameter tuning fault and a physical model-plant lower bound."
    )

    p_r23b = (
        "Crucially, independent verification with a second-order Trust-Region Reflective nonlinear least-squares "
        "solver (Table R.5) proves that the 1.0980 deg plateau in Table R.3 is a hard structural lower bound of "
        "Equations (1.3) and (1.4), not an optimizer or step-size limitation. Our scaled gradient-descent solver "
        "already sits within 0.0001 deg of the exact 5-parameter global minimum (1.0979 deg). Freeing all nine "
        "variables (c, k1 to k4, phi1, phi2, theta0, omega0) lowers the global minimum by only 0.0033 deg to "
        "1.0946 deg, and additionally freeing the anthropometric ratio m g lc / I (equivalent to searching over "
        "arbitrary body heights) still stalls at 1.0945 deg. Because TKneeIdentifier already implements "
        "backtracking adaptive mu scaling plus Save/Load parameter checkpointing, repeatedly recalling saved "
        "parameters with smaller mu cannot reduce Equation (1.4) below 1.0979 deg. Residual diagnostics explain "
        "the physical cause: the optimal residual at 1.0979 deg is strongly structured rather than white noise "
        "(lag-1 autocorrelation 0.952, dominant spectral peaks at 0.86 to 1.12 Hz matching the pendulum "
        "frequency, and segment RMS rising from 0.999 deg over 2 to 5 s to 1.461 deg over 5 to 8 s before "
        "settling to 0.636 deg over 8 to 12 s). Linear viscous damping (-c theta') predicts a slow exponential "
        "envelope decay, whereas the real pendulum test exhibits amplitude-independent dry Coulomb friction in "
        "the joint capsule and electrogoniometer. Adding a single diagnostic Coulomb term -fc tanh(theta' / 0.1) "
        "with fc = 0.1493 N m (only 1.6 % of gravity torque m g lc = 9.10 N m) cuts Trial 1 RMSE by more than "
        "half from 1.0979 deg to 0.4878 deg (strictly below 0.5 deg). I intentionally keep Equation (1.4) "
        "unmodified in the Delphi program to remain faithful to the course specification while reporting this "
        "structural proof transparently. For the 0.1 deg target, the measured resting-tail standard deviation "
        "over the final 2 s is already 0.118 deg (Trial 1), 0.138 deg (Trial 2), and 0.125 deg (Trial 3), "
        "placing 0.1 deg strictly below the sensor noise floor."
    )

    p_r24 = (
        "To make live demonstration straightforward and reproducible, I generated and round-trip verified five "
        "native parameter files in Data/ using KneeModel.ParamFileLines and ParseParamFile. Table R.6 lists "
        "the complete identified parameter vectors (c, k1, k2, k3, k4, phi1, phi2) stored in those presets, "
        "and Table R.7 maps every preset file and the four updated live Delphi 13 CE screenshots (Figures R.11 "
        "to R.14) to its demonstration role alongside Free Pascal regression cases C21 and C22 (TestKnee.dpr, "
        "66 PASS and 0 FAIL across C1 to C22, verifying both offset-8 physiological recovery and locked-iteration "
        "live plateau continuation until manual Stop). Loading Data/best_measured_trial1_off8.txt (mirrored to "
        "Data/knee_parameters.txt) and pressing Identify immediately demonstrates live plateau warning at "
        "1.0980 deg (k1 = +4.6535 N m > 0) while remaining live until manual Stop, whereas loading "
        "Data/synth_noise000.DAT with mu0 = 1.0 demonstrates automatic Target RMSE termination in 32 iterations "
        "(0.4725 deg <= 0.5 deg) and 50 iterations (0.0982 deg <= 0.1 deg)."
    )

    # Table R.3: Full parameter-variation sweep on measured passsive2 (1).DAT (c, k1..k4, phi1, phi2, mu0, tau) [11 pt TNR]
    t3_headers = ["Parameter Varied / Case (Target 0.5 deg)", "mu0", "Iter", "RMSE0->Fin", "k1_f", "Convergence", "Hit?"]
    t3_widths = [2766, 760, 960, 1520, 800, 1620, 600]  # sum = 9026
    t3_aligns = ["left", "right", "right", "right", "right", "left", "center"]
    t3_rows = [
        ["T1 off=8: Tuned base (c=0.3,k1=4.5,k2=0.35,k3=-5.5,k4=0.58)", "0.5", "1096", "1.29->1.0980", "+4.65", "Converged (plateau)", "No"],
        ["T1 off=8: Default start (c=0.5,k1=0.1,k2=5,k3=-1,k4=3)", "0.5", "5000*", "7.49->1.1090", "+4.08", "Slow valley (>0.5)", "No"],
        ["T1 off=8: Tuned base with k1 >= 0 bound", "0.5", "1096", "1.29->1.0980", "+4.65", "Converged (plateau)", "No"],
        ["T1 off=8: Vary c0 = 0.10 (low damping)", "0.5", "27", "10.3->1.0979", "+4.72", "Converged (plateau)", "No"],
        ["T1 off=8: Vary c0 = 0.50 / 1.50 (high damping)", "0.5", "1460/1749", "7.78->1.0980", "+4.63", "Converged (plateau)", "No"],
        ["T1 off=8: Vary k1_0 = -2.0 (negative start)", "0.5", "5000*", "29.1->1.1082", "+4.06", "Slow valley (>0.5)", "No"],
        ["T1 off=8: Vary k1_0 = 0.10 / 10.0", "0.5", "5000*", "15.1->1.1009", "+5.84", "Slow valley (>0.5)", "No"],
        ["T1 off=8: Vary k2_0 = 1.50 / 5.00 / 12.0", "0.5", "5000*", "10.0->1.0987", "+4.16", "Slow valley (>0.5)", "No"],
        ["T1 off=8: Vary k3_0 = -0.50 / -2.00", "0.5", "5000*", "21.2->1.1015", "+3.81", "Slow valley (>0.5)", "No"],
        ["T1 off=8: Vary k3_0 = -10.0 (strong flexion)", "0.5", "3628", "19.4->1.0984", "+5.79", "Converged (plateau)", "No"],
        ["T1 off=8: Vary k4_0 = 1.50 / 3.00", "0.5", "5000*", "12.8->1.0982", "+4.24", "Slow valley (>0.5)", "No"],
        ["T1 off=8: Vary k4_0 = 6.00 (steep flexion)", "0.5", "4122", "12.8->1.0982", "+4.19", "Converged (plateau)", "No"],
        ["T1 off=8: Vary phi1 = 0 deg (5p fixed)", "0.5", "2912", "1.81->1.0981", "+4.89", "Converged (plateau)", "No"],
        ["T1 off=8: Vary phi1 = 20 deg (5p fixed)", "0.5", "19", "1.30->1.0979", "+4.45", "Converged (plateau)", "No"],
        ["T1 off=8: Vary phi2 = 60 deg / 80 deg (5p fixed)", "0.5", "2291/911", "3.02->1.0980", "+4.43", "Converged (plateau)", "No"],
        ["T1 off=8: All 7p unlocked (phi1=12.9, phi2=69.8)", "0.5", "525", "1.29->1.0980", "+4.58", "Converged (plateau)", "No"],
        ["T1 off=8: Vary mu0 = 0.05 / 0.20 (small gain)", "0.05/0.2", "145/754", "1.29->1.0981", "+4.63", "Converged (plateau)", "No"],
        ["T1 off=8: Vary mu0 = 1.00 / 2.00 / 5.00 (halved)", "1..5", "1085-1105", "1.29->1.0980", "+4.66", "Converged (plateau)", "No"],
        ["T1 off=8: Vary tau = 300 / 3000 (decay)", "0.5", "762/1210", "1.29->1.0980", "+4.66", "Converged (plateau)", "No"],
        ["T1 off=8: Plain GD unscaled (mu0 = 0.001)", "0.001", "411", "1.29->1.0987", "+4.51", "Converged (plateau)", "No"],
        ["T1 off=0: Default start (free vs k1 >= 0)", "0.5", "172/58", "9.12->1.56/3.47", "-3.37/0", "Converged (hand trans.)", "No"],
        ["T1 off=0: Tuned start / 7p unlocked", "0.5", "5000*", "9.12->1.5625", "-0.46", "Slow valley (off=0)", "No"],
        ["T2 / T3 / All-3 off=8: Tuned start (5p)", "0.5", "5000*", "1.28->1.0586", "+4.92", "T2 1.14, T3 1.06, All 1.12", "No"],
    ]

    # Table R.4: Matched synthetic parameter-variation comparison (Data/synth_noise000.DAT) [11 pt TNR]
    t4_headers = ["Synthetic Case (synth_noise000.DAT, off=0)", "Target", "mu0", "Iter", "RMSE0->Fin", "Status", "Hit?"]
    t4_widths = [3086, 840, 660, 740, 1460, 1640, 600]  # sum = 9026
    t4_aligns = ["left", "right", "right", "right", "right", "left", "center"]
    t4_rows = [
        ["Default start (5p, mu0 = 0.1 too small)", "0.5", "0.1", "5000*", "6.92->1.0892", "Slow (tuning fault)", "No"],
        ["Default start (5p, mu0 = 0.5)", "0.5", "0.5", "490", "6.92->0.4814", "Target reached", "Yes"],
        ["Default start (5p, mu0 = 1.0)", "0.5", "1.0", "32", "6.92->0.4725", "Target reached", "Yes"],
        ["Default start (5p, mu0 = 2.0)", "0.5", "2.0", "29", "6.92->0.4655", "Target reached", "Yes"],
        ["Default start (5p, mu0 = 0.5)", "0.1", "0.5", "590", "6.92->0.0999", "Target reached", "Yes"],
        ["Default start (5p, mu0 = 1.0)", "0.1", "1.0", "50", "6.92->0.0982", "Target reached", "Yes"],
        ["High damping start c0 = 1.20 (5p)", "0.5", "0.5", "31", "10.6->0.4946", "Target reached", "Yes"],
        ["Far stiffness start k1=3, k2=1.5, k3=-4, k4=1.2", "0.1", "0.5", "1706", "6.41->0.0998", "Target reached", "Yes"],
        ["Mismatched phi1 = 20 deg, phi2 = 60 deg (5p)", "0.5", "0.5", "718", "6.98->0.4759", "Target reached", "Yes"],
        ["Mismatched phi1 = 20 deg, phi2 = 60 deg (7p)", "0.5", "0.5", "478", "6.98->0.4982", "Target reached", "Yes"],
    ]

    # Table R.5: Global floor proof & structural residual diagnosis (11 pt Times New Roman)
    t5_headers = ["Model / Verification Case (T1, off=8)", "Free Vars", "RMSE (deg)", "Physical Interpretation"]
    t5_widths = [2686, 1460, 1100, 3780]  # sum = 9026
    t5_aligns = ["left", "center", "right", "left"]
    t5_rows = [
        ["Delphi / FPC TKneeIdentifier (preset)", "5 (c, k1..k4)", "1.0980", "Within 0.0001 deg of exact 5p global optimum; adaptive mu + Recall cannot break floor"],
        ["2nd-order TRF global minimum (Winter)", "5 (c, k1..k4)", "1.0979", "Exact lower bound of Eq. (1.3)-(1.4) for fixed BW=60 kg, BH=170 cm"],
        ["2nd-order TRF + free phi1, phi2, th0, w0", "9", "1.0946", "Freeing phase offsets and initial release state saves only 0.0033 deg"],
        ["2nd-order TRF + free grav/I (free BH)", "8 (BH=153.4)", "1.0945", "Anthropometry mismatch is not the limiting cause of the 1.095 deg floor"],
        ["Resting-tail sensor noise (last 2 s)", "Data only", "0.1181", "Trial 1 noise floor (T2: 0.138, T3: 0.125 deg); 0.1 deg target is below sensor noise"],
        ["Diagnostic: Winter + Coulomb friction", "6 (fc=0.149)", "0.4878", "Single dry-friction term (1.6 % of m g lc) halves RMSE below 0.5 deg; proves viscous-only undermodelling"],
    ]

    # Table R.6: Complete identified parameter vectors of the pre-saved presets in Data/ (11 pt TNR)
    t6_headers = ["Preset (in Data/)", "c", "k1 (N m)", "k2", "k3 (N m)", "k4", "RMSE (deg)"]
    t6_widths = [3166, 860, 1080, 820, 1080, 820, 1200]  # sum = 9026
    t6_aligns = ["left", "right", "right", "right", "right", "right", "right"]
    t6_rows = [
        ["best_measured_trial1_off8.txt*", "0.2942", "+4.6535", "0.3612", "-5.5020", "0.5962", "1.0980"],
        ["best_measured_trial1_off0.txt", "0.3137", "-3.3689", "7.2087", "-2.2469", "1.7307", "1.5616"],
        ["best_synth_target05.txt (32 it)", "0.3149", "+0.7967", "4.8431", "-2.2040", "1.7917", "0.4725"],
        ["best_synth_target01.txt (50 it)", "0.3183", "+1.4453", "8.3736", "-2.2298", "1.7556", "0.0982"],
    ]

    # Table R.7: Pre-saved presets + Figures R.11 to R.14 index (11 pt Times New Roman)
    t7_headers = ["Preset File (Data/) / Figure", "Dataset (Offset)", "Target / RMSE", "Role in Live Demonstration"]
    t7_widths = [3026, 1940, 1240, 2820]  # sum = 9026
    t7_aligns = ["left", "left", "left", "left"]
    t7_rows = [
        ["best_measured_trial1_off8.txt*", "passsive2 (1).DAT (off=8)", "0.5 / 1.0980 deg", "Primary demo preset (k1=+4.654 > 0); triggers live orange plateau WARNING until manual Stop"],
        ["best_measured_trial1_off0.txt", "passsive2 (1).DAT (off=0)", "0.5 / 1.5616 deg", "Full-swing baseline from t=0 (k1=-3.369 < 0) for side-by-side offset comparison"],
        ["best_synth_target05.txt", "synth_noise000.DAT (off=0)", "0.5 / 0.4725 deg", "Pre-saved solution hitting <= 0.5 deg target automatically (32 iter, mu0=1.0, k1=+0.797)"],
        ["best_synth_target01.txt", "synth_noise000.DAT (off=0)", "0.1 / 0.0982 deg", "Pre-saved solution hitting <= 0.1 deg target automatically (50 iter, mu0=1.0, k1=+1.445)"],
        ["Figure R.11 (Tab 1, off=8, live)", "passsive2 (1).DAT (off=8)", "0.5 / 1.0980 deg", "Live Delphi 13 CE capture during plateau (iter 360): Stop active + orange plateau WARNING"],
        ["Figure R.12 (Tab 2, locked iter)", "passsive2 (1).DAT (off=8)", "0.5 / 1.0980 deg", "Positive ext. torque + 7-row vleOpt (no cap) + bold orange Iterations (locked): 366 caption"],
        ["Figure R.13 (Tab 1, synth)", "synth_noise000.DAT (off=0)", "0.5 / 0.4725 deg", "Automatic stop with green caption Iterations (locked): 32 | TARGET REACHED (0.473 deg)"],
        ["Figure R.14 (Tab 1, synth)", "synth_noise000.DAT (off=0)", "0.1 / 0.0982 deg", "Automatic Release offset=0 and RMSE target reached (<= 0.1 deg) in 50 iter (0.0982 deg)"],
    ]

    # Verify zero em/en dashes across all injected strings
    all_texts = (
        REV_ROW_169
        + [p_intro, p_r21, p_r22, p_r23a, p_r23b, p_r24]
        + t3_headers + [c for r in t3_rows for c in r]
        + t4_headers + [c for r in t4_rows for c in r]
        + t5_headers + [c for r in t5_rows for c in r]
        + t6_headers + [c for r in t6_rows for c in r]
        + t7_headers + [c for r in t7_rows for c in r]
        + [x for s in SHOTS_R2C for x in s]
    )
    joined = " ".join(all_texts)
    if "\u2014" in joined or "\u2013" in joined:
        fail("forbidden em/en dash found in rev2c strings")

    work = tempfile.mkdtemp(prefix="a5_rev2c_")
    try:
        with zipfile.ZipFile(in_docx, "r") as z:
            z.extractall(work)

        parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
        doc_path = os.path.join(work, "word", "document.xml")
        tree = etree.parse(doc_path, parser)
        root = tree.getroot()
        body = root.find(q(W, "body"))

        if any(c.tag == q(W, "p") and "R.2 Kloter 2 Revision" in wtext(c) for c in body):
            fail("DOCX already contains Section R.2; run on clean pre-rev2c backup DOCX")

        children = list(body)
        rev_idx = None
        for i, c in enumerate(children):
            if c.tag == q(W, "p") and wtext(c).strip() == "REVISION":
                rev_idx = i
                break
        if rev_idx is None:
            fail("Heading 'REVISION' not found")

        pre_sha = digest_elements(children[:rev_idx])
        if pre_sha[:16] != EXPECTED_PREFIX_SHA16:
            fail(f"Unexpected pre-REVISION SHA-256: {pre_sha[:16]} != {EXPECTED_PREFIX_SHA16}")

        # Locate Table R.1
        cap_r1 = None
        for c in children[rev_idx:]:
            if c.tag == q(W, "p") and wtext(c).strip().startswith("Table R.1 "):
                cap_r1 = c
                break
        if cap_r1 is None:
            fail("Caption 'Table R.1 ' not found")
        tbl_r1 = cap_r1.getnext()
        while tbl_r1 is not None and tbl_r1.tag != q(W, "tbl"):
            tbl_r1 = tbl_r1.getnext()
        if tbl_r1 is None:
            fail("Table R.1 element not found")

        # Locate Section R.1 start and Figure R.10 caption (end of Section R.1)
        r1_start_idx = None
        fig10_idx = None
        for i in range(rev_idx, len(children)):
            t = wtext(children[i]).strip()
            if children[i].tag == q(W, "p") and t.startswith("R.1 Updated Program Screenshots"):
                r1_start_idx = i
            if children[i].tag == q(W, "p") and t.startswith("Figure R.10 "):
                fig10_idx = i
        if r1_start_idx is None or fig10_idx is None:
            fail(f"Could not locate Section R.1 bounds: start={r1_start_idx}, fig10={fig10_idx}")
        r1_pre_sha = digest_elements(children[r1_start_idx:fig10_idx + 1])

        # Append ISS-169 row to Table R.1 (cloning styling + alternating zebra shading)
        r1_rows = tbl_r1.findall(q(W, "tr"))
        prev_last = r1_rows[-1]
        new_row = copy.deepcopy(prev_last)
        for tc, txt in zip(new_row.findall(q(W, "tc")), REV_ROW_169):
            tcPr = tc.find(q(W, "tcPr"))
            if tcPr is not None:
                old_shd = tcPr.find(q(W, "shd"))
                had_fill = old_shd is not None and (old_shd.get(q(W, "fill")) or "").upper() == "F7F9FC"
                if old_shd is not None:
                    tcPr.remove(old_shd)
                if not had_fill:
                    shd_el = xml_el(f'<w:shd {NSMAP_ATTRS} w:val="clear" w:color="auto" w:fill="F7F9FC"/>')
                    placed = False
                    for tag_after in ("noWrap", "tcMar", "textDirection", "tcFitText", "vAlign"):
                        ref = tcPr.find(q(W, tag_after))
                        if ref is not None:
                            ref.addprevious(shd_el)
                            placed = True
                            break
                    if not placed:
                        tcPr.append(shd_el)
            p = tc.find(q(W, "p"))
            first_r = p.find(q(W, "r"))
            rpr_copy = copy.deepcopy(first_r.find(q(W, "rPr"))) if (first_r is not None and first_r.find(q(W, "rPr")) is not None) else None
            for child in list(p):
                if child.tag != q(W, "pPr"):
                    p.remove(child)
            r_el = etree.SubElement(p, q(W, "r"))
            if rpr_copy is not None:
                r_el.append(rpr_copy)
            else:
                r_el.append(xml_el(
                    f'<w:rPr {NSMAP_ATTRS}>'
                    f'<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
                    f'<w:sz w:val="17"/><w:szCs w:val="17"/></w:rPr>'
                ))
            t_el = etree.SubElement(r_el, q(W, "t"))
            t_el.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            t_el.text = txt
        prev_last.addnext(new_row)

        # Update REVISION intro range ISS-168 -> ISS-169
        for c in children[rev_idx:rev_idx + 5]:
            if c.tag == q(W, "p"):
                for t_el in c.iter(q(W, "t")):
                    if t_el.text and "ISS-168" in t_el.text:
                        t_el.text = t_el.text.replace("ISS-168", "ISS-169")

        # Register 4 new PNGs in word/media and word/_rels/document.xml.rels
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
            for e in root.iter()
            if (e.tag in (q(WP, "docPr"), q(PIC, "cNvPr"))) and (e.get("id") or "").isdigit()
        }

        def alloc_id(seed):
            cand = seed
            while cand in used_ids:
                cand += 1
            used_ids.add(cand)
            return cand

        next_seed = 300001
        added_zip = []
        fig_map = {}
        for label, src_fn, dst_fn, cap_txt, short_desc in SHOTS_R2C:
            src_p = os.path.join(FIG_DIR, src_fn)
            if not os.path.isfile(src_p):
                fail(f"missing screenshot: {src_p}")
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

        # Verify [Content_Types].xml has png default and 0 duplicates
        ct_path = os.path.join(work, "[Content_Types].xml")
        ct_tree = etree.parse(ct_path, parser)
        ct_root = ct_tree.getroot()
        defs = [(e.get("Extension") or "").lower() for e in ct_root if e.tag.endswith("Default")]
        ovrs = [(e.get("PartName") or "").lower() for e in ct_root if e.tag.endswith("Override")]
        if "png" not in defs:
            fail("png Default missing in [Content_Types].xml")
        if any(v > 1 for v in Counter(defs).values()) or any(v > 1 for v in Counter(ovrs).values()):
            fail("duplicate entry in [Content_Types].xml")

        # Build Section R.2 strictly after Figure R.10 caption
        elems = []
        elems.append(
            make_para(
                "Heading2",
                make_run_xml(
                    "R.2 Kloter 2 Revision: Target-Degree Stopping, Release Offset, Parameter Tuning, and Floor Analysis",
                    sz_halfpt=26,
                    bold=True,
                ),
                extra_ppr='<w:pageBreakBefore/><w:keepNext/><w:spacing w:before="0" w:after="120"/>',
            )
        )
        elems.append(make_body_para(p_intro, space_after=110))

        elems.append(make_subhead("R.2.1 Target-RMSE Stopping, Locked Iteration Counter, and Live Plateau Warning", space_before=100, space_after=60))
        elems.append(make_body_para(p_r21, space_after=110))

        elems.append(make_subhead("R.2.2 Examiner-Hand Release Transient and Release Offset", space_before=100, space_after=60))
        elems.append(make_body_para(p_r22, space_after=110))

        elems.append(make_subhead("R.2.3 Parameter-Variation Sweep (c, k1 to k4, phi1, phi2, mu0) and Floor Proof", space_before=100, space_after=60))
        elems.append(make_body_para(p_r23a, space_after=100))

        # Table R.3 (11 pt Times New Roman): Full measured parameter variation sweep (23 rows)
        elems.append(
            make_caption(
                "Table R.3",
                "Systematic parameter-variation convergence comparison on measured passsive2 (1).DAT (BW = 60 kg, BH = 170 cm, Target RMSE = 0.5 deg, *5000-iteration sweep benchmark ceiling; all 38 measured runs stay above 0.5 deg)",
                keep_next=True,
                space_before=50,
                space_after=45,
            )
        )
        elems.append(make_table(t3_headers, t3_rows, t3_widths, aligns=t3_aligns, sz_halfpt=22, bold_rows={0, 3, 13, 15}))
        elems.append(make_spacer(before=0, after=80, sz=8))

        # Table R.4 (11 pt Times New Roman): Matched synthetic parameter variation sweep (10 rows)
        elems.append(
            make_caption(
                "Table R.4",
                "Parameter-variation convergence comparison on matched synthetic Data/synth_noise000.DAT (Release offset = 0, *5000-iteration benchmark ceiling; contrasts mu0 = 0.1 tuning fault against 9/10 target-RMSE hits)",
                keep_next=True,
                space_before=50,
                space_after=45,
            )
        )
        elems.append(make_table(t4_headers, t4_rows, t4_widths, aligns=t4_aligns, sz_halfpt=22, bold_rows={0, 2, 5}))
        elems.append(make_spacer(before=0, after=80, sz=8))

        elems.append(make_body_para(p_r23b, space_after=90))

        # Table R.5 (11 pt Times New Roman): Global floor & Coulomb diagnosis
        elems.append(
            make_caption(
                "Table R.5",
                "Global lower-bound verification and structural model-plant mismatch diagnosis on measured Trial 1 (passsive2 (1).DAT, Release offset = 8, N = 248)",
                keep_next=True,
                space_before=50,
                space_after=45,
            )
        )
        elems.append(make_table(t5_headers, t5_rows, t5_widths, aligns=t5_aligns, sz_halfpt=22, bold_rows={0, 5}))
        elems.append(make_spacer(before=0, after=80, sz=8))

        # Table R.6 (11 pt Times New Roman): Full parameter vectors of presets
        elems.append(
            make_caption(
                "Table R.6",
                "Identified passive-torque parameter vectors stored in Data/ presets (BW = 60 kg, BH = 170 cm, phi1 = 10 deg, phi2 = 70 deg; *also saved as knee_parameters.txt)",
                keep_next=True,
                space_before=50,
                space_after=45,
            )
        )
        elems.append(make_table(t6_headers, t6_rows, t6_widths, aligns=t6_aligns, sz_halfpt=22, bold_rows={0, 3}))

        # Subsection R.2.4 + Table R.7 on clean unbroken page
        elems.append(make_subhead("R.2.4 Pre-Saved Demonstration Presets and Live Delphi 13 CE Captures", space_before=0, space_after=60, page_break=True))
        elems.append(make_body_para(p_r24, space_after=90))

        # Table R.7 (11 pt Times New Roman)
        elems.append(
            make_caption(
                "Table R.7",
                "Pre-saved demonstration parameter files in Data/ (*also saved as knee_parameters.txt) and Kloter 2 live screenshot index (Figures R.11 to R.14)",
                keep_next=True,
                space_before=36,
                space_after=40,
            )
        )
        elems.append(make_table(t7_headers, t7_rows, t7_widths, aligns=t7_aligns, sz_halfpt=22, bold_rows={0}, pad_tb=34))

        # Append 4 framed screenshots: 2 per page (2 balanced pages)
        for i, (label, src_fn, dst_fn, cap_txt, short_desc) in enumerate(SHOTS_R2C):
            rid, src_p = fig_map[src_fn]
            if i % 2 == 0:
                elems.append(xml_el(f'<w:p {NSMAP_ATTRS}><w:r><w:br w:type="page"/></w:r></w:p>'))
            else:
                elems.append(make_spacer(before=30, after=70, sz=10))
            docpr_id = alloc_id(next_seed)
            next_seed = docpr_id + 1
            pic_id = alloc_id(next_seed)
            next_seed = pic_id + 1
            elems.append(
                make_image_para(rid, docpr_id, pic_id, src_p, f"{label}: {short_desc}", max_w_in=6.22, max_h_in=3.40)
            )
            elems.append(make_caption(label, cap_txt, keep_next=False, space_before=36, space_after=50))

        anchor = children[fig10_idx]
        for el in elems:
            anchor.addnext(el)
            anchor = el

        # Verify pre-REVISION prefix AND Section R.1 are 100% byte-identical
        new_children = list(body)
        post_sha = digest_elements(new_children[:rev_idx])
        if pre_sha != post_sha:
            fail(f"Prefix SHA-256 changed! {pre_sha} != {post_sha}")
        r1_post_sha = digest_elements(new_children[r1_start_idx:fig10_idx + 1])
        if r1_pre_sha != r1_post_sha:
            fail(f"Section R.1 SHA-256 changed! {r1_pre_sha} != {r1_post_sha}")

        # Verify zero em/en dashes across whole document
        full_txt = "".join(t.text or "" for t in root.iter(q(W, "t")))
        if "\u2014" in full_txt or "\u2013" in full_txt:
            fail(f"Forbidden dashes present: em={full_txt.count(chr(0x2014))}, en={full_txt.count(chr(0x2013))}")

        # Verify globally unique wp:docPr/@id and unique newly added pic:cNvPr/@id
        dp_ids = [e.get("id") for e in root.iter(q(WP, "docPr"))]
        new_cnv_ids = [e.get("id") for e in root.iter(q(PIC, "cNvPr")) if (e.get("id") or "").isdigit() and int(e.get("id")) >= 300001]
        if any(v > 1 for v in Counter(dp_ids).values()):
            fail("Duplicate wp:docPr/@id found")
        if any(v > 1 for v in Counter(new_cnv_ids).values()):
            fail("Duplicate new pic:cNvPr/@id found")

        # Verify every blip r:embed exists in document.xml.rels
        valid_rids = {e.get("Id") for e in rels_root}
        for blip in root.iter(q(A, "blip")):
            emb = blip.get(q(R, "embed"))
            if emb and emb not in valid_rids:
                fail(f"Broken r:embed={emb}")

        tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

        tmp_out = out_docx + ".tmp"
        with zipfile.ZipFile(in_docx, "r") as zsrc, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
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
        os.replace(tmp_out, out_docx)

        with zipfile.ZipFile(out_docx, "r") as zchk:
            if zchk.testzip() is not None:
                fail("ZIP integrity check failed")
        md5 = hashlib.md5(open(out_docx, "rb").read()).hexdigest().upper()
        sz = os.path.getsize(out_docx)
        print(f"PREFIX_SHA256={pre_sha[:16]} (BYTE-IDENTICAL before body[{rev_idx}] REVISION)")
        print(f"SEC_R1_SHA256={r1_pre_sha[:16]} (BYTE-IDENTICAL Section R.1)")
        print(f"OK: appended ISS-169 row + Section R.2 (Tables R.3..R.7 [11pt] + {len(SHOTS_R2C)} screenshots)")
        print(f"OUT: {out_docx} ({sz:,} B, MD5={md5}, docPr={len(dp_ids)}, 0 dups, 0 dashes)")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    if len(sys.argv) != 3:
        print("Usage: rev2c_kloter2_patch.py <input.docx> <output.docx>")
        sys.exit(2)
    apply(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()

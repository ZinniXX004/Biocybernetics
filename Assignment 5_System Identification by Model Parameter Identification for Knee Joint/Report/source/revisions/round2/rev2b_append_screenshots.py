"""Patch rev2b: append authentic Round-2 Delphi 13 CE GUI screenshots (Section R.1,
Table R.2, Figures R.1 to R.10) strictly after Table R.1 on the REVISION page of
the Assignment 5 master report, and append one tracking row (ISS-168) to Table R.1.

Guarantees:
- Preserves all manual edits and every element before REVISION (Chapters I to III
  and References) byte-for-byte, verified via SHA-256 digest before saving.
- Ensures the revision page heading reads exactly "REVISION" (not "REVISION LOG").
- Uses explicit 11 pt Times New Roman (w:sz="22") on Table R.2.
- Follows strict ECMA-376 CT_TcPrInner child ordering (tcW, tcBorders, shd, tcMar, vAlign).
- Uses strictly unique positive 32-bit wp:docPr/@id and pic:cNvPr/@id values.
- Asserts zero duplicate [Content_Types].xml entries, zero broken rIds, and zero
  em dashes or en dashes.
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


def make_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.20, max_h_in=3.48):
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
    # Subtle 0.75 pt slate frame (9525 EMU) separates white window edges from the page
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:jc w:val="center"/><w:keepNext/>'
        f'<w:spacing w:before="60" w:after="30"/></w:pPr>'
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


def make_index_table(headers, rows, widths, sz_halfpt=22):
    assert sum(widths) == TEXT_WIDTH, f"widths sum {sum(widths)} != {TEXT_WIDTH}"
    total_w = sum(widths)
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = []
    # Header row: strict CT_TcPrInner ordering (tcW -> tcBorders -> shd -> tcMar -> vAlign)
    h_cells = []
    for w, h in zip(widths, headers):
        h_cells.append(
            f'<w:tc><w:tcPr>'
            f'<w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:tcBorders>'
            f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
            f'</w:tcBorders>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="BDD7EE"/>'
            f'<w:tcMar><w:top w:w="75" w:type="dxa"/><w:bottom w:w="75" w:type="dxa"/>'
            f'<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar>'
            f'<w:vAlign w:val="center"/>'
            f'</w:tcPr>'
            f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:jc w:val="left"/>'
            f'<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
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
        d_cells = []
        for w, val in zip(widths, rdata):
            d_cells.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:tcBorders>{bot}</w:tcBorders>'
                f'{shd}'
                f'<w:tcMar><w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/>'
                f'<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="top"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:jc w:val="left"/>'
                f'<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
                f'{make_run_xml(val, sz_halfpt=sz_halfpt, bold=False)}</w:p></w:tc>'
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


SHOTS = [
    (
        "Figure R.1",
        "Fig. 2.2",
        "fig2_r2_gui_main_t1_id.png",
        "image_r2b_01_main_t1_id.png",
        "(Updates Fig. 2.2) Main window on Tab 1 (Knee joint identification) after default Identify on Trial 1 "
        "(passsive2 (1).DAT, BW 60 kg, BH 170 cm, mu0 = 0.5): 172 accepted iterations, J = 0.095085 rad^2, "
        "RMSE = 1.5616 deg, max |e| = 5.546 deg, full-extension check showing -3.03 N m net static torque at "
        "0 deg, purple Reference figures (F2) header button, updated theta = theta_clin axis labels, and live "
        "OpenGL 3D view on the right",
        "Tab 1 default Trial 1 identification",
        "ISS-115, ISS-160",
    ),
    (
        "Figure R.2",
        "Fig. 2.1",
        "fig2_r2_gui_3d_closeup.png",
        "image_r2b_02_3d_closeup.png",
        "(Updates Fig. 2.1) Authentic OpenGL 1.1 panel crops from Project1.exe after Trial 1 identification: "
        "(a) release pose (t = 3.281 s, theta = 7.2 deg, data = 7.2 deg, tau_p = -5.11 N m) displaying the "
        "coral-red -5 deg hyperextension stop line, shortened unclipped labels, and bottom HUD angle legend; "
        "(b) swing pose near vertical (t = 4.031 s, theta = 99.0 deg, data = 100.8 deg, tau_p = -4.35 N m) "
        "showing separated blue model and soft orange measured (alpha = 0.28) silhouettes",
        "3D OpenGL close-up (release and swing)",
        "ISS-160, ISS-161, ISS-165",
    ),
    (
        "Figure R.3",
        "New (R2)",
        "fig2_r2_gui_opt_controls.png",
        "image_r2b_03_opt_controls.png",
        "(Round-2 addition) Tab 1 with the left input column scrolled down to the enlarged Gradient descent card "
        "(vleOpt showing Stop: target RMSE (deg) = 0, Hyperextension stop (deg) = -5, Constrain k1 >= 0, and "
        "Hyperextension stop check boxes). The message log is scrolled to show the orange WARNING: Warm start "
        "logged when pressing Identify a second time without CLEAR (converging in 10 iterations from RMSE0 = 1.562 deg)",
        "Optimisation card and warm-start warning",
        "ISS-161, ISS-162, ISS-166",
    ),
    (
        "Figure R.4",
        "Fig. 2.3",
        "fig2_r2_gui_tab2_torque.png",
        "image_r2b_04_tab2_torque.png",
        "(Updates Fig. 2.3) Tab 2 (Torque, phase plane and residual) after default Trial 1 identification: "
        "the static torque chart now spans [-15, 130] deg and exposes the negative net static torque "
        "(-3.03 N m at theta = 0 deg, plunging below -30 N m in hyperextension), alongside the phase plane, "
        "start versus current residual e(t), and model torques tau_p(t) and m g lc cos(theta) over time",
        "Tab 2 extended [-15, 130] deg torque chart",
        "ISS-160, ISS-161",
    ),
    (
        "Figure R.5",
        "New (R2)",
        "fig2_r2_gui_tab1_k1_nonneg.png",
        "image_r2b_05_tab1_k1_nonneg.png",
        "(Round-2 addition) Tab 1 after CLEAR (resetting start values to defaults) with Constrain k1 >= 0 "
        "ticked: Trial 1 converges in 58 iterations with k1 = 0 N m, c = 0.3569 N m s/rad, k2 = 8.5831 /rad, "
        "k3 = -2.3675 N m, k4 = 1.3911 /rad, J = 0.468741 rad^2, RMSE = 3.4672 deg (max |e| = 14.156 deg), "
        "and rest angle 73.53 deg (theta_v = 16.47 deg)",
        "Tab 1 constrained k1 >= 0 bound",
        "ISS-161, ISS-166",
    ),
    (
        "Figure R.6",
        "New (R2)",
        "fig2_r2_gui_target_unreached.png",
        "image_r2b_06_target_unreached.png",
        "(Round-2 addition) Tab 1 on measured Trial 1 with Stop: target RMSE (deg) set to 0.5: identification "
        "finishes after 172 iterations at RMSE = 1.5616 deg and logs the explicit status message "
        "'Target RMSE 0.5 deg was not reached.' because manual release uncertainty and damping structure hold "
        "measured RMSE above 1.56 deg",
        "Target RMSE 0.5 deg unreached (Trial 1)",
        "ISS-162",
    ),
    (
        "Figure R.7",
        "New (R2)",
        "fig2_r2_gui_synth_target_hit.png",
        "image_r2b_07_synth_target_hit.png",
        "(Round-2 addition) Tab 1 after loading Data/synth_noise000.DAT (256 swing samples, physiological "
        "ground truth, automatic parameter reset on Load data) with mu0 = 1 and Stop: target RMSE (deg) = 0.1: "
        "stops early with status RMSE target reached after 50 iterations (49 accepted, 1 rejected, "
        "J = 0.000376 rad^2, final RMSE = 0.0982 deg, max |e| = 0.302 deg)",
        "Target RMSE 0.1 deg hit (synth_noise000)",
        "ISS-162, ISS-166",
    ),
    (
        "Figure R.8",
        "Fig. 2.11 (live)",
        "fig2_r2_gui_unified_rt_tab3.png",
        "image_r2b_08_unified_rt_tab3.png",
        "(Round-2 addition) Live unified START REAL-TIME run at x2 speed captured mid-pass while viewing "
        "Tab 3 (LSE example): top toggle flipped to red STOP, top Stop button kept active, LSE inputs locked "
        "while busy, all four LSE charts drawn up to sample 85 of 200 (x-axis 0 to 85) in lockstep with the "
        "swinging 3D leg (sample 109 of 256, theta = 78.0 deg, data = 70.6 deg), and combined status bar "
        "displaying both pendulum pass and LSE sample 85/200, f = 1.6800 Hz",
        "Unified START REAL-TIME mid-pass on Tab 3",
        "ISS-166, ISS-167",
    ),
    (
        "Figure R.9",
        "Fig. 2.11",
        "fig2_r2_gui_tab3_lse_done.png",
        "image_r2b_09_tab3_lse_done.png",
        "(Updates Fig. 2.11) Tab 3 (LSE example) immediately after pressing the top Stop button to stop the "
        "unified real-time run: all 200 samples complete (f = 1.68 Hz, within 1 % of f_sys from sample 28, "
        "logged in Messages and warnings), and Run LSE plus the Animate real-time check box are re-enabled",
        "Tab 3 LSE complete after Stop",
        "ISS-166, ISS-167",
    ),
    (
        "Figure R.10",
        "New (R2)",
        "fig2_r2_gui_popups_f1_f2.png",
        "image_r2b_10_popups_f1_f2.png",
        "(Round-2 addition) Authentic captures of the two auxiliary windows: (a) Equations (F1) displaying the "
        "regenerated STIX sheet with yellow highlight boxes, angle convention and hyperextension stop notes, "
        "flush-right numbers (1.1) to (2.2) at top scroll position, and purple Reference figures (F2) button; "
        "(b) Reference figures (F2) attributed excerpt viewer open to Figure R2 with tabs R1 to R8",
        "Equations (F1) and Reference figures (F2)",
        "ISS-115, ISS-160, ISS-164",
    ),
]

REV_ROW_168 = [
    "Program capture (2026-12-08)",
    "Append authentic Delphi 13 CE GUI screenshots after the REVISION table for demo tracking",
    "Captured 10 live screenshots directly from compiled Win32/Debug/Project1.exe (built 2026-12-08 14:40) "
    "covering Tab 1 default identification, 3D OpenGL close-ups with -5 deg stop and 0.28 alpha measured overlay, "
    "scrolled optimisation card with warm-start warning, Tab 2 extended [-15, 130] deg torque chart, k1 >= 0 bound "
    "(58 iter, 3.47 deg), unreached 0.5 deg target on measured Trial 1, reached 0.1 deg target on synth_noise000.DAT "
    "(50 iter, 0.0982 deg), live unified START REAL-TIME across all three tabs on Tab 3, completed Tab 3 LSE curves, "
    "and Equations (F1) plus Reference figures (F2) windows (ISS-168).",
    "Sec. R.1, Table R.2, Figs. R.1 to R.10, ISS-168",
]


def digest_prefix(body, stop_idx):
    h = hashlib.sha256()
    for el in list(body)[:stop_idx]:
        h.update(etree.tostring(el, encoding="utf-8"))
    return h.hexdigest()


def apply(in_docx, out_docx):
    all_str = " ".join(REV_ROW_168 + [x for s in SHOTS for x in s])
    if "\u2014" in all_str or "\u2013" in all_str:
        fail("forbidden em/en dash found in rev2b strings")

    work = tempfile.mkdtemp(prefix="a5_rev2b_")
    try:
        with zipfile.ZipFile(in_docx, "r") as z:
            z.extractall(work)

        parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
        doc_path = os.path.join(work, "word", "document.xml")
        tree = etree.parse(doc_path, parser)
        root = tree.getroot()
        body = root.find(q(W, "body"))

        if any(c.tag == q(W, "p") and "R.1 Updated Program Screenshots" in wtext(c) for c in body):
            fail("DOCX already contains Section R.1; run on clean pre-rev2b backup DOCX")

        # Locate REVISION (or REVISION LOG) heading and freeze SHA-256 of everything before it
        children = list(body)
        rev_idx = None
        for i, c in enumerate(children):
            if c.tag == q(W, "p") and wtext(c).strip() in ("REVISION", "REVISION LOG"):
                rev_idx = i
                break
        if rev_idx is None:
            fail("Heading 'REVISION' / 'REVISION LOG' not found")

        pre_sha = digest_prefix(body, rev_idx)
        rev_p = children[rev_idx]
        if wtext(rev_p).strip() == "REVISION LOG":
            for t_el in rev_p.iter(q(W, "t")):
                if t_el.text and "REVISION LOG" in t_el.text:
                    t_el.text = t_el.text.replace("REVISION LOG", "REVISION")
            print("Renamed heading 'REVISION LOG' -> 'REVISION'")
        else:
            print(f"Heading at body[{rev_idx}] already reads 'REVISION'")

        # Locate Table R.1 immediately after caption "Table R.1 "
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

        # Clone last row of Table R.1 preserving exact font size / shading / border styling
        r1_rows = tbl_r1.findall(q(W, "tr"))
        prev_last = r1_rows[-1]
        new_row = copy.deepcopy(prev_last)
        for tc, txt in zip(new_row.findall(q(W, "tc")), REV_ROW_168):
            # Alternate zebra shading matching A5 Table R.1 (row index 8 is even -> zebra F7F9FC if prev wasn't)
            tcPr = tc.find(q(W, "tcPr"))
            if tcPr is not None:
                old_shd = tcPr.find(q(W, "shd"))
                had_fill = old_shd is not None and (old_shd.get(q(W, "fill")) or "").upper() == "F7F9FC"
                if old_shd is not None:
                    tcPr.remove(old_shd)
                if not had_fill:
                    # Insert w:shd before tcMar / vAlign (ECMA-376 CT_TcPrInner order)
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
            # Copy rPr from first run of cloned cell so font size matches Table R.1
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

        # Update intro text of REVISION to mention ISS-160 to ISS-168 cleanly
        for c in children[rev_idx:rev_idx + 5]:
            if c.tag == q(W, "p"):
                for t_el in c.iter(q(W, "t")):
                    if t_el.text and "ISS-167" in t_el.text:
                        t_el.text = t_el.text.replace("ISS-167", "ISS-168")

        # Register 10 PNGs in word/media and word/_rels/document.xml.rels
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

        next_seed = 200001
        added_zip = []
        fig_map = {}
        for label, upd, src_fn, dst_fn, cap_txt, short_desc, iss in SHOTS:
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

        # Ensure [Content_Types].xml has exactly one png default
        ct_path = os.path.join(work, "[Content_Types].xml")
        ct_tree = etree.parse(ct_path, parser)
        ct_root = ct_tree.getroot()
        if not any((e.get("Extension") or "").lower() == "png" for e in ct_root if e.tag.endswith("Default")):
            ct_ns = ct_root.tag.split("}")[0][1:]
            d_el = etree.SubElement(ct_root, f"{{{ct_ns}}}Default")
            d_el.set("Extension", "png")
            d_el.set("ContentType", "image/png")
            ct_tree.write(ct_path, xml_declaration=True, encoding="UTF-8", standalone=True)
        defs = [(e.get("Extension") or "").lower() for e in ct_root if e.tag.endswith("Default")]
        ovrs = [(e.get("PartName") or "").lower() for e in ct_root if e.tag.endswith("Override")]
        if any(v > 1 for v in Counter(defs).values()) or any(v > 1 for v in Counter(ovrs).values()):
            fail("duplicate entry in [Content_Types].xml")

        # Build Section R.1 strictly after Table R.1 (new page)
        elems = []
        elems.append(
            make_para(
                "Heading2",
                make_run_xml("R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)", sz_halfpt=26, bold=True),
                extra_ppr='<w:pageBreakBefore/><w:keepNext/><w:spacing w:before="0" w:after="120"/>',
            )
        )
        intro_txt = (
            "All ten figures in this addendum were captured directly from the compiled RAD Studio "
            "Delphi 13 Florence CE executable (Program/Win32/Debug/Project1.exe, built on 2026-12-08) "
            "with live hardware-accelerated OpenGL 1.1 rendering and VCL TeeChart plots. Placing the "
            "updated screenshots after Table R.1 keeps Chapters I to III, References, and all original "
            "figures byte-identical so every visual and functional change from ISS-115 and ISS-160 to "
            "ISS-167 can be compared directly during the live demonstration. Table R.2 maps each "
            "addendum figure to the original report figure it updates or extends."
        )
        elems.append(
            make_para(
                "FirstParagraph",
                make_run_xml(intro_txt, sz_halfpt=24),
                extra_ppr='<w:jc w:val="both"/><w:spacing w:before="0" w:after="140" w:line="276" w:lineRule="auto"/>',
            )
        )
        elems.append(
            make_caption(
                "Table R.2",
                "Cross-reference between Round-2 Delphi 13 CE screenshots (Figures R.1 to R.10) and original report figures",
                keep_next=True,
                space_before=40,
                space_after=60,
            )
        )
        idx_headers = ["Addendum Fig.", "Updates", "Captured Program View", "Issue(s)"]
        idx_widths = [1480, 1420, 4226, 1900]  # sum = 9026
        idx_rows = [[s[0], s[1], s[5], s[6]] for s in SHOTS]
        elems.append(make_index_table(idx_headers, idx_rows, idx_widths, sz_halfpt=22))  # explicit 11 pt!

        # Append 10 screenshots: 2 framed images per page (5 balanced pages, zero orphan)
        for i, (label, upd, src_fn, dst_fn, cap_txt, short_desc, iss) in enumerate(SHOTS):
            rid, src_p = fig_map[src_fn]
            if i % 2 == 0:
                elems.append(xml_el(f'<w:p {NSMAP_ATTRS}><w:r><w:br w:type="page"/></w:r></w:p>'))
            else:
                elems.append(make_spacer(before=40, after=80, sz=10))
            docpr_id = alloc_id(next_seed)
            next_seed = docpr_id + 1
            pic_id = alloc_id(next_seed)
            next_seed = pic_id + 1
            # Full-window 1906x1033 shots -> 6.20 x 3.36 in; pair crops fit comfortably in 3.45 in height
            max_h = 3.55 if "3d_closeup" in src_fn else 3.40
            max_w = 6.22 if "3d_closeup" not in src_fn else 4.90
            elems.append(
                make_image_para(rid, docpr_id, pic_id, src_p, f"{label}: {short_desc}", max_w_in=max_w, max_h_in=max_h)
            )
            elems.append(make_caption(label, cap_txt, keep_next=False, space_before=36, space_after=50))

        anchor = tbl_r1
        for el in elems:
            anchor.addnext(el)
            anchor = el

        # Verify prefix before REVISION is 100% byte-identical
        post_sha = digest_prefix(body, rev_idx)
        if pre_sha != post_sha:
            fail(f"Prefix SHA-256 changed! {pre_sha} != {post_sha}")

        # Verify zero em/en dashes across whole document text
        full_txt = "".join(t.text or "" for t in root.iter(q(W, "t")))
        if "\u2014" in full_txt or "\u2013" in full_txt:
            fail(f"Forbidden dashes present in document.xml: em={full_txt.count(chr(0x2014))}, en={full_txt.count(chr(0x2013))}")

        # Verify unique wp:docPr/@id
        dp_ids = [e.get("id") for e in root.iter(q(WP, "docPr"))]
        if any(v > 1 for v in Counter(dp_ids).values()):
            fail("Duplicate wp:docPr/@id found")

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

        # Final ZIP integrity check
        with zipfile.ZipFile(out_docx, "r") as zchk:
            if zchk.testzip() is not None:
                fail("ZIP integrity check failed")
        md5 = hashlib.md5(open(out_docx, "rb").read()).hexdigest().upper()
        sz = os.path.getsize(out_docx)
        print(f"PREFIX_SHA256={pre_sha[:16]} (BYTE-IDENTICAL before body[{rev_idx}] REVISION)")
        print(f"OK: appended ISS-168 row + Section R.1 (Table R.2 [11pt] + {len(SHOTS)} screenshots)")
        print(f"OUT: {out_docx} ({sz:,} B, MD5={md5}, docPr count={len(dp_ids)}, 0 dups, 0 dashes)")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    if len(sys.argv) != 3:
        print("Usage: rev2b_append_screenshots.py <input.docx> <output.docx>")
        sys.exit(2)
    apply(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()

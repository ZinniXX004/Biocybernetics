"""Patch rev3b: append authentic Round-2 Delphi 13 CE GUI screenshots (Section R.1,
Table R.2, Figures R.1 to R.11) strictly after Table R.1 on the REVISION page,
and append one tracking row (ISS-177) to Table R.1.

Preserves Chapters I, II, III, and References completely untouched.
All tables use explicit 11 pt Times New Roman (w:sz="22", matching Table R.1).
No em dash and no en dash anywhere.
"""
import copy
import os
import shutil
import sys
import zipfile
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

REV_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(REV_DIR)
FIG_DIR = os.path.join(SRC_DIR, "fig")
EMU_PER_INCH = 914400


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
        f'</w:pPr><w:r><w:rPr><w:sz w:val="{sz}"/></w:rPr><w:t xml:space="preserve"></w:t></w:r></w:p>'
    )


def make_caption(label, text, keep_next=False, space_before=60, space_after=100):
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=21, bold=True, italic=True)
        + make_run_xml(text, sz_halfpt=21, bold=False, italic=True)
    )
    return make_para(
        "CaptionText",
        runs,
        extra_ppr=(
            f'<w:jc w:val="center"/>{kn}'
            f'<w:spacing w:before="{space_before}" w:after="{space_after}"/>'
        ),
    )


def make_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.10, max_h_in=3.48):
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
    # Subtle 0.75 pt slate border (9525 EMU) so white window borders separate cleanly from page
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:jc w:val="center"/><w:keepNext/>'
        f'<w:spacing w:before="80" w:after="40"/></w:pPr>'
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
    total_w = sum(widths)
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = []
    # Header row
    h_cells = []
    for w, h in zip(widths, headers):
        h_cells.append(
            f'<w:tc><w:tcPr>'
            f'<w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
            f'<w:tcBorders>'
            f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
            f'</w:tcBorders>'
            f'<w:tcMar><w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
            f'<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar>'
            f'<w:vAlign w:val="center"/>'
            f'</w:tcPr>'
            f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:jc w:val="left"/>'
            f'<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
            f'{make_run_xml(h, sz_halfpt=sz_halfpt, bold=True)}</w:p></w:tc>'
        )
    trs.append(f'<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{"".join(h_cells)}</w:tr>')
    # Data rows
    for idx, rdata in enumerate(rows):
        is_last = idx == len(rows) - 1
        bot = (
            '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            if is_last
            else '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="D0D0D0"/>'
        )
        d_cells = []
        for w, val in zip(widths, rdata):
            d_cells.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:tcBorders>{bot}</w:tcBorders>'
                f'<w:tcMar><w:top w:w="55" w:type="dxa"/><w:bottom w:w="55" w:type="dxa"/>'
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
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D0D0D0"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


SHOTS = [
    (
        "Figure R.1",
        "Fig. 2.2",
        "fig2_r2_gui_main_active.png",
        "image_r3b_main_active.png",
        "(Updates Fig. 2.2) Main window during a live real-time active run (Both planes, 0.25 Hz, paused mid-swing): left OpenGL column with closed elliptic-cylinder trunk, target arm, and Apply live button; Tab 2 live charts with running RMSE",
        "Main window live active run",
        "ISS-173, ISS-174",
    ),
    (
        "Figure R.2",
        "Figs. 1.1, 2.4",
        "fig2_r2_gui_3d_trunk.png",
        "image_r3b_3d_trunk.png",
        "(Updates Figs. 1.1 and 2.4) Authentic OpenGL 1.1 crops from Project1.exe: (a) solid closed elliptic-cylinder trunk at 0 deg abduction showing the 1.3 cm resting gap; (b) See-through body mode during active swing with CCW cap winding",
        "3D closed elliptic-cylinder trunk",
        "ISS-116, ISS-174",
    ),
    (
        "Figure R.3",
        "Fig. 2.3",
        "fig2_r2_gui_equations_f1.png",
        "image_r3b_equations_f1.png",
        "(Updates Fig. 2.3) Equation sheet pop-up window (Equations F1) showing the ISS-116 LaTeX layout with flush-right equation numbers (Equations 1.8a, 1.9a, and 1.13a remain pending local pdflatex installation)",
        "Equation sheet window (F1)",
        "ISS-116",
    ),
    (
        "Figure R.4",
        "Fig. 2.6",
        "fig2_r2_gui_tab1_id.png",
        "image_r3b_tab1_id.png",
        "(Updates Fig. 2.6) Tab 1 (Model and Passive Test) after identifying both planes (0.000 % frequency and damping error after 2 corrections), scrolled to show Literature targets, Passive torque in use (C, k, e) with Stop restitution e (-), and all three preset buttons (Low damp. demo, Lit. default, Codman pendulum)",
        "Tab 1 identification and presets",
        "ISS-170, ISS-172",
    ),
    (
        "Figure R.5",
        "Fig. 2.14",
        "fig2_r2_gui_passive_demo.png",
        "image_r3b_passive_demo.png",
        "(Updates Fig. 2.14) Live Start passive run (Frontal only, 30 deg) using the Low damp. demo preset (zeta = 0.15, k = 30.0 N m/rad, e = 0.50), showing decaying rebounds above the 0 deg body stop (first peak 9.26 deg) and timestamped log",
        "Live passive Low damp. demo",
        "ISS-170",
    ),
    (
        "Figure R.6",
        "New (R2)",
        "fig2_r2_gui_passive_codman.png",
        "image_r3b_passive_codman.png",
        "(Round-2 addition) Live Start passive run (Both planes, 30 deg) using the Codman pendulum preset (k = 2.0 N m/rad, zeta = 0.15, C = 0.8237 N m s/rad, e = 0.50), producing a slower clinical pendulum swing in both planes",
        "Live passive Codman pendulum",
        "ISS-170",
    ),
    (
        "Figure R.7",
        "Fig. 2.8",
        "fig2_r2_gui_tab2_start.png",
        "image_r3b_tab2_start.png",
        "(Updates Fig. 2.8) Tab 2 (PID Tracking) after a Sag-Front batch run (0.25 Hz, 8 s) from non-zero start angles (-30 deg sagittal, +45 deg frontal), showing independent frequency boxes (edtFreqSag, edtFreqFro), start-angle boxes, shifted 0 to 20 deg frontal target, and zero-derivative-kick pull-in",
        "Tab 2 active start angles",
        "ISS-171, ISS-175",
    ),
    (
        "Figure R.8",
        "Fig. 2.11",
        "fig2_r2_gui_tab3_adapt.png",
        "image_r3b_tab3_adapt.png",
        "(Updates Fig. 2.11) Tab 3 (Speed and Adaptation) after Run speed sweep (0.1 to 1.0 Hz) and Adapt sagittal at 1.0 Hz (20 s, cycle RMSE reduced from 1.678 to 0.345 deg as Kp climbs to 41.81)",
        "Tab 3 speed sweep and adapt",
        "ISS-116",
    ),
    (
        "Figure R.9",
        "Fig. 2.13",
        "fig2_r2_gui_live_edit_adapt.png",
        "image_r3b_live_edit_adapt.png",
        "(Updates Fig. 2.13) Live Start active run at 1.0 Hz with gradient adaptation enabled: all six PID gain edit boxes are locked read-only (tinted) displaying live adapted gains, while the message log records earlier timestamped [t = x.xxx s] valid live edits and a non-modal invalid-input warning",
        "Live edits and locked PID adapt",
        "ISS-173",
    ),
    (
        "Figure R.10",
        "Fig. 2.12",
        "fig2_r2_gui_tab4_lissajous.png",
        "image_r3b_tab4_lissajous.png",
        "(Updates Fig. 2.12) Tab 4 (Phase Plots) for unequal reference frequencies (f_sag = 0.25 Hz, f_fro = 1.00 Hz, 8 s): transversal phase angle forms a closed 1:4 four-lobe Lissajous figure instead of a 1:1 ellipse",
        "Tab 4 Lissajous phase plot",
        "ISS-175",
    ),
    (
        "Figure R.11",
        "Fig. 2.15",
        "fig2_r2_gui_case1_bw60.png",
        "image_r3b_case1_bw60.png",
        "(Updates Fig. 2.15) Case 1 of Table 2.9 (BW = 60 kg, BH = 170 cm, Dempster table, C and k of the 74 kg arm, Sag-Front at 0.25 Hz, 8 s) showing updated tracking waveforms and Performance card",
        "Case 1 (BW 60 kg, BH 170 cm)",
        "ISS-116",
    ),
]

REV_ROW_177 = [
    "Program capture (2026-12-08)",
    "Append authentic Delphi 13 CE GUI screenshots after the REVISION table for demo tracking",
    "Captured 11 live screenshots directly from compiled Win32/Debug/Project1.exe covering the closed elliptic-cylinder 3D trunk (1.3 cm gap and see-through mode), Equations (F1), Tab 1 presets (Low damp. demo, Codman pendulum), Tab 2 active start angles, Tab 3 speed/adaptation, live edits with locked tinted PID boxes, Tab 4 1:4 Lissajous curve, and Case 1 (60 kg, 170 cm).",
    "Sec. R.1; Table R.2; Figs. R.1 to R.11; ISS-177",
]


def apply(in_docx, out_docx):
    # Check forbidden dashes across all strings first
    all_str = " ".join(REV_ROW_177 + [x for s in SHOTS for x in s])
    if "\u2014" in all_str or "\u2013" in all_str:
        fail("forbidden em/en dash found in rev3b strings")

    work = os.path.join(SRC_DIR, "rev3b_unpacked")
    if os.path.isdir(work):
        shutil.rmtree(work)
    with zipfile.ZipFile(in_docx) as z:
        z.extractall(work)

    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    doc_path = os.path.join(work, "word", "document.xml")
    tree = etree.parse(doc_path, parser)
    root = tree.getroot()
    body = root.find(q(W, "body"))

    if any(c.tag == q(W, "p") and "R.1 Updated Program Screenshots" in wtext(c) for c in body):
        fail("DOCX already contains Section R.1; run on clean pre-rev3b DOCX")

    # Find Table R.1 (table immediately following caption starting with "Table R.1 ")
    cap_r1 = None
    for c in body:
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

    # Update bottom border on previous last row of Table R.1 to thin inner line, append ISS-177 row
    r1_rows = tbl_r1.findall(q(W, "tr"))
    prev_last = r1_rows[-1]
    new_row = copy.deepcopy(prev_last)
    for tc in prev_last.findall(q(W, "tc")):
        tcPr = tc.find(q(W, "tcPr"))
        if tcPr is not None:
            bdr = tcPr.find(q(W, "tcBorders"))
            if bdr is not None:
                bot = bdr.find(q(W, "bottom"))
                if bot is not None:
                    bot.set(q(W, "sz"), "4")
                    bot.set(q(W, "color"), "D0D0D0")
    for tc, txt in zip(new_row.findall(q(W, "tc")), REV_ROW_177):
        p = tc.find(q(W, "p"))
        # remove old runs, keep pPr
        for child in list(p):
            if child.tag != q(W, "pPr"):
                p.remove(child)
        r_el = xml_el(
            f'<w:r {NSMAP_ATTRS}><w:rPr>'
            f'<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
            f'<w:color w:val="000000"/>'
            f'<w:sz w:val="22"/><w:szCs w:val="22"/>'
            f'</w:rPr><w:t xml:space="preserve">{esc(txt)}</w:t></w:r>'
        )
        p.append(r_el)
    prev_last.addnext(new_row)

    # Register 11 new PNGs in word/media and word/_rels/document.xml.rels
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
    next_id = max([95000] + list(used_ids) + list(used_pic_ids)) + 1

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

    # Ensure png default exists exactly once in [Content_Types].xml
    ct_path = os.path.join(work, "[Content_Types].xml")
    ct_tree = etree.parse(ct_path, parser)
    ct_root = ct_tree.getroot()
    if not any((e.get("Extension") or "").lower() == "png" for e in ct_root if e.tag.endswith("Default")):
        ct_ns = ct_root.tag.split("}")[0][1:]
        d_el = etree.SubElement(ct_root, f"{{{ct_ns}}}Default")
        d_el.set("Extension", "png")
        d_el.set("ContentType", "image/png")
        ct_tree.write(ct_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    # Build Section R.1 elements after Table R.1
    elems = []
    elems.append(
        make_para(
            "Heading2",
            make_run_xml("R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)", sz_halfpt=26, bold=True),
            extra_ppr='<w:pageBreakBefore/><w:keepNext/><w:spacing w:before="0" w:after="120"/>',
        )
    )
    intro_txt = (
        "All eleven figures in this addendum were captured directly from the compiled RAD Studio "
        "Delphi 13 Florence CE executable (Final Project/Program/Win32/Debug/Project1.exe, built "
        "on 2026-12-08) with live hardware-accelerated OpenGL 1.1 rendering. Placing the updated "
        "screenshots after Table R.1 preserves the original pre-round-2 figures in Chapters I and II "
        "so every visual change requested in ISS-116 and ISS-170 to ISS-176 can be compared directly "
        "during the live demonstration. Table R.2 maps each addendum screenshot to the original figure "
        "it supersedes."
    )
    elems.append(
        make_para(
            "FirstParagraph",
            make_run_xml(intro_txt, sz_halfpt=24),
            extra_ppr='<w:jc w:val="both"/><w:spacing w:before="0" w:after="120" w:line="276" w:lineRule="auto"/>',
        )
    )
    elems.append(
        make_caption(
            "Table R.2",
            "Cross-reference between Round-2 Delphi 13 CE screenshots (Figures R.1 to R.11) and original report figures",
            keep_next=True,
            space_before=40,
            space_after=60,
        )
    )
    idx_headers = ["Addendum Fig.", "Updates", "Captured Program View", "Issue(s)"]
    idx_widths = [1520, 1480, 4416, 1600]  # sum = 9016
    idx_rows = [[s[0], s[1], s[5], s[6]] for s in SHOTS]
    elems.append(make_index_table(idx_headers, idx_rows, idx_widths, sz_halfpt=22))

    # Add 11 screenshots: start Fig R.1 on a clean page, 2 figures per page cleanly
    for i, (label, upd, src_fn, dst_fn, cap_txt, short_desc, iss) in enumerate(SHOTS):
        rid, src_p = fig_map[src_fn]
        if i % 2 == 0:
            # Explicit page break before pairs (R.1, R.3, R.5, R.7, R.9, R.11) so 2 neat shots sit per page!
            pb_p = xml_el(f'<w:p {NSMAP_ATTRS}><w:r><w:br w:type="page"/></w:r></w:p>')
            elems.append(pb_p)
        else:
            elems.append(make_spacer(before=40, after=80, sz=10))
        # Adjust max height slightly taller for Equations (F1) square aspect or R.11 solo shot
        max_h = 3.85 if i == len(SHOTS) - 1 else (3.55 if "equations" in src_fn else 3.45)
        max_w = 6.20 if "equations" not in src_fn else 4.55
        elems.append(make_image_para(rid, next_id, next_id + 1, src_p, f"{label}: {short_desc}", max_w_in=max_w, max_h_in=max_h))
        next_id += 2
        elems.append(make_caption(label, cap_txt, keep_next=False, space_before=40, space_after=60))

    anchor = tbl_r1
    for el in elems:
        anchor.addnext(el)
        anchor = el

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
    print(f"OK: appended ISS-177 row to Table R.1 + Section R.1 (Table R.2 + {len(SHOTS)} screenshots) -> {out_docx}")


def main():
    if len(sys.argv) != 3:
        print("Usage: rev3b_append_screenshots.py <input.docx> <output.docx>")
        sys.exit(2)
    apply(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()

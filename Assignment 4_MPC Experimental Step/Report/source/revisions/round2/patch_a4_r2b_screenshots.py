"""In-place addendum patcher (round 2b) for the Assignment 4 Word report.

Operations strictly on the REVISION page and after:
1. Ensures the revision page heading reads exactly "REVISION" (not "REVISION LOG").
2. Appends one tracking row (ISS-157, ISS-158) to Table R.1 matching its style.
3. Appends Section R.1 ("R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)")
   on a fresh page with a brief intro, Table R.2 (explicit 11 pt Times New Roman,
   #BDD7EE header fill matching the A4 master report), and Figures R.1 to R.8
   (authentic live screenshots captured from Win32/Debug/Project1.exe, 2 framed
   images per page, honest captions verified against rendered controls).

Guarantees:
- Every XML node in w:body strictly before the REVISION heading is byte-identical
  (verified via SHA-256 before writing).
- word/header1.xml (blank top-right cover attendance box) stays untouched.
- Zero duplicate [Content_Types].xml Default/@Extension or Override/@PartName.
- Globally unique wp:docPr/@id and distinct pic:cNvPr/@id values.
- Zero em dashes (U+2014) and zero en dashes (U+2013) anywhere in document.xml.

Usage:
  python patch_a4_r2b_screenshots.py <input.docx> <output.docx>
"""

import copy
import hashlib
import os
import sys
import zipfile
from lxml import etree
from PIL import Image

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"

NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.dirname(os.path.dirname(HERE))
FIG_DIR = os.path.join(SOURCE_DIR, "fig")
TEXT_WIDTH = 9026
EMU_PER_INCH = 914400

SHOTS = [
    (
        "Figure R.1",
        "Figure 2.1",
        "fig2_r2_gui_p1_sys1.png",
        "image_a4r2b_p1_sys1.png",
        "(Updates Figure 2.1) Problem 1 tab, System 1, lecture bilinear discretisation at "
        "T = 0.001 s over 3 s (3001 samples): updated header with purple Reference figures (F2) "
        "button, discrete matrices Ad, Bd, Cd, Dd matching the problem sheet (max relative "
        "difference 2.22E-16 for Ad and 2.16E-15 for Bd), zoomed z-plane pole chart around z = 1, "
        "step and impulse responses against exact continuous curves with u(0) = 1/T, and bottom "
        "log warning of the unstable pole at s = 2 (Compute buttons sit partially below the "
        "1040 px sidebar crop at 125% display scaling)",
        "Tab 1, System 1, T = 0.001 s (updated header)",
        "ISS-113, ISS-158",
    ),
    (
        "Figure R.2",
        "Figure 2.2",
        "fig2_r2_gui_p1_sys2.png",
        "image_a4r2b_p1_sys2.png",
        "(Updates Figure 2.2) Problem 1 tab, System 2 (s = +/-2j), lecture bilinear at "
        "T = 0.001 s over 10 s (10001 samples, u(0) = 1/T): updated header, Ad and Bd with "
        "lecture factor 1 / (1 - T/2) = 1.00050025013, conjugate poles on the unit circle |z| = 1, "
        "step response matching 0.5 sin 2t (max |step y| = 0.50025), and impulse response "
        "matching cos 2t",
        "Tab 1, System 2, T = 0.001 s (undamped)",
        "ISS-113, ISS-158",
    ),
    (
        "Figure R.3",
        "New (R2)",
        "fig2_r2_gui_p1_sys2_t02.png",
        "image_a4r2b_p1_sys2_t02.png",
        "(Round-2 demo view) Problem 1 tab, System 2, lecture bilinear at coarse sampling "
        "interval T = 0.2 s over 10 s (51 samples): live view of the O(T) lecture input-gain "
        "factor 1 / (1 - T/2) = 1.11111111111 raising the peak step to 0.555536 (+11.1% above "
        "exact 0.5), visible bilinear frequency warping relative to the orange exact curves, "
        "poles preserved on |z| = 1, and coarse-T warning in the log (compare Table 2.3 and "
        "Figure 2.4d)",
        "Tab 1, System 2, coarse T = 0.2 s (+11.1% bias)",
        "ISS-154, ISS-158",
    ),
    (
        "Figure R.4",
        "Figure 2.5",
        "fig2_r2_gui_p2_h44.png",
        "image_a4r2b_p2_h44.png",
        "(Updates Figure 2.5) Problem 2 tab after Ho-Kalman (SVD) on baseline lecture bilinear "
        "step data (T = 0.1 s, N = 40 default samples, H 4x4, tol = 1E-8): updated header, step "
        "fit, Markov parameters, log10 singular values (sigma = 0.137898, 0.0132215 after "
        "6 Jacobi sweeps), and scrolled process panel showing A (1.20086, -0.24861; 0.24861, "
        "0.74074), B, C, D, and eigenvalues 0.970803 +/- 0.094233j (fit error 1.6E-14)",
        "Tab 2, baseline H 4x4 Ho-Kalman (SVD)",
        "ISS-113, ISS-158",
    ),
    (
        "Figure R.5",
        "New (R2)",
        "fig2_r2_gui_p2_rect_h46.png",
        "image_a4r2b_p2_rect_h46.png",
        "(Round-2 demo view) Problem 2 tab with rectangular Hankel matrix H 4x6 (k = 4, l = 6, "
        "T = 0.1 s, N = 40, tol = 1E-8): exercises the wide-matrix transpose branch of SVDJacobi, "
        "giving signal singular values sigma = 0.205606 and 0.0191063 (6 Jacobi sweeps), "
        "transformed matrices A, B, C, D, invariant eigenvalues 0.970803 +/- 0.094233j, and max "
        "step error 3.10862E-14 (compare Table 2.5)",
        "Tab 2, rectangular Hankel H 4x6 (wide SVD)",
        "ISS-154, ISS-158",
    ),
    (
        "Figure R.6",
        "Figure 2.9",
        "fig2_r2_gui_p3_sheet.png",
        "image_a4r2b_p3_sheet.png",
        "(Updates Figure 2.9) Problem 3 tab on the sheet plant with desired observer poles "
        "p1 = 0.8 and p2 = 0.7 (N = 40, u = 1, x(0) = [1, 0]^T, xhat(0) = [0, 0]^T): updated "
        "header, det O = -0.010081275, closed-form gain Kob = [-2.49264453157; -1.71495420966], "
        "estimation error decaying to 0.002702 at k = 30 versus 0.3463 open-loop, and trajectories "
        "of states x1 and x2",
        "Tab 3, sheet plant, poles (0.8, 0.7)",
        "ISS-113, ISS-158",
    ),
    (
        "Figure R.7",
        "New (R2)",
        "fig2_r2_gui_p3_deadbeat.png",
        "image_a4r2b_p3_deadbeat.png",
        "(Round-2 demo view) Problem 3 tab on the sheet plant with deadbeat observer poles "
        "p1 = 0 and p2 = 0 (N = 40): alpha = 1.941, beta = 0.950741, Kob = [-17.8366858359; "
        "1.22465412361], and exact 2-sample error convergence (|error| = 3.202E-15 at k = 30 "
        "versus 0.3463 open-loop; compare Table 2.10 and Figure 2.11)",
        "Tab 3, sheet plant, deadbeat poles (0, 0)",
        "ISS-154, ISS-158",
    ),
    (
        "Figure R.8",
        "New (R2)",
        "fig2_r2_gui_equations_f1.png",
        "image_a4r2b_equations_f1.png",
        "(Round-2 demo view) Equations pop-up window (TFormEquations, opened via F1 or the purple "
        "Equations button, 100% zoom, scrolled to top): displays the compiled LaTeX sheet "
        "(Equations 1.1 to 1.12 visible above the fold, yellow shading marks implemented "
        "equations) and bottom bar with the purple Reference figures (F2) button, zoom indicator, "
        "and Close (Esc)",
        "Equations pop-up window (F1, own LaTeX sheet)",
        "ISS-113, ISS-158",
    ),
]

REV_ROW_NEW = [
    "Cover and capture (2026-12-08)",
    "Add blank top-right cover attendance box (for handwritten O/X) and append authentic "
    "Delphi 13 CE GUI screenshots plus refreshed Round-2 Demo Handout",
    "Inserted blank two-column Kehadiran / Online submission table in word/header1.xml "
    "(420 twips value row, body XML unchanged) and fixed duplicate PNG content type in "
    "patch_a4_r2.py. Captured 8 live screenshots directly from compiled "
    "Win32/Debug/Project1.exe (2026-12-08) covering all three tabs with the purple "
    "Reference figures button, System 2 at T = 0.2 s, rectangular Hankel H 4x6, deadbeat "
    "observer (0, 0), and Equations (F1). Updated root Demo Handout PDF.",
    "Cover page, Sec. R.1, Table R.2, Figs. R.1 to R.8 (ISS-156, ISS-157, ISS-158)",
]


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
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:cs="{font}"/>'
        f'{b_tag}{i_tag}'
        f'<w:color w:val="{color}"/>'
        f'<w:sz w:val="{sz_halfpt}"/><w:szCs w:val="{sz_halfpt}"/>'
        f'</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>'
    )


def make_caption(label, body_text, keep_next=False, space_before=50, space_after=80):
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=20, bold=True, italic=True)
        + make_run_xml(body_text, sz_halfpt=20, bold=False, italic=True)
    )
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="CaptionText"/>{kn}'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/></w:pPr>{runs}</w:p>'
    )


def make_spacer(before=0, after=60):
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="BodyText6"/>'
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="140" w:lineRule="auto"/>'
        f'</w:pPr></w:p>'
    )


def make_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.20, max_h_in=3.42):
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
        f'<w:pPr><w:pStyle w:val="BodyText6"/><w:keepNext/>'
        f'<w:spacing w:before="60" w:after="30" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/></w:pPr>'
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
        f'<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill>'
        f'<pic:spPr bwMode="auto">'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:noFill/>'
        f'<a:ln w="9525"><a:solidFill><a:srgbClr val="8C96A0"/></a:solidFill></a:ln>'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )


def make_table_r2(headers, rows, widths, sz_halfpt=22):
    """Build Table R.2 with explicit 11 pt Times New Roman and A4 #BDD7EE blue header."""
    total_w = sum(widths)
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    cnf_hdr = (
        '<w:cnfStyle w:val="100000000000" w:firstRow="1" w:lastRow="0" '
        'w:firstColumn="0" w:lastColumn="0" w:oddVBand="0" w:evenVBand="0" '
        'w:oddHBand="0" w:evenHBand="0" w:firstRowFirstColumn="0" '
        'w:firstRowLastColumn="0" w:lastRowFirstColumn="0" w:lastRowLastColumn="0"/>'
    )
    trs = []
    h_cells = []
    for w, h in zip(widths, headers):
        h_cells.append(
            f'<w:tc><w:tcPr>'
            f'<w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="BDD7EE"/>'
            f'<w:vAlign w:val="center"/>'
            f'</w:tcPr>'
            f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:keepNext/>'
            f'<w:spacing w:before="45" w:after="45" w:line="240" w:lineRule="auto"/>'
            f'<w:jc w:val="center"/></w:pPr>'
            f'{make_run_xml(h, sz_halfpt=sz_halfpt, bold=True)}</w:p></w:tc>'
        )
    trs.append(
        f'<w:tr><w:trPr>{cnf_hdr}<w:cantSplit/><w:tblHeader/></w:trPr>{"".join(h_cells)}</w:tr>'
    )
    aligns = ("center", "center", "left", "center")
    for rdata in rows:
        d_cells = []
        for w, val, al in zip(widths, rdata, aligns):
            d_cells.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/>'
                f'<w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>'
                f'<w:jc w:val="{al}"/></w:pPr>'
                f'{make_run_xml(val, sz_halfpt=sz_halfpt, bold=False)}</w:p></w:tc>'
            )
        trs.append(f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(d_cells)}</w:tr>')
    return xml_el(
        f'<w:tbl {NSMAP_ATTRS}>'
        f'<w:tblPr>'
        f'<w:tblStyle w:val="Table"/>'
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblCellMar>'
        f'<w:top w:w="40" w:type="dxa"/><w:left w:w="75" w:type="dxa"/>'
        f'<w:bottom w:w="40" w:type="dxa"/><w:right w:w="75" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        f'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def prefix_digest(body, stop_idx):
    h = hashlib.sha256()
    for el in list(body)[:stop_idx]:
        h.update(etree.tostring(el))
    return h.hexdigest()


def apply(in_docx, out_docx):
    all_str = " ".join(REV_ROW_NEW + [x for s in SHOTS for x in s])
    if "\u2014" in all_str or "\u2013" in all_str:
        fail("Forbidden em/en dash found in addendum strings")

    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    with zipfile.ZipFile(in_docx, "r") as zin:
        doc_bytes = zin.read("word/document.xml")
        rels_bytes = zin.read("word/_rels/document.xml.rels")
        ct_bytes = zin.read("[Content_Types].xml")
        orig_entries = [info for info in zin.infolist() if not info.is_dir()]
        other_data = {
            info.filename: zin.read(info.filename)
            for info in orig_entries
            if info.filename not in ("word/document.xml", "word/_rels/document.xml.rels", "[Content_Types].xml")
        }

    if "word/header1.xml" not in other_data:
        fail("Expected word/header1.xml (blank cover attendance box) in input DOCX")

    root = etree.fromstring(doc_bytes, parser)
    body = root.find(q(W, "body"))

    if any(c.tag == q(W, "p") and "R.1 Updated Program Screenshots" in wtext(c) for c in body):
        fail("Input DOCX already contains Section R.1")

    # Locate REVISION heading (accept REVISION or REVISION LOG, normalise to REVISION)
    children = list(body)
    rev_idx = None
    for idx, el in enumerate(children):
        if el.tag == q(W, "p") and wtext(el).strip() in ("REVISION", "REVISION LOG"):
            rev_idx = idx
            break
    if rev_idx is None:
        fail("Heading 'REVISION' or 'REVISION LOG' not found")

    pre_sha = prefix_digest(body, rev_idx)
    rev_p = children[rev_idx]
    if wtext(rev_p).strip() != "REVISION":
        ts = list(rev_p.iter(q(W, "t")))
        ts[0].text = "REVISION"
        for extra_t in ts[1:]:
            extra_t.text = ""
        print("Normalised heading 'REVISION LOG' -> 'REVISION'")
    else:
        print("Heading already 'REVISION' (kept intact)")

    # Locate Table R.1 after REVISION heading
    cap_r1 = None
    for el in children[rev_idx + 1:]:
        if el.tag == q(W, "p") and wtext(el).strip().startswith("Table R.1"):
            cap_r1 = el
            break
    if cap_r1 is None:
        fail("Caption 'Table R.1' not found after REVISION heading")
    tbl_r1 = cap_r1.getnext()
    while tbl_r1 is not None and tbl_r1.tag != q(W, "tbl"):
        tbl_r1 = tbl_r1.getnext()
    if tbl_r1 is None:
        fail("Table R.1 element not found")

    # Clone last row of Table R.1 to preserve exact student font size / padding / borders
    r1_rows = tbl_r1.findall(q(W, "tr"))
    prev_last = r1_rows[-1]
    tcs_prev = prev_last.findall(q(W, "tc"))
    if len(tcs_prev) != 4:
        fail(f"Expected 4 columns in Table R.1, found {len(tcs_prev)}")
    sample_sz_el = prev_last.find(".//" + q(W, "sz"))
    r1_sz = int(sample_sz_el.get(q(W, "val"))) if sample_sz_el is not None else 20
    new_row = copy.deepcopy(prev_last)
    # Strip any Word revision IDs on cloned row so XML stays clean
    for attr in list(new_row.attrib):
        if "rsid" in attr.lower():
            del new_row.attrib[attr]
    for tc, txt in zip(new_row.findall(q(W, "tc")), REV_ROW_NEW):
        ps = tc.findall(q(W, "p"))
        p = ps[0]
        for extra_p in ps[1:]:
            tc.remove(extra_p)
        for ch in list(p):
            if ch.tag != q(W, "pPr"):
                p.remove(ch)
        p.append(xml_el(
            f'<w:r {NSMAP_ATTRS}><w:rPr>'
            f'<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
            f'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
            f'<w:color w:val="000000"/>'
            f'<w:sz w:val="{r1_sz}"/><w:szCs w:val="{r1_sz}"/>'
            f'</w:rPr><w:t xml:space="preserve">{esc(txt)}</w:t></w:r>'
        ))
    prev_last.addnext(new_row)

    # Register 8 new PNG screenshots in word/_rels/document.xml.rels
    rels_root = etree.fromstring(rels_bytes, parser)
    rel_ns = rels_root.nsmap.get(None, "http://schemas.openxmlformats.org/package/2006/relationships")
    used_rids = {e.get("Id") for e in rels_root}
    used_ids = {
        int(e.get("id"))
        for tag in (q(WP, "docPr"), q(PIC, "cNvPr"))
        for e in root.iter(tag)
        if (e.get("id") or "").isdigit()
    }
    next_id = max([100000] + list(used_ids)) + 1

    new_media = {}
    fig_map = {}
    for idx_s, (label, upd, src_fn, dst_fn, cap_txt, short_desc, iss) in enumerate(SHOTS, start=1):
        src_p = os.path.join(FIG_DIR, src_fn)
        if not os.path.isfile(src_p):
            fail(f"Missing screenshot file: {src_p}")
        rid = f"rIdA4R2b{idx_s}"
        while rid in used_rids:
            rid += "x"
        used_rids.add(rid)
        rel = etree.SubElement(rels_root, f"{{{rel_ns}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{dst_fn}")
        new_media[f"word/media/{dst_fn}"] = open(src_p, "rb").read()
        fig_map[src_fn] = (rid, src_p)

    # Ensure png Default content type exists exactly once (ECMA-376 Part 2)
    ct_root = etree.fromstring(ct_bytes, parser)
    ct_defs = [(e.get("Extension") or "").lower() for e in ct_root.findall(q(CT, "Default"))]
    if "png" not in ct_defs:
        d_el = etree.SubElement(ct_root, q(CT, "Default"))
        d_el.set("Extension", "png")
        d_el.set("ContentType", "image/png")
        ct_defs.append("png")
        ct_out = etree.tostring(ct_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    else:
        ct_out = ct_bytes
    if len(ct_defs) != len(set(ct_defs)):
        fail(f"Duplicate Default Extension in [Content_Types].xml: {ct_defs}")
    ct_ovrs = [(e.get("PartName") or "").lower() for e in ct_root.findall(q(CT, "Override"))]
    if len(ct_ovrs) != len(set(ct_ovrs)):
        fail(f"Duplicate Override PartName in [Content_Types].xml: {ct_ovrs}")

    # Build Section R.1 right after Table R.1 (fresh page)
    elems = []
    elems.append(xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="Heading2"/>'
        f'<w:keepNext/><w:pageBreakBefore/>'
        f'<w:spacing w:before="0" w:after="120" w:line="240" w:lineRule="auto"/>'
        f'</w:pPr>'
        f'{make_run_xml("R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)", sz_halfpt=26, bold=True)}'
        f'</w:p>'
    ))
    intro_txt = (
        "All eight screenshots below were captured directly from the compiled RAD Studio "
        "Delphi 13 Florence CE executable (Assignment 4_MPC Experimental Step/Program/Win32/"
        "Debug/Project1.exe, built on 2026-12-08) using Win32 PrintWindow (PW_RENDERFULLCONTENT). "
        "No Delphi source code changed during round 2 relative to commit 4812084 (ISS-113 and "
        "ISS-114). Appending these views after Table R.1 keeps the original Chapter II captures "
        "(Figures 2.1, 2.2, 2.5, and 2.9) untouched while documenting the purple Reference figures "
        "(F2) header button, the live Round-2 demonstration runs (coarse T = 0.2 s gain bias, "
        "rectangular Hankel H 4x6, deadbeat poles), and the Equations (F1) window showing my own "
        "LaTeX sheet. Third-party slide excerpts remain inside FigureViewer.dfm only. Table R.2 "
        "indexes each addendum screenshot."
    )
    elems.append(xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="FirstParagraph"/>'
        f'<w:spacing w:before="0" w:after="120" w:line="276" w:lineRule="auto"/>'
        f'<w:ind w:firstLine="567"/><w:jc w:val="both"/></w:pPr>'
        f'{make_run_xml(intro_txt, sz_halfpt=24)}</w:p>'
    ))
    elems.append(make_caption(
        "Table R.2",
        "Cross-reference between Round-2 Delphi 13 CE screenshots (Figures R.1 to R.8) and original report figures",
        keep_next=True,
        space_before=60,
        space_after=60,
    ))
    idx_headers = ["Addendum Fig.", "Updates", "Captured Program View", "Issue(s)"]
    idx_widths = [1440, 1280, 4346, 1960]  # sum = 9026 twips
    idx_rows = [[s[0], s[1], s[5], s[6]] for s in SHOTS]
    elems.append(make_table_r2(idx_headers, idx_rows, idx_widths, sz_halfpt=22))

    # 8 screenshots arranged strictly 2 per page (4 balanced pages: R.1-R.2, R.3-R.4, R.5-R.6, R.7-R.8)
    for i, (label, upd, src_fn, dst_fn, cap_txt, short_desc, iss) in enumerate(SHOTS):
        rid, src_p = fig_map[src_fn]
        if i % 2 == 0:
            elems.append(xml_el(
                f'<w:p {NSMAP_ATTRS}><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/></w:pPr>'
                f'<w:r><w:br w:type="page"/></w:r></w:p>'
            ))
        else:
            elems.append(make_spacer(before=40, after=80))
        is_eq = "equations" in src_fn
        max_w = 5.15 if is_eq else 6.24
        max_h = 3.55 if is_eq else 3.40
        elems.append(make_image_para(
            rid, next_id, next_id + 1, src_p, f"{label}: {short_desc}",
            max_w_in=max_w, max_h_in=max_h,
        ))
        next_id += 2
        elems.append(make_caption(label, cap_txt, keep_next=False, space_before=35, space_after=60))

    # Remove any stray blank paragraph immediately after Table R.1 before sectPr to avoid trailing blank page
    nxt = tbl_r1.getnext()
    while nxt is not None and nxt.tag == q(W, "p") and wtext(nxt).strip() == "" and nxt.find(".//" + q(WP, "inline")) is None:
        to_rm = nxt
        nxt = nxt.getnext()
        body.remove(to_rm)

    anchor = tbl_r1
    for el in elems:
        anchor.addnext(el)
        anchor = el

    # Final strict invariants before writing
    post_sha = prefix_digest(body, rev_idx)
    if post_sha != pre_sha:
        fail(f"Prefix SHA-256 mismatch before REVISION: {pre_sha} != {post_sha}")

    full_txt = "".join(body.itertext())
    n_em = full_txt.count("\u2014")
    n_en = full_txt.count("\u2013")
    if n_em or n_en:
        fail(f"Forbidden dashes in document.xml: em={n_em}, en={n_en}")

    docpr_ids = [e.get("id") for e in root.iter(q(WP, "docPr"))]
    if len(docpr_ids) != len(set(docpr_ids)):
        fail(f"Duplicate wp:docPr/@id detected (count={len(docpr_ids)}, unique={len(set(docpr_ids))})")

    os.makedirs(os.path.dirname(os.path.abspath(out_docx)), exist_ok=True)
    with zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("[Content_Types].xml", ct_out)
        for fname, data in other_data.items():
            zout.writestr(fname, data)
        for fname, data in new_media.items():
            zout.writestr(fname, data)
        zout.writestr(
            "word/document.xml",
            etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True),
        )
        zout.writestr(
            "word/_rels/document.xml.rels",
            etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True),
        )

    with zipfile.ZipFile(out_docx, "r") as zchk:
        bad = zchk.testzip()
        if bad is not None:
            fail(f"Corrupt zip entry: {bad}")

    print(
        f"OK: prefix_sha256={post_sha[:16]} (UNCHANGED) | Table R.1 rows={len(tbl_r1.findall(q(W, 'tr')))} "
        f"(sz={r1_sz}) | Table R.2 sz=22 (11 pt) | Figures R.1..R.{len(SHOTS)} | "
        f"docPr unique={len(docpr_ids)}/{len(set(docpr_ids))} | em=0 en=0 | "
        f"header1=preserved | size={os.path.getsize(out_docx):,} B"
    )


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: patch_a4_r2b_screenshots.py <input.docx> <output.docx>")
    apply(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()

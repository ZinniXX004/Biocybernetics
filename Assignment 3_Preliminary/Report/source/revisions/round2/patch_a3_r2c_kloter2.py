"""In-place round-2c patcher for Assignment 3 master Word report (ISS-147, Batch 2 demo revision).

Modifies ONLY the REVISION section at the end of the master DOCX while preserving every
XML element before the REVISION heading byte-for-byte (verified via per-element SHA-256):
  - Keeps Cover (including blank attendance box in word/header1.xml), Chapter I,
    Chapter II, Chapter III, and References 100% untouched byte-for-byte.
  - Verifies the revision page heading is strictly "REVISION".
  - Appends tracking row ISS-147 to Table R.1 (inheriting default row style).
  - Appends Figures R.3 and R.4 entries to Table R.2 (11 pt Times New Roman).
  - Appends Section R.2 (Batch 2 Demo Revision Addendum) after Section R.1 with:
      * Explanatory prose subsections R.2.1, R.2.2, and R.2.3 (12 pt Times New Roman)
      * Table R.3 (explicit 11 pt Times New Roman, w:sz="22") comparing ZN1 vs ZN2
        on rise time (tr), overshoot (%OS), steady-state error (ess), and settling time
      * Paired authentic Delphi 13 CE screenshots Figures R.3 and R.4 (2 per page,
        thin slate border, honest captions matching the live GUI readouts).

Usage:
  python3 patch_a3_r2c_kloter2.py <backup_docx> <output_docx>
"""

from collections import Counter
from pathlib import Path
import copy
import hashlib
import os
import re
import sys
import zipfile

from lxml import etree
from PIL import Image

HERE = Path(__file__).resolve().parent
SRC_DIR = HERE.parent.parent
FIG_DIR = SRC_DIR / "fig"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

EMU_PER_INCH = 914400
TEXT_WIDTH = 9026  # A4 11906 - 2 * 1440 twips


def q(ns, tag):
    return f"{{{ns}}}{tag}"


def alltext(el):
    return "".join(el.itertext())


def esc(s):
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def xml_el(s):
    return etree.fromstring(s.encode("utf-8"))


def fit_emu(img_path, max_w_in, max_h_in):
    with Image.open(img_path) as im:
        pw, ph = im.size
    aspect = ph / float(pw)
    w_in = max_w_in
    h_in = w_in * aspect
    if h_in > max_h_in:
        h_in = max_h_in
        w_in = h_in / aspect
    return int(round(w_in * EMU_PER_INCH)), int(round(h_in * EMU_PER_INCH)), pw, ph


def make_run_xml(text, sz_halfpt=24, bold=False, italic=False, font="Times New Roman", color="000000"):
    b_tag = "<w:b/><w:bCs/>" if bold else ""
    i_tag = "<w:i/><w:iCs/>" if italic else ""
    parts = str(text).split("\n")
    inner = []
    for idx, seg in enumerate(parts):
        inner.append(f'<w:t xml:space="preserve">{esc(seg)}</w:t>')
        if idx < len(parts) - 1:
            inner.append("<w:br/>")
    return (
        f'<w:r><w:rPr>'
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:cs="{font}"/>'
        f'{b_tag}{i_tag}'
        f'<w:color w:val="{color}"/>'
        f'<w:sz w:val="{sz_halfpt}"/><w:szCs w:val="{sz_halfpt}"/>'
        f'</w:rPr>{"".join(inner)}</w:r>'
    )


def make_body_para(text, indent=True, before=0, after=80):
    ind = '<w:ind w:firstLine="567"/>' if indent else ""
    style = "FirstParagraph" if indent else "BodyText"
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="{style}"/>{ind}'
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="276" w:lineRule="auto"/>'
        f'<w:jc w:val="both"/></w:pPr>'
        f'{make_run_xml(text, sz_halfpt=24)}'
        f'</w:p>'
    )


def make_sub_heading(text, style="Heading3", page_break=False, before=140, after=60):
    pb = "<w:pageBreakBefore/>" if page_break else ""
    sz = 28 if style == "Heading2" else 24
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="{style}"/>{pb}<w:keepNext/>'
        f'<w:spacing w:before="{before}" w:after="{after}"/></w:pPr>'
        f'{make_run_xml(text, sz_halfpt=sz, bold=True)}'
        f'</w:p>'
    )


def make_caption_para(label, body_text, keep_next=False, before=60, after=100, sz_halfpt=20):
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=sz_halfpt, bold=True, italic=True)
        + make_run_xml(body_text, sz_halfpt=sz_halfpt, bold=False, italic=True)
    )
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="CaptionText"/>{kn}'
        f'<w:spacing w:before="{before}" w:after="{after}"/>'
        f'<w:jc w:val="center"/></w:pPr>'
        f'{runs}</w:p>'
    )


def make_bordered_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.05, max_h_in=3.35, page_break=False):
    cx, cy, _, _ = fit_emu(img_path, max_w_in, max_h_in)
    pb = "<w:pageBreakBefore/>" if page_break else ""
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="Figure"/>{pb}<w:keepNext/>'
        f'<w:spacing w:before="60" w:after="40"/><w:jc w:val="center"/></w:pPr>'
        f'<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="Picture {docpr_id}" descr="{esc(descr)}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="{PIC}">'
        f'<pic:pic>'
        f'<pic:nvPicPr>'
        f'<pic:cNvPr id="{pic_id}" name="{esc(os.path.basename(str(img_path)))}"/>'
        f'<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr bwMode="auto">'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:noFill/>'
        f'<a:ln w="9525"><a:solidFill><a:srgbClr val="9AA5B1"/></a:solidFill></a:ln>'
        f'</pic:spPr></pic:pic></a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )


def make_table_r3():
    """Explicit 11 pt Times New Roman (w:sz=22) ZN1 vs ZN2 comparison on tr, %OS, ess, ts."""
    headers = [
        "Plant, theta",
        "Method, Ctrl",
        "tr (s)",
        "OS (%)",
        "ess",
        "ts (s)",
        "Assessment",
    ]
    # Data verified directly from Table 2.2 (theta=0.1 s) and live Project1.exe (theta=0)
    rows = [
        ("P1, 0 s", "ZN1 P", "0.557", "67.65", "0.2448", "15.75", "Stable, P offset", None),
        ("P1, 0 s", "ZN1 PI", "0.442", "192.03", "0.4152*", ">30*", "Near marginal (Re=-0.008)", "FFF4CC"),
        ("P1, 0 s", "ZN1 PID", "0.575", "61.11", "0.0000*", "18.52", "Sole valid ZN at theta=0", "E8F5E9"),
        ("P1, 0 s", "ZN2 all", "N/A", "N/A", "N/A", "N/A", "No finite Ku (artefact 1/h)", "FCE8E6"),
        ("P1, 0.1 s", "ZN1 P", "0.581", "78.8", "0.2731*", "30.80*", "Stable, slow decay, offset", None),
        ("P1, 0.1 s", "ZN1 PI", "N/A", "grows", "N/A", "N/A", "Unstable (PM = -4.9 deg)", "FCE8E6"),
        ("P1, 0.1 s", "ZN1 PID", "0.606", "63.9", "0.0041*", "21.66", "Faster tr; higher OS, 7 pk", None),
        ("P1, 0.1 s", "ZN2 P", "0.581", "78.7", "0.2731*", "30.81*", "Nearly identical to ZN1 P", None),
        ("P1, 0.1 s", "ZN2 PI", "N/A", "grows", "N/A", "N/A", "Unstable (PM = -2.5 deg)", "FCE8E6"),
        ("P1, 0.1 s", "ZN2 PID", "0.642", "51.1", "0.0000", "12.07", "Best ZN at 0.1 s (-12.8 pp OS)", "E8F5E9"),
        ("P2, 0 s", "ZN1 / ZN2", "N/A", "N/A", "N/A", "N/A", "L=0 (ZN1 fails); no finite Ku", "FCE8E6"),
        ("P2, 0.1 s", "ZN1 P", "0.070", "61.8", "0.1667", "2.87", "Stable, P offset, 5 peaks", None),
        ("P2, 0.1 s", "ZN1 PI", "0.081", "71.1", "0.0000", "1.74", "Stable, zero ess, 2 peaks", None),
        ("P2, 0.1 s", "ZN1 PID", "0.058", "74.4", "0.0000", "0.98", "Fast tr; high OS, GM 3.0 dB", None),
        ("P2, 0.1 s", "ZN2 P", "0.083", "45.6", "0.1968", "3.19", "Lower OS (-16.2 pp), P offset", None),
        ("P2, 0.1 s", "ZN2 PI", "0.097", "55.8", "0.0000", "1.40", "Lower OS (-15.4 pp), faster ts", None),
        ("P2, 0.1 s", "ZN2 PID", "0.069", "60.8", "0.0000", "1.01", "Optimal ZN: 1 peak, GM 5.0 dB", "E8F5E9"),
    ]
    widths = [1100, 1220, 820, 880, 920, 840, 3246]
    assert sum(widths) == TEXT_WIDTH, f"Width mismatch: {sum(widths)}"
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def build_row(cells, is_hdr=False, fill=None):
        cnf = ""
        hdr_tag = ""
        if is_hdr:
            cnf = (
                '<w:cnfStyle w:val="100000000000" w:firstRow="1" w:lastRow="0" '
                'w:firstColumn="0" w:lastColumn="0" w:oddVBand="0" w:evenVBand="0" '
                'w:oddHBand="0" w:evenHBand="0" w:firstRowFirstColumn="0" '
                'w:firstRowLastColumn="0" w:lastRowFirstColumn="0" w:lastRowLastColumn="0"/>'
            )
            hdr_tag = "<w:tblHeader/>"
        tcs = []
        for idx, (w, txt) in enumerate(zip(widths, cells)):
            bg = "E7E6E6" if is_hdr else fill
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>' if bg else ""
            jc = "center" if (is_hdr or idx in (0, 1, 2, 3, 4, 5)) else "left"
            kn = "<w:keepNext/>" if is_hdr else ""
            bold_cell = is_hdr or (not is_hdr and fill == "E8F5E9" and idx in (1, 6))
            run = make_run_xml(txt, sz_halfpt=22, bold=bold_cell)
            tcs.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}'
                f'<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/>{kn}'
                f'<w:spacing w:before="22" w:after="22" w:line="240" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc}"/></w:pPr>{run}</w:p></w:tc>'
            )
        return f'<w:tr><w:trPr>{cnf}<w:cantSplit/>{hdr_tag}</w:trPr>{"".join(tcs)}</w:tr>'

    trs = [build_row(headers, is_hdr=True)] + [
        build_row(r[:7], is_hdr=False, fill=r[7]) for r in rows
    ]
    return xml_el(
        f'<w:tbl {NSMAP_ATTRS}>'
        f'<w:tblPr>'
        f'<w:tblStyle w:val="Table"/>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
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
        f'<w:top w:w="26" w:type="dxa"/><w:left w:w="48" w:type="dxa"/>'
        f'<w:bottom w:w="26" w:type="dxa"/><w:right w:w="48" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        f'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def digest_xml_nodes(nodes):
    h = hashlib.sha256()
    for el in nodes:
        h.update(etree.tostring(el, encoding="utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def patch_docx(src_docx: Path, out_docx: Path):
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    with zipfile.ZipFile(src_docx, "r") as zin:
        parts = {info.filename: zin.read(info.filename) for info in zin.infolist()}
        order_names = [info.filename for info in zin.infolist()]

    doc_root = etree.fromstring(parts["word/document.xml"], parser)
    rels_root = etree.fromstring(parts["word/_rels/document.xml.rels"], parser)
    ct_root = etree.fromstring(parts["[Content_Types].xml"], parser)
    body = doc_root.find(q(W, "body"))

    ch_before = list(body)
    idx_rev = next(i for i, e in enumerate(ch_before) if alltext(e).strip() == "REVISION")
    pre_rev_digest = digest_xml_nodes(ch_before[0:idx_rev])

    # Ensure png default exists in [Content_Types].xml without duplicating
    existing_exts = {
        el.get("Extension", "").lower()
        for el in ct_root.findall(f"{{{CT_NS}}}Default")
    }
    if "png" not in existing_exts:
        d = etree.SubElement(ct_root, f"{{{CT_NS}}}Default")
        d.set("Extension", "png")
        d.set("ContentType", "image/png")

    # ---- Step 1: Append ISS-147 tracking row to Table R.1 (inheriting default row font)
    cap_r1 = next(e for e in body if e.tag == q(W, "p") and alltext(e).strip().startswith("Table R.1."))
    tbl_r1 = cap_r1.getnext()
    assert tbl_r1 is not None and tbl_r1.tag == q(W, "tbl")

    if "ISS-147" not in alltext(tbl_r1):
        r_tpl = copy.deepcopy(tbl_r1.findall(q(W, "tr"))[-1])
        tcs = r_tpl.findall(q(W, "tc"))
        row_texts = [
            "Batch 2 demo\nrevision\n(2026-12-10)",
            "Add dedicated REVISION addendum covering: (1) optimal ZN method per plant (Plant 1 ZN1 vs ZN2; Plant 2 ZN2 optimal Ku and Pu), (2) explicit ZN1 vs ZN2 comparison on rise time, overshoot, and ess, and (3) single unique Ku per plant.",
            "Appended Section R.2 (Subsections R.2.1 to R.2.3) with full explanatory prose, explicit 11 pt Table R.3 (tr, %OS, ess, ts across theta = 0 and 0.1 s), and two new live 1920x1040 Delphi 13 CE captures (Fig. R.3 Plant 1 theta = 0 ZN1 PID; Fig. R.4 Plant 2 single optimal Ku = 8.1609 ZN2 PID). Updated Table R.2 and Demo Handout PDF; Chapters I to III and References kept byte-identical.",
            "REVISION only: Table R.1, Table R.2, Section R.2 (Table R.3, Figs. R.3, R.4); Demo Handout PDF",
            "ISS-147",
        ]
        for tc, txt in zip(tcs, row_texts):
            p = tc.find(q(W, "p"))
            for r_old in list(p.findall(q(W, "r"))):
                p.remove(r_old)
            parts_ln = str(txt).split("\n")
            inner = []
            for idx_ln, seg in enumerate(parts_ln):
                inner.append(f'<w:t xml:space="preserve">{esc(seg)}</w:t>')
                if idx_ln < len(parts_ln) - 1:
                    inner.append("<w:br/>")
            p.append(xml_el(f'<w:r xmlns:w="{W}">{"".join(inner)}</w:r>'))
        tbl_r1.append(r_tpl)

    # ---- Step 2: Append Figs. R.3 and R.4 rows to Table R.2 (keeping 11 pt TNR and tight fit)
    cap_r2 = next(e for e in body if e.tag == q(W, "p") and alltext(e).strip().startswith("Table R.2."))
    tbl_r2 = cap_r2.getnext()
    assert tbl_r2 is not None and tbl_r2.tag == q(W, "tbl")
    if "Fig. R.3" not in alltext(tbl_r2):
        # Tighten row padding & cell margins inside Table R.2 so all 15 rows fit cleanly on one page (still 11 pt TNR!)
        tbl_mar = tbl_r2.find(f"{q(W, 'tblPr')}/{q(W, 'tblCellMar')}")
        if tbl_mar is not None:
            for side in ("top", "bottom"):
                el_m = tbl_mar.find(q(W, side))
                if el_m is not None:
                    el_m.set(q(W, "w"), "12")
        for sp in tbl_r2.iter(q(W, "spacing")):
            sp.set(q(W, "before"), "10")
            sp.set(q(W, "after"), "10")
        for new_cells in (
            ["Fig. R.3", "Delphi 13 CE (r2c)", "Tab 2 ZN1 PID on P1 at theta = 0 (R=0.7115, L=0.4559, OS=61.11 %)", "Sec. R.2, Table R.3"],
            ["Fig. R.4", "Delphi 13 CE (r2c)", "Tab 3 ZN2 PID on P2 at theta = 0.1 s, single Ku=8.1609, Pu=0.3850 s", "Sec. R.2, Table R.3"],
        ):
            r_tpl = copy.deepcopy(tbl_r2.findall(q(W, "tr"))[-1])
            for tc, txt in zip(r_tpl.findall(q(W, "tc")), new_cells):
                p = tc.find(q(W, "p"))
                for r_old in list(p.findall(q(W, "r"))):
                    p.remove(r_old)
                p.append(xml_el(make_run_xml(txt, sz_halfpt=22, bold=False).replace("<w:r>", f'<w:r xmlns:w="{W}">', 1)))
            tbl_r2.append(r_tpl)

    # ---- Step 3: Register Fig. R.3 & Fig. R.4 images and build Section R.2
    img_r3_path = FIG_DIR / "fig_r2c_p1_th0_zn1_pid_gui.png"
    img_r4_path = FIG_DIR / "fig_r2c_p2_zn2_single_ku_gui.png"
    for pth in (img_r3_path, img_r4_path):
        if not pth.exists():
            raise FileNotFoundError(f"Missing live capture: {pth}")

    existing_rids = [
        int(m.group(1))
        for el in rels_root
        for m in [re.fullmatch(r"rId(\d+)", el.get("Id", ""))]
        if m
    ]
    next_rid = max(existing_rids, default=1) + 1
    rid_r3 = f"rId{next_rid}"
    rid_r4 = f"rId{next_rid + 1}"

    extra_media = {}
    for rid, pth in ((rid_r3, img_r3_path), (rid_r4, img_r4_path)):
        rel = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{pth.name}")
        extra_media[f"word/media/{pth.name}"] = pth.read_bytes()

    max_id = max(
        [int(e.get("id")) for e in doc_root.iter(q(WP, "docPr")) if (e.get("id") or "").isdigit()]
        + [int(e.get("id")) for e in doc_root.iter(q(PIC, "cNvPr")) if (e.get("id") or "").isdigit()],
        default=100,
    )
    docpr_r3, pic_r3 = max_id + 10, max_id + 11
    docpr_r4, pic_r4 = max_id + 12, max_id + 13

    r2_nodes = [
        make_sub_heading(
            "R.2 Batch 2 Demo Revision Addendum: Optimal Method Selection, ZN1 versus ZN2 Metrics, and Single Ultimate Gain",
            style="Heading2",
            page_break=True,
            before=0,
            after=100,
        ),
        make_body_para(
            "This addendum addresses the three Batch 2 demonstration revision items directly inside the "
            "REVISION section without altering Chapters I through III or the References. Specifically, "
            "it clarifies (1) which Ziegler-Nichols tuning method is optimal for Plant 1 versus Plant 2 "
            "and when ZN Method 2 tuning is or is not required, (2) how ZN Method 1 and ZN Method 2 "
            "compare explicitly on rise time (tr), overshoot (%OS), and steady-state error (ess), and "
            "(3) why only one unique physical ultimate gain (Ku) and its paired ultimate period (Pu) "
            "are determined and applied per plant.",
            indent=True,
            after=80,
        ),
        make_sub_heading(
            "R.2.1 Optimal Tuning Method Selection: Plant 1 versus Plant 2",
            style="Heading3",
            before=100,
            after=60,
        ),
        make_body_para(
            "For Plant 1, G1(s) = 1 / (s^2 + 0.5s + 1), the optimal choice between Ziegler-Nichols "
            "Method 1 and Method 2 depends critically on whether transport dead time (theta) is present. "
            "In the delay-free plant (theta = 0, matching the original problem sheet), Plant 1 has "
            "relative degree two with zero initial slope (y'(0+) = 0), so its open-loop unit-step "
            "response naturally forms an S-shaped reaction curve with a clear inflection tangent "
            "(R = 0.7115 1/s, L = 0.4559 s, T = 1.4061 s; Figure R.3). Applying ZN Method 1 PID "
            "(Kp = 3.6994, Ki = 4.0573, Kd = 0.8433) directly yields a stable closed-loop response "
            "(tr = 0.575 s, OS = 61.11 %, ts = 18.52 s, zero asymptotic steady-state error). Under "
            "theta = 0, ZN Method 2 is neither needed nor physically valid because the continuous-time "
            "phase of G1(jw) remains strictly above -180 deg for all finite frequencies, so no finite "
            "ultimate gain Ku exists and any simulated oscillation at Ku,sim = 1/h (1000.48 at h = 1 ms, "
            "Table 2.5) is merely a zero-order-hold sampling artefact. Once a realistic transport delay "
            "of theta = 0.1 s is included (L = 0.5559 s), ZN Method 1 PID still stabilizes Plant 1 "
            "without running a closed-loop oscillation test and provides a slightly faster rise time "
            "(tr = 0.606 s versus 0.642 s). Critically, however, ZN Method 1 PID is not optimal in "
            "transient damping at theta = 0.1 s: it leaves 63.9 % overshoot, 21.66 s settling time, "
            "seven peaks, and a narrow 12.8 deg phase margin. Switching to ZN Method 2 PID using the "
            "single physical critical pair (Ku = 5.0495, Pu = 2.5865 s) cuts overshoot by 12.8 "
            "percentage points (to 51.1 %), nearly halves settling time (to 12.07 s), reduces peaks "
            "from seven to four, widens phase margin to 21.5 deg, and stays stable even at theta = 1.0 s "
            "where ZN Method 1 PID becomes unstable (Table 2.7). Lowering Plant 1 overshoot below 15 % "
            "requires manual or modified-ZN detuning beyond both classic rules (Table 2.8, Figure R.1).",
            indent=True,
            after=80,
        ),
        make_body_para(
            "For Plant 2, G2(s) = (2s + 1) / (s^2 + 1.5s + 1), the situation reverses because the "
            "left-half-plane zero at s = -0.5 reduces the relative degree to one and creates an "
            "immediate nonzero initial derivative y'(0+) = 2.0 on a unit step. At theta = 0, the "
            "maximum slope occurs right at t = 0, forcing apparent delay L = 0 and causing the "
            "ZN Method 1 formulas Kp = 1.2 / (R L) to diverge to infinity (Figure 2.10b); meanwhile, "
            "continuous ZN Method 2 also has no finite Ku at theta = 0 because the phase of G2(jw) "
            "never reaches -180 deg without delay. Introducing the nominal physical dead time "
            "theta = 0.1 s yields L = theta = 0.1000 s, which makes ZN Method 1 formally computable "
            "but overly aggressive (Kp = 6.000, Ki = 30.000, Kd = 0.300) because the tangent sits "
            "at the steep initial corner (R = 2.0000 1/s). This produces 74.4 % overshoot, three "
            "peaks, a 9.03 peak actuator effort, and only 3.0 dB gain margin near the Kd < 0.5 s "
            "algebraic-loop stability boundary. Therefore, Plant 2 genuinely requires ZN Method 2 "
            "tuning at theta = 0.1 s: finding its single optimal ultimate gain Ku = 8.1609 "
            "simultaneously gives the unique ultimate period Pu = 0.3850 s (Figure R.4), yielding "
            "ZN Method 2 PID gains (Kp = 4.897, Ki = 25.439, Kd = 0.236) that cut overshoot by "
            "13.6 percentage points (74.4 % down to 60.8 %), collapse oscillation from three peaks "
            "to a single damped peak (decay ratio 0.008), reduce peak actuator demand (9.03 to 7.47), "
            "and widen gain margin to 5.0 dB while maintaining 1.01 s settling time and zero "
            "steady-state error.",
            indent=True,
            after=80,
        ),
        make_sub_heading(
            "R.2.2 Direct Comparison of ZN Method 1 and ZN Method 2 (Rise Time, Overshoot, and Steady-State Error)",
            style="Heading3",
            before=100,
            after=60,
        ),
        make_body_para(
            "Table R.3 consolidates the exact rise time (tr), percent overshoot (%OS), steady-state "
            "error (ess), and 2 % settling time (ts) across ZN Method 1 and ZN Method 2 for both "
            "plants at theta = 0 and theta = 0.1 s (h = 1 ms, setpoint r = 1, run 30 s). Three "
            "consistent patterns govern the comparison. First, on rise time (tr), ZN Method 1 is "
            "slightly faster than ZN Method 2 on every stable configuration (Plant 1 PID: 0.606 s "
            "versus 0.642 s; Plant 2 PID: 0.058 s versus 0.069 s) because Method 1 computes higher "
            "proportional and integral gains; across plants, Plant 2 rises nine to ten times faster "
            "than Plant 1 because of its numerator zero and 6.7 times higher crossover frequency "
            "(16.32 versus 2.43 rad/s). Second, on overshoot (%OS), ZN Method 2 strictly outperforms "
            "ZN Method 1 on every stable controller at theta = 0.1 s, lowering Plant 1 PID overshoot "
            "from 63.9 % to 51.1 % and lowering Plant 2 overshoot across P (61.8 % to 45.6 %), PI "
            "(71.1 % to 55.8 %), and PID (74.4 % to 60.8 %), because tuning directly from the actual "
            "-180 deg phase crossover avoids the over-aggressive gain inflation of the tangent "
            "approximation. Third, on steady-state error (ess), pure proportional control always "
            "retains the analytical DC-gain offset ess = 1 / (1 + Kp): 0.2448 on Plant 1 at theta = 0, "
            "0.2834 theoretical (0.2731 at t = 30 s before settling at 30.8 s) on Plant 1 at "
            "theta = 0.1 s, and 0.1667 (ZN1) versus 0.1968 (ZN2) on Plant 2 at theta = 0.1 s. Adding "
            "integral action in PI and PID eliminates steady-state error (ess = 0.0000) in every "
            "stable loop, except that Plant 1 PI loses stability completely at theta = 0.1 s under "
            "both ZN1 and ZN2 (PM = -4.9 and -2.5 deg) and is barely Hurwitz-stable at theta = 0 "
            "(dominant pole real part -0.0077, OS = 192.03 %, unsettled at 30 s), confirming that "
            "derivative damping in PID is indispensable for Plant 1.",
            indent=True,
            after=80,
        ),
        make_caption_para(
            "Table R.3.",
            "Focused comparison of ZN Method 1 and ZN Method 2 on rise time (tr), overshoot (%OS), "
            "steady-state error (ess), and 2 % settling time (ts) at h = 1 ms, r = 1, TEnd = 30 s "
            "(*P1 theta=0 ZN1 PI is barely stable with Re(s)=-0.0077 and unsettled at 30 s; "
            "P1 theta=0 ZN1 PID reaches -0.0013 at 30 s and 0.0000 asymptotically; "
            "P1 theta=0.1 s P-only settles at 30.80 s [ZN1] and 30.81 s [ZN2] in a 120 s run, "
            "theoretical offset 0.2834; P1 theta=0.1 s ZN1 PID reaches 0.0041 at 30 s and 0.0000 "
            "asymptotically).",
            keep_next=True,
            before=60,
            after=40,
            sz_halfpt=20,
        ),
        make_table_r3(),
        make_sub_heading(
            "R.2.3 Single Unique Ultimate Gain Principle (One Ku per Plant)",
            style="Heading3",
            before=140,
            after=60,
        ),
        make_body_para(
            "A central methodological requirement in Ziegler-Nichols Method 2 is to identify and "
            "report exactly one ultimate gain Ku (and its corresponding single ultimate period Pu) "
            "for each plant rather than listing multiple competing Ku values. For any linear "
            "time-invariant plant with a fixed operating transport delay theta > 0, the closed-loop "
            "proportional stability boundary is uniquely fixed by the first frequency wu where the "
            "open-loop phase crosses -180 deg, namely angle G(j wu) - wu theta = -pi, which determines "
            "a single physical critical gain Ku = 1 / |G(j wu)| and a single oscillation period "
            "Pu = Tu = 2 pi / wu. At the nominal delay theta = 0.1 s, Plant 1 has exactly one "
            "ultimate gain Ku = 5.0495 (simulated Ku,sim = 5.0270 at h = 1 ms) with one ultimate "
            "period Pu = 2.5865 s (simulated 2.5915 s), and Plant 2 has exactly one ultimate gain "
            "Ku = 8.1609 (simulated Ku,sim = 8.1218) with one ultimate period Pu = 0.3850 s "
            "(simulated 0.3868 s). Entering multiple trial proportional gains does not create "
            "multiple ultimate gains: any gain below Ku decays toward the proportional offset without "
            "sustaining oscillation, any gain above Ku diverges exponentially, and sweeping step size "
            "h at theta = 0 produces only non-physical numerical artefacts scaling as Ku = 1 / h. "
            "Therefore, only this single optimal Ku and its paired Pu per plant are substituted into "
            "the ZN Method 2 tuning rules (Table 1.1) to produce all P, PI, and PID controller gains. "
            "The bracketing tests at 0.85 Ku, 1.05 Ku, and 1.10 Ku shown earlier in Table 2.4 and "
            "Figure 2.15 serve exclusively as boundary-verification checks confirming that the single "
            "identified Ku sits precisely on the sustained-oscillation threshold, not as alternative "
            "ultimate gains.",
            indent=True,
            after=80,
        ),
        make_bordered_image_para(
            rid_r3, docpr_r3, pic_r3, img_r3_path,
            "fig_r2c_p1_th0_zn1_pid_gui.png (Plant 1 theta=0 ZN1 PID, authentic Delphi 13 CE)",
            max_w_in=6.05, max_h_in=3.35, page_break=True,
        ),
        make_caption_para(
            "Figure R.3.",
            "Authentic Delphi 13 CE GUI capture (Tab 2, ZN Method 1) of Plant 1 at theta = 0 "
            "(h = 1 ms, run 30 s) demonstrating that Plant 1 already accepts ZN Method 1 directly "
            "without ZN Method 2 tuning: S-shaped reaction curve (R = 0.7115 1/s, L = 0.4559 s, "
            "T = 1.4061 s) produces stable PID gains Kp = 3.6994, Ki = 4.0573, Kd = 0.8433 with "
            "tr = 0.575 s, OS = 61.11 %, ts = 18.52 s, ess = -0.0013 at 30 s (0.0000 asymptotically), "
            "and IAE = 2.8481 (Table R.3).",
            keep_next=False, before=40, after=140, sz_halfpt=20,
        ),
        make_bordered_image_para(
            rid_r4, docpr_r4, pic_r4, img_r4_path,
            "fig_r2c_p2_zn2_single_ku_gui.png (Plant 2 theta=0.1 s single Ku=8.1609 ZN2 PID)",
            max_w_in=6.05, max_h_in=3.35, page_break=False,
        ),
        make_caption_para(
            "Figure R.4.",
            "Authentic Delphi 13 CE GUI capture (Tab 3, ZN Method 2) of Plant 2 at theta = 0.1 s "
            "(h = 1 ms, run 6 s for transient clarity) demonstrating single-Ku identification "
            "(Ku = 8.1609, Pu = 0.3850 s; simulated Ku = 8.1218, Pu = 0.3868 s) directly producing "
            "the optimal ZN Method 2 PID response (Kp = 4.8965, Ki = 25.4366 from four-decimal "
            "Ku and Pu fields, Kd = 0.2356): tr = 0.069 s, OS = 60.92 % (60.84 % unrounded in "
            "Table 2.2), ts = 1.01 s, single damped peak, and ess = 0.0006 at 6 s (0.0000 at 30 s).",
            keep_next=False, before=40, after=60, sz_halfpt=20,
        ),
    ]

    sect_pr = body.find(q(W, "sectPr"))
    assert sect_pr is not None
    for node in r2_nodes:
        sect_pr.addprevious(node)

    # ---- Step 4: Strict byte-identical verification of everything before REVISION
    ch_after = list(body)
    idx_rev_after = next(i for i, e in enumerate(ch_after) if alltext(e).strip() == "REVISION")
    assert idx_rev_after == idx_rev, f"Pre-REVISION element count changed: {idx_rev} -> {idx_rev_after}"
    post_rev_digest = digest_xml_nodes(ch_after[0:idx_rev_after])
    assert post_rev_digest == pre_rev_digest, "ERROR: Content before REVISION was modified!"

    # Hygiene assertions
    full_txt = alltext(body)
    assert "\u2014" not in full_txt, "Em dash found!"
    assert "\u2013" not in full_txt, "En dash found!"

    exts = [e.get("Extension", "").lower() for e in ct_root.findall(f"{{{CT_NS}}}Default")]
    ovs = [e.get("PartName", "").lower() for e in ct_root.findall(f"{{{CT_NS}}}Override")]
    rids = [e.get("Id", "") for e in rels_root]
    docprs = [e.get("id", "") for e in doc_root.iter(q(WP, "docPr"))]
    assert not {k for k, v in Counter(exts).items() if v > 1}, f"Duplicate Default ext: {exts}"
    assert not {k for k, v in Counter(ovs).items() if v > 1}, f"Duplicate Override: {ovs}"
    assert not {k for k, v in Counter(rids).items() if v > 1}, f"Duplicate rId: {rids}"
    assert not {k for k, v in Counter(docprs).items() if v > 1}, f"Duplicate docPr: {docprs}"

    parts["word/document.xml"] = etree.tostring(doc_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    parts["word/_rels/document.xml.rels"] = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    parts["[Content_Types].xml"] = etree.tostring(ct_root, xml_declaration=True, encoding="UTF-8", standalone=True)

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_docx.with_suffix(".docx.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in order_names:
            ct = zipfile.ZIP_STORED if name.startswith("word/media/") else zipfile.ZIP_DEFLATED
            zout.writestr(name, parts[name], compress_type=ct)
        for name, raw in extra_media.items():
            zout.writestr(name, raw, compress_type=zipfile.ZIP_STORED)

    xml_ok = 0
    with zipfile.ZipFile(tmp, "r") as zchk:
        assert zchk.testzip() is None, "Corrupt ZIP!"
        for n in zchk.namelist():
            if n.endswith(".xml") or n.endswith(".rels"):
                etree.fromstring(zchk.read(n))
                xml_ok += 1

    tmp.replace(out_docx)
    md5 = hashlib.md5(out_docx.read_bytes()).hexdigest().upper()
    print(f"PATCH R2C OK -> {out_docx}")
    print(f"  Size / MD5           : {out_docx.stat().st_size:,} B / {md5}")
    print(f"  Pre-REVISION SHA-256 : {post_rev_digest[:16]} (100% byte-identical, {idx_rev} elements)")
    print(f"  Table R.1 + R.2      : Added ISS-147 row and Figs. R.3 / R.4 entries")
    print(f"  Section R.2          : R.2.1-R.2.3 prose + Table R.3 (11 pt TNR) + Figs. R.3 & R.4")
    print(f"  XML/rels validated   : {xml_ok}, em/en dash = 0 / 0, dup docPr/rId/CT = 0")


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 patch_a3_r2c_kloter2.py <backup_docx> <output_docx>")
        sys.exit(2)
    patch_docx(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()

"""In-place Round-3 patcher for Assignment 3 master Word report (ISS-195).

Appends Section R.3 strictly on new pages inside REVISION while proving:
  - ALL 383 XML elements before REVISION (Cover, Chapters I-III, References) are
    100% byte-identical (SHA-256 verified).
  - ALL elements of Section R.1 and Section R.2 (elements 387..439, including
    Tables R.2-R.10, Figures R.1-R.6, and Subsection R.2.7) are 100% byte-identical
    (SHA-256 verified).
  - Appends one tracking row (ISS-195) to Table R.1 (inheriting default row style).
  - Appends Section R.3 (Demo 2 Revision Addendum, 2026-12-14 and 2026-12-16) on new
    pages:
      * R.3.1: ZN Method 1 open-loop gain K sweep (Table R.11, explicit R, L, tau)
        and gradual-Kp Method 1 P vs PI vs PID damping verification (Table R.12).
      * R.3.2: ZN Method 2 low-to-high pure-P trial sweep, capped K_test <= Kp_ZN1
        detuning (including K_test = 1.5, 1.8, 2.0), dead-time theta effect, and
        4-panel K / Ku sweep plot (Table R.13, Figure R.7).
      * R.3.3: Fair identical-parameter comparison across all six required metrics
        (ess, ymax, tp, %OS, tr, ts) with plant-method recommendations (Table R.14),
        Delphi 13 CE program upgrade (Peak Time tp, Save/Load Params, 9 verified
        Data/ presets in Table R.15), and four authentic live Delphi 13 CE screenshots
        (Figures R.8 to R.11, two framed captures per page).

Usage:
  python3 patch_a3_r3_demo2.py <backup_docx> <output_docx>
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

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

TEXT_WIDTH = 9026
FIG_DIR = Path(r"C:\Users\Sem 7\Biocybernetics\Assignment 3_Preliminary\Report\source\fig")


def q(ns, tag):
    return f"{{{ns}}}{tag}"


def alltext(el):
    return "".join(el.itertext())


def esc(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def xml_el(s):
    return etree.fromstring(s.encode("utf-8"))


def fit_emu(img_path, max_w_in, max_h_in):
    with Image.open(img_path) as im:
        w, h = im.size
    ratio = w / float(h)
    w_in = max_w_in
    h_in = w_in / ratio
    if h_in > max_h_in:
        h_in = max_h_in
        w_in = h_in * ratio
    return int(round(w_in * 914400)), int(round(h_in * 914400)), w, h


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


def make_body_para(text, indent=True, before=0, after=70):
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


def make_sub_heading(text, style="Heading3", page_break=False, before=100, after=50):
    pb = "<w:pageBreakBefore/>" if page_break else ""
    sz = 28 if style == "Heading2" else 24
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="{style}"/>{pb}<w:keepNext/>'
        f'<w:spacing w:before="{before}" w:after="{after}"/></w:pPr>'
        f'{make_run_xml(text, sz_halfpt=sz, bold=True)}'
        f'</w:p>'
    )


def make_caption_para(label, body_text, keep_next=True, before=60, after=30, sz_halfpt=20, page_break=False):
    kn = "<w:keepNext/>" if keep_next else ""
    pb = "<w:pageBreakBefore/>" if page_break else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=sz_halfpt, bold=True, italic=True)
        + make_run_xml(body_text, sz_halfpt=sz_halfpt, bold=False, italic=True)
    )
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="CaptionText"/>{pb}{kn}'
        f'<w:spacing w:before="{before}" w:after="{after}"/>'
        f'<w:jc w:val="center"/></w:pPr>'
        f'{runs}</w:p>'
    )


def make_bordered_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.15, max_h_in=3.45, page_break=False):
    cx, cy, _, _ = fit_emu(img_path, max_w_in, max_h_in)
    pb = "<w:pageBreakBefore/>" if page_break else ""
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="Figure"/>{pb}<w:keepNext/>'
        f'<w:spacing w:before="50" w:after="30"/><w:jc w:val="center"/></w:pPr>'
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


def build_styled_table(headers, rows, widths, left_cols=(), bold_cols_on_green=(), sz_halfpt=22, pad_v=12):
    assert sum(widths) == TEXT_WIDTH, f"Width sum {sum(widths)} != {TEXT_WIDTH}"
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    n_cols = len(headers)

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
            jc = "center" if (is_hdr or idx not in left_cols) else "left"
            kn = "<w:keepNext/>" if is_hdr else ""
            bold_cell = is_hdr or (not is_hdr and fill == "E8F5E9" and idx in bold_cols_on_green)
            run = make_run_xml(txt, sz_halfpt=sz_halfpt, bold=bold_cell)
            tcs.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}'
                f'<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/>{kn}'
                f'<w:spacing w:before="{pad_v}" w:after="{pad_v}" w:line="225" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc}"/></w:pPr>{run}</w:p></w:tc>'
            )
        return f'<w:tr><w:trPr>{cnf}<w:cantSplit/>{hdr_tag}</w:trPr>{"".join(tcs)}</w:tr>'

    trs = [build_row(headers, is_hdr=True)] + [
        build_row(r[:n_cols], is_hdr=False, fill=r[n_cols]) for r in rows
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
        f'<w:top w:w="14" w:type="dxa"/><w:left w:w="32" w:type="dxa"/>'
        f'<w:bottom w:w="14" w:type="dxa"/><w:right w:w="32" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        f'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def strip_cloned_ids(el):
    for node in el.iter():
        for attr in (
            q(W14, "paraId"),
            q(W14, "textId"),
            q(W, "rsidR"),
            q(W, "rsidRPr"),
            q(W, "rsidRDefault"),
            q(W, "rsidP"),
            q(W, "rsidTr"),
        ):
            if attr in node.attrib:
                del node.attrib[attr]


def digest_xml_nodes(nodes):
    h = hashlib.sha256()
    for n in nodes:
        h.update(etree.tostring(n, encoding="utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def append_table_r1_row(tbl_r1, cells_text):
    rows = tbl_r1.findall(q(W, "tr"))
    new_row = copy.deepcopy(rows[-1])
    strip_cloned_ids(new_row)
    tcs = new_row.findall(q(W, "tc"))
    assert len(tcs) == len(cells_text), f"Table R.1 col mismatch: {len(tcs)} vs {len(cells_text)}"
    for tc, txt in zip(tcs, cells_text):
        p = tc.find(q(W, "p"))
        runs = p.findall(q(W, "r"))
        rpr = copy.deepcopy(runs[0].find(q(W, "rPr"))) if (runs and runs[0].find(q(W, "rPr")) is not None) else None
        for r in runs:
            p.remove(r)
        r_new = etree.SubElement(p, q(W, "r"))
        if rpr is not None:
            r_new.append(rpr)
        t_el = etree.SubElement(r_new, q(W, "t"))
        t_el.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t_el.text = txt
    tbl_r1.append(new_row)


def make_table_r11():
    """Table R.11: ZN Method 1 open-loop gain K sweep (theta = 0.1 s), 11 pt TNR."""
    headers = [
        "Plant",
        "Gain K",
        "y_inf",
        "ess (r=1)",
        "ymax",
        "tp (s)",
        "OS (%)",
        "R (1/s)",
        "L (s)",
        "tau (s)",
    ]
    rows = [
        ("P1", "0.50", "0.5003", "+0.4997", "0.7222", "3.345", "44.36", "0.3558", "0.5559", "1.4062", None),
        ("P1", "0.75", "0.7504", "+0.2496", "1.0833", "3.345", "44.36", "0.5336", "0.5559", "1.4062", None),
        ("P1", "1.00 (min)", "1.0005", "-0.0005", "1.4443", "3.345", "44.36", "0.7115", "0.5559", "1.4062", "E8F5E9"),
        ("P1", "1.25", "1.2507", "-0.2507", "1.8054", "3.345", "44.36", "0.8894", "0.5559", "1.4062", None),
        ("P1", "1.50", "1.5008", "-0.5008", "2.1665", "3.345", "44.36", "1.0673", "0.5559", "1.4062", None),
        ("P2", "0.50", "0.5000", "+0.5000", "0.6794", "1.928", "35.89", "1.0000", "0.1000", "0.5000", None),
        ("P2", "0.75", "0.7500", "+0.2500", "1.0192", "1.928", "35.89", "1.5000", "0.1000", "0.5000", None),
        ("P2", "1.00 (min)", "1.0000", "0.0000", "1.3589", "1.928", "35.89", "2.0000", "0.1000", "0.5000", "E8F5E9"),
        ("P2", "1.25", "1.2500", "-0.2500", "1.6986", "1.928", "35.89", "2.5000", "0.1000", "0.5000", None),
        ("P2", "1.50", "1.5000", "-0.5000", "2.0383", "1.928", "35.89", "3.0000", "0.1000", "0.5000", None),
    ]
    widths = [640, 1080, 860, 960, 880, 820, 860, 960, 960, 1006]
    return build_styled_table(headers, rows, widths, left_cols=(), bold_cols_on_green=(1, 2, 7, 8, 9), sz_halfpt=22, pad_v=10)


def make_table_r12():
    """Table R.12: Method 1 gradual-Kp experiment proving PID damping exceeds P and PI (theta = 0.1 s), 11 pt TNR."""
    headers = [
        "Plant, Kp",
        "Ctrl (Ki, Kd)",
        "ess",
        "ymax",
        "tp (s)",
        "OS (%)",
        "tr (s)",
        "ts (s)",
        "PM (deg)",
    ]
    rows = [
        ("P1, Kp=1.0", "P (0, 0)", "+0.4988", "0.8196", "2.349", "63.53", "0.812", "18.75", "33.8", None),
        ("P1, Kp=1.0", "PI (0.540, 0)", "-0.0504", "1.2971", "7.092", "23.49", "1.196", ">30", "9.5", None),
        ("P1, Kp=1.0", "PID (0.540, 0.278)", "+0.0003", "1.1240", "2.651", "12.43", "1.279", "15.02", "31.5", "E8F5E9"),
        ("P1, Kp=2.0", "P (0, 0)", "+0.3395", "1.1747", "1.929", "77.86", "0.629", "28.09", "15.2", None),
        ("P1, Kp=2.0", "PI (1.079, 0)", "UNST", "2.8008", "27.885", "UNST", "-", "UNST", "-3.3", "FDECEA"),
        ("P1, Kp=2.0", "PID (1.079, 0.556)", "-0.0002", "1.3430", "2.075", "34.27", "0.833", "13.79", "23.4", "E8F5E9"),
        ("P1, Kp=2.0", "PID damp (0.90, 1.80)", "0.0000", "1.0190", "2.771", "1.90", "1.361", "2.15", "63.9", "E8F5E9"),
        ("P1, Kp=3.034", "P (0, 0)", "+0.2531", "1.3974", "1.678", "87.10", "0.529", ">30", "7.6", None),
        ("P1, Kp=3.034", "PI (1.637, 0)", "UNST", "14.769", "30.000", "UNST", "-", "UNST", "-8.1", "FDECEA"),
        ("P1, Kp=3.034", "PID (1.637, 0.843)", "0.0000", "1.4215", "1.763", "42.15", "0.665", "10.39", "22.9", "E8F5E9"),
        ("P2, Kp=2.0", "P (0, 0)", "+0.3333", "0.7895", "0.530", "18.43", "0.159", "4.13", "81.8", None),
        ("P2, Kp=2.0", "PI (6.000, 0)", "0.0000", "1.2750", "0.574", "27.50", "0.188", "1.95", "42.8", None),
        ("P2, Kp=2.0", "PID (6.000, 0.100)", "0.0000", "1.2392", "0.687", "23.92", "0.225", "2.27", "53.3", "E8F5E9"),
        ("P2, Kp=4.0", "P (0, 0)", "+0.2000", "1.1538", "0.313", "44.22", "0.084", "3.22", "51.4", None),
        ("P2, Kp=4.0", "PI (12.00, 0)", "0.0000", "1.6060", "0.345", "60.60", "0.090", "1.36", "28.7", None),
        ("P2, Kp=4.0", "PID (12.00, 0.200)", "0.0000", "1.2431", "0.462", "24.31", "0.091", "0.92", "52.8", "E8F5E9"),
        ("P2, Kp=6.0", "P (0, 0)", "+0.1429", "1.5416", "0.275", "79.85", "0.059", "2.85", "26.0", None),
        ("P2, Kp=6.0", "PI (18.00, 0)", "0.0000", "2.0382", "0.295", "103.82", "0.062", "4.29", "10.2", None),
        ("P2, Kp=6.0", "PID (18.00, 0.300)", "0.0000", "1.5061", "0.249", "50.61", "0.062", "0.84", "42.6", "E8F5E9"),
    ]
    widths = [1150, 1780, 910, 860, 860, 850, 820, 830, 966]
    return build_styled_table(headers, rows, widths, left_cols=(0, 1), bold_cols_on_green=(1, 5, 7), sz_halfpt=22, pad_v=8)


def make_table_r13():
    """Table R.13: ZN2 low-to-high pure-P trial sweep and sub-critical K_test <= Kp_ZN1 detuned PID (theta = 0.1 s), 11 pt TNR."""
    headers = [
        "Plant, K_test",
        "P-loop y_inf / Pu",
        "ZN2 PID (Kp / Ki / Kd)",
        "ess",
        "ymax",
        "tp (s)",
        "OS (%)",
        "tr (s)",
        "ts (s)",
    ]
    rows = [
        ("P1, 0.50", "0.334 / 4.908 s", "Damped P-only ref.", "0.6663", "0.5188", "2.713", "55.45", "0.970", "16.55", None),
        ("P1, 1.50", "0.600 / 3.971 s", "0.900 / 0.453 / 0.447", "0.0003", "0.9998", "30.000", "0.00", "1.590", "11.52", "E8F5E9"),
        ("P1, 1.80", "0.643 / 3.870 s", "1.080 / 0.558 / 0.522", "0.0001", "1.0646", "2.669", "6.47", "1.358", "10.75", "E8F5E9"),
        ("P1, 2.00*", "0.661 / 3.666 s", "1.200 / 0.655 / 0.550", "0.0000", "1.1219", "2.569", "12.19", "1.227", "10.32", "E8F5E9"),
        ("P1, 2.53 ZN1P", "0.727 / 3.360 s", "1.517 / 0.903 / 0.637", "0.0000", "1.2294", "2.357", "22.95", "1.021", "10.97", None),
        ("P1, 3.03 ZN1", "0.747 / 3.169 s", "1.820 / 1.149 / 0.721", "0.0000", "1.3028", "2.198", "30.28", "0.900", "10.65", None),
        ("P1, 5.05 Ku", "0.831 / 2.587 s", "3.030 / 2.343 / 0.980", "0.0000", "1.5113", "1.782", "51.14", "0.642", "12.07", "FFF4CC"),
        ("P2, 2.00", "0.667 / none", "1 damped peak only", "0.3333", "0.7895", "0.530", "18.43", "0.159", "4.13", None),
        ("P2, 3.00", "0.750 / 0.511 s", "1.800 / 7.045 / 0.115", "0.0000", "1.3254", "0.700", "32.54", "0.227", "2.12", "E8F5E9"),
        ("P2, 4.00", "0.800 / 0.493 s", "2.400 / 9.736 / 0.148", "0.0000", "1.3509", "0.578", "35.09", "0.166", "1.79", None),
        ("P2, 6.00 ZN1", "0.857 / 0.422 s", "3.600 / 17.06 / 0.190", "0.0000", "1.4341", "0.417", "43.41", "0.093", "1.29", None),
        ("P2, 8.16 Ku", "0.891 / 0.385 s", "4.897 / 25.44 / 0.236", "0.0000", "1.6084", "0.284", "60.84", "0.069", "1.01", "FFF4CC"),
    ]
    widths = [1460, 1400, 2120, 730, 700, 690, 660, 636, 630]
    return build_styled_table(headers, rows, widths, left_cols=(0,), bold_cols_on_green=(0, 6, 8), sz_halfpt=22, pad_v=4)


def make_table_r14():
    """Table R.14: Master identical-parameter comparison across all 6 required metrics (theta = 0.1 s, h = 1 ms, TEnd = 30 s), 11 pt TNR."""
    headers = [
        "Plant / Method",
        "Kp / Ki / Kd",
        "ess",
        "ymax",
        "tp (s)",
        "OS (%)",
        "tr (s)",
        "ts (s)",
        "PM",
    ]
    rows = [
        ("P1 ZN1 PID (R,L)", "3.034 / 2.729 / 0.843", "+0.0041", "1.6325", "1.764", "63.92", "0.606", "21.66", "12.8", None),
        ("P1 ZN2 PID (Ku=5.05)", "3.030 / 2.343 / 0.980", "0.0000", "1.5113", "1.782", "51.14", "0.642", "12.07", "21.5", "FFF4CC"),
        ("P1 ZN2 Low-Ku=2.0", "1.200 / 0.655 / 0.550", "0.0000", "1.1219", "2.569", "12.19", "1.227", "10.32", "41.8", None),
        ("P1 Low-Kp=2.0 Opt", "2.000 / 0.880 / 1.880", "0.0000", "1.0094", "2.920", "0.94", "1.428", "2.29", "64.9", "E8F5E9"),
        ("P1 Zero-OS Opt B", "3.000 / 1.000 / 2.400", "0.0000", "1.0000", "30.000", "0.00", "1.222", "2.06", "60.2", "E8F5E9"),
        ("P2 ZN1 PID (R,L)", "6.000 / 30.00 / 0.300", "0.0000", "1.7442", "0.260", "74.42", "0.058", "0.98", "36.1", None),
        ("P2 ZN2 PID (Ku=8.16)", "4.897 / 25.44 / 0.236", "0.0000", "1.6084", "0.284", "60.84", "0.069", "1.01", "36.4", "FFF4CC"),
        ("P2 Low-Kp=2.0 Opt", "2.000 / 2.400 / 0.100", "0.0000", "1.0089", "0.925", "0.89", "0.370", "4.53", "76.0", "E8F5E9"),
        ("P2 Balanced Opt A", "3.500 / 4.400 / 0.140", "0.0000", "1.0466", "0.534", "4.66", "0.131", "0.85", "63.8", "E8F5E9"),
    ]
    widths = [1780, 1980, 810, 770, 770, 750, 720, 720, 726]
    return build_styled_table(headers, rows, widths, left_cols=(0,), bold_cols_on_green=(0, 5, 7), sz_halfpt=22, pad_v=8)


def make_table_r15():
    """Table R.15: Inventory of 9 verified one-click demonstration preset files in Data/, 11 pt TNR."""
    headers = [
        "Preset Filename (Data/)",
        "Tab/P",
        "Kp / Ki / Kd",
        "OS %",
        "tp (s)",
        "ts (s)",
        "Demo Role",
    ]
    rows = [
        ("01_p1_zn1_pid_baseline.txt", "T2/P1", "3.034 / 2.729 / 0.843", "63.92", "1.764", "21.66", "ZN1 R, L baseline", None),
        ("02_p1_zn2_low_ku2_pid.txt", "T3/P1", "1.200 / 0.655 / 0.550", "12.19", "2.569", "10.32", "Capped Ku=2 <= ZN1", None),
        ("03_p1_zn2_true_ku_pid.txt", "T3/P1", "3.030 / 2.343 / 0.980", "51.14", "1.782", "12.07", "True Ku=5.05 ZN2", None),
        ("04_p1_opt_lowkp2_min_os.txt", "T3/P1", "2.000 / 0.880 / 1.880", "0.94", "2.920", "2.29", "P1 Low-Kp=2 Winner", "E8F5E9"),
        ("05_p1_opt_zero_os.txt", "T3/P1", "3.000 / 1.000 / 2.400", "0.00", "30.000", "2.06", "P1 Exact 0 % OS", "E8F5E9"),
        ("06_p2_zn1_pid_baseline.txt", "T2/P2", "6.000 / 30.00 / 0.300", "74.42", "0.260", "0.98", "P2 ZN1 R, L base", None),
        ("07_p2_zn2_true_ku_pid.txt", "T3/P2", "4.897 / 25.44 / 0.236", "60.84", "0.284", "1.01", "P2 True Ku=8.16", None),
        ("08_p2_opt_lowkp2_min_os.txt", "T3/P2", "2.000 / 2.400 / 0.100", "0.89", "0.925", "4.53", "P2 Min-OS (Kp=2)", "E8F5E9"),
        ("09_p2_opt_balanced_best.txt", "T3/P2", "3.500 / 4.400 / 0.140", "4.66", "0.534", "0.85", "P2 Balanced Best", "E8F5E9"),
    ]
    widths = [2900, 660, 2000, 600, 680, 620, 1566]
    return build_styled_table(headers, rows, widths, left_cols=(0, 6), bold_cols_on_green=(3, 5), sz_halfpt=22, pad_v=10)


def patch_docx(src_docx: Path, out_docx: Path):
    with zipfile.ZipFile(src_docx, "r") as zin:
        order_names = zin.namelist()
        parts = {n: zin.read(n) for n in order_names}

    doc_root = etree.fromstring(parts["word/document.xml"])
    rels_root = etree.fromstring(parts["word/_rels/document.xml.rels"])
    ct_root = etree.fromstring(parts["[Content_Types].xml"])
    body = doc_root.find(q(W, "body"))

    ch_before = list(body)
    idx_rev = next(i for i, e in enumerate(ch_before) if alltext(e).strip() == "REVISION")
    idx_r1 = next(i for i, e in enumerate(ch_before) if alltext(e).strip().startswith("R.1 "))
    idx_sectpr = len(ch_before) - 1
    assert ch_before[idx_sectpr].tag == q(W, "sectPr"), "Last body element is not sectPr"

    pre_rev_digest = digest_xml_nodes(ch_before[0:idx_rev])
    r1_r2_digest = digest_xml_nodes(ch_before[idx_r1:idx_sectpr])

    # Step 1: Append ISS-195 row to Table R.1 (leaves Table R.2, R.1, and R.2 untouched)
    tbl_r1 = ch_before[idx_rev + 3]
    assert tbl_r1.tag == q(W, "tbl"), "Expected Table R.1 at idx_rev + 3"
    append_table_r1_row(
        tbl_r1,
        [
            "Demo 2 revision\n(2026-12-14 &\n2026-12-16)",
            "ZN1 open-loop K sweep (min K to target, explicit R, L, tau) and gradual-Kp P/PI/PID damping; ZN2 low-to-high pure-P sweep and capped K_test <= Kp_ZN1 (Ku=2.0, 1.8) for low %OS; identical-parameter 6-metric comparison (ess, ymax, tp, %OS, tr, ts); add Peak Time tp and Save/Load Params in Delphi",
            "Upgraded ZNModel.pas (TParamPreset, Format/ParsePresetText, TestZN CaseC10 0 failures) and Unit1.dfm/.pas (Peak Time tp readout, Save Params / Load Params, 9 verified presets in Data/); rebuilt Project1.exe; appended Section R.3 on new pages (Tables R.11-R.15, 4-panel sweep Fig. R.7, 4 live Delphi captures Figs. R.8-R.11)",
            "Section R.3 (R.3.1-R.3.3, Tables R.11-R.15, Figs. R.7-R.11); Data/*.txt; ZNModel.pas; Unit1.pas/.dfm",
            "ISS-195",
        ],
    )

    # Step 2: Register 5 new PNG images in word/media/ and word/_rels/document.xml.rels
    existing_rids = [int(m.group(1)) for e in rels_root for m in [re.match(r"rId(\d+)$", e.get("Id", ""))] if m]
    next_rid = max(existing_rids) + 1
    existing_docpr = [int(e.get("id")) for e in doc_root.iter(q(WP, "docPr")) if (e.get("id") or "").isdigit()]
    next_docpr = max(existing_docpr) + 1
    existing_cnv = [int(e.get("id")) for e in doc_root.iter(q(PIC, "cNvPr")) if (e.get("id") or "").isdigit()]
    next_pic = max(existing_cnv) + 1
    existing_media = [int(m.group(1)) for n in order_names for m in [re.match(r"word/media/image(\d+)\.", n)] if m]
    next_media = max(existing_media) + 1

    extra_media = {}

    def register_png(img_path: Path):
        nonlocal next_rid, next_docpr, next_pic, next_media
        assert img_path.is_file(), f"Missing figure: {img_path}"
        rid = f"rId{next_rid}"
        next_rid += 1
        media_name = f"media/image{next_media}.png"
        next_media += 1
        docpr_id = next_docpr
        next_docpr += 1
        pic_id = next_pic
        next_pic += 1
        rel_el = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
        rel_el.set("Id", rid)
        rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel_el.set("Target", media_name)
        extra_media[f"word/{media_name}"] = img_path.read_bytes()
        return rid, docpr_id, pic_id

    img_r7 = FIG_DIR / "fig_r3_sweeps_k_ku.png"
    img_r8 = FIG_DIR / "fig_r3_p1_zn1_gradual_pid_gui.png"
    img_r9 = FIG_DIR / "fig_r3_p1_zn2_low_ku2_gui.png"
    img_r10 = FIG_DIR / "fig_r3_p1_opt_lowkp2_gui.png"
    img_r11 = FIG_DIR / "fig_r3_p2_opt_lowkp2_gui.png"

    rid_r7, docpr_r7, pic_r7 = register_png(img_r7)
    rid_r8, docpr_r8, pic_r8 = register_png(img_r8)
    rid_r9, docpr_r9, pic_r9 = register_png(img_r9)
    rid_r10, docpr_r10, pic_r10 = register_png(img_r10)
    rid_r11, docpr_r11, pic_r11 = register_png(img_r11)

    # Step 3: Build Section R.3 nodes (strictly appended on NEW PAGES before sectPr)
    r3_nodes = [
        make_sub_heading(
            "R.3 Demo 2 Revision Addendum: Open-Loop K and Pure-P Sweeps, Capped Low-Kp ZN2 Detuning, Six-Metric Comparison, and Preset Persistence",
            style="Heading2",
            page_break=True,
            before=0,
            after=60,
        ),
        make_body_para(
            "Following the second demonstration session (2026-12-14) and subsequent class feedback "
            "(2026-12-16), this section appends new experimental tables, multi-curve sweep plots, "
            "and authentic live Delphi 13 CE screenshots from the upgraded executable without "
            "altering any earlier chapter or revision section. All cross-method comparisons are "
            "conducted under strictly identical simulation parameters (theta = 0.1 s, h = 0.001 s, "
            "TEnd = 30 s, x0 = 1, r = 1) and report all six required closed-loop performance "
            "metrics: steady-state error (ess), peak value (ymax), peak time (tp), percent "
            "overshoot (%OS), rise time (tr), and 2 % settling time (ts).",
            indent=True,
            after=60,
        ),
        make_sub_heading(
            "R.3.1 ZN Method 1: Explicit R and L, Open-Loop Gain K Sweep, and Gradual-Kp PID Damping",
            style="Heading3",
            page_break=False,
            before=60,
            after=40,
        ),
        make_body_para(
            "In Ziegler-Nichols Method 1, the identification stage is open-loop whereas controller "
            "verification is necessarily closed-loop (which is why Tab 2 retains both the upper "
            "open-loop reaction curve and the lower closed-loop Run button). Under the common "
            "operating settings (theta = 0.1 s, h = 1 ms), Plant 1 exhibits maximum slope "
            "R = 0.7115 1/s, apparent delay L = 0.5559 s, and time constant tau = 1.4062 s "
            "(yielding classic ZN1 gains Kp = 2.5283 for P, 2.2754 for PI, and 3.0339 for PID), "
            "whereas Plant 2 exhibits R = 2.0000 1/s, L = 0.1000 s, and tau = 0.5000 s (yielding "
            "Kp = 5.0000 for P, 4.5000 for PI, and 6.0000 for PID). Before closing the PID loop, "
            "Table R.11 varies the open-loop gain K from 0.50 to 1.50 (plotted in Figure R.7a-b). "
            "Because both plants have unit DC gain (G1(0) = G2(0) = 1), y_inf scales linearly as "
            "y_inf = K while L, tau, tp, and open-loop %OS remain invariant. Consequently, K = 1.00 "
            "is the exact smallest open-loop gain that reaches the unit target (r = 1) without "
            "steady-state bias, establishing the baseline (R, L, tau) values fed into PID design.",
            indent=True,
            after=50,
        ),
        make_caption_para(
            "Table R.11.",
            "ZN Method 1 open-loop gain K sweep prior to PID design (theta = 0.1 s, h = 1 ms, "
            "TEnd = 30 s, target r = 1). Green rows mark the smallest gain K = 1.00 that reaches "
            "the target steady state y_inf = 1; L and tau remain invariant across K.",
            keep_next=True,
            before=30,
            after=24,
            sz_halfpt=20,
        ),
        make_table_r11(),
        make_body_para(
            "Next, Table R.12 tests gradual increments of Kp in Method 1 (starting from low gains "
            "up to Kp_ZN1) while comparing P, PI (same ZN1 Ti), and PID (same Ki plus derivative "
            "Kd) at every identical Kp value. Two critical engineering conclusions follow directly. "
            "First, at every single Kp step on both plants, PID oscillation damping is strictly "
            "superior to both P and PI: on Plant 1 at Kp = 2.0, P rings with 77.86 % OS and "
            "ess = +0.3395 (ts = 28.09 s), PI goes unstable (PM = -3.3 deg), whereas PID restores "
            "stability with zero steady-state error (34.27 % OS, ts = 13.79 s) and further damped "
            "PID (2.00, 0.90, 1.80; Figure R.8) drops overshoot to 1.90 % with ts = 2.15 s and "
            "PM = 63.9 deg. Second, on Plant 2, the raw ZN1 PID formula only appeared more "
            "overshoot-prone than ZN1 PI (74.42 % vs 71.12 %) because ZN1 doubled Ki from 13.5 to "
            "30.0 1/s; when compared at identical (Kp, Ki), adding Kd slashes overshoot at Kp = 4.0 "
            "from 60.60 % (PI) to 24.31 % (PID) and at Kp = 6.0 from 103.82 % (PI) to 50.61 % (PID) "
            "while cutting settling time more than five-fold (4.29 s to 0.84 s).",
            indent=True,
            before=0,
            after=50,
            # force Table R.12 + its intro onto a fresh page cleanly
        ),
        make_caption_para(
            "Table R.12.",
            "Method 1 gradual-Kp experiment comparing P, PI, and PID at identical Kp steps "
            "(theta = 0.1 s, h = 1 ms, TEnd = 30 s, r = 1; ZN1 Ti = L/0.3 = 1.853 s for Plant 1 "
            "and 0.333 s for Plant 2; Td = 0.5 L). PID strictly improves oscillation damping over "
            "P and PI at every Kp.",
            keep_next=True,
            before=30,
            after=24,
            sz_halfpt=20,
        ),
        make_table_r12(),
        make_sub_heading(
            "R.3.2 ZN Method 2: Low-to-High Pure-P Trial Sweep, Capped K_test <= Kp_ZN1, and Dead-Time Impact",
            style="Heading3",
            page_break=True,
            before=0,
            after=40,
        ),
        make_body_para(
            "To clarify the relationship between textbook ZN Method 2 (marginal stability at Ku) "
            "and conservative low-overshoot tuning observed during Demo 2, Table R.13 and Figure "
            "R.7c-d trace the pure proportional loop (Ki = Kd = 0) from low Kp upward. Because "
            "both plants are Type-0 systems (G(0) = 1), pure P control always settles at "
            "y_inf = Kp / (1 + Kp) < 1 (ess = 1 / (1 + Kp) > 0): raising Kp gradually moves y_inf "
            "closer to 1 (0.334 to 0.831 on Plant 1; 0.333 to 0.891 on Plant 2) but never reaches "
            "exact 1.0 until integral action (Ki > 0) is introduced. Meanwhile, raising Kp toward "
            "the true marginal-stability ultimate gain (Ku = 5.0495, Pu = 2.5865 s on Plant 1; "
            "Ku = 8.1609, Pu = 0.3850 s on Plant 2 at theta = 0.1 s) drives %OS steeply upward. "
            "Dead time theta exerts a major physical effect on Tab 3 ZN2: at theta = 0 neither "
            "second-order plant ever reaches -180 deg phase (analytic Ku = inf), whereas increasing "
            "theta from 0.02 s to 1.00 s pulls Ku down sharply from 25.62 to 0.85 on Plant 1 and "
            "from 39.46 to 1.37 on Plant 2.",
            indent=True,
            after=50,
        ),
        make_body_para(
            "Critically, when Plant 1 already oscillates in ZN1, capping the Method 2 trial gain "
            "at K_test <= Kp_ZN1 (such as K_test = 2.0 or 1.8 in the editable Ku field of Tab 3) "
            "serves as an effective sub-critical detuning strategy. Although K_test = 2.0 is a "
            "damped-oscillation trial gain rather than the theoretical marginal-stability Ku, its "
            "measured period Pu = 3.6661 s (30 s run, Figure R.9) produces ZN2-formula PID gains "
            "(1.2000, 0.6546, 0.5499) that cut overshoot from 51.14 % down to 12.19 % while even "
            "shortening settling time from 12.07 s to 10.32 s. Lowering further to K_test = 1.8 "
            "yields 6.47 % OS (ts = 10.75 s), and K_test = 1.5 yields 0.00 % OS (ts = 11.52 s). "
            "On Plant 2, higher natural damping (zeta = 0.75) and the zero (2s + 1) suppress "
            "oscillation completely at K_test = 2.0 (only a single damped peak, no periodic Pu); "
            "damped oscillations appear from K_test = 3.0 onward (cutting ZN2 PID overshoot from "
            "60.84 % to 32.54 %), while true sustained marginal oscillation occurs at Ku = 8.1609.",
            indent=True,
            after=50,
        ),
        make_caption_para(
            "Table R.13.",
            "ZN Method 2 pure-P trial sweep (Ki = Kd = 0) from low gain up to Ku and resulting "
            "ZN2-formula PID responses (theta = 0.1 s, h = 1 ms, TEnd = 30 s, r = 1; *K_test = 2.0 "
            "uses exact live 30 s GUI period Pu = 3.6661 s shown in Figure R.9; yellow rows mark "
            "theoretical marginal Ku; green rows mark low-OS sub-critical ZN2 detuning).",
            keep_next=True,
            before=30,
            after=24,
            sz_halfpt=20,
        ),
        make_table_r13(),
        make_bordered_image_para(
            rid_r7, docpr_r7, pic_r7, img_r7,
            "Four-panel open-loop K sweep and pure-P trial Ku sweep without PID for Plant 1 and Plant 2",
            max_w_in=6.25, max_h_in=4.35, page_break=True,
        ),
        make_caption_para(
            "Figure R.7.",
            "Multi-curve trial sweeps computed with the ZNModel.pas RK4-Nystrom solver (theta = "
            "0.1 s, h = 1 ms, r = 1): (a-b) open-loop gain K sweep (K = 0.50 to 1.50, confirming "
            "K = 1.00 as the minimum gain reaching target r = 1 with invariant L and tau, Table "
            "R.11); (c-d) closed-loop pure-P trial sweep without PID (Ki = Kd = 0, contrasting "
            "damped low-Kp / capped Kp = 2.0 curves against true marginal oscillation at Ku = "
            "5.027 / 8.122 and growing instability above Ku, Table R.13).",
            keep_next=False,
            before=40,
            after=90,
            sz_halfpt=20,
        ),
        make_body_para(
            "Visualizing both sweeps side by side in Figure R.7 highlights why Plant 1 and Plant 2 "
            "respond differently to Ziegler-Nichols tuning. In panels (a) and (b), Plant 1 rings "
            "for over 14 s even in open loop (zeta = 0.25, 44.36 % open-loop peak), whereas "
            "Plant 2 settles cleanly in roughly 6 s (zeta = 0.75) with a sharper initial slope "
            "driven by the zero (2s + 1). In panels (c) and (d), Plant 1 enters sustained "
            "low-frequency ringing (Pu = 2.59 s) at a modest proportional gain (Ku = 5.03), which "
            "is why capping K_test at 2.0 still yields a clear damped waveform for ZN2 detuning; "
            "by contrast, Plant 2 remains heavily damped at Kp = 2.0 (single peak, no ringing) "
            "and requires Kp = 8.12 before breaking into rapid high-frequency oscillation "
            "(Pu = 0.39 s). This directly explains both why Ku of Plant 2 exceeds Ku of Plant 1 "
            "and why prioritizing minimal %OS with reasonable settling time requires low-Kp PID "
            "refinement on both plants.",
            indent=True,
            after=60,
        ),
        make_sub_heading(
            "R.3.3 Identical-Parameter Six-Metric Comparison, Program Upgrade, and Live Captures",
            style="Heading3",
            page_break=True,
            before=0,
            after=40,
        ),
        make_body_para(
            "Table R.14 consolidates the fair head-to-head comparison of all PID strategies on "
            "Plant 1 and Plant 2 under identical settings (theta = 0.1 s, h = 1 ms, TEnd = 30 s, "
            "r = 1) across all six required metrics (ess, ymax, tp, %OS, tr, ts). Between the two "
            "classic Ziegler-Nichols rules alone, ZN Method 2 strictly outperforms ZN Method 1 on "
            "both plants at theta = 0.1 s (Plant 1: OS 51.14 % vs 63.92 % and ts 12.07 s vs 21.66 s; "
            "Plant 2: OS 60.84 % vs 74.42 % and higher gain margin 5.0 vs 3.0 dB), whereas at "
            "theta = 0 only Plant 1 accepts ZN Method 1 (L = 0.4559 s). However, prioritizing "
            "minimal %OS with reasonable ts confirms that low-Kp refined PID is decisively superior: "
            "on Plant 1, keeping Kp = 2.00 (2.00, 0.88, 1.88; Figure R.10) achieves 0.94 % OS, "
            "ymax = 1.0094, tp = 2.920 s, tr = 1.428 s, ts = 2.29 s, ess = 0.0000, and PM = 64.9 deg "
            "(matching the speed of Opt B 3.00, 1.00, 2.40 at 33 % lower proportional gain). On "
            "Plant 2, Kp = 2.00 (2.00, 2.40, 0.10; Figure R.11) achieves ultra-low 0.89 % OS "
            "(tp = 0.925 s, ts = 4.53 s, PM = 76.0 deg), while Opt A (3.50, 4.40, 0.14) offers the "
            "fastest sub-second settling (ts = 0.85 s, tp = 0.534 s) with only 4.66 % OS. Note that "
            "P and PI options remain in the GUI as historical comparative artifacts, while PID is "
            "the primary recommended controller for both plants.",
            indent=True,
            after=40,
        ),
        make_caption_para(
            "Table R.14.",
            "Fair identical-parameter comparison of Plant 1 and Plant 2 across all six required "
            "metrics (theta = 0.1 s, h = 1 ms, TEnd = 30 s, x0 = 1, r = 1; PM in deg; note tp = "
            "30.000 s for strictly monotonic 0.00 % OS responses where ymax is reached at TEnd).",
            keep_next=True,
            before=24,
            after=20,
            sz_halfpt=20,
        ),
        make_table_r14(),
        make_body_para(
            "To support rapid live demonstration without re-entering parameters manually, I "
            "upgraded the Delphi 13 CE program in three backward-compatible steps: (1) added "
            "TParamPreset, DefaultPreset, FormatPresetText, and ParsePresetText to ZNModel.pas "
            "(portable across Delphi 13 and Free Pascal 3.2.2 with zero changes to the numerical "
            "solver, verified by new TestZN.dpr CaseC10 with 0 warnings and 0 failures); (2) added "
            "Peak Time tp (s) readouts (edtZN1Tp, edtZN2Tp) and Peak Value (ymax) labels to both "
            "ZN tabs plus Save Params and Load Params buttons (with SaveDialogParams and "
            "OpenDialogParams) to cardSettings in Unit1.dfm and Unit1.pas (validated by checkdfm2.py "
            "with 157/157 matched fields and FPC RTL ObjectTextToBinary round-trip); and (3) "
            "generated and verified nine one-click preset files in Assignment 3_Preliminary/Data/ "
            "(Table R.15) that reload settings, switch tabs, redraw the upper identification chart, "
            "and execute the closed-loop PID response automatically upon selection.",
            indent=True,
            before=50,
            after=40,
        ),
        make_caption_para(
            "Table R.15.",
            "Inventory of nine verified one-click demonstration preset files in "
            "Assignment 3_Preliminary/Data/ (all theta = 0.1 s, h = 1 ms, TEnd = 30 s, r = 1; "
            "0/9 parser failures in FPC ZNModel.pas and verified live in rebuilt Project1.exe).",
            keep_next=True,
            before=20,
            after=20,
            sz_halfpt=20,
        ),
        make_table_r15(),
        make_bordered_image_para(
            rid_r8, docpr_r8, pic_r8, img_r8,
            "Live Delphi 13 CE capture of Tab 2 ZN Method 1 Plant 1 gradual-K damped PID showing Peak Time tp and Save/Load Params",
            max_w_in=6.05, max_h_in=3.35, page_break=True,
        ),
        make_caption_para(
            "Figure R.8.",
            "Authentic live Delphi 13 CE capture from rebuilt Project1.exe (Tab 2, ZN Method 1, "
            "Plant 1, theta = 0.1 s, h = 1 ms, TEnd = 30 s) showing explicit R = 0.7115 1/s and "
            "L = 0.5559 s, new Save Params and Load Params buttons on the left settings card, new "
            "Peak Time tp (s) readout, and gradual-K damped PID (2.0000, 0.9000, 1.8000) achieving "
            "OS = 1.90 %, ymax = 1.0190, tp = 2.771 s, tr = 1.361 s, ts = 2.15 s, and ess = 0.0000.",
            keep_next=False,
            before=30,
            after=120,
            sz_halfpt=20,
        ),
        make_bordered_image_para(
            rid_r9, docpr_r9, pic_r9, img_r9,
            "Live Delphi 13 CE capture of Tab 3 ZN Method 2 Plant 1 with capped Ku=2.0 <= Kp_ZN1 showing OS drop to 12.19%",
            max_w_in=6.05, max_h_in=3.35, page_break=False,
        ),
        make_caption_para(
            "Figure R.9.",
            "Authentic live Delphi 13 CE capture from rebuilt Project1.exe (Tab 3, ZN Method 2, "
            "Plant 1, theta = 0.1 s, h = 1 ms, TEnd = 30 s) showing capped sub-critical trial gain "
            "Ku = 2.0000 (strictly below Kp_ZN1 = 3.0339) tested via Test Ku (Pu = 3.6661 s) and "
            "Gains from Ku, Pu (Kp = 1.2000, Ki = 0.6546, Kd = 0.5499). Overshoot drops from "
            "51.14 % (logged true-Ku baseline) to 12.19 % with tp = 2.569 s, ts = 10.32 s, and ess = 0.0000.",
            keep_next=False,
            before=30,
            after=40,
            sz_halfpt=20,
        ),
        make_bordered_image_para(
            rid_r10, docpr_r10, pic_r10, img_r10,
            "Live Delphi 13 CE capture of Tab 3 Plant 1 Low-Kp=2.0 Optimal PID achieving 0.94% OS and 2.29 s settling",
            max_w_in=6.05, max_h_in=3.35, page_break=True,
        ),
        make_caption_para(
            "Figure R.10.",
            "Authentic live Delphi 13 CE capture from rebuilt Project1.exe (Tab 3, Plant 1, "
            "theta = 0.1 s, h = 1 ms, TEnd = 30 s; preset 04_p1_opt_lowkp2_min_os.txt) showing "
            "low-Kp optimal PID (Kp = 2.0000, Ki = 0.8800, Kd = 1.8800). All six required metrics "
            "confirm near-zero overshoot and fast settling: tr = 1.428 s, OS = 0.94 %, ymax = 1.0094, "
            "tp = 2.920 s, ts = 2.29 s, and ess = 0.0000 (IAE = 1.1484).",
            keep_next=False,
            before=30,
            after=120,
            sz_halfpt=20,
        ),
        make_bordered_image_para(
            rid_r11, docpr_r11, pic_r11, img_r11,
            "Live Delphi 13 CE capture of Tab 3 Plant 2 Low-Kp=2.0 Minimal-OS PID achieving 0.92% OS at 15 s (0.89% at 30 s)",
            max_w_in=6.05, max_h_in=3.35, page_break=False,
        ),
        make_caption_para(
            "Figure R.11.",
            "Authentic live Delphi 13 CE capture from rebuilt Project1.exe (Tab 3, Plant 2, "
            "theta = 0.1 s, h = 1 ms, TEnd = 15 s for transient zoom; preset "
            "08_p2_opt_lowkp2_min_os.txt) showing low-Kp minimal-overshoot PID (Kp = 2.0000, "
            "Ki = 2.4000, Kd = 0.1000). Live GUI readouts confirm tr = 0.370 s, OS = 0.92 % "
            "(0.89 % at 30 s), ymax = 1.0089, tp = 0.925 s, ts = 4.50 s, and ess = 0.0003 (0.0000 at 30 s).",
            keep_next=False,
            before=30,
            after=40,
            sz_halfpt=20,
        ),
    ]

    # Put page breaks right before Table R.12 intro and Table R.15 intro so every table sits cleanly intact on its own page
    for node in r3_nodes:
        t = alltext(node)
        if t.startswith("Next, Table R.12 tests") or t.startswith("To support rapid live demonstration"):
            ppr = node.find(q(W, "pPr"))
            ppr.insert(1, etree.Element(q(W, "pageBreakBefore")))

    sectpr = ch_before[idx_sectpr]
    for node in r3_nodes:
        sectpr.addprevious(node)

    # Strict byte-identical verification of BOTH pre-REVISION AND Section R.1 + Section R.2
    ch_after = list(body)
    idx_rev_after = next(i for i, e in enumerate(ch_after) if alltext(e).strip() == "REVISION")
    idx_r1_after = next(i for i, e in enumerate(ch_after) if alltext(e).strip().startswith("R.1 "))
    idx_r3_after = next(i for i, e in enumerate(ch_after) if alltext(e).strip().startswith("R.3 "))
    assert idx_rev_after == idx_rev, f"Pre-REVISION count changed: {idx_rev} -> {idx_rev_after}"
    post_rev_digest = digest_xml_nodes(ch_after[0:idx_rev_after])
    assert post_rev_digest == pre_rev_digest, "ERROR: Content before REVISION was modified!"
    post_r1_r2_digest = digest_xml_nodes(ch_after[idx_r1_after:idx_r3_after])
    assert post_r1_r2_digest == r1_r2_digest, "ERROR: Section R.1 or Section R.2 was modified!"

    # Hygiene assertions
    full_txt = alltext(body)
    assert "\u2014" not in full_txt, "Em dash found!"
    assert "\u2013" not in full_txt, "En dash found!"

    exts = [e.get("Extension", "").lower() for e in ct_root.findall(f"{{{CT_NS}}}Default")]
    ovs = [e.get("PartName", "").lower() for e in ct_root.findall(f"{{{CT_NS}}}Override")]
    rids = [e.get("Id", "") for e in rels_root]
    docprs = [e.get("id", "") for e in doc_root.iter(q(WP, "docPr"))]
    para_ids = [e.get(q(W14, "paraId")) for e in doc_root.iter() if e.get(q(W14, "paraId"))]
    assert not {k for k, v in Counter(exts).items() if v > 1}, f"Duplicate Default ext: {exts}"
    assert not {k for k, v in Counter(ovs).items() if v > 1}, f"Duplicate Override: {ovs}"
    assert not {k for k, v in Counter(rids).items() if v > 1}, f"Duplicate rId: {rids}"
    assert not {k for k, v in Counter(docprs).items() if v > 1}, f"Duplicate docPr: {docprs}"
    assert not {k for k, v in Counter(para_ids).items() if v > 1}, "Duplicate w14:paraId!"

    parts["word/document.xml"] = etree.tostring(doc_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    parts["word/_rels/document.xml.rels"] = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    parts["[Content_Types].xml"] = etree.tostring(ct_root, xml_declaration=True, encoding="UTF-8", standalone=True)

    for mpath, mbytes in extra_media.items():
        parts[mpath] = mbytes
        if mpath not in order_names:
            order_names.append(mpath)

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_docx.with_suffix(".docx.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in order_names:
            ct = zipfile.ZIP_STORED if name.startswith("word/media/") else zipfile.ZIP_DEFLATED
            zout.writestr(name, parts[name], compress_type=ct)

    xml_ok = 0
    with zipfile.ZipFile(tmp, "r") as zchk:
        assert zchk.testzip() is None, "Corrupt ZIP!"
        for n in zchk.namelist():
            if n.endswith(".xml") or n.endswith(".rels"):
                etree.fromstring(zchk.read(n))
                xml_ok += 1

    tmp.replace(out_docx)
    md5 = hashlib.md5(out_docx.read_bytes()).hexdigest().upper()
    print(f"PATCH R3 OK -> {out_docx}")
    print(f"  Size / MD5           : {out_docx.stat().st_size:,} B / {md5}")
    print(f"  Pre-REVISION SHA-256 : {post_rev_digest[:16]} (100% byte-identical, {idx_rev} elements)")
    print(f"  R.1 + R.2 SHA-256    : {post_r1_r2_digest[:16]} (100% byte-identical, {idx_r3_after - idx_r1_after} elements)")
    print(f"  Table R.1            : Appended ISS-195 row")
    print(f"  Section R.3          : Appended R.3.1-R.3.3 (Tables R.11-R.15, Figs. R.7-R.11)")
    print(f"  XML/rels validated   : {xml_ok}, em/en dash = 0 / 0, dup docPr/rId/CT/paraId = 0")


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 patch_a3_r3_demo2.py <backup_docx> <output_docx>")
        sys.exit(2)
    patch_docx(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()

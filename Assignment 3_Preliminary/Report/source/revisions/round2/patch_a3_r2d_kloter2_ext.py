"""In-place round-2d patcher for Assignment 3 master Word report (ISS-148).

Extends ONLY the REVISION section (Section R.2) at the end of the master DOCX while
preserving every XML element before the REVISION heading byte-for-byte (verified via
per-element SHA-256) and leaving Section R.1, Table R.2, Subsections R.2.1-R.2.3,
Table R.3, and Figures R.1-R.4 completely untouched:
  - Appends tracking row ISS-148 to Table R.1 (inheriting default row style).
  - Appends Subsection R.2.4 (Ku and Pu acquisition via Kp adaptation + Table R.4).
  - Appends Subsection R.2.5 (four dedicated per-plant, per-method tables:
      Table R.5 Plant 1 ZN Method 1 response,
      Table R.6 Plant 1 ZN Method 2 response,
      Table R.7 Plant 2 ZN Method 2 response,
      Table R.8 Plant 2 ZN Method 1 gains and response).
  - Appends Subsection R.2.6 on the final page (overall verdict on the best plant
    across both ZN methods and a concise synthesis of technical limitations).

Usage:
  python3 patch_a3_r2d_kloter2_ext.py <backup_docx> <output_docx>
"""

from collections import Counter
from pathlib import Path
import copy
import hashlib
import sys
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/wordprocessingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

TEXT_WIDTH = 9026  # A4 11906 - 2 * 1440 twips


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


def make_sub_heading(text, style="Heading3", page_break=False, before=120, after=60):
    pb = "<w:pageBreakBefore/>" if page_break else ""
    sz = 28 if style == "Heading2" else 24
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="{style}"/>{pb}<w:keepNext/>'
        f'<w:spacing w:before="{before}" w:after="{after}"/></w:pPr>'
        f'{make_run_xml(text, sz_halfpt=sz, bold=True)}'
        f'</w:p>'
    )


def make_caption_para(label, body_text, keep_next=True, before=80, after=40, sz_halfpt=20, page_break=False):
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


def make_std_table(headers, rows, widths, left_cols=None, sz_halfpt=22, pad_v=22, pad_h=40):
    """Build a crisp fixed-width table in explicit 11 pt Times New Roman (w:sz=22)."""
    assert sum(widths) == TEXT_WIDTH, f"Width mismatch: {sum(widths)} != {TEXT_WIDTH}"
    left_cols = set(left_cols or [])
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def build_row(cells, is_hdr=False, fill=None, bold_idxs=()):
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
            jc = "left" if (not is_hdr and idx in left_cols) else "center"
            kn = "<w:keepNext/>" if is_hdr else ""
            is_bold = is_hdr or (idx in bold_idxs)
            run = make_run_xml(txt, sz_halfpt=sz_halfpt, bold=is_bold)
            tcs.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}'
                f'<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/>{kn}'
                f'<w:spacing w:before="{pad_v}" w:after="{pad_v}" w:line="240" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc}"/></w:pPr>{run}</w:p></w:tc>'
            )
        return f'<w:tr><w:trPr>{cnf}<w:cantSplit/>{hdr_tag}</w:trPr>{"".join(tcs)}</w:tr>'

    trs = [build_row(headers, is_hdr=True)]
    for r in rows:
        cells = r[:-2]
        fill = r[-2]
        bold_idxs = r[-1]
        trs.append(build_row(cells, is_hdr=False, fill=fill, bold_idxs=bold_idxs))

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
        f'<w:top w:w="{max(10, pad_v - 4)}" w:type="dxa"/><w:left w:w="{pad_h}" w:type="dxa"/>'
        f'<w:bottom w:w="{max(10, pad_v - 4)}" w:type="dxa"/><w:right w:w="{pad_h}" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        f'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def make_table_r4():
    """Table R.4: Kp adaptation progression to acquire Ku and Pu, then stabilize via ZN2 PID."""
    headers = [
        "Plant",
        "Trial Kp\n(Ki=Kd=0)",
        "Q3 p2p",
        "Q4 p2p",
        "Q4/Q3",
        "Pu (s)",
        "Observed Behavior and Role",
    ]
    rows = [
        ("P1", "1.0000", "0.0146", "0.0019", "0.130", "4.778*", "Damped toward yss=0.500; increase Kp", None, ()),
        ("P1", "2.5000", "0.1051", "0.0299", "0.285", "3.370*", "Underdamped toward 0.714; increase Kp", None, ()),
        ("P1", "4.2729", "0.7436", "0.5229", "0.703", "2.767*", "0.85 Ku,sim: slow decay; lower bracket", None, ()),
        ("P1", "5.0270", "1.6737", "1.6754", "1.001", "2.5915", "Sustained oscillation (Ku,sim, Pu,sim)", "E8F5E9", (1, 5, 6)),
        ("P1", "5.0495", "1.7287", "1.7475", "1.011", "2.5865", "Analytic Ku, Pu (-180 deg crossover)", "EEF5FA", (1, 5)),
        ("P1", "5.5297", "3.4446", "4.3872", "1.274", "2.493*", "1.10 Ku,sim: growing; upper bracket", "FCE8E6", ()),
        ("P1", "ZN2 PID", "0.0000", "0.0000", "0.000", "-", "Kp=3.030, Ki=2.343, Kd=0.980; ts=12.07 s", "E8F5E9", (1, 6)),
        ("P2", "2.0000", "0.0000", "0.0000", "0.002", "-", "Fast decay to yss=0.667; increase Kp", None, ()),
        ("P2", "4.0000", "0.0000", "0.0000", "0.004", "-", "Fast decay to yss=0.800; increase Kp", None, ()),
        ("P2", "7.3096", "0.0000", "0.0000", "0.004", "-", "0.90 Ku,sim: decays to 0.880; lower bracket", None, ()),
        ("P2", "8.1218", "2.0390", "2.0410", "1.001", "0.3868", "Sustained oscillation (Ku,sim, Pu,sim)", "E8F5E9", (1, 5, 6)),
        ("P2", "8.1609", "5.6514", "7.9222", "1.402", "0.3850", "Analytic Ku, Pu (-180 deg crossover)", "EEF5FA", (1, 5)),
        ("P2", "8.5278", "327.45", "1933.8", "5.906", "0.382*", "1.05 Ku,sim: diverges; upper bracket", "FCE8E6", ()),
        ("P2", "ZN2 PID", "0.0000", "0.0000", "0.000", "-", "Kp=4.897, Ki=25.439, Kd=0.236; ts=1.01 s", "E8F5E9", (1, 6)),
    ]
    widths = [580, 1220, 780, 780, 760, 820, 4086]
    return make_std_table(headers, rows, widths, left_cols=[6], sz_halfpt=22, pad_v=12, pad_h=30)


def make_table_r5():
    """Table R.5: Plant 1, ZN Method 1 closed-loop response (theta=0 and theta=0.1 s)."""
    headers = [
        "theta",
        "Ctrl",
        "Kp / Ki / Kd",
        "tr (s)",
        "OS (%)",
        "ts (s)",
        "ess",
        "IAE",
        "Pk",
        "PM (deg)",
        "Status",
    ]
    rows = [
        ("0 s", "P", "3.083 / 0 / 0", "0.557", "67.65", "15.75", "0.2448", "7.810", "5", "18.7", "Stable, P offset", None, ()),
        ("0 s", "PI", "2.774 / 1.826 / 0", "0.442*", "192.0*", ">30*", "0.4151*", "13.068", "9", "0.6", "Near marginal", "FFF4CC", ()),
        ("0 s", "PID", "3.699 / 4.057 / 0.843", "0.575", "61.11", "18.52", "0.0000*", "2.848", "6", "15.1", "Stable (best at 0)", "E8F5E9", (1, 10)),
        ("0.1 s", "P", "2.528 / 0 / 0", "0.581", "78.79", "30.80*", "0.2834*", "9.172", "8", "10.7", "Slow decay, offset", None, ()),
        ("0.1 s", "PI", "2.275 / 1.228 / 0", "N/A", "grows", "N/A", "N/A", "34.817", "0", "-4.9", "Unstable", "FCE8E6", (10,)),
        ("0.1 s", "PID", "3.034 / 2.729 / 0.843", "0.606", "63.91", "21.66", "0.0041*", "3.460", "7", "12.8", "Stable, 7 peaks", "E8F5E9", (1, 10)),
    ]
    widths = [640, 560, 1780, 700, 740, 700, 780, 720, 420, 740, 1246]
    return make_std_table(headers, rows, widths, left_cols=[10], sz_halfpt=22, pad_v=18, pad_h=28)


def make_table_r6():
    """Table R.6: Plant 1, ZN Method 2 closed-loop response (theta=0 and theta=0.1 s)."""
    headers = [
        "theta",
        "Ctrl",
        "Kp / Ki / Kd",
        "tr (s)",
        "OS (%)",
        "ts (s)",
        "ess",
        "IAE",
        "Pk",
        "PM (deg)",
        "Status",
    ]
    rows = [
        ("0 s", "All", "No finite Ku", "N/A", "N/A", "N/A", "N/A", "N/A", "-", "N/A", "N/A (Ku ~ 1/h)", "FCE8E6", (10,)),
        ("0.1 s", "P", "2.525 / 0 / 0", "0.581", "78.71", "30.81*", "0.2837*", "9.178", "8", "10.8", "Slow decay, offset", None, ()),
        ("0.1 s", "PI", "2.272 / 1.054 / 0", "N/A", "grows", "N/A", "N/A", "21.667", "0", "-2.5", "Unstable", "FCE8E6", (10,)),
        ("0.1 s", "PID", "3.030 / 2.343 / 0.980", "0.642", "51.14", "12.07", "0.0000", "2.121", "4", "21.5", "Best P1 classic ZN", "E8F5E9", (1, 10)),
    ]
    widths = [640, 560, 1780, 700, 740, 700, 780, 720, 420, 740, 1246]
    return make_std_table(headers, rows, widths, left_cols=[10], sz_halfpt=22, pad_v=18, pad_h=28)


def make_table_r7():
    """Table R.7: Plant 2, ZN Method 2 closed-loop response (theta=0 and theta=0.1 s)."""
    headers = [
        "theta",
        "Ctrl",
        "Kp / Ki / Kd",
        "tr (s)",
        "OS (%)",
        "ts (s)",
        "ess",
        "IAE",
        "Pk",
        "PM / GM",
        "Status",
    ]
    rows = [
        ("0 s", "All", "No finite Ku", "N/A", "N/A", "N/A", "N/A", "N/A", "-", "N/A", "N/A (phase>-90)", "FCE8E6", (10,)),
        ("0.1 s", "P", "4.080 / 0 / 0", "0.083", "45.60", "3.19", "0.1968", "5.879", "3", "50.3 / 6.0", "Stable, P offset", None, ()),
        ("0.1 s", "PI", "3.672 / 11.448 / 0", "0.097", "55.75", "1.40", "0.0000", "0.342", "2", "30.5 / 5.6", "Stable, 2 peaks", None, ()),
        ("0.1 s", "PID", "4.897 / 25.439 / 0.236", "0.069", "60.84", "1.01", "0.0000", "0.320", "1", "36.4 / 5.0", "Best overall ZN", "E8F5E9", (1, 10)),
    ]
    widths = [620, 540, 1840, 680, 720, 640, 760, 680, 380, 920, 1246]
    return make_std_table(headers, rows, widths, left_cols=[10], sz_halfpt=22, pad_v=18, pad_h=28)


def make_table_r8():
    """Table R.8: Plant 2, ZN Method 1 gains and closed-loop response (theta=0 and 0.1 s)."""
    headers = [
        "theta",
        "Ctrl",
        "ZN1 Rule\n(R=2, L=0.1)",
        "Kp",
        "Ki",
        "Kd",
        "tr (s)",
        "OS (%)",
        "ts (s)",
        "ess",
        "GM (dB)",
    ]
    rows = [
        ("0 s", "All", "L = 0 (no S-curve)", "inf", "inf", "0.300", "N/A", "N/A", "N/A", "N/A", "N/A", "FCE8E6", (2, 3, 4)),
        ("0.1 s", "P", "1 / (R L)", "5.000", "0.000", "0.000", "0.070", "61.78", "2.87", "0.1667", "4.26", None, ()),
        ("0.1 s", "PI", "0.9/(RL), 0.27/(RL^2)", "4.500", "13.500", "0.000", "0.081", "71.12", "1.74", "0.0000", "3.86", None, ()),
        ("0.1 s", "PID", "1.2/(RL), 0.6/(RL^2), 0.6/R", "6.000", "30.000", "0.300", "0.058", "74.42", "0.98", "0.0000", "3.04", "FFF4CC", (1, 3, 4, 5)),
    ]
    widths = [640, 560, 1980, 740, 800, 720, 680, 740, 640, 760, 766]
    return make_std_table(headers, rows, widths, left_cols=[2], sz_halfpt=22, pad_v=18, pad_h=28)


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

    # ---- Step 1: Append ISS-148 tracking row to Table R.1
    cap_r1 = next(e for e in body if e.tag == q(W, "p") and alltext(e).strip().startswith("Table R.1."))
    tbl_r1 = cap_r1.getnext()
    assert tbl_r1 is not None and tbl_r1.tag == q(W, "tbl")

    if "ISS-148" not in alltext(tbl_r1):
        r_tpl = copy.deepcopy(tbl_r1.findall(q(W, "tr"))[-1])
        tcs = r_tpl.findall(q(W, "tc"))
        row_texts = [
            "Batch 2 demo\nextension\n(2026-12-10)",
            "Add explicit Ku and Pu acquisition procedure via P-only Kp adaptation (with stability transition table), four dedicated per-plant per-method tables (Plant 1 ZN1, Plant 1 ZN2, Plant 2 ZN2, and Plant 2 ZN1 gains), and a final-page conclusion stating the best plant across both ZN methods plus encountered limitations.",
            "Appended Subsections R.2.4 to R.2.6 inside REVISION only: Kp adaptation table (Table R.4), dedicated response and gain breakdown tables (Tables R.5 to R.8, explicit 11 pt Times New Roman), and final-page verdict and limitations (Subsection R.2.6). Updated Demo Handout PDF; Chapters I to III, References, Section R.1, and Subsections R.2.1 to R.2.3 kept untouched.",
            "REVISION only: Table R.1, Subsections R.2.4 to R.2.6 (Tables R.4 to R.8); Demo Handout PDF",
            "ISS-148",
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

    # ---- Step 2: Build Subsections R.2.4, R.2.5, and R.2.6
    r2_ext_nodes = [
        make_sub_heading(
            "R.2.4 Acquisition of Ku and Pu via Proportional-Gain (Kp) Adaptation to Stability",
            style="Heading3",
            page_break=True,
            before=0,
            after=40,
        ),
        make_body_para(
            "In Ziegler-Nichols Method 2, the ultimate gain Ku and ultimate period Pu (Tu) are never "
            "obtained by adjusting Kp, Ki, and Kd together. Instead, integral and derivative actions "
            "are disabled (Ki = 0, Kd = 0) so the plant runs in a pure proportional loop "
            "u(t) = Kp [r(t) - y(t)] at theta = 0.1 s and h = 0.001 s. Starting from low Kp where "
            "the response decays to yss = Kp / (1 + Kp), Kp is raised while comparing peak-to-peak "
            "amplitude in the fourth quarter Q4 (t in [30, 40] s) against Q3 (t in [20, 30] s): "
            "Q4 / Q3 < 1 is damped (Kp < Ku), Q4 / Q3 > 1 grows (Kp > Ku). Forty-step logarithmic "
            "bisection in ZNMethod2 (PLoopGrows) locks onto the unique sustained-oscillation boundary "
            "Ku,sim (Q4 / Q3 = 1.001), matching the exact -180 deg phase-crossover Ku = 1 / |G(j wu)| "
            "within 0.5 %, while SimulatePLoop extracts Pu from consecutive upward crossings. "
            "Substituting this single (Ku, Pu) into ZN2 PID (Kp = 0.6 Ku, Ki = 1.2 Ku / Pu, "
            "Kd = 0.075 Ku Pu) lowers Kp to 60 % of Ku and adds derivative lead, stabilizing the "
            "closed loop with zero steady-state error (Table R.4).",
            indent=True,
            after=40,
        ),
        make_caption_para(
            "Table R.4.",
            "Step-by-step Kp adaptation in the pure proportional loop (Ki = 0, Kd = 0, theta = 0.1 s, "
            "h = 1 ms, TEnd = 40 s) bracketing the single (Ku, Pu) pair and transitioning to stable "
            "ZN2 PID (*damped or growing trial period; P2 analytic row grows slightly due to 0.5 ms ZOH lag).",
            keep_next=True,
            before=24,
            after=28,
            sz_halfpt=20,
        ),
        make_table_r4(),
        make_sub_heading(
            "R.2.5 Dedicated Response and Gain Breakdown Tables (Plant 1 and Plant 2)",
            style="Heading3",
            page_break=True,
            before=0,
            after=60,
        ),
        make_body_para(
            "To make every per-plant and per-method outcome directly auditable during evaluation, "
            "Tables R.5 through R.8 separate the closed-loop performance of Plant 1 under ZN Method 1 "
            "(Table R.5), Plant 1 under ZN Method 2 (Table R.6), Plant 2 under ZN Method 2 "
            "(Table R.7), and the explicit ZN Method 1 gain derivation and closed-loop behavior of "
            "Plant 2 (Table R.8) at both theta = 0 and theta = 0.1 s (h = 1 ms, r = 1, TEnd = 30 s).",
            indent=True,
            after=60,
        ),
        make_caption_para(
            "Table R.5.",
            "Plant 1 closed-loop response under ZN Method 1 (theta = 0: R = 0.7115 1/s, L = 0.4559 s; "
            "theta = 0.1 s: L = 0.5559 s; *P1 theta=0 PI is barely Hurwitz-stable with Re(s) = -0.0077 "
            "and unsettled at 30 s; P1 theta=0.1 s P settles at 30.80 s in a 120 s run; PID ess "
            "converges to 0.0000 asymptotically).",
            keep_next=True,
            before=40,
            after=30,
            sz_halfpt=20,
        ),
        make_table_r5(),
        make_caption_para(
            "Table R.6.",
            "Plant 1 closed-loop response under ZN Method 2 (theta = 0 has no finite continuous Ku; "
            "theta = 0.1 s uses the single physical pair Ku = 5.0495, Pu = 2.5865 s; *P-only settles "
            "at 30.81 s in a 120 s run with analytical offset 0.2837).",
            keep_next=True,
            before=100,
            after=30,
            sz_halfpt=20,
        ),
        make_table_r6(),
        make_caption_para(
            "Table R.7.",
            "Plant 2 closed-loop response under ZN Method 2 (theta = 0 has phase strictly above "
            "-90 deg and no finite Ku; theta = 0.1 s uses the single physical pair Ku = 8.1609, "
            "Pu = 0.3850 s; PM in deg and GM in dB).",
            keep_next=True,
            before=0,
            after=30,
            sz_halfpt=20,
            page_break=True,
        ),
        make_table_r7(),
        make_caption_para(
            "Table R.8.",
            "Plant 2 ZN Method 1 gain computation and resulting closed-loop response (theta = 0 gives "
            "L = 0 so Kp and Ki diverge; theta = 0.1 s gives R = 2.0000 1/s, L = 0.1000 s, T = 0.5000 s, "
            "producing aggressive gains close to the Kd < 0.5 s algebraic-loop boundary).",
            keep_next=True,
            before=100,
            after=30,
            sz_halfpt=20,
        ),
        make_table_r8(),
        make_sub_heading(
            "R.2.6 Overall Conclusion: Best Plant Across Both ZN Methods and Key Limitations",
            style="Heading3",
            page_break=True,
            before=0,
            after=80,
        ),
        make_body_para(
            "Evaluating both plants across both Ziegler-Nichols tuning methods leads to a two-part "
            "engineering conclusion governed by the presence of physical transport dead time. Under "
            "the nominal operating delay theta = 0.1 s, where both Method 1 and Method 2 are "
            "mathematically valid on both systems, Plant 2, G2(s) = (2s + 1) / (s^2 + 1.5s + 1), is "
            "decisively the superior plant under both ZN Method 1 and ZN Method 2. Its left-half-plane "
            "zero at s = -0.5 supplies strong phase lead (keeping open-loop phase above -90 deg prior "
            "to delay) and its higher natural damping (zeta = 0.75 versus 0.25 for Plant 1) keeps all "
            "six classic controller combinations (P, PI, and PID for both ZN1 and ZN2) strictly "
            "stable. Quantitatively, Plant 2 rises nine to ten times faster than Plant 1 (0.058 to "
            "0.097 s versus 0.581 to 0.642 s), settles 12 to 22 times faster under PID (0.98 to "
            "1.01 s versus 12.07 to 21.66 s), cuts integrated absolute error by a factor of seven to "
            "eleven (0.292 to 0.320 versus 2.121 to 3.460), and preserves roughly twice the phase "
            "margin (36.1 to 36.4 deg versus 12.8 to 21.5 deg), whereas Plant 1 destabilizes under "
            "both ZN1 PI and ZN2 PI. Between the two methods at theta = 0.1 s, ZN Method 2 PID on "
            "Plant 2 is the single best classic configuration overall, collapsing oscillation to one "
            "damped peak (decay ratio 0.008) with 60.84 % overshoot, 1.01 s settling time, zero "
            "steady-state error, and 5.0 dB gain margin. Conversely, under the idealized delay-free "
            "model (theta = 0) written on the raw problem sheet, applicability reverses: Plant 1 is "
            "the only plant that accepts ZN Method 1 natively (yielding L = 0.4559 s > 0 and stable "
            "ZN1 PID control with ts = 18.52 s), while Plant 2 is strictly inapplicable to both ZN "
            "Method 1 (L = 0) and continuous ZN Method 2 (no -180 deg crossover), and Plant 1 is "
            "likewise inapplicable to continuous ZN Method 2.",
            indent=True,
            after=100,
        ),
        make_body_para(
            "Five technical limitations bound these Ziegler-Nichols results and must be accounted for "
            "in practical deployment. First, classic ZN Method 1 requires a monotone S-shaped step "
            "response with nonzero apparent delay L > 0, and classic ZN Method 2 requires a finite "
            "-180 deg phase crossover; neither condition holds on bare delay-free second-order plants "
            "(Plant 2 fails both at theta = 0, and Plant 1 fails continuous ZN2 at theta = 0), making "
            "explicit transport dead time modeling (theta > 0) essential for physical validity. "
            "Second, simulating a delay-free plant with a discrete zero-order hold or finite-step "
            "integrator creates artificial numerical stability boundaries (Ku,sim = 1 / h, yielding "
            "1000 at h = 1 ms or solver-dependent values such as hundreds at millisecond steps) that "
            "measure discretization lag rather than plant dynamics and must never be used as true ZN "
            "ultimate gains. Third, both classic ZN rules target quarter-amplitude decay and therefore "
            "accept large transient overshoots (51.1 % to 74.4 %) while pushing lightly damped Plant 1 "
            "into PI instability at theta = 0.1 s and ZN1 PID instability at theta = 1.0 s; achieving "
            "low-overshoot or non-overshooting tracking (< 15 % or 0 % OS) requires modified-ZN or "
            "manual detuning (Table 2.8, Figure R.1). Fourth, because Plant 2 has relative degree one "
            "with high-frequency numerator gain 2s / s^2, an unfiltered ideal derivative term imposes "
            "a hard algebraic-loop stability ceiling at Kd < 0.5 s (verified by divergence at "
            "Kd = 0.55 s in Table 2.8), which limits derivative action and makes filtered derivative "
            "realization mandatory in hardware. Fifth, coarse integration time steps (h >= 15 ms) "
            "quantize the discrete delay buffer N = round(theta / h) and add h / 2 zero-order-hold "
            "phase lag, shifting Ku,sim by up to 20.8 % and inflating Plant 2 overshoot to 131.0 % "
            "at h = 50 ms; reliable tuning therefore requires keeping h <= 1 to 2 ms (at least 50 "
            "samples per transport delay).",
            indent=True,
            after=80,
        ),
    ]

    sect_pr = body.find(q(W, "sectPr"))
    assert sect_pr is not None
    for node in r2_ext_nodes:
        sect_pr.addprevious(node)

    # ---- Step 3: Strict byte-identical verification of everything before REVISION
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

    xml_ok = 0
    with zipfile.ZipFile(tmp, "r") as zchk:
        assert zchk.testzip() is None, "Corrupt ZIP!"
        for n in zchk.namelist():
            if n.endswith(".xml") or n.endswith(".rels"):
                etree.fromstring(zchk.read(n))
                xml_ok += 1

    tmp.replace(out_docx)
    md5 = hashlib.md5(out_docx.read_bytes()).hexdigest().upper()
    print(f"PATCH R2D OK -> {out_docx}")
    print(f"  Size / MD5           : {out_docx.stat().st_size:,} B / {md5}")
    print(f"  Pre-REVISION SHA-256 : {post_rev_digest[:16]} (100% byte-identical, {idx_rev} elements)")
    print(f"  Table R.1            : Appended ISS-148 row")
    print(f"  Section R.2          : Appended R.2.4 (Table R.4), R.2.5 (Tables R.5-R.8), R.2.6 (Final Verdict & Limitations)")
    print(f"  XML/rels validated   : {xml_ok}, em/en dash = 0 / 0, dup docPr/rId/CT = 0")


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 patch_a3_r2d_kloter2_ext.py <backup_docx> <output_docx>")
        sys.exit(2)
    patch_docx(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()

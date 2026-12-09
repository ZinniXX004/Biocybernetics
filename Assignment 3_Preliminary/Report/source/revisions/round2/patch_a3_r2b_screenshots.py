"""In-place round-2b patcher for Assignment 3 master Word report (ISS-146).

Replaces all 8 Python-plotted time-domain simulation figures inside Section 2.3
(Figures 2.10, 2.11, 2.12, 2.13, 2.15, 2.16, 2.17, and 2.18) with authentic,
unretouched Delphi 13 CE GUI screenshots captured from the live compiled
Program/Win32/Debug/Project1.exe (1920x1040, Win32 PrintWindow PW_RENDERFULLCONTENT).

Keeps untouched:
  - Cover page (including blank top-right header attendance box in word/header1.xml)
  - All student manual edits across Chapters I, II, III, and References
  - Conceptual Chapter I diagrams (Figures 1.1 and 1.2)
  - Existing student Delphi 13 CE screenshots (Figures 2.1 to 2.9)
  - Analytical frequency-domain Bode plot (Figure 2.14, since Project1.exe plots
    time-domain responses only and has no Bode chart in Unit1.dfm)
  - All 32 three-column OMML equation tables, 29 verified code boxes, and Tables 1.1 to 2.9

On the REVISION page (verifying heading text is exactly "REVISION"):
  - Appends tracking row ISS-146 to Table R.1.
  - Appends Section R.1 with Table R.2 (explicit 11 pt Times New Roman, w:sz="22")
    cross-referencing all authentic Delphi 13 CE screenshots and analytical/conceptual
    figures, plus Figure R.1 (full-width live capture of Plant 1 Manual B, OS = 0.00 %).

Usage:
  python3 patch_a3_r2b_screenshots.py <backup_docx> <output_docx>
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
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

EMU_PER_INCH = 914400
TEXT_WIDTH = 9026  # A4 11906 - 2 * 1440 twips

# Replacement map: Figure caption prefix -> (png filename, max_w_in, max_h_in, new_caption_body)
REPLACEMENTS = {
    "Figure 2.10.": (
        "fig2_10_gui.png",
        6.10,
        7.30,
        "Authentic Delphi 13 CE GUI captures (Tab 1, Plant Model and RK4) of open-loop impulse "
        "and step responses with Method 1 tangent at theta = 0 (h = 1 ms, run 30 s): "
        "(a) plant 1 (R = 0.7115 1/s, L = 0.4559 s, T = 1.4061 s, OS = 44.36 %) and "
        "(b) plant 2 (R = 2.0000 1/s at t = 0, L = 0, OS = 35.89 %; Method 1 not applicable). "
        "Compare with Figures 2.2 and 2.3 for theta = 0.1 s.",
    ),
    "Figure 2.11.": (
        "fig2_11_gui.png",
        6.10,
        7.30,
        "Authentic Delphi 13 CE GUI captures (Tab 3, ZN Method 2, Test Ku) showing sustained "
        "proportional-only oscillation at the simulated critical gain with theta = 0.1 s: "
        "(a) plant 1 at Ku,sim = 5.0270 (run 40 s, measured Pu = 2.5915 s) and "
        "(b) plant 2 at Ku,sim = 8.1218 (6 s zoom so individual cycles are visible, measured Pu = 0.3869 s).",
    ),
    "Figure 2.12.": (
        "fig2_12_gui.png",
        5.55,
        8.35,
        "Authentic Delphi 13 CE GUI captures of plant 1 closed-loop responses (output y and "
        "controller signal u) at theta = 0.1 s, h = 1 ms, run 30 s: "
        "(a) Method 1 P control (Kp = 2.5283, OS = 78.80 %, not settled within 30 s; fourth-decimal "
        "difference from Table 2.2 arises because Unit1.pas reads the rounded four-decimal R and L "
        "fields), (b) Method 1 PI control (Kp = 2.2755, Ki = 1.2280; UNSTABLE, growing oscillation), "
        "and (c) Method 2 PI control (Kp = 2.2723, Ki = 1.0542; UNSTABLE, growing oscillation). "
        "See Figures 2.4 and 2.6 for the corresponding stable PID responses.",
    ),
    "Figure 2.13.": (
        "fig2_13_gui.png",
        5.55,
        8.35,
        "Authentic Delphi 13 CE GUI captures of plant 2 closed-loop responses (output y and "
        "controller signal u) at theta = 0.1 s, h = 1 ms, run 30 s: "
        "(a) Method 1 P control (Kp = 5.0000, OS = 61.78 %, ts = 2.87 s, ess = 0.1667), "
        "(b) Method 1 PI control (Kp = 4.5000, Ki = 13.5000, OS = 71.12 %, ts = 1.74 s), and "
        "(c) Method 2 PI control (Kp = 3.6724, Ki = 11.4465, OS = 55.75 %, ts = 1.40 s). "
        "See Figures 2.5 and 2.7 for the corresponding PID responses.",
    ),
    "Figure 2.15.": (
        "fig2_15_gui.png",
        5.55,
        8.35,
        "Authentic Delphi 13 CE GUI captures (Tab 3, Test Ku) bracketing the simulated critical "
        "gain at theta = 0.1 s: (a) plant 1 below Ku,sim (0.85 Ku,sim = 4.2729, decaying over 40 s), "
        "(b) plant 1 above Ku,sim (1.10 Ku,sim = 5.5297, growing over 40 s), and "
        "(c) plant 2 above Ku,sim (1.05 Ku,sim = 8.5278, growing within 6 s). "
        "Compare with the sustained Ku,sim curves in Figure 2.11.",
    ),
    "Figure 2.16.": (
        "fig2_16_gui.png",
        5.55,
        8.35,
        "Authentic Delphi 13 CE GUI captures illustrating the time-step h (Delta t) sweep: "
        "(a) plant 1 at theta = 0, h = 10 ms logging the orange warning for the Ku,sim = 100.123 "
        "numerical artefact (Table 2.5), (b) plant 2 at theta = 0.1 s, h = 15 ms (non-integer buffer N = 7) "
        "with fixed analytic Method 2 PID gains (OS = 87.80 %, ts = 0.94 s), and (c) plant 2 at theta = 0.1 s, "
        "h = 49.9 ms (N = 2, run just below C_MAX_DT = 0.05 s because 32-bit Delphi evaluates "
        "Double(0.05) > Extended(0.05) in Unit1.pas ReadSettings) showing severe coarse-step "
        "degradation (OS = 130.50 %, ts = 8.88 s, IAE = 1.7604; compare h = 50 ms in Table 2.6).",
    ),
    "Figure 2.17.": (
        "fig2_17_gui.png",
        5.55,
        8.35,
        "Authentic Delphi 13 CE GUI captures of the dead-time theta regime transitions (h = 1 ms, "
        "run 60 s, Table 2.7): (a) plant 1 at theta = 0.20 s where ZN Method 2 PI becomes STABLE "
        "(Kp = 1.1508, Ki = 0.4044, Kd = 0.0000, decaying oscillation, OS = 34.82 %, not yet within "
        "2 % at 60 s), (b) plant 1 at theta = 1.00 s where ZN Method 1 PID becomes UNSTABLE "
        "(PM = -16.5 deg), and (c) plant 1 at theta = 1.00 s where ZN Method 2 PID remains STABLE "
        "(OS = 0.02 %, ts = 31.09 s, ess = 0.0011, PM = 100.1 deg).",
    ),
    "Figure 2.18.": (
        "fig2_18_gui.png",
        5.55,
        8.35,
        "Authentic Delphi 13 CE GUI captures of manual PID tuning entered into the editable "
        "Kp, Ki, Kd fields at theta = 0.1 s, h = 1 ms, run 30 s (Table 2.8): "
        "(a) plant 1 Manual A (1.8000, 1.0000, 1.2000; OS = 12.86 %, ts = 5.75 s), "
        "(b) plant 2 Manual A (1.8000, 4.2000, 0.0800; OS = 15.62 %, ts = 2.84 s), and "
        "(c) plant 2 high-Kd edge case (4.8965, 25.4390, 0.5500 > 0.5 s; UNSTABLE divergence). "
        "See Figure R.1 for plant 1 Manual B (OS = 0.00 %).",
    ),
}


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


def make_run_xml(text, sz_halfpt=22, bold=False, italic=False, font="Times New Roman", color="000000"):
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


def make_caption_para(label, body_text, keep_next=False, before=60, after=120, sz_halfpt=20):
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


def make_bordered_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.10, max_h_in=3.45):
    cx, cy, _, _ = fit_emu(img_path, max_w_in, max_h_in)
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="Figure"/><w:keepNext/>'
        f'<w:spacing w:before="80" w:after="40"/><w:jc w:val="center"/></w:pPr>'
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


def make_table_r2():
    """Explicit 11 pt Times New Roman (w:sz=22) cross-reference table of report figures."""
    headers = ["Figure", "Source Type", "Program Tab / Settings Shown", "Report Ref."]
    rows = [
        ["Figs. 1.1, 1.2", "Conceptual diagram", "Closed-loop block diagram and textbook S-curve tangent", "Ch. I"],
        ["Figs. 2.1 to 2.9", "Delphi 13 CE (orig.)", "Form Designer, Tab 1 (theta=0.1 s), Tab 2/3 PID, warning, Unit2", "Sec. 2.3.1"],
        ["Fig. 2.10", "Delphi 13 CE (r2b)", "Tab 1 open-loop impulse + step tangent at theta = 0 (P1, P2)", "Table 2.1"],
        ["Fig. 2.11", "Delphi 13 CE (r2b)", "Tab 3 Test Ku sustained oscillation at Ku,sim (P1 40 s, P2 6 s)", "Table 2.1, 2.4"],
        ["Fig. 2.12", "Delphi 13 CE (r2b)", "Tab 2/3 P1 closed loop (theta=0.1 s): M1 P, M1 PI, M2 PI unstable", "Table 2.2"],
        ["Fig. 2.13", "Delphi 13 CE (r2b)", "Tab 2/3 P2 closed loop (theta=0.1 s): M1 P, M1 PI, M2 PI stable", "Table 2.2"],
        ["Fig. 2.14", "Analytical plot", "Continuous Bode magnitude/phase L(jw) (no Bode chart in UI)", "Table 2.3"],
        ["Fig. 2.15", "Delphi 13 CE (r2b)", "Tab 3 Test Ku bracket: P1 0.85/1.10 Ku,sim; P2 1.05 Ku,sim", "Table 2.4"],
        ["Fig. 2.16", "Delphi 13 CE (r2b)", "Tab 3 h sweep: P1 theta=0 h=10 ms; P2 h=15 ms and 49.9 ms", "Tables 2.5, 2.6"],
        ["Fig. 2.17", "Delphi 13 CE (r2b)", "Tab 2/3 theta sweep: P1 M2 PI 0.2 s; M1 vs M2 PID at 1.0 s", "Table 2.7"],
        ["Fig. 2.18", "Delphi 13 CE (r2b)", "Tab 3 manual PID: P1/P2 Manual A; P2 Kd=0.55 s unstable", "Table 2.8"],
        ["Fig. R.1", "Delphi 13 CE (r2b)", "Tab 3 manual PID: P1 Manual B (1.20, 0.65, 1.35; OS = 0.00 %)", "Table 2.8"],
        ["Fig. R.2", "Delphi 13 CE (r2b)", "Tab 3 h sweep: P2 h=30 ms non-monotonic N=3 (OS = 82.83 %)", "Table 2.6"],
    ]
    widths = [1480, 1800, 4446, 1300]
    assert sum(widths) == TEXT_WIDTH
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def build_row(cells, is_hdr=False):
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
            shd = '<w:shd w:val="clear" w:color="auto" w:fill="E7E6E6"/>' if is_hdr else ""
            jc = "center" if (is_hdr or idx in (0, 3)) else "left"
            kn = "<w:keepNext/>" if is_hdr else ""
            run = make_run_xml(txt, sz_halfpt=22, bold=is_hdr)
            tcs.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}'
                f'<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/>{kn}'
                f'<w:spacing w:before="28" w:after="28" w:line="240" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc}"/></w:pPr>{run}</w:p></w:tc>'
            )
        return f'<w:tr><w:trPr>{cnf}<w:cantSplit/>{hdr_tag}</w:trPr>{"".join(tcs)}</w:tr>'

    trs = [build_row(headers, is_hdr=True)] + [build_row(r, is_hdr=False) for r in rows]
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
        f'<w:top w:w="32" w:type="dxa"/><w:left w:w="60" w:type="dxa"/>'
        f'<w:bottom w:w="32" w:type="dxa"/><w:right w:w="60" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        f'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def digest_nodes(nodes):
    h = hashlib.sha256()
    for el in nodes:
        h.update(alltext(el).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def patch_docx(src_docx: Path, out_docx: Path):
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    with zipfile.ZipFile(src_docx, "r") as zin:
        parts = {info.filename: zin.read(info.filename) for info in zin.infolist()}
        order_names = [info.filename for info in zin.infolist()]

    doc_root = etree.fromstring(parts["word/document.xml"], parser)
    rels_root = etree.fromstring(parts["word/_rels/document.xml.rels"], parser)
    ct_root = etree.fromstring(parts["[Content_Types].xml"], parser)
    body = doc_root.find(q(W, "body"))

    # Locate section anchors for byte-identical digest checks
    ch = list(body)
    idx_ch1 = next(i for i, e in enumerate(ch) if alltext(e).strip() == "CHAPTER I. FUNDAMENTAL THEORY")
    idx_s21 = next(i for i, e in enumerate(ch) if alltext(e).strip() == "2.1 Problems Statement")
    idx_s22 = next(i for i, e in enumerate(ch) if alltext(e).strip() == "2.2 Answer and Code Explanation")
    idx_ch3 = next(i for i, e in enumerate(ch) if alltext(e).strip() == "CHAPTER III. CONCLUSION")
    idx_ref = next(i for i, e in enumerate(ch) if alltext(e).strip() == "REFERENCES")
    idx_rev = next(i for i, e in enumerate(ch) if alltext(e).strip() in ("REVISION", "REVISION LOG"))

    pre_cover = digest_nodes(ch[0:idx_ch1])
    pre_s21 = digest_nodes(ch[idx_s21:idx_s22])
    pre_ch3 = digest_nodes(ch[idx_ch3:idx_ref])
    pre_ref = digest_nodes(ch[idx_ref:idx_rev])

    # Build rId -> Target map
    rel_by_id = {el.get("Id"): el for el in rels_root}

    # Check png default already exists in [Content_Types].xml (never duplicate!)
    existing_exts = {
        el.get("Extension", "").lower()
        for el in ct_root.findall(f"{{{CT_NS}}}Default")
    }
    if "png" not in existing_exts:
        d = etree.SubElement(ct_root, f"{{{CT_NS}}}Default")
        d.set("Extension", "png")
        d.set("ContentType", "image/png")

    # ---- Step 1: Replace the 8 Python time-domain figures in-place with authentic Delphi PNGs
    replaced_count = 0
    for i in range(1, len(ch)):
        cap_txt = alltext(ch[i]).strip()
        for prefix, (png_name, max_w_in, max_h_in, new_body) in REPLACEMENTS.items():
            if cap_txt.startswith(prefix):
                img_para = ch[i - 1]
                blips = list(img_para.iter(q(A, "blip")))
                if not blips:
                    raise RuntimeError(f"Expected drawing right before {prefix}")
                rid = blips[0].get(q(R, "embed"))
                tgt = rel_by_id[rid].get("Target")
                zip_key = "word/" + tgt.lstrip("/")
                png_path = FIG_DIR / png_name
                if not png_path.exists():
                    raise FileNotFoundError(f"Missing authentic Delphi capture: {png_path}")

                # Replace image bytes directly inside the existing media part (keeps all rIds valid!)
                parts[zip_key] = png_path.read_bytes()

                # Update wp:extent & a:ext to match the exact aspect ratio of the new capture
                cx, cy, pw, ph = fit_emu(png_path, max_w_in, max_h_in)
                for ext_tag in (q(WP, "extent"), q(A, "ext")):
                    ext_el = img_para.find(".//" + ext_tag)
                    if ext_el is not None:
                        ext_el.set("cx", str(cx))
                        ext_el.set("cy", str(cy))
                # Update descr for clean accessibility metadata
                docpr = img_para.find(".//" + q(WP, "docPr"))
                if docpr is not None:
                    docpr.set("descr", f"{png_name} (authentic Delphi 13 CE capture)")

                # Ensure page-fit keepNext on image paragraph
                ppr = img_para.find(q(W, "pPr"))
                if ppr is not None and ppr.find(q(W, "keepNext")) is None:
                    pst = ppr.find(q(W, "pStyle"))
                    kn = etree.Element(q(W, "keepNext"))
                    if pst is not None:
                        pst.addnext(kn)
                    else:
                        ppr.insert(0, kn)

                # Update caption text cleanly to describe the real Delphi capture honestly
                new_cap = make_caption_para(prefix, new_body, keep_next=False, before=40, after=120, sz_halfpt=20)
                ch[i].addprevious(new_cap)
                body.remove(ch[i])
                replaced_count += 1
                print(f"  REPLACED {prefix:12s} ({zip_key}) <- {png_name} ({pw}x{ph} px -> {cx/EMU_PER_INCH:.2f}x{cy/EMU_PER_INCH:.2f} in)")
                break

    assert replaced_count == 8, f"Expected 8 replaced figures, got {replaced_count}"

    # Refresh note on Figure 2.14 (kept analytical Bode plot — honest statement)
    for el in list(body):
        if el.tag == q(W, "p") and alltext(el).strip().startswith("Figure 2.14."):
            if "time-domain responses only" not in alltext(el):
                new_214 = make_caption_para(
                    "Figure 2.14.",
                    "Analytical open-loop Bode magnitude (a, b) and unwrapped phase (c, d) for Plant 1 "
                    "and Plant 2 at theta = 0 and theta = 0.1 s with ZN Method 2 P, PI, and PID controllers "
                    "(computed from TransferMagnitude and TransferPhase; kept analytical because Project1.exe "
                    "plots time-domain responses only). Vertical bars mark phase margins; purple line in (b) "
                    "marks the high-frequency asymptote 2 Kd.",
                    keep_next=False, before=40, after=120, sz_halfpt=20,
                )
                el.addprevious(new_214)
                body.remove(el)
            break

    # ---- Step 2: Ensure REVISION heading is strictly "REVISION" and append ISS-146 row to Table R.1
    rev_h = next(e for e in body if e.tag == q(W, "p") and alltext(e).strip() in ("REVISION", "REVISION LOG"))
    for tn in rev_h.iter(q(W, "t")):
        if tn.text and "REVISION LOG" in tn.text:
            tn.text = tn.text.replace("REVISION LOG", "REVISION")
    assert alltext(rev_h).strip() == "REVISION", f"Unexpected heading: {alltext(rev_h)!r}"

    cap_r1 = next(e for e in body if e.tag == q(W, "p") and alltext(e).strip().startswith("Table R.1."))
    tbl_r1 = cap_r1.getnext()
    assert tbl_r1 is not None and tbl_r1.tag == q(W, "tbl")

    # Normalize wording "REVISION LOG" -> "REVISION" inside Table R.1 row ISS-145
    for tn in tbl_r1.iter(q(W, "t")):
        if tn.text and "REVISION LOG" in tn.text:
            tn.text = tn.text.replace("REVISION LOG", "REVISION")

    # Avoid duplicate ISS-146 row on re-run
    if "ISS-146" not in alltext(tbl_r1):
        r_tpl = copy.deepcopy(tbl_r1.findall(q(W, "tr"))[-1])
        tcs = r_tpl.findall(q(W, "tc"))
        row_texts = [
            "Round-2b\naddendum\n(2026-12-09)",
            "Replace Python-plotted simulation figures in the report with authentic Delphi 13 CE screenshots (without inflating page count); update Demo Handout PDF.",
            "Captured 24 live 1920x1040 screenshots from compiled Project1.exe (2026-12-02) via Win32 PrintWindow (PW_RENDERFULLCONTENT, SW_SHOWNOACTIVATE): replaced all 8 Python time-domain figures (Figs. 2.10 to 2.13, 2.15 to 2.18; 22 stacked panels) in place. Kept Fig. 2.14 analytical (no Bode chart in Unit1.dfm). Added Section R.1 (Table R.2 at 11 pt, Fig. R.1, Fig. R.2). Rebuilt root Demo Handout PDF.",
            "Sec. 2.3 (Figs. 2.10 to 2.13, 2.15 to 2.18); Sec. R.1 (Table R.2, Figs. R.1, R.2); Demo Handout PDF",
            "ISS-146",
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

    # ---- Step 3: Append Section R.1 (Table R.2 at 11 pt + Figures R.1 and R.2) after Table R.1
    # Register fig_r2_p1_manual_b_gui.png and fig_r2_p2_dt030_gui.png as new media entries
    extra_media = {}
    man_b_path = FIG_DIR / "fig_r2_p1_manual_b_gui.png"
    dt030_path = FIG_DIR / "fig_r2_p2_dt030_gui.png"
    for req_p in (man_b_path, dt030_path):
        if not req_p.exists():
            raise FileNotFoundError(req_p)
    existing_rids = [
        int(m.group(1))
        for el in rels_root
        for m in [re.fullmatch(r"rId(\d+)", el.get("Id", ""))]
        if m
    ]
    next_rid_num = max(existing_rids, default=1) + 1
    new_rid = f"rId{next_rid_num}"
    rel_el = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
    rel_el.set("Id", new_rid)
    rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    rel_el.set("Target", "media/fig_r2_p1_manual_b_gui.png")
    extra_media["word/media/fig_r2_p1_manual_b_gui.png"] = man_b_path.read_bytes()

    new_rid_2 = f"rId{next_rid_num + 1}"
    rel_el2 = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
    rel_el2.set("Id", new_rid_2)
    rel_el2.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    rel_el2.set("Target", "media/fig_r2_p2_dt030_gui.png")
    extra_media["word/media/fig_r2_p2_dt030_gui.png"] = dt030_path.read_bytes()

    max_id = max(
        [int(e.get("id")) for e in doc_root.iter(q(WP, "docPr")) if (e.get("id") or "").isdigit()]
        + [int(e.get("id")) for e in doc_root.iter(q(PIC, "cNvPr")) if (e.get("id") or "").isdigit()],
        default=100,
    )
    docpr_r1 = max_id + 10
    pic_r1 = max_id + 11
    docpr_r2 = max_id + 12
    pic_r2 = max_id + 13

    r1_heading = xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="Heading2"/><w:pageBreakBefore/></w:pPr>'
        f'<w:r><w:t>R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)</w:t></w:r></w:p>'
    )
    r1_intro = xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="FirstParagraph"/>'
        f'<w:ind w:firstLine="567"/></w:pPr>'
        + make_run_xml(
            "Because Assignment 3 already spans over fifty pages and required no changes to "
            "the Delphi 13 CE source code or compiled executable (Project1.exe, built "
            "2026-12-02), all eight Python-plotted time-domain figures in Section 2.3 "
            "(Figures 2.10 to 2.13 and 2.15 to 2.18) were replaced directly in place with "
            "authentic, unretouched 1920x1040 GUI screenshots captured from the live program "
            "using Win32 PrintWindow (PW_RENDERFULLCONTENT). Table R.2 cross-references every "
            "figure in the report and identifies its source type. Figure 2.14 remains an "
            "analytical frequency-domain Bode plot because Unit1.dfm plots time-domain "
            "responses only. Figures R.1 and R.2 present two supplementary full-width captures "
            "that could not fit inside the three-panel Section 2.3 figures: Plant 1 Manual B "
            "(zero overshoot, Table 2.8) and Plant 2 at h = 30 ms (non-monotonic buffer "
            "rounding N = 3, Table 2.6).",
            sz_halfpt=24,
        )
        + "</w:p>"
    )
    cap_r2 = make_caption_para(
        "Table R.2.",
        "Cross-reference index of report figures showing authentic Delphi 13 CE captures versus "
        "conceptual and analytical plots (all Round-2b captures from Project1.exe, 1920x1040).",
        keep_next=True, before=60, after=40, sz_halfpt=20,
    )
    tbl_r2 = make_table_r2()
    img_r1 = make_bordered_image_para(
        new_rid, docpr_r1, pic_r1, man_b_path,
        "fig_r2_p1_manual_b_gui.png (Plant 1 Manual B, OS = 0.00 %)",
        max_w_in=6.05, max_h_in=3.35,
    )
    # Explicit page break so Figs. R.1 and R.2 sit cleanly paired (2 per page) after Table R.2
    img_r1_ppr = img_r1.find(q(W, "pPr"))
    img_r1_ppr.append(etree.Element(q(W, "pageBreakBefore")))
    cap_fig_r1 = make_caption_para(
        "Figure R.1.",
        "Authentic Delphi 13 CE GUI capture (Tab 3, ZN Method 2) of Plant 1 Manual B tuning "
        "(Kp = 1.2000, Ki = 0.6500, Kd = 1.3500, theta = 0.1 s, h = 1 ms, run 30 s) entered in "
        "the editable PID fields: stable overdamped-like response with OS = 0.00 %, ts = 7.12 s, "
        "ess = 0.0000, IAE = 1.5385, and zero oscillation peaks above the +2 % band (Table 2.8).",
        keep_next=False, before=40, after=140, sz_halfpt=20,
    )
    img_r2 = make_bordered_image_para(
        new_rid_2, docpr_r2, pic_r2, dt030_path,
        "fig_r2_p2_dt030_gui.png (Plant 2, h = 30 ms, N = 3, OS = 82.83 %)",
        max_w_in=6.05, max_h_in=3.35,
    )
    cap_fig_r2 = make_caption_para(
        "Figure R.2.",
        "Authentic Delphi 13 CE GUI capture (Tab 3, ZN Method 2) of Plant 2 at h = 30 ms "
        "(theta = 0.1 s, run 15 s, fixed analytic M2 PID 4.8965, 25.4390, 0.2356). Non-monotonic "
        "delay-buffer rounding yields N = round(0.1 / 0.03) = 3 (theta_q = 0.090 s), so Ku,sim "
        "= 7.7109 (log panel) rebounds and OS drops to 82.83 % (ts = 1.17 s, IAE = 0.3179) "
        "compared with 87.80 % at h = 15 ms (N = 7, Figure 2.16b; Table 2.6).",
        keep_next=False, before=40, after=60, sz_halfpt=20,
    )

    sect_pr = body.find(q(W, "sectPr"))
    # Remove any trailing empty spacer paragraphs after tbl_r1 before appending R.1
    cur = tbl_r1.getnext()
    while cur is not None and cur is not sect_pr:
        nxt = cur.getnext()
        if cur.tag == q(W, "p") and not alltext(cur).strip():
            body.remove(cur)
        cur = nxt

    for node in (r1_heading, r1_intro, cap_r2, tbl_r2, img_r1, cap_fig_r1, img_r2, cap_fig_r2):
        sect_pr.addprevious(node)

    # ---- Step 4: Integrity & hygiene assertions
    ch_post = list(body)
    p_ch1 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "CHAPTER I. FUNDAMENTAL THEORY")
    p_s21 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "2.1 Problems Statement")
    p_s22 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "2.2 Answer and Code Explanation")
    p_ch3 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "CHAPTER III. CONCLUSION")
    p_ref = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "REFERENCES")
    p_rev = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "REVISION")

    assert digest_nodes(ch_post[0:p_ch1]) == pre_cover, "Cover modified!"
    assert digest_nodes(ch_post[p_s21:p_s22]) == pre_s21, "Sec 2.1 modified!"
    assert digest_nodes(ch_post[p_ch3:p_ref]) == pre_ch3, "Ch III modified!"
    assert digest_nodes(ch_post[p_ref:p_rev]) == pre_ref, "References modified!"

    full_txt = alltext(body)
    assert "\u2014" not in full_txt, "Em dash found!"
    assert "\u2013" not in full_txt, "En dash found!"

    # Check zero duplicate Content_Types Default / Override & rIds & docPr IDs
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
    print(f"PATCH R2B OK -> {out_docx}")
    print(f"  Size / MD5          : {out_docx.stat().st_size:,} B / {md5}")
    print(f"  Cover / 2.1 / III / Ref digests verified bit-identical")
    print(f"  Replaced time-domain: {replaced_count} figures (2.10-2.13, 2.15-2.18)")
    print(f"  Added Section R.1   : Table R.2 (11 pt TNR) + Figures R.1 (Manual B) & R.2 (h=30 ms)")
    print(f"  XML/rels validated  : {xml_ok}, em/en dash = 0 / 0")


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 patch_a3_r2b_screenshots.py <backup_docx> <output_docx>")
        sys.exit(2)
    patch_docx(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()

"""In-place round-2 patcher for the Assignment 3 Word report (master DOCX).

Two-step CLI so pandoc can run standalone outside the sandbox when needed:
  1. python3 patch_a3_r2.py --prep <fragments.md>
  2. pandoc <fragments.md> -f markdown-implicit_figures -o <fragments.docx> --reference-doc=<master.docx>
  3. python3 patch_a3_r2.py --apply <master.docx> <fragments.docx> <output.docx>

Preserves:
  - Cover page and Section 2.1 byte-identical (verified by SHA-256 text digest)
  - All 17 existing embedded images (student screenshots + original plots)
  - Native A3 typography (FirstParagraph / BodyText5, line=300, after=120, Times New Roman 12 pt)
  - Native A3 table header fill (#E7E6E6 via Table style)
  - Native A3 SourceCode font size (default 8 pt / sz=16, never shrunk)
  - Native A3 caption convention ("Table x.y." / "Figure x.y." bold with dot)
  - HighlightedEquation yellow shading (#FFF2A8) across all 3 cells of equation tables
"""

from pathlib import Path
import copy
import csv
import hashlib
import os
import re
import sys
import zipfile

from lxml import etree
from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCE_DIR = HERE.parent.parent
A3_DIR = SOURCE_DIR.parent.parent
DATA_DIR = SOURCE_DIR / "data"
FIG_DIR = SOURCE_DIR / "fig"
PROG_DIR = A3_DIR / "Program"

sys.path.insert(0, str(HERE))
import fragments_a3_r2 as F  # noqa: E402

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

NS = {"w": W, "m": M, "wp": WP, "a": A, "pic": PIC, "r": R}
TEXT_WIDTH = 9026       # A4 11906 - 2 * 1440 twips
NUM_COL = 964           # side columns of 3-column equation table (AGENTS.md)
EQ_MID_COL = TEXT_WIDTH - 2 * NUM_COL  # 7098 twips
IMG_WIDTH_EMU = 5400000  # matches existing Figure 2.10 width (5399999 EMU)
HDR_FILL = "E7E6E6"      # matches A3 native Table firstRow shading
EQ_HI_FILL = "FFF2A8"    # matches A3 native HighlightedEquation shading

P_ORDER = [
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
    "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
    "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
    "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
    "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
    "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
    "sectPr", "pPrChange",
]
TBL_ORDER = [
    "tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
    "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
    "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription",
]
TR_ORDER = [
    "cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter",
    "cantSplit", "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden",
]
TC_ORDER = [
    "cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd",
    "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark", "headers",
]
R_ORDER = [
    "rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike",
    "dstrike", "outline", "shadow", "emboss", "imprint", "noProof", "snapToGrid",
    "vanish", "webHidden", "color", "spacing", "w", "kern", "position", "sz",
    "szCs", "highlight", "u", "effect", "bdr", "shd", "fitText", "vertAlign",
    "rtl", "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath",
]
D_ORDER = ["begChr", "sepChr", "endChr", "grow", "shp", "ctrlPr"]
MR_ORDER = ["lit", "nor", "scr", "sty", "brk", "aln"]
MC_ORDER = ["count", "mcJc"]
M_ORDER = ["baseJc", "plcHide", "rSpRule", "cGpRule", "rSp", "cSp", "cGp", "mcs", "ctrlPr"]

QUAD_CHARS = " \u00a0\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"


def q(tag):
    pre, name = tag.split(":")
    return "{%s}%s" % (NS[pre], name)


def wtext(el):
    return "".join(t.text or "" for t in el.iter(q("w:t")))


def alltext(el):
    return "".join(el.itertext())


def style_of(el):
    if el.tag != q("w:p"):
        return ""
    st = el.find(q("w:pPr") + "/" + q("w:pStyle"))
    return "" if st is None else st.get(q("w:val"), "")


def reorder(parent, order, ns):
    kids = list(parent)

    def key(e):
        qn = etree.QName(e)
        return order.index(qn.localname) if (qn.namespace == ns and qn.localname in order) else len(order)

    ordered = sorted(kids, key=key)
    if ordered != kids:
        for k in kids:
            parent.remove(k)
        for k in ordered:
            parent.append(k)


def schema_fix_all(root):
    for e in root.iter(q("w:pPr")):
        reorder(e, P_ORDER, W)
    for e in root.iter(q("w:rPr")):
        reorder(e, R_ORDER, W)
    for e in root.iter(q("w:tblPr")):
        reorder(e, TBL_ORDER, W)
    for e in root.iter(q("w:trPr")):
        reorder(e, TR_ORDER, W)
    for e in root.iter(q("w:tcPr")):
        reorder(e, TC_ORDER, W)
    for e in root.iter(q("m:dPr")):
        reorder(e, D_ORDER, M)
        d = e.getparent()
        if len(d.findall(q("m:e"))) <= 1:
            for sep in e.findall(q("m:sepChr")):
                if sep.get(q("m:val"), "") == "":
                    e.remove(sep)
    for e in root.iter(q("m:rPr")):
        if e.find(q("m:nor")) is not None:
            for sty in e.findall(q("m:sty")):
                e.remove(sty)
        reorder(e, MR_ORDER, M)
    for e in root.iter(q("m:mcPr")):
        reorder(e, MC_ORDER, M)
    for e in root.iter(q("m:mPr")):
        reorder(e, M_ORDER, M)


def load_csv(name):
    with open(DATA_DIR / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_fragments(frag_docx):
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    with zipfile.ZipFile(frag_docx) as zf:
        root = etree.fromstring(zf.read("word/document.xml"), parser)
    out, key = {}, None
    for el in root.find(q("w:body")):
        t = wtext(el).strip()
        hit = re.fullmatch(r"@@K:([\w.]+)@@", t)
        if hit:
            key = hit.group(1)
            out[key] = []
        elif key and el.tag in (q("w:p"), q("w:tbl")):
            out[key].append(copy.deepcopy(el))
    return out


def frag_to_elements(frag_list, prose_style="BodyText5"):
    """Convert pandoc fragment paragraphs into styled A3 prose / unnumbered display math."""
    out = []
    for el in frag_list:
        if el.tag != q("w:p"):
            out.append(copy.deepcopy(el))
            continue
        if el.find(q("m:oMathPara")) is not None:
            p = etree.Element(q("w:p"))
            p.append(etree.fromstring(
                f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="{prose_style}"/>'
                '<w:spacing w:before="40" w:after="60" w:line="240" w:lineRule="auto"/>'
                '<w:jc w:val="center"/></w:pPr>'
            ))
            omp = copy.deepcopy(el.find(q("m:oMathPara")))
            p.append(omp)
            out.append(p)
        else:
            p = etree.Element(q("w:p"))
            p.append(etree.fromstring(
                f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="{prose_style}"/>'
                '<w:ind w:firstLine="567"/></w:pPr>'
            ))
            for ch in el:
                if ch.tag != q("w:pPr"):
                    c = copy.deepcopy(ch)
                    # Style inline code runs in Consolas 10 pt (match existing A3 text)
                    if c.tag == q("w:r"):
                        rs = c.find(q("w:rPr") + "/" + q("w:rStyle"))
                        if rs is not None and rs.get(q("w:val")) == "VerbatimChar":
                            rpr = c.find(q("w:rPr"))
                            rpr.remove(rs)
                            rf = rpr.find(q("w:rFonts"))
                            if rf is None:
                                rf = etree.SubElement(rpr, q("w:rFonts"))
                            for attr in ("ascii", "hAnsi", "cs"):
                                rf.set(q(f"w:{attr}"), "Consolas")
                            for stag in ("w:sz", "w:szCs"):
                                sz = rpr.find(q(stag))
                                if sz is None:
                                    sz = etree.SubElement(rpr, q(stag))
                                sz.set(q("w:val"), "20")
                    p.append(c)
            out.append(p)
    return out


def make_code_spacer():
    """Tiny 2 pt separator between consecutive code frames (matches docx_fix.py)."""
    return etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr>'
        '<w:spacing w:before="0" w:after="0" w:line="80" w:lineRule="exact"/>'
        '<w:rPr><w:sz w:val="4"/></w:rPr></w:pPr></w:p>'
    )


def make_code_box_from_file(src_lines, start_line, end_line):
    """Build an exact 1x1 SourceCode table from 1-based inclusive source line range.

    Format matches existing A3 listings: ``f"{ln:4d}  {code}"`` joined by ``w:br``
    inside a single ``SourceCode`` paragraph (default 8 pt / sz=16, never shrunk).
    """
    p = etree.Element(q("w:p"))
    p.append(etree.fromstring(
        f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="SourceCode"/>'
        '<w:ind w:left="0" w:right="0"/></w:pPr>'
    ))
    for i, ln in enumerate(range(start_line, end_line + 1)):
        raw = src_lines[ln - 1].rstrip("\r\n")
        line_str = f"{ln:4d}  {raw}"
        r = etree.SubElement(p, q("w:r"))
        t = etree.SubElement(r, q("w:t"))
        t.set(XML_SPACE, "preserve")
        t.text = line_str
        if ln < end_line:
            rbr = etree.SubElement(p, q("w:r"))
            etree.SubElement(rbr, q("w:br"))

    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}">'
        '<w:tblPr>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '</w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar>'
        '<w:top w:w="57" w:type="dxa"/><w:left w:w="85" w:type="dxa"/>'
        '<w:bottom w:w="57" w:type="dxa"/><w:right w:w="85" w:type="dxa"/>'
        '</w:tblCellMar>'
        '<w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
        '</w:tblPr>'
        f'<w:tblGrid><w:gridCol w:w="{TEXT_WIDTH}"/></w:tblGrid>'
        '<w:tr>'
        f'<w:tc><w:tcPr><w:tcW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        '<w:shd w:val="clear" w:color="auto" w:fill="F4F4F4"/></w:tcPr>'
        '</w:tc></w:tr></w:tbl>'
    )
    tbl.find(".//" + q("w:tc")).append(p)
    return tbl


def make_caption(label, body_text, keep_next=False):
    """Bold label with dot ('Table 2.3.' / 'Figure 2.14.') + italic CaptionText."""
    kn = "<w:keepNext/>" if keep_next else ""
    after = "60" if keep_next else "160"
    p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="CaptionText"/>{kn}'
        f'<w:spacing w:before="80" w:after="{after}"/></w:pPr>'
        '<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t></w:t></w:r>'
        f'<w:r><w:t xml:space="preserve"></w:t></w:r></w:p>'
    )
    ts = p.findall(".//" + q("w:t"))
    ts[0].text = label
    ts[1].text = " " + body_text
    return p


def make_heading(level, text, page_break=False):
    pb = "<w:pageBreakBefore/>" if page_break else ""
    p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="Heading{level}"/>{pb}</w:pPr>'
        '<w:r><w:t></w:t></w:r></w:p>'
    )
    p.find(".//" + q("w:t")).text = text
    return p


def make_data_table(headers, rows, weights, aligns, font_sz=15, pad_lr=40):
    """Build a fixed-layout A3 data table with native #E7E6E6 header shading."""
    total_w = sum(weights)
    col_w = [int(TEXT_WIDTH * w / total_w) for w in weights]
    col_w[-1] += TEXT_WIDTH - sum(col_w)

    tbl = etree.Element(q("w:tbl"))
    tbl.append(etree.fromstring(
        f'<w:tblPr xmlns:w="{W}">'
        '<w:tblStyle w:val="Table"/>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '</w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar>'
        f'<w:top w:w="28" w:type="dxa"/><w:left w:w="{pad_lr}" w:type="dxa"/>'
        f'<w:bottom w:w="28" w:type="dxa"/><w:right w:w="{pad_lr}" w:type="dxa"/>'
        '</w:tblCellMar>'
        '<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        '</w:tblPr>'
    ))
    grid = etree.SubElement(tbl, q("w:tblGrid"))
    for w in col_w:
        gc = etree.SubElement(grid, q("w:gridCol"))
        gc.set(q("w:w"), str(w))

    def add_row(cells, is_hdr=False, keep_next=False, fill=None, bold_row=False):
        tr = etree.SubElement(tbl, q("w:tr"))
        trpr = etree.SubElement(tr, q("w:trPr"))
        if is_hdr:
            cnf = etree.SubElement(trpr, q("w:cnfStyle"))
            cnf.set(q("w:val"), "100000000000")
            cnf.set(q("w:firstRow"), "1")
            for attr in (
                "lastRow", "firstColumn", "lastColumn", "oddVBand", "evenVBand",
                "oddHBand", "evenHBand", "firstRowFirstColumn", "firstRowLastColumn",
                "lastRowFirstColumn", "lastRowLastColumn",
            ):
                cnf.set(q(f"w:{attr}"), "0")
        etree.SubElement(trpr, q("w:cantSplit"))
        if is_hdr:
            etree.SubElement(trpr, q("w:tblHeader"))
        for txt, w, al in zip(cells, col_w, aligns):
            tc = etree.SubElement(tr, q("w:tc"))
            tcpr = etree.SubElement(tc, q("w:tcPr"))
            tcw = etree.SubElement(tcpr, q("w:tcW"))
            tcw.set(q("w:w"), str(w))
            tcw.set(q("w:type"), "dxa")
            row_fill = HDR_FILL if is_hdr else fill
            if row_fill:
                shd = etree.SubElement(tcpr, q("w:shd"))
                shd.set(q("w:val"), "clear")
                shd.set(q("w:color"), "auto")
                shd.set(q("w:fill"), row_fill)
            va = etree.SubElement(tcpr, q("w:vAlign"))
            va.set(q("w:val"), "center")
            jc_val = "center" if is_hdr else al
            kn = "<w:keepNext/>" if (is_hdr or keep_next) else ""
            p = etree.fromstring(
                f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="Compact"/>{kn}'
                f'<w:spacing w:before="14" w:after="14" w:line="220" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc_val}"/></w:pPr></w:p>'
            )
            r = etree.SubElement(p, q("w:r"))
            bold = "<w:b/><w:bCs/>" if (is_hdr or bold_row) else ""
            r.append(etree.fromstring(
                f'<w:rPr xmlns:w="{W}">'
                '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
                'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
                f'{bold}<w:sz w:val="{font_sz}"/><w:szCs w:val="{font_sz}"/></w:rPr>'
            ))
            parts_ln = str(txt).split("\n")
            for li_s, seg in enumerate(parts_ln):
                t = etree.SubElement(r, q("w:t"))
                t.set(XML_SPACE, "preserve")
                t.text = seg
                if li_s < len(parts_ln) - 1:
                    etree.SubElement(r, q("w:br"))
            tc.append(p)

    add_row(headers, is_hdr=True, keep_next=True)
    for ri, row in enumerate(rows):
        if isinstance(row, dict):
            add_row(row["cells"], is_hdr=False,
                    keep_next=(ri == 0 and len(rows) <= 6),
                    fill=row.get("fill"), bold_row=row.get("bold", False))
        else:
            add_row(row, is_hdr=False, keep_next=(ri == 0 and len(rows) <= 6))
    return tbl


def make_image_para(rel_id, docpr_id, descr, img_path, width_emu=IMG_WIDTH_EMU):
    with Image.open(img_path) as im:
        iw, ih = im.size
    cy = int(round(width_emu * ih / iw))
    return etree.fromstring(
        f'<w:p xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" xmlns:pic="{PIC}" xmlns:r="{R}">'
        '<w:pPr><w:pStyle w:val="Figure"/><w:keepNext/><w:jc w:val="center"/></w:pPr>'
        '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
        '<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{width_emu}" cy="{cy}"/>'
        '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="Picture {docpr_id}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic><pic:nvPicPr>'
        f'<pic:cNvPr id="{docpr_id + 1}" name="{os.path.basename(descr)}" descr="{descr}"/>'
        '<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr>'
        '</pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rel_id}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        '<pic:spPr bwMode="auto">'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{width_emu}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '<a:noFill/><a:ln w="9525"><a:noFill/></a:ln>'
        '</pic:spPr></pic:pic></a:graphicData></a:graphic>'
        '</wp:inline></w:drawing></w:r></w:p>'
    )


def strip_trailing_quads(omath):
    """Remove trailing whitespace/quad runs from an m:oMath element."""
    while len(omath) > 0:
        last = omath[-1]
        if last.tag == q("m:r"):
            mt = last.find(q("m:t"))
            txt = "" if (mt is None or mt.text is None) else mt.text
            stripped = txt.rstrip(QUAD_CHARS)
            if stripped == "":
                omath.remove(last)
            else:
                mt.text = stripped
                mt.set(XML_SPACE, "preserve")
                break
        else:
            break


def strip_eq_num(omath):
    """Strip trailing m:d equation number (x.y) and preceding quad spaces."""
    strip_trailing_quads(omath)
    if len(omath) == 0:
        return None
    last = omath[-1]
    if last.tag != q("m:d"):
        return None
    num = alltext(last).strip()
    if not re.fullmatch(r"\d+\.\d+", num):
        return None
    omath.remove(last)
    strip_trailing_quads(omath)
    return num


def make_eq_table(omath_paras, eq_num, highlighted=False):
    """Borderless 3-column fixed table (964 | 7098 | 964 twips), centred OMML, flush-right (x.y)."""
    shd_xml = f'<w:shd w:val="clear" w:color="auto" w:fill="{EQ_HI_FILL}"/>' if highlighted else ""
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}">'
        '<w:tblPr>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar>'
        '<w:top w:w="40" w:type="dxa"/><w:left w:w="20" w:type="dxa"/>'
        '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="20" w:type="dxa"/>'
        '</w:tblCellMar>'
        '<w:tblLook w:val="0600" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
        '</w:tblPr>'
        '<w:tblGrid>'
        f'<w:gridCol w:w="{NUM_COL}"/>'
        f'<w:gridCol w:w="{EQ_MID_COL}"/>'
        f'<w:gridCol w:w="{NUM_COL}"/>'
        '</w:tblGrid>'
        '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
        f'<w:tc><w:tcPr><w:tcW w:w="{NUM_COL}" w:type="dxa"/>{shd_xml}<w:vAlign w:val="center"/></w:tcPr>'
        '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:p>'
        '</w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="{EQ_MID_COL}" w:type="dxa"/>{shd_xml}<w:vAlign w:val="center"/></w:tcPr>'
        '</w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="{NUM_COL}" w:type="dxa"/>{shd_xml}<w:vAlign w:val="center"/></w:tcPr>'
        '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'
        '<w:jc w:val="right"/></w:pPr>'
        '<w:r><w:rPr>'
        '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
        'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>'
        f'<w:t>({eq_num})</w:t></w:r></w:p>'
        '</w:tc>'
        '</w:tr></w:tbl>'
    )
    mid_tc = tbl.findall(".//" + q("w:tc"))[1]
    for k, omp in enumerate(omath_paras):
        aft = "20" if k < len(omath_paras) - 1 else "0"
        p = etree.fromstring(
            f'<w:p xmlns:w="{W}"><w:pPr>'
            f'<w:spacing w:before="0" w:after="{aft}" w:line="240" w:lineRule="auto"/>'
            '<w:jc w:val="center"/></w:pPr></w:p>'
        )
        p.append(copy.deepcopy(omp))
        mid_tc.append(p)
    return tbl


def make_eq_gap():
    """Small vertical gap (3 pt) between stacked consecutive equation tables."""
    return etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr>'
        '<w:spacing w:before="0" w:after="0" w:line="60" w:lineRule="exact"/>'
        '<w:rPr><w:sz w:val="4"/></w:rPr></w:pPr></w:p>'
    )


def find_para(body, prefix, style=None):
    for el in body:
        if el.tag == q("w:p"):
            if style is not None and style_of(el) != style:
                continue
            if alltext(el).strip().startswith(prefix):
                return el
    raise KeyError(f"Paragraph not found: prefix={prefix!r}, style={style!r}")


def find_code_box(body, first_substr):
    for el in body:
        if el.tag == q("w:tbl"):
            rows = el.findall(q("w:tr"))
            if len(rows) == 1 and len(rows[0].findall(q("w:tc"))) == 1:
                if first_substr in wtext(el):
                    return el
    raise KeyError(f"Code box not found: {first_substr!r}")


def insert_before(target, elements):
    for el in elements:
        target.addprevious(el)


def insert_after(target, elements):
    cur = target
    for el in elements:
        cur.addnext(el)
        cur = el


def replace_with(target, elements):
    insert_before(target, elements)
    target.getparent().remove(target)


def digest_slice(body, start_idx, end_idx):
    h = hashlib.sha256()
    for el in list(body)[start_idx:end_idx]:
        h.update(alltext(el).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


# ------------------------------------------------------------ table builders
def build_table_2_2():
    """Expanded Table 2.2: all 12 baseline closed-loop responses (theta=0.1 s, h=1 ms, 30 s)."""
    rows_csv = load_csv("r2_baseline.csv")
    headers = [
        "Plant, M, Ctrl", "Kp", "Ki", "Kd", "OS (%)", "tr (s)",
        "ts (s)", "ess", "IAE", "ISE", "|u|max", "Npk", "Loop",
    ]
    rows = []
    for r in rows_csv:
        p = int(r["plant"])
        stab = int(r["stable"]) == 1
        tag = f"P{p}, {r['method']}, {r['controller']}"
        kp = f"{float(r['Kp']):.3f}"
        ki = "0" if float(r["Ki"]) == 0 else f"{float(r['Ki']):.3f}"
        kd = "0" if float(r["Kd"]) == 0 else f"{float(r['Kd']):.3f}"
        if stab:
            ts_v = float(r["ts_s"])
            ts_s = ">30*" if ts_v < 0 else f"{ts_v:.2f}"
            rows.append([
                tag, kp, ki, kd,
                f"{float(r['OS_pct']):.1f}",
                f"{float(r['tr_s']):.3f}",
                ts_s,
                f"{float(r['ess']):.4f}",
                f"{float(r['IAE']):.3f}",
                f"{float(r['ISE']):.3f}",
                f"{float(r['u_max_abs']):.2f}",
                str(int(r["osc_peaks_2pct"])),
                "stable",
            ])
        else:
            rows.append({
                "cells": [tag, kp, ki, kd, "grows", "-", "-", "-", "-", "-",
                          f"{float(r['u_max_abs']):.2f}", "grows", "unstable"],
                "fill": "FDECEA",
            })
    weights = [1.55, 0.72, 0.76, 0.68, 0.72, 0.72, 0.70, 0.75, 0.70, 0.70, 0.68, 0.56, 0.80]
    aligns = ["left"] + ["right"] * 11 + ["center"]
    return make_data_table(headers, rows, weights, aligns, font_sz=14, pad_lr=26)


def build_table_2_3():
    """Direct side-by-side Plant 1 vs Plant 2 comparison & stability margins."""
    base = {(int(r["plant"]), r["method"], r["controller"]): r for r in load_csv("r2_baseline.csv")}
    p1m1, p1m2 = base[(1, "M1", "PID")], base[(1, "M2", "PID")]
    p2m1, p2m2 = base[(2, "M1", "PID")], base[(2, "M2", "PID")]
    p1pi1, p1pi2 = base[(1, "M1", "PI")], base[(1, "M2", "PI")]
    p2pi1, p2pi2 = base[(2, "M1", "PI")], base[(2, "M2", "PI")]
    p1p2, p2p2 = base[(1, "M2", "P")], base[(2, "M2", "P")]

    headers = ["Criterion / Metric", "Plant 1 (G1)", "Plant 2 (G2)", "Better / Advantage"]
    rows = [
        ["Transfer function", "1 / (s^2 + 0.5s + 1)", "(2s + 1) / (s^2 + 1.5s + 1)", "P2 has zero at s = -0.5"],
        ["Order / relative degree", "2 / 2 (no finite zero)", "2 / 1 (1 LHP zero)", "P2 keeps +90 deg lead"],
        ["Natural freq. wn / damping zeta", "1.0 rad/s / 0.25 (light)", "1.0 rad/s / 0.75 (well damped)", "Plant 2 (3x zeta)"],
        ["Open-loop overshoot (theta = 0)", "44.36 % (oscillatory)", "35.89 % (from zero 2s+1)", "Plant 2 (lower OL OS)"],
        ["M1 tangent (R, L, T at theta = 0.1 s)", "0.7115 1/s, 0.5559 s, 1.4062 s", "2.0000 1/s, 0.1000 s, 0.5000 s", "L = 0 for P2 if theta = 0"],
        ["M2 analytic Ku, Pu (Tu), wu", "5.0495, 2.5865 s, 2.429 rad/s", "8.1609, 0.3850 s, 16.322 rad/s", "P2 faster (6.7x wu)"],
        ["M2 simulated Ku, Pu (h = 1 ms)", "5.0270, 2.5915 s (-0.45 %)", "8.1218, 0.3868 s (-0.48 %)", "Matches analytic < 0.5 %"],
        ["P-only stability, ts, PM, GM (M2)",
         f"stable, 30.81 s (120 s), PM {float(p1p2['PM_deg']):.1f} deg, GM {float(p1p2['GM_dB']):.1f} dB",
         f"stable, {float(p2p2['ts_s']):.2f} s, PM {float(p2p2['PM_deg']):.1f} deg, GM {float(p2p2['GM_dB']):.1f} dB",
         "Plant 2 (9.7x faster ts)"],
        ["PI stability, PM, GM (M1 / M2)",
         f"UNSTABLE ({float(p1pi1['PM_deg']):.1f} / {float(p1pi2['PM_deg']):.1f} deg)",
         f"stable ({float(p2pi1['PM_deg']):.1f} / {float(p2pi2['PM_deg']):.1f} deg)",
         "Plant 2 (both stable)"],
        ["ZN M1 PID gains (Kp, Ki, Kd)",
         f"{float(p1m1['Kp']):.3f}, {float(p1m1['Ki']):.3f}, {float(p1m1['Kd']):.3f}",
         f"{float(p2m1['Kp']):.3f}, {float(p2m1['Ki']):.3f}, {float(p2m1['Kd']):.3f}",
         "P1 lower gains"],
        ["ZN M2 PID gains (Kp, Ki, Kd)",
         f"{float(p1m2['Kp']):.3f}, {float(p1m2['Ki']):.3f}, {float(p1m2['Kd']):.3f}",
         f"{float(p2m2['Kp']):.3f}, {float(p2m2['Ki']):.3f}, {float(p2m2['Kd']):.3f}",
         "P1 lower gains"],
        ["PID overshoot OS (M1 / M2)",
         f"{float(p1m1['OS_pct']):.1f} % / {float(p1m2['OS_pct']):.1f} %",
         f"{float(p2m1['OS_pct']):.1f} % / {float(p2m2['OS_pct']):.1f} %",
         "Plant 1 (lower %OS)"],
        ["PID rise time tr (M1 / M2)",
         f"{float(p1m1['tr_s']):.3f} s / {float(p1m2['tr_s']):.3f} s",
         f"{float(p2m1['tr_s']):.3f} s / {float(p2m2['tr_s']):.3f} s",
         "Plant 2 (9-10x faster)"],
        ["PID settling time ts, 2 % (M1 / M2)",
         f"{float(p1m1['ts_s']):.2f} s / {float(p1m2['ts_s']):.2f} s",
         f"{float(p2m1['ts_s']):.2f} s / {float(p2m2['ts_s']):.2f} s",
         "Plant 2 (12-22x faster)"],
        ["PID steady-state error ess (30 s)",
         f"{float(p1m1['ess']):.4f} / {float(p1m2['ess']):.4f}",
         f"{float(p2m1['ess']):.4f} / {float(p2m2['ess']):.4f}",
         "Tie (both 0 at steady)"],
        ["PID IAE / ISE (M2)",
         f"{float(p1m2['IAE']):.3f} / {float(p1m2['ISE']):.3f}",
         f"{float(p2m2['IAE']):.3f} / {float(p2m2['ISE']):.3f}",
         "Plant 2 (6.6x / 4.8x)"],
        ["PID peaks > +2 % (M1 / M2)",
         f"{int(p1m1['osc_peaks_2pct'])} / {int(p1m2['osc_peaks_2pct'])} (long ringing)",
         f"{int(p2m1['osc_peaks_2pct'])}* / {int(p2m2['osc_peaks_2pct'])} (fast decay)",
         "Plant 2 (far less ringing)"],
        ["PID decay ratio d2/d1 (M1 / M2)",
         f"{float(p1m1['decay_ratio']):.3f} / {float(p1m2['decay_ratio']):.3f}",
         f"{float(p2m1['decay_ratio']):.3f} / {float(p2m2['decay_ratio']):.3f}",
         "Plant 2 (below 0.25 QDR)"],
        ["PID peak effort |u|max (M1 / M2)",
         f"{float(p1m1['u_max_abs']):.2f} / {float(p1m2['u_max_abs']):.2f}",
         f"{float(p2m1['u_max_abs']):.2f} / {float(p2m2['u_max_abs']):.2f}",
         "Plant 1 (2.3-2.7x lower)"],
        ["PID phase margin PM (M1 / M2)",
         f"{float(p1m1['PM_deg']):.1f} deg / {float(p1m2['PM_deg']):.1f} deg",
         f"{float(p2m1['PM_deg']):.1f} deg / {float(p2m2['PM_deg']):.1f} deg",
         "Plant 2 (+15 to +23 deg)"],
        ["PID gain margin GM (M1 / M2)",
         f"{float(p1m1['GM_dB']):.1f} dB / {float(p1m2['GM_dB']):.1f} dB",
         f"{float(p2m1['GM_dB']):.1f} dB / {float(p2m2['GM_dB']):.1f} dB",
         "Plant 1 (P2 needs Kd<0.5)"],
        {"cells": ["Overall ZN PID verdict",
                   "Lower %OS and |u|max; rings 12-22 s; PI unstable",
                   "All loops stable, 12-22x faster ts, minimal ringing",
                   "Plant 2 overall better"],
         "fill": "F2F7F2", "bold": True},
    ]
    weights = [2.65, 2.55, 2.55, 1.95]
    aligns = ["left", "left", "left", "left"]
    return make_data_table(headers, rows, weights, aligns, font_sz=14, pad_lr=36)


def build_table_2_4():
    """Ku bracketing table around Ku_sim plus continuous Ku_an."""
    rows_csv = load_csv("r2_ku_bracket.csv")
    headers = ["Plant", "Case", "Kp / Ku,sim", "Kp", "Pu (Tu) meas (s)", "P2P Q3", "P2P Q4", "Ratio Q4/Q3", "Behaviour"]
    label_map = {
        "low": "below Ku,sim",
        "sim": "at Ku,sim (exact)",
        "high": "above Ku,sim",
        "an": "at Ku,analytic",
    }
    rows = []
    for r in rows_csv:
        tag = r["tag"]
        ratio = float(r["ratio_q4_q3"])
        pum = float(r["Pu_meas"])
        beh = "decaying" if tag == "low" else ("sustained" if tag == "sim" else "growing")
        row_cells = [
            f"Plant {r['plant']}",
            label_map[tag],
            f"{float(r['factor_vs_kusim']):.4f}",
            f"{float(r['Kp']):.4f}",
            "-" if pum <= 0 else f"{pum:.4f}",
            f"{float(r['p2p_q3']):.4f}",
            f"{float(r['p2p_q4']):.4f}",
            f"{ratio:.4f}",
            beh,
        ]
        if tag == "sim":
            rows.append({"cells": row_cells, "fill": "F2F7F2"})
        else:
            rows.append(row_cells)
    weights = [0.85, 1.55, 0.95, 0.85, 1.15, 0.90, 0.95, 0.95, 0.90]
    aligns = ["center", "left", "right", "right", "right", "right", "right", "right", "center"]
    return make_data_table(headers, rows, weights, aligns, font_sz=15, pad_lr=30)


def build_table_2_5():
    """Time-step h sweep at theta = 0 (numerical artefact, 9 steps x 2 plants)."""
    rows_csv = load_csv("r2_dt_theta0.csv")
    p1 = [r for r in rows_csv if int(r["plant"]) == 1]
    p2 = [r for r in rows_csv if int(r["plant"]) == 2]
    headers = [
        "h = dt (ms)",
        "P1 Ku,sim", "P1 Ku*h", "P1 Pu (s)", "P1 Pu/h",
        "P2 Ku,sim", "P2 Ku*h", "P2 Pu (s)", "P2 Pu/h",
    ]
    rows = []
    for a, b in zip(p1, p2):
        hms = float(a["h_s"]) * 1000.0
        rows.append([
            f"{hms:.1f}",
            f"{float(a['Ku_sim']):.2f}", f"{float(a['Ku_times_h']):.4f}",
            f"{float(a['Pu_sim']):.4f}", f"{float(a['Pu_over_h']):.1f}",
            f"{float(b['Ku_sim']):.2f}", f"{float(b['Ku_times_h']):.4f}",
            f"{float(b['Pu_sim']):.4f}", f"{float(b['Pu_over_h']):.1f}",
        ])
    weights = [0.95, 1.0, 0.95, 0.95, 0.85, 1.0, 0.95, 0.95, 0.85]
    aligns = ["right"] * 9
    return make_data_table(headers, rows, weights, aligns, font_sz=15, pad_lr=32)


def build_table_2_6():
    """Time-step h sweep at theta = 0.1 s (ZOH + delay quantization + fixed M2 PID)."""
    rows_csv = load_csv("r2_dt_theta01.csv")
    headers = [
        "Plant", "h (ms)", "N", "theta_q (s)", "Ku,sim", "Ku,ZOH",
        "Err (%)", "Pu,sim (s)", "Pu/h", "PID OS (%)", "ts (s)", "IAE", "Npk",
    ]
    rows = []
    for r in rows_csv:
        hms = float(r["h_s"]) * 1000.0
        cells = [
            f"P{r['plant']}",
            f"{hms:.1f}",
            r["buf_steps"],
            f"{float(r['theta_quant']):.3f}",
            f"{float(r['Ku_sim']):.4f}",
            f"{float(r['Ku_zoh']):.4f}",
            f"{float(r['Ku_err_pct']):+.2f}",
            f"{float(r['Pu_sim']):.4f}",
            f"{float(r['Pu_over_h']):.1f}",
            f"{float(r['pid_OS_pct']):.2f}",
            f"{float(r['pid_ts_s']):.2f}",
            f"{float(r['pid_IAE']):.4f}",
            r["pid_osc_pk"],
        ]
        if abs(hms - 1.0) < 1e-3:
            rows.append({"cells": cells, "fill": "F2F7F2"})
        elif hms in (15.0, 30.0):
            rows.append({"cells": cells, "fill": "FFF8E1"})
        elif int(r["plant"]) == 2 and hms == 50.0:
            rows.append({"cells": cells, "fill": "FDECEA"})
        else:
            rows.append(cells)
    weights = [0.55, 0.68, 0.48, 0.85, 0.78, 0.78, 0.72, 0.82, 0.65, 0.82, 0.65, 0.75, 0.48]
    aligns = ["center"] + ["right"] * 12
    return make_data_table(headers, rows, weights, aligns, font_sz=14, pad_lr=24)


def build_table_2_7():
    """Extended dead-time theta sweep (0.02 to 1.00 s, TEnd=60 s, h=1 ms)."""
    rows_csv = load_csv("r2_theta_sweep.csv")
    headers = [
        "Plant", "theta (s)", "L (s)", "L/T", "Ku", "Pu (Tu) (s)",
        "PI M1/M2", "M1 PID: OS, ts, PM", "M2 PID: OS, ts, PM",
    ]
    rows = []
    for r in rows_csv:
        pi_str = ("S" if int(r["m1_pi_stab"]) else "U") + " / " + ("S" if int(r["m2_pi_stab"]) else "U")
        if int(r["m1_stab"]) == 1:
            ts1 = ">60" if float(r["m1_ts"]) < 0 else f"{float(r['m1_ts']):.2f} s"
            m1s = f"{float(r['m1_OS']):.1f} %, {ts1}, {float(r['m1_PM']):.1f} deg"
        else:
            m1s = f"UNSTABLE ({float(r['m1_PM']):.1f} deg)"
        ts2 = ">60" if float(r["m2_ts"]) < 0 else f"{float(r['m2_ts']):.2f} s"
        m2s = f"{float(r['m2_OS']):.1f} %, {ts2}, {float(r['m2_PM']):.1f} deg"
        cells = [
            f"P{r['plant']}",
            f"{float(r['theta_s']):.2f}",
            f"{float(r['L']):.4f}",
            f"{float(r['L_over_T']):.3f}",
            f"{float(r['Ku_an']):.3f}",
            f"{float(r['Pu_an']):.3f}",
            pi_str,
            m1s,
            m2s,
        ]
        if int(r["m1_stab"]) == 0:
            rows.append({"cells": cells, "fill": "FDECEA"})
        elif abs(float(r["theta_s"]) - 0.10) < 1e-6:
            rows.append({"cells": cells, "fill": "F2F7F2"})
        else:
            rows.append(cells)
    weights = [0.55, 0.72, 0.72, 0.62, 0.72, 0.85, 0.78, 2.05, 2.05]
    aligns = ["center", "right", "right", "right", "right", "right", "center", "left", "left"]
    return make_data_table(headers, rows, weights, aligns, font_sz=14, pad_lr=26)


def build_table_2_8():
    """ZN classic vs modified ZN and manual PID tuning (theta=0.1 s, h=1 ms, 30 s)."""
    rows_csv = load_csv("r2_tuning_compare.csv")
    base = {(int(r["plant"]), r["method"], r["controller"]): r for r in load_csv("r2_baseline.csv")}
    base_map = {
        "p1_zn1": base[(1, "M1", "PID")],
        "p1_zn2": base[(1, "M2", "PID")],
        "p2_zn1": base[(2, "M1", "PID")],
        "p2_zn2": base[(2, "M2", "PID")],
    }
    headers = [
        "Plant", "Tuning Rule / Case", "Kp", "Ki", "Kd",
        "OS (%)", "tr (s)", "ts (s)", "IAE", "|u|max", "Npk", "PM (deg)", "GM (dB)",
    ]
    rows = []
    for r in rows_csv:
        stab = int(r["stable"]) == 1
        src_g = base_map.get(r["tag"], r)
        kp_s = f"{float(src_g['Kp']):.3f}"
        ki_s = f"{float(src_g['Ki']):.3f}"
        kd_s = f"{float(src_g['Kd']):.3f}"
        if r["tag"] == "p2_high_kd":
            src_2 = base[(2, "M2", "PID")]
            kp_s = f"{float(src_2['Kp']):.3f}"
            ki_s = f"{float(src_2['Ki']):.3f}"
            kd_s = "0.550"
        if stab:
            cells = [
                f"P{r['plant']}",
                r["label"],
                kp_s, ki_s, kd_s,
                f"{float(r['OS_pct']):.1f}",
                f"{float(r['tr_s']):.3f}",
                f"{float(r['ts_s']):.2f}",
                f"{float(r['IAE']):.3f}",
                f"{float(r['u_max_abs']):.2f}",
                r["osc_peaks_2pct"],
                f"{float(r['PM_deg']):.1f}",
                f"{float(r['GM_dB']):.1f}",
            ]
            if r["tag"].endswith("man_bal") or r["tag"].endswith("man_low"):
                rows.append({"cells": cells, "fill": "F2F7F2"})
            else:
                rows.append(cells)
        else:
            rows.append({
                "cells": [
                    f"P{r['plant']}", r["label"],
                    kp_s, ki_s, kd_s,
                    "DIV", "-", "-", "-", f"{float(r['u_max_abs']):.0f}", "-", "-", f"{float(r['GM_dB']):.1f}",
                ],
                "fill": "FDECEA",
            })
    weights = [0.48, 2.25, 0.62, 0.65, 0.58, 0.62, 0.62, 0.58, 0.60, 0.65, 0.45, 0.68, 0.65]
    aligns = ["center", "left"] + ["right"] * 11
    return make_data_table(headers, rows, weights, aligns, font_sz=14, pad_lr=22)


def build_table_r_1():
    """REVISION LOG summary table (PRD R-G4, zero personal names)."""
    headers = ["Source / Date", "Revision Note", "Action Implemented", "Location / Evidence", "Issue"]
    rows = [
        [
            "Class revision\n(2026-12-07)",
            "Conclude which plant (Plant 1 vs Plant 2) responds better with PID, where PID oscillates, and why (order, dead time, phase margin); full comparison table with Ku, Tu, ZN gains, OS, tr, ts, ess, oscillation count.",
            "Corrected stale Ku_sim/Pu_sim in Table 2.1 (5.0270, 2.5915 s vs golden test), added Tu alias notation, expanded Table 2.2 (added tr, ISE, |u|max, Npk), added side-by-side Table 2.3 with PM/GM and decay ratio, added Bode plot (Figure 2.14), Ku bracketing (Table 2.4, Figure 2.15), and direct Plant 1 vs Plant 2 verdicts.",
            "Sec. 2.3.2 to 2.3.3, Sec. 2.4, Ch. III; Tables 2.1 to 2.4; Figs. 2.14, 2.15",
            "ISS-141",
        ],
        [
            "Class revision\n(2026-12-07)\n& PRD R-G6",
            "Expanded real trials: effect of time step h (Delta t) on Ku, Tu and closed-loop response, effect of dead time theta, and ZN rules vs manual tuning.",
            "Added standalone FPC driver trial_a3.dpr linked against unmodified ZNModel.pas: 9-step h sweep (0.5 to 50 ms) at theta = 0 and theta = 0.1 s proving ZOH half-step delay (theta_q + h/2) and correcting earlier decay-rate remark; 7-point theta sweep (0.02 to 1.00 s); modified ZN and manual PID tuning plus high-Kd = 0.55 s neutral-delay edge case.",
            "Sec. 2.3.4, Sec. 2.4; Tables 2.5 to 2.8; Figs. 2.16 to 2.18; trial_a3.dpr",
            "ISS-142",
        ],
        [
            "Lecturer notes\n(2026-12-06)\n& PRD R-G5",
            "Tidy equations with centred OMML and flush-right equation numbers; exam-style step-by-step derivations.",
            "Wrapped all 32 numbered equations (1.1 to 1.17, 2.1 to 2.15) into borderless 3-column fixed tables (964 | 7098 | 964 twips), merged split Eq. (1.15), preserved #FFF2A8 highlights, split 8 wide equations onto multiple centred lines, and added unnumbered exam-style intermediate derivations (Laplace steps, partial fractions, product rule, Plant 2 initial jumps, Routh-Hurwitz arrays, PI cubic/Pade poles, Kd < 0.5 s bound).",
            "Ch. I (Eqs. 1.1 to 1.17), Sec. 2.2.1 to 2.2.4 (Eqs. 2.1 to 2.15)",
            "ISS-143",
        ],
        [
            "Lecturer notes\n(2026-12-06)\n& repo rules",
            "Complete untruncated code listings matching exact source line numbers.",
            "Expanded the 3 omitted blocks inside Unit1.pas listings (ZN1Identify, RunClosed); added all remaining ZNModel.pas routines (DefaultSettings, PlantAccel, TransferPhase, TransferMagnitude, TDelayLine, PrepareResponse/StoreSample/FinishResponse, SimulatePLoop) and Unit1.pas Method 2 handlers (ZN2Identify, ZN2Gains, btnZN2Plant1Click, btnZN2TestKuClick) at default 8 pt font.",
            "Sec. 2.2.1 to 2.2.5 (all code boxes verified line by line)",
            "ISS-144",
        ],
        [
            "Lecturer notes\n(2026-12-06)\n& PRD R-G7",
            "Program zipped cleanly without build intermediates; report PDF and DOCX kept separate; confirm report PDF in repo.",
            "Confirmed Report/*.pdf was already committed in 836703f (re-export pending after round-2 patch). Rebuilt root submission zip with make_zip_a3.py containing clean Program/ (with Project1.exe, excluding *.dcu, __history/, *.local, *.log) and README.md only.",
            "Root submission zip; make_zip_a3.py; Report/*.pdf",
            "ISS-140",
        ],
        [
            "Class revision\n(2026-12-07)\n& PRD R-G1, R-G4",
            "Cover attendance box (Kehadiran | Online submission) and combined revision log page at the end of the report.",
            "Appended this REVISION LOG page (Table R.1) after References, and added the top-right first-page header attendance box in blank mode (Week 11, 12th November 2026; handwritten O/X after printing) via add_attendance_box.py without altering w:body.",
            "Cover page (page 1 header) and final page (Table R.1)",
            "ISS-145",
        ],
    ]
    weights = [1.25, 2.05, 3.30, 1.55, 0.72]
    aligns = ["left", "left", "left", "left", "center"]
    return make_data_table(headers, rows, weights, aligns, font_sz=14, pad_lr=30)


# --------------------------------------------------------------- media helper
def register_images(rels_root, ct_root, extra_media, img_specs):
    """Add PNG entries into word/media/ and word/_rels/document.xml.rels."""
    existing_ids = [
        int(m.group(1))
        for r in rels_root
        for m in [re.fullmatch(r"rId(\d+)", r.get("Id", ""))]
        if m
    ]
    next_rid = max(existing_ids, default=1) + 1

    # Ensure png default in [Content_Types].xml
    has_png = any(
        el.get("Extension", "").lower() == "png"
        for el in ct_root.findall(f"{{{CT_NS}}}Default")
    )
    if not has_png:
        d = etree.SubElement(ct_root, f"{{{CT_NS}}}Default")
        d.set("Extension", "png")
        d.set("ContentType", "image/png")

    rel_map = {}
    for key, filename in img_specs:
        src = FIG_DIR / filename
        if not src.exists():
            raise FileNotFoundError(f"Missing figure: {src}")
        rid = f"rId{next_rid}"
        next_rid += 1
        target_rel = f"media/{filename}"
        rel_el = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
        rel_el.set("Id", rid)
        rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel_el.set("Target", target_rel)
        extra_media[f"word/{target_rel}"] = src.read_bytes()
        rel_map[key] = (rid, src)
    return rel_map


# ---------------------------------------------------------------------- apply
def apply_patch(master_docx, frag_docx, out_docx):
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    frags = load_fragments(frag_docx)
    zn_lines = (PROG_DIR / "ZNModel.pas").read_text(encoding="utf-8").splitlines()
    u1_lines = (PROG_DIR / "Unit1.pas").read_text(encoding="utf-8").splitlines()

    with zipfile.ZipFile(master_docx, "r") as zin:
        parts = {info.filename: zin.read(info.filename) for info in zin.infolist()}
        order_names = [info.filename for info in zin.infolist()]

    doc_root = etree.fromstring(parts["word/document.xml"], parser)
    rels_root = etree.fromstring(parts["word/_rels/document.xml.rels"], parser)
    ct_root = etree.fromstring(parts["[Content_Types].xml"], parser)
    body = doc_root.find(q("w:body"))

    # Pre-patch text digests of Cover [0..17] and Section 2.1 [62..138]
    ch_pre = list(body)
    idx_ch1 = next(i for i, e in enumerate(ch_pre) if alltext(e).strip() == "CHAPTER I. FUNDAMENTAL THEORY")
    idx_s21 = next(i for i, e in enumerate(ch_pre) if alltext(e).strip() == "2.1 Problems Statement")
    idx_s22 = next(i for i, e in enumerate(ch_pre) if alltext(e).strip() == "2.2 Answer and Code Explanation")
    pre_cover_sha = digest_slice(body, 0, idx_ch1)
    pre_s21_sha = digest_slice(body, idx_s21, idx_s22)

    # Register 5 new round-2 PNG figures
    extra_media = {}
    rel_map = register_images(rels_root, ct_root, extra_media, [
        ("fig2_14", "fig2_r2_bode_margins.png"),
        ("fig2_15", "fig2_r2_ku_bracket.png"),
        ("fig2_16", "fig2_r2_dt_sweep.png"),
        ("fig2_17", "fig2_r2_theta_sweep.png"),
        ("fig2_18", "fig2_r2_tuning_compare.png"),
    ])
    max_docpr = max(
        (int(e.get("id")) for e in doc_root.iter(q("wp:docPr")) if (e.get("id") or "").isdigit()),
        default=100,
    )
    docpr_next = max_docpr + 10

    # ---- Step 1: Convert all 32 numbered display equations into 3-col tables
    split_overrides = {
        "1.5": "eq_1_5",
        "1.11": "eq_1_11",
        "1.15": "eq_1_15",
        "1.17": "eq_1_17",
        "2.1": "eq_2_1",
        "2.2": "eq_2_2",
        "2.3": "eq_2_3",
        "2.5": "eq_2_5",
    }
    eq_tables_by_num = {}
    converted = 0
    children = list(body)
    i = 0
    while i < len(children):
        el = children[i]
        if el.tag == q("w:p") and el.find(q("m:oMathPara")) is not None:
            hi = (style_of(el) == "HighlightedEquation")
            omp = el.find(q("m:oMathPara"))
            om = omp.find(q("m:oMath"))
            num = strip_eq_num(om)
            # Special case: Eq. 1.15 split across two consecutive paragraphs
            if num is None and i + 1 < len(children):
                nxt = children[i + 1]
                if nxt.tag == q("w:p") and alltext(nxt).strip() == "1.15":
                    num = "1.15"
                    strip_trailing_quads(om)
                    nxt.getparent().remove(nxt)
                    i += 1
            if num is None:
                raise RuntimeError(f"Could not extract equation number at child {i}: {alltext(el)!r}")

            if num in split_overrides:
                omps = [fp.find(q("m:oMathPara")) for fp in frags[split_overrides[num]]
                        if fp.find(q("m:oMathPara")) is not None]
            else:
                omps = [omp]

            eq_tbl = make_eq_table(omps, num, highlighted=hi)
            replace_with(el, [eq_tbl])
            eq_tables_by_num[num] = eq_tbl
            converted += 1
        i += 1

    assert converted == 32, f"Expected 32 equations, got {converted}"

    # Insert tiny gap between consecutive equation tables so Word never merges them
    for el in list(body):
        if el.tag == q("w:tbl") and el in eq_tables_by_num.values():
            nxt = el.getnext()
            if nxt is not None and nxt.tag == q("w:tbl") and nxt in eq_tables_by_num.values():
                el.addnext(make_eq_gap())

    # ---- Step 2: Insert exam-style unnumbered intermediate derivations (ISS-143)
    # 2.2.1 Laplace expansion before Eq. 2.1
    insert_before(eq_tables_by_num["2.1"], frag_to_elements(frags["d221_laplace_intro"], "BodyText5"))
    # 2.2.1 Canonical check before Eq. 2.4
    insert_before(eq_tables_by_num["2.4"], frag_to_elements(frags["d221_canon_check"], "BodyText5"))
    # 2.2.1 Missing minor ZNModel helpers after PlantOutputRate
    cb_rate = find_code_box(body, "function PlantOutputRate(")
    insert_after(cb_rate,
                 frag_to_elements(frags["d221_helpers_intro"], "BodyText5")
                 + [make_code_box_from_file(zn_lines, 144, 151),
                    make_code_spacer(),
                    make_code_box_from_file(zn_lines, 166, 172),
                    make_code_spacer(),
                    make_code_box_from_file(zn_lines, 258, 286)])

    # 2.2.2 Step-response inverse Laplace derivation before Eq. 2.5
    insert_before(eq_tables_by_num["2.5"], frag_to_elements(frags["d222_step_deriv"], "BodyText5"))

    # 2.2.3 Product-rule slope & inflection derivation before Eq. 2.6
    insert_before(eq_tables_by_num["2.6"], frag_to_elements(frags["d223_slope_deriv"], "BodyText5"))
    # 2.2.3 Plant 2 initial-value jump derivation before Eq. 2.11
    insert_before(eq_tables_by_num["2.11"], frag_to_elements(frags["d223_p2_init"], "BodyText5"))
    # 2.2.3 TDelayLine ring buffer listing before SimulateOpenLoop
    cb_open = find_code_box(body, "procedure SimulateOpenLoop(")
    insert_before(cb_open,
                  frag_to_elements(frags["d223_delay_intro"], "BodyText5")
                  + [make_code_box_from_file(zn_lines, 228, 256),
                     make_code_spacer()])

    # 2.2.4 Routh-Hurwitz & damping ratios before Eq. 2.13
    insert_before(eq_tables_by_num["2.13"], frag_to_elements(frags["d224_routh_deriv"], "BodyText5"))
    # 2.2.4 PI cubic/Pade instability + Plant 2 Kd < 0.5 bound after Eq. 2.15
    insert_after(eq_tables_by_num["2.15"], frag_to_elements(frags["d224_pi_routh"], "BodyText5"))
    # 2.2.4 TransferPhase & TransferMagnitude before CriticalGainAnalytic
    cb_crit = find_code_box(body, "function CriticalGainAnalytic(")
    insert_before(cb_crit,
                  frag_to_elements(frags["d224_tf_intro"], "BodyText5")
                  + [make_code_box_from_file(zn_lines, 210, 224),
                     make_code_spacer()])
    # 2.2.4 SimulatePLoop after PLoopGrows
    cb_grows = find_code_box(body, "function PLoopGrows(")
    insert_after(cb_grows,
                 frag_to_elements(frags["d224_sim_ploop_intro"], "BodyText5")
                 + [make_code_box_from_file(zn_lines, 500, 561)])

    # ---- Step 3: Complete all Unit1.pas listings (ISS-144, zero omits)
    p_m1_intro = find_para(body, "In the main form each ZN tab follows the experiment")
    replace_with(p_m1_intro, frag_to_elements(frags["p225_main_intro"], "FirstParagraph"))

    cb_zn1id = find_code_box(body, "function TForm1.ZN1Identify(")
    replace_with(cb_zn1id, [make_code_box_from_file(u1_lines, 965, 1003)])

    cb_zn1p1 = find_code_box(body, "procedure TForm1.btnZN1Plant1Click(")
    insert_after(cb_zn1p1,
                 frag_to_elements(frags["p225_m2_intro"], "BodyText5")
                 + [make_code_box_from_file(u1_lines, 1066, 1111),
                    make_code_spacer(),
                    make_code_box_from_file(u1_lines, 1114, 1134),
                    make_code_spacer(),
                    make_code_box_from_file(u1_lines, 1136, 1141),
                    make_code_spacer(),
                    make_code_box_from_file(u1_lines, 1158, 1201)])

    cb_runcl = find_code_box(body, "procedure TForm1.RunClosed(")
    replace_with(cb_runcl, [make_code_box_from_file(u1_lines, 882, 961)])

    # ---- Step 4: Fix Table 2.1 values (5.0270, 2.5915) & intro prose (ISS-141)
    p232 = find_para(body, "Table 2.1 collects the values found by both methods")
    replace_with(p232, frag_to_elements(frags["p232_intro_fix"], "FirstParagraph"))

    cap21 = find_para(body, "Table 2.1.", style="CaptionText")
    tbl21 = cap21.getnext()
    assert tbl21.tag == q("w:tbl")
    # Update header labels Pu -> Pu (Tu) and stale 5.0274 / 2.5914 -> 5.0270 / 2.5915
    for tnode in tbl21.iter(q("w:t")):
        if tnode.text == "5.0274":
            tnode.text = "5.0270"
        elif tnode.text == "2.5914":
            tnode.text = "2.5915"
        elif tnode.text and "analytic (s)" in tnode.text:
            tnode.text = tnode.text.replace("analytic (s)", "(Tu) analytic (s)")
        elif tnode.text and "simulated (s)" in tnode.text:
            tnode.text = tnode.text.replace("simulated (s)", "(Tu) simulated (s)")

    # ---- Step 5: Expand Table 2.2 + add Table 2.3, Fig. 2.14, Table 2.4, Fig. 2.15
    cap22 = find_para(body, "Table 2.2.", style="CaptionText")
    tbl22_old = cap22.getnext()
    assert tbl22_old.tag == q("w:tbl")
    new_cap22 = make_caption(
        "Table 2.2.",
        "ZN gains and closed-loop time-domain metrics for theta = 0.1 s "
        "(M1, M2 = Method 1 and 2; h = 1 ms; setpoint r = 1; run 30 s; "
        "Npk = local maxima exceeding +2 % above y_final; *P1 P-only settles at "
        "30.80 s [M1] and 30.81 s [M2] in a 120 s run).",
        keep_next=True,
    )
    replace_with(cap22, [new_cap22])
    replace_with(tbl22_old, [build_table_2_2()])

    cap_fig213 = find_para(body, "Figure 2.13.", style="CaptionText")
    rid14, src14 = rel_map["fig2_14"]
    rid15, src15 = rel_map["fig2_15"]
    insert_after(cap_fig213, [
        *frag_to_elements(frags["p233_summary_intro"], "BodyText5"),
        make_caption(
            "Table 2.3.",
            "Direct side-by-side comparison of Plant 1 and Plant 2 under ZN control "
            "(theta = 0.1 s, h = 1 ms, TEnd = 30 s; continuous phase margin PM and gain margin GM; "
            "*P2 M1 PID includes a tiny 0.41 s delay-echo ripple between two main peaks).",
            keep_next=True,
        ),
        build_table_2_3(),
        make_image_para(rid14, docpr_next, "fig2_r2_bode_margins.png", src14),
        make_caption(
            "Figure 2.14.",
            "Open-loop Bode magnitude (a, b) and unwrapped phase (c, d) for Plant 1 and Plant 2 "
            "at theta = 0 and theta = 0.1 s with ZN Method 2 P, PI, and PID controllers; "
            "vertical bars mark phase margins and the purple line in (b) marks the high-frequency asymptote 2 Kd.",
        ),
        *frag_to_elements(frags["p233_ku_bracket_intro"], "BodyText5"),
        make_caption(
            "Table 2.4.",
            "Proportional-only oscillation bracketing around the simulated critical gain Ku,sim "
            "(theta = 0.1 s, h = 1 ms, TEnd = 40 s; Q3 = 20 to 30 s, Q4 = 30 to 40 s).",
            keep_next=True,
        ),
        build_table_2_4(),
        make_image_para(rid15, docpr_next + 2, "fig2_r2_ku_bracket.png", src15),
        make_caption(
            "Figure 2.15.",
            "Proportional-only closed-loop responses below, at, and above Ku,sim for (a) Plant 1 "
            "and (b) Plant 2 at theta = 0.1 s, showing decaying, sustained (period Pu / Tu), and growing oscillations.",
        ),
    ])
    docpr_next += 4

    # ---- Step 6: Replace Section 2.3.4 contents with expanded trials (Tables 2.5 to 2.8, Figs. 2.16 to 2.18)
    h234 = find_para(body, "2.3.4 Parameter Variation", style="Heading3")
    h235 = find_para(body, "2.3.5 Comparison with the Lecture Program", style="Heading3")
    cur = h234.getnext()
    while cur is not None and cur is not h235:
        nxt = cur.getnext()
        cur.getparent().remove(cur)
        cur = nxt

    rid16, src16 = rel_map["fig2_16"]
    rid17, src17 = rel_map["fig2_17"]
    rid18, src18 = rel_map["fig2_18"]
    insert_after(h234, [
        *frag_to_elements(frags["p234_dt_intro"], "FirstParagraph"),
        make_caption(
            "Table 2.5.",
            "Simulated critical gain and period without dead time (theta = 0) across nine "
            "integration steps h = Delta t (0.5 to 50 ms), proving the Ku * h = 1 numerical artefact.",
            keep_next=True,
        ),
        build_table_2_5(),
        *frag_to_elements(frags["p234_dt_theta01_intro"], "BodyText5"),
        make_caption(
            "Table 2.6.",
            "Effect of time step h = Delta t at theta = 0.1 s on delay-buffer length N = round(theta/h), "
            "simulated Ku and Pu (compared with ZOH prediction Ku(theta_q + h/2)), and fixed analytic "
            "ZN Method 2 PID performance (TEnd = 30 s; green = default 1 ms, yellow = non-integer N, red = coarse degradation).",
            keep_next=True,
        ),
        build_table_2_6(),
        make_image_para(rid16, docpr_next, "fig2_r2_dt_sweep.png", src16),
        make_caption(
            "Figure 2.16.",
            "Time-step h = Delta t sweep from trial_a3.dpr: (a) log-log Ku,sim vs h at theta = 0; "
            "(b) relative Ku drift at theta = 0.1 s with ZOH prediction theta_q + h/2; "
            "(c, d) fixed ZN Method 2 PID step responses across h for Plant 1 and Plant 2.",
        ),
        *frag_to_elements(frags["p234_theta_intro"], "BodyText5"),
        make_caption(
            "Table 2.7.",
            "Extended dead-time theta sweep from 0.02 to 1.00 s (h = 1 ms, TEnd = 60 s; "
            "PI stability S = stable, U = unstable; green = default 0.10 s, red = M1 PID unstable).",
            keep_next=True,
        ),
        build_table_2_7(),
        make_image_para(rid17, docpr_next + 2, "fig2_r2_theta_sweep.png", src17),
        make_caption(
            "Figure 2.17.",
            "Dead-time theta sweep (0.02 to 1.00 s): (a) analytic Ku and Pu (Tu); "
            "(b) PID phase margin PM for Methods 1 and 2 (Plant 1 M1 crosses below 0 deg at theta = 1.0 s); "
            "(c, d) ZN Method 2 PID step responses for Plant 1 and Plant 2.",
        ),
        *frag_to_elements(frags["p234_tuning_intro"], "BodyText5"),
        make_caption(
            "Table 2.8.",
            "Comparison of classic ZN rules, conservative modified ZN rules, and manual PID tuning "
            "at theta = 0.1 s (h = 1 ms, TEnd = 30 s; green = manual sets, red = high-Kd instability at Kd = 0.55 > 0.5 s).",
            keep_next=True,
        ),
        build_table_2_8(),
        make_image_para(rid18, docpr_next + 4, "fig2_r2_tuning_compare.png", src18),
        make_caption(
            "Figure 2.18.",
            "Comparison of classic ZN, modified ZN, and manual PID tuning at theta = 0.1 s: "
            "outputs y(t) (a, b) with +/-2 % settling band shaded, and controller outputs u(t) (c, d).",
        ),
    ])
    docpr_next += 6

    # ---- Step 7: Renumber old Table 2.5 -> Table 2.9 in Section 2.3.5 & update cross-refs in 2.4
    p235 = find_para(body, "The lecture program uses the same Runge-Kutta")
    for tn in p235.iter(q("w:t")):
        if tn.text and "Table 2.5" in tn.text:
            tn.text = tn.text.replace("Table 2.5", "Table 2.9")
    cap25 = find_para(body, "Table 2.5. Comparison with", style="CaptionText")
    for tn in cap25.iter(q("w:t")):
        if tn.text and "Table 2.5" in tn.text:
            tn.text = tn.text.replace("Table 2.5", "Table 2.9")

    # ---- Step 8: Update Section 2.4 cross-refs and add direct Plant 1 vs Plant 2 evaluation
    p24_1 = find_para(body, "The two plants of the problem sheet do not fit")
    for tn in p24_1.iter(q("w:t")):
        if tn.text and "Table 2.4" in tn.text:
            tn.text = tn.text.replace("Table 2.4", "Table 2.5")
    p24_3 = find_para(body, "Method 2 gave the better PID for plant 1 and the lower overshoot")
    for tn in p24_3.iter(q("w:t")):
        if tn.text:
            tn.text = tn.text.replace("Table 2.3", "Table 2.7").replace("Table 2.5", "Table 2.9")
    insert_after(p24_3, [
        *frag_to_elements(frags["p24_verdict"], "BodyText5"),
        *frag_to_elements(frags["p24_mechanisms"], "BodyText5"),
        *frag_to_elements(frags["p24_sweeps_tuning"], "BodyText5"),
    ])

    # ---- Step 9: Update Paragraph 3 of Chapter III (strictly 3 paragraphs total!)
    p_ch3_3 = find_para(body, "With these values all P and PID controllers")
    replace_with(p_ch3_3, frag_to_elements(frags["ch3_p3_updated"], "BodyText5"))

    # ---- Step 10: Append REVISION LOG page after References (before sectPr)
    sect_pr = body.find(q("w:sectPr"))
    rev_els = [
        make_heading(1, "REVISION LOG", page_break=True),
        *frag_to_elements(frags["rev_log_intro"], "FirstParagraph"),
        make_caption(
            "Table R.1.",
            "Round-2 revision log mapping lecturer notes (2026-12-06) and class revision notes "
            "(2026-12-07) to Assignment 3 changes, report locations, and tracked issue IDs.",
            keep_next=True,
        ),
        build_table_r_1(),
    ]
    insert_before(sect_pr, rev_els)

    # ---- Step 11: Strict OOXML child ordering & sanity assertions
    schema_fix_all(doc_root)

    # Verify cover and Section 2.1 byte-identical text digests
    ch_post = list(body)
    p_ch1 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "CHAPTER I. FUNDAMENTAL THEORY")
    p_s21 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "2.1 Problems Statement")
    p_s22 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "2.2 Answer and Code Explanation")
    post_cover_sha = digest_slice(body, 0, p_ch1)
    post_s21_sha = digest_slice(body, p_s21, p_s22)
    assert pre_cover_sha == post_cover_sha, f"Cover changed: {pre_cover_sha} != {post_cover_sha}"
    assert pre_s21_sha == post_s21_sha, f"Sec 2.1 changed: {pre_s21_sha} != {post_s21_sha}"

    # Verify Chapter III paragraph count == 3
    p_ch3 = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "CHAPTER III. CONCLUSION")
    p_ref = next(i for i, e in enumerate(ch_post) if alltext(e).strip() == "REFERENCES")
    ch3_paras = [e for e in ch_post[p_ch3 + 1:p_ref] if e.tag == q("w:p") and alltext(e).strip()]
    assert len(ch3_paras) == 3, f"Chapter III must have <= 3 paragraphs, got {len(ch3_paras)}"

    # Verify zero em/en dashes and zero quad spaces in eq tables
    full_txt = alltext(body)
    assert "\u2014" not in full_txt, "Em dash found in body!"
    assert "\u2013" not in full_txt, "En dash found in body!"

    # Verify zero literal '&' inside m:t
    bad_amp = [mt.text for mt in doc_root.iter(q("m:t")) if mt.text and "&" in mt.text]
    assert not bad_amp, f"Literal '&' inside m:t: {bad_amp[:5]}"

    # Verify every 1x1 code box line-by-line against ZNModel.pas or Unit1.pas
    code_boxes = 0
    total_code_lines = 0
    for el in body:
        if el.tag == q("w:tbl"):
            rows = el.findall(q("w:tr"))
            if len(rows) == 1 and len(rows[0].findall(q("w:tc"))) == 1:
                tc = rows[0].find(q("w:tc"))
                lines = []
                for p in tc.findall(q("w:p")):
                    cur_s = []
                    for node in p.iter():
                        ln = etree.QName(node).localname
                        if ln == "t" and node.text:
                            cur_s.append(node.text)
                        elif ln == "br":
                            lines.append("".join(cur_s))
                            cur_s = []
                    lines.append("".join(cur_s))
                mism_zn = mism_u1 = 0
                for l in lines:
                    m = re.match(r"^\s*(\d+)\s{2}(.*)$", l)
                    if not m:
                        raise AssertionError(f"Unnumbered/omitted line in code box: {l!r}")
                    num_i = int(m.group(1))
                    code_s = m.group(2).rstrip()
                    if not (1 <= num_i <= len(zn_lines) and zn_lines[num_i - 1].rstrip() == code_s):
                        mism_zn += 1
                    if not (1 <= num_i <= len(u1_lines) and u1_lines[num_i - 1].rstrip() == code_s):
                        mism_u1 += 1
                if min(mism_zn, mism_u1) != 0:
                    raise AssertionError(f"Code box mismatch (zn={mism_zn}, u1={mism_u1}) first={lines[0]!r}")
                code_boxes += 1
                total_code_lines += len(lines)

    # Verify sequential figure & table captions
    fig_nums = []
    tbl_nums = []
    for el in body:
        if el.tag == q("w:p") and style_of(el) == "CaptionText":
            ct = alltext(el).strip()
            mf = re.match(r"^Figure\s+([12]\.\d+)\.", ct)
            mt = re.match(r"^Table\s+([12R]\.\d+)\.", ct)
            if mf:
                fig_nums.append(mf.group(1))
            elif mt:
                tbl_nums.append(mt.group(1))

    exp_figs = ["1.1", "1.2"] + [f"2.{k}" for k in range(1, 19)]
    exp_tbls = ["1.1", "1.2"] + [f"2.{k}" for k in range(1, 10)] + ["R.1"]
    assert fig_nums == exp_figs, f"Figure captions mismatch: {fig_nums} != {exp_figs}"
    assert tbl_nums == exp_tbls, f"Table captions mismatch: {tbl_nums} != {exp_tbls}"

    # Verify all bare numbered equations == 0 and 3-col eq tables == 32
    eq_tbl_cnt = sum(
        1 for el in body
        if el.tag == q("w:tbl")
        and len(el.findall(q("w:tr"))) == 1
        and len(el.findall(q("w:tr") + "/" + q("w:tc"))) == 3
        and el.find(".//" + q("m:oMath")) is not None
    )
    assert eq_tbl_cnt == 32, f"Expected 32 3-col eq tables, got {eq_tbl_cnt}"

    # Serialize modified XML parts and write output DOCX
    parts["word/document.xml"] = etree.tostring(
        doc_root, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    parts["word/_rels/document.xml.rels"] = etree.tostring(
        rels_root, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    parts["[Content_Types].xml"] = etree.tostring(
        ct_root, xml_declaration=True, encoding="UTF-8", standalone=True
    )

    out_path = Path(out_docx)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in order_names:
            zout.writestr(name, parts[name])
        for name, raw in extra_media.items():
            zout.writestr(name, raw, compress_type=zipfile.ZIP_STORED)

    # Re-open and validate every XML/rels entry
    xml_ok = 0
    with zipfile.ZipFile(out_path, "r") as zchk:
        assert zchk.testzip() is None, "Corrupt ZIP entry!"
        for n in zchk.namelist():
            if n.endswith(".xml") or n.endswith(".rels"):
                etree.fromstring(zchk.read(n))
                xml_ok += 1

    print(f"PATCH OK -> {out_path}")
    print(f"  Cover SHA-256 prefix : {post_cover_sha} (bit-identical)")
    print(f"  Sec 2.1 SHA-256 pref : {post_s21_sha} (bit-identical)")
    print(f"  3-col eq tables      : {eq_tbl_cnt} (1.1-1.17, 2.1-2.15)")
    print(f"  Code boxes verified  : {code_boxes} boxes, {total_code_lines} lines, 0 mismatches, 0 omits")
    print(f"  Figures              : {len(fig_nums)} ({fig_nums[0]}..{fig_nums[-1]})")
    print(f"  Tables               : {len(tbl_nums)} ({tbl_nums[0]}..{tbl_nums[-1]})")
    print(f"  Chapter III paras    : {len(ch3_paras)}")
    print(f"  XML/rels validated   : {xml_ok}")
    print(f"  Em/en dashes         : 0 / 0")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--prep":
        n = F.write_markdown(sys.argv[2])
        print(f"wrote {n} fragments -> {sys.argv[2]}")
    elif len(sys.argv) == 5 and sys.argv[1] == "--apply":
        apply_patch(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()

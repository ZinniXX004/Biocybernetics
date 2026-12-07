"""In-place round-2 patcher for the Assignment 4 (MPC Experimental Steps) Word report.

Two-step CLI so pandoc can run standalone when needed:
  1. python3 patch_a4_r2.py --prep <fragments.md>
  2. pandoc <fragments.md> -f markdown-implicit_figures -o <fragments.docx> --reference-doc=<master.docx>
  3. python3 patch_a4_r2.py --apply <master.docx> <fragments.docx> <output.docx>

Or one-shot:
  python3 patch_a4_r2.py --all <master.docx> <output.docx>

Preserves cover, Section 2.1, all manual formatting, all four student screenshots,
default 8 pt SourceCode font size (sz=16), blue table headers (BDD7EE via Table style),
0 pt before/after spacing with BodyText6 spacer paragraphs, line spacing 1.15, and
no dot after Figure/Table numbers.
"""

from pathlib import Path
import copy
import html
import os
import re
import subprocess
import sys
import zipfile

from lxml import etree
from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCE_DIR = HERE.parent.parent
A4_DIR = SOURCE_DIR.parent.parent
FIG_DIR = SOURCE_DIR / "fig"
PROG_DIR = A4_DIR / "Program"

sys.path.insert(0, str(HERE))
import fragments_a4_r2 as F  # noqa: E402

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

NS = {"w": W, "m": M, "wp": WP, "a": A, "pic": PIC, "r": R}
TEXT_WIDTH = 9026  # A4 11906 - 2 * 1440 twips
NUM_COL = 964      # side columns of 3-column equation table (AGENTS.md)
IMG_WIDTH_EMU = 5727700  # matches existing Figure 2.3 width

# Strict OOXML child ordering (extends Report/source/schemafix.py with m:mcPr and w:tcPr/w:trPr)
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
D_ORDER = ["begChr", "sepChr", "endChr", "grow", "shp", "ctrlPr"]
MR_ORDER = ["lit", "nor", "scr", "sty", "brk", "aln"]
MC_ORDER = ["count", "mcJc"]
M_ORDER = ["baseJc", "plcHide", "rSpRule", "cGpRule", "rSp", "cSp", "cGp", "mcs", "ctrlPr"]


def q(tag):
    p, t = tag.split(":")
    return "{%s}%s" % (NS[p], t)


def wtext(el):
    return "".join(t.text or "" for t in el.iter(q("w:t")))


def alltext(el):
    return "".join(el.itertext())


def style_of(p):
    st = p.find(q("w:pPr") + "/" + q("w:pStyle"))
    return "" if st is None else st.get(q("w:val"))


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


# --------------------------------------------------------------- constructors
def make_spacer():
    return etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="BodyText6"/></w:pPr></w:p>'
    )


def make_prose(frag_p, style="FirstParagraph", indent=True):
    p = etree.Element(q("w:p"))
    extra = '<w:ind w:firstLine="567"/>' if indent else ""
    p.append(etree.fromstring(
        f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="{style}"/>{extra}</w:pPr>'
    ))
    for ch in frag_p:
        if ch.tag != q("w:pPr"):
            p.append(copy.deepcopy(ch))
    return p


def make_display_math(frag_p, compact_sz=None):
    """Centred unnumbered OMML display equation paragraph (exam derivation / matrix)."""
    p = etree.Element(q("w:p"))
    p.append(etree.fromstring(
        f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="BodyText6"/>'
        '<w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>'
        '<w:jc w:val="center"/></w:pPr>'
    ))
    omp = frag_p.find(q("m:oMathPara"))
    if omp is None:
        om = frag_p.find(q("m:oMath"))
        if om is None:
            raise ValueError(f"Expected OMML inside fragment: {alltext(frag_p)[:80]!r}")
        omp = etree.Element(q("m:oMathPara"))
        omp.append(copy.deepcopy(om))
    else:
        omp = copy.deepcopy(omp)
    if compact_sz is not None:
        val = str(compact_sz)
        for mr in omp.iter(q("m:r")):
            wrpr = mr.find(q("w:rPr"))
            if wrpr is None:
                wrpr = etree.Element(q("w:rPr"))
                mrpr = mr.find(q("m:rPr"))
                if mrpr is not None:
                    mrpr.addnext(wrpr)
                else:
                    mr.insert(0, wrpr)
            for tag in ("w:sz", "w:szCs"):
                el = wrpr.find(q(tag))
                if el is None:
                    el = etree.SubElement(wrpr, q(tag))
                el.set(q("w:val"), val)
    p.append(omp)
    return p


def make_heading(level, text, page_break=False):
    pb = "<w:pageBreakBefore/>" if page_break else ""
    p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="Heading{level}"/>{pb}</w:pPr>'
        f'<w:r><w:t></w:t></w:r></w:p>'
    )
    p.find(".//" + q("w:t")).text = text
    return p


def make_caption(label, body_text, keep_next=False):
    """Bold label without dot ('Table 2.2' / 'Figure 2.4') + italic CaptionText."""
    kn = "<w:keepNext/>" if keep_next else ""
    p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="CaptionText"/>{kn}</w:pPr>'
        f'<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t></w:t></w:r>'
        f'<w:r><w:t xml:space="preserve"></w:t></w:r></w:p>'
    )
    ts = p.findall(".//" + q("w:t"))
    ts[0].text = label
    ts[1].text = " " + body_text
    return p


def make_code_box(frag_el):
    """Wrap pandoc SourceCode paragraph in the exact 1x1 table style of master A4.

    Does NOT alter the font size of SourceCode (stays at default 8 pt / sz=16).
    """
    if frag_el.tag == q("w:p"):
        src_p = copy.deepcopy(frag_el)
    else:
        src_p = copy.deepcopy(frag_el.find(".//" + q("w:p")))
    ppr = src_p.find(q("w:pPr"))
    if ppr is not None:
        src_p.remove(ppr)
    src_p.insert(0, etree.fromstring(
        f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="SourceCode"/><w:ind w:left="0" w:right="0"/></w:pPr>'
    ))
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
        '<w:tblLook w:val="0600" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
        '</w:tblPr>'
        f'<w:tblGrid><w:gridCol w:w="{TEXT_WIDTH}"/></w:tblGrid>'
        '<w:tr><w:trPr><w:jc w:val="center"/></w:trPr>'
        f'<w:tc><w:tcPr><w:tcW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        '<w:shd w:val="clear" w:color="auto" w:fill="F4F4F4"/></w:tcPr>'
        '</w:tc></w:tr></w:tbl>'
    )
    tbl.find(".//" + q("w:tc")).append(src_p)
    return tbl


def make_data_table(headers, rows, weights, aligns, font_sz=16):
    """Build a fixed-layout Table matching master A4 blue header (#BDD7EE)."""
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
        '<w:top w:w="30" w:type="dxa"/><w:left w:w="50" w:type="dxa"/>'
        '<w:bottom w:w="30" w:type="dxa"/><w:right w:w="50" w:type="dxa"/>'
        '</w:tblCellMar>'
        '<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        '</w:tblPr>'
    ))
    grid = etree.SubElement(tbl, q("w:tblGrid"))
    for w in col_w:
        gc = etree.SubElement(grid, q("w:gridCol"))
        gc.set(q("w:w"), str(w))

    def add_row(cells, is_hdr=False, keep_next=False):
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
        for j, (txt, w, al) in enumerate(zip(cells, col_w, aligns)):
            tc = etree.SubElement(tr, q("w:tc"))
            tcpr = etree.SubElement(tc, q("w:tcPr"))
            tcw = etree.SubElement(tcpr, q("w:tcW"))
            tcw.set(q("w:w"), str(w))
            tcw.set(q("w:type"), "dxa")
            if is_hdr:
                shd = etree.SubElement(tcpr, q("w:shd"))
                shd.set(q("w:val"), "clear")
                shd.set(q("w:color"), "auto")
                shd.set(q("w:fill"), "BDD7EE")
            va = etree.SubElement(tcpr, q("w:vAlign"))
            va.set(q("w:val"), "center")
            jc_val = "center" if is_hdr else al
            kn = "<w:keepNext/>" if (is_hdr or keep_next) else ""
            p = etree.fromstring(
                f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="Compact"/>{kn}'
                f'<w:spacing w:before="15" w:after="15" w:line="230" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc_val}"/></w:pPr></w:p>'
            )
            r = etree.SubElement(p, q("w:r"))
            bold = "<w:b/><w:bCs/>" if is_hdr else ""
            r.append(etree.fromstring(
                f'<w:rPr xmlns:w="{W}">'
                '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
                'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
                f'{bold}<w:sz w:val="{font_sz}"/><w:szCs w:val="{font_sz}"/></w:rPr>'
            ))
            t = etree.SubElement(r, q("w:t"))
            t.set(XML_SPACE, "preserve")
            t.text = str(txt)
            tc.append(p)

    add_row(headers, is_hdr=True, keep_next=True)
    for ri, row in enumerate(rows):
        # keep table header with first row; let long tables split naturally across pages
        add_row(row, is_hdr=False, keep_next=(ri == 0 and len(rows) <= 6))
    return tbl


def make_image_para(rel_id, docpr_id, descr, img_path, width_emu=IMG_WIDTH_EMU):
    with Image.open(img_path) as im:
        iw, ih = im.size
    cy = int(round(width_emu * ih / iw))
    return etree.fromstring(
        f'<w:p xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" xmlns:pic="{PIC}" xmlns:r="{R}">'
        '<w:pPr><w:pStyle w:val="BodyText6"/><w:keepNext/><w:jc w:val="center"/></w:pPr>'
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


# ---------------------------------------------- 3-col right-aligned eq table
QUAD_CHARS = " \u00a0\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"


def strip_inline_eq_number(omath):
    """Strip trailing (<chapter>.<n>) and trailing quad spaces from m:oMath."""
    kids = list(omath)
    if not kids:
        return None
    last = kids[-1]
    if last.tag != q("m:d"):
        return None
    num = alltext(last).strip()
    if not re.fullmatch(r"[12]\.\d+", num):
        return None
    omath.remove(last)
    # Strip trailing quad/thin spaces from preceding m:r element(s)
    while len(omath) > 0 and omath[-1].tag == q("m:r"):
        prev = omath[-1]
        mt_list = prev.findall(q("m:t"))
        if not mt_list:
            break
        last_mt = mt_list[-1]
        txt = last_mt.text or ""
        stripped = txt.rstrip(QUAD_CHARS)
        if stripped == "":
            prev.remove(last_mt)
            if not prev.findall(q("m:t")):
                omath.remove(prev)
            else:
                break
        else:
            if stripped != txt:
                last_mt.text = stripped
                last_mt.set(XML_SPACE, "preserve")
            break
    return num


def make_eq_row(omp, num, highlighted=False):
    fill_xml = '<w:shd w:val="clear" w:color="auto" w:fill="FFF2A8"/>' if highlighted else ""
    mar_xml = '<w:tcMar><w:top w:w="45" w:type="dxa"/><w:bottom w:w="45" w:type="dxa"/></w:tcMar>' if highlighted else '<w:tcMar><w:top w:w="20" w:type="dxa"/><w:bottom w:w="20" w:type="dxa"/></w:tcMar>'
    mid_w = TEXT_WIDTH - 2 * NUM_COL

    def cell(w, inner):
        tc = etree.Element(q("w:tc"))
        tc.append(etree.fromstring(
            f'<w:tcPr xmlns:w="{W}"><w:tcW w:w="{w}" w:type="dxa"/>'
            f'{fill_xml}{mar_xml}<w:vAlign w:val="center"/></w:tcPr>'
        ))
        tc.append(inner)
        return tc

    left_p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="FirstParagraph"/>'
        '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:p>'
    )
    mid_p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="FirstParagraph"/>'
        '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'
        '<w:jc w:val="center"/></w:pPr></w:p>'
    )
    mid_p.append(omp)
    right_p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="FirstParagraph"/>'
        '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'
        '<w:jc w:val="right"/></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
        'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr>'
        f'<w:t>({num})</w:t></w:r></w:p>'
    )
    tr = etree.Element(q("w:tr"))
    trpr = etree.SubElement(tr, q("w:trPr"))
    etree.SubElement(trpr, q("w:cantSplit"))
    tr.append(cell(NUM_COL, left_p))
    tr.append(cell(mid_w, mid_p))
    tr.append(cell(NUM_COL, right_p))
    return tr


def make_eq_table(rows):
    mid_w = TEXT_WIDTH - 2 * NUM_COL
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}"><w:tblPr>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/><w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
        '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/>'
        '</w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>'
        '<w:tblLook w:val="0600" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
        '</w:tblPr><w:tblGrid>'
        f'<w:gridCol w:w="{NUM_COL}"/><w:gridCol w:w="{mid_w}"/><w:gridCol w:w="{NUM_COL}"/>'
        '</w:tblGrid></w:tbl>'
    )
    for tr in rows:
        tbl.append(tr)
    return tbl


def convert_all_numbered_equations(body):
    """Replace all 29 numbered display paragraphs with 3-col borderless tables.

    Skips Section 2.1 (student's pasted problem sheet, all unnumbered anyway).
    Returns dict mapping eq number string -> created w:tbl element.
    """
    eq_map = {}
    children = list(body)
    in_sec21 = False
    for el in children:
        if el.tag == q("w:p"):
            t = wtext(el).strip()
            st = style_of(el)
            if st == "Heading2" and t.startswith("2.1 "):
                in_sec21 = True
                continue
            if st == "Heading2" and t.startswith("2.2 "):
                in_sec21 = False
        if in_sec21 or el.tag != q("w:p"):
            continue
        omp = el.find(q("m:oMathPara"))
        if omp is None:
            continue
        om = omp.find(q("m:oMath"))
        if om is None:
            continue
        num = strip_inline_eq_number(om)
        if num is None:
            continue
        hl = style_of(el) == "HighlightedEquation"
        tr = make_eq_row(copy.deepcopy(omp), num, highlighted=hl)
        tbl = make_eq_table([tr])
        el.addprevious(tbl)
        body.remove(el)
        eq_map[num] = tbl
    return eq_map


# --------------------------------------------------------------- find helpers
def find_listing_tbl(body, routine_name):
    pat = re.compile(r"^\s*\d+\s+(function|procedure)\s+" + re.escape(routine_name) + r"\b")
    hits = [
        c for c in body
        if c.tag == q("w:tbl")
        and len(c.findall(q("w:tr"))) == 1
        and len(c.find(q("w:tr")).findall(q("w:tc"))) == 1
        and pat.match(wtext(c))
    ]
    if len(hits) != 1:
        raise RuntimeError(f"Expected 1 listing for {routine_name}, found {len(hits)}")
    return hits[0]


def find_para(body, substr, style=None):
    hits = [
        c for c in body
        if c.tag == q("w:p")
        and substr in alltext(c)
        and (style is None or style_of(c) == style)
    ]
    if len(hits) != 1:
        raise RuntimeError(f"Expected 1 paragraph matching {substr!r} (style={style}), found {len(hits)}")
    return hits[0]


def insert_after(anchor, elements):
    cur = anchor
    for el in elements:
        cur.addnext(el)
        cur = el
    return cur


def insert_before(anchor, elements):
    for el in elements:
        anchor.addprevious(el)


def replace_text_tokens(el, mapping):
    """Replace exact figure/table reference labels inside w:t nodes of el."""
    # Single-pass regex so cascading renames (2.4->2.5->2.6) never double-replace!
    if not mapping:
        return 0
    pat = re.compile("|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True)))
    count = 0
    for t in el.iter(q("w:t")):
        if not t.text:
            continue
        new_txt, n = pat.subn(lambda m: mapping[m.group(0)], t.text)
        if n:
            t.text = new_txt
            t.set(XML_SPACE, "preserve")
            count += n
    return count


def renumber_existing_refs(body):
    """Renumber existing Figures 2.4-2.7 and Tables 2.2-2.4 BEFORE adding new ones.

    Mapping:
      Figure 2.4 -> Figure 2.5  (Tab P2 screenshot)
      Figure 2.5 -> Figure 2.6  (P2 step/Markov/sigma)
      Figure 2.6 -> Figure 2.9  (Tab P3 screenshot)
      Figure 2.7 -> Figure 2.10 (P3 error & states)
      Table 2.2  -> Table 2.5   (Hankel sizes)
      Table 2.3  -> Table 2.10  (Observer poles)
      Table 2.4  -> Table 2.12  (Comparison with reference simulator)
    """
    mapping = {
        "Figure 2.4": "Figure 2.5",
        "Figure 2.5": "Figure 2.6",
        "Figure 2.6": "Figure 2.9",
        "Figure 2.7": "Figure 2.10",
        "Table 2.2": "Table 2.5",
        "Table 2.3": "Table 2.10",
        "Table 2.4": "Table 2.12",
    }
    in_sec21 = False
    total = 0
    for el in body:
        if el.tag == q("w:p"):
            t = wtext(el).strip()
            st = style_of(el)
            if st == "Heading2" and t.startswith("2.1 "):
                in_sec21 = True
                continue
            if st == "Heading2" and t.startswith("2.2 "):
                in_sec21 = False
        if in_sec21:
            continue
        total += replace_text_tokens(el, mapping)
    return total


def append_sentence_to_para(p, sentence):
    r = etree.SubElement(p, q("w:r"))
    t = etree.SubElement(r, q("w:t"))
    t.set(XML_SPACE, "preserve")
    t.text = " " + sentence


def verify_all_listings(body):
    """Check every single numbered code listing line against the actual .pas file."""
    mpc = (PROG_DIR / "MPCModel.pas").read_text(encoding="utf-8").splitlines()
    u1 = (PROG_DIR / "Unit1.pas").read_text(encoding="utf-8").splitlines()
    total_boxes = 0
    total_lines = 0
    for el in body:
        if el.tag != q("w:tbl"):
            continue
        trs = el.findall(q("w:tr"))
        if len(trs) != 1 or len(trs[0].findall(q("w:tc"))) != 1:
            continue
        p = trs[0].find(".//" + q("w:p"))
        if p is None or style_of(p) != "SourceCode":
            continue
        total_boxes += 1
        raw = etree.tostring(p, encoding="unicode")
        segs = re.split(r"<w:r[^>]*><w:br/></w:r>", raw)
        lines = [html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", s))) for s in segs]
        first = lines[0].strip() if lines else ""
        is_u1 = "TForm1." in first or "TChart." in first
        src = u1 if is_u1 else mpc
        uname = "Unit1.pas" if is_u1 else "MPCModel.pas"
        for ln in lines:
            if "omitted" in ln:
                raise AssertionError(f"Omitted marker still present in {uname}: {ln!r}")
            m = re.match(r"^\s*(\d+)", ln)
            if not m:
                raise AssertionError(f"Unnumbered code line in {uname}: {ln!r}")
            n = int(m.group(1))
            rest = ln[m.end():]
            code = rest[2:] if rest.startswith("  ") else (rest.lstrip(" ") if rest.strip() == "" else rest[2:])
            if src[n - 1].rstrip() != code.rstrip():
                raise AssertionError(f"Line mismatch {uname}:{n}: DOCX={code!r} vs FILE={src[n - 1]!r}")
            total_lines += 1
    return total_boxes, total_lines


def apply_patch(master_docx, frag_docx, out_docx):
    frags = load_fragments(frag_docx)
    tables = F.build_tables()

    def fp(key):
        return frags[key][0]

    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    with zipfile.ZipFile(master_docx, "r") as zin:
        doc_bytes = zin.read("word/document.xml")
        rels_bytes = zin.read("word/_rels/document.xml.rels")
        ct_bytes = zin.read("[Content_Types].xml")
        other_files = {
            info.filename: zin.read(info.filename)
            for info in zin.infolist()
            if info.filename not in ("word/document.xml", "word/_rels/document.xml.rels", "[Content_Types].xml")
        }

    doc_root = etree.fromstring(doc_bytes, parser)
    rels_root = etree.fromstring(rels_bytes, parser)
    body = doc_root.find(q("w:body"))

    # Register 4 new PNG images
    used_rids = {el.get("Id") for el in rels_root}
    max_docpr = max(
        (
            int(el.get("id"))
            for tag in ("wp:docPr", "pic:cNvPr")
            for el in doc_root.iter(q(tag))
            if (el.get("id") or "").isdigit()
        ),
        default=100,
    )
    img_rids = {}
    new_media = {}
    rel_ns = rels_root.nsmap.get(None, "http://schemas.openxmlformats.org/package/2006/relationships")
    for idx_i, fname in enumerate(
        (
            "fig2_r2_p1_tsweep.png",
            "fig2_r2_p2_methods_plants.png",
            "fig2_r2_p2_noise.png",
            "fig2_r2_p3_poles_noise.png",
        ),
        start=1,
    ):
        rid = f"rIdR2Fig{idx_i}"
        while rid in used_rids:
            rid += "x"
        used_rids.add(rid)
        target = f"media/{fname}"
        rel_el = etree.SubElement(rels_root, f"{{{rel_ns}}}Relationship")
        rel_el.set("Id", rid)
        rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel_el.set("Target", target)
        img_rids[fname] = (rid, max_docpr + idx_i * 2)
        new_media[f"word/{target}"] = (FIG_DIR / fname).read_bytes()

    # Step A: Renumber existing Figure 2.4-2.7 and Table 2.2-2.4 references BEFORE insertions
    n_renum = renumber_existing_refs(body)
    print(f"renumbered existing fig/table tokens: {n_renum}")

    # Step B: Convert all 29 numbered display equations to borderless 3-column tables
    eq_map = convert_all_numbered_equations(body)
    print(f"converted numbered equations to 3-col tables: {len(eq_map)} ({sorted(eq_map.keys())})")
    if len(eq_map) != 29:
        raise RuntimeError(f"Expected 29 numbered equations, got {len(eq_map)}")

    # Split 5 wide numbered equations cleanly onto 2 centred lines inside their 7098-twip middle cell
    for eq_num, ka, kb, sz in (
        ("2.1", "EQ_SPLIT_21_A", "EQ_SPLIT_21_B", 20),
        ("2.3", "EQ_SPLIT_23_A", "EQ_SPLIT_23_B", 20),
        ("2.6", "EQ_SPLIT_26_A", "EQ_SPLIT_26_B", 20),
        ("2.7", "EQ_SPLIT_27_A", "EQ_SPLIT_27_B", 20),
        ("2.9", "EQ_SPLIT_29_A", "EQ_SPLIT_29_B", 20),
    ):
        tbl = eq_map[eq_num]
        mid_tc = tbl.find(q("w:tr")).findall(q("w:tc"))[1]
        for child in list(mid_tc):
            if child.tag != q("w:tcPr"):
                mid_tc.remove(child)
        for k in (ka, kb):
            mp = make_display_math(fp(k), compact_sz=sz)
            mid_tc.append(mp)

    # Step C: Section 2.2.1 exam-style bilinear derivation
    p_221_intro = find_para(body, "The discrete matrices follow from inserting Equation 1.3")
    insert_before(p_221_intro, [
        make_prose(fp("P221_PRE_EQ21"), "FirstParagraph"),
        make_display_math(fp("M221_STEP1")),
        make_prose(fp("P221_STEP1_CONN"), "BodyText6", indent=False),
        make_display_math(fp("M221_STEP2")),
        make_prose(fp("P221_STEP2_CONN"), "BodyText6", indent=False),
    ])
    body.remove(p_221_intro)

    p_221_const = find_para(body, "For an input that is constant over the step")
    insert_before(p_221_const, [
        make_prose(fp("P221_AFTER_EQ22"), "FirstParagraph"),
        make_display_math(fp("M221_ZPLUS1")),
    ])
    body.remove(p_221_const)

    p_221_matinv = find_para(body, "MatInverse inverts")
    insert_before(p_221_matinv, [
        make_spacer(),
        make_prose(fp("P221_WORKED_INTRO"), "FirstParagraph"),
        make_display_math(fp("M221_SYS1_FACTORS"), compact_sz=20),
        make_prose(fp("P221_WORKED_DET"), "BodyText6", indent=False),
        make_display_math(fp("M221_SYS1_INV"), compact_sz=18),
        make_prose(fp("P221_WORKED_MUL"), "BodyText6", indent=False),
        make_display_math(fp("M221_SYS2_INV"), compact_sz=19),
        make_spacer(),
        make_prose(fp("P221_ARCH_NOTE"), "FirstParagraph"),
        make_spacer(),
        make_code_box(fp("code_mpc_mat_basic")),
        make_spacer(),
        make_code_box(fp("code_mpc_mat_mul_tr")),
        make_spacer(),
    ])

    # Insert MatDet..MatMaxRelDiff, MatExp, MatColumn+MatRow right after MatInverse
    tbl_matinv = find_listing_tbl(body, "MatInverse")
    insert_after(tbl_matinv, [
        make_spacer(),
        make_prose(fp("P221_AFTER_MATINV"), "FirstParagraph"),
        make_spacer(),
        make_code_box(fp("code_mpc_mat_det_norm")),
        make_spacer(),
        make_prose(fp("P221_MATEXP_INTRO"), "FirstParagraph"),
        make_spacer(),
        make_code_box(fp("code_mpc_mat_exp")),
        make_spacer(),
        make_code_box(fp("code_mpc_mat_slice")),
    ])

    # Insert Cx..CAbs, CharPoly..PolyDerivEval, PolyRoots..SortComplex right before Eigenvalues
    tbl_eig = find_listing_tbl(body, "Eigenvalues")
    insert_before(tbl_eig, [
        make_prose(fp("P221_EIG_HELPERS_INTRO"), "FirstParagraph"),
        make_spacer(),
        make_code_box(fp("code_mpc_complex")),
        make_spacer(),
        make_code_box(fp("code_mpc_charpoly")),
        make_spacer(),
        make_code_box(fp("code_mpc_polyroots")),
        make_spacer(),
    ])

    # Step D: Replace all 4 Unit1.pas truncated/buggy listings with full untruncated listings (ISS-151)
    for key, (_, routine) in F.UNIT1_FULL_LISTINGS.items():
        old_tbl = find_listing_tbl(body, routine)
        new_tbl = make_code_box(fp("code_" + key))
        old_tbl.addprevious(new_tbl)
        body.remove(old_tbl)

    # Step E: Section 2.2.2 exam-style Ho-Kalman & Jacobi derivation + HoKalmanText
    insert_after(eq_map["2.4"], [
        make_spacer(),
        make_prose(fp("P222_DERIV_1"), "FirstParagraph"),
        make_display_math(fp("M222_STEP_SUM"), compact_sz=21),
        make_prose(fp("P222_DERIV_2"), "BodyText6", indent=False),
        make_display_math(fp("M222_SHIFT"), compact_sz=20),
        make_prose(fp("P222_DERIV_3"), "BodyText6", indent=False),
        make_display_math(fp("M222_PINV"), compact_sz=20),
        make_prose(fp("P222_DERIV_4"), "BodyText6", indent=False),
        make_spacer(),
        make_prose(fp("P222_DERIV_JACOBI"), "FirstParagraph"),
        make_display_math(fp("M222_JACOBI"), compact_sz=20),
        make_prose(fp("P222_DERIV_JACOBI_2"), "BodyText6", indent=False),
    ])

    tbl_hk = find_listing_tbl(body, "HoKalman")
    insert_after(tbl_hk, [
        make_spacer(),
        make_prose(fp("P222_HOKALMANTEXT_INTRO"), "FirstParagraph"),
        make_spacer(),
        make_code_box(fp("code_mpc_hokalman_text")),
    ])

    # Step F: Section 2.2.3 exam-style Kob 2x2 derivation
    insert_after(eq_map["2.5"], [
        make_prose(fp("P223_AFTER_EQ25"), "BodyText6", indent=False),
        make_display_math(fp("M223_CHARMAT"), compact_sz=21),
        make_prose(fp("P223_EXP_DET"), "BodyText6", indent=False),
        make_display_math(fp("M223_DET_RAW"), compact_sz=19),
        make_prose(fp("P223_EXP_CANCEL"), "BodyText6", indent=False),
        make_display_math(fp("M223_DET_TERMS_1"), compact_sz=19),
        make_display_math(fp("M223_DET_TERMS_2"), compact_sz=19),
        make_display_math(fp("M223_DET_TERMS_3"), compact_sz=19),
    ])
    p_223_old_det = find_para(body, "Its characteristic polynomial has the trace of Equation 2.5")
    body.remove(p_223_old_det)

    p_223_match = find_para(body, "Matching the coefficients of Equation 2.6")
    insert_before(p_223_match, [
        make_prose(fp("P223_AFTER_EQ26"), "BodyText6", indent=False),
        make_display_math(fp("M223_SCALAR_1"), compact_sz=20),
        make_display_math(fp("M223_SCALAR_2"), compact_sz=20),
    ])
    body.remove(p_223_match)

    p_223_cramer = find_para(body, "Cramer", style="FirstParagraph")
    insert_before(p_223_cramer, [
        make_prose(fp("P223_AFTER_EQ27"), "BodyText6", indent=False),
        make_display_math(fp("M223_DETM_1"), compact_sz=19),
        make_display_math(fp("M223_DETM_2"), compact_sz=19),
        make_display_math(fp("M223_DETM_3"), compact_sz=19),
        make_prose(fp("P223_CRAMER_CONN"), "BodyText6", indent=False),
    ])
    body.remove(p_223_cramer)

    p_223_partb = find_para(body, "For part (b),")
    insert_before(p_223_partb, [
        make_spacer(),
        make_prose(fp("P223_WORKED_NUM"), "FirstParagraph"),
        make_display_math(fp("M223_NUM_1A"), compact_sz=19),
        make_display_math(fp("M223_NUM_1B"), compact_sz=19),
        make_display_math(fp("M223_NUM_2A"), compact_sz=19),
        make_display_math(fp("M223_NUM_2B"), compact_sz=19),
        make_display_math(fp("M223_NUM_2C"), compact_sz=19),
        make_display_math(fp("M223_NUM_3A"), compact_sz=19),
        make_display_math(fp("M223_NUM_3B"), compact_sz=19),
        make_prose(fp("P223_WORKED_CHECK"), "BodyText6", indent=False),
    ])
    body.remove(p_223_partb)

    # Step G: Section 2.3.1 - Full OMML matrices + Tables 2.2, 2.3 + Figure 2.4
    cap_fig23 = find_para(body, "Figure 2.3", style="CaptionText")
    rid_p1, id_p1 = img_rids["fig2_r2_p1_tsweep.png"]
    insert_after(cap_fig23, [
        make_spacer(),
        make_prose(fp("P1_MAT_INTRO"), "FirstParagraph"),
        make_display_math(fp("M_P1_S1_BILIN"), compact_sz=18),
        make_display_math(fp("M_P1_S1_BD"), compact_sz=18),
        make_display_math(fp("M_P1_S1_ZOH"), compact_sz=18),
        make_prose(fp("P1_MAT_S2_INTRO"), "FirstParagraph"),
        make_display_math(fp("M_P1_S2_001"), compact_sz=18),
        make_display_math(fp("M_P1_S2_001_ZOH"), compact_sz=18),
        make_display_math(fp("M_P1_S2_01"), compact_sz=18),
        make_display_math(fp("M_P1_S2_01_ZOH"), compact_sz=18),
        make_display_math(fp("M_P1_S2_001_STD"), compact_sz=18),
        make_spacer(),
        make_prose(fp("P1_TRIAL_PROSE_1"), "FirstParagraph"),
        make_spacer(),
        make_caption("Table 2.2", "Sampling-time and method sweep for System 1 (t_end = 3 s, exact step y(3) = 401.930, exact impulse y(3) = 806.855)", keep_next=True),
        make_data_table(*tables["T22"], font_sz=15),
        make_spacer(),
        make_caption("Table 2.3", "Sampling-time and method sweep for System 2 over 10 s (exact step 0.5 sin 2t, exact impulse cos 2t, all bilinear |z| = 1)", keep_next=True),
        make_data_table(*tables["T23"], font_sz=15),
        make_spacer(),
        make_prose(fp("P1_TRIAL_PROSE_2"), "FirstParagraph"),
        make_spacer(),
        make_image_para(rid_p1, id_p1, "fig/fig2_r2_p1_tsweep.png", FIG_DIR / "fig2_r2_p1_tsweep.png"),
        make_caption("Figure 2.4", "Problem 1 sampling-time sweep: System 1 relative step error (a), System 2 maximum step error (b), discrete frequency warping (c), and System 2 step waveforms at T = 0.2 s (d)"),
    ])

    # Step H: Section 2.3.2 - Full intermediate matrices, Table 2.4, expanded Table 2.5,
    # Tables 2.6-2.9, Figures 2.7 and 2.8
    cap_fig26 = find_para(body, "Figure 2.6", style="CaptionText")
    insert_after(cap_fig26, [
        make_spacer(),
        make_prose(fp("P2_MAT_INTRO"), "FirstParagraph"),
        make_spacer(),
        make_caption("Table 2.4", "Opening step samples S(k) and Markov parameters g(k) for Problem 2 (lecture bilinear, T = 0.1 s, 15 significant digits)", keep_next=True),
        make_data_table(*tables["T24"], font_sz=16),
        make_spacer(),
        make_display_math(fp("M_P2_H"), compact_sz=18),
        make_display_math(fp("M_P2_HUP"), compact_sz=18),
        make_prose(fp("P2_SVD_FACTORS_CONN"), "BodyText6", indent=False),
        make_display_math(fp("M_P2_U"), compact_sz=17),
        make_display_math(fp("M_P2_SIGMA"), compact_sz=18),
        make_display_math(fp("M_P2_V"), compact_sz=17),
        make_prose(fp("P2_OKCL_CONN"), "BodyText6", indent=False),
        make_display_math(fp("M_P2_OK"), compact_sz=18),
        make_display_math(fp("M_P2_CL"), compact_sz=18),
        make_prose(fp("P2_ALT_MODELS_CONN"), "BodyText6", indent=False),
        make_display_math(fp("M_P2_STD_ZOH"), compact_sz=18),
        make_prose(fp("P2_TRAIN1_CONN"), "FirstParagraph"),
        make_display_math(fp("M_P2_TRAIN1"), compact_sz=18),
    ])

    # Replace old Table 2.2 (now renamed Table 2.5) with expanded square + rectangular table
    cap_t25 = find_para(body, "Table 2.5", style="CaptionText")
    old_t25 = cap_t25.getnext()
    while old_t25 is not None and old_t25.tag != q("w:tbl"):
        old_t25 = old_t25.getnext()
    new_cap_t25 = make_caption(
        "Table 2.5",
        "Ho-Kalman models of lecture bilinear data for square and rectangular Hankel sizes (N = 60, T = 0.1 s, eigenvalues 0.970803 +/- 0.094233j in every case)",
        keep_next=True,
    )
    new_t25 = make_data_table(*tables["T25"], font_sz=14)
    cap_t25.addprevious(new_cap_t25)
    body.remove(cap_t25)
    old_t25.addprevious(new_t25)
    body.remove(old_t25)

    rid_p2m, id_p2m = img_rids["fig2_r2_p2_methods_plants.png"]
    rid_p2n, id_p2n = img_rids["fig2_r2_p2_noise.png"]
    insert_after(new_t25, [
        make_spacer(),
        make_prose(fp("P2_HANKEL_PROSE"), "FirstParagraph"),
        make_spacer(),
        make_prose(fp("P2_METHT_PROSE"), "FirstParagraph"),
        make_spacer(),
        make_caption("Table 2.6", "Ho-Kalman realisations across sampling interval T and discretisation method (N = 60, H 4x4, tol = 1E-8, all identified order n = 2)", keep_next=True),
        make_data_table(*tables["T26"], font_sz=14),
        make_spacer(),
        make_prose(fp("P2_PLANTS_PROSE"), "FirstParagraph"),
        make_display_math(fp("M_P2_THIRD_AB"), compact_sz=18),
        make_display_math(fp("M_P2_THIRD_C"), compact_sz=18),
        make_spacer(),
        make_caption("Table 2.7", "Ho-Kalman order detection and singular values across five continuous plants (H 6x6, T = 0.1 s, N = 60, tol = 1E-8)", keep_next=True),
        make_data_table(*tables["T27"], font_sz=15),
        make_spacer(),
        make_image_para(rid_p2m, id_p2m, "fig/fig2_r2_p2_methods_plants.png", FIG_DIR / "fig2_r2_p2_methods_plants.png"),
        make_caption("Figure 2.7", "Singular value spectra across five continuous plants (a) and growth of signal singular values versus clean Hankel size (b)"),
        make_spacer(),
        make_prose(fp("P2_NOISE_PROSE_1"), "FirstParagraph"),
        make_spacer(),
        make_caption("Table 2.8", "Ho-Kalman identification under additive Gaussian step noise (N = 80, T = 0.1 s, lecture bilinear, seed 20261207, forced order n = 2)", keep_next=True),
        make_data_table(*tables["T28"], font_sz=14),
        make_spacer(),
        make_prose(fp("P2_NOISE_PROSE_2"), "FirstParagraph"),
        make_spacer(),
        make_caption("Table 2.9", "Twenty-trial Monte Carlo noise robustness across square Hankel sizes (N = 80, T = 0.1 s, forced n = 2)", keep_next=True),
        make_data_table(*tables["T29"], font_sz=15),
        make_spacer(),
        make_image_para(rid_p2n, id_p2n, "fig/fig2_r2_p2_noise.png", FIG_DIR / "fig2_r2_p2_noise.png"),
        make_caption("Figure 2.8", "Effect of Gaussian step-data noise: H 8x8 singular values (a), 20-trial Monte Carlo clean-step RMSE versus Hankel size (b), step fits at sigma_n = 1E-3 (c), and step fits at sigma_n = 1E-2 (d)"),
    ])

    # Step I: Section 2.3.3 - Full OMML matrices, expanded Table 2.10, Table 2.11, Figure 2.11
    cap_fig210 = find_para(body, "Figure 2.10", style="CaptionText")
    insert_after(cap_fig210, [
        make_spacer(),
        make_prose(fp("P3_MAT_INTRO"), "FirstParagraph"),
        make_display_math(fp("M_P3_OM"), compact_sz=18),
        make_display_math(fp("M_P3_KOB"), compact_sz=18),
        make_display_math(fp("M_P3_AERR"), compact_sz=18),
        make_prose(fp("P3_DEADBEAT_NOTE"), "BodyText6", indent=False),
        make_display_math(fp("M_P3_DEADBEAT"), compact_sz=18),
    ])

    cap_t210 = find_para(body, "Table 2.10", style="CaptionText")
    old_t210 = cap_t210.getnext()
    while old_t210 is not None and old_t210.tag != q("w:tbl"):
        old_t210 = old_t210.getnext()
    new_cap_t210 = make_caption(
        "Table 2.10",
        "Observer gain, transient convergence (x0 = [1, 0]^T, xhat0 = 0, u = 1), and pure sensor-noise amplification (sigma_v = 1E-3, zero IC, k = 50..200) across nine pole pairs",
        keep_next=True,
    )
    new_t210 = make_data_table(*tables["T210"], font_sz=14)
    cap_t210.addprevious(new_cap_t210)
    body.remove(cap_t210)
    old_t210.addprevious(new_t210)
    body.remove(old_t210)

    rid_p3, id_p3 = img_rids["fig2_r2_p3_poles_noise.png"]
    insert_after(new_t210, [
        make_spacer(),
        make_prose(fp("P3_TRIAL_PROSE"), "FirstParagraph"),
        make_spacer(),
        make_image_para(rid_p3, id_p3, "fig/fig2_r2_p3_poles_noise.png", FIG_DIR / "fig2_r2_p3_poles_noise.png"),
        make_caption("Figure 2.11", "Observer error norm across seven pole regimes (a) and Pareto trade-off between settling speed and steady-state sensor-noise amplification (b)"),
        make_spacer(),
        make_prose(fp("P3_PLANTS_PROSE"), "FirstParagraph"),
        make_spacer(),
        make_caption("Table 2.11", "Observer gain verification across five observable 2x2 plants (step input u = 1, x0 = [1, 0]^T, xhat0 = 0)", keep_next=True),
        make_data_table(*tables["T211"], font_sz=15),
    ])

    # Step J: Section 2.3.5 - Master parameter register right before Heading2 2.4
    h_24 = find_para(body, "2.4 Evaluation", style="Heading2")
    insert_before(h_24, [
        make_spacer(),
        make_heading(3, "2.3.5 Summary of Trial Parameters"),
        make_prose(fp("P235_INTRO"), "FirstParagraph"),
        make_spacer(),
        make_caption("Table 2.13", "Complete parameter register for all experimental trials in Section 2.3", keep_next=True),
        make_data_table(*tables["T213"], font_sz=14),
        make_spacer(),
    ])

    # Step K: Section 2.4 - Append 2 discussion paragraphs right before Chapter III
    h_c3 = find_para(body, "CHAPTER III. CONCLUSION", style="Heading1")
    insert_before(h_c3, [
        make_prose(fp("P24_ADD_1"), "FirstParagraph"),
        make_spacer(),
        make_prose(fp("P24_ADD_2"), "FirstParagraph"),
        make_spacer(),
    ])

    # Step L: Chapter III Conclusion - append 1 concise sentence per existing paragraph (keeps exactly 3 paragraphs!)
    p_c3_1 = find_para(body, "I discretised the continuous state-space models of Problem 1")
    p_c3_2 = find_para(body, "For Problem 2 the step data of")
    p_c3_3 = find_para(body, "For Problem 3 matching the coefficients of")
    append_sentence_to_para(
        p_c3_1,
        "Sampling-time sweeps further confirmed O(T^2) accuracy for standard bilinear, "
        "O(T) bias from 1/(1 - T/2) in the lecture form, exact sample agreement for zero-order hold, "
        "and the singularity guards at T = 1.0 s (System 1) and T = 2.0 s (lecture formula)."
    )
    append_sentence_to_para(
        p_c3_2,
        "Extended trials verified rectangular Hankel duality, automatic order 3 detection on a "
        "third-order plant, instability of under-ordered truncation (n = 1), and up to a 336-fold "
        "reduction in Monte Carlo noisy-step RMSE when enlarging the Hankel matrix from 4x4 to 16x16."
    )
    append_sentence_to_para(
        p_c3_3,
        "Pole and noise sweeps quantified the trade-off between settling speed (2 to 50 samples) "
        "and sensor-noise amplification (2.5x to 25.2x, or 90.9x for negative poles), confirmed "
        "input independence, and measured a 0.0155 steady-state bias from 3-decimal plant rounding."
    )

    # Step M: Revision Log page after References (before w:sectPr, PRD R-G4)
    sect_pr = body.find(q("w:sectPr"))
    rev_intro = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="FirstParagraph"/><w:ind w:firstLine="567"/></w:pPr>'
        '<w:r><w:t>This page summarises the lecturer notes (2026-12-06) and class revision notes '
        '(2026-12-07) applied to Assignment 4 during revision round 2, together with the sections, '
        'tables, figures, and issue log entries (ISS-150 to ISS-155) that address each point.</w:t></w:r></w:p>'
    )
    insert_before(sect_pr, [
        make_heading(1, "REVISION LOG", page_break=True),
        make_spacer(),
        rev_intro,
        make_spacer(),
        make_caption("Table R.1", "Combined revision log for Assignment 4 (MPC Experimental Steps, round 2)", keep_next=True),
        make_data_table(*tables["TREV"], font_sz=17),
    ])

    # Step N: Verify zero em/en dashes in entire body
    full_txt = alltext(body)
    n_em = full_txt.count("\u2014")
    n_en = full_txt.count("\u2013")
    if n_em or n_en:
        raise AssertionError(f"Found forbidden dashes in output: em={n_em}, en={n_en}")

    # Step O: Verify every single code listing line against MPCModel.pas / Unit1.pas
    n_boxes, n_lines = verify_all_listings(body)
    print(f"verified code listings: {n_boxes} boxes, {n_lines} lines, 0 mismatches, 0 omits")

    # Step P: Enforce OOXML schema element ordering
    schema_fix_all(doc_root)

    # Ensure png Default content type exists without duplicating (ECMA-376 Part 2)
    ct_ns = "http://schemas.openxmlformats.org/package/2006/content-types"
    ct_root = etree.fromstring(ct_bytes, parser)
    ct_defaults = [el.get("Extension", "").lower() for el in ct_root.findall(f"{{{ct_ns}}}Default")]
    if "png" not in ct_defaults:
        png_el = etree.SubElement(ct_root, f"{{{ct_ns}}}Default")
        png_el.set("Extension", "png")
        png_el.set("ContentType", "image/png")
        ct_defaults.append("png")
        ct_out = etree.tostring(ct_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    else:
        ct_out = ct_bytes
    if len(ct_defaults) != len(set(ct_defaults)):
        raise AssertionError(f"Duplicate Default Extension in [Content_Types].xml: {ct_defaults}")
    ct_overrides = [el.get("PartName", "").lower() for el in ct_root.findall(f"{{{ct_ns}}}Override")]
    if len(ct_overrides) != len(set(ct_overrides)):
        raise AssertionError(f"Duplicate Override PartName in [Content_Types].xml: {ct_overrides}")

    out_path = Path(out_docx)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("[Content_Types].xml", ct_out)
        for fname, data in other_files.items():
            zout.writestr(fname, data)
        for fname, data in new_media.items():
            zout.writestr(fname, data)
        zout.writestr(
            "word/document.xml",
            etree.tostring(doc_root, xml_declaration=True, encoding="UTF-8", standalone=True),
        )
        zout.writestr(
            "word/_rels/document.xml.rels",
            etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True),
        )
    print(f"wrote {out_path} ({out_path.stat().st_size:,} B)")


def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--prep":
        md = F.build_pandoc_markdown()
        out = Path(args[1])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
        print(f"wrote {out} ({len(md):,} chars)")
    elif len(args) == 4 and args[0] == "--apply":
        apply_patch(args[1], args[2], args[3])
    elif len(args) == 3 and args[0] == "--all":
        md_path = HERE / "r2_fragments.md"
        docx_path = HERE / "r2_fragments.docx"
        md_path.write_text(F.build_pandoc_markdown(), encoding="utf-8")
        subprocess.run(
            [
                "pandoc",
                str(md_path),
                "-f",
                "markdown-implicit_figures",
                "-o",
                str(docx_path),
                f"--reference-doc={args[1]}",
            ],
            check=True,
        )
        apply_patch(args[1], str(docx_path), args[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

"""In-place round-2 XML patcher for the Assignment 1 Word master report.

Reads the unmodified baseline copy from Claude outputs/a1_r2_backup/ so every
run is deterministic and idempotent, applies:
  1. Borderless 3-column OMML tables (964 | 7098 | 964 twips) for all 40
     existing display equations with equation numbers flush right (R-G5).
  2. Exam-style unnumbered intermediate derivation steps in Section 2.2.3,
     Step 9 (steady-state passive length constant lambda, sealed-end cosh
     profile, asymptotic impulse speed 2*lambda/tau_m; Eqs. 2.21c-2.21e),
     and peak-velocity/parabolic/attenuation definitions in Section 2.2.4
     (Eqs. 2.23-2.25).
  3. Line-number remapping across all HHModel.pas and Unit1.pas listings plus
     full regenerated syntax-highlighted listings for DefaultCableParams,
     SegmentPeakVelocityMs, SimulateCable, PlotCable, and ReportCable.
  4. Section 2.3.6 (propagation attenuation, local velocity v = dx/dt_peak,
     physical explanation of "Reason?", and four round-2 trial groups) populated
     directly from the FPC CSV files in Report/source/data/ with Figures
     2.11 to 2.14 and Tables 2.6 to 2.11.
  5. Evaluation synthesis paragraph in Section 2.4, compact clarification in
     Section 2.3.5 and Conclusion paragraph 2 (strictly 3 paragraphs total).
  6. Revision Log page after References (R-G4).
  7. OOXML schema element reordering (schemafix.py) and integrity assertions.

Does NOT touch cover attendance box; call add_attendance_box.py --blank right
after this script so the header box runs cleanly on the patched DOCX.
"""

import copy
import csv
import difflib
import os
import re
import sys
import zipfile
from lxml import etree
from PIL import Image

REPO = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..")
)
A1 = os.path.join(REPO, "Assignment 1_HH Model")
BACKUP_ROOT = os.path.join(REPO, "Claude outputs", "a1_r2_backup")
BUILD_DIR = os.path.join(REPO, "Claude outputs", "a1_r2_build")

DOCX_REL = os.path.join(
    "Assignment 1_HH Model",
    "Report",
    "5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx",
)
SRC_DOCX = os.path.join(BACKUP_ROOT, DOCX_REL)
DST_DOCX = os.path.join(REPO, DOCX_REL)
NEW_EQS_DOCX = os.path.join(BUILD_DIR, "new_eqs.docx")

OLD_HH = os.path.join(BACKUP_ROOT, "Assignment 1_HH Model", "Program", "HHModel.pas")
NEW_HH = os.path.join(A1, "Program", "HHModel.pas")
OLD_U1 = os.path.join(BACKUP_ROOT, "Assignment 1_HH Model", "Program", "Unit1.pas")
NEW_U1 = os.path.join(A1, "Program", "Unit1.pas")

DATA_DIR = os.path.join(A1, "Report", "source", "data")
FIG_DIR = os.path.join(A1, "Report", "source", "fig")

sys.path.insert(0, os.path.join(A1, "Report", "source"))
import schemafix

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
XML_NS = "http://www.w3.org/XML/1998/namespace"

W = f"{{{W_NS}}}"
M = f"{{{M_NS}}}"
R = f"{{{R_NS}}}"

SIDE_W = 964
MID_W = 7098
FULL_W = SIDE_W + MID_W + SIDE_W  # 9026 twips = 11906 - 2*1440
FULL_EMU = FULL_W * 635           # 5,731,510 EMU

QUAD_CHARS = " \t\u00a0\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u205f"

TC_ORDER = [
    "cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders",
    "shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign",
    "hideMark", "headers",
]
TR_ORDER = [
    "cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter",
    "cantSplit", "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden",
]
R_ORDER = [
    "rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps",
    "strike", "dstrike", "outline", "shadow", "emboss", "imprint",
    "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing",
    "w", "kern", "position", "sz", "szCs", "highlight", "u", "effect",
    "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang",
]

PASCAL_KW = {
    "and", "array", "begin", "case", "const", "div", "do", "downto", "else",
    "end", "except", "exit", "finally", "for", "function", "if", "in",
    "inline", "is", "mod", "not", "of", "on", "or", "out", "procedure",
    "raise", "record", "repeat", "then", "to", "try", "type", "until",
    "var", "while", "with", "true", "false", "nil", "continue", "break",
}
PASCAL_TYPES = {
    "boolean", "double", "integer", "string", "tdoublearray", "thhparams",
    "thhstate", "thhrates", "tcableparams", "tcableresult", "tfastlineseries",
    "tstrings", "tstimulus", "tapgresult", "tcablemode", "tcablescheme",
    "tcabledrive", "tintegrator",
}


def load_csv(name):
    with open(os.path.join(DATA_DIR, name), newline="", encoding="ascii") as fh:
        return list(csv.DictReader(fh))


def assert_no_dashes(text, context=""):
    if "\u2013" in text or "\u2014" in text:
        raise ValueError(f"Forbidden en/em dash in {context}: {text[:80]!r}")


def make_run(text, bold=False, italic=False, size_hp=None, font="Times New Roman",
             color=None, rstyle=None):
    assert_no_dashes(text, "make_run")
    r = etree.Element(W + "r")
    rpr = etree.SubElement(r, W + "rPr")
    if rstyle:
        el = etree.SubElement(rpr, W + "rStyle")
        el.set(W + "val", rstyle)
    if font and not rstyle:
        rf = etree.SubElement(rpr, W + "rFonts")
        for k in ("ascii", "eastAsia", "hAnsi", "cs"):
            rf.set(W + k, font)
    if bold:
        etree.SubElement(rpr, W + "b")
        etree.SubElement(rpr, W + "bCs")
    if italic:
        etree.SubElement(rpr, W + "i")
        etree.SubElement(rpr, W + "iCs")
    if color:
        c = etree.SubElement(rpr, W + "color")
        c.set(W + "val", color)
    if size_hp is not None:
        sz = etree.SubElement(rpr, W + "sz")
        sz.set(W + "val", str(size_hp))
        szc = etree.SubElement(rpr, W + "szCs")
        szc.set(W + "val", str(size_hp))
    if len(rpr) == 0:
        r.remove(rpr)
    t = etree.SubElement(r, W + "t")
    if text.startswith(" ") or text.endswith(" ") or "  " in text:
        t.set(f"{{{XML_NS}}}space", "preserve")
    t.text = text
    return r


def make_para(text="", style="BodyText1", jc=None, space_before=None,
              space_after=None, keep_next=False, page_break_before=False,
              bold=False, italic=False, size_hp=None, runs=None, font="Times New Roman"):
    p = etree.Element(W + "p")
    ppr = etree.SubElement(p, W + "pPr")
    if style:
        ps = etree.SubElement(ppr, W + "pStyle")
        ps.set(W + "val", style)
    if keep_next:
        etree.SubElement(ppr, W + "keepNext")
    if page_break_before:
        etree.SubElement(ppr, W + "pageBreakBefore")
    if space_before is not None or space_after is not None:
        sp = etree.SubElement(ppr, W + "spacing")
        if space_before is not None:
            sp.set(W + "before", str(space_before))
        if space_after is not None:
            sp.set(W + "after", str(space_after))
    if jc:
        j = etree.SubElement(ppr, W + "jc")
        j.set(W + "val", jc)
    if runs is not None:
        for r in runs:
            p.append(r)
    elif text:
        p.append(make_run(text, bold=bold, italic=italic, size_hp=size_hp, font=font))
    return p


def make_rich_para(parts, style="BodyText1", space_before=None, space_after=None,
                   keep_next=False, jc=None):
    """parts is a list of strings or tuples (text, flags) where flags has 'b','i','c'."""
    runs = []
    for item in parts:
        if isinstance(item, str):
            runs.append(make_run(item, font="Times New Roman"))
        else:
            txt, fl = item
            if "c" in fl:
                runs.append(make_run(txt, font="Consolas", size_hp=19))
            else:
                runs.append(make_run(txt, bold=("b" in fl), italic=("i" in fl),
                                     font="Times New Roman"))
    return make_para(style=style, space_before=space_before,
                     space_after=space_after, keep_next=keep_next, jc=jc, runs=runs)


def make_eq_table(omath_para, label=None):
    """Wrap an m:oMathPara inside a borderless 3-column table (964|7098|964)."""
    tbl = etree.Element(W + "tbl")
    tblpr = etree.SubElement(tbl, W + "tblPr")
    tw = etree.SubElement(tblpr, W + "tblW")
    tw.set(W + "w", str(FULL_W))
    tw.set(W + "type", "dxa")
    tjc = etree.SubElement(tblpr, W + "jc")
    tjc.set(W + "val", "center")
    tbdr = etree.SubElement(tblpr, W + "tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = etree.SubElement(tbdr, W + side)
        b.set(W + "val", "none")
        b.set(W + "sz", "0")
        b.set(W + "space", "0")
        b.set(W + "color", "auto")
    tl = etree.SubElement(tblpr, W + "tblLayout")
    tl.set(W + "type", "fixed")
    tcm = etree.SubElement(tblpr, W + "tblCellMar")
    for side, val in (("top", "30"), ("left", "0"), ("bottom", "30"), ("right", "0")):
        m = etree.SubElement(tcm, W + side)
        m.set(W + "w", val)
        m.set(W + "type", "dxa")

    grid = etree.SubElement(tbl, W + "tblGrid")
    for w in (SIDE_W, MID_W, SIDE_W):
        gc = etree.SubElement(grid, W + "gridCol")
        gc.set(W + "w", str(w))

    tr = etree.SubElement(tbl, W + "tr")
    trpr = etree.SubElement(tr, W + "trPr")
    etree.SubElement(trpr, W + "cantSplit")

    def add_cell(width_dxa):
        tc = etree.SubElement(tr, W + "tc")
        tcpr = etree.SubElement(tc, W + "tcPr")
        tcw = etree.SubElement(tcpr, W + "tcW")
        tcw.set(W + "w", str(width_dxa))
        tcw.set(W + "type", "dxa")
        va = etree.SubElement(tcpr, W + "vAlign")
        va.set(W + "val", "center")
        return tc

    # Left spacer cell
    tc_l = add_cell(SIDE_W)
    tc_l.append(make_para(style="Normal", space_before=0, space_after=0))

    # Middle equation cell
    tc_m = add_cell(MID_W)
    omp = copy.deepcopy(omath_para)
    omp_pr = omp.find(M + "oMathParaPr")
    if omp_pr is None:
        omp_pr = etree.Element(M + "oMathParaPr")
        omp.insert(0, omp_pr)
    mjc = omp_pr.find(M + "jc")
    if mjc is None:
        mjc = etree.SubElement(omp_pr, M + "jc")
    mjc.set(M + "val", "center")
    pm = make_para(style="Normal", jc="center", space_before=40, space_after=40)
    pm.append(omp)
    tc_m.append(pm)

    # Right equation-number cell (flush right)
    tc_r = add_cell(SIDE_W)
    if label:
        pr = make_para(style="Normal", jc="right", space_before=0, space_after=0,
                       runs=[make_run(f"({label})", size_hp=22, font="Times New Roman")])
    else:
        pr = make_para(style="Normal", jc="right", space_before=0, space_after=0)
    tc_r.append(pr)
    return tbl


def make_data_table(headers, rows, col_widths, aligns=None, font_hp=16):
    """Build a crisp IEEE-style booktabs table summing to FULL_W twips."""
    assert sum(col_widths) == FULL_W, f"widths sum {sum(col_widths)} != {FULL_W}"
    if aligns is None:
        aligns = ["left"] + ["right"] * (len(headers) - 1)
    tbl = etree.Element(W + "tbl")
    tblpr = etree.SubElement(tbl, W + "tblPr")
    tw = etree.SubElement(tblpr, W + "tblW")
    tw.set(W + "w", str(FULL_W))
    tw.set(W + "type", "dxa")
    tjc = etree.SubElement(tblpr, W + "jc")
    tjc.set(W + "val", "center")
    tbdr = etree.SubElement(tblpr, W + "tblBorders")
    for side, val, sz, col in (
        ("top", "single", "12", "1F2937"),
        ("bottom", "single", "12", "1F2937"),
        ("left", "none", "0", "auto"),
        ("right", "none", "0", "auto"),
        ("insideH", "single", "4", "D1D5DB"),
        ("insideV", "none", "0", "auto"),
    ):
        b = etree.SubElement(tbdr, W + side)
        b.set(W + "val", val)
        b.set(W + "sz", sz)
        b.set(W + "space", "0")
        b.set(W + "color", col)
    tl = etree.SubElement(tblpr, W + "tblLayout")
    tl.set(W + "type", "fixed")
    tcm = etree.SubElement(tblpr, W + "tblCellMar")
    for side, val in (("top", "45"), ("left", "55"), ("bottom", "45"), ("right", "55")):
        m = etree.SubElement(tcm, W + side)
        m.set(W + "w", val)
        m.set(W + "type", "dxa")

    grid = etree.SubElement(tbl, W + "tblGrid")
    for w in col_widths:
        gc = etree.SubElement(grid, W + "gridCol")
        gc.set(W + "w", str(w))

    def add_row(vals, is_hdr=False, shade=None, is_subhdr=False):
        tr = etree.SubElement(tbl, W + "tr")
        trpr = etree.SubElement(tr, W + "trPr")
        etree.SubElement(trpr, W + "cantSplit")
        if is_hdr:
            etree.SubElement(trpr, W + "tblHeader")
        if is_subhdr:
            tc = etree.SubElement(tr, W + "tc")
            tcpr = etree.SubElement(tc, W + "tcPr")
            tcw = etree.SubElement(tcpr, W + "tcW")
            tcw.set(W + "w", str(FULL_W))
            tcw.set(W + "type", "dxa")
            gs = etree.SubElement(tcpr, W + "gridSpan")
            gs.set(W + "val", str(len(col_widths)))
            shd = etree.SubElement(tcpr, W + "shd")
            shd.set(W + "val", "clear")
            shd.set(W + "color", "auto")
            shd.set(W + "fill", "E8EEF5")
            va = etree.SubElement(tcpr, W + "vAlign")
            va.set(W + "val", "center")
            tc.append(make_para(
                text=vals[0], style="Normal", jc="left",
                space_before=20, space_after=20, bold=True, italic=True,
                size_hp=font_hp, font="Times New Roman",
            ))
            return
        for ci, val in enumerate(vals):
            tc = etree.SubElement(tr, W + "tc")
            tcpr = etree.SubElement(tc, W + "tcPr")
            tcw = etree.SubElement(tcpr, W + "tcW")
            tcw.set(W + "w", str(col_widths[ci]))
            tcw.set(W + "type", "dxa")
            if is_hdr:
                bdr = etree.SubElement(tcpr, W + "tcBorders")
                bot = etree.SubElement(bdr, W + "bottom")
                bot.set(W + "val", "single")
                bot.set(W + "sz", "8")
                bot.set(W + "space", "0")
                bot.set(W + "color", "1F2937")
            if shade:
                shd = etree.SubElement(tcpr, W + "shd")
                shd.set(W + "val", "clear")
                shd.set(W + "color", "auto")
                shd.set(W + "fill", shade)
            va = etree.SubElement(tcpr, W + "vAlign")
            va.set(W + "val", "center")
            tc.append(make_para(
                text=str(val), style="Normal",
                jc="center" if is_hdr else aligns[ci],
                space_before=15, space_after=15,
                bold=is_hdr, size_hp=font_hp, font="Times New Roman",
                keep_next=is_hdr,
            ))

    add_row(headers, is_hdr=True, shade="F2F4F7")
    for ri, row in enumerate(rows):
        if isinstance(row, tuple) and row[0] == "__SUB__":
            add_row([row[1]], is_subhdr=True)
        else:
            add_row(row, is_hdr=False, shade=("FAFAFA" if ri % 2 == 1 else None))
    return tbl


def make_figure_para(rid, docpr_id, img_name, width_px, height_px, width_emu=FULL_EMU):
    cy = int(round(width_emu * height_px / width_px))
    xml = f"""
    <w:p xmlns:w="{W_NS}" xmlns:r="{R_NS}" xmlns:wp="{WP_NS}" xmlns:a="{A_NS}" xmlns:pic="{PIC_NS}">
      <w:pPr>
        <w:pStyle w:val="Figure"/>
        <w:keepNext/>
        <w:spacing w:before="120" w:after="40"/>
        <w:jc w:val="center"/>
      </w:pPr>
      <w:r>
        <w:drawing>
          <wp:inline distT="0" distB="0" distL="0" distR="0">
            <wp:extent cx="{width_emu}" cy="{cy}"/>
            <wp:effectExtent l="0" t="0" r="0" b="0"/>
            <wp:docPr id="{docpr_id}" name="{img_name}" descr="{img_name}"/>
            <wp:cNvGraphicFramePr>
              <a:graphicFrameLocks noChangeAspect="1"/>
            </wp:cNvGraphicFramePr>
            <a:graphic>
              <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                <pic:pic>
                  <pic:nvPicPr>
                    <pic:cNvPr id="{docpr_id}" name="{img_name}"/>
                    <pic:cNvPicPr/>
                  </pic:nvPicPr>
                  <pic:blipFill>
                    <a:blip r:embed="{rid}"/>
                    <a:stretch><a:fillRect/></a:stretch>
                  </pic:blipFill>
                  <pic:spPr>
                    <a:xfrm>
                      <a:off x="0" y="0"/>
                      <a:ext cx="{width_emu}" cy="{cy}"/>
                    </a:xfrm>
                    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                  </pic:spPr>
                </pic:pic>
              </a:graphicData>
            </a:graphic>
          </wp:inline>
        </w:drawing>
      </w:r>
    </w:p>
    """
    return etree.fromstring(xml)


def load_new_omath():
    """Load keyed m:oMathPara elements from pandoc-generated new_eqs.docx."""
    eqs = {}
    with zipfile.ZipFile(NEW_EQS_DOCX) as z:
        r = etree.fromstring(z.read("word/document.xml"))
    body = r.find(W + "body")
    key = None
    for el in body:
        if el.tag != W + "p":
            continue
        omp = el.find(M + "oMathPara")
        if omp is not None and key is not None:
            eqs[key] = copy.deepcopy(omp)
            key = None
        else:
            t = "".join(el.itertext()).strip()
            if t.startswith("EQ_"):
                key = t
    assert len(eqs) == 24, f"Expected 24 new equations, got {len(eqs)}"
    return eqs


def convert_existing_equations(body):
    """Wrap all 40 standalone m:oMathPara paragraphs in 3-col flush-right tables.

    Returns dict mapping equation label (e.g. '2.6', '2.21a') -> new w:tbl node.
    """
    eq_map = {}
    targets = []
    for el in list(body):
        if el.tag == W + "p":
            omp = el.find(M + "oMathPara")
            if omp is not None:
                targets.append((el, omp))
    assert len(targets) == 40, f"Expected 40 display equations, got {len(targets)}"
    for p, omp in targets:
        om = omp.find(M + "oMath")
        last = om[-1]
        assert last.tag == M + "d", f"Unexpected last node: {last.tag}"
        label = "".join(last.itertext()).strip()
        assert re.fullmatch(r"\d+\.\d+[a-z]?", label), f"Bad eq label: {label!r}"
        om.remove(last)
        # Strip trailing quad whitespace from preceding m:r without losing symbols
        while len(om) > 0 and om[-1].tag == M + "r":
            prev = om[-1]
            mt = prev.find(M + "t")
            if mt is None or mt.text is None:
                break
            stripped = mt.text.rstrip(QUAD_CHARS)
            if stripped == "":
                om.remove(prev)
            elif stripped != mt.text:
                mt.text = stripped
                if stripped.startswith(" ") or stripped.endswith(" "):
                    mt.set(f"{{{XML_NS}}}space", "preserve")
                break
            else:
                break
        tbl = make_eq_table(omp, label=label)
        idx = list(body).index(p)
        body.remove(p)
        body.insert(idx, tbl)
        eq_map[label] = tbl
    return eq_map


def tokenize_pascal_line(line):
    """Simple, faithful Object Pascal tokenizer matching pandoc *Tok styles."""
    tokens = []
    i, n = 0, len(line)
    while i < n:
        ch = line[i]
        # Line comment //
        if ch == "/" and i + 1 < n and line[i + 1] == "/":
            tokens.append(("CommentTok", line[i:]))
            break
        # Brace comment { ... }
        if ch == "{":
            j = line.find("}", i)
            if j == -1:
                tokens.append(("CommentTok", line[i:]))
                break
            tokens.append(("CommentTok", line[i : j + 1]))
            i = j + 1
            continue
        # String literal '...'
        if ch == "'":
            j = i + 1
            while j < n:
                if line[j] == "'":
                    if j + 1 < n and line[j + 1] == "'":
                        j += 2
                    else:
                        j += 1
                        break
                else:
                    j += 1
            tokens.append(("StringTok", line[i:j]))
            i = j
            continue
        # Identifier / keyword / type
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (line[j].isalnum() or line[j] == "_"):
                j += 1
            word = line[i:j]
            low = word.lower()
            if low in PASCAL_KW:
                tokens.append(("KeywordTok", word))
            elif low in PASCAL_TYPES:
                tokens.append(("DataTypeTok", word))
            else:
                tokens.append(("NormalTok", word))
            i = j
            continue
        # Number
        if ch.isdigit():
            j = i + 1
            is_flt = False
            while j < n and (line[j].isdigit() or line[j] in ".eE"):
                if line[j] in ".eE":
                    if line[j] == "." and j + 1 < n and line[j + 1] == ".":
                        break
                    is_flt = True
                    if line[j] in "eE" and j + 1 < n and line[j + 1] in "+-":
                        j += 1
                j += 1
            tokens.append(("FloatTok" if is_flt else "DecValTok", line[i:j]))
            i = j
            continue
        # Accumulate whitespace / punctuation into NormalTok
        j = i + 1
        while j < n and not (
            line[j].isalnum() or line[j] in "_'{/"
        ):
            j += 1
        tokens.append(("NormalTok", line[i:j]))
        i = j
    return tokens


def make_code_para(src_lines, start_line, end_line, num_width=4):
    """Build a SourceCode paragraph matching existing A1 listing style exactly."""
    p = etree.Element(W + "p")
    ppr = etree.SubElement(p, W + "pPr")
    ps = etree.SubElement(ppr, W + "pStyle")
    ps.set(W + "val", "SourceCode")
    in_brace = False
    for ln in range(start_line, end_line + 1):
        if ln > start_line:
            rbr = etree.SubElement(p, W + "r")
            etree.SubElement(rbr, W + "br")
        # Line number run (#8C8C8C, sz 16 = 8 pt, VerbatimChar)
        rn = etree.SubElement(p, W + "r")
        rpr = etree.SubElement(rn, W + "rPr")
        rs = etree.SubElement(rpr, W + "rStyle")
        rs.set(W + "val", "VerbatimChar")
        col = etree.SubElement(rpr, W + "color")
        col.set(W + "val", "8C8C8C")
        for tag in ("sz", "szCs"):
            sz = etree.SubElement(rpr, W + tag)
            sz.set(W + "val", "16")
        tn = etree.SubElement(rn, W + "t")
        tn.set(f"{{{XML_NS}}}space", "preserve")
        tn.text = str(ln).rjust(num_width) + "  "

        code = src_lines[ln - 1]
        if in_brace:
            j = code.find("}")
            if j == -1:
                toks = [("CommentTok", code)]
            else:
                toks = [("CommentTok", code[: j + 1])] + tokenize_pascal_line(code[j + 1 :])
                in_brace = False
        else:
            toks = tokenize_pascal_line(code)
            if toks and toks[-1][0] == "CommentTok" and toks[-1][1].startswith("{") and "}" not in toks[-1][1]:
                in_brace = True
        for style_id, text in toks:
            if not text:
                continue
            r = etree.SubElement(p, W + "r")
            rp = etree.SubElement(r, W + "rPr")
            rs2 = etree.SubElement(rp, W + "rStyle")
            rs2.set(W + "val", style_id)
            t = etree.SubElement(r, W + "t")
            t.set(f"{{{XML_NS}}}space", "preserve")
            t.text = text
    return p


def read_ascii_lines(path):
    return open(path, encoding="ascii").read().replace("\r\n", "\n").split("\n")


def build_line_map(old_lines, new_lines):
    mp = {}
    for a, b, sz in difflib.SequenceMatcher(
        None, old_lines, new_lines, autojunk=False
    ).get_matching_blocks():
        for k in range(sz):
            mp[a + k + 1] = b + k + 1
    return mp


def find_routine_range(lines, header_prefix):
    """Locate 1-based [start, end] of a top-level Delphi routine in implementation."""
    impl_start = 1
    for i, l in enumerate(lines, 1):
        if l.strip().lower() == "implementation":
            impl_start = i + 1
            break
    start = None
    for i in range(impl_start, len(lines) + 1):
        if lines[i - 1].startswith(header_prefix):
            start = i
            break
    assert start is not None, f"Header not found after implementation: {header_prefix}"
    for i in range(start + 1, len(lines) + 1):
        if lines[i - 1] == "end;":
            return start, i
    raise RuntimeError(f"Matching end; not found for {header_prefix}")


def update_all_code_listings(body):
    old_hh, new_hh = read_ascii_lines(OLD_HH), read_ascii_lines(NEW_HH)
    old_u1, new_u1 = read_ascii_lines(OLD_U1), read_ascii_lines(NEW_U1)
    mp_hh = build_line_map(old_hh, new_hh)
    mp_u1 = build_line_map(old_u1, new_u1)

    # First replace the two modified listing tables' changed routine paragraphs
    tbl_hh_cable = None
    tbl_u1_cable = None
    for tbl in body.findall(W + "tbl"):
        txt = "".join(tbl.itertext())
        if "function DefaultCableParams: TCableParams;" in txt and "procedure SimulateCable(" in txt:
            tbl_hh_cable = tbl
        elif "procedure TForm1.PlotCable(ASites: Integer);" in txt and "procedure TForm1.ReportCable(" in txt:
            tbl_u1_cable = tbl
    assert tbl_hh_cable is not None and tbl_u1_cable is not None

    # Renumber ALL unchanged paragraphs across ALL listing tables BEFORE replacing
    def num_text_node(r):
        rpr, t = r.find(W + "rPr"), r.find(W + "t")
        if rpr is None or t is None:
            return None
        col = rpr.find(W + "color")
        if col is None or col.get(W + "val") != "8C8C8C":
            return None
        return t if re.fullmatch(r"\s*\d+\s+", t.text or "") else None

    def same(src, n, code):
        return 0 < n <= len(src) and src[n - 1].strip() == code.strip()

    skip_paras = set()
    for p in tbl_hh_cable.findall(".//" + W + "p"):
        skip_paras.add(p)
    for p in tbl_u1_cable.findall(".//" + W + "p"):
        pt = "".join(p.itertext())
        if "procedure TForm1.PlotCable(" in pt or "procedure TForm1.ReportCable(" in pt:
            skip_paras.add(p)

    hh_renum, u1_renum, markers_renum = 0, 0, 0
    for tbl in body.findall(W + "tbl"):
        rows = tbl.findall(W + "tr")
        cols = tbl.findall(f"./{W}tblGrid/{W}gridCol")
        if not (len(rows) == 1 and len(cols) == 1):
            continue
        for p in tbl.findall(".//" + W + "p"):
            if p in skip_paras:
                continue
            items, cur = [], None
            for r in p.findall(W + "r"):
                t = num_text_node(r)
                if t is not None:
                    cur = {"t": t, "n": int(t.text), "code": ""}
                    items.append(cur)
                elif r.find(W + "br") is not None:
                    cur = None
                else:
                    for x in r.findall(W + "t"):
                        if cur is not None:
                            cur["code"] += x.text or ""
                        else:
                            items.append({"loose": x})
            if not any("n" in it for it in items):
                continue
            # Decide file for the whole paragraph by voting over unique matches
            votes_u, votes_h, votes_o = 0, 0, 0
            for it in items:
                if "n" in it:
                    u = same(old_u1, it["n"], it["code"])
                    h = same(old_hh, it["n"], it["code"])
                    if u and not h:
                        votes_u += 1
                    elif h and not u:
                        votes_h += 1
                    elif not u and not h:
                        votes_o += 1
            if votes_u > votes_h and votes_u >= votes_o:
                mp_use, kind = mp_u1, "U"
            elif votes_h > votes_u and votes_h >= votes_o:
                mp_use, kind = mp_hh, "H"
            else:
                continue  # EquationViewer.pas or snippet (unchanged)
            for it in items:
                if "n" in it:
                    old_n = it["n"]
                    assert old_n in mp_use, f"Unmapped {kind} line {old_n}: {it['code']!r}"
                    new_n = mp_use[old_n]
                    m = re.fullmatch(r"(\s*)(\d+)(\s+)", it["t"].text)
                    width = max(len(m.group(1)) + len(m.group(2)), len(str(new_n)))
                    it["t"].text = str(new_n).rjust(width) + m.group(3)
                    if kind == "H":
                        hh_renum += 1
                    else:
                        u1_renum += 1
                elif "loose" in it and "omitted" in (it["loose"].text or ""):
                    def sub_rng(mo):
                        nonlocal markers_renum
                        a, b = int(mo.group(1)), int(mo.group(2))
                        assert a in mp_use and b in mp_use, f"Unmapped marker {kind} {a}-{b}"
                        markers_renum += 1
                        return f"lines {mp_use[a]}-{mp_use[b]} omitted"
                    it["loose"].text = re.sub(
                        r"lines (\d+)-(\d+) omitted", sub_rng, it["loose"].text
                    )

    # Rebuild tbl_hh_cable cell with full DefaultCableParams, SegmentPeakVelocityMs, SimulateCable
    tc_hh = tbl_hh_cable.find(f".//{W}tc")
    for p in list(tc_hh.findall(W + "p")):
        tc_hh.remove(p)
    r_def = find_routine_range(new_hh, "function DefaultCableParams: TCableParams;")
    r_seg = find_routine_range(new_hh, "function SegmentPeakVelocityMs(")
    r_sim = find_routine_range(new_hh, "procedure SimulateCable(")
    tc_hh.append(make_code_para(new_hh, r_def[0], r_def[1], num_width=4))
    tc_hh.append(make_code_para(new_hh, r_seg[0], r_seg[1], num_width=4))
    tc_hh.append(make_code_para(new_hh, r_sim[0], r_sim[1], num_width=4))

    # Replace PlotCable and ReportCable paragraphs inside tbl_u1_cable
    tc_u1 = tbl_u1_cable.find(f".//{W}tc")
    r_plt = find_routine_range(new_u1, "procedure TForm1.PlotCable(")
    r_rep = find_routine_range(new_u1, "procedure TForm1.ReportCable(")
    for p in list(tc_u1.findall(W + "p")):
        pt = "".join(p.itertext())
        if "procedure TForm1.PlotCable(" in pt:
            idx = list(tc_u1).index(p)
            tc_u1.remove(p)
            tc_u1.insert(idx, make_code_para(new_u1, r_plt[0], r_plt[1], num_width=4))
        elif "procedure TForm1.ReportCable(" in pt:
            idx = list(tc_u1).index(p)
            tc_u1.remove(p)
            tc_u1.insert(idx, make_code_para(new_u1, r_rep[0], r_rep[1], num_width=4))

    print(
        f"Listings updated: HH renumbered={hh_renum}, Unit1 renumbered={u1_renum}, "
        f"markers={markers_renum} | regenerated HH {r_def},{r_seg},{r_sim}; "
        f"Unit1 {r_plt},{r_rep}"
    )


def insert_after(parent, anchor, elements):
    idx = list(parent).index(anchor) + 1
    for offset, el in enumerate(elements):
        parent.insert(idx + offset, el)


def insert_before(parent, anchor, elements):
    idx = list(parent).index(anchor)
    for offset, el in enumerate(elements):
        parent.insert(idx + offset, el)


def add_exam_derivations(body, eq_map, new_eqs):
    """Insert exam-style unnumbered intermediate steps + Step 9 + Eqs 2.23-2.25."""
    def note(txt):
        return make_para(txt, style="BodyText1", space_before=30, space_after=20)

    def eq_unnum(key):
        return make_eq_table(new_eqs[key], label=None)

    def eq_num(key, lbl):
        return make_eq_table(new_eqs[key], label=lbl)

    # Expand Section 2.2.3 step by step (keeping existing equation numbers untouched)
    insert_before(body, eq_map["2.7"], [
        eq_unnum("EQ_2_6a"),
        note("Cancelling the two minus signs yields the second-order relation between voltage and membrane current:"),
    ])
    insert_before(body, eq_map["2.8"], [
        note("Dividing both sides by (ro + ri) and isolating the time derivative gives:"),
        eq_unnum("EQ_2_7a"),
        note("Writing the per-length membrane quantities in terms of the cylindrical axon radius a cancels the circumference factor 2 pi a, and converting ohm times uF (= us) to ms introduces the factor 1000 in the numerical unit:"),
        eq_unnum("EQ_2_7b1"),
        eq_unnum("EQ_2_7b2"),
        note("Adding the external stimulus density Jin yields the standard cable equation:"),
    ])
    insert_before(body, eq_map["2.11"], [
        note("Grouping like powers of h explicitly exposes the cancellation of every odd-order derivative term:"),
        eq_unnum("EQ_2_10a"),
    ])
    insert_before(body, eq_map["2.12"], [
        note("Rearranging first for h^2 v_xx before dividing every term by h^2:"),
        eq_unnum("EQ_2_11a"),
    ])
    insert_before(body, eq_map["2.14"], [
        note("Subtracting v_j^n from both sides and dividing through by the time step k:"),
        eq_unnum("EQ_2_13a"),
    ])
    insert_before(body, eq_map["2.16"], [
        note("Multiplying both sides by k and factoring out the dimensionless diffusion ratio D k / h^2:"),
        eq_unnum("EQ_2_15a"),
    ])
    insert_before(body, eq_map["2.19"], [
        note("Approximating the zero-flux derivative with a central difference at each end introduces the ghost nodes v_-1^n and v_N^n:"),
        eq_unnum("EQ_2_18a"),
        eq_unnum("EQ_2_18b"),
        note("Substituting these two expressions into the interior update produces the boundary equations:"),
    ])
    insert_before(body, eq_map["2.20"], [
        note("Substituting the Fourier mode into the homogeneous diffusion equation gives:"),
        eq_unnum("EQ_2_19a"),
        note("Dividing every term by the nonzero common factor xi^n exp(i beta j h) and applying Euler's identity with the trigonometric half-angle identity:"),
        eq_unnum("EQ_2_20a"),
    ])
    insert_before(body, eq_map["2.21a"], [
        note("Writing the averaged spatial operator explicitly before moving the unknown n+1 terms to the left-hand side:"),
        eq_unnum("EQ_2_21a_step"),
    ])
    insert_before(body, eq_map["2.21b"], [
        note("Substituting v_j^n = xi^n exp(i beta j h) into the diffusion part of Equation (2.21a) and applying the same half-angle identity isolates xi:"),
        eq_unnum("EQ_2_21b_step"),
    ])

    # Step 9: Steady-state passive attenuation, sealed-end cosh profile, asymptotic velocity
    # Insert right before heading 2.2.4
    h224 = next(
        el for el in body
        if el.tag == W + "p" and "".join(el.itertext()).strip().startswith("2.2.4 Problem 3")
    )
    step9 = [
        make_rich_para([
            ("Step 9, passive attenuation length constant and asymptotic peak speed. ", "b"),
            "To explain why voltage amplitude falls along a passive cable, set the time derivative and external stimulus to zero in Equation (2.8) with Jion = gm v:",
        ], space_before=80, space_after=20),
        eq_unnum("EQ_2_21c_step"),
        note("Introducing the passive membrane resistance per unit length rm = 1 / (2 pi a gm) yields the linear second-order ordinary differential equation defining the characteristic space (length) constant lambda:"),
        eq_num("EQ_2_21c", "2.21c"),
        note("Its general solution combines a decaying exponential and a growing (reflected) exponential. Imposing v(0) = v0 at the driven end and either v(infinity) = 0 on an unbounded axon or zero axial current dv/dx = 0 at x = L on a sealed cable determines C1 and C2:"),
        eq_unnum("EQ_2_21d_step"),
        note("Factoring out exp(-L/lambda) converts the finite-cable solution into a hyperbolic cosine ratio:"),
        eq_num("EQ_2_21d", "2.21d"),
        note("For the lecturer-scale passive cable (a = 5 um, Ri = 35.4 ohm*cm, ro = 0, gm = 0.6773 mS/cm^2, L = 2 mm), Equation (2.21c) gives lambda = sqrt(5e-4 / (2 * 35.4 * 0.6773e-3)) = 0.1021 cm = 1.021 mm, and the membrane time constant is tau_m = Cm / gm = 1 / 0.6773 = 1.476 ms. At x = L = 2 mm (L/lambda = 1.959), the steady-state infinite cable retains exp(-1.959) = 14.1 %, whereas the sealed end retains 1 / cosh(1.959) = 27.6 % because reflected axial current piles up at the boundary. For a brief transient action potential, the membrane capacitance attenuates high-frequency components more strongly than DC, so the measured first-wave retention in Section 2.3.6 drops to 17.2 % (versus 8.6 % on an effectively unbounded 6 mm cable)."),
        note("For a Dirac impulse injected into an infinite linear passive cable, the Green's function decays by both diffusion and leakage; setting dv_imp/dt = 0 gives the exact peak arrival time t_peak(x):"),
        eq_unnum("EQ_2_21e_step1"),
        eq_unnum("EQ_2_21e_step2"),
        note("Taking the reciprocal of dt_peak/dx in the far field (x >> lambda) produces the characteristic asymptotic electrotonic peak speed:"),
        eq_num("EQ_2_21e", "2.21e"),
        note("This gives v_inf = 2 * 1.021 / 1.476 = 1.383 m/s for the 5 um passive axon and v_inf = 2 * 7.045 / 1.476 = 9.54 m/s for the 238 um passive squid axon. Because the lecturer-scale cable is driven by a finite-width biphasic APG waveform rather than a zero-width impulse and is terminated by a sealed end at L = 2 mm, local segment velocities deviate systematically from v_inf, as quantified in Section 2.3.6."),
    ]
    insert_before(body, h224, step9)

    # In Section 2.2.4, right after Eq (2.22), add Eqs (2.23), (2.24), (2.25)
    after_222 = eq_map["2.22"].getnext()  # sentence explaining 25%-75% window
    extra_224 = [
        note("Because a passive cable (and an active cable near high-temperature heat block) decays below the 0 mV crossing threshold, Equation (2.22) evaluates to NaN in those regimes. In revision round 2 (UI v4.5), SimulateCable additionally computes the local segment propagation speed from first-wave peak arrival times between any two nodes j and j+1 (helper SegmentPeakVelocityMs):"),
        eq_num("EQ_2_23", "2.23"),
        note("To eliminate time-grid quantization noise of size k = 0.01 ms when computing delta t_peak over short 0.4 mm segments, each node's discrete peak sample y_p = Vm(x_j, p k) and its two immediate neighbours y_{p-1} and y_{p+1} are fitted with a three-point parabola whose vertex offset delta refines t_peak:"),
        eq_num("EQ_2_24", "2.24"),
        note("During multi-wave trains (for example a 15 to 20 ms pulse interval), supernormal excitability can raise the second spike peak slightly above the first (33.40 mV vs 33.03 mV). To prevent cross-wave aliasing, SimulateCable locks the first-wave peak at each node once the voltage rises at least 0.05 mV above V_rest = -70 mV (exceeding the ~0.007 mV resting drift of VL = -10.613 mV) and then drops below 50 % of its own peak depolarization. Global peak Vm(x) is preserved separately for the envelope series serPeakEnv. Spatial attenuation is reported via the relative amplitude retention A(x) and local axial gradient g_j:"),
        eq_num("EQ_2_25", "2.25"),
    ]
    insert_after(body, after_222, extra_224)


def replace_para_substring(body, starts_with, old_sub, new_sub):
    assert_no_dashes(new_sub, f"replace_para({starts_with[:20]})")
    for el in body:
        if el.tag == W + "p":
            full = "".join(el.itertext())
            if full.startswith(starts_with):
                # Try single-run replacement first to preserve inline formatting/OMML
                for t in el.iter(W + "t"):
                    if t.text and old_sub in t.text:
                        t.text = t.text.replace(old_sub, new_sub, 1)
                        return True
                # Fallback: search across runs in a paragraph without oMath
                if el.find(M + "oMath") is None and old_sub in full:
                    new_full = full.replace(old_sub, new_sub, 1)
                    st_el = el.find(f"./{W}pPr/{W}pStyle")
                    st = st_el.get(W + "val") if st_el is not None else "BodyText1"
                    for r in list(el.findall(W + "r")):
                        el.remove(r)
                    el.append(make_run(new_full, font="Times New Roman"))
                    return True
    raise RuntimeError(f"Substring {old_sub!r} not found in paragraph starting {starts_with!r}")


def append_to_para(body, starts_with, suffix):
    assert_no_dashes(suffix, "append_to_para")
    for el in body:
        if el.tag == W + "p" and "".join(el.itertext()).startswith(starts_with):
            el.append(make_run(suffix, font="Times New Roman"))
            return
    raise RuntimeError(f"Paragraph not found: {starts_with!r}")


def build_section_2_3_6(fig_rids, start_docpr_id):
    """Build Section 2.3.6 elements directly from FPC CSV outputs."""
    els = []
    els.append(make_para(
        "2.3.6 Propagation Attenuation, Local Peak Velocity, and Parameter Trials",
        style="Heading3", keep_next=True,
    ))
    els.append(make_para(
        "To resolve the class revision note asking why voltage amplitude decreases with distance along the axon and how local propagation speed v = delta x / delta t behaves across positions, four systematic trial groups were executed using the compiled HHModel.pas numerical core (trial_a1.dpr, Free Pascal 3.2.2, identical arithmetic to the Delphi simulator) and verified directly in UI v4.5. All peak arrival times use the three-point parabolic refinement of Equation (2.24) with first-wave locking.",
        style="FirstParagraph",
    ))

    # --- Subsection A: Node-by-node comparison and Table 2.6 ---
    els.append(make_rich_para([
        ("Spatial attenuation and local velocity across cable regimes. ", "b"),
        "Table 2.6 lists the node-by-node wave-1 peak potential V_peak(x), depolarization amplitude above rest (V_peak - V_rest, with V_rest = -70 mV), amplitude retention A(x), parabolic peak time t_peak, local segment velocity v_seg = delta x / delta t_peak (in m/s), axial voltage gradient dV/dx (in mV/mm), and reciprocal decay slope dx/|dV| (in mm/mV). Comparing the lecturer-scale passive 2 mm cable (FTCS h = 0.4 mm and fine-grid Crank-Nicolson h = 0.1 mm), an elongated 6 mm passive cable (removing boundary reflection on 0 to 2 mm), and an active HH 2 mm cable isolates every mechanism cleanly.",
    ], space_before=60, space_after=40))

    prof = load_csv("r2_profiles.csv")
    by_case = {}
    for r in prof:
        by_case.setdefault(r["case"], []).append(r)

    def fmt(s, dec=2):
        return "-" if s in ("", None) else f"{float(s):.{dec}f}"

    t26_rows = []
    t26_rows.append(("__SUB__", "Passive lecturer preset: a = 5 um, L = 2.0 mm, FTCS h = 0.4 mm (r = 0.044, lambda = 1.021 mm)"))
    for r in by_case["passive_lec_2mm_ftcs"]:
        t26_rows.append([
            fmt(r["x_mm"], 1), fmt(r["first_peak_mV"], 2), fmt(r["amp_mV"], 2),
            fmt(r["amp_ratio_pct"], 1), fmt(r["t_peak_ms"], 3),
            fmt(r["v_seg_ms"], 3), fmt(r["dv_dx_mV_mm"], 1), fmt(r["dx_per_dv_mm_mV"], 4),
        ])
    t26_rows.append(("__SUB__", "Passive fine-grid check: a = 5 um, L = 2.0 mm, CN h = 0.1 mm (r = 0.706, sampled every 0.4 mm)"))
    pf = by_case["passive_lec_2mm_cn_fine"]
    prev_f = None
    for idx in (0, 4, 8, 12, 16, 20):
        r = pf[idx]
        if prev_f is None:
            vs, g, rinv = "-", "-", "-"
        else:
            dtp = float(r["t_peak_ms"]) - float(prev_f["t_peak_ms"])
            dv = float(r["first_peak_mV"]) - float(prev_f["first_peak_mV"])
            vs = f"{0.4 / dtp:.3f}"
            g = f"{dv / 0.4:.1f}"
            rinv = f"{0.4 / abs(dv):.4f}"
        t26_rows.append([
            fmt(r["x_mm"], 1), fmt(r["first_peak_mV"], 2), fmt(r["amp_mV"], 2),
            fmt(r["amp_ratio_pct"], 1), fmt(r["t_peak_ms"], 3), vs, g, rinv,
        ])
        prev_f = r
    t26_rows.append(("__SUB__", "Passive long cable (no reflection in 0 to 2 mm): a = 5 um, L = 6.0 mm, FTCS h = 0.4 mm"))
    for r in by_case["passive_lec_6mm_ftcs"][:6]:
        t26_rows.append([
            fmt(r["x_mm"], 1), fmt(r["first_peak_mV"], 2), fmt(r["amp_mV"], 2),
            fmt(r["amp_ratio_pct"], 1), fmt(r["t_peak_ms"], 3),
            fmt(r["v_seg_ms"], 3), fmt(r["dv_dx_mV_mm"], 1), fmt(r["dx_per_dv_mm_mV"], 4),
        ])
    t26_rows.append(("__SUB__", "Active HH cable at lecturer scale: a = 5 um, L = 2.0 mm, CN h = 0.1 mm (sampled every 0.4 mm)"))
    af = by_case["active_lec_2mm_cn"]
    prev_a = None
    for idx in (0, 4, 8, 12, 16, 20):
        r = af[idx]
        if prev_a is None:
            vs, g, rinv = "-", "-", "-"
        else:
            dtp = float(r["t_peak_ms"]) - float(prev_a["t_peak_ms"])
            dv = float(r["first_peak_mV"]) - float(prev_a["first_peak_mV"])
            vs = f"{0.4 / dtp:.3f}"
            g = f"{dv / 0.4:.1f}"
            rinv = f"{0.4 / abs(dv):.4f}" if abs(dv) > 1e-4 else "-"
        t26_rows.append([
            fmt(r["x_mm"], 1), fmt(r["first_peak_mV"], 2), fmt(r["amp_mV"], 2),
            fmt(r["amp_ratio_pct"], 1), fmt(r["t_peak_ms"], 3), vs, g, rinv,
        ])
        prev_a = r

    els.append(make_para(
        "Table 2.6. Node-by-node wave-1 peak voltage, attenuation, peak time, and local segment velocity (a = 5 um, APG drive Jin = -10 uA/cm2, gm = 0.6773 mS/cm2)",
        style="CaptionText", keep_next=True, space_before=80, space_after=30,
    ))
    els.append(make_data_table(
        ["x (mm)", "Vpeak (mV)", "Amp (mV)", "A(x) (%)", "t_peak (ms)", "v_seg (m/s)", "dV/dx (mV/mm)", "dx/|dV| (mm/mV)"],
        t26_rows,
        [820, 1100, 1020, 960, 1140, 1140, 1360, 1486],
        aligns=["right"] * 8,
        font_hp=15,
    ))

    # Figure 2.11
    rid11, w11, h11 = fig_rids["fig2_11_r2_atten_vel.png"]
    els.append(make_figure_para(rid11, start_docpr_id, "fig2_11_r2_atten_vel.png", w11, h11))
    els.append(make_para(
        "Figure 2.11. Peak voltage V_peak(x) and local segment velocity v_seg = delta x / delta t_peak: (a) lecturer-scale 2 mm cables versus steady DC exp(-x/lambda); (b) passive local velocity isolating the 3.60 m/s sealed-end jump against the 6 mm cable; (c) active, passive, and subthreshold squid axon (60 mm); (d) squid local velocity (5 mm spans).",
        style="CaptionText", space_after=60,
    ))

    # "Reason?" dense explanation paragraphs
    els.append(make_rich_para([
        ("Physical explanation (\"Reason?\"). ", "b"),
        "Four coupled mechanisms explain both the amplitude-distance profile and the apparent rise in local velocity reported in Table 2.6 and Figure 2.11. First, ",
        ("passive cable attenuation", "i"),
        " occurs whenever the membrane behaves linearly (Jion = gm v, as in the lecturer's RC transmission line) or when an active HH membrane receives a subthreshold stimulus (such as -30 uA/cm2 in Figure 2.11c). Axial current leaks continuously outward through gm and charges the distributed capacitance cm = 2 pi a Cm, so the wave loses energy with distance. On the 2 mm lecturer preset (lambda = 1.021 mm), depolarization drops from 105.26 mV at x = 0 to 18.10 mV at x = 2.0 mm (17.2 % remaining, 82.8 % attenuation), and nodes 1 to 5 never cross 0 mV, explaining why the 0 mV crossing velocity evaluates to NaN whereas the 25 % to 75 % peak velocity equals 1.237 m/s (1.236 m/s with gm = 0.677 in the golden harness). Second, ",
        ("active membrane regeneration", "i"),
        " reverses this decay on a healthy axon: once local depolarization reaches threshold, voltage-gated sodium channels (m^3 h) supply fresh inward current at every node. Consequently, on the 60 mm squid giant axon the peak stays flat at 33.03 mV and velocity stays constant at 12.037 m/s across the interior (x = 15 to 45 mm). Even on the thin 2 mm axon (Figure 2.11a), enabling the HH membrane restores full regeneration (32.49 to 37.03 mV).",
    ], space_before=40, space_after=40))

    els.append(make_para(
        "Third, the zero-flux sealed-end boundary condition (dv/dx = 0 at x = L, ISS-013) produces a dramatic apparent acceleration near the terminal in both passive and active cables. Because axial current cannot exit node N-1, the forward wave reflects in phase with the incident wave, elevating the terminal peak (-51.90 mV vs -60.94 mV on the 6 mm passive cable; 37.32 mV vs 33.03 mV on the 60 mm active squid axon) and forcing the last two nodes to reach their maxima nearly simultaneously. On the lecturer preset, delta t_peak over the last 0.4 mm shrinks from 0.305 ms to 0.111 ms, pushing v_seg from 1.310 m/s to 3.605 m/s (nearly three times faster). Slightly upstream (0.8 to 1.2 mm), the delayed reflected tail shifts the composite peak later (4.120 ms vs 4.005 ms on the 6 mm cable), creating the mild dip to 1.117 m/s. Matching the FTCS coarse grid (h = 0.4 mm) against Crank-Nicolson (h = 0.1 mm) yields 3.575 m/s and 1.093 m/s, confirming this is a true PDE boundary effect rather than a coarse-grid artifact. Fourth, waveform dispersion governs the boundary-free trend: driven by a finite-width biphasic APG waveform with afterhyperpolarization (L = 6 mm), v_seg rises gently from 1.264 to 1.502 m/s (approaching and slightly exceeding 2 lambda / tau_m = 1.383 m/s), whereas a brief 0.5 ms current pulse on a passive 60 mm squid cable slows down monotonically from 48.87 m/s near the source toward 2 lambda / tau_m = 9.54 m/s (Figure 2.11d). For completeness, the reciprocal spatial decay slope dx/|dV| (last column of Table 2.6) also grows sharply with x (0.0089 to 0.2714 mm/mV) because the exponential flattens, but its unit is mm/mV rather than m/s and must not be confused with propagation velocity v = delta x / delta t_peak.",
        style="BodyText1", space_after=60,
    ))

    # --- Trial Group 1: Stimulus Amplitude and Pulse Frequency ---
    els.append(make_rich_para([
        ("Trial group 1: input current amplitude and pulse-train frequency (Iin in uA/cm2). ", "b"),
        "Three sweeps test the role of excitation strength and repetition rate: (1A) single 0.5 ms current pulses from -20 to -500 uA/cm2 on the active 60 mm squid axon; (1B) three-pulse current trains (-150 uA/cm2, 0.5 ms) with inter-pulse intervals from 5 to 30 ms (33.3 to 200 Hz); and (1C) Tab-1 APG step currents from -5 to -40 uA/cm2 driving the passive 2 mm cable. Results appear in Tables 2.7 and 2.8 and Figure 2.12.",
    ], space_before=60, space_after=30))

    r1a = load_csv("r2_trial1a_amp.csv")
    r1c = load_csv("r2_trial1c_apg_passive.csv")
    t27_rows = [("__SUB__", "1A. Active squid axon (a = 238 um, L = 60 mm, single 0.5 ms current pulse at x <= 2 mm)")]
    for r in r1a:
        status = "AP" if r["propagates"] == "1" else "Decay"
        t27_rows.append([
            fmt(r["stim_amp_uA_cm2"], 0), status,
            fmt(r["peak_x0_mV"], 2), fmt(r["peak_x30_mV"], 2), fmt(r["peak_x60_mV"], 2),
            fmt(r["ratio_mid_pct"], 1), fmt(r["tp15_ms"], 3), fmt(r["v_peak_ms"], 3),
        ])
    t27_rows.append(("__SUB__", "1C. Passive lecturer 2 mm cable driven by Tab-1 APG step (60 ms run, gm = 0.6773 mS/cm2)"))
    for r in r1c:
        st = f"{r['apg_spikes_60ms']} AP" + (f" ({fmt(r['steady_freq_Hz'], 1)} Hz)" if r["steady_freq_Hz"] else "")
        t27_rows.append([
            fmt(r["jin_uA_cm2"], 0), st,
            fmt(r["peak_x0_mV"], 2), fmt(r["peak_x08_mV"], 2), fmt(r["peak_x20_mV"], 2),
            fmt(r["amp_ret_pct"], 2), fmt(r["v_seg45_ms"], 3), fmt(r["v_peak_25_75_ms"], 3),
        ])
    els.append(make_para(
        "Table 2.7. Stimulus amplitude trials: active squid single pulse (1A; columns 4, 7 = x=30 mm peak, tp15) and passive 2 mm APG drive (1C; columns 4, 7 = x=0.8 mm peak, terminal v_seg45)",
        style="CaptionText", keep_next=True, space_before=60, space_after=30,
    ))
    els.append(make_data_table(
        ["Jin (uA/cm2)", "Response", "x=0 (mV)", "Mid (mV)", "End (mV)", "Ret. (%)", "tp15 / v45", "v_peak (m/s)"],
        t27_rows,
        [1140, 1460, 1020, 1020, 1020, 960, 1180, 1226],
        aligns=["right", "left", "right", "right", "right", "right", "right", "right"],
        font_hp=15,
    ))

    r1b = load_csv("r2_trial1b_freq.csv")
    t28_rows = [("__SUB__", "1B. Active squid 3-pulse train (-150 uA/cm2, 0.5 ms; v_peak measured across x = 15 to 45 mm)")]
    by_iv = {}
    for r in r1b:
        by_iv.setdefault(r["interval_ms"], []).append(r)
    for iv, grp in by_iv.items():
        p1, p2, p3 = grp[0], grp[1], grp[2]
        if p2["fired_at_x45"] == "0":
            regime = "2:1 block (P2 refr.)"
        elif float(p2["v_peak_ms"]) < 11.95:
            regime = "Rel. refr. slowing"
        elif float(p2["v_peak_ms"]) > 12.10:
            regime = "Supernormal speedup"
        else:
            regime = "Rested recovery"
        t28_rows.append([
            fmt(iv, 1), fmt(p1["freq_Hz"], 1),
            fmt(p1["v_peak_ms"], 3),
            "blocked" if p2["fired_at_x45"] == "0" else f"{fmt(p2['peak_x15_mV'], 1)} / {fmt(p2['v_peak_ms'], 2)}",
            f"{fmt(p3['peak_x15_mV'], 1)} / {fmt(p3['v_peak_ms'], 2)}",
            regime,
        ])
    rw = load_csv("r2_trial1_waves.csv")
    t28_rows.append(("__SUB__", "1D. Passive 2 mm preset (APG Jin = -10 uA/cm2): successive waves 1 to 4 peak and terminal v_seg"))
    for w in range(1, 5):
        sub = [r for r in rw if int(r["wave"]) == w]
        ret = 100.0 * float(sub[5]["amp_mV"]) / float(sub[0]["amp_mV"])
        t28_rows.append([
            f"Wave {w}", fmt(sub[0]["t_peak_ms"], 2) + " ms",
            fmt(sub[0]["peak_vm_mV"], 2) + " mV",
            fmt(sub[2]["peak_vm_mV"], 2) + " mV",
            fmt(sub[5]["peak_vm_mV"], 2) + f" ({ret:.1f}%)",
            f"v01={fmt(sub[1]['v_seg_ms'], 2)}, v45={fmt(sub[5]['v_seg_ms'], 2)}",
        ])
    els.append(make_para(
        "Table 2.8. Pulse-train frequency trial on active squid axon (1B, peak mV / velocity m/s) and successive APG waves on the passive 2 mm cable (1D)",
        style="CaptionText", keep_next=True, space_before=80, space_after=30,
    ))
    els.append(make_data_table(
        ["Int. / Wave", "Freq / t0", "P1 / x=0", "P2 / x=0.8", "P3 / x=2.0", "Regime / v_seg (m/s)"],
        t28_rows,
        [1080, 1120, 1280, 1620, 1680, 2246],
        aligns=["right", "right", "right", "right", "right", "left"],
        font_hp=15,
    ))

    rid12, w12, h12 = fig_rids["fig2_12_r2_stim_trials.png"]
    els.append(make_figure_para(rid12, start_docpr_id + 1, "fig2_12_r2_stim_trials.png", w12, h12))
    els.append(make_para(
        "Figure 2.12. Trial group 1 (stimulus amplitude and frequency): (a) subthreshold decay versus all-or-none invariance on the active squid axon; (b) 3-pulse train conduction velocity showing 2:1 refractory block (5 to 8 ms), relative-refractory slowing (10 to 15 ms), and supernormal speedup (20 ms, 12.23 m/s); (c) successive APG waves on the passive 2 mm cable.",
        style="CaptionText", space_after=60,
    ))

    els.append(make_para(
        "Table 2.7 demonstrates two foundational properties. On the active cable (1A), pulses of -20 to -50 uA/cm2 stay subthreshold and decay passively to less than 2 % by mid-axon, whereas all suprathreshold pulses (-80 to -500 uA/cm2) produce virtually identical interior spikes (33.02 to 33.04 mV) and conduction velocities (12.031 to 12.048 m/s, less than 0.15 % spread), even though the driven node rises from 32.92 to 48.08 mV. Stronger current only reduces initiation latency (tp15 falls from 2.558 to 1.709 ms). On the linear passive cable (1C), changing the Tab-1 APG step from -5 to -40 uA/cm2 increases firing rate from 1 spike to 7 spikes in 60 ms (58.3 to 108.6 Hz) while leaving relative first-wave retention almost invariant (17.20 % to 17.13 %). In the 3-pulse train (Table 2.8, 1B), intervals of 5 to 8 ms (125 to 200 Hz) cause 2:1 block because Pulse 2 lands in the refractory period; Pulse 3 then propagates after an effective interval of 10 to 16 ms. At 10 to 12 ms all three spikes propagate with reduced amplitude and velocity (down to 9.78 m/s for Pulse 3 at 100 Hz). At 15 ms Pulse 2 exhibits a slightly taller peak (33.40 vs 33.03 mV) due to increased sodium availability during hyperpolarization, and at 20 ms (50 Hz) it conducts faster than a rested spike (12.230 vs 12.037 m/s, +1.6 % supernormal acceleration). On the passive APG train (1D), waves 2 to 4 start lower (25.4 to 25.9 mV vs 35.3 mV) because of partial sodium inactivation during sustained Tab-1 current, and all four waves show the same 3.61 m/s terminal jump.",
        style="BodyText1", space_after=60,
    ))

    # --- Trial Group 2: Radius / Diameter and Resistivity Ri ---
    els.append(make_rich_para([
        ("Trial group 2: axon diameter (radius a) and axoplasmic resistivity Ri. ", "b"),
        "Core-conductor theory predicts that for an unmyelinated axon in a large bath (ro = 0), diffusivity scales as D = a / (2 Ri Cm) and length constant as lambda = sqrt(a / (2 Ri gm)), so active conduction velocity must scale directly with sqrt(a / Ri). To eliminate finite-grid discretization drift when varying a over more than two orders of magnitude (1 to 238 um, diameter 2 to 476 um), the active radius sweep scales axon length as L = 6 sqrt(a/238) cm across 60 Crank-Nicolson segments (dt = 0.005 ms). Table 2.9 reports both active and passive sweeps.",
    ], space_before=60, space_after=30))

    rg = load_csv("r2_trial2_geom_ri.csv")
    t29_rows = []
    for grp_key, heading in [
        ("active_radius", "2A. Active HH radius sweep (Ri = 35.4 ohm*cm, scaled L = 6*sqrt(a/238) cm, 60 segments, CN)"),
        ("passive_radius", "2B. Passive 2 mm cable radius sweep (Ri = 35.4 ohm*cm, h = 0.4 mm, APG drive, CN)"),
        ("active_Ri", "2C. Active squid Ri sweep (a = 238 um, L = 60 mm, h = 1.0 mm, dt = 0.005 ms, CN)"),
        ("passive_Ri", "2D. Passive 2 mm cable Ri sweep (a = 5 um, L = 2.0 mm, h = 0.4 mm, APG drive, CN)"),
    ]:
        t29_rows.append(("__SUB__", heading))
        for r in rg:
            if r["group"] != grp_key:
                continue
            t29_rows.append([
                fmt(r["radius_um"], 0), fmt(r["diam_um"], 0), fmt(r["Ri_ohm_cm"], 1),
                fmt(r["D_cm2_ms"], 5), fmt(r["lambda_mm"], 3),
                fmt(r["peak_end_mV"], 2), fmt(r["amp_ret_pct"], 1),
                fmt(r["v_peak_ms"], 3),
                fmt(r["v_over_sqrt_a"], 4) if "radius" in grp_key else fmt(r["v_times_sqrt_Ri"], 2),
            ])
    els.append(make_para(
        "Table 2.9. Axon radius, diameter, and axoplasmic resistivity sweeps (last column: v/sqrt(a) in m/(s*um^0.5) for 2A/2B, v*sqrt(Ri) for 2C/2D)",
        style="CaptionText", keep_next=True, space_before=60, space_after=30,
    ))
    els.append(make_data_table(
        ["a (um)", "2a (um)", "Ri", "D (cm2/ms)", "lambda (mm)", "End (mV)", "Ret. (%)", "v_peak (m/s)", "Scale inv."],
        t29_rows,
        [760, 820, 740, 1220, 1140, 1060, 920, 1180, 1186],
        aligns=["right"] * 9,
        font_hp=14,
    ))

    # --- Trial Group 3: Temperature ---
    els.append(make_rich_para([
        ("Trial group 3: temperature dependence (T = 6.3 to 28.0 deg C). ", "b"),
        "In HHModel.pas, temperature scales all six gating rate constants by the Q10 = 3 factor phi = 3^((T - 6.3)/10) while leaving Ri, Cm, and maximal conductances unchanged. Fine time steps (0.0025 ms active, 0.005 ms passive) preserve explicit gating accuracy up to phi = 10.85 at 28.0 deg C. Table 2.10 and Figure 2.13c-d contrast the active squid cable (pulse -200 uA/cm2) against the passive 2 mm cable driven by a temperature-matched APG waveform (step -15 uA/cm2, fixed gm = 0.6773 mS/cm2).",
    ], space_before=60, space_after=30))

    rt = load_csv("r2_trial3_temp.csv")
    t210_rows = []
    for grp_key, heading in [
        ("active_squid", "3A. Active squid axon (a = 238 um, L = 60 mm, h = 1 mm, dt = 0.0025 ms, pulse -200 uA/cm2)"),
        ("passive_lec_apg", "3B. Passive 2 mm cable (a = 5 um, fixed gm = 0.6773 mS/cm2, lambda = 1.021 mm, APG step -15 uA/cm2)"),
    ]:
        t210_rows.append(("__SUB__", heading))
        for r in rt:
            if r["group"] != grp_key:
                continue
            t210_rows.append([
                fmt(r["temp_C"], 1), fmt(r["phi"], 3),
                fmt(r["peak_x0_mV"], 2), fmt(r["peak_mid_mV"], 2), fmt(r["peak_end_mV"], 2),
                fmt(r["amp_ret_pct"], 2), fmt(r["v_cross_ms"], 3), fmt(r["v_peak_ms"], 3),
            ])
    els.append(make_para(
        "Table 2.10. Temperature trials from 6.3 to 28.0 deg C (mid column is x = 30 mm for 3A and x = 0.8 mm for 3B; at 28.0 deg C v_cross becomes NaN because mid-axon peak is -1.46 mV < 0 mV)",
        style="CaptionText", keep_next=True, space_before=60, space_after=30,
    ))
    els.append(make_data_table(
        ["T (deg C)", "phi (-)", "x=0 (mV)", "Mid (mV)", "End (mV)", "Ret. (%)", "v_cross (m/s)", "v_peak (m/s)"],
        t210_rows,
        [1020, 960, 1100, 1100, 1100, 1020, 1360, 1366],
        aligns=["right"] * 8,
        font_hp=15,
    ))

    rid13, w13, h13 = fig_rids["fig2_13_r2_geom_ri_temp.png"]
    els.append(make_figure_para(rid13, start_docpr_id + 2, "fig2_13_r2_geom_ri_temp.png", w13, h13))
    els.append(make_para(
        "Figure 2.13. Trial groups 2 and 3 (geometry, resistivity, and temperature): (a) exact sqrt(a) scaling of active velocity (v = 0.7895 sqrt(a) m/s) and lambda; (b) inverse-sqrt(Ri) velocity and passive retention; (c) active squid velocity versus falling peak amplitude up to 28 deg C compared with HH (1952) at 18.5 deg C; (d) frequency-dispersive passive attenuation with fixed gm.",
        style="CaptionText", space_after=60,
    ))

    els.append(make_para(
        "In Table 2.9 (2A), v / sqrt(a) equals 0.7895 m/(s*um^0.5) identically to four significant figures from a = 1 to 238 um (a 56,644-fold change in axial resistance ri), confirming exact similarity invariance of the HH cable PDE. Halving or quadrupling Ri (2C) changes active velocity from 17.276 to 6.034 m/s while holding v * sqrt(Ri) within 1.2 % (72.68 to 71.80); the small drift arises from fixing h = 1 mm rather than scaling h with lambda. On the fixed 2 mm passive cable (2B, 2D), enlarging radius from 1 to 50 um lifts terminal amplitude retention from 1.23 % to 75.83 %, whereas raising Ri from 17.7 to 141.6 ohm*cm drops retention from 33.17 % to 2.00 %. In Table 2.10 (3A), warming the active squid axon accelerates conduction from 12.213 m/s (6.3 deg C) to 18.398 m/s (18.5 deg C, within 2.1 % of Hodgkin and Huxley's 18.8 m/s calculation and close to their 21.2 m/s measurement) and 22.372 m/s (28.0 deg C), but simultaneously depresses peak amplitude from 32.97 to -1.46 mV because faster sodium inactivation h and potassium activation n curtail the depolarizing overshoot before full heat block (~31 deg C). Remarkably, on the passive cable with fixed gm and invariant DC length constant lambda = 1.021 mm (3B), heating the APG source from 6.3 to 25.0 deg C drops terminal retention from 17.14 % to 6.48 % while raising apparent peak velocity from 1.230 to 2.523 m/s: a hotter, narrower spike shifts spectral energy to higher frequencies, where the capacitive membrane acts as a dispersive low-pass filter with shorter AC space constant and higher phase velocity. (At 28.0 deg C, the APG spike itself collapses to -19.16 mV and broadens, slightly raising relative retention to 7.60 %.)",
        style="BodyText1", space_after=60,
    ))

    # --- Trial Group 4: Numerics (FTCS vs CN) and Boundary Length Sweep ---
    els.append(make_rich_para([
        ("Trial group 4: FTCS versus Crank-Nicolson stability (ISS-012) and sealed-end migration (ISS-013). ", "b"),
        "Table 2.11 and Figure 2.14 first verify the von Neumann limit r = D k / h^2 <= 0.5 at fixed k = 0.01 ms across spatial grids h, and then sweep the passive cable length L from 1.2 to 6.0 mm (fixed h = 0.4 mm) to prove that the ~3x velocity jump always attaches to the sealed terminal [L - 0.4, L] mm.",
    ], space_before=60, space_after=30))

    r4a = load_csv("r2_trial4a_schemes.csv")
    r4b = load_csv("r2_trial4b_length_bc.csv")
    t211_rows = [("__SUB__", "4A. Scheme comparison at k = 0.01 ms (squid active L = 60 mm; lecturer passive L = 2 mm)")]
    for r in r4a:
        cname = "Squid act." if r["case"] == "squid_active" else "Lec. pass."
        st = "OK" if r["stable"] == "1" else "Refused"
        t211_rows.append([
            f"{cname} {r['scheme']}", fmt(r["dx_mm"], 2), fmt(r["r_diff"], 4),
            fmt(r["k_max_ms"], 5), st, fmt(r["peak_mid_mV"], 2),
            fmt(r["peak_end_mV"], 2), fmt(r["v_peak_ms"], 3),
        ])
    t211_rows.append(("__SUB__", "4B. Passive cable length sweep (a = 5 um, h = 0.4 mm, FTCS, APG Jin = -10 uA/cm2; col 4 = L/lambda)"))
    for r in r4b:
        t211_rows.append([
            f"L = {fmt(r['L_mm'], 1)} mm", r["n_nodes"] + " nod",
            fmt(r["L_over_lambda"], 2), fmt(r["peak_x08_mV"], 2),
            fmt(r["peak_end_mV"], 2), fmt(r["v_seg_04_08_ms"], 3),
            fmt(r["v_seg_penult_ms"], 3), fmt(r["v_seg_last_ms"], 3),
        ])
    els.append(make_para(
        "Table 2.11. Scheme stability and accuracy (4A) and sealed-end boundary length sweep (4B: cols 6, 7, 8 are v_seg at [0.4,0.8], [L-0.8,L-0.4], and terminal [L-0.4,L] in m/s)",
        style="CaptionText", keep_next=True, space_before=60, space_after=30,
    ))
    els.append(make_data_table(
        ["Case / L", "h / N", "r / (L/lam)", "k_max / V0.8", "Stat / Vend", "Mid / v0.4-0.8", "End / v_penult", "v_peak / v_last"],
        t211_rows,
        [1520, 840, 1020, 1140, 1020, 1140, 1140, 1206],
        aligns=["left", "right", "right", "right", "right", "right", "right", "right"],
        font_hp=14,
    ))

    rid14, w14, h14 = fig_rids["fig2_14_r2_bc_schemes.png"]
    els.append(make_figure_para(rid14, start_docpr_id + 3, "fig2_14_r2_bc_schemes.png", w14, h14))
    els.append(make_para(
        "Figure 2.14. Trial group 4: (a) sealed-end velocity jump (3.49 to 3.78 m/s) stays pinned to the terminal segment [L - 0.4, L] mm across all cable lengths L, while the fixed interior segment [0.4, 0.8] mm settles at 1.422 m/s; (b) FTCS versus Crank-Nicolson velocity and stability limit r = 0.5 (ISS-012).",
        style="CaptionText", space_after=60,
    ))

    els.append(make_para(
        "Table 2.11 (4A) confirms that whenever r <= 0.5, explicit FTCS and Crank-Nicolson agree within 0.05 mV in peak potential and 0.05 m/s in velocity. As soon as grid refinement pushes r above 0.5 (h = 0.50 and 0.25 mm on the squid cable, r = 1.345 and 5.379; h = 0.10 mm on the 2 mm cable, r = 0.706), the explicit solver safely refuses execution and reports the required k_max = h^2 / (2D), while Crank-Nicolson remains unconditionally stable and converges monotonically (11.976, 12.085, 12.115, 12.123 m/s). Table 2.11 (4B) supplies decisive proof of the boundary mechanism: regardless of whether L is 1.2 mm or 6.0 mm (1.18 to 5.88 length constants), the terminal segment velocity v_seg([L - 0.4, L]) remains locked in the band 3.485 to 3.783 m/s, while the fixed interior segment [0.4, 0.8] mm converges smoothly to 1.422 m/s once L >= 2.8 mm. Measuring headline velocity across the interior 25 % to 75 % span therefore rejects both stimulus-site artifacts and sealed-end reflection.",
        style="BodyText1", space_after=60,
    ))
    return els


def build_revision_log():
    """Build the Revision Log page inserted after References (PRD R-G4)."""
    els = [
        make_para("REVISION LOG", style="Heading1", page_break_before=True, keep_next=True),
        make_para(
            "This table records the revisions applied to Assignment 1 (Hodgkin-Huxley Neuron Model) during revision round 2 (December 2026), traced to the lecturer notes, the class revision summary, and the tracked repository issues (ISS-120 to ISS-123). Personal names are omitted per repository policy.",
            style="FirstParagraph", space_after=80,
        ),
    ]
    rows = [
        [
            "Lecturer notes\n(2026-12-06)",
            "Tidy equations with equation numbers flush right (R-G5).",
            "Wrapped all 40 existing display equations (1.1 to 1.16, 2.1 to 2.22, 2.21a, 2.21b) and all 24 newly added derivation equations in borderless three-column OMML tables (964, 7098, and 964 twips), keeping every formula centred and every label flush right with zero labels inside m:oMath.",
            "Chapters I and II;\nISS-122",
        ],
        [
            "Lecturer notes\n(2026-12-06)",
            "Derivations written step by step like a worked exam answer (R-G5).",
            "Inserted unnumbered algebraic intermediate steps across Section 2.2.3 (Ohm/KCL elimination, 2 pi a cancellation, Taylor odd-term cancellation, ghost-node substitution, Euler and half-angle identities, Crank-Nicolson amplification factor) plus Step 9 deriving lambda, sealed-end cosh profile, and v_inf = 2 lambda / tau_m (Eqs. 2.21c to 2.21e).",
            "Section 2.2.3;\nSection 2.2.4;\nEqs. (2.21c)-(2.25)",
        ],
        [
            "Class revision\n(2026-12-07)",
            "Amplitude decreases with distance along axon; find v = delta x / delta t (m/s), plot mV vs x, and explain \"Reason?\" (R-A1-1).",
            "Added FirstPeakVm, three-point parabolic TPeak, PeakVelocityMs, and SegmentPeakVelocityMs to HHModel.pas with first-wave locking (fixing VelocityMs = NaN on passive cables). Added peak envelope series serPeakEnv (mV vs x) to chtAPPSpace and expanded ReportCable in Unit1.pas (UI v4.5). Contrasted passive 2 mm, passive 6 mm, active 2 mm, and active/passive/subthreshold 60 mm squid cables; clarified dx/|dV| (mm/mV) vs v = dx/dt_peak (m/s).",
            "HHModel.pas;\nUnit1.pas / .dfm;\nSection 2.3.6;\nTable 2.6, Fig. 2.11;\nISS-120, ISS-121",
        ],
        [
            "Class revision\n(2026-12-07)",
            "Extensive parameter trials with current pulse train Iin (uA/cm2), tables, and figures (R-G6).",
            "Added headless FPC trial runner (trial_a1.dpr) and four trial groups: (1) pulse amplitude and 3-pulse frequency/interval plus APG waves 1 to 4; (2) axon radius/diameter and resistivity Ri scaling; (3) temperature 6.3 to 28.0 deg C active and passive AC dispersion; (4) FTCS vs Crank-Nicolson stability (ISS-012) and cable-length sealed-end proof (ISS-013).",
            "Section 2.3.6;\nTables 2.7-2.11;\nFigs. 2.12-2.14;\nSection 2.4;\nISS-123",
        ],
        [
            "Class revision\n(2026-12-07)",
            "Complete code listings aligned with exact source line numbers.",
            "Remapped every HHModel.pas and Unit1.pas line number across all listing tables and regenerated full syntax-highlighted listings for DefaultCableParams, SegmentPeakVelocityMs, SimulateCable, PlotCable, and ReportCable (zero omitted lines in modified routines).",
            "Sections 2.2.2, 2.2.4;\nListing tables",
        ],
        [
            "Class revision\n(2026-12-07)",
            "Cover attendance box (Kehadiran | Online submission) and Revision Log page (R-G1, R-G4).",
            "Added blank two-column top-right first-page header attendance box via add_attendance_box.py (--blank, for handwritten O/X after printing) and appended this Revision Log page after References. Also updated FPC regression harness (TestHH.dpr, golden output, crosscheck.py; x87/SSE2 parity verified).",
            "Cover page (p. 1);\nRevision Log page;\nVerification/",
        ],
    ]
    els.append(make_data_table(
        ["Source", "Revision Note", "Summary of Changes", "Location / Issue"],
        rows,
        [1400, 2100, 3926, 1600],
        aligns=["left", "left", "left", "left"],
        font_hp=16,
    ))
    return els


def full_schema_fix(root):
    schemafix.schema_fix(root)
    schemafix.drop_empty_separators(root)
    for e in root.iter(W + "tcPr"):
        schemafix.reorder(e, TC_ORDER, W_NS)
    for e in root.iter(W + "trPr"):
        schemafix.reorder(e, TR_ORDER, W_NS)
    for e in root.iter(W + "rPr"):
        schemafix.reorder(e, R_ORDER, W_NS)


def main():
    assert os.path.isfile(SRC_DOCX), f"Missing backup DOCX: {SRC_DOCX}"
    assert os.path.isfile(NEW_EQS_DOCX), f"Missing OMML bundle: {NEW_EQS_DOCX}"
    new_eqs = load_new_omath()

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        doc_bytes = zin.read("word/document.xml")
        rels_bytes = zin.read("word/_rels/document.xml.rels")
        ct_bytes = zin.read("[Content_Types].xml")
        other_items = {
            info.filename: (info, zin.read(info.filename))
            for info in zin.infolist()
            if info.filename not in ("word/document.xml", "word/_rels/document.xml.rels")
        }

    # Verify PNG default already in [Content_Types].xml (never add duplicate!)
    ct_root = etree.fromstring(ct_bytes)
    png_defaults = [
        e for e in ct_root
        if etree.QName(e).localname == "Default" and (e.get("Extension") or "").lower() == "png"
    ]
    assert len(png_defaults) == 1, f"Expected 1 png Default in Content_Types, got {len(png_defaults)}"

    root = etree.fromstring(doc_bytes)
    body = root.find(W + "body")
    rels_root = etree.fromstring(rels_bytes)

    # Register 4 new PNG figures into word/media/ and document.xml.rels
    existing_rids = [
        int(m.group(1))
        for e in rels_root
        for m in [re.fullmatch(r"rId(\d+)", e.get("Id", ""))]
        if m
    ]
    next_rid = max(existing_rids) + 1
    docpr_ids = [
        int(e.get("id"))
        for e in root.iter()
        if etree.QName(e).localname == "docPr" and (e.get("id") or "").isdigit()
    ]
    # Use a fresh safe range not colliding with existing docPr IDs
    base_docpr = 900001
    while any((base_docpr + k) in docpr_ids for k in range(10)):
        base_docpr += 100

    fig_names = [
        "fig2_11_r2_atten_vel.png",
        "fig2_12_r2_stim_trials.png",
        "fig2_13_r2_geom_ri_temp.png",
        "fig2_14_r2_bc_schemes.png",
    ]
    fig_rids = {}
    new_media = {}
    for fname in fig_names:
        fpath = os.path.join(FIG_DIR, fname)
        assert os.path.isfile(fpath), f"Missing figure: {fpath}"
        with Image.open(fpath) as im:
            wpx, hpx = im.size
        rid = f"rId{next_rid}"
        next_rid += 1
        rel_el = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
        rel_el.set("Id", rid)
        rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel_el.set("Target", f"media/{fname}")
        fig_rids[fname] = (rid, wpx, hpx)
        new_media[f"word/media/{fname}"] = open(fpath, "rb").read()

    # 1. Convert all 40 existing display equations to 3-column flush-right tables
    eq_map = convert_existing_equations(body)
    print(f"Converted {len(eq_map)} existing display equations to 3-col tables.")

    # 2. Insert exam-style intermediate derivation steps + Step 9 + Eqs 2.23-2.25
    add_exam_derivations(body, eq_map, new_eqs)
    print("Inserted exam-style intermediate steps, Step 9, and Eqs. (2.23)-(2.25).")

    # 3. Targeted prose updates (preserving all student formatting & inline OMML)
    replace_para_substring(body, "All visual elements of the main window", "48 series", "49 series")
    replace_para_substring(
        body,
        "On the form, FillAPPEditor fills",
        "and Vm(x) at evenly spaced instants), ",
        "Vm(x) at evenly spaced instants, and the dashed vermillion peak-envelope series serPeakEnv showing Vpeak(x)), ",
    )
    replace_para_substring(
        body,
        "On the form, FillAPPEditor fills",
        "and a table of peak voltages and crossing times)",
        "and a table of peak voltages, amplitudes above rest, parabolic peak times, local segment velocities v_seg = dx/dt_peak, and crossing times)",
    )
    replace_para_substring(
        body,
        "Figure 2.10 shows the lecturer-scale preset.",
        "fires at 2.91, 17.84, 32.49 and 47.12 ms,",
        "crosses 0 mV upward at 2.91, 17.84, 32.49 and 47.12 ms (with the first-wave peak occurring at 3.14 ms, followed by peaks at 18.07, 32.72 and 47.36 ms),",
    )
    append_to_para(
        body,
        "Several limitations must be kept in mind.",
        " In UI v4.5, the 0 mV crossing limitation for sub-zero passive and high-temperature responses is addressed directly by the parabolic peak-arrival velocity PeakVelocityMs and local segment readout v_seg = delta x / delta t_peak.",
    )
    append_to_para(
        body,
        "The integration of the cable equation was derived",
        " Round-2 trials further verified v proportional to sqrt(a/Ri), frequency-dependent refractory slowing and supernormal speedup, temperature-driven amplitude reduction and passive AC dispersion, and the 3.60 m/s terminal velocity jump caused by zero-flux sealed-end reflection.",
    )

    # 4. Update all code listings (remap line numbers + regenerate modified routines)
    update_all_code_listings(body)

    # 5. Insert Section 2.3.6 before Heading2 "2.4 Evaluation and Discussion"
    h24 = next(
        el for el in body
        if el.tag == W + "p" and "".join(el.itertext()).strip().startswith("2.4 Evaluation and Discussion")
    )
    sec236 = build_section_2_3_6(fig_rids, base_docpr)
    insert_before(body, h24, sec236)
    print(f"Inserted Section 2.3.6 ({len(sec236)} top-level blocks).")

    # Add concise critical synthesis paragraph at end of Section 2.4 (before CHAPTER III)
    ch3 = next(
        el for el in body
        if el.tag == W + "p" and "".join(el.itertext()).strip().startswith("CHAPTER III.")
    )
    eval_r2 = make_para(
        "The round-2 propagation trials reinforce a critical distinction when interpreting class observations on attenuation. Voltage decay along x occurs only on the passive RC cable (82.8 % loss over 2 mm at a = 5 um) or under subthreshold excitation on an active cable; once an active HH cable crosses threshold, all-or-none sodium regeneration holds the interior amplitude (33.03 mV) and speed (12.037 m/s) constant regardless of stimulus strength. Likewise, apparent acceleration of the peak near the end of the 2 mm passive cable (1.25 to 3.60 m/s) is caused primarily by constructive reflection at the sealed terminal (ISS-013), as proven by the length sweep in Table 2.11 where the ~3.6 m/s jump follows x = L from 1.2 to 6.0 mm. Separately, the active cable obeys exact sqrt(a) and inverse-sqrt(Ri) scaling (v/sqrt(a) = 0.7895 m/(s*um^0.5)), exhibits 2:1 conduction block below 10 ms inter-pulse intervals and +1.6 % supernormal acceleration at 20 ms, and shows strong trade-offs under warming (faster conduction but lower peak voltage, approaching heat block above 28 deg C) alongside sharper AC capacitive attenuation on the passive cable.",
        style="BodyText1", space_before=40, space_after=40,
    )
    insert_before(body, ch3, [eval_r2])

    # Verify Chapter III Conclusion still has at most 3 body paragraphs
    ch3_idx = list(body).index(ch3)
    ref_h = next(
        el for el in body
        if el.tag == W + "p" and "".join(el.itertext()).strip() == "REFERENCES"
    )
    ref_idx = list(body).index(ref_h)
    concl_paras = [
        el for el in body[ch3_idx + 1 : ref_idx]
        if el.tag == W + "p" and "".join(el.itertext()).strip()
    ]
    assert len(concl_paras) <= 3, f"Conclusion has {len(concl_paras)} paragraphs (max 3!)"
    print(f"Verified Chapter III Conclusion paragraph count: {len(concl_paras)} (<= 3).")

    # 6. Append Revision Log page right before w:sectPr
    sect_pr = body.find(W + "sectPr")
    rev_log = build_revision_log()
    insert_before(body, sect_pr, rev_log)
    print("Inserted Revision Log page after References.")

    # 7. Schema reorder & integrity checks
    full_schema_fix(root)

    # Confirm zero standalone m:oMathPara outside w:tbl in body
    loose_om = [
        "".join(el.itertext())[:40]
        for el in body
        if el.tag == W + "p" and el.find(M + "oMathPara") is not None
    ]
    assert not loose_om, f"Standalone oMathPara remain: {loose_om}"

    # Confirm total 3-col equation tables = 40 + 24 = 64
    eq_tbl_cnt = 0
    for t in body.findall(W + "tbl"):
        cols = [c.get(W + "w") for c in t.findall(f"./{W}tblGrid/{W}gridCol")]
        if cols == [str(SIDE_W), str(MID_W), str(SIDE_W)]:
            eq_tbl_cnt += 1
    assert eq_tbl_cnt == 64, f"Expected 64 eq tables, got {eq_tbl_cnt}"
    print(f"Verified 3-column equation tables: {eq_tbl_cnt} (40 original + 24 new), 0 loose oMathPara.")

    # Confirm unique docPr ids
    all_docpr = [
        e.get("id") for e in root.iter()
        if etree.QName(e).localname == "docPr" and e.get("id") is not None
    ]
    assert len(all_docpr) == len(set(all_docpr)), "Duplicate docPr id detected!"

    # Write output DOCX
    out_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    out_rels = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    tmp_dst = DST_DOCX + ".tmp"
    with zipfile.ZipFile(tmp_dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for fname, (info, data) in other_items.items():
            zout.writestr(info, data)
        zout.writestr("word/document.xml", out_doc)
        zout.writestr("word/_rels/document.xml.rels", out_rels)
        for mname, mdata in new_media.items():
            zout.writestr(mname, mdata)
    os.replace(tmp_dst, DST_DOCX)
    print(f"Wrote patched DOCX: {DST_DOCX} ({os.path.getsize(DST_DOCX):,} bytes)")


if __name__ == "__main__":
    main()

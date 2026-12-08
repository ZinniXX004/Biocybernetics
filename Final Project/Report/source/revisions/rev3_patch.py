"""Revision 3 of the Final Project report (round 2, ISS-170 to ISS-176),
patched into the student's Word master copy in place.

Follows the exact pattern of rev2_patch.py while splitting pandoc invocation
so environments with a sandboxed shell can run pandoc as its own step:

  1. python revisions/rev3_patch.py --gen-md
       writes rev3_fragments.md with all prose, equations, and full Pascal
       listings (exact line numbers from the current Program/*.pas).
  2. pandoc rev3_fragments.md -f markdown-implicit_figures -o rev3_fragments.docx \
       --reference-doc="<master.docx>"
  3. python revisions/rev3_patch.py --apply "<master.docx>" "<output.docx>"
       patches word/document.xml in place, embeds the 5 new 300-DPI PNG figures,
       keeps all data tables at 11-12 pt Times New Roman, appends Ref. [14]
       (AAOS 1965), appends the REVISION page after References, and runs
       schemafix + m:mcPr reordering.

Cover attendance box (--blank) is then applied cleanly with
.agents/handover/tools/add_attendance_box.py.
"""

import copy
import os
import re
import shutil
import sys
import zipfile

from lxml import etree
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(HERE)
PROG_DIR = os.path.abspath(os.path.join(SRC_DIR, "..", "..", "Program"))
FIG_DIR = os.path.join(SRC_DIR, "fig")
sys.path.insert(0, SRC_DIR)
sys.path.insert(0, HERE)
import rev3_fragments as F  # noqa: E402
import schemafix  # noqa: E402

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML_NS = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W, "m": M, "wp": WP, "a": A, "pic": PIC, "r": R}

TEXT_WIDTH = 9026
TBL_WIDTH = 9016
NUM_COL = 964
IMG_WIDTH_EMU = 5727700  # exact match to existing figure paragraphs in master DOCX


def q(tag):
    p, t = tag.split(":")
    return "{%s}%s" % (NS[p], t)


def wtext(el):
    return "".join(t.text or "" for t in el.iter(q("w:t")))


def fail(msg):
    sys.exit("rev3_patch: " + msg)


def routine_lines(unit, routine):
    """Find 0-based [start, end] of a routine (including constructor/destructor)."""
    path = os.path.join(PROG_DIR, unit)
    lines = open(path, encoding="utf-8").read().splitlines()
    impl = next(i for i, ln in enumerate(lines) if ln.strip().lower() == "implementation")
    pat = re.compile(
        r"^(?:function|procedure|constructor|destructor)\s+" + re.escape(routine) + r"\b",
        re.IGNORECASE,
    )
    start = next((i for i in range(impl, len(lines)) if pat.match(lines[i])), None)
    if start is None:
        fail(f"routine {routine!r} not found in {unit}")
    end = next((i for i in range(start, len(lines)) if lines[i] == "end;"), None)
    if end is None:
        fail(f"end; for {routine!r} not found in {unit}")
    return lines, start, end


def code_block(unit, routine, omits=""):
    """Build fenced pascal block with exact 1-based line numbers matching .pas."""
    lines, start, end = routine_lines(unit, routine)
    skip = []
    after = start
    for group in [g for g in omits.split(" || ") if g.strip()]:
        a_mark, b_mark, desc = [x.strip() for x in group.split(">>")]
        nth = 1
        hit = re.match(r"(.*) #(\d+)$", a_mark)
        if hit:
            a_mark, nth = hit.group(1), int(hit.group(2))
        matches = [i for i in range(after, end + 1) if a_mark in lines[i]]
        if len(matches) < nth:
            fail(f"omit marker {a_mark!r} (#{nth}) not found in {unit}:{routine}")
        a = matches[nth - 1]
        if b_mark == "END":
            b = end
        else:
            b = next((i for i in range(a + 1, end + 1) if b_mark in lines[i]), None)
            if b is None:
                fail(f"omit stop {b_mark!r} not found in {unit}:{routine}")
        skip.append((a, b - 1, desc))
        after = b
    out = []
    i = start
    while i <= end:
        hit = next((g for g in skip if g[0] == i), None)
        if hit:
            indent = len(lines[i]) - len(lines[i].lstrip())
            out.append(f"      {' ' * indent}{{ lines {hit[0] + 1}-{hit[1] + 1} omitted: {hit[2]} }}")
            i = hit[1] + 1
            continue
        out.append(f"{i + 1:4d}  {lines[i]}")
        i += 1
    return "```pascal\n" + "\n".join(out) + "\n```"


# Existing 24 listings in master DOCX (regenerated to exact new line numbers)
EXISTING_LISTINGS = {
    "BuildArm": ("ShoulderModel.pas", "BuildArm", ""),
    "JointAccel": ("ShoulderModel.pas", "JointAccel", ""),
    "RKNStep": ("ShoulderModel.pas", "RKNStep", ""),
    "PlaneHasBodyStop": ("ShoulderModel.pas", "PlaneHasBodyStop", ""),
    "ApplyBodyStop": ("ShoulderModel.pas", "ApplyBodyStop", ""),
    "LiteratureTargets": ("ShoulderModel.pas", "LiteratureTargets", ""),
    "MeasureFreeResponse": ("ShoulderModel.pas", "MeasureFreeResponse", ""),
    "IdentifyPassive": ("ShoulderModel.pas", "IdentifyPassive", ""),
    "DefaultReference": ("ShoulderModel.pas", "DefaultReference", ""),
    "ReferenceDeg": ("ShoulderModel.pas", "ReferenceDeg", ""),
    "ReferenceRangeDeg": ("ShoulderModel.pas", "ReferenceRangeDeg", ""),
    "TTrackStepper.SetPassive": ("ShoulderModel.pas", "TTrackStepper.SetPassive", ""),
    "TTrackStepper.Step": ("ShoulderModel.pas", "TTrackStepper.Step", ""),
    "SimulateTracking": ("ShoulderModel.pas", "SimulateTracking", ""),
    "GridSearchGains": ("ShoulderModel.pas", "GridSearchGains", ""),
    "TTrackStepper.CloseCycle": ("ShoulderModel.pas", "TTrackStepper.CloseCycle", ""),
    "TForm1.RunAdapt": (
        "Unit1.pas",
        "TForm1.RunAdapt",
        "if APlane = plSagittal then >> ClearChart(chtCycle); >> choose the series of the "
        "plane, empty the charts || ClearChart(chtCycle); >> edtAdKp.Text >> fill the cycle "
        "RMSE, gain and angle charts || Log('INFO', 'Adaptation ' >> END >> messages: start "
        "and end gains, bound reached, criterion",
    ),
    "TForm1.CheckRelease": ("Unit1.pas", "TForm1.CheckRelease", ""),
    "TForm1.StartLive": (
        "Unit1.pas",
        "TForm1.StartLive",
        "if APassive then #3 >> END >> message to the log: release or start angles, mode, live hint",
    ),
    "TForm1.AddLivePoint": ("Unit1.pas", "TForm1.AddLivePoint", ""),
    "TForm1.tmrLiveTimer": ("Unit1.pas", "TForm1.tmrLiveTimer", ""),
    "TArmView.DrawFinger": ("ArmView.pas", "TArmView.DrawFinger", ""),
    "TArmView.DrawArm": ("ArmView.pas", "TArmView.DrawArm", ""),
    "TArmView.Render": (
        "ArmView.pas",
        "TArmView.Render",
        "glViewport(0, 0 >> FBodyAlpha := 1.0; >> clear, background, projection, camera and lights",
    ),
}

# New full routines added in round 2 (zero omitted lines)
NEW_LISTINGS = {
    "PlaneROMDeg": ("ShoulderModel.pas", "PlaneROMDeg", ""),
    "DampingForZeta": ("ShoulderModel.pas", "DampingForZeta", ""),
    "ReferenceDegAtPhase": ("ShoulderModel.pas", "ReferenceDegAtPhase", ""),
    "TTrackStepper.Create": ("ShoulderModel.pas", "TTrackStepper.Create", ""),
    "TTrackStepper.UpdatePassive": ("ShoulderModel.pas", "TTrackStepper.UpdatePassive", ""),
    "TTrackStepper.UpdateReference": ("ShoulderModel.pas", "TTrackStepper.UpdateReference", ""),
    "TTrackStepper.UpdateGains": ("ShoulderModel.pas", "TTrackStepper.UpdateGains", ""),
    "TForm1.ReadRelease": ("Unit1.pas", "TForm1.ReadRelease", ""),
    "TForm1.ReadStartAngle": ("Unit1.pas", "TForm1.ReadStartAngle", ""),
    "TForm1.btnPasLowDampClick": ("Unit1.pas", "TForm1.btnPasLowDampClick", ""),
    "TForm1.btnPasCodmanClick": ("Unit1.pas", "TForm1.btnPasCodmanClick", ""),
    "TForm1.SetGainEditsLocked": ("Unit1.pas", "TForm1.SetGainEditsLocked", ""),
    "TArmView.DrawEllipticCylinder": ("ArmView.pas", "TArmView.DrawEllipticCylinder", ""),
    "TArmView.DrawBody": ("ArmView.pas", "TArmView.DrawBody", ""),
}

# Note: ApplyLiveParams is also included (full numerical/validation routine, exact line numbers)
NEW_LISTINGS["TForm1.ApplyLiveParams"] = ("Unit1.pas", "TForm1.ApplyLiveParams", "")


def check_no_dashes(text, label):
    for bad in ("\u2014", "\u2013"):
        if bad in text:
            fail(f"forbidden dash character {bad!r} in {label}")


def generate_md(md_path):
    parts = []

    def add(key, md):
        check_no_dashes(md, key)
        parts.append(f"@@K:{key}@@\n\n{md.strip()}\n")

    add("EQ18A_LEAD", F.EQ18A_LEAD)
    add("EQ18A", "$$" + F.EQ18A + "$$")
    add("EQ18A_FOLLOW", F.EQ18A_FOLLOW)

    for i, item in enumerate(F.EQ19A_DERIV):
        if item[0] == "p":
            add(f"e19a_{i}", item[1])
        elif item[0] == "m":
            add(f"e19a_{i}", "$$" + item[1] + "$$")
        elif item[0] == "eq":
            add(f"e19a_{i}", "$$" + item[2] + "$$")

    add("EQ113_NEW", "$$" + F.EQ113_NEW + "$$")
    for i, item in enumerate(F.EQ113A_DERIV):
        if item[0] == "p":
            add(f"e113a_{i}", item[1])
        elif item[0] == "m":
            add(f"e113a_{i}", "$$" + item[1] + "$$")
        elif item[0] == "eq":
            add(f"e113a_{i}", "$$" + item[2] + "$$")

    for k in (
        "P221_R2_ADD",
        "P222_R2_ADD",
        "P223_R2_ADD",
        "P225_LIVE_R2",
        "P225_CYL_R2",
        "P226_R2",
        "P239_INTRO",
        "P239_BODY",
        "P2310_INTRO",
        "P2310_BODY",
        "P2311_INTRO",
        "P2311_BODY",
        "P2312_INTRO",
        "P2312_BODY",
        "P2313_INTRO",
        "P2313_BODY",
        "P24_R2_ADD",
        "P3_3_R2",
        "REF14",
        "REV_INTRO",
    ):
        add(k, getattr(F, k))

    for j, c in enumerate(F.T21_ROW_C14):
        add(f"t21_{j}", c)

    # Check tables for forbidden dashes
    for name in ("T210_ROWS", "T211_ROWS", "T212_ROWS", "T213_ROWS", "T214_ROWS", "T215_ROWS", "T216_ROWS", "REV_ROWS"):
        for row in getattr(F, name):
            for cell in row:
                check_no_dashes(cell, name)

    all_listings = {}
    all_listings.update(EXISTING_LISTINGS)
    all_listings.update(NEW_LISTINGS)
    for key, (unit, routine, omits) in all_listings.items():
        add("code_" + key, code_block(unit, routine, omits))

    full_md = "\n".join(parts)
    check_no_dashes(full_md, "rev3_fragments.md")
    with open(md_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(full_md)
    print(f"Wrote {md_path} ({len(all_listings)} listings, {len(full_md)} chars, 0 forbidden dashes).")


def load_fragments(docx_path):
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    out = {}
    key = None
    for el in root.find(q("w:body")):
        t = wtext(el).strip()
        hit = re.fullmatch(r"@@K:([\w.]+)@@", t)
        if hit:
            key = hit.group(1)
            out[key] = []
        elif key is not None and el.tag in (q("w:p"), q("w:tbl")):
            out[key].append(el)
    return out


# --------------------------------------------------------------- XML builders

def style_of(p):
    st = p.find(q("w:pPr") + "/" + q("w:pStyle"))
    return "" if st is None else st.get(q("w:val"))


def ppr(style, extra=""):
    return etree.fromstring(
        f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="{style}"/>{extra}</w:pPr>'
    )


def new_p(ppr_el, frag_p=None):
    p = etree.Element(q("w:p"))
    p.append(copy.deepcopy(ppr_el))
    if frag_p is not None:
        for c in frag_p:
            if c.tag != q("w:pPr"):
                p.append(copy.deepcopy(c))
    return p


def plain_p(style, text, bold=False, extra_ppr="", sz=None):
    p = etree.Element(q("w:p"))
    p.append(ppr(style, extra_ppr))
    r = etree.SubElement(p, q("w:r"))
    if bold or sz is not None:
        rpr = etree.SubElement(r, q("w:rPr"))
        rf = etree.SubElement(rpr, q("w:rFonts"))
        for attr in ("ascii", "eastAsia", "hAnsi", "cs"):
            rf.set(q(f"w:{attr}"), "Times New Roman")
        if bold:
            etree.SubElement(rpr, q("w:b"))
            etree.SubElement(rpr, q("w:bCs"))
        if sz is not None:
            s1 = etree.SubElement(rpr, q("w:sz"))
            s1.set(q("w:val"), str(sz))
            s2 = etree.SubElement(rpr, q("w:szCs"))
            s2.set(q("w:val"), str(sz))
    t = etree.SubElement(r, q("w:t"))
    t.set(f"{{{XML_NS}}}space", "preserve")
    t.text = text
    return p


def set_content(p, frag_p):
    for c in list(p):
        if c.tag != q("w:pPr"):
            p.remove(c)
    for c in frag_p:
        if c.tag != q("w:pPr"):
            p.append(copy.deepcopy(c))


def spacer():
    return new_p(ppr("BodyText2"))


def is_spacer(el):
    return (
        el is not None
        and el.tag == q("w:p")
        and style_of(el) == "BodyText2"
        and not "".join(el.itertext()).strip()
    )


def caption_p(label, rest, keep_next=False):
    extra = "<w:keepNext/>" if keep_next else ""
    p = etree.Element(q("w:p"))
    p.append(ppr("CaptionText", extra))
    r1 = etree.SubElement(p, q("w:r"))
    rpr1 = etree.SubElement(r1, q("w:rPr"))
    etree.SubElement(rpr1, q("w:b"))
    etree.SubElement(rpr1, q("w:bCs"))
    t1 = etree.SubElement(r1, q("w:t"))
    t1.text = label
    r2 = etree.SubElement(p, q("w:r"))
    t2 = etree.SubElement(r2, q("w:t"))
    t2.set(f"{{{XML_NS}}}space", "preserve")
    t2.text = " " + rest
    return p


def eq_cell(width, inner):
    tc = etree.Element(q("w:tc"))
    tcpr = etree.SubElement(tc, q("w:tcPr"))
    tcw = etree.SubElement(tcpr, q("w:tcW"))
    tcw.set(q("w:w"), str(width))
    tcw.set(q("w:type"), "dxa")
    va = etree.SubElement(tcpr, q("w:vAlign"))
    va.set(q("w:val"), "center")
    tc.append(inner)
    return tc


def eq_table_single(omath_para, number):
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}"><w:tblPr><w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/><w:jc w:val="center"/>'
        '<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
        '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
        '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="0" w:type="dxa"/>'
        '<w:right w:w="0" w:type="dxa"/></w:tblCellMar>'
        '<w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" '
        'w:noHBand="1" w:noVBand="1"/></w:tblPr><w:tblGrid>'
        f'<w:gridCol w:w="{NUM_COL}"/><w:gridCol w:w="{TEXT_WIDTH - 2 * NUM_COL}"/>'
        f'<w:gridCol w:w="{NUM_COL}"/></w:tblGrid></w:tbl>'
    )
    tr = etree.SubElement(tbl, q("w:tr"))
    trpr = etree.SubElement(tr, q("w:trPr"))
    etree.SubElement(trpr, q("w:cantSplit"))
    left = new_p(ppr("FirstParagraph"))
    mid = new_p(ppr("FirstParagraph", '<w:jc w:val="center"/>'))
    mid.append(copy.deepcopy(omath_para))
    right = new_p(ppr("FirstParagraph", '<w:jc w:val="right"/>'))
    r = etree.SubElement(right, q("w:r"))
    t = etree.SubElement(r, q("w:t"))
    t.text = f"({number})"
    tr.append(eq_cell(NUM_COL, left))
    tr.append(eq_cell(TEXT_WIDTH - 2 * NUM_COL, mid))
    tr.append(eq_cell(NUM_COL, right))
    return tbl


def make_data_table(headers, rows, widths, sz_halfpt=22, left_cols=(0,), revision_style=False):
    """Build a uniform Word table with explicit 11 pt (22) or 12 pt (24) Times New Roman.

    Data tables reuse the master DOCX native tblStyle="Table" (blue header styling).
    The REVISION table mirrors the clean 4-column A1/FP layout with #F2F4F7 header fill.
    Strict ECMA-376 element ordering is kept in tblPr, trPr, tcPr, pPr, rPr.
    """
    assert sum(widths) == TBL_WIDTH, f"widths sum {sum(widths)} != {TBL_WIDTH}"
    tbl = etree.Element(q("w:tbl"))
    if revision_style:
        tblpr = etree.fromstring(
            f'<w:tblPr xmlns:w="{W}">'
            f'<w:tblW w:w="{TBL_WIDTH}" w:type="dxa"/>'
            '<w:jc w:val="center"/>'
            '<w:tblBorders>'
            '<w:top w:val="single" w:sz="12" w:space="0" w:color="1F2937"/>'
            '<w:left w:val="none"/>'
            '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="1F2937"/>'
            '<w:right w:val="none"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/>'
            '<w:insideV w:val="none"/>'
            '</w:tblBorders>'
            '<w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar>'
            '<w:top w:w="60" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
            '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>'
            '</w:tblCellMar>'
            '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
            'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
            '</w:tblPr>'
        )
    else:
        tblpr = etree.fromstring(
            f'<w:tblPr xmlns:w="{W}">'
            '<w:tblStyle w:val="Table"/>'
            '<w:tblW w:w="5000" w:type="pct"/>'
            '<w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar>'
            '<w:top w:w="40" w:type="dxa"/><w:left w:w="55" w:type="dxa"/>'
            '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="55" w:type="dxa"/>'
            '</w:tblCellMar>'
            '<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
            'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
            '</w:tblPr>'
        )
    tbl.append(tblpr)
    grid = etree.SubElement(tbl, q("w:tblGrid"))
    for w in widths:
        gc = etree.SubElement(grid, q("w:gridCol"))
        gc.set(q("w:w"), str(w))

    def add_row(cells, is_header=False):
        tr = etree.SubElement(tbl, q("w:tr"))
        trpr = etree.SubElement(tr, q("w:trPr"))
        etree.SubElement(trpr, q("w:cantSplit"))
        if is_header:
            etree.SubElement(trpr, q("w:tblHeader"))
        for ci, text in enumerate(cells):
            tc = etree.SubElement(tr, q("w:tc"))
            tcpr = etree.SubElement(tc, q("w:tcPr"))
            tcw = etree.SubElement(tcpr, q("w:tcW"))
            tcw.set(q("w:w"), str(widths[ci]))
            tcw.set(q("w:type"), "dxa")
            if revision_style and is_header:
                shd = etree.SubElement(tcpr, q("w:shd"))
                shd.set(q("w:val"), "clear")
                shd.set(q("w:color"), "auto")
                shd.set(q("w:fill"), "F2F4F7")
                tcb = etree.SubElement(tcpr, q("w:tcBorders"))
                bt = etree.SubElement(tcb, q("w:bottom"))
                bt.set(q("w:val"), "single")
                bt.set(q("w:sz"), "8")
                bt.set(q("w:space"), "0")
                bt.set(q("w:color"), "1F2937")
            va = etree.SubElement(tcpr, q("w:vAlign"))
            va.set(q("w:val"), "center" if not revision_style else ("center" if is_header else "top"))
            jc = "center" if (is_header and not revision_style) else ("left" if ci in left_cols else "center")
            kn = "<w:keepNext/>" if is_header else ""
            # single spacing inside cells keeps 11-12 pt tables compact and crisp
            p = plain_p(
                "Compact",
                text,
                bold=is_header,
                extra_ppr=f'{kn}<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="{jc}"/>',
                sz=sz_halfpt,
            )
            tc.append(p)

    add_row(headers, is_header=True)
    for row in rows:
        add_row(row, is_header=False)
    return tbl


def make_image_p(rid, docpr_id, cnv_id, png_path, descr):
    w_px, h_px = Image.open(png_path).size
    cx = IMG_WIDTH_EMU
    cy = round(cx * h_px / w_px)
    xml = (
        f'<w:p xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" xmlns:pic="{PIC}" xmlns:r="{R}">'
        '<w:pPr><w:pStyle w:val="BodyText2"/><w:keepNext/><w:jc w:val="center"/></w:pPr>'
        '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
        '<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="Picture {docpr_id}" descr="{descr}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic><pic:nvPicPr>'
        f'<pic:cNvPr id="{cnv_id}" name="{os.path.basename(png_path)}" descr="{descr}"/>'
        '<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr>'
        '</pic:nvPicPr><pic:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        '<a:stretch><a:fillRect/></a:stretch>'
        '</pic:blipFill><pic:spPr>'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '</pic:spPr></pic:pic>'
        '</a:graphicData></a:graphic>'
        '</wp:inline></w:drawing></w:r></w:p>'
    )
    return etree.fromstring(xml)


def set_listing(tbl, frag):
    cell_p = tbl.find(".//" + q("w:p"))
    gen = frag[0]
    if gen.tag != q("w:p"):
        fail("generated listing is not a paragraph")
    set_content(cell_p, gen)


def new_listing(template, frag):
    tbl = copy.deepcopy(template)
    for p in tbl.findall(".//" + q("w:p"))[1:]:
        p.getparent().remove(p)
    set_listing(tbl, frag)
    return tbl


def insert_seq_after(anchor, elems):
    cur = anchor
    for el in elems:
        cur.addnext(el)
        cur = el
    return cur


class Doc:
    def __init__(self, body):
        self.body = body

    def find_p(self, prefix, contains=False):
        hits = [
            c
            for c in self.body
            if c.tag == q("w:p")
            and ((prefix in wtext(c)) if contains else wtext(c).startswith(prefix))
        ]
        if len(hits) != 1:
            fail(f"paragraph {prefix!r} found {len(hits)} times")
        return hits[0]

    def listing(self, routine):
        hits = [
            c
            for c in self.body
            if c.tag == q("w:tbl")
            and re.match(
                r"\s*\d+\s+(?:function|procedure|constructor|destructor)\s+"
                + re.escape(routine)
                + r"\b",
                wtext(c.find(q("w:tr"))),
                re.IGNORECASE,
            )
        ]
        if len(hits) != 1:
            fail(f"listing {routine!r} found {len(hits)} times")
        return hits[0]

    def table_after_caption(self, caption):
        hits = [
            c
            for c in self.body
            if c.tag == q("w:p")
            and style_of(c) == "CaptionText"
            and wtext(c).startswith(caption + " ")
        ]
        if len(hits) != 1:
            fail(f"caption {caption!r} found {len(hits)} times")
        nxt = hits[0].getnext()
        while nxt is not None and nxt.tag != q("w:tbl"):
            nxt = nxt.getnext()
        if nxt is None:
            fail(f"no table after {caption!r}")
        return nxt

    def eq_table_containing(self, num_str):
        tag = f"({num_str})"
        hits = [
            c
            for c in self.body
            if c.tag == q("w:tbl") and tag in wtext(c) and c.find(".//" + q("m:oMath")) is not None
        ]
        if len(hits) != 1:
            fail(f"equation table {tag} found {len(hits)} times")
        return hits[0]


def omath_para_of(p):
    omp = p.find(q("m:oMathPara"))
    if omp is None:
        fail("display equation without m:oMathPara")
    return omp


def apply_patch(master, frag_docx, out_docx):
    work = os.path.join(SRC_DIR, "rev3_unpacked")
    if os.path.isdir(work):
        shutil.rmtree(work)
    with zipfile.ZipFile(master) as z:
        z.extractall(work)

    frags = load_fragments(frag_docx)
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    doc_path = os.path.join(work, "word", "document.xml")
    tree = etree.parse(doc_path, parser)
    root = tree.getroot()
    body = root.find(q("w:body"))
    doc = Doc(body)
    log = []

    # Guard against applying twice
    if any(c.tag == q("w:p") and wtext(c).strip() == "REVISION" for c in body):
        fail("master DOCX already contains a REVISION heading; start from clean pre-rev3 master")

    # Register 5 new PNG figures in word/media and word/_rels/document.xml.rels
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
        for e in root.iter(q("wp:docPr"))
        if (e.get("id") or "").isdigit()
    }
    next_id = 90001
    while next_id in used_ids:
        next_id += 1

    new_figs = [
        ("fig2_r2_passive_damp.png", "image_r3_passive_damp.png"),
        ("fig2_r2_start_angle.png", "image_r3_start_angle.png"),
        ("fig2_r2_rom.png", "image_r3_rom.png"),
        ("fig2_r2_live_edits.png", "image_r3_live_edits.png"),
        ("fig2_r2_lissajous.png", "image_r3_lissajous.png"),
    ]
    fig_rids = {}
    added_zip_files = []
    for src_name, dst_name in new_figs:
        src_path = os.path.join(FIG_DIR, src_name)
        if not os.path.isfile(src_path):
            fail(f"missing figure {src_path}")
        dst_path = os.path.join(work, "word", "media", dst_name)
        shutil.copyfile(src_path, dst_path)
        added_zip_files.append(f"word/media/{dst_name}")
        max_rid += 1
        rid = f"rId{max_rid}"
        rel = etree.SubElement(rels_root, f"{{{rel_ns}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{dst_name}")
        fig_rids[src_name] = (rid, src_path)
    rels_tree.write(rels_path, xml_declaration=True, encoding="UTF-8", standalone=True)
    log.append(f"registered {len(new_figs)} new PNG figures")

    # Ensure .png is in [Content_Types].xml
    ct_path = os.path.join(work, "[Content_Types].xml")
    ct_tree = etree.parse(ct_path, parser)
    ct_root = ct_tree.getroot()
    if not any((e.get("Extension") or "").lower() == "png" for e in ct_root):
        ct_ns = ct_root.tag.split("}")[0][1:]
        d_el = etree.SubElement(ct_root, f"{{{ct_ns}}}Default")
        d_el.set("Extension", "png")
        d_el.set("ContentType", "image/png")
        ct_tree.write(ct_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    # 1. Chapter I: Eq. (1.8a) after old inelastic body stop paragraph
    p_stop_after = doc.find_p("The arm then rests against the body without bouncing")
    p_eq_lead = new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags["EQ18A_LEAD"][0])
    t_eq18a = eq_table_single(omath_para_of(frags["EQ18A"][0]), "1.8a")
    p_eq_fol = new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags["EQ18A_FOLLOW"][0])
    insert_seq_after(p_stop_after, [p_eq_lead, t_eq18a, p_eq_fol])
    log.append("added Eq. (1.8a) restitution stop & AAOS ROM in Sec. 1.3")

    # 2. Chapter I: Eq. (1.9a) derivation after Eq. (1.9)-(1.10) table
    t_eq19 = doc.eq_table_containing("1.9")
    e19_elems = []
    for i, item in enumerate(F.EQ19A_DERIV):
        if item[0] == "p":
            e19_elems.append(new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags[f"e19a_{i}"][0]))
        elif item[0] == "m":
            e19_elems.append(new_p(ppr("FirstParagraph", '<w:jc w:val="center"/>'), frags[f"e19a_{i}"][0]))
        elif item[0] == "eq":
            e19_elems.append(eq_table_single(omath_para_of(frags[f"e19a_{i}"][0]), item[1]))
    insert_seq_after(t_eq19, e19_elems)
    log.append("added Eq. (1.9a) damping & overshoot derivation in Sec. 1.4")

    # 3. Chapter I: Update Eq. (1.13) for f_sag, f_fro and insert Eq. (1.13a)
    t_eq113 = doc.eq_table_containing("1.13")
    r_113 = t_eq113.findall(q("w:tr"))[0]
    mid_cell = r_113.findall(q("w:tc"))[1]
    mid_p = mid_cell.find(q("w:p"))
    old_omp = mid_p.find(q("m:oMathPara"))
    if old_omp is None:
        fail("m:oMathPara not found in Eq. (1.13)")
    mid_p.replace(old_omp, copy.deepcopy(omath_para_of(frags["EQ113_NEW"][0])))
    e113_elems = []
    for i, item in enumerate(F.EQ113A_DERIV):
        if item[0] == "p":
            e113_elems.append(new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags[f"e113a_{i}"][0]))
        elif item[0] == "m":
            e113_elems.append(new_p(ppr("FirstParagraph", '<w:jc w:val="center"/>'), frags[f"e113a_{i}"][0]))
        elif item[0] == "eq":
            e113_elems.append(eq_table_single(omath_para_of(frags[f"e113a_{i}"][0]), item[1]))
    insert_seq_after(t_eq113, e113_elems)
    log.append("updated Eq. (1.13) and added Eq. (1.13a) phase anchor in Sec. 1.6")

    # 4. Section 2.2: regenerate ALL 24 existing code listings to exact new line numbers
    for key in EXISTING_LISTINGS:
        tbl = doc.listing(key)
        set_listing(tbl, frags["code_" + key])
    template = doc.listing("JointAccel")
    log.append(f"regenerated {len(EXISTING_LISTINGS)} existing code listings")

    def make_listings_with_spacers(keys):
        seq = []
        for k in keys:
            seq.append(new_listing(template, frags["code_" + k]))
            seq.append(spacer())
        return seq

    # 2.2.1: PlaneROMDeg after ApplyBodyStop
    anc = doc.listing("ApplyBodyStop")
    if is_spacer(anc.getnext()):
        anc = anc.getnext()
    insert_seq_after(
        anc,
        [new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags["P221_R2_ADD"][0]), spacer()]
        + make_listings_with_spacers(["PlaneROMDeg"]),
    )

    # 2.2.2: DampingForZeta after IdentifyPassive
    anc = doc.listing("IdentifyPassive")
    if is_spacer(anc.getnext()):
        anc = anc.getnext()
    insert_seq_after(
        anc,
        [new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags["P222_R2_ADD"][0]), spacer()]
        + make_listings_with_spacers(["DampingForZeta"]),
    )

    # 2.2.3: ReferenceDegAtPhase, TTrackStepper.Create, UpdatePassive/Reference/Gains after ReferenceRangeDeg
    anc = doc.listing("ReferenceRangeDeg")
    if is_spacer(anc.getnext()):
        anc = anc.getnext()
    insert_seq_after(
        anc,
        [new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags["P223_R2_ADD"][0]), spacer()]
        + make_listings_with_spacers([
            "ReferenceDegAtPhase",
            "TTrackStepper.Create",
            "TTrackStepper.UpdatePassive",
            "TTrackStepper.UpdateReference",
            "TTrackStepper.UpdateGains",
        ]),
    )

    # 2.2.5: Live edit routines after TForm1.tmrLiveTimer
    anc = doc.listing("TForm1.tmrLiveTimer")
    if is_spacer(anc.getnext()):
        anc = anc.getnext()
    insert_seq_after(
        anc,
        [new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags["P225_LIVE_R2"][0]), spacer()]
        + make_listings_with_spacers([
            "TForm1.ReadRelease",
            "TForm1.ReadStartAngle",
            "TForm1.btnPasLowDampClick",
            "TForm1.btnPasCodmanClick",
            "TForm1.SetGainEditsLocked",
            "TForm1.ApplyLiveParams",
        ]),
    )

    # 2.2.5: Cylindrical trunk prose + DrawEllipticCylinder + DrawBody after TArmView.Render
    anc = doc.listing("TArmView.Render")
    if is_spacer(anc.getnext()):
        anc = anc.getnext()
    insert_seq_after(
        anc,
        [new_p(ppr("BodyText2", '<w:ind w:firstLine="567"/>'), frags["P225_CYL_R2"][0]), spacer()]
        + make_listings_with_spacers(["TArmView.DrawEllipticCylinder", "TArmView.DrawBody"]),
    )
    log.append(f"added {len(NEW_LISTINGS)} new full code listings in Sec. 2.2")

    # 2.2.6: Update verification prose & add row C14 to Table 2.1
    set_content(doc.find_p("TestShoulder.dpr compiles"), frags["P226_R2"][0])
    t21 = doc.table_after_caption("Table 2.1")
    rows21 = t21.findall(q("w:tr"))
    new_r = copy.deepcopy(rows21[-1])
    for j, tc in enumerate(new_r.findall(q("w:tc"))):
        p_cell = tc.find(q("w:p"))
        set_content(p_cell, frags[f"t21_{j}"][0])
    rows21[-1].addnext(new_r)
    log.append("updated Sec. 2.2.6 and added C14 to Table 2.1")

    # 5. Section 2.3: Insert subsections 2.3.9 to 2.3.13 right before 2.4 Evaluation and Discussion
    h24 = doc.find_p("2.4 Evaluation and Discussion")

    def alloc_img(src_name, descr):
        nonlocal next_id
        rid, path = fig_rids[src_name]
        p_img = make_image_p(rid, next_id, next_id + 1, path, descr)
        next_id += 2
        return p_img

    body_ind = ppr("BodyText2", '<w:ind w:firstLine="567"/>')
    r3_blocks = [
        # 2.3.9 Passive damping, restitution, and Codman pendulum
        plain_p("Heading3", "2.3.9 Passive Damping, Restitution, and Codman Pendulum Trials"),
        new_p(ppr("FirstParagraph"), frags["P239_INTRO"][0]),
        spacer(),
        caption_p(
            "Table 2.10",
            "Passive release sweep from 30 deg across damping ratios and the Codman pendulum preset (6 s, h = 1 ms, band 0.75 deg)",
            keep_next=True,
        ),
        make_data_table(F.T210_HEADERS, F.T210_ROWS, F.T210_WIDTHS, sz_halfpt=22, left_cols=(0,)),
        spacer(),
        caption_p(
            "Table 2.11",
            "Frontal body-stop restitution sweep at zeta = 0.15 (k = 30.00 N m/rad, C = 1.4269 N m s/rad, release 30 deg)",
            keep_next=True,
        ),
        make_data_table(F.T211_HEADERS, F.T211_ROWS, F.T211_WIDTHS, sz_halfpt=22, left_cols=(0,)),
        spacer(),
        alloc_img("fig2_r2_passive_damp.png", "Passive damping ratio sweep, frontal restitution rebound, and Codman preset"),
        caption_p(
            "Figure 2.16",
            "Passive release from 30 deg: (a) sagittal damping sweep and Codman preset; (b) frontal release with body stop showing inelastic dead stop (e = 0) versus damped rebound (e > 0) and Codman preset",
        ),
        spacer(),
        new_p(body_ind, frags["P239_BODY"][0]),
        spacer(),
        # 2.3.10 Active start angle and gain transients
        plain_p("Heading3", "2.3.10 Active Start Angle and PID Gain Transient Trials"),
        new_p(ppr("FirstParagraph"), frags["P2310_INTRO"][0]),
        spacer(),
        caption_p(
            "Table 2.12",
            "Active PID tracking from non-zero start angles and gain variations (8 s, 0.25 Hz, h = 1 ms, band 0.75 deg)",
            keep_next=True,
        ),
        make_data_table(F.T212_HEADERS, F.T212_ROWS, F.T212_WIDTHS, sz_halfpt=22, left_cols=(0,)),
        spacer(),
        alloc_img("fig2_r2_start_angle.png", "Active start angles and PID gain transient comparison"),
        caption_p(
            "Figure 2.17",
            "Initial 1.5 s of active tracking at 0.25 Hz: (a, b) start angles across both planes with default gains; (c, d) PID gain effect from -30 deg sagittal and +45 deg frontal",
        ),
        spacer(),
        new_p(body_ind, frags["P2310_BODY"][0]),
        spacer(),
        # 2.3.11 Full AAOS ROM and static holding torque
        plain_p("Heading3", "2.3.11 Full AAOS Range of Motion Trials and Static Torque Check"),
        new_p(ppr("FirstParagraph"), frags["P2311_INTRO"][0]),
        spacer(),
        caption_p(
            "Table 2.13",
            "Passive releases across the AAOS shoulder ROM at zeta = 0.15 (6 s; frontal body stop with e = 0.50; wn and zeta measured on free swing)",
            keep_next=True,
        ),
        make_data_table(F.T213_HEADERS, F.T213_ROWS, F.T213_WIDTHS, sz_halfpt=22, left_cols=(0, 7)),
        spacer(),
        caption_p(
            "Table 2.14",
            "Large-amplitude active tracking at 0.25 Hz and exact versus old 90 deg clamped static holding torque (CheckRun fix, ISS-172)",
            keep_next=True,
        ),
        make_data_table(F.T214_HEADERS, F.T214_ROWS, F.T214_WIDTHS, sz_halfpt=22, left_cols=(0, 2)),
        spacer(),
        alloc_img("fig2_r2_rom.png", "Sagittal AAOS ROM passive releases and static holding torque curve"),
        caption_p(
            "Figure 2.18",
            "Full AAOS ROM behaviour: (a) sagittal passive releases from -60 to 180 deg at zeta = 0.15; (b) static holding torque m g (l/2) sin(theta) + k theta compared with the old 90 deg clamp",
        ),
        spacer(),
        new_p(body_ind, frags["P2311_BODY"][0]),
        spacer(),
        # 2.3.12 Live parameter edits
        plain_p("Heading3", "2.3.12 Live Parameter Edit Trial During a Real-Time Run"),
        new_p(ppr("FirstParagraph"), frags["P2312_INTRO"][0]),
        spacer(),
        caption_p(
            "Table 2.15",
            "Deterministic 16 s live parameter edit sequence using TTrackStepper (h = 1 ms; steady RMSE omits the first 0.5 s of each window)",
            keep_next=True,
        ),
        make_data_table(F.T215_HEADERS, F.T215_ROWS, F.T215_WIDTHS, sz_halfpt=22, left_cols=(0, 1, 5)),
        spacer(),
        alloc_img("fig2_r2_live_edits.png", "16 s live parameter edit sequence waveforms"),
        caption_p(
            "Figure 2.19",
            "Sixteen-second real-time run with sequential live edits at 3.5, 6.5, 9.5, and 12.5 s: joint angles (top), tracking error with 0.75 deg band (middle), and joint torque (bottom)",
        ),
        spacer(),
        new_p(body_ind, frags["P2312_BODY"][0]),
        spacer(),
        # 2.3.13 Unequal frequencies (Lissajous)
        plain_p("Heading3", "2.3.13 Unequal Sagittal and Frontal Frequencies (Lissajous Phase Plots)"),
        new_p(ppr("FirstParagraph"), frags["P2313_INTRO"][0]),
        spacer(),
        caption_p(
            "Table 2.16",
            "Independent-plane tracking with f_sag = 0.25 Hz fixed and varying f_fro (default PID gains, A_sag = 30 deg, A_fro = 10 deg)",
            keep_next=True,
        ),
        make_data_table(F.T216_HEADERS, F.T216_ROWS, F.T216_WIDTHS, sz_halfpt=22, left_cols=(2,)),
        spacer(),
        alloc_img("fig2_r2_lissajous.png", "Transversal phase angle Lissajous curves for unequal frequencies"),
        caption_p(
            "Figure 2.20",
            "Transversal phase angle (flexion against abduction, 20 s) with f_sag = 0.25 Hz fixed and f_fro = 0.10 (5:2), 0.25 (1:1 ellipse), 0.50 (1:2), and 1.00 Hz (1:4)",
        ),
        spacer(),
        new_p(body_ind, frags["P2313_BODY"][0]),
        spacer(),
    ]
    for el in r3_blocks:
        h24.addprevious(el)
    log.append("added Sections 2.3.9 to 2.3.13 (Tables 2.10-2.16 at 11 pt, Figures 2.16-2.20)")

    # 6. Section 2.4: append round-2 discussion paragraph right before CHAPTER III
    h3 = doc.find_p("CHAPTER III. CONCLUSION")
    h3.addprevious(new_p(body_ind, frags["P24_R2_ADD"][0]))
    log.append("expanded Section 2.4 Evaluation and Discussion")

    # 7. Chapter III: keep strictly 3 paragraphs; update paragraph 3
    set_content(doc.find_p("The Delphi program combines"), frags["P3_3_R2"][0])
    log.append("updated Chapter III paragraph 3 (3 paragraphs total preserved)")

    # 8. References: append [14] AAOS (1965) after [13]
    ref13 = doc.find_p("[13]")
    ref14_p = new_p(copy.deepcopy(ref13.find(q("w:pPr"))), frags["REF14"][0])
    ref13.addnext(ref14_p)
    log.append("added Reference [14] (AAOS, 1965)")

    # 9. REVISION page after References (Heading1 has pageBreakBefore; title strictly "REVISION")
    rev_elems = [
        plain_p("Heading1", "REVISION", extra_ppr="<w:pageBreakBefore/>"),
        spacer(),
        new_p(ppr("FirstParagraph"), frags["REV_INTRO"][0]),
        spacer(),
        caption_p(
            "Table R.1",
            "Summary of revisions applied to the Final Project report and program (lecturer notes, class notes, and round-2 tests)",
            keep_next=True,
        ),
        make_data_table(
            F.REV_HEADERS,
            F.REV_ROWS,
            F.REV_WIDTHS,
            sz_halfpt=22,  # 11 pt Times New Roman (within 11-12 pt requirement, fits cleanly on 1 page)
            left_cols=(0, 1, 2, 3),
            revision_style=True,
        ),
    ]
    insert_seq_after(ref14_p, rev_elems)
    log.append("added REVISION page after References (Table R.1 at 11 pt)")

    # Schema fix for pandoc-generated OMML
    schemafix.schema_fix(root)
    schemafix.drop_empty_separators(root)
    for e in root.iter(q("m:mcPr")):
        schemafix.reorder(e, ["count", "mcJc"], M)

    tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    # Also verify no em/en dashes introduced inside our newly added plain paragraphs / tables
    if os.path.exists(out_docx):
        os.remove(out_docx)
    with zipfile.ZipFile(master) as zsrc, zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as zout:
        written = set()
        for item in zsrc.infolist():
            if item.is_dir():
                continue
            fp_in = os.path.join(work, item.filename)
            with open(fp_in, "rb") as fh:
                zout.writestr(item, fh.read())
            written.add(item.filename)
        for rel_name in added_zip_files:
            if rel_name not in written:
                fp_in = os.path.join(work, rel_name)
                with open(fp_in, "rb") as fh:
                    zout.writestr(rel_name, fh.read())

    # Remove unpack directory cleanly
    shutil.rmtree(work)
    print("\n".join(log))
    print(f"Written: {out_docx}")


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--gen-md":
        md_out = sys.argv[2] if len(sys.argv) >= 3 else os.path.join(SRC_DIR, "rev3_fragments.md")
        generate_md(md_out)
    elif len(sys.argv) >= 4 and sys.argv[1] == "--apply":
        frag_docx = sys.argv[4] if len(sys.argv) >= 5 else os.path.join(SRC_DIR, "rev3_fragments.docx")
        apply_patch(sys.argv[2], frag_docx, sys.argv[3])
    else:
        print("Usage:")
        print("  rev3_patch.py --gen-md [rev3_fragments.md]")
        print("  rev3_patch.py --apply <master.docx> <output.docx> [rev3_fragments.docx]")
        sys.exit(2)


if __name__ == "__main__":
    main()

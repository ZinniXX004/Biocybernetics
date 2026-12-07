"""Revision 2 of the Final Project report (ISS-116), patched into the
student's master copy in place.

The master .docx is edited by hand (screenshots, Table 2.9, formatting), so
it is not rebuilt. This script changes only what the revision needs:

  1. every numbered display equation is put into a borderless table of
     three columns, the equation centred and its number flush right;
  2. Section 1.3 is rewritten as a step-by-step derivation, with the body
     stop of the frontal plane; Equation 1.13 and Section 1.6 get the
     shifted frontal target;
  3. the prose, table cells, captions and figures of Chapters II and III
     that carry frontal numbers are replaced;
  4. every code listing is regenerated from the current program (new line
     numbers), and listings of the new routines are added.

Usage (in Report/source):
    python revisions/rev2_patch.py <master.docx> <output.docx>
Needs pandoc 3.x and lxml. Run figdata.dpr and figs.py first.
"""

import copy
import os
import re
import subprocess
import sys
import zipfile

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import build_report as br  # noqa: E402  (code_block, line numbers of the source)
import rev2_fragments as F  # noqa: E402

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"w": W, "m": M, "wp": WP, "a": A, "r": R}
TEXT_WIDTH = 9026  # A4, 2.54 cm margins (twips)
NUM_COL = 964  # width of the side columns of an equation table


def q(tag):
    p, t = tag.split(":")
    return "{%s}%s" % (NS[p], t)


def wtext(el):
    """Text of the w:t nodes only (inline equations left out)."""
    return "".join(t.text or "" for t in el.iter(q("w:t")))


def fail(msg):
    sys.exit("rev2_patch: " + msg)


# ------------------------------------------------------------ fragments
def build_fragments(master):
    """Convert all new text with pandoc; returns {key: [elements]}."""
    parts = []

    def add(key, md):
        parts.append(f"@@K:{key}@@\n\n{md.strip()}\n")

    for i, item in enumerate(F.SEC13):
        if item[0] == "p":
            add(f"s13_{i}", item[1])
        elif item[0] == "m":
            add(f"s13_{i}", "$$" + item[1] + "$$")
        elif item[0] == "eq":
            add(f"s13_{i}", "$$" + item[2] + "$$")
    add("s16", F.SEC16_PARA)
    add("eq113", "$$" + F.EQ113 + "$$")
    for key in (
        "P221_STOP",
        "P223_REF",
        "P223_GRID",
        "P226",
        "P232",
        "P233",
        "P235",
        "P236",
        "P237A",
        "P237B",
        "P238",
        "P24_TORQUE",
        "P24_ADAPT",
        "P3_1",
        "P3_2",
        "P3_3",
    ):
        add(key, getattr(F, key))
    for key in ("P222_IDENT_ADD", "P225_PASSIVE_ADD", "P225_3D_ADD", "P234_ADD"):
        add(key, getattr(F, key).strip())
    for i, (_, _, _, md) in enumerate(F.CELLS):
        add(f"cell{i}", md)
    for i, (_, _, _, cells) in enumerate(F.ROWS):
        for j, md in enumerate(cells):
            add(f"row{i}_{j}", md)
    for key, (unit, routine, omits) in LISTINGS.items():
        add("code_" + key, br.code_block(unit, routine, omits))
    md = "\n".join(parts)
    for bad in ("—", "–"):
        if bad in md:
            fail(f"dash character {bad!r} in the new text")
    open("rev2_fragments.md", "w", encoding="utf-8").write(md)
    subprocess.run(
        [
            "pandoc",
            "rev2_fragments.md",
            "-f",
            "markdown-implicit_figures",
            "-o",
            "rev2_fragments.docx",
            f"--reference-doc={master}",
        ],
        check=True,
    )
    with zipfile.ZipFile("rev2_fragments.docx") as z:
        root = etree.fromstring(z.read("word/document.xml"))
    out, key = {}, None
    for el in root.find(q("w:body")):
        t = wtext(el).strip()
        hit = re.fullmatch(r"@@K:([\w.]+)@@", t)
        if hit:
            key = hit.group(1)
            out[key] = []
        elif key and el.tag in (q("w:p"), q("w:tbl")):
            out[key].append(el)
    return out


# routine listings: key -> (unit, routine, omit groups of build_report.code_block)
LISTINGS = {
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
        "if APassive then #3 >> END >> message to the log: release angle or frequency, "
        "gains, adaptation",
    ),
    "TForm1.AddLivePoint": ("Unit1.pas", "TForm1.AddLivePoint", ""),
    "TForm1.tmrLiveTimer": ("Unit1.pas", "TForm1.tmrLiveTimer", ""),
    "TArmView.DrawFinger": ("ArmView.pas", "TArmView.DrawFinger", ""),
    "TArmView.DrawArm": ("ArmView.pas", "TArmView.DrawArm", ""),
    "TArmView.Render": (
        "ArmView.pas",
        "TArmView.Render",
        "glViewport(0, 0 >> FBodyAlpha := 1.0; >> clear, background, projection, camera "
        "and lights",
    ),
}


# --------------------------------------------------------------- helpers
class Doc:
    def __init__(self, body):
        self.body = body

    def children(self):
        return list(self.body)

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

    def find_cap(self, prefix):
        hits = [
            c
            for c in self.body
            if c.tag == q("w:p")
            and style_of(c) == "CaptionText"
            and wtext(c).startswith(prefix)
        ]
        if len(hits) != 1:
            fail(f"caption {prefix!r} found {len(hits)} times")
        return hits[0]

    def listing(self, routine):
        hits = [
            c
            for c in self.body
            if c.tag == q("w:tbl")
            and re.match(
                r"\s*\d+\s+(function|procedure|constructor) "
                + re.escape(routine)
                + r"\b",
                wtext(c.find(q("w:tr"))),
            )
        ]
        if len(hits) != 1:
            fail(f"listing {routine} found {len(hits)} times")
        return hits[0]

    def table_after_caption(self, caption):
        hits = [
            c
            for c in self.body
            if c.tag == q("w:p")
            and wtext(c).startswith(caption + " ")
            and style_of(c) == "CaptionText"
        ]
        if len(hits) != 1:
            fail(f"caption {caption!r} found {len(hits)} times")
        cap = hits[0]
        nxt = cap.getnext()
        while nxt is not None and nxt.tag != q("w:tbl"):
            nxt = nxt.getnext()
        if nxt is None:
            fail(f"no table after {caption}")
        return nxt


def style_of(p):
    st = p.find(q("w:pPr") + "/" + q("w:pStyle"))
    return "" if st is None else st.get(q("w:val"))


def is_spacer(el):
    return (
        el is not None
        and el.tag == q("w:p")
        and style_of(el) == "BodyText2"
        and not "".join(el.itertext()).strip()
    )


def content_of(p):
    """Children of a generated paragraph without its pPr."""
    return [copy.deepcopy(c) for c in p if c.tag != q("w:pPr")]


def set_content(p, frag_p):
    for c in list(p):
        if c.tag != q("w:pPr"):
            p.remove(c)
    for c in content_of(frag_p):
        p.append(c)


def new_p(ppr_xml, frag_p=None):
    p = etree.Element(q("w:p"))
    p.append(copy.deepcopy(ppr_xml))
    if frag_p is not None:
        for c in content_of(frag_p):
            p.append(c)
    return p


def ppr(style, extra=""):
    return etree.fromstring(
        f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="{style}"/>{extra}</w:pPr>'
    )


def append_text(p, frag_p):
    """Append the runs of a generated paragraph at the end of p, after a space."""
    append_plain(p, " ")
    for c in content_of(frag_p):
        p.append(c)


def replace_in_runs(p, old, new):
    """Replace plain text that lies inside one w:t node."""
    for t in p.iter(q("w:t")):
        if t.text and old in t.text:
            t.text = t.text.replace(old, new, 1)
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            return
    fail(f"text {old!r} not inside one run")


# ------------------------------------------------ numbered equation tables
def strip_number(omath):
    """Remove the trailing quads and the (n.n) of an old display equation."""
    kids = list(omath)
    last = kids[-1]
    num = "".join(last.itertext()).strip()
    if last.tag != q("m:d") or not re.fullmatch(r"1\.\d+", num):
        fail("equation number not found at the end of the equation")
    omath.remove(last)
    sp = kids[-2]
    if sp.tag == q("m:r") and not "".join(sp.itertext()).strip():
        omath.remove(sp)
    return num


def eq_cell(width, inner, valign=True):
    tc = etree.Element(q("w:tc"))
    tcpr = etree.SubElement(tc, q("w:tcPr"))
    tcw = etree.SubElement(tcpr, q("w:tcW"))
    tcw.set(q("w:w"), str(width))
    tcw.set(q("w:type"), "dxa")
    if valign:
        va = etree.SubElement(tcpr, q("w:vAlign"))
        va.set(q("w:val"), "center")
    tc.append(inner)
    return tc


def eq_row(omath_para, number):
    tr = etree.Element(q("w:tr"))
    trpr = etree.SubElement(tr, q("w:trPr"))
    etree.SubElement(trpr, q("w:cantSplit"))
    left = new_p(ppr("FirstParagraph"))
    mid = new_p(ppr("FirstParagraph", '<w:jc w:val="center"/>'))
    mid.append(omath_para)
    right = new_p(ppr("FirstParagraph", '<w:jc w:val="right"/>'))
    r = etree.SubElement(right, q("w:r"))
    t = etree.SubElement(r, q("w:t"))
    t.text = f"({number})"
    tr.append(eq_cell(NUM_COL, left))
    tr.append(eq_cell(TEXT_WIDTH - 2 * NUM_COL, mid))
    tr.append(eq_cell(NUM_COL, right))
    return tr


def eq_table():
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
    return tbl


def omath_para_of(p):
    omp = p.find(q("m:oMathPara"))
    if omp is None:
        fail("display equation without m:oMathPara")
    return omp


def number_equations(doc):
    """Turn every old numbered display paragraph into an equation table;
    consecutive equations share one table."""
    n = 0
    for p in doc.children():
        if p.tag != q("w:p") or p.find(q("m:oMathPara")) is None:
            continue
        omp = p.find(q("m:oMathPara"))
        omath = omp.find(q("m:oMath"))
        tail = "".join(omath[-1].itertext()).strip() if len(omath) else ""
        if omath[-1].tag != q("m:d") or not re.fullmatch(r"1\.\d+", tail):
            continue
        num = strip_number(omath)
        place_eq(p, copy.deepcopy(omp), num)
        n += 1
    return n


def place_eq(anchor, omp, num):
    """Replace the paragraph anchor by an equation row, joined to an equation
    table right before it."""
    prev = anchor.getprevious()
    if prev is not None and prev.tag == q("w:tbl") and prev.get("rev2eq") == "1":
        prev.append(eq_row(omp, num))
        anchor.getparent().remove(anchor)
        return prev
    tbl = eq_table()
    tbl.set("rev2eq", "1")
    tbl.append(eq_row(omp, num))
    anchor.addprevious(tbl)
    anchor.getparent().remove(anchor)
    return tbl


# ----------------------------------------------------------------- listings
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


def spacer():
    return new_p(ppr("BodyText2"))


# --------------------------------------------------------------- the patch
def patch(doc, frags):
    body = doc.body
    log = []

    # 1. Section 1.3 as a step-by-step derivation
    first = doc.find_p("The angle ")
    eq18 = None
    node = first
    while node is not None:
        if node.tag == q("w:p") and node.find(q("m:oMathPara")) is not None:
            om = node.find(q("m:oMathPara")).find(q("m:oMath"))
            if "".join(om[-1].itertext()).strip() == "1.8":
                eq18 = node
                break
        node = node.getnext()
    if eq18 is None:
        fail("Equation 1.8 not found after the start of Section 1.3")
    text_ppr = copy.deepcopy(first.find(q("w:pPr")))
    old = []
    node = first
    while node is not eq18:
        old.append(node)
        node = node.getnext()
    anchor = eq18.getnext()  # the figure of Section 1.3 follows
    om18 = eq18.find(q("m:oMathPara"))
    strip_number(om18.find(q("m:oMath")))
    om18 = copy.deepcopy(om18)
    for el in old + [eq18]:
        body.remove(el)
    last_tbl = None
    for i, item in enumerate(F.SEC13):
        if item[0] == "p":
            el = new_p(text_ppr, frags[f"s13_{i}"][0])
            anchor.addprevious(el)
            last_tbl = None
        elif item[0] == "m":
            el = new_p(ppr("FirstParagraph"), frags[f"s13_{i}"][0])
            anchor.addprevious(el)
            last_tbl = None
        else:
            omp = (
                om18
                if item[0] == "eq18"
                else copy.deepcopy(omath_para_of(frags[f"s13_{i}"][0]))
            )
            if last_tbl is None:
                last_tbl = eq_table()
                last_tbl.set("rev2eq", "1")
                anchor.addprevious(last_tbl)
            last_tbl.append(eq_row(omp, item[1]))
    log.append("Section 1.3 rewritten")

    # 2. Section 1.6 and Equation 1.13
    set_content(doc.find_p("The arm follows a target movement"), frags["s16"][0])
    for p in doc.children():
        if p.tag == q("w:p") and p.find(q("m:oMathPara")) is not None:
            om = p.find(q("m:oMathPara")).find(q("m:oMath"))
            if "".join(om[-1].itertext()).strip() == "1.13":
                new = copy.deepcopy(frags["eq113"][0])
                new_om = new.find(q("m:oMathPara")).find(q("m:oMath"))
                # keep the old tail (quads and number) so number_equations finds it
                new_om.append(copy.deepcopy(om[-2]))
                new_om.append(copy.deepcopy(om[-1]))
                p.replace(p.find(q("m:oMathPara")), new.find(q("m:oMathPara")))
                break
    else:
        fail("Equation 1.13 not found")
    log.append("Section 1.6 and Equation 1.13")

    # 3. all other numbered equations
    log.append(f"{number_equations(doc)} old equations put into number tables")

    # 4. listings: regenerate the existing ones
    for key in LISTINGS:
        try:
            tbl = doc.listing(key)
        except SystemExit:
            continue
        set_listing(tbl, frags["code_" + key])
    template = doc.listing("JointAccel")

    def insert_listings_after(el, keys, before=False):
        if not before and el.tag == q("w:tbl") and is_spacer(el.getnext()):
            el = el.getnext()
        for key in keys:
            sp = spacer()
            lt = new_listing(template, frags["code_" + key])
            if before:
                el.addprevious(lt)
                el.addprevious(sp)
            else:
                el.addnext(sp)
                el.addnext(lt)
                el = sp
        return el

    # 2.2.1: body stop after RKNStep
    rkn = doc.listing("RKNStep")
    sp = rkn.getnext()  # spacer after the listing
    para = new_p(
        etree.fromstring(
            f'<w:pPr xmlns:w="{W}"><w:pStyle w:val="BodyText2"/>'
            '<w:ind w:firstLine="567"/></w:pPr>'
        ),
        frags["P221_STOP"][0],
    )
    sp.addnext(para)
    insert_listings_after(para, ["PlaneHasBodyStop", "ApplyBodyStop"])
    # 2.2.2: identification without the stop
    append_text(
        doc.find_p("IdentifyPassive is the iterative"), frags["P222_IDENT_ADD"][0]
    )
    # 2.2.3: reference routines before the stepper text
    first223 = doc.find_p("The closed loop of Figure 1.3")
    ref_p = new_p(copy.deepcopy(first223.find(q("w:pPr"))), frags["P223_REF"][0])
    first223.addprevious(ref_p)
    after = insert_listings_after(
        ref_p, ["DefaultReference", "ReferenceDeg", "ReferenceRangeDeg"]
    )
    # the old first paragraph is now a following paragraph
    first223.find(q("w:pPr")).find(q("w:pStyle")).set(q("w:val"), "BodyText2")
    replace_in_runs(
        first223,
        "one RKN step of Equation 1.8",
        "one RKN step of Equation 1.8 with the body stop",
    )
    set_content(doc.find_p("The handout asks for appropriate"), frags["P223_GRID"][0])
    # 2.2.5: release check and the 3D view
    live = doc.find_p("The root column has two real-time runs")
    replace_in_runs(
        live, "(SetPassive).", "(SetPassive). " + wtext(frags["P225_PASSIVE_ADD"][0])
    )
    start_live = doc.listing("TForm1.StartLive")
    insert_listings_after(start_live, ["TForm1.CheckRelease"], before=True)
    p3d = doc.find_p("The 3D view draws the arm of the model")
    append_text(p3d, frags["P225_3D_ADD"][0])
    insert_listings_after(doc.listing("TArmView.DrawArm"), ["TArmView.Render"])
    log.append("listings regenerated and added")

    # 5. Chapter II prose
    for prefix, key in (
        ("TestShoulder.dpr compiles", "P226"),
        ("Figure 2.5 shows the released arm", "P232"),
        ("With the gains of the grid search", "P233"),
        ("Table 2.6 and Figure 2.9 show", "P235"),
        ("The adaptation runs 20 s at 1 Hz", "P236"),
        ("During the real-time run the 3D arm", "P237A"),
        ("The running RMSE shows how", "P237B"),
        ("Table 2.8 collects further variations", "P238"),
        ("The PID loop meets the criterion", "P24_TORQUE"),
        ("The gradient adaptation of Equations", "P24_ADAPT"),
        ("I modelled the arm of my body", "P3_1"),
        ("A PID controller chosen by a grid search", "P3_2"),
        ("The Delphi program combines", "P3_3"),
    ):
        set_content(doc.find_p(prefix), frags[key][0])
    cmp_p = doc.find_p("Table 2.5 compares my program")
    replace_in_runs(cmp_p, "while my gains reach ", "while my gains reach ")
    # 0.70 sits in an inline equation of this paragraph
    hit = False
    for mt in cmp_p.iter(q("m:t")):
        if mt.text == "0.70":
            mt.text = "0.54"
            hit = True
    if not hit:
        fail("0.70 in Section 2.3.4 not found")
    append_text(cmp_p, frags["P234_ADD"][0])
    log.append("prose of Chapters II and III")

    # 6. table cells and rows
    for i, (cap, row, col, _) in enumerate(F.CELLS):
        tbl = doc.table_after_caption(cap)
        rows = tbl.findall(q("w:tr"))
        cell = rows[row].findall(q("w:tc"))[col]
        set_content(cell.find(q("w:p")), frags[f"cell{i}"][0])
    for i, (cap, src, after, cells) in enumerate(F.ROWS):
        tbl = doc.table_after_caption(cap)
        rows = tbl.findall(q("w:tr"))
        new = copy.deepcopy(rows[src])
        for j, tc in enumerate(new.findall(q("w:tc"))):
            set_content(tc.find(q("w:p")), frags[f"row{i}_{j}"][0])
        rows[after].addnext(new)
    log.append(f"{len(F.CELLS)} cells, {len(F.ROWS)} new rows")

    # 7. captions
    cap = doc.find_cap("Figure 2.5 ")
    append_plain(
        cap, "; the frontal arm with the body stop at 0 deg and, dotted, without it"
    )
    fix_k_caption(doc.find_cap("Figure 2.10 "))
    cap = doc.find_cap("Table 2.9 ")
    set_caption_tail(
        cap,
        "Table 2.9",
        " My own cases on the program: Sag-Front batch run of 8 s at 0.25 Hz "
        "with the default gains and the C and k of the 74 kg arm",
    )
    log.append("captions")
    return log


def append_plain(p, text):
    r = etree.SubElement(p, q("w:r"))
    t = etree.SubElement(r, q("w:t"))
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")


def fix_k_caption(cap):
    """Figure 2.10: K_d after every cycle -> K_i (the subscript is an inline
    equation or a run with vertAlign)."""
    for mt in cap.iter(q("m:t")):
        if mt.text == "d":
            mt.text = "i"
            return
    for t in cap.iter(q("w:t")):
        if t.text == "d":
            r = t.getparent()
            va = r.find(q("w:rPr") + "/" + q("w:vertAlign"))
            if va is not None:
                t.text = "i"
                return
    fail("K_d in the caption of Figure 2.10 not found")


def set_caption_tail(cap, label, text):
    """Keep the bold label run(s), replace everything after them."""
    seen = ""
    keep = True
    for r in list(cap):
        if r.tag == q("w:pPr"):
            continue
        if keep:
            seen += wtext(r)
            if seen.strip().startswith(label) and len(seen.strip()) >= len(label):
                keep = False
            continue
        cap.remove(r)
    append_plain(cap, text)


def replace_media(zin_dir, mapping, doc_root):
    for name, src in mapping.items():
        with open(src, "rb") as f:
            data = f.read()
        with open(os.path.join(zin_dir, "word", "media", name), "wb") as f:
            f.write(data)


def fix_extent(doc_root, rels, media_name, png_path):
    """Keep the width of a picture, set its height from the new aspect ratio."""
    from PIL import Image

    rid = next(
        r.get("Id")
        for r in rels.getroot()
        if r.get("Target", "").endswith("/" + media_name)
        or r.get("Target", "") == "media/" + media_name
    )
    w, h = Image.open(png_path).size
    for blip in doc_root.iter(q("a:blip")):
        if blip.get(q("r:embed")) != rid:
            continue
        inline = blip
        while inline is not None and inline.tag not in (q("wp:inline"), q("wp:anchor")):
            inline = inline.getparent()
        ext = inline.find(q("wp:extent"))
        cx = int(ext.get("cx"))
        cy = round(cx * h / w)
        ext.set("cy", str(cy))
        for x in inline.iter(q("a:ext")):
            if x.get("cx") == str(cx):
                x.set("cy", str(cy))
        return cy
    fail(f"picture {media_name} not found")


def main(master, out):
    work = "rev2_unpacked"
    if os.path.isdir(work):
        fail(f"{work} exists, remove it first")
    with zipfile.ZipFile(master) as z:
        z.extractall(work)
    frags = build_fragments(master)
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    tree = etree.parse(os.path.join(work, "word", "document.xml"), parser)
    body = tree.getroot().find(q("w:body"))
    log = patch(Doc(body), frags)
    for t in body.iter(q("w:tbl")):
        if "rev2eq" in t.attrib:
            del t.attrib["rev2eq"]
    import schemafix

    schemafix.schema_fix(tree.getroot())
    schemafix.drop_empty_separators(tree.getroot())
    for e in tree.getroot().iter(q("m:mcPr")):
        schemafix.reorder(e, ["count", "mcJc"], M)
    fig = os.path.join(os.path.dirname(HERE), "fig")
    media = {
        "image15.png": "fig2_passive.png",
        "image17.png": "fig2_track.png",
        "image19.png": "fig2_sweep.png",
        "image20.png": "fig2_adapt.png",
    }
    replace_media(work, {k: os.path.join(fig, v) for k, v in media.items()}, tree)
    rels = etree.parse(os.path.join(work, "word", "_rels", "document.xml.rels"))
    for k, v in media.items():
        fix_extent(tree.getroot(), rels, k, os.path.join(fig, v))
    tree.write(
        os.path.join(work, "word", "document.xml"),
        xml_declaration=True,
        encoding="UTF-8",
        standalone=True,
    )
    if os.path.exists(out):
        os.remove(out)
    with (
        zipfile.ZipFile(master) as zsrc,
        zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z,
    ):
        for item in zsrc.infolist():
            path = os.path.join(work, item.filename)
            if item.is_dir():
                continue
            with open(path, "rb") as f:
                z.writestr(item, f.read())
    print("\n".join(log))
    print("written", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

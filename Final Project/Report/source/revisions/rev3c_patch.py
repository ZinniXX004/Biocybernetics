"""Revision 3c of the Final Project report (Round 2c, ISS-178 and ISS-179),
patched into the student's Word master copy in place.

Workflow:
  1. python revisions/rev3c_patch.py --gen-md "<out.md>"
       extracts all 39 existing Section 2.2 Pascal code listings at exact current
       line numbers from Program/{ShoulderModel,Unit1,ArmView}.pas.
  2. pandoc "<out.md>" -f markdown-implicit_figures -o "<out.docx>" \
       --reference-doc="<master.docx>"
  3. python revisions/rev3c_patch.py --apply "<master.docx>" "<out.docx>" "<patched.docx>"
       updates all 39 Section 2.2 listings to current line numbers, appends
       ISS-178 and ISS-179 tracking rows to Table R.1, preserves Section R.1
       (Table R.2, Figures R.1 to R.11) untouched, and appends Section R.2
       (explanatory paragraphs, Table R.3 at 11 pt TNR, Figures R.12 to R.20).

Strict constraints:
  - All data tables at 11 pt Times New Roman (w:sz="22").
  - Zero em dash (U+2014) and zero en dash (U+2013) anywhere.
  - Strict ECMA-376 element ordering, unique wp:docPr and pic:cNvPr IDs.
"""
import copy
import csv
import os
import re
import shutil
import sys
import zipfile
from lxml import etree
from PIL import Image

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

REV_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(REV_DIR)
PROG_DIR = os.path.abspath(os.path.join(SRC_DIR, "..", "..", "Program"))
FIG_DIR = os.path.join(SRC_DIR, "fig")
DATA_DIR = os.path.join(SRC_DIR, "data")
EMU_PER_INCH = 914400

# All 39 existing Section 2.2 code listings in the master DOCX
ALL_LISTINGS = {
    "BuildArm": ("ShoulderModel.pas", "BuildArm", ""),
    "JointAccel": ("ShoulderModel.pas", "JointAccel", ""),
    "RKNStep": ("ShoulderModel.pas", "RKNStep", ""),
    "PlaneHasBodyStop": ("ShoulderModel.pas", "PlaneHasBodyStop", ""),
    "ApplyBodyStop": ("ShoulderModel.pas", "ApplyBodyStop", ""),
    "PlaneROMDeg": ("ShoulderModel.pas", "PlaneROMDeg", ""),
    "LiteratureTargets": ("ShoulderModel.pas", "LiteratureTargets", ""),
    "MeasureFreeResponse": ("ShoulderModel.pas", "MeasureFreeResponse", ""),
    "IdentifyPassive": ("ShoulderModel.pas", "IdentifyPassive", ""),
    "DampingForZeta": ("ShoulderModel.pas", "DampingForZeta", ""),
    "DefaultReference": ("ShoulderModel.pas", "DefaultReference", ""),
    "ReferenceDeg": ("ShoulderModel.pas", "ReferenceDeg", ""),
    "ReferenceRangeDeg": ("ShoulderModel.pas", "ReferenceRangeDeg", ""),
    "ReferenceDegAtPhase": ("ShoulderModel.pas", "ReferenceDegAtPhase", ""),
    "TTrackStepper.Create": ("ShoulderModel.pas", "TTrackStepper.Create", ""),
    "TTrackStepper.UpdatePassive": ("ShoulderModel.pas", "TTrackStepper.UpdatePassive", ""),
    "TTrackStepper.UpdateReference": ("ShoulderModel.pas", "TTrackStepper.UpdateReference", ""),
    "TTrackStepper.UpdateGains": ("ShoulderModel.pas", "TTrackStepper.UpdateGains", ""),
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
    "TForm1.ReadRelease": ("Unit1.pas", "TForm1.ReadRelease", ""),
    "TForm1.ReadStartAngle": ("Unit1.pas", "TForm1.ReadStartAngle", ""),
    "TForm1.btnPasLowDampClick": ("Unit1.pas", "TForm1.btnPasLowDampClick", ""),
    "TForm1.btnPasCodmanClick": ("Unit1.pas", "TForm1.btnPasCodmanClick", ""),
    "TForm1.SetGainEditsLocked": ("Unit1.pas", "TForm1.SetGainEditsLocked", ""),
    "TForm1.ApplyLiveParams": ("Unit1.pas", "TForm1.ApplyLiveParams", ""),
    "TArmView.DrawFinger": ("ArmView.pas", "TArmView.DrawFinger", ""),
    "TArmView.DrawArm": ("ArmView.pas", "TArmView.DrawArm", ""),
    "TArmView.Render": (
        "ArmView.pas",
        "TArmView.Render",
        "glViewport(0, 0 >> FBodyAlpha := 1.0; >> clear, background, projection, camera and lights",
    ),
    "TArmView.DrawEllipticCylinder": ("ArmView.pas", "TArmView.DrawEllipticCylinder", ""),
    "TArmView.DrawBody": ("ArmView.pas", "TArmView.DrawBody", ""),
}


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


def check_no_dashes(text, label):
    for bad in ("\u2014", "\u2013"):
        if bad in text:
            fail(f"forbidden dash character {bad!r} in {label}")


def routine_lines(unit, routine):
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


def generate_md(md_path):
    parts = []
    for key, (unit, routine, omits) in ALL_LISTINGS.items():
        blk = code_block(unit, routine, omits)
        check_no_dashes(blk, key)
        parts.append(f"@@K:{key}@@\n\n{blk}\n")
    full_md = "\n".join(parts)
    check_no_dashes(full_md, "rev3c_listings.md")
    os.makedirs(os.path.dirname(os.path.abspath(md_path)), exist_ok=True)
    with open(md_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(full_md)
    print(f"Wrote {md_path} ({len(ALL_LISTINGS)} listings, {len(full_md):,} chars, 0 forbidden dashes).")


def load_fragments(docx_path):
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    out = {}
    key = None
    for el in root.find(q(W, "body")):
        t = wtext(el).strip()
        hit = re.fullmatch(r"@@K:([\w.]+)@@", t)
        if hit:
            key = hit.group(1)
            out[key] = []
        elif key is not None and el.tag == q(W, "p"):
            out[key].append(el)
    return out


def make_run_xml(text, sz_halfpt=22, bold=False, italic=False, font="Times New Roman", color="000000"):
    b_tag = "<w:b/><w:bCs/>" if bold else ""
    i_tag = "<w:i/><w:iCs/>" if italic else ""
    return (
        f'<w:r><w:rPr>'
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
        f'{b_tag}{i_tag}'
        f'<w:color w:val="{color}"/>'
        f'<w:sz w:val="{sz_halfpt}"/><w:szCs w:val="{sz_halfpt}"/>'
        f'</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>'
    )


def make_para(style_id, runs_xml, extra_ppr=""):
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="{style_id}"/>{extra_ppr}</w:pPr>'
        f'{runs_xml}</w:p>'
    )


def make_body_para(text, space_after=110):
    check_no_dashes(text, "body_para")
    return make_para(
        "FirstParagraph",
        make_run_xml(text, sz_halfpt=24),
        extra_ppr=f'<w:jc w:val="both"/><w:spacing w:before="0" w:after="{space_after}" w:line="276" w:lineRule="auto"/>',
    )


def make_spacer(before=0, after=60, sz=8):
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr>'
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="120" w:lineRule="auto"/>'
        f'</w:pPr><w:r><w:rPr><w:sz w:val="{sz}"/></w:rPr><w:t xml:space="preserve"></w:t></w:r></w:p>'
    )


def make_caption(label, text, keep_next=False, space_before=50, space_after=90):
    check_no_dashes(label + " " + text, label)
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=21, bold=True, italic=True)
        + make_run_xml(text, sz_halfpt=21, bold=False, italic=True)
    )
    return make_para(
        "CaptionText",
        runs,
        extra_ppr=(
            f'<w:jc w:val="center"/>{kn}'
            f'<w:spacing w:before="{space_before}" w:after="{space_after}"/>'
        ),
    )


def make_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.15, max_h_in=3.45, border=True):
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
    ln_xml = '<a:ln w="9525"><a:solidFill><a:srgbClr val="9AA5B1"/></a:solidFill></a:ln>' if border else ""
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:jc w:val="center"/><w:keepNext/>'
        f'<w:spacing w:before="60" w:after="40"/></w:pPr>'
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
        f'<pic:cNvPicPr><a:picLocks noChangeAspect="1"/></pic:cNvPicPr>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill>'
        f'<pic:spPr>'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'{ln_xml}'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )


def make_data_table(headers, rows, widths, sz_halfpt=22, left_cols=(0, 1)):
    total_w = sum(widths)
    assert total_w == 9016, f"widths sum {total_w} != 9016"
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = []
    h_cells = []
    for ci, (w, h) in enumerate(zip(widths, headers)):
        check_no_dashes(h, "table_header")
        jc = "left" if ci in left_cols else "center"
        h_cells.append(
            f'<w:tc><w:tcPr>'
            f'<w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
            f'<w:tcBorders>'
            f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
            f'</w:tcBorders>'
            f'<w:tcMar><w:top w:w="55" w:type="dxa"/><w:bottom w:w="55" w:type="dxa"/>'
            f'<w:left w:w="65" w:type="dxa"/><w:right w:w="65" w:type="dxa"/></w:tcMar>'
            f'<w:vAlign w:val="center"/>'
            f'</w:tcPr>'
            f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:jc w:val="{jc}"/>'
            f'<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
            f'{make_run_xml(h, sz_halfpt=sz_halfpt, bold=True)}</w:p></w:tc>'
        )
    trs.append(f'<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{"".join(h_cells)}</w:tr>')

    for idx, rdata in enumerate(rows):
        is_last = idx == len(rows) - 1
        bot = (
            '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            if is_last
            else '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="D0D0D0"/>'
        )
        d_cells = []
        for ci, (w, val) in enumerate(zip(widths, rdata)):
            check_no_dashes(val, f"table_row_{idx}")
            jc = "left" if ci in left_cols else "center"
            d_cells.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:tcBorders>{bot}</w:tcBorders>'
                f'<w:tcMar><w:top w:w="45" w:type="dxa"/><w:bottom w:w="45" w:type="dxa"/>'
                f'<w:left w:w="65" w:type="dxa"/><w:right w:w="65" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:jc w:val="{jc}"/>'
                f'<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
                f'{make_run_xml(val, sz_halfpt=sz_halfpt, bold=False)}</w:p></w:tc>'
            )
        trs.append(f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(d_cells)}</w:tr>')

    return xml_el(
        f'<w:tbl {NSMAP_ATTRS}>'
        f'<w:tblPr>'
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D0D0D0"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def load_table_r3_rows():
    csv_path = os.path.join(DATA_DIR, "r3c_lissajous_summary.csv")
    if not os.path.isfile(csv_path):
        fail(f"missing {csv_path}")
    rows = []
    # Select representative comprehensive set covering all 20 unique trials
    # (9 harmonic ratios + 4-freq sweep closed/open excluding duplicate 1:1 & 2:1 closed + 3 mode cmp)
    skip_tags = {"r3c_sw90_25", "r3c_sw90_50", "r3c_sym_1_1", "r3c_sym_2_1"}
    group_labels = {
        "harmonic": "Harmonic (sym)",
        "sweep_closed": "Sweep closed",
        "sweep_open": "Sweep open",
        "cmp_sym": "Centered sym",
        "cmp_shf": "Shifted 1-cos",
    }
    with open(csv_path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["tag"] in skip_tags:
                continue
            grp = group_labels[r["group"]]
            ratio = r["ratio"]
            fsag = float(r["f_sag"])
            ffro = float(r["f_fro"])
            phi = float(r["phase_deg"])
            phi_str = f"{phi:.1f}" if abs(phi - round(phi)) > 1e-6 else f"{int(round(phi))}"
            rsag = float(r["rmse_sag"])
            rfro = float(r["rmse_fro"])
            tsag = float(r["max_tau_sag"])
            tfro = float(r["max_tau_fro"])
            contacts = int(r["contacts_fro"])
            rows.append([
                grp,
                ratio,
                f"{fsag:.2f}/{ffro:.2f}",
                phi_str,
                f"{rsag:.3f}/{rfro:.3f}",
                f"{tsag:.1f}/{tfro:.1f}",
                str(contacts),
            ])
    return rows


REV_ROWS_R2C = [
    [
        "Round 2c (2026-12-09)",
        "Center the transversal phase plot at (0, 0) using a symmetric frontal swing (-A to +A) clear of the trunk stop",
        "Calibrated ArmView.pas 3D trunk/arm clearance to StopDeg = -4.5 deg (shoulder lateral offset 21.2 cm, trimmed medial elbow pin to x_L = -3.5..+5.3 cm, pelvis lateral semi-axis 14.2 cm, finger curl -3 deg/phalanx; verified 0.332 cm clearance at -4.0 deg and first contact at -4.512 deg). Added TReference.PhaseDeg, Centered sym. (-A..+A, stop -4.5 deg) default (A_fro = 4 deg, Phase = 90 deg, auto-synced Start front.), Shifted 1-cos (0..2A, ISS-116) compatibility toggle, full-resolution TLineSeries on chtPhase, and (0, 0) crosshairs. Added CI CaseC15 and updated all 39 Section 2.2 code listings.",
        "ArmView.pas; ShoulderModel.pas; Unit1.pas/.dfm; TestShoulder.dpr; Sec. 2.2; Sec. R.2; ISS-178",
    ],
    [
        "Round 2c (2026-12-09)",
        "Expand symmetric Lissajous trials across harmonic ratios, 4-frequency sweep, mode comparison, and Delphi captures",
        "Ran 23 steady-state Lissajous trials in figdata.dpr (9 harmonic ratios 1:1 to 9:8, 4-frequency sagittal sweep 0.25 to 1.00 Hz at fixed 0.25 Hz frontal for both closed and degenerate open phases, and centered vs shifted 1-cos comparison), generated 3 high-resolution figures (Figs. R.12 to R.14), and captured 6 live Delphi 13 CE screenshots from rebuilt Project1.exe (Figs. R.15 to R.20).",
        "Sec. R.2; Table R.3; Figs. R.12 to R.20; Demo Handout PDF; ISS-179",
    ],
]

R2_PARAGRAPHS = [
    (
        "To place the transversal phase origin (0, 0) at the centre of the Lissajous plots without "
        "introducing a +10 deg abduction offset or trunk interpenetration, the 3D limb-to-trunk "
        "geometry in ArmView.pas was analytically calibrated to a medial body stop at StopDeg = -4.5 deg. "
        "Four minimal geometric adjustments were made while preserving the closed elliptic-cylinder "
        "chest (semi-axes Rx = 15.0 cm, Rz = 11.0 cm): the lateral glenohumeral offset was shifted from "
        "20.8 to 21.2 cm, the medial end of the elbow axis pin was trimmed from x_L = -5.3 cm to -3.5 cm "
        "(retaining lateral visibility), the pelvis lateral semi-axis was narrowed from 14.5 to 14.2 cm, "
        "and resting finger curl was reduced from -10 to -3 deg per phalanx. Across all arm, forearm, "
        "hand, and finger solids, analytical clearance verification confirms +0.821 cm minimum clearance "
        "at 0 deg (1.5 cm upper-arm gap), +0.332 cm realized and +0.119 cm target-arm clearance at "
        "-4.0 deg, and first contact on the middle finger at -4.512 deg."
    ),
    (
        "In ShoulderModel.pas and Unit1.pas/.dfm, TReference was extended with PhaseDeg and the "
        "Reference card gained a two-mode frontal selector plus a Phase front. (deg) field. The new "
        "default mode, Centered sym. (-A..+A, stop -4.5 deg), drives the frontal reference as "
        "r_fro(t) = A_fro sin(2 pi f_fro t + phi_fro) with defaults A_fro = 4 deg, phi_fro = 90 deg, "
        "and StopDeg = -4.5 deg, enforcing 0 < A_fro <= 4.5 deg so the commanded swing never crosses "
        "the calibrated trunk boundary. The previous Shifted 1-cos (0..2A, ISS-116) mode remains one "
        "click away with its 0 deg stop and bit-exact CI cases C1 to C14. Editing mode, amplitude, or "
        "phase automatically synchronizes Start front. to r_fro(0) so tracking starts with zero step "
        "transient unless the user types a manual start angle. On Tab 4, serPhaseReal was upgraded "
        "from a decimated scatter series to a full-resolution TLineSeries on symmetric axes with "
        "explicit x = 0 and y = 0 crosshairs. For coprime frequency ratio p:q = f_sag:f_fro, the "
        "transversal curve collapses to a degenerate open Chebyshev trace when p phi_fro = 0 (mod pi) "
        "for even p + q (1:1 line and 3:1 cubic S at 0 deg) or p phi_fro = pi/2 (mod pi) for odd p + q "
        "(2:1 parabola V at 45 deg and 4:1 quartic W at 22.5 deg), while opening into maximally wide "
        "closed loops at 90 deg (when q is odd) or 0 deg (when q is even, such as 3:2, 5:4, and 9:8)."
    ),
    (
        "Table R.3 and Figures R.12 to R.14 summarize 23 steady-state batch trials simulated with the "
        "rebuilt Pascal solver (baseline gains Kp = 10, Ki = 40, Kd = 0.1 sagittal; Kp = 10, Ki = 5, "
        "Kd = 1 frontal; A_sag = 30 deg). Every centered harmonic ratio from 1:1 to 9:8 meets the "
        "0.75 deg RMSE criterion on both planes (RMSE_sag 0.322 to 0.722 deg, RMSE_fro 0.175 to "
        "0.197 deg) with zero trunk-stop contacts (realized abduction stays within [-3.80, +4.00] deg). "
        "In the four-frequency sagittal sweep (f_sag = 0.25, 0.50, 0.75, 1.00 Hz at fixed f_fro = 0.25 Hz, "
        "Figure R.13), frontal tracking remains invariant at 0.189 deg RMSE while sagittal RMSE rises "
        "monotonically from 0.400 to 1.324 deg and peak sagittal torque climbs from 15.3 to 56.5 N m, "
        "visibly shifting the realized Lissajous loops slightly clockwise relative to the dashed target "
        "due to growing PID phase lag. Comparing modes directly (Figure R.14), Centered sym. reduces "
        "frontal RMSE by 65 % (0.189 vs 0.537 deg at 1:1) and peak frontal torque by 80 % (2.78 vs "
        "14.15 N m) compared with Shifted 1-cos because peak-to-peak excursion narrows from 20 to 8 deg "
        "and no +10 deg static gravitational holding torque is required."
    ),
    (
        "Figures R.15 to R.20 verify these revisions directly in the compiled Delphi 13 CE executable "
        "(Win32/Debug/Project1.exe, rebuilt on 2026-12-09). The live Tab 4 screenshots reproduce the "
        "centered (0, 0) crosshairs and smooth continuous TLineSeries waveforms across closed and "
        "degenerate open Lissajous families (1:1 ellipse at 90 deg, 2:1 figure-8 at 90 deg, 2:1 open "
        "parabola at 45 deg, 3:2 knot at 0 deg, and 4:1 four-lobe curve at 90 deg), while Figure R.20 "
        "provides an opaque and see-through OpenGL close-up confirming clean medial clearance for the "
        "trimmed elbow pin and fingers at -4.0 deg abduction. All 39 Pascal code listings in Section 2.2 "
        "were regenerated in place to match current line numbers."
    ),
]

R2_FIGURES = [
    (
        "Figure R.12",
        "fig2_r2c_lissajous_grid.png",
        "image_r3c_lissajous_grid.png",
        "Centered symmetric Lissajous harmonic gallery across nine frequency ratios (1:1 to 9:8, A_sag = 30 deg, A_fro = 4 deg, StopDeg = -4.5 deg, 0 body-stop contacts): every ratio is plotted at its maximally open parity phase (90 deg for odd q, 0 deg for even q) with the origin (0, 0) at the centre",
        "3x3 centered Lissajous harmonic gallery",
        6.15,
        6.60,
        False,
        True,  # own clean page (large 3x3 grid)
    ),
    (
        "Figure R.13",
        "fig2_r2c_lissajous_sweep.png",
        "image_r3c_lissajous_sweep.png",
        "Four-frequency sagittal sweep (f_sag = 0.25, 0.50, 0.75, 1.00 Hz at fixed f_fro = 0.25 Hz; ratios 1:1, 2:1, 3:1, 4:1): top row shows closed Lissajous loops (phi_fro = 90 deg) and bottom row shows exact degenerate open Chebyshev traces (0, 45, 0, and 22.5 deg), illustrating progressive sagittal PID phase lag from 0.400 to 1.324 deg RMSE",
        "4-frequency sagittal sweep closed vs open",
        6.20,
        3.55,
        False,
        True,  # new page, paired with R.14
    ),
    (
        "Figure R.14",
        "fig2_r2c_lissajous_modes.png",
        "image_r3c_lissajous_modes.png",
        "Direct comparison of frontal reference modes across ratios 1:1, 2:1, and 1:2: top row shows Centered sym. ([-4, +4] deg, StopDeg = -4.5 deg, origin at centre, RMSE_fro = 0.189 deg) and bottom row shows Shifted 1-cos ([0, 20] deg, StopDeg = 0 deg, ISS-116, RMSE_fro = 0.537 to 0.554 deg)",
        "Centered symmetric vs shifted 1-cos modes",
        6.20,
        3.55,
        False,
        False,
    ),
    (
        "Figure R.15",
        "fig2_r2c_gui_liss_1_1_90.png",
        "image_r3c_gui_liss_1_1_90.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): default Centered sym. 1:1 ellipse (f_sag = f_fro = 0.25 Hz, phi_fro = 90 deg, A_fro = 4 deg) showing centered (0, 0) crosshairs, continuous green TLineSeries realized curve, and live 3D OpenGL arm posture",
        "Delphi GUI 1:1 centered ellipse at 90 deg",
        6.20,
        3.45,
        True,
        True,  # paired with R.16
    ),
    (
        "Figure R.16",
        "fig2_r2c_gui_liss_2_1_90.png",
        "image_r3c_gui_liss_2_1_90.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): Centered sym. 2:1 closed figure-8 (f_sag = 0.50 Hz, f_fro = 0.25 Hz, phi_fro = 90 deg) with symmetric crossing at (0, 0) and zero body-stop contact",
        "Delphi GUI 2:1 closed figure-8 at 90 deg",
        6.20,
        3.45,
        True,
        False,
    ),
    (
        "Figure R.17",
        "fig2_r2c_gui_liss_2_1_45.png",
        "image_r3c_gui_liss_2_1_45.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): Centered sym. 2:1 degenerate open parabola V (f_sag = 0.50 Hz, f_fro = 0.25 Hz, phi_fro = 45 deg), with Start front. automatically synchronized to 2.83 deg",
        "Delphi GUI 2:1 open parabola at 45 deg",
        6.20,
        3.45,
        True,
        True,  # paired with R.18
    ),
    (
        "Figure R.18",
        "fig2_r2c_gui_liss_3_2_0.png",
        "image_r3c_gui_liss_3_2_0.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): Centered sym. 3:2 closed harmonic knot (f_sag = 0.375 Hz, f_fro = 0.25 Hz, phi_fro = 0 deg, Start front. = 0 deg) completing one exact closed cycle inside the 8 s window",
        "Delphi GUI 3:2 closed knot at 0 deg",
        6.20,
        3.45,
        True,
        False,
    ),
    (
        "Figure R.19",
        "fig2_r2c_gui_liss_4_1_90.png",
        "image_r3c_gui_liss_4_1_90.png",
        "Authentic Delphi 13 CE capture (Project1.exe, Tab 4): Centered sym. 4:1 four-lobe Lissajous figure from the 4-frequency sweep (f_sag = 1.00 Hz, f_fro = 0.25 Hz, phi_fro = 90 deg), showing clear high-frequency sagittal PID phase lag",
        "Delphi GUI 4:1 four-lobe figure at 90 deg",
        6.20,
        3.45,
        True,
        True,  # paired with R.20
    ),
    (
        "Figure R.20",
        "fig2_r2c_gui_3d_neg4.png",
        "image_r3c_gui_3d_neg4.png",
        "Authentic Delphi 13 CE OpenGL 1.1 close-up at -4.0 deg frontal abduction (target -3.98 deg, realized -3.74 deg, Yaw 8 deg, Pitch 4 deg, Distance 180 cm): (a) opaque trunk and (b) see-through trunk confirming zero interpenetration for the trimmed medial elbow pin, forearm, and fingers ahead of StopDeg = -4.5 deg",
        "Delphi GUI 3D clearance at -4.0 deg abduction",
        6.20,
        3.45,
        True,
        False,
    ),
]


def set_listing(tbl, frag):
    cell_p = tbl.find(".//" + q(W, "p"))
    gen = frag[0]
    if gen.tag != q(W, "p"):
        fail("generated listing is not a paragraph")
    for c in list(cell_p):
        if c.tag != q(W, "pPr"):
            cell_p.remove(c)
    for c in gen:
        if c.tag != q(W, "pPr"):
            cell_p.append(copy.deepcopy(c))


def find_listing(body, routine):
    hits = [
        c
        for c in body
        if c.tag == q(W, "tbl")
        and re.match(
            r"\s*\d+\s+(?:function|procedure|constructor|destructor)\s+"
            + re.escape(routine)
            + r"\b",
            wtext(c.find(q(W, "tr"))),
            re.IGNORECASE,
        )
    ]
    if len(hits) != 1:
        fail(f"listing {routine!r} found {len(hits)} times in master DOCX")
    return hits[0]


def append_rows_to_table_r1(tbl_r1, new_rows_data):
    for row_vals in new_rows_data:
        for val in row_vals:
            check_no_dashes(val, "Table R.1 row")
        r1_rows = tbl_r1.findall(q(W, "tr"))
        prev_last = r1_rows[-1]
        new_row = copy.deepcopy(prev_last)
        for tc in prev_last.findall(q(W, "tc")):
            tcPr = tc.find(q(W, "tcPr"))
            if tcPr is not None:
                bdr = tcPr.find(q(W, "tcBorders"))
                if bdr is not None:
                    bot = bdr.find(q(W, "bottom"))
                    if bot is not None:
                        bot.set(q(W, "sz"), "4")
                        bot.set(q(W, "color"), "D0D0D0")
        for tc, txt in zip(new_row.findall(q(W, "tc")), row_vals):
            p = tc.find(q(W, "p"))
            for child in list(p):
                if child.tag != q(W, "pPr"):
                    p.remove(child)
            r_el = xml_el(
                f'<w:r {NSMAP_ATTRS}><w:rPr>'
                f'<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
                f'<w:color w:val="000000"/>'
                f'<w:sz w:val="22"/><w:szCs w:val="22"/>'
                f'</w:rPr><w:t xml:space="preserve">{esc(txt)}</w:t></w:r>'
            )
            p.append(r_el)
        prev_last.addnext(new_row)


def apply_patch(in_docx, frag_docx, out_docx):
    work = os.path.join(SRC_DIR, "rev3c_unpacked")
    if os.path.isdir(work):
        shutil.rmtree(work)
    with zipfile.ZipFile(in_docx) as z:
        z.extractall(work)

    frags = load_fragments(frag_docx)
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    doc_path = os.path.join(work, "word", "document.xml")
    tree = etree.parse(doc_path, parser)
    root = tree.getroot()
    body = root.find(q(W, "body"))

    if any(c.tag == q(W, "p") and "R.2 Centered Symmetric Frontal Mode" in wtext(c) for c in body):
        fail("DOCX already contains Section R.2; run on clean pre-rev3c DOCX")

    # 1. Regenerate all 39 existing Section 2.2 code listings to current .pas line numbers
    for key in ALL_LISTINGS:
        if key not in frags or not frags[key]:
            fail(f"missing fragment for listing {key!r}")
        tbl = find_listing(body, key)
        set_listing(tbl, frags[key])
    print(f"Updated all {len(ALL_LISTINGS)} Section 2.2 code listings to exact current line numbers.")

    # 2. Append ISS-178 and ISS-179 rows to Table R.1
    cap_r1 = next(
        (c for c in body if c.tag == q(W, "p") and wtext(c).strip().startswith("Table R.1 ")),
        None,
    )
    if cap_r1 is None:
        fail("Caption 'Table R.1 ' not found")
    tbl_r1 = cap_r1.getnext()
    while tbl_r1 is not None and tbl_r1.tag != q(W, "tbl"):
        tbl_r1 = tbl_r1.getnext()
    if tbl_r1 is None:
        fail("Table R.1 not found")
    append_rows_to_table_r1(tbl_r1, REV_ROWS_R2C)

    # 3. Locate anchor immediately after Figure R.11 caption
    anchor = next(
        (c for c in body if c.tag == q(W, "p") and wtext(c).strip().startswith("Figure R.11 ")),
        None,
    )
    if anchor is None:
        fail("Caption 'Figure R.11 ' not found")

    # 4. Register 9 new PNGs in word/media and word/_rels/document.xml.rels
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
        for e in root.iter(q(WP, "docPr"))
        if (e.get("id") or "").isdigit()
    }
    used_pic_ids = {
        int(e.get("id"))
        for e in root.iter(q(PIC, "cNvPr"))
        if (e.get("id") or "").isdigit()
    }
    next_id = max([96000] + list(used_ids) + list(used_pic_ids)) + 1

    added_zip = []
    fig_map = {}
    for label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, bdr, new_pg in R2_FIGURES:
        src_p = os.path.join(FIG_DIR, src_fn)
        if not os.path.isfile(src_p):
            fail(f"missing figure: {src_p}")
        dst_p = os.path.join(work, "word", "media", dst_fn)
        shutil.copyfile(src_p, dst_p)
        added_zip.append(f"word/media/{dst_fn}")
        max_rid += 1
        rid = f"rId{max_rid}"
        rel = etree.SubElement(rels_root, f"{{{rel_ns}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{dst_fn}")
        fig_map[src_fn] = (rid, src_p)
    rels_tree.write(rels_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    # Ensure png default exists in [Content_Types].xml
    ct_path = os.path.join(work, "[Content_Types].xml")
    ct_tree = etree.parse(ct_path, parser)
    ct_root = ct_tree.getroot()
    if not any((e.get("Extension") or "").lower() == "png" for e in ct_root if e.tag.endswith("Default")):
        ct_ns = ct_root.tag.split("}")[0][1:]
        d_el = etree.SubElement(ct_root, f"{{{ct_ns}}}Default")
        d_el.set("Extension", "png")
        d_el.set("ContentType", "image/png")
        ct_tree.write(ct_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    # 5. Build Section R.2 elements
    elems = []
    elems.append(
        make_para(
            "Heading2",
            make_run_xml(
                "R.2 Centered Symmetric Frontal Mode, 3D Geometry Calibration, and Lissajous Trials (Round 2c)",
                sz_halfpt=26,
                bold=True,
            ),
            extra_ppr='<w:pageBreakBefore/><w:keepNext/><w:spacing w:before="0" w:after="120"/>',
        )
    )
    for para_txt in R2_PARAGRAPHS:
        elems.append(make_body_para(para_txt))

    # Table R.3 (11 pt TNR, exact widths sum = 9016)
    elems.append(
        make_caption(
            "Table R.3",
            "Quantitative summary of Round-2c Lissajous trials (A_sag = 30 deg; Centered sym. A_fro = 4 deg, StopDeg = -4.5 deg; Shifted 1-cos A_fro = 10 deg, StopDeg = 0 deg)",
            keep_next=True,
            space_before=80,
            space_after=60,
        )
    )
    t3_headers = [
        "Trial Group",
        "Ratio",
        "f_sag / f_fro (Hz)",
        "Phase (deg)",
        "RMSE sag / fro (deg)",
        "max |tau| sag / fro (N m)",
        "Stop hits",
    ]
    t3_widths = [1550, 740, 1460, 960, 1780, 1746, 780]  # sum = 9016
    t3_rows = load_table_r3_rows()
    elems.append(make_data_table(t3_headers, t3_rows, t3_widths, sz_halfpt=22, left_cols=(0,)))

    # Figures R.12 to R.20
    for label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, bdr, new_pg in R2_FIGURES:
        rid, src_p = fig_map[src_fn]
        if new_pg:
            elems.append(xml_el(f'<w:p {NSMAP_ATTRS}><w:r><w:br w:type="page"/></w:r></w:p>'))
        else:
            elems.append(make_spacer(before=30, after=60, sz=8))
        elems.append(
            make_image_para(
                rid,
                next_id,
                next_id + 1,
                src_p,
                f"{label}: {short_desc}",
                max_w_in=mw,
                max_h_in=mh,
                border=bdr,
            )
        )
        next_id += 2
        elems.append(make_caption(label, cap_txt, keep_next=False, space_before=40, space_after=60))

    cur = anchor
    for el in elems:
        cur.addnext(el)
        cur = el

    # Final forbidden-dash sweep across newly added text
    full_txt = "".join(wtext(el) for el in elems)
    check_no_dashes(full_txt, "Section R.2 XML")

    tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

    if os.path.exists(out_docx):
        os.remove(out_docx)
    with zipfile.ZipFile(in_docx) as zsrc, zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as zout:
        written = set()
        for item in zsrc.infolist():
            if item.is_dir():
                continue
            fp = os.path.join(work, item.filename)
            with open(fp, "rb") as fh:
                zout.writestr(item, fh.read())
            written.add(item.filename)
        for rel_name in added_zip:
            if rel_name not in written:
                fp = os.path.join(work, rel_name)
                with open(fp, "rb") as fh:
                    zout.writestr(rel_name, fh.read())

    shutil.rmtree(work)
    print(
        f"OK: updated {len(ALL_LISTINGS)} listings, appended ISS-178/179 to Table R.1, "
        f"appended Section R.2 (Table R.3 [{len(t3_rows)} rows] + Figures R.12..R.20) -> {out_docx}"
    )


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--gen-md":
        generate_md(sys.argv[2])
    elif len(sys.argv) == 5 and sys.argv[1] == "--apply":
        apply_patch(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print("Usage:")
        print("  rev3c_patch.py --gen-md <listings.md>")
        print("  rev3c_patch.py --apply <in.docx> <listings.docx> <out.docx>")
        sys.exit(2)


if __name__ == "__main__":
    main()

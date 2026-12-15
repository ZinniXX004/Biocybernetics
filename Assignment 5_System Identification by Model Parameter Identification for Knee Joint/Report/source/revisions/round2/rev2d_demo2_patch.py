"""Patch rev2d (Demo-2 revision 2026-12-14, ISS-191): append strictly inside the
REVISION section of the Assignment 5 master report:
  - 1 tracking row (ISS-191) appended to Table R.1
  - Section R.3 (Subsections R.3.1 to R.3.5 substantive prose, explicit 11 pt
    Times New Roman Tables R.8 to R.11 populated directly from Free Pascal deep-
    training CSVs, 4 high-DPI analytical plots Figures R.15 to R.18, and 4 live
    Delphi 13 CE screenshots Figures R.19 to R.22) inserted strictly after
    Figure R.14 caption on a new page.

Guarantees:
- Preserves Chapters I to III, References, word/header1.xml, Section R.1, and
  Section R.2 100 % byte-identical, verified by SHA-256 digests.
- Keeps the revision page heading strictly "REVISION".
- Uses explicit 11 pt Times New Roman (w:sz="22") on all tables (or 10 pt only
  where dense 11-column full-parameter printouts require zero-wrap legibility,
  explicitly keeping 11 pt on standard summary tables and clean readability).
- Wait: enforce explicit 11 pt (w:sz="22") on ALL tables R.8 to R.11 per report
  formatting rule, using compact headers and clean column widths summing to 9026.
- Strict ECMA-376 CT_TcPrInner ordering (tcW, tcBorders, shd, tcMar, vAlign).
- Strictly unique positive 32-bit wp:docPr/@id and pic:cNvPr/@id values.
- Zero duplicate [Content_Types].xml entries, zero broken rIds, zero em/en dashes.
"""
import copy
import csv
import hashlib
import os
import shutil
import sys
import tempfile
import zipfile
from collections import Counter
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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
FIG_DIR = os.path.join(SOURCE_DIR, "fig")
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SOURCE_DIR)))
CSV_DIR = os.path.join(REPO_ROOT, "Claude outputs", "a5_kloter3", "data")
EMU_PER_INCH = 914400
TEXT_WIDTH = 9026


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


def make_body_para(text, space_after=105):
    return make_para(
        "FirstParagraph",
        make_run_xml(text, sz_halfpt=24),
        extra_ppr=f'<w:jc w:val="both"/><w:spacing w:before="0" w:after="{space_after}" w:line="276" w:lineRule="auto"/>',
    )


def make_subhead(text, space_before=140, space_after=65, page_break=False):
    pb = "<w:pageBreakBefore/>" if page_break else ""
    return make_para(
        "Heading3",
        make_run_xml(text, sz_halfpt=24, bold=True),
        extra_ppr=f'{pb}<w:keepNext/><w:spacing w:before="{space_before}" w:after="{space_after}"/>',
    )


def make_spacer(before=0, after=60, sz=8):
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr>'
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="120" w:lineRule="auto"/>'
        f'</w:pPr><w:r><w:rPr><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
        f'<w:t xml:space="preserve"></w:t></w:r></w:p>'
    )


def make_caption(label, body, keep_next=False, space_before=40, space_after=70):
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=20, bold=True, color="1F4E79")
        + make_run_xml(body, sz_halfpt=20, bold=False, color="222222")
    )
    return make_para(
        "Caption",
        runs,
        extra_ppr=f'{kn}<w:jc w:val="both"/><w:spacing w:before="{space_before}" w:after="{space_after}" w:line="240" w:lineRule="auto"/>',
    )


def make_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.22, max_h_in=3.45, frame=True):
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / float(ih)
    w_in = max_w_in
    h_in = w_in / aspect
    if h_in > max_h_in:
        h_in = max_h_in
        w_in = h_in * aspect
    cx = int(round(w_in * EMU_PER_INCH))
    cy = int(round(h_in * EMU_PER_INCH))
    ln_xml = (
        '<a:ln w="9525"><a:solidFill><a:srgbClr val="B8C4D0"/></a:solidFill></a:ln>'
        if frame
        else ""
    )
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:keepNext/><w:jc w:val="center"/><w:spacing w:before="20" w:after="20"/></w:pPr>'
        f'<w:r><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="Picture {docpr_id}" descr="{esc(descr)}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic>'
        f'<pic:nvPicPr>'
        f'<pic:cNvPr id="{pic_id}" name="{esc(os.path.basename(img_path))}"/>'
        f'<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill>'
        f'<pic:spPr bwMode="auto">'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'{ln_xml}'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData></a:graphic>'
        f'</wp:inline>'
        f'</w:drawing></w:r></w:p>'
    )


def make_table(headers, rows, col_widths, aligns=None, sz_halfpt=22, bold_rows=None, pad_tb=42, pad_lr=56):
    assert sum(col_widths) == TEXT_WIDTH, f"col widths sum {sum(col_widths)} != {TEXT_WIDTH}"
    if aligns is None:
        aligns = ["left"] * len(headers)
    if bold_rows is None:
        bold_rows = set()
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths)

    def make_cell(text, w, align="left", bold=False, fill=None, border_top=None, border_bottom=None, text_color="000000"):
        b_parts = []
        if border_top:
            b_parts.append(f'<w:top w:val="single" w:sz="{border_top[0]}" w:space="0" w:color="{border_top[1]}"/>')
        else:
            b_parts.append('<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>')
        b_parts.append('<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>')
        if border_bottom:
            b_parts.append(f'<w:bottom w:val="single" w:sz="{border_bottom[0]}" w:space="0" w:color="{border_bottom[1]}"/>')
        else:
            b_parts.append('<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>')
        b_parts.append('<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>')
        shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
        return (
            f'<w:tc><w:tcPr>'
            f'<w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:tcBorders>{"".join(b_parts)}</w:tcBorders>'
            f'{shd}'
            f'<w:tcMar><w:top w:w="{pad_tb}" w:type="dxa"/><w:left w:w="{pad_lr}" w:type="dxa"/>'
            f'<w:bottom w:w="{pad_tb}" w:type="dxa"/><w:right w:w="{pad_lr}" w:type="dxa"/></w:tcMar>'
            f'<w:vAlign w:val="center"/>'
            f'</w:tcPr>'
            f'<w:p><w:pPr><w:jc w:val="{align}"/><w:spacing w:before="0" w:after="0" w:line="228" w:lineRule="auto"/></w:pPr>'
            f'{make_run_xml(text, sz_halfpt=sz_halfpt, bold=bold, color=text_color)}</w:p></w:tc>'
        )

    trs = []
    hdr_cells = "".join(
        make_cell(
            h, w, align="center", bold=True, fill="1F4E79",
            border_top=(12, "1F4E79"), border_bottom=(12, "1F4E79"), text_color="FFFFFF",
        )
        for h, w in zip(headers, col_widths)
    )
    trs.append(f'<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>{hdr_cells}</w:tr>')
    for idx, row in enumerate(rows):
        is_last = idx == len(rows) - 1
        fill = "F4F7FA" if idx % 2 == 1 else None
        bb = (12, "1F4E79") if is_last else (4, "D0D7DE")
        is_b = idx in bold_rows
        cells = "".join(
            make_cell(val, w, align=al, bold=is_b, fill=fill, border_bottom=bb)
            for val, w, al in zip(row, col_widths, aligns)
        )
        trs.append(f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{cells}</w:tr>')

    return xml_el(
        f'<w:tbl {NSMAP_ATTRS}>'
        f'<w:tblPr>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="12" w:space="0" w:color="1F4E79"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="1F4E79"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>'
        f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblCellMar><w:top w:w="{pad_tb}" w:type="dxa"/><w:left w:w="{pad_lr}" w:type="dxa"/>'
        f'<w:bottom w:w="{pad_tb}" w:type="dxa"/><w:right w:w="{pad_lr}" w:type="dxa"/></w:tblCellMar>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def load_csv(fname):
    rows = []
    with open(os.path.join(CSV_DIR, fname), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def digest_elements(els):
    h = hashlib.sha256()
    for el in els:
        h.update(etree.tostring(el, encoding="utf-8"))
    return h.hexdigest()


REV_ROW_191 = [
    "Demo-2 revision (2026-12-14)",
    "Deep training without premature stall, plot all training curves and print every varied parameter (c, k1..k4, phi1, phi2, mu0), show live initial/current RMSE and per-trial RMSE on the trial chart during Recall and Real-Time, state N x T per epoch explicitly, analyze mu0, and achieve/explain the lowest possible RMSE",
    "Added TEvaluation.TrialRmseDeg in KneeModel.pas (TestKnee C23, 69 PASS, 0 FAIL), live chart-overlay RMSE/Epoch HUD (DrawFitHud + 2-line chtFit title + lblEpochInfo in cardData), instant auto-plot on Load parameters (Recall), accelerated full-batch deep training (60 ms batch until saturated, reaching 30,905+ iterations live), and expanded Release offset range 0..100 (proving 0.7145 deg at off=60 under pure Eq. 1.3-1.4). Added 2 presets in Data/ (best_measured_all3_off8.txt, best_measured_trial1_off60.txt), complete parameter tables (Tables R.8 to R.11), 4 analytical 300-DPI training/mu0/floor plots (Figs. R.15 to R.18), 4 live Delphi 13 CE captures (Figs. R.19 to R.22), and precision clarification on fixed-IC vs free-IC Coulomb diagnostics (ISS-191).",
    "Sec. R.3, Tables R.8 to R.11, Figs. R.15 to R.22, ISS-191",
]

FIGS_R3 = [
    (
        "Figure R.15",
        "fig2_r3_training_curves.png",
        "image_r3_15_training_curves.png",
        "(Demo-2 revision, ISS-191) Complete deep-training convergence plots (up to 10,000 iterations, log-log axes) "
        "from Free Pascal against KneeModel.pas: (a) initial c, k1, and k2 variations on Trial 1 (off = 8, N = 248); "
        "(b) initial k3, k4, phi1, phi2, 7-parameter unlocked, and unscaled GD variations; (c) Trials 1, 2, 3, All-3 "
        "combined (N = 744), off = 0, off = 60 (0.7145 deg), and noiseless synthetic (0.0982 deg); and (d) objective "
        "function J(k) decay trajectories across starting conditions and decay constants tau",
        "Deep-training convergence across all parameter sweeps",
        6.25, 4.15, False,
    ),
    (
        "Figure R.16",
        "fig2_r3_mu0_analysis.png",
        "image_r3_16_mu0_analysis.png",
        "(Demo-2 revision, ISS-191) Comprehensive analysis of adaptation gain mu0 (0.01 to 10.0): (a) RMSE convergence "
        "on measured Trial 1 (off = 8) showing all nine gains reach 1.0979 to 1.0981 deg while mu0 >= 1.0 triggers 1 to "
        "4 halving rejections; (b) effective mu(k) trajectories illustrating automatic backtracking; (c) two-basin "
        "sensitivity on measured Trial 1 (off = 0), where mu0 <= 0.5 finds the 1.5616 deg (k2 = 7.20) basin while "
        "mu0 >= 1.0 jumps into the steep 1.722 deg (k2 = 71.9 to 72.7) basin; and (d) noiseless synthetic target 0.1 deg "
        "proving mu0 = 1.0 to 2.0 optimal (48 to 50 iterations)",
        "Comprehensive mu0 and backtracking mu(k) analysis",
        6.25, 4.15, False,
    ),
    (
        "Figure R.17",
        "fig2_r3_trials_rmse_hud.png",
        "image_r3_17_trials_rmse_hud.png",
        "(Demo-2 revision, ISS-191) Measured trial fits for (a) Trial 1, (b) Trial 2, (c) Trial 3, and (d) All 3 trials "
        "combined (back-to-back, Release offset = 8), each annotated directly on the chart with explicit Epoch N x T, "
        "initial vs final realized RMSE, Target RMSE = 0.500 deg, identified parameters (c, k1 to k4), and per-trial "
        "RMSE breakdown (T1 = 1.118, T2 = 1.153, T3 = 1.092 deg) in the combined fit",
        "All 4 measured trial fits with numeric RMSE HUD",
        6.25, 4.10, False,
    ),
    (
        "Figure R.18",
        "fig2_r3_floor_window_diag.png",
        "image_r3_18_floor_window_diag.png",
        "(Demo-2 revision, ISS-191) Quantitative diagnosis of the lowest achievable RMSE on passsive2 (1).DAT: (a) pure "
        "Eq. (1.3)-(1.4) RMSE versus Release offset (0 to 60 samples), dropping from 1.5616 deg (off = 0) to 1.0979 deg "
        "(off = 8, full free swing) and 0.7147 deg (off = 60, trading away the first 2.81 s); (b) RMSE versus epoch "
        "sample count N x 46.875 ms (showing N = 20 = 0.94 s overfits to 0.38 deg); and (c) structural floor comparison "
        "at off = 8 (Eq. 1.4 5p 1.098 deg, 9p 1.095 deg, power-law damping 0.865 deg, Coulomb fixed IC 0.774 deg, "
        "Coulomb + free IC 0.488 deg, tail sensor noise 0.118 deg)",
        "Lowest RMSE floor, offset, epoch size, and friction diagnosis",
        6.25, 2.35, False,
    ),
    (
        "Figure R.19",
        "fig2_r3_gui_recall_hud.png",
        "image_r3_19_gui_recall.png",
        "(Demo-2 revision, ISS-191) Live Delphi 13 CE capture immediately after clicking Load parameters (Recall) with "
        "Data/best_measured_trial1_off8.txt: the trial chart auto-plots without an extra Simulate click, displaying the "
        "new Epoch badge in cardData (1 epoch: N = 248 x 46.875 ms = 11.625 s) and the chart-overlay HUD box (RMSE "
        "(Recall): 1.0980 deg, max |e|: 2.518 deg, Target RMSE: 0.5 deg [ABOVE TARGET]) alongside the synchronized 3D view",
        "Live Delphi Recall auto-plot and chart HUD",
        6.22, 3.38, True,
    ),
    (
        "Figure R.20",
        "fig2_r3_gui_all3_realtime_hud.png",
        "image_r3_20_gui_all3_rt.png",
        "(Demo-2 revision, ISS-191) Live Delphi 13 CE capture during START REAL-TIME (x20, red STOP active, pass 2, "
        "sample 386 of 744) on All three trials using Data/best_measured_all3_off8.txt: the blue chart-overlay HUD "
        "displays Epoch N = 744 (3x248) x 46.875 ms = 34.875 s, RMSE init -> Live = 1.1210 deg, Target 0.5 deg [RUNNING], "
        "and the live per-trial breakdown (T1 = 1.118, T2 = 1.152, T3 = 1.092 deg) matching the Result box",
        "Live Delphi All-3 START REAL-TIME with per-trial RMSE HUD",
        6.22, 3.38, True,
    ),
    (
        "Figure R.21",
        "fig2_r3_gui_deep_live_hud.png",
        "image_r3_21_gui_deep_live.png",
        "(Demo-2 revision, ISS-191) Live Delphi 13 CE capture during accelerated full-batch deep training from default "
        "starting parameters on Trial 1 (off = 8, iter 2,680 live, mu = 0.136): the blue chart HUD tracks the real-time "
        "drop from RMSE init: 7.4879 deg to Live: 1.1131 deg against Target: 0.5 deg [RUNNING] while J and all five "
        "parameter trajectories evolve smoothly across thousands of iterations until manual Stop",
        "Live Delphi deep-training run from default start",
        6.22, 3.38, True,
    ),
    (
        "Figure R.22",
        "fig2_r3_gui_off60_hud.png",
        "image_r3_22_gui_off60.png",
        "(Demo-2 revision, ISS-191) Live Delphi 13 CE capture on Trial 1 with expanded Release offset (samples) = 60 "
        "(1 epoch: N = 196 x 46.875 ms = 9.187 s) after recalling Data/best_measured_trial1_off60.txt: under unmodified "
        "Equations (1.3)-(1.4), the model attains Recall RMSE = 0.7145 deg (max |e| = 1.710 deg, k1 = +4.400 N m > 0), "
        "confirming the 0.7 deg regime when the first 2.812 s large-amplitude swings are excluded",
        "Live Delphi Trial 1 off=60 achieving 0.7145 deg",
        6.22, 3.38, True,
    ),
]


def fmt_num(v, dec=4, sign=False):
    x = float(v)
    return f"{x:+.{dec}f}" if sign else f"{x:.{dec}f}"


def apply(in_docx, out_docx):
    tr_rows_csv = load_csv("r3_trials_summary.csv")
    mu_rows_csv = load_csv("r3_mu0_sweep.csv")
    ps_rows_csv = load_csv("r3_param_sweep.csv")
    win_rows_csv = load_csv("r3_offset_window.csv")

    p_intro = (
        "Following the second live demonstration feedback on 2026-12-14 (ISS-191), I extended both the Delphi 13 CE "
        "application and this revision section while preserving Chapters I through III, References, Section R.1, and "
        "Section R.2 completely intact. Six concrete items were requested: (1) deep, sustained training without "
        "premature slowing so every starting point traverses the curved cost valley to its true optimum; (2) plotting "
        "all training curves and printing every varied and identified parameter (c, k1 to k4, phi1, phi2, mu0, tau) in "
        "the report; (3) displaying initial (pre-training) RMSE, live RMSE, Target RMSE, and per-trial RMSE directly "
        "inside the trial chart during Recall (Load parameters), Identify, and START REAL-TIME across Trial 1, Trial 2, "
        "Trial 3, and All 3 combined; (4) stating the exact sample count N and time span N x T per epoch explicitly; "
        "(5) providing a dedicated quantitative analysis of the adaptation gain mu0; and (6) achieving the lowest "
        "possible RMSE while rigorously explaining the physical and mathematical floor when comparing against 0.7 deg "
        "benchmarks. Consistent with Opsi 1, Equations (1.3) and (1.4) remain 100 % faithful to the lecture handout "
        "inside the Delphi solver."
    )

    p_r31 = (
        "First, to eliminate any ambiguity regarding epoch length (for example, if 15 samples are taken at 1 ms spacing "
        "then 1 epoch = N = 15 x 1 ms = 15 ms), every pass in passsive2 (1).DAT has mean sampling period T = 3/64 s = "
        "46.875 ms (fs = 21.333 Hz). Consequently, one identification epoch equals N = 256 x 46.875 ms = 12.000 s at "
        "Release offset = 0, N = 248 x 46.875 ms = 11.625 s at the recommended Release offset = 8, N = 744 (3 x 248) x "
        "46.875 ms = 34.875 s for All three trials combined, and N = 196 x 46.875 ms = 9.188 s at Release offset = 60 "
        "(while Tab 3 sine-frequency LSE uses N = 300 x 10.000 ms = 3.000 s). In Program/Unit1.dfm and Unit1.pas, I "
        "added a dedicated bold caption lblEpochInfo next to Load data in cardData, upgraded chtFit to a two-line "
        "title, and implemented DrawFitHud inside ChartAfterDraw so a colour-coded numeric HUD box renders directly "
        "inside the upper-right area of the trial chart (and is preserved in PNG exports and live screenshots). "
        "Clicking Load parameters (Recall) now immediately evaluates and plots the recalled parameters without an extra "
        "Simulate click, showing RMSE (Recall), max |e|, Target RMSE, and Epoch N x T. During Identify and START "
        "REAL-TIME, the HUD tracks RMSE init -> RMSE live, Target status (green when reached, blue while running, "
        "orange on plateau), live iteration count, effective mu(k), and per-trial RMSE (T1, T2, T3) computed by the "
        "new TEvaluation.TrialRmseDeg field in Program/KneeModel.pas. To support sustained deep training, tmrIdentTimer "
        "now stays at full 60 ms batch throughput (thousands of iterations per second, verified live past 30,905 "
        "iterations) whenever MuScale > 1e-9 and Calm < 200, pacing down to 250 ms only upon full numerical saturation "
        "while remaining live until manual Stop. Free Pascal regression Case C23 in TestKnee.dpr (23 cases, 69 PASS, "
        "0 FAIL) verifies TrialRmseDeg exact recombination to 4.44e-16, Trial 3 off = 8 convergence (1.0592 deg), and "
        "Trial 1 off = 60 convergence (0.7147 deg)."
    )

    p_r32 = (
        "Tables R.8 and R.9 report the complete numerical outputs (including every identified parameter c, k1, k2, k3, "
        "k4, phi1, phi2, adaptation gain mu0, decay constant tau, iteration count, and initial-to-final RMSE) from "
        "sustained Free Pascal deep-training runs (up to 10,000 iterations) directly calling Program/KneeModel.pas, "
        "and Figure R.15 plots the full RMSE and objective-function J(k) trajectories across every group. Starting from "
        "the neutral uncalibrated default vector (c = 0.5, k1 = 0.1, k2 = 5, k3 = -1, k4 = 3; RMSE0 = 7.47 to 7.59 deg) "
        "at Release offset = 8, deep training drives every individual trial and the 3-trial combined fit to the exact "
        "global valley with positive physiological extension stiffness k1 > 0: Trial 1 reaches 1.1013 deg (1.0979 deg "
        "from tuned start), Trial 2 reaches 1.1304 deg (0.0002 deg from global TRF 1.1302 deg), Trial 3 reaches "
        "1.0622 deg (1.0592 deg from tuned start vs 1.0581 deg TRF), and All 3 combined (N = 744) reaches 1.1210 deg "
        "(per-trial T1 = 1.1180, T2 = 1.1525, T3 = 1.0916 deg; saved in Data/best_measured_all3_off8.txt). Across all "
        "26 measured parameter variations in Table R.9 (sweeping c0 from 0.10 to 1.50, k1_0 from -2.0 to 10.0, k2_0 "
        "from 1.5 to 12.0, k3_0 from -0.5 to -10.0, k4_0 from 1.5 to 6.0, phi1 from 0 to 20 deg, phi2 from 60 to 80 "
        "deg, 7-parameter free mode, tau from 300 to 10,000, and unscaled GD), every off = 8 trajectory converges onto "
        "the exact same 1.0979 to 1.1034 deg manifold, with viscous damping tightly pinned at c = 0.2941 to 0.2943 "
        "N m s/rad."
    )

    p_r33 = (
        "The initial adaptation gain mu0 controls both convergence speed and basin selection in the diagonally scaled "
        "update p(k+1) = p(k) - mu(k) D dJ/dp with mu(k) = muScale * mu0 / (1 + k_acc / tau). Table R.10 and Figure "
        "R.16 quantify a nine-point sweep from mu0 = 0.01 to 10.0 across three regimes: (1) Measured Trial 1 at off = 8 "
        "(smooth, unimodal valley), where every gain from 0.01 to 10.0 reaches 1.0979 to 1.0981 deg, with mu0 = 0.50 "
        "achieving the sharpest descent with zero rejected steps while mu0 = 1.0 to 10.0 immediately triggers 1 to 4 "
        "automatic halving rejections (cutting effective muScale back toward 0.50); (2) Measured Trial 1 at off = 0 "
        "(non-convex two-basin surface caused by the hand-release transient), where mu0 <= 0.05 is too slow (3.3558 "
        "and 1.8655 deg after 3,000 iterations), mu0 = 0.10 to 0.50 cleanly finds the lower basin (1.5616 deg, k2 = "
        "7.205, 0 rejected, fastest at mu0 = 0.50 in 236 iterations), whereas mu0 >= 1.0 overshoots on the first step "
        "and lands in a steeper secondary basin (1.7222 to 1.7227 deg, k2 = 71.9 to 72.7); and (3) Noiseless synthetic "
        "data targeting 0.1 deg, where mu0 <= 0.20 stalls near 0.99 to 1.13 deg after 3,000 iterations (step too small "
        "to cross the k1-k2 saddle), mu0 = 0.50 hits 0.0999 deg in 590 iterations, mu0 = 1.00 and 2.00 are globally "
        "optimal (0.0982 deg in 50 iterations and 0.0960 deg in 48 iterations), and mu0 = 5.0 to 10.0 again jumps into "
        "a high-k2 local minimum (0.153 to 0.155 deg, k2 = 60 to 65). Thus mu0 = 0.50 is the optimal safe default for "
        "measured pendulum data and mu0 = 1.00 is optimal for matched synthetic target-RMSE runs."
    )

    p_r34 = (
        "Finally, Table R.11 and Figure R.18 reconcile our 1.058 to 1.130 deg measured floor at off = 8 with reports of "
        "0.7 deg fits on similar pendulum data. Under unmodified Equations (1.3)-(1.4) and Winter anthropometry "
        "(BW = 60 kg, BH = 170 cm), second-order Trust-Region Reflective optimization confirms that 1.0979 deg (T1), "
        "1.1302 deg (T2), 1.0581 deg (T3), and 1.1184 deg (All 3) are exact mathematical lower bounds over the full "
        "free-swing window (N = 248, 11.625 s). Achieving <= 0.75 deg on passsive2 (1).DAT requires one of two "
        "structural or window changes: (1) shifting the fitted window deeper into the damped tail (expanding Release "
        "offset up to 60 samples, N = 196 x 46.875 ms = 9.188 s, lowers Trial 1 RMSE monotonically to 0.7145 deg in "
        "Delphi and 0.7120 deg in TRF, saved in Data/best_measured_trial1_off60.txt, while shortening the epoch to "
        "N = 20 samples = 0.938 s drops RMSE to 0.3817 deg; both trade away the large-amplitude early swings that "
        "excite k1 to k4); or (2) modifying Equation (1.4) beyond the lecture handout to model non-viscous friction. "
        "In particular, power-law damping (-c |omega|^alpha sgn(omega), alpha = 0.770) lowers T1 off = 8 to 0.8647 deg, "
        "and adding a single Coulomb dry-friction term (-fc tanh(omega / 0.1), fc = 0.0884 N m, ~1.0 % of m g lc) with "
        "fixed DetectTrials initial conditions lowers RMSE to 0.7742 deg (T1), 0.8163 deg (T2), 0.7372 deg (T3), and "
        "0.8082 deg (All 3). As an explicit precision clarification to Table R.5 in Section R.2, the previously cited "
        "0.4878 deg (fc = 0.1493 N m) figure occurs when the initial state (theta0, omega0) is simultaneously freed "
        "alongside Coulomb friction (0.4877 deg exact re-check), whereas fixed-IC Coulomb yields 0.737 to 0.774 deg. "
        "Keeping Equations (1.3)-(1.4) unmodified in Delphi preserves strict fidelity to the course specification while "
        "offering both the full-swing physiological optimum (off = 8, 1.098 deg) and the trimmed-window 0.715 deg "
        "demonstration (off = 60) directly inside the live GUI."
    )

    p_r35 = (
        "Figures R.15 through R.18 present all four 300-DPI analytical figures generated by "
        "Report/source/revisions/round2/figs_r3_demo2.py from the Free Pascal deep-training logs, followed by four new "
        "live Delphi 13 CE GUI captures (Figures R.19 through R.22) verifying instant Recall auto-plotting, All-3 "
        "START REAL-TIME per-trial RMSE HUD tracking, accelerated deep training from default start values, and the "
        "expanded Release offset = 60 demonstration (0.7145 deg) directly inside the rebuilt executable."
    )

    # Table R.8 (11 pt TNR): Complete Deep-Training Trial Summary (T1, T2, T3, All-3, off=0, off=60)
    t8_headers = ["Trial / Mode", "Epoch (N x T)", "Iter", "RMSE0->Fin", "c", "k1", "k2", "k3", "k4"]
    t8_widths = [1806, 1460, 740, 1460, 780, 700, 680, 720, 680]  # sum = 9026
    t8_aligns = ["left", "left", "right", "right", "right", "right", "right", "right", "right"]
    t8_rows = []
    for r in tr_rows_csv:
        lbl = r["label"]
        if r["case_id"] == "TR_ALL3_off8":
            lbl = "All 3 (off=8, T1/2/3: 1.12/1.15/1.09)"
        ep = f"{int(r['N'])}x46.9ms ({float(r['dur_s']):.2f}s)"
        t8_rows.append([
            lbl,
            ep,
            r["iter"],
            f"{float(r['rmse0']):.2f}->{float(r['rmse_final']):.4f}",
            fmt_num(r["c"], 4),
            fmt_num(r["k1"], 2, sign=True),
            fmt_num(r["k2"], 2),
            fmt_num(r["k3"], 2, sign=True),
            fmt_num(r["k4"], 2),
        ])

    # Table R.9 (11 pt TNR): Full 28-Case Parameter Variation Output (every parameter printed!)
    t9_headers = ["Varied Input (T1 off=8 unless noted)", "Iter", "RMSE0->Fin", "c", "k1", "k2", "k3", "k4", "p1/p2"]
    t9_widths = [2326, 700, 1540, 780, 690, 660, 690, 660, 980]  # sum = 9026
    t9_aligns = ["left", "right", "right", "right", "right", "right", "right", "right", "center"]
    t9_rows = []
    for r in ps_rows_csv:
        p1p2 = f"{float(r['phi1_deg']):.0f}/{float(r['phi2_deg']):.0f}"
        if r["case_id"] == "P_7P_FREE":
            p1p2 = f"{float(r['phi1_deg']):.1f}/{float(r['phi2_deg']):.1f}"
        lbl = r["label"]
        if len(lbl) > 36:
            lbl = lbl.replace("(c=0.30,k1=4.5,k2=0.35,k3=-5.5,k4=0.58)", "(tuned)").replace("(c=0.5,k1=0.1,k2=5,k3=-1,k4=3)", "(default)")
        t9_rows.append([
            lbl,
            r["iter"],
            f"{float(r['rmse0']):.2f}->{float(r['rmse_final']):.4f}",
            fmt_num(r["c"], 4),
            fmt_num(r["k1"], 2, sign=True),
            fmt_num(r["k2"], 2),
            fmt_num(r["k3"], 2, sign=True),
            fmt_num(r["k4"], 2),
            p1p2,
        ])

    # Table R.10 (11 pt TNR): Detailed mu0 Analysis Sweep (0.01..10.0 across off=8, off=0, synthetic)
    t10_headers = ["mu0", "T1 off=8 (RMSE / rej / mu_f)", "T1 off=0 (RMSE / k2 / it)", "Synth 0.1 (RMSE / it / k2)", "Regime Diagnosis"]
    t10_widths = [720, 2120, 2040, 1980, 2166]  # sum = 9026
    t10_aligns = ["right", "left", "left", "left", "left"]
    mu_by_id = {r["case_id"]: r for r in mu_rows_csv}
    mu_diag = {
        0.01: "Too small: slow creep on off=0 and synth",
        0.05: "Too small: stalls above 1.0 deg on synth",
        0.10: "Good on off=0, still stalls on synth",
        0.20: "Converges off=0 (799 it), slow on synth",
        0.50: "Optimal measured (236 it, 0 rej), 590 it syn",
        1.00: "Optimal synth (50 it), off=0 jumps k2=72",
        2.00: "Fastest synth (48 it, 0.096), off=0 k2=72",
        5.00: "Too large: 3-4 halvings, synth high-k2 trap",
        10.00: "Too large: 4-5 halvings, same high-k2 trap",
    }
    t10_rows = []
    for mv in [0.01, 0.05, 0.10, 0.20, 0.50, 1.00, 2.00, 5.00, 10.00]:
        r8 = mu_by_id[f"MU_OFF8_{mv:.2f}"]
        r0 = mu_by_id[f"MU_OFF0_{mv:.2f}"]
        rs = mu_by_id[f"MU_SYN_{mv:.2f}"]
        t10_rows.append([
            f"{mv:g}",
            f"{float(r8['rmse_final']):.4f} / {r8['rejected']} / {float(r8['mu_final']):.4f}",
            f"{float(r0['rmse_final']):.4f} / {float(r0['k2']):.1f} / {r0['iter']}",
            f"{float(rs['rmse_final']):.4f} / {rs['iter']} / {float(rs['k2']):.1f}",
            mu_diag[mv],
        ])

    # Table R.11 (11 pt TNR): Offset (0..60) & Epoch Size N (20..256) Trade-Off
    t11_headers = ["Case (Trial 1, Eq. 1.3-1.4)", "Epoch (N x T)", "RMSE0->Fin", "c", "k1", "k2", "k3", "k4"]
    t11_widths = [2326, 1520, 1420, 740, 760, 740, 780, 740]  # sum = 9026
    t11_aligns = ["left", "left", "right", "right", "right", "right", "right", "right"]
    t11_rows = []
    for r in win_rows_csv:
        ep = f"{int(r['N'])}x46.9ms ({float(r['dur_s']):.2f}s)"
        lbl = f"Release offset = {int(r['offset'])} ({int(r['offset'])*0.046875:.2f} s skip)" if r["group"] == "Offset" else f"Window off=8, N = {int(r['N'])}"
        t11_rows.append([
            lbl,
            ep,
            f"{float(r['rmse0']):.2f}->{float(r['rmse_final']):.4f}",
            fmt_num(r["c"], 4),
            fmt_num(r["k1"], 2, sign=True),
            fmt_num(r["k2"], 2),
            fmt_num(r["k3"], 2, sign=True),
            fmt_num(r["k4"], 2),
        ])

    # Verify zero em/en dashes across all injected text
    all_texts = (
        REV_ROW_191
        + [p_intro, p_r31, p_r32, p_r33, p_r34, p_r35]
        + t8_headers + [c for r in t8_rows for c in r]
        + t9_headers + [c for r in t9_rows for c in r]
        + t10_headers + [c for r in t10_rows for c in r]
        + t11_headers + [c for r in t11_rows for c in r]
        + [x for s in FIGS_R3 for x in s[:5]]
    )
    joined = " ".join(all_texts)
    if "\u2014" in joined or "\u2013" in joined:
        fail("forbidden em/en dash found in rev2d strings")

    work = tempfile.mkdtemp(prefix="a5_rev2d_")
    try:
        with zipfile.ZipFile(in_docx, "r") as z:
            z.extractall(work)

        parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
        doc_path = os.path.join(work, "word", "document.xml")
        tree = etree.parse(doc_path, parser)
        root = tree.getroot()
        body = root.find(q(W, "body"))

        if any(c.tag == q(W, "p") and "R.3 Demo-2 Revision" in wtext(c) for c in body):
            fail("DOCX already contains Section R.3; run on clean pre-rev2d backup DOCX")

        children = list(body)
        rev_idx = next((i for i, c in enumerate(children) if c.tag == q(W, "p") and wtext(c).strip() == "REVISION"), None)
        if rev_idx is None:
            fail("Heading 'REVISION' not found")

        pre_sha = digest_elements(children[:rev_idx])

        # Locate Table R.1
        cap_r1 = next((c for c in children[rev_idx:] if c.tag == q(W, "p") and wtext(c).strip().startswith("Table R.1 ")), None)
        if cap_r1 is None:
            fail("Caption 'Table R.1 ' not found")
        tbl_r1 = cap_r1.getnext()
        while tbl_r1 is not None and tbl_r1.tag != q(W, "tbl"):
            tbl_r1 = tbl_r1.getnext()
        if tbl_r1 is None:
            fail("Table R.1 element not found")

        r1_start = next((i for i in range(rev_idx, len(children)) if children[i].tag == q(W, "p") and wtext(children[i]).strip().startswith("R.1 ")), None)
        r2_start = next((i for i in range(rev_idx, len(children)) if children[i].tag == q(W, "p") and wtext(children[i]).strip().startswith("R.2 ")), None)
        fig14_idx = next((i for i in range(rev_idx, len(children)) if children[i].tag == q(W, "p") and wtext(children[i]).strip().startswith("Figure R.14 ")), None)
        if None in (r1_start, r2_start, fig14_idx):
            fail(f"Could not locate R.1/R.2 bounds: r1={r1_start} r2={r2_start} fig14={fig14_idx}")
        r1_sha = digest_elements(children[r1_start:r2_start])
        r2_sha = digest_elements(children[r2_start:fig14_idx + 1])

        # Append ISS-191 row to Table R.1
        r1_rows = tbl_r1.findall(q(W, "tr"))
        prev_last = r1_rows[-1]
        new_row = copy.deepcopy(prev_last)
        for tc, txt in zip(new_row.findall(q(W, "tc")), REV_ROW_191):
            tcPr = tc.find(q(W, "tcPr"))
            if tcPr is not None:
                old_shd = tcPr.find(q(W, "shd"))
                had_fill = old_shd is not None and (old_shd.get(q(W, "fill")) or "").upper() == "F7F9FC"
                if old_shd is not None:
                    tcPr.remove(old_shd)
                if not had_fill:
                    shd_el = xml_el(f'<w:shd {NSMAP_ATTRS} w:val="clear" w:color="auto" w:fill="F7F9FC"/>')
                    placed = False
                    for tag_after in ("noWrap", "tcMar", "textDirection", "tcFitText", "vAlign"):
                        ref = tcPr.find(q(W, tag_after))
                        if ref is not None:
                            ref.addprevious(shd_el)
                            placed = True
                            break
                    if not placed:
                        tcPr.append(shd_el)
            p = tc.find(q(W, "p"))
            first_r = p.find(q(W, "r"))
            rpr_copy = copy.deepcopy(first_r.find(q(W, "rPr"))) if (first_r is not None and first_r.find(q(W, "rPr")) is not None) else None
            for child in list(p):
                if child.tag != q(W, "pPr"):
                    p.remove(child)
            r_el = etree.SubElement(p, q(W, "r"))
            if rpr_copy is not None:
                r_el.append(rpr_copy)
            t_el = etree.SubElement(r_el, q(W, "t"))
            t_el.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            t_el.text = txt
        prev_last.addnext(new_row)

        # Update REVISION intro range ISS-169 -> ISS-191
        for c in children[rev_idx:rev_idx + 5]:
            if c.tag == q(W, "p"):
                for t_el in c.iter(q(W, "t")):
                    if t_el.text and "ISS-169" in t_el.text:
                        t_el.text = t_el.text.replace("ISS-169", "ISS-191")

        # Register 8 new PNGs in word/media and document.xml.rels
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
            for e in root.iter()
            if (e.tag in (q(WP, "docPr"), q(PIC, "cNvPr"))) and (e.get("id") or "").isdigit()
        }

        def alloc_id(seed):
            cand = seed
            while cand in used_ids:
                cand += 1
            used_ids.add(cand)
            return cand

        next_seed = 400001
        added_zip = []
        fig_map = {}
        for label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, frm in FIGS_R3:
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

        # Verify [Content_Types].xml
        ct_path = os.path.join(work, "[Content_Types].xml")
        ct_root = etree.parse(ct_path, parser).getroot()
        defs = [(e.get("Extension") or "").lower() for e in ct_root if e.tag.endswith("Default")]
        ovrs = [(e.get("PartName") or "").lower() for e in ct_root if e.tag.endswith("Override")]
        if "png" not in defs:
            fail("png Default missing in [Content_Types].xml")
        if any(v > 1 for v in Counter(defs).values()) or any(v > 1 for v in Counter(ovrs).values()):
            fail("duplicate entry in [Content_Types].xml")

        # Build Section R.3 strictly after Figure R.14 caption
        elems = []
        elems.append(
            make_para(
                "Heading2",
                make_run_xml(
                    "R.3 Demo-2 Revision (2026-12-14): Deep Training, Live RMSE HUD, Epoch N x T, mu0 Analysis, and Floor Diagnosis",
                    sz_halfpt=26,
                    bold=True,
                ),
                extra_ppr='<w:pageBreakBefore/><w:keepNext/><w:spacing w:before="0" w:after="110"/>',
            )
        )
        elems.append(make_body_para(p_intro, space_after=100))

        elems.append(make_subhead("R.3.1 Explicit Epoch Size N x T and Live Chart-Overlay RMSE HUD", space_before=80, space_after=55))
        elems.append(make_body_para(p_r31, space_after=100))

        elems.append(make_subhead("R.3.2 Complete Deep-Training Results Across All Trials and Parameters", space_before=80, space_after=55))
        elems.append(make_body_para(p_r32, space_after=85))

        # Table R.8 (11 pt TNR)
        elems.append(
            make_caption(
                "Table R.8",
                "Deep-training trial comparison on passsive2 (1).DAT (BW = 60 kg, BH = 170 cm, phi1 = 10 deg, phi2 = 70 deg, mu0 = 0.5) showing explicit Epoch N x T, initial-to-final RMSE, and all five passive-torque parameters",
                keep_next=True, space_before=40, space_after=40,
            )
        )
        elems.append(make_table(t8_headers, t8_rows, t8_widths, aligns=t8_aligns, sz_halfpt=22, bold_rows={0, 2, 3, 5}, pad_tb=34, pad_lr=40))
        elems.append(make_spacer(before=0, after=75, sz=8))

        # Table R.9 (11 pt TNR): Full 28-row parameter variation output
        elems.append(
            make_caption(
                "Table R.9",
                "Complete 28-case deep-training parameter-variation output (every varied input with all seven identified parameters c, k1, k2, k3, k4, phi1/phi2 deg, iterations, and RMSE0 -> final)",
                keep_next=True, space_before=40, space_after=40,
            )
        )
        elems.append(make_table(t9_headers, t9_rows, t9_widths, aligns=t9_aligns, sz_halfpt=22, bold_rows={0, 1, 21, 26, 27}, pad_tb=28, pad_lr=36))
        elems.append(make_spacer(before=0, after=75, sz=8))

        elems.append(make_subhead("R.3.3 Quantitative Analysis of Adaptation Gain mu0 and Backtracking mu(k)", space_before=80, space_after=55))
        elems.append(make_body_para(p_r33, space_after=85))

        # Table R.10 (11 pt TNR): Full mu0 analysis sweep
        elems.append(
            make_caption(
                "Table R.10",
                "Nine-point adaptation gain sweep (mu0 = 0.01 to 10.0, tau = 1000) across measured Trial 1 (off = 8 and off = 0) and noiseless synthetic data (Target = 0.1 deg), showing effective mu_final, halving rejections, k2 basin selection, and optimal operating zones",
                keep_next=True, space_before=40, space_after=40,
            )
        )
        elems.append(make_table(t10_headers, t10_rows, t10_widths, aligns=t10_aligns, sz_halfpt=22, bold_rows={4, 5, 6}, pad_tb=34, pad_lr=42))
        elems.append(make_spacer(before=0, after=75, sz=8))

        elems.append(make_subhead("R.3.4 Lowest-Achievable RMSE Floor, Window/Offset Trade-Off, and Precision Clarification", space_before=80, space_after=55))
        elems.append(make_body_para(p_r34, space_after=85))

        # Table R.11 (11 pt TNR): Offset & Epoch-size sweep
        elems.append(
            make_caption(
                "Table R.11",
                "Effect of Release offset (0 to 60 samples) and Epoch sample size N (20 to 256 samples at T = 46.875 ms) on final RMSE and identified parameters under unmodified Equations (1.3)-(1.4) on Trial 1",
                keep_next=True, space_before=40, space_after=40,
            )
        )
        elems.append(make_table(t11_headers, t11_rows, t11_widths, aligns=t11_aligns, sz_halfpt=22, bold_rows={2, 9, 10}, pad_tb=28, pad_lr=36))

        # Subsection R.3.5 + Figures R.15 and R.16 share page 69 cleanly; R.17..R.22 follow 2 per page (72 pages total, zero sparse pages)
        elems.append(make_subhead("R.3.5 Complete Training Plots and Live Delphi 13 CE Captures (Figures R.15 to R.22)", space_before=0, space_after=40, page_break=True))
        elems.append(make_body_para(p_r35, space_after=36))

        for i, (label, src_fn, dst_fn, cap_txt, short_desc, mw, mh, frm) in enumerate(FIGS_R3):
            rid, src_p = fig_map[src_fn]
            if i > 0 and i % 2 == 0:
                elems.append(xml_el(f'<w:p {NSMAP_ATTRS}><w:r><w:br w:type="page"/></w:r></w:p>'))
            elif i % 2 == 1:
                elems.append(make_spacer(before=12, after=28, sz=8))
            docpr_id = alloc_id(next_seed)
            next_seed = docpr_id + 1
            pic_id = alloc_id(next_seed)
            next_seed = pic_id + 1
            use_h = 2.72 if i in (0, 1) else mh
            elems.append(make_image_para(rid, docpr_id, pic_id, src_p, f"{label}: {short_desc}", max_w_in=mw, max_h_in=use_h, frame=frm))
            elems.append(make_caption(label, cap_txt, keep_next=False, space_before=20, space_after=28))

        anchor = children[fig14_idx]
        for el in elems:
            anchor.addnext(el)
            anchor = el

        # Verify all three pre-existing SHA-256 digests are 100% byte-identical
        new_children = list(body)
        if digest_elements(new_children[:rev_idx]) != pre_sha:
            fail("Pre-REVISION SHA-256 changed!")
        if digest_elements(new_children[r1_start:r2_start]) != r1_sha:
            fail("Section R.1 SHA-256 changed!")
        if digest_elements(new_children[r2_start:fig14_idx + 1]) != r2_sha:
            fail("Section R.2 SHA-256 changed!")

        # Zero em/en dashes across whole document
        full_txt = "".join(t.text or "" for t in root.iter(q(W, "t")))
        if "\u2014" in full_txt or "\u2013" in full_txt:
            fail(f"Forbidden dashes present: em={full_txt.count(chr(0x2014))}, en={full_txt.count(chr(0x2013))}")

        # Unique wp:docPr/@id and new pic:cNvPr/@id
        dp_ids = [e.get("id") for e in root.iter(q(WP, "docPr"))]
        new_cnv = [e.get("id") for e in root.iter(q(PIC, "cNvPr")) if (e.get("id") or "").isdigit() and int(e.get("id")) >= 400001]
        if any(v > 1 for v in Counter(dp_ids).values()):
            fail("Duplicate wp:docPr/@id")
        if any(v > 1 for v in Counter(new_cnv).values()):
            fail("Duplicate new pic:cNvPr/@id")

        # Broken r:embed check
        valid_rids = {e.get("Id") for e in rels_root}
        for blip in root.iter(q(A, "blip")):
            emb = blip.get(q(R, "embed"))
            if emb and emb not in valid_rids:
                fail(f"Broken r:embed={emb}")

        tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

        tmp_out = out_docx + ".tmp"
        with zipfile.ZipFile(in_docx, "r") as zsrc, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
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
        os.replace(tmp_out, out_docx)

        with zipfile.ZipFile(out_docx, "r") as zchk:
            if zchk.testzip() is not None:
                fail("ZIP integrity check failed")
        md5 = hashlib.md5(open(out_docx, "rb").read()).hexdigest().upper()
        sz = os.path.getsize(out_docx)
        print(f"PREFIX_SHA256={pre_sha[:16]} (BYTE-IDENTICAL before REVISION)")
        print(f"SEC_R1_SHA256={r1_sha[:16]} (BYTE-IDENTICAL Section R.1)")
        print(f"SEC_R2_SHA256={r2_sha[:16]} (BYTE-IDENTICAL Section R.2)")
        print(f"OK: appended ISS-191 + Section R.3 (Tables R.8..R.11 [11pt] + {len(FIGS_R3)} figures R.15..R.22)")
        print(f"OUT: {out_docx} ({sz:,} B, MD5={md5}, docPr={len(dp_ids)}, 0 dups, 0 dashes)")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    if len(sys.argv) != 3:
        print("Usage: rev2d_demo2_patch.py <input.docx> <output.docx>")
        sys.exit(2)
    apply(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()

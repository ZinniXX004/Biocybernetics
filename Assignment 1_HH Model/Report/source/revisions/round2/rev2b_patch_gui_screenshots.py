"""Patch rev2b: replace the 4 Python matplotlib plots in Section 2.3.6
(Figures 2.11 to 2.14) and refresh the 2 Tab 5 v4.3 captures (Figures 2.7 and
2.10) with authentic background-captured Delphi 13 CE (UI v4.5) screenshots,
append 1 tracking row (ISS-124) to Table R.1 on the REVISION page, and append
Section R.1 (Table R.2 at explicit 11 pt Times New Roman + Figures R.1 and R.2
showcasing the new v4.4/v4.5 toolbar button and FigureViewer window).

Reads strictly from Claude outputs/a1_r2b_backup/ (preserving all student manual
edits saved on 2026-12-08 15:32:59, MD5 5A4A9CECC1B2C2E30484AABE9C4C3441).

Guarantees:
- Verifies SHA-256 digest of every untouched body block before REVISION
  (all equations, tables, listings, headings, Chapter I schematics, Chapter III,
  and References remain byte-for-byte identical).
- Ensures the revision heading reads exactly "REVISION".
- Uses explicit 11 pt Times New Roman (w:sz="22") inside Table R.2.
- Removes unreferenced old PNG payloads from word/media/ (zero bloat).
- Asserts zero duplicate [Content_Types].xml defaults, zero broken rIds,
  unique positive 32-bit wp:docPr/@id and pic:cNvPr/@id, and zero em/en dashes.
"""
import copy
import hashlib
import os
import re
import sys
import zipfile
from collections import Counter
from lxml import etree
from PIL import Image

REPO = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..")
)
A1_DIR = os.path.join(REPO, "Assignment 1_HH Model")
FIG_DIR = os.path.join(A1_DIR, "Report", "source", "fig")
DOCX_REL = os.path.join(
    "Assignment 1_HH Model",
    "Report",
    "5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx",
)
SRC_DOCX = os.path.join(REPO, "Claude outputs", "a1_r2b_backup", DOCX_REL)
DST_DOCX = os.path.join(REPO, DOCX_REL)

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

NSMAP = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

EMU_PER_INCH = 914400
TEXT_W = 9026


def q(ns, tag):
    return f"{{{ns}}}{tag}"


def wtext(el):
    return "".join(t.text or "" for t in el.iter(q(W, "t")))


def esc(s):
    assert "\u2013" not in s and "\u2014" not in s, f"Forbidden dash: {s[:80]!r}"
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def xml_el(s):
    return etree.fromstring(s.encode("utf-8"))


def make_run_xml(text, sz_hp=22, bold=False, italic=False,
                 font="Times New Roman", color="000000"):
    b = "<w:b/><w:bCs/>" if bold else ""
    it = "<w:i/><w:iCs/>" if italic else ""
    return (
        f'<w:r><w:rPr>'
        f'<w:rFonts w:ascii="{font}" w:eastAsia="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
        f'{b}{it}'
        f'<w:color w:val="{color}"/>'
        f'<w:sz w:val="{sz_hp}"/><w:szCs w:val="{sz_hp}"/>'
        f'</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>'
    )


def make_caption_para(label, text, space_before=40, space_after=90, keep_next=False):
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_hp=20, bold=True, italic=True)
        + make_run_xml(text, sz_hp=20, bold=False, italic=True)
    )
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:pStyle w:val="CaptionText"/>{kn}<w:keepLines/>'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/>'
        f'</w:pPr>{runs}</w:p>'
    )


def make_sublabel_para(text, space_before=55, space_after=15):
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:keepNext/>'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="220" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/>'
        f'</w:pPr>{make_run_xml(text, sz_hp=18, bold=True, italic=False, color="1F2937")}</w:p>'
    )


def make_image_para(rid, docpr_id, pic_id, img_path, descr,
                    max_w_in=6.20, max_h_in=3.45, space_before=40,
                    space_after=25, page_break_before=False):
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
    pb = "<w:pageBreakBefore/>" if page_break_before else ""
    # Thin 0.75 pt (9525 EMU) neutral slate border frames the white window edge cleanly
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:pStyle w:val="Figure"/>'
        f'<w:keepNext/>{pb}'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}"/>'
        f'<w:jc w:val="center"/>'
        f'</w:pPr>'
        f'<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="9525" t="9525" r="9525" b="9525"/>'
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
        f'<a:ln w="9525"><a:solidFill><a:srgbClr val="9AA5B1"/></a:solidFill></a:ln>'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )


def make_table_r2(headers, rows, widths, sz_hp=22):
    """Explicit 11 pt (sz=22) Times New Roman booktabs cross-reference table."""
    assert sum(widths) == TEXT_W, f"sum {sum(widths)} != {TEXT_W}"
    grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def row_xml(vals, is_hdr=False, fill=None):
        hdr_tag = "<w:tblHeader/>" if is_hdr else ""
        tcs = []
        for ci, val in enumerate(vals):
            bdr = (
                '<w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" w:color="1F2937"/></w:tcBorders>'
                if is_hdr else ""
            )
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
            jc = "center" if (is_hdr or ci in (0, 1)) else "left"
            kn = "<w:keepNext/>" if is_hdr else ""
            # Strict CT_TcPrInner ordering: tcW, tcBorders, shd, tcMar, vAlign
            tcs.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{widths[ci]}" w:type="dxa"/>'
                f'{bdr}{shd}'
                f'<w:tcMar><w:top w:w="28" w:type="dxa"/><w:left w:w="58" w:type="dxa"/>'
                f'<w:bottom w:w="28" w:type="dxa"/><w:right w:w="58" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr>{kn}<w:spacing w:before="8" w:after="8" w:line="228" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc}"/></w:pPr>'
                f'{make_run_xml(val, sz_hp=sz_hp, bold=is_hdr, font="Times New Roman")}'
                f'</w:p></w:tc>'
            )
        return f'<w:tr><w:trPr><w:cantSplit/>{hdr_tag}</w:trPr>{"".join(tcs)}</w:tr>'

    body_rows = [row_xml(headers, is_hdr=True, fill="F2F4F7")]
    for ri, rv in enumerate(rows):
        body_rows.append(row_xml(rv, is_hdr=False, fill=("FAFAFA" if ri % 2 == 1 else None)))

    return xml_el(
        f'<w:tbl {NSMAP}><w:tblPr>'
        f'<w:tblW w:w="{TEXT_W}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="12" w:space="0" w:color="1F2937"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="1F2937"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/>'
        f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_xml}</w:tblGrid>'
        f'{"".join(body_rows)}'
        f'</w:tbl>'
    )


def clone_r1_row(tbl_r1, values):
    """Clone the last row of Table R.1 to preserve exact Word-saved formatting."""
    last_tr = tbl_r1.findall(q(W, "tr"))[-1]
    new_tr = copy.deepcopy(last_tr)
    tcs = new_tr.findall(q(W, "tc"))
    assert len(tcs) == len(values) == 4
    # Alternate subtle white/grey fill opposite last row
    for tc, val in zip(tcs, values):
        tcpr = tc.find(q(W, "tcPr"))
        if tcpr is not None:
            for shd in tcpr.findall(q(W, "shd")):
                tcpr.remove(shd)
        ps = tc.findall(q(W, "p"))
        for p in ps[1:]:
            tc.remove(p)
        p0 = ps[0]
        # Capture existing font size from first run if present
        sz_hp = 16
        r0 = p0.find(q(W, "r"))
        if r0 is not None:
            sz_el = r0.find(f'./{q(W, "rPr")}/{q(W, "sz")}')
            if sz_el is not None and (sz_el.get(q(W, "val")) or "").isdigit():
                sz_hp = int(sz_el.get(q(W, "val")))
        for r in list(p0.findall(q(W, "r"))):
            p0.remove(r)
        p0.append(xml_el(f'<w:r {NSMAP}>' + make_run_xml(val, sz_hp=sz_hp)[5:]))
    tbl_r1.append(new_tr)


def main():
    assert os.path.isfile(SRC_DOCX), f"Missing backup DOCX: {SRC_DOCX}"
    needed_pngs = [
        "fig2_r2_gui_tab5_squid.png",
        "fig2_r2_gui_tab5_lecturer.png",
        "fig2_r2_gui_passive_6mm.png",
        "fig2_r2_gui_active_2mm_cn.png",
        "fig2_r2_gui_pulse_block_8ms.png",
        "fig2_r2_gui_pulse_10ms.png",
        "fig2_r2_gui_ri_141.png",
        "fig2_r2_gui_temp_18_5.png",
        "fig2_r2_gui_ftcs_refused.png",
        "fig2_r2_gui_cn_h05.png",
        "fig2_r2_gui_tab1_v45.png",
        "fig2_r2_gui_figviewer.png",
    ]
    for fn in needed_pngs:
        fp = os.path.join(FIG_DIR, fn)
        assert os.path.isfile(fp), f"Missing captured PNG: {fp}"

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        all_files = {info.filename: (info, zin.read(info.filename)) for info in zin.infolist()}

    doc_root = etree.fromstring(all_files["word/document.xml"][1])
    rels_root = etree.fromstring(all_files["word/_rels/document.xml.rels"][1])
    ct_root = etree.fromstring(all_files["[Content_Types].xml"][1])

    # Verify single png Default in [Content_Types].xml
    png_defs = [
        e for e in ct_root
        if etree.QName(e).localname == "Default" and (e.get("Extension") or "").lower() == "png"
    ]
    assert len(png_defs) == 1, f"Expected 1 png Default, got {len(png_defs)}"

    body = doc_root.find(q(W, "body"))

    # Locate REVISION heading (or REVISION LOG -> rename to REVISION)
    rev_el = None
    for el in body:
        if el.tag == q(W, "p") and wtext(el).strip() in ("REVISION", "REVISION LOG"):
            rev_el = el
            break
    assert rev_el is not None, "REVISION heading not found"
    if wtext(rev_el).strip() == "REVISION LOG":
        for t in rev_el.iter(q(W, "t")):
            if t.text and "REVISION LOG" in t.text:
                t.text = t.text.replace("REVISION LOG", "REVISION")
    assert wtext(rev_el).strip() == "REVISION"

    # Locate target figure (image_p, caption_p) pairs strictly by caption prefix
    target_prefixes = [
        "Figure 2.7.",
        "Figure 2.10.",
        "Figure 2.11.",
        "Figure 2.12.",
        "Figure 2.13.",
        "Figure 2.14.",
    ]
    fig_anchors = {}
    children = list(body)
    for i, el in enumerate(children):
        if el.tag == q(W, "p"):
            txt = wtext(el).strip()
            for pref in target_prefixes:
                if txt.startswith(pref):
                    assert i > 0 and children[i - 1].findall(f".//{q(A, 'blip')}"), (
                        f"Expected image paragraph immediately before {pref}"
                    )
                    fig_anchors[pref] = (children[i - 1], el)
    assert len(fig_anchors) == 6, f"Found only {list(fig_anchors.keys())}"

    # Snapshot SHA-256 of EVERY untouched element before REVISION
    # Store lxml _Element objects directly (never id(el), since lxml proxies recycle)
    touched_els = set()
    for img_p, cap_p in fig_anchors.values():
        touched_els.add(img_p)
        touched_els.add(cap_p)

    # Also update 3 tiny subpanel letter refs in Section 2.3.6 prose where (c)/(d) became (a)/(b)
    subpanel_patches = [
        ("in Figure 2.11c)", "in Table 2.7)"),
        ("(Figure 2.11d)", "(see squid passive data in r2_profiles.csv)"),
        ("Figure 2.13c-d contrast", "Figure 2.13(b) contrasts"),
    ]
    prose_touched = set()
    for el in children[: children.index(rev_el)]:
        if el.tag == q(W, "p"):
            ft = wtext(el)
            for old_s, _ in subpanel_patches:
                if old_s in ft:
                    prose_touched.add(el)

    untouched_before = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in children[: children.index(rev_el)]
        if el not in touched_els and el not in prose_touched
    ]

    # Allocate unique rIds and positive 32-bit docPr/cNvPr IDs
    used_rids = {
        int(m.group(1))
        for e in rels_root
        for m in [re.fullmatch(r"rId(\d+)", e.get("Id", ""))]
        if m
    }
    next_rid = max(used_rids) + 1
    used_ids = {
        int(e.get("id"))
        for e in doc_root.iter()
        if etree.QName(e).localname in ("docPr", "cNvPr") and (e.get("id") or "").isdigit()
    }
    cur_id = 910001
    def alloc_id():
        nonlocal cur_id
        while cur_id in used_ids:
            cur_id += 1
        used_ids.add(cur_id)
        return cur_id

    rid_for = {}
    new_media = {}
    for fn in needed_pngs:
        rid = f"rId{next_rid}"
        next_rid += 1
        rel = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{fn}")
        rid_for[fn] = rid
        new_media[f"word/media/{fn}"] = open(os.path.join(FIG_DIR, fn), "rb").read()

    # Collect old rIds that are being replaced so we can purge stale rels + media
    old_rids_replaced = set()
    for img_p, _ in fig_anchors.values():
        for bl in img_p.findall(f".//{q(A, 'blip')}"):
            old_rids_replaced.add(bl.get(q(R, "embed")))

    new_fig_els = set()
    def replace_block(pref, new_nodes):
        img_p, cap_p = fig_anchors[pref]
        pos = list(body).index(img_p)
        body.remove(img_p)
        body.remove(cap_p)
        for off, nd in enumerate(new_nodes):
            new_fig_els.add(nd)
            body.insert(pos + off, nd)

    # Apply Figure 2.7 (single full-width v4.5 capture)
    replace_block("Figure 2.7.", [
        make_image_para(
            rid_for["fig2_r2_gui_tab5_squid.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2_gui_tab5_squid.png"),
            "Tab 5 active squid-axon preset in Delphi 13 CE UI v4.5",
            max_w_in=6.22, max_h_in=3.60,
        ),
        make_caption_para(
            "Figure 2.7.",
            "Authentic Delphi 13 CE screenshot (UI v4.5) of tab 5 with the active squid-axon preset (a = 238 um, L = 60 mm, h = 1 mm, k = 0.01 ms, explicit FTCS, single pulse Jin = -150 uA/cm2): Vm(t) at six evenly spaced recording sites (0 to 60 mm), Vm(x) spatial profile with flat vermillion peak envelope serPeakEnv at 33.03 mV (37.32 mV at the sealed end), heat map, and expanded result memo showing v_cross = v_peak = 12.037 m/s and interior rows 0 to 30 mm. Legend boxes retain default TeeChart strings (see Section R.1).",
        ),
    ])

    # Apply Figure 2.10 (single full-width v4.5 capture)
    replace_block("Figure 2.10.", [
        make_image_para(
            rid_for["fig2_r2_gui_tab5_lecturer.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2_gui_tab5_lecturer.png"),
            "Tab 5 lecturer-scale passive 2 mm preset in Delphi 13 CE UI v4.5",
            max_w_in=6.22, max_h_in=3.60,
        ),
        make_caption_para(
            "Figure 2.10.",
            "Authentic Delphi 13 CE screenshot (UI v4.5) of tab 5 with the default lecturer-scale preset (passive 2 mm cable, a = 5 um, h = 0.4 mm, k = 0.01 ms, gm = 0.6773 mS/cm2, APG drive Jin = -10 uA/cm2): dashed vermillion peak envelope serPeakEnv decaying from 35.26 to -51.90 mV (17.2 % retained), four-wave heat map, and expanded memo showing 0 mV crossing speed n/a, interior v_peak = 1.237 m/s, and terminal v_seg = 3.605 m/s at x = 1.6 to 2.0 mm.",
        ),
    ])

    # Helper for 2-up stacked authentic Delphi screenshots (replaces Python plots)
    def make_pair_block(fn_a, lbl_a, fn_b, lbl_b, fig_lbl, cap_txt, max_h=3.22):
        return [
            make_sublabel_para(lbl_a, space_before=60, space_after=10),
            make_image_para(
                rid_for[fn_a], alloc_id(), alloc_id(),
                os.path.join(FIG_DIR, fn_a), lbl_a,
                max_w_in=6.18, max_h_in=max_h, space_before=10, space_after=25,
            ),
            make_sublabel_para(lbl_b, space_before=30, space_after=10),
            make_image_para(
                rid_for[fn_b], alloc_id(), alloc_id(),
                os.path.join(FIG_DIR, fn_b), lbl_b,
                max_w_in=6.18, max_h_in=max_h, space_before=10, space_after=25,
            ),
            make_caption_para(fig_lbl, cap_txt, space_before=30, space_after=85),
        ]

    # Replace Figure 2.11 (was fig2_11_r2_atten_vel.png)
    replace_block("Figure 2.11.", make_pair_block(
        "fig2_r2_gui_passive_6mm.png",
        "(a) Elongated passive cable L = 6 mm (a = 5 um, h = 0.4 mm, FTCS, TEnd = 20 ms)",
        "fig2_r2_gui_active_2mm_cn.png",
        "(b) Active HH cable at lecturer scale L = 2 mm (a = 5 um, h = 0.1 mm, Crank-Nicolson, r = 0.706)",
        "Figure 2.11.",
        "Authentic Delphi 13 CE screenshots (UI v4.5) contrasting passive attenuation without near-end reflection against active regeneration (full sweep in Table 2.6): (a) extending the passive cable to L = 6 mm eliminates reflection over 0 to 2 mm (the 10-interval memo lists -55.72 mV at 1.60 mm and -64.21 mV at 2.40 mm, exact x = 2.00 mm node is -60.94 mV vs -51.90 mV in Figure 2.10, interior v_peak = 1.536 m/s, terminal jump shifts to 6 mm); (b) enabling the active HH membrane on the same 2 mm axon (Crank-Nicolson, h = 0.1 mm) regenerates the wave completely (35.26 to 37.03 mV, 101.7 %, v_cross = 1.947 m/s, v_peak = 2.178 m/s).",
    ))

    # Replace Figure 2.12 (was fig2_12_r2_stim_trials.png)
    replace_block("Figure 2.12.", make_pair_block(
        "fig2_r2_gui_pulse_block_8ms.png",
        "(a) Active squid 3-pulse train, interval = 8 ms (125 Hz, TEnd = 30 ms): 2:1 refractory block",
        "fig2_r2_gui_pulse_10ms.png",
        "(b) Active squid 3-pulse train, interval = 10 ms (100 Hz, TEnd = 32 ms): relative-refractory slowing",
        "Figure 2.12.",
        "Authentic Delphi 13 CE screenshots (UI v4.5) for Trial group 1 (three current pulses, Jin = -150 uA/cm2, 0.5 ms, full sweep in Tables 2.7 and 2.8): (a) at 8 ms interval (125 Hz), Pulse 2 falls in the refractory period and is blocked, leaving only Pulses 1 and 3 on Vm(t) and the heat map (2:1 conduction block); (b) at 10 ms interval (100 Hz), all three pulses propagate, with visibly attenuated and delayed spikes on Pulses 2 and 3 while first-wave locking preserves v_peak = 12.037 m/s on Pulse 1.",
    ))

    # Replace Figure 2.13 (was fig2_13_r2_geom_ri_temp.png)
    replace_block("Figure 2.13.", make_pair_block(
        "fig2_r2_gui_ri_141.png",
        "(a) Active squid with quadrupled resistivity Ri = 141.6 ohm*cm (k = 0.005 ms, TEnd = 20 ms, CN)",
        "fig2_r2_gui_temp_18_5.png",
        "(b) Active squid warmed to T = 18.5 deg C (k = 0.0025 ms, Jin = -200 uA/cm2, FTCS)",
        "Figure 2.13.",
        "Authentic Delphi 13 CE screenshots (UI v4.5) for Trial groups 2 and 3 (full scaling sweeps in Tables 2.9 and 2.10): (a) raising Ri fourfold from 35.4 to 141.6 ohm*cm reduces diffusivity D by 4x (0.08404 cm2/ms) and halves conduction velocity to v_peak = 6.034 m/s (confirming 1/sqrt(Ri) scaling); (b) raising temperature on tab 6 to 18.5 deg C (phi = 3.82) accelerates velocity to 18.398 m/s (close to Hodgkin and Huxley's 18.8 m/s calculation) while lowering interior peak overshoot to 20.55 mV.",
        max_h=2.85,
    ))

    # Replace Figure 2.14 (was fig2_14_r2_bc_schemes.png)
    replace_block("Figure 2.14.", make_pair_block(
        "fig2_r2_gui_ftcs_refused.png",
        "(a) Explicit FTCS at h = 0.5 mm, k = 0.01 ms (r = 1.345 > 0.5): live stability-guard error dialog",
        "fig2_r2_gui_cn_h05.png",
        "(b) Crank-Nicolson at identical h = 0.5 mm, k = 0.01 ms (r = 1.345): stable solution (v_peak = 12.115 m/s)",
        "Figure 2.14.",
        "Authentic Delphi 13 CE screenshots (UI v4.5) for Trial group 4 (full stability and length sweeps in Table 2.11): (a) halving spatial step to h = 0.5 mm pushes r = 1.345 above the von Neumann limit 0.5 (ISS-012), so the explicit FTCS solver refuses to run and displays the live MessageDlg recommending k <= 0.00372 ms; (b) switching the radio group to Crank-Nicolson solves the identical grid stably with v_peak = 12.115 m/s and flat 33.11 mV interior envelope.",
    ))

    # Apply the 3 tiny subpanel text adjustments in Section 2.3.6 so no stale (c)/(d) remains
    replaced_hits = []
    for el in list(body)[: list(body).index(rev_el)]:
        if el in prose_touched:
            for t in el.iter(q(W, "t")):
                if not t.text:
                    continue
                for old_s, new_s in subpanel_patches:
                    if old_s in t.text:
                        t.text = t.text.replace(old_s, new_s)
                        replaced_hits.append(old_s)
    print(f"Applied subpanel prose patches: {replaced_hits}")

    # Verify EVERY untouched block before REVISION stayed byte-for-byte identical
    new_rev_idx = list(body).index(rev_el)
    untouched_after = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in list(body)[:new_rev_idx]
        if el not in new_fig_els and el not in prose_touched
    ]
    assert untouched_before == untouched_after, (
        f"Untouched body digest mismatch! before={len(untouched_before)} after={len(untouched_after)}"
    )
    print(f"Verified {len(untouched_after)} untouched pre-REVISION blocks byte-for-byte identical (prose_patched={len(prose_touched)}).")

    # Update REVISION intro paragraph issue range (ISS-120 to ISS-123 -> ISS-120 to ISS-124)
    for el in list(body)[new_rev_idx + 1 :]:
        if el.tag == q(W, "tbl"):
            break
        for t in el.iter(q(W, "t")):
            if t.text and "ISS-120 to ISS-123" in t.text:
                t.text = t.text.replace("ISS-120 to ISS-123", "ISS-120 to ISS-124")

    # Locate Table R.1 immediately after REVISION heading and append ISS-124 row
    tbl_r1 = None
    for el in list(body)[new_rev_idx + 1 :]:
        if el.tag == q(W, "tbl"):
            tbl_r1 = el
            break
    assert tbl_r1 is not None, "Table R.1 not found after REVISION heading"
    clone_r1_row(tbl_r1, [
        "Final round-2 polish (2026-12-09)",
        "Replace Python matplotlib plots with authentic Delphi 13 CE (UI v4.5) GUI screenshots and document new controls in Section R.1.",
        "Rebuilt Project1.exe in Delphi 13 CE (Win32 Debug, UI v4.5) and captured 12 live non-focus-stealing Win32 PrintWindow screenshots (1920x1040). Replaced Figures 2.11 to 2.14 (previously matplotlib plots) and refreshed Figures 2.7 and 2.10 in place to keep page count compact, and added Section R.1 (Table R.2 at 11 pt Times New Roman, Figures R.1 and R.2 for the new toolbar button and FigureViewer window). Updated root Demo Handout PDF with verified .pas line numbers.",
        "Sections 2.3.5, 2.3.6, R.1; Table R.2; Figs. 2.7, 2.10-2.14, R.1-R.2; ISS-124",
    ])

    # Remove trailing empty paragraph right before sectPr if present, then insert Section R.1
    sect_pr = body.find(q(W, "sectPr"))
    r1_pos = list(body).index(tbl_r1) + 1
    while body[r1_pos] is not sect_pr:
        body.remove(body[r1_pos])

    r1_nodes = [
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="Heading2"/>'
            f'<w:keepNext/>'
            f'<w:pageBreakBefore/>'
            f'<w:spacing w:before="80" w:after="60"/>'
            f'</w:pPr>{make_run_xml("R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)", sz_hp=26, bold=True)}</w:p>'
        ),
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="FirstParagraph"/>'
            f'<w:spacing w:before="20" w:after="80" w:line="260" w:lineRule="auto"/>'
            f'<w:jc w:val="both"/>'
            f'</w:pPr>{make_run_xml("To keep this report compact while replacing all Python-generated execution charts with authentic Delphi 13 CE (UI v4.5) outputs, the live Win32 PrintWindow captures of the cable trials were substituted directly in place at Figures 2.11 to 2.14 (Section 2.3.6), and the two Tab 5 baseline screenshots were refreshed at Figures 2.7 and 2.10 (Section 2.3.5). All screenshots were captured from the rebuilt Win32 executable (1920x1040, per-monitor DPI-aware, zero synthetic drawing). On Tab 5 runs with non-default cable length or duration, TeeChart Standard keeps its design-time legend strings (x = 0.00 to 2.00 mm and t = 8.60 to 51.40 ms) beneath the two upper charts even when Series.Title updates, whereas every plotted curve, axis limit, heat-map scale, and memAPP numerical row matches the active simulation parameters. Table R.2 indexes all twelve authentic captures, and Figures R.1 and R.2 below document the newly added purple Reference figures toolbar button and the 15-page FigureViewer window (F2) introduced after the original v4.3 captures.", sz_hp=22)}</w:p>'
        ),
        make_caption_para(
            "Table R.2.",
            "Cross-reference of all twelve authentic Delphi 13 CE (UI v4.5) screenshots embedded in this report (ISS-124).",
            space_before=60, space_after=40, keep_next=True,
        ),
        make_table_r2(
            ["Figure", "Sec.", "Filename (Report/source/fig/)", "Verified GUI State Captured"],
            [
                ["Fig. 2.7", "2.3.5", "fig2_r2_gui_tab5_squid.png", "Tab 5 active squid preset (L = 60 mm, FTCS): flat serPeakEnv 33.03 mV, v_peak = 12.037 m/s."],
                ["Fig. 2.10", "2.3.5", "fig2_r2_gui_tab5_lecturer.png", "Tab 5 passive lecturer preset (L = 2 mm, FTCS): serPeakEnv 35.26 to -51.90 mV, v_peak = 1.237 m/s, v_seg = 3.605 m/s."],
                ["Fig. 2.11(a)", "2.3.6", "fig2_r2_gui_passive_6mm.png", "Tab 5 elongated passive cable (L = 6 mm, FTCS): -60.94 mV at 2 mm, v_peak = 1.536 m/s."],
                ["Fig. 2.11(b)", "2.3.6", "fig2_r2_gui_active_2mm_cn.png", "Tab 5 active HH 2 mm cable (h = 0.1 mm, CN, r = 0.706): regenerated 35.26 to 37.03 mV."],
                ["Fig. 2.12(a)", "2.3.6", "fig2_r2_gui_pulse_block_8ms.png", "Trial 1B: 3-pulse train, interval = 8 ms (125 Hz), 2:1 refractory conduction block."],
                ["Fig. 2.12(b)", "2.3.6", "fig2_r2_gui_pulse_10ms.png", "Trial 1B: 3-pulse train, interval = 10 ms (100 Hz), all 3 pulses fire with slowing."],
                ["Fig. 2.13(a)", "2.3.6", "fig2_r2_gui_ri_141.png", "Trial 2C: Ri = 141.6 ohm*cm (k = 0.005 ms, CN), halved speed v_peak = 6.034 m/s."],
                ["Fig. 2.13(b)", "2.3.6", "fig2_r2_gui_temp_18_5.png", "Trial 3A: T = 18.5 deg C (k = 0.0025 ms, Jin = -200), v_peak = 18.398 m/s, peak 20.55 mV."],
                ["Fig. 2.14(a)", "2.3.6", "fig2_r2_gui_ftcs_refused.png", "Trial 4A: FTCS h = 0.5 mm (r = 1.345 > 0.5), live MessageDlg refusal (k <= 0.00372 ms)."],
                ["Fig. 2.14(b)", "2.3.6", "fig2_r2_gui_cn_h05.png", "Trial 4A: CN h = 0.5 mm (r = 1.345), stable execution, v_peak = 12.115 m/s."],
                ["Fig. R.1", "R.1", "fig2_r2_gui_tab1_v45.png", "New toolbar: Tab 1 (APG) in UI v4.5 showing purple Reference figures button (F2)."],
                ["Fig. R.2", "R.1", "fig2_r2_gui_figviewer.png", "New window: TFigureViewerForm (15 attributed source slides, opened on slide R11 via F2)."],
            ],
            [1040, 660, 3220, 4106],
            sz_hp=22,  # explicit 11 pt Times New Roman
        ),
        # Page break -> 2 bordered authentic screenshots on 1 clean page
        make_image_para(
            rid_for["fig2_r2_gui_tab1_v45.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2_gui_tab1_v45.png"),
            "Main window Tab 1 APG in Delphi 13 CE UI v4.5 with purple Reference figures button",
            max_w_in=6.20, max_h_in=3.45, space_before=20, space_after=20,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.1.",
            "Authentic Delphi 13 CE screenshot (UI v4.5) of tab 1 (1. APG (RK4)) after running the default Jin = -10 uA/cm2 step protocol (70 ms, five action potentials), highlighting the purple Reference figures toolbar button (hotkey F2, ISS-110), four synchronized Okabe-Ito charts, blue Run simulation button, teal Theory button, light-grey Export CSV and Clear buttons, and red Exit button.",
            space_before=25, space_after=110,
        ),
        make_image_para(
            rid_for["fig2_r2_gui_figviewer.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2_gui_figviewer.png"),
            "Reference figures window TFigureViewerForm opened from Tab 5 on slide R11",
            max_w_in=6.00, max_h_in=3.65, space_before=20, space_after=20,
        ),
        make_caption_para(
            "Figure R.2.",
            "Authentic Delphi 13 CE screenshot (UI v4.5) of the standalone Reference figures window (TFigureViewerForm, 15 attributed PNG excerpts stored in FigureViewer.dfm) opened from tab 5 via the purple toolbar button or F2, showing figure R11 (action potential propagation slide with Fit to window checked so the entire cable equation is visible) together with the Previous, Next, Copy image, Save PNG, and red Close controls (exit cleanup verified under ISS-114).",
            space_before=25, space_after=40,
        ),
    ]
    for off, nd in enumerate(r1_nodes):
        body.insert(r1_pos + off, nd)

    # Purge now-unreferenced image relationships and orphan media files
    still_used_rids = {
        e.get(q(R, "embed")) for e in doc_root.iter() if e.get(q(R, "embed"))
    } | {
        e.get(q(R, "id")) for e in doc_root.iter() if e.get(q(R, "id"))
    }
    purged_media = set()
    for rel in list(rels_root):
        rid = rel.get("Id")
        if rid in old_rids_replaced and rid not in still_used_rids:
            tgt = rel.get("Target", "").lstrip("/")
            if tgt.startswith("media/"):
                purged_media.add("word/" + tgt)
            rels_root.remove(rel)

    # Final OOXML integrity assertions
    docpr_ids = [
        int(e.get("id")) for e in doc_root.iter()
        if etree.QName(e).localname == "docPr"
    ]
    cnvpr_ids = [
        int(e.get("id")) for e in doc_root.iter()
        if etree.QName(e).localname == "cNvPr"
    ]
    assert len(docpr_ids) == len(set(docpr_ids)), f"Duplicate docPr ids: {Counter(docpr_ids).most_common(3)}"
    nonzero_cnvpr = [x for x in cnvpr_ids if x != 0]
    assert len(nonzero_cnvpr) == len(set(nonzero_cnvpr)), (
        f"Duplicate non-zero cNvPr ids: {Counter(nonzero_cnvpr).most_common(3)}"
    )
    new_cnvpr_ids = [x for x in cnvpr_ids if 910001 <= x < 920000]
    assert len(new_cnvpr_ids) == len(needed_pngs), f"Unexpected new cNvPr ids: {new_cnvpr_ids}"
    assert all(0 < x < 2**31 for x in docpr_ids + nonzero_cnvpr), "Out-of-range id"

    orig_txt = wtext(etree.fromstring(all_files["word/document.xml"][1]))
    new_txt = wtext(doc_root)
    assert new_txt.count("\u2014") == orig_txt.count("\u2014") == 0, "Em dash found!"
    assert new_txt.count("\u2013") == orig_txt.count("\u2013") == 0, "En dash found!"

    defs = [
        e.get("Extension").lower() for e in ct_root
        if etree.QName(e).localname == "Default"
    ]
    assert len(defs) == len(set(defs)), f"Duplicate Default extensions: {defs}"

    out_doc = etree.tostring(doc_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    out_rels = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)

    # Verify every internal relationship target will exist in final ZIP
    final_names = (set(all_files.keys()) - purged_media) | set(new_media.keys())
    for rel in rels_root:
        if rel.get("TargetMode") != "External":
            t = "word/" + rel.get("Target", "").lstrip("/")
            assert t in final_names, f"Broken relationship target: {t}"

    tmp = DST_DOCX + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for fn, (info, data) in all_files.items():
            if fn in purged_media:
                continue
            if fn == "word/document.xml":
                zout.writestr(info, out_doc)
            elif fn == "word/_rels/document.xml.rels":
                zout.writestr(info, out_rels)
            else:
                zout.writestr(info, data)
        for mname, mdata in new_media.items():
            zout.writestr(mname, mdata)
    os.replace(tmp, DST_DOCX)
    md5 = hashlib.md5(open(DST_DOCX, "rb").read()).hexdigest().upper()
    print(f"Purged {len(purged_media)} replaced media files: {sorted(purged_media)}")
    print(f"Embedded {len(new_media)} authentic Delphi 13 CE screenshots.")
    print(f"Wrote {DST_DOCX} ({os.path.getsize(DST_DOCX):,} B, MD5={md5})")


if __name__ == "__main__":
    main()

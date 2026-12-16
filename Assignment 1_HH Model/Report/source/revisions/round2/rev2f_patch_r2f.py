"""Patch rev2f (ISS-128, UI v5.2): update shifted Section 2.2 Pascal code listings
against live HHModel.pas (1,340 lines) and Unit1.pas (4,478 lines), preserve all
untouched pre-REVISION blocks plus Sections R.1, R.2, R.3, and R.4 byte-for-byte,
append the ISS-128 tracking row to Table R.1, and append Section R.5 covering:
  - Demo 2 revisions (14/12/2026 and 16/12/2026): passive-first full-axon
    L = 10.0 mm (a = 50 um, dx = 0.40 mm, 26 nodes, r = 0.4414) synchronized across
    Tab 1 APG, Tab 5 vivid red 3D mesh (Azimuth 30, Elevation 45), new Tab 6
    (6. APP Nodes (6x dx), 6 stacked red node charts + full-height 3D mesh), and
    Tab 7 (7. APP Propagation (dx)) with zero delay/lag/latency labels
  - Dynamic dimmed read-only rows (~40% contrast) in Tab 5 vleAPP so pulse-only
    rows dim cleanly when APG waveform (tab 1) drives x = 0 and Passive gm dims
    under Active (HH membrane)
  - Dense 26-node (10 mm) and 51-node (20 mm, 50 mm) propagation sweeps, Tab 1
    t_off and Jin variations, non-uniform Wave 1 vs Wave 2..N peak heights from
    relative refractoriness, and propagation-speed vs dt tightening mechanics
  - Tables R.10 to R.12 (explicit 11 pt Times New Roman) and Figures R.19 to R.26
    (8 authentic Delphi 13 CE UI v5.2 captures, 2 per page)

Reads strictly from Claude outputs/a1_r2f_backup/ so every run is idempotent.
"""
import copy
import difflib
import hashlib
import os
import re
import zipfile
from collections import Counter
from lxml import etree
from PIL import Image

REPO = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..")
)
A1_DIR = os.path.join(REPO, "Assignment 1_HH Model")
FIG_DIR = os.path.join(A1_DIR, "Report", "source", "fig")
BACKUP_ROOT = os.path.join(REPO, "Claude outputs", "a1_r2f_backup")

DOCX_NAME = "5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx"
SRC_DOCX = os.path.join(BACKUP_ROOT, DOCX_NAME)
DST_DOCX = os.path.join(A1_DIR, "Report", DOCX_NAME)

OLD_HH = os.path.join(BACKUP_ROOT, "HHModel.pas")
NEW_HH = os.path.join(A1_DIR, "Program", "HHModel.pas")
OLD_U1 = os.path.join(BACKUP_ROOT, "Unit1.pas")
NEW_U1 = os.path.join(A1_DIR, "Program", "Unit1.pas")
EQ_PAS = os.path.join(A1_DIR, "Program", "EquationViewer.pas")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
XML_NS = "http://www.w3.org/XML/1998/namespace"

NSMAP = (
    f'xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

EMU_PER_INCH = 914400
TEXT_W = 9026

PASCAL_KW = {
    "and", "array", "begin", "case", "const", "div", "do", "downto", "else",
    "end", "except", "exit", "finally", "for", "function", "if", "in",
    "inline", "is", "mod", "not", "of", "on", "or", "out", "procedure",
    "raise", "record", "repeat", "then", "to", "try", "type", "until",
    "var", "while", "with", "true", "false", "nil", "continue", "break",
}
PASCAL_TYPES = {
    "boolean", "double", "integer", "string", "tdoublearray", "thhparams",
    "thhstate", "thhrates", "tcableparams", "tcableresult", "tcabledelaycurves",
    "tfastlineseries", "tlineseries", "tstrings", "tstimulus", "tapgresult",
    "tcablemode", "tcablescheme", "tcabledrive", "tintegrator", "tobject",
}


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
    assert start is not None, f"Routine header not found: {header_prefix}"
    for i in range(start + 1, len(lines) + 1):
        if lines[i - 1] == "end;":
            return start, i
    raise RuntimeError(f"Matching end; not found for {header_prefix}")


def tokenize_pascal_line(line):
    tokens = []
    i, n = 0, len(line)
    while i < n:
        ch = line[i]
        if ch == "/" and i + 1 < n and line[i + 1] == "/":
            tokens.append(("CommentTok", line[i:]))
            break
        if ch == "{":
            j = line.find("}", i)
            if j == -1:
                tokens.append(("CommentTok", line[i:]))
                break
            tokens.append(("CommentTok", line[i : j + 1]))
            i = j + 1
            continue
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
        j = i + 1
        while j < n and not (line[j].isalnum() or line[j] in "_'{/"):
            j += 1
        tokens.append(("NormalTok", line[i:j]))
        i = j
    return tokens


def make_code_para(src_lines, start_line, end_line, num_width=4):
    p = etree.Element(q(W, "p"))
    ppr = etree.SubElement(p, q(W, "pPr"))
    ps = etree.SubElement(ppr, q(W, "pStyle"))
    ps.set(q(W, "val"), "SourceCode")
    in_brace = False
    for ln in range(start_line, end_line + 1):
        if ln > start_line:
            rbr = etree.SubElement(p, q(W, "r"))
            etree.SubElement(rbr, q(W, "br"))
        rn = etree.SubElement(p, q(W, "r"))
        rpr = etree.SubElement(rn, q(W, "rPr"))
        rs = etree.SubElement(rpr, q(W, "rStyle"))
        rs.set(q(W, "val"), "VerbatimChar")
        col = etree.SubElement(rpr, q(W, "color"))
        col.set(q(W, "val"), "8C8C8C")
        for tag in ("sz", "szCs"):
            sz = etree.SubElement(rpr, q(W, tag))
            sz.set(q(W, "val"), "16")
        tn = etree.SubElement(rn, q(W, "t"))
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
            r = etree.SubElement(p, q(W, "r"))
            rp = etree.SubElement(r, q(W, "rPr"))
            rs2 = etree.SubElement(rp, q(W, "rStyle"))
            rs2.set(q(W, "val"), style_id)
            t = etree.SubElement(r, q(W, "t"))
            t.set(f"{{{XML_NS}}}space", "preserve")
            t.text = text
    return p


def is_listing_table(tbl):
    rows = tbl.findall(q(W, "tr"))
    cols = tbl.findall(f"./{q(W, 'tblGrid')}/{q(W, 'gridCol')}")
    if not (len(rows) == 1 and len(cols) == 1):
        return False
    for r in tbl.findall(".//" + q(W, "r")):
        rpr = r.find(q(W, "rPr"))
        t = r.find(q(W, "t"))
        if rpr is not None and t is not None:
            col = rpr.find(q(W, "color"))
            if col is not None and col.get(q(W, "val")) == "8C8C8C":
                if re.fullmatch(r"\s*\d+\s+", t.text or ""):
                    return True
    return False


def update_and_verify_listings(body):
    old_hh, new_hh = read_ascii_lines(OLD_HH), read_ascii_lines(NEW_HH)
    old_u1, new_u1 = read_ascii_lines(OLD_U1), read_ascii_lines(NEW_U1)
    eq_lines = read_ascii_lines(EQ_PAS)
    mp_hh = build_line_map(old_hh, new_hh)
    mp_u1 = build_line_map(old_u1, new_u1)

    regen_u1_headers = [
        "procedure TForm1.ApplyAPPPreset(",
        "procedure TForm1.btnPresetLecturerClick(",
        "procedure TForm1.btnRunAPPClick(",
        "procedure TForm1.PlotCable(",
        "procedure TForm1.ReportCable(",
    ]

    def num_text_node(r):
        rpr, t = r.find(q(W, "rPr")), r.find(q(W, "t"))
        if rpr is None or t is None:
            return None
        col = rpr.find(q(W, "color"))
        if col is None or col.get(q(W, "val")) != "8C8C8C":
            return None
        return t if re.fullmatch(r"\s*\d+\s+", t.text or "") else None

    def same(src, n, code):
        return 0 < n <= len(src) and src[n - 1].strip() == code.strip()

    listing_tbls = [tbl for tbl in body.findall(q(W, "tbl")) if is_listing_table(tbl)]
    assert len(listing_tbls) == 9, f"Expected 9 code listing tables, got {len(listing_tbls)}"

    u1_renum, hh_renum, markers_renum = 0, 0, 0
    regenerated = []
    for tbl in listing_tbls:
        tc = tbl.find(f".//{q(W, 'tc')}")
        for p in list(tc.findall(q(W, "p"))):
            pt = wtext(p)
            matched_hdr = next((h for h in regen_u1_headers if h in pt), None)
            if matched_hdr is not None:
                s_ln, e_ln = find_routine_range(new_u1, matched_hdr)
                idx = list(tc).index(p)
                tc.remove(p)
                tc.insert(idx, make_code_para(new_u1, s_ln, e_ln, num_width=4))
                regenerated.append((matched_hdr, s_ln, e_ln))
                continue

            items, cur = [], None
            for r in p.findall(q(W, "r")):
                t = num_text_node(r)
                if t is not None:
                    cur = {"t": t, "n": int(t.text), "code": ""}
                    items.append(cur)
                elif r.find(q(W, "br")) is not None:
                    cur = None
                else:
                    for x in r.findall(q(W, "t")):
                        if cur is not None:
                            cur["code"] += x.text or ""
                        else:
                            items.append({"loose": x})
            if not any("n" in it for it in items):
                continue

            votes_u, votes_h, votes_e = 0, 0, 0
            for it in items:
                if "n" in it:
                    u = same(old_u1, it["n"], it["code"])
                    h = same(old_hh, it["n"], it["code"])
                    e = same(eq_lines, it["n"], it["code"])
                    if u and not h and not e:
                        votes_u += 1
                    elif h and not u and not e:
                        votes_h += 1
                    elif e and not u and not h:
                        votes_e += 1
            if votes_u > votes_h and votes_u >= votes_e:
                mp_use = mp_u1
                is_u1 = True
            elif votes_h > votes_u and votes_h >= votes_e:
                mp_use = mp_hh
                is_u1 = False
            else:
                continue

            for it in items:
                if "n" in it:
                    old_n = it["n"]
                    assert old_n in mp_use, f"Unmapped line {old_n}: {it['code']!r}"
                    new_n = mp_use[old_n]
                    if new_n != old_n:
                        m = re.fullmatch(r"(\s*)(\d+)(\s+)", it["t"].text)
                        width = max(len(m.group(1)) + len(m.group(2)), len(str(new_n)))
                        it["t"].text = str(new_n).rjust(width) + m.group(3)
                        if is_u1:
                            u1_renum += 1
                        else:
                            hh_renum += 1
                elif "loose" in it and "omitted" in (it["loose"].text or ""):
                    def sub_rng(mo):
                        nonlocal markers_renum
                        a, b = int(mo.group(1)), int(mo.group(2))
                        na = mp_use.get(a, a)
                        nb = mp_use.get(b, b)
                        markers_renum += 1
                        return f"{na}..{nb}"
                    it["loose"].text = re.sub(r"(\d+)\.\.(\d+)", sub_rng, it["loose"].text)

    # Full verification against live HHModel.pas, Unit1.pas, EquationViewer.pas
    mismatches = []
    verified_lines = 0
    for ti, tbl in enumerate(listing_tbls, 1):
        for p in tbl.findall(f".//{q(W, 'p')}"):
            items, cur = [], None
            for r in p.findall(q(W, "r")):
                t = num_text_node(r)
                if t is not None:
                    cur = {"n": int(t.text), "code": ""}
                    items.append(cur)
                elif r.find(q(W, "br")) is not None:
                    cur = None
                elif cur is not None:
                    for x in r.findall(q(W, "t")):
                        cur["code"] += x.text or ""
            for it in items:
                n, code = it["n"], it["code"]
                if not (same(new_hh, n, code) or same(new_u1, n, code) or same(eq_lines, n, code)):
                    mismatches.append((ti, n, code))
                verified_lines += 1
    assert not mismatches, f"Listing mismatches ({len(mismatches)}): {mismatches[:5]}"
    print(
        f"Code listings updated: {len(regenerated)} regenerated ({regenerated}), "
        f"{u1_renum} Unit1 lines remapped, {hh_renum} HHModel lines remapped, "
        f"{markers_renum} omitted markers updated; "
        f"{verified_lines} lines verified with 0 mismatches."
    )
    return set(listing_tbls)


def make_run_xml(text, sz_hp=24, bold=False, italic=False, color=None, font="Times New Roman"):
    rpr = [f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>']
    if bold:
        rpr.append("<w:b/><w:bCs/>")
    if italic:
        rpr.append("<w:i/><w:iCs/>")
    if color:
        rpr.append(f'<w:color w:val="{color}"/>')
    rpr.append(f'<w:sz w:val="{sz_hp}"/><w:szCs w:val="{sz_hp}"/>')
    return (
        f'<w:r><w:rPr>{"".join(rpr)}</w:rPr>'
        f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'
    )


def make_body_para(text, style="BodyText1", space_before=0, space_after=60, keep_next=False, sz_hp=24):
    kn = "<w:keepNext/>" if keep_next else ""
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:pStyle w:val="{style}"/>{kn}'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="264" w:lineRule="auto"/>'
        f'<w:jc w:val="both"/>'
        f'</w:pPr>{make_run_xml(text, sz_hp=sz_hp)}</w:p>'
    )


def make_caption_para(label, body_text, space_before=30, space_after=60, keep_next=False, page_break_before=False):
    kn = "<w:keepNext/>" if keep_next else ""
    pb = "<w:pageBreakBefore/>" if page_break_before else ""
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:pStyle w:val="Compact"/>{pb}{kn}'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="228" w:lineRule="auto"/>'
        f'<w:jc w:val="both"/>'
        f'</w:pPr>'
        f'{make_run_xml(label + " ", sz_hp=20, bold=True)}'
        f'{make_run_xml(body_text, sz_hp=20)}'
        f'</w:p>'
    )


def make_image_para(rid, docpr_id, cnvpr_id, img_path, descr,
                    max_w_in=6.20, max_h_in=3.38,
                    space_before=20, space_after=20, page_break_before=False):
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    ratio = h_px / w_px
    w_in = max_w_in
    h_in = w_in * ratio
    if h_in > max_h_in:
        h_in = max_h_in
        w_in = h_in / ratio
    cx = int(round(w_in * EMU_PER_INCH))
    cy = int(round(h_in * EMU_PER_INCH))
    pb = "<w:pageBreakBefore/>" if page_break_before else ""
    fn = os.path.basename(img_path)
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:pStyle w:val="Normal"/>{pb}<w:keepNext/>'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}"/>'
        f'<w:jc w:val="center"/>'
        f'</w:pPr><w:r><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="{esc(fn)}" descr="{esc(descr)}"/>'
        f'<wp:cNvGraphicFramePr>'
        f'<a:graphicFrameLocks noChangeAspect="1"/>'
        f'</wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic>'
        f'<pic:nvPicPr>'
        f'<pic:cNvPr id="{cnvpr_id}" name="{esc(fn)}" descr="{esc(descr)}"/>'
        f'<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill>'
        f'<pic:spPr bwMode="auto">'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:ln w="6350"><a:solidFill><a:srgbClr val="CBD5E1"/></a:solidFill></a:ln>'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )


def make_booktabs_table(headers, rows, widths, aligns, sz_hp=22, pad_h=40):
    assert sum(widths) == TEXT_W, f"Width sum {sum(widths)} != {TEXT_W}"
    ncols = len(headers)
    grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def row_xml(vals, is_hdr=False, is_subhdr=False, fill=None):
        hdr_tag = "<w:tblHeader/>" if is_hdr else ""
        if is_subhdr:
            return (
                f'<w:tr><w:trPr><w:cantSplit/></w:trPr>'
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{TEXT_W}" w:type="dxa"/>'
                f'<w:gridSpan w:val="{ncols}"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="EEF2F7"/>'
                f'<w:tcMar><w:top w:w="22" w:type="dxa"/><w:left w:w="{pad_h}" w:type="dxa"/>'
                f'<w:bottom w:w="22" w:type="dxa"/><w:right w:w="{pad_h}" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="8" w:after="8" w:line="216" w:lineRule="auto"/>'
                f'<w:jc w:val="left"/></w:pPr>'
                f'{make_run_xml(vals[0], sz_hp=sz_hp, bold=True, italic=True, font="Times New Roman")}'
                f'</w:p></w:tc></w:tr>'
            )
        tcs = []
        for ci, val in enumerate(vals):
            bdr = (
                '<w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" w:color="334155"/></w:tcBorders>'
                if is_hdr else ""
            )
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
            jc = "center" if is_hdr else aligns[ci]
            kn = "<w:keepNext/>" if is_hdr else ""
            tcs.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{widths[ci]}" w:type="dxa"/>'
                f'{bdr}{shd}'
                f'<w:tcMar><w:top w:w="18" w:type="dxa"/><w:left w:w="{pad_h}" w:type="dxa"/>'
                f'<w:bottom w:w="18" w:type="dxa"/><w:right w:w="{pad_h}" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr>{kn}<w:spacing w:before="4" w:after="4" w:line="216" w:lineRule="auto"/>'
                f'<w:jc w:val="{jc}"/></w:pPr>'
                f'{make_run_xml(val, sz_hp=sz_hp, bold=is_hdr, font="Times New Roman")}'
                f'</w:p></w:tc>'
            )
        return f'<w:tr><w:trPr><w:cantSplit/>{hdr_tag}</w:trPr>{"".join(tcs)}</w:tr>'

    body_rows = [row_xml(headers, is_hdr=True, fill="F2F4F7")]
    data_idx = 0
    for rv in rows:
        if isinstance(rv, tuple) and rv[0] == "__SUB__":
            body_rows.append(row_xml([rv[1]], is_subhdr=True))
            data_idx = 0
        else:
            body_rows.append(row_xml(rv, is_hdr=False, fill=("FAFAFA" if data_idx % 2 == 1 else None)))
            data_idx += 1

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
    last_tr = tbl_r1.findall(q(W, "tr"))[-1]
    new_tr = copy.deepcopy(last_tr)
    tcs = new_tr.findall(q(W, "tc"))
    assert len(tcs) == len(values) == 4
    n_existing = len(tbl_r1.findall(q(W, "tr")))
    use_zebra = (n_existing % 2 == 1)
    for tc, val in zip(tcs, values):
        tcpr = tc.find(q(W, "tcPr"))
        if tcpr is not None:
            for shd in tcpr.findall(q(W, "shd")):
                tcpr.remove(shd)
            if use_zebra:
                tcpr.append(xml_el(f'<w:shd {NSMAP} w:val="clear" w:color="auto" w:fill="FAFAFA"/>'))
        ps = tc.findall(q(W, "p"))
        for p in ps[1:]:
            tc.remove(p)
        p0 = ps[0]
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
    new_pngs = [
        "fig2_r2f_gui_tab5_10mm_mesh.png",
        "fig2_r2f_gui_tab6_nodes_full10.png",
        "fig2_r2f_gui_tab6_nodes_consec.png",
        "fig2_r2f_gui_tab7_prop_10mm_both.png",
        "fig2_r2f_gui_tab7_prop_10mm_cum.png",
        "fig2_r2f_gui_tab6_nodes_toff25_j25.png",
        "fig2_r2f_gui_tab7_prop_20mm_51pts.png",
        "fig2_r2f_gui_tab7_prop_50mm_fast.png",
    ]
    for fn in new_pngs:
        fp = os.path.join(FIG_DIR, fn)
        assert os.path.isfile(fp), f"Missing captured PNG: {fp}"

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        all_files = {info.filename: (info, zin.read(info.filename)) for info in zin.infolist()}

    doc_root = etree.fromstring(all_files["word/document.xml"][1])
    rels_root = etree.fromstring(all_files["word/_rels/document.xml.rels"][1])
    ct_root = etree.fromstring(all_files["[Content_Types].xml"][1])

    body = doc_root.find(q(W, "body"))
    children = list(body)

    rev_el = None
    r1_hdr_el = None
    r4_hdr_el = None
    for el in children:
        if el.tag == q(W, "p"):
            t = wtext(el).strip()
            if t == "REVISION":
                rev_el = el
            elif t.startswith("R.1 Updated Program Screenshots"):
                r1_hdr_el = el
            elif t.startswith("R.4 Dedicated Firing-Frequency Plot"):
                r4_hdr_el = el
    assert rev_el is not None, "REVISION heading not found"
    assert r1_hdr_el is not None, "Section R.1 heading not found"
    assert r4_hdr_el is not None, "Section R.4 heading not found"

    sect_pr = body.find(q(W, "sectPr"))
    assert sect_pr is not None

    rev_idx = children.index(rev_el)
    r1_idx = children.index(r1_hdr_el)
    sect_idx = children.index(sect_pr)

    # Snapshot SHA-256 of EVERY non-listing pre-REVISION element and ALL Section R.1..R.4 elements
    pre_rev_non_listings_before = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in children[:rev_idx]
        if not (el.tag == q(W, "tbl") and is_listing_table(el))
    ]
    r1_r4_before = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in children[r1_idx:sect_idx]
    ]

    # Step 1: Update & verify ALL 9 Section 2.2 code listing tables
    listing_tbls = update_and_verify_listings(body)

    pre_rev_non_listings_after = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in list(body)[: list(body).index(rev_el)]
        if el not in listing_tbls
    ]
    assert pre_rev_non_listings_before == pre_rev_non_listings_after, "Pre-REVISION non-listing mismatch!"
    print(f"Verified {len(pre_rev_non_listings_after)} untouched pre-REVISION blocks byte-for-byte identical.")

    # Step 2: Update REVISION intro range & append ISS-128 to Table R.1
    cur_rev_idx = list(body).index(rev_el)
    tbl_r1 = None
    for el in list(body)[cur_rev_idx + 1 :]:
        if el.tag == q(W, "tbl"):
            tbl_r1 = el
            break
        for t in el.iter(q(W, "t")):
            if t.text and "ISS-120 to ISS-127" in t.text:
                t.text = t.text.replace("ISS-120 to ISS-127", "ISS-120 to ISS-128")
    assert tbl_r1 is not None, "Table R.1 not found"

    clone_r1_row(tbl_r1, [
        "Round-2f Demo 2 revisions (2026-12-16)",
        "Synchronize full-axon passive 3D mesh (matching HH Simulation slide 11) with six stacked per-dx node traces and dense multi-node propagation plots, remove all delay/lag labels, dim inactive pulse-only rows in Tab 5 when Tab 1 APG drives x = 0, and document t_off/Jin variations plus speed-dt tightening and non-uniform peak dynamics.",
        "Upgraded to UI v5.2 (8 tabs, 24 TeeCharts, 73 series): set default passive cable to L = 10.0 mm (a = 50 um, dx = 0.40 mm, 26 nodes, FTCS r = 0.4414), rendered full-axon vivid red 3D wireframe mesh (Azimuth 30, Elevation 45, up to 65 x-nodes), added Tab 6 (6. APP Nodes (6x dx)) with six stacked red node TeeCharts beside the full-height 3D mesh, shifted propagation analysis to Tab 7 (26-node 10 mm and 51-node 20/50 mm sweeps, zero delay/lag terms), dimmed the 5 inactive pulse-only rows in Tab 5 vleAPP at ~40% contrast when APG drive is active, extended HHModel.pas and TestHH.dpr (93 lines, crosscheck 53/53 PASS), remapped all 9 Section 2.2 listings (0 mismatches), captured 8 authentic Delphi 13 CE screenshots, and appended Section R.5 (Tables R.10 to R.12, Figures R.19 to R.26).",
        "Section 2.2 listings, Section R.5, Tables R.10-R.12, Figs. R.19-R.26, ISS-128",
    ])

    # Allocate new rIds and unique positive 32-bit docPr/cNvPr IDs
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
    cur_id = 950001

    def alloc_id():
        nonlocal cur_id
        while cur_id in used_ids:
            cur_id += 1
        used_ids.add(cur_id)
        return cur_id

    rid_for = {}
    new_media = {}
    for fn in new_pngs:
        rid = f"rId{next_rid}"
        next_rid += 1
        rel = etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{fn}")
        rid_for[fn] = rid
        new_media[f"word/media/{fn}"] = open(os.path.join(FIG_DIR, fn), "rb").read()

    # Step 3: Append Section R.5 immediately before sectPr
    r5_nodes = [
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="Heading2"/>'
            f'<w:keepNext/>'
            f'<w:pageBreakBefore/>'
            f'<w:spacing w:before="60" w:after="50"/>'
            f'</w:pPr>{make_run_xml("R.5 Demo 2 Revisions: Full-Axon Passive 3D Mesh, Dedicated Six-Node Stacked View, Dense Propagation Sweeps, Dimmed Editor Rows, and Speed-Uniformity Analysis (UI v5.2)", sz_hp=26, bold=True)}</w:p>'
        ),
        make_body_para(
            "Following the second demonstration review (14/12/2026 and 16/12/2026), I upgraded the Delphi 13 CE simulator to UI v5.2 (ISS-128, 8 tabs, 24 TeeCharts, 73 series) while preserving Sections R.1 to R.4 untouched. The passive-first pipeline now links Tab 1 (1. APG (RK4)), Tab 5 (5. APP (Cable Propagation)), a newly added Tab 6 (6. APP Nodes (6x dx)), and Tab 7 (7. APP Propagation (dx)) to the same active full-axon passive RC cable (default L = 10.0 mm, a = 50 um, h = dx = 0.40 mm, 26 nodes / 25 segments, k = 0.01 ms, explicit FTCS r = 0.4414 <= 0.5, lambda = 3.229 mm, L / lambda = 3.10). Both Tab 5 and Tab 6 render a vivid red wireframe 3D mesh (RGB(216, 30, 30) on white fill, Azimuth 30 deg, Elevation 45 deg, up to 65 spatial nodes and 180 time slices, boxed Full axon legend) mirroring the reference HH Simulation lecture layout. Tab 6 pairs six vertically stacked red vm (mV) vs time (ms) TeeCharts (chtNode1 to chtNode6, auto-scaled Y-axis per node, framed right-aligned position legend, synchronized time zoom) beside the full-height 3D mesh, with a combo selector switching between Full axon (0.00 to 10.00 mm, Figure R.20) and Consecutive 6 nodes (0.00 to 2.00 mm in 0.40 mm steps, Figure R.21). In Tab 5, vleAPP now dynamically dims (~40% contrast, read-only via IsAPPParamActive, UpdateAPPEditorState, and vleAPPDrawCell) the five pulse-only rows (Stimulus Jin, Stimulus duration, Stimulated length, Number of current pulses, and Pulse interval) whenever APG waveform (tab 1) drives x = 0 (Figure R.19), and dims Passive gm when Active (HH membrane) is selected, restoring editability immediately upon mode change. Every occurrence of delay, lag, or latency was purged from all visible UI titles, axes, legends, and memos. In HHModel.pas (1,340 lines), ChooseCableDxSweepMm was extended with exact-divisor grids for L = 10 mm and L = 20 mm; TestHH.dpr (93 CRLF lines, FPC x87 identical to SSE2) and crosscheck.py (53/53 PASS, max |dt_peak| error 0.00030 ms) verify all new probes, and all nine Section 2.2 listings were regenerated or remapped against Unit1.pas (4,478 lines, 0 mismatches).",
            style="FirstParagraph",
            space_before=12,
            space_after=45,
        ),
        make_body_para(
            "Tab 1 duration (t_off) and current (Jin) coupling plus non-uniform spike peak height over time. Because Tab 5 imposes the live Tab 1 soma waveform Vm(0, t) as the Dirichlet boundary condition at x = 0, changing t_off (10, 25, 61 ms) or Jin (-10, -25, -40 uA/cm2, or Lecturer staircase) immediately reshapes the number of propagating waves (1 to 7 spikes within the 60 ms cable window, Table R.11A) and inter-spike spacing across Tab 5, the six Tab 6 node strips, and the 3D mesh (Figure R.24 for Step -25 uA/cm2, t_off = 25 ms). Crucially, the passive cable parameters alone set spatial attenuation (A(10 mm) = 4.7%, Vpeak(10 mm) = -65.05 to -64.97 mV) and distal boundary timing (dt_end = 0.011 ms). Addressing the 16/12 review point on non-uniform peak amplitude over time: the first spike at x = 0 always towers above subsequent waves (35.26 vs 25.85 mV at -10 uA/cm2; 36.65 vs 18.55 mV at -25 uA/cm2; 37.49 vs 11.26 mV at -40 uA/cm2) because Wave 1 fires from complete resting recovery (h0 = 0.596, n0 = 0.318), whereas Waves 2..N fire during the relative refractory period before Na+ inactivation (h) fully recovers and while K+ activation (n) remains elevated. Linearity of the passive RC cable preserves this peak-height drop uniformly at every downstream node and 3D ridge.",
            style="BodyText1",
            space_before=12,
            space_after=45,
        ),
        make_body_para(
            "Dense multi-node propagation curves and speed-versus-dt mechanics. On Tab 7, the default L = 10 mm passive sweep yields 26 nodes (25 segments, Figures R.22 and R.23), while the L = 20 mm (a = 50 um, Figure R.25) and L = 50 mm (a = 238 um, Figure R.26) presets yield 51 dense points (50 segments) across five overlaid dx curves. Addressing the 16/12 propagation-speed relationship (higher propagation speed tightens dt so peaks advance faster rightward): enlarging axon radius a from 5 um (v_reg = 1.24 m/s) to 50 um (4.31 m/s at 10 mm, 4.69 m/s at 20 mm) and 238 um (10.34 m/s at 50 mm) increases diffusivity D = a / (2 Ri Cm) proportionally, compressing per-millimeter propagation interval dt/mm from 0.81 to 0.23 and 0.097 ms/mm (Table R.11C). Along any finite passive cable (Table R.12), dt_seg also compresses steeply near the sealed distal end (dv/dx = 0) because reflected axial current charges the terminal membrane almost synchronously, driving dt_seg down from 0.102 ms (0 -> 0.40 mm) to 0.0112 ms (9.60 -> 10.00 mm, apparent v_end = 35.58 m/s; 67.85 m/s at 50 mm) while passive peak amplitude still collapses electrotonically to 4.7% at 10 mm and 0.1% at 50 mm.",
            style="BodyText1",
            space_before=12,
            space_after=45,
        ),
        make_caption_para(
            "Table R.10.",
            "Cross-reference of the eight authentic Delphi 13 CE (UI v5.2) screenshots documenting dimmed Tab 5 pulse rows, full-axon red 3D mesh, Tab 6 six-node stacked views, Tab 1 t_off/Jin burst coupling, and 26-node / 51-node Tab 7 propagation sweeps (ISS-128).",
            space_before=20, space_after=20, keep_next=True,
        ),
        make_booktabs_table(
            ["Figure", "Filename (Report/source/fig/)", "Verified Delphi 13 CE (UI v5.2) GUI State Captured"],
            [
                ["Fig. R.19", "fig2_r2f_gui_tab5_10mm_mesh.png", "Tab 5 (5. APP (Cable Propagation)) on default passive L = 10.0 mm (26 nodes, a = 50 um, dx = 0.40 mm): 5 pulse-only editor rows dimmed at ~40% contrast, decaying traces (35.26 to -65.05 mV, 4.7%), and vivid red full-axon 3D mesh (Az 30, El 45)."],
                ["Fig. R.20", "fig2_r2f_gui_tab6_nodes_full10.png", "Tab 6 (6. APP Nodes (6x dx)) in Full axon mode (0.00, 2.00, 4.00, 6.00, 8.00, 10.00 mm): six stacked auto-scaled red vm(t) charts beside the full-height red 3D mesh mirroring HH Simulation slide 11."],
                ["Fig. R.21", "fig2_r2f_gui_tab6_nodes_consec.png", "Tab 6 switched to Consecutive 6 nodes (0.00, 0.40, 0.80, 1.20, 1.60, 2.00 mm): proximal 6x dx strips matching slide 11 coordinates while the right 3D mesh displays the complete 0..10 mm axon."],
                ["Fig. R.22", "fig2_r2f_gui_tab7_prop_10mm_both.png", "Tab 7 (7. APP Propagation (dx)) on L = 10.0 mm (26 nodes, 4 dx curves 0.40*..2.00 mm) in Both t(x) and dt(x) mode: zero delay/lag wording, dense 26-point curves, v_reg = 4.31 m/s, dt_end = 0.011 ms."],
                ["Fig. R.23", "fig2_r2f_gui_tab7_prop_10mm_cum.png", "Tab 7 on L = 10.0 mm switched to Cumulative dt(x) from (0, 0): four overlaid dx curves rising monotonically from (0, 0) to 2.199 ms (dx = 0.40 mm*) through 2.105 ms (dx = 2.00 mm)."],
                ["Fig. R.24", "fig2_r2f_gui_tab6_nodes_toff25_j25.png", "Tab 6 driven by Tab 1 Step -25 uA/cm2, t_off = 25 ms: three rapid spikes (36.65, 18.55, 17.38 mV) cleanly illustrating Wave 1 vs Wave 2..3 non-uniformity and pulse-duration cutoff across all 6 strips and 3D mesh."],
                ["Fig. R.25", "fig2_r2f_gui_tab7_prop_20mm_51pts.png", "Tab 7 on Fixed L = 20 mm (51 nodes, a = 50 um, dx = 0.40 mm*): five overlaid dx curves (0.40..4.00 mm), 50 segments across 0..20 mm, v_reg = 4.69 m/s, dt_tot = 4.206 ms, A(20 mm) = 0.2%."],
                ["Fig. R.26", "fig2_r2f_gui_tab7_prop_50mm_fast.png", "Tab 7 on Fixed L = 50 mm (51 nodes, a = 238 um, dx = 1.00 mm*): faster propagation (v_reg = 10.34 m/s, tighter dt ~0.10 ms/mm, dt_end = 0.015 ms, v_end = 67.85 m/s) across 50 segments."],
            ],
            [940, 3440, 4646],
            ["center", "left", "left"],
            sz_hp=22,
            pad_h=38,
        ),
        # Page break -> Table R.11
        make_caption_para(
            "Table R.11.",
            "Verified passive RC propagation metrics in UI v5.2 (k = 0.01 ms, explicit FTCS except CN row): (A) Tab 1 t_off and Jin variations driving default L = 10.0 mm (a = 50 um, dx = 0.40 mm, 26 nodes, AP count inside 60 ms cable window), (B) L = 10.0 mm exact-divisor dx sweep, and (C) dense 51-node speed comparison across L = 20 mm (a = 50 um) and L = 50 mm (a = 238 um).",
            space_before=15, space_after=20, keep_next=True, page_break_before=True,
        ),
        make_booktabs_table(
            ["Condition / Sweep", "APs / N", "r / Vp1", "Vp2 / VpL", "A(L) %", "dt_tot (ms)", "dt_end (ms)", "v_reg (m/s)", "v_end (m/s)"],
            [
                ("__SUB__", "A. Tab 1 APG t_off and Jin coupling into L = 10.0 mm passive cable (N = 26, r = 0.4414; cols 3-4: Vp1 and Vp2 in mV)"),
                ["Step -10, t_off = 10 ms", "1 AP", "35.26", "n/a", "4.7", "2.199", "0.011", "4.31", "35.58"],
                ["Step -10, t_off = 25 ms", "2 APs", "35.26", "25.85", "4.7", "2.199", "0.011", "4.31", "35.58"],
                ["Step -10, t_off = 61 ms*", "4 APs", "35.26", "25.85", "4.7", "2.199", "0.011", "4.31", "35.58"],
                ["Step -25, t_off = 25 ms", "3 APs", "36.65", "18.55", "4.7", "2.234", "0.011", "4.25", "35.58"],
                ["Step -25, t_off = 61 ms", "6 APs", "36.65", "18.55", "4.7", "2.234", "0.011", "4.25", "35.58"],
                ["Step -40, t_off = 61 ms", "7 APs", "37.49", "11.26", "4.7", "2.256", "0.011", "4.21", "35.58"],
                ["Lecturer staircase", "3 APs", "34.06", "28.65", "4.7", "2.171", "0.011", "4.36", "35.57"],
                ("__SUB__", "B. L = 10.0 mm exact-divisor multi-dx sweep (a = 50 um, Step -10; cols 3-4: r = Dk/h2 and Vp(L) in mV)"),
                ["dx = 0.20 mm (CN only)", "N = 51", "1.7655", "-65.05", "4.7", "2.195", "0.003", "4.30", "70.93"],
                ["dx = 0.40 mm* (FTCS)", "N = 26", "0.4414", "-65.05", "4.7", "2.199", "0.011", "4.31", "35.58"],
                ["dx = 0.50 mm (FTCS)", "N = 21", "0.2825", "-65.05", "4.7", "2.197", "0.018", "4.32", "28.52"],
                ["dx = 1.00 mm (FTCS)", "N = 11", "0.0706", "-65.05", "4.7", "2.179", "0.069", "4.40", "14.58"],
                ["dx = 2.00 mm (FTCS)", "N = 6", "0.0177", "-64.92", "4.8", "2.105", "0.248", "4.63", "8.06"],
                ("__SUB__", "C. Dense 51-node passive presets: speed vs dt tightening (Step -10; cols 3-4: r = Dk/h2 and Vp(L) in mV)"),
                ["L = 20 mm, dx = 0.40* (a=50)", "N = 51", "0.4414", "-69.84", "0.2", "4.206", "0.011", "4.69", "35.58"],
                ["L = 20 mm, dx = 1.00 (a=50)", "N = 21", "0.0706", "-69.84", "0.2", "4.161", "0.068", "4.75", "14.68"],
                ["L = 50 mm, dx = 1.00* (a=238)", "N = 51", "0.3362", "-69.94", "0.1", "4.802", "0.015", "10.34", "67.85"],
                ["L = 50 mm, dx = 2.00 (a=238)", "N = 26", "0.0840", "-69.94", "0.1", "4.764", "0.058", "10.44", "34.72"],
            ],
            [2480, 740, 820, 820, 700, 900, 860, 860, 846],
            ["left", "center", "right", "right", "right", "right", "right", "right", "right"],
            sz_hp=22,
            pad_h=22,
        ),
        # Page break -> Table R.12
        make_caption_para(
            "Table R.12.",
            "Selected node-by-node passive propagation probes for the default L = 10.0 mm full-axon mesh (a = 50 um, dx = 0.40 mm, 26 nodes, Step -10 uA/cm2, Figs. R.19 to R.23) and the high-speed L = 50.0 mm comparison (a = 238 um, dx = 1.00 mm, 51 nodes, Fig. R.26).",
            space_before=15, space_after=20, keep_next=True, page_break_before=True,
        ),
        make_booktabs_table(
            ["Node", "x (mm)", "Vpeak (mV)", "Amp (mV)", "A(x) (%)", "t_peak (ms)", "dt_seg (ms)", "dt_cum (ms)", "v_seg (m/s)"],
            [
                ("__SUB__", "A. Default passive L = 10.0 mm (a = 50 um, dx = 0.40 mm, 26 nodes, lambda = 3.229 mm)"),
                ["N0 (In)", "0.00", "35.26", "105.26", "100.0", "3.136", "input", "0.000", "input"],
                ["N1", "0.40", "17.34", "87.34", "83.0", "3.238", "0.1018", "0.102", "3.93"],
                ["N2", "0.80", "3.39", "73.39", "69.7", "3.340", "0.1028", "0.205", "3.89"],
                ["N3", "1.20", "-7.89", "62.11", "59.0", "3.437", "0.0967", "0.301", "4.14"],
                ["N4", "1.60", "-17.19", "52.81", "50.2", "3.530", "0.0928", "0.394", "4.31"],
                ["N5", "2.00", "-24.94", "45.06", "42.8", "3.620", "0.0905", "0.485", "4.42"],
                ["N10", "4.00", "-48.94", "21.06", "20.0", "4.061", "0.0880", "0.926", "4.54"],
                ["N15", "6.00", "-59.64", "10.36", "9.8", "4.532", "0.1015", "1.396", "3.94"],
                ["N20", "8.00", "-63.99", "6.01", "5.7", "5.074", "0.1019", "1.938", "3.93"],
                ["N23", "9.20", "-64.89", "5.11", "4.9", "5.290", "0.0542", "2.155", "7.37"],
                ["N24", "9.60", "-65.01", "4.99", "4.7", "5.324", "0.0333", "2.188", "12.00"],
                ["N25 (End)", "10.00", "-65.05", "4.95", "4.7", "5.335", "0.0112", "2.199", "35.58"],
                ("__SUB__", "B. High-speed passive L = 50.0 mm (a = 238 um, dx = 1.00 mm, 51 nodes, lambda = 7.045 mm)"),
                ["N0 (In)", "0.00", "35.26", "105.26", "100.0", "3.136", "input", "0.000", "input"],
                ["N10", "10.00", "-53.04", "16.96", "16.1", "4.185", "0.0990", "1.049", "10.10"],
                ["N20", "20.00", "-66.69", "3.31", "3.1", "5.160", "0.0962", "2.024", "10.39"],
                ["N30", "30.00", "-69.32", "0.68", "0.6", "6.092", "0.0909", "2.957", "11.00"],
                ["N40", "40.00", "-69.85", "0.15", "0.1", "7.043", "0.1047", "3.907", "9.55"],
                ["N50 (End)", "50.00", "-69.94", "0.06", "0.1", "7.938", "0.0147", "4.802", "67.85"],
            ],
            [1100, 820, 1020, 1020, 920, 1060, 1040, 1040, 1006],
            ["center", "right", "right", "right", "right", "right", "right", "right", "right"],
            sz_hp=22,
            pad_h=24,
        ),
        # Page break -> Figures R.19 and R.20
        make_image_para(
            rid_for["fig2_r2f_gui_tab5_10mm_mesh.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab5_10mm_mesh.png"),
            "Tab 5 APP default passive 10 mm red 3D mesh and dimmed pulse-only rows in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.19.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of tab 5 (5. APP (Cable Propagation)) on the default passive RC cable (L = 10.0 mm, a = 50 um, h = 0.40 mm, 26 nodes, explicit FTCS r = 0.4414) driven by Tab 1 Step current (-10 uA/cm2): the five pulse-only rows in vleAPP are dimmed to ~40% contrast and locked read-only while APG waveform (tab 1) is selected, the top charts display passive decay from 35.26 to -65.05 mV (4.7% retention), and the bottom panel renders the vivid red full-axon 3D mesh (Azimuth 30 deg, Elevation 45 deg) with a boxed Full axon legend.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2f_gui_tab6_nodes_full10.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab6_nodes_full10.png"),
            "Tab 6 APP Nodes 6x dx full-axon stacked red charts and 3D mesh in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.20.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of the newly added tab 6 (6. APP Nodes (6x dx)) in Full axon mode (0.00, 2.00, 4.00, 6.00, 8.00, and 10.00 mm): six vertically stacked red vm (mV) vs time (ms) TeeCharts with auto-scaled Y-axes and framed right-aligned position legends on the left alongside the full-height red 3D mesh on the right, mirroring the reference HH Simulation lecture slide while highlighting the taller Wave 1 peak (35.26 mV) relative to Waves 2 to 4 (25.85 to 24.16 mV).",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.21 and R.22
        make_image_para(
            rid_for["fig2_r2f_gui_tab6_nodes_consec.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab6_nodes_consec.png"),
            "Tab 6 APP Nodes 6x dx consecutive 0..2.00 mm mode in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.21.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of tab 6 (6. APP Nodes (6x dx)) switched to Consecutive 6 nodes (0, dx, 2dx, 3dx, 4dx, 5dx): the left stack displays the exact six proximal coordinates 0.00, 0.40, 0.80, 1.20, 1.60, and 2.00 mm (peaks decaying from 35.26 to -24.94 mV, 42.8% retention) while the right canvas preserves the complete 0..10.00 mm red 3D mesh.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2f_gui_tab7_prop_10mm_both.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab7_prop_10mm_both.png"),
            "Tab 7 APP Propagation 10 mm 26 nodes Both t(x) and dt(x) in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.22.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of tab 7 (7. APP Propagation (dx)) on the default passive L = 10.0 mm run (26 nodes, 25 segments) with Top-right Y-axis set to Both t(x) and dt(x) [active dx]: zero delay/lag wording across all chart titles and axes, four stable FTCS dx overlays (0.40*, 0.50, 1.00, and 2.00 mm), parallel rising t(x) (3.136 to 5.335 ms) and dt(x) (0.000 to 2.199 ms), and sealed-end dt_seg drop to 0.011 ms (v_end = 35.58 m/s, v_reg = 4.31 m/s).",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.23 and R.24
        make_image_para(
            rid_for["fig2_r2f_gui_tab7_prop_10mm_cum.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab7_prop_10mm_cum.png"),
            "Tab 7 APP Propagation 10 mm Cumulative dt(x) overlay in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.23.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of tab 7 (7. APP Propagation (dx)) on the L = 10.0 mm passive run switched to Cumulative dt(x) from (0, 0): all four stable dx curves (0.40*, 0.50, 1.00, and 2.00 mm) originate cleanly at (0, 0) and converge closely along the 10 mm span (dt_tot = 2.199, 2.197, 2.179, and 2.105 ms; v_reg = 4.31 to 4.63 m/s), confirming spatial grid convergence.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2f_gui_tab6_nodes_toff25_j25.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab6_nodes_toff25_j25.png"),
            "Tab 6 APP Nodes driven by Tab 1 Step -25 uA/cm2 t_off=25 ms in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.24.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of tab 6 (6. APP Nodes (6x dx)) driven by a modified Tab 1 protocol (Step -25.0 uA/cm2, t_off = 25 ms): shortening t_off terminates firing after 25 ms while raising |Jin| compresses the inter-spike interval to 11.08 ms (3 rapid spikes, peaks 36.65, 18.55, and 17.38 mV), making both the duration cutoff and Wave 1 vs Wave 2..3 relative-refractory peak drop immediately visible across all six node strips and the 3D mesh.",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.25 and R.26
        make_image_para(
            rid_for["fig2_r2f_gui_tab7_prop_20mm_51pts.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab7_prop_20mm_51pts.png"),
            "Tab 7 APP Propagation 20 mm 51 nodes in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.25.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of tab 7 (7. APP Propagation (dx)) on the Fixed L = 20 mm preset (51 nodes, a = 50 um, dx = 0.40 mm*): five stable FTCS dx overlays (0.40*, 0.50, 1.00, 2.00, and 4.00 mm) resolve 50 segments across 0..20 mm, displaying a steady interior velocity plateau (~4.3 to 4.7 m/s, v_reg = 4.69 m/s) before the distal sealed-end drop (dt_end = 0.011 ms, v_end = 35.58 m/s, A(20 mm) = 0.2%).",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2f_gui_tab7_prop_50mm_fast.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2f_gui_tab7_prop_50mm_fast.png"),
            "Tab 7 APP Propagation 50 mm 51 nodes a=238 um fast speed in Delphi 13 CE UI v5.2",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.26.",
            "Authentic Delphi 13 CE screenshot (UI v5.2) of tab 7 (7. APP Propagation (dx)) on the Fixed L = 50 mm preset (51 nodes, a = 238 um, dx = 1.00 mm*, five FTCS curves 1.00*..10.00 mm): enlarging axon radius raises diffusivity D to 0.33616 cm2/ms and regression velocity to v_reg = 10.34 m/s, tightening per-millimeter propagation interval dt/mm to ~0.097 ms/mm (dt_tot = 4.802 ms across 50 mm, dt_end = 0.015 ms, v_end = 67.85 m/s) so peaks advance faster rightward across the cable.",
            space_before=20, space_after=40,
        ),
    ]

    insert_pos = list(body).index(sect_pr)
    for off, nd in enumerate(r5_nodes):
        body.insert(insert_pos + off, nd)

    # Verify Sections R.1, R.2, R.3, and R.4 remained byte-for-byte identical
    new_r1_idx = list(body).index(r1_hdr_el)
    r1_r4_after = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in list(body)[new_r1_idx : new_r1_idx + len(r1_r4_before)]
    ]
    assert r1_r4_before == r1_r4_after, "Section R.1..R.4 digest mismatch!"
    print(f"Verified {len(r1_r4_after)} Section R.1 + R.2 + R.3 + R.4 elements byte-for-byte identical.")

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
    assert all(0 < x < 2**31 for x in docpr_ids + nonzero_cnvpr), "Out-of-range id"

    new_txt = wtext(doc_root)
    assert new_txt.count("\u2014") == 0, "Em dash found!"
    assert new_txt.count("\u2013") == 0, "En dash found!"

    defs = [
        e.get("Extension").lower() for e in ct_root
        if etree.QName(e).localname == "Default"
    ]
    assert len(defs) == len(set(defs)), f"Duplicate Default extensions: {defs}"

    out_doc = etree.tostring(doc_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    out_rels = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)

    final_names = set(all_files.keys()) | set(new_media.keys())
    for rel in rels_root:
        if rel.get("TargetMode") != "External":
            t = "word/" + rel.get("Target", "").lstrip("/")
            assert t in final_names, f"Broken relationship target: {t}"

    tmp = DST_DOCX + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for fn, (info, data) in all_files.items():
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
    print(f"Embedded {len(new_media)} new authentic Delphi 13 CE (UI v5.2) screenshots into Section R.5.")
    print(f"Wrote {DST_DOCX} ({os.path.getsize(DST_DOCX):,} B, MD5={md5})")


if __name__ == "__main__":
    main()

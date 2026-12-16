"""Patch rev2e (ISS-127, UI v4.9): update shifted Section 2.2 Pascal code listings
against live HHModel.pas (1,322 lines) and Unit1.pas (4,062 lines), preserve all
untouched pre-REVISION blocks plus Sections R.1, R.2, and R.3 byte-for-byte,
append the ISS-127 tracking row to Table R.1, and append Section R.4 covering:
  - Dedicated side-by-side firing frequency plot f = 1000 / ISI vs |Jin| on Tab 4
    (4. C-F Converter (Jin vs ISI & Freq), gpISITop + chtISIFreq)
  - Explicit mathematical equations on Tab 6 Y-axis titles:
    dt = t_j - t_(j-1) (ms) and dt = t - t0 (ms) (and Time t(x) and dt = t - t0)
  - 3D mesh passive attenuation at L = 4.0 mm (a = 50 um, h = 0.40 mm, 11 nodes,
    Yaw 43 deg, Pitch 25 deg) comparing Tab 1 Step current (-10 uA/cm2) vs
    Lecturer staircase (-5 / -10 / -20 / 0 uA/cm2)
  - Tables R.7 to R.9 (explicit 11 pt Times New Roman) covering screenshot index,
    axon length sweep (L = 2.0 to 10.0 mm + 50.0 mm) plus L = 4.0 mm multi-dx
    sweep across both APG protocols, and node-by-node 11-node comparison
  - Figures R.11 to R.18 (8 authentic Delphi 13 CE UI v4.9 captures, 2 per page)

Reads strictly from Claude outputs/a1_r2e_backup/ so every run is idempotent.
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
BACKUP_ROOT = os.path.join(REPO, "Claude outputs", "a1_r2e_backup")

DOCX_NAME = "5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx"
SRC_DOCX = os.path.join(BACKUP_ROOT, DOCX_NAME)
DST_DOCX = os.path.join(A1_DIR, "Report", DOCX_NAME)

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
    hh_lines = read_ascii_lines(NEW_HH)
    old_u1, new_u1 = read_ascii_lines(OLD_U1), read_ascii_lines(NEW_U1)
    eq_lines = read_ascii_lines(EQ_PAS)
    mp_u1 = build_line_map(old_u1, new_u1)

    regen_u1_headers = [
        "procedure TForm1.btnRunISIClick(",
        "procedure TForm1.btnClearISIClick(",
        "procedure TForm1.PlotPropagationCharts;",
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

    u1_renum, markers_renum = 0, 0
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
                    h = same(hh_lines, it["n"], it["code"])
                    e = same(eq_lines, it["n"], it["code"])
                    if u and not h and not e:
                        votes_u += 1
                    elif h and not u and not e:
                        votes_h += 1
                    elif e and not u and not h:
                        votes_e += 1
            if not (votes_u > votes_h and votes_u >= votes_e):
                continue

            for it in items:
                if "n" in it:
                    old_n = it["n"]
                    assert old_n in mp_u1, f"Unmapped U1 line {old_n}: {it['code']!r}"
                    new_n = mp_u1[old_n]
                    m = re.fullmatch(r"(\s*)(\d+)(\s+)", it["t"].text)
                    width = max(len(m.group(1)) + len(m.group(2)), len(str(new_n)))
                    it["t"].text = str(new_n).rjust(width) + m.group(3)
                    u1_renum += 1
                elif "loose" in it and "omitted" in (it["loose"].text or ""):
                    def sub_rng(mo):
                        nonlocal markers_renum
                        a, b = int(mo.group(1)), int(mo.group(2))
                        na = mp_u1.get(a, a)
                        nb = mp_u1.get(b, b)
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
                if not (same(hh_lines, n, code) or same(new_u1, n, code) or same(eq_lines, n, code)):
                    mismatches.append((ti, n, code))
                verified_lines += 1
    assert not mismatches, f"Listing mismatches ({len(mismatches)}): {mismatches[:5]}"
    print(
        f"Code listings updated: {len(regenerated)} regenerated ({regenerated}), "
        f"{u1_renum} Unit1 lines remapped, {markers_renum} omitted markers updated; "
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


def make_caption_para(label, body_text, space_before=30, space_after=60, keep_next=False):
    kn = "<w:keepNext/>" if keep_next else ""
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:pStyle w:val="Compact"/>{kn}'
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
        "fig2_r2e_gui_tab4_cf_freq.png",
        "fig2_r2e_gui_tab1_step.png",
        "fig2_r2e_gui_tab5_mesh_step_4mm.png",
        "fig2_r2e_gui_tab6_prop_step_4mm.png",
        "fig2_r2e_gui_tab1_staircase.png",
        "fig2_r2e_gui_tab5_mesh_stair_4mm.png",
        "fig2_r2e_gui_tab6_prop_stair_4mm.png",
        "fig2_r2e_gui_tab6_prop_step_4mm_both.png",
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
    r3_hdr_el = None
    for el in children:
        if el.tag == q(W, "p"):
            t = wtext(el).strip()
            if t == "REVISION":
                rev_el = el
            elif t.startswith("R.1 Updated Program Screenshots"):
                r1_hdr_el = el
            elif t.startswith("R.3 Kloter 2 Revision"):
                r3_hdr_el = el
    assert rev_el is not None, "REVISION heading not found"
    assert r1_hdr_el is not None, "Section R.1 heading not found"
    assert r3_hdr_el is not None, "Section R.3 heading not found"

    sect_pr = body.find(q(W, "sectPr"))
    assert sect_pr is not None

    rev_idx = children.index(rev_el)
    r1_idx = children.index(r1_hdr_el)
    sect_idx = children.index(sect_pr)

    # Snapshot SHA-256 of EVERY non-listing pre-REVISION element and ALL Section R.1 + R.2 + R.3 elements
    pre_rev_non_listings_before = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in children[:rev_idx]
        if not (el.tag == q(W, "tbl") and is_listing_table(el))
    ]
    r1_r3_before = [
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

    # Step 2: Update REVISION intro range & append ISS-127 to Table R.1
    cur_rev_idx = list(body).index(rev_el)
    tbl_r1 = None
    for el in list(body)[cur_rev_idx + 1 :]:
        if el.tag == q(W, "tbl"):
            tbl_r1 = el
            break
        for t in el.iter(q(W, "t")):
            if t.text and "ISS-120 to ISS-126" in t.text:
                t.text = t.text.replace("ISS-120 to ISS-126", "ISS-120 to ISS-127")
    assert tbl_r1 is not None, "Table R.1 not found"

    clone_r1_row(tbl_r1, [
        "Round-2e UI & 4 mm 3D mesh trials (2026-12-12)",
        "Add explicit dt equations on Tab 6 Y-axis titles, add a dedicated firing frequency vs |Jin| chart on Tab 4, document passive 3D mesh attenuation at L = 4.0 mm across Step current and Lecturer staircase APG protocols, and tabulate axon-length and node-by-node trials.",
        "Upgraded to UI v4.9: split Tab 4 top row via gpISITop into side-by-side chtISI and chtISIFreq (dedicated left axis f = 1000 / ISI vs |Jin|, renamed tab to 4. C-F Converter (Jin vs ISI & Freq), 18 TeeCharts total), updated Tab 6 Y-axis titles to Inter-node propagation dt = t_j - t_(j-1) (ms), Cumulative propagation dt = t - t0 (ms), and Time t(x) and dt = t - t0 (ms), remapped all 9 Section 2.2 listings (0 mismatches), captured 8 authentic Delphi 13 CE screenshots (Tab 4, Step current and Lecturer staircase APG, Tab 5 3D mesh at L = 4.0 mm, and Tab 6 propagation), and appended Section R.4 (Tables R.7 to R.9, Figures R.11 to R.18).",
        "Section 2.2 listings, Section R.4, Tables R.7-R.9, Figs. R.11-R.18, ISS-127",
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
    cur_id = 940001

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

    # Step 3: Append Section R.4 immediately before sectPr
    r4_nodes = [
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="Heading2"/>'
            f'<w:keepNext/>'
            f'<w:pageBreakBefore/>'
            f'<w:spacing w:before="60" w:after="50"/>'
            f'</w:pPr>{make_run_xml("R.4 Dedicated Firing-Frequency Plot, Explicit Propagation Axis Equations, 3D Mesh Attenuation, and 4 mm Passive Trials (UI v4.9)", sz_hp=26, bold=True)}</w:p>'
        ),
        make_body_para(
            "In this follow-up revision (UI v4.9, ISS-127), I implemented two targeted visualization upgrades directly in Unit1.dfm and Unit1.pas while keeping the numerical core HHModel.pas untouched (TestHH.dpr 82-line golden output and crosscheck.py 46/46 PASS remain unchanged). First, on tab 4 (renamed to 4. C-F Converter (Jin vs ISI & Freq)), I replaced the dual-axis overlay with a nested two-column grid panel (gpISITop) hosting two side-by-side TeeCharts above the spike-train viewer: chtISI on the left plots steady inter-pulse interval ISI (ms) against |Jin|, and chtISIFreq on the right plots firing frequency f = 1000 / ISI (Hz) on its own dedicated left axis (Figure R.11). Sweeping Jin from 0 to -100 uA/cm2 at 1 uA/cm2 steps (200 ms per level, 50 ms transient discarded) confirms single-AP rheobase at -3.00 uA/cm2, onset of sustained tonic firing at -7.00 uA/cm2 (ISI = 17.145 ms, f = 58.33 Hz), monotonic frequency rise to 120.11 Hz at -54.00 uA/cm2 (ISI = 8.326 ms), and depolarization block at -55.00 uA/cm2. Second, on tab 6 (6. APP Propagation (dx)), I added the explicit defining formulas directly into the Y-axis titles of both propagation plots: Inter-node propagation dt = t_j - t_(j-1) (ms) on chtDelaySeg, Cumulative propagation dt = t - t0 (ms) on chtDelayCum in default mode, and Time t(x) and dt = t - t0 (ms) in Both mode (Figures R.14, R.17, and R.18). All nine Section 2.2 Pascal listings were remapped to the updated Unit1.pas line numbers (4,062 lines, 0 mismatches).",
            style="FirstParagraph",
            space_before=12,
            space_after=45,
        ),
        make_body_para(
            "Passive 3D mesh attenuation at L = 4.0 mm across Step current and Lecturer staircase APG protocols. Extending the passive RC cable (a = 50 um, Ri = 35.4 ohm.cm, Cm = 1 uF/cm2, gm = 0.6773 mS/cm2, D = 0.07062 cm2/ms, lambda = 3.229 mm, explicit FTCS with h = 0.40 mm and k = 0.01 ms, r = 0.4414) from L = 2.0 mm (6 nodes, L / lambda = 0.62) to L = 4.0 mm (11 nodes, L / lambda = 1.24) makes electrotonic decay unmistakably visible along the spatial x axis of the Tab 5 3D mesh view (Yaw 43 deg, Pitch 25 deg; Figures R.13 and R.16). At L = 2.0 mm, sealed-end reflection holds distal amplitude retention at 76.1% (10.09 mV), whereas at L = 4.0 mm the first-wave peak drops from 35.26 to -28.57 mV (39.4% retention) under Tab 1 Step current (-10 uA/cm2, 1 to 61 ms, 5 spikes in 70 ms, mean frequency 67.77 Hz; Figure R.12) and from 34.06 to -29.09 mV (39.3% retention) under Tab 1 Lecturer staircase (-5 / -10 / -20 / 0 uA/cm2, 3 spikes in 70 ms, mean frequency 54.38 Hz; Figure R.15). Across the 11 discrete nodes (Table R.9), inter-node propagation dt_seg rises slightly from 0.1056 ms (segment 0->1) to a mid-cable peak of 0.1332 ms at x = 1.60 mm (segment 3->4, local velocity 3.00 m/s) before falling monotonically toward the sealed distal boundary (dt_end = 0.0113 ms, apparent v_end = 35.55 m/s at x = 4.00 mm). On Tab 6 (Figures R.14 and R.17), the automatic L = 4.0 mm divisor sweep cleanly flags dx = 0.27 mm (r = 0.9931) and dx = 0.33 mm (r = 0.6356) as FTCS-unstable (r > 0.5) and overlays the three stable grids dx = 0.40*, 0.67, and 1.00 mm (v_reg = 4.16 to 4.33 m/s for Step current and 4.21 to 4.40 m/s for Lecturer staircase, Table R.8). Extending the length sweep further from L = 2.0 to 10.0 mm (a = 50 um) and 50.0 mm (a = 238 um) confirms that passive retention collapses exponentially from 76.1% to 4.7% at 10 mm and 0.1% at 50 mm, while the sealed-end terminal drop dt_end stays fixed at 0.011 ms for h = 0.40 mm regardless of axon length or APG waveform.",
            style="BodyText1",
            space_before=12,
            space_after=45,
        ),
        make_caption_para(
            "Table R.7.",
            "Cross-reference of the eight authentic Delphi 13 CE (UI v4.9) screenshots documenting Tab 4 firing frequency, Step current and Lecturer staircase APG drives, Tab 5 3D mesh at L = 4.0 mm, and Tab 6 explicit Y-axis equations (ISS-127).",
            space_before=20, space_after=20, keep_next=True,
        ),
        make_booktabs_table(
            ["Figure", "Filename (Report/source/fig/)", "Verified Delphi 13 CE (UI v4.9) GUI State Captured"],
            [
                ["Fig. R.11", "fig2_r2e_gui_tab4_cf_freq.png", "Tab 4 (4. C-F Converter (Jin vs ISI & Freq)): side-by-side ISI vs |Jin| and Firing frequency f = 1000 / ISI vs |Jin| charts (58.33 to 120.11 Hz, block at -55 uA/cm2) above three spike trains."],
                ["Fig. R.12", "fig2_r2e_gui_tab1_step.png", "Tab 1 (1. APG (RK4)) under Step current (-10 uA/cm2, 1 to 61 ms, coupled RK4): 5 spikes (35.26 to 24.16 mV), mean ISI 14.755 ms, mean frequency 67.77 Hz."],
                ["Fig. R.13", "fig2_r2e_gui_tab5_mesh_step_4mm.png", "Tab 5 passive RC cable at L = 4.0 mm (a = 50 um, h = 0.40 mm, 11 nodes, Step drive): 3D mesh (Yaw 43, Pitch 25) showing four waves decaying from 35.26 to -28.57 mV (39.4%)."],
                ["Fig. R.14", "fig2_r2e_gui_tab6_prop_step_4mm.png", "Tab 6 auto-populated from L = 4.0 mm Step run: explicit Y-axis formulas dt = t_j - t_(j-1) and dt = t - t0, three stable FTCS dx curves (0.40*, 0.67, 1.00 mm), v_reg = 4.16 m/s."],
                ["Fig. R.15", "fig2_r2e_gui_tab1_staircase.png", "Tab 1 (1. APG (RK4)) under Lecturer staircase (-5 / -10 / -20 / 0 uA/cm2, coupled RK4): 3 spikes (34.06, 28.65, 28.43 mV), mean ISI 18.390 ms, mean frequency 54.38 Hz."],
                ["Fig. R.16", "fig2_r2e_gui_tab5_mesh_stair_4mm.png", "Tab 5 passive RC cable at L = 4.0 mm (Lecturer staircase drive): 3D mesh (Yaw 43, Pitch 25) showing three staircase waves decaying from 34.06 to -29.09 mV (39.3%)."],
                ["Fig. R.17", "fig2_r2e_gui_tab6_prop_stair_4mm.png", "Tab 6 auto-populated from L = 4.0 mm Lecturer staircase run: explicit dt formulas, three stable FTCS dx curves (0.40*, 0.67, 1.00 mm), v_reg = 4.21 m/s, dt_tot = 0.880 ms."],
                ["Fig. R.18", "fig2_r2e_gui_tab6_prop_step_4mm_both.png", "Tab 6 on L = 4.0 mm Step run switched to Both t(x) and dt(x) [active dx]: updated Y-axis label Time t(x) and dt = t - t0 (ms) with parallel rising t(x) (3.136 to 4.031 ms) and dt(x)."],
            ],
            [940, 3440, 4646],
            ["center", "left", "left"],
            sz_hp=22,  # explicit 11 pt Times New Roman
            pad_h=38,
        ),
        # Page break -> Tables R.8 and R.9 cleanly formatted at explicit 11 pt TNR
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="Compact"/><w:pageBreakBefore/><w:keepNext/>'
            f'<w:spacing w:before="15" w:after="20" w:line="228" w:lineRule="auto"/>'
            f'<w:jc w:val="both"/>'
            f'</w:pPr>'
            f'{make_run_xml("Table R.8. ", sz_hp=20, bold=True)}'
            f'{make_run_xml("Passive RC axon-length trials (a = 50 um, h = 0.40 mm, k = 0.01 ms, FTCS r = 0.4414, lambda = 3.229 mm; *L = 50 mm uses a = 238 um, h = 1.00 mm, r = 0.3362, lambda = 7.045 mm) and L = 4.0 mm multi-dx sensitivity across Step current (-10 uA/cm2) and Lecturer staircase (-5 / -10 / -20 / 0 uA/cm2) APG drives.", sz_hp=20)}'
            f'</w:p>'
        ),
        make_booktabs_table(
            ["Condition / Protocol", "N", "r", "Vpeak(L) mV", "A(L) %", "dt_tot (ms)", "dt_end (ms)", "v_reg (m/s)", "v_end (m/s)"],
            [
                ("__SUB__", "A. Passive axon length sweep: Tab 1 Step current (-10 uA/cm2, 1 to 61 ms; Vpeak(0) = 35.26 mV)"),
                ["L = 2.0 mm (L/lambda = 0.62)", "6", "0.4414", "10.09", "76.1", "0.368", "0.011", "5.53", "35.55"],
                ["L = 4.0 mm (L/lambda = 1.24)*", "11", "0.4414", "-28.57", "39.4", "0.895", "0.011", "4.16", "35.55"],
                ["L = 5.0 mm (L/lambda = 1.55)", "13", "0.4414", "-38.87", "29.6", "1.082", "0.011", "4.09", "35.53"],
                ["L = 8.0 mm (L/lambda = 2.48)", "21", "0.4414", "-60.04", "9.5", "1.779", "0.011", "4.20", "35.58"],
                ["L = 10.0 mm (L/lambda = 3.10)", "26", "0.4414", "-65.05", "4.7", "2.199", "0.011", "4.31", "35.58"],
                ["L = 50.0 mm* (a = 238 um)", "51", "0.3362", "-69.94", "0.1", "4.802", "0.015", "10.34", "67.85"],
                ("__SUB__", "B. Passive axon length sweep: Tab 1 Lecturer staircase (-5 / -10 / -20 / 0 uA/cm2; Vpeak(0) = 34.06 mV)"),
                ["L = 2.0 mm (L/lambda = 0.62)", "6", "0.4414", "9.13", "76.0", "0.361", "0.011", "5.63", "35.45"],
                ["L = 4.0 mm (L/lambda = 1.24)*", "11", "0.4414", "-29.09", "39.3", "0.880", "0.011", "4.21", "35.52"],
                ["L = 5.0 mm (L/lambda = 1.55)", "13", "0.4414", "-39.25", "29.6", "1.064", "0.011", "4.14", "35.56"],
                ["L = 8.0 mm (L/lambda = 2.48)", "21", "0.4414", "-60.15", "9.5", "1.754", "0.011", "4.25", "35.57"],
                ["L = 10.0 mm (L/lambda = 3.10)", "26", "0.4414", "-65.10", "4.7", "2.171", "0.011", "4.36", "35.57"],
                ["L = 50.0 mm* (a = 238 um)", "51", "0.3362", "-69.94", "0.1", "4.753", "0.015", "10.43", "67.85"],
                ("__SUB__", "C. L = 4.0 mm Tab 6 exact-divisor multi-dx sweep (Step / Staircase; dx = 0.27 & 0.33 mm skipped, r > 0.5)"),
                ["dx = 0.27 mm (FTCS skip)", "16", "0.9931", "n/a", "0.0", "n/a", "n/a", "r > 0.5", "n/a"],
                ["dx = 0.33 mm (FTCS skip)", "13", "0.6356", "n/a", "0.0", "n/a", "n/a", "r > 0.5", "n/a"],
                ["dx = 0.40 mm* (Step / Stair)", "11", "0.4414", "-28.6 / -29.1", "39.4 / 39.3", "0.895 / 0.880", "0.011", "4.16 / 4.21", "35.55 / 35.52"],
                ["dx = 0.67 mm (Step / Stair)", "7", "0.1589", "-28.6 / -29.1", "39.3 / 39.3", "0.893 / 0.878", "0.031", "4.24 / 4.30", "21.24 / 21.24"],
                ["dx = 1.00 mm (Step / Stair)", "5", "0.0706", "-28.6 / -29.1", "39.3 / 39.3", "0.889 / 0.873", "0.071", "4.33 / 4.40", "14.07 / 14.07"],
            ],
            [2360, 440, 740, 1080, 820, 1020, 820, 880, 866],
            ["left", "center", "right", "right", "right", "right", "right", "right", "right"],
            sz_hp=22,  # explicit 11 pt Times New Roman
            pad_h=22,
        ),
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="Compact"/><w:pageBreakBefore/><w:keepNext/>'
            f'<w:spacing w:before="15" w:after="20" w:line="228" w:lineRule="auto"/>'
            f'<w:jc w:val="both"/>'
            f'</w:pPr>'
            f'{make_run_xml("Table R.9. ", sz_hp=20, bold=True)}'
            f'{make_run_xml("Node-by-node passive propagation along L = 4.0 mm (a = 50 um, dx = 0.40 mm, 11 nodes, 3D mesh Figs. R.13 and R.16) for the Tab 1 Step current drive (A) and the Tab 1 Lecturer staircase drive (B).", sz_hp=20)}'
            f'</w:p>'
        ),
        make_booktabs_table(
            ["Node", "x (mm)", "Vpeak (mV)", "A(x) (%)", "t_peak (ms)", "dt_seg (ms)", "dt_cum (ms)", "v_seg (m/s)"],
            [
                ("__SUB__", "A. Tab 1 Step current (-10 uA/cm2, 1 to 61 ms), Figs. R.13 and R.14"),
                ["0 (In)", "0.00", "35.26", "100.0", "3.136", "input", "0.000", "input"],
                ["1", "0.40", "17.68", "83.3", "3.241", "0.1056", "0.106", "3.79"],
                ["2", "0.80", "4.32", "70.6", "3.359", "0.1175", "0.223", "3.40"],
                ["3", "1.20", "-5.86", "60.9", "3.487", "0.1280", "0.351", "3.12"],
                ["4", "1.60", "-13.45", "53.7", "3.620", "0.1332", "0.484", "3.00"],
                ["5", "2.00", "-18.95", "48.5", "3.744", "0.1236", "0.608", "3.24"],
                ["6", "2.40", "-22.84", "44.8", "3.848", "0.1041", "0.712", "3.84"],
                ["7", "2.80", "-25.52", "42.3", "3.929", "0.0809", "0.793", "4.95"],
                ["8", "3.20", "-27.27", "40.6", "3.986", "0.0572", "0.850", "7.00"],
                ["9", "3.60", "-28.25", "39.7", "4.020", "0.0340", "0.884", "11.77"],
                ["10 (End)", "4.00", "-28.57", "39.4", "4.031", "0.0113", "0.895", "35.55"],
                ("__SUB__", "B. Tab 1 Lecturer staircase (-5 / -10 / -20 / 0 uA/cm2), Figs. R.16 and R.17"),
                ["0 (In)", "0.00", "34.06", "100.0", "3.228", "input", "0.000", "input"],
                ["1", "0.40", "16.75", "83.4", "3.328", "0.1006", "0.101", "3.98"],
                ["2", "0.80", "3.54", "70.7", "3.441", "0.1130", "0.214", "3.54"],
                ["3", "1.20", "-6.56", "61.0", "3.566", "0.1245", "0.338", "3.21"],
                ["4", "1.60", "-14.10", "53.7", "3.697", "0.1313", "0.469", "3.05"],
                ["5", "2.00", "-19.56", "48.5", "3.820", "0.1232", "0.593", "3.25"],
                ["6", "2.40", "-23.42", "44.8", "3.924", "0.1041", "0.697", "3.84"],
                ["7", "2.80", "-26.07", "42.2", "4.005", "0.0809", "0.778", "4.94"],
                ["8", "3.20", "-27.80", "40.6", "4.062", "0.0572", "0.835", "6.99"],
                ["9", "3.60", "-28.77", "39.6", "4.096", "0.0340", "0.869", "11.78"],
                ["10 (End)", "4.00", "-29.09", "39.3", "4.108", "0.0113", "0.880", "35.52"],
            ],
            [1000, 800, 1250, 1100, 1250, 1200, 1200, 1226],
            ["center", "right", "right", "right", "right", "right", "right", "right"],
            sz_hp=22,  # explicit 11 pt Times New Roman
            pad_h=30,
        ),
        # Page break -> Figures R.11 and R.12
        make_image_para(
            rid_for["fig2_r2e_gui_tab4_cf_freq.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab4_cf_freq.png"),
            "Tab 4 C-F Converter side-by-side ISI and firing frequency vs |Jin| in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.11.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 4 (4. C-F Converter (Jin vs ISI & Freq)) after sweeping Jin from 0 to -100 uA/cm2: dedicated left-axis Inter-pulse interval ISI vs |Jin| chart (top-left, 17.145 to 8.326 ms), newly separated Firing frequency f = 1000 / ISI vs |Jin| chart (top-right, rising monotonically from 58.33 Hz at -7 uA/cm2 to 120.11 Hz at -54 uA/cm2 before depolarization block at -55 uA/cm2), and full-width example spike trains at -7, -20, and -40 uA/cm2 (bottom).",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2e_gui_tab1_step.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab1_step.png"),
            "Tab 1 APG Step current -10 uA/cm2 in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.12.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 1 (1. APG (RK4)) under the Step current stimulus protocol (Jin = -10.00 uA/cm2 from t_on = 1 ms to t_off = 61 ms, dt = 0.01 ms, T = 70 ms, coupled RK4): five regular action potentials (first peak 35.26 mV at 3.14 ms, steady peaks 25.85 to 24.16 mV, mean ISI 14.755 ms, mean firing frequency 67.77 Hz) used as the x = 0 soma drive for Figures R.13, R.14, and R.18.",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.13 and R.14
        make_image_para(
            rid_for["fig2_r2e_gui_tab5_mesh_step_4mm.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab5_mesh_step_4mm.png"),
            "Tab 5 APP passive 3D mesh at L = 4.0 mm under Step current in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.13.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 5 (5. APP (Cable Propagation)) on the passive RC cable extended to L = 4.0 mm (a = 50 um, h = 0.40 mm, 11 nodes, explicit FTCS r = 0.4414) driven by Tab 1 Step current: decaying Vm(t) traces (top-left), smooth exponential-like peak envelope Vpeak(x) falling from 35.26 to -28.57 mV (39.4% retention, top-right), and 3D mesh view (Yaw 43 deg, Pitch 25 deg, bottom) clearly displaying amplitude attenuation across all four spike ridges along the 4.0 mm spatial axis.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2e_gui_tab6_prop_step_4mm.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab6_prop_step_4mm.png"),
            "Tab 6 APP Propagation (dx) L = 4.0 mm Step current with explicit Y-axis formulas in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.14.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 6 (6. APP Propagation (dx)) automatically populated by the L = 4.0 mm Step current run: top-left chart displaying the explicit Y-axis formula Inter-node propagation dt = t_j - t_(j-1) (ms), top-right chart displaying Cumulative propagation dt = t - t0 (ms) rising from (0, 0) to 0.895 ms, bottom-left Velocity vs position (x) showing the 3.00 to 3.79 m/s interior band before the sealed-end surge (35.55 m/s at dx = 0.40 mm*), and bottom-right summary skipping unstable dx = 0.27 and 0.33 mm (r > 0.5).",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.15 and R.16
        make_image_para(
            rid_for["fig2_r2e_gui_tab1_staircase.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab1_staircase.png"),
            "Tab 1 APG Lecturer staircase (-5/-10/-20 uA/cm2) in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.15.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 1 (1. APG (RK4)) under the Lecturer staircase protocol (-5, -10, -20, and 0 uA/cm2 across 0 to 25, 25 to 38, 38 to 50, and >50 ms, coupled RK4): three action potentials (peaks 34.06, 28.65, and 28.43 mV at 3.23, 28.36, and 40.01 ms; ISI shortening from 25.13 to 11.65 ms as |Jin| doubles, mean frequency 54.38 Hz) used as the x = 0 drive for Figures R.16 and R.17.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2e_gui_tab5_mesh_stair_4mm.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab5_mesh_stair_4mm.png"),
            "Tab 5 APP passive 3D mesh at L = 4.0 mm under Lecturer staircase in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.16.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 5 (5. APP (Cable Propagation)) on the passive RC cable at L = 4.0 mm (a = 50 um, h = 0.40 mm, 11 nodes, explicit FTCS) driven by Tab 1 Lecturer staircase: decaying Vm(t) across all three staircase-triggered waves (top-left), peak envelope Vpeak(x) decaying from 34.06 to -29.09 mV (39.3% retention, top-right), and 3D mesh view (Yaw 43 deg, Pitch 25 deg, bottom) clearly resolving passive attenuation along the 4.0 mm spatial axis.",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.17 and R.18
        make_image_para(
            rid_for["fig2_r2e_gui_tab6_prop_stair_4mm.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab6_prop_stair_4mm.png"),
            "Tab 6 APP Propagation (dx) L = 4.0 mm Lecturer staircase in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.17.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 6 (6. APP Propagation (dx)) automatically populated by the L = 4.0 mm Lecturer staircase run: explicit Y-axis formulas dt = t_j - t_(j-1) and dt = t - t0, three stable FTCS dx curves (0.40*, 0.67, and 1.00 mm) yielding regression velocities v_reg = 4.21, 4.30, and 4.40 m/s, total arrival dt_tot = 0.880 ms, terminal dt_end = 0.011 ms (v_end = 35.52 m/s), and identical 39.3% distal retention.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2e_gui_tab6_prop_step_4mm_both.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2e_gui_tab6_prop_step_4mm_both.png"),
            "Tab 6 APP Propagation (dx) L = 4.0 mm Step current Both t(x) and dt(x) mode in Delphi 13 CE UI v4.9",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.18.",
            "Authentic Delphi 13 CE screenshot (UI v4.9) of tab 6 (6. APP Propagation (dx)) on the L = 4.0 mm Step current run switched to Top-right Y-axis = Both t(x) and dt(x) [active dx]: updated Y-axis title Time t(x) and dt = t - t0 (ms) overlaying absolute peak arrival time t(x) (vermillion, 3.136 to 4.031 ms) and cumulative propagation dt(x) from (0, 0) (blue, 0.000 to 0.895 ms) separated by the exact soma peak offset t_0 = 3.136 ms.",
            space_before=20, space_after=40,
        ),
    ]

    insert_pos = list(body).index(sect_pr)
    for off, nd in enumerate(r4_nodes):
        body.insert(insert_pos + off, nd)

    # Verify Sections R.1, R.2, and R.3 remained byte-for-byte identical
    new_r1_idx = list(body).index(r1_hdr_el)
    r1_r3_after = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in list(body)[new_r1_idx : new_r1_idx + len(r1_r3_before)]
    ]
    assert r1_r3_before == r1_r3_after, "Section R.1 / R.2 / R.3 digest mismatch!"
    print(f"Verified {len(r1_r3_after)} Section R.1 + R.2 + R.3 elements byte-for-byte identical.")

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
    print(f"Embedded {len(new_media)} new authentic Delphi 13 CE (UI v4.9) screenshots into Section R.4.")
    print(f"Wrote {DST_DOCX} ({os.path.getsize(DST_DOCX):,} B, MD5={md5})")


if __name__ == "__main__":
    main()

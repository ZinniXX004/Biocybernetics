"""Patch rev2c (ISS-125, UI v4.6): update shifted Section 2.2 Pascal code listings
against live HHModel.pas (1,293 lines) and Unit1.pas (3,573 lines), append the
ISS-125 tracking row to Table R.1, preserve Section R.1 byte-for-byte, and
append Section R.2 documenting the new Tab 6 (6. APP Delay / dx) multi-dx
delay/velocity overlay, Table R.3 (screenshot index, 11 pt Times New Roman),
Table R.4 (exact dx sensitivity table, 11 pt Times New Roman), physiological
and numerical analysis, and Figures R.3 to R.6 (4 authentic Delphi 13 CE UI
v4.6 screenshots captured via background Win32 PrintWindow).

Reads strictly from Claude outputs/a1_r2c_backup/ so every run is idempotent.
"""
import copy
import difflib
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
BACKUP_ROOT = os.path.join(REPO, "Claude outputs", "a1_r2c_backup")

DOCX_REL = os.path.join(
    "Assignment 1_HH Model",
    "Report",
    "5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx",
)
SRC_DOCX = os.path.join(BACKUP_ROOT, DOCX_REL)
DST_DOCX = os.path.join(REPO, DOCX_REL)

OLD_HH = os.path.join(BACKUP_ROOT, "Assignment 1_HH Model", "Program", "HHModel.pas")
NEW_HH = os.path.join(A1_DIR, "Program", "HHModel.pas")
OLD_U1 = os.path.join(BACKUP_ROOT, "Assignment 1_HH Model", "Program", "Unit1.pas")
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
        "procedure TForm1.btnRunAPPClick(",
        "procedure TForm1.PlotCable(",
        "procedure TForm1.UpdateAPPFrame;",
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

    hh_renum, u1_renum, markers_renum = 0, 0, 0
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
                mp_use, kind = mp_u1, "U"
            elif votes_h > votes_u and votes_h >= votes_e:
                mp_use, kind = mp_hh, "H"
            else:
                continue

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

    # Exhaustive verification of EVERY SINGLE numbered code line in all 9 tables!
    total_verified = 0
    mismatches = []
    for tbl in listing_tbls:
        for p in tbl.findall(".//" + q(W, "p")):
            items, cur = [], None
            for r in p.findall(q(W, "r")):
                t = num_text_node(r)
                if t is not None:
                    cur = {"n": int(t.text), "code": ""}
                    items.append(cur)
                elif r.find(q(W, "br")) is not None:
                    cur = None
                else:
                    for x in r.findall(q(W, "t")):
                        if cur is not None:
                            cur["code"] += x.text or ""
            if not items:
                continue
            # Match whole paragraph against HH, U1, or Eq
            ok_h = sum(1 for it in items if same(new_hh, it["n"], it["code"]))
            ok_u = sum(1 for it in items if same(new_u1, it["n"], it["code"]))
            ok_e = sum(1 for it in items if same(eq_lines, it["n"], it["code"]))
            best_src = max(
                [(ok_h, "HH", new_hh), (ok_u, "U1", new_u1), (ok_e, "EQ", eq_lines)],
                key=lambda x: x[0],
            )
            src_name, src_lines = best_src[1], best_src[2]
            for it in items:
                total_verified += 1
                if not same(src_lines, it["n"], it["code"]):
                    # Allow compact omitted-body lines like "procedure TForm1.RunRefExample; { lines ... }"
                    if "{ lines " in it["code"] and "omitted }" in it["code"]:
                        prefix = it["code"].split("{ lines ")[0].strip()
                        if 0 < it["n"] <= len(src_lines) and src_lines[it["n"] - 1].strip().startswith(prefix):
                            continue
                    mismatches.append((src_name, it["n"], it["code"], src_lines[it["n"] - 1] if 0 < it["n"] <= len(src_lines) else "OOB"))

    assert not mismatches, f"Listing verification failed ({len(mismatches)} mismatches): {mismatches[:5]}"
    print(
        f"Listings updated & verified: total={total_verified} lines (0 mismatches) | "
        f"HH renum={hh_renum}, U1 renum={u1_renum}, markers={markers_renum}, "
        f"regenerated={regenerated}"
    )
    return set(listing_tbls)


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


def make_body_para(text, style="BodyText1", space_before=30, space_after=70):
    return xml_el(
        f'<w:p {NSMAP}><w:pPr>'
        f'<w:pStyle w:val="{style}"/>'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="260" w:lineRule="auto"/>'
        f'<w:jc w:val="both"/>'
        f'</w:pPr>{make_run_xml(text, sz_hp=22)}</w:p>'
    )


def make_caption_para(label, text, space_before=40, space_after=85, keep_next=False):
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


def make_image_para(rid, docpr_id, pic_id, img_path, descr,
                    max_w_in=6.20, max_h_in=3.40, space_before=30,
                    space_after=20, page_break_before=False):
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


def make_booktabs_table(headers, rows, widths, aligns, sz_hp=22, pad_h=44):
    """Explicit 11 pt (sz=22) Times New Roman booktabs table with optional subheaders."""
    assert sum(widths) == TEXT_W, f"sum {sum(widths)} != {TEXT_W}"
    grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def row_xml(vals, is_hdr=False, fill=None, is_subhdr=False):
        hdr_tag = "<w:tblHeader/>" if is_hdr else ""
        if is_subhdr:
            return (
                f'<w:tr><w:trPr><w:cantSplit/></w:trPr>'
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{TEXT_W}" w:type="dxa"/>'
                f'<w:gridSpan w:val="{len(widths)}"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="E8EEF5"/>'
                f'<w:tcMar><w:top w:w="28" w:type="dxa"/><w:left w:w="{pad_h}" w:type="dxa"/>'
                f'<w:bottom w:w="28" w:type="dxa"/><w:right w:w="{pad_h}" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="8" w:after="8" w:line="228" w:lineRule="auto"/>'
                f'<w:jc w:val="left"/></w:pPr>'
                f'{make_run_xml(vals[0], sz_hp=sz_hp, bold=True, italic=True, font="Times New Roman")}'
                f'</w:p></w:tc></w:tr>'
            )
        tcs = []
        for ci, val in enumerate(vals):
            bdr = (
                '<w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" w:color="1F2937"/></w:tcBorders>'
                if is_hdr else ""
            )
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
            jc = "center" if is_hdr else aligns[ci]
            kn = "<w:keepNext/>" if is_hdr else ""
            tcs.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{widths[ci]}" w:type="dxa"/>'
                f'{bdr}{shd}'
                f'<w:tcMar><w:top w:w="26" w:type="dxa"/><w:left w:w="{pad_h}" w:type="dxa"/>'
                f'<w:bottom w:w="26" w:type="dxa"/><w:right w:w="{pad_h}" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr>{kn}<w:spacing w:before="6" w:after="6" w:line="226" w:lineRule="auto"/>'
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
    for tc, val in zip(tcs, values):
        tcpr = tc.find(q(W, "tcPr"))
        if tcpr is not None:
            for shd in tcpr.findall(q(W, "shd")):
                tcpr.remove(shd)
            # Subtle zebra fill (row 7 is odd after 6 rows)
            shd_el = xml_el(f'<w:shd {NSMAP} w:val="clear" w:color="auto" w:fill="FAFAFA"/>')
            tcpr.append(shd_el)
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
        "fig2_r2c_gui_tab5_v46_lec.png",
        "fig2_r2c_gui_tab6_lec_ftcs.png",
        "fig2_r2c_gui_tab6_lec_cn.png",
        "fig2_r2c_gui_tab6_squid_cn.png",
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
    for el in children:
        if el.tag == q(W, "p"):
            t = wtext(el).strip()
            if t == "REVISION":
                rev_el = el
            elif t.startswith("R.1 Updated Program Screenshots"):
                r1_hdr_el = el
    assert rev_el is not None, "REVISION heading not found"
    assert r1_hdr_el is not None, "Section R.1 heading not found"

    sect_pr = body.find(q(W, "sectPr"))
    assert sect_pr is not None

    # Snapshot SHA-256 of EVERY non-listing pre-REVISION element and EVERY Section R.1 element
    rev_idx = children.index(rev_el)
    r1_idx = children.index(r1_hdr_el)
    sect_idx = children.index(sect_pr)

    pre_rev_non_listings_before = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in children[:rev_idx]
        if not (el.tag == q(W, "tbl") and is_listing_table(el))
    ]
    r1_section_before = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in children[r1_idx:sect_idx]
    ]

    # Step 1: Update & verify ALL 9 Section 2.2 code listing tables
    listing_tbls = update_and_verify_listings(body)

    # Verify non-listing pre-REVISION blocks are byte-for-byte unchanged
    pre_rev_non_listings_after = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in list(body)[: list(body).index(rev_el)]
        if el not in listing_tbls
    ]
    assert pre_rev_non_listings_before == pre_rev_non_listings_after, "Pre-REVISION non-listing mismatch!"
    print(f"Verified {len(pre_rev_non_listings_after)} untouched pre-REVISION blocks byte-for-byte identical.")

    # Step 2: Update REVISION intro range & append ISS-125 to Table R.1
    cur_rev_idx = list(body).index(rev_el)
    tbl_r1 = None
    for el in list(body)[cur_rev_idx + 1 :]:
        if el.tag == q(W, "tbl"):
            tbl_r1 = el
            break
        for t in el.iter(q(W, "t")):
            if t.text and "ISS-120 to ISS-124" in t.text:
                t.text = t.text.replace("ISS-120 to ISS-124", "ISS-120 to ISS-125")
    assert tbl_r1 is not None, "Table R.1 not found"

    clone_r1_row(tbl_r1, [
        "Round-2c demo revision (2026-12-09)",
        "Add multi-dx inter-node delay (dt vs x), cumulative delay (dt vs dx from 0,0), segment velocity, and spatial-step sensitivity in one-click workflow.",
        "Added BuildCableDelayCurves and ChooseCableDxSweepMm to HHModel.pas, added Tab 6 (6. APP Delay / dx) with three coupled 6-series TeeCharts, dx sensitivity summary memo, CSV export, and Tab 5 Auto-compare dx sweep checkbox (UI v4.6, 7 tabs, 17 charts, 67 series). Extended TestHH.dpr (70-line golden output, x87 = SSE2) and crosscheck.py (39/39 PASS), refreshed all Section 2.2 Pascal code line numbers (0 mismatches), captured 4 authentic Delphi 13 CE screenshots, added Section R.2 (Tables R.3 to R.4, Figures R.3 to R.6), and updated the root Demo Handout PDF.",
        "Section 2.2 listings, Section R.2; Tables R.3-R.4; Figs. R.3-R.6; ISS-125",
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
    cur_id = 920001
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

    # Step 3: Append Section R.2 immediately before sectPr (keeping Section R.1 untouched)
    r2_nodes = [
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="Heading2"/>'
            f'<w:keepNext/>'
            f'<w:pageBreakBefore/>'
            f'<w:spacing w:before="60" w:after="50"/>'
            f'</w:pPr>{make_run_xml("R.2 Multi-dx Inter-Node Delay, Cumulative Delay, and Spatial-Step Sensitivity (UI v4.6)", sz_hp=26, bold=True)}</w:p>'
        ),
        make_body_para(
            "Following the 2026-12-09 demonstration feedback requesting an explicit spatial-step delay plot, the Delphi 13 CE application was upgraded to UI v4.6 (ISS-125). A dedicated tab, 6. APP Delay / dx (tsAPPDelay, shifting Model and Equations to tab 7), was placed beside tab 5 together with the Auto-compare dx sweep (Tab 6) checkbox (chkAutoDxSweep, checked by default) on tab 5. Pressing Run APP simulation (or F5) once on tab 5 executes the active cable run and automatically populates three coupled six-series TeeCharts (chtDelaySeg, chtDelayCum, chtDelayVel) plus the tabular summary memo (memDelaySummary) on tab 6 via BuildCableDelayCurves (HHModel.pas, line 823), ChooseCableDxSweepMm (line 880), and RunAndPlotDelaySweep (Unit1.pas, line 2481). All Section 2.2 code listings were remapped and verified against the updated source units (0 line mismatches).",
            style="FirstParagraph",
            space_before=20,
            space_after=65,
        ),
        make_body_para(
            "To preserve exact cable length L across every overlaid curve without silently truncating the distal boundary, ChooseCableDxSweepMm restricts the comparison sweep to exact integer divisors of L that satisfy the active scheme stability limit: dx = 0.20, 0.25, 0.40, 0.50, and 1.00 mm on the 2.0 mm lecturer preset under explicit FTCS (adding dx = 0.10 mm when Crank-Nicolson is selected, since r = 0.706 exceeds 0.5 in FTCS), and dx = 1.00, 1.50, 2.00, and 3.00 mm on the 60.0 mm squid preset under FTCS (adding dx = 0.50 mm, r = 1.345, under Crank-Nicolson). Unchecking Auto-compare dx sweep plots only the active spatial step so refractory, resistivity, and temperature trials remain fast. Table R.3 indexes the four authentic Delphi 13 CE screenshots captured from the rebuilt Win32 executable, and Table R.4 lists the exact FPC-verified sweep metrics (TestHH.dpr, 70-line golden output, x87 = SSE2, crosscheck.py 39/39 PASS).",
            style="BodyText1",
            space_before=20,
            space_after=65,
        ),
        make_caption_para(
            "Table R.3.",
            "Cross-reference of the four authentic Delphi 13 CE (UI v4.6) screenshots documenting the Tab 5 trigger and Tab 6 multi-dx delay analysis (ISS-125).",
            space_before=40, space_after=35, keep_next=True,
        ),
        make_booktabs_table(
            ["Figure", "Filename (Report/source/fig/)", "Verified Delphi 13 CE (UI v4.6) GUI State Captured"],
            [
                ["Fig. R.3", "fig2_r2c_gui_tab5_v46_lec.png", "Tab 5 Lecturer preset (L = 2 mm, FTCS) showing Auto-compare dx sweep (Tab 6) checked, 7 tabs, and status Tab 6 updated with 5 dx curves."],
                ["Fig. R.4", "fig2_r2c_gui_tab6_lec_ftcs.png", "Tab 6 Lecturer passive 2 mm FTCS: 5 curves (0.20 to 1.00 mm), decreasing dt vs x, rising cumulative dt vs dx from (0, 0), and dx = 0.10 mm FTCS skip note."],
                ["Fig. R.5", "fig2_r2c_gui_tab6_lec_cn.png", "Tab 6 Lecturer passive 2 mm Crank-Nicolson: all 6 curves (0.10 to 1.00 mm), confirming dt_end proportional to dx^2 and v_end proportional to 1/dx."],
                ["Fig. R.6", "fig2_r2c_gui_tab6_squid_cn.png", "Tab 6 Squid active 60 mm Crank-Nicolson: 5 curves (0.50 to 3.00 mm), flat interior dt and v_seg = 12.0 m/s contrasting against sealed-end reflection."],
            ],
            [980, 3260, 4786],
            ["center", "left", "left"],
            sz_hp=22,  # explicit 11 pt Times New Roman
            pad_h=48,
        ),
        make_caption_para(
            "Table R.4.",
            "Spatial-step (dx) sensitivity for inter-node terminal delay (dt_end), total arrival delay (dt_tot), interior peak velocity (v_peak, 25% to 75%), terminal apparent velocity (v_end), and distal amplitude retention A(L) (FPC 3.2.2 verified, k = 0.01 ms; Tab 6 CN GUI uses APG dt = 0.02 ms and agrees within 0.004 ms).",
            space_before=90, space_after=35, keep_next=True,
        ),
        make_booktabs_table(
            ["dx (mm)", "Scheme", "N", "r", "v_peak", "v_end", "dt_end", "dt_tot", "A(L) %"],
            [
                ("__SUB__", "Lecturer passive RC cable (a = 5 um, L = 2.0 mm, gm = 0.6773 mS/cm2, APG -10 uA/cm2)"),
                ["0.10", "CN", "21", "0.7062", "1.177", "14.177", "0.0071", "1.4174", "17.08"],
                ["0.20", "FTCS", "11", "0.1766", "1.216", "7.120", "0.0281", "1.4167", "17.14"],
                ["0.25", "FTCS", "9", "0.1130", "1.181", "5.707", "0.0438", "1.4137", "17.15"],
                ["0.40*", "FTCS", "6", "0.0441", "1.236", "3.605", "0.1110", "1.4005", "17.20"],
                ["0.50", "FTCS", "5", "0.0282", "1.213", "2.926", "0.1709", "1.3878", "17.24"],
                ["1.00", "FTCS", "3", "0.0071", "1.569", "1.866", "0.5358", "1.2747", "17.80"],
                ("__SUB__", "Squid active HH axon (a = 238 um, L = 60.0 mm, single pulse -150 uA/cm2, 0.5 ms)"),
                ["0.50", "CN", "121", "1.3446", "12.115", "426.258", "0.0012", "4.5089", "103.21"],
                ["1.00*", "FTCS", "61", "0.3362", "12.037", "198.027", "0.0050", "4.5430", "103.13"],
                ["1.50", "FTCS", "41", "0.1494", "11.989", "131.952", "0.0114", "4.5646", "103.51"],
                ["2.00", "FTCS", "31", "0.0840", "11.924", "97.659", "0.0205", "4.5939", "102.75"],
                ["3.00", "FTCS", "21", "0.0374", "11.775", "60.419", "0.0497", "4.6593", "105.62"],
            ],
            [920, 880, 620, 960, 1080, 1220, 1120, 1120, 1106],
            ["right", "center", "right", "right", "right", "right", "right", "right", "right"],
            sz_hp=22,  # explicit 11 pt Times New Roman
            pad_h=30,
        ),
        make_body_para(
            "Three physical and numerical conclusions follow directly from Table R.4 and Figures R.4 to R.6. First, the decrease of inter-node delay dt toward the distal end x = L is governed quantitatively by the sealed-end zero-flux boundary condition (dv/dx = 0 at x = L, ISS-013). Because even symmetry forces the peak-time profile t_peak(x) to approach x = L with zero first derivative, the terminal delay scales quadratically with spatial step, dt_end = c dx^2. Halving dx from 0.40 to 0.20 and 0.10 mm on the passive 2 mm cable cuts dt_end by nearly exact factors of four (0.1110 to 0.0281 to 0.0071 ms), and halving dx from 2.00 to 1.00 and 0.50 mm on the active 60 mm axon cuts dt_end from 0.0205 to 0.0050 to 0.0012 ms. Consequently, the apparent terminal velocity v_end = dx / dt_end diverges inversely as 1/dx (3.605 to 7.120 to 14.177 m/s passive; 97.66 to 198.03 to 426.26 m/s active) even though the physical total arrival delay dt_tot (1.4005 to 1.4174 ms passive; 4.5939 to 4.5089 ms active) and interior 25% to 75% velocity v_peak (1.236 to 1.177 m/s passive; 11.924 to 12.115 m/s active) converge smoothly.",
            style="BodyText1",
            space_before=70,
            space_after=65,
        ),
        make_body_para(
            "Second, pairing the inter-node plot (dt vs x) with the cumulative arrival plot (dt_cum vs dx from (0, 0)) separates passive electrotonic decay from active Hodgkin-Huxley regeneration. On the passive 2 mm cable (Figures R.4 and R.5), amplitude decays to 17.1% at x = L and sealed-end charge accumulation bends the cumulative curve concave downward near x = 2 mm. On the active 60 mm squid axon (Figure R.6), voltage-gated Na+ regeneration keeps inter-node delay completely flat across the entire 5 to 54 mm interior (dt = dx / 12.0 m/s), producing a straight cumulative arrival line whose reciprocal slope equals the true 12.0 m/s conduction velocity, while reflection is confined to the final ~6 mm (roughly one length constant lambda = 7.05 mm).",
            style="BodyText1",
            space_before=20,
            space_after=65,
        ),
        make_body_para(
            "Third, these multi-dx sweeps clarify the physiological distinction between finite-difference discretization nodes and biological nodes of Ranvier. In this unmyelinated PDE model, dx is a numerical grid spacing that must satisfy r = D k / dx^2 <= 0.5 in FTCS (or be solved implicitly via Crank-Nicolson) and leaves interior conduction velocity nearly invariant as dx shrinks; by contrast, anatomical nodes of Ranvier in myelinated vertebrate axons are physical discontinuities where high-resistance, low-capacitance myelin sheaths enforce rapid electrotonic jumps between discrete regenerative sites every 0.5 to 2 mm.",
            style="BodyText1",
            space_before=20,
            space_after=65,
        ),
        # Page break -> Figures R.3 and R.4 (2 framed authentic captures)
        make_image_para(
            rid_for["fig2_r2c_gui_tab5_v46_lec.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2c_gui_tab5_v46_lec.png"),
            "Tab 5 Lecturer preset in Delphi 13 CE UI v4.6 with Auto-compare dx sweep checked",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.3.",
            "Authentic Delphi 13 CE screenshot (UI v4.6) of tab 5 (5. APP (Cable Propagation)) after a single click of Run APP simulation on the Lecturer scale (2 mm) passive preset, showing the new Auto-compare dx sweep (Tab 6) checkbox enabled by default, the seven-tab navigation bar (adding 6. APP Delay / dx ahead of 7. Model and Equations), accurate recording-site and snapshot legends, and the status bar confirming APP finished: 6 nodes, 601 frames; Tab 6 updated with 5 dx curves.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2c_gui_tab6_lec_ftcs.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2c_gui_tab6_lec_ftcs.png"),
            "Tab 6 APP Delay / dx after 1-click Lecturer passive 2 mm explicit FTCS sweep",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.4.",
            "Authentic Delphi 13 CE screenshot (UI v4.6) of tab 6 (6. APP Delay / dx) automatically populated by the Lecturer passive 2 mm explicit FTCS run (5 exact-divisor curves dx = 0.20, 0.25, 0.40*, 0.50, and 1.00 mm): inter-node delay dt decreasing toward x = 2 mm (top-left), cumulative arrival delay dt rising monotonically from (0, 0) to 1.417 ms (top-right), local segment velocity v_seg = dx / dt climbing at the sealed end (bottom-left), and the dx sensitivity table noting that dx = 0.10 mm (r = 0.706 > 0.5) is skipped under FTCS (bottom-right).",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.5 and R.6 (2 framed authentic captures)
        make_image_para(
            rid_for["fig2_r2c_gui_tab6_lec_cn.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2c_gui_tab6_lec_cn.png"),
            "Tab 6 APP Delay / dx after Lecturer passive 2 mm Crank-Nicolson 6-curve sweep",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.5.",
            "Authentic Delphi 13 CE screenshot (UI v4.6) of tab 6 (6. APP Delay / dx) after switching tab 5 to Crank-Nicolson on the Lecturer passive 2 mm preset (all 6 exact-divisor curves dx = 0.10 to 1.00 mm rendered cleanly with six bottom legend toggles): adding dx = 0.10 mm (N = 21, r = 0.7062) confirms quadratic terminal-delay collapse (dt_end = 0.111, 0.028, 0.007 ms) and inverse-step velocity divergence (v_end = 3.60, 7.11, 14.17 m/s) while cumulative delay converges tightly to 1.417 ms.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2c_gui_tab6_squid_cn.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2c_gui_tab6_squid_cn.png"),
            "Tab 6 APP Delay / dx after Squid active 60 mm Crank-Nicolson 5-curve sweep",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.6.",
            "Authentic Delphi 13 CE screenshot (UI v4.6) of tab 6 (6. APP Delay / dx) for the active Hodgkin-Huxley squid axon (a = 238 um, L = 60 mm, Crank-Nicolson, 5 exact-divisor curves dx = 0.50, 1.00*, 1.50, 2.00, and 3.00 mm): flat interior inter-node delay plateaus across 5 to 54 mm (top-left), straight cumulative arrival lines collapsing onto 4.509 to 4.638 ms (top-right), flat 12.0 m/s interior velocity contrasting with the terminal sealed-end reflection jump at x = 60 mm (bottom-left), and complete numerical summary (bottom-right).",
            space_before=20, space_after=40,
        ),
    ]

    insert_pos = list(body).index(sect_pr)
    for off, nd in enumerate(r2_nodes):
        body.insert(insert_pos + off, nd)

    # Verify Section R.1 remained byte-for-byte identical
    new_r1_idx = list(body).index(r1_hdr_el)
    r1_section_after = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in list(body)[new_r1_idx : new_r1_idx + len(r1_section_before)]
    ]
    assert r1_section_before == r1_section_after, "Section R.1 digest mismatch!"
    print(f"Verified {len(r1_section_after)} Section R.1 elements byte-for-byte identical.")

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
    print(f"Embedded {len(new_media)} new Delphi 13 CE (UI v4.6) screenshots into Section R.2.")
    print(f"Wrote {DST_DOCX} ({os.path.getsize(DST_DOCX):,} B, MD5={md5})")


if __name__ == "__main__":
    main()

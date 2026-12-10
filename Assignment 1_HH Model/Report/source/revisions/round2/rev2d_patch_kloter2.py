"""Patch rev2d (ISS-126, UI v4.8, Kloter 2 Revision): update shifted Section 2.2
Pascal code listings against live HHModel.pas (1,322 lines) and Unit1.pas
(4,052 lines), preserve all untouched pre-REVISION blocks plus Sections R.1 and
R.2 byte-for-byte, append the ISS-126 tracking row to Table R.1, and append
Section R.3 (100% passive RC only) addressing Kloter 2 demonstration feedback:
propagation speed vs discrete nodes, 3D waterfall/mesh delta-x representation,
propagation vs delay terminology, simplified velocity title, fixed-5-node
L = 2..5 mm fan-out sweep (a = 50 um) and extended 50 mm passive node probes
(a = 238 um) with selectable t(x) / dt(x) / Both Y-axis modes, TeeChart
Legend.Items.Custom fix, Tables R.5 to R.6 (11 pt Times New Roman), and
Figures R.7 to R.10 (4 authentic passive-only Delphi 13 CE UI v4.8 captures).

Reads strictly from Claude outputs/a1_r2d_backup/ so every run is idempotent.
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
BACKUP_ROOT = os.path.join(REPO, "Claude outputs", "a1_r2d_backup")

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
        "procedure TForm1.btnPresetLecturerClick(",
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
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="242" w:lineRule="auto"/>'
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
                f'<w:tcMar><w:top w:w="20" w:type="dxa"/><w:left w:w="{pad_h}" w:type="dxa"/>'
                f'<w:bottom w:w="20" w:type="dxa"/><w:right w:w="{pad_h}" w:type="dxa"/></w:tcMar>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="4" w:after="4" w:line="216" w:lineRule="auto"/>'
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
        "fig2_r2d_gui_tab5_3d_passive.png",
        "fig2_r2d_gui_tab6_5nodes_v48.png",
        "fig2_r2d_gui_tab6_50mm_cum.png",
        "fig2_r2d_gui_tab6_50mm_both.png",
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
    r2_hdr_el = None
    for el in children:
        if el.tag == q(W, "p"):
            t = wtext(el).strip()
            if t == "REVISION":
                rev_el = el
            elif t.startswith("R.1 Updated Program Screenshots"):
                r1_hdr_el = el
            elif t.startswith("R.2 Multi-dx"):
                r2_hdr_el = el
    assert rev_el is not None, "REVISION heading not found"
    assert r1_hdr_el is not None, "Section R.1 heading not found"
    assert r2_hdr_el is not None, "Section R.2 heading not found"

    sect_pr = body.find(q(W, "sectPr"))
    assert sect_pr is not None

    rev_idx = children.index(rev_el)
    r1_idx = children.index(r1_hdr_el)
    sect_idx = children.index(sect_pr)

    # Snapshot SHA-256 of EVERY non-listing pre-REVISION element and ALL Section R.1 + R.2 elements
    pre_rev_non_listings_before = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in children[:rev_idx]
        if not (el.tag == q(W, "tbl") and is_listing_table(el))
    ]
    r1_r2_before = [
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

    # Step 2: Update REVISION intro range & append ISS-126 to Table R.1
    cur_rev_idx = list(body).index(rev_el)
    tbl_r1 = None
    for el in list(body)[cur_rev_idx + 1 :]:
        if el.tag == q(W, "tbl"):
            tbl_r1 = el
            break
        for t in el.iter(q(W, "t")):
            if t.text and "ISS-120 to ISS-125" in t.text:
                t.text = t.text.replace("ISS-120 to ISS-125", "ISS-120 to ISS-126")
    assert tbl_r1 is not None, "Table R.1 not found"

    clone_r1_row(tbl_r1, [
        "Round-2d Kloter 2 demo revision (2026-12-10)",
        "Explain propagation speed effect on discrete nodes and 3D delta-x representation, rename delay to propagation, simplify velocity title, support passive sweeps up to 50 mm with t(x) and dt(x) plots, add real-time 3D sweep, and show passive-only figures in this addendum.",
        "Upgraded to UI v4.8: renamed Tab 6 and all UI labels from delay to propagation, simplified velocity title to Velocity vs position (x), added fixed-5-node fan-out sweep (a = 50 um, dx = 0.40 to 1.00 mm, L = 2 to 5 mm) plus fixed-length 2, 5, and 50 mm passive presets with selectable t(x), dt(x), and Both Y-axis modes, added boxed 3D node legend and progressive real-time Play sweep in DrawWaterfall and DrawMesh, fixed TeeChart Legend.Items.Custom access violation in FinishChart and ClearChart, extended TestHH.dpr (82-line golden output) and crosscheck.py (46/46 PASS), refreshed all Section 2.2 code listings (0 mismatches), captured 4 passive-only Delphi 13 CE screenshots, and appended Section R.3 (Tables R.5 to R.6, Figures R.7 to R.10).",
        "Section 2.2 listings, Section R.3, Tables R.5-R.6, Figs. R.7-R.10, ISS-126",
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
    cur_id = 930001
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

    # Step 3: Append Section R.3 (100% PASSIVE RC ONLY) immediately before sectPr
    r3_nodes = [
        xml_el(
            f'<w:p {NSMAP}><w:pPr>'
            f'<w:pStyle w:val="Heading2"/>'
            f'<w:keepNext/>'
            f'<w:pageBreakBefore/>'
            f'<w:spacing w:before="60" w:after="50"/>'
            f'</w:pPr>{make_run_xml("R.3 Kloter 2 Revision: Passive-Only Propagation Analysis, 3D Delta-x Representation, and Extended Node Sweeps (UI v4.8)", sz_hp=26, bold=True)}</w:p>'
        ),
        make_body_para(
            "Following the Kloter 2 demonstration feedback on 2026-12-10, this addendum documents the targeted passive-cable upgrades in UI v4.8 (ISS-126) while keeping Sections R.1 and R.2 intact. Every experiment, table, and screenshot in Section R.3 is strictly passive RC cable propagation (membrane amplitude attenuating monotonically with distance x, without active Hodgkin-Huxley regeneration). All user-facing Tab 6 captions, axis titles, and legend labels were updated from delay to propagation (tab 6 renamed to 6. APP Propagation (dx)), because delay implies a known target arrival time whereas here arrival time emerges dynamically from cable propagation. The bottom-left velocity chart title was simplified to Velocity vs position (x). In addition, resetting AChart.Legend.Items.Clear followed by AChart.Legend.Items.Custom := False in FinishChart (Unit1.pas, line 1211) and ClearChart (line 1262) eliminated a TeeChart Standard access violation (read of 0x00000040 in DrawItemSymbol) triggered when switching from five sweep series down to two series in Both Y-axis mode. All nine Section 2.2 Pascal listings were remapped and verified against the updated units (0 line mismatches).",
            style="FirstParagraph",
            space_before=12,
            space_after=45,
        ),
        make_body_para(
            "Effect of propagation speed on discrete cable nodes (Kloter 2 Question 1). Across any segment of spacing dx between node j-1 and node j, the inter-node propagation time obeys dt_j = dx / v_j, so faster propagation directly reduces dt_j and flattens the slope 1 / v of both t(x) and cumulative dt(x). On the default passive five-segment sweep (a = 50 um, Ri = 35.4 ohm.cm, Cm = 1 uF/cm2, gm = 0.6773 mS/cm2, D = 0.07062 cm2/ms, passive length constant lambda = 3.229 mm, k = 0.01 ms, driven at node 0 by the tab 1 APG spike), fixing five segments (Nodes 0 to 5) while sweeping dx = 0.40, 0.60, 0.80, and 1.00 mm varies the total cable length across L = 2.0, 3.0, 4.0, and 5.0 mm on a single plot (Figure R.8). At dx = 0.40 mm, L = 2.0 mm is shorter than lambda (L / lambda = 0.62), so axial current blocked by the sealed distal end (dv/dx = 0) accumulates across all five segments: peak potential attenuates from 35.26 to 10.09 mV (76.1% amplitude retention), dt_seg drops monotonically from 0.149 to 0.011 ms, cumulative dt(x) bends concave downward to 0.368 ms, and apparent segment velocity climbs from 2.68 to 35.55 m/s (linear regression velocity v_reg = 5.53 m/s). Enlarging dx to 1.00 mm lengthens the cable to L = 5.0 mm > lambda (L / lambda = 1.55), weakening sealed-end reflection so the first three segments exhibit nearly uniform velocity (3.34 to 3.82 m/s, v_reg = 4.24 m/s, v_end = 14.20 m/s) while distal retention falls to 27.5%. Physiologically, this rising apparent velocity is an artifact of passive electrotonic spread into a finite sealed end, not a biological property of node index: in a real unmyelinated axon, active Na+ regeneration maintains a constant conduction speed scaling with sqrt(a / Ri), whereas in myelinated vertebrate axons high-resistance myelin enables rapid saltatory jumps between anatomical nodes of Ranvier rather than numerical finite-difference grid points.",
            style="BodyText1",
            space_before=12,
            space_after=45,
        ),
        make_body_para(
            "Representation of delta x in the 3D model and real-time playback (Kloter 2 Question 2). Structurally, the 3D waterfall and 3D surface mesh on tab 5 (DrawWaterfall, Unit1.pas line 3396, and DrawMesh, line 3594) already encode the discrete spatial spacing dx: each colored trace corresponds to a single cable node spaced at x_j = j dx, the bold moving black profile links simultaneous Vm(x) across adjacent nodes separated by dx, the header prints dx, node count, and L explicitly, and a boxed right-side legend lists Nodes (dx = 0.40 mm) from Node 0 (0.00 mm, In) to Node 5 (2.00 mm) (Figure R.7). Clicking Play drives a progressive real-time 3D sweep from t = 0 to 60 ms synchronized with the time cursor on Vm(t) and the live spatial wave on Vm(x). Quantitatively, however, a perspective 3D view renders only one dx per run and foreshortens sub-millisecond peak shifts, so Tab 6 remains essential to measure dt_seg(x), t(x), dt_cum(x), and v(x) across multiple dx curves simultaneously.",
            style="BodyText1",
            space_before=12,
            space_after=45,
        ),
        make_body_para(
            "Extended 50 mm passive sweep and selectable t(x) / dt(x) plots. Tab 6 now provides a Passive sweep selector covering the fixed-5-node fan-out (a = 50 um, L = 2 to 5 mm) alongside fixed-length passive cables at L = 2 mm (a = 5 um), 5 mm (a = 5 um), and 50 mm (a = 238 um, lambda = 7.045 mm). A 50 mm passive cable requires the larger radius a = 238 um because at a = 5 um (lambda = 1.021 mm) passive attenuation over 50 mm reaches exp(-50 / 1.021) ~ 5e-22, below floating-point detectability. At a = 238 um and dx = 1.00 mm (51 nodes, r = 0.3362 <= 0.5), all seven node probes at x = 0, 1, 10, 20, 30, 40, and 50 mm remain cleanly detectable (amplitude decaying from 105.264 mV at x = 0 mm to 0.062 mV at x = 50 mm), and the Top-right Y-axis selector plots Cumulative dt(x) from (0, 0) (Figure R.9), Absolute peak time t(x), or Both t(x) and dt(x) [active dx] (Figure R.10, rising in parallel from 3.136 to 7.938 ms and from 0.000 to 4.802 ms). Numerical verification passed across TestHH.dpr (82-line golden output, x87 = SSE2) and independent Python crosscheck.py (46/46 PASS, max |dt_peak| error 0.00066 ms across the 50 mm passive probes).",
            style="BodyText1",
            space_before=12,
            space_after=45,
        ),
        make_caption_para(
            "Table R.5.",
            "Cross-reference of the four passive-only authentic Delphi 13 CE (UI v4.8) screenshots documenting the Kloter 2 upgrades (ISS-126).",
            space_before=25, space_after=25, keep_next=True,
        ),
        make_booktabs_table(
            ["Figure", "Filename (Report/source/fig/)", "Verified Passive-Only Delphi 13 CE (UI v4.8) State Captured"],
            [
                ["Fig. R.7", "fig2_r2d_gui_tab5_3d_passive.png", "Tab 5 passive 5-segment RC cable (a = 50 um, dx = 0.40 mm, L = 2.0 mm): decaying Vm(t), peak envelope Vm(x), and 3D waterfall with boxed Nodes (dx = 0.40 mm) legend."],
                ["Fig. R.8", "fig2_r2d_gui_tab6_5nodes_v48.png", "Tab 6 default 5-node passive sweep (dx = 0.40 to 1.00 mm, L = 2.0 to 5.0 mm): four distinct fanning curves across dt_seg, dt_cum, and Velocity vs position (x), plus Node 0 to 5 table."],
                ["Fig. R.9", "fig2_r2d_gui_tab6_50mm_cum.png", "Tab 6 extended 50 mm passive RC cable (a = 238 um, FTCS, dx = 1.00 to 10.00 mm): 5 curves and all 7 explicit Node Probe Points (0, 1, 10, 20, 30, 40, 50 mm)."],
                ["Fig. R.10", "fig2_r2d_gui_tab6_50mm_both.png", "Tab 6 extended 50 mm passive RC cable with Both t(x) and dt(x) [active dx] selected: parallel rising t(x) (3.136 to 7.938 ms) and dt(x) (0.000 to 4.802 ms) with clean 2-item legend."],
            ],
            [980, 3320, 4726],
            ["center", "left", "left"],
            sz_hp=22,  # explicit 11 pt Times New Roman
            pad_h=44,
        ),
        make_caption_para(
            "Table R.6.",
            "Verified passive-only propagation metrics (UI v4.8, explicit FTCS, k = 0.01 ms, APG drive at x = 0): (A) fixed 5-segment fan-out sweep (a = 50 um), (B) node-by-node breakdown at dx = 0.40 mm, and (C) extended 50 mm passive cable probes (a = 238 um, dx = 1.00 mm).",
            space_before=55, space_after=25, keep_next=True,
        ),
        make_booktabs_table(
            ["Case / Node", "x or L (mm)", "r or Vpeak", "v_reg / amp", "v_end / t_p", "dt_end / dt_c", "A(L)% / v_seg"],
            [
                ("__SUB__", "A. Fixed 5-segment passive sweep (a = 50 um, D = 0.07062 cm2/ms, lambda = 3.229 mm, N = 6)"),
                ["dx = 0.40 mm*", "L = 2.0", "r = 0.4414", "5.53 m/s", "35.55 m/s", "0.011 ms", "76.1%"],
                ["dx = 0.60 mm", "L = 3.0", "r = 0.1962", "4.54 m/s", "23.51 m/s", "0.026 ms", "55.7%"],
                ["dx = 0.80 mm", "L = 4.0", "r = 0.1103", "4.27 m/s", "17.66 m/s", "0.045 ms", "39.3%"],
                ["dx = 1.00 mm", "L = 5.0", "r = 0.0706", "4.24 m/s", "14.20 m/s", "0.070 ms", "27.5%"],
                ("__SUB__", "B. Active 5-segment passive node probes (a = 50 um, dx = 0.40 mm, L = 2.0 mm, dt_tot = 0.368 ms)"),
                ["Node 0 (In)", "0.00", "35.26 mV", "105.26 mV", "3.136 ms", "0.000 ms", "input"],
                ["Node 1", "0.40", "22.91 mV", "92.91 mV", "3.285 ms", "0.149 ms", "2.68 m/s"],
                ["Node 2", "0.80", "16.38 mV", "86.38 mV", "3.393 ms", "0.257 ms", "3.69 m/s"],
                ["Node 3", "1.20", "12.66 mV", "82.66 mV", "3.458 ms", "0.322 ms", "6.20 m/s"],
                ["Node 4", "1.60", "10.70 mV", "80.70 mV", "3.493 ms", "0.357 ms", "11.36 m/s"],
                ["Node 5 (End)", "2.00", "10.09 mV", "80.09 mV", "3.504 ms", "0.368 ms", "35.55 m/s"],
                ("__SUB__", "C. Extended 50 mm passive cable probes (a = 238 um, lambda = 7.045 mm, dx = 1.00 mm, v_reg = 10.34 m/s)"),
                ["Probe 0 (In)", "0.00", "35.264 mV", "105.264 mV", "3.136 ms", "0.000 ms", "100.0%"],
                ["Probe 1", "1.00", "15.095 mV", "85.095 mV", "3.253 ms", "0.117 ms", "80.8%"],
                ["Probe 10", "10.00", "-53.038 mV", "16.962 mV", "4.185 ms", "1.049 ms", "16.1%"],
                ["Probe 20", "20.00", "-66.691 mV", "3.309 mV", "5.160 ms", "2.024 ms", "3.1%"],
                ["Probe 30", "30.00", "-69.319 mV", "0.681 mV", "6.092 ms", "2.957 ms", "0.6%"],
                ["Probe 40", "40.00", "-69.853 mV", "0.147 mV", "7.043 ms", "3.907 ms", "0.1%"],
                ["Probe 50 (End)", "50.00", "-69.938 mV", "0.062 mV", "7.938 ms", "4.802 ms", "0.1%"],
            ],
            [1560, 1140, 1340, 1280, 1240, 1220, 1246],
            ["left", "right", "right", "right", "right", "right", "right"],
            sz_hp=22,  # explicit 11 pt Times New Roman
            pad_h=28,
        ),
        # Page break -> Figures R.7 and R.8 (2 framed authentic passive captures)
        make_image_para(
            rid_for["fig2_r2d_gui_tab5_3d_passive.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2d_gui_tab5_3d_passive.png"),
            "Tab 5 passive RC 3D waterfall with boxed Nodes (dx = 0.40 mm) legend in Delphi 13 CE UI v4.8",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.7.",
            "Authentic Delphi 13 CE screenshot (UI v4.8) of tab 5 (5. APP (Cable Propagation)) on the default passive RC 5-segment preset (a = 50 um, L = 2.0 mm, dx = 0.40 mm, explicit FTCS): monotonically attenuating Vm(t) across Nodes 0 to 5 (top-left, peak 35.26 to 10.09 mV), decaying peak envelope Vm(x) with moving spatial profile at t = 4.50 ms (top-right), and 3D waterfall explicitly labeling dx = 0.40 mm (6 nodes, L = 2.0 mm) with the boxed Nodes (dx = 0.40 mm) legend and real-time Play sweep support (bottom).",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2d_gui_tab6_5nodes_v48.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2d_gui_tab6_5nodes_v48.png"),
            "Tab 6 APP Propagation (dx) 5-node passive fan-out sweep (L = 2 to 5 mm) in Delphi 13 CE UI v4.8",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.8.",
            "Authentic Delphi 13 CE screenshot (UI v4.8) of tab 6 (6. APP Propagation (dx)) on the default 5-node passive sweep (a = 50 um, dx = 0.40, 0.60, 0.80, and 1.00 mm spanning L = 2.0, 3.0, 4.0, and 5.0 mm): inter-node propagation dt decreasing monotonically at dx = 0.40 mm (top-left), four distinct concave-down cumulative dt(x) curves fanning out from (0, 0) (top-right), simplified Velocity vs position (x) plot showing sealed-end reflection weakening as L grows past lambda = 3.229 mm (bottom-left), and complete sweep plus Node 0 to 5 probe summary (bottom-right).",
            space_before=20, space_after=40,
        ),
        # Page break -> Figures R.9 and R.10 (2 framed authentic passive captures)
        make_image_para(
            rid_for["fig2_r2d_gui_tab6_50mm_cum.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2d_gui_tab6_50mm_cum.png"),
            "Tab 6 APP Propagation (dx) extended 50 mm passive cable cumulative sweep in Delphi 13 CE UI v4.8",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
            page_break_before=True,
        ),
        make_caption_para(
            "Figure R.9.",
            "Authentic Delphi 13 CE screenshot (UI v4.8) of tab 6 (6. APP Propagation (dx)) after selecting Fixed L = 50 mm (Passive, a = 238 um, lambda = 7.045 mm, explicit FTCS): five exact-divisor passive curves (dx = 1.00*, 2.00, 2.50, 5.00, and 10.00 mm) across 0 to 50 mm, flat interior inter-node propagation near 0.097 ms/mm (v_reg = 10.34 m/s) with boundary drop confined to the final ~7 mm, and all seven explicit Node Probe Points (0, 1, 10, 20, 30, 40, and 50 mm) displayed in the summary pane.",
            space_before=20, space_after=95,
        ),
        make_image_para(
            rid_for["fig2_r2d_gui_tab6_50mm_both.png"], alloc_id(), alloc_id(),
            os.path.join(FIG_DIR, "fig2_r2d_gui_tab6_50mm_both.png"),
            "Tab 6 APP Propagation (dx) 50 mm passive cable Both t(x) and dt(x) overlay in Delphi 13 CE UI v4.8",
            max_w_in=6.20, max_h_in=3.38, space_before=15, space_after=18,
        ),
        make_caption_para(
            "Figure R.10.",
            "Authentic Delphi 13 CE screenshot (UI v4.8) of tab 6 (6. APP Propagation (dx)) on the 50 mm passive cable with Top-right Y-axis switched to Both t(x) and dt(x) [active dx]: absolute peak arrival time t(x) (vermillion, 3.136 to 7.938 ms) and cumulative propagation dt(x) from (0, 0) (blue, 0.000 to 4.802 ms) plotted together over 0 to 50 mm with an exact two-item legend, confirming the ISS-126 TeeChart Legend.Items.Custom fix.",
            space_before=20, space_after=40,
        ),
    ]

    insert_pos = list(body).index(sect_pr)
    for off, nd in enumerate(r3_nodes):
        body.insert(insert_pos + off, nd)

    # Verify Sections R.1 and R.2 remained byte-for-byte identical
    new_r1_idx = list(body).index(r1_hdr_el)
    r1_r2_after = [
        hashlib.sha256(etree.tostring(el)).hexdigest()
        for el in list(body)[new_r1_idx : new_r1_idx + len(r1_r2_before)]
    ]
    assert r1_r2_before == r1_r2_after, "Section R.1 / R.2 digest mismatch!"
    print(f"Verified {len(r1_r2_after)} Section R.1 + R.2 elements byte-for-byte identical.")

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
    print(f"Embedded {len(new_media)} new passive-only Delphi 13 CE (UI v4.8) screenshots into Section R.3.")
    print(f"Wrote {DST_DOCX} ({os.path.getsize(DST_DOCX):,} B, MD5={md5})")


if __name__ == "__main__":
    main()

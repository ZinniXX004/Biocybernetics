"""Build the Final Project report (Word) from the Markdown sources.

1. Assemble report_part1.md ... report_part3.md (pandoc Markdown with LaTeX
   math; equations become native Word equations).
2. Convert with pandoc, using the student's current report as the reference
   document (styles).
3. Merge: the student's cover and Section 2.1 (problem statement, with its
   heading) are taken unchanged from that report; Chapter I, Sections 2.2 to
   2.4, Chapter III and the references come from pandoc.
   Citations are written as [@key] and numbered in order of first use.
4. Restyle (Times New Roman, justified body, yellow highlighted equations,
   captions, tables), then apply the final format of my reports: spacing
   0 pt before and after with blank paragraphs as spacing, line spacing
   1.15, captions without a dot after the number, blue table headers.
   Zip.

Usage (in this folder):
    python build_report.py "<current report>.docx" "<output>.docx"
Needs pandoc 3.x and lxml. Figures: run figdata.dpr and figs.py first.
Adapted from the build script of Assignment 5.
"""

import copy
import os
import re
import shutil
import subprocess
import sys
import zipfile

from lxml import etree

import docx_fix
import schemafix

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def q(tag):
    p, t = tag.split(":")
    return "{%s}%s" % ({"w": W, "r": R, "m": M}[p], t)


def text_of(el):
    return "".join(el.itertext()).strip()


PROGRAM_DIR = os.environ.get("FP_PROGRAM", os.path.join("..", "..", "Program"))


def routine_lines(unit, routine):
    """First and last line (0-based) of a routine in the implementation part."""
    lines = open(os.path.join(PROGRAM_DIR, unit), encoding="utf-8").read().splitlines()
    impl = next(i for i, ln in enumerate(lines) if ln.strip().lower() == "implementation")
    start = next(i for i in range(impl, len(lines))
                 if re.match(r"(function|procedure)\s+" + re.escape(routine) + r"\b", lines[i]))
    end = next(i for i in range(start, len(lines)) if lines[i] == "end;")
    return lines, start, end


def code_block(unit, routine, omits=""):
    """Routine of a Pascal unit with the line numbers of the file.

    omits: "start marker >> stop marker >> description" groups separated by
    " || "; the lines from the start marker up to (not including) the stop
    marker are replaced by one comment. The stop marker END means the final
    end; of the routine."""
    lines, start, end = routine_lines(unit, routine)
    skip = []
    after = start
    for group in [g for g in omits.split(" || ") if g.strip()]:
        a_mark, b_mark, desc = [x.strip() for x in group.split(">>")]
        # each group is searched after the previous one, so a marker that
        # occurs twice in the routine is found in the right place
        nth = 1
        hit = re.match(r"(.*) #(\d+)$", a_mark)
        if hit:
            a_mark, nth = hit.group(1), int(hit.group(2))
        a = [i for i in range(after, end + 1) if a_mark in lines[i]][nth - 1]
        b = end if b_mark == "END" else next(i for i in range(a + 1, end + 1) if b_mark in lines[i])
        skip.append((a, b - 1, desc))
        after = b
    out, i = [], start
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


def plain_routine(unit, routine):
    lines, start, end = routine_lines(unit, routine)
    return lines[start:end + 1]


REFS = {
    'handout': 'A. Arifin, "Shoulder joint movement model simulation," final project sheet, Biocybernetics (EB234701), Dept. Biomed. Eng., Inst. Teknologi Sepuluh Nopember, Surabaya, Indonesia, 2026.',
    'enoka': 'R. M. Enoka, _Neuromechanics of Human Movement_, 4th ed. Champaign, IL, USA: Human Kinetics, 2008.',
    'winter': 'D. A. Winter, _Biomechanics and Motor Control of Human Movement_, 4th ed. Hoboken, NJ, USA: Wiley, 2009, doi: 10.1002/9780470549148.',
    'dempster': 'W. T. Dempster, "Space requirements of the seated operator: Geometrical, kinematic, and mechanical aspects of the body with special reference to the limbs," Wright Air Development Center, Wright-Patterson Air Force Base, OH, USA, WADC Tech. Rep. 55-159, 1955.',
    'lagr': 'A. Arifin, "Lagrangian and Hamiltonian mechanics," lecture slides, Biocybernetics (EB234701), Dept. Biomed. Eng., Inst. Teknologi Sepuluh Nopember, Surabaya, Indonesia, 2026.',
    'zhang': 'L.-Q. Zhang et al., "Stiffness, viscosity, and upper-limb inertia about the glenohumeral abduction axis," _J. Orthop. Res._, vol. 18, no. 1, pp. 94-100, Jan. 2000, doi: 10.1002/jor.1100180114.',
    'hwang': 'S. Hwang, D. Chang, A. Saxena, E. Oleen, S. L. Paing, J. Atkins, and H. Lee, "Characterization of human shoulder joint stiffness across 3D arm postures and its sex differences," _IEEE Trans. Biomed. Eng._, vol. 71, no. 10, pp. 2833-2841, Oct. 2024.',
    'chang': 'D. Chang, J. Hunt, J. Atkins, and H. Lee, "Validation of a novel parallel-actuated shoulder exoskeleton robot for the characterization of human shoulder impedance," in _Proc. IEEE Int. Conf. Robot. Autom. (ICRA)_, Xi\'an, China, 2021, pp. 10580-10586, doi: 10.1109/ICRA48506.2021.9561776.',
    'ctrl1': 'A. Arifin, "Control engineering in biomedical application 1: Controller," lecture slides, Biocybernetics (EB234701), Dept. Biomed. Eng., Inst. Teknologi Sepuluh Nopember, Surabaya, Indonesia, 2026.',
    'ctrl2': 'A. Arifin, "Control engineering in biomedical application 2: Closed control of gait restoration by functional electrical stimulation (FES)," lecture slides, Biocybernetics (EB234701), Dept. Biomed. Eng., Inst. Teknologi Sepuluh Nopember, Surabaya, Indonesia, 2026.',
    'astromh': 'K. J. Åström and T. Hägglund, _PID Controllers: Theory, Design, and Tuning_, 2nd ed. Research Triangle Park, NC, USA: Instrument Society of America, 1995.',
    'astromw': 'K. J. Åström and B. Wittenmark, _Adaptive Control_, 2nd ed. Reading, MA, USA: Addison-Wesley, 1995.',
    'zn': 'J. G. Ziegler and N. B. Nichols, "Optimum settings for automatic controllers," _Trans. ASME_, vol. 64, pp. 759-768, 1942.',
}


def number_citations(md):
    """Replace [@key] by [n] in order of first use and fill @@REFS@@."""
    order = []
    for key in re.findall(r"\[@(\w+)\]", md):
        if key not in REFS:
            sys.exit(f"unknown reference {key}")
        if key not in order:
            order.append(key)
    md = re.sub(r"\[@(\w+)\]", lambda m: f"[{order.index(m.group(1)) + 1}]", md)
    unused = set(REFS) - set(order)
    if unused:
        sys.exit(f"references never cited: {sorted(unused)}")
    refs = "\n\n".join(f"[{i + 1}] {REFS[k]}" for i, k in enumerate(order))
    if md.count("@@REFS@@") != 1:
        sys.exit("placeholder @@REFS@@ missing in report_part3.md")
    return md.replace("@@REFS@@", refs)


def assemble():
    parts = ["report_part1.md", "report_part2.md", "report_part3.md"]
    md = ""
    for i, part in enumerate(parts):
        text = open(part, encoding="utf-8").read()
        if i == 1:
            text = (
                "# CHAPTER II. RESULT AND ANALYSIS\n\n@@SEC21@@\n\n" + text
            )
        md += text.rstrip() + "\n\n"
    for bad in ("\u2014", "\u2013"):
        if bad in md:
            sys.exit(f"dash character {bad!r} found {md.count(bad)} times")
    md = number_citations(md)
    md = re.sub(r"^@@CODE (\S+) ([\w.]+)(?: \| (.+?))?@@$",
                lambda m: code_block(m.group(1), m.group(2), m.group(3) or ""), md, flags=re.M)
    if "@@CODE" in md:
        sys.exit("unresolved code token")
    open("full.md", "w", encoding="utf-8").write(md)


def unpack(src, dst):
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    with zipfile.ZipFile(src) as z:
        z.extractall(dst)


def put_styles(sroot):
    rpr_tnr = (
        '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
        'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
    )

    def style_xml(sid, name, kind, ppr, rpr, based="Normal"):
        return (
            f'<w:style xmlns:w="{W}" w:type="{kind}" w:customStyle="1" w:styleId="{sid}">'
            f'<w:name w:val="{name}"/><w:basedOn w:val="{based}"/><w:qFormat/>'
            f"<w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>"
        )

    def put(xml):
        new = etree.fromstring(xml)
        sid = new.get(q("w:styleId"))
        for old in sroot.findall(q("w:style")):
            if old.get(q("w:styleId")) == sid:
                if old.get(q("w:customStyle")) is None:
                    new.attrib.pop(q("w:customStyle"), None)
                sroot.replace(old, new)
                return
        sroot.append(new)

    body_p = (
        '<w:spacing w:before="0" w:after="120" w:line="300" w:lineRule="auto"/>'
        '<w:jc w:val="both"/>'
    )
    body_r = rpr_tnr + '<w:sz w:val="24"/><w:szCs w:val="24"/>'
    for sid, name in (
        ("BodyText", "Body Text"),
        ("FirstParagraph", "First Paragraph"),
        ("Compact", "Compact"),
    ):
        put(style_xml(sid, name, "paragraph", body_p, body_r))
    put(
        style_xml(
            "Heading1",
            "heading 1",
            "paragraph",
            '<w:keepNext/><w:pageBreakBefore/><w:spacing w:before="0" w:after="240"/>'
            '<w:jc w:val="center"/><w:outlineLvl w:val="0"/>',
            rpr_tnr
            + '<w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="30"/><w:szCs w:val="30"/>',
        )
    )
    put(
        style_xml(
            "Heading2",
            "heading 2",
            "paragraph",
            '<w:keepNext/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="1"/>',
            rpr_tnr
            + '<w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/>',
        )
    )
    put(
        style_xml(
            "Heading3",
            "heading 3",
            "paragraph",
            '<w:keepNext/><w:spacing w:before="200" w:after="100"/><w:ind w:left="284"/>'
            '<w:outlineLvl w:val="2"/>',
            rpr_tnr
            + '<w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/>',
        )
    )
    put(
        style_xml(
            "Figure",
            "Figure",
            "paragraph",
            '<w:keepNext/><w:spacing w:before="120" w:after="60"/><w:jc w:val="center"/>',
            body_r,
        )
    )
    put(
        style_xml(
            "CaptionText",
            "Caption Text",
            "paragraph",
            '<w:spacing w:before="0" w:after="200"/><w:jc w:val="center"/>',
            rpr_tnr + '<w:i/><w:iCs/><w:sz w:val="22"/><w:szCs w:val="22"/>',
        )
    )
    put(
        style_xml(
            "HighlightedEquation",
            "Highlighted Equation",
            "paragraph",
            '<w:shd w:val="clear" w:color="auto" w:fill="FFF2A8"/>'
            '<w:spacing w:before="60" w:after="120"/><w:ind w:left="567" w:right="567"/>'
            '<w:jc w:val="center"/>',
            body_r,
        )
    )
    put(
        style_xml(
            "Reference",
            "Reference",
            "paragraph",
            '<w:spacing w:before="0" w:after="100"/><w:ind w:left="567" w:hanging="567"/>'
            '<w:jc w:val="both"/>',
            body_r,
        )
    )
    put(
        f'<w:style xmlns:w="{W}" w:type="character" w:customStyle="1" w:styleId="VerbatimChar">'
        '<w:name w:val="Verbatim Char"/><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" '
        'w:cs="Consolas"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr></w:style>'
    )
    put(
        f'<w:style xmlns:w="{W}" w:type="table" w:styleId="Table"><w:name w:val="Table"/>'
        '<w:basedOn w:val="TableNormal"/><w:pPr><w:spacing w:before="20" w:after="20"/>'
        '<w:jc w:val="left"/></w:pPr><w:rPr>'
        + rpr_tnr
        + '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:tblPr><w:tblBorders>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        '</w:tblBorders><w:tblCellMar><w:left w:w="80" w:type="dxa"/>'
        '<w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        '<w:tblStylePr w:type="firstRow"><w:rPr><w:b/><w:bCs/></w:rPr><w:tcPr>'
        '<w:shd w:val="clear" w:color="auto" w:fill="E7E6E6"/></w:tcPr></w:tblStylePr></w:style>'
    )


def set_column_widths(tbl, text_width):
    """Column widths from the content: longest word and square root of length."""
    rows = tbl.findall(q("w:tr"))
    ncol = max(len(r.findall(q("w:tc"))) for r in rows)
    weights = [1.0] * ncol
    for r in rows:
        for j, tc in enumerate(r.findall(q("w:tc"))):
            txt = text_of(tc)
            longest = max((len(w) for w in txt.split()), default=1)
            weights[j] = max(weights[j], longest + 2.0, 4.0 * len(txt) ** 0.5)
    total = sum(weights)
    widths = [int(text_width * w / total) for w in weights]
    grid = tbl.find(q("w:tblGrid"))
    if grid is not None:
        for gc, w in zip(grid.findall(q("w:gridCol")), widths):
            gc.set(q("w:w"), str(w))
    tblpr = tbl.find(q("w:tblPr"))
    layout = tblpr.find(q("w:tblLayout"))
    if layout is None:
        layout = etree.SubElement(tblpr, q("w:tblLayout"))
    layout.set(q("w:type"), "fixed")
    for r in rows:
        for tc, w in zip(r.findall(q("w:tc")), widths):
            tcpr = tc.find(q("w:tcPr"))
            if tcpr is None:
                tcpr = etree.Element(q("w:tcPr"))
                tc.insert(0, tcpr)
            tcw = tcpr.find(q("w:tcW"))
            if tcw is None:
                tcw = etree.Element(q("w:tcW"))
                tcpr.insert(0, tcw)
            tcw.set(q("w:w"), str(w))
            tcw.set(q("w:type"), "dxa")


def format_tables(gbody, text_width):
    for tbl in gbody.iter(q("w:tbl")):
        sty = tbl.find(q("w:tblPr") + "/" + q("w:tblStyle"))
        if sty is not None and sty.get(q("w:val")) == "Table":
            set_column_widths(tbl, text_width)
        tblpr = tbl.find(q("w:tblPr"))
        width = tblpr.find(q("w:tblW")) if tblpr is not None else None
        if width is not None:
            width.set(q("w:type"), "pct")
            width.set(q("w:w"), "5000")
        rows = tbl.findall(q("w:tr"))
        for ri, tr in enumerate(rows):
            trpr = tr.find(q("w:trPr"))
            if trpr is None:
                trpr = etree.Element(q("w:trPr"))
                tr.insert(1 if tr.find(q("w:tblPrEx")) is not None else 0, trpr)
            if trpr.find(q("w:cantSplit")) is None:
                trpr.insert(0, etree.Element(q("w:cantSplit")))
            for para in tr.iter(q("w:p")):
                ppr = para.find(q("w:pPr"))
                if ppr is None:
                    ppr = etree.Element(q("w:pPr"))
                    para.insert(0, ppr)
                if ppr.find(q("w:jc")) is None:
                    jc = etree.SubElement(ppr, q("w:jc"))
                    jc.set(q("w:val"), "left")
                if ri < len(rows) - 1 and ppr.find(q("w:keepNext")) is None:
                    ppr.append(etree.Element(q("w:keepNext")))
        nxt = tbl.getnext()
        if nxt is not None and nxt.tag == q("w:p"):
            ppr = nxt.find(q("w:pPr"))
            if ppr is None:
                ppr = etree.Element(q("w:pPr"))
                nxt.insert(0, ppr)
            sp = ppr.find(q("w:spacing"))
            if sp is None:
                sp = etree.SubElement(ppr, q("w:spacing"))
            sp.set(q("w:before"), "200")
    for para in gbody.findall(q("w:p")):
        sty = para.find(".//" + q("w:pStyle"))
        if (
            text_of(para).startswith("Table ")
            and sty is not None
            and sty.get(q("w:val")) == "CaptionText"
        ):
            para.find(q("w:pPr")).append(etree.Element(q("w:keepNext")))


def code_size(gbody):
    """Code listings at 8 pt, whatever size the token styles carry."""
    for para in gbody.iter(q("w:p")):
        sty = para.find(q("w:pPr") + "/" + q("w:pStyle"))
        if sty is None or sty.get(q("w:val")) != "SourceCode":
            continue
        for run in para.iter(q("w:r")):
            rpr = run.find(q("w:rPr"))
            if rpr is None:
                rpr = etree.Element(q("w:rPr"))
                run.insert(0, rpr)
            for tag in ("w:sz", "w:szCs"):
                el = rpr.find(q(tag))
                if el is None:
                    el = etree.SubElement(rpr, q(tag))
                el.set(q("w:val"), "16")


def indent_prose(elements):
    """First-line indent (1 cm) for prose paragraphs, as in my Word version.

    Display equations, captions, code and table cells keep no indent.
    """
    n = 0
    for el in elements:
        if el.tag != q("w:p"):
            continue
        ppr = el.find(q("w:pPr"))
        sty = None if ppr is None else ppr.find(q("w:pStyle"))
        if sty is None or sty.get(q("w:val")) not in ("BodyText", "FirstParagraph"):
            continue
        if el.find(".//" + q("m:oMathPara")) is not None:
            continue
        words = "".join(t.text or "" for t in el.iter(q("w:t"))).strip()
        if not words:
            continue
        ind = ppr.find(q("w:ind"))
        if ind is None:
            ind = etree.Element(q("w:ind"))
            jc = ppr.find(q("w:jc"))
            if jc is not None:
                jc.addprevious(ind)
            else:
                ppr.append(ind)
        ind.set(q("w:firstLine"), "567")
        n += 1
    return n



# Final format of my reports (as applied to the A4 report in its session 3):
# spacing 0 pt before and after, line spacing 1.15, blank paragraphs as
# spacing, captions without a dot after the number, blue table header.
def _style(p):
    st = p.find(q("w:pPr") + "/" + q("w:pStyle"))
    return "" if st is None else st.get(q("w:val"))


def _is_listing(e):
    if e.tag != q("w:tbl"):
        return False
    tr = e.find(q("w:tr"))
    return tr is not None and re.match(r"\s*\d+\s+(function|procedure|constructor) ", text_of(tr)) is not None


def _is_empty(e):
    return (e.tag == q("w:p") and not text_of(e)
            and e.find(".//" + q("w:drawing")) is None and e.find(".//" + q("m:oMath")) is None)


def _kind(e):
    if e.tag == q("w:tbl"):
        return "listing" if _is_listing(e) else "table"
    if e.tag != q("w:p"):
        return "other"
    st = _style(e)
    if st.startswith("Heading"):
        return st
    if _is_empty(e):
        return "empty"
    if st == "CaptionText":
        return "figcap" if text_of(e).startswith("Figure") else "tabcap"
    if e.find(".//" + q("w:drawing")) is not None:
        return "img"
    return "text"


def final_format(gbody, sroot, mine, blank_style):
    caps = 0
    for e in gbody:
        if e in mine and e.tag == q("w:p") and _style(e) == "CaptionText":
            t = next(iter(e.iter(q("w:t"))), None)
            if t is not None and re.match(r"(Figure|Table) \d+\.\d+\. ", t.text or ""):
                t.text = re.sub(r"^((?:Figure|Table) \d+\.\d+)\. ", r"\1 ", t.text)
                caps += 1

    def blank():
        p = etree.Element(q("w:p"))
        ppr = etree.SubElement(p, q("w:pPr"))
        etree.SubElement(ppr, q("w:pStyle")).set(q("w:val"), blank_style)
        return p

    # direct spacing of my paragraphs goes; spacers become blank paragraphs
    for e in list(gbody):
        if e not in mine or e.tag != q("w:p"):
            continue
        sp = e.find(q("w:pPr") + "/" + q("w:spacing"))
        if _is_empty(e) and sp is not None and sp.get(q("w:lineRule")) == "exact":
            nb = blank()
            e.addprevious(nb)
            gbody.remove(e)
            mine.discard(e)
            mine.add(nb)
        elif sp is not None:
            sp.getparent().remove(sp)
    added = 0
    els = list(gbody)
    for i, e in enumerate(els):
        if e not in mine:
            continue
        k = _kind(e)
        kp = _kind(els[i - 1]) if i else "other"
        kn = _kind(els[i + 1]) if i + 1 < len(els) else "other"
        before = after = False
        if k in ("Heading2", "Heading3") and not kp.startswith("Heading") and kp != "empty":
            before = True
        if k == "Heading1" and kn != "empty":
            after = True
        if k in ("img", "tabcap", "listing") and kp == "text":
            before = True
        if k in ("figcap", "table", "listing") and kn in ("text", "img", "tabcap", "listing"):
            after = True
        if before:
            e.addprevious(blank())
            added += 1
        if after:
            e.addnext(blank())
            added += 1
    targets = {"FirstParagraph", "BodyText", "Compact", "CaptionText", "HighlightedEquation", "Reference",
               "Heading1", "Heading2", "Heading3", "Figure", blank_style}
    for st in sroot.iter(q("w:style")):
        sid = st.get(q("w:styleId"))
        if sid in targets:
            ppr = st.find(q("w:pPr"))
            if ppr is None:
                ppr = etree.SubElement(st, q("w:pPr"))
            sp = ppr.find(q("w:spacing"))
            if sp is None:
                sp = etree.Element(q("w:spacing"))
                order = [q(o) for o in ("w:keepNext", "w:keepLines", "w:pageBreakBefore", "w:widowControl",
                                        "w:numPr", "w:pBdr", "w:shd", "w:tabs", "w:wordWrap")]
                last = None
                for c in ppr:
                    if c.tag in order:
                        last = c
                if last is None:
                    ppr.insert(0, sp)
                else:
                    last.addnext(sp)
            for a in list(sp.attrib):
                del sp.attrib[a]
            sp.set(q("w:before"), "0")
            sp.set(q("w:after"), "0")
            sp.set(q("w:line"), "276")
            sp.set(q("w:lineRule"), "auto")
        if sid == "Table":
            pp = st.find(q("w:pPr") + "/" + q("w:spacing"))
            if pp is not None:
                pp.set(q("w:before"), "0")
                pp.set(q("w:after"), "0")
            shd = st.find(".//" + q("w:tblStylePr") + "/" + q("w:tcPr") + "/" + q("w:shd"))
            if shd is not None:
                shd.set(q("w:fill"), "BDD7EE")
    print("captions without dot", caps, "| blank paragraphs added", added)


def center_figures(elements):
    """Paragraphs that hold only a picture are centred with no indent (user
    feedback 2026-12-01: the figures sat at the left margin)."""
    n = 0
    for el in elements:
        if el.tag != q("w:p") or el.find(".//" + q("w:drawing")) is None or text_of(el).strip():
            continue
        ppr = el.find(q("w:pPr"))
        if ppr is None:
            ppr = etree.Element(q("w:pPr"))
            el.insert(0, ppr)
        for tag in ("w:ind", "w:jc"):
            old = ppr.find(q(tag))
            if old is not None:
                ppr.remove(old)
        ind = etree.SubElement(ppr, q("w:ind"))
        ind.set(q("w:left"), "0")
        ind.set(q("w:firstLine"), "0")
        jc = etree.SubElement(ppr, q("w:jc"))
        jc.set(q("w:val"), "center")
        rpr = ppr.find(q("w:rPr"))
        if rpr is not None:
            ppr.remove(rpr)
            ppr.append(rpr)
        n += 1
    return n


def package_fix(root):
    """Word opens the file only after a repair when settings.xml names
    endnote separators but the package has no endnotes part (the pandoc
    output has none), so the endnote properties go when that part is
    missing. Content type overrides of parts that no longer exist are
    dropped too."""
    settings = os.path.join(root, "word", "settings.xml")
    if not os.path.exists(os.path.join(root, "word", "endnotes.xml")):
        s = open(settings, encoding="utf-8").read()
        s = re.sub(r"<w:endnotePr>.*?</w:endnotePr>", "", s, flags=re.S)
        s = re.sub(r"<w:endnotePr/>", "", s)
        open(settings, "w", encoding="utf-8").write(s)
    if not os.path.exists(os.path.join(root, "word", "footnotes.xml")):
        s = open(settings, encoding="utf-8").read()
        s = re.sub(r"<w:footnotePr>.*?</w:footnotePr>", "", s, flags=re.S)
        open(settings, "w", encoding="utf-8").write(s)
    ct = os.path.join(root, "[Content_Types].xml")
    s = open(ct, encoding="utf-8").read()

    def keep(m):
        part = m.group(1)
        return m.group(0) if os.path.exists(os.path.join(root, *part.split("/"))) else ""

    s = re.sub(r'<Override PartName="/([^"]+)"[^>]*/>', keep, s)
    open(ct, "w", encoding="utf-8").write(s)


def main(src_docx, out_docx):
    assemble()
    unpack(src_docx, "unpacked")
    subprocess.run(
        [
            "pandoc",
            "full.md",
            "-f",
            "markdown-implicit_figures",
            "-o",
            "body.docx",
            f"--reference-doc={src_docx}",
        ],
        check=True,
    )
    unpack("body.docx", "b")

    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    orig = etree.parse("unpacked/word/document.xml", parser)
    gen = etree.parse("b/word/document.xml", parser)
    obody = orig.getroot().find(q("w:body"))
    gbody = gen.getroot().find(q("w:body"))
    ochildren = list(obody)
    idx = {}
    for i, c in enumerate(ochildren):
        if c.tag == q("w:p"):
            idx.setdefault(text_of(c), i)
    # the template repeats the text of its headings in hidden runs, so the
    # headings are found by their start or by containment
    c1 = next(i for t, i in idx.items() if t.startswith("CHAPTER I. FUNDAMENTAL THEORY"))
    i21 = next(i for t, i in idx.items() if "Problems Statement" in t)
    c22 = next(i for t, i in idx.items() if re.match(r"2\.2 Answer", t))
    cover = ochildren[:c1]
    sec21 = ochildren[i21:c22]
    osect = obody.find(q("w:sectPr"))
    while (
        cover
        and cover[-1].tag == q("w:p")
        and not text_of(cover[-1])
        and cover[-1].find(".//" + q("w:drawing")) is None
    ):
        cover.pop()

    orels = etree.parse("unpacked/word/_rels/document.xml.rels")
    grels = etree.parse("b/word/_rels/document.xml.rels")
    omap = {r.get("Id"): r for r in orels.getroot()}
    used_ids = {r.get("Id") for r in grels.getroot()}
    remap = {}

    def import_rel(old_id):
        if old_id in remap:
            return remap[old_id]
        rel = omap[old_id]
        new_id = "rIdOrig" + old_id[3:]
        while new_id in used_ids:
            new_id += "x"
        used_ids.add(new_id)
        new = copy.deepcopy(rel)
        new.set("Id", new_id)
        if rel.get("Type").endswith("/image"):
            name = "orig_" + os.path.basename(rel.get("Target"))
            os.makedirs("b/word/media", exist_ok=True)
            shutil.copyfile(
                os.path.join("unpacked/word", rel.get("Target")),
                os.path.join("b/word/media", name),
            )
            new.set("Target", "media/" + name)
        grels.getroot().append(new)
        remap[old_id] = new_id
        return new_id

    def imported(elements):
        out = []
        for el in elements:
            e = copy.deepcopy(el)
            for node in e.iter():
                for attr in (q("r:embed"), q("r:id"), q("r:link")):
                    if node.get(attr) and node.get(attr) in omap:
                        node.set(attr, import_rel(node.get(attr)))
            out.append(e)
        return out

    cover_x = imported(cover)
    sec21_x = imported(sec21)

    gchildren = [c for c in gbody if c.tag != q("w:sectPr")]
    n_ind = indent_prose(gchildren)
    print("indented paragraphs", n_ind, "| centred figures", center_figures(gchildren))
    for c in list(gbody):
        gbody.remove(c)
    for e in cover_x:
        gbody.append(e)
    for c in gchildren:
        if c.tag == q("w:p") and text_of(c) == "@@SEC21@@":
            for e in sec21_x:
                gbody.append(e)
        else:
            gbody.append(c)
    gbody.append(copy.deepcopy(osect))

    styles = etree.parse("b/word/styles.xml", parser)
    put_styles(styles.getroot())
    pg_w = int(osect.find(q("w:pgSz")).get(q("w:w")))
    mar = osect.find(q("w:pgMar"))
    text_w = pg_w - int(mar.get(q("w:left"))) - int(mar.get(q("w:right")))
    format_tables(gbody, text_w)
    code_size(gbody)
    print("code tables", docx_fix.box_code(gbody))
    keep = {id(e) for e in cover_x} | {id(e) for e in sec21_x}
    mine = {e for e in gbody if id(e) not in keep and e.tag != q("w:sectPr")}
    ids = {st.get(q("w:styleId")) for st in styles.getroot().iter(q("w:style"))}
    final_format(gbody, styles.getroot(), mine, "BodyText6" if "BodyText6" in ids else "BodyText")

    shutil.copyfile("unpacked/word/numbering.xml", "b/word/numbering.xml")
    shutil.copyfile("unpacked/word/settings.xml", "b/word/settings.xml")
    # every media extension needs a Default content type, otherwise Word
    # reports the package as damaged (the cover logo of the template is EMF)
    ct_path = "b/[Content_Types].xml"
    ct = open(ct_path, encoding="utf-8").read()
    media_types = {"png": "image/png", "jpeg": "image/jpeg", "jpg": "image/jpeg",
                   "gif": "image/gif", "emf": "image/x-emf", "wmf": "image/x-wmf",
                   "svg": "image/svg+xml", "tif": "image/tiff", "tiff": "image/tiff"}
    exts = {os.path.splitext(f)[1][1:].lower() for f in os.listdir("b/word/media")}
    for ext in sorted(exts):
        if f'Extension="{ext}"' not in ct:
            if ext not in media_types:
                sys.exit(f"no content type known for media extension {ext!r}")
            ct = ct.replace("<Default ", f'<Default Extension="{ext}" ContentType="{media_types[ext]}"/><Default ', 1)
    open(ct_path, "w", encoding="utf-8").write(ct)
    core = "b/docProps/core.xml"
    if os.path.exists(core):
        c = open(core, encoding="utf-8").read()
        c = re.sub(
            r"<dc:title>.*?</dc:title>|<dc:title/>",
            "<dc:title>Final Project: Shoulder Joint Movement Model Simulation</dc:title>",
            c,
        )
        if "<dc:creator>" not in c:
            c = c.replace(
                "</cp:coreProperties>",
                "<dc:creator>Jeremia Christ Immanuel Manalu</dc:creator></cp:coreProperties>",
            )
        open(core, "w", encoding="utf-8").write(c)

    schemafix.schema_fix(gen.getroot())
    schemafix.drop_empty_separators(gen.getroot())
    schemafix.schema_fix(styles.getroot())
    for tree, path in (
        (styles, "b/word/styles.xml"),
        (gen, "b/word/document.xml"),
        (grels, "b/word/_rels/document.xml.rels"),
    ):
        tree.write(path, xml_declaration=True, encoding="UTF-8", standalone=True)

    targets = {
        os.path.normpath(os.path.join("b/word", r.get("Target")))
        for r in etree.parse("b/word/_rels/document.xml.rels").getroot()
        if r.get("TargetMode") != "External"
    }
    for f in os.listdir("b/word/media"):
        full = os.path.normpath(os.path.join("b/word/media", f))
        if full not in targets:
            os.remove(full)

    package_fix("b")
    if os.path.exists(out_docx):
        os.remove(out_docx)
    with zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as z:
        z.write("b/[Content_Types].xml", "[Content_Types].xml")
        for root, dirs, files in os.walk("b"):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for f in files:
                full = os.path.join(root, f)
                arc = os.path.relpath(full, "b")
                if arc != "[Content_Types].xml":
                    z.write(full, arc)
    print(
        "written",
        out_docx,
        "| cover",
        len(cover_x),
        "| sec21",
        len(sec21_x),
        "| imported rels",
        len(remap),
    )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

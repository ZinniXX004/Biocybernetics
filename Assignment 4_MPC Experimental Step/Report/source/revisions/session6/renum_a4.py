"""Assignment 4, session 6: renumber the Unit1.pas listings of the report.

The reference figure window added lines to Unit1.pas, so the line numbers
printed in the four Unit1.pas listings (and their "{ lines a-b omitted }"
markers) are mapped from the old to the new file with difflib. The listings
of MPCModel.pas are unchanged. Afterwards every numbered listing line is
checked against its source file.

Usage: python3 renum_a4.py <document.xml in> <document.xml out>
           <Unit1.pas old> <Unit1.pas new> <MPCModel.pas>
"""

import difflib
import html
import re
import sys

DOC_IN, DOC_OUT, U1_OLD, U1_NEW, MPC = sys.argv[1:6]


def lines(path):
    return open(path, encoding="ascii").read().replace("\r\n", "\n").split("\n")


old, new, mpc = lines(U1_OLD), lines(U1_NEW), lines(MPC)

# old line number (1-based) -> new line number, for unchanged lines only
MAP = {}
sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
for a, b, n in sm.get_matching_blocks():
    for i in range(n):
        MAP[a + i + 1] = b + i + 1

x = open(DOC_IN, encoding="utf-8").read()
BR = "<w:r><w:br/></w:r>"
NUM_RUN = re.compile(r'(<w:rStyle w:val="DecValTok"/></w:rPr><w:t>)(\d+)(</w:t>)')
OMIT = re.compile(r"lines (\d+)-(\d+) omitted")


def seg_text(s):
    return html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", s)))


def is_unit1(par_segs):
    t = seg_text(par_segs[0])
    return "TForm1." in t or "TChart." in t


checked = 0
changed = 0
out_pars = []
pos = 0
for m in re.finditer(r"<w:p[ >].*?</w:p>", x, re.S):
    p = m.group(0)
    out_pars.append(x[pos : m.start()])
    pos = m.end()
    if '<w:pStyle w:val="SourceCode"/>' not in p:
        out_pars.append(p)
        continue
    segs = p.split(BR)
    unit1 = is_unit1(segs)
    src = new if unit1 else mpc
    new_segs = []
    for s in segs:
        t = seg_text(s)
        mm = re.match(r"^\s*(\d+)  ?(.*)$", t)
        if mm and not OMIT.search(t):
            n = int(mm.group(1))
            if unit1:
                if n not in MAP:
                    raise SystemExit("Unit1 line %d changed: %r" % (n, t))
                nn = MAP[n]
                if nn != n:
                    if len(str(nn)) != len(str(n)):
                        raise SystemExit("width of line number changes at %d" % n)
                    s = NUM_RUN.sub(
                        lambda q: q.group(1) + str(nn) + q.group(3), s, count=1
                    )
                    changed += 1
                n = nn
            code = t[len(re.match(r"^\s*\d+", t).group(0)) :]
            code = (
                code[2:]
                if code.startswith("  ")
                else code.lstrip(" ")
                if code.strip() == ""
                else code[2:]
            )
            if src[n - 1].rstrip() != code.rstrip():
                raise SystemExit("mismatch line %d: %r vs %r" % (n, code, src[n - 1]))
            checked += 1
        elif OMIT.search(t) and unit1:

            def omit(q):
                a, b = int(q.group(1)), int(q.group(2))
                return "lines %d-%d omitted" % (MAP[a], MAP[b])

            s2 = OMIT.sub(omit, s)
            if s2 == s:
                raise SystemExit("omitted marker not renumbered: %r" % t)
            changed += 1
            s = s2
        new_segs.append(s)
    out_pars.append(BR.join(new_segs))
out_pars.append(x[pos:])
open(DOC_OUT, "w", encoding="utf-8").write("".join(out_pars))
print("listing lines checked:", checked, " numbers changed:", changed)

"""Assignment 5, session 3: renumber the Unit1.pas listings of the report.

The reference figure window added lines to Unit1.pas, so the line numbers
printed in the Unit1.pas listings (and their "{ lines a-b omitted }"
markers) are mapped from the old to the new file with difflib. The listings
of KneeModel.pas, LseDemo.pas and KneeView.pas are unchanged. Afterwards
every numbered listing line is checked against its source file.

Usage: python3 renum_a5.py <document.xml in> <document.xml out>
           <Unit1.pas old> <program dir new>
"""

import difflib
import html
import os
import re
import sys

DOC_IN, DOC_OUT, U1_OLD, PROG = sys.argv[1:5]


def lines(path):
    return open(path, encoding="ascii").read().replace("\r\n", "\n").split("\n")


old = lines(U1_OLD)
new = lines(os.path.join(PROG, "Unit1.pas"))
OTHER = {n: lines(os.path.join(PROG, n)) for n in ("KneeModel.pas", "LseDemo.pas", "KneeView.pas")}

MAP = {}
sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
for a, b, n in sm.get_matching_blocks():
    for i in range(n):
        MAP[a + i + 1] = b + i + 1

x = open(DOC_IN, encoding="utf-8").read()
BR = "<w:r><w:br/></w:r>"
NUM_RUN = re.compile(r'(<w:rStyle w:val="DecValTok"/></w:rPr>(?:<w:lastRenderedPageBreak/>)?<w:t>)(\d+)(</w:t>)')
OMIT = re.compile(r"lines (\d+)-(\d+) omitted")


def seg_text(s):
    return html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", s)))


def code_of(t):
    code = t[len(re.match(r"^\s*\d+", t).group(0)):]
    if code.strip() == "":
        return ""
    return code[2:] if code.startswith("  ") else code.lstrip(" ")


def numbered(segs):
    out = []
    for s in segs:
        t = seg_text(s)
        mm = re.match(r"^\s*(\d+)  ?(.*)$", t)
        if mm and not OMIT.search(t):
            out.append((int(mm.group(1)), code_of(t)))
    return out


checked = changed = listings = 0
out_pars = []
pos = 0
for m in re.finditer(r"<w:p[ >].*?</w:p>", x, re.S):
    p = m.group(0)
    out_pars.append(x[pos:m.start()])
    pos = m.end()
    if '<w:pStyle w:val="SourceCode"/>' not in p:
        out_pars.append(p)
        continue
    listings += 1
    segs = p.split(BR)
    unit1 = "TForm1." in seg_text(segs[0])
    if unit1:
        src = new
    else:
        nums = numbered(segs)
        cands = [k for k, L in OTHER.items() if all(n <= len(L) and L[n - 1].rstrip() == c.rstrip() for n, c in nums)]
        if len(cands) != 1:
            raise SystemExit("listing %d: source not found (%r)" % (listings, seg_text(segs[0])[:60]))
        src = OTHER[cands[0]]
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
                    s2 = NUM_RUN.sub(lambda q: q.group(1) + str(nn) + q.group(3), s, count=1)
                    if s2 == s:
                        raise SystemExit("number run not found at %d" % n)
                    s = s2
                    changed += 1
                n = nn
            if src[n - 1].rstrip() != code_of(t).rstrip():
                raise SystemExit("mismatch line %d: %r vs %r" % (n, code_of(t), src[n - 1]))
            checked += 1
        elif OMIT.search(t) and unit1:
            s2 = OMIT.sub(lambda q: "lines %d-%d omitted" % (MAP[int(q.group(1))], MAP[int(q.group(2))]), s)
            if s2 != s:
                changed += 1
            s = s2
        new_segs.append(s)
    out_pars.append(BR.join(new_segs))
out_pars.append(x[pos:])
open(DOC_OUT, "w", encoding="utf-8").write("".join(out_pars))
print("listings:", listings, " listing lines checked:", checked, " numbers changed:", changed)

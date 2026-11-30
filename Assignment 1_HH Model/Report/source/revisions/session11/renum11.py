"""Session 11: Unit1.pas grew by the reference-figure code, so the line
numbers printed in the report listings of Unit1.pas (number runs and
"{ lines a-b omitted }" markers) are mapped from the v4.3 file to the v4.4
file. A listing table can hold routines of HHModel.pas, Unit1.pas and
EquationViewer.pas; each numbered line is assigned to the file whose line
at that number has the same code (lines that match both take the file of
the line before them), and only Unit1.pas lines are renumbered.
Usage: renum11.py old_unit1.pas new_unit1.pas HHModel.pas in.docx out.docx"""

import difflib
import re
import sys
import zipfile
from lxml import etree

OLD, NEW, HH, SRC, DST = sys.argv[1:6]
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def lines_of(name):
    return open(name, encoding="ascii").read().replace("\r\n", "\n").split("\n")


old, new, hh = lines_of(OLD), lines_of(NEW), lines_of(HH)
mp = {}
for a, b, size in difflib.SequenceMatcher(
    None, old, new, autojunk=False
).get_matching_blocks():
    for k in range(size):
        mp[a + k + 1] = b + k + 1  # 1-based line numbers

zin = zipfile.ZipFile(SRC)
root = etree.fromstring(zin.read("word/document.xml"))


def num_text(r):
    rpr, t = r.find(W + "rPr"), r.find(W + "t")
    if rpr is None or t is None:
        return None
    col = rpr.find(W + "color")
    if col is None or col.get(W + "val") != "8C8C8C":
        return None
    return t if re.fullmatch(r"\s*\d+\s+", t.text or "") else None


def same(src, n, code):
    return 0 < n <= len(src) and src[n - 1].strip() == code.strip()


renumbered, markers, bad = 0, 0, []
for tbl in root.iter(W + "tbl"):
    # pass 1: numbered lines with their code, in document order
    items, cur = [], None
    for r in tbl.iter(W + "r"):
        t = num_text(r)
        if t is not None:
            cur = {"t": t, "n": int(t.text), "code": "", "texts": []}
            items.append(cur)
        elif r.find(W + "br") is not None:
            cur = None
            items.append({"br": True})
        else:
            for x in r.iter(W + "t"):
                if cur is not None:
                    cur["code"] += x.text or ""
                else:
                    items.append({"loose": x})
    # pass 2: file of each numbered line
    prev = None
    for it in items:
        if "n" in it:
            u, h = same(old, it["n"], it["code"]), same(hh, it["n"], it["code"])
            if u and not h:
                prev = "U"
            elif h and not u:
                prev = "H"
            elif not u and not h:
                prev = "O"
            it["file"] = prev if prev else "?"
    # lines matching both files before any decided line take the next decision
    nxt = None
    for it in reversed(items):
        if "n" in it:
            if it["file"] == "?":
                it["file"] = nxt or "?"
            else:
                nxt = it["file"]
    # pass 3: rewrite
    last = None
    for it in items:
        if "n" in it:
            last = it["file"]
            if it["file"] == "?":
                bad.append(("undecided", it["n"], it["code"]))
            elif it["file"] == "U":
                if it["n"] not in mp:
                    bad.append(("changed", it["n"], it["code"]))
                    continue
                m = re.fullmatch(r"(\s*)(\d+)(\s+)", it["t"].text)
                width = len(m.group(1)) + len(m.group(2))
                it["t"].text = str(mp[it["n"]]).rjust(width) + m.group(3)
                renumbered += 1
        elif "loose" in it and last == "U" and "omitted" in (it["loose"].text or ""):

            def sub(mo):
                a, b = int(mo.group(1)), int(mo.group(2))
                if a not in mp or b not in mp:
                    bad.append(("marker", a, b))
                    return mo.group(0)
                return "lines %d-%d omitted" % (mp[a], mp[b])

            it["loose"].text = re.sub(
                r"lines (\d+)-(\d+) omitted", sub, it["loose"].text
            )
            markers += 1
if bad:
    sys.exit("not mapped: %r" % bad[:10])
xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
zout = zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    zout.writestr(
        item, xml if item.filename == "word/document.xml" else zin.read(item.filename)
    )
zout.close()
print("Unit1 lines renumbered:", renumbered, "omitted markers:", markers)

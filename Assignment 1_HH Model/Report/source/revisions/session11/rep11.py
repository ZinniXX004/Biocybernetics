"""Session 11 report revision: Section 2.2.1 names the fourth unit and gains
one paragraph on the reference figure window (FigureViewer). Every other
part of the document, including the student's own edits, is copied as it is.
Usage: rep11.py in.docx out.docx"""

import copy
import sys
import zipfile
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
Q = "{%s}" % W
SRC, DST = sys.argv[1], sys.argv[2]

NEW_TEXT = (
    "Besides the derivation sheets, a fourth unit, FigureViewer.pas with its form file "
    "FigureViewer.dfm, shows the figures that the problems are based on, so that every part "
    "of the simulator can be traced back to the material given with the assignment. Its "
    "window has fifteen pages: the HH-Sim 1 overview, the equivalent circuit, the APG "
    "equations, the passive and the active transmission line, the difference formulas and "
    "the results of the lecturer's simulator from the course slides [2][3], and Fig. 1, "
    "Fig. 17 and Fig. 20 of the original paper [1]. The figures are stored in the form as "
    "PNG images, so they are visible in the Form Designer, and they are reproduced unchanged "
    "(cropped and scaled only). Below each figure the window states its source and the tab "
    "or sheet of the program that uses it. The purple Reference figures button of the "
    "toolbar, the same button in tab 6 and the F2 key open the page of the active tab, for "
    "example the APG slide in tab 1, the refractory-period figure of the paper in tab 3 and "
    "the APP slide in tab 5."
)

zin = zipfile.ZipFile(SRC)
root = etree.fromstring(zin.read("word/document.xml"))
body = root.find(Q + "body")
paras = list(body)


def text(p):
    return "".join(t.text or "" for t in p.iter(Q + "t"))


assert not any("FigureViewer" in text(p) for p in paras), "already revised"
arch = [p for p in paras if "is organized in three units." in text(p)]
assert len(arch) == 1
runs = [
    t for t in arch[0].iter(Q + "t") if "organized in three units." in (t.text or "")
]
assert len(runs) == 1
runs[0].text = runs[0].text.replace(
    "organized in three units.", "organized in four units."
)

cap = [p for p in paras if text(p).startswith("Figure 2.2.")]
assert len(cap) == 1
model = [p for p in paras if text(p).startswith("The main window has six tabs")]
assert len(model) == 1
newp = etree.SubElement(body, Q + "p")
body.remove(newp)
newp.append(copy.deepcopy(model[0].find(Q + "pPr")))
r = etree.SubElement(newp, Q + "r")
t = etree.SubElement(r, Q + "t")
t.text = NEW_TEXT
t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
cap[0].addnext(newp)

xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
zout = zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    data = xml if item.filename == "word/document.xml" else zin.read(item.filename)
    zout.writestr(item, data)
zout.close()
print("revised", DST)

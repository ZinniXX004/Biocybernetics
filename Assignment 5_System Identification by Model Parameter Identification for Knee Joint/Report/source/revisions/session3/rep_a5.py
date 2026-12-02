"""Assignment 5, session 3: report paragraph on the reference figure window.

Section 2.2 (program architecture): the unit list names FigureViewer.pas and
one paragraph after it describes the window. The lecture slides on FES gait
control become reference [14]; every earlier reference is first cited before
Section 2.2, so the IEEE order of first citation is kept. Everything else of
the user's document.xml stays as it is. Paragraph pattern of the report: a
FirstParagraph followed by an empty BodyText6 spacer.

Usage: python3 rep_a5.py <document.xml in> <document.xml out>
"""

import re
import sys

DOC_IN, DOC_OUT = sys.argv[1:3]
x = open(DOC_IN, encoding="utf-8").read()


def rep(old, new, what):
    global x
    n = x.count(old)
    if n != 1:
        raise SystemExit("%s: %d matches" % (what, n))
    x = x.replace(old, new)


rep(
    "draws the OpenGL scene, Unit1.pas is the main form and Unit2.pas shows the equation sheet "
    "with the implemented equations in yellow.",
    "draws the OpenGL scene, Unit1.pas is the main form, Unit2.pas shows the equation sheet "
    "with the implemented equations in yellow and FigureViewer.pas shows the reference figures.",
    "unit list",
)

TEXT = (
    "The reference figure window FigureViewer.pas shows the figures on which the program is "
    "built, so that every core part can be traced to the material given with the assignment. It "
    "holds eight figures reproduced unchanged, only cropped and scaled. Five come from the problem "
    "sheet [4], namely the pendulum test with the knee angle measured from the horizontal, the "
    "measured knee angle of the test, the Least Squared Error loop of system, model, squared error "
    "and adaptation algorithm, the error surface with the gradient descent and the charts of the "
    "sine example. Three are slides of the lecture on closed control of gait restoration by "
    "functional electrical stimulation [14], namely the musculoskeletal leg model with its motion "
    "equation, which the sheet also shows, the parameter adaptation by gradient descent and the "
    "response of the knee in the passive test. Figures R1 to R6 are the primary figures and R7 and "
    "R8 additional references, and each page names its source and the part of the program that "
    "uses it. The purple button Reference figures in the header of the main window, or the key F2, "
    "opens the window at the figure of the active tab, R2 for the identification, R3 for the "
    "torques and R6 for the LSE example, and the same button in the equation window opens R4. The "
    "pictures are stored in FigureViewer.dfm, so they are visible in the Form Designer, and the "
    "form is created only when it is opened for the first time."
)
NEW_PAR = (
    '<w:p><w:pPr><w:pStyle w:val="FirstParagraph"/><w:ind w:firstLine="567"/></w:pPr>'
    '<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % TEXT
)
SPACER = '<w:p><w:pPr><w:pStyle w:val="BodyText6"/></w:pPr></w:p>'

ANCHOR = "are replaced by a comment with their line range.</w:t></w:r></w:p>"
if x.count(ANCHOR) != 1:
    raise SystemExit("anchor not unique")
i = x.index(ANCHOR) + len(ANCHOR)
j = x.index("</w:p>", i) + len("</w:p>")
if 'w:val="BodyText6"' not in x[i:j]:
    raise SystemExit("spacer after the architecture paragraph not found")
x = x[:j] + NEW_PAR + SPACER + x[j:]

# reference [14] after [13], same paragraph style
m = list(re.finditer(r'<w:p [^>]*><w:pPr><w:pStyle w:val="Reference"/></w:pPr>.*?</w:p>', x, re.S))
last = [p for p in m if "[13] " in p.group(0)]
if len(last) != 1:
    raise SystemExit("reference [13] not found")
REF14 = (
    '<w:p><w:pPr><w:pStyle w:val="Reference"/></w:pPr><w:r><w:t xml:space="preserve">[14] A. Arifin, '
    "“Control engineering in biomedical application 2: Closed control of gait restoration by "
    "functional electrical stimulation (FES),” lecture slides, Biocybernetics (EB234701), Dept. "
    "Biomed. Eng., Inst. Teknologi Sepuluh Nopember, Surabaya, Indonesia, 2026.</w:t></w:r></w:p>"
)
e = last[0].end()
x = x[:e] + REF14 + x[e:]
if x.count("[14]") != 2:
    raise SystemExit("[14] count %d" % x.count("[14]"))
open(DOC_OUT, "w", encoding="utf-8").write(x)
print("report paragraph and reference [14] added")

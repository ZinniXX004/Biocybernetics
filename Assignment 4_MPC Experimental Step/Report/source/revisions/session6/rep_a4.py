"""Assignment 4, session 6: report paragraph on the reference figure window.

Section 2.2 (program architecture): the unit list names FigureViewer.pas and
one paragraph after it describes the window. Everything else of the user's
document.xml stays as it is. Paragraph pattern of the report: a
FirstParagraph followed by an empty BodyText6 spacer.

Usage: python3 rep_a4.py <document.xml in> <document.xml out>
"""

import sys

DOC_IN, DOC_OUT = sys.argv[1:3]
x = open(DOC_IN, encoding="utf-8").read()


def rep(old, new, what):
    n = x.count(old)
    if n != 1:
        raise SystemExit("%s: %d matches" % (what, n))
    return x.replace(old, new)


def run(text, code=False):
    rpr = '<w:rPr><w:rStyle w:val="VerbatimChar"/></w:rPr>' if code else ""
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, text)


OLD_UNITS = (
    '<w:t xml:space="preserve"> with one tab per problem and the equation window </w:t></w:r>'
    '<w:r><w:rPr><w:rStyle w:val="VerbatimChar"/></w:rPr><w:t>Unit2.pas</w:t></w:r>'
    '<w:r><w:t xml:space="preserve">. The numerical unit'
)
NEW_UNITS = (
    '<w:t xml:space="preserve"> with one tab per problem, the equation window </w:t></w:r>'
    '<w:r><w:rPr><w:rStyle w:val="VerbatimChar"/></w:rPr><w:t>Unit2.pas</w:t></w:r>'
    '<w:r><w:t xml:space="preserve"> and the reference figure window </w:t></w:r>'
    '<w:r><w:rPr><w:rStyle w:val="VerbatimChar"/></w:rPr><w:t>FigureViewer.pas</w:t></w:r>'
    '<w:r><w:t xml:space="preserve">. The numerical unit'
)
x = rep(OLD_UNITS, NEW_UNITS, "unit list")

PARTS = [
    ("The reference figure window ", False),
    ("FigureViewer.pas", True),
    (
        " shows the figures on which the program is built, so that every core part can be "
        "traced to the material given with the assignment. It holds 14 figures reproduced "
        "unchanged, only cropped and scaled: the block diagrams of the problem sheet for "
        "Problems 1 and 3, the slides on the structure of model predictive control, the "
        "bilinear discretisation, the step response model, the discrete observer and the "
        "placement of the observer poles [1], the two pages of the Ho-Kalman step response "
        "realisation with the Hankel matrix and the SVD [5], and three screenshots of the "
        "lecturer's program MPC.exe, in which the lecturer's initials in the window title are "
        "masked. "
        "Figures R1 to R8 are the primary figures and R9 to R14 additional references, and "
        "each page names its source and the part of the program that uses it. The purple "
        "button Reference figures in the header of the main window and in the equation "
        "window, or the key F2, opens the window at the first figure of the active tab: R2 "
        "for Problem 1, R4 for Problem 2 and R7 for Problem 3. The pictures are stored in ",
        False,
    ),
    ("FigureViewer.dfm", True),
    (
        ", so they are visible in the Form Designer, and the form is created only when it "
        "is opened for the first time.",
        False,
    ),
]
NEW_PAR = (
    '<w:p><w:pPr><w:pStyle w:val="FirstParagraph"/><w:ind w:firstLine="567"/></w:pPr>'
    + "".join(run(t, c) for t, c in PARTS)
    + "</w:p>"
)
SPACER = '<w:p><w:pPr><w:pStyle w:val="BodyText6"/></w:pPr></w:p>'

ANCHOR = "keep the line numbers of the files.</w:t></w:r></w:p>"
i = x.index(ANCHOR) + len(ANCHOR)
if x.count(ANCHOR) != 1:
    raise SystemExit("anchor not unique")
# the empty spacer that follows the architecture paragraph
j = x.index("</w:p>", i) + len("</w:p>")
if 'w:val="BodyText6"' not in x[i:j]:
    raise SystemExit("spacer after the architecture paragraph not found")
x = x[:j] + NEW_PAR + SPACER + x[j:]
open(DOC_OUT, "w", encoding="utf-8").write(x)
print("report paragraph added")

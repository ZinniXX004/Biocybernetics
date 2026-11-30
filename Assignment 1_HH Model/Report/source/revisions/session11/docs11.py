"""Session 11 documentation: A1 README, root README (A1 block only),
CHANGELOG.md, ISSUES.md and the .gitignore policy note. Every replacement
must match exactly once; entries of other sessions are not touched."""

import re
import sys


def load(name):
    return open(name, encoding="utf-8", newline="").read().replace("\r\n", "\n")


def save(name, text):
    open(name, "w", encoding="utf-8", newline="\n").write(text)


def rep(text, old, new, name):
    n = text.count(old)
    if n != 1:
        sys.exit("%s: %d matches for %r" % (name, n, old[:80]))
    return text.replace(old, new)


# A1 README
a = load("A1_README.md")
a = rep(
    a,
    "| **Program**  | `HHSimulator`, UI v4.3: six tabs, six derivation windows, CSV and PNG export  |",
    "| **Program**  | `HHSimulator`, UI v4.4: six tabs, six derivation windows, 15 source figures   |",
    "A1",
)
a = rep(
    a,
    "Every equation that the program uses can be opened from the main window in a separate "
    "derivation sheet, where it is highlighted in yellow.\n",
    "Every equation that the program uses can be opened from the main window in a separate "
    "derivation sheet, where it is highlighted in yellow. A second window shows the figures of the "
    "lecture slides and of the 1952 paper that each part of the program starts from, with their "
    "sources, so the simulator can be traced back to the material given with the assignment.\n",
    "A1",
)
FIGS = [
    (
        "R1",
        "HH-Sim 1 overview, the four properties, RK4, 10 µs",
        "Slides [2], HH Simulation, slide 2",
        "Tab 6, F2",
    ),
    (
        "R2",
        "Equivalent circuit of the membrane",
        "Slides [2], HH Neuron Model, slide 3",
        "",
    ),
    ("R3", "Electrical circuit of the membrane, Fig. 1", "Paper [1], p. 501", ""),
    (
        "R4",
        "APG circuit, equations and circled gating equations",
        "Slides [2], HH Simulation, slide 5",
        "Tab 1, F2",
    ),
    (
        "R5",
        "Lecturer simulator, APG result",
        "Slides [2], HH Simulation, slide 6",
        "Tab 2, F2",
    ),
    (
        "R6",
        "Theoretical basis of the refractory period, Fig. 20",
        "Paper [1], p. 534",
        "Tab 3, F2",
    ),
    (
        "R7",
        "C-F converter, simulation condition",
        "Slides [2], HH Simulation, slide 7",
        "Tab 4, F2",
    ),
    ("R8", "Lecturer simulator, C-F result", "Slides [2], HH Simulation, slide 8", ""),
    ("R9", "Passive RC transmission line", "Slides [2], HH Neuron Model, slide 5", ""),
    (
        "R10",
        "Cable with an HH membrane per segment",
        "Slides [2], HH Neuron Model, slide 7",
        "",
    ),
    (
        "R11",
        "APP, neuron, RC line and cable equation",
        "Slides [2], HH Simulation, slide 9",
        "Tab 5, F2",
    ),
    (
        "R12",
        "Integrating a PDE, heat-flow analogy",
        "Slides [2], HH Neuron Model, slide 9",
        "",
    ),
    (
        "R13",
        "PDE solution, central and forward difference",
        "Slides [2], HH Simulation, slide 10",
        "",
    ),
    (
        "R14",
        "Lecturer simulator, APP result",
        "Slides [2], HH Simulation, slide 11",
        "",
    ),
    (
        "R15",
        "Conductance during the propagated action potential, Fig. 17",
        "Paper [1], p. 530",
        "",
    ),
]
hdr = ("Figure", "Content", "Source", "First page of")
w = [max(len(hdr[i]), max(len(f[i]) for f in FIGS)) for i in range(4)]
rows = [
    "| " + " | ".join(hdr[i].ljust(w[i]) for i in range(4)) + " |",
    "| " + " | ".join("-" * w[i] for i in range(4)) + " |",
]
rows += ["| " + " | ".join(f[i].ljust(w[i]) for i in range(4)) + " |" for f in FIGS]
BLOCK = (
    "<details>\n"
    "<summary><b>The fifteen reference figures</b> (from the problem material, with their sources)</summary>\n"
    "<br>\n\n"
    "The purple **Reference figures** button of the toolbar, the same button in tab 6 and F2 open a "
    "window with one page per figure. Each page shows the figure, the part of the program that uses "
    "it and its source. The pictures are stored as PNG in "
    "[`Program/FigureViewer.dfm`](Program/FigureViewer.dfm), so they are visible in the Form Designer. "
    "They are excerpts reproduced unchanged (cropped and scaled only) for study. The name in the "
    "window title of the three screenshots of the lecturer's simulator is masked, as everywhere in "
    "this repository (ISS-110).\n\n" + "\n".join(rows) + "\n\n"
    "</details>\n\n"
)
a = rep(
    a,
    "The LaTeX sources of the sheets are in [Program/Resources/tex](Program/Resources/tex/).\n\n"
    "</details>\n\n",
    "The LaTeX sources of the sheets are in [Program/Resources/tex](Program/Resources/tex/).\n\n"
    "</details>\n\n" + BLOCK,
    "A1",
)
a = rep(
    a,
    '    EV["EquationViewer.pas<br/>derivation windows"]\n',
    '    EV["EquationViewer.pas<br/>derivation windows"]\n'
    '    FV["FigureViewer.pas / .dfm<br/>15 reference figures with sources<br/>(PNG in the form)"]\n',
    "A1",
)
a = rep(a, "    UI --> EV\n", "    UI --> EV\n    UI --> FV\n", "A1")
a = rep(
    a,
    "│   ├── EquationViewer.pas      sheet windows\n",
    "│   ├── EquationViewer.pas      sheet windows\n"
    "│   ├── FigureViewer.pas / .dfm reference figure window (slides, HH 1952)\n",
    "A1",
)
a = rep(
    a,
    "2. Check that `HHModel.pas` and `EquationViewer.pas` are listed in the Project Manager",
    "2. Check that `HHModel.pas`, `EquationViewer.pas` and `FigureViewer.pas` are listed in the Project Manager",
    "A1",
)
a = rep(
    a,
    "| 6. Model and Equations        | Constants, rendered equations, the six sheets                              |",
    "| 6. Model and Equations        | Constants, rendered equations, the six sheets, the reference figures       |",
    "A1",
)
a = rep(
    a,
    "| Keyboard              | F5 runs the active tab, F1 opens its sheet, Esc stops the animation, Alt+F4 or Exit closes           |",
    "| Keyboard              | F5 runs the active tab, F1 opens its sheet, F2 its reference figure, Esc stops the animation         |",
    "A1",
)
save("A1_README.md", a)

# root README: Assignment 1 block
r = load("ROOT_README.md")
r = rep(
    r,
    "Six tabs, six derivation windows with the implemented equations highlighted, CSV and PNG export, "
    "and a CI-checked numerical core.",
    "Six tabs, six derivation windows with the implemented equations highlighted, a window with the "
    "figures of the lecture slides and the 1952 paper that the program starts from, CSV and PNG "
    "export, and a CI-checked numerical core.",
    "root",
)
save("ROOT_README.md", r)

# .gitignore policy note
g = load("gitignore.txt")
g = rep(
    g,
    "# reports and personal administrative files are NOT redistributed.\n",
    "# reports and personal administrative files are NOT redistributed.\n"
    "# Exception (ISS-110): figures cropped from the lecture slides and from\n"
    "# Hodgkin and Huxley (1952) are embedded with their source in\n"
    "# Assignment 1_HH Model/Program/FigureViewer.dfm, as attributed excerpts.\n",
    ".gitignore",
)
save("gitignore.txt", g)

# ISSUES.md: next free number, read right now
iss = load("ISSUES.md")
nums = [int(n) for n in re.findall(r"^\| ISS-(\d+) \|", iss, re.M)]
new = max(nums) + 1
assert new == 110, new
ROW = "| ISS-110 | A1 / UI, copyright    | Figures of the problem material were not shown in the program; lecturer material is not redistributed | Resolved           |"
last = [ln for ln in iss.split("\n") if ln.startswith("| ISS-109 |")][0]
iss = iss.replace(last, last + "\n" + ROW, 1)
iss = (
    iss.rstrip("\n")
    + "\n\n"
    + """### ISS-110 - Reference figures of the problem material

- **Analysis:** the program showed only my own derivation sheets. The
  figures that the problems are built on (equivalent circuit, APG equations,
  transmission lines, difference formulas, results of the lecturer's
  simulator, figures of the 1952 paper) were not visible in the program, so
  it was not clear which part starts from which given material. The
  repository policy (.gitignore) does not redistribute lecturer slides or
  papers.
- **Resolution (UI v4.4):** a fourth unit, `FigureViewer.pas` with
  `FigureViewer.dfm`, one page per figure (15 pages). The pictures are
  cropped and scaled from the PDFs, never redrawn, and stored in the form as
  TPngImage, so they are visible in the Form Designer. Every page states the
  source (slide number or page and figure number of the paper) and the tab
  or sheet that uses the figure. The purple Reference figures button in the
  toolbar and in tab 6 and the key F2 open the page of the active tab. Only
  short attributed excerpts are stored, the PDFs stay ignored, and the
  .gitignore header names this exception. In the three screenshots of the
  lecturer's simulator the name in the window title is masked, so the
  lecturer stays anonymous in the repository as before. The IEEE papers of
  Problem 4 are not used (their figures are results of other models).
- **Status:** resolved. Screenshots of the README and the report still show
  the toolbar without the new button until they are taken again.
"""
)
save("ISSUES.md", iss)

# CHANGELOG.md: newest entry on top of [Unreleased]
c = load("CHANGELOG.md")
ENTRY = """### 2026-11-30 - Assignment 1 (session 11): reference figures of the problem material

#### Added

- `Program/FigureViewer.pas` and `FigureViewer.dfm`: a window with the 15
  figures the program starts from (lecture slides "Hodgkin-Huxley Neuron
  Model" and "Hodgkin-Huxley Neuron Model Simulation", Hodgkin and Huxley
  1952 Fig. 1, 17 and 20). Pictures stored in the form (TPngImage), title,
  link to the program and source line on every page, Previous/Next, Fit to
  window, Copy image, Save PNG (ISS-110).
- `Report/source/revisions/session11/`: crop, form and report scripts of
  this session.

#### Changed

- UI v4.4. `Unit1.dfm`: purple Reference figures button in the toolbar
  and in tab 6, longer note under the sheet buttons. `Unit1.pas`: button
  kind `bkReference`, F2 opens the figure of the active tab,
  `CloseReferenceFigures` in `FormDestroy`. `Project1.dpr` and
  `Project1.dproj` list the new unit (not auto-created).
- Report Section 2.2.1: four units, one paragraph on the reference figure
  window. Numerical results unchanged (`HHModel.pas` untouched).
- README of Assignment 1 (table of the figures, architecture, keyboard),
  the Assignment 1 block of the root README and the .gitignore header.

"""
marker = "## [Unreleased]\n\n"
assert marker in c and "session 11): reference figures" not in c
c = c.replace(marker, marker + ENTRY, 1)
save("CHANGELOG.md", c)
print("docs ok, ISS-%d" % new)

"""Session 6 of Assignment 4: README files, CHANGELOG.md, ISSUES.md and the
.gitignore header for the reference figure window (ISS-113).

Usage: python3 docs_a4.py <repository root in> <out dir>
Writes README.md (root), A4_README.md, CHANGELOG.md, ISSUES.md, gitignore.
"""

import os
import sys

ROOT, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
A4 = os.path.join(ROOT, "Assignment 4_MPC Experimental Step")


def load(path):
    raw = open(path, "rb").read().decode("utf-8")
    crlf = "\r\n" in raw
    return raw.replace("\r\n", "\n"), crlf


def save(name, text, crlf):
    if crlf:
        text = text.replace("\n", "\r\n")
    open(os.path.join(OUT, name), "wb").write(text.encode("utf-8"))


def rep(text, old, new, what):
    n = text.count(old)
    if n != 1:
        raise SystemExit("%s: %d matches" % (what, n))
    return text.replace(old, new)


# ------------------------------------------------------------ A4 README
r, crlf = load(os.path.join(A4, "README.md"))
r = rep(
    r,
    "| [`Unit2.pas`](Program/Unit2.pas) / `.dfm`                      | Equation window (LaTeX sheet stored in the form, used equations in yellow)                                   |\n",
    "| [`Unit2.pas`](Program/Unit2.pas) / `.dfm`                      | Equation window (LaTeX sheet stored in the form, used equations in yellow)                                   |\n"
    "| [`FigureViewer.pas`](Program/FigureViewer.pas) / `.dfm`        | Reference figure window, 14 figures of the given material stored in the form, not auto-created               |\n",
    "a4 unit table",
)
r = rep(
    r,
    "and warnings such as an unstable pole stay in the message log. F1 opens the equations. Every tab",
    "and warnings such as an unstable pole stay in the message log. F1 opens the equations and F2 the reference figures of the active tab. Every tab",
    "a4 keys",
)
FIG_SECTION = """
### Reference figures

The purple Reference figures button in the header and in the equation window, or F2, opens a window with the figures that the program is built on. They are cropped and scaled from the given material, never redrawn, and each page names its source and the part of the program that uses it. R1 to R8 are the primary figures, R9 to R14 additional references for questions. In the three screenshots of the lecturer's program the lecturer's initials in the window title are masked.

| #   | Content                                                        | Source                                   | Opened from         |
| --- | -------------------------------------------------------------- | ---------------------------------------- | ------------------- |
| R1  | Structure of model predictive control                          | MPC lecture slides, slide 16             | all tabs (overview) |
| R2  | Continuous state-space block diagram                           | Problem sheet, Problem 1                 | Problem 1 (F2)      |
| R3  | Bilinear discretisation, Ad, Bd, Cd, Dd                        | MPC lecture slides, slide 11             | Problem 1           |
| R4  | Step response model, h(i) = S(i) - S(i-1)                      | MPC lecture slides, slide 12             | Problem 2 (F2)      |
| R5  | Ho-Kalman steps 1 to 3, Hankel matrix, Ok and Cl               | State space model program slides, page 1 | Problem 2           |
| R6  | Ho-Kalman step 4, SVD, shifted Hankel matrix, A, B, C, D       | State space model program slides, page 2 | Problem 2           |
| R7  | Observer with the gain Kob                                     | Problem sheet, Problem 3                 | Problem 3 (F2)      |
| R8  | Observer error, open-loop prediction, pole placement           | MPC lecture slides, slide 25             | Problem 3           |
| R9  | Discrete state equations (additional)                          | MPC lecture slides, slide 10             | Problem 1           |
| R10 | Lecturer program, Discretization page (additional)             | Screenshot of MPC.exe                    | Problem 1           |
| R11 | Lecturer program, State Space Model page (additional)          | Screenshot of MPC.exe                    | Problem 2           |
| R12 | Plant and observer (additional)                                | Problem sheet, Problem 3                 | Problem 3           |
| R13 | Discrete observer inside the predictive controller (additional) | MPC lecture slides, slide 21             | Problem 3           |
| R14 | Lecturer program, Observer page (additional)                   | Screenshot of MPC.exe                    | Problem 3           |

| Key or mouse         | Action                                                   |
| -------------------- | -------------------------------------------------------- |
| F1                   | Equation window                                          |
| F2                   | Reference figures at the first figure of the active tab  |
| Left and Right arrow | Previous and next figure (in the figure window)          |
| Wheel, Shift + wheel | Scroll the figure, sideways with Shift                   |
| Esc                  | Close the equation or the figure window                  |

The figures are short attributed excerpts stored in `FigureViewer.dfm` as PNG, so they are visible in the Form Designer. The slides and the sheet themselves stay out of the repository (ISS-113). The crop boxes and the scripts that wrote the form are in [`Report/source/revisions/session6`](Report/source/revisions/session6/).
"""
r = rep(
    r,
    '<p align="center"><img src="Program/Resources/sheet_equations.png" alt="Equation sheet of the program" width="70%"></p>\n',
    '<p align="center"><img src="Program/Resources/sheet_equations.png" alt="Equation sheet of the program" width="70%"></p>\n'
    + FIG_SECTION,
    "a4 figure section",
)
r = rep(
    r,
    "2. Check that `MPCModel.pas`, `Unit1.pas` and `Unit2.pas` are in the Project Manager.",
    "2. Check that `MPCModel.pas`, `Unit1.pas`, `Unit2.pas` and `FigureViewer.pas` are in the Project Manager.",
    "a4 build",
)
r = rep(
    r,
    "and the fixes after my first tests in Delphi are ISS-085 to ISS-090 in the [issue log](../ISSUES.md).",
    "and the fixes after my first tests in Delphi are ISS-085 to ISS-090 in the [issue log](../ISSUES.md). The reference figure window is ISS-113.",
    "a4 notes",
)
save("A4_README.md", r, crlf)

# ------------------------------------------------------------ root README
r, crlf = load(os.path.join(ROOT, "README.md"))
r = rep(
    r,
    "the z plane, the singular values and the estimation error, CSV, PNG and .dat export. Full description: **[Assignment 4 README]",
    "the z plane, the singular values and the estimation error, CSV, PNG and .dat export. A purple Reference figures button (F2) shows the 14 figures of the problem sheet, the lecture slides and the lecturer program that each tab is built on. Full description: **[Assignment 4 README]",
    "root a4",
)
save("README.md", r, crlf)

# ------------------------------------------------------------ .gitignore
g, crlf = load(os.path.join(ROOT, ".gitignore"))
g = rep(
    g,
    "# Final Project/Program/FigureViewer.dfm, as attributed excerpts.\n",
    "# Final Project/Program/FigureViewer.dfm, as attributed excerpts.\n"
    "# Exception (ISS-113): figures cropped from the Assignment 4 problem sheet,\n"
    "# the MPC and state space model lectures and the lecturer program are\n"
    "# embedded with their source in\n"
    "# Assignment 4_MPC Experimental Step/Program/FigureViewer.dfm, as\n"
    "# attributed excerpts.\n",
    "gitignore",
)
save("gitignore", g, crlf)

# ------------------------------------------------------------ ISSUES.md
i, crlf = load(os.path.join(ROOT, "ISSUES.md"))
if "ISS-113" in i:
    raise SystemExit("ISS-113 already used")
ISS = """
### ISS-113 - Assignment 4: reference figures of the problem material

- **Analysis:** the program of Assignment 4 showed only my own equation
  sheet. The figures that the three problems are built on (block diagrams
  of the problem sheet, the lecture slides on discretisation, the step
  response model and the observer, the two pages of the Ho-Kalman step
  response realisation, the pages of the lecturer program) were not visible
  in the program, so it was not clear that each core part starts from the
  given material and not from my own design. The repository policy
  (.gitignore) does not redistribute the sheet or the slides.
- **Resolution (session 6):** a fourth unit, `FigureViewer.pas` with
  `FigureViewer.dfm`, following ISS-110. It has one page per figure (14
  pages). R1 to R8 are the primary figures, R9 to R14 additional references
  for questions. The slides and pages were rendered at 150 dpi, the
  pictures of the sheet were taken from the Word file as embedded, then
  cropped, scaled to at most 1200 x 900 px and reduced to a palette,
  never redrawn. They are stored in the form as TPngImage, so they are
  visible in the Form Designer. Every page states the source and the tab
  that uses the figure. The purple Reference figures button in the header
  (Tag 9, deep purple) and in the equation window and the key F2 open the
  first figure of the active tab (R2, R4 or R7). The form is not
  auto-created and is freed in `FormDestroy` of the main form. In the three
  screenshots of MPC.exe the lecturer's initials in the window title are
  masked with the colour of the title bar. To fit the button, the title of
  the main window is 2 px smaller and the help line of the equation window
  is shorter. `MPCModel.pas` is unchanged. Both new forms and the patched
  forms pass `checkdfm2.py`, and `FigureViewer.pas` and `Unit2.pas` compile
  with Free Pascal against stub units. The report has one new paragraph in
  Section 2.2, and the Unit1.pas listings were renumbered (778 listing
  lines checked against the files).
- **Status:** resolved in the sources, waiting for the rebuild in Delphi 13.
  Screenshots of the report still show the header without the new button
  until they are taken again.
"""
i = i.rstrip("\n") + "\n" + ISS
save("ISSUES.md", i, crlf)

# ------------------------------------------------------------ CHANGELOG.md
c, crlf = load(os.path.join(ROOT, "CHANGELOG.md"))
ENTRY = """### 2026-12-02 - Assignment 4: MPC experimental steps (session 6, reference figures of the problem material)

#### Added

- `Program/FigureViewer.pas` and `FigureViewer.dfm`: 14 reference figures of
  the problem sheet, the MPC and state space model lectures and the
  lecturer program, one page each with source and use in the program, not
  auto-created, added to `Project1.dpr` and `Project1.dproj` (ISS-113,
  pattern of ISS-110).
- `Program/Unit1.pas` and `Unit1.dfm`: purple Reference figures button
  (Tag 9), F2, `FigureForActiveTab`, `FormDestroy` that frees the figure
  window (ISS-113).
- `Program/Unit2.pas` and `Unit2.dfm`: Reference figures button and F2 on
  the equation window.
- `Report/source/revisions/session6/`: `crops_a4.py`, `figs_a4.py`,
  `design_a4.py`, `patch_a4.py`, `checkdfm2.py`, `renum_a4.py`, `rep_a4.py`,
  `docs_a4.py`.

#### Changed

- Report Section 2.2: unit list with `FigureViewer.pas` and one paragraph
  on the reference figure window, Unit1.pas listing line numbers and
  omitted-line markers renumbered.
- Title of the main window 2 px smaller, shorter help line in the equation
  window, so the new buttons fit.
- README of Assignment 4 (reference figure table, keys), root README and
  the `.gitignore` header (third figure excerpt exception).

"""
anchor = "## [Unreleased]\n\n"
c = rep(c, anchor, anchor + ENTRY, "changelog")
save("CHANGELOG.md", c, crlf)
print("docs written to", OUT)

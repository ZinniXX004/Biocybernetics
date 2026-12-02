# Session 6 revision (reference figures, ISS-113)

- `crops_a4.py` cut the 14 reference figures. The lecture slides and the
  two pages of the state space model program were rendered at 150 dpi
  (`pdftoppm -r 150`), the pictures of the problem sheet were taken from
  `word/media` of the Word file as embedded, and the three screenshots of
  the lecturer's MPC.exe were cropped to the window content. Everything was
  scaled to at most 1200 x 900 px and reduced to a palette. Nothing was
  redrawn. The lecturer's initials "(C) AA" in the window title of the
  screenshots were covered with the colour of the title bar. The PDFs and
  the screenshots are not in the repository, so the script documents the
  sources and the boxes only.
  Usage: `python crops_a4.py <slide renders> <word media> <screenshots> <out>`.
- `figs_a4.py` holds the title, the use in the program and the source of
  every figure. `design_a4.py` wrote `Program/FigureViewer.dfm` from the
  cropped PNG files (one tab per figure, PNG stored as TPngImage).
  Usage: `python design_a4.py <folder with the PNG files> <out.dfm>`.
- `patch_a4.py` added the Reference figures buttons, F2,
  `FigureForActiveTab` and `FormDestroy` to `Unit1.pas` and `Unit1.dfm`,
  the button and F2 to `Unit2.pas` and `Unit2.dfm`, and the new unit to
  `Project1.dpr` and `Project1.dproj`. `MPCModel.pas` was not touched.
- `checkdfm2.py` (from Assignment 1) checked all three forms: every object
  has its field, every event its handler, object/end balance, and every
  picture decodes as PNG.
- `rep_a4.py` added the paragraph on the reference figure window to
  Section 2.2 of the report and `FigureViewer.pas` to the unit list.
  Everything else of the Word file stayed as it was.
- `renum_a4.py` mapped the Unit1.pas line numbers of the four report
  listings and their `{ lines a-b omitted }` markers to the new file with
  difflib. All 778 numbered listing lines were checked against
  `Unit1.pas` and `MPCModel.pas`.
- `docs_a4.py` updated the README files, CHANGELOG.md, ISSUES.md and the
  .gitignore header.

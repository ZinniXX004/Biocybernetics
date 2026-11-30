# Session 11 revision

- `crops.py` cut the 15 reference figures. Lecture slides were rendered at
  150 dpi and the 1952 paper at 300 dpi (`pdftoppm`), then cropped, scaled
  to at most 1200 x 900 px and reduced to a palette. Nothing was redrawn. The
  name in the window title of the three screenshots of the lecturer's
  simulator was covered with the colour of the title bar (ISS-110). The
  PDFs are not in the repository, so the script documents the crop boxes
  only.
- `design11.py` wrote `Program/FigureViewer.dfm` from the cropped PNG files
  (one tab per figure, title, use in the program, source, picture stored as
  TPngImage). Usage: `python design11.py <folder with the PNG files> <out.dfm>`.
- `patch11.py` added the Reference figures buttons to `Unit1.dfm` and
  `Unit1.pas` and the new unit to `Project1.dpr` and `Project1.dproj`.
- `checkdfm2.py` checked both forms: every object has its field, every
  event its handler, object/end balance, and every picture decodes as PNG.
  Usage: `python checkdfm2.py <form.dfm> <unit.pas> <form class>`.
- `rep11.py` revised Section 2.2.1 of the report (four units, one paragraph
  on the reference figure window), everything else copied as it was.
- `renum11.py` mapped the Unit1.pas line numbers printed in the report
  listings (and the `{ lines a-b omitted }` markers) from UI v4.3 to UI v4.4
  with difflib. Lines of HHModel.pas and EquationViewer.pas stay as they
  were. All 1319 numbered lines were checked against the source files.
- `docs11.py` updated the README files, CHANGELOG.md, ISSUES.md and the
  .gitignore header.

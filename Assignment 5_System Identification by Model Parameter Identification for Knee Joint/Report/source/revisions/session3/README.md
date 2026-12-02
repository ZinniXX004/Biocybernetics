# Session 3 revision (reference figures, ISS-115)

- `crops_a5.py` cut the 8 reference figures. The pictures of the problem
  sheet were taken from `word/media` of the Word file as embedded (no
  upscaling), and slides 53, 59 and 63 of the lecture "Control Engineering
  in Biomedical Application 2" were rendered at 150 dpi
  (`pdftoppm -r 150`) and kept whole. Everything was scaled to at most
  1200 x 900 px and reduced to a palette. Nothing was redrawn. The sheet and
  the slides are not in the repository, so the script documents the sources
  only. Usage: `python crops_a5.py <slide renders> <word media> <out>`.
- `figs_a5.py` holds the title, the use in the program and the source of
  every figure. `design_a5.py` wrote `Program/FigureViewer.dfm` from the
  cropped PNG files (one tab per figure, PNG stored as TPngImage).
  Usage: `python design_a5.py <folder with the PNG files> <out.dfm>`.
- `Program/FigureViewer.pas` follows Assignment 4, with the destructor that
  clears the global window reference (ISS-114), so EXIT and the X button
  stay clean after the window was opened.
- `patch_a5.py` added the Reference figures button (Tag 17, deep purple),
  F2, `FigureForActiveTab` and `CloseReferenceFigures` in `FormDestroy` to
  `Unit1.pas` and `Unit1.dfm`, the button and F2 to `Unit2.pas` and
  `Unit2.dfm`, and the new unit to `Project1.dpr` and `Project1.dproj`.
  `KneeModel.pas`, `LseDemo.pas` and `KneeView.pas` were not touched.
- `checkdfm2.py` (from Assignment 1) checked the three forms: every object
  has its field, every event its handler, object/end balance, and every
  picture decodes as PNG. `FigureViewer.pas` and `Unit2.pas` compiled with
  Free Pascal against stub units.
- `rep_a5.py` added the paragraph on the reference figure window to Section
  2.2 of the report, `FigureViewer.pas` to the unit list and the lecture as
  reference [14]. Every other reference is first cited before Section 2.2,
  so the IEEE order is kept. Everything else of the Word file stayed as it
  was.
- `renum_a5.py` mapped the Unit1.pas line numbers of the report listings and
  their `{ lines a-b omitted }` markers to the new file with difflib. All 763
  numbered listing lines of the 19 listings were checked against
  `Unit1.pas`, `KneeModel.pas`, `LseDemo.pas` and `KneeView.pas`.

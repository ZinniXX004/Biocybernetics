# Changelog

All notable changes to the Biocybernetics (EB234701, Class Q) repository are
recorded here. Format: one dated entry per working session, grouped by
assignment. Issue identifiers (`ISS-xxx`) refer to [ISSUES.md](ISSUES.md).

## [Unreleased]

### 2026-12-08 - Assignment 4: fix Word unreadable-content OOXML defect (ISS-156)

#### Fixed

- `Report/source/revisions/round2/patch_a4_r2.py`: replaced the case-mismatched
  `[Content_Types].xml` substring check (`'Extension="png"' not in ct_text.lower()`)
  with `lxml.etree` inspection plus duplicate `Default/@Extension` and
  `Override/@PartName` assertions, preventing the duplicate `png` default entry
  that triggered Microsoft Word's unreadable-content repair dialog in `83b0b1a`.
  Normalised `w:cnfStyle` header attributes, `w:tblLook w:val="0600"` on
  three-column equation tables, and distinct `pic:cNvPr` IDs above existing
  `wp:docPr` and `pic:cNvPr` maxima (ISS-156).
- Rebuilt `Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 4_MPC Experimental Steps.docx`
  (`2,894,959 B`, MD5 `D2558AA2455B02AB4F24B1F600D450F5`) from the pre-round-2
  backup. Verified with Microsoft Word 16.0 COM (`OpenNoRepairDialog`): `83b0b1a`
  DOCX failed as corrupted, while the rebuilt DOCX opened cleanly with zero
  repair prompt (57 pages, 58 tables, 22 inline shapes, 817 `OMath` objects).

#### Pending

- Re-export `Report/*.pdf` from Microsoft Word after opening the rebuilt DOCX
  without warnings. Apply the blank cover attendance box in P9.

### 2026-12-07 - Assignment 4: MPC experimental steps (round 2 revision, ISS-150 to ISS-155)

#### Added

- `Report/source/revisions/round2/`: `trial_a4.dpr` (Free Pascal driver calling
  unmodified `Program/MPCModel.pas` to export 14 trial CSV datasets and
  `trial_summary.txt` into gitignored `Report/source/data/`), `figs_r2.py`,
  `fragments_a4_r2.py`, `patch_a4_r2.py`, `make_zip_a4.py`, and `README.md`.
- `Report/source/fig/`: four 300-DPI Okabe-Ito trial figures
  (`fig2_r2_p1_tsweep.png`, `fig2_r2_p2_methods_plants.png`,
  `fig2_r2_p2_noise.png`, `fig2_r2_p3_poles_noise.png`).
- Rebuilt gitignored root submission archive
  `5023231017_Jeremia Christ Immanuel Manalu_Assignment 4_MPC Experimental Step.zip`
  with `Program/`, `Data/`, and `README.md` only (23 files including
  `Win32/Debug/Project1.exe`), keeping `Report/` DOCX and PDF separate and
  excluding the problem sheet, `*.dcu`, `__history/`, `*.local`, and logs
  (ISS-150).

#### Fixed

- Master report `Unit1.pas` listings: regenerated `btnP1SimulateClick`,
  `TChart.MouseMove`, `btnP2IdentifyClick`, and `btnP3GainClick` in full with
  zero omitted-line blocks, fixing five stale line numbers and the corrupted
  token `Min(1423, High(LR.SVD.S))` introduced by `session6/renum_a4.py`
  (ISS-151).

#### Changed

- Master report DOCX (patched in place, cover and Section 2.1 byte-identical,
  four student screenshots untouched, default 8 pt `SourceCode` font size
  preserved, LibreOffice preview 57 pages):
  - Added full listings of all missing `MPCModel.pas` numerical helpers
    (`MatCreate` to `MatScale`, `MatMul`, `MatTranspose`, `MatDet` to
    `MatMaxRelDiff`, `MatExp`, `MatColumn`, `MatRow`, `Cx` to `CAbs`,
    `CharPoly` to `PolyDerivEval`, `PolyRoots`, `SortComplex`, `HoKalmanText`).
    All 25 code boxes (1,326 lines) verified line by line against source
    (ISS-152).
  - Converted all 29 numbered display equations (1.1 to 1.20 and 2.1 to 2.9)
    into borderless three-column tables (`964`, `7098`, `964` twips, centred
    OMML, flush-right numbers, `#FFF2A8` highlights kept), split five wide
    equations onto two lines inside the middle cell, and inserted unnumbered
    exam-style intermediate derivation steps in Sections 2.2.1 to 2.2.3
    (ISS-153).
  - Added full-precision OMML matrices (15 and 10 significant digits),
    expanded Tables 2.2 to 2.13 (sampling-time and method sweeps, singularity
    checks, square and rectangular Hankel sizes, forced orders, five plants
    including a third-order system, Gaussian step noise plus 20-trial Monte
    Carlo, 9-regime observer poles with zero-IC sensor-noise amplification,
    multi-plant and rounding-bias checks, master parameter register), Figures
    2.4, 2.7, 2.8, and 2.11, Section 2.4 discussion, and one concise sentence
    per paragraph in Chapter III (still three paragraphs) (ISS-154).
  - Appended a `REVISION LOG` page (`Table R.1`) after References (ISS-155).
- Updated `Assignment 4_MPC Experimental Step/README.md` with round-2 trials,
  scripts, and issue references. `Program/MPCModel.pas` and all Delphi forms
  remained unchanged (CI workflow `a4-model-regression.yml` does not trigger;
  local Free Pascal 3.2.2 verified `TestMPC.dpr` passed with 0 failures).

#### Pending

- Re-export the Assignment 4 PDF from Microsoft Word over `Report/*.pdf`,
  optionally refresh header screenshots if showing the Session 6 purple
  Reference figures button is desired, and apply the blank cover attendance
  box in P9.

### 2026-12-06 - Final Project: lecturer revision (ISS-116)

#### Changed

- `Program/ShoulderModel.pas`: rigid, inelastic body stop at 0° for the
  frontal plane (`ApplyBodyStop`, `PlaneHasBodyStop`, `MakePassive`,
  `HasStop` and `StopDeg` of `TPassiveParams`), applied after every RKN step
  of the passive test and the tracking loop and counted as contact steps;
  the identification runs without it. New reference kind `rkOneMinusCos`,
  r = A (1 − cos 2πft), default frontal target 0 to 20°. New
  `ReferenceRangeDeg`. Grid search rejects gain sets with body contact;
  frontal default gains 10, 5, 1.
- `Program/Unit1.pas`, `Unit1.dfm` (generated): stop set in `ReadPassive`,
  `CheckRelease` refuses a negative frontal release, `ReadReference`
  refuses a negative frontal amplitude, contact steps in the log, passive
  ωn and ζ measured without the stop. New check box "See-through body"; root
  control panel 20 px taller. Frontal gain edits 10, 5, 1; hints of the
  release angle, the frontal amplitude and the phase plot help follow the
  new reference.
- `Program/ArmView.pas`: shoulder joint at x = 21 cm and a 30 cm trunk, so
  the hanging arm is 1.3 cm clear of the body at 0°; `TArmScene.
TransparentBody` draws trunk, head and right arm see-through after the
  arm.
- `Program/Resources/tex/sheet_equations.tex`, `sheet_equations.png`,
  `Unit2.dfm`: equation numbers flush right, body stop row under Eq. 1.8,
  Eq. 1.13 with the shifted frontal target.
- `Program/Verification`: C11 with a 10 N m limit that saturates, new C13
  (reference range, body stop, release, stepper, tracking); `crosscheck.py`
  with the new reference and the stop (19 numbers); golden output
  regenerated.
- Report (Word master, patched by `Report/source/revisions/rev2_patch.py`):
  equation numbers flush right in borderless tables, Section 1.3 as a
  step-by-step derivation with the body stop, Section 1.6 and Eq. 1.13,
  every frontal number and Table 2.9 recomputed, data figures 2.5, 2.7,
  2.9, 2.10 regenerated, listings renumbered and seven listings added.
  `Report/source/figdata.dpr` and `figs.py` produce the new data and
  figures. `docs/img/track.png` and the Final Project README follow.

#### Pending

- Rebuild in Delphi 13 CE, new screenshots for Figures 2.2, 2.3, 2.4, 2.6,
  2.8 and 2.11 to 2.15, PDF export of the report.
### 2026-12-02 - Final Project: exit error after the reference figure window (ISS-114)

#### Fixed

- `Program/FigureViewer.pas`: destructor `TFigureViewerForm.Destroy` sets
  `GFigureForm := nil` when it is the registered instance. The Application
  frees the figure window before the main form at exit, and
  `CloseReferenceFigures` in `FormDestroy` of the main form then freed it a
  second time ("Invalid pointer operation" on EXIT or the X button after
  the window was opened). Same patch as Assignment 1 and Assignment 4. No
  form file, numerical unit or report listing changed (the report does not
  list `FigureViewer.pas`).

### 2026-12-02 - Assignment 5: knee joint model parameter identification (session 3, reference figures)

#### Added

- `Program/FigureViewer.pas` and `FigureViewer.dfm`: 8 reference figures of
  the problem sheet and the lecture on FES gait control (slides 53, 59 and
  63), one page each with source and use in the program, not auto-created,
  destructor that clears the global reference (ISS-114), added to
  `Project1.dpr` and `Project1.dproj` (ISS-115, pattern of ISS-110).
- `Program/Unit1.pas` and `Unit1.dfm`: purple Reference figures button
  (Tag 17), F2, `FigureForActiveTab`, `CloseReferenceFigures` in
  `FormDestroy` (ISS-115).
- `Program/Unit2.pas` and `Unit2.dfm`: Reference figures button and F2 on
  the equation window (opens R4).
- `Report/source/revisions/session3/`: `crops_a5.py`, `figs_a5.py`,
  `design_a5.py`, `patch_a5.py`, `checkdfm2.py`, `rep_a5.py`,
  `renum_a5.py` and a README.

#### Changed

- Report Section 2.2: unit list with `FigureViewer.pas`, one paragraph on
  the reference figure window and reference [14] (lecture slides on FES
  gait control); Unit1.pas listing line numbers and omitted-line markers
  renumbered. `Report/source/report_part2.md` and `build_report.py`
  updated the same way.
- Title of the main window 2 px smaller, shorter help line in the equation
  window, so the new buttons fit.
- README of Assignment 5 (reference figure table, keys), root README and
  the `.gitignore` header (fourth figure excerpt exception).

### 2026-12-02 - Assignment 1 and Assignment 4: exit error after the reference figure window (ISS-114)

#### Fixed

- `Program/FigureViewer.pas` of Assignment 1 and Assignment 4: destructor
  that clears the global window reference, so `CloseReferenceFigures` in
  the main `FormDestroy` no longer frees the window a second time after the
  Application has already freed it ("Invalid pointer operation" on EXIT or
  the X button). No form file changed.

### 2026-12-02 - Assignment 4: MPC experimental steps (session 6, reference figures of the problem material)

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

### 2026-12-01 - Final Project: shoulder joint model (session 5, UI v3.1 and report fixes)

#### Added

- `Program/ShoulderModel.pas`: `TTrackStepper.SetPassive` (passive release
  for the real-time run) and `TResponse.RmseDeg` (running RMSE stored by
  `SimulateTracking`) (ISS-112).
- `Program/Unit1.pas`: Start passive next to Start active, running RMSE
  series on the error chart, Ref. figures button and F2 (ISS-112).
- `Program/Unit1.pas` and `Unit1.dfm`: radio group `rgLivePlane` (sagittal
  only, frontal only, both planes) for the active and the passive real-time
  run, `LivePlaneText`, plane-aware timer, charts and log (ISS-112).
- `Program/FigureViewer.pas` and `FigureViewer.dfm`: ten reference figures
  of the handout and the controller lecture, not auto-created, added to
  `Project1.dpr` and `Project1.dproj` (ISS-112, pattern of ISS-110).
- `Program/Unit2.pas`: Ref. figures button and F2 on the equation sheet.
- `Verification/TestShoulder.dpr`: C12 checks the stored running RMSE and
  the passive stepper, golden file extended (old lines unchanged).
- `Report/source/revisions/figures/`: `crops_fp.py`, `design_fp.py`,
  `checkdfm2.py`.
- `README.md` of the Final Project.

#### Changed

- Report: equations split one number per line, long equations in aligned
  rows, figures centred, Figures 1.3 and 2.1 redrawn, endnote settings
  removed (Word repair prompt), new text on the passive real-time run, the
  running RMSE and the reference figures, Figure 2.14 placeholder (Start
  passive), own cases now Figure 2.15.
- `.gitignore` header names the second figure excerpt exception.

- Report finalized by hand in Word (screenshots in place of the
  placeholders, Table 2.9 cases, figure numbers, emphasis). The Word file
  is now the master: `Report/source/build_report.py` must not be run on it
  again, because it would overwrite these edits. Observation column of
  Table 2.9 filled (arm parameters and damping ratio of each case). PDF
  export of the report added.

#### Fixed

- Build error in `Unit1.pas` (`LRmse` against `LRMSE`, case-insensitive
  duplicate identifier), renamed `LRunRmse`.

### 2026-11-30 - Final Project: shoulder joint model (session 4, UI v3 and report)

#### Added

- `Program/ShoulderModel.pas`: `TTrackSample` and `TTrackStepper` (one
  sample per call, adaptation, cycle records, running RMSE and RMS torque).
  `SimulateTracking` uses it (ISS-111).
- Real-time run in `Unit1.pas`: Start and Stop, `tmrLive`, live charts of
  tabs 2 to 4, live performance card, real-time adaptation (ISS-111).
- `Verification/TestShoulder.dpr`: case C12 (stepper against
  `SimulateTracking`), golden file extended (old lines unchanged).
- `Report/source/`: Markdown sources, `build_report.py` (adapted from
  Assignment 5), `figs.py`, `figdata.dpr` and the data and figures of the
  report.

#### Changed

- UI v3: 3D view in a root column with a splitter, log under the tabs,
  tab 4 holds the phase plots only, form maximized, cycle, gain and
  adaptation charts with series for both planes.
- `ArmView.pas` rewritten: detailed arm and hand, axes, arcs, planes,
  labels, HUD, axis cross, purple gradient.
- Report: Chapters I to III, references and screenshot placeholders in the
  existing Word file (cover and Section 2.1 kept).

### 2026-11-30 - Assignment 1 (session 11): reference figures of the problem material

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
  window. The Unit1.pas line numbers of the listings follow the new file.
  Numerical results unchanged (`HHModel.pas` untouched).
- README of Assignment 1 (table of the figures, architecture, keyboard),
  the Assignment 1 block of the root README and the .gitignore header.

### 2026-11-30 - Assignment 5: knee joint model parameter identification (session 2, program revision)

#### Changed

- `Program/Unit1.dfm` and `Unit1.pas`: new layout. The OpenGL view is a
  column outside the tabs (splitter, camera track bars, Reset view, Labels),
  so it stays visible on every tab. A Run card above the input column holds
  Simulate, Identify, Stop and START REAL-TIME with its speed (x1 to x100).
  The input column shows the knee inputs or the LSE inputs, by tab. The
  first tab shows the angle fit over the full width and J and the parameter
  trajectories below it. The torque chart shows the present state (net
  torque I theta''). The message log scrolls to the newest line (ISS-107,
  ISS-109).
- `Program/KneeView.pas`: labels in the scene (reference lines, theta,
  m g, tau_p), camera line and run caption in the upper left corner, axis
  cross in the lower left corner, wider field of view for a tall panel,
  font lists without an offset (ISS-108).
- `Program/KneeModel.pas`: status isStopped for a run ended by the user.

#### Added

- Real-time run: START REAL-TIME, then STOP. The swing is drawn sample by
  sample on the 3D view and the charts of both tabs until STOP is pressed.
  With "Update parameters after each pass (LSE)" one LSE iteration is made
  per pass, as the earlier programs update once per epoch.
- Save parameters and Load parameters (text file with c, k1 to k4, phi1,
  phi2 and the subject; the earlier parameter.txt keys C, phase_1 and
  phase_2 are also read): `ParamFileLines`, `ParseParamFile` and
  `PassSampleIndex` in `KneeModel.pas`.
- `Verification/TestKnee.dpr`: C16 (parameter file) and C17 (real-time
  scheduling gives the same result as Identify). Golden output updated:
  42 PASS, 0 FAIL.
- `Report/`: the Word report is built from my existing file with
  `Report/source/build_report.py` (cover and Problem Statements imported
  unchanged): Chapter I, Sections 2.2 to 2.4, Chapter III and 13 IEEE
  references, 19 code listings with line numbers, Equations 1.1 to 2.9,
  Tables 1.1 to 2.6 and Figures 1.1 to 2.12. Seven figures are marked
  placeholders for my own screenshots. The file before the build is kept
  as `Report/drafts/Template_before_A5_report.docx`.
- `README.md` of Assignment 5 and its overview picture
  `docs/img/knee-overview-light.png` / `-dark.png`
  (`Report/source/figs.py --readme`).
- Root `README.md`: Assignment 5 row (done), A5 regression badge, Featured
  block, repository layout, CI table and tech stack.
- `Data/`: my exports of the three tabs (`knee_tsident`, `knee_tsanalysis`,
  `knee_tslse` as CSV and PNG, result texts of the first two tabs) and a
  saved parameter file (`knee_parameters.txt`, real-time run stopped after
  48 iterations).
- The data file `passsive2 (1).DAT` is committed for the CI test (ISS-105
  resolved). The demo handout PDFs in the repository root are ignored.

#### Verified

- Free Pascal: 42 PASS, 0 FAIL; the cases C1 to C15 print the same values as
  before.
- Delphi 13 build: 0 errors, 0 warnings, 0 hints. Real-time run at x20 on
  both tabs, STOP keeps the best parameters (49 passes, 48 iterations, RMSE
  1.607 deg), Save parameters writes full precision, the classmate-style
  parameter.txt loads with a warning and k3 > 0 ends each pass without an
  exception, camera track bars and mouse stay in step.

### 2026-11-29 - Assignment 5: knee joint model parameter identification (session 1, program and CI)

#### Added

- `Program/KneeModel.pas`: data reader and release detection (three trials),
  foot and leg anthropometry (Winter), equation of motion with the passive
  torque of the sheet, RK4 with forward sensitivities, J = 1/2 sum e^2 and its
  exact gradient, gradient descent with mu(k) = mu0 / (1 + k / tau), diagonal
  scaling, step limit, rejection of steps that raise J, rest angle, pose of
  the 3D view. Guards for exponent overflow and runaway simulations.
- `Program/LseDemo.pas`: the sine frequency example of the sheet (sheet and
  exact derivative).
- `Program/KneeView.pas`: OpenGL view of the pendulum test (bench, thigh,
  shank and foot from the model's anthropometry, measured leg as a
  transparent copy, angle arc, centre of mass, weight and passive torque).
- `Program/Unit1.pas` and `Unit1.dfm`: three tabs (identification,
  torque and phase plane, LSE example), all charts and series designed in the
  form, animation in real time, CSV, TXT and PNG export.
- `Program/Unit2.pas` and `Unit2.dfm` with `Resources/sheet_equations.png`
  (source `Resources/tex/sheet_equations.tex`): equation sheet, implemented
  equations in yellow.
- `Program/Verification/TestKnee.dpr` and `TestKnee_output.txt`: 15 cases,
  32 checks (data, RK4 order, energy, sensitivities against finite
  differences, identifiability of phi, guards, identification of each trial,
  mass scaling, mu0 variation, LSE example, replay of the earlier
  formulation, rest angle and pose).
- `.github/workflows/a5-model-regression.yml` (Free Pascal, golden output,
  passes actionlint 1.7.7).
- `ISSUES.md`: ISS-092 to ISS-106.

#### Changed

- `Program/Project1.dpr` and `Project1.dproj`: the template of the
  assignment now lists the five units and creates both forms.
- `.gitignore`: problem sheet of Assignment 5, TestKnee build and CSV output.

#### Verified

- Delphi 13 CE build (Win32 Debug): 0 errors, 0 warnings, 0 hints. Trial 1
  identified in 172 iterations: c = 0.3137 N m s/rad, k1 = -3.369 N m,
  k2 = 7.209 /rad, k3 = -2.247 N m, k4 = 1.731 /rad, J from 3.242 to
  0.0951 rad^2, RMSE 1.56 deg (same values as the Free Pascal test).

### 2026-11-28 - Assignment 4: MPC experimental steps (session 5, comparison with the working lecturer program)

#### Changed

- Report (edited in place, my latest revision kept): Section 2.3.4 renamed
  "Comparison with the Lecturer's Program and an Earlier Program" and
  rewritten for the working `MPC.exe` (discretisation, data generator,
  observer gain, three defects of the reference), Table 2.4 extended to nine
  rows, a paragraph added to Section 2.4 and one sentence to the conclusion.
  New `Report/source/patch_session5.py` for these edits; `report_part2.md`
  and `report_part3.md` updated to match.
- `ISSUES.md`: ISS-080 and ISS-083 resolved, ISS-091 added.
- A4 README: finding row on the lecturer program, notes on how it was
  compared.

#### Unchanged

- Program and CI test. The lecturer program uses the same formulas, so no
  numerical change was needed.

### 2026-11-25 - Assignment 4: MPC experimental steps (session 4, pole chart view, pulse convention)

#### Fixed

- `Unit1.pas`: two quick clicks on a legend check box arrived as a double
  click and reset the pole chart to the whole unit circle, where all poles
  merge into one dot. Double clicks on the legend are now ignored, and on
  the pole chart a double click switches between the whole circle and the
  view around the poles (stored by `PlotPoles`, forgotten by CLEAR). A log
  line explains why the circle looks like a vertical line (ISS-089).

#### Changed

- Report (edited in place, my latest revision kept): new paragraph in
  Section 2.2.1 on the two pulse conventions (u(0) = 1 gives the Markov
  parameters, u(0) = 1/T the impulse response of area 1, factor T between
  them, first sample y(0) = 0 with Cd = C, Dd = 0), new paragraph in Section
  2.3.1 with the unit-pulse numbers and the pole chart view (ISS-089,
  ISS-090), and every code listing taken again from the current code.
  New `Report/source/patch_session4.py` for these edits.
- `ISSUES.md`: ISS-086 to ISS-088 retested and resolved, ISS-089 and ISS-090
  added.
- A4 README: pole chart view, pulse convention finding, issue range.

### 2026-11-23 - Assignment 4: MPC experimental steps (session 3, retest fixes, report format, README)

#### Fixed

- `Unit1.pas`: chart hover squared `Integer` pixel offsets, which raised
  `EIntOverflow` on Problem 1, system 1. Offsets are now `Double` and points
  more than 40 pixels away are skipped before the square (ISS-086).
- `Unit1.dfm`: the Reset model button of Problem 1 was cut off at 125 %
  display scaling. Its three buttons share one row and the side cards are
  smaller (616 instead of 650 pixels). Applied to the form that Delphi saved,
  so the IDE changes (subtitle caption, property order) are kept (ISS-087).
- `Unit1.dfm` and `Unit1.pas`: eigenvalue markers of the pole chart were
  invisible (cross marker with the pen switched off). Filled circles now,
  and four decimals on both axes of the pole chart (ISS-088).

#### Changed

- Report (edited in place, my screenshots and the extra System 2 figure
  kept): paragraph spacing 0 pt before and after with blank lines as
  spacing, line spacing 1.15, no dot after the figure and table numbers,
  blue table headers, caption Figure 2.2 for the System 2 screenshot with the
  later figures renumbered, all code listings taken again from the current
  code, and a new paragraph with the listing of `TChart.MouseMove` (ISS-086).
  Code boxes keep single line spacing. The previous file is in
  `Report/drafts/A4_report_before_session3_format.docx`.
- `Report/source/report_part2.md`: the hover paragraph and listing.
  New `Report/source/format_in_place.py` with the in-place edits.
- `ISSUES.md`: ISS-085 retested and resolved, ISS-086 to ISS-088 added.
- A4 README: section with the equations, log10 singular values, export and
  `Data/` described, issue range updated.
- Root README: Assignment 4 marked done, A4 regression badge, Featured block,
  layout and CI tables.

#### Moved

- My chart exports `mpc_tsp1.csv/.png`, `mpc_tsp2.csv/.png`,
  `mpc_tsp3.csv/.png` and `hokalman_process_data.dat` from `Program/` to the
  new `Data/` folder. `mpc_tsp1.png` was saved before ISS-088 and shows the
  pole chart without markers.

### 2026-11-23 - Assignment 4: MPC experimental steps (session 2, form load fix)

#### Fixed

- `Unit1.dfm`: invalid `XValues.Order` values of five line series written
  by the form generator, reported by Delphi 13 when it opened the form
  (ISS-085).

#### Changed

- Singular value chart of Problem 2: log10 sigma on a linear axis instead of
  a logarithmic axis (ISS-085).
- `MPCModel.pas`: `IntPower` in `MatExp`, `LMinv` initialised in
  `Discretise`. The golden output of `TestMPC` is unchanged.

### 2026-11-23 - Assignment 4: MPC experimental steps (session 1, program, CI, report draft)

#### Added

- `Program/MPCModel.pas`: numerical unit without UI. Matrix helpers
  (Gauss-Jordan inverse, determinant, matrix exponential), bilinear
  discretisation with the lecture formula, the standard form and the
  zero-order hold, discrete step and pulse responses, exact sampled
  continuous responses, eigenvalues (closed form for n = 2, shifted and
  scaled characteristic polynomial for n > 2), Markov parameters, Hankel
  matrices, my own one-sided Jacobi SVD, the Ho-Kalman realisation with
  its .dat text, the closed-form observer gain of a 2 x 2 plant and the
  observer simulation.
- `Program/Unit1.pas` and `Unit1.dfm`: main form with one tab per problem.
  Every chart, series, legend with check boxes, axis title, table with keys
  and defaults, radio group and button is designed in the form. Gradient
  buttons by group (EXIT red, CLEAR green), card title strips by role,
  nearest-point value box on the charts, wheel zoom, CSV, PNG and .dat
  export, input checks and an error log.
- `Program/Unit2.pas` and `Unit2.dfm`: equation window with the LaTeX sheet
  `Resources/tex/sheet_equations.tex` (used equations in yellow).
- `Program/Verification/TestMPC.dpr` and the golden file
  `TestMPC_output.txt` (42 checks, 0 failures with FPC 3.2.2), and the
  workflow `a4-model-regression.yml` (path filter on the A4 files only).
- `Report/source`: Markdown chapters, `figs.py` and the build scripts
  adapted from Assignment 3. The cover and Section 2.1 of my report are
  copied unchanged.
- `README.md` of the assignment and `docs/img/mpc-overview-*.png`.
- ISS-079 to ISS-084.

#### Changed

- `Program/Project1.dpr` and `Project1.dproj`: `MPCModel.pas` and `Unit2.pas`
  added, application title set.
- `Program/Unit1.pas` and `Unit1.dfm` of the empty template were replaced.
- The report Word file was rebuilt from the sources. My version before the
  rebuild is kept in `Report/drafts/Template_original_before_A4_report.docx`.

### 2026-11-17 - Final Project: shoulder joint model (session 3, build fix and UI v2)

#### Fixed

- Delphi 13 build error E2018 in `btnSweepClick` (string helper on a
  `TCaption`) and the settings key with "=" (ISS-077).

#### Changed

- `Unit1.pas` / `Unit1.dfm` UI v2 (ISS-078): card title strips designed in
  the form, colour groups for the buttons (EXIT red, CLEAR green), fade on
  hover and pressed state, three-stop header gradient, hot-tracked tabs,
  radio groups for the table and the adaptation mode.
- Charts: nearest-point cross-hair with a value box, in addition to zoom,
  pan, wheel zoom, double-click reset and legend check boxes.
- Error handling: busy guard for every computation, checks of input
  combinations, warning for C and k of another arm, out-of-date marker after
  an input change.

### 2026-11-16 - Assignment 3: Ziegler-Nichols PID (session 5, report final, release)

#### Added

- `Report/source/docx_fix.py` and `fix_report.py`: changes to a report that
  was already edited in Word, without touching the rest of the document.
  `build_report.py` uses the same code-frame function.

#### Changed

- Report (my version with the screenshots and my own edits, 33 pages):
  every code listing from Section 2.2 on sits in a table of one column and
  one row; the main-program lines of Section 2.1 quote `Unit1.pas` with
  their line numbers (the earlier lines used shortened names).
- `build_report.py`: the line numbers quoted in Section 2.1 are taken from
  `Unit1.pas`, and the build stops when a quote is not found.
- ISS-069 to ISS-071 confirmed by my retest of UI v3.

#### Fixed

- References chapter filled with the eight IEEE entries (ISS-076).

#### Overwritten or kept

- Overwritten: the A3 report, `build_report.py`, `report_part3.md`. My
  Word version before this change is kept outside the repository. My
  edits of the report text and the screenshots are unchanged.

### 2026-11-16 - Assignment 3: Ziegler-Nichols PID (session 4, report for UI v3)

#### Changed

- Report rebuilt from the sources for UI v3 (30 pages). Section 2.2.5: a
  paragraph on the robustness of the form (separate impulse and step
  charts with fixed legends, error log, chart navigation, panel colours)
  and the listing of `TForm1.AppException`; every Unit1 listing carries
  the line numbers of the current file.
- Section 2.3.1 and the screenshot placeholders: Figure 2.2 and Figure 2.3
  now show both charts of the first tab for plant 1 and plant 2 (before:
  step response and impulse response of plant 1 only); Figures 2.4, 2.8
  and 2.9 describe the UI v3 window.
- Figures 2.10 to 2.13 and Tables 2.1 to 2.5 are unchanged: they come from
  `ZNModel.pas`, whose results did not change (`TestZN` output identical).

#### Overwritten or kept

- Overwritten: the A3 report, `report_part2.md`, `report_part3.md`. The
  previous versions are kept outside the repository.

### 2026-11-16 - Final Project: shoulder joint model (session 2, core, tests, form)

#### Added

- `Final Project/Program/ShoulderModel.pas`: numerical core without user
  interface. Arm from BW, BH and five segment tables (Equations 1.1 to 1.4),
  motion equation from the Lagrangian (Equation 1.8), RKN step of the lecture
  (Equation 1.12), passive release test with the measurement of wn and zeta
  and the iteration of C and k (Equations 1.9 to 1.11), positional PID of
  the lecture (Equation 1.14), RMSE and settling time (Equation 1.15), grid
  search of the gains, per-cycle and per-sample adaptation (Equations 1.16
  and 1.17), optional torque limit.
- `Final Project/Program/Verification/TestShoulder.dpr` with eleven cases,
  golden output `TestShoulder_output.txt` (0 failures) and `crosscheck.py`,
  an independent Python version with classic RK4 (15 checks pass).
- `.github/workflows/fp-model-regression.yml`: Free Pascal build, golden
  comparison and Python cross-check.
- `Resources/tex/sheet_equations.tex` and the rendered sheet: arm model,
  Lagrangian derivation, passive test, RKN, PID and adaptation, used
  equations in yellow.
- `Unit1.pas` / `Unit1.dfm` (four tabs, every chart, series, legend and
  default value designed in the form), `Unit2.pas` / `Unit2.dfm` (equation
  sheet) and `ArmView.pas` (OpenGL arm). Gradient buttons with hover and
  pressed states, EXIT and CLEAR, input checks, warnings and a global error
  handler. Not yet compiled in Delphi 13.

#### Changed

- Literature targets of the passive test confirmed as far as the open
  sources allow: frontal k 30 Nm/rad, sagittal k 17.4 Nm/rad, damping ratio
  0.76 in both planes (ISS-068).
- Measurement of the damping ratio from the two extrema after the release
  (ISS-073).

### 2026-11-15 - Assignment 3: Ziegler-Nichols PID (session 3, UI v3)

#### Fixed

- Access violation and a frozen chart after the first Impulse Response run
  (ISS-069): tab 1 now has separate impulse and step charts with fixed
  legends; legends are no longer changed at run time in any tab.
- Unexpected errors are written to `ZNTuning_error.log` and the same error
  is shown at most once every 2 s (ISS-069).
- Wheel zoom at the cursor, double click for the full view, full view after
  every run (ISS-070).
- Equation window: wheel and touchpad scrolling, drag, Ctrl + wheel or
  pinch zoom (ISS-071).
- Delphi hints H2077 and H2443 (ISS-072).

#### Changed

- Panel headers coloured by role: blue for actions, green for editable
  inputs, red to orange for messages and warnings, teal for computed
  results, slate for help, indigo for the closed-loop performance.
- Fonts: Segoe UI Semibold for the title, panel headers and the stability
  line, Consolas for every number field and the log.
- The message log is a `TRichEdit`: warnings in bold orange, errors in bold
  red.
- The header subtitle keeps the text I set in the Form Designer (name and
  student number only).

#### Overwritten or kept

- Overwritten: `Unit1.pas`, `Unit1.dfm`, `Unit2.pas`, `Unit2.dfm`,
  `ZNModel.pas`. The copies saved by the IDE before this change are kept
  outside the repository; the empty `lblSubtitleClick` handler that the IDE
  had added was not carried over.

### 2026-11-15 - Final Project: shoulder joint model (session 1, study)

#### Added

- Study of the FP handout, my Biomodelling wrist FP, the senior shoulder
  programs and the lecture material on PID and adaptive PID. Findings are
  logged as ISS-063 to ISS-067.
- Design decisions for the FP. Dempster segment weights as the default
  (other investigators selectable in the program), a sinusoidal reference
  that follows the lecturer screenshot with editable amplitude and
  frequency (0.25 Hz default, 0.1, 0.5 and 1.0 Hz as further speeds),
  passive C and k found by an automatic iteration towards targets taken
  from shoulder impedance studies, and one program with one tab per
  problem.

#### Fixed

- `.github/workflows/a3-model-regression.yml` watched the A2 workflow file
  in its path filter (ISS-062).

### 2026-11-14 - Assignment 3: Ziegler-Nichols PID (session 2, UI v2)

#### Fixed

- `Unit1.dfm` could not be loaded: `ItemIndex` of the two radio groups was
  written before their font (ISS-061); both now use the property order of
  Delphi, and the form generator writes the same order.
- Delphi 13 build warnings W1036 (`LY`, two places) and hint H2269
  (`MouseWheelHandler`) (ISS-058).

#### Changed

- `Unit1.pas` / `Unit1.dfm` rebuilt as UI v2 (ISS-059): header with
  Equations, Export CSV, Export PNG, CLEAR and EXIT; simulation settings and
  a message log on the left; tabs Plant Model and RK4, ZN Method 1, ZN
  Method 2 with Plant 1 / Plant 2 buttons, P / PI / PID radio buttons,
  editable R, L, Ku, Pu, Kp, Ki, Kd, Test Ku, performance fields and three
  separate charts per ZN tab. Gradient buttons with hover and pressed
  states and gradient card headers, painted by a TPanel interposer.
  Input checks, warnings and a global exception handler.
- `ZNModel.pas`: `SimulateImpulse` added, `SimulatePLoop` public, peak
  value MP and Max Value in the results, equation mentions without
  brackets.
- `Program/Verification/TestZN.dpr`: case C9 (impulse response); golden
  output extended (0 failures).
- Report: code in the answer boxes of Section 2.1, equation mentions
  written as "Equation 2.1", Section 2.2.2 with the impulse response,
  Section 2.2.5 with the Unit1 routines of UI v2 (UI lines omitted),
  Section 2.3.1 rewritten for the tabs, nine screenshot placeholders,
  data figures renumbered to Figures 2.10 to 2.13.
- `Assignment 3_Preliminary/README.md`: program section for the tabs.

#### Overwritten or kept

- Overwritten: `Unit1.pas`, `Unit1.dfm`, `ZNModel.pas`, `TestZN.dpr`,
  `TestZN_output.txt`, the A3 report and its sources.
- Moved out of the repository: `Report/source/fig/fig2_8.png` and
  `fig2_9.png` (old numbering) to the ignored `Claude outputs` folder.

### 2026-11-14 - Assignment 3: Ziegler-Nichols PID (session 1)

#### Analysed

- Problem sheet, the ZN slides (Method 1 reaction curve and table, Method 2
  critical gain and table), the controller slides (RK-Nystrom, PID forms,
  program example) and earlier student PID programs (reference only).
- Plant 1 `1/(s^2+0.5s+1)`: tangent at the inflection point gives
  R = 0.7115, L = 0.4559 s, T = 1.4054 s (analytic and RK4).
- Plant 2 `(2s+1)/(s^2+1.5s+1)`: realised as `z'' = -1.5z' - z + x`,
  `y = z + 2z'`; the largest slope is at t = 0, so L = 0 without delay.
- Neither plant has a finite critical gain under P control; the Ku of a
  sampled simulation is 1/dt for both plants (ISS-051).
- ZN PI gains destabilise plant 1 for both methods; P and PID are stable
  (ISS-054).

#### Decided

- Adjustable input dead time theta, default 0.1 s (ISS-051).
- Input held constant over one RK step (ISS-052); tangent from the RK state
  (ISS-053); derivative term without kick at t = 0 (ISS-056).

#### Added

- `Assignment 3_Preliminary/Program/ZNModel.pas`: numerical unit without UI
  (plant functions, RK4-Nystrom step, dead-time buffer, ZN Method 1 with
  the tangent, Method 2 with the analytic phase crossover and a simulated
  bisection, gain tables, closed-loop PID with overshoot, rise and settling
  time, steady-state error, IAE, ISE and a stability test).
- `Unit1.pas` / `Unit1.dfm`: main form (template `Form1` kept): plant and
  method radio groups, parameter table, buttons, gain table, result memo,
  status bar and four charts with all series, titles, axis titles and
  legends designed in the form (Okabe-Ito colours). CSV and PNG export,
  input checks, no crash on unstable loops, chart wheel guard (ISS-019).
- `Unit2.pas` / `Unit2.dfm`: equation window, LaTeX sheet stored in the
  form as `TPngImage`, implemented equations highlighted
  (`Resources/tex/sheet_equations.tex`, `Resources/sheet_equations.png`).
- `Program/Verification/TestZN.dpr` and golden `TestZN_output.txt`
  (cases C1 to C8, 0 failures with FPC 3.2.2).
- `.github/workflows/a3-model-regression.yml` (checkout@v6, actionlint
  clean).
- Report: Chapter I, Sections 2.2 to 2.4, Chapter III and IEEE references
  written into my template (cover and Section 2.1 unchanged); sources and
  build scripts in `Report/source/` (`report_part1-3.md`, `figs.py`,
  `build_report.py`, `schemafix.py`, CSV data from `TestZN --csv`).
- `Assignment 3_Preliminary/README.md` and `docs/img/zn-overview-*.png`.

#### Changed

- `ISSUES.md`: ISS-049 to ISS-057; personal names replaced by anonymous
  labels (ISS-055).
- `README.md` (root): Featured section with one block per finished
  assignment (A2 and A3 added), A1 status "done", A3 row, badge and CI row,
  lecturer row anonymous.
- `Assignment 1_HH Model/README.md`, `Assignment 2_.../README.md`: lecturer
  row and reference [2] anonymous.
- `.gitignore`: the problem sheet of Assignment 3 (`*.pdf`, `*.docx` in the
  assignment folder) is lecturer material and is not versioned.
- `Assignment 3_Preliminary/Program/Project1.dpr` and `Project1.dproj`:
  `ZNModel.pas` and `Unit2.pas` (form `FormEquations`) registered.

#### Overwritten or kept

- Overwritten: template `Unit1.pas`, `Unit1.dfm` and `Project1.dpr` of
  Assignment 3 (empty form), and the A3 report template (Chapter I to the
  references were left over from Assignment 2). A copy of the template is
  kept in `Report/drafts/Template_original_before_A3_report.docx`.
- Kept: `Project1.res`, `Project1.dproj.local`, the problem sheet. Nothing
  deleted.

### 2026-11-09 - Assignment 2: Lagrangian and Hamiltonian Mechanics (sessions 11-13)

#### Added

- `Assignment 2_.../Program/`: my Delphi 13 program (spherical pendulum,
  Lagrange and Hamilton). `PendulumModel.pas` is the numerical unit without
  UI code (Lagrange and Hamilton right-hand sides, RK4, energy, conical rate,
  exact planar period); `Unit1` is the main form with a preset box, the
  parameter table, a result memo and four charts designed in the form
  (position of both methods, velocity, momentum, path seen from above);
  `Unit2` shows the LaTeX-rendered equation sheet (equations used by the
  program highlighted in yellow), opened with the Equations button or F1.
  `Project1.dpr` and `Project1.dproj` list the three units.
- `Program/Verification/TestPendulum.dpr` and `TestPendulum_output.txt`:
  FPC test of `PendulumModel.pas` (planar periods, conical pendulum,
  Lagrange vs Hamilton, conservation of H and p_phi, turning angle, length
  variation); `--csv DIR` writes the presets used for the report figures.
- `.github/workflows/a2-model-regression.yml`: compiles the test with Free
  Pascal 3.2.2, compares it with the golden output and checks the exit code.
- Report (16 pages): Chapter I (Lagrangian, Hamilton's principle,
  Euler-Lagrange, Hamiltonian, coordinates, RK4), Chapter II (proof of
  Problem 1, energies and both equations of motion of Problem 2, from the
  equations of motion to the position, program code, execution analysis,
  discussion), Chapter III, IEEE references. Sources in `Report/source/`.
- `Assignment 2_.../README.md`, `docs/img/` (light and dark images).
- Issue entries ISS-036 to ISS-048.

#### Changed

- Section 2.1 of my report: the dotted theta of Problem 1 had a second dot
  (ISS-039).
- Report conventions as I edited them in Word: "Equation (n)" and combined
  citations "[2][3]".
- Root `README.md`: Assignment 2 row, badge and CI table.
- `.gitignore`: lecturer's assignment sheet in the A2 folder, Python caches
  and report build intermediates.
- All Markdown files now describe my work in the first person.
- Section 2.2 of my report: the derivations are complete again, step by step
  from the known quantities (variation and fundamental lemma in both
  directions, momentum of a distance and of an angle, virtual work, each
  velocity component and square, each partial derivative, the Legendre
  transform, the equivalence of both methods, dH/dt = 0 and the special
  cases), with the corrected concepts of ISS-047 (ISS-048).
- Report prose: first-line paragraph indent as in my Word version (set by
  `build_report.py`), and most colons and semicolons replaced by full
  sentences.

### 2026-11-05 - Assignment 1 (session 10): design-time form, compact report listings, demo handout

#### Changed

- UI v4.3: the whole visual design of the main window moved into
  `Unit1.dfm`, so the lecturer can inspect it in the Form Designer before
  compiling (ISS-035): 14 charts in 2D with titles, axis titles, grid,
  legends with check boxes and 48 design-time series (`TFastLineSeries`,
  `TLineSeries`, `TPointSeries`) in the Okabe-Ito / viridis colours; chart
  events (`OnZoom`, `OnMouseMove`, ...) bound in the form; default rows of
  the five parameter tables; the model summary memo; the rendered
  equations of tab 6 (`imgEquations`, `imgNomenclature`, PNG stored in the
  form). My own layout changes in the form were kept.
- `Unit1.pas`: `SetupChart`, `StyleAxis`, `SetRightAxisColor`, `AddLine`,
  `AddMarkedLine`, `AddPoints`, `InitRefEditor`, `InitISIEditor` and
  `LoadEquationImages` removed; `RegisterChart` only joins a chart to the
  zoom/export logic; plotting fills the design-time series, `ClearChart`
  clears points instead of freeing series (no series is created or freed
  at run time any more, see ISS-020). Numerical results are unchanged
  (`HHModel.pas` untouched, CI golden output unchanged).
- `Equations.rc`: `EQUATIONS_PNG` and `NOMENCLATURE_PNG` removed (now in
  the form).
- Report: every code line carries its line number in the source file;
  code at 8 pt (token styles were 10.5 pt); routines of the form shortened
  with `{ lines a-b omitted: ... }` comments, numerical routines complete;
  Section 2.2.1 describes the design-time form with a `Unit1.dfm` excerpt
  (`Report/source/revisions/session10/`). 65 to 51 pages in LibreOffice.
- READMEs: live CI badge of `ZinniXX004/Biocybernetics`, UI v4.3.

#### Added

- Demo handout (Claude Docs, bilingual) and the Final Project prompt
  template (claude.ai project docs, not versioned here).

### 2026-11-02 - Assignment 1 (session 9): memo table fix, CI cross-check, README redesign

#### Fixed

- Tab 5 result memo: on the 6-node lecturer grid the peak table repeated
  nodes (x = 0.00 twice, 0.80 three times) because 11 evenly spaced rows
  were rounded onto 6 nodes. `ReportCable` now skips a node already listed;
  `PlotCable` limits the recording sites to the number of nodes (ISS-032).
- Report: listings of `TForm1.PlotCable` and `TForm1.ReportCable` refreshed
  (`Report/source/revisions/session9/build9.py`, all other paragraphs
  unchanged).

#### Added

- `Verification/crosscheck.py`: compares the FPC harness output with the
  independent Python references (spike counts, ISI, peaks, staircase spike
  times, squid velocity, lecturer passive cable for FTCS and Crank-Nicolson)
  within stated tolerances; exit code = number of failures (ISS-033).
- README redesign: root and Assignment 1 READMEs with light/dark header
  images, navigation bar, badges, screenshot gallery, GitHub-rendered
  equations, Mermaid diagrams (architecture, CI, working method) and
  collapsible result tables. Images in `docs/assets/` and
  `Assignment 1_HH Model/docs/img/`, rebuilt by `docs/make_readme_assets.py`
  from the program's CSV exports and the report screenshots.

#### Changed

- CI `a1-model-regression.yml`: `actions/checkout@v6` and
  `actions/setup-python@v6` (Node 20 was removed from GitHub-hosted runners
  in September 2026, ISS-034); cross-check step replaces the print-only
  Python runs; job summary; concurrency group; 15 min timeout; the
  workflow file itself now also triggers pull-request runs.
- `hh_reference_apg.py`, `hh_reference_app.py`: script part moved under a
  `__main__` guard so that `crosscheck.py` can import them; the misleading
  paired-pulse "peaks" column and the non-propagating dx = 2 mm case removed.

### 2026-11-02 - Assignment 1 (session 8): lecturer cable setting, Crank-Nicolson, Clear buttons, UI v4.2

#### Added

- Tab 5 excitation choice: current pulses (`PulseCount`, `PulseInterval`)
  or the APG waveform of tab 1 imposed on node 0 (lecturer's method,
  `cdVoltageTrace`). A train of action potentials now produces several waves
  in Vm(t) and in the space-time views (ISS-029).
- Tab 5 scheme choice: explicit FTCS or Crank-Nicolson (tridiagonal Thomas
  solver, unconditionally stable for the diffusion term) (ISS-030).
- Clear button on tabs 1 to 5 (charts, memo and stored results; parameters
  are kept).
- `Verification/cable_drive_reference.py`: Python reference for the
  APG-driven cable (FTCS and Crank-Nicolson); `TestHH.dpr` checks the new
  cases, golden output extended (old lines unchanged).
- Sheet 5: Crank-Nicolson equation (highlighted) and the APG drive.

#### Changed

- "Lecturer scale (2 mm)" preset and program default: passive cable driven
  by the APG waveform, 2 mm, dx = 0.4 mm, dt = 10 us, 60 ms, a = 5 um,
  six recording sites at 0, 0.4, ..., 2.0 mm. Squid preset: active cable,
  one current pulse.
- Tab 4 renamed "4. C-F Converter (Jin vs ISI)" (lecturer's term).
- Chart legends are refreshed after every rebuild (ISS-028).
- Sheet 4 and the report: the slide coefficient `[(ro+ri)Cm]^-1` is correct
  (Cm per unit length); ISS-003 corrected.
- Decorative `====` / `----` comment separators removed from all sources;
  no en or em dashes in code, sheets or report.
- `.gitignore`: submission archive `/5023231017_*.zip`, `**/__recovery/`,
  `/Claude outputs/`, lecturer handout of the final project.

#### Report

- `Report/..._rev.docx`: revision of my edited report. Only the
  listed paragraphs were changed: slide coefficient (Section 1.4),
  Crank-Nicolson note (1.5), tab list (2.2.1), relation to the slide and
  Crank-Nicolson extension (2.2.3, Equations (2.21a) and (2.21b)), cable
  description and code listings (2.2.2, 2.2.4), lecturer preset results and
  Figure 2.10 placeholder (2.3.5), discussion (2.4) and conclusion.

### 2026-11-02 - Assignment 1 (session 7, continued): Word report

#### Added

- `Report/5023231017_..._Assignment 1_HH Model.docx`: complete report
  (cover and Section 2.1 kept from my file; Chapter I theory with
  Figures 1.1-1.4; Chapter II with full Delphi routines per problem, the
  Problem 2 derivation, execution analysis with Figures 2.1-2.9 and Tables
  2.1-2.5, discussion; Chapter III; IEEE references [1]-[11]). Equations used
  by the program are highlighted in yellow (style "Highlighted Equation").
- `Report/source/`: Markdown sources, figure scripts and the build script
  (pandoc + lxml) that regenerate the report.
- `Report/drafts/Template_original_before_A1_report.docx`: the previous file
  (old template body) kept as a backup.

#### Notes

- Figures 2.1, 2.3, 2.5, 2.6 and 2.8(a) are screenshots of UI v2/v3 (old
  window caption); Figure 2.8(b) shows the 3D mesh before the v4.1 fit.
  Replace with v4.1 screenshots before submission (ISS-027).

### 2026-11-02 - Assignment 1 (session 7): flicker-free 3D views, UI v4.1

#### Fixed

- ISS-026: the 3D waterfall and 3D mesh flickered during Play and while the
  time slider or the yaw/pitch track bars moved. The space-time view is now
  composed in an off-screen bitmap and copied in one operation; the 3D
  surface is cached (key: view, yaw, pitch, size, run) so that every frame
  only copies the cache and draws the moving Vm(x) profile; animation and
  slider updates draw directly instead of calling `Invalidate`.
- The 3D projection is fitted to the drawing area for every yaw and pitch
  (projected bounding box of the data cube), so the surface is no longer cut
  at the bottom (seen at yaw -7, pitch 30).

#### Changed

- The four CSV exports moved from the assignment root to
  `Assignment 1_HH Model/Data/`.

### 2026-11-02 - Assignment 1 (session 6): mathematical sheets, mm units, 3D mesh, UI v4

#### Added

- `Program/EquationViewer.pas`: six LaTeX-rendered mathematical sheets, each
  in its own non-modal window owned by the main form: (1) equivalent circuit
  and membrane equations, (2) gating kinetics, (3) RK4 integration (APG),
  (4) cable equation derivation, (5) central/forward difference scheme
  (Problem 2), (6) analysis definitions. Caption format
  "Jeremia Christ Immanuel Manalu - 5023231017 - <sheet title>"; the window
  is sized to the image and limited to 90 % of the work area; notation table
  per sheet in order of appearance; equations implemented by the program are
  highlighted in yellow; Copy image, Save PNG and red Close buttons; Esc
  closes; mouse wheel scrolls.
- Sheet buttons: tab 6 lists all six sheets; "Theory" buttons in tabs 1-4,
  "Cable equation" and "FD derivation (Problem 2)" in tab 5; F1 opens the
  sheet of the active tab. New teal button role `bkInfo` for sheet buttons.
- Tab 5 presets: "Squid axon (HH 1952)" (default) and "Lecturer scale
  (2 mm)" (a = 1 um, 2 mm axon, h = 0.1 mm, recording sites every 0.4 mm).
- Tab 5 view "3D mesh": wireframe net of Vm(x, t) (every selected x joined
  along t and every selected t joined along x), hidden lines removed with the
  painter's algorithm, edge colour = Vm (viridis). `Verification/mesh_preview.py`
  reproduces the drawing in Python.
- `Program/Resources/sheet1_membrane.png` ... `sheet6_analysis.png`, sources
  and `build_sheets.py` in `Program/Resources/tex/`, linked as SHEET1_PNG ...
  SHEET6_PNG through `Equations.rc`; `EquationViewer.pas` added to
  `Project1.dpr` and `Project1.dproj`.

#### Changed

- Main form caption: "Jeremia Christ Immanuel Manalu - 5023231017 -
  Hodgkin-Huxley Neuron Model Simulator"; application title accordingly.
- Tab 5 lengths (axon length, spatial step h, stimulated length) are entered
  in mm; x axes, legends, read-out, heat map, 3D axes, result memo and CSV
  header use mm (ISS-023). `HHModel.pas` still works in cm (unchanged).
- Tab 2 trajectories are dots (`TPointSeries`) at a constant time stride, so
  the dot spacing shows how fast the state moves.

#### Verification

- FPC 3.2.2 stub compilation of `Unit1.pas` and `EquationViewer.pas`: no
  errors. `checkdfm`: 116 objects, balanced blocks, every handler implemented.
- `HHModel.pas` unchanged (MD5 289cecc2...), regression output identical.
- Mesh drawing order checked with `mesh_preview.py` at yaw +35 and -40 deg.

### 2026-11-01 - Assignment 1 (session 5): first-run fixes, UI v3

#### Fixed

- ISS-019: a plain mouse wheel over a chart raised `EInvalidCast`. The wheel
  is now intercepted in `TForm1.MouseWheelHandler` (wheel = zoom at the
  cursor, Shift + wheel = time axis only), and all chart handlers use
  `is` checks instead of `as` casts.
- ISS-020: access violation and black chart in the refractory example at
  2.0 ms. The example chart now uses three permanent series, legend check
  boxes are suspended while series lists are rebuilt, and a global
  exception logger was added (mitigation, retest pending).

#### Added

- Tab "2. Gating Phase Plots": m, h and n against Vm with steady-state curves
  x_inf(Vm), and tau_x(Vm) on a logarithmic axis (ISS-021).
- Rendered equation and nomenclature sheets (LaTeX -> PNG,
  `Program/Resources/`, sources in `Program/Resources/tex/`). They are linked
  as RCDATA through `Equations.rc` and shown in tab "6. Model and
  Equations", with the plain-text summary as a fallback.
- Flat colour buttons (TPanel): primary blue, secondary grey, success green
  (Play), danger red (new Exit button), each with hover and pressed shades.
- Keyboard: F5 runs the active tab, Esc stops the APP animation
  (`KeyPreview`).
- `Application.OnException` logger: `HHSimulator_error.log` next to the
  executable; handled input errors are logged as WARN.
- ISS-022: list of documented limitations.

#### Changed

- Tabs renumbered: 1 APG, 2 Gating Phase Plots, 3 Refractory Period, 4 Jin
  vs Inter-pulse Interval, 5 APP, 6 Model and Equations.
- The phase-plot check box on tab 1 was removed (replaced by tab 2).
- `Project1.dpr`: `{$R 'Equations.res' 'Equations.rc'}`. `Project1.dproj`:
  `RcCompile` item for `Equations.rc`.
- The toolbar now uses aligned buttons, an elided "Active chart" label, a
  right-aligned help text and the Exit button.
- ISS-010 and ISS-015 resolved: my first Delphi 13 CE build
  compiled and ran.

### 2026-11-01 - Repository (session 4): files written to the local tree

#### Changed

- All Assignment 1 deliverables of sessions 1-3 written into
  `C:\Users\Sem 7\Biocybernetics` after the NTFS permission fix (ISS-009
  resolved). The empty IDE templates `Program/Unit1.pas`, `Unit1.dfm` and
  `Project1.dpr` were overwritten. The written files are byte-identical
  (MD5) to the verified copies.
- `Assignment 1_HH Model/Program/Project1.dproj`: added
  `<DCCReference Include="HHModel.pas"/>` before the `Unit1.pas` reference
  (CRLF preserved; XML well-formedness checked).
- `.gitignore` verified with `git check-ignore`: both IEEE papers,
  `Materials/`, `__history/` and `*.local` are ignored.

### 2026-11-01 - Assignment 1 (session 3): Problem 4 draft, repository setup

#### Added

- `Assignment 1_HH Model/Report/drafts/Problem4_Paper_Review.md`: English
  draft of Problem 4. It reviews Amini et al. (2005) and Haghiri et al.
  (2021) from the full texts, compares both with this project's
  implementation, discusses the impact of the HH work on medical and
  biological technology, and gives IEEE references. Critical notes on the
  papers are recorded in ISS-017.
- Repository root: `README.md` (overview), `.gitattributes` (CRLF for Delphi
  sources, LF for text), `.github/workflows/a1-model-regression.yml`
  (FPC build of `HHModel.pas` + golden-output diff + Python references;
  verified locally with FPC 3.2.2).

#### Changed

- `.gitignore`: excludes the assigned IEEE papers (ISS-018), a
  `**/References/` folder convention, AI-assistant working files (`.claude/`,
  `CLAUDE.md`, `CLAUDE.local.md`, `.mcp.json`) and the CI artefact
  `actual.txt`.
- `ISSUES.md`: ISS-011 resolved (Haghiri et al.: vol. 68, no. 1,
  pp. 275-287, doi:10.1109/TCSI.2020.3026076); ISS-009 updated (still
  blocked after the Controlled Folder Access allow-list); ISS-017 and
  ISS-018 added.

### 2026-11-01 - Assignment 1: Hodgkin-Huxley Neuron Model (session 2, UI v2)

#### Changed

- `Unit1.pas` / `Unit1.dfm` redesigned (UI v2):
  - Colour: Okabe-Ito categorical palette (colour-blind safe) with semantic
    grouping (Na = vermillion/orange, K = blue, leak = green, stimulus = grey,
    Vm = black); viridis for ordered series (recording position, time, |Jin|)
    and for the space-time heat map (replaces the jet map, which is not
    perceptually uniform).
  - Line width adapts to the number of series (2 px for four or fewer, 1 px
    otherwise; 3 px for the emphasised time-slider profile).
  - Every chart: bold title, axis titles with units, light grid, Segoe UI
    fonts, legend at the bottom with check boxes; legend hidden for
    single-series charts; on dual-axis charts the right axis takes the colour
    of its series.
  - Currents chart: JL moved to a right axis (green) because it is about 30x
    smaller than JNa/JK; the duplicated Jin trace was removed (ISS-014).
  - Interaction: global chart toolbar (Zoom in, Zoom out, Reset view, Save
    PNG, Copy image) acting on the chart under the mouse; Ctrl + wheel zooms
    at the cursor; double-click resets; status-bar read-out of cursor
    coordinates; synchronised time axes for the four APG charts.
  - APG: parameter grid shows only the rows used by the selected protocol;
    optional phase plot (m, h, n against Vm).
  - Refractory: example interval selected with a track bar (0.5 ms steps,
    250 ms debounce) instead of a typed value; example re-runs automatically.
  - APP: time slider + Play/Pause animation drives a bold Vm(x) profile, a
    time cursor on Vm(t) and a cursor on the heat map; heat map or 3D
    waterfall view (painter's algorithm, yaw/pitch track bars).
  - Layout: splitters between parameter panels and charts, minimum form size
    1100 x 680, starts maximised, hints on every button.
- `HHModel.pas`: `SecondSpikeOccurs` uses a `while` loop instead of `Exit`
  inside a `for` loop (coding-standard clean-up, results unchanged).

#### Verified

- `TestHH` output identical to session 1 (model regression).
- `Unit1.pas` v2 compiles without errors or warnings against VCL/TeeChart
  stubs; DFM checker: 86 components consistent with the class declaration,
  all event handlers implemented, blocks balanced.

### 2026-11-01 - Assignment 1: Hodgkin-Huxley Neuron Model (session 1)

#### Added

- `Assignment 1_HH Model/Program/HHModel.pas`: UI-independent numerical core.
  - HH membrane in the lecturer's week-9 notation and the original
    Hodgkin-Huxley (1952) sign convention (depolarization negative,
    `Vm = -(v + 70)` mV).
  - Rate functions with the removable singularities of `alpha_m` (v = -25 mV)
    and `alpha_n` (v = -10 mV) handled analytically through
    `ExpRatio(x) = x/(exp(x)-1)` (ISS-005).
  - Two integrators: classical coupled RK4 on `[v, m, h, n]` and the lecturer's
    sequential scalar RK4 (ISS-007).
  - Stimulus protocols: step, lecturer staircase (-5/-10/-20/0 uA/cm2),
    paired pulse.
  - On-line spike detector (0 mV upward crossing, peak tracking).
  - Refractory analysis: single-pulse threshold and test-pulse threshold vs
    interval by bisection (absolute refractory = no AP up to |J2|max).
  - Jin vs inter-pulse interval sweep (steady mean ISI after transient).
  - Cable (APP) solver: explicit FTCS (central difference in x, forward
    difference in t), sealed ends, active HH or passive `gm` membrane,
    stability guard `r = k/((ro+ri) cm h^2) <= 0.5` (ISS-012), conduction
    velocity and passive length constant.
  - Optional temperature scaling `phi = 3^((T-6.3)/10)`.
- `Unit1.pas` / `Unit1.dfm`: five-tab VCL front end (APG, Refractory Period,
  Jin vs Inter-pulse Interval, APP, Model Parameters) using TeeChart; chart
  series created at run time, parameters edited in `TValueListEditor` grids,
  CSV export for every analysis, space-time colour map for propagation.
- `Project1.dpr`: registers `HHModel.pas`.
- `Program/Verification/`: FPC console harness `TestHH.dpr`, its output, and
  independent Python references (`hh_reference_apg.py`, `hh_reference_app.py`).
- Repository `.gitignore` limiting version control to own work (ISS-008).
- `ISSUES.md`, `CHANGELOG.md`, `Assignment 1_HH Model/README.md`.

#### Verified (headless, FPC 3.2.2 + Python/NumPy)

- Coupled RK4 Delphi-equivalent core reproduces the Python reference exactly
  (spike counts, ISI to 0.01 ms).
- `Unit1.pas` compiles without errors or warnings against VCL/TeeChart stubs
  (API names still to be confirmed by the real Delphi 13 build, ISS-010).
- Active cable conduction velocity: 12.0 m/s at 6.3 deg C (h = 0.1 cm),
  12.2 m/s at h = 0.05 cm, 18.2 m/s at 18.5 deg C (HH 1952 calculated
  18.8 m/s, measured 21.2 m/s).

#### Pending

- Write the files into the local `Program` folder (blocked, ISS-009) and add
  `HHModel.pas` to `Project1.dproj`.
- First Delphi 13 build and screenshots (my task) (ISS-010).
- Report (`Report/*.docx`) after real program output is available.

# Assignment 1 revision round 2 scripts (ISS-120 to ISS-126)

I keep the reproducible scripts for revision round 2 (UI v4.5, v4.6 and v4.8) in this folder.

- `trial_a1.dpr` is a headless Free Pascal 3.2.2 program linked directly against `../../../Program/HHModel.pas`. It writes nine trial CSV files under `../../data/` (ignored by Git):
  - `r2_profiles.csv` (canonical spatial profiles across passive 2 mm FTCS and CN, passive 6 mm, active 2 mm CN, and active, passive and subthreshold 60 mm squid cables)
  - `r2_trial1_waves.csv` (waves 1 to 4 on the lecturer passive 2 mm preset)
  - `r2_trial1a_amp.csv` (active squid pulse amplitude sweep, -20 to -500 uA/cm2)
  - `r2_trial1b_freq.csv` (active squid 3-pulse train interval sweep, 5 to 30 ms)
  - `r2_trial1c_apg_passive.csv` (lecturer passive 2 mm APG step sweep, -5 to -40 uA/cm2)
  - `r2_trial2_geom_ri.csv` (active and passive radius, diameter and Ri scaling sweeps)
  - `r2_trial3_temp.csv` (temperature sweep 6.3 to 28.0 deg C, active and passive)
  - `r2_trial4a_schemes.csv` (FTCS vs Crank-Nicolson stability and grid accuracy)
  - `r2_trial4b_length_bc.csv` (passive cable length sweep 1.2 to 6.0 mm, sealed-end proof)
- `figs_r2.py` reads those CSV files and generates four 300-DPI Okabe-Ito summary figures under `../../fig/` (`fig2_11_r2_atten_vel.png` to `fig2_14_r2_bc_schemes.png`). In the final round-2 report (`ISS-124`), these matplotlib plots were superseded in the DOCX by authentic Delphi 13 CE GUI captures.
- `patch_a1_r2.py` patches the Word master report in place from the pre-edit backup (`Claude outputs/a1_r2_backup/`). It wraps all 40 existing display equations and 24 newly added OMML equations in borderless three-column flush-right tables (964, 7098 and 964 twips), inserts exam-style intermediate derivation steps, remaps all code listings and regenerates modified routines (`DefaultCableParams`, `SegmentPeakVelocityMs`, `SimulateCable`, `PlotCable` and `ReportCable`), inserts Section 2.3.6 (Tables 2.6 to 2.11 and Figures 2.11 to 2.14), expands Section 2.4, and appends the Revision Log page after References. I then apply the blank top-right cover attendance box (`Kehadiran` and `Online submission`) with `.agents/handover/tools/add_attendance_box.py --item A1 --in-place --blank --strict-source`.
- `rev2b_patch_gui_screenshots.py` applies the round-2b screenshot polish (`ISS-124`) from `Claude outputs/a1_r2b_backup/`. It replaces Figures 2.11 to 2.14 and refreshes Figures 2.7 and 2.10 in place using 12 authentic Win32 `PrintWindow` captures (`fig2_r2_gui_*.png`) taken from compiled Delphi 13 CE `Program/Win32/Debug/Project1.exe` (`UI v4.5`), checks SHA-256 identity of all 285 untouched pre-`REVISION` body elements, purges the six obsolete `word/media/` PNGs, adds the `ISS-124` row to `Table R.1`, and appends `Section R.1` (`Table R.2` at explicit 11 pt Times New Roman plus framed `Figures R.1` and `R.2` showing the purple Reference figures toolbar button and `TFigureViewerForm` window).
- `rev2c_patch_delay_dx.py` applies the round-2c multi-dx delay update (`ISS-125`, `UI v4.6`) from `Claude outputs/a1_r2c_backup/`. It remaps every `HHModel.pas` and `Unit1.pas` code listing line in Section 2.2 and regenerates the modified `btnRunAPPClick`, `PlotCable` and `UpdateAPPFrame` listings (1,491 code lines verified with zero mismatches), verifies SHA-256 byte-for-byte identity of all 303 untouched pre-`REVISION` blocks and all 8 `Section R.1` elements, appends the `ISS-125` row to `Table R.1`, and adds `Section R.2` (`Table R.3` and `Table R.4` at explicit 11 pt Times New Roman plus framed authentic Delphi 13 CE screenshots `Figures R.3` to `R.6` from `fig2_r2c_gui_*.png`).
- `rev2d_patch_kloter2.py` applies the round-2d Kloter 2 passive-only propagation update (`ISS-126`, `UI v4.8`) from `Claude outputs/a1_r2d_backup/`. It remaps every `HHModel.pas` and `Unit1.pas` code listing line in Section 2.2 and regenerates `btnPresetLecturerClick`, `btnRunAPPClick`, `PlotCable` and `UpdateAPPFrame` (`1,497` code lines verified with zero mismatches), verifies SHA-256 byte-for-byte identity of all `303` untouched pre-`REVISION` blocks and all `28` `Section R.1` plus `Section R.2` elements, appends the `ISS-126` row to `Table R.1`, and adds passive-only `Section R.3` (answering Kloter 2 Questions 1 and 2, `Tables R.5` and `R.6` at explicit `11 pt` Times New Roman on one page, plus framed authentic passive-only Delphi 13 CE screenshots `Figures R.7` to `R.10` from `fig2_r2d_gui_*.png`).

## Rebuilding the trials and figures

```powershell
fpc -O2 -CfSSE2 -Fu"Assignment 1_HH Model\Program" -FU"Claude outputs\a1_r2_build" -FE"Claude outputs\a1_r2_build" "Assignment 1_HH Model\Report\source\revisions\round2\trial_a1.dpr"
& "Claude outputs\a1_r2_build\trial_a1.exe"
python3 "Assignment 1_HH Model\Report\source\revisions\round2\figs_r2.py"
```

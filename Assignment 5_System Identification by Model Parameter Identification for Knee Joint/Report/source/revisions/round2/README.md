# Assignment 5 Revision Round 2 Scripts (ISS-160 to ISS-169, ISS-191)

This folder holds the reproducible tooling used to update the Assignment 5 equation sheet, run the extended Free Pascal numerical trials, draw the round 2 and Demo-2 report figures, and patch the master Word report in place (2026-12-07 to 2026-12-15).

## Files

| File | Role |
| ---- | ---- |
| `render_sheet.py` | Renders `Program/Resources/sheet_equations.png` (`914 x 1420 px`) from STIX mathtext matching `sheet_equations.tex` and updates the embedded PNG in `Program/Unit2.dfm`. |
| `trials_a5.dpr` | Free Pascal (`-O2 -CfSSE2`) numerical driver calling `Program/KneeModel.pas` directly to write the nine round 2 CSV datasets into gitignored `Report/source/data/` and to cross-check target RMSE counts, noise floors, BW/BH scaling, parameter subsets, release shifts, and hyperextension clamping. |
| `figs_r2.py` | Generates the four 300-DPI Okabe-Ito figures in `Report/source/fig/`: `fig1_1_r2.png`, `fig2_13_hyperext.png`, `fig2_14_rmse_target.png`, and `fig2_15_bwbh_subsets.png`. |
| `a5_r2_derivations.py` | Holds the English first-person Markdown/LaTeX fragments for the clinical angle convention note (Section 1.1) and the full exam-style Biomodelling derivations (Sections 1.2 and 2.2.2). |
| `patch_a5_r2.py` | Two-step in-place OOXML patcher (`--prep` writes `fragments_r2.md`, Pandoc converts to `fragments_r2.docx`, `--apply` patches the pre-round-2 master backup into `Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 5_Knee Joint Model Parameter Identification.docx`). Converts all 17 numbered equations to borderless three-column flush-right tables (`964`, `7098`, `964` twips), inserts Sections 2.3.9 to 2.3.11 and Figures 2.13 to 2.15, updates Section 2.4 and Chapter III, regenerates all 20 code listings with exact source line numbers, and appends the `REVISION` page (`Table R.1`). |
| `rev2b_append_screenshots.py` | Strictly in-place OOXML addendum patcher (`ISS-168`): verifies heading `REVISION` and byte-identical SHA-256 of everything before it, appends the `ISS-168` row to `Table R.1`, and inserts `Section R.1`, `Table R.2` (`11 pt` Times New Roman), and 10 framed authentic Delphi 13 CE GUI screenshots (`fig2_r2_gui_*.png`, 2 per page) without modifying manual edits in Chapters I to III or References. |
| `rev2c_kloter2_patch.py` | Strictly in-place Kloter 2 OOXML addendum patcher (`ISS-169`): verifies both pre-`REVISION` (`1d6c36c255929b97`) and `Section R.1` (`638d0aa22dada5d5`) byte-identical, appends the `ISS-169` row to `Table R.1`, and inserts `Section R.2` (`Subsections R.2.1` to `R.2.4`, `11 pt` Times New Roman `Tables R.3` to `R.7` covering the 48-run full parameter variation sweep across `c, k1..k4, phi1, phi2, mu0, tau`, locked-iteration live plateau workflow, global lower-bound and `0.4878 deg` diagnostic Coulomb friction proof, complete preset parameter vectors, and screenshot index, plus four framed live Delphi 13 CE screenshots `fig2_r2c_gui_*.png`). |
| `figs_r3_demo2.py` | Renders the four 300-DPI Demo-2 analytical figures (`fig2_r3_training_curves.png`, `fig2_r3_mu0_analysis.png`, `fig2_r3_trials_rmse_hud.png`, and `fig2_r3_floor_window_diag.png`) from the Free Pascal deep-training CSVs (`ISS-191`). |
| `rev2d_demo2_patch.py` | Strictly in-place Demo-2 OOXML addendum patcher (`ISS-191`): verifies pre-`REVISION`, `Section R.1`, and `Section R.2` byte-identical, appends `ISS-191` to `Table R.1`, and inserts `Section R.3` (`Subsections R.3.1` to `R.3.5`, `11 pt` Times New Roman `Tables R.8` to `R.11` printing every varied/identified parameter plus 9-point `mu0` and offset/epoch sweeps, `Figures R.15` to `R.18` analytical plots, and `Figures R.19` to `R.22` live Delphi 13 CE captures). |

## Rebuild order

1. Compile and run `trials_a5.dpr` with Free Pascal (`fpc -O2 -CfSSE2 -Fu../../../../Program -FU. -FE. trials_a5.dpr`).
2. Run `figs_r2.py` using Python 3.14 (`matplotlib`, `Pillow`).
3. Run `patch_a5_r2.py --prep`, convert `fragments_r2.md` to `fragments_r2.docx` with Pandoc 3.14, and run `patch_a5_r2.py --apply`.
4. Verify the patched DOCX opens without repair warnings in Microsoft Word and re-export the report PDF from Word after updating screenshots.

Generated build intermediates (`trials_a5.exe`, `*.o`, `*.ppu`, `fragments_r2.md`, `fragments_r2.docx`, and `Report/source/data/*.csv`) are excluded from version control.

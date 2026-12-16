# Assignment 3 Round-2 Revision Tooling

I placed all scripts for the round-2 and round-3 revisions of Assignment 3 (issues ISS-140 to ISS-149 and ISS-195) in this folder. Every numerical core routine in `Program/ZNModel.pas` remains intact, with round-3 adding backward-compatible preset persistence (`TParamPreset`, `FormatPresetText`, `ParsePresetText`) verified by `TestZN.dpr CaseC10`.

## Files

- `trial_a3.dpr`: Free Pascal driver calling unmodified `Program/ZNModel.pas`. Writes the baseline table, 120 s proportional settling check, `Ku` oscillation bracketing, 9-step time-step sweeps at `theta = 0` and `theta = 0.1 s`, 7-point dead-time sweep (`0.02` to `1.00 s`), modified ZN and manual PID tuning table, high-`Kd` edge case (`0.55 s`), curve CSVs, and `r2_summary.txt` into the gitignored `Report/source/data/` folder.
- `figs_r2.py`: Plots the five 300-DPI Okabe-Ito figures (`fig2_r2_bode_margins.png`, `fig2_r2_ku_bracket.png`, `fig2_r2_dt_sweep.png`, `fig2_r2_theta_sweep.png`, `fig2_r2_tuning_compare.png`) into `Report/source/fig/`.
- `fragments_a3_r2.py`: Holds the tagged Pandoc Markdown prose and LaTeX derivation fragments for round 2.
- `patch_a3_r2.py`: Patches the master Word report in place without rebuilding from Markdown. Wraps all 32 numbered equations in borderless three-column tables (`964`, `7098`, `964` twips, preserving `#FFF2A8` highlights), inserts unnumbered exam-style derivation steps, regenerates every code listing without omissions at default 8 pt font, fixes `Table 2.1`, expands `Table 2.2`, inserts `Tables 2.3` to `2.8` and `Figures 2.14` to `2.18`, renumbers the earlier-programs comparison to `Table 2.9`, updates Section 2.4 and Chapter III (keeping three paragraphs), and appends the `REVISION` page (`Table R.1`).
- `patch_a3_r2b_screenshots.py`: Round-2b in-place OOXML patcher (`ISS-146`) that replaces all eight Python-plotted time-domain figures (`Figures 2.10` to `2.13` and `2.15` to `2.18`) with stacked authentic live Delphi 13 CE screenshots (`fig2_10_gui.png` to `fig2_18_gui.png`, 22 panels), updates the analytical note on `Figure 2.14`, appends the `ISS-146` row to `Table R.1`, and adds `Section R.1` (`Table R.2` in 11 pt Times New Roman plus paired captures `fig_r2_p1_manual_b_gui.png` and `fig_r2_p2_dt030_gui.png`).
- `patch_a3_r2c_kloter2.py`: Round-2c in-place OOXML patcher (`ISS-147`) modifying only the `REVISION` section (verified 100 % byte-identical before `REVISION` via SHA-256), adding the `ISS-147` row to `Table R.1`, extending `Table R.2` with `Figures R.3` and `R.4` on one page, and appending `Section R.2` (`Subsections R.2.1` to `R.2.3` explanatory prose, `11 pt` `Table R.3` on `tr`, `%OS`, `ess`, and `ts`, plus paired authentic Delphi 13 CE captures `fig_r2c_p1_th0_zn1_pid_gui.png` and `fig_r2c_p2_zn2_single_ku_gui.png`).
- `patch_a3_r2d_kloter2_ext.py`: Round-2d in-place OOXML patcher (`ISS-148`) extending `Section R.2` inside `REVISION` only (verified all `383` pre-`REVISION` XML elements 100 % byte-identical via SHA-256 `05185f9f2f937119`), adding the `ISS-148` row to `Table R.1`, and appending `Subsection R.2.4` (`Ku` and `Pu` acquisition via P-only `Kp` adaptation in `11 pt` `Table R.4`), `Subsection R.2.5` (four dedicated per-plant and per-method `11 pt` tables `Tables R.5` to `R.8`), and the final-page verdict and limitations subsection.
- `patch_a3_r2e_manual_opt.py`: Round-2e in-place OOXML patcher (`ISS-149`) modifying `REVISION` only (verified all `383` pre-`REVISION` XML elements 100 % byte-identical via SHA-256 `ee31fa8ae0106def`), adding the `ISS-149` row to `Table R.1`, appending `Figures R.5` and `R.6` to `Table R.2` (all 17 rows kept on page 60 at `11 pt`), inserting `Subsection R.2.6` (post-ZN manual PID optimization trial tables `Tables R.9` and `R.10` at `11 pt` plus paired authentic Delphi 13 CE screenshots `fig_r2e_p1_opt_manual_gui.png` and `fig_r2e_p2_opt_manual_gui.png`), and updating the final Conclusion `Subsection R.2.7` to state explicitly that classic ZN1 and ZN2 alone are non-optimal and manual PID retuning is required on both plants.
- `patch_a3_r3_demo2.py`: Round-3 in-place OOXML patcher (`ISS-195`) appending `Section R.3` strictly on new pages (verified all `383` pre-`REVISION` XML elements and all `53` `Section R.1` plus `Section R.2` elements 100 % byte-identical via SHA-256), adding the `ISS-195` row to `Table R.1`, and appending `Subsections R.3.1` to `R.3.3` (`11 pt` TNR `Tables R.11` to `R.15`, 4-panel sweep plot `fig_r3_sweeps_k_ku.png` as `Figure R.7`, and four authentic live Delphi 13 CE captures `Figures R.8` to `R.11`).
- `make_zip_a3.py`: Builds the clean root submission archive containing `Program/` (with `Win32/Debug/Project1.exe` and no build intermediates), `Data/` (nine `.txt` presets), and `README.md`, keeping the DOCX and PDF reports separate.

## Reproduction

Run the trial driver with Free Pascal 3.2.2, placing compiler intermediates outside the repository tree:

```powershell
fpc -O2 -Fu..\..\..\Program -FU<tmp> -FE<tmp> trial_a3.dpr
& "<tmp>\trial_a3.exe" ..\..\data
```

Generate the figures and patch the master DOCX:

```powershell
python3 figs_r2.py
python3 patch_a3_r2.py --prep <tmp>\fragments_a3.md
pandoc <tmp>\fragments_a3.md -f markdown-implicit_figures -o <tmp>\fragments_a3.docx --reference-doc=<backup_master.docx>
python3 patch_a3_r2.py --apply <backup_master.docx> <tmp>\fragments_a3.docx ..\..\..\Report\5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Ziegler-Nichols PID Method for Control System.docx
```

Build the clean root submission archive:

```powershell
python3 make_zip_a3.py
```

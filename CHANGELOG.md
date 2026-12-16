# Changelog

All notable changes to the Biocybernetics (EB234701, Class Q) repository are
recorded here. Format: one dated entry per working session, grouped by
assignment. Issue identifiers (`ISS-xxx`) refer to [ISSUES.md](ISSUES.md).

## [Unreleased]

### 2026-12-16 - Assignment 1: Round 2e (UI v4.9, Tab 4 firing frequency, 4 mm 3D mesh, Section R.4) and Round 2f Demo 2 revisions (UI v5.2, full-axon 10 mm red 3D mesh, Tab 6 six-node stacked charts, dense 26/51-node Tab 7 sweeps, dimmed Tab 5 pulse rows, Section R.5, 104-page PDF, and 6-page Demo Handout) (ISS-127, ISS-128)

#### Added

- `Assignment 1_HH Model/Report/source/fig/`: added eight authentic `1906x1033` live Delphi 13 CE (`UI v4.9`) screenshots for Round 2e (`fig2_r2e_gui_tab4_cf_freq.png`, `tab1_step.png`, `tab5_mesh_step_4mm.png`, `tab6_prop_step_4mm.png`, `tab1_staircase.png`, `tab5_mesh_stair_4mm.png`, `tab6_prop_stair_4mm.png`, `tab6_prop_step_4mm_both.png`) and eight authentic `1906x1033` live Delphi 13 CE (`UI v5.2`) screenshots for Round 2f (`fig2_r2f_gui_tab5_10mm_mesh.png`, `tab6_nodes_full10.png`, `tab6_nodes_consec.png`, `tab7_prop_10mm_both.png`, `tab7_prop_10mm_cum.png`, `tab6_nodes_toff25_j25.png`, `tab7_prop_20mm_51pts.png`, `tab7_prop_50mm_fast.png`) (ISS-127, ISS-128).
- `Assignment 1_HH Model/Report/source/revisions/round2/`: added in-place OOXML patchers `rev2e_patch_r2e.py` (`994` lines, `53,156 B`, MD5 `63F32CC13125ED97D85B0CC81D55ACC6`, appending `Section R.4`, `Tables R.7` to `R.9`, and `Figures R.11` to `R.18`) and `rev2f_patch_r2f.py` (`1,004` lines, `54,843 B`, MD5 `35D57E48F8F37D850C0314D79C6B9F42`, verifying `303` untouched pre-`REVISION` blocks and `71` `Section R.1` to `R.4` elements byte-for-byte identical, regenerating five modified Section 2.2 listings and remapping all `1,575` code lines with zero mismatches, appending `ISS-128` to `Table R.1`, and inserting `Section R.5` with `11 pt` Times New Roman `Tables R.10` to `R.12` and framed `Figures R.19` to `R.26`) (ISS-127, ISS-128).

#### Changed

- `Assignment 1_HH Model/Program/`: extended `HHModel.pas` (`1,340` lines, `44,467 B`, MD5 `3F9D9C672242766CC631D0E9105DF373`) in `ChooseCableDxSweepMm` (line 891) with exact-divisor `dx` grids for `L = 10 mm` and `L = 20 mm`. Upgraded `Unit1.dfm` (`16,396` lines, `1,073,983 B`, MD5 `D87E40B6BF07404401CF8EF1BCAEABC7`, `checkdfm_strict.py` `237` nodes zero new issues, FPC RTL `ObjectTextToBinary` round-trip `DFM_RTL_OK`) and `Unit1.pas` (`4,478` lines, `157,298 B`, MD5 `579934D69AECD964D4339C5A6DA3B4EB`, pure ASCII, zero duplicate identifiers, zero visible delay or lag strings) through `UI v4.9` to `UI v5.2` (`8` tabs, `24` TeeCharts, `73` series): added dedicated `chtISIFreq` on Tab 4, set default passive cable to `L = 10.0 mm` (`26` nodes, `a = 50 um`, `dx = 0.40 mm`, FTCS `r = 0.4414`), rendered vivid red full-axon `DrawMesh` (`Azimuth 30`, `Elevation 45`), added Tab 6 (`6. APP Nodes (6x dx)`) with six stacked auto-scaled red node charts (`PlotNodeStrips`, `cmbNodesModeChange`) beside full-height `pbNodes3D`, moved dense `10 / 20 / 50 / 2 mm` propagation sweeps with explicit `dt` Y-axis formulas to Tab 7, and dimmed inactive Tab 5 pulse-only rows at ~40 % contrast (`IsAPPParamActive`, `UpdateAPPEditorState`, `vleAPPDrawCell`, `rgAPPModeClick`). Rebuilt `Program/Win32/Debug/Project1.exe` (`2026-12-16 14:06:54`, `21,576,367 B`) in RAD Studio Delphi 13 CE (ISS-127, ISS-128).
- `Assignment 1_HH Model/Program/Verification/`: extended `TestHH.dpr` (`204` lines, `12,277 B`, MD5 `EBC377FF47B5E9DC88CA41C8E98C9A2C`), regenerated `TestHH_output.txt` (`93` CRLF lines, `5,647 B`, MD5 `6B66D58FBEC96CCD4D5AF38266000B89`, `82/82` prior lines bit-exact, FPC 3.2.2 `-O2` x87 equal to `-CfSSE2`), and extended `crosscheck.py` (`310` lines, `12,210 B`, MD5 `6AD3661F56A866A275522FC19F7D9309`, `53/53 PASS`, max `|dt_peak|` error `0.00030 ms`) (ISS-128).
- `Assignment 1_HH Model/Report/` and root deliverables: patched master DOCX (`7,614,456 B`, MD5 `93212F16257C4C42B17B8401248DE485`) and exported PDF via Word 16.0 COM `OpenNoRepairDialog` (`104` pages, `77` tables, `56` inline shapes, `546` `OMath` objects, `10,152,386 B`, MD5 `CFAC7DFD2CBB2AF2817CAFBCF1AD4344`, zero repair warnings, `WINWORD_NEW_LEAKED=0`). Rebuilt gitignored root `A1 HH Model Demo Handout.pdf` (`6` balanced pages with Page 6 Demo 2 targeted script, `16` tables, `267,178 B`, MD5 `A51E550507BC5EEF2A93585922939496`, `61` live-verified `.pas` line numbers) and updated `ISSUES.md`, `Assignment 1_HH Model/README.md`, `round2/README.md`, and `.agents/handover/status/A1_status.md` (ISS-127, ISS-128).

### 2026-12-16 - Assignment 3: Demo-2 revision (2026-12-14 and 2026-12-16) Peak Time tp, Save/Load Params with 9 presets, CaseC10, Section R.3, 82-page PDF, and 7-page Demo Handout (ISS-195)

#### Added

- `Assignment 3_Preliminary/Data/`: added nine round-trip verified `.txt` parameter presets (`01_p1_zn1_pid_baseline.txt` through `09_p2_opt_balanced_best.txt`) covering ZN1, capped sub-critical ZN2 (`Ku = 2.0`), full-`Ku` ZN2, low-`Kp = 2.0` minimal-overshoot PID, and balanced optimal PID across both plants (`9/9 PASS` via Free Pascal verification) (ISS-195).
- `Assignment 3_Preliminary/Report/source/fig/`: added 300-DPI 4-panel sweep plot `fig_r3_sweeps_k_ku.png` (`943,839 B`, MD5 `F9D2FA3089FD44EC60BAC045CCD4884F`) plus four authentic `1906x1033` live Delphi 13 CE screenshots from rebuilt `Program/Win32/Debug/Project1.exe` (`fig_r3_p1_zn1_gradual_pid_gui.png`, `fig_r3_p1_zn2_low_ku2_gui.png`, `fig_r3_p1_opt_lowkp2_gui.png`, `fig_r3_p2_opt_lowkp2_gui.png`) (ISS-195).
- `Assignment 3_Preliminary/Report/source/revisions/round2/patch_a3_r3_demo2.py` (`48,419 B`, MD5 `036FB2327011D935C31B9B2E807AAC98`): strictly in-place OOXML patcher proving all `383` pre-`REVISION` elements (`SHA-256 225fa6225aa33f43`) and all `53` `Section R.1` plus `Section R.2` elements (`SHA-256 5230f334fe3815d2`) byte-identical, appending `ISS-195` to `Table R.1`, and inserting `Section R.3` (`pp. 75` to `82`, `11 pt` Times New Roman `Tables R.11..R.15`, `Fig. R.7`, and framed `Figures R.8..R.11`) (ISS-195).

#### Changed

- `Assignment 3_Preliminary/Program/`: extended `ZNModel.pas` (`1,063` lines, `34,084 B`, MD5 `5065C10E58BA6C82755F7DCBAFF220E7`) with `TParamPreset`, `DefaultPreset` (line 809), `FormatPresetText` (line 825), and `ParsePresetText` (line 861) using portable `{$IFDEF FPC}` / `TFormatSettings.Invariant` formatting (`C1..C9` untouched). Updated `Unit1.dfm` (`94,817 B`, MD5 `67112FE0DB2EF443E1D24B3AE1E8D703`, `checkdfm2.py` `157/157 OK`, FPC RTL `ObjectTextToBinary` round-trip `OK`) and `Unit1.pas` (`1,589` lines, `51,986 B`, MD5 `18A674D311312CA8349A2C1079AED9A5`) to display `Peak Time tp (s)` (`edtZN1Tp`, `edtZN2Tp`), relabel `Peak Value (ymax)` and `Steady-state error (ess)`, add `btnSaveParams` and `btnLoadParams` (`PresetDataDir`, `ApplyPreset`, `btnSaveParamsClick`, `btnLoadParamsClick`), and type `C_MAX_DT: Double = 0.05` (line 301). Rebuilt `Program/Win32/Debug/Project1.exe` (`2026-12-16 13:17:50`, `18,143,627 B`) in RAD Studio Delphi 13 CE (ISS-195).
- `Assignment 3_Preliminary/Program/Verification/`: extended `TestZN.dpr` (`16,808 B`, MD5 `2278BC80F433359C1F4A0AAE4CC1D0F5`) with `CaseC10` (`6` preset and `PeakTime` checks) and updated `TestZN_output.txt` (`77` CRLF lines, `6,013 B`, MD5 `747E2459EE0B40F90EAE187CFE2DE07E`, FPC 3.2.2 `-Mdelphi -O2 -CfSSE2` `0 warnings, 0 failures`, `C1..C9` bit-exact) (ISS-195).
- `Assignment 3_Preliminary/Report/` and root deliverables: patched master DOCX (`9,878,800 B`, MD5 `0B4F6724F55573451CEE79F522AB82A1`) and exported PDF via Word 16.0 COM `OpenNoRepairDialog` (`82` pages, `87` tables, `33` inline shapes, `750` `OMath` objects, `11,040,553 B`, MD5 `31E22B90F4AA49DA2897951F2E16BFF5`, `0` repair warnings). Rebuilt gitignored root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`7` balanced pages, `493,920 B`, MD5 `AADFAD831643E3096D120B76E1F66C7E`, `57` verified `.pas` lines), updated `make_zip_a3.py` to include `Data/*.txt`, rebuilt root submission ZIP (`23` entries, `6,229,032 B`, MD5 `210481DEE61483282C95B0D3EC6B5715`), and updated `ISSUES.md`, `Assignment 3_Preliminary/README.md`, `round2/README.md`, and `.agents/handover/status/A3_status.md` (ISS-195).

### 2026-12-16 - Final Project: Demo-2 revision (2026-12-14) exponential passive frontal resistance (k2 analysis), non-zero passive torque, wide [-10, +10] deg active tracking from (0, 0), real-time transversal plot, Section R.5, and 4-page Demo Handout (ISS-192, ISS-193)

#### Added

- `Final Project/Report/source/fig/`: added three 300-DPI analytical figures (`fig2_r3_exp_k2_sweep.png` MD5 `D459C685110582F72B546C7ECAF3CBDF`, `fig2_r3_passive_compare.png` MD5 `A10CCFBE377876200B2D5ADA83BA3EBA`, and `fig2_r3_wide_lissajous.png` MD5 `4CF53F6D59087A6F7CEC602CFF52001E`) plus five authentic `1906x1033` live Delphi 13 CE screenshots (`fig2_r3_gui_tab1_exp_c35.png`, `fig2_r3_gui_tab1_exp_k2_high.png`, `fig2_r3_gui_tab2_passive_torque.png`, `fig2_r3_gui_tab4_wide_1_1.png`, and `fig2_r3_gui_tab4_wide_1_2_0.png`) (ISS-193).
- `Final Project/Report/source/revisions/rev3e_patch.py` (`575` lines, `30,246 B`, MD5 `6D1DC6893F84A845A71345A665110520`): in-place OOXML patcher resynchronising all `39` Section 2.2 Pascal code listings to current `.pas` line numbers, appending `ISS-192` and `ISS-193` to `Table R.1`, preserving `Sections R.1` through `R.4` (including the student's manual `Section R.4` and `Figures R.29..R.31`) untouched, and appending `Section R.5` (four explanatory paragraphs, `11 pt` Times New Roman `Table R.6` [14 rows] and `Table R.7` [6 rows] with zero table splits, and `Figures R.32..R.39` each paired with a dedicated explanatory paragraph) (ISS-193).

#### Changed

- `Final Project/Program/`: extended `ShoulderModel.pas` (`1,328` lines, `49,873 B`, MD5 `DEBB2E574F570B488104247454D3F085`) with `PassiveTorque` (line 544), `TPassiveParams.UseExp/K1/K2/ThetaLimDeg`, `TauPas` on `TResponse` and `TTrackSample`, and `C_FRO_REST_OFFSET = 6.0`, `C_FRO_STOP_WIDE = -10.5`, `C_FRO_AMP_WIDE = 10.0`, `C_EXP_C_DEFAULT = 3.5`. Updated `ArmView.pas` (`1,045` lines, `35,098 B`, MD5 `F22415068273F060C645C27B8A0F0D64`) with symmetric `+6.0 deg` anatomical resting abduction offset (`-10.0 deg` renders at `-4.0 deg` with `+0.332 cm` trunk clearance, contact at `-10.512 deg`). Updated `Unit1.dfm` (`5,660` lines, `198,992 B`, MD5 `C89A16C32B164D588CEA2452452E15CD`, `checkdfm2.py` `302/302 OK`, `checkdfm_strict.py` `303` nodes `0` issues, FPC RTL `ObjectTextToBinary` round-trip `OK`) and `Unit1.pas` (`4,523` lines, `154,011 B`, MD5 `48C01836515F42F35798BC9E1E42BB5A`) with Tab 1 `chtPasTorque`, `cbExpFro` (checked by default), `edtExpK1/K2/Lim`, `btnPasExpDemo` (`Exp. frontal drop demo (90 deg, C=3.5)`), Tab 2 `chtTorque` passive-torque auto-switching, mandatory `(0, 0)` active startup with `A_fro = 10 deg`, and real-time orange `serPhaseNow` (`Current arm (3D)`) marker synced with `RenderView` in both `Start active` and progressive `Replay` (ISS-192).
- `Final Project/Program/Verification/`: extended `TestShoulder.dpr` (`1,111` lines, `48,318 B`, MD5 `B0EE03E9E579DC0B16998A631E0A474C`) with `CaseC17`, regenerated `TestShoulder_output.txt` (`178` CRLF lines, `13,394 B`, `103 [PASS]`, `0 [FAIL]`, all `162/162` prior `C1..C16` lines bit-exact, MD5 `191C70B74AD112F30411652BBF33EAD4`), and extended `crosscheck.py` (`439` lines, `16,277 B`, `30/30 PASS`, `0` failures, MD5 `D8C96A42FC57FE2F033E161AF4F6E920`) (ISS-192).
- `Final Project/Report/`: extended `source/figdata.dpr` (`1,231` lines, `55,079 B`, MD5 `B08B5548D34B3088400F4A15F1C5F025`) and `source/figs.py` (`1,166` lines, `50,473 B`, MD5 `F393AE5F148FAB9FFAFCD156EE0EA2C3`), patched master DOCX (`16,380,929 B`, MD5 `340F1C1395FB87A5F8CB38E28A1F3DAE`) and exported PDF via Word 16.0 COM `OpenNoRepairDialog` (`107` pages, `78` tables, `68` inline shapes, `810` `OMath` objects, `16,323,567 B`, MD5 `0D9A3F5659FB84BE1959ABCC6CE9074A`, `0` repair warnings). Rebuilt gitignored root `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` (`4` balanced pages, `6` tables, `299,259 B`, MD5 `D09230E3FF91E6FD3EEC9E544CC4B953`) and updated `ISSUES.md`, `Final Project/README.md`, and `.agents/handover/status/FP_status.md` (ISS-193).

### 2026-12-15 - Assignment 5: Demo-2 revision (2026-12-14) deep training, live chart RMSE/Epoch HUD, mu0 analysis, lowest-RMSE diagnosis, Section R.3, and 7-page Demo Handout (ISS-191)

#### Added

- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Data/`: generated two additional round-trip verified presets (`best_measured_all3_off8.txt` with `1.1210 deg` across `All 3` trials `N = 744` and `best_measured_trial1_off60.txt` reaching `0.7145 deg` at `Release offset = 60` under pure Equations 1.3 and 1.4) (ISS-191).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/source/revisions/round2/figs_r3_demo2.py` (`443` lines, `18,668 B`, MD5 `C6D0497614ABDFE76EB04A51B59ADAD2`) and `Report/source/fig/`: added four 300-DPI analytical figures (`fig2_r3_training_curves.png`, `fig2_r3_mu0_analysis.png`, `fig2_r3_trials_rmse_hud.png`, and `fig2_r3_floor_window_diag.png`) plus four authentic `1906x1033` live Delphi 13 CE captures (`fig2_r3_gui_recall_hud.png`, `fig2_r3_gui_all3_realtime_hud.png`, `fig2_r3_gui_deep_live_hud.png`, and `fig2_r3_gui_off60_hud.png`) from rebuilt `Program/Win32/Debug/Project1.exe` (`2026-12-15 23:13:28`, `19,002,523 B`, MD5 `23C19279FDFFA4BDDBBC9B938F070CE5`) (ISS-191).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/source/revisions/round2/rev2d_demo2_patch.py` (`902` lines, `48,545 B`, MD5 `48FA741DD2C53815BF17D7990C7D9545`): strictly in-place OOXML patcher proving everything before `REVISION` (`60dd3f79dbaa2bc1`), `Section R.1` (`77d95dc2bfa3f136`), and `Section R.2` (`a2ddd2f4812e8600`) byte-identical, appending `ISS-191` to `Table R.1`, and inserting `Section R.3` (`Subsections R.3.1` to `R.3.5`, `11 pt` Times New Roman `Tables R.8` to `R.11` printing every varied and identified parameter plus 9-point `mu0` and offset/epoch sweeps, and `Figures R.15` to `R.22`) (ISS-191).

#### Changed

- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Program/`: extended `KneeModel.pas` (`1,357` lines, `47,270 B`, MD5 `DBAA719D3AA6B4E83090F8370015F0C6`) with `TEvaluation.TrialRmseDeg` (`Evaluate` line 808) and `TKneeIdentifier.Calm`. Updated `Unit1.dfm` (`2,789` lines, `91,508 B`, MD5 `9124333848C408BA76BB26839EAC6F66`, `checkdfm_strict.py`: `147` nodes, `0` issues) and `Unit1.pas` (`3,553` lines, `118,132 B`, MD5 `5129D96ADCC0620C1EC8BF9921270FC6`) to add `lblEpochInfo` in `cardData`, two-line `chtFit` title, live colour-coded chart-overlay HUD (`DrawFitHud` line 1781 via `ChartAfterDraw` line 1007) showing `Epoch N x T`, `RMSE init -> RMSE live`, `Target RMSE`, and per-trial `T1, T2, T3`, instant Recall auto-evaluation and plotting in `btnLoadParamsClick` (line 3095), expanded `Release offset 0..100` (`ReadTrials` line 1245), and full `60 ms` deep-training batching until saturated in `tmrIdentTimer` (line 2148, verified past `30,905` iterations live) (ISS-191).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Program/Verification/`: extended `TestKnee.dpr` (`1,157` lines, `44,633 B`, MD5 `C13D8174F9E5E9080C60AE15AFB6CE8A`) with `Case C23` (`23` cases, `69 PASS, 0 FAIL` in FPC 3.2.2 `-Mdelphi -O2 -CfSSE2`, `C1..C22` byte-identical) and updated `TestKnee_output.txt` (`162` CRLF lines, `12,102 B`, MD5 `2797F46D0695F3F64A5D2D61ED75FF56`) (ISS-191).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 5_Knee Joint Model Parameter Identification.docx` (`10,839,719 B`, MD5 `EC7CEE97C122D7A727A6738F012ACAF9`) and Word 16.0 COM exported PDF (`72` pages, `59` tables, `47` inline shapes, `727` `OMath` objects, `11,138,280 B`, MD5 `D63F178A29447A1C639BE42BA696C1A1`, zero repair warnings, zero sparse pages). Rebuilt local gitignored root `A5 Knee Joint Model Parameter Identification Demo Handout.pdf` (`7` balanced pages with dedicated Page 7 Demo-2 Quick-Defence Card, `15` tables, `433,405 B`, MD5 `3544ABAB4A889E5E828097A1A21C91B8`, `64` live-verified `.pas` line numbers) and updated `ISSUES.md`, `Assignment 5/README.md`, `round2/README.md`, and `.agents/handover/status/A5_status.md` (ISS-191).

### 2026-12-11 - Assignment 3: post-ZN manual PID optimization trials (Tables R.9 and R.10, live Figures R.5 and R.6), explicit ZN adequacy conclusion (Subsection R.2.7), and 73-page PDF (ISS-149)

#### Added

- `Assignment 3_Preliminary/Report/source/fig/`: added two authentic `1906x1033` live Delphi 13 CE screenshots captured from compiled `Program/Win32/Debug/Project1.exe` (`2026-12-10 00:11:22`, untouched sources): `fig_r2e_p1_opt_manual_gui.png` (`157,967 B`, MD5 `CE94E72EA613790371B68045D4621A1E`, Plant 1 `theta = 0.1 s` post-ZN manual Opt B `3.00, 1.00, 2.40` achieving `OS = 0.00 %`, `ts = 2.06 s`, `IAE = 1.0000`) and `fig_r2e_p2_opt_manual_gui.png` (`176,144 B`, MD5 `9C35F6B4CDB14A6F3B14172BE77C11BA`, Plant 2 `theta = 0.1 s` post-ZN manual Opt A `3.50, 4.40, 0.14` achieving `OS = 4.67 %` at `15 s` and `4.66 %` at `30 s`, `ts = 0.85 s`, `IAE = 0.2694`) (ISS-149).
- `Assignment 3_Preliminary/Report/source/revisions/round2/patch_a3_r2e_manual_opt.py` (`709` lines, `34,879 B`, MD5 `CDE6E824A78A7A7FB6561E1F915354D7`): in-place OOXML patcher modifying `REVISION` only (verified all `383` pre-`REVISION` XML elements 100 % byte-identical via SHA-256 `ee31fa8ae0106def`), appending `ISS-149` to `Table R.1`, adding `Figures R.5` and `R.6` to `Table R.2` (17 rows kept on page 60 at `11 pt` Times New Roman), inserting `Subsection R.2.6` (post-ZN manual PID optimization trial `Tables R.9` and `R.10` at `11 pt` on pages 69 and 70 plus paired framed `Figures R.5` and `R.6` on page 71), and renumbering and updating the final Conclusion `Subsection R.2.7` (pages 72 to 73) to state explicitly that classic ZN1 and ZN2 alone do not achieve optimal PID responses on either plant and manual retuning is required (ISS-149).

#### Changed

- `Assignment 3_Preliminary/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Ziegler-Nichols PID Method for Control System.docx` (`8,251,164 B`, MD5 `919D5B0CBA2753A06E1322EEEC9D920C`) and Word 16.0 COM exported PDF (`73` pages, `82` tables, `28` inline shapes, `750` `OMath` objects, `9,796,232 B`, MD5 `05DFFC4986518D016FEC3579A925C6A5`, zero repair warnings) (ISS-149).
- Updated `Assignment 3_Preliminary/README.md`, `Assignment 3_Preliminary/Report/source/revisions/round2/README.md`, `ISSUES.md`, and `.agents/handover/status/A3_status.md`, resynchronised the gitignored root submission ZIP (`14` entries, `6,212,649 B`, MD5 `5A8139F70D24B118EFCFE15A66181051`), and refreshed the gitignored local root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`6` balanced pages including `QB4`, updated `9.1` and `9.2`, and `ISS-149`, `473,492 B`, MD5 `7FB0E65FD07A11E7B46AD7544649A442`) (ISS-149).

### 2026-12-10 - Assignment 3: Batch 2 REVISION extension (Ku and Pu acquisition via Kp adaptation, Tables R.4 to R.8, final-page verdict and limitations) and refreshed 6-page Demo Handout (ISS-148)

#### Added

- `Assignment 3_Preliminary/Report/source/revisions/round2/patch_a3_r2d_kloter2_ext.py`: in-place OOXML patcher extending `Section R.2` inside `REVISION` only (verified all `383` pre-`REVISION` XML elements 100 % byte-identical via SHA-256 `05185f9f2f937119`), appending `ISS-148` to `Table R.1`, and adding `Subsection R.2.4` (`Ku` and `Pu` acquisition via pure proportional `Kp` adaptation in `11 pt` `Table R.4` on page 66), `Subsection R.2.5` (four dedicated `11 pt` breakdown tables `Tables R.5` to `R.8` on pages 67 and 68 covering Plant 1 ZN1, Plant 1 ZN2, Plant 2 ZN2, and Plant 2 ZN1 gains), and `Subsection R.2.6` on the final page (page 69) presenting the best-plant verdict across both ZN methods and five technical limitations (ISS-148).

#### Changed

- `Assignment 3_Preliminary/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Ziegler-Nichols PID Method for Control System.docx` (`7,914,464 B`, MD5 `05927367AA69DD0B35CBA0F122B8160B`) and Word 16.0 COM exported PDF (`69` pages, `80` tables, `26` inline shapes, `750` `OMath` objects, `9,410,104 B`, MD5 `6A4D18358FD8694A9D998A7E1FD8FAD7`, zero repair warnings) (ISS-148).
- Updated `Assignment 3_Preliminary/README.md`, `Assignment 3_Preliminary/Report/source/revisions/round2/README.md`, `ISSUES.md`, and `.agents/handover/status/A3_status.md`, resynchronised the gitignored root submission ZIP (`14` entries, `6,212,359 B`, MD5 `E145F8939FFD083B8E6383B18D680B5D`), and refreshed the gitignored local root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`6` balanced pages, `468,598 B`, MD5 `E38CE70F789E72AD693911C9E0D6592B`) (ISS-148).

### 2026-12-10 - Assignment 5: Kloter 2 locked-iteration target-error training, 48-run variation sweep, global floor proof, Section R.2, and 7-page Demo Handout (ISS-169)

#### Added

- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Data/`: generated and round-trip verified five native parameter preset files (`knee_parameters.txt`, `best_measured_trial1_off8.txt` with `1.0980 deg` and physiological `k1 = +4.6535 N m > 0`, `best_measured_trial1_off0.txt` with `1.5616 deg`, `best_synth_target05.txt` reaching `0.4725 deg` in `32` iterations, and `best_synth_target01.txt` reaching `0.0982 deg` in `50` iterations) for instant demonstration loading (ISS-169).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/source/fig/`: added four authentic `1906x1033` live Delphi 13 CE screenshots (`fig2_r2c_gui_measured_off8_top.png`, `fig2_r2c_gui_measured_off8_analysis.png`, `fig2_r2c_gui_synth_target05.png`, and `fig2_r2c_gui_synth_target01.png`) captured from rebuilt `Win32/Debug/Project1.exe` (`2026-12-10 22:46:28`, `18,986,968 B`, MD5 `221975A444F8D7B03E0F4D1FF2D4CB8A`) (ISS-169).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/source/revisions/round2/rev2c_kloter2_patch.py` (`50,035 B`, `871` lines, MD5 `A0BC564169A955171DEE790D4308C6B0`): in-place OOXML patcher proving all content before `REVISION` (`PREFIX_SHA256 = 1d6c36c255929b97`) and `Section R.1` (`SEC_R1_SHA256 = 638d0aa22dada5d5`) byte-identical, appending `ISS-169` to `Table R.1`, and adding `Section R.2` (`Subsections R.2.1` to `R.2.4`, `11 pt` Times New Roman `Tables R.3` to `R.7` covering the 48-run full variation sweep across `c, k1..k4, phi1, phi2, mu0, tau`, global lower-bound and `0.4878 deg` diagnostic Coulomb friction proof, complete preset parameter vectors, and screenshot index, plus framed `Figures R.11` to `R.14`) (ISS-169).

#### Changed

- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Program/`: extended `KneeModel.pas` (`1,349` lines, `46,895 B`, MD5 `9E4C32299DD3919C997E5B34C65C0488`) with `AReleaseOffset` in `DetectTrials` (line 456), `StopOnPlateau` and live plateau telemetry (`PlateauReached`, `PlateauIter`, `PlateauRmseDeg`) in `TKneeIdentifier.Create` (line 1125) and `TKneeIdentifier.Step` (line 1220), and `DefaultIdentOpt` (`TargetRmseDeg = 0.5`, `MaxIter = 0` unbounded, `StopOnPlateau = False`). Updated `Unit1.dfm` (`90,923 B`, `2,772` lines, MD5 `28FBB2F6029F6CA5CFDB75CC9A3736FA`, verified `nodes=146, issues=0` by `checkdfm_strict.py`) and `Unit1.pas` (`3,210` lines, `106,431 B`, MD5 `DBB4814E899BD0E7157EBA580A9F4826`) to remove the editable iteration-cap row from `vleOpt` (keeping `Target RMSE (deg)` on row 1 default `0.5`, `mu0`, `tau`, and `Release offset (samples)` on row 4 default `8` with automatic `0` on `synth*` in `LoadDataFile` line 1273), add the locked read-only live caption `lblIterCount` (`UpdateIterLabel` line 1667), emit a bold orange plateau `WARNING` while continuing live at `250 ms` pace in `tmrIdentTimer` (line 1875) until manual `Stop`, and log a bold orange `WARNING` in `FinishIdent` (line 1952) whenever stopping above `Target RMSE` (ISS-169).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Program/Verification/`: extended `TestKnee.dpr` (`1,080` lines, `41,654 B`, MD5 `2F8304A31D315A6E16C4ED4C78F59A45`) with `Case C21` and `Case C22` (`22` cases, `66 PASS`, `0 FAIL` in Free Pascal 3.2.2 `-Mdelphi -O2 -CfSSE2`) and updated `TestKnee_output.txt` (`154` CRLF lines, `11,487 B`, `C1..C21` lines `1..146` byte-identical, MD5 `B2E5054D20876D7317DC5C65DC3BB984`) (ISS-169).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 5_Knee Joint Model Parameter Identification.docx` (`7,609,387 B`, MD5 `BD95406F296310128A4B8610937D5FD5`) and Word 16.0 COM exported PDF (`62` pages, `55` tables, `39` inline shapes, `727` `OMath` objects, `9,136,302 B`, MD5 `5A0CAC3EFFFCAC3BBF3BA84920F95379`, zero repair warnings). Rebuilt local gitignored root `A5 Knee Joint Model Parameter Identification Demo Handout.pdf` (`7` balanced pages with dedicated Page 7 Kloter 2 Quick-Defence Card, `15` tables, `434,305 B`, MD5 `C76DBA6F22D4205DC4189B99E8F8172D`, `59` live-verified `.pas` line numbers) and updated `ISSUES.md`, `Assignment 5/README.md`, `round2/README.md`, and `.agents/handover/status/A5_status.md` (ISS-169).

### 2026-12-10 - Final Project: optional stop-free frontal mode (C, k tuning), C = 0 k = 0 collision, frontal Lissajous sweep, Section R.3, and 5-page Demo Handout (ISS-190)

#### Added

- `Final Project/Program/Unit1.dfm` (`195,457 B`, `5,433` lines, MD5 `95919FDE523904905274FC6CDD2E3F4B`) and `Unit1.pas` (`147,958 B`, `4,233` lines, MD5 `17F1CC67BD2CC0EFCA9BD475E9A3FC84`): added optional `cbBodyStop` checkbox on Tab 1 `cardPasUsed` (default `Checked = False` so passive and active frontal motion is governed purely by physical `(C, k)` and gravity without artificial clamping), `btnPasCritDamp` (`Crit. damp (z=1)`, setting `C = DampingForZeta(FArm, k, 1.0) = 9.5129 N m s/rad` at `k = 30.0`), `UpdateBodyStopControls` (line 2691), `cbBodyStopClick` (line 2701), `btnPasCritDampClick` (line 2720), and non-clamping `WARNING`/`INFO` trunk-clearance diagnostics in `RunPassive` (line 2513) and `StopLive` (line 3836, via `FLiveMinThetaDeg`). Validated with `checkdfm2.py` (`290/290`), `checkdfm_strict.py` (`291` nodes, `0` issues), FPC RTL round-trip, and full build in RAD Studio Delphi 13 CE (ISS-190).
- `Final Project/Report/source/fig/`: added two 300-DPI figures (`fig2_r2d_unstopped_ck.png`, MD5 `3E4BB624146CAD82BF4C115AFD246A87`, covering `C` sweep including `C = 0, k = 0`, `k` sweep, and `(k, C)` clearance map; `fig2_r2d_liss_fro_sweep.png`, MD5 `90D940EF2564EA4D55CDC21462F27F24`, covering the 2x4 frontal-frequency Lissajous sweep at `Phase front. = 0` vs `90 deg`) plus six authentic `1906x1033` live Delphi 13 CE screenshots (`fig2_r2d_gui_tab1_safe.png`, `fig2_r2d_gui_tab1_lowdamp_warn.png`, `fig2_r2d_gui_tab1_ck0_collision.png`, `fig2_r2d_gui_liss_1_2_0.png`, `fig2_r2d_gui_liss_1_3_90.png`, `fig2_r2d_gui_liss_1_4_0.png`) (ISS-190).
- `Final Project/Report/source/revisions/rev3d_patch.py` (`28,845 B`, `576` lines, MD5 `14200ED61E8F36F9336E73F1829A6360`): in-place OOXML patcher resynchronising all 39 Section 2.2 Pascal code listings to current `.pas` line numbers, leaving `Section R.1` and `Section R.2` untouched, appending `ISS-190` to `Table R.1`, and adding `Section R.3` (three intro paragraphs, `11 pt` TNR `Table R.4` [16 rows] and `Table R.5` [8 rows], `Figures R.21` to `R.28` with `<w:pageBreakBefore/>`, and a dedicated explanatory paragraph for every live Delphi screenshot) (ISS-190).

#### Changed

- `Final Project/Program/Verification/`: kept `ShoulderModel.pas` and `ArmView.pas` numerically untouched (`C1..C15` bit-exact), extended `TestShoulder.dpr` (`42,514 B`, `977` lines, MD5 `49FAE4F16355E9D27DBE9B521CB10123`) with `CaseC16` (unstopped passive `(C, k)` clearance, `C = 0, k = 0` symmetry, critical damping `zeta = 1`, stiffness-coupling penetration, and frontal-frequency Lissajous phase parity), regenerated `TestShoulder_output.txt` (`11,822 B`, `162` CRLF lines, `93 [PASS]`, MD5 `77BE8DBD545621FD2D6686658E69B9AE`), and extended `crosscheck.py` (`14,116 B`, `391` lines, `27/27 PASS`, MD5 `42D9B5601B4D40B10AD1FCA8D717EE17`) (ISS-190).
- `Final Project/Report/source/figdata.dpr` (`47,722 B`, `1,056` lines, MD5 `43B1E787BFE85B58C1B771E6F89E68F6`) and `figs.py` (`41,203 B`, `989` lines, MD5 `C8E95759D1B25AF6A35D1C68C93A93EC`): added `Revision3d` data generation (`r3d_unstopped_summary.csv`, `r3d_ck0.csv`, `r3d_boundary.csv`, `r3d_liss_fro_summary.csv`, `r3d_fsw0_*.csv`, `r3d_fsw90_*.csv`) and plotting routines (ISS-190).
- `Final Project/Report/5023231017_Jeremia Christ Immanuel Manalu_Final Project_Shoulder joint Movement Model Simulation.docx` (`13,453,526 B`, MD5 `0D42A41E094575B7F91CFD1EC65DC2E9`) and Word 16.0 COM exported PDF (`94` pages, `76` tables, `57` inline shapes, `810` `OMath` objects, `13,679,417 B`, MD5 `FF6040958703143B2A3F3579C01BC6E6`, zero repair warnings, zero blank pages). Rebuilt local gitignored root `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` (`5` pages, `6` tables, `310,090 B`, MD5 `9C1B869513CEB0603AB251730F18F2B9`) and updated `Final Project/README.md`, `ISSUES.md`, and `.agents/handover/status/FP_status.md` (ISS-190).

### 2026-12-10 - Assignment 4: Batch-2 Load .dat file workflow, CaseC10 regression, Section R.2 Hankel/pipeline addendum, and 5-page Demo Handout (ISS-159)

#### Added

- `Assignment 4_MPC Experimental Step/Program/MPCModel.pas` (`1,739` lines, MD5 `5CE20FCAF78B4A93711CE92C1A6116EB`): added `THoKalmanDat` (lines 83 to 97) and pure parser `ParseHoKalmanDat` (lines 1518 to 1737) supporting UTF-8 BOM stripping, `#` header parameter parsing (`a1, a0, b0`, `T`, method, `k x l`, `tol`, `n`), plain two-column `k S(k)` files, and consecutive-index, finite-value, and `k + l + 1 <= N` guards (ISS-159).
- `Assignment 4_MPC Experimental Step/Program/Unit1.dfm` (`2,093` lines, MD5 `E3B50B9D01E126CA267E3F7CF2DB3B15`) and `Unit1.pas` (`1,954` lines, MD5 `49DF71A61E4B03E44E2B81A9A31247C9`): added `btnP2Load` (`Load .dat file`) beside `btnP2Save`, moved `btnP2ToObserver` to a full-width third row (`cardP2Run.Height = 146`), added design-time `OpenDialogDAT`, and implemented `TForm1.btnP2LoadClick` (lines 1782 to 1952). Verified with `checkdfm2.py` (`100/100`), `checkdfm_strict.py` (`0` overlaps), and full build in RAD Studio Delphi 13 CE (`Win32/Debug/Project1.exe`, `2026-12-10 16:20:27`, `19,007,852 B`, MD5 `75C8405F97410F98E760E9F86F79FE24`) (ISS-159).
- `Assignment 4_MPC Experimental Step/Report/source/fig/`: added two live Delphi 13 CE `Load .dat file` round-trip captures (`fig2_r2_gui_p2_load_h44.png`, MD5 `0FC61F4668DA355DF64203113E58F19E`, and `fig2_r2_gui_p2_load_h10.png`, MD5 `9110C5892328BB580BFD9C4B3F97E69D`) plus a 300-DPI four-panel Hankel-matrix sweep chart (`fig2_r2_hankel_variations.png`, MD5 `3D391A2EA0D891293AC57B3FAF453B72`) (ISS-159).
- `Assignment 4_MPC Experimental Step/Report/source/revisions/round2/patch_a4_r2c_kloter2.py` (`1,410` lines, MD5 `DBFC7289E3F7097C09EBBA513DE5994A`): in-place OOXML patcher verifying `prefix_sha256 = 2e3ee391db7236bb` (Chapters I to III, References, `word/header1.xml`, and `Section R.1` unchanged), appending the `ISS-159` row to `Table R.1`, and appending `Section R.2` (`Listings R.1` to `R.3` covering 406 post-edit lines, `Figures R.9` to `R.11`, `Tables R.3`, `R.4a`, `R.4b`, and `R.5` at `11 pt` Times New Roman, and printed OMML matrices `H 2x2` to `H 10x10` and `(A, B, C)`) (ISS-159).

#### Changed

- `Assignment 4_MPC Experimental Step/Program/Verification/`: extended `TestMPC.dpr` (`599` lines, MD5 `CC170CB4600586656093097B2B92E7BF`) with `CaseC10` (`7` deterministic `.dat` round-trip and guard checks, `49/49` passing in Free Pascal 3.2.2) and appended matching LF lines to `TestMPC_output.txt` (`142` lines, MD5 `9B276B840203D4BE617AC342ED40B57A`, preserving lines 1 to 133 for Linux CI parity) (ISS-159).
- `Assignment 4_MPC Experimental Step/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 4_MPC Experimental Steps.docx` (`5,001,110 B`, MD5 `8867BF250D597F6D41BAFE8BF144E18D`) and exported PDF (`79` pages, `66` tables, `33` inline shapes, `1008` `OMath` objects, `6,126,825 B`, MD5 `4AADD06BD8D0B746BA81D6AAB22BF14D`, zero Word COM repair warnings). Rebuilt local gitignored root `A4 MPC Experimental Steps Demo Handout.pdf` (`5` pages with Kloter-2 demo callout, `381,896 B`, MD5 `492A1C90652E54384163310A67472AEE`, `47` live `.pas` line checks) and synced root submission zip via `make_zip_a4.py` (ISS-159).

### 2026-12-10 - Assignment 3: Batch 2 demo revision addendum in REVISION (Section R.2, Table R.3, Figures R.3 and R.4) and 6-page Demo Handout (ISS-147)

#### Added

- `Assignment 3_Preliminary/Report/source/fig/`: added two authentic `1906x1033` Delphi 13 CE screenshots captured from compiled `Program/Win32/Debug/Project1.exe` (`fig_r2c_p1_th0_zn1_pid_gui.png` showing Plant 1 at `theta = 0` under ZN Method 1 PID and `fig_r2c_p2_zn2_single_ku_gui.png` showing Plant 2 at `theta = 0.1 s` with single optimal `Ku = 8.1609` and `Pu = 0.3850 s` driving ZN Method 2 PID) (ISS-147).
- `Assignment 3_Preliminary/Report/source/revisions/round2/patch_a3_r2c_kloter2.py`: in-place OOXML patcher modifying only the `REVISION` section (verified all `383` pre-`REVISION` XML elements 100 % byte-identical via SHA-256 `03c90f6676f4bc74`), appending `ISS-147` to `Table R.1`, adding `Figures R.3` and `R.4` to `Table R.2` (15 rows kept on one page at `11 pt` Times New Roman), and appending `Section R.2` (`Subsections R.2.1` to `R.2.3` explanatory prose, explicit `11 pt` `Table R.3` comparing ZN1 versus ZN2 on `tr`, `%OS`, `ess`, and `ts`, plus paired framed `Figures R.3` and `R.4`) (ISS-147).

#### Changed

- `Assignment 3_Preliminary/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Ziegler-Nichols PID Method for Control System.docx` (`7,896,172 B`, MD5 `3C0EB7C5CE3431CFBBF18E0FD4DA12BC`) and Word 16.0 COM exported PDF (`65` pages, `75` tables, `26` inline shapes, `750` `OMath` objects, `9,334,996 B`, MD5 `8961AB3D37D74840E5486B408DA0A866`, zero repair warnings) (ISS-147).
- Updated `Assignment 3_Preliminary/README.md`, `Assignment 3_Preliminary/Report/source/revisions/round2/README.md`, `ISSUES.md`, and `.agents/handover/status/A3_status.md`, resynchronised the gitignored root submission ZIP (`make_zip_a3.py`), and rebuilt the local gitignored root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`6` balanced pages including dedicated Page 6 Batch 2 Quick-Defence card and 2-minute live micro-script, `466,904 B`, MD5 `D5CA15643F81D7203663C1687178553D`, `51` live-verified `.pas` line numbers) (ISS-147).

### 2026-12-10 - Assignment 1: UI v4.8 Kloter 2 passive-only propagation sweeps, progressive 3D waterfall, Both-mode AV fix, Section R.3, and 6-page Demo Handout (ISS-126)

#### Added

- `Assignment 1_HH Model/Program/HHModel.pas` (`1,322` lines, MD5 `08C90420A3918951D29E978F1B8F23E9`): extended `TCableDelayCurves` with `TPeakMs` and `FirstPeakVm` in `BuildCableDelayCurves` (line 825) and extended `ChooseCableDxSweepMm` (line 891) for `5 mm` and `50 mm` passive cables (ISS-126).
- `Assignment 1_HH Model/Program/Unit1.pas` (`4,052` lines, MD5 `97256336918CEBE0ADD60594B5981D01`) and `Unit1.dfm` (`1,050,066 B`, MD5 `DF3152942C8952DC37ED98092A2785B2`, `UI v4.8`): added `FixedNodeCableParams` (line 1074, default `5 nodes: dx=0.4..1.0 mm, a=50 um, L=2..5 mm` passive fan-out), `cmbPassiveLen` selector (`5 nodes`, `Fixed L = 2 mm`, `5 mm`, `50 mm` passive with `0, 1, 10, 20, 30, 40, 50 mm` probes), `cmbPropYMode` selector (`Cumulative dt(x)`, `Absolute t(x)`, `Both t(x) and dt(x)`), `PlotPropagationCharts` (line 2529), linear-regression velocity `v_reg = 1/slope`, and progressive real-time `Play` playback plus boxed `Nodes (dx = ...)` legend in Tab 5 `DrawWaterfall` and `DrawMesh` (ISS-126).
- `Assignment 1_HH Model/Report/source/fig/`: added four authentic passive-only Delphi 13 CE (`UI v4.8`) screenshots (`fig2_r2d_gui_tab5_3d_passive.png`, `fig2_r2d_gui_tab6_5nodes_v48.png`, `fig2_r2d_gui_tab6_50mm_cum.png`, and `fig2_r2d_gui_tab6_50mm_both.png`) captured from rebuilt `Win32/Debug/Project1.exe` after a zero-crash stress test (ISS-126).
- `Assignment 1_HH Model/Report/source/revisions/round2/rev2d_patch_kloter2.py`: in-place OOXML patcher reading from `Claude outputs/a1_r2d_backup/`, remapping all nine Section 2.2 Pascal code listings (`1,497` lines, `0` mismatches), verifying `303` untouched pre-`REVISION` blocks and `28` `Section R.1` plus `Section R.2` elements byte-for-byte identical, adding `ISS-126` to `Table R.1`, and appending passive-only `Section R.3` (`11 pt` `Tables R.5` and `R.6` plus framed `Figures R.7` to `R.10`) (ISS-126).

#### Changed

- `Assignment 1_HH Model/Program/Unit1.pas` and `Unit1.dfm`: renamed Tab 6 from `6. APP Delay / dx` to `6. APP Propagation (dx)`, replaced all user-facing delay labels with propagation, simplified the velocity title to `Velocity vs position (x)`, set Tab 5 default view to `3D waterfall`, and fixed the TeeChart Standard `EAccessViolation` (`DrawItemSymbol` read of `0x00000040`) in `Both` mode by resetting `AChart.Legend.Items.Clear` and `AChart.Legend.Items.Custom := False` in `FinishChart` (line 1211) and `ClearChart` (line 1262) (ISS-126).
- `Assignment 1_HH Model/Program/Verification/`: extended `TestHH.dpr` (`MD5 2494EFD987EE998EBDA6FFFBE3571A36`), regenerated the `82`-line CRLF `TestHH_output.txt` (`MD5 A511B7BF7FEBFF541AE0611556C21B26`, FPC 3.2.2 `-O2` x87 and `-CfSSE2` bit-identical), and updated `crosscheck.py` (`46/46 PASS`, `MD5 1A3077AF062C31AA62DE2545E73A7F8C`) (ISS-126).
- `Assignment 1_HH Model/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx` (`4,876,914 B`, MD5 `D96C85B63459B2ED326B52339F1B4F20`) and exported PDF (`85` pages, `5,911,632 B`, MD5 `930BF45EBCD78D471C0ED9955A35B19A`, zero Word COM repair warnings, `WINWORD_NEW_LEAKED=0`). Rebuilt local gitignored root `A1 HH Model Demo Handout.pdf` (`6` pages including Page 6 Kloter 2 targeted demo script, `265,425 B`, MD5 `8FB11F1E6322174A35DB469B2F20BBAE`, `53` live-verified `.pas` line numbers) (ISS-126).

### 2026-12-09 - Final Project: centered symmetric frontal mode, calibrated 3D clearance, expanded Lissajous trials, Section R.2, and Demo Handout PDF (ISS-178, ISS-179)

#### Added

- `Final Project/Program/ShoulderModel.pas` (`1,275` lines, MD5
  `6B6F2BF9B6FBFE98085E8DC0855CCD79`): added `TReference.PhaseDeg`,
  `CenteredFrontalReference` (line 464, `A_fro = 4 deg`, `PhaseDeg = 90 deg`),
  and `FrontalStopDeg` (line 476, `-4.5 deg` centered, `0.0 deg` shifted
  `1 - cos`), extended `PlaneROMDeg` for `StopDeg..180 deg`, and updated
  `TTrackStepper.UpdateReference` to reset the derivative state for one step
  when `PhaseDeg` is edited live (ISS-178).
- `Final Project/Program/Unit1.dfm` (`5,385` lines, MD5
  `A9A2805B40C28698EE2828FFCBB65600`) and `Unit1.pas` (`4,123` lines, MD5
  `CCE50D8E244D416B7BEE4F01D845E456`): added frontal reference mode selector
  `rgFroRefMode` (default `Centered sym. (-A..+A, stop -4.5 deg)` plus
  backward-compatible `Shifted 1-cos (0..2A, ISS-116)`), `edtPhaseFro`
  (`Phase front. (deg)`), `SyncFrontalStartAngle` (auto-syncing `Start front.`
  to `r_fro(0)` with manual override preserved), full-resolution `TLineSeries`
  on `serPhaseReal`, `ApplyCenteredPhaseAxes`, and thin `x = 0` and `y = 0`
  crosshairs in `ChartAfterDraw`. Validated `Unit1.dfm` with `checkdfm2.py`,
  `checkdfm_strict.py`, FPC RTL `ObjectTextToBinary` round-trip, and full
  build in RAD Studio Delphi 13 Florence CE (ISS-178).
- `Final Project/Report/source/fig/`: added three 300-DPI Lissajous figures
  generated by `figdata.dpr` (`Revision3c`, 23 trials) and `figs.py`
  (`fig2_r2c_lissajous_grid.png`, `fig2_r2c_lissajous_sweep.png`,
  `fig2_r2c_lissajous_modes.png`) plus six authentic Delphi 13 CE screenshots
  captured from `Program/Win32/Debug/Project1.exe`
  (`fig2_r2c_gui_liss_1_1_90.png`, `fig2_r2c_gui_liss_2_1_90.png`,
  `fig2_r2c_gui_liss_2_1_45.png`, `fig2_r2c_gui_liss_3_2_0.png`,
  `fig2_r2c_gui_liss_4_1_90.png`, and `fig2_r2c_gui_3d_neg4.png`) (ISS-179).
- `Final Project/Report/source/revisions/rev3c_patch.py`: in-place OOXML
  patcher reading from `Claude outputs/fp_r2c_backup/`, resynchronising all 39
  Section 2.2 Pascal code listings to current line numbers, keeping
  `Section R.1` untouched, adding `ISS-178` and `ISS-179` rows to `Table R.1`
  (`11 pt` TNR), and appending `Section R.2` (explanatory narrative, 19-row
  `11 pt` `Table R.3`, and `Figures R.12` to `R.20`) (ISS-179).

#### Changed

- `Final Project/Program/ArmView.pas` (`1,041` lines, MD5
  `85C4BF1A7933AF0EABBF2B5063B57555`): calibrated 3D upper-limb clearance to
  `StopDeg = -4.5 deg` by trimming the medial elbow axis pin to `x_L = -3.5 cm`
  (keeping `+5.3 cm` lateral), reducing finger curl from `-10` to
  `-3 deg`/phalanx, setting `C_SHOULDER_X = 21.2 cm`, and narrowing pelvis
  semi-axis `Rx` to `14.2 cm` (`+0.821 cm` at `0 deg`, `+0.332 cm` solid and
  `+0.119 cm` target at `-4.0 deg`, first contact at `-4.512 deg`) (ISS-178).
- `Final Project/Program/Verification/`: added `CaseC15` in `TestShoulder.dpr`
  (MD5 `D406C245A327C0BB4DE334351605D538`), regenerated the `151`-line CRLF
  `TestShoulder_output.txt` (`84` `[PASS]`, `0` failures, all `132` prior
  `C1..C14` lines bit-exact, MD5 `6A7CCEC74F03A68B7C9338945621B71C`), and
  extended `crosscheck.py` (`25/25 PASS`, MD5
  `2E8B98BE84C526BBA33D41AD54A19B65`) (ISS-178).
- `Final Project/Report/5023231017_Jeremia Christ Immanuel Manalu_Final Project_Shoulder joint Movement Model Simulation.docx`
  (`11,577,806 B`, MD5 `CDBBB66278D5152D6B38395DEA909028`) and exported PDF
  (`85` pages, `74` tables, `49` inline shapes, `810` `OMath` objects,
  `11,728,048 B`, MD5 `D78BE43B6EFD9BDAC8E82500EC53B0CA`, zero Word COM repair
  warnings). Also rebuilt local gitignored root
  `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` (`5` pages,
  `6` tables, `309,122 B`, MD5 `CE13342FFE91395E4C17EF306849BAD6`) (ISS-179).

### 2026-12-09 - Assignment 1: UI v4.6 multi-dx delay analysis tab, FPC regression, Section R.2, and Demo Handout PDF (ISS-125)

#### Added

- `Assignment 1_HH Model/Program/HHModel.pas` (`1,293` lines): added
  `TCableDelayCurves`, `BuildCableDelayCurves` (line 823), and
  `ChooseCableDxSweepMm` (line 880) to compute inter-node delay (`dt` vs `x`),
  cumulative arrival delay (`dt` vs `dx` from `(0, 0)`), local segment velocity
  (`v_seg = dx / dt`), and distal amplitude retention across exact integer
  divisors of cable length `L` that satisfy the active scheme stability limit
  (`0.20` to `1.00 mm` FTCS plus `0.10 mm` CN on `2 mm`, and `1.00` to `3.00 mm`
  FTCS plus `0.50 mm` CN on `60 mm`) (ISS-125).
- `Assignment 1_HH Model/Program/Unit1.dfm` (`15,681` lines) and `Unit1.pas`
  (`3,573` lines, `UI v4.6`): added `chkAutoDxSweep` (default checked) on Tab 5
  and dedicated Tab 6 (`6. APP Delay / dx`, shifting `Model and Equations` to
  Tab 7, total 7 tabs, 17 TeeCharts, 67 series) with three coupled six-series
  line charts (`chtDelaySeg`, `chtDelayCum`, `chtDelayVel`), `memDelaySummary`,
  and CSV export populated automatically on a single click of Tab 5
  `Run APP simulation` (`ClearDelayAnalysis`, `RunAndPlotDelaySweep`,
  `btnExportDelayClick`, `btnClearDelayClick`). Verified `Unit1.dfm` with
  `checkdfm2.py` (`208/208`), `checkdfm_strict.py` (`209` nodes, zero new
  issues), and FPC RTL `ObjectTextToBinary` round-trip (ISS-125).
- `Assignment 1_HH Model/Report/source/fig/`: four authentic Delphi 13 CE
  (`UI v4.6`) Win32 `PrintWindow` captures (`fig2_r2c_gui_tab5_v46_lec.png`,
  `fig2_r2c_gui_tab6_lec_ftcs.png`, `fig2_r2c_gui_tab6_lec_cn.png`, and
  `fig2_r2c_gui_tab6_squid_cn.png`, `1906x1033`) taken from rebuilt
  `Program/Win32/Debug/Project1.exe` (`2026-12-09 22:17:13`, `21,430,314 B`,
  clean `WM_CLOSE` exit, zero remaining processes) (ISS-125).
- `Assignment 1_HH Model/Report/source/revisions/round2/rev2c_patch_delay_dx.py`:
  in-place OOXML patcher reading from `Claude outputs/a1_r2c_backup/`, remapping
  all Section 2.2 Pascal code listings and regenerating `btnRunAPPClick`,
  `PlotCable`, and `UpdateAPPFrame` (`1,491` code lines verified, zero
  mismatches), asserting SHA-256 byte-for-byte identity of all `303` untouched
  pre-`REVISION` blocks and all `8` `Section R.1` elements, adding the `ISS-125`
  row to `Table R.1`, and appending `Section R.2` (`Table R.3` and `Table R.4`
  at explicit `11 pt` Times New Roman plus framed `Figures R.3` to `R.6`)
  (ISS-125).

#### Changed

- `Assignment 1_HH Model/Program/Unit1.pas`: fixed TeeChart Standard legend
  vanishing on repainted charts by removing `Legend.Items.Clear` from
  `FinishChart` and `UpdateAPPFrame`, synchronising `Legend.Visible` with
  `ShowInLegend`, and extending `ChartGetLegendText` across dynamic series
  titles (ISS-125).
- `Assignment 1_HH Model/Program/Verification/`: extended `TestHH.dpr`,
  regenerated the `70`-line CRLF `TestHH_output.txt` (`55/55` prior lines
  unchanged, FPC 3.2.2 `-O2` x87 and `-CfSSE2` bit-identical MD5
  `A8D04DA055D46E32522AF2015614B295`), and extended `crosscheck.py` (`39/39`
  PASS) (ISS-125).
- `Assignment 1_HH Model/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx`
  (`4,045,378 B`, MD5 `DDE698B10B207A449EF5CB6F4FD2AF91`) and exported PDF
  (`4,995,456 B`, MD5 `4B3203AFA7FC753D006DF5EE43B0911A`, `79` pages, `69`
  tables, `30` inline shapes, `546` `OMath` objects): validated and exported
  via Microsoft Word 16.0 COM `OpenNoRepairDialog` (zero repair warnings,
  `WINWORD_NEW_LEAKED=0`, zero duplicate `[Content_Types].xml`, zero em or en
  dashes, unique `wp:docPr` IDs) and visually checked via `pdftoppm` (ISS-125).
- Rebuilt local gitignored root `A1 HH Model Demo Handout.pdf` (`236,660 B`,
  MD5 `0462196E63A14F4AAB96E02D6ECD2583`, `5` balanced pages, `12` tables, `45`
  live-verified `.pas` routine line numbers, zero literal backticks, zero em or
  en dashes, all five pages visually inspected). Updated `ISSUES.md`
  (`ISS-125`), `Assignment 1_HH Model/README.md`,
  `Assignment 1_HH Model/Report/source/revisions/round2/README.md`, and
  `.agents/handover/status/A1_status.md` (ISS-125).

### 2026-12-09 - Assignment 3: authentic Delphi 13 CE screenshots, Section R.1, and Demo Handout PDF (ISS-146)

#### Added

- `Assignment 3_Preliminary/Report/source/fig/`: ten authentic live Delphi 13 CE
  figure images assembled from 24 unretouched `1920x1040` captures (cropped to
  `1906x1033`) of compiled `Program/Win32/Debug/Project1.exe` (`2026-12-02`,
  `18,119,667 B`) via Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`,
  per-monitor DPI-aware, non-focus-stealing `SW_SHOWNOACTIVATE`, `PostMessageW`,
  clean `WM_CLOSE` exit `rc = 0`, `0` remaining processes): eight stacked
  replacement figures (`fig2_10_gui.png`, `fig2_11_gui.png`, `fig2_12_gui.png`,
  `fig2_13_gui.png`, `fig2_15_gui.png`, `fig2_16_gui.png`, `fig2_17_gui.png`,
  and `fig2_18_gui.png`, 22 panels total) plus two supplementary standalone
  captures (`fig_r2_p1_manual_b_gui.png` for Plant 1 Manual B `OS = 0.00 %` and
  `fig_r2_p2_dt030_gui.png` for Plant 2 `h = 30 ms` non-monotonic `N = 3`,
  `OS = 82.83 %`), all visually inspected and label-aligned with exact
  four-decimal GUI `TEdit` readouts (ISS-146).
- `Assignment 3_Preliminary/Report/source/revisions/round2/patch_a3_r2b_screenshots.py`:
  in-place OOXML patcher reading from `Claude outputs/a3_r2b_backup/`, replacing
  the eight Python time-domain figures (`Figures 2.10` to `2.13` and `2.15` to
  `2.18`) directly in existing `word/media/` slots, keeping `Figure 2.14`
  analytical (no Bode chart in `Unit1.dfm`), asserting SHA-256 text identity of
  Cover, Section 2.1, Chapter III, and References, appending the `ISS-146` row
  to `Table R.1` in matching paragraph style, and adding `Section R.1` with
  explicit `11 pt` Times New Roman `Table R.2` and paired framed captures
  `Figures R.1` and `R.2` (ISS-146).

#### Changed

- `Assignment 3_Preliminary/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Ziegler-Nichols PID Method for Control System.docx`
  (`7,557,078 B`, MD5 `E786F188E8BE1DE2E9B6DDC98D4AE8BF`, patched in place from
  backed-up manual Word save `0E423965FB4F2756DD3928BFD0544B10`): preserved all
  manual Word edits and the blank top-right cover attendance box
  (`word/header1.xml`), kept the exact `REVISION` heading, documented the 32-bit
  x87 `Double(0.05) > Extended(C_MAX_DT)` guard in `Unit1.pas` (`h = 49.9 ms`
  capture in `Figure 2.16c`) and four-decimal `TEdit` gain rounding in captions,
  and passed all OOXML checks (`15` XML/rels parts valid, `0` duplicate
  `[Content_Types].xml`, `0` em or en dashes, unique `wp:docPr` IDs). Validated
  and exported `Report/*.pdf` (`8,963,029 B`, MD5
  `D55D8FBA4147F84B1B4CD0F3AE8B65E2`) via Microsoft Word 16.0 COM
  `OpenNoRepairDialog` (`60` pages, `74` tables, `24` inline shapes, `750`
  `OMath` objects, zero repair warnings). Visually inspected cover page 1,
  all replaced figures (`pp. 35, 36, 38, 39, 41, 43, 46, 49, 51`), and
  `REVISION` / `Section R.1` (`pp. 57` to `60`) with `pdftoppm` (ISS-146).
- Rebuilt local gitignored root `A3 Ziegler-Nichols PID Demo Handout.pdf`
  (`440,623 B`, MD5 `139247EB176BD4C7FF8CC936E28AE42F`, `5` balanced pages
  exported via Word COM, old 4-page PDF backed up in
  `Claude outputs/a3_r2b_backup/root/`): pre-demo checklist, core and revised
  equations, `dt = 0.0499` live-demo guardrail, 8-step demo script, 51-routine
  code map with live-verified `.pas` line numbers, complete numerical tables,
  eight Q and A cards, `Section R.1` figure index, and `ISS-140` to `ISS-146`
  summary (`0` literal backticks, `0` em or en dashes, all five pages visually
  inspected) (ISS-146).
- Marked `ISS-145` fully `Resolved` in `ISSUES.md`, added `ISS-146`, updated
  `Assignment 3_Preliminary/README.md`, `Report/source/revisions/round2/README.md`,
  and `.agents/handover/status/A3_status.md`, and resynchronised the gitignored
  root submission ZIP with the updated `README.md`. `Program/ZNModel.pas`,
  `Unit1.pas`, `Unit2.pas`, and `.dfm` forms were not modified.

### 2026-12-09 - Assignment 1: authentic Delphi 13 CE screenshots, Section R.1, and Demo Handout PDF (ISS-124)

#### Added

- `Assignment 1_HH Model/Report/source/fig/`: twelve authentic live Delphi 13 CE
  (`UI v4.5`) GUI screenshots (`fig2_r2_gui_tab1_v45.png`,
  `fig2_r2_gui_figviewer.png`, `fig2_r2_gui_tab5_squid.png`,
  `fig2_r2_gui_tab5_lecturer.png`, `fig2_r2_gui_passive_6mm.png`,
  `fig2_r2_gui_active_2mm_cn.png`, `fig2_r2_gui_pulse_block_8ms.png`,
  `fig2_r2_gui_pulse_10ms.png`, `fig2_r2_gui_ri_141.png`,
  `fig2_r2_gui_temp_18_5.png`, `fig2_r2_gui_ftcs_refused.png`, and
  `fig2_r2_gui_cn_h05.png`) captured directly from rebuilt
  `Program/Win32/Debug/Project1.exe` (`2026-12-09 00:18:35`, `21,390,665 B`)
  via Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`, per-monitor DPI-aware,
  non-focus-stealing, `PostMessageW`, clean `WM_CLOSE` exit `rc = 0` on every
  instance, `0` remaining processes), all visually inspected (ISS-124).
- `Assignment 1_HH Model/Report/source/revisions/round2/rev2b_patch_gui_screenshots.py`:
  in-place OOXML patcher reading from `Claude outputs/a1_r2b_backup/`,
  replacing the four Python matplotlib plots (`Figures 2.11` to `2.14`) and two
  older v4.3 Tab 5 captures (`Figures 2.7` and `2.10`) with authentic framed
  Delphi 13 CE captures, asserting SHA-256 identity of all 285 untouched
  pre-`REVISION` body nodes, purging the six obsolete `word/media/image*.png`
  payloads, appending the `ISS-124` row to `Table R.1`, and adding `Section R.1`
  with explicit `11 pt` Times New Roman `Table R.2` and `Figures R.1` and `R.2`
  (ISS-124).

#### Changed

- `Assignment 1_HH Model/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx`
  (`3,467,341 B`, MD5 `DD7B004514B0955794DED99D8542C282`, patched in place from
  backed-up manual Word save `5A4A9CECC1B2C2E30484AABE9C4C3441`): preserved all
  manual edits and the blank top-right cover attendance box (`word/header1.xml`),
  kept the `REVISION` heading, documented the design-time TeeChart legend-string
  behaviour on Tab 5 transparently in `Section R.1`, and passed all OOXML checks
  (`0` duplicate `[Content_Types].xml`, `0` em/en dashes, unique `wp:docPr` IDs).
  Validated and exported `Report/*.pdf` (`4,194,295 B`, MD5
  `52057AC12AAA79F58BD8937E27D1612A`) via Microsoft Word 16.0 COM
  `OpenNoRepairDialog` (`74` pages, `67` tables, `26` inline shapes, `546`
  `OMath` objects, zero repair warnings, zero leaked `WINWORD.EXE` processes).
  Visually inspected cover page 1, pages 52, 55, 57, 60, 63, 66, and 71 to 74
  with `pdftoppm` (ISS-124).
- Rebuilt local gitignored root `A1 HH Model Demo Handout.pdf` (`229,942 B`,
  MD5 `BF61CBBF3590EC1A2765C226B1A136AD`, `5` balanced pages exported via Word
  COM, old 7-page v4.3 PDF backed up in `Claude outputs/a1_r2b_backup/`):
  pre-demo checklist, core and round-2 equations, 12-step live demo script,
  37-routine code map with live-verified `.pas` line numbers, verified numerical
  tables, anticipated Q and A, and `Section R.1` screenshot index (`0` literal
  backticks, `0` em/en dashes, all 5 pages visually inspected) (ISS-124).
- Marked `ISS-121` and `ISS-123` fully `Resolved` in `ISSUES.md`, added
  `ISS-124`, and updated `Assignment 1_HH Model/README.md`,
  `Report/source/revisions/round2/README.md`, and
  `.agents/handover/status/A1_status.md`. `Program/HHModel.pas`, `Unit1.pas`,
  and `Unit1.dfm` were not modified after the `2026-12-09 00:18:35` build.

### 2026-12-08 - Assignment 4: blank cover attendance box, Delphi 13 CE screenshots, and Demo Handout PDF (ISS-157, ISS-158)

#### Added

- `Assignment 4_MPC Experimental Step/Report/source/fig/`: eight authentic live
  Delphi 13 CE GUI screenshots (`fig2_r2_gui_p1_sys1.png`,
  `fig2_r2_gui_p1_sys2.png`, `fig2_r2_gui_p1_sys2_t02.png`,
  `fig2_r2_gui_p2_h44.png`, `fig2_r2_gui_p2_rect_h46.png`,
  `fig2_r2_gui_p3_sheet.png`, `fig2_r2_gui_p3_deadbeat.png`, and
  `fig2_r2_gui_equations_f1.png`) captured directly from compiled
  `Program/Win32/Debug/Project1.exe` (`2026-12-08 12:53:00`, `18,988,570 B`)
  via Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`, DPI-aware,
  non-focus-stealing, `PostMessageW`, clean `WM_CLOSE` exit `rc = 0`, 0
  remaining processes), all visually inspected (ISS-158). Own GUI and LaTeX
  sheet only, keeping course slide excerpts confined to `FigureViewer.dfm`.
- `Assignment 4_MPC Experimental Step/Report/source/revisions/round2/patch_a4_r2b_screenshots.py`:
  in-place OOXML patcher verifying the `REVISION` heading, asserting
  byte-identical SHA-256 preservation of all XML before `REVISION`, appending
  one tracking row (`ISS-156, ISS-157, ISS-158`) to `Table R.1`, and adding
  `Section R.1`, explicit `11 pt` Times New Roman `Table R.2`, and framed
  `Figures R.1` to `R.8` (2 per page) (ISS-158).

#### Changed

- `Assignment 4_MPC Experimental Step/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 4_MPC Experimental Steps.docx`
  (`4,118,577 B`, MD5 `4437235B5C9716542B0F6F561668502A`): preserved the blank
  top-right cover attendance box in `word/header1.xml` (420 twips value row for
  handwritten `O`/`X`, applied via `add_attendance_box.py`, ISS-157) and all
  student manual edits before `REVISION` (`prefix_sha256 = 2e3ee391db7236bb`),
  with 0 duplicate `[Content_Types].xml` entries, 0 em/en dashes, and unique
  `wp:docPr` IDs (`30/30`). Validated and exported `Report/*.pdf`
  (`5,149,272 B`, MD5 `BD4C3D3AE74F955C662F17C041BD3EE3`) via Microsoft Word
  16.0 COM `OpenNoRepairDialog` (63 pages, 59 tables, 30 inline shapes, 817
  `OMath` objects, zero repair warnings). Visually checked pages 1 and 57 to 63
  with `pdftoppm` (ISS-157, ISS-158).
- Rebuilt local gitignored root `A4 MPC Experimental Steps Demo Handout.pdf`
  (`407,661 B`, MD5 `6819FF95C95CEBD449FB97DDB2C0BB1C`, 7 balanced pages
  exported via Word COM, old 8-page PDF backed up in `Claude outputs/a4_r2b_backup/`):
  pre-demo checklist, core equations, Round-2 revision summary, 7-step demo
  script, live-verified 45-routine `.pas` code map, baseline and extended trial
  tables, `MPC.exe` comparison, 18 bilingual Q and A items, `Section R.1`
  screenshot index, and troubleshooting guide (0 backticks, 0 em/en dashes, 0
  raw LaTeX, all 7 pages visually inspected) (ISS-158).
- Updated `Assignment 4_MPC Experimental Step/README.md` (`ISS-150` to
  `ISS-158`) and resynced the gitignored root program zip with `make_zip_a4.py`
  to include the `2026-12-08` `Project1.exe` build and updated `README.md`.
  `Program/MPCModel.pas` and Delphi sources remain unchanged.

### 2026-12-08 - Assignment 5: authentic Delphi 13 CE screenshot addendum and Demo Handout PDF (ISS-168)

#### Added

- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/source/fig/`:
  ten authentic live GUI screenshots (`fig2_r2_gui_main_t1_id.png`,
  `fig2_r2_gui_3d_closeup.png`, `fig2_r2_gui_opt_controls.png`,
  `fig2_r2_gui_tab2_torque.png`, `fig2_r2_gui_tab1_k1_nonneg.png`,
  `fig2_r2_gui_target_unreached.png`, `fig2_r2_gui_synth_target_hit.png`,
  `fig2_r2_gui_unified_rt_tab3.png`, `fig2_r2_gui_tab3_lse_done.png`, and
  `fig2_r2_gui_popups_f1_f2.png`) captured directly from compiled
  `Program/Win32/Debug/Project1.exe` (`2026-12-08 14:40:26`, `18,976,614 B`)
  via Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`, non-focus-stealing,
  clean `WM_CLOSE` exit `rc = 0`), all visually verified (ISS-168).
- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/source/revisions/round2/rev2b_append_screenshots.py`:
  in-place OOXML patcher appending the `ISS-168` row to `Table R.1` plus
  `Section R.1`, `Table R.2` (`11 pt` Times New Roman), and framed
  `Figures R.1` to `R.10` strictly after `Table R.1` while verifying byte-identical
  SHA-256 preservation of every element before `REVISION` (ISS-168).

#### Changed

- `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 5_Knee Joint Model Parameter Identification.docx`
  (`6,644,892 B`, MD5 `12DF4B18ACDAE95D4F534CAD285A9F3E`, patched in place from
  backed-up manual Word save `6825B98E8652BA1E16E40A05CC71616E`, prefix
  `SHA-256 = 1d6c36c255929b97` byte-identical, heading confirmed `REVISION`,
  0 duplicate `[Content_Types].xml` entries, 0 em/en dashes, unique
  `wp:docPr` IDs) and exported PDF (`7,780,795 B`, MD5
  `D6EA380103B722AEBFA19267E6BCA992`) via Microsoft Word 16.0 COM
  (`OpenNoRepairDialog` exit code 0, zero repair warnings: 54 pages, 50 tables,
  35 inline shapes, 727 `OMath` objects). Visually inspected PDF pages 1 and 48
  to 54 with `pdftoppm` (ISS-168).
- Rebuilt local gitignored root `A5 Knee Joint Model Parameter Identification Demo Handout.pdf`
  (`408,368 B`, MD5 `5C48518790A2FAF49563C31C703CEE3D`, exact 6 balanced pages
  exported via Word COM, old 8-page PDF backed up in `Claude outputs/a5_r2b_backup/`):
  checklist, equations, 13-step live demo script, verified 52-routine code map,
  key trial tables, 12 bilingual Q and A items, `Section R.1` page index
  (p. 47 to 54), and troubleshooting. Zero literal backticks, zero em/en dashes,
  zero raw LaTeX, all 6 pages visually checked (ISS-168).
- Updated `ISSUES.md` (marked `ISS-161`, `ISS-162`, `ISS-164`, `ISS-167`
  resolved and added `ISS-168`), Assignment 5 `README.md`, and
  `Report/source/revisions/round2/README.md`.

### 2026-12-08 - Final Project: shoulder joint movement model simulation (round 2 revision, ISS-170 to ISS-177)

#### Added

- `Final Project/Program/ShoulderModel.pas`: added `Restitution` field (`e` in `[0, 1)`, default `0`) in `ApplyBodyStop` (Eq. 1.8a), `DampingForZeta` (Eq. 1.9a), `PlaneROMDeg` (AAOS 1965 normative ROM: `-60` to `180 deg` sagittal, `0` to `180 deg` frontal), `ReferenceDegAtPhase`, optional `AStartDeg = 0.0` in `TTrackStepper.Create` and `SimulateTracking` (no derivative kick at `t = 0`), and live update methods `UpdatePassive`, `UpdateReference` (phase-continuous anchor modulo `2 * pi`, Eq. 1.13a, plus single-sample `FResetDeriv` on amplitude step), and `UpdateGains` (ISS-170 to ISS-173).
- `Final Project/Program/ArmView.pas`: added `TArmView.DrawEllipticCylinder` with closed `gluDisk` end caps (`GLU_INSIDE` top cap for `+y` normal, `GLU_OUTSIDE` side wall and bottom cap for `-y` normal, verified CCW winding under `GL_CULL_FACE` in See-through mode) (ISS-174).
- `Final Project/Program/Unit1.dfm` and `Unit1.pas`: added passive presets (`btnPasLowDamp`, `btnPasCodman`, `btnPasLitDef`), restitution input (`edtRestit`), per-plane passive release (`edtRelSag`, `edtRelFro`) and active start angles (`edtStartSag`, `edtStartFro`), independent reference frequencies (`edtFreqSag`, `edtFreqFro`), and live editing (`btnLiveApply`, `ApplyLiveParams`, `LiveParamKeyDown`, `LiveParamExit`, non-modal `ReadNumberSilent` with `[t = x.xxx s]` log entries, and `SetGainEditsLocked` during live adaptation) (ISS-170, ISS-171, ISS-173, ISS-175).
- `Final Project/Report/source/revisions/`: added `rev3_fragments.py`, `rev3_patch.py`, and `rev3b_append_screenshots.py` to patch the master Word report in place (ISS-170 to ISS-177).
- `Final Project/Report/source/fig/`: added five 300-DPI trial figures (`fig2_r2_passive_damp.png`, `fig2_r2_start_angle.png`, `fig2_r2_rom.png`, `fig2_r2_live_edits.png`, `fig2_r2_lissajous.png`) generated from `figdata.dpr` (`Revision3`) and `figs.py`, plus eleven authentic live Delphi 13 CE GUI screenshots (`fig2_r2_gui_*.png`) captured directly from the compiled `Win32/Debug/Project1.exe` via Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`) with live OpenGL 1.1 rendering (ISS-177).

#### Changed

- `Final Project/Program/ArmView.pas`: replaced rectangular `DrawBox` trunk sections in `DrawBody` with closed elliptic cylinders for chest (`15 x 9 x 36 cm`), abdomen (`13 x 8 x 26 cm`), pelvis (`15 x 8.5 x 12 cm`), and circular neck (`r = 4.8, H = 7 cm`), preserving the exact `1.3 cm` gap at `0 deg` abduction, scaled ellipsoid head, resting right arm, and See-through body option (ISS-174).
- `Final Project/Program/ShoulderModel.pas`: removed the erroneous `90 deg` clamp on the linear spring term `k * theta` inside `CheckRun` (fixing a `35.13 N m` shortfall at `180 deg` frontal abduction) and updated the `> 90 deg` warning wording (ISS-172).
- `Final Project/Program/Unit1.dfm`: fixed two malformed `ShowHint` lines (`edtRelFro`, `btnPasLitDef`) and a `2 px` overlap on `btnLiveApply`, verified with `checkdfm2.py` (`285/285` objects), `checkdfm_strict.py` (`0` issues across 286 nodes), Free Pascal `ObjectTextToBinary` round-trip (`191222 -> 86057 -> 191089 B`), and successful Delphi 13 CE build and live demo test (ISS-176). Note that `Program/Resources/sheet_equations.png` and `Unit2.dfm` stay at the ISS-116 version because `pdflatex` is not installed locally.
- `Final Project/Program/Verification/`: added `CaseC14` to `TestShoulder.dpr`, regenerated golden `TestShoulder_output.txt` (`133` CRLF lines, `69 [PASS]`, `0 [FAIL]`, compiled with `fpc -O2 -CfSSE2` so all `111` baseline lines of `C1` to `C13` match Linux `x86_64` bit-for-bit), and expanded `crosscheck.py` to `23` independent Python RK4 checks (`0` failures).
- `Final Project/Report/5023231017_Jeremia Christ Immanuel Manalu_Final Project_Shoulder joint Movement Model Simulation.docx` and `.pdf` (patched in place via `rev3_patch.py` from `D63783383AF687346BC8D0617F3FDBF6`, then appended via `rev3b_append_screenshots.py` on user-saved `2426B0190135175910EEAAD0C816495E`, now `8,694,892 B`, MD5 `839DDC41279214F1EE7E940AF890BC86`, PDF `9,326,305 B`, MD5 `E2497059A02A635130B1043872AE8EC9`, verified clean by Microsoft Word 16.0 COM `OpenNoRepairDialog` with zero repair warnings, `76` pages, `73` tables, `40` inline shapes, `810` `OMath` objects, zero em/en dashes, zero duplicate `[Content_Types].xml` or ZIP entries):
  - Added flush-right three-column OMML equations `(1.8a)`, `(1.9a)` with step-by-step derivation, updated two-line `(1.13)` for independent `f_sag` and `f_fro`, and `(1.13a)` phase-anchor derivation in Chapter I.
  - Regenerated all `24` existing code listings and inserted `15` new full listings (`39` listings total, `0` line-number mismatches against `Program/*.pas`), updated Section 2.2.5 (live edits and closed elliptic-cylinder trunk), and added `C14` to `Table 2.1`.
  - Added Sections `2.3.9` to `2.3.13` (`Tables 2.10` to `2.16` at explicit `11 pt` Times New Roman matching existing `12 pt` tables, `Figures 2.16` to `2.20`), expanded Section 2.4 with Zhang et al. `3.4 deg` PRBS impedance context and `1:1` wall-clock timing, updated Chapter III paragraph 3 (preserving strictly 3 paragraphs), and added Reference `[14]` (AAOS, 1965).
  - Appended a page-broken `REVISION` page (`Table R.1`, 9 rows at `11 pt`, repeating header row, including `ISS-177`) after References, inserted the blank top-right cover attendance box (`Kehadiran` and `Online submission`, `word/header1.xml`, page 1 only) via `add_attendance_box.py --blank`, and appended `Section R.1` (`Table R.2` at `11 pt` plus `Figures R.1` to `R.11`, two framed screenshots per page, pages 70 to 76) preserving all original Chapters I and II figures untouched for revision traceability.
  - Updated local gitignored 6-page `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` at the repository root with exact Round-2 line numbers, equations, demo script, questions and answers, and `Section R.1` index (old copy backed up in `Claude outputs/fp_r2_round2b_backup/`).
- `Final Project/README.md`: documented round-2 equations, controls, passive presets, unequal-frequency results table, `-CfSSE2` verification command (`69 PASS`, `23` cross-checks), and `ISS-170` to `ISS-176`.

### 2026-12-08 - Assignment 1: Hodgkin-Huxley neuron model (round 2 revision, UI v4.5, ISS-120 to ISS-123)

#### Added

- `Assignment 1_HH Model/Program/HHModel.pas`: added `FirstPeakVm`, three-point parabolically interpolated `TPeak`, `PeakVelocityMs` (25 % to 75 %), and `SegmentPeakVelocityMs` (`v = 10 * dx / dt_peak` in m/s) with first-wave locking (`PEAK_MIN_DEPOL = 0.05 mV`, lock after 50 % fall back toward `-70 mV`) so passive cables and sub-zero high-temperature responses report finite velocities without cross-wave aliasing in the supernormal phase (ISS-120).
- `Assignment 1_HH Model/Program/Unit1.dfm` and `Unit1.pas`: added design-time `serPeakEnv: TFastLineSeries` (dashed Okabe-Ito vermillion, total 49 series) on `chtAPPSpace` showing the spatial peak envelope `Vpeak(x)` in mV vs x (ISS-121).
- `Assignment 1_HH Model/Report/source/revisions/round2/`: added `trial_a1.dpr` (headless Free Pascal 3.2.2 runner writing nine CSV files under gitignored `Report/source/data/`), `figs_r2.py`, `new_eqs.md`, `patch_a1_r2.py`, and `README.md` (ISS-122, ISS-123).
- `Assignment 1_HH Model/Report/source/fig/`: added four 300-DPI Okabe-Ito figures (`fig2_11_r2_atten_vel.png`, `fig2_12_r2_stim_trials.png`, `fig2_13_r2_geom_ri_temp.png`, and `fig2_14_r2_bc_schemes.png`), visually checked for label clearance (ISS-123).

#### Changed

- `Assignment 1_HH Model/Program/Unit1.pas` (UI v4.5): updated `PlotCable` to populate `serPeakEnv` and expanded `ReportCable` to print both `Velocity (0 mV crossing)` and `Velocity (dx/dt_peak)`, first-wave amplitude retention (`%` of `x = 0`), and node columns `x(mm)`, `peakVm(mV)`, `amp(mV)`, `t_peak(ms)`, `v_seg(m/s)`, and `t0(ms)`. Verified `Unit1.dfm` (`174/174`) and `FigureViewer.dfm` (`99/99`) with `checkdfm2.py`, pure ASCII, zero duplicate identifiers (ISS-121).
- `Assignment 1_HH Model/Program/Verification/`: extended `TestHH.dpr`, regenerated golden `TestHH_output.txt` (55 lines, zero diffs across the 51 existing lines, bit-identical under x87 and `-CfSSE2` Free Pascal 3.2.2), and added four round-2 verification checks to `crosscheck.py` (0 failures) (ISS-120).
- `Assignment 1_HH Model/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx` (patched in place from backup `9C068C5B6101315EA0B1C68400C9F80E`, now `3,137,092 B`, MD5 `5F181C5614315E6E317A863B3EE8F89B`, verified by Microsoft Word 16.0 COM `OpenNoRepairDialog` with zero repair warnings, 68 pages, 66 tables, 20 inline shapes, 548 `OMath` objects, zero em/en dashes, zero duplicate `[Content_Types].xml` entries):
  - Wrapped all 40 existing display equations and 24 newly added OMML equations in 64 borderless three-column flush-right tables (`964`, `7098`, and `964` twips), added exam-style unnumbered intermediate steps across Section 2.2.3, Step 9 (`lambda`, sealed-end `cosh` profile, `v_inf = 2*lambda/tau_m`, Eqs. `2.21c` to `2.21e`), and Eqs. `(2.23)` to `(2.25)` in Section 2.2.4 (ISS-122).
  - Remapped all unchanged `HHModel.pas` and `Unit1.pas` code listing line numbers and regenerated full syntax-highlighted listings for `DefaultCableParams`, `SegmentPeakVelocityMs`, `SimulateCable`, `PlotCable`, and `ReportCable` (1,466 numbered lines verified with 0 mismatches) (ISS-122).
  - Clarified `2.91, 17.84, 32.49, 47.12 ms` (`0 mV` upward crossings) vs peak times (`3.14, 18.07, 32.72, 47.36 ms`) in Section 2.3.5, added Section 2.3.6 (`Tables 2.6` to `2.11`, `Figures 2.11` to `2.14`) covering attenuation, `v = dx/dt_peak`, `"Reason?"` analysis, and four parameter trial groups, expanded Section 2.4, and updated Chapter III (3 paragraphs) (ISS-123).
  - Appended a page-broken `REVISION LOG` after References and applied the blank top-right cover attendance box (`Kehadiran` and `Online submission`, `word/header1.xml`, page 1 only) via `add_attendance_box.py --blank` (ISS-123).
- `Assignment 1_HH Model/README.md`: updated to UI v4.5 (49 series), documented peak-arrival velocity, `serPeakEnv`, and round-2 propagation trials.

### 2026-12-08 - Assignment 2: Lagrangian and Hamiltonian mechanics (round 2 revision, ISS-130 to ISS-138)

#### Added

- `Assignment 2_Lagrangian and Hamiltonian Mechanics/Report/source/revisions/round2/`:
  `trials_a2.dpr` (standalone Free Pascal 3.2.2 driver compiled with `-O2 -CfSSE2`
  against unmodified `Program/PendulumModel.pas`, writing 18 CSV files across
  five trial suites and four presets into gitignored `Report/source/data/`),
  `figs_r2.py`, `fragments_a2_r2.py`, `patch_a2_r2.py`, `make_zip_a2.py`, and
  `README.md` (ISS-130 to ISS-138).
- `Assignment 2_Lagrangian and Hamiltonian Mechanics/Report/source/fig/`: five
  300-DPI figures (`fig2_3_planar_sweep.png`, `fig2_4_3d_regimes.png`,
  `fig2_5_rk4_convergence.png`, `fig2_6_param_scaling.png`, and
  `fig2_7_singularity.png`), visually checked for label clearance (ISS-134,
  ISS-135).

#### Changed

- `Assignment 2_Lagrangian and Hamiltonian Mechanics/Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 2_Lagrangian and Hamiltonian Mechanics.docx`
  (patched in place via `--patch-user` on the student's manually edited v4 DOCX
  backup `CE817479894FF8F37FE470294E2BA01C`, now `2,612,546 B`, MD5
  `B4CF426EA94F042F66482BCD62121285`, verified clean by Microsoft Word 16.0 COM
  `OpenNoRepairDialog` with zero repair warnings, 47 pages, 84 tables, 12 inline
  shapes, 1,045 `OMath` objects, zero em/en dashes, zero duplicate
  `[Content_Types].xml` entries):
  - Separated the master document into three cleanly printable segments while
    preserving all 12 data tables at full 12 pt `Compact` font size (`sz=[]`,
    zero small-font overrides) and stripping trailing periods from all 21
    `Figure` and `Table` caption labels: a formal **21-page core analytical
    derivation report** (pages 1 to 21, ending with `REVISION LOG` `Table R.1`
    on pages 19 to 21), optional **`APPENDIX A. OPTIONAL NUMERICAL VERIFICATION
    PROGRAM`** (pages 22 to 39), and optional **`APPENDIX B. FULL ANALYTICAL
    DERIVATIONS`** (pages 40 to 47) (ISS-137, ISS-138).
  - Wrapped all 32 numbered equations (`1.1` to `1.7` in Ch. I, `2.1` to `2.24`
    in Ch. II, and `1.8` retained in Appendix A.1 for `PendulumModel.pas` line
    137 comment parity) in borderless three-column OMML tables (`964`, `7098`,
    and `964` twips, `#FFF2A8` highlight shading on the 20 key equations with
    thin white horizontal dividers, `w:tblLook w:val="0600"`), and removed the
    manual giant parentheses and drawing underbraces on Equations `(2.22)` and
    `(2.24)` (ISS-131).
  - Added the fifth `Space` row to `Table 1.1` (12 pt matching original rows),
    the lecture slide-10 total-differential derivation of Hamilton's equations
    in Section 1.3, full worked exam-style step-by-step derivations across
    Sections 2.2.1 to 2.2.5 (including the cylindrical coordinate cross-check,
    rod-tension constraint elimination, dummy integration variable `tau`, and
    cubic turning-angle equation), Section 2.3 analytical discussion with
    unsplit summary `Table 2.1`, and three-paragraph Chapter III Conclusion
    (ISS-132, ISS-137).
  - Placed the RK4 theory (`Appendix A.1`, Eq. `1.8`), routine map (`Table A.1`)
    and complete listings of interface types plus all 11 routines of unmodified
    `Program/PendulumModel.pas` (`Appendix A.2`, 12 individual `1x1` code boxes,
    254 lines, 8 pt Consolas, verified line by line against the source), and
    baseline presets (`Appendix A.3`, re-labelled `Figures A.1` and `A.2`,
    `Table A.2`) in optional Appendix A (ISS-133, ISS-137).
  - Placed the five numerical trial suites in `Appendix A.4` to `A.8` (`Tables
    A.3` to `A.8`, `Figures A.3` to `A.7`) plus discussion (`Appendix A.9`):
    planar amplitude sweep (`5` to `170` deg, up to `+143.94 %`), nine 3D
    regimes vs exact cubic roots (within `6.25e-5 deg`), RK4 step-size
    convergence (`50` to `0.2` ms, `O(h^4)` state, `O(h^5)` Hamilton secular
    energy drift crossover, opposite 100 s drift signs), parameter scaling
    (`m`, `l`, `g`), and near-pole stress test capturing `EOverflow` at
    `phidot0 = 0.01` rad/s, `h = 1.0` ms and recovery at `h = 0.2` ms (ISS-134,
    ISS-135, ISS-137).
  - Appended `APPENDIX B. FULL ANALYTICAL DERIVATIONS` on pages 40 to 47
    directly behind `Appendix A`: 12 pt student identity strip, `B.1` full
    problem statements first with reused `Figure B.1` (`rId10`, no duplicated
    binary media, no trailing period), and `B.2` to `B.6` complete pure-math
    step-by-step derivations with minimal prose across 26 borderless
    three-column flush-right OMML equation tables `(B.1)` to `(B.26)`
    (preserving core equation numbers unchanged, avoiding every error in
    `ISS-040`) (ISS-138).
  - Placed `REVISION LOG` (`Table R.1`, 9 rows at 12 pt, pages 19 to 21)
    directly after References (before optional Appendix A) and retained the
    blank top-right cover attendance box (`Kehadiran` and `Online submission`,
    `word/header1.xml`, page 1 only) for handwritten `O` / `X` marking after
    printing (ISS-136, ISS-137, ISS-138).
- `Assignment 2_Lagrangian and Hamiltonian Mechanics/README.md` and
  `Report/source/revisions/round2/README.md`: documented the Core Report (pages
  1 to 21), optional Appendix A (pages 22 to 39), and optional Appendix B (pages
  40 to 47) structure, 12 pt table preservation, trailing-dot removal on caption
  indices, and `ISS-130` to `ISS-138`.
- Local gitignored root `A2 Lagrangian and Hamiltonian Demo Handout.pdf` rebuilt
  with native OMML equations via Pandoc 3.14 and Word 16.0 COM (`6` pages, `165`
  `OMath` objects, zero raw LaTeX, `470,427 B`, MD5
  `9142AA44E457B4EEBEAB3944494B816F`, correcting the old `Eq. 1.1 to 1.23`
  reference and covering all three print options) (ISS-136, ISS-137, ISS-138).
- Local gitignored root submission zip rebuilt via `make_zip_a2.py` (`14` files,
  `5,970,377 B`, MD5 `C24A94220573B3F4C3969FE49048FBD9`): `Program/` (with built
  `Win32/Debug/Project1.exe`) plus `README.md` only, removing bundled `Report/`,
  stale Word lock file, problem sheet PDF, `*.dcu`, `.local`, and `__history/`
  (ISS-130, ISS-137, ISS-138).
- Local verification: `TestPendulum.dpr` compiled with Free Pascal 3.2.2
  (`-O2 -CfSSE2`) matched `TestPendulum_output.txt` bit-for-bit across all 17
  lines (`0 failure(s)`). Delphi program sources were not edited.

#### Pending

- Open the patched A2 DOCX in Microsoft Word, confirm the 12 pt tables, clean
  captions without trailing dots, `Appendix B`, and blank cover attendance box,
  export `Report/*.pdf` (47 pages total: print pages 1 to 21 for the formal core
  report, 1 to 39 with optional Appendix A, or 1 plus 40 to 47 for the full
  9-page pure-math derivation sheet), and commit/push.

### 2026-12-08 - Assignment 3: Ziegler-Nichols PID tuning (round 2 revision, ISS-140 to ISS-145)

#### Added

- `Assignment 3_Preliminary/Report/source/revisions/round2/`: `trial_a3.dpr`
  (standalone Free Pascal driver linked against unmodified `Program/ZNModel.pas`
  generating baseline, 120 s proportional settling, `Ku` bracketing, 9-step `h`
  sweeps at `theta = 0` and `theta = 0.1 s`, 7-point `theta` sweep, and
  modified ZN / manual tuning CSVs plus `r2_summary.txt` into gitignored
  `Report/source/data/`), `figs_r2.py`, `fragments_a3_r2.py`, `patch_a3_r2.py`,
  `make_zip_a3.py`, and `README.md`.
- `Assignment 3_Preliminary/Report/source/fig/`: five 300-DPI Okabe-Ito figures
  (`fig2_r2_bode_margins.png`, `fig2_r2_ku_bracket.png`, `fig2_r2_dt_sweep.png`,
  `fig2_r2_theta_sweep.png`, `fig2_r2_tuning_compare.png`).
- Rebuilt gitignored root submission archive
  `5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Preliminary.zip` with
  clean `Program/` (including `Win32/Debug/Project1.exe`, excluding `*.dcu`,
  `__history/`, and `*.dproj.local`) and `README.md` only (14 entries,
  6,211,789 B, MD5 `961DCAB621F4ED897CEAB58451F6F0AC`), keeping report DOCX and
  PDF separate (ISS-140).

#### Fixed

- Master report `Table 2.1`: updated stale plant 1 `theta = 0.1 s` simulated
  `Ku` and `Pu` from `5.0274` / `2.5914 s` to `5.0270` / `2.5915 s` matching
  `TestZN_output.txt`, and added the `Tu` notation alias (ISS-141).
- Master report Section 2.3.2 explanation of `Ku_sim < Ku_analytic`: corrected
  from slow decay below `Ku` to zero-order hold half-step effective delay
  `theta_q + h/2` (ISS-142).
- Master report `Unit1.pas` listings (`ZN1Identify` and `RunClosed`): expanded
  three omitted-line blocks into full source listings (ISS-144).

#### Changed

- Master report DOCX patched in place (`4,998,470 B`, MD5
  `408D8F8B2980CD8AB26E48417B455D40`, cover and Section 2.1 text digests
  byte-identical, 17 existing images untouched, default 8 pt `SourceCode` font
  kept, Microsoft Word 16.0 COM `OpenNoRepairDialog` verified at 49 pages,
  73 tables, 22 inline shapes, 755 `OMath` objects, zero repair dialogs):
  - Wrapped all 32 numbered equations (`1.1` to `1.17` and `2.1` to `2.15`) in
    borderless three-column fixed tables (`964`, `7098`, `964` twips,
    `w:tblLook w:val="0600"`), merged split Eq. `(1.15)`, preserved `#FFF2A8`
    highlights, split eight wide equations onto multiple centred lines, and
    inserted unnumbered exam-style intermediate derivation steps in Sections
    2.2.1 to 2.2.4 including PI cubic/Padé poles and the plant 2 `Kd < 0.5 s`
    bound (ISS-143).
  - Added full listings of all remaining `ZNModel.pas` routines and `Unit1.pas`
    Method 2 UI handlers (`29` code boxes, `878` lines, `0` mismatches, `0`
    omits) (ISS-144).
  - Expanded `Table 2.2` (added `tr`, `ISE`, peak control effort, and `Npk`),
    added side-by-side Plant 1 vs Plant 2 `Table 2.3` with continuous `PM`,
    `GM`, and decay ratio, added `Figure 2.14` (Bode plots), `Table 2.4` and
    `Figure 2.15` (`Ku` bracketing), `Tables 2.5` to `2.8` and `Figures 2.16`
    to `2.18` (`h` sweep at `theta = 0` and `0.1 s`, `theta` sweep `0.02` to
    `1.00 s`, ZN vs modified ZN and manual tuning including `Kd = 0.55 s`
    divergence), renumbered old `Table 2.5` to `Table 2.9`, and added direct
    Plant 1 vs Plant 2 conclusions in Section 2.4 and Chapter III (kept at
    three paragraphs) (ISS-141, ISS-142).
  - Appended a `REVISION LOG` page (`Table R.1`) after References and inserted
    the top-right first-page header blank cover attendance box
    (`word/header1.xml`, Week 11, 12th November 2026) via
    `add_attendance_box.py` without editing `w:body` (ISS-145).
- Updated `Assignment 3_Preliminary/README.md` with the Plant 1 vs Plant 2
  summary, round-2 extended trial findings, and issue IDs (`ISS-140` to
  `ISS-145`). Confirmed `Report/*.pdf` was already pushed in `836703f`.
  `Program/ZNModel.pas` and Delphi forms remain unchanged (CI workflow
  `a3-model-regression.yml` does not trigger; local FPC 3.2.2 `TestZN.exe`
  passed with 0 failures).

#### Pending

- Re-export the Assignment 3 PDF from Microsoft Word over `Report/*.pdf` and
  commit and push the round-2 files (the blank cover attendance box is already
  present in `word/header1.xml` for handwritten `O` / `X` marking after print).

### 2026-12-08 - Assignment 5: knee joint model parameter identification (round 2 revision, ISS-160 to ISS-167)

#### Added

- `Data/synth_noise000.DAT`, `synth_noise005.DAT`, `synth_noise020.DAT`, and
  `synth_noise050.DAT`: four demo-ready synthetic 265-sample pendulum test files
  (9-sample pre-release plateau plus 256 swing samples, `theta0 = 7.2252 deg`,
  physiological ground truth `c = 0.32`, `k1 = 1.50`, `k2 = 6.00`, `k3 = -2.25`,
  `k4 = 1.73`, Gaussian noise `sigma = 0, 0.05, 0.20, 0.50 deg`) so target RMSE
  stopping can be demonstrated directly through `Load data` (ISS-162).
- `Program/KneeModel.pas`: `ClinicalAngleDeg`, `VerticalAngleDeg`,
  `AngleRegionText`, `C_DEFAULT_HYPER_STOP_DEG = -5.0`,
  `C_TORQUE_MIN_DEG = -15.0`, `C_TORQUE_MAX_DEG = 130.0`, rigid inelastic
  hyperextension stop `ApplyHyperStop` (zero rebound, inward boundary
  sensitivities zeroed, `Contacts` counter in `TSimResult` and `TEvaluation`),
  optional `NonNegK1` bound (`k1 >= 0`), `TargetRmseDeg` stop threshold, and
  `isTargetReached` status with immediate iteration-0 check and explicit
  unreached-target message on exit (ISS-160, ISS-161, ISS-162).
- `Program/Verification/TestKnee.dpr`: added cases `C18` (angle helpers), `C19`
  (`-5 deg` stop and `k1 >= 0` bound), and `C20` (target RMSE `0.5` and
  `0.1 deg` stopping plus iteration-0 immediate hit), raising the suite to 20
  cases and 56 checks (`56 PASS, 0 FAIL` under Free Pascal 3.2.2). Updated
  `Program/Verification/TestKnee_output.txt` (140 CRLF lines, preserving
  existing `x86_64` CI golden lines 1 to 114 and appending IEEE-754 verified
  lines 115 to 140).
- `Report/source/revisions/round2/`: `render_sheet.py`, `trials_a5.dpr`
  (Free Pascal SSE2 driver writing 9 trial CSVs into gitignored
  `Report/source/data/`), `figs_r2.py`, `a5_r2_derivations.py`,
  `patch_a5_r2.py`, and `README.md`.
- `Report/source/fig/`: four 300-DPI Okabe-Ito figures (`fig1_1_r2.png`,
  `fig2_13_hyperext.png`, `fig2_14_rmse_target.png`, `fig2_15_bwbh_subsets.png`).

#### Changed

- `Program/KneeView.pas`: rendered the coral-red hyperextension stop line, zone
  arc, and negative-angle model arc, shortened and repositioned labels to stop
  right-edge clipping, added an unclipped bottom HUD angle legend, and reduced
  the orange measured-leg overlay alpha from `0.40` to `0.28` (ISS-160,
  ISS-161, ISS-165).
- `Program/Unit1.dfm` and `Program/Unit1.pas`: enlarged `cardOpt` and `vleOpt`
  with `Stop: target RMSE (deg)` (default 0) and `Hyperextension stop (deg)`
  (default -5), added `chkNonNegK1` (default off) and `chkHyperStop` (default
  on), updated chart axis captions for `theta = theta_clin`, widened
  `PlotTorques` to `[-15, 130] deg` with a 200 N m GDI+ guard and auto-frame
  `[-35, 18] N m`, enriched `ResultText`, made `CLEAR` and `Load data` restore
  default starting parameters (clamping `rgTrial.ItemIndex` to 0 on 1-trial
  files), logged an orange warm-start warning on repeated `Identify`, kept top
  `btnStop` enabled during real time, added `chkLseAnimate` and `tmrLse`, and
  unified `START REAL-TIME` (`StartRealTime`, `RTBeginPass`, `tmrRTTimer`,
  `StopRealTime`, plus helpers `ClearLseCharts`, `PrepareLse`, `AddLseSamples`)
  so pressing it from any tab runs the 3D view, tabs 1 and 2 pendulum curves,
  and tab 3 (`tsLse`) sine-frequency LSE adaptation simultaneously in lockstep
  per pass while disabling `vleLse` and `rgLseForm` during the run, with
  standalone `Run LSE` keeping wall-clock `Ts` playback (ISS-160 to ISS-162,
  ISS-166, ISS-167). Verified with `checkdfm2.py` (0 errors, 0 case-insensitive
  duplicate identifiers).
- `Program/Resources/tex/sheet_equations.tex`, `sheet_equations.png`
  (`914 x 1420 px`), and embedded `Program/Unit2.dfm`: added clinical and
  vertical angle conversion notes, flush-right equation numbers `(1.1)` to
  `(2.9)`, canonical `M/C/G` form, hyperextension stop rule, and target RMSE
  criterion.
- Master report DOCX (patched in place from pre-round-2 backup, `3,906,622 B`,
  MD5 `0F8C9F4B5E414CAC796AFC9C56B76B18`, verified clean with Microsoft Word
  16.0 COM `OpenNoRepairDialog` exit code 0 and zero repair warning, 46 pages,
  49 tables, 25 inline shapes, 727 `OMath` objects):
  - Converted all 17 numbered equations into borderless three-column OMML tables
    (`964`, `7098`, `964` twips, centred OMML, flush-right numbers, `#FFF2A8`
    fills with white horizontal dividers on the 13 implemented equations,
    Equation 2.3 split onto 3 lines, leading `m:eqArr` `&` markers stripped,
    `w:tblLook w:val="0600"`).
  - Expanded Sections 1.2 and 2.2.2 with full exam-style Biomodelling
    derivations (ISS-163).
  - Added Sections 2.3.9 (hyperextension stop and `k1 >= 0`, Figure 2.13),
    2.3.10 (measured noise floor 0.12 to 0.14 deg, 74-row target RMSE Table 2.8,
    10-level noise sweep Table 2.9, Figure 2.14), and 2.3.11 (6-subject BW/BH
    grid Table 2.10, 10 parameter-subset and release-shift trials Table 2.11,
    Figure 2.15), updated Section 2.4 and Chapter III (3 paragraphs),
    regenerated all 20 code listings with exact line numbers, appended a
    `REVISION LOG` page (`Table R.1`), and installed the blank top-right cover
    attendance box (`Kehadiran` and `Online submission`, `word/header1.xml`,
    page 1 only, byte-identical to Assignment 4) via `add_attendance_box.py
    --item A5 --blank --strict-source` (ISS-164).
- Updated `Assignment 5_System Identification by Model Parameter Identification for Knee Joint/README.md`.

#### Pending

- Final Delphi 13 `Shift+F9` rebuild for the unified `START REAL-TIME` edit in
  `Unit1.pas` (zero `.dfm` changes since previous passing build), retake
  updated UI screenshots, and re-export `Report/*.pdf` from Microsoft Word
  (the blank cover attendance box is already present in `word/header1.xml` for
  handwritten `O` / `X` marking after print).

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

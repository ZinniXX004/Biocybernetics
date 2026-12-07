# Assignment 4 revision round 2 scripts

I keep the reproducible scripts of revision round 2 (ISS-150 to ISS-155) in this folder. The numerical unit `Program/MPCModel.pas` and the Delphi forms stay unchanged.

## Files

| File | Role |
| --- | --- |
| `trial_a4.dpr` | Free Pascal console driver compiled against `Program/MPCModel.pas`, writing 14 CSV datasets and `trial_summary.txt` into `Report/source/data/` |
| `figs_r2.py` | Plots the four 300-DPI round-2 figures (`fig2_r2_p1_tsweep.png`, `fig2_r2_p2_methods_plants.png`, `fig2_r2_p2_noise.png`, `fig2_r2_p3_poles_noise.png`) into `Report/source/fig/` |
| `fragments_a4_r2.py` | Builds the pandoc Markdown fragments for the complete code listings, exam-style derivations, full OMML matrices, CSV-backed trial tables, and the Revision Log table |
| `patch_a4_r2.py` | Patches the master Word report in place, converts all 29 numbered equations to borderless three-column tables (964, 7098, and 964 twips), preserves the default 8 pt code font, verifies every listing line against `MPCModel.pas` and `Unit1.pas`, and reorders OOXML elements to the schema |
| `make_zip_a4.py` | Builds and verifies the clean submission zip archive at the repository root containing `Program/`, `Data/`, and `README.md` without `Report/`, the problem sheet, build intermediates (`*.dcu`, `*.log`), or Delphi IDE state (`__history/`, `*.local`) |

## Reproduction

```powershell
# 1. Compile and run the trial driver (put Free Pascal binaries in a temporary folder)
fpc -O2 -Fu../../../Program -FU$env:TEMP\a4_fpc -FE$env:TEMP\a4_fpc trial_a4.dpr
& "$env:TEMP\a4_fpc\trial_a4.exe" ../../data

# 2. Generate the four round-2 figures
python3 figs_r2.py ../../data

# 3. Patch the backed-up Word master in place
python3 patch_a4_r2.py --all "<backup_master.docx>" "../../../5023231017_Jeremia Christ Immanuel Manalu_Assignment 4_MPC Experimental Steps.docx"

# 4. Build the clean program zip archive at the repository root
python3 make_zip_a4.py --backup-dir "../../../../Claude outputs/a4_r2_backup/root"
```

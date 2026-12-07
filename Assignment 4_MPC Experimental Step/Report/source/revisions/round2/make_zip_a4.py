"""Build the clean submission zip archive for Assignment 4 (PRD R-A4-1 / R-G7).

Per lecturer note (2026-12-06) and student choice (round 2):
  - Includes Program/ (sources, forms, resources, project files, verification
    unit + golden output, and built Win32/Debug/Project1.exe), Data/, and README.md
    under top-level folder "Assignment 4_MPC Experimental Step/".
  - Excludes Report/ (PDF and DOCX are submitted separately), the lecturer's
    problem sheet, build intermediates (*.dcu, *.o, *.ppu, *.log, actual.txt),
    Delphi IDE state (__history/, __recovery/, *.local, *.identcache, *.~*),
    and LaTeX build intermediates.

Usage:
  python3 make_zip_a4.py [--dry-run] [--program-only] [--out <zip>] [--backup-dir <dir>]
"""

from pathlib import Path
import argparse
import fnmatch
import hashlib
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
A4_DIR = HERE.parent.parent.parent.parent
REPO_ROOT = A4_DIR.parent
DEFAULT_OUT = REPO_ROOT / "5023231017_Jeremia Christ Immanuel Manalu_Assignment 4_MPC Experimental Step.zip"
TOP_PREFIX = "Assignment 4_MPC Experimental Step"

EXCLUDED_DIRS = {
    "__history",
    "__recovery",
    "__pycache__",
    ".git",
    ".claude",
    "_to_delete",
    "Report",
    "Claude outputs",
}

EXCLUDED_GLOBS = (
    "*.dcu",
    "*.o",
    "*.ppu",
    "*.a",
    "*.map",
    "*.drc",
    "*.rsm",
    "*.tds",
    "*.local",
    "*.identcache",
    "*.dsk",
    "*.stat",
    "*.tvsconfig",
    "*.~*",
    "*.log",
    "*.tmp",
    "~$*",
    "*.aux",
    "Thumbs.db",
    "desktop.ini",
    ".DS_Store",
    "actual.txt",
    "TestMPC",
    "TestMPC.exe",
)

REQUIRED_REL = (
    "Program/Project1.dpr",
    "Program/Project1.dproj",
    "Program/MPCModel.pas",
    "Program/Unit1.pas",
    "Program/Unit1.dfm",
    "Program/Unit2.pas",
    "Program/Unit2.dfm",
    "Program/FigureViewer.pas",
    "Program/FigureViewer.dfm",
    "Program/Resources/sheet_equations.png",
    "Program/Verification/TestMPC.dpr",
    "Program/Verification/TestMPC_output.txt",
    "Program/Win32/Debug/Project1.exe",
)


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def is_excluded(rel_posix: str, name: str) -> bool:
    parts = rel_posix.split("/")
    if any(p in EXCLUDED_DIRS for p in parts[:-1]):
        return True
    if name in EXCLUDED_DIRS:
        return True
    if rel_posix.startswith("Program/Resources/tex/") and name.lower().endswith(".pdf"):
        return True
    return any(fnmatch.fnmatch(name, pat) for pat in EXCLUDED_GLOBS)


def collect_files(a4_dir: Path, program_only: bool = False):
    roots = [a4_dir / "Program"]
    singles = []
    if not program_only:
        roots.append(a4_dir / "Data")
        singles.append(a4_dir / "README.md")

    collected = []
    for f in singles:
        if f.is_file():
            rel = f.relative_to(a4_dir).as_posix()
            collected.append((f, rel))
    for r in roots:
        if not r.is_dir():
            continue
        for p in sorted(r.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(a4_dir).as_posix()
            if is_excluded(rel, p.name):
                continue
            collected.append((p, rel))

    collected.sort(key=lambda item: item[1].lower())
    return collected


def verify_zip(zip_path: Path, expected_rels):
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise AssertionError(f"Corrupt zip member: {bad}")
        names = zf.namelist()
        rel_set = set()
        for n in names:
            if not n.startswith(TOP_PREFIX + "/"):
                raise AssertionError(f"Unexpected top-level path: {n}")
            rel = n[len(TOP_PREFIX) + 1:]
            if "/Report/" in n or rel.startswith("Report/"):
                raise AssertionError(f"Report leaked into zip: {n}")
            if rel.endswith((".dcu", ".local", ".identcache", ".log")) or "__history" in rel:
                raise AssertionError(f"Excluded intermediate leaked into zip: {n}")
            if "intro mpc" in rel.lower():
                raise AssertionError(f"Lecturer problem sheet leaked into zip: {n}")
            rel_set.add(rel)
        missing = [r for r in REQUIRED_REL if r not in rel_set]
        if missing:
            raise AssertionError(f"Missing required archive entries: {missing}")
        if rel_set != set(expected_rels):
            raise AssertionError("Archive entry set differs from collected list")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true", help="List files without writing the zip")
    ap.add_argument("--program-only", action="store_true", help="Include only Program/ (omit Data/ and README.md)")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output zip path")
    ap.add_argument("--backup-dir", type=Path, default=None, help="Backup existing zip here before overwriting")
    args = ap.parse_args()

    items = collect_files(A4_DIR, program_only=args.program_only)
    total_raw = sum(p.stat().st_size for p, _ in items)
    print(f"Collected {len(items)} files ({total_raw:,} bytes uncompressed):")
    for p, rel in items:
        print(f"  {p.stat().st_size:>10,}  {TOP_PREFIX}/{rel}")

    if args.dry_run:
        return

    out = args.out.resolve()
    if out.exists() and args.backup_dir is not None:
        args.backup_dir.mkdir(parents=True, exist_ok=True)
        bk = args.backup_dir / out.name
        if not bk.exists():
            shutil.copy2(out, bk)
            if md5_file(out) != md5_file(bk):
                sys.exit("Backup MD5 mismatch; aborting.")
            print(f"Backed up existing zip -> {bk} (MD5 {md5_file(bk)})")

    tmp = out.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p, rel in items:
            zf.write(p, f"{TOP_PREFIX}/{rel}")
    tmp.replace(out)

    verify_zip(out, [rel for _, rel in items])
    print(f"Verified OK: {out.name} | {len(items)} files | {out.stat().st_size:,} B | MD5 {md5_file(out)}")


if __name__ == "__main__":
    main()

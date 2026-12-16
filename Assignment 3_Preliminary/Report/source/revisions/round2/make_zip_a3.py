"""Build the clean round-2 submission zip for Assignment 3 (PRD R-G7).

Includes only:
  - Program/ (sources, forms, project files, Resources/, Verification/,
    and Win32/Debug/Project1.exe)
  - README.md

Excludes:
  - Report/ (DOCX and PDF are submitted separately)
  - Lecturer problem sheet (preliminary assignment week 11-2.docx/.pdf)
  - docs/
  - Build intermediates: *.dcu, *.local, *.identcache, *.log, *.o, *.ppu,
    *.stat, *.drc, *.tvsconfig, __history/, __recovery/
"""

from pathlib import Path
import hashlib
import zipfile

HERE = Path(__file__).resolve().parent
A3_DIR = HERE.parent.parent.parent.parent
REPO_ROOT = A3_DIR.parent
OUT_ZIP = REPO_ROOT / "5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Preliminary.zip"

EXCLUDED_DIRS = {"__history", "__recovery", "__pycache__"}
EXCLUDED_SUFFIXES = {
    ".dcu", ".local", ".identcache", ".log", ".o", ".ppu",
    ".stat", ".drc", ".tvsconfig", ".bak", ".tmp",
}


def should_include_program_file(rel: Path) -> bool:
    for part in rel.parts[:-1]:
        if part in EXCLUDED_DIRS:
            return False
    name = rel.name.lower()
    if name.endswith(".dproj.local"):
        return False
    if rel.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    # Inside Win32/Debug keep only the built Project1.exe
    parts_low = [p.lower() for p in rel.parts]
    if "win32" in parts_low or "win64" in parts_low:
        return name == "project1.exe"
    return True


def build_zip(out_path: Path = OUT_ZIP) -> None:
    entries = []
    prog_dir = A3_DIR / "Program"
    for p in sorted(prog_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(prog_dir)
        if should_include_program_file(rel):
            arc = Path("Assignment 3_Preliminary") / "Program" / rel
            entries.append((p, arc.as_posix()))

    data_dir = A3_DIR / "Data"
    if data_dir.is_dir():
        for p in sorted(data_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in {".txt", ".dat"}:
                rel = p.relative_to(data_dir)
                arc = Path("Assignment 3_Preliminary") / "Data" / rel
                entries.append((p, arc.as_posix()))

    readme = A3_DIR / "README.md"
    if not readme.exists():
        raise FileNotFoundError(readme)
    entries.append((readme, "Assignment 3_Preliminary/README.md"))

    tmp = out_path.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for src, arc in entries:
            zf.write(src, arc)

    # Verify archive integrity before atomic replace
    with zipfile.ZipFile(tmp, "r") as zchk:
        bad = zchk.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupt entry in zip: {bad}")
        names = zchk.namelist()
        for forbidden in ("Report/", "preliminary assignment", ".dcu", "__history", ".local"):
            hits = [n for n in names if forbidden.lower() in n.lower()]
            if hits:
                raise RuntimeError(f"Forbidden file leaked into zip: {hits}")

    tmp.replace(out_path)
    md5 = hashlib.md5(out_path.read_bytes()).hexdigest().upper()
    print(f"ZIP OK -> {out_path.name}")
    print(f"  Entries : {len(entries)}")
    print(f"  Size    : {out_path.stat().st_size:,} B")
    print(f"  MD5     : {md5}")
    for _, arc in entries:
        print(f"    {arc}")


if __name__ == "__main__":
    build_zip()

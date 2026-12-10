"""In-place Batch-2 (Kloter 2) addendum patcher for the Assignment 4 Word report (ISS-159).

Two-step CLI so pandoc can run standalone when needed:
  1. python patch_a4_r2c_kloter2.py --prep <fragments.md>
  2. pandoc <fragments.md> -f markdown-implicit_figures -o <fragments.docx> --reference-doc=<backup.docx>
  3. python patch_a4_r2c_kloter2.py --apply <backup.docx> <fragments.docx> <output.docx>

Operations strictly on the REVISION pages (keeping Chapters I-III, References,
word/header1.xml blank cover attendance box, and Section R.1 byte-identical):
1. Appends one tracking row (ISS-159, Batch-2 demo) to Table R.1.
2. Appends Section R.2 on a fresh page after Figure R.8:
   - R.2.1 Load Saved Parameters and Step Data (Load .dat file): prose, Figures R.9 & R.10
     (authentic Delphi 13 CE screenshots), and complete code listings of THoKalmanDat,
     ParseHoKalmanDat (MPCModel.pas), and TForm1.btnP2LoadClick (Unit1.pas) with exact
     post-edit line numbers.
   - R.2.2 Step-by-Step Pipeline from Data Acquisition to Model Comparison: worked
     6-step derivation/walkthrough plus Table R.3 (first 12 samples k = 0..11).
   - R.2.3 Hankel-Matrix Variations: Tables R.4a (clean) & R.4b (noisy 100-run MC),
     actual printed OMML matrices (H 2x2, 3x3, 4x4, 4x6 vs 6x4, 6x6, 8x8, 10x10),
     and Figure R.11 (fig2_r2_hankel_variations.png).
   - R.2.4 Consolidated Comparison Across All Other Trials (Problems 1 to 3):
     comparative prose and Table R.5 (explicit 11 pt Times New Roman).

Guarantees:
- Prefix SHA-256 strictly before REVISION heading is byte-identical.
- word/header1.xml stays untouched.
- Zero duplicate [Content_Types].xml Default or Override entries.
- Globally unique wp:docPr/@id and distinct pic:cNvPr/@id values.
- Zero em dashes (U+2014) and zero en dashes (U+2013) anywhere in document.xml.
- All 3 new code listing boxes verified line-for-line against live Program/*.pas.
"""

import copy
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

from lxml import etree
from PIL import Image

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

NS = {"w": W, "m": M, "wp": WP, "a": A, "pic": PIC, "r": R}
NSMAP_ATTRS = (
    f'xmlns:w="{W}" xmlns:m="{M}" xmlns:wp="{WP}" xmlns:a="{A}" '
    f'xmlns:pic="{PIC}" xmlns:r="{R}"'
)

HERE = Path(__file__).resolve().parent
SOURCE_DIR = HERE.parent.parent
A4_DIR = SOURCE_DIR.parent.parent
REPO_DIR = A4_DIR.parent
FIG_DIR = SOURCE_DIR / "fig"
PROG_DIR = A4_DIR / "Program"
HANKEL_JSON = REPO_DIR / "Claude outputs" / "a4_r2c_build" / "hankel_r2c.json"

TEXT_WIDTH = 9026
EMU_PER_INCH = 914400

P_ORDER = [
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
    "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
    "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
    "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
    "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
    "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
    "sectPr", "pPrChange",
]
TBL_ORDER = [
    "tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
    "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
    "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription",
]
TR_ORDER = [
    "cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter",
    "cantSplit", "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden",
]
TC_ORDER = [
    "cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd",
    "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark", "headers",
]
D_ORDER = ["begChr", "sepChr", "endChr", "grow", "shp", "ctrlPr"]
MR_ORDER = ["lit", "nor", "scr", "sty", "brk", "aln"]
MC_ORDER = ["count", "mcJc"]
M_ORDER = ["baseJc", "plcHide", "rSpRule", "cGpRule", "rSp", "cSp", "cGp", "mcs", "ctrlPr"]


def q(tag):
    p, t = tag.split(":")
    return f"{{{NS[p]}}}{t}"


def wtext(el):
    return "".join(t.text or "" for t in el.iter(q("w:t")))


def alltext(el):
    return "".join(el.itertext())


def esc(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def xml_el(s):
    return etree.fromstring(s.encode("utf-8"))


def fail(msg):
    print("ERROR:", msg, file=sys.stderr)
    sys.exit(1)


def reorder(parent, order, ns):
    kids = list(parent)

    def key(e):
        qn = etree.QName(e)
        return order.index(qn.localname) if (qn.namespace == ns and qn.localname in order) else len(order)

    ordered = sorted(kids, key=key)
    if ordered != kids:
        for k in kids:
            parent.remove(k)
        for k in ordered:
            parent.append(k)


def schema_fix_subtree(node):
    for e in node.iter(q("w:pPr")):
        reorder(e, P_ORDER, W)
    for e in node.iter(q("w:tblPr")):
        reorder(e, TBL_ORDER, W)
    for e in node.iter(q("w:trPr")):
        reorder(e, TR_ORDER, W)
    for e in node.iter(q("w:tcPr")):
        reorder(e, TC_ORDER, W)
    for e in node.iter(q("m:dPr")):
        reorder(e, D_ORDER, M)
        d = e.getparent()
        if len(d.findall(q("m:e"))) <= 1:
            for sep in e.findall(q("m:sepChr")):
                if sep.get(q("m:val"), "") == "":
                    e.remove(sep)
    for e in node.iter(q("m:rPr")):
        if e.find(q("m:nor")) is not None:
            for sty in e.findall(q("m:sty")):
                e.remove(sty)
        reorder(e, MR_ORDER, M)
    for e in node.iter(q("m:mcPr")):
        reorder(e, MC_ORDER, M)
    for e in node.iter(q("m:mPr")):
        reorder(e, M_ORDER, M)


# --------------------------------------------------------------- formatting
def fmt_num_tex(v, sig=6, fixed_dec=None):
    """Format float for LaTeX bmatrix cleanly without overflowing column width."""
    v = float(v)
    if abs(v) == 0.0:
        return "0"
    if fixed_dec is not None:
        return f"{v:.{fixed_dec}f}"
    av = abs(v)
    if av >= 1e5 or av < 1e-3:
        s = f"{v:.{sig - 1}e}"
        m, e = s.split("e")
        m = m.rstrip("0").rstrip(".")
        return rf"{m}\times 10^{{{int(e)}}}"
    s = f"{v:.{sig}g}"
    if "e" in s:
        m, e = s.split("e")
        m = m.rstrip("0").rstrip(".")
        return rf"{m}\times 10^{{{int(e)}}}"
    return s


def fmt_tbl(v, sig=5):
    """Format float cleanly for 11 pt report table cells."""
    v = float(v)
    if v == 0.0:
        return "0"
    av = abs(v)
    if av >= 1e5 or av < 1e-3:
        s = f"{v:.{sig - 1}e}"
        m, e = s.split("e")
        m = m.rstrip("0").rstrip(".")
        return f"{m}E{int(e)}"
    s = f"{v:.{sig}g}"
    if "e" in s:
        m, e = s.split("e")
        m = m.rstrip("0").rstrip(".")
        return f"{m}E{int(e)}"
    return s


def tex_matrix(mat, sig=6, fixed_dec=None):
    rows = []
    for row in mat:
        rows.append(" & ".join(fmt_num_tex(x, sig=sig, fixed_dec=fixed_dec) for x in row))
    return r"\begin{bmatrix} " + r" \\ ".join(rows) + r" \end{bmatrix}"


def line_range_block(unit, start_line, end_line):
    lines = (PROG_DIR / unit).read_text(encoding="utf-8").splitlines()
    out = [f"{ln:4d}  {lines[ln - 1]}" for ln in range(start_line, end_line + 1)]
    return "```pascal\n" + "\n".join(out) + "\n```"


def get_hankel(data, k, l):
    for item in data["hankel_clean"]:
        if item["k"] == k and item["l"] == l:
            return item
    raise KeyError(f"Hankel {k}x{l} not found in hankel_r2c.json")


def simulate_step_model(A_mat, B_mat, C_mat, D_mat, n_samples):
    """Exact 64-bit IEEE double step simulation matching MPCModel.Simulate."""
    n = len(A_mat)
    x = [0.0] * n
    d0 = float(D_mat[0][0])
    out = []
    for _ in range(n_samples):
        y = sum(float(C_mat[0][j]) * x[j] for j in range(n)) + d0
        out.append(y)
        xn = [
            sum(float(A_mat[i][j]) * x[j] for j in range(n)) + float(B_mat[i][0])
            for i in range(n)
        ]
        x = xn
    return out


# --------------------------------------------------------------- prep markdown
def build_fragments_md():
    data = json.loads(HANKEL_JSON.read_text(encoding="utf-8"))
    h22 = get_hankel(data, 2, 2)
    h33 = get_hankel(data, 3, 3)
    h44 = get_hankel(data, 4, 4)
    h46 = get_hankel(data, 4, 6)
    h64 = get_hankel(data, 6, 4)
    h66 = get_hankel(data, 6, 6)
    h88 = get_hankel(data, 8, 8)
    h10 = get_hankel(data, 10, 10)

    frags = {}

    # --- R.2.1 Prose: Load .dat file ---
    frags["P_R21_1"] = (
        "Following the Batch-2 demonstration feedback on 10 December 2026, I added a dedicated "
        "parameter and data reload workflow (`Load .dat file`) to the Problem 2 tab of the "
        "Delphi 13 Florence CE application (`Assignment 4_MPC Experimental Step/Program/`). "
        "Previously, the user could only export the Ho-Kalman process log and step-response table "
        "via `Save .dat file`, so re-evaluating a saved experiment required regenerating synthetic "
        "step data manually. In `Unit1.dfm`, I placed a new gradient button `btnP2Load` "
        "(`Load .dat file`, `Left = 160`, `Top = 72`, `Width = 140`, `Height = 30`) directly beside "
        "`btnP2Save` (`Save .dat file`) inside `cardP2Run`, moved `btnP2ToObserver` "
        "(`Use in Problem 3`) to a full-width third row (`Width = 288`, `cardP2Run.Height = 146`), "
        "and added `OpenDialogDAT: TOpenDialog` at design time. Structural DFM checks verified "
        "100 objects matching 100 published fields, zero overlapping controls, and zero TabOrder "
        "collisions."
    )
    frags["P_R21_2"] = (
        "To keep numerical parsing independent of the VCL interface, I added `THoKalmanDat` "
        "(lines 83 to 97) and `ParseHoKalmanDat` (lines 1518 to 1737) to `MPCModel.pas`. The "
        "parser strips any UTF-8 BOM on line 1, extracts plant coefficients ($a_1, a_0, b_0$), "
        "sampling interval $T$ and method (`lecture bilinear`, `standard bilinear`, or "
        "`zero-order hold`), Hankel dimensions $k \\times l$, tolerance `tol`, and saved order "
        "$n$ from the `#` header written by `HoKalmanText`, and validates $S(0),\\dots,S(N-1)$ "
        "for consecutive zero-based indices, finite values, $N \\ge 4$, and $k + l + 1 \\le N$. "
        "Plain two-column `k S(k)` files without a `#` header are also supported using active "
        "GUI controls. `TForm1.btnP2LoadClick` (`Unit1.pas`, lines 1782 to 1952) restores the "
        "input cards, runs `HoKalman` (falling back to the saved order when auto-order differs), "
        "refreshes all three Problem 2 charts and the process log with analytic eigenvalues, "
        "updates `FP2Result` for `Use in Problem 3`, and logs one summary line."
    )
    frags["P_R21_3"] = (
        "Round-trip accuracy was verified in Free Pascal 3.2.2 (`TestMPC.dpr` `CaseC10`, 7 new "
        "checks, 49/49 passing) and in the rebuilt Delphi 13 CE executable (`Project1.exe`, "
        "2026-12-10). Reloading committed `Data/hokalman_process_data.dat` matches the original "
        "step data to $3.77\\times 10^{-15}$, recovers $(A, B, C)$ within $2.25\\times 10^{-15}$, "
        "and fits the step curve to $2.50\\times 10^{-13}$ (Figure R.9). A live `Save .dat file` "
        "-> `CLEAR` -> reset to $4\\times 4$ -> `Load .dat file` round-trip on $H_{10\\times 10}$ "
        "restores $10\\times 10$, all 10 singular values, balanced $A$, and fit error "
        "$6.13\\times 10^{-14}$ (Figure R.10). Adding `THoKalmanDat` shifts later `MPCModel.pas` "
        "lines by $+18$ and `Unit1.pas` lines by $+3$ relative to untouched Chapter II listings; "
        "the three new routines are printed in full below with exact post-edit line numbers."
    )

    # --- R.2.1 Code listings ---
    frags["CODE_THOKALMAN"] = line_range_block("MPCModel.pas", 83, 97)
    frags["CODE_PARSEDAT"] = line_range_block("MPCModel.pas", 1518, 1737)
    frags["CODE_BTNP2LOAD"] = line_range_block("Unit1.pas", 1782, 1952)

    # --- R.2.2 Step-by-Step Pipeline ---
    frags["P_R22_INTRO"] = (
        "To make the full numerical workflow transparent during demonstration, the six steps below "
        "trace every calculation from raw step-response acquisition (or `.dat` reload) through "
        "Markov differencing, Hankel assembly, one-sided Jacobi SVD, balanced realisation, and "
        "quantitative model comparison on the baseline Problem 2 plant "
        "($\\ddot{x} + 0.5\\dot{x} + x = u$, $T = 0.1\\ \\mathrm{s}$, lecture bilinear, $N = 40$)."
    )
    frags["P_R22_S1"] = (
        "Step 1 (Data Acquisition and `.dat` Save or Load): Discretising the continuous companion "
        "state-space model $A_c = [0, 1; -1, -0.5]$, $B_c = [0; 1]$, $C_c = [1, 0]$, $D_c = [0]$ "
        "at $T = 0.1\\ \\mathrm{s}$ via Equation 1.4 and Equation 1.5 gives the reference discrete "
        "plant $(A_d, B_d, C_d, D_d)$ with eigenvalues $z_{1,2} = 0.97080292 \\pm 0.09423317j$ "
        "($|z| = 0.97536567$) and steady-state gain $1 / (1 - T/2) = 20/19 = 1.05263158$. "
        "Applying a unit step $u(k) = 1$ for $k = 0,\\dots,39$ yields the measured sequence "
        "$S(k)$, which may be saved to disk via `Save .dat file` and later restored "
        "byte-accurately via `Load .dat file`."
    )
    frags["M_R22_S1"] = (
        r"A_d = " + tex_matrix(data["baseline"]["Ad"], sig=9) + r",\quad "
        r"B_d = " + tex_matrix(data["baseline"]["Bd"], sig=9) + r",\quad "
        r"C_d = \begin{bmatrix} 1 & 0 \end{bmatrix}"
    )
    frags["P_R22_S2"] = (
        "Step 2 (Markov Parameters from Step Data): Because a discrete unit impulse is the first "
        "backward difference of a unit step, `MarkovFromStep` recovers the impulse-response "
        "sequence $g(k)$ directly from $S(k)$ without knowing $(A_d, B_d, C_d)$:"
    )
    frags["M_R22_S2"] = (
        r"g(0) = S(0) = D,\qquad g(k) = S(k) - S(k-1) = C A^{k-1} B \quad (k = 1, 2, \dots, N-1)"
    )
    frags["P_R22_S3"] = (
        "Step 3 (Hankel and Shifted Hankel Matrix Assembly): Choosing block dimensions $k$ rows "
        "and $l$ columns subject to $k + l + 1 \\le N$, `Hankel` places $g(1),\\dots,g(k+l-1)$ "
        "along the constant anti-diagonals of $H_{k,l}$ and shifts every index forward by one "
        "sample to form $H_{k,l}^{\\uparrow}$:"
    )
    frags["M_R22_S3"] = (
        r"\left(H_{k,l}\right)_{i,j} = g(i + j - 1) = C A^{i+j-2} B,\qquad "
        r"\left(H_{k,l}^{\uparrow}\right)_{i,j} = g(i + j) = C A^{i+j-1} B"
    )
    frags["P_R22_S4"] = (
        "Step 4 (One-Sided Jacobi SVD and Order Detection): `SVDJacobi` computes the thin singular "
        "value decomposition $H_{k,l} = U\\Sigma V^T$ (transposing $H_{k,l}$ internally whenever "
        "$k < l$ so the column rotations always act on the shorter dimension). In each sweep, "
        "every column pair $(p, q)$ is orthogonalised by a Jacobi plane rotation until "
        "$|\\gamma| \\le 10^{-14}\\sqrt{\\alpha\\beta}$, after which singular values are sorted "
        "descending. In automatic mode (`order = 0`), the minimal order $n$ is the count of "
        "singular values satisfying $\\sigma_i > \\mathrm{tol}\\cdot\\sigma_1$ (default "
        "$\\mathrm{tol} = 10^{-8}$). On baseline $H_{4\\times 4}$, convergence requires 6 sweeps "
        "and yields $\\sigma_1 = 0.137898$, $\\sigma_2 = 0.0132215$, "
        "$\\sigma_3 = 1.45\\times 10^{-17}$, and $\\sigma_4 = 3.88\\times 10^{-19}$, giving a "
        "15-decade gap and unambiguous order $n = 2$."
    )
    frags["P_R22_S5"] = (
        "Step 5 (Balanced Observability/Controllability Split and State-Space Extraction): "
        "Truncating $(U, \\Sigma, V)$ to the leading $n$ modes $(U_1, \\Sigma_1, V_1)$, "
        "`HoKalman` forms the balanced observability matrix $O_k$ and controllability matrix "
        "$C_l$ and extracts $(A, B, C, D)$ via the shift property $H_{k,l}^{\\uparrow} = O_k A C_l$:"
    )
    frags["M_R22_S5"] = (
        r"O_k = U_1 \Sigma_1^{1/2},\quad C_l = \Sigma_1^{1/2} V_1^T,\quad "
        r"A = \Sigma_1^{-1/2} U_1^T H_{k,l}^{\uparrow} V_1 \Sigma_1^{-1/2},\quad "
        r"B = C_l(:,1),\quad C = O_k(1,:),\quad D = g(0)"
    )
    frags["P_R22_S6"] = (
        "Step 6 (Eigenvalue, DC-Gain, and Step-Response Comparison): Because $(A, B, C, D)$ is "
        "defined only up to an invertible similarity transform $T$, direct entrywise comparison "
        "against $(A_d, B_d, C_d)$ is coordinate-dependent. Instead, the program verifies three "
        "coordinate-invariant metrics: (i) the eigenvalues of $A$ against $\\mathrm{eig}(A_d)$ "
        "($0$ error to 15 digits on $H_{4\\times 4}$), (ii) the steady-state gain "
        "$C(I - A)^{-1}B + D = 1.05263157894738$ against $20/19$, and (iii) the reconstructed unit "
        "step response $\\hat{S}(k)$ against the measured $S(k)$ across all $N = 40$ samples "
        "($\\max|\\hat{S}(k) - S(k)| = 1.60\\times 10^{-14}$). Table R.3 lists the first 12 "
        "samples ($k = 0$ to $11$) of the baseline calculation step by step."
    )

    # --- R.2.3 Hankel-Matrix Variations ---
    frags["P_R23_INTRO"] = (
        "To evaluate how Hankel matrix size and shape influence both noiseless realisation and "
        "noisy identification, I tested eight configurations spanning minimal square ($2\\times 2$, "
        "$3\\times 3$), baseline square ($4\\times 4$), rectangular transpose pairs ($4\\times 6$ "
        "and $6\\times 4$), and extended square windows ($6\\times 6$, $8\\times 8$, $10\\times 10$) "
        "on the same 40-sample baseline step sequence ($T = 0.1\\ \\mathrm{s}$, lecture bilinear). "
        "Table R.4a summarises the noiseless results, while Table R.4b reports a 100-run Monte "
        "Carlo noise sweep with additive Gaussian measurement noise $\\sigma_n = 10^{-3}$ on $S(k)$ "
        "and forced order $n = 2$. Every matrix and metric below was computed directly by "
        "`MPCModel.HoKalman` via Free Pascal (`extract_r2c_hankel.dpr`)."
    )

    frags["P_R23_MAT_INTRO"] = (
        "The actual Hankel matrices, shifted Hankel matrices, and realised state-space matrices "
        "$(A, B, C)$ printed below demonstrate three structural properties. First, for every square "
        "Hankel size ($2\\times 2$, $3\\times 3$, $4\\times 4$, $6\\times 6$, $8\\times 8$, and "
        "$10\\times 10$), symmetry $H = H^T$ forces the balanced realisation to satisfy "
        "$A_{21} = -A_{12}$, $B = [c_1, -c_2]^T$, $C = [c_1, c_2]$, and invariant trace "
        "$A_{11} + A_{22} = 1.94160583941606$. As $(k, l)$ increases from $2\\times 2$ to "
        "$10\\times 10$, the coordinates approach a balanced real-normal form "
        "($A_{11}: 1.5141 \\to 1.0369$, $A_{22}: 0.4275 \\to 0.9047$, "
        "$|A_{12}|: 0.5514 \\to 0.1151$), while the eigenvalues remain invariant to "
        "$1.85\\times 10^{-15}$ and $D = [0]$ throughout."
    )

    # Actual printed OMML matrices for each Hankel variation
    frags["L_H22"] = "Case 1: Minimal Square Hankel $H_{2\\times 2}$ (3 Jacobi sweeps, $\\sigma = [0.0326348,\\; 0.00312987]$):"
    frags["M_H22_H"] = (
        r"H_{2\times 2} = " + tex_matrix(h22["H"], sig=8) + r",\quad "
        r"H_{2\times 2}^{\uparrow} = " + tex_matrix(h22["HUp"], sig=8)
    )
    frags["M_H22_ABC"] = (
        r"A_{2\times 2} = " + tex_matrix(h22["A"], sig=6) + r",\;\; "
        r"B_{2\times 2} = " + tex_matrix(h22["B"], sig=6) + r",\;\; "
        r"C_{2\times 2} = " + tex_matrix(h22["C"], sig=6)
    )

    frags["L_H33"] = "Case 2: Square Hankel $H_{3\\times 3}$ (5 Jacobi sweeps, $\\sigma = [0.0778417,\\; 0.00744649,\\; 1.15\\times 10^{-18}]$):"
    frags["M_H33_H"] = (
        r"H_{3\times 3} = " + tex_matrix(h33["H"], sig=6) + r",\quad "
        r"H_{3\times 3}^{\uparrow} = " + tex_matrix(h33["HUp"], sig=6)
    )
    frags["M_H33_ABC"] = (
        r"A_{3\times 3} = " + tex_matrix(h33["A"], sig=6) + r",\;\; "
        r"B_{3\times 3} = " + tex_matrix(h33["B"], sig=6) + r",\;\; "
        r"C_{3\times 3} = " + tex_matrix(h33["C"], sig=6)
    )

    frags["L_H44"] = "Case 3: Baseline Square Hankel $H_{4\\times 4}$ (6 Jacobi sweeps, $\\sigma = [0.137898,\\; 0.0132215,\\; 1.45\\times 10^{-17},\\; 3.88\\times 10^{-19}]$):"
    frags["M_H44_H"] = r"H_{4\times 4} = " + tex_matrix(h44["H"], sig=7)
    frags["M_H44_HUP"] = r"H_{4\times 4}^{\uparrow} = " + tex_matrix(h44["HUp"], sig=7)
    frags["M_H44_OC"] = (
        r"O_4 = " + tex_matrix(h44["Obs"], sig=6) + r",\quad "
        r"C_4 = " + tex_matrix(h44["Ctr"], sig=6)
    )
    frags["M_H44_ABC"] = (
        r"A_{4\times 4} = " + tex_matrix(h44["A"], sig=6) + r",\;\; "
        r"B_{4\times 4} = " + tex_matrix(h44["B"], sig=6) + r",\;\; "
        r"C_{4\times 4} = " + tex_matrix(h44["C"], sig=6)
    )

    frags["L_H46"] = (
        "Case 4: Rectangular Transpose Pair $H_{4\\times 6}$ and $H_{6\\times 4} = H_{4\\times 6}^T$ "
        "(6 Jacobi sweeps each; identical $\\sigma = [0.205606,\\; 0.0191063,\\; 2.98\\times 10^{-17},\\; 6.36\\times 10^{-18}]$; "
        "exact duality $A_{6\\times 4} = A_{4\\times 6}^T$ and swapped $|B| \\leftrightarrow |C|$):"
    )
    frags["M_H46_H"] = r"H_{4\times 6} = " + tex_matrix(h46["H"], sig=6)
    frags["M_H46_ABC"] = (
        r"A_{4\times 6} = " + tex_matrix(h46["A"], sig=6) + r",\;\; "
        r"B_{4\times 6} = " + tex_matrix(h46["B"], sig=6) + r",\;\; "
        r"C_{4\times 6} = " + tex_matrix(h46["C"], sig=6)
    )
    frags["M_H64_ABC"] = (
        r"A_{6\times 4} = " + tex_matrix(h64["A"], sig=6) + r",\;\; "
        r"B_{6\times 4} = " + tex_matrix(h64["B"], sig=6) + r",\;\; "
        r"C_{6\times 4} = " + tex_matrix(h64["C"], sig=6)
    )

    frags["L_H66"] = "Case 5: Extended Square Hankel $H_{6\\times 6}$ (8 Jacobi sweeps, $\\sigma_1 = 0.289292$, $\\sigma_2 = 0.0292583$, $\\sigma_3 = 5.01\\times 10^{-17}$):"
    frags["M_H66_H"] = r"H_{6\times 6} = " + tex_matrix(h66["H"], sig=5)
    frags["M_H66_ABC"] = (
        r"A_{6\times 6} = " + tex_matrix(h66["A"], sig=6) + r",\;\; "
        r"B_{6\times 6} = " + tex_matrix(h66["B"], sig=6) + r",\;\; "
        r"C_{6\times 6} = " + tex_matrix(h66["C"], sig=6)
    )

    frags["L_H88_H10"] = (
        "Case 6: Large Square Hankel Windows $H_{8\\times 8}$ (9 sweeps, $\\sigma_1 = 0.460501$, "
        "$\\sigma_2 = 0.0515377$) and $H_{10\\times 10}$ (9 sweeps, $\\sigma_1 = 0.628270$, "
        "$\\sigma_2 = 0.0805460$; $H_{10\\times 10}$ printed to 4 decimals below, and full "
        "15-digit entries are exported by `Save .dat file`):"
    )
    frags["M_H10_H"] = r"H_{10\times 10} = " + tex_matrix(h10["H"], fixed_dec=4)
    frags["M_H88_ABC"] = (
        r"A_{8\times 8} = " + tex_matrix(h88["A"], sig=6) + r",\;\; "
        r"B_{8\times 8} = " + tex_matrix(h88["B"], sig=6) + r",\;\; "
        r"C_{8\times 8} = " + tex_matrix(h88["C"], sig=6)
    )
    frags["M_H10_ABC"] = (
        r"A_{10\times 10} = " + tex_matrix(h10["A"], sig=6) + r",\;\; "
        r"B_{10\times 10} = " + tex_matrix(h10["B"], sig=6) + r",\;\; "
        r"C_{10\times 10} = " + tex_matrix(h10["C"], sig=6)
    )

    frags["P_R23_DISC"] = (
        "Under clean data, all eight Hankel configurations yield machine-precision equivalence "
        "(maximum pole error $1.85\\times 10^{-15}$ and maximum step error $6.84\\times 10^{-14}$). "
        "Under realistic additive step noise ($\\sigma_n = 10^{-3}$, 100 Monte Carlo trials, "
        "Table R.4b and Figure R.11c), however, the choice of Hankel dimension is critical. "
        "First-differencing $g(k) = S(k) - S(k-1)$ amplifies white noise by $\\sqrt{2}$ and creates "
        "a singular-value floor proportional to $\\sqrt{k}$, whereas the true signal energy grows "
        "linearly with window length. Consequently, minimal $H_{2\\times 2}$ has zero noise "
        "averaging and diverges catastrophically (mean RMSE $1.28\\times 10^{70}$, mean pole "
        "error $3.12$), and baseline $H_{4\\times 4}$ still suffers a mean pole error of $0.188$ "
        "and mean RMSE of $2.534$. Enlarging the window to $H_{10\\times 10}$ increases the "
        "signal-to-noise singular-value gap $\\sigma_2/\\sigma_3$ from $4.74$ to $10.79$, "
        "cutting the mean eigenvalue error by **40.7x** (from $0.1877$ to $0.00461$) and cutting "
        "the mean clean-step RMSE by **109x** (from $2.534$ to $0.0232$), while rectangular pairs "
        "$H_{4\\times 6}$ and $H_{6\\times 4}$ deliver identical noise statistics ($0.0940$ mean "
        "pole error, $0.671$ RMSE) because $H_{6\\times 4} = H_{4\\times 6}^T$ preserves every "
        "singular value and subspace angle."
    )

    # --- R.2.4 Consolidated Comparison Across All Other Trials ---
    frags["P_R24_INTRO"] = (
        "To provide a single compact reference alongside the new Hankel-matrix sweep above, "
        "Table R.5 consolidates all remaining experimental trials executed across Problems 1, 2, "
        "and 3 in Chapter II (Tables 2.2 to 2.13 and Figures 2.3 to 2.11). Across all "
        "three stages, three practical engineering conclusions emerge consistently: (1) the "
        "lecture bilinear factor $1/(1 - T/2)$ introduces an $O(T)$ amplitude bias ($+0.05\\%$ at "
        "$1\\ \\mathrm{ms}$, $+5.26\\%$ at $0.1\\ \\mathrm{s}$, $+11.1\\%$ at $0.2\\ \\mathrm{s}$) "
        "whereas standard Tustin is $O(T^2)$ and ZOH is exact on sample instants; (2) Ho-Kalman "
        "recovers arbitrary minimal order $n$ exactly on noiseless data (verified up to order 3) "
        "but requires forced truncation and an oversized Hankel window under measurement noise; "
        "and (3) Luenberger observer pole placement obeys a strict Pareto trade-off between "
        "convergence speed (50 down to 2 samples) and steady-state sensor-noise amplification "
        "($2.52\\times$ up to $25.21\\times$ for deadbeat poles, or $90.92\\times$ for negative "
        "oscillatory poles), while remaining invariant to the known control input $u(k)$."
    )

    # Assemble single pandoc Markdown file with @@K:key@@ markers
    parts = []
    for k, v in frags.items():
        if "\u2014" in v or "\u2013" in v:
            fail(f"Forbidden em/en dash in fragment {k}")
        parts.append(f"@@K:{k}@@\n\n")
        if k.startswith("M_"):
            parts.append(f"$$\n{v}\n$$\n\n")
        else:
            parts.append(f"{v}\n\n")
    return "".join(parts)


# --------------------------------------------------------------- OOXML helpers
def make_run_xml(text, sz_halfpt=22, bold=False, italic=False, font="Times New Roman", color="000000"):
    b_tag = "<w:b/><w:bCs/>" if bold else ""
    i_tag = "<w:i/><w:iCs/>" if italic else ""
    return (
        f'<w:r><w:rPr>'
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:cs="{font}"/>'
        f'{b_tag}{i_tag}'
        f'<w:color w:val="{color}"/>'
        f'<w:sz w:val="{sz_halfpt}"/><w:szCs w:val="{sz_halfpt}"/>'
        f'</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>'
    )


def make_heading_r(level, text, page_break=False):
    sz = 26 if level == 2 else 24
    pb = "<w:pageBreakBefore/>" if page_break else ""
    sb = "0" if page_break else "140"
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="Heading{level}"/>'
        f'<w:keepNext/>{pb}'
        f'<w:spacing w:before="{sb}" w:after="100" w:line="240" w:lineRule="auto"/>'
        f'</w:pPr>{make_run_xml(text, sz_halfpt=sz, bold=True)}</w:p>'
    )


def make_prose(frag_p, indent=True, keep_next=False, space_after=80):
    p = etree.Element(q("w:p"))
    kn = "<w:keepNext/>" if keep_next else ""
    ind = '<w:ind w:firstLine="567"/>' if indent else ""
    p.append(xml_el(
        f'<w:pPr {NSMAP_ATTRS}><w:pStyle w:val="FirstParagraph"/>{kn}'
        f'<w:spacing w:before="0" w:after="{space_after}" w:line="276" w:lineRule="auto"/>'
        f'{ind}<w:jc w:val="both"/></w:pPr>'
    ))
    for ch in frag_p:
        if ch.tag != q("w:pPr"):
            p.append(copy.deepcopy(ch))
    return p


def make_display_math(frag_p, compact_sz=None):
    p = etree.Element(q("w:p"))
    p.append(xml_el(
        f'<w:pPr {NSMAP_ATTRS}><w:pStyle w:val="BodyText6"/>'
        f'<w:spacing w:before="35" w:after="55" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/></w:pPr>'
    ))
    omp = frag_p.find(q("m:oMathPara"))
    if omp is None:
        om = frag_p.find(q("m:oMath"))
        if om is None:
            fail(f"Expected OMML inside math fragment: {alltext(frag_p)[:80]!r}")
        omp = etree.Element(q("m:oMathPara"))
        omp.append(copy.deepcopy(om))
    else:
        omp = copy.deepcopy(omp)
    if compact_sz is not None:
        val = str(compact_sz)
        for mr in omp.iter(q("m:r")):
            wrpr = mr.find(q("w:rPr"))
            if wrpr is None:
                wrpr = etree.Element(q("w:rPr"))
                mrpr = mr.find(q("m:rPr"))
                if mrpr is not None:
                    mrpr.addnext(wrpr)
                else:
                    mr.insert(0, wrpr)
            for tag in ("w:sz", "w:szCs"):
                el = wrpr.find(q(tag))
                if el is None:
                    el = etree.SubElement(wrpr, q(tag))
                el.set(q("w:val"), val)
    p.append(omp)
    return p


def make_code_box(frag_el):
    if frag_el.tag == q("w:p"):
        src_p = copy.deepcopy(frag_el)
    else:
        src_p = copy.deepcopy(frag_el.find(".//" + q("w:p")))
    ppr = src_p.find(q("w:pPr"))
    if ppr is not None:
        src_p.remove(ppr)
    src_p.insert(0, xml_el(
        f'<w:pPr {NSMAP_ATTRS}><w:pStyle w:val="SourceCode"/><w:ind w:left="0" w:right="0"/></w:pPr>'
    ))
    tbl = xml_el(
        f'<w:tbl {NSMAP_ATTRS}>'
        '<w:tblPr>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="8C8C8C"/>'
        '</w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar>'
        '<w:top w:w="57" w:type="dxa"/><w:left w:w="85" w:type="dxa"/>'
        '<w:bottom w:w="57" w:type="dxa"/><w:right w:w="85" w:type="dxa"/>'
        '</w:tblCellMar>'
        '<w:tblLook w:val="0600" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
        '</w:tblPr>'
        f'<w:tblGrid><w:gridCol w:w="{TEXT_WIDTH}"/></w:tblGrid>'
        '<w:tr><w:trPr><w:jc w:val="center"/></w:trPr>'
        f'<w:tc><w:tcPr><w:tcW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        '<w:shd w:val="clear" w:color="auto" w:fill="F4F4F4"/></w:tcPr>'
        '</w:tc></w:tr></w:tbl>'
    )
    tbl.find(".//" + q("w:tc")).append(src_p)
    return tbl


def make_caption(label, body_text, keep_next=False, space_before=55, space_after=75):
    kn = "<w:keepNext/>" if keep_next else ""
    runs = (
        make_run_xml(label + " ", sz_halfpt=20, bold=True, italic=True)
        + make_run_xml(body_text, sz_halfpt=20, bold=False, italic=True)
    )
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="CaptionText"/>{kn}'
        f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/></w:pPr>{runs}</w:p>'
    )


def make_spacer(before=0, after=60):
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:pStyle w:val="BodyText6"/>'
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="140" w:lineRule="auto"/>'
        f'</w:pPr></w:p>'
    )


def make_page_break():
    return xml_el(
        f'<w:p {NSMAP_ATTRS}><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/></w:pPr>'
        f'<w:r><w:br w:type="page"/></w:r></w:p>'
    )


def make_image_para(rid, docpr_id, pic_id, img_path, descr, max_w_in=6.24, max_h_in=3.40, border=True):
    with Image.open(img_path) as im:
        pw, ph = im.size
    aspect = ph / float(pw)
    w_in = max_w_in
    h_in = w_in * aspect
    if h_in > max_h_in:
        h_in = max_h_in
        w_in = h_in / aspect
    cx = int(round(w_in * EMU_PER_INCH))
    cy = int(round(h_in * EMU_PER_INCH))
    ln_xml = '<a:ln w="9525"><a:solidFill><a:srgbClr val="8C96A0"/></a:solidFill></a:ln>' if border else ""
    return xml_el(
        f'<w:p {NSMAP_ATTRS}>'
        f'<w:pPr><w:pStyle w:val="BodyText6"/><w:keepNext/>'
        f'<w:spacing w:before="50" w:after="30" w:line="240" w:lineRule="auto"/>'
        f'<w:jc w:val="center"/></w:pPr>'
        f'<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{docpr_id}" name="Picture {docpr_id}" descr="{esc(descr)}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="{PIC}">'
        f'<pic:pic>'
        f'<pic:nvPicPr>'
        f'<pic:cNvPr id="{pic_id}" name="{esc(os.path.basename(img_path))}"/>'
        f'<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill>'
        f'<pic:spPr bwMode="auto">'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:noFill/>{ln_xml}'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData></a:graphic>'
        f'</wp:inline></w:drawing></w:r></w:p>'
    )


def make_table_11pt(headers, rows, widths, aligns, sz_halfpt=22, pad_lr=55):
    """Explicit 11 pt Times New Roman table matching Table R.2 (#BDD7EE header)."""
    if sum(widths) != TEXT_WIDTH:
        fail(f"Table widths sum to {sum(widths)}, expected {TEXT_WIDTH}")
    grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    cnf_hdr = (
        '<w:cnfStyle w:val="100000000000" w:firstRow="1" w:lastRow="0" '
        'w:firstColumn="0" w:lastColumn="0" w:oddVBand="0" w:evenVBand="0" '
        'w:oddHBand="0" w:evenHBand="0" w:firstRowFirstColumn="0" '
        'w:firstRowLastColumn="0" w:lastRowFirstColumn="0" w:lastRowLastColumn="0"/>'
    )
    trs = []
    h_cells = []
    for w, h in zip(widths, headers):
        h_cells.append(
            f'<w:tc><w:tcPr>'
            f'<w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="BDD7EE"/>'
            f'<w:vAlign w:val="center"/>'
            f'</w:tcPr>'
            f'<w:p><w:pPr><w:pStyle w:val="Compact"/><w:keepNext/>'
            f'<w:spacing w:before="35" w:after="35" w:line="230" w:lineRule="auto"/>'
            f'<w:jc w:val="center"/></w:pPr>'
            f'{make_run_xml(h, sz_halfpt=sz_halfpt, bold=True)}</w:p></w:tc>'
        )
    trs.append(
        f'<w:tr><w:trPr>{cnf_hdr}<w:cantSplit/><w:tblHeader/></w:trPr>{"".join(h_cells)}</w:tr>'
    )
    for rdata in rows:
        d_cells = []
        for w, val, al in zip(widths, rdata, aligns):
            d_cells.append(
                f'<w:tc><w:tcPr>'
                f'<w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:vAlign w:val="center"/>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Compact"/>'
                f'<w:spacing w:before="30" w:after="30" w:line="230" w:lineRule="auto"/>'
                f'<w:jc w:val="{al}"/></w:pPr>'
                f'{make_run_xml(val, sz_halfpt=sz_halfpt, bold=False)}</w:p></w:tc>'
            )
        trs.append(f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(d_cells)}</w:tr>')
    return xml_el(
        f'<w:tbl {NSMAP_ATTRS}>'
        f'<w:tblPr>'
        f'<w:tblStyle w:val="Table"/>'
        f'<w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/>'
        f'<w:jc w:val="center"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        f'</w:tblBorders>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblCellMar>'
        f'<w:top w:w="32" w:type="dxa"/><w:left w:w="{pad_lr}" w:type="dxa"/>'
        f'<w:bottom w:w="32" w:type="dxa"/><w:right w:w="{pad_lr}" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'<w:tblLook w:val="0020" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
        f'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
        f'</w:tblPr>'
        f'<w:tblGrid>{grid_cols}</w:tblGrid>'
        f'{"".join(trs)}</w:tbl>'
    )


def load_fragments(frag_docx):
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    with zipfile.ZipFile(frag_docx) as zf:
        root = etree.fromstring(zf.read("word/document.xml"), parser)
    out, key = {}, None
    for el in root.find(q("w:body")):
        t = wtext(el).strip()
        hit = re.fullmatch(r"@@K:([\w.]+)@@", t)
        if hit:
            key = hit.group(1)
            out[key] = []
        elif key and el.tag in (q("w:p"), q("w:tbl")):
            out[key].append(copy.deepcopy(el))
    return out


def prefix_digest(body, stop_idx):
    h = hashlib.sha256()
    for el in list(body)[:stop_idx]:
        h.update(etree.tostring(el))
    return h.hexdigest()


def verify_code_box(tbl, unit, expected_start, expected_end):
    """Verify every single line of a new code box matches Program/<unit> verbatim."""
    src_lines = (PROG_DIR / unit).read_text(encoding="utf-8").splitlines()
    raw = []
    for p in tbl.iter(q("w:p")):
        buf = []
        for ch in p.iter():
            if ch.tag == q("w:t") and ch.text:
                buf.append(ch.text)
            elif ch.tag == q("w:br"):
                buf.append("\n")
            elif ch.tag == q("w:tab"):
                buf.append("\t")
        raw.extend("".join(buf).split("\n"))
    lines = [ln for ln in raw if ln != ""]
    expected_count = expected_end - expected_start + 1
    if len(lines) != expected_count:
        fail(f"Code box {unit} L{expected_start}-{expected_end}: expected {expected_count} lines, got {len(lines)}")
    for offset, ln_txt in enumerate(lines):
        m = re.match(r"^\s*(\d+)\s{2}(.*)$", ln_txt)
        if not m:
            fail(f"Code box {unit}: bad line prefix {ln_txt[:40]!r}")
        ln_no = int(m.group(1))
        code_part = m.group(2)
        want_no = expected_start + offset
        if ln_no != want_no or code_part != src_lines[want_no - 1]:
            fail(
                f"Code box {unit} mismatch at line {want_no}: got ({ln_no}, {code_part!r}) "
                f"vs source {src_lines[want_no - 1]!r}"
            )
    return len(lines)


REV_ROW_R2C = [
    "Batch-2 demo (2026-12-10)",
    "Add Load .dat file button in Problem 2, explain step-by-step realisation, and append "
    "Hankel-matrix variations (printed matrices + plot) plus consolidated trial comparisons "
    "strictly on the REVISION pages",
    "Added THoKalmanDat and ParseHoKalmanDat in MPCModel.pas (L83-97, L1518-1737), btnP2Load "
    "and OpenDialogDAT in Unit1.dfm, TForm1.btnP2LoadClick in Unit1.pas (L1782-1952), and "
    "7 regression checks (CaseC10, 49/49 passing) in TestMPC.dpr. Rebuilt Project1.exe in "
    "Delphi 13 CE and captured live round-trip views (Figs. R.9, R.10). Appended Section R.2 "
    "with complete code listings, 6-step pipeline walkthrough (Table R.3), 8-size Hankel sweep "
    "(Tables R.4a-b, printed OMML matrices, Fig. R.11), and consolidated trial summary (Table R.5).",
    "Sec. R.2, Tables R.3 to R.5, Figs. R.9 to R.11 (ISS-159)",
]


# --------------------------------------------------------------- apply
def apply(in_docx, frag_docx, out_docx):
    data = json.loads(HANKEL_JSON.read_text(encoding="utf-8"))
    frags = load_fragments(frag_docx)

    def fp(key):
        if key not in frags or not frags[key]:
            fail(f"Missing fragment key: {key}")
        return frags[key][0]

    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    with zipfile.ZipFile(in_docx, "r") as zin:
        doc_bytes = zin.read("word/document.xml")
        rels_bytes = zin.read("word/_rels/document.xml.rels")
        ct_bytes = zin.read("[Content_Types].xml")
        orig_entries = [info for info in zin.infolist() if not info.is_dir()]
        other_data = {
            info.filename: zin.read(info.filename)
            for info in orig_entries
            if info.filename not in ("word/document.xml", "word/_rels/document.xml.rels", "[Content_Types].xml")
        }

    if "word/header1.xml" not in other_data:
        fail("Expected word/header1.xml (blank cover attendance box) in input DOCX")

    root = etree.fromstring(doc_bytes, parser)
    body = root.find(q("w:body"))

    if any(c.tag == q("w:p") and "R.2 Batch-2 Demo Revision" in wtext(c) for c in body):
        fail("Input DOCX already contains Section R.2")

    children = list(body)
    rev_idx = None
    for idx, el in enumerate(children):
        if el.tag == q("w:p") and wtext(el).strip() == "REVISION":
            rev_idx = idx
            break
    if rev_idx is None:
        fail("Heading 'REVISION' not found in input DOCX")

    pre_sha = prefix_digest(body, rev_idx)

    # Locate Table R.1 after REVISION heading and append ISS-159 row
    cap_r1 = None
    for el in children[rev_idx + 1:]:
        if el.tag == q("w:p") and wtext(el).strip().startswith("Table R.1"):
            cap_r1 = el
            break
    if cap_r1 is None:
        fail("Caption 'Table R.1' not found")
    tbl_r1 = cap_r1.getnext()
    while tbl_r1 is not None and tbl_r1.tag != q("w:tbl"):
        tbl_r1 = tbl_r1.getnext()
    if tbl_r1 is None:
        fail("Table R.1 element not found")

    r1_rows = tbl_r1.findall(q("w:tr"))
    prev_last = r1_rows[-1]
    sample_sz_el = prev_last.find(".//" + q("w:sz"))
    r1_sz = int(sample_sz_el.get(q("w:val"))) if sample_sz_el is not None else 20
    new_row = copy.deepcopy(prev_last)
    for attr in list(new_row.attrib):
        if "rsid" in attr.lower():
            del new_row.attrib[attr]
    for tc, txt in zip(new_row.findall(q("w:tc")), REV_ROW_R2C):
        ps = tc.findall(q("w:p"))
        p = ps[0]
        for extra_p in ps[1:]:
            tc.remove(extra_p)
        for ch in list(p):
            if ch.tag != q("w:pPr"):
                p.remove(ch)
        p.append(xml_el(
            f'<w:r {NSMAP_ATTRS}><w:rPr>'
            f'<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
            f'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
            f'<w:color w:val="000000"/>'
            f'<w:sz w:val="{r1_sz}"/><w:szCs w:val="{r1_sz}"/>'
            f'</w:rPr><w:t xml:space="preserve">{esc(txt)}</w:t></w:r>'
        ))
    prev_last.addnext(new_row)

    # Register 3 new PNG images in word/_rels/document.xml.rels
    rels_root = etree.fromstring(rels_bytes, parser)
    rel_ns = rels_root.nsmap.get(None, "http://schemas.openxmlformats.org/package/2006/relationships")
    used_rids = {e.get("Id") for e in rels_root}
    used_ids = {
        int(e.get("id"))
        for tag in (q("wp:docPr"), q("pic:cNvPr"))
        for e in root.iter(tag)
        if (e.get("id") or "").isdigit()
    }
    next_id = max([100000] + list(used_ids)) + 1

    new_imgs = [
        ("rIdA4R2c1", "fig2_r2_gui_p2_load_h44.png", "image_a4r2c_p2_load_h44.png"),
        ("rIdA4R2c2", "fig2_r2_gui_p2_load_h10.png", "image_a4r2c_p2_load_h10.png"),
        ("rIdA4R2c3", "fig2_r2_hankel_variations.png", "image_a4r2c_hankel_var.png"),
    ]
    new_media = {}
    img_map = {}
    for rid, src_fn, dst_fn in new_imgs:
        src_p = FIG_DIR / src_fn
        if not src_p.is_file():
            fail(f"Missing figure PNG: {src_p}")
        while rid in used_rids:
            rid += "x"
        used_rids.add(rid)
        rel = etree.SubElement(rels_root, f"{{{rel_ns}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{dst_fn}")
        new_media[f"word/media/{dst_fn}"] = src_p.read_bytes()
        img_map[src_fn] = (rid, str(src_p))

    # Validate [Content_Types].xml has png exactly once
    ct_root = etree.fromstring(ct_bytes, parser)
    ct_defs = [(e.get("Extension") or "").lower() for e in ct_root.findall(f"{{{CT}}}Default")]
    if "png" not in ct_defs:
        d_el = etree.SubElement(ct_root, f"{{{CT}}}Default")
        d_el.set("Extension", "png")
        d_el.set("ContentType", "image/png")
        ct_defs.append("png")
        ct_out = etree.tostring(ct_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    else:
        ct_out = ct_bytes
    if len(ct_defs) != len(set(ct_defs)):
        fail(f"Duplicate Default Extension in [Content_Types].xml: {ct_defs}")
    ct_ovrs = [(e.get("PartName") or "").lower() for e in ct_root.findall(f"{{{CT}}}Override")]
    if len(ct_ovrs) != len(set(ct_ovrs)):
        fail(f"Duplicate Override PartName in [Content_Types].xml: {ct_ovrs}")

    # Build Table R.3 (first 12 samples k = 0..11 of baseline H 4x4 step-by-step)
    h44 = get_hankel(data, 4, 4)
    s_data = data["baseline"]["step"]
    g_data = data["baseline"]["markov"]
    s_mod = simulate_step_model(h44["A"], h44["B"], h44["C"], h44["D"], len(s_data))
    max_sim_diff = max(abs(a - b) for a, b in zip(s_mod, s_data))
    if max_sim_diff > 5e-13:
        fail(f"Unexpected H4x4 step replay error: {max_sim_diff}")

    t_r3_headers = ["k", "t = kT (s)", "Step S(k)", "Markov g(k)", "Model S_hat(k)", "|S_hat - S|"]
    t_r3_widths = [720, 1200, 1820, 1820, 1820, 1646]  # sum = 9026
    t_r3_aligns = ["center", "center", "right", "right", "right", "right"]
    t_r3_rows = []
    for k in range(12):
        diff = abs(s_mod[k] - s_data[k])
        t_r3_rows.append([
            str(k),
            f"{k * 0.1:.1f}",
            f"{s_data[k]:.8f}" if k > 0 else "0.00000000",
            f"{g_data[k]:.8f}" if k > 0 else "0.00000000",
            f"{s_mod[k]:.8f}" if k > 0 else "0.00000000",
            "0" if diff == 0.0 else fmt_tbl(diff, sig=3),
        ])

    # Build Table R.4a (Clean Hankel variations across 8 sizes)
    t_r4a_headers = ["H (k x l)", "Sweeps", "sigma_1", "sigma_2", "sigma_3", "Eig. err", "Max step err"]
    t_r4a_widths = [1160, 960, 1340, 1340, 1460, 1340, 1426]  # sum = 9026
    t_r4a_aligns = ["center", "center", "right", "right", "right", "right", "right"]
    t_r4a_rows = []
    for item in data["hankel_clean"]:
        sig3 = "none (2x2)" if len(item["sigma"]) < 3 else fmt_tbl(item["sigma"][2], sig=3)
        t_r4a_rows.append([
            f"{item['k']} x {item['l']}",
            str(item["sweeps"]),
            fmt_tbl(item["sigma"][0], sig=5),
            fmt_tbl(item["sigma"][1], sig=5),
            sig3,
            "0" if item["eig_err"] == 0 else fmt_tbl(item["eig_err"], sig=3),
            fmt_tbl(item["max_step_err"], sig=3),
        ])

    # Build Table R.4b (Noisy Hankel variations, sigma_n = 1E-3, 100-run MC, n = 2)
    t_r4b_headers = ["H (k x l)", "Mean eig. err", "Max eig. err", "Mean RMSE", "Max RMSE", "Mean s2/s3"]
    t_r4b_widths = [1260, 1560, 1560, 1580, 1580, 1486]  # sum = 9026
    t_r4b_aligns = ["center", "right", "right", "right", "right", "right"]
    t_r4b_rows = []
    for item in data["hankel_noisy"]:
        ratio_s = "n/a (2x2)" if item["mean_s2_over_s3"] == 0 else fmt_tbl(item["mean_s2_over_s3"], sig=4)
        t_r4b_rows.append([
            f"{item['k']} x {item['l']}",
            fmt_tbl(item["mean_eig_err"], sig=4),
            fmt_tbl(item["max_eig_err"], sig=4),
            fmt_tbl(item["mean_step_rmse_vs_clean"], sig=4),
            fmt_tbl(item["max_step_rmse_vs_clean"], sig=4),
            ratio_s,
        ])

    # Build Table R.5 (Consolidated Comparison Across All Other Trials, Problems 1 to 3)
    t_r5_headers = ["Trial Suite", "Configuration", "Verified Quantitative Outcome", "Ch. II Ref."]
    t_r5_widths = [1840, 2120, 3846, 1220]  # sum = 9026
    t_r5_aligns = ["left", "left", "left", "center"]
    t_r5_rows = [
        [
            "P1: System 1 T sweep",
            "T = 1E-4 to 0.5 s; lecture, std, ZOH",
            "Lecture matches sheet (12/12 entries, 2.16E-15). Std step rel. err O(T^2): 2.01E-8 (1E-4 s) to 0.0857 (0.2 s); ZOH machine-exact; lecture adds O(T) bias 1/(1 - T/2).",
            "Table 2.2, Fig. 2.4a",
        ],
        [
            "P1: System 2 T sweep",
            "s = +/-2j, 10 s; T = 0.001 to 0.2 s",
            "All methods keep |z| = 1. Lecture peak rises to 0.50025 (1 ms), 0.5263 (0.1 s), 0.555536 (+11.1% at 0.2 s). Bilinear warps angle (0.199337 vs exact 0.200 rad at 0.1 s).",
            "Table 2.3, Fig. 2.4b-d, R.3",
        ],
        [
            "P1: Singularities",
            "Sys 1 T = 1.0 s; lecture T = 2.0 s",
            "Both singular points (I - (T/2)A singular at s = 2/T = 2; 1 - T/2 = 0) rejected cleanly via EMPCError with zero crashes.",
            "Sec. 2.3.1",
        ],
        [
            "P2: Discretisation methods",
            "T = 0.1 s, N = 40, H 4x4; lecture, std, ZOH",
            "Lecture DC = 1.05263, std DC = 1.00000 (same A and poles, B and C scaled); ZOH DC = 1.00000 with poles 0.970742 +/- 0.094286j (max step err <= 2.82E-14).",
            "Table 2.4, Fig. 2.7b",
        ],
        [
            "P2: Forced order n",
            "Clean H 4x4: n = 1, 2, 3, 4",
            "n = 1 gives unstable A = [1.2009] (max err 81.70, RMSE 22.98); n = 2 exact (1.60E-14); n = 3 and 4 rejected cleanly by sigma_n <= n*eps*sigma_1 guard.",
            "Sec. 2.3.2",
        ],
        [
            "P2: 3rd-order plant",
            "s = -1, -2, -3; T = 0.1 s, H 6x6",
            "Auto-detects n = 3 (sigma = 0.1926, 0.02714, 0.002203, 7.06E-17) and recovers exact bilinear poles 0.904762, 0.818182, 0.739130.",
            "Table 2.7, Fig. 2.7a",
        ],
        [
            "P2: Noisy forced order",
            "H 8x8, sigma_n = 1E-3 and 1E-2",
            "At 1E-3, n = 2 keeps stable poles (|z| = 0.9778, RMSE 0.0683) while n = 3, 4 inject spurious negative poles (-0.868); at 1E-2, n = 2 loses stability (|z| = 1.054).",
            "Tables 2.8-2.9, Fig. 2.8",
        ],
        [
            "P3: Pole placement and noise",
            "Sheet plant, poles (0.872,0.851) to (0,0) and (-0.4,-0.5)",
            "Settling drops from 50 steps to 25 at (0.8,0.7) (Kob = [-2.493;-1.715], |e(30)| = 0.00270 vs 0.346 open-loop) and 2 steps at deadbeat (0,0) (Kob = [-17.84;1.225]), while sensor-noise gain rises 2.52x -> 4.30x -> 25.21x (90.92x negative).",
            "Table 2.10, Fig. 2.11, R.7",
        ],
        [
            "P3: Input and rounding",
            "u = 0, 1, 5; 3-dec. sheet vs exact H 4x4",
            "Error norm ||e(k)|| is identical to 15 digits across u = 0, 1, 5 (separation principle). 3-decimal plant rounding introduces a 0.01549 steady-state bias.",
            "Sec. 2.3.3, Table 2.11",
        ],
        [
            "Reference MPC.exe",
            "Cross-check across all 3 problems",
            "Same bilinear, Ho-Kalman, and Kob equations; observed differences trace to parameter choices plus 3 MPC.exe defects (unreset x3, RKN stage input, 1-sample plot shift).",
            "Sec. 2.3.4, Table 2.12",
        ],
    ]

    # Assemble Section R.2 elements
    elems = []

    # Heading R.2 (fresh page)
    elems.append(make_heading_r(
        2,
        "R.2 Batch-2 Demo Revision: Load Saved Parameters, Step-by-Step Realisation, "
        "and Hankel-Matrix & Trial Comparisons",
        page_break=True,
    ))

    # --- R.2.1 ---
    elems.append(make_heading_r(3, "R.2.1 Load Saved Parameters and Step Data (Load .dat file)"))
    elems.append(make_prose(fp("P_R21_1")))
    elems.append(make_prose(fp("P_R21_2")))
    elems.append(make_prose(fp("P_R21_3")))

    # Figures R.9 and R.10 on a clean page (2 per page, identical to Figures R.1-R.8)
    elems.append(make_page_break())
    rid_r9, p_r9 = img_map["fig2_r2_gui_p2_load_h44.png"]
    elems.append(make_image_para(
        rid_r9, next_id, next_id + 1, p_r9,
        "Figure R.9: Tab 2 after CLEAR and Load .dat file on Data/hokalman_process_data.dat",
        max_w_in=6.24, max_h_in=3.36,
    ))
    next_id += 2
    elems.append(make_caption(
        "Figure R.9",
        "Problem 2 tab of compiled Delphi 13 CE Project1.exe (2026-12-10) after clicking CLEAR "
        "and then Load .dat file on Data/hokalman_process_data.dat: restores plant parameters "
        "(a1 = 0.5, a0 = 1, b0 = 1), T = 0.1 s, N = 40, Hankel 4 x 4, and tol = 1E-8, plots step "
        "fit, Markov parameters, and log10 singular values, and logs order 2 with max |model step "
        "- data| = 2.5E-13 (bottom edge of Use in Problem 3 sits at the 1040 px sidebar clip at "
        "125% Windows scaling)",
        keep_next=False, space_before=35, space_after=55,
    ))

    elems.append(make_spacer(before=35, after=65))
    rid_r10, p_r10 = img_map["fig2_r2_gui_p2_load_h10.png"]
    elems.append(make_image_para(
        rid_r10, next_id, next_id + 1, p_r10,
        "Figure R.10: Tab 2 after live H 10x10 Save -> CLEAR -> Load .dat file round-trip",
        max_w_in=6.24, max_h_in=3.36,
    ))
    next_id += 2
    elems.append(make_caption(
        "Figure R.10",
        "Problem 2 tab after a live Save .dat file (Hankel 10 x 10) -> CLEAR -> reset to 4 x 4 "
        "-> Load .dat file round-trip in compiled Project1.exe (2026-12-10): restores Hankel "
        "10 x 10 and all 10 singular values (sigma_1 = 0.62827, sigma_2 = 0.080546, floor near "
        "1E-16), balanced state matrix A = [1.03687, -0.11509; 0.11509, 0.90473], invariant "
        "eigenvalues 0.970803 +/- 0.094233j, and max |model step - data| = 6.13E-14",
        keep_next=False, space_before=35, space_after=60,
    ))

    # Complete code listings for the 3 new routines
    elems.append(make_page_break())
    elems.append(make_caption(
        "Listing R.1",
        "Record type THoKalmanDat in Program/MPCModel.pas (lines 83 to 97)",
        keep_next=True, space_before=30, space_after=40,
    ))
    box_rec = make_code_box(fp("CODE_THOKALMAN"))
    n_rec = verify_code_box(box_rec, "MPCModel.pas", 83, 97)
    elems.append(box_rec)
    elems.append(make_spacer(before=30, after=50))

    elems.append(make_caption(
        "Listing R.2",
        "Pure .dat parser function ParseHoKalmanDat in Program/MPCModel.pas (lines 1518 to 1737)",
        keep_next=True, space_before=30, space_after=40,
    ))
    box_parse = make_code_box(fp("CODE_PARSEDAT"))
    n_parse = verify_code_box(box_parse, "MPCModel.pas", 1518, 1737)
    elems.append(box_parse)
    elems.append(make_spacer(before=30, after=50))

    elems.append(make_caption(
        "Listing R.3",
        "UI reload handler TForm1.btnP2LoadClick in Program/Unit1.pas (lines 1782 to 1952)",
        keep_next=True, space_before=30, space_after=40,
    ))
    box_load = make_code_box(fp("CODE_BTNP2LOAD"))
    n_load = verify_code_box(box_load, "Unit1.pas", 1782, 1952)
    elems.append(box_load)

    # --- R.2.2 Step-by-Step Pipeline ---
    elems.append(make_heading_r(
        3,
        "R.2.2 Step-by-Step Pipeline from Data Acquisition to Model Comparison",
        page_break=True,
    ))
    elems.append(make_prose(fp("P_R22_INTRO")))
    elems.append(make_prose(fp("P_R22_S1"), keep_next=True, space_after=40))
    elems.append(make_display_math(fp("M_R22_S1"), compact_sz=20))
    elems.append(make_prose(fp("P_R22_S2"), keep_next=True, space_after=40))
    elems.append(make_display_math(fp("M_R22_S2"), compact_sz=21))
    elems.append(make_prose(fp("P_R22_S3"), keep_next=True, space_after=40))
    elems.append(make_display_math(fp("M_R22_S3"), compact_sz=21))
    elems.append(make_prose(fp("P_R22_S4")))
    elems.append(make_prose(fp("P_R22_S5"), keep_next=True, space_after=40))
    elems.append(make_display_math(fp("M_R22_S5"), compact_sz=20))
    elems.append(make_prose(fp("P_R22_S6")))

    elems.append(make_caption(
        "Table R.3",
        "Step-by-step baseline dataset (T = 0.1 s, lecture bilinear, H 4x4): first 12 samples "
        "showing time t = kT, measured step S(k), Markov parameter g(k), Ho-Kalman model step "
        "S_hat(k), and absolute fit error",
        keep_next=True, space_before=55, space_after=50,
    ))
    elems.append(make_table_11pt(t_r3_headers, t_r3_rows, t_r3_widths, t_r3_aligns, sz_halfpt=22, pad_lr=48))

    # --- R.2.3 Hankel-Matrix Variations ---
    elems.append(make_heading_r(
        3,
        "R.2.3 Hankel-Matrix Variations: Printed Matrices, Clean Invariance, and Noisy Robustness",
        page_break=True,
    ))
    elems.append(make_prose(fp("P_R23_INTRO")))
    elems.append(make_caption(
        "Table R.4a",
        "Clean-data Hankel-matrix sweep (T = 0.1 s, N = 40, lecture bilinear, auto order n = 2 "
        "detected across all 8 sizes; invariant DC gain = 1.05263157894737 = 20/19)",
        keep_next=True, space_before=45, space_after=45,
    ))
    elems.append(make_table_11pt(t_r4a_headers, t_r4a_rows, t_r4a_widths, t_r4a_aligns, sz_halfpt=22, pad_lr=42))
    elems.append(make_spacer(before=25, after=45))

    elems.append(make_caption(
        "Table R.4b",
        "Noisy-step Hankel-matrix sweep (additive Gaussian noise sigma_n = 1E-3 on S(k), "
        "100 Monte Carlo trials per configuration, forced order n = 2)",
        keep_next=True, space_before=40, space_after=45,
    ))
    elems.append(make_table_11pt(t_r4b_headers, t_r4b_rows, t_r4b_widths, t_r4b_aligns, sz_halfpt=22, pad_lr=42))
    elems.append(make_spacer(before=25, after=40))

    # Printed actual OMML matrices
    elems.append(make_prose(fp("P_R23_MAT_INTRO")))

    elems.append(make_prose(fp("L_H22"), indent=False, keep_next=True, space_after=30))
    elems.append(make_display_math(fp("M_H22_H"), compact_sz=19))
    elems.append(make_display_math(fp("M_H22_ABC"), compact_sz=17))

    elems.append(make_prose(fp("L_H33"), indent=False, keep_next=True, space_after=30))
    elems.append(make_display_math(fp("M_H33_H"), compact_sz=17))
    elems.append(make_display_math(fp("M_H33_ABC"), compact_sz=17))

    elems.append(make_prose(fp("L_H44"), indent=False, keep_next=True, space_after=30))
    elems.append(make_display_math(fp("M_H44_H"), compact_sz=19))
    elems.append(make_display_math(fp("M_H44_HUP"), compact_sz=19))
    elems.append(make_display_math(fp("M_H44_OC"), compact_sz=18))
    elems.append(make_display_math(fp("M_H44_ABC"), compact_sz=17))

    elems.append(make_prose(fp("L_H46"), indent=False, keep_next=True, space_after=30))
    elems.append(make_display_math(fp("M_H46_H"), compact_sz=17))
    elems.append(make_display_math(fp("M_H46_ABC"), compact_sz=17))
    elems.append(make_display_math(fp("M_H64_ABC"), compact_sz=17))

    elems.append(make_prose(fp("L_H66"), indent=False, keep_next=True, space_after=30))
    elems.append(make_display_math(fp("M_H66_H"), compact_sz=17))
    elems.append(make_display_math(fp("M_H66_ABC"), compact_sz=17))

    elems.append(make_prose(fp("L_H88_H10"), indent=False, keep_next=True, space_after=30))
    elems.append(make_display_math(fp("M_H10_H"), compact_sz=14))
    elems.append(make_display_math(fp("M_H88_ABC"), compact_sz=17))
    elems.append(make_display_math(fp("M_H10_ABC"), compact_sz=17))

    # Discussion + Figure R.11
    elems.append(make_prose(fp("P_R23_DISC")))
    rid_r11, p_r11 = img_map["fig2_r2_hankel_variations.png"]
    elems.append(make_image_para(
        rid_r11, next_id, next_id + 1, p_r11,
        "Figure R.11: Four-panel Hankel-matrix variation comparison (clean invariance, matrix convergence, noisy 100-MC robustness, noisy sigma_2/sigma_3 gap)",
        max_w_in=6.24, max_h_in=5.20, border=False,
    ))
    next_id += 2
    elems.append(make_caption(
        "Figure R.11",
        "Hankel-matrix variations computed directly by MPCModel.HoKalman across eight sizes "
        "(2x2 to 10x10): (a) clean singular-value spectra showing two signal modes and a machine-"
        "precision floor; (b) coordinate evolution of A towards balanced real-normal form with "
        "invariant eigenvalues and H 4x6 vs H 6x4 off-diagonal swap; (c) 100-run Monte Carlo "
        "noise sweep (sigma_n = 1E-3, forced n = 2) cutting mean pole error 40.7x and clean-step "
        "RMSE 109x from H 4x4 to H 10x10; and (d) monotonic growth of the noisy singular-value "
        "separation sigma_2 / sigma_3 with Markov lag span k + l (4.74 at H 4x4 to 10.79 at "
        "H 10x10)",
        keep_next=False, space_before=35, space_after=65,
    ))

    # --- R.2.4 Consolidated Trial Comparisons ---
    elems.append(make_heading_r(
        3,
        "R.2.4 Consolidated Comparison Across All Other Trials (Problems 1 to 3)",
        page_break=True,
    ))
    elems.append(make_prose(fp("P_R24_INTRO")))
    elems.append(make_caption(
        "Table R.5",
        "Consolidated comparison of all experimental trials across Problems 1, 2, and 3 "
        "(verified directly from MPCModel.pas and trial_a4.dpr outputs in Chapter II)",
        keep_next=True, space_before=45, space_after=45,
    ))
    elems.append(make_table_11pt(t_r5_headers, t_r5_rows, t_r5_widths, t_r5_aligns, sz_halfpt=22, pad_lr=50))

    # Enforce strict OOXML ordering ONLY on newly built nodes (and new Table R.1 row)
    schema_fix_subtree(new_row)
    for el in elems:
        schema_fix_subtree(el)

    # Insert all Section R.2 elements immediately before w:sectPr
    sect_pr = body.find(q("w:sectPr"))
    if sect_pr is None:
        fail("w:sectPr not found in document body")
    for el in elems:
        sect_pr.addprevious(el)

    # Final strict invariants
    post_sha = prefix_digest(body, rev_idx)
    if post_sha != pre_sha:
        fail(f"Prefix SHA-256 mismatch before REVISION: {pre_sha} != {post_sha}")

    full_txt = alltext(body)
    n_em = full_txt.count("\u2014")
    n_en = full_txt.count("\u2013")
    if n_em or n_en:
        fail(f"Forbidden dashes in document.xml: em={n_em}, en={n_en}")

    docpr_ids = [e.get("id") for e in root.iter(q("wp:docPr"))]
    if len(docpr_ids) != len(set(docpr_ids)):
        fail(f"Duplicate wp:docPr/@id detected: count={len(docpr_ids)}, unique={len(set(docpr_ids))}")

    out_path = Path(out_docx)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("[Content_Types].xml", ct_out)
        for fname, bdata in other_data.items():
            zout.writestr(fname, bdata)
        for fname, bdata in new_media.items():
            zout.writestr(fname, bdata)
        zout.writestr(
            "word/document.xml",
            etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True),
        )
        zout.writestr(
            "word/_rels/document.xml.rels",
            etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True),
        )

    with zipfile.ZipFile(out_path, "r") as zchk:
        bad = zchk.testzip()
        if bad is not None:
            fail(f"Corrupt zip entry: {bad}")

    print(
        f"OK: prefix_sha256={post_sha[:16]} (UNCHANGED) | Table R.1 rows={len(tbl_r1.findall(q('w:tr')))} "
        f"(sz={r1_sz}) | new code boxes=3 ({n_rec}+{n_parse}+{n_load}={n_rec+n_parse+n_load} lines, 0 mismatches) | "
        f"new figs=R.9..R.11 | new tables=R.3, R.4a, R.4b, R.5 (11 pt) | "
        f"docPr unique={len(docpr_ids)}/{len(set(docpr_ids))} | em=0 en=0 | "
        f"header1=preserved | size={out_path.stat().st_size:,} B"
    )


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--prep":
        md = build_fragments_md()
        out_p = Path(sys.argv[2])
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(md, encoding="utf-8", newline="\n")
        print(f"OK: wrote fragments markdown {out_p} ({out_p.stat().st_size:,} B)")
    elif len(sys.argv) == 5 and sys.argv[1] == "--apply":
        apply(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit(
            "Usage:\n"
            "  patch_a4_r2c_kloter2.py --prep <fragments.md>\n"
            "  patch_a4_r2c_kloter2.py --apply <backup.docx> <fragments.docx> <output.docx>"
        )


if __name__ == "__main__":
    main()

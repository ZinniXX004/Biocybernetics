"""Content fragments for Assignment 4 (MPC Experimental Steps) revision round 2.

Generates pandoc Markdown fragments for:
  1. Complete numerical code listings from Program/MPCModel.pas and the four
     untruncated Unit1.pas handler listings (exact file line numbers, no omit
     markers, fixing ISS-151 and ISS-152).
  2. Exam-style step-by-step derivations (intermediate unnumbered lines) for
     Sections 2.2.1 (bilinear), 2.2.2 (Ho-Kalman and Jacobi SVD), and 2.2.3
     (2 x 2 observer gain Kob).
  3. Full OMML matrices with the significant digits computed by MPCModel.pas.
  4. Round-2 experimental trial tables loaded directly from the CSV outputs of
     trial_a4.dpr under Report/source/data/ (zero hand-copied numbers).
  5. Updated discussion paragraphs (Section 2.4), tight 3-paragraph Chapter III
     update sentences, and the Revision Log page (PRD R-G4).

All prose is English only, first-person consistent with the report, anonymous
(no personal names), uses "Equation x.y" without brackets, and contains zero
em dashes or en dashes.
"""

from pathlib import Path
import csv
import re

HERE = Path(__file__).resolve().parent
SOURCE_DIR = HERE.parent.parent
A4_DIR = SOURCE_DIR.parent.parent
PROG_DIR = A4_DIR / "Program"
DATA_DIR = SOURCE_DIR / "data"


def read_lines(unit):
    return (PROG_DIR / unit).read_text(encoding="utf-8").splitlines()


def line_range_block(unit, start_line, end_line):
    """Return a fenced pascal code block with exact 1-based file line numbers."""
    lines = read_lines(unit)
    out = [f"{ln:4d}  {lines[ln - 1]}" for ln in range(start_line, end_line + 1)]
    return "```pascal\n" + "\n".join(out) + "\n```"


def routine_span(unit, routine):
    """Locate 1-based (start, end) line numbers of a routine in implementation."""
    lines = read_lines(unit)
    impl = next(i for i, ln in enumerate(lines) if ln.strip().lower() == "implementation")
    pat = re.compile(r"^(function|procedure)\s+" + re.escape(routine) + r"\b")
    start = next(i for i in range(impl, len(lines)) if pat.match(lines[i]))
    end = next(i for i in range(start, len(lines)) if lines[i] == "end;")
    return start + 1, end + 1


def routine_block(unit, routine):
    s, e = routine_span(unit, routine)
    return line_range_block(unit, s, e)


def load_csv(name):
    with open(DATA_DIR / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fmt_sig(val_str, n=6):
    v = float(val_str)
    if v == 0.0:
        return "0"
    av = abs(v)
    if av >= 1e5 or av < 1e-3:
        s = f"{v:.{n - 1}e}"
        m, e = s.split("e")
        m = m.rstrip("0").rstrip(".")
        return f"{m}E{int(e)}"
    s = f"{v:.{n}g}"
    if "e" in s:
        m, e = s.split("e")
        m = m.rstrip("0").rstrip(".")
        return f"{m}E{int(e)}"
    return s


def fmt_fix(val_str, dec=4):
    return f"{float(val_str):.{dec}f}"


def fmt_tex_num(s):
    """Format a Pascal FmtG string cleanly for LaTeX bmatrix."""
    s = s.strip()
    if "E" in s or "e" in s:
        m, e = re.split(r"[Ee]", s)
        return rf"{m}\times 10^{{{int(e)}}}"
    return s


# ------------------------------------------------------------------ LISTINGS
# New MPCModel.pas numerical helper groups (exact 1-based line ranges; spans
# include only the routines themselves and their concise inline header comments).
MPC_NEW_LISTINGS = {
    "mpc_mat_basic": ("MPCModel.pas", 190, 281),
    "mpc_mat_mul_tr": ("MPCModel.pas", 283, 309),
    "mpc_mat_det_norm": ("MPCModel.pas", 367, 452),
    "mpc_mat_exp": ("MPCModel.pas", 456, 480),
    "mpc_mat_slice": ("MPCModel.pas", 482, 498),
    "mpc_complex": ("MPCModel.pas", 563, 595),
    "mpc_charpoly": ("MPCModel.pas", 601, 641),
    "mpc_polyroots": ("MPCModel.pas", 645, 708),
    "mpc_hokalman_text": ("MPCModel.pas", 1314, 1369),
}

# Existing Unit1.pas listings regenerated in full (no omitted lines; fixes ISS-151)
UNIT1_FULL_LISTINGS = {
    "u1_btnP1Sim": ("Unit1.pas", "TForm1.btnP1SimulateClick"),
    "u1_mouseMove": ("Unit1.pas", "TChart.MouseMove"),
    "u1_btnP2Ident": ("Unit1.pas", "TForm1.btnP2IdentifyClick"),
    "u1_btnP3Gain": ("Unit1.pas", "TForm1.btnP3GainClick"),
}


# -------------------------------------------------------- EXAM DERIVATIONS
# Section 2.2.1: Bilinear discretisation (inserted around existing Eq. 2.1-2.3)
P221_PRE_EQ21 = (
    "Starting from the continuous state equation in Equation 1.1 with zero initial state, "
    "the Laplace transform gives $sX(s) = AX(s) + BU(s)$. Substituting the bilinear mapping "
    "$s = \\frac{2}{T}\\frac{z-1}{z+1}$ from Equation 1.3 produces"
)
M221_STEP1 = r"\frac{2}{T}\,\frac{z-1}{z+1}\,X = AX + BU"
P221_STEP1_CONN = (
    "Multiplying both sides by $\\frac{T}{2}(z+1)$ clears the fraction, and expanding the "
    "left-hand and right-hand products yields"
)
M221_STEP2 = r"zX - X = \frac{T}{2}A\,zX + \frac{T}{2}A\,X + \frac{T}{2}B(z+1)U"
P221_STEP2_CONN = (
    "Collecting all terms containing $zX$ on the left and all terms containing $X$ on the right "
    "gives Equation 2.1."
)

P221_AFTER_EQ22 = (
    "Because the factor $z+1$ averages two consecutive input samples, $(u(k+1)+u(k))/2$, "
    "assuming a constant input over the interval replaces $\\frac{z+1}{2}U$ by $U$ and yields "
    "the standard bilinear input matrix $B_d = (I - \\frac{T}{2}A)^{-1}BT$ in Equation 1.7. "
    "The equivalent form $\\frac{T}{2}(I+A_d)B$ follows directly from writing "
    "$I + A_d = (I - \\frac{T}{2}A)^{-1}[(I - \\frac{T}{2}A) + (I + \\frac{T}{2}A)] = 2(I - \\frac{T}{2}A)^{-1}$. "
    "By contrast, the lecture slides [1] evaluate $\\frac{z+1}{2}$ at the bilinear image of "
    "$s = 1\\ \\mathrm{rad/s}$, where $z = (1 + T/2)/(1 - T/2)$:"
)
M221_ZPLUS1 = (
    r"\frac{z+1}{2} = \frac{1}{2}\!\left(\frac{1+T/2}{1-T/2} + \frac{1-T/2}{1-T/2}\right)"
    r" = \frac{1}{2}\cdot\frac{2}{1-T/2} = \frac{1}{1-T/2}"
)

P221_WORKED_INTRO = (
    "For the worked numerical check of System 1 at $T = 0.001\\ \\mathrm{s}$, the half-step is "
    "$T/2 = 0.0005\\ \\mathrm{s}$, so the two matrix factors in Equation 1.4 are"
)
M221_SYS1_FACTORS = (
    r"I - \frac{T}{2}A = \begin{bmatrix}"
    r"1 & -0.0005 & 0 \\ -0.0015 & 1 & -0.0005 \\ 0 & -0.0005 & 1"
    r"\end{bmatrix},\quad "
    r"I + \frac{T}{2}A = \begin{bmatrix}"
    r"1 & 0.0005 & 0 \\ 0.0015 & 1 & 0.0005 \\ 0 & 0.0005 & 1"
    r"\end{bmatrix}"
)
P221_WORKED_DET = (
    "Expanding along the first row gives the determinant "
    "$\\det(I - \\frac{T}{2}A) = 1(1 - 2.5\\times 10^{-7}) + 0.0005(-0.0015) = 1 - 10^{-6} = 0.999999$. "
    "Because the determinant is nonzero, the inverse computed by Gauss-Jordan elimination in "
    "`MatInverse` is (to all 15 significant digits printed by the program)"
)
M221_SYS1_INV = (
    r"\left(I - \frac{T}{2}A\right)^{-1} = \begin{bmatrix}"
    r"1.00000075000075 & 0.0005000005000005 & 2.5000025000025\times 10^{-7} \\ "
    r"0.0015000015000015 & 1.000001000001 & 0.0005000005000005 \\ "
    r"7.5000075000075\times 10^{-7} & 0.0005000005000005 & 1.00000025000025"
    r"\end{bmatrix}"
)
P221_WORKED_MUL = (
    "Multiplying $(I - \\frac{T}{2}A)^{-1}$ by $(I + \\frac{T}{2}A)$ yields $A_d$, and multiplying "
    "it by $B = [1,\\, 1,\\, 3]^T$ yields the intermediate vector "
    "$[1.0005015005015,\\; 1.003001003001,\\; 3.0005015005015]^T$. Scaling that vector by "
    "$T = 0.001$ produces the standard bilinear $B_d$, whereas scaling by "
    "$T/(1 - T/2) = 0.001 / 0.9995 = 0.00100050025012506$ yields the lecture $B_d$ in Section 2.3.1. "
    "For the $2\\times 2$ System 2 at $T = 0.001\\ \\mathrm{s}$, "
    "$\\det(I - \\frac{T}{2}A) = 1 + 4(T/2)^2 = 1.000001$, so the closed-form $2\\times 2$ inverse is"
)
M221_SYS2_INV = (
    r"\left(I - \frac{T}{2}A\right)^{-1} = \frac{1}{1.000001}\begin{bmatrix}"
    r"1 & 0.0005 \\ -0.002 & 1"
    r"\end{bmatrix} = \begin{bmatrix}"
    r"0.999999000001 & 0.0004999995000005 \\ -0.001999998000002 & 0.999999000001"
    r"\end{bmatrix}"
)

P221_ARCH_NOTE = (
    "Every numerical function of `MPCModel.pas` is listed below in full with the exact line "
    "numbers of the file. Only the plain text formatters (`Fs`, `FmtG`, `FmtF`, `MatToText`, "
    "`ComplexToText`), the dimension checks (`ModelCopy`, `ModelOrder`, `CheckModel`), and the "
    "constant preset constructors (`ModelP1System1` through `SheetReferenceP1`) contain no "
    "numerical algorithms and are therefore kept in the source file without duplication. "
    "Basic allocation, copying, size checking, addition, subtraction, and scalar multiplication "
    "live at lines 190 to 281, followed by matrix multiplication (`MatMul`, triple loop with inner "
    "dimension check) and matrix transposition (`MatTranspose`) at lines 283 to 309."
)
P221_AFTER_MATINV = (
    "Right below `MatInverse`, `MPCModel.pas` implements the determinant (`MatDet`, Gaussian "
    "elimination with partial pivoting and sign flips), the infinity norm (`MatNormInf`, used as "
    "the pivot scale inside `MatInverse`, `MatExp`, `Eigenvalues`, and `ObserverGain2`), and the "
    "entrywise comparison metrics (`MatMaxAbsDiff`, `MatMaxRelDiff`)."
)
P221_MATEXP_INTRO = (
    "For zero-order hold discretisation (Equation 1.8) and the exact sampled continuous response, "
    "`MatExp` evaluates $e^M$ by scaling and squaring with a 20-term Taylor series [3]. Repeated "
    "halving ensures $\\|M/2^s\\|_\\infty \\le 0.5$, where $0.5^{21}/21! \\approx 9.3\\times 10^{-27}$ "
    "lies far below double-precision rounding (`2.22E-16`). `MatColumn` and `MatRow` extract "
    "single-column and single-row submatrices for $B$ and $C$ in Ho-Kalman."
)
P221_EIG_HELPERS_INTRO = (
    "For orders $n > 2$, `Eigenvalues` relies on complex arithmetic (`Cx` through `CAbs`), the "
    "Faddeev-LeVerrier characteristic polynomial recursion (`CharPoly`), Horner evaluation of "
    "the polynomial and its derivative (`PolyEval`, `PolyDerivEval`), Durand-Kerner simultaneous "
    "root iteration polished by three Newton steps (`PolyRoots`), and descending sorting "
    "(`SortComplex`)."
)

# Section 2.2.2: Ho-Kalman & one-sided Jacobi SVD derivation
P222_DERIV_1 = (
    "From Equation 2.4, the characteristic polynomial of $A$ is "
    "$\\det(sI - A) = s(s + 0.5) + 1 = s^2 + 0.5s + 1 = 0$, which matches "
    "$s^2 + 2\\zeta\\omega_n s + \\omega_n^2 = 0$ with $\\omega_n = 1\\ \\mathrm{rad/s}$, "
    "$\\zeta = 0.25$, and poles $s = -0.25 \\pm j\\sqrt{1 - 0.0625} = -0.25 \\pm 0.968246j$. "
    "When a discrete model $(A, B, C, D)$ starts at $x(0) = 0$ and receives a unit step "
    "$u(k) = 1$ for $k \\ge 0$, stepping Equation 1.9 gives $S(0) = D$, $S(1) = CB + D$, "
    "$S(2) = CAB + CB + D$, and in general"
)
M222_STEP_SUM = (
    r"S(k) = D + \sum_{j=0}^{k-1} C A^{j} B \quad\Longrightarrow\quad "
    r"g(k) = S(k) - S(k-1) = C A^{k-1} B \quad (k \ge 1)"
)
P222_DERIV_2 = (
    "Arranging $g(1), g(2), \\ldots$ into the $k\\times l$ Hankel matrix $H_{k,l}$ of Equation 1.11, "
    "the entry in row $i$ and column $j$ ($0$-based, $0 \\le i \\le k-1$, $0 \\le j \\le l-1$) is "
    "$g(i + j + 1) = C A^{i+j} B = (C A^i)(A^j B)$, which is exactly the inner product of row $i$ "
    "of $\\mathcal{O}_k$ and column $j$ of $\\mathcal{C}_l$. Shifting every index forward by one "
    "sample inserts a single copy of $A$ between the two factors:"
)
M222_SHIFT = (
    r"\left(H^{\uparrow}_{k,l}\right)_{i,j} = g(i+j+2) = C A^{i+j+1} B = (C A^i)\,A\,(A^j B)"
    r"\quad\Longrightarrow\quad H^{\uparrow}_{k,l} = \mathcal{O}_k\,A\,\mathcal{C}_l"
)
P222_DERIV_3 = (
    "Retaining the $n$ nonzero singular values of $H_{k,l} = U_1 \\Sigma_1 V_1^T$ with orthonormal "
    "columns ($U_1^T U_1 = I_n$, $V_1^T V_1 = I_n$) and choosing the balanced split "
    "$\\mathcal{O}_k = U_1 \\Sigma_1^{1/2}$ and $\\mathcal{C}_l = \\Sigma_1^{1/2} V_1^T$ "
    "(Equation 1.13), the left pseudoinverse of $\\mathcal{O}_k$ and the right pseudoinverse of "
    "$\\mathcal{C}_l$ simplify by direct substitution:"
)
M222_PINV = (
    r"\mathcal{O}_k^{+} = \left(\mathcal{O}_k^T \mathcal{O}_k\right)^{-1}\mathcal{O}_k^T"
    r" = \Sigma_1^{-1}\Sigma_1^{1/2}U_1^T = \Sigma_1^{-1/2}U_1^T,\qquad "
    r"\mathcal{C}_l^{+} = \mathcal{C}_l^T\left(\mathcal{C}_l \mathcal{C}_l^T\right)^{-1}"
    r" = V_1\Sigma_1^{-1/2}"
)
P222_DERIV_4 = (
    "Checking $\\mathcal{O}_k^{+}\\mathcal{O}_k = \\Sigma_1^{-1/2}(U_1^T U_1)\\Sigma_1^{1/2} = I_n$ "
    "and $\\mathcal{C}_l\\mathcal{C}_l^{+} = \\Sigma_1^{1/2}(V_1^T V_1)\\Sigma_1^{-1/2} = I_n$, "
    "multiplying $H^{\\uparrow}_{k,l} = \\mathcal{O}_k A \\mathcal{C}_l$ on the left by "
    "$\\mathcal{O}_k^{+}$ and on the right by $\\mathcal{C}_l^{+}$ isolates $A$ in Equation 1.14. "
    "The first block column of $\\mathcal{C}_l$ is $A^0 B = B$, the first block row of "
    "$\\mathcal{O}_k$ is $C A^0 = C$, and $D = S(0) = g(0)$ (Equation 1.15). Any invertible "
    "similarity transform $T$ gives an equivalent state basis $(T^{-1}AT, T^{-1}B, CT, D)$ with "
    "identical eigenvalues and identical Markov parameters."
)
P222_DERIV_JACOBI = (
    "To compute the SVD without an external library, `SVDJacobi` applies plane rotations in the "
    "$(p, q)$ column plane to the working copy $W$ of $H_{k,l}$ (so $W = H_{k,l}V$ after each "
    "sweep). Writing $a_p' = c\\,a_p - s\\,a_q$ and $a_q' = s\\,a_p + c\\,a_q$ with "
    "$c = \\cos\\theta$, $s = \\sin\\theta$, $\\alpha = a_p^T a_p$, $\\beta = a_q^T a_q$, and "
    "$\\gamma = a_p^T a_q$, enforcing orthogonality $(a_p')^T a_q' = 0$ gives"
)
M222_JACOBI = (
    r"(c^2 - s^2)\gamma + cs(\alpha - \beta) = 0"
    r"\;\Longrightarrow\; t^2 + 2\zeta t - 1 = 0,\qquad "
    r"t = \frac{s}{c} = \tan\theta,\quad \zeta = \frac{\beta - \alpha}{2\gamma}"
)
P222_DERIV_JACOBI_2 = (
    "Choosing the smaller root $t = \\operatorname{sign}(\\zeta)/(|\\zeta| + \\sqrt{1 + \\zeta^2})$ "
    "keeps $|\\theta| \\le \\pi/4$, avoids catastrophic cancellation when $|\\zeta|$ is large, "
    "and determines $c = 1/\\sqrt{1 + t^2}$ and $s = c\\,t$ (Equation 1.16). When all pairs "
    "satisfy $|\\gamma| \\le \\varepsilon\\sqrt{\\alpha\\beta}$, the column norms of $W$ are the "
    "singular values $\\sigma_j = \\|w_j\\|_2$ and $u_j = w_j / \\sigma_j$. For wide matrices "
    "($m < n$), the routine factorises $H^T = V \\Sigma U^T$ and swaps $U$ and $V$. Columns "
    "corresponding to zero singular values are completed by two passes of modified Gram-Schmidt "
    "orthogonalisation against the unit basis vectors."
)
P222_HOKALMANTEXT_INTRO = (
    "To save the full modelling process required by Problem 2, `HoKalmanText` serialises the step "
    "data, Markov parameters, both Hankel matrices, the SVD factors, the observability and "
    "controllability matrices, the realised model, its eigenvalues, and the maximum step error "
    "with 15 significant digits."
)

# Section 2.2.3: Observer gain Kob 2 x 2 exam-style derivation
P223_AFTER_EQ25 = (
    "Subtracting Equation 2.5 from $\\lambda I$ gives the $2\\times 2$ characteristic matrix"
)
M223_CHARMAT = (
    r"\lambda I - (A - K_{ob}C) = \begin{bmatrix}"
    r"\lambda - A_{11} + K_1 C_1 & -A_{12} + K_1 C_2 \\ "
    r"-A_{21} + K_2 C_1 & \lambda - A_{22} + K_2 C_2"
    r"\end{bmatrix}"
)
P223_EXP_DET = (
    "Taking the $2\\times 2$ determinant directly expands into two products:"
)
M223_DET_RAW = (
    r"\det\!\left(\lambda I - (A - K_{ob}C)\right)"
    r" = (\lambda - A_{11} + K_1 C_1)(\lambda - A_{22} + K_2 C_2)"
    r" - (-A_{12} + K_1 C_2)(-A_{21} + K_2 C_1)"
)
P223_EXP_CANCEL = (
    "Multiplying out both brackets shows that the nonlinear product $K_1 K_2 C_1 C_2$ appears "
    "with opposite signs and cancels identically:"
)
M223_DET_TERMS_1 = (
    r"p(\lambda) = \lambda^2 - (A_{11} + A_{22} - C_1 K_1 - C_2 K_2)\lambda"
)
M223_DET_TERMS_2 = (
    r"+ \left(A_{11}A_{22} - A_{11}C_2 K_2 - A_{22}C_1 K_1 + K_1 K_2 C_1 C_2\right)"
)
M223_DET_TERMS_3 = (
    r"- \left(A_{12}A_{21} - A_{12}C_1 K_2 - A_{21}C_2 K_1 + K_1 K_2 C_1 C_2\right)"
)
P223_AFTER_EQ26 = (
    "The desired error characteristic polynomial in Equation 1.19 expands to "
    "$\\lambda^2 - (p_1 + p_2)\\lambda + p_1 p_2$. Equating coefficients of $\\lambda^1$ and "
    "$\\lambda^0$ one by one gives the two linear scalar equations"
)
M223_SCALAR_1 = r"C_1 K_1 + C_2 K_2 = A_{11} + A_{22} - (p_1 + p_2) = \alpha"
M223_SCALAR_2 = (
    r"(C_1 A_{22} - C_2 A_{21}) K_1 + (A_{11} C_2 - A_{12} C_1) K_2"
    r" = (A_{11}A_{22} - A_{12}A_{21}) - p_1 p_2 = \beta"
)
P223_AFTER_EQ27 = (
    "Denoting the coefficient matrix by $M$ with $m_{21} = C_1 A_{22} - C_2 A_{21}$ and "
    "$m_{22} = A_{11} C_2 - A_{12} C_1$, expanding $\\det M$ proves that it equals the negative "
    "determinant of the observability matrix $\\mathcal{O} = [C;\\, CA]$:"
)
M223_DETM_1 = r"\det M = C_1(A_{11}C_2 - A_{12}C_1) - C_2(C_1 A_{22} - C_2 A_{21})"
M223_DETM_2 = r"\det M = C_1 C_2(A_{11} - A_{22}) - C_1^2 A_{12} + C_2^2 A_{21}"
M223_DETM_3 = (
    r"\det M = -\!\left[C_1(C_1 A_{12} + C_2 A_{22}) - C_2(C_1 A_{11} + C_2 A_{21})\right]"
    r" = -\det\begin{bmatrix} C \\ CA \end{bmatrix}"
)
P223_CRAMER_CONN = (
    "Hence $M$ is invertible if and only if the pair $(A, C)$ is observable (Equation 1.20). "
    "Applying Cramer's rule replaces the first and second columns of $M$ by $[\\alpha,\\, \\beta]^T$ "
    "to yield Equation 2.8."
)
P223_WORKED_NUM = (
    "For part (b), substituting $A_{11} = 1.201$, $A_{12} = -0.249$, $A_{21} = 0.249$, "
    "$A_{22} = 0.74$, $C_1 = -0.115$, $C_2 = -0.09$, $p_1 = 0.8$, and $p_2 = 0.7$ step by step gives"
)
M223_NUM_1A = (
    r"\operatorname{tr}(A) = 1.201 + 0.74 = 1.941,\qquad "
    r"\det(A) = (1.201)(0.74) - (-0.249)(0.249) = 0.950741"
)
M223_NUM_1B = (
    r"\alpha = 1.941 - (0.8 + 0.7) = 0.441,\qquad "
    r"\beta = 0.950741 - (0.8)(0.7) = 0.390741"
)
M223_NUM_2A = r"m_{21} = (-0.115)(0.74) - (-0.09)(0.249) = -0.0851 + 0.02241 = -0.06269"
M223_NUM_2B = r"m_{22} = (1.201)(-0.09) - (-0.249)(-0.115) = -0.10809 - 0.028635 = -0.136725"
M223_NUM_2C = r"\det M = (-0.115)(-0.136725) - (-0.09)(-0.06269) = 0.010081275"
M223_NUM_3A = (
    r"K_1 = \frac{(0.441)(-0.136725) - (-0.09)(0.390741)}{0.010081275}"
    r" = \frac{-0.025129035}{0.010081275} = -2.49264453156967"
)
M223_NUM_3B = (
    r"K_2 = \frac{(-0.115)(0.390741) - (-0.06269)(0.441)}{0.010081275}"
    r" = \frac{-0.017288925}{0.010081275} = -1.71495420966098"
)
P223_WORKED_CHECK = (
    "Checking back in $A - K_{ob}C$ gives trace $0.914345878869488 + 0.585654121130512 = 1.5$ "
    "(equal to $0.8 + 0.7$) and determinant $0.56$ (equal to $0.8 \\times 0.7$), confirming that "
    "both closed-loop error eigenvalues sit exactly at $0.8$ and $0.7$."
)

# Clean two-line splits for the five wide numbered equations inside 7098-twip 3-col middle cell
EQ_SPLIT_21_A = r"(z - 1)X = \frac{T}{2}A(z + 1)X + \frac{T}{2}B(z + 1)U"
EQ_SPLIT_21_B = r"zX\!\left(I - \frac{T}{2}A\right) = \left(I + \frac{T}{2}A\right)X + \frac{T}{2}(z + 1)BU"
EQ_SPLIT_23_A = r"\left.\frac{z+1}{2}\right|_{z=(1+T/2)/(1-T/2)} = \frac{1}{1-T/2} \;\Longrightarrow\; \frac{B_d^{\mathrm{lecture}}}{B_d^{\mathrm{standard}}} = \frac{1}{1-T/2}"
EQ_SPLIT_23_B = r"\frac{1}{1-T/2} = 1.0005003\ (T = 0.001\ \mathrm{s}),\qquad 1.0526316\ (T = 0.1\ \mathrm{s})"
EQ_SPLIT_26_A = r"\det\!\left(\lambda I - (A - K_{ob}C)\right) = \lambda^2 - (A_{11} + A_{22} - C_1 K_1 - C_2 K_2)\lambda"
EQ_SPLIT_26_B = r"+ \det A - (C_1 A_{22} - C_2 A_{21})K_1 - (A_{11}C_2 - A_{12}C_1)K_2"
EQ_SPLIT_27_A = r"\begin{bmatrix} C_1 & C_2 \\ C_1 A_{22} - C_2 A_{21} & A_{11}C_2 - A_{12}C_1 \end{bmatrix}\begin{bmatrix} K_1 \\ K_2 \end{bmatrix} = \begin{bmatrix} \alpha \\ \beta \end{bmatrix}"
EQ_SPLIT_27_B = r"\alpha = A_{11} + A_{22} - (p_1 + p_2),\qquad \beta = \det A - p_1 p_2"
EQ_SPLIT_29_A = r"A = \begin{bmatrix} 1.200862958 & -0.2486111663 \\ 0.2486111663 & 0.740742881 \end{bmatrix},\qquad B = \begin{bmatrix} -0.1151844059 \\ 0.09025049903 \end{bmatrix}"
EQ_SPLIT_29_B = r"C = \begin{bmatrix} -0.1151844059 & -0.09025049903 \end{bmatrix},\qquad D = 0"


# -------------------------------------------------------- FULL OMML MATRICES
# Problem 1 full matrices (15 significant digits from trial_summary.txt)
P1_MAT_INTRO = (
    "To display every discrete matrix with the full 15 significant digits produced by "
    "`MPCModel.pas`, the matrices of System 1 at $T = 0.001\\ \\mathrm{s}$ are written side by "
    "side below for the bilinear transformations (lecture Equation 1.5 and standard Equation 1.7 "
    "share identical $A_d$) and for the exact zero-order hold (Equation 1.8), with "
    "$C_d = [0\\ \\ 1\\ \\ 0]$ and $D_d = [0]$ in all cases:"
)
M_P1_S1_BILIN = (
    r"A_d^{\mathrm{bilin}} = \begin{bmatrix}"
    r"1.0000015000015 & 0.001000001000001 & 5.000005000005\times 10^{-7} \\ "
    r"0.003000003000003 & 1.000002000002 & 0.001000001000001 \\ "
    r"1.5000015000015\times 10^{-6} & 0.001000001000001 & 1.0000005000005"
    r"\end{bmatrix}"
)
M_P1_S1_BD = (
    r"B_d^{\mathrm{lec}} = \begin{bmatrix}"
    r"0.00100100200150225 \\ 0.00100350275437819 \\ 0.00300200250175238"
    r"\end{bmatrix},\quad "
    r"B_d^{\mathrm{std}} = \begin{bmatrix}"
    r"0.0010005015005015 \\ 0.001003001003001 \\ 0.0030005015005015"
    r"\end{bmatrix},\quad "
    r"B_d^{\mathrm{zoh}} = \begin{bmatrix}"
    r"0.00100050100016687 \\ 0.0010030006676668 \\ 0.00300050100016687"
    r"\end{bmatrix}"
)
M_P1_S1_ZOH = (
    r"A_d^{\mathrm{zoh}} = \begin{bmatrix}"
    r"1.0000015000005 & 0.0010000006666668 & 5.00000166666689\times 10^{-7} \\ "
    r"0.0030000020000004 & 1.00000200000067 & 0.0010000006666668 \\ "
    r"1.50000050000007\times 10^{-6} & 0.0010000006666668 & 1.00000050000017"
    r"\end{bmatrix}"
)

P1_MAT_S2_INTRO = (
    "For System 2 ($A = [0,\\, 1;\\, -4,\\, 0]$, $B = [0,\\, 1]^T$, $C = [0,\\, 1]$), the full "
    "15-digit discrete matrices at the sheet interval $T = 0.001\\ \\mathrm{s}$ and at the "
    "coarser interval $T = 0.1\\ \\mathrm{s}$ (used inside the reference simulator `MPC.exe`) are:"
)
M_P1_S2_001 = (
    r"A_d^{\mathrm{bilin}}(0.001) = \begin{bmatrix}"
    r"0.999998000002 & 0.000999999000001 \\ "
    r"-0.003999996000004 & 0.999998000002"
    r"\end{bmatrix},\quad "
    r"B_d^{\mathrm{lec}} = \begin{bmatrix}"
    r"5.00249624812907\times 10^{-7} \\ 0.00100049924962581"
    r"\end{bmatrix}"
)
M_P1_S2_001_ZOH = (
    r"A_d^{\mathrm{zoh}}(0.001) = \begin{bmatrix}"
    r"0.999998000000667 & 0.000999999333333467 \\ "
    r"-0.00399999733333387 & 0.999998000000667"
    r"\end{bmatrix},\quad "
    r"B_d^{\mathrm{zoh}} = \begin{bmatrix}"
    r"4.99999833333356\times 10^{-7} \\ 0.000999999333333467"
    r"\end{bmatrix}"
)
M_P1_S2_001_STD = (
    r"B_d^{\mathrm{std}}(0.001) = \begin{bmatrix}"
    r"4.999995000005\times 10^{-7} \\ 0.000999999000001"
    r"\end{bmatrix},\qquad "
    r"B_d^{\mathrm{std}}(0.1) = \begin{bmatrix}"
    r"0.00495049504950495 \\ 0.099009900990099"
    r"\end{bmatrix}"
)
M_P1_S2_01 = (
    r"A_d^{\mathrm{bilin}}(0.1) = \begin{bmatrix}"
    r"0.98019801980198 & 0.099009900990099 \\ "
    r"-0.396039603960396 & 0.98019801980198"
    r"\end{bmatrix},\quad "
    r"B_d^{\mathrm{lec}}(0.1) = \begin{bmatrix}"
    r"0.00521104742053153 \\ 0.104220948410631"
    r"\end{bmatrix}"
)
M_P1_S2_01_ZOH = (
    r"A_d^{\mathrm{zoh}}(0.1) = \begin{bmatrix}"
    r"0.980066577841242 & 0.0993346653975306 \\ "
    r"-0.397338661590122 & 0.980066577841242"
    r"\end{bmatrix},\quad "
    r"B_d^{\mathrm{zoh}}(0.1) = \begin{bmatrix}"
    r"0.00498335553968959 \\ 0.0993346653975306"
    r"\end{bmatrix}"
)

# Problem 1 trial prose
P1_TRIAL_PROSE_1 = (
    "To quantify the effect of the sampling time $T$ and the choice of discretisation formula, "
    "a sweep was run across eight values of $T$ from $0.0001\\ \\mathrm{s}$ to $0.2\\ \\mathrm{s}$ "
    "for System 1 over $t \\in [0, 3]\\ \\mathrm{s}$ (Table 2.2) and across nine values from "
    "$0.0002\\ \\mathrm{s}$ to $0.5\\ \\mathrm{s}$ for System 2 over $t \\in [0, 10]\\ \\mathrm{s}$ "
    "(Table 2.3), executing the unmodified unit `MPCModel.pas` via Free Pascal. Two theoretical "
    "singularity limits were also verified explicitly: calling `Discretise` on System 1 at "
    "$T = 1.0\\ \\mathrm{s}$ raises an `EMPCError` because $s = 2/T = 2\\ \\mathrm{rad/s}$ is an "
    "eigenvalue of $A$ (making $I - \\frac{T}{2}A$ singular), and calling the lecture formula at "
    "$T = 2.0\\ \\mathrm{s}$ is blocked because the denominator $1 - T/2$ vanishes."
)
P1_TRIAL_PROSE_2 = (
    "Figure 2.4 shows the resulting error scaling directly. For System 1, the standard bilinear "
    "step error decreases quadratically as $O(T^2)$ (roughly $2T^2$, reaching $2.01\\times 10^{-8}$ "
    "at $T = 0.0001\\ \\mathrm{s}$), whereas the lecture formula decays only linearly as $O(T)$ "
    "along the asymptote $T/2$ because of the factor $1/(1 - T/2)$ in Equation 2.3. ZOH matches "
    "the exact continuous step response to machine precision at every sampling instant. For "
    "System 2, every bilinear pole keeps $|z| = 1$ to machine precision across the full sweep, "
    "but frequency warping lowers the discrete oscillation frequency $\\omega_d = \\angle z / T$ "
    "from $2.0000\\ \\mathrm{rad/s}$ down to $1.9934\\ \\mathrm{rad/s}$ ($-0.33\\%$) at "
    "$T = 0.1\\ \\mathrm{s}$, $1.9740\\ \\mathrm{rad/s}$ ($-1.30\\%$) at $T = 0.2\\ \\mathrm{s}$, "
    "and $1.8546\\ \\mathrm{rad/s}$ ($-7.27\\%$) at $T = 0.5\\ \\mathrm{s}$. At "
    "$T = 0.2\\ \\mathrm{s}$ (Figure 2.4d), both bilinear curves lag slightly in phase relative "
    "to ZOH and $0.5\\sin 2t$, while the lecture bilinear peak rises by $+11.1\\%$ to $0.5555$ "
    "(equal to $0.5 / 0.9$). Note also that in Table 2.2 the lecture impulse error appears slightly "
    "smaller than the standard one only because the $+T/2$ gain offset partially cancels the "
    "one-sample pulse-delay error $O(T)$ of a rectangular pulse of area $1$."
)

# Problem 2 full intermediate matrices
P2_MAT_INTRO = (
    "Every intermediate matrix generated by `HoKalman` for the default run ($T = 0.1\\ \\mathrm{s}$, "
    "$N = 40$ samples, lecture bilinear data, $H_{4,4}$) is written out explicitly below with 10 "
    "significant digits (the full 15-digit entries are exported by `HoKalmanText` into "
    "`Data/hokalman_process_data.dat`). First, Table 2.4 lists the opening 11 step samples $S(k)$ "
    "and Markov parameters $g(k) = S(k) - S(k-1)$ from the analytic discrete plant "
    "$A_d = [0.995133819951338,\\; 0.097323600973236;\\; -0.097323600973236,\\; 0.94647201946472]$, "
    "$B_d = [0.00512229478806505;\\; 0.102445895761301]$."
)
M_P2_H = (
    r"H_{4,4} = \begin{bmatrix}"
    r"0.0051222948 & 0.0150677723 & 0.0243826399 & 0.0330069287 \\ "
    r"0.0150677723 & 0.0243826399 & 0.0330069287 & 0.0408903087 \\ "
    r"0.0243826399 & 0.0330069287 & 0.0408903087 & 0.0479921101 \\ "
    r"0.0330069287 & 0.0408903087 & 0.0479921101 & 0.0542812485"
    r"\end{bmatrix}"
)
M_P2_HUP = (
    r"H^{\uparrow}_{4,4} = \begin{bmatrix}"
    r"0.0150677723 & 0.0243826399 & 0.0330069287 & 0.0408903087 \\ "
    r"0.0243826399 & 0.0330069287 & 0.0408903087 & 0.0479921101 \\ "
    r"0.0330069287 & 0.0408903087 & 0.0479921101 & 0.0542812485 \\ "
    r"0.0408903087 & 0.0479921101 & 0.0542812485 & 0.0597360615"
    r"\end{bmatrix}"
)
P2_SVD_FACTORS_CONN = (
    "Six sweeps of one-sided Jacobi SVD (`SVDJacobi`) decompose $H_{4,4} = U \\Sigma V^T$ into"
)
M_P2_U = (
    r"U = \begin{bmatrix}"
    r"-0.3101806257 & -0.7848899142 & -0.5364101062 & -8.008\times 10^{-17} \\ "
    r"-0.4329058851 & -0.3323591239 & 0.7366459690 & -0.3993527560 \\ "
    r"-0.5454459164 & 0.1013853421 & 0.1670558071 & 0.8150473128 \\ "
    r"-0.6472010711 & 0.5130363027 & -0.3764429193 & -0.4197800069"
    r"\end{bmatrix}"
)
M_P2_SIGMA = (
    r"\Sigma = \operatorname{diag}\!\left("
    r"0.137898022342609,\; 0.0132215303734988,\; "
    r"1.45264\times 10^{-17},\; 3.87903\times 10^{-19}"
    r"\right)"
)
M_P2_V = (
    r"V = \begin{bmatrix}"
    r"-0.3101806257 & 0.7848899142 & -0.3361561260 & -0.4180129915 \\ "
    r"-0.4329058851 & 0.3323591239 & 0.1504323167 & 0.8243179153 \\ "
    r"-0.5454459164 & -0.1013853421 & 0.7398391524 & -0.3805887457 \\ "
    r"-0.6472010711 & -0.5130363027 & -0.5630339294 & -0.0302872928"
    r"\end{bmatrix}"
)
P2_OKCL_CONN = (
    "Because $H_{4,4}$ is real symmetric, the first two columns of $V$ equal the first two columns "
    "of $U$ up to a sign ($+1$ for column 1, $-1$ for column 2, reflecting one positive and one "
    "negative eigenvalue of $H_{4,4}$). Truncating to $n = 2$ gives $\\mathcal{O}_4 = U_1 \\Sigma_1^{1/2}$ "
    "and $\\mathcal{C}_4 = \\Sigma_1^{1/2} V_1^T$:"
)
M_P2_OK = (
    r"\mathcal{O}_4 = \begin{bmatrix}"
    r"-0.1151844059 & -0.09025049903 \\ "
    r"-0.1607579683 & -0.03821628517 \\ "
    r"-0.2025492846 & 0.01165778480 \\ "
    r"-0.2403356776 & 0.05899143497"
    r"\end{bmatrix}"
)
M_P2_CL = (
    r"\mathcal{C}_4 = \begin{bmatrix}"
    r"-0.1151844059 & -0.1607579683 & -0.2025492846 & -0.2403356776 \\ "
    r"0.09025049903 & 0.03821628517 & -0.01165778480 & -0.05899143497"
    r"\end{bmatrix}"
)
P2_ALT_MODELS_CONN = (
    "Applying Equations 1.14 and 1.15 yields the lecture-data realisation in Equation 2.9 "
    "(15 significant digits: $A_{11} = 1.20086295841998$, $A_{12} = -0.248611166305725$, "
    "$A_{21} = 0.248611166305725$, $A_{22} = 0.740742880996077$, $B_1 = C_1 = -0.115184405900026$, "
    "$B_2 = -C_2 = 0.0902504990261936$). For direct comparison at the same $T = 0.1\\ \\mathrm{s}$, "
    "the standard bilinear and exact ZOH data yield"
)
M_P2_STD_ZOH = (
    r"\hat{A}_{\mathrm{std}} = \hat{A}_{\mathrm{lec}},\quad "
    r"\hat{B}_{\mathrm{std}} = \begin{bmatrix}-0.1122678716 \\ 0.0879653054\end{bmatrix},\qquad "
    r"\hat{A}_{\mathrm{zoh}} = \begin{bmatrix}"
    r"1.2005724909 & -0.2484192566 \\ 0.2484192566 & 0.7409109439"
    r"\end{bmatrix},\quad "
    r"\hat{B}_{\mathrm{zoh}} = \begin{bmatrix}-0.1124801749 \\ 0.0879668957\end{bmatrix}"
)
P2_TRAIN1_CONN = (
    "As an independent verification of `SVDJacobi` against the reference `svdku1.dat` file "
    "(3x3 matrix `train1.dat` given by $[-6,\\, 3,\\, 4;\\; 4,\\, 5,\\, 1;\\; 1,\\, 1,\\, 1]$), "
    "five Jacobi sweeps return $\\sigma = (7.8913086475,\\; 6.5740839105,\\; 0.7132100447)$ "
    "(matching `svdku1.dat` to 6 decimals after sorting descending, with reconstruction residual "
    "below $10^{-13}$ and orthogonality error below $10^{-14}$):"
)
M_P2_TRAIN1 = (
    r"U_{\mathrm{train}} = \begin{bmatrix}"
    r"-0.967505 & -0.250314 & -0.035735 \\ "
    r"0.251500 & -0.938082 & -0.238223 \\ "
    r"0.026108 & -0.239470 & 0.970553"
    r"\end{bmatrix},\quad "
    r"V_{\mathrm{train}} = \begin{bmatrix}"
    r"0.866414 & -0.378747 & 0.325389 \\ "
    r"-0.205150 & -0.864123 & -0.459569 \\ "
    r"-0.455236 & -0.331424 & 0.826389"
    r"\end{bmatrix}"
)

# Problem 2 expanded trial prose
P2_HANKEL_PROSE = (
    "Table 2.5 extends the Hankel size trial up to $16\\times 16$ and includes four rectangular "
    "matrices ($4\\times 6$, $6\\times 4$, $4\\times 8$, $8\\times 4$). Wide shapes ($k < l$) "
    "exercise the transpose branch of `SVDJacobi` (lines 1086 to 1102). Transpose pairs such as "
    "$4\\times 6$ and $6\\times 4$ yield identical singular values ($0.205606$ and $0.019106$), "
    "swap the off-diagonal magnitudes of $A$ ($-0.2539, 0.1544$ against $-0.1544, 0.2539$), and "
    "swap $|B|$ with $|C|$, confirming $H_{l,k} = H_{k,l}^T$ duality while preserving the "
    "eigenvalues to within $1.8\\times 10^{-15}$. Forcing the model order manually on the clean "
    "$H_{4,4}$ data shows why order selection matters: forcing $n = 1$ truncates $A$ to its "
    "scalar top-left entry $\\hat{A} = [1.200862958]$, which is **unstable** ($|z| > 1$) and "
    "produces a maximum step error of $81.70$ (RMSE $22.98$) over 40 samples, because only the "
    "off-diagonal coupling $\\pm 0.2486$ with $A_{22} = 0.7407$ pulls the complex poles inside "
    "the unit circle. Forcing $n = 3$ or $n = 4$ is rejected cleanly by the guard "
    "$\\sigma_n \\le n\\,\\varepsilon\\,\\sigma_1$ (line 1278)."
)
P2_METHT_PROSE = (
    "Table 2.6 sweeps both the sampling time ($T = 0.02$ to $0.5\\ \\mathrm{s}$) and the data "
    "generator (`lecture`, `standard`, `zoh`) on $H_{4,4}$ ($N = 60$). Notice that at every $T$, "
    "lecture bilinear and standard bilinear produce the exact same state matrix $\\hat{A}$ to "
    "15 digits, while $\\hat{B}$ and $\\hat{C}$ are both larger by $1/\\sqrt{1 - T/2}$ under the "
    "lecture formula because the balanced SVD splits the static gain factor $1/(1 - T/2)$ equally "
    "between $\\mathcal{O}_k$ and $\\mathcal{C}_l$."
)
P2_PLANTS_PROSE = (
    "To verify generality beyond the single plant of Equation 2.4, Table 2.7 and Figure 2.7a "
    "test Ho-Kalman ($H_{6,6}$, $T = 0.1\\ \\mathrm{s}$, $N = 60$) across five continuous plants: "
    "the default underdamped plant ($\\zeta = 0.25$), the undamped System 2 of Problem 1 "
    "($\\zeta = 0$, $\\omega_n = 2\\ \\mathrm{rad/s}$), a critically damped plant ($a_1 = 2, a_0 = 1$), "
    "an overdamped plant ($a_1 = 3, a_0 = 2$), and a third-order plant "
    "$x''' + 6x'' + 11x' + 6x = 6u$ (poles $s = -1, -2, -3$). Every case detects the true order "
    "automatically and reproduces the step response to better than $1.1\\times 10^{-13}$. The "
    "third-order lecture realisation recovers exact bilinear poles $19/21 = 0.904762$, "
    "$9/11 = 0.818182$, and $17/23 = 0.739130$ from the $3\\times 3$ matrices"
)
M_P2_THIRD_AB = (
    r"\hat{A}_3 = \begin{bmatrix}"
    r"1.1144817 & -0.2014169 & 0.0350563 \\ "
    r"0.2014169 & 0.9088166 & -0.2715992 \\ "
    r"0.0350563 & 0.2715992 & 0.4387759"
    r"\end{bmatrix},\qquad "
    r"\hat{B}_3 = \begin{bmatrix}-0.1017292 \\ 0.1010646 \\ -0.0324648\end{bmatrix}"
)
M_P2_THIRD_C = (
    r"\hat{C}_3 = \begin{bmatrix}-0.1017292 & -0.1010646 & -0.0324648\end{bmatrix},\qquad \hat{D}_3 = 0"
)
P2_NOISE_PROSE_1 = (
    "In practical biomedical or process identification, measured step responses contain sensor "
    "noise. To test noise sensitivity without modifying `MPCModel.pas`, deterministic zero-mean "
    "Gaussian noise $e_k \\sim \\mathcal{N}(0, \\sigma_n^2)$ (SplitMix64 PRNG with Box-Muller "
    "transform, seed `20261207`) was added to samples $k = 1, \\ldots, 79$ of the lecture bilinear "
    "step response ($N = 80$, $T = 0.1\\ \\mathrm{s}$, $S(0) = 0$ unchanged). Because the Markov "
    "parameters are first differences $g(k) = S(k) - S(k-1)$, uncorrelated step noise of standard "
    "deviation $\\sigma_n$ becomes correlated noise of standard deviation $\\sqrt{2}\\,\\sigma_n$ "
    "in $g(k)$, lifting all tail singular values $\\sigma_3, \\sigma_4, \\ldots$ from $10^{-17}$ "
    "to order $\\sigma_n\\sqrt{k}$ (Figure 2.8a and Table 2.8)."
)
P2_NOISE_PROSE_2 = (
    "Two consequences stand out in Table 2.8. First, the noise-free threshold `tol = 1E-8` "
    "immediately fails on even tiny noise ($\\sigma_n = 10^{-6}$), selecting the full Hankel "
    "rank ($n = k$) as the model order; raising the threshold to $0.05$ restores $n = 2$ up to "
    "$\\sigma_n = 10^{-3}$. Second, forcing $n = 4$ on noisy $H_{8,8}$ ($\\sigma_n = 10^{-3}$) "
    "introduces a spurious negative-real-part complex pole pair at $-0.7699 \\pm 0.5624j$ "
    "($|z| = 0.9534$) and more than doubles the clean-step RMSE from $0.0683$ ($n = 2$) to "
    "$0.1453$ ($n = 4$, Figure 2.8c). To ensure these conclusions do not depend on a single noise "
    "realisation, Table 2.9 and Figure 2.8b report a 20-trial Monte Carlo experiment (seeds "
    "`20261200 + 1009 * trial`). Increasing the square Hankel size from $4\\times 4$ to "
    "$16\\times 16$ cuts the mean clean-step RMSE by a factor of $336$ at $\\sigma_n = 10^{-4}$ "
    "($0.3119$ to $0.00093$), eliminates the frequent unstable-pole blow-ups seen on $H_{4,4}$ "
    "at $\\sigma_n = 10^{-3}$ (mean RMSE $99.87$ down to $0.00942$), and recovers a stable model "
    "even at $\\sigma_n = 10^{-2}$ (mean pole error $0.0190$, mean RMSE $0.1672$). The mechanism "
    "is visible in Figure 2.7b: as $k = l$ grows from $4$ to $16$, the second signal singular "
    "value $\\sigma_2$ rises $16.1$-fold ($0.01322$ to $0.21336$), whereas the noise singular "
    "value $\\sigma_3$ grows only $3.4$-fold (approximately $\\sqrt{k}$), multiplying the "
    "signal-to-noise ratio $\\sigma_2 / \\sigma_3$ by almost five."
)

# Problem 3 full matrices & trial prose
P3_MAT_INTRO = (
    "For the plant of the problem sheet ($A$, $B$, $C$ to 3 decimals) and desired poles "
    "$p_1 = 0.8$, $p_2 = 0.7$, the observability matrix $\\mathcal{O}$, coefficient matrix $M$, "
    "correction term $K_{ob}C$, and closed-loop error matrix $A - K_{ob}C$ computed by "
    "`ObserverGain2` (to full precision) are"
)
M_P3_OM = (
    r"\mathcal{O} = \begin{bmatrix} C \\ CA \end{bmatrix} = \begin{bmatrix}"
    r"-0.115 & -0.09 \\ -0.160525 & -0.037965"
    r"\end{bmatrix},\qquad "
    r"M = \begin{bmatrix}"
    r"-0.115 & -0.09 \\ -0.06269 & -0.136725"
    r"\end{bmatrix}"
)
M_P3_KOB = (
    r"\det\mathcal{O} = -0.010081275,\quad \det M = 0.010081275,\quad "
    r"K_{ob} = \begin{bmatrix}-2.49264453156967 \\ -1.71495420966098\end{bmatrix}"
)
M_P3_AERR = (
    r"K_{ob}C = \begin{bmatrix}"
    r"0.286654121130512 & 0.224338007841270 \\ "
    r"0.197219734111013 & 0.154345878869488"
    r"\end{bmatrix},\quad "
    r"A - K_{ob}C = \begin{bmatrix}"
    r"0.914345878869488 & -0.473338007841270 \\ "
    r"0.0517802658889873 & 0.585654121130512"
    r"\end{bmatrix}"
)
P3_DEADBEAT_NOTE = (
    "For the deadbeat placement $p_1 = p_2 = 0$ ($K_{ob} = [-17.836685835869,\\; 1.22465412361036]^T$), "
    "the error matrix becomes nilpotent of index $2$, meaning $(A - K_{ob}C)^2 = 0$ up to double-precision rounding:"
)
M_P3_DEADBEAT = (
    r"(A - K_{ob}C)_{\mathrm{db}} = \begin{bmatrix}"
    r"-0.8502188711 & -1.8543017252 \\ 0.3898352242 & 0.8502188711"
    r"\end{bmatrix},\quad "
    r"(A - K_{ob}C)_{\mathrm{db}}^2 = \begin{bmatrix}"
    r"-1.14\times 10^{-16} & -2.27\times 10^{-16} \\ 6.70\times 10^{-17} & 3.77\times 10^{-17}"
    r"\end{bmatrix}"
)
P3_TRIAL_PROSE = (
    "Table 2.10 expands the pole-placement study to nine regimes, adding the default poles of the "
    "reference simulator (`0.872, 0.851`), a repeated pole (`0.75, 0.75`), negative real poles "
    "(`-0.4, -0.5`, producing sign-alternating transients with initial overshoot $2.78$), and an "
    "unstable pole (`1.05, 0.80`, causing unbounded divergence). To expose the practical limit of "
    "aggressive pole placement, the last two columns inject pure Gaussian output sensor noise "
    "$v(k) \\sim \\mathcal{N}(0, \\sigma_v^2)$ with $\\sigma_v = 10^{-3}$ (seed `20261209`, zero "
    "initial state error $x(0) = \\hat{x}(0) = 0$ so no initial transient contaminates the window "
    "$k = 50, \\ldots, 200$). As shown in Figure 2.11b, moving the poles closer to the origin speeds "
    "up convergence from $50$ samples (`0.872, 0.851`) to $2$ samples (deadbeat), but raises "
    "$\\|K_{ob}\\|_2$ from $1.50$ to $17.88$ and multiplies the steady-state noise amplification "
    "ratio $\\mathrm{RMSE}/\\sigma_v$ from $2.52$ to $25.21$ (and $90.92$ for the alternating pair "
    "`-0.4, -0.5`). The sheet poles `(0.8, 0.7)` balance a $25$-sample settling time against a "
    "modest $4.30\\times$ noise gain."
)
P3_PLANTS_PROSE = (
    "Table 2.11 verifies `ObserverGain2` across five observable $2\\times 2$ plants: the rounded "
    "sheet plant, the unrounded $H_{4,4}$ and $H_{8,8}$ Ho-Kalman models, the ZOH $H_{4,4}$ model, "
    "and the discrete pendulum from the lecture slides [1] ($p_1 = 0.1, p_2 = 0.2$). Every pole "
    "matches the target to better than $6\\times 10^{-16}$. Notice that `H4x4 exact` and `H8x8 "
    "lecture` share the exact same $\\det \\mathcal{O} = -0.0101065667546$, $\\alpha$, and "
    "$\\beta$ because their coordinate transformation has unit determinant, yet their gain vectors "
    "$K_{ob}$ differ (`[-2.492, -1.712]` against `[-2.016, -0.886]`) because $K_{ob}$ transforms "
    "with the state basis. Three additional checks confirmed theory directly: (1) varying the step "
    "amplitude across $u = 0, 1, 5$ left $\\|e(10)\\| = 0.202050040360906$, "
    "$\\|e(20)\\| = 0.024440071424354$, and $\\|e(30)\\| = 0.002702013446577$ identical to 15 "
    "digits, confirming the separation principle (error Equation 1.18 is independent of $u$); "
    "(2) an unobservable diagonal plant $A = \\operatorname{diag}(0.5, 0.6)$, $C = [1,\\, 0]$ is "
    "rejected with $\\det \\mathcal{O} = 0$; and (3) driving the unrounded $H_{4,4}$ plant while "
    "running the observer on the 3-decimal rounded sheet matrices leaves a persistent steady-state "
    "mismatch error of $\\max \\|x - \\hat{x}\\| = 0.01549$ ($k = 50, \\ldots, 100$)."
)

# Section 2.3.5 Master parameter register
P235_INTRO = (
    "Table 2.13 collects every model matrix, sampling time, sample count, Hankel dimension, "
    "order rule, noise seed, pole pair, and initial condition used across Sections 2.3.1 to 2.3.4 "
    "so that any trial can be reproduced either in the Delphi program or through `trial_a4.dpr`."
)

# Section 2.4 extra discussion paragraphs
P24_ADD_1 = (
    "The expanded sampling-time sweep clarifies a key numerical distinction between the two "
    "bilinear conventions. Although both preserve stability boundaries and exhibit the identical "
    "frequency warping $\\omega_d = (2/T)\\arctan(\\omega T / 2)$, the standard bilinear form is "
    "second-order accurate ($O(T^2)$) for step inputs whereas the lecture factor $1/(1 - T/2)$ "
    "reduces the step accuracy to first order ($O(T)$). At $T = 0.001\\ \\mathrm{s}$ that penalty "
    "is only $0.05\\%$, which is visually imperceptible, but at $T = 0.2\\ \\mathrm{s}$ it creates "
    "an $11.1\\%$ amplitude inflation on System 2 and a $20.6\\%$ error on System 1 against "
    "$8.6\\%$ for the standard form. In addition, the singularity checks confirm two distinct "
    "breakdown points: $T = 2/\\lambda_{\\max}(A) = 1.0\\ \\mathrm{s}$ is inherent to any bilinear "
    "map on an unstable mode, whereas $T = 2.0\\ \\mathrm{s}$ is an artefact of the factor "
    "$1 - T/2$ in the lecture formula."
)
P24_ADD_2 = (
    "The noise trials expose the main limitation of classical Ho-Kalman realisation from raw "
    "step data. Because taking first differences $g(k) = S(k) - S(k-1)$ amplifies white noise by "
    "$\\sqrt{2}$ and creates a flat singular-value floor of order $\\sigma_n\\sqrt{k}$, a tight "
    "relative tolerance (`1E-8`) selects spurious full-rank models on any realistic measurement. "
    "Two practical remedies emerge directly from the experiments: first, choose a tolerance tied "
    "to the noise floor (or inspect the spectral knee in $\\log_{10}\\sigma_i$); second, use a "
    "larger Hankel window ($k = l = 12$ to $16$ instead of $4$) so that the signal singular "
    "value $\\sigma_2$ grows faster than the $\\sqrt{k}$ noise floor. Even in noise-free data, "
    "under-estimating the order ($n = 1$) can yield an unstable reduced model ($\\hat{A} = 1.2009$) "
    "from a stable plant. In Problem 3, the sensor-noise sweep demonstrates the classical "
    "Luenberger observer trade-off: placing poles closer to zero cuts deterministic settling time "
    "sharply, but boosts $\\|K_{ob}\\|_2$ and amplifies output sensor noise up to $25.2\\times$ "
    "for the deadbeat design and $90.9\\times$ for alternating negative poles. Furthermore, the "
    "3-decimal rounding on the sheet plant introduces a $0.0155$ steady-state bias whenever the "
    "observer model differs from the true plant."
)


# ------------------------------------------------------------ TABLE BUILDERS
def build_tables():
    """Return dict of table specs: (headers, rows, col_weights, aligns)."""
    out = {}

    # Table 2.2: P1 System 1 T sweep
    r1 = load_csv("trial_p1_tsweep_sys1.csv")
    t22_rows = []
    for r in r1:
        if r["T_s"] not in ("0.0001", "0.001", "0.01", "0.05", "0.1", "0.2"):
            continue
        t22_rows.append([
            r["T_s"],
            r["method"],
            r["N"],
            fmt_sig(r["gain_factor"], 6),
            fmt_sig(r["z_max"], 8),
            fmt_fix(r["y_step_3s"], 3),
            "0" if float(r["rel_err_step_3s"]) == 0 else fmt_sig(r["rel_err_step_3s"], 3),
            fmt_fix(r["y_pulse_area1_3s"], 2),
            fmt_sig(r["y_pulse_unit_3s"], 4),
        ])
    out["T22"] = (
        ["T (s)", "Method", "N", "1/(1-T/2)", "z_max", "y_step(3 s)", "Rel. err.", "Pulse/T(3 s)", "Unit p.(3 s)"],
        t22_rows,
        [0.75, 0.9, 0.65, 0.95, 1.15, 1.0, 0.95, 1.05, 0.95],
        ["right", "left", "right", "right", "right", "right", "right", "right", "right"],
    )

    # Table 2.3: P1 System 2 T sweep
    r2 = load_csv("trial_p1_tsweep_sys2.csv")
    t23_rows = []
    for r in r2:
        if r["T_s"] not in ("0.0002", "0.001", "0.01", "0.05", "0.1", "0.2", "0.5"):
            continue
        warp_pct = 100.0 * float(r["warp_rel_err"])
        t23_rows.append([
            r["T_s"],
            r["method"],
            r["N"],
            fmt_sig(r["angle_rad"], 6),
            fmt_fix(r["omega_d"], 5),
            "0.00%" if abs(warp_pct) < 1e-7 else f"{warp_pct:+.4f}%",
            fmt_fix(r["step_peak"], 5),
            "0" if float(r["max_err_step"]) == 0 else fmt_sig(r["max_err_step"], 3),
            fmt_sig(r["max_err_imp_k1"], 3),
        ])
    out["T23"] = (
        ["T (s)", "Method", "N", "angle(z) (rad)", "w_d (rad/s)", "Warp err.", "Step peak", "Max step err.", "Max imp. err."],
        t23_rows,
        [0.72, 0.88, 0.65, 1.12, 0.98, 0.92, 0.9, 1.0, 1.0],
        ["right", "left", "right", "right", "right", "right", "right", "right", "right"],
    )

    # Table 2.4: P2 S(0..10) and g(0..10) full 15 digits
    summ = (DATA_DIR / "trial_summary.txt").read_text(encoding="utf-8")
    t24_rows = []
    for m in re.finditer(r"^\s*k=(\d+)\s+S=([^\s]+)\s+g=([^\s]+)\s*$", summ, re.M):
        t24_rows.append([m.group(1), f"{int(m.group(1)) * 0.1:.1f}", m.group(2), m.group(3)])
    out["T24"] = (
        ["k", "t = kT (s)", "Step sample S(k) (15 digits)", "Markov g(k) = S(k) - S(k-1) (15 digits)"],
        t24_rows,
        [0.5, 0.9, 2.7, 2.7],
        ["center", "right", "right", "right"],
    )

    # Table 2.5 (replaces old Table 2.2): Square + rectangular Hankel sizes
    rh = load_csv("trial_p2_hankel_size.csv")
    t25_rows = []
    for r in rh:
        s3 = "none" if not r["sigma3"] else fmt_sig(r["sigma3"], 2)
        t25_rows.append([
            f"{r['k']}x{r['l']}",
            r["shape"],
            r["sweeps"],
            fmt_fix(r["sigma1"], 6),
            fmt_fix(r["sigma2"], 6),
            s3,
            f"{float(r['A11']):.4f}, {float(r['A12']):.4f}, {float(r['A21']):.4f}, {float(r['A22']):.4f}",
            f"{float(r['B1']):.4f}, {float(r['B2']):.4f}",
            fmt_sig(r["max_step_err"], 2),
        ])
    out["T25"] = (
        ["k x l", "Shape", "Sw.", "sigma_1", "sigma_2", "sigma_3", "A11, A12, A21, A22", "B1, B2", "Max err."],
        t25_rows,
        [0.65, 0.65, 0.42, 0.86, 0.86, 0.78, 2.25, 1.15, 0.78],
        ["center", "left", "center", "right", "right", "right", "right", "right", "right"],
    )

    # Table 2.6: P2 method x T sweep
    rm = load_csv("trial_p2_methods_T.csv")
    t26_rows = []
    for r in rm:
        t26_rows.append([
            r["T_s"],
            r["method"],
            fmt_fix(r["dc_gain"], 5),
            fmt_sig(r["sigma1"], 5),
            fmt_sig(r["sigma2"], 5),
            f"{float(r['A11']):.4f}, {float(r['A12']):.4f}, {float(r['A22']):.4f}",
            f"{float(r['B1']):.4f}, {float(r['B2']):.4f}",
            f"{float(r['eig_re']):.6f} +/- {float(r['eig_im']):.6f}j",
            fmt_sig(r["max_step_err"], 2),
        ])
    out["T26"] = (
        ["T (s)", "Method", "DC gain", "sigma_1", "sigma_2", "A11, A12, A22", "B1, B2", "Eigenvalues of A_hat", "Max err."],
        t26_rows,
        [0.55, 0.75, 0.75, 0.78, 0.78, 1.55, 1.05, 1.75, 0.72],
        ["right", "left", "right", "right", "right", "right", "right", "right", "right"],
    )

    # Table 2.7: Alternative continuous plants (H6x6, T=0.1, N=60)
    rp = load_csv("trial_p2_plants.csv")
    t27_rows = []
    for r in rp:
        t27_rows.append([
            r["plant"],
            r["method"],
            f"{r['true_order']} / {r['id_order']}",
            fmt_sig(r["sigma1"], 4),
            fmt_sig(r["sigma2"], 4),
            fmt_sig(r["sigma3"], 3),
            fmt_sig(r["sigma4"], 2),
            fmt_sig(r["max_step_err"], 2),
        ])
    out["T27"] = (
        ["Continuous plant", "Method", "True / ID n", "sigma_1", "sigma_2", "sigma_3", "sigma_4", "Max step err."],
        t27_rows,
        [2.25, 0.72, 0.82, 0.8, 0.8, 0.8, 0.8, 0.85],
        ["left", "left", "center", "right", "right", "right", "right", "right"],
    )

    # Table 2.8: Gaussian noise single-seed sweep (select key sigma_n and k=4,8,12,16)
    rn = load_csv("trial_p2_noise.csv")
    keep_sig = {0.0, 1e-6, 1e-4, 1e-3, 1e-2, 5e-2}
    t28_rows = []
    for r in rn:
        sv = float(r["sigma_n"])
        if sv not in keep_sig:
            continue
        if sv in (0.0, 1e-6, 5e-2) and int(r["k_hankel"]) not in (4, 8, 16):
            continue
        s_lbl = "0" if sv == 0 else fmt_sig(r["sigma_n"], 2)
        t28_rows.append([
            s_lbl,
            f"{r['k_hankel']}x{r['k_hankel']}",
            fmt_sig(r["sigma2"], 4),
            fmt_sig(r["sigma3"], 3),
            fmt_sig(r["ratio_s2_s3"], 3),
            f"{r['auto_1e8']} / {r['auto_1e2']} / {r['auto_5e2']}",
            fmt_fix(r["eig1_abs"], 4),
            fmt_sig(r["pole_err"], 3),
            fmt_sig(r["rmse_clean"], 3),
        ])
    out["T28"] = (
        ["sigma_n", "k x l", "sigma_2", "sigma_3", "sigma_2/sigma_3", "Auto n (1E-8/1%/5%)", "|z_1| (n=2)", "Pole err.", "RMSE clean"],
        t28_rows,
        [0.72, 0.65, 0.78, 0.78, 0.9, 1.35, 0.82, 0.82, 0.88],
        ["right", "center", "right", "right", "right", "center", "right", "right", "right"],
    )

    # Table 2.9: 20-trial Monte Carlo noise robustness
    rmc = load_csv("trial_p2_noise_mc.csv")
    t29_rows = []
    for r in rmc:
        t29_rows.append([
            fmt_sig(r["sigma_n"], 2),
            f"{r['k_hankel']}x{r['k_hankel']}",
            r["trials"],
            fmt_sig(r["mean_sig3"], 4),
            f"{fmt_sig(r['mean_pole_err'], 3)} +/- {fmt_sig(r['sd_pole_err'], 2)}",
            f"{fmt_sig(r['mean_rmse_clean'], 3)} +/- {fmt_sig(r['sd_rmse_clean'], 2)}",
            fmt_sig(r["mean_max_clean"], 3),
        ])
    out["T29"] = (
        ["sigma_n", "k x l", "Runs", "Mean sigma_3", "Pole err. (mean +/- SD)", "RMSE clean (mean +/- SD)", "Mean max err."],
        t29_rows,
        [0.75, 0.68, 0.52, 0.98, 1.85, 1.95, 1.0],
        ["right", "center", "center", "right", "right", "right", "right"],
    )

    # Table 2.10 (replaces old Table 2.3): Extended 9-regime observer poles + noise
    rp3 = load_csv("trial_p3_poles.csv")
    lbl_map = {
        "slow": "0.95, 0.90 (slow)",
        "lecturer_exe": "0.872, 0.851 (ref. exe)",
        "sheet": "0.80, 0.70 (sheet)",
        "repeated": "0.75, 0.75 (repeated)",
        "fast": "0.50, 0.40 (fast)",
        "very_fast": "0.30, 0.20 (very fast)",
        "deadbeat": "0, 0 (deadbeat)",
        "alternating": "-0.40, -0.50 (alt.)",
        "unstable": "1.05, 0.80 (unstable)",
    }
    t210_rows = []
    for r in rp3:
        k01 = ">60" if int(r["first_lt_001"]) < 0 else r["first_lt_001"]
        k001 = ">60" if int(r["first_lt_0001"]) < 0 else r["first_lt_0001"]
        amp = float(r["noise_ss_rmse_1e3"]) / 1e-3
        t210_rows.append([
            lbl_map[r["label"]],
            fmt_fix(r["K1"], 6),
            fmt_fix(r["K2"], 6),
            fmt_fix(r["norm_K"], 3),
            fmt_fix(r["peak_err"], 3),
            fmt_sig(r["err_k10"], 3),
            fmt_sig(r["err_k20"], 3),
            f"{k01} / {k001}",
            f"{amp:.2f}x" if r["label"] != "unstable" else "div. (498x)",
        ])
    out["T210"] = (
        ["Poles p1, p2", "K1", "K2", "||Kob||", "Peak ||e||", "||e(10)||", "||e(20)||", "k < 1% / 0.1%", "RMSE / sigma_v"],
        t210_rows,
        [1.55, 0.92, 0.88, 0.65, 0.7, 0.75, 0.75, 0.88, 0.88],
        ["left", "right", "right", "right", "right", "right", "right", "center", "right"],
    )

    # Table 2.11: Observer across 5 plants
    rpl = load_csv("trial_p3_plants.csv")
    t211_rows = []
    for r in rpl:
        t211_rows.append([
            r["plant"],
            f"{r['p1']}, {r['p2']}",
            fmt_sig(r["det_obs"], 8),
            fmt_sig(r["alpha"], 6),
            fmt_sig(r["beta"], 6),
            fmt_fix(r["K1"], 8),
            fmt_fix(r["K2"], 8),
            fmt_sig(r["eig_err_max_diff"], 2),
        ])
    out["T211"] = (
        ["Plant model", "Poles", "det O", "alpha", "beta", "K1", "K2", "Max pole diff."],
        t211_rows,
        [1.55, 0.72, 1.15, 0.78, 0.78, 1.05, 1.05, 0.82],
        ["left", "center", "right", "right", "right", "right", "right", "right"],
    )

    # Table 2.13: Master parameter register
    out["T213"] = (
        ["Trial ID", "Problem / Section", "Model / Plant", "Key varied parameters", "Fixed parameters", "Table / Fig."],
        [
            ["P1-1", "P1 / 2.3.1", "System 1 (3x3), sheet", "Method: lecture, std., ZOH", "T = 0.001 s, t_end = 3 s, u = 1", "Table 2.1, Fig. 2.1, 2.3"],
            ["P1-2", "P1 / 2.3.1", "System 1 (3x3)", "T = 0.0001 to 0.2 s; method", "t_end = 3 s, x(0) = 0, pulse u(0)=1/T & 1", "Table 2.2, Fig. 2.4a"],
            ["P1-3", "P1 / 2.3.1", "System 2 (2x2), w = 2", "T = 0.0002 to 0.5 s; method", "t_end = 10 s, x(0) = 0, exact 0.5 sin 2t", "Table 2.3, Fig. 2.2, 2.4b-d"],
            ["P1-4", "P1 / 2.3.1", "System 1 & 2 (edge)", "T = 1.0 s (Sys. 1); T = 2.0 s (lec.)", "Singularity validation via EMPCError", "Sec. 2.3.1 text"],
            ["P2-1", "P2 / 2.3.2", "x'' + 0.5x' + x = u", "Default full-matrix realisation", "T = 0.1 s, N = 40, H 4x4, tol = 1E-8", "Table 2.4, Eq. 2.9, Fig. 2.5-2.6"],
            ["P2-2", "P2 / 2.3.2", "train1.dat (3x3 SVD)", "Cross-check vs svdku1.dat", "One-sided Jacobi, 5 sweeps", "Sec. 2.3.2 text"],
            ["P2-3", "P2 / 2.3.2", "x'' + 0.5x' + x = u", "Hankel 2x2..16x16 & 4x6, 6x4, 4x8, 8x4", "T = 0.1 s, N = 60, lecture, tol = 1E-8", "Table 2.5, Fig. 2.7b"],
            ["P2-4", "P2 / 2.3.2", "x'' + 0.5x' + x = u", "Forced order n = 1, 2, 3, 4", "T = 0.1 s, N = 40, H 4x4, clean", "Sec. 2.3.2 text"],
            ["P2-5", "P2 / 2.3.2", "x'' + 0.5x' + x = u", "T = 0.02..0.5 s; lec., std., ZOH", "N = 60, H 4x4, tol = 1E-8", "Table 2.6"],
            ["P2-6", "P2 / 2.3.2", "5 plants (n = 2 & 3)", "Damping, Sys. 2, 3rd-order; lec./ZOH", "T = 0.1 s, N = 60, H 6x6, tol = 1E-8", "Table 2.7, Fig. 2.7a"],
            ["P2-7", "P2 / 2.3.2", "x'' + 0.5x' + x = u", "Gaussian noise sigma_n = 0..5E-2; k=4..16", "N = 80, T = 0.1 s, seed 20261207, k>=1", "Table 2.8, Fig. 2.8a,c,d"],
            ["P2-8", "P2 / 2.3.2", "x'' + 0.5x' + x = u", "20-trial MC, sigma_n=1E-4..1E-2; k=4..16", "N = 80, seeds 20261200+1009*i, n=2", "Table 2.9, Fig. 2.8b"],
            ["P3-1", "P3 / 2.3.3", "Sheet 2x2 plant", "9 pole pairs + sensor noise sigma_v=1E-3", "x0=[1,0]^T, xhat0=0, u=1; noise zero IC", "Table 2.10, Fig. 2.9-2.11"],
            ["P3-2", "P3 / 2.3.3", "5 plants + unobs.", "Rounded/exact/H8x8/ZOH/pendulum", "u=1; also u=0,1,5 & rounding bias check", "Table 2.11"],
            ["P3-3", "P3 / 2.3.4", "Reference MPC.exe", "Output and defect comparison", "Machine-code replay of MPC.exe", "Table 2.12"],
        ],
        [0.62, 1.0, 1.35, 1.95, 1.9, 1.25],
        ["center", "left", "left", "left", "left", "left"],
    )

    # Revision Log table (after References, PRD R-G4)
    out["TREV"] = (
        ["Source", "Revision note", "Change implemented", "Location / ISS"],
        [
            [
                "Lecturer notes (2026-12-06)",
                "Program zipped separately; report submitted as separate PDF and DOCX files.",
                "Added reproducible packaging script make_zip_a4.py and rebuilt the root submission zip with Program/, Data/, and README.md only (no Report/, problem sheet, *.dcu, __history/, *.local, or logs).",
                "Root zip archive, make_zip_a4.py (ISS-150)",
            ],
            [
                "Lecturer notes (2026-12-06)",
                "Every function must appear completely in the report, including SVD, matrix product, transpose, inverse, and supporting procedures.",
                "Added full listings of all missing numerical helpers in MPCModel.pas (MatCreate through MatScale, MatMul, MatTranspose, MatDet, MatNormInf, MatMaxAbsDiff, MatMaxRelDiff, MatExp, MatColumn, MatRow, Cx through CAbs, CharPoly, PolyEval, PolyDerivEval, PolyRoots, SortComplex, HoKalmanText) alongside the existing complete SVDJacobi, MatInverse, Discretise, Simulate, ExactSampled, Eigenvalues, StepData, MarkovFromStep, Hankel, HoKalman, ObserverGain2, and SimulateObserver. Expanded the four truncated Unit1.pas listings (removed all omitted-line markers) and fixed six corrupted line numbers / token literal Min(1423, ...) left by the Session 6 renumbering script. Kept default 8 pt code font.",
                "Section 2.2 (ISS-151, ISS-152)",
            ],
            [
                "Lecturer notes (2026-12-06)",
                "Tidy equations with numbers flush right; derivations written like a worked exam answer.",
                "Moved all 29 numbered display equations (Equations 1.1 to 1.20 and 2.1 to 2.9) into borderless three-column tables (964 / 7098 / 964 twips, centred OMML, flush-right numbers, yellow highlight preserved). Added unnumbered intermediate exam-style derivation steps and worked numeric substitutions for bilinear discretisation, Ho-Kalman pseudoinverses, Jacobi rotation angle derivation, and 2x2 observer gain Kob.",
                "Chapters I and II, Sections 2.2.1 to 2.2.3 (ISS-153)",
            ],
            [
                "Class revision (2026-12-07)",
                "Many trials, all results shown, matrices printed clearly with program digits, all parameters included, substantial report thickness.",
                "Compiled standalone Free Pascal trial driver trial_a4.dpr against unmodified MPCModel.pas. Added full OMML matrix displays (15 and 10 significant digits) for Problems 1 to 3, sampling-time and method sweeps (lecture vs standard bilinear vs ZOH), singularity checks, square and rectangular Hankel matrices, forced model orders, five continuous plants including a 3rd-order system, Gaussian step-data noise sweep plus 20-trial Monte Carlo summary, 9-regime observer pole sweep with sensor-noise amplification, multi-plant/input-independence/rounding-bias checks, master parameter register, and four 300-DPI figures.",
                "Sections 2.3 and 2.4, Tables 2.2 to 2.13, Figures 2.4, 2.7, 2.8, 2.11 (ISS-154)",
            ],
            [
                "Class revision (2026-12-07)",
                "Combined revision page at the end of the report; cover attendance box and separate recap document.",
                "Added this Revision Log page directly after References. The top-right cover attendance box (Kehadiran | Online submission, blank for handwritten O/X after printing) and the standalone Attendance_Submission_Recap document are scheduled in the final packaging pass (P9) per PRD R-G1 and R-G3.",
                "Revision Log page (ISS-155); cover box deferred to P9",
            ],
        ],
        [1.45, 2.05, 3.35, 1.35],
        ["left", "left", "left", "left"],
    )
    return out


def build_pandoc_markdown():
    """Assemble all text, math, and code fragments tagged with @@K:<key>@@."""
    parts = []

    def add(key, text):
        parts.append(f"@@K:{key}@@\n\n{text.strip()}\n")

    def add_math(key, tex):
        parts.append(f"@@K:{key}@@\n\n$$\n{tex.strip()}\n$$\n")

    # Prose & math fragments
    for k, val in (
        ("P221_PRE_EQ21", P221_PRE_EQ21),
        ("P221_STEP1_CONN", P221_STEP1_CONN),
        ("P221_STEP2_CONN", P221_STEP2_CONN),
        ("P221_AFTER_EQ22", P221_AFTER_EQ22),
        ("P221_WORKED_INTRO", P221_WORKED_INTRO),
        ("P221_WORKED_DET", P221_WORKED_DET),
        ("P221_WORKED_MUL", P221_WORKED_MUL),
        ("P221_ARCH_NOTE", P221_ARCH_NOTE),
        ("P221_AFTER_MATINV", P221_AFTER_MATINV),
        ("P221_MATEXP_INTRO", P221_MATEXP_INTRO),
        ("P221_EIG_HELPERS_INTRO", P221_EIG_HELPERS_INTRO),
        ("P222_DERIV_1", P222_DERIV_1),
        ("P222_DERIV_2", P222_DERIV_2),
        ("P222_DERIV_3", P222_DERIV_3),
        ("P222_DERIV_4", P222_DERIV_4),
        ("P222_DERIV_JACOBI", P222_DERIV_JACOBI),
        ("P222_DERIV_JACOBI_2", P222_DERIV_JACOBI_2),
        ("P222_HOKALMANTEXT_INTRO", P222_HOKALMANTEXT_INTRO),
        ("P223_AFTER_EQ25", P223_AFTER_EQ25),
        ("P223_EXP_DET", P223_EXP_DET),
        ("P223_EXP_CANCEL", P223_EXP_CANCEL),
        ("P223_AFTER_EQ26", P223_AFTER_EQ26),
        ("P223_AFTER_EQ27", P223_AFTER_EQ27),
        ("P223_CRAMER_CONN", P223_CRAMER_CONN),
        ("P223_WORKED_NUM", P223_WORKED_NUM),
        ("P223_WORKED_CHECK", P223_WORKED_CHECK),
        ("P1_MAT_INTRO", P1_MAT_INTRO),
        ("P1_MAT_S2_INTRO", P1_MAT_S2_INTRO),
        ("P1_TRIAL_PROSE_1", P1_TRIAL_PROSE_1),
        ("P1_TRIAL_PROSE_2", P1_TRIAL_PROSE_2),
        ("P2_MAT_INTRO", P2_MAT_INTRO),
        ("P2_SVD_FACTORS_CONN", P2_SVD_FACTORS_CONN),
        ("P2_OKCL_CONN", P2_OKCL_CONN),
        ("P2_ALT_MODELS_CONN", P2_ALT_MODELS_CONN),
        ("P2_TRAIN1_CONN", P2_TRAIN1_CONN),
        ("P2_HANKEL_PROSE", P2_HANKEL_PROSE),
        ("P2_METHT_PROSE", P2_METHT_PROSE),
        ("P2_PLANTS_PROSE", P2_PLANTS_PROSE),
        ("P2_NOISE_PROSE_1", P2_NOISE_PROSE_1),
        ("P2_NOISE_PROSE_2", P2_NOISE_PROSE_2),
        ("P3_MAT_INTRO", P3_MAT_INTRO),
        ("P3_DEADBEAT_NOTE", P3_DEADBEAT_NOTE),
        ("P3_TRIAL_PROSE", P3_TRIAL_PROSE),
        ("P3_PLANTS_PROSE", P3_PLANTS_PROSE),
        ("P235_INTRO", P235_INTRO),
        ("P24_ADD_1", P24_ADD_1),
        ("P24_ADD_2", P24_ADD_2),
    ):
        add(k, val)

    for k, tex in (
        ("M221_STEP1", M221_STEP1),
        ("M221_STEP2", M221_STEP2),
        ("M221_ZPLUS1", M221_ZPLUS1),
        ("M221_SYS1_FACTORS", M221_SYS1_FACTORS),
        ("M221_SYS1_INV", M221_SYS1_INV),
        ("M221_SYS2_INV", M221_SYS2_INV),
        ("M222_STEP_SUM", M222_STEP_SUM),
        ("M222_SHIFT", M222_SHIFT),
        ("M222_PINV", M222_PINV),
        ("M222_JACOBI", M222_JACOBI),
        ("M223_CHARMAT", M223_CHARMAT),
        ("M223_DET_RAW", M223_DET_RAW),
        ("M223_DET_TERMS_1", M223_DET_TERMS_1),
        ("M223_DET_TERMS_2", M223_DET_TERMS_2),
        ("M223_DET_TERMS_3", M223_DET_TERMS_3),
        ("M223_SCALAR_1", M223_SCALAR_1),
        ("M223_SCALAR_2", M223_SCALAR_2),
        ("M223_DETM_1", M223_DETM_1),
        ("M223_DETM_2", M223_DETM_2),
        ("M223_DETM_3", M223_DETM_3),
        ("M223_NUM_1A", M223_NUM_1A),
        ("M223_NUM_1B", M223_NUM_1B),
        ("M223_NUM_2A", M223_NUM_2A),
        ("M223_NUM_2B", M223_NUM_2B),
        ("M223_NUM_2C", M223_NUM_2C),
        ("M223_NUM_3A", M223_NUM_3A),
        ("M223_NUM_3B", M223_NUM_3B),
        ("EQ_SPLIT_21_A", EQ_SPLIT_21_A),
        ("EQ_SPLIT_21_B", EQ_SPLIT_21_B),
        ("EQ_SPLIT_23_A", EQ_SPLIT_23_A),
        ("EQ_SPLIT_23_B", EQ_SPLIT_23_B),
        ("EQ_SPLIT_26_A", EQ_SPLIT_26_A),
        ("EQ_SPLIT_26_B", EQ_SPLIT_26_B),
        ("EQ_SPLIT_27_A", EQ_SPLIT_27_A),
        ("EQ_SPLIT_27_B", EQ_SPLIT_27_B),
        ("EQ_SPLIT_29_A", EQ_SPLIT_29_A),
        ("EQ_SPLIT_29_B", EQ_SPLIT_29_B),
        ("M_P1_S1_BILIN", M_P1_S1_BILIN),
        ("M_P1_S1_BD", M_P1_S1_BD),
        ("M_P1_S1_ZOH", M_P1_S1_ZOH),
        ("M_P1_S2_001", M_P1_S2_001),
        ("M_P1_S2_001_ZOH", M_P1_S2_001_ZOH),
        ("M_P1_S2_001_STD", M_P1_S2_001_STD),
        ("M_P1_S2_01", M_P1_S2_01),
        ("M_P1_S2_01_ZOH", M_P1_S2_01_ZOH),
        ("M_P2_H", M_P2_H),
        ("M_P2_HUP", M_P2_HUP),
        ("M_P2_U", M_P2_U),
        ("M_P2_SIGMA", M_P2_SIGMA),
        ("M_P2_V", M_P2_V),
        ("M_P2_OK", M_P2_OK),
        ("M_P2_CL", M_P2_CL),
        ("M_P2_STD_ZOH", M_P2_STD_ZOH),
        ("M_P2_TRAIN1", M_P2_TRAIN1),
        ("M_P2_THIRD_AB", M_P2_THIRD_AB),
        ("M_P2_THIRD_C", M_P2_THIRD_C),
        ("M_P3_OM", M_P3_OM),
        ("M_P3_KOB", M_P3_KOB),
        ("M_P3_AERR", M_P3_AERR),
        ("M_P3_DEADBEAT", M_P3_DEADBEAT),
    ):
        add_math(k, tex)

    # Code listings (no omit markers)
    for key, (unit, s, e) in MPC_NEW_LISTINGS.items():
        add("code_" + key, line_range_block(unit, s, e))
    for key, (unit, routine) in UNIT1_FULL_LISTINGS.items():
        add("code_" + key, routine_block(unit, routine))

    md = "\n".join(parts)
    for bad in ("\u2014", "\u2013"):
        if bad in md:
            raise ValueError(f"Forbidden dash character {bad!r} in generated Markdown")
    return md

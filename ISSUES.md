# Issue Log

Problems found while studying the references, implementing, and maintaining
the Biocybernetics assignments. Status values: **Open**, **Resolved**,
**Mitigated** (worked around, root cause outside this repository), **Needs
confirmation** (requires the lecturer or my own check).

| ID      | Area                 | Summary                                                                                     | Status             |
| ------- | -------------------- | ------------------------------------------------------------------------------------------- | ------------------ |
| ISS-001 | A1 / lecturer slides | "Integration step: 10 sec" printed in `HH Simulation.pdf`                                   | Resolved           |
| ISS-002 | A1 / lecturer slides | `alpha_m` numerator printed as `0.1(v+2.5)` in `HH model.pdf`                               | Resolved           |
| ISS-003 | A1 / lecturer slides | PDE coefficient: slide is correct (`[(ro+ri)Cm]^-1`, Cm per length); earlier note withdrawn | Corrected          |
| ISS-004 | A1 / lecturer code   | Propagation code uses `vm[0,i]` in the `gm` term                                            | Needs confirmation |
| ISS-005 | A1 / senior code     | `+1e-9` added to rate denominators                                                          | Resolved           |
| ISS-006 | A1 / senior code     | APP implemented as pure diffusion of the APG output                                         | Resolved           |
| ISS-007 | A1 / numerics        | Lecturer RK4 is not a coupled RK4                                                           | Resolved           |
| ISS-008 | Repository           | No `.gitignore`; copyrighted material untracked in the repo root                            | Resolved           |
| ISS-009 | Environment          | Writes to `C:\Users\Sem 7\Biocybernetics` denied by Windows                                 | Resolved           |
| ISS-010 | A1 / build           | First Delphi 13 CE build: compiled and ran (TeeChart available)                             | Resolved           |
| ISS-011 | A1 / report          | Haghiri et al. (2021) DOI and pages verified from the PDF                                   | Resolved           |
| ISS-012 | A1 / numerics        | Explicit FTCS cable scheme is conditionally stable                                          | Mitigated          |
| ISS-013 | A1 / numerics        | Sealed-end boundary raises the spike peak at the last node                                  | Mitigated          |
| ISS-014 | A1 / UI              | JL and Jin invisible on the shared current axis (about 30x smaller)                         | Resolved           |
| ISS-015 | A1 / UI              | TeeChart-specific calls of UI v2 compiled in the real build                                 | Resolved           |
| ISS-016 | A1 / code style      | `delphi-standards` prefixes applied to `Unit1.pas` only, not yet to `HHModel.pas`           | Open               |
| ISS-017 | A1 / papers          | Internal inconsistencies found in both assigned papers (to be cited carefully)              | Mitigated          |
| ISS-018 | Repository           | Assigned IEEE papers stored in the assignment folder must not be pushed                     | Resolved           |
| ISS-019 | A1 / UI              | Plain mouse wheel over a chart raised EInvalidCast                                          | Resolved (retest)  |
| ISS-020 | A1 / UI              | Access violation and permanently black chart when the refractory slider reached 2.0 ms      | Mitigated (retest) |
| ISS-021 | A1 / scope           | Gate-vs-Vm plots of the senior program (m, h, n vs Vm) missing                              | Resolved           |
| ISS-022 | A1 / limitations     | Documented limitations of the simulator (numerics, detection, UI)                           | Documented         |
| ISS-028 | A1 / UI              | Stale legend entries after a new run (tab 5)                                                | Fixed (retest)     |
| ISS-029 | A1 / scope           | One wave only; lecturer's passive cable driven by the APG output                            | Resolved           |
| ISS-030 | A1 / numerics        | Crank-Nicolson option for the cable PDE                                                     | Resolved           |
| ISS-031 | A1 / scope           | ABE and C-F converter of the lecturer's simulator; lecturer constants                       | Documented         |
| ISS-032 | A1 / UI              | Tab 5 memo repeated nodes on the 6-node lecturer grid                                       | Resolved           |
| ISS-033 | A1 / CI              | Python references ran in CI without any assertion                                           | Resolved           |
| ISS-034 | CI                   | Node 20 removed from GitHub-hosted runners; checkout@v4 / setup-python@v5 outdated          | Resolved           |
| ISS-035 | A1 / UI              | Charts, series and parameter rows were created at run time, invisible in the Form Designer  | Resolved           |
| ISS-036 | A2 / lecturer slides | Lagrange's life dates printed as 1756-1813 (born 1736)                                      | Documented         |
| ISS-037 | A2 / lecturer slides | "H is conserved" and H = T + V stated without their conditions                              | Documented         |
| ISS-038 | A2 / assignment      | Spherical coordinates written "r, phi, z"; theta from +z puts the hanging bob at pi         | Mitigated          |
| ISS-039 | A2 / report          | Section 2.1: dotted theta of Problem 1 carried a second dot                                 | Resolved           |
| ISS-040 | A2 / senior report   | Senior A2 report: m thetadot fits a distance, not an angle; no variational proof            | Documented         |
| ISS-041 | FP / senior code     | Shoulder-joint motion equation: precedence, pole singularity patched, degrees               | Documented         |
| ISS-042 | FP / senior reports  | Rotational kinetic energy counted twice; I_o = 7ml^2/12 in one revision                     | Documented         |
| ISS-043 | FP / senior code     | PID output accumulated every step; Ki adapted with a fixed rate                             | Documented         |
| ISS-044 | A3 / lecturer slides | Discrete PID Model I: K_i z instead of K_i z^2 (integral delayed by one sample)             | Needs confirmation |
| ISS-045 | A2 / numerics        | RK4 is not symplectic; 0 \* cot(theta) at the pole for planar motion                        | Mitigated          |
| ISS-046 | A2 / report build    | Cover logo (EMF) had no content type in my first build                                      | Resolved           |
| ISS-047 | A2 / report          | My first draft: I = ml^2 in Problem 1, rdot kept before r = l, 27 pages, Python checks      | Resolved           |
| ISS-048 | A2 / report          | My second draft shortened the derivations too much                                          | Resolved           |
| ISS-049 | A3 / lecturer slides | ZN Method 1 assumes an aperiodic S-shaped curve; plant 1 overshoots 44.4 %                  | Resolved           |
| ISS-050 | A3 / senior code     | Plant 2: `xdot` held at 0 by all seniors (zero of `2s+1` removed); L = 0 for the true plant | Resolved           |
| ISS-051 | A3 / theory          | No finite Ku for either plant under P control; simulated Ku is a dt artefact                | Mitigated          |
| ISS-052 | A3 / lecturer code   | RK program passes `x2+0.5*dt` into the input argument of `difeq`                            | Resolved           |
| ISS-053 | A3 / senior code     | L and T taken from 0.25 or 0.1-0.2 thresholds instead of the inflection tangent             | Resolved           |
| ISS-054 | A3 / theory          | ZN PI gains destabilise plant 1 (lightly damped); P and PID stay stable                     | Documented         |
| ISS-055 | Repository           | Names of seniors, a classmate and the lecturer removed from tracked Markdown                | Mitigated          |
| ISS-056 | A3 / code            | Derivative term: previous error starts at the first error (no kick at t = 0)                | Resolved           |
| ISS-057 | A3 / report build    | Superscripts t^*, 0^+ and a triple dot not shown by LibreOffice; long equations cut         | Resolved           |
| ISS-058 | A3 / build           | Delphi 13: W1036 `LY` might not have been initialized (x2), H2269 MouseWheelHandler visibility | Resolved           |
| ISS-059 | A3 / UI              | First UI showed all results at once; inputs of the earlier programs (Ku, Pu, Kp, Ki, Kd, R, L) not editable | Resolved           |
| ISS-060 | A3 / numerics        | Impulse test of the lecture is a pulse of area dt; my impulse uses area x0                  | Documented         |
| ISS-061 | A3 / form file       | Opening Unit1.dfm: rgZN1Ctrl.Font.Color, List index out of bounds (2) (ItemIndex before Font) | Resolved           |
| ISS-062 | Repository / CI      | A3 workflow watched the A2 workflow file in its path filter                                  | Resolved           |
| ISS-063 | FP / own earlier work | Wrist FP of Biomodelling: PID output never enters the motion equation                       | Documented         |
| ISS-064 | FP / handout tables  | Fischer column incomplete for the arm; uniform rod puts the COM 20% further out than Dempster | Documented         |
| ISS-065 | FP / handout figure  | Reference read off the lecturer screenshot; its RMSE 0.819 deg is above the 0.75 deg criterion | Needs confirmation |
| ISS-066 | FP / adaptation      | Exact dV/dp needs the plant sensitivity; gradient approximation lets Kp only grow           | Open               |
| ISS-067 | FP / senior programs | Shared target template, kinematic shortcut in one revision, RMSE of 2 to 3 deg in another   | Documented         |
| ISS-068 | FP / passive targets | No study gives relaxed shoulder C and k at the hanging-arm posture per anatomical axis      | Documented (support only) |
| ISS-069 | A3 / UI              | Access violation (read of address 0x40) on the first Impulse Response click; tab 1 chart froze | Resolved           |
| ISS-070 | A3 / UI              | Charts could not be zoomed with the wheel; no way back to the full view after a zoom        | Resolved           |
| ISS-071 | A3 / UI              | Equation window could not be scrolled with the wheel or touchpad, or dragged                | Resolved           |
| ISS-072 | A3 / build           | Delphi 13 hints H2077 (`LY` never used) and H2443 (inline `Point`, `System.Types` missing)  | Resolved           |
| ISS-073 | FP / numerics        | Damping ratio measured from the release amplitude was biased by the sin(theta) nonlinearity | Resolved           |
| ISS-074 | FP / design          | Gain choice of Problem 3 and the meaning of the settling time for a sine reference          | Documented         |
| ISS-075 | Repository           | Two parallel sessions append to ISSUES.md and CHANGELOG.md                                  | Mitigated          |
| ISS-076 | A3 / report build    | References chapter printed the word REFS instead of the list (placeholder name mismatch)    | Resolved           |
| ISS-077 | FP / build           | First Delphi 13 build: E2018 at the `Split` call on `TEdit.Text` and a torque-limit key with "=" | Resolved (retest)  |
| ISS-078 | FP / UI              | UI v2: design-time card titles, button colours and fades, chart hover, busy guard, input checks | Resolved (retest)  |
| ISS-079 | A4 / lecturer slides | Bd of the bilinear formula carries the factor T/(1 - T/2); the standard form has T only      | Documented         |
| ISS-080 | A4 / lecturer program | `MPC.exe` of the MPC Simulator folder (and the copy in `MPC.zip`) was 0 bytes; working copy released later | Resolved           |
| ISS-081 | A4 / numerics        | Lecturer SVD (`svdcmp`) leaves the singular values unsorted; own one-sided Jacobi SVD written | Resolved           |
| ISS-082 | A4 / problem sheet   | Missing brackets in Det(lambda I - Am - Kob Cm) and a garbled open-loop error equation      | Documented         |
| ISS-083 | A4 / lecturer data   | Plant of Problem 3 is the Ho-Kalman model of Problem 2; generator of `svdku123456.dat` found (RKN, input offset) | Resolved           |
| ISS-084 | A4 / numerics        | Close eigenvalues (1.002, 1, 0.998) lost 10 digits through the characteristic polynomial    | Resolved           |
| ISS-085 | A4 / build           | First form load: "Error reading serP2Sigma.XValues.Order: Invalid property value"          | Resolved           |
| ISS-086 | A4 / UI              | EIntOverflow on Problem 1, system 1, when the mouse moved over the charts                    | Resolved           |
| ISS-087 | A4 / UI              | "Reset model" button of Problem 1 only partly visible at 125 % display scaling              | Resolved           |
| ISS-088 | A4 / UI              | Eigenvalue markers of the Problem 1 pole chart invisible, axis labels 0.999 and 1.001 printed twice | Resolved           |
| ISS-089 | A4 / UI              | Pole chart drawn the unit circle as a line, and two clicks on a legend box reset it to the whole circle | Resolved (retest)  |
| ISS-090 | A4 / method          | Impulse response 1000 times larger than the earlier student program (pulse u(0) = 1/T against u(0) = 1) | Documented         |
| ISS-091 | A4 / lecturer program | Working `MPC.exe` analysed: same formulas, three defects (state reset, stage time as input, output one sample early) | Documented         |
| ISS-092 | A5 / lecturer sheet   | LSE example: dy/df printed as t cos(2 pi f t), the exact derivative has a factor 2 pi | Documented         |
| ISS-093 | A5 / lecturer sheet   | Passive torque term + k3 exp(k4 (theta - phi2)) needs k3 < 0 with theta from the horizontal | Documented         |
| ISS-094 | A5 / model            | phi1 and phi2 cannot be identified together with k1 and k3 (parallel sensitivities) | Resolved           |
| ISS-095 | A5 / data             | Sampling period of the data file is 3/64 s; time stamps rounded to 0.046 or 0.047 s | Resolved           |
| ISS-096 | A5 / data             | The data file holds three pendulum trials with manual lifts, not one swing | Resolved           |
| ISS-097 | A5 / earlier programs | Inertia counted twice (m l^2/4 + I with I = m l^2/3); in one version I computed before m | Documented         |
| ISS-098 | A5 / earlier programs | Torque scaled by pi/180 and the k3 term by 1/50, angle measured from the vertical | Documented         |
| ISS-099 | A5 / earlier programs | Signed error sum, J = 1/2 (sum e)^2 and a stop at mean e <= 0.001 hide a poor fit | Documented         |
| ISS-100 | A5 / earlier programs | Gradient from theta'' at the last state, dt = 0.047 s fixed, start 10 deg away from the data | Documented         |
| ISS-101 | A5 / earlier programs | Untraceable mass regression 0.044 BW - 1.60; reused OpenGL hand scene without quadrics | Documented         |
| ISS-102 | A5 / numerics         | J is not convex in (k1, k2): two minima, chosen by mu0 and the start values | Documented         |
| ISS-103 | A5 / numerics         | Plain gradient descent stalls on the badly scaled parameters | Resolved           |
| ISS-104 | A5 / UI               | First real build: form taller than the screen, no wheel scrolling in the input column | Resolved           |
| ISS-105 | A5 / repository       | The data file passsive2 (1).DAT is lecturer data but the CI test needs it | Resolved           |
| ISS-106 | A5 / model            | Release inside one sample period: the extension term absorbs the release (k1 < 0) | Documented         |
| ISS-107 | A5 / UI               | 3D view too small inside the first tab, no continuous real-time run, no parameter file | Resolved           |
| ISS-108 | A5 / UI               | Bitmap font list base minus 32 overflowed under overflow checking: 3D view fell back to 2D | Resolved           |
| ISS-109 | A5 / UI               | Message log did not scroll to the newest line | Resolved           |
| ISS-110 | A1 / UI, copyright    | Figures of the problem material were not shown in the program, and lecturer material is not redistributed | Resolved           |
| ISS-114 | A1, A4, FP / UI        | "Invalid pointer operation" on EXIT or the X button after the reference figure window was opened | Resolved (A1, A4, FP) |
| ISS-115 | A5 / UI, copyright    | Figures of the problem sheet and the lectures were not shown in the program, and lecturer material is not redistributed | Resolved           |
| ISS-116 | FP / model, UI, report | Lecturer revision: 0° abduction must not touch the trunk (negative = inside the body), frontal target reached −10°, trunk hid the arm, equation numbers not flush right | Resolved (rebuild and screenshots pending) |
| ISS-120 | A1 / model, verification | `SimulateCable` reported `VelocityMs = NaN` on passive cables and high-temperature sub-zero active spikes, with no `TPeak` or segment peak velocity `v = dx / dt_peak` | Resolved |
| ISS-121 | A1 / UI                | Tab 5 (`chtAPPSpace` and `memAPP`) lacked the peak-amplitude envelope `Vpeak(x)` (mV vs x), amplitude retention ratio, `t_peak`, and local segment speed `v_seg` readout | Resolved |
| ISS-122 | A1 / report equations  | All 40 display equations kept labels inline with quad spaces instead of 3-column flush-right OMML tables, Section 2.2.3 omitted intermediate exam-style steps and Step 9 (`lambda`, `cosh`, `2*lambda/tau_m`), and cable listings needed regeneration for v4.5 | Resolved |
| ISS-123 | A1 / report trials, admin | Section 2.3.5 lacked systematic attenuation and velocity trials (`Iin` amplitude and frequency, radius `a`, `Ri`, temperature `T`, FTCS vs CN, cable length `L`), physical explanation of "Reason?", `2.91` vs `3.14 ms` clarification, `REVISION LOG` page, and blank cover attendance box | Resolved |
| ISS-124 | A1 / report, handout   | Section 2.3.6 embedded four Python matplotlib plots (`Figures 2.11` to `2.14`) and two older v4.3 Tab 5 captures (`Figures 2.7` and `2.10`), and root Demo Handout PDF was still at v4.3 | Resolved |
| ISS-125 | A1 / model, UI, report | Demonstration feedback requested an explicit spatial-step delay plot (`dt` vs `x`), combined with cumulative delay (`dt` vs `dx` from `(0, 0)`), local segment velocity, and multi-`dx` sensitivity in one click (UI v4.6) | Resolved |
| ISS-126 | A1 / model, UI, report, handout | Kloter 2 demo revision: explain propagation speed effect on nodes and 3D `delta x` representation, rename Tab 6 labels from delay to propagation, simplify velocity title, fix TeeChart `Both` access violation, add 5-node passive fan-out (`L = 2` to `5 mm`) and `50 mm` passive `t(x)` and `dt(x)` sweeps, add progressive 3D playback, append passive-only `Section R.3`, and add Page 6 Kloter 2 demo script (UI v4.8) | Resolved |
| ISS-127 | A1 / UI, report, handout | Round-2e UI and 4 mm 3D mesh revision: split Tab 4 into side-by-side `ISI` and dedicated firing frequency `f = 1000 / ISI` vs `Jin`, add explicit `dt` equations to Tab 6 Y-axis titles, document passive `L = 4.0 mm` 3D mesh attenuation across Step current and Lecturer staircase APG protocols in `Section R.4`, and update the 6-page Demo Handout (UI v4.9) | Resolved |
| ISS-128 | A1 / model, UI, report, handout | Demo 2 revisions (2026-12-14 and 2026-12-16): full-axon passive `L = 10.0 mm` vivid red 3D mesh synced with new Tab 6 (`6. APP Nodes (6x dx)` six stacked red node charts) and dense 26-node and 51-node Tab 7 propagation sweeps, purge all delay and lag labels, dynamically dim the 5 inactive pulse-only rows in Tab 5 `vleAPP` when Tab 1 APG drives `x = 0`, verify `TestHH.dpr` (`93` lines) and `crosscheck.py` (`53/53 PASS`), append `Section R.5` (`104`-page PDF), and refresh the 6-page Demo Handout (UI v5.2) | Resolved |
| ISS-130 | A2 / packaging         | Root submission zip bundled `Report/*.docx`, `Report/*.pdf`, a stale Word lock file (`~$...Assignment 1_HH Model.docx`), the problem sheet PDF, `*.dcu` files, `Project1.dproj.local`, and `__history/` | Resolved |
| ISS-131 | A2 / report equations  | All 32 numbered display equations (`1.1` to `1.8`, `2.1` to `2.24`) kept numbers inline with quad spaces instead of borderless three-column flush-right tables, and Equations `(2.22)` and `(2.24)` used giant manual parentheses plus drawing underbraces | Resolved |
| ISS-132 | A2 / report derivations | Section 1.3 omitted the lecture total-differential proof of Hamilton's equations and `Table 1.1` omitted the space row, while Section 2.2 presented equations as raw blocks without exam-style connecting prose or intermediate steps | Resolved |
| ISS-133 | A2 / report listings   | Section 2.2.6 listed only three routines (`LagrangeRHS`, `HamiltonRHS`, `RK4Step`) in one merged box and omitted the interface types and eight supporting numerical routines of `PendulumModel.pas` | Resolved |
| ISS-134 | A2 / report trials     | Section 2.3 lacked extended numerical trials across planar amplitudes (`5` to `170` deg), 3D initial-condition regimes, RK4 step-size `h` convergence and `100` s secular energy drift, and physical scaling (`m`, `l`, `g`) | Resolved |
| ISS-135 | A2 / numerics, report  | Near-pole spherical pendulum run (`alpha0 = 60` deg, `phidot0 = 0.01` rad/s) overflows (`EOverflow`) under fixed-step RK4 at default `h = 1.0` ms (`h * phidot_peak > 1.3` rad) and recovers at `h = 0.2` ms | Documented |
| ISS-136 | A2 / report admin      | Combined round-2 `REVISION LOG` page (`Table R.1`) and blank top-right cover attendance box were missing, and the old demo handout cited `Eq. (1.1) to (1.23)` instead of `(1.1)` to `(1.8)` | Resolved (PDF re-export pending) |
| ISS-137 | A2 / report structure  | Earlier round-2 pass mixed the optional Delphi simulator, full `PendulumModel.pas` listings, and five numerical trial suites inside Chapters I and II, whereas the Assignment 2 problem sheet requests only analytical derivations | Resolved (PDF re-export pending) |
| ISS-138 | A2 / report appendix, formatting | Restored user manual 12 pt (`Compact`) table fonts lost in the first Appendix B build, stripped trailing periods on all 21 `Figure`/`Table` caption indices, and expanded `Appendix B` (pages 40 to 47) into full problem statements followed directly by complete pure-math derivations (`Eqs. B.1` to `B.26`) with minimal prose | Resolved (PDF re-export pending) |
| ISS-140 | A3 / packaging         | Root submission zip bundled the report DOCX and PDF, the problem sheet, `.dcu` files, `__history`, and `.dproj.local` | Resolved |
| ISS-141 | A3 / report analysis   | Direct Plant 1 versus Plant 2 PID conclusion missing, `Table 2.1` had stale `5.0274` / `2.5914` versus golden `5.0270` / `2.5915`, `Table 2.2` omitted `tr`, `ISE`, oscillation count, and stability margins | Resolved |
| ISS-142 | A3 / report trials     | Time-step sweep covered only two steps at `theta = 0` (none at `theta = 0.1 s`), dead-time sweep covered only three points, manual tuning was absent, and `Ku_sim` bias remark misattributed zero-order hold lag to slow decay | Resolved |
| ISS-143 | A3 / report equations  | All 32 numbered equations sat inline with quad spaces instead of borderless three-column flush-right tables, Eq. `1.15` split its number onto a separate paragraph, and Section 2.2 derivations skipped intermediate exam-style steps | Resolved |
| ISS-144 | A3 / report listings   | Two `Unit1.pas` listings (`ZN1Identify`, `RunClosed`) omitted lines, Method 2 UI handlers were absent, and supporting `ZNModel.pas` helpers (`TDelayLine`, `TransferPhase`, `TransferMagnitude`, `SimulatePLoop`) were not listed | Resolved |
| ISS-145 | A3 / report admin      | Combined round-2 Revision Log page after References and top-right blank cover attendance box missing | Resolved |
| ISS-146 | A3 / report figures    | Section 2.3 embedded eight Python-plotted time-domain figures instead of live Delphi 13 CE screenshots, and root Demo Handout PDF needed round-2 update | Resolved |
| ISS-147 | A3 / Batch 2 REVISION  | Batch 2 demo revision addendum requested inside REVISION only covering optimal ZN method per plant, explicit ZN1 versus ZN2 comparison on rise time, overshoot, and steady-state error, and single unique Ku per plant | Resolved |
| ISS-148 | A3 / Batch 2 REVISION  | Batch 2 demo extension inside REVISION only: step-by-step Ku and Pu acquisition via P-only Kp adaptation (`Table R.4`), four dedicated per-plant and per-method breakdown tables (`Tables R.5` to `R.8`), and final-page verdict plus limitations (`Subsection R.2.6`) | Resolved |
| ISS-149 | A3 / Post-ZN manual opt | Post-ZN manual PID optimization trials starting from the best classic ZN1 and ZN2 baselines on both plants (`Subsection R.2.6`, `Tables R.9` and `R.10`, live Delphi 13 CE `Figures R.5` and `R.6`), explicit Conclusion verdict (`Subsection R.2.7`) confirming ZN1 and ZN2 alone are non-optimal, 73-page PDF, and refreshed 6-page Demo Handout | Resolved |
| ISS-150 | A4 / packaging         | Root submission zip bundled the report DOCX and PDF, the problem sheet, `.dcu` files, `__history`, `.local`, and an error log | Resolved |
| ISS-151 | A4 / report listings   | Session 6 `renum_a4.py` left five stale line numbers and corrupted `Min(1, ...)` into `Min(1423, ...)` in the `btnP2IdentifyClick` listing, and four `Unit1.pas` listings had omitted-line blocks | Resolved |
| ISS-152 | A4 / report listings   | Supporting numerical routines of `MPCModel.pas` (`MatMul`, `MatTranspose`, `MatCreate` to `MatScale`, `MatDet`, `MatNormInf`, `MatExp`, `MatColumn`, `MatRow`, eigenvalue helpers, `HoKalmanText`) missing from Section 2.2 | Resolved |
| ISS-153 | A4 / report equations  | All 29 numbered equations kept numbers inline with quad spaces instead of flush right in borderless three-column tables, and Sections 2.2.1 to 2.2.3 skipped intermediate exam-style derivation steps | Resolved |
| ISS-154 | A4 / report trials     | Expanded parameter sweeps (`T`, method, rectangular Hankel, forced order, extra plants, Gaussian step noise, observer noise trade-off) and full-precision OMML matrix displays missing from Section 2.3 | Resolved |
| ISS-155 | A4 / report admin      | Combined round-2 Revision Log page missing after References | Resolved |
| ISS-156 | A4 / report packaging  | Duplicate `<Default Extension="png"/>` in `[Content_Types].xml` caused Microsoft Word to show an unreadable-content repair dialog | Resolved |
| ISS-157 | A4 / report cover      | Blank top-right cover attendance box (`Kehadiran` and `Online submission`, 420 twips value row for handwritten `O`/`X`) needed before printing | Resolved |
| ISS-158 | A4 / report, handout   | Master report lacked updated live Delphi 13 CE screenshots after `Table R.1` and root Demo Handout PDF was still at `2026-12-02` | Resolved |
| ISS-159 | A4 / model, UI, report, handout | Batch-2 demo revision: added `Load .dat file` workflow (`ParseHoKalmanDat`, `btnP2Load`, `CaseC10` 49/49 FPC checks), appended `Section R.2` strictly on `REVISION` pages (live reload captures, 6-step walkthrough, 8-size Hankel matrices and plot, consolidated trials), and refreshed 5-page Demo Handout PDF | Resolved |
| ISS-160 | A5 / model, UI, report | Angle convention needed verification against clinical neutral-zero notation (0 deg full extension, negative hyperextension), extended static torque plot over [-15, 130] deg, and explicit vertical conversion | Resolved |
| ISS-161 | A5 / model, UI, report | Unconstrained trial 1 fit (k1 = -3.3689 N m) produces -3.027 N m net static torque at 0 deg and diverges in 5 samples when released from full extension | Resolved |
| ISS-162 | A5 / model, UI, data   | No stop-at-RMSE-target control for 0.5 deg and 0.1 deg targets, and measured RMSE floor versus reachable synthetic iteration counts had not been evaluated | Resolved |
| ISS-163 | A5 / report equations  | Sections 1.2 and 2.2.2 needed full exam-style Biomodelling derivations (Lagrangian to M/C/G form, V vs J, forward sensitivities, all seven partial derivatives, explicit update rules) | Resolved |
| ISS-164 | A5 / report layout     | All 17 numbered display equations lacked borderless three-column flush-right tables, extended BW/BH and subset/release trials were missing, and no Revision Log page followed References | Resolved |
| ISS-165 | A5 / 3D view           | 3D OpenGL labels clipped at the right edge of the panel and the 0.40 alpha orange measured leg blended with the blue model leg into teal at overlap | Resolved |
| ISS-166 | A5 / UI                | Identified parameters stayed in the start-value grid across runs (short warm starts), CLEAR and Load data did not restore defaults, and top Stop disabled during START REAL-TIME | Resolved |
| ISS-167 | A5 / UI                | LSE sine-frequency example on tab 3 plotted all samples at once instead of animating in wall-clock real time when pressing START REAL-TIME or Run LSE | Resolved |
| ISS-168 | A5 / report, handout   | Master report lacked updated live Delphi 13 CE screenshots for round-2 changes and root Demo Handout PDF was still at the 2026-11-30 baseline | Resolved |
| ISS-169 | A5 / model, UI, data, report, handout | Kloter 2 revision: target-error-driven training with locked read-only iteration counter (`lblIterCount`) and live plateau `WARNING` until manual `Stop`, 48-run full parameter variation sweep (`c, k1..k4, phi1, phi2, mu0, tau`), five saved presets in `Data/`, `Case C22` (`66 PASS`), `Section R.2` (`Tables R.3..R.7`, `Figures R.11..R.14`), 62-page report PDF, and 7-page Demo Handout | Resolved |
| ISS-170 | FP / model, UI, report | Passive release stops abruptly at 0 deg in 0.428 s (zeta = 0.76, inelastic stop e = 0) with no visible rebound | Resolved |
| ISS-171 | FP / model, UI, report | Active tracking always starts at 0 deg with zero initial error, hiding closed-loop PID transient response | Resolved |
| ISS-172 | FP / model, UI, report | Release and start angles allowed -170 to 170 deg with stale 90 deg warning, and CheckRun clamped k * theta at 90 deg (35.13 N m shortfall at 180 deg) | Resolved |
| ISS-173 | FP / model, UI, report | Parameters (C, k, e, A, f, PID gains) could not be changed live during real-time active or passive runs | Resolved |
| ISS-174 | FP / 3D view, report   | 3D trunk used rectangular boxes instead of closed cylinders (class revision note) | Resolved |
| ISS-175 | FP / model, UI, report | Single shared frequency edtFreq prevented independent sagittal and frontal reference frequencies (class revision note) | Resolved |
| ISS-176 | FP / UI, tooling       | Two malformed ShowHint lines blocked Delphi IDE loading of Unit1.dfm, and btnLiveApply overlapped checkboxes by 2 px | Resolved |
| ISS-177 | FP / report, handout   | Master report lacked updated live Delphi 13 CE screenshots for round-2 changes and root Demo Handout PDF was still at ISS-116 | Resolved |
| ISS-178 | FP / model, 3D, UI, CI | Centered frontal oscillation around 0 deg needed anatomical 3D clearance calibrated to StopDeg = -4.5 deg, selectable Centered sym. vs Shifted 1-cos modes with editable PhaseDeg and auto-synced Start front., full-resolution TLineSeries phase plots, and (0, 0) crosshairs | Resolved |
| ISS-179 | FP / trials, report, handout | Transversal Lissajous evaluation needed centered symmetric harmonic trials (9 ratios plus 4-frequency sagittal sweep and mode comparison), authentic Delphi 13 CE captures including -4.0 deg 3D clearance proof, Section R.2 report addendum, and updated Round-2c Demo Handout PDF | Resolved |
| ISS-190 | FP / UI, trials, report, handout | Batch 2 feedback asked to avoid artificially clamping passive frontal motion and tune C and k instead, plus document C = 0 k = 0 trunk collision, frontal-frequency Lissajous sweep with phase parity, dedicated GUI figure explanations in Section R.3, and Round-2d Demo Handout PDF | Resolved |
| ISS-191 | A5 / model, UI, data, report, handout | Demo-2 revision (2026-12-14): added per-trial `TrialRmseDeg` (`TestKnee C23`, `69 PASS`), live chart-overlay RMSE/Epoch HUD (`DrawFitHud` + 2-line title + `lblEpochInfo`) with instant Recall auto-plot, full-batch deep training (`30,905+` iter live), expanded `Release offset 0..100` (`off=60 -> 0.7145 deg`), 2 new `Data/` presets, complete parameter tables (`Tables R.8..R.11`), 4 analytical 300-DPI plots (`Figs. R.15..R.18`), 4 live Delphi 13 CE captures (`Figs. R.19..R.22`), 72-page report PDF, and 7-page Demo Handout | Resolved |
| ISS-192 | FP / model, 3D, UI, verification | Demo-2 revision (2026-12-14) code: exponential passive frontal barrier `k1*exp(-k2*(theta-theta_lim))`, non-zero passive torque channel (`TauPas`) on Tab 1 `chtPasTorque` and Tab 2 `chtTorque`, wide `[-10, +10] deg` frontal active with `+6 deg` 3D anatomical rest offset (`StopDeg = -10.5 deg`), mandatory `(0, 0)` active startup, real-time `serPhaseNow` (`Current arm (3D)`) transversal sync in `Start active` and `Replay`, plus `CaseC17` (`103 PASS`) and `30/30` RK4 crosscheck | Resolved |
| ISS-193 | FP / trials, report, handout | Demo-2 revision (2026-12-14) analysis and report: exponential rate `k2` sweep (`5..60 1/rad`, `C=3.5` smooth vs `C=2.0` underdamped), passive torque validation, 6-ratio wide `[-10, +10] deg` Lissajous trials from `(0, 0)`, 3x 300-DPI plots, 5 authentic Delphi 13 CE captures, `rev3e_patch.py` (`Section R.5`, `Tables R.6..R.7` at `11 pt`, `Figures R.32..R.39`, `39` resynced listings), 107-page Word COM PDF, and 4-page Demo Handout PDF | Resolved |
| ISS-195 | A3 / model, UI, data, report, handout | Demo-2 revision (2026-12-14 and 2026-12-16): added `Peak Time tp (s)` and `Save/Load Params` (`.txt`/`.dat`) with 9 verified `Data/` presets and `CaseC10` (`0` warnings/failures), typed `C_MAX_DT: Double`, rebuilt Delphi 13 CE binary, appended `Section R.3` (`Tables R.11..R.15`, `Fig. R.7`, 4 live captures `Figs. R.8..R.11`), 82-page Word COM PDF, 7-page Demo Handout PDF, and 23-entry clean submission ZIP | Resolved |

---

### ISS-001 - Integration step printed as "10 sec"

- **Source:** `Materials/HH Simulation.pdf`, slides "HH-Sim 1", ABE, APG, C-F.
- **Analysis:** The lecturer's source code (`hh source code1.docx`) and the
  slide "APP Simulation Result" (`dt = 10 sec`, `dx = 0.4 mm`) use time in ms.
  A 10 s step would make an HH simulation meaningless. The micro sign was lost
  in the PDF export: the step is **10 us = 0.01 ms**.
- **Resolution:** default `dt = 0.01 ms` in every tab.

### ISS-002 - `alpha_m` typo on the slide

- **Source:** `Materials/HH model.pdf` shows `0.1(v + 2.5)/(exp(0.1v + 2.5) - 1)`.
- **Analysis:** The lecturer's code, the senior reports and Hodgkin & Huxley
  (1952) all use `0.1(v + 25)`. With `v + 2.5` the singularity of numerator
  and denominator would no longer coincide.
- **Resolution:** `alpha_m = 0.1(v+25)/(exp(0.1v+2.5)-1)` implemented.

### ISS-003 - PDE coefficient on the slide

- **Source:** `HH Simulation.pdf`, slide "Partial Differential Equation Solution".
- **Derivation:** `d2v/dx2 = (ro+ri)(Cm dv/dt + gm v)` gives
  `dv/dt = d2v/dx2 / ((ro+ri) Cm) - gm v / Cm`. The coefficient is
  `[(ro+ri) Cm]^-1`, not `(ro+ri) Cm^-1`. The lecturer's code divides by
  `cm*(ro+ri)`, which agrees with the derivation.
- **Resolution:** `D = 1/((ro+ri) cm)` used; derivation to be shown in the
  report (Problem 2).
- **Correction (session 8):** the slide image shows the brackets,
  `[(ro+ri) Cm]^-1`; they were lost in the text extraction of the PDF that
  this issue was based on. With `Cm` the capacitance per unit length (the
  slide gives 1.6e-9 mF/mm) the slide is correct and identical to `D`.
  The only defect of that slide is the missing bracket around the second
  difference in the last line (the factor multiplies the whole difference).
  Sheet 4 and the report were corrected.

### ISS-004 - `vm[0,i]` in the lecturer's propagation code

- **Source:** lecturer material `Propagation model computation.docx` (not redistributed):
  `... -(k*gm*vm[0,i]/cm);`
- **Analysis:** The membrane term of node `j` should use `vm[j,i]`. Using node
  0 makes every node leak according to the first node's voltage. This is
  probably a transcription error.
- **Action:** `HHModel.pas` uses the local node voltage. Confirm with the
  lecturer before stating it as an error in the report.

### ISS-005 - `+1e-9` in the rate denominators (senior and peer code)

- **Analysis:** At `v = -25` (`alpha_m`) and `v = -10` (`alpha_n`), numerator
  and denominator both vanish. Adding `1e-9` gives `0/1e-9 = 0`, while the
  correct limits are 1.0 and 0.1 (L'Hopital). Away from these points the hack
  biases the result slightly.
- **Resolution:** `ExpRatio(x) = x/(exp(x)-1)`, with a 2nd-order Taylor series
  for `|x| < 1e-4`. Verified: `alpha_m(-25) = 1.000000`, `alpha_n(-10) = 0.100000`.

### ISS-006 - Senior APP was a pure diffusion of the APG output

- **Analysis:** `vm[j,i+1] = vm[j,i] + D (vm[j-1,i] - 2 vm[j,i] + vm[j+1,i])`,
  with `D = 0.05` chosen arbitrarily and no membrane current. The signal can
  only spread and decay; it cannot regenerate. This contradicts Problem 3
  ("how the model can exhibit the propagation").
- **Resolution:** cable equation with an HH membrane at every node (active),
  plus a passive `gm` mode for comparison.

### ISS-007 - Lecturer RK4 is not a coupled RK4

- **Analysis:** The week-9 code freezes `alpha/beta` at `v(t)`, advances
  `n, m, h` with separate scalar RK4 steps, then advances `v` with the new
  gates held constant. Formally this is a splitting scheme, not a 4th-order
  method for the coupled system.
- **Resolution:** both are implemented (selectable in the GUI). At
  `dt = 0.01 ms` the two differ by at most 0.01 ms in spike times and ISI in all tested cases
  (e.g. Jin = -7: 17.14 vs 17.15 ms), so results are comparable with the
  lecturer's program.

### ISS-008 - Repository hygiene

- **Analysis:** `git status` showed every folder untracked, with no commits and
  no `.gitignore`, including a z-lib copy of Enoka's textbook, the lecturer's
  slides and the senior's reports. Pushing these to a public GitHub repository
  would breach copyright and academic integrity norms.
- **Resolution:** root `.gitignore` versions only own work.

### ISS-009 - Write access denied on the local folder

- **Update 2026-11-01 (session 3):** I allow-listed
  `C:\Program Files\WindowsApps\Claude_4.4212.0.0_x64__pzs8sxrjxfjjc\Claude.exe`
  in Controlled Folder Access. Writes are still denied, both through the
  bridge file commit and through the shell. Either the write is performed by
  a different process than `Claude.exe`, or the cause is the NTFS
  permissions of `C:\Users\Sem 7`. Next diagnostic step: Defender event
  1123 (it names the blocked process) and `icacls`. Allow-listing a
  versioned `WindowsApps` path must also be repeated after every Claude
  update.
- **Root cause (2026-11-01, session 4):** NTFS permissions, not Controlled
  Folder Access. Defender logged no event 1123 for the folder, and `icacls`
  showed only inherited `BUILTIN\Users:(RX)`, i.e. read/execute without
  write. The folder sits directly under `C:\Users` (outside the user
  profile), so it inherits the restrictive `C:\Users` ACL.
- **Resolution:** I added explicit `(OI)(CI)(F)` entries for
  `Everyone` and `BUILTIN\Users` on the folder. Writes now succeed, and all
  session 1-3 files were written into the repository tree.
- **Follow-up (optional hardening):** `Everyone:(F)` is broader than needed.
  Replace it with Modify rights for my account only, then re-test
  write access.

- **Symptom:** `device_commit_files` returned "Windows denied access ... If
  Controlled Folder Access is on, add this app ..."; shell writes return
  `Permission denied`. The folder can still be read.
- **My action:** Windows Security -> Virus & threat protection ->
  Ransomware protection -> Controlled folder access -> "Allow an app through
  Controlled folder access" -> add the Claude desktop app. Alternatively,
  check that the folder is not read-only.

### ISS-010 - First Delphi 13 build pending

- `HHModel.pas` is compiled and tested with FPC 3.2.2 (Delphi mode).
  `Unit1.pas` compiles against VCL/TeeChart stubs only, so property names such
  as `TChart.Legend.LegendStyle` and `TLineSeries.TreatNulls` still need the
  real compiler.
- Embarcadero states that TeeChart Standard ships with RAD Studio 13. Whether
  the Community Edition includes it is unconfirmed: check the Tool Palette for
  the "TeeChart Std" category.

### ISS-011 - Paper metadata for Problem 4

- Amini et al. (2005): verified (IEEE TNSRE 13(2):120-124,
  doi:10.1109/TNSRE.2005.847379).
- Haghiri et al. (2021): title and authors verified. Volume 68, issue 1 (IEEE
  TCAS-I) is taken from the senior report; pages and DOI still need to be
  checked against the PDF.

### ISS-012 - Stability of the explicit cable scheme

- FTCS for `dv/dt = D d2v/dx2 + f` is stable only for `r = D k / h^2 <= 0.5`.
  With squid parameters (`D = 0.336 cm2/ms`): `h = 0.1 cm, k = 0.01 ms` gives
  `r = 0.336` (stable); `h = 0.05 cm, k = 0.01 ms` gives `r = 1.345`
  (unstable).
- **Mitigation:** the solver refuses to run when `r > 0.5` and reports the
  maximum admissible `k = h^2/(2D)`.

### ISS-013 - Boundary artefact at the sealed end

- With zero-flux ghost nodes, the AP peak at the last node is about 37 mV,
  against about 33 mV in the axon interior, because the axial current cannot
  leave the terminal. This is physically consistent with a sealed terminal.
- **Mitigation:** conduction velocity is measured between 25 % and 75 % of the
  axon length, away from both boundaries.

### ISS-014 - Small currents hidden on the shared current axis

- **Found in:** a static preview of the UI v2 styling (`preview_tab1_APG.png`).
  With JNa/JK spanning about +/-800 uA/cm2, JL (about +/-25) and Jin (-10)
  sit flat on the zero line.
- **Resolution:** JL is drawn on a green right axis; the Jin trace was removed
  from the currents chart because it is already shown in the Vm chart.

### ISS-015 - TeeChart calls to confirm on the first real build

- UI v2 relies on `Legend.CheckBoxes`, `Legend.Frame.Visible`,
  `Zoom.Pen.Color`, `Gradient.Visible`, `TChart.Draw(Canvas, Rect)` (PNG
  export), `OnZoom/OnScroll/OnUndoZoom`, `Axis.CalcPosPoint`,
  `Axis.SetMinMax`, `ChartRect` and `TLineSeries.TreatNulls`. These are
  standard TeeChart members, but they were compiled only against stubs. If
  one is missing in the installed TeeChart version, the compiler error names
  it: report it verbatim and the line is replaced.

### ISS-016 - Coding-standard prefixes

- The `delphi-standards` skill requires `A` (parameters), `L` (locals) and
  `C_` (constants) prefixes, and forbids `Break`/`Continue` and `Exit`
  outside guard clauses. `Unit1.pas` v2 follows these rules; `HHModel.pas`
  keeps the session-1 naming (verified numerics). Renaming it is cosmetic and
  should be done in one pass together with a `TestHH` regression run.

### ISS-017 - Inconsistencies inside the assigned papers

- Amini et al. (2005): the Methods section specifies a 150 nA stimulus, the
  caption of Fig. 4 says 100 nA. `DeltaP = P0 - P1` is said to be positive for
  a phase delay, but a delay gives P1 > P0 (negative); the Results text uses
  "phase delay (negative DeltaPhi)".
- Haghiri et al. (2021): the error evaluation is reported for "dt = 10 ms"
  (implausible for HH kinetics, probably a lost prefix as in ISS-001). The
  Nobel Prize is dated 1961 instead of 1963. The single spike at I = 2 uA/cm2
  (Fig. 3(a)) is reproduced by this project's simulator only when the gates
  start at zero: zero gates give a spike at 4.1 ms for Jin = -2 and at 5.4 ms
  even with Jin = 0, while a membrane at rest does not fire. It is therefore
  most likely an initial-condition artefact (inference). The paper also does
  not state how the standard HH equations produce the IB and LTS patterns.
- **Mitigation:** these points are stated as critical notes in the Problem 4
  draft instead of being repeated as facts.

### ISS-018 - Assigned papers inside the repository tree

- Both PDFs are stored in `Assignment 1_HH Model/`. Their footer reads
  "Personal use is permitted, but republication/redistribution requires IEEE
  permission".
- **Resolution:** `/Assignment 1_HH Model/*.pdf` and `**/References/` added
  to `.gitignore`. Recommended layout: move papers into
  `Assignment N/References/`.

### ISS-019 - EInvalidCast on a plain mouse wheel over a chart

- **Report (2026-11-01, first real run):** turning the wheel without Ctrl over a
  chart raised `EInvalidCast: Invalid class typecast` (debugger first-chance
  notification).
- **Analysis:** UI v2 handled only Ctrl + wheel in `FormMouseWheel`, so a
  plain wheel was left to TeeChart's own wheel scrolling. That scrolling
  fires `OnScroll`, and the chart event handlers cast the sender with
  `Sender as TChart`. The most likely cause is that TeeChart passes a sender
  that is not the chart for wheel-initiated scrolls _(inference: the call
  stack was not captured)_.
- **Fix (UI v3):** `TForm1.MouseWheelHandler` overrides the form-level
  wheel routing that VCL uses for every child control. A wheel over a chart
  is consumed there and zooms at the cursor (Shift + wheel: time axis only),
  so TeeChart never receives it. Every chart handler now checks
  `Sender is TChart` instead of using `as`. The interaction help text was
  updated. **Retest required.**

### ISS-020 - Access violation in the refractory example at 2.0 ms

- **Report:** moving the refractory track bar to 2.0 ms raised
  `access violation ... read of address 0x00000040`. Afterwards the example
  chart stayed black, even after a new sweep.
- **Analysis:** the numerical part was re-run headless for intervals of
  1-8 ms: all traces are finite (Vm between -81.2 and 37.1 mV), and the
  threshold is NaN (absolute refractory) for intervals up to 4 ms. What
  differs at 2.0 ms is the UI path. The example chart dropped from three
  series (8 ms) to two (no threshold trace), and the series were freed and
  re-created while legend check boxes were shown. A nil read at offset 0x40
  during painting, which leaves a permanently black chart, fits the legend
  still referencing a freed series _(inference: no call stack yet)_.
- **Mitigation (UI v3):** the example chart owns three permanent series.
  Only their points are replaced, and the third series is deactivated (and
  its legend title explains why) inside the absolute refractory period.
  `ClearChart` switches legend check boxes off while a chart's series list
  is rebuilt and `FinishChart` switches them on again. `Application.OnException`
  writes any remaining exception to `HHSimulator_error.log` (next to the exe)
  and shows a dialog at most once per 2 s for the same error.
- **If it recurs:** press _Break_ in the debugger notification and copy the
  Call Stack window, or send the log file.

### ISS-021 - Missing gate-vs-Vm plots

- The senior program plots m, h and n against Vm. UI v2 offered this only as
  a check box on the gating chart.
- **Resolution:** new tab "2. Gating Phase Plots" with m, h and n against Vm
  over their steady-state curves x_inf(Vm), plus tau_m, tau_h and tau_n
  against Vm (log scale). The loops are thereby explained as the lag of each
  gate behind x_inf. The check box was removed.

### ISS-022 - Known limitations (documented, not defects)

1. Explicit FTCS cable scheme: stable only for r = D k / h^2 <= 0.5 (ISS-012).
   The run is refused otherwise; the Crank-Nicolson option has no such limit
   (ISS-030).
2. An action potential is defined as an upward crossing of Vm = 0 mV.
   Graded responses that stay below 0 mV (for example during the relative
   refractory period) are not counted as APs.
3. Refractory thresholds come from bisection (16 steps) on |J2| in
   [0, |J2|max]. The resolution is |J2|max/65536 (about 0.008 uA/cm2 for
   500), and the absolute refractory period is operational: no AP up to
   |J2|max, for the chosen pulse width.
4. Steady ISI uses spikes after the discard time. Near the onset of
   repetitive firing (long ISI) fewer than two spikes may remain, giving
   "n/a". The onset of depolarization block is the first level with "n/a"
   after repetitive firing has started.
5. The cable model assumes a uniform axon with sealed ends (or the APG
   waveform imposed at x = 0). The lecturer's slide gives Cm per unit length
   but not ri, ro and gm, so the lecturer preset uses a = 5 um and
   Ri = 35.4 ohm.cm, which reproduce the attenuation of the lecturer's plot
   (ISS-029). Temperature scales the gate rates only, not the conductances.
6. APG stores every sample. The number of steps is limited to 5e6, and
   plotting is decimated to about 8000 points per series.
7. "Lecturer sequential RK4" is a splitting scheme (ISS-007), offered for
   comparison only.
8. Computation runs on the UI thread. During sweeps the window only updates
   the status bar, and re-entrant clicks are ignored (`FBusy`).
9. Flat buttons are TPanel controls: they show hover and pressed colours but
   cannot take keyboard focus. F5 (run the active tab), F1 (theory sheet of
   the active tab), Esc (stop the animation or close a sheet) and Alt+F4
   cover the keyboard.
10. The error log is written next to the executable (`Win32\Debug`), so that
    folder must be writable.

### ISS-023 - Axon length 0-6 cm here, 0-2 mm in the lecturer and senior programs

- **Observation (user, session 6):** the APP x axis runs from 0 to 6 cm,
  while the lecturer's and the senior's programs show 0 to 2 mm.
- **Analysis:** deliberate, and not a change of the equations. The cable PDE
  (sheet 4) and the FTCS scheme (sheet 5) are the lecturer's; only the fibre
  geometry differs. The program uses the squid giant axon of HH 1952
  (a = 238 um, Ri = 35.4 ohm.cm) because that case can be validated: 12.0 m/s
  at 6.3 deg C and 18.2 m/s at 18.5 deg C against 18.8 m/s calculated and
  21.2 m/s measured by HH 1952. With about 12 m/s and an AP lasting about
  2 ms, the AP is about 2.4 cm long, so a 2 mm squid axon would be shorter
  than the AP itself and no travelling wave could be seen. Hence 6 cm.
- The lecturer's constants (Cm per unit length 1.6e-9 mF/mm, dx = 0.4 mm)
  imply a much thinner fibre (inference from the slide values, needs
  confirmation by the lecturer). The senior program labels x in mm but uses
  a lumped diffusion coefficient without fibre geometry.
- **Resolution (UI v4):** lengths are entered and shown in mm, and a preset
  "Lecturer scale (2 mm)" was added: a = 1 um, 2 mm axon, h = 0.1 mm
  (r = 0.14), recording sites every 0.4 mm, conduction velocity about
  0.78 m/s (Python reference). The squid preset stays the default because it
  is the validated one. The report states both.

### ISS-024 - Sheet windows: points to confirm on the first Delphi build

1. The sheet PNG (130 dpi, 998 px wide) is shown unscaled by `TImage`. On a
   display scaled to 150 % it looks smaller than the form text; Copy and
   Save use the full resolution. A zoom option can be added if needed.
2. Sheet windows are owned by the main form (`PopupParent`), stay above it
   and cascade along the right edge of the work area.
3. `TLabel.EllipsisPosition`, `PopupMode`/`PopupParent` and
   `Screen.MonitorFromWindow` were checked against stubs only.
4. After editing a sheet (.tex), run `build_sheets.py` and rebuild the
   project; the PNG files are linked into the executable at build time.

### ISS-025 - 3D mesh: resolution and drawing order

- The mesh is sub-sampled to at most 46 x-lines and 91 t-lines (last node
  and frame always included) to keep GDI drawing fast; detail between lines
  is visible in the heat map, which keeps full resolution.
- Hidden lines are removed by drawing white-filled cells from far to near
  (rows by x, columns by t, order chosen from the sign of cos(yaw) and
  sin(yaw)). This is valid for the orthographic projection used, with pitch
  limited to 0..80 deg; checked visually with `mesh_preview.py`.

### ISS-026 - Flicker of the 3D space-time views during animation

- **Observation (user, session 7):** the 3D waterfall and 3D mesh flicker
  when Play runs or the time slider moves; it is hard to tell the moving
  profile from the static surface.
- **Cause:** every frame called `pbSpaceTime.Invalidate`. A `TPaintBox` has
  no window of its own, so Windows first erases its area on the parent panel
  (white) and the view is then drawn again element by element directly on
  the screen (for the mesh about 2,700 polygons). The visible white frame
  plus the progressive redraw is the flicker. The whole surface was also
  recomputed 25 times per second although only the profile changes.
- **Fix (UI v4.1):** off-screen buffer (`FSpaceBuffer`) copied with one
  `Draw`; cached surface layer (`FSpaceCache`) rebuilt only when the view,
  yaw, pitch, size or run changes; the per-frame overlay draws only the
  black profile and the caption; `RefreshSpaceTime` paints directly during
  animation instead of invalidating. The projection is auto-fitted so no
  angle clips the surface.
- **Retest:** Play with each view; drag yaw and pitch (the surface is
  rebuilt while dragging, which is expected to be fast but is not cached).

### ISS-027 - Report figures from older program versions

- Figures 2.1, 2.3, 2.5, 2.6 and 2.8(a) were captured with UI v2/v3 (old
  caption "Hodgkin-Huxley Neuron Simulator - Biocybernetics Assignment 1");
  the numerical results are unchanged since then (HHModel.pas not modified).
  Figure 2.8(b) shows the clipped mesh fixed in v4.1.
- **Action:** capture tabs 1, 3, 4 and the 3D waterfall/mesh with v4.1 and
  rebuild with `Report/source/build_report.py`, or paste them in Word.
- Equation numbers are typeset inside the equation with em-quad spaces; Word
  shows the spacing, LibreOffice collapses it (preview only).

### ISS-028 - Stale legend entries after a new APP run

- **Observation (user, session 8):** after switching to the lecturer
  preset, the curves were new but the legends still listed
  "x = 12.00 mm ... 60.00 mm" and "t = 1.72 ... 10.28 ms" of the squid run.
- **Analysis:** every run frees the series and creates new ones. The legend
  entry of the time-slider series, whose title is re-assigned on every
  frame, was always correct, so TeeChart refreshes a legend text when a
  title changes but kept the old texts for the newly created series
  (inference from the observed behaviour; the TeeChart source is not
  available to confirm).
- **Fix (UI v4.2):** `FinishChart` re-assigns every series title and toggles
  the legend visibility after a rebuild, for all charts. **Retest:** squid
  run, then lecturer run, and compare the legends.

### ISS-029 - One wave only in tab 5; lecturer's APP setting

- **Observation (user, session 8):** the lecturer's and the senior's plots
  show several waves; tab 5 showed one, and the lecturer directs the
  passive cable (slide "Partial Differential Equation Solution").
- **Analysis:** the several ridges are successive action potentials in time
  on one axon, not several axons. The lecturer's program loads the APG
  output ("Load Data") and propagates it along a passive 2 mm cable
  (dx = 0.4 mm, dt = 10 us); tab 5 used one current pulse.
- **Resolution:** excitation "APG waveform (tab 1)" imposes the tab-1 APG
  trace on node 0, and "Current pulses" allows a pulse train. The lecturer
  preset (default) uses the passive cable with the APG drive: four action
  potentials (2.91, 17.84, 32.49, 47.12 ms) give four attenuated waves with
  peaks 35.3, -9.5, -32.7, -45.0, -50.4, -51.9 mV at 0 to 2.0 mm
  (lambda = 1.02 mm), identical in HHModel and the Python reference.
- The Vm(x) snapshots are taken at six evenly spaced instants; a snapshot
  between two waves shows an almost flat (recovering) profile, which is
  correct. The time slider shows any instant.

### ISS-030 - Crank-Nicolson scheme

- The lecturer's propagation code contains a Crank-Nicolson line, written
  inside the explicit loop with values of level n+1 that are not yet
  computed (a transcription that only approximates the scheme). The senior
  program also offers it.
- **Resolution:** `csCrankNicolson` in `SimulateCable`: trapezoidal rule for
  the diffusion term, explicit membrane and stimulus terms, tridiagonal
  system solved with the Thomas algorithm, sealed ends via ghost nodes,
  Dirichlet row for the APG drive. Squid axon, h = 0.5 mm, k = 0.01 ms
  (r = 1.345): FTCS refused, Crank-Nicolson 12.12 m/s (FTCS with
  k = 0.0025 ms: 12.25 m/s).

### ISS-031 - ABE and C-F converter of the lecturer's simulator

- The lecturer's HH-Sim 1 has tabs for anode break excitation (ABE) and the
  current-to-frequency (C-F) converter. Neither is asked in Problems 1-4.
- C-F converter: identical to tab 4 (constant Jin, steady frequency); the
  tab was renamed. The lecturer's range -7 to -40 uA/cm2 is inside the
  default sweep (0 to -70 uA/cm2), which also shows onset and block.
- ABE: available in tab 1 with a positive step (hyperpolarizing in HH sign),
  e.g. +5 uA/cm2 from 5 to 25 ms. With the membrane starting at rest, a
  rebound spike occurs for +3 and +5 uA/cm2 but not for +1, +1.5 and +2
  (the slide reports +2 as well; the threshold lies between 2 and 3 and
  depends on the pulse duration and initial state). Not added as a tab.
- Lecturer constants: Cm = 0.001 mF/cm2 = 1 uF/cm2 (used); dt = 10 us
  (used); APP Cm = 1.6e-9 mF/mm per unit length (= 2 pi a Cm, a = 2.5e-2 um
  for Cm = 1 uF/cm2, not physiological; the preset matches the attenuation
  instead, ISS-029); dx = 0.4 mm (used by the lecturer preset).

### ISS-032 - Repeated rows in the tab 5 memo on a coarse grid

- Seen in the Figure 2.10 screenshot (lecturer preset, 6 nodes): the peak
  table listed x = 0.00, 0.00, 0.40, 0.80, 0.80, 0.80, 1.20, ... because
  `ReportCable` prints 11 rows at `Round(i (N - 1) / 10)`, and Delphi's
  banker's rounding maps several rows onto the same node when N < 11.
  `PlotCable` had the same weakness when the recording sites (2-8) exceed
  the node count.
- **Resolution:** `ReportCable` skips a node equal to the previous one;
  `PlotCable` uses `Min(ASites, NNodes)`. Values unchanged, only duplicates
  removed. Figure 2.10 has to be captured again.

### ISS-033 - Python references ran in CI without any assertion

- The workflow executed `hh_reference_apg.py` and `hh_reference_app.py`,
  which only print. A wrong result would still pass; only a crash failed
  the step, so the "independent cross-check" was not enforced.
- **Resolution:** `crosscheck.py` imports the three references and compares
  them with the fresh harness output (`actual.txt`): spike count exact, ISI
  0.02 ms, peak 0.05 mV, staircase times 0.02 ms, squid velocity 1 % (the
  Python reference takes the crossing on the time grid, the harness
  interpolates: 12.097 vs 12.037 m/s), lecturer passive peaks 0.15 mV.
  A mutated golden file (ISI 14.90, peak -9.9) is reported as 2 failures.

### ISS-034 - Node 20 removed from GitHub-hosted runners

- GitHub announced on 2026-09-23 that Node 20 is no longer available on
  hosted runners and the `ACTIONS_ALLOW_USE_UNSECURE_NODE_VERSION` opt-out
  was removed. The workflow used `actions/checkout@v4` and
  `actions/setup-python@v5` (Node 20 releases).
- **Resolution:** bumped to `actions/checkout@v6` and
  `actions/setup-python@v6`; validated with actionlint 1.7.7. The remote
  file tools may not write `.github/workflows/`, so I copy the
  new workflow file into place before the first push.

### ISS-035 - Visual design created at run time

- The lecturer checks the form in the Delphi Form Designer before the
  program is run. Up to UI v4.2 the charts were bare `TChart` objects in
  `Unit1.dfm`: titles, axes, legends, colours and every series were set or
  created in `FormCreate` and the plot routines, the parameter tables were
  filled in code, and the equations of tab 6 were loaded from resources.
- **Resolution (UI v4.3):** `design10.py` rewrote the IDE-saved form: all
  chart properties and 48 series as design-time objects, events bound in
  the form, parameter rows, memo text and equation pictures stored in the
  form. Only TeeChart properties that appear in DFM files saved by recent
  Delphi versions (senior projects) or that the old code already set were
  used. If the IDE reports an unknown property when opening the form,
  choose Ignore, save, and report the property name.
- Remaining run-time parts: data of the series, titles that depend on a
  run (tab 5), colours of a changed number of recording sites, and the
  heat map / 3D views drawn on `pbSpaceTime`.

### ISS-036 - Life dates of Lagrange on the lecture slide

- **Source:** `Materials/Lagrangian and Hamiltonian Mechanics.pdf`, slide 2:
  "Joseph-Louis Lagrange ... 1756-1813".
- **Analysis:** Lagrange was born in Turin on 25 January 1736 and died in
  Paris on 10 April 1813. The dates of Hamilton (1805-1865) are correct.
- **Action:** I do not repeat the dates in my report.

### ISS-037 - "The Hamiltonian is a conserved quantity" without conditions

- **Source:** same slides, table "Differences" (row 5) and slide "Hamiltonian
  formulation" (`H = m v^2 - (T - V) = T + V`).
- **Analysis:** `H = sum p q' - L` equals `T + V` only if the constraints do
  not change with time, and H is conserved only if L has no explicit time
  dependence. Both conditions hold for the pendulum of Problem 2.
- **Action:** I state the conditions in one sentence in Section 1.3.

### ISS-038 - Coordinate names and angle convention of the assignment sheet

- **Source:** `lagrangian-Hamiltonian Assignment#2.pdf`, Problem 2(a):
  "spherical polar coordinates r, phi, z".
- **Analysis:** the spherical coordinates of the figure are `(r, theta, phi)`;
  `z` belongs to the cylindrical set `(rho, phi, z)`. In the figure theta is
  measured from the upward z axis, so the bob hangs at theta = pi and the
  gravity term of the theta equation is positive.
- **Mitigation:** I keep the figure's convention, state where the bob hangs
  and give the familiar form in `alpha = pi - theta` (Section 2.2.3).

### ISS-039 - Double dot in the problem statement (Section 2.1)

- **Analysis:** the Word accent "dot" of Problem 1(a) and 1(b) was applied to
  a theta that already carried a dot, so it read like a second derivative.
- **Resolution:** the build script replaced the two base characters by a
  plain theta; the rest of Section 2.1 is unchanged.

### ISS-040 - Senior report of the same assignment (2025), reference only

- **Source:** A2 report of Senior D (2025, not redistributed).
- **Analysis:** the report writes `L = 1/2 m thetadot^2 - V` and
  `p = m thetadot`. This is correct if theta is a distance (the lecture uses
  x the same way), but for an angle `m thetadot^2` has the unit kg/s^2 and
  the moment of inertia is needed. Problem 1 does not say which, so I write
  `T = 1/2 M thetadot^2` with M = m for a distance and M = I for an angle.
  Further points: Hamilton's principle is not used (the proof asked in
  Problem 1 is missing), r is treated as a coordinate although `rdot^2` is
  missing in T, and H contains `p_r/(2m)` (not squared).
- **What I reused:** nothing directly; the final theta and phi equations of
  that report agree with mine.

### ISS-041 - Senior Final Project motion equation (shoulder joint)

- **Source:** FP program of Senior A (shoulder joint, `Unit1.pas`,
  `motioneq`, lines 128-132); the same procedure is in the FP programs of
  Senior B and Senior C (not redistributed).
- **Analysis:**
  1. By operator precedence only the gravity term is divided by the
     inertia; damping, stiffness, active torque and the centrifugal term
     are not.
  2. Passive torques enter with a positive sign and are only restoring
     because negative values are typed into the edit fields.
  3. The rest posture lies on the pole of the spherical coordinates
     (theta = 0), where phi is undefined; the constant 0.3726 added to the
     denominator hides the singularity but changes the dynamics.
  4. Constants 3.52 kg and 0.313 m are hard-coded and differ from the report.
  5. `phi := 30` (degrees) is used inside trigonometric functions (radians).
  6. The Runge-Kutta-Nystroem update is correct and reusable (the report
     writes the last divisor as 4 instead of 3).
- **Consequence for my FP:** one planar pendulum per anatomical plane in the
  angle from the hanging position, passive and active torques as generalized
  forces with their physical sign, parameters from BW and BH.

### ISS-042 - Kinetic energy in the senior FP reports

- **Analysis:** `Ek = 1/2 m v^2 + 1/2 I thetadot^2` with `I = I_O` counts the
  rotation twice; for a rigid segment either `1/2 m v_G^2 + 1/2 I_G omega^2`
  or `1/2 I_O omega^2`. One revision (Senior C) uses
  `I_O = 7 m l^2/12`; for a uniform rod about its end `I_O = m l^2/3`.
- **Action:** for my FP.

### ISS-043 - PID and parameter adaptation in the senior FP programs

- **Analysis:** `pid := pidbef + (Kp e + Ki h sum(e) + Kd (-thetadot))` adds
  the full positional PID output to the previous output at every step (an
  extra integrator). In the adaptation `p := p - eta dV/dp`, Ki uses a fixed
  0.01 instead of the learning rate. The lecture slide of the adaptive PID
  (Control Eng. 2, p. 63) contains the learning rate eta; the FP handout
  writes `p = p - dV/dp` without it.
- **Action:** for Assignment 3 and my FP.

### ISS-044 - Discrete PID "Model I" on the controller slide

- **Source:** `Materials/control eng in biomedical application 1_
Controller.pdf`, p. 42 (Model I), also p. 43 (Model II).
- **Analysis:** with `U/E = Kp + Kd (z-1)/z + Ki z/(z-1)` (p. 41) the common
  denominator `z(z-1)` gives the numerator `Kp z(z-1) + Kd (z-1)^2 + Ki z^2`;
  the slide writes `Ki z`. With the slide's own integrator the difference
  equation is `u[n] = u[n-1] + (Kp+Kd+Ki) e[n] - (Kp+2Kd) e[n-1] + Kd e[n-2]`;
  the slide's version delays the integral term by one sample. I checked the
  expansion by hand. The Ziegler-Nichols tables of `PID ZN METHOD.pdf` are
  consistent (`Ki = Kp/Ti`, `Kd = Kp Td`).
- **Action:** I will confirm this with the lecturer before Assignment 3.

### ISS-045 - Numerical details of the A2 program

- RK4 is not symplectic, so H drifts slowly; my program reports the drift
  (4e-10 m g l over 20 s at a 1 ms step).
- For planar motion (`phidot = 0`, `p_phi = 0`) the terms with `cot(theta)`
  and `1/sin^3(theta)` are 0 times a value that is infinite when the bob
  passes the vertical axis. `PendulumModel.pas` sets these terms to zero
  when phidot (or p_phi) is exactly zero. Start angles on the axis
  (alpha0 = 0 or 180 deg) are refused by the form.

### ISS-046 - Missing content type for the EMF logo (report build)

- **Analysis:** the cover image of my template is an EMF file, and the first
  A2 build registered only PNG in `[Content_Types].xml`; Word reports such a
  package as damaged. Found before delivery (python-docx refused the file).
- **Resolution:** `build_report.py` registers a content type for every media
  extension in the package.

### ISS-047 - Corrections to my first A2 report draft

- **Problem 1:** the draft used `I = m l^2` ("bob on a link") from Problem 2,
  although Problem 1 has no length. I now write the general inertia M of
  the coordinate (M = m for a distance, as in the lecture; M = I for an
  angle), so `p = M thetadot` and `pdot = F` give F = m a or torque =
  I alpha.
- **Problem 2(a):** the draft derived the velocity with a free r and set
  r = l afterwards, which left `rdot` terms in the derivation. I now set
  r = l and rdot = 0 from the start.
- **Problem 2(b):** I added Section 2.2.5, which explains that the equations
  of motion give accelerations (Lagrange) or rates (Hamilton) and that the
  position follows from integrating them (numerically with RK4).
- **Length:** 27 pages reduced to 14 (shorter theory, four figures, one
  results table).
- **Verification:** the Python scripts (SymPy and an RK4 simulation) were
  replaced by the Delphi program in `Program/` and an FPC test of its
  numerical unit in CI.

### ISS-048 - Derivations of my second A2 draft too short

- **Problem:** while shortening the report I also shortened the derivations,
  so most blocks went straight to the highlighted result without the steps
  in between.
- **Fix:** I restored the full step-by-step derivations of my first draft
  (each step from a known quantity and a named rule: Taylor expansion,
  integration by parts, fundamental lemma, chain and product rule,
  Legendre transform), keeping the corrections of ISS-047. The equation
  numbers of the results are unchanged, so the code comments still match.
- **Format:** prose paragraphs keep my first-line indent (1 cm) and use full
  sentences instead of most colons and semicolons. Multi-line derivations
  are written as one full equation per row, because a row that starts with
  "=" is shown as a missing operand in LibreOffice.
- **Result:** 16 pages instead of 14.

### ISS-049 - ZN Method 1 applied to an oscillatory plant

- **Source:** `Materials/PID ZN METHOD.pdf`, p. 2 (reaction curve of
  `G(s) = K e^(-L s)/(T s + 1)`, slope `R = K/T`) and p. 3 (P: `Kp = 1/RL`,
  PI: `Kp = 0.9/RL`, `Ki = 0.27/RL^2`, PID: `Kp = 1.2/RL`, `Ki = 0.6/RL^2`,
  `Kd = 0.6/R`). The table equals the classical `Kp = 1.2 T/(K L)`,
  `Ti = 2L`, `Td = 0.5L` with `Ki = Kp/Ti`, `Kd = Kp Td`; R is the maximum
  slope per unit step amplitude.
- **Analysis:** plant 1 is `G1(s) = 1/(s^2 + 0.5 s + 1)` with `wn = 1 rad/s`
  and `zeta = 0.25`, so the step response overshoots by
  `exp(-pi zeta/sqrt(1-zeta^2)) = 44.4 %`. The reaction-curve model assumes
  an aperiodic (S-shaped) response. The tangent construction is still
  defined: the inflection point lies at `wd t* = arccos(zeta)`, giving
  `t* = 1.3614 s`, `y* = 0.6442`, `R = wn exp(-zeta wn t*) = 0.7116 1/s`,
  `L = t* - y*/R = 0.4561 s`, `T = 1/R = 1.4053 s` (`L/T = 0.32`). My
  RK4 check (dt = 1 ms) gives R = 0.7115, L = 0.4559 s.
- **Action:** I will use the exact tangent construction and state in the
  report that the FOPDT fit of plant 1 is poor (the oscillation is not
  captured), so the resulting gains are a starting point.

### ISS-050 - The `2 x'` term of plant 2

- **Source:** problem sheet, Equation (2): `y'' = -1.5 y' - y + 2 x' + x`.
- **Senior code:** the PID programs of five seniors (A to E) and the report
  of a classmate all pass `xdot = 0`
  for the whole run. That simulates `1/(s^2 + 1.5 s + 1)`, not the given
  plant `G2(s) = (2s + 1)/(s^2 + 1.5 s + 1)`.
- **Analysis:** numerical differentiation of a step input gives a single
  spike of height `1/dt`, which is not a usable derivative. I will use the
  controllable canonical realisation `z'' = -1.5 z' - z + x`,
  `y = z + 2 z'`, which needs no derivative of the input and keeps the
  "second-order differential equation" form of the problem. With the zero
  the step response has `y'(0+) = 2` and `y''(0+) = -2`, so the slope is
  largest at `t = 0+`. There is no inflection point and the tangent passes
  through the origin, so `L = 0` and the Method 1 formulas divide by zero.
  RK4 check: R = 1.999 at t = 0, overshoot 35.9 %.
- **Action:** decision on how to make Method 1 defined for plant 2 is
  linked to ISS-051.

### ISS-051 - Critical gain Ku for second-order plants

- **Source:** `Materials/PID ZN METHOD.pdf`, p. 4 (increase Ku until the
  closed loop is marginally stable, measure Pu) and p. 5 (P: `0.5 Ku`,
  PI: `0.45 Ku`, `0.54 Ku/Pu`, PID: `0.6 Ku`, `1.2 Ku/Pu`, `0.075 Ku Pu`).
- **Analysis:** with `u = Kp e` the characteristic equations are
  `s^2 + 0.5 s + (1 + Kp) = 0` (plant 1) and
  `s^2 + (1.5 + 2 Kp) s + (1 + Kp) = 0` (plant 2). Both have positive
  coefficients for every `Kp > -1`, so the loop never becomes marginally
  stable. Plant 2 even becomes more damped as Kp grows. In a sampled
  simulation the loop does go unstable, but only because of the zero-order
  hold of the step dt. The simulated critical gain is Ku = 1000 for
  dt = 1 ms and Ku = 100 for dt = 10 ms for both plants (`Ku dt = 1.000`),
  confirmed by the eigenvalues of the one-step map of the sampled loop.
  Pu is 0.199 s / 0.625 s for plant 1 and exactly two steps for plant 2.
  These are numerical artefacts, not plant properties. (My first quick
  estimate, `0.33/dt` and `0.5/dt`, came from a growth test whose windows
  were shorter than one period of plant 1; the program uses a run of at
  least 40 s for this test.)
- **Senior code:** Seniors A, B and D read Ku from an edit box (default 1)
  and take Pu from the peaks of a damped response. Senior C (revision)
  reads Ku from a scroll bar.
- **Decision (2026-11-14):** I add an adjustable transport delay (dead time)
  theta at the plant input, default 0.1 s, as a stated modelling assumption
  (for example the electromechanical delay between stimulus and muscle
  force in FES). The program also runs theta = 0 and reports there that
  Ku does not exist. A sampled controller period was rejected because it
  leaves L = 0 for plant 2. With a delay of 0.1 s the analytic values are Ku = 5.050,
  Pu = 2.587 s (plant 1) and Ku = 8.161, Pu = 0.385 s (plant 2).

### ISS-052 - Input argument shifted by dt/2 in the lecturer RK program

- **Source:** `Materials/control eng in biomedical application 1_
  Controller.pdf`, p. 20 (Runge-Kutta-Nystrom form for `y'' = f(x, y, y')`,
  where x is the independent variable) and p. 44 (program example
  `difeq(y2+0.5*dt*(y2dot+0.5*k1), y2dot+k1, x2+0.5*dt)`).
- **Analysis:** in `difeq` the third argument is the plant input, not time,
  so `x2 + 0.5*dt` changes the input by `dt/2` inside the stages (a bias of
  0.05 % of a unit step at dt = 1 ms). Two senior programs (A and B) copied this.
- **Action:** I keep the Nystrom stage structure of p. 20 and p. 44 but hold
  the input constant over one step (zero-order hold).

### ISS-053 - How the seniors measured L and T

- **Senior code:** Seniors A and B and a classmate take L as the time when y
  first exceeds 0.25 and T as the time from there until y reaches 1.
  Senior C (first version) takes L inside the band 0.1 < y < 0.2 and T at
  63.2 % of the final value. None of them draws the tangent at the
  inflection point of p. 2.
- **Action:** I will find the inflection point from the maximum of `y'`
  (taken from the RK4 state, not from a finite difference) and draw the
  tangent on the chart.

### ISS-054 - ZN PI controller on plant 1

- **Check:** closed-loop RK4 runs (dt = 1 ms, positional PID of the
  controller slides, p. 45) with theta = 0.1 s. Plant 1, Method 1:
  R = 0.7115, L = 0.5559 s; Method 2: Ku = 5.050, Pu = 2.587 s.
- **Result:** P (Kp about 2.5) is stable with a steady-state error of
  `1/(1+Kp) = 0.286`. PID is stable (overshoot 63 % for Method 1, 51 % for
  Method 2, no steady-state error). PI is unstable for both methods: the
  oscillation grows without bound. Without delay the Method 1 PI loop
  `s^3 + 0.5 s^2 + (1 + Kp) s + Ki` has roots `-0.008 +/- 1.94j`, so it is
  only just stable. Plant 2 is stable with every ZN controller.
- **Analysis:** the ZN tables target an aperiodic process and a quarter
  decay ratio. Plant 1 has a resonance (zeta = 0.25). PI adds about 90
  degrees of phase lag at low frequency and no damping, so the resonant
  pair moves into the right half plane. The derivative term of PID adds
  the damping that is missing.
- **Action:** the program detects divergence (output bound and a growing
  oscillation envelope), stops the run and marks the controller as
  unstable instead of crashing. The report discusses it as a limitation of
  ZN tuning.

### ISS-055 - Personal names in tracked Markdown

- **Problem:** `ISSUES.md` named senior students and the lecturer (folder
  paths and program authors), and three READMEs named the lecturer.
- **Fix:** seniors are now Senior A to E, a classmate is "a classmate",
  the lecturer is "the course lecturer" (READMEs, issue entries, the A1
  README reference [2]).
- **Remaining:** earlier commits on GitHub still contain the names, and the
  report sources of A1 and A2 (`Report/source/*.md`, `.docx`, `.pdf`) cite
  the lecture notes with the lecturer's name, as IEEE requires for the
  submitted reports. Rewriting the Git history is my decision, not done.

### ISS-056 - Derivative kick of the PID law at t = 0

- **Source:** controller slides, p. 45 (`eold := e; e := r - y;
  de := (e - eold)/dt`). If `e` starts at 0, the first step gives
  `de = r/dt` and the controller output jumps to `Kd r/dt` (843 for the
  plant 1 PID of Method 1 at dt = 1 ms) for one sample.
- **Decision:** I keep the derivative on the error, as in the slides, but
  start `e_old` at the first error, so the derivative term begins at zero.
  The setpoint is treated as present before the controller starts. This
  keeps the controller-output chart readable and does not change the
  stability of any loop.

### ISS-057 - Equation rendering in my first A3 report build

- **Problem:** in the LibreOffice preview the inline symbols `t^*`, `y^*`,
  `0^+` and `\dddot z` were shown as a wrong glyph or dropped, and
  Equation (1.15) was cut at the right margin.
- **Fix:** I write `t_m`, `y_m` (time and value of the largest slope),
  `(0)` with the words "right after the step", and `\dot{\ddot z}`; long
  equations are split into rows, one full equation per row (as for A2,
  ISS-048). The equation window of the program uses the same notation.

### ISS-058 - Warnings of the first Delphi 13 build of A3

- **Found in:** my first build in Delphi 13 CE (Win32): `ZNModel.pas(323)` and
  `ZNModel.pas(672)` W1036 "Variable 'LY' might not have been initialized",
  `Unit1.pas(99)` H2269 "Overriding virtual method
  'TForm1.MouseWheelHandler' has lower visibility (protected) than base
  class 'TForm' (public)".
- **Cause:** in `SimulateOpenLoop` and `SimulateClosedLoop` the last output
  `LY` is read after the loop. The loop always runs at least once, but the
  compiler cannot prove it. `MouseWheelHandler` is public in `TForm`.
- **Fix:** `LY := 0.0` before each loop (also in `SimulatePLoop`), and
  `MouseWheelHandler` moved to the public section. Free Pascal reported
  neither case, so the Delphi build log is the reference for warnings.

### ISS-059 - Layout of the first A3 program

- **Problem:** the first version ran both methods at once and showed four
  charts with many series, and only the simulation settings could be
  edited. The earlier programs of this course, which the lecturer has seen
  at the demos, use one action per button (impulse response, step
  response, Method 1, Method 2), one chart per result, and edit fields for
  Ku, Pu, Kp, Ki, Kd and the results R, L, MP, %MP.
- **Fix (UI v2):** three tabs (Plant Model and RK4 for Problems 1 and 2, ZN
  Method 1, ZN Method 2), the names of the earlier programs with a short
  explanation in brackets, separate charts with few series (legend lists
  only series with points), editable R, L, Ku, Pu, Kp, Ki, Kd, a Test Ku
  button, CLEAR and EXIT, a message log, warnings and input checks.
  Buttons and card headers are TPanels designed in the form and painted by
  an interposer class (gradient, hover, pressed), so no custom component
  has to be installed in Delphi CE.

### ISS-060 - Impulse input

- **Source:** controller slides, p. 44: `x := 1` during the first step, then
  `x := 0`, a pulse of area dt (0.001 at dt = 1 ms), so the response is
  1000 times smaller than the impulse response g(t).
- **Decision:** `SimulateImpulse` applies `x0/dt` during one step (area x0).
  With dt = 1 ms the result differs from the exact g(t) of plant 1 by less
  than 5e-4 (test case C9). The peak of g(t) for plant 1 is 0.7115 at
  1.362 s, the slope R and the time t_m of the Method 1 tangent.

### ISS-061 - Form of UI v2 could not be opened

- **Found in:** opening Project1 in Delphi 13 after UI v2: "Error reading
  rgZN1Ctrl.Font.Color: List index out of bounds (2). TList is empty."
- **Cause:** my form generator wrote `ItemIndex = 2` before the `Font`
  properties of both radio groups. While the form is read, the radio
  buttons do not exist yet (they are made from `Items.Strings`). The font
  change that followed tried to update the selected button with index 2
  in an empty list. Delphi itself writes the font before `ItemIndex` and
  `Items.Strings`, which avoids this.
- **Fix:** both radio groups now use the Delphi order (geometry, `Color`,
  `Font`, `ItemIndex`, `Items.Strings`, `Parent*`, `TabOrder`, event); the
  redundant `Columns = 1` was removed. The generator writes the same order,
  so a regenerated form is identical.
- **Lesson:** a property that refers to a list item (`ItemIndex`) must
  follow every property that can repaint the control, and a form
  generator must copy the property order of a form saved by Delphi, not
  only its property names.
- **Note:** an earlier repair of the same error removed the `Font` lines of
  both radio groups instead. I replaced that copy with the Delphi-order
  version, which keeps the intended font. "Ignore" in the error dialog is
  not safe, because the IDE may drop components when it saves the form.

### ISS-062 - A3 workflow watched the A2 workflow file

The path filter of `.github/workflows/a3-model-regression.yml` listed
`a2-model-regression.yml` (copied from the A2 workflow). A change to the A3
workflow alone would not have started the A3 job. I found this while
reading the workflows for the Final Project and pointed both filters to
`a3-model-regression.yml`. The A1 and A2 workflows were already correct.

### ISS-063 - Wrist FP of Biomodelling, control loop outside the dynamics

My Biomodelling Final Project (wrist joint, Semester 5) integrates a free
pendulum as the target angle and then moves the "realized" angle with
`reald := reald + Kp e + Ti sum(e dt) + Td de/dt`. This is a kinematic filter.
No joint torque enters the motion equation, so the program does not show
torque control at all. Further points in the same program are listed here
so that none of them returns in the shoulder model.

1. The chart named "Torque" plots de/dt.
2. The fields named Ti and Td are used directly as the gains Ki and Kd.
3. The RMSE squares the mean of the two axis errors, so errors of opposite
   sign cancel. Each axis needs its own RMSE.
4. The stiffness term is not divided by the inertia while gravity is
   (mixed units in one acceleration).
5. Mass `0.006 BW + 0.054` (a regression for the hand), BW = 60 kg,
   BH = 160 cm and l = 0.517 m are hard-coded and not consistent.
6. The physics runs inside a 10 ms `TTimer`, so simulated time depends on
   the user interface.

For the shoulder model I reuse only the OpenGL set-up, the arm drawing, the
camera controls and the Runge-Kutta-Nystroem step (identical to the lecture
slide). The numerical core is new and has no UI dependency.

### ISS-064 - Anthropometric tables of the FP handout

The Fischer column of the segment weight table has no values for the lower
arm and the hand, so it cannot give the mass of the whole arm. The length
table has one source only (upper arm 17.20, lower arm 15.70, hand 5.75 per
cent of BH). For BW = 74 kg and BH = 171 cm the Dempster values give
m = 5.0 % of BW = 3.70 kg and l = 0.6609 m. The handout asks for a uniform
rod, so the centre of mass sits at l/2 = 0.330 m. The composite centre of
mass from the Dempster COM table is 0.276 m from the shoulder, so the
uniform rod overestimates the gravity moment by about 20 per cent. I keep
the handout assumption in the model and discuss the difference in the
report. The choice of table scales m, the inertia, the torques and the
gains by the same factor (up to 24 per cent between Clauser and
Braune-Fischer). It does not change the passive kinematics when C and k
scale with it.

### ISS-065 - Reference trajectory and RMSE of the lecturer screenshot

The handout shows the lecturer program with a flexion target close to
30 sin(2 pi 0.25 t) deg and an abduction target close to 10 cos(2 pi 0.25 t)
deg, both over about 3.5 s. These values are my reading of the figure, not
numbers given in the text. The RMSE shown there (0.819 deg) is above the
0.75 deg criterion of Problem 4, most likely because the start transient is
included. My program will report the RMSE over the whole run and after the
settling time, and will state which one is compared with the criterion.
I will confirm the intended reference with the lecturer.

### ISS-066 - Gradient of the adaptation rule

The handout writes `p = p - dV/dp` with `V = 1/2 sum(e^2)`. The exact
gradient is `dV/dp = -sum(e dy/dp)`, and dy/dp needs the sensitivity of the
arm to the torque, which the controller does not know. I use the usual
gradient approximation (MIT rule) with a positive plant sensitivity, which
gives `dV/dKp = -e e`, `dV/dKi = -e int(e)` and `dV/dKd = -e de/dt`. With
this form Kp can only grow, because `-eta (-e^2)` is never negative. The
rule therefore needs a small learning rate eta (written on the lecture
slide, missing in the handout), upper bounds on the gains and a stop rule.
The values will be documented with the results.

### ISS-067 - Senior Final Project programs, further points

All four senior shoulder programs use the same target `30 cos(2 pi 0.1 t)`
(15 deg for the combined movement), which suggests one shared template. One
revised program replaces the joint angle by the PID output
(`rotangle := pidteta`), the same kinematic shortcut as ISS-063. Another
program has the correct structure (passive torque with its physical sign,
gravity divided by the inertia), but C = 3 and k = 1 were chosen by trial
and its report gives an RMSE of about 2 deg (sagittal) and 3 deg (frontal),
which misses the criterion. In the adaptation of the programs that adapt,
`dV/dKd` uses the joint velocity instead of the error derivative. These
programs remain a reference only and are not redistributed.

### ISS-068 - Literature targets for the passive identification

The passive test releases the arm from 30 deg without active torque. The
iteration changes C and k until the natural frequency and the damping ratio
of the simulated response match target values. I did not find a study that
reports relaxed shoulder stiffness and damping with the arm hanging, for
flexion and abduction separately. The closest sources are these.

1. Chang, Hunt, Atkins and Lee (ICRA 2021) report stiffness, damping and
   inertia for four directions (pitch and yaw, both signs) under low
   activation, at about 45 deg abduction with the elbow flexed. Their
   values give damping ratios between about 0.5 and 0.9.
2. Hwang and co-workers report relaxed stiffness in horizontal flexion and
   extension, 17.4 Nm/rad at 45 deg flexion and lower values at higher
   flexion. The venue of this paper is not yet confirmed.
3. Zhang and co-workers (J Orthop Res 2000) found a nearly constant damping
   ratio of the shoulder about the abduction axis over contraction levels.
   The numbers are in the full text, which I have not read yet.

Session 1 prototype targets are k = 17.4 Nm/rad with a damping ratio of
0.69 (sagittal) and k = 22.5 Nm/rad with a damping ratio of 0.70 (frontal).
The iteration reaches them in three steps (C = 5.47 Nms/rad, k = 17.27
Nm/rad sagittal, C = 6.01 Nms/rad, k = 22.37 Nm/rad frontal). The
mapping of pitch and yaw to my two planes, the posture transfer and
whether the measured stiffness already contains gravity are open. C is
larger than the measured damping because my straight arm has about three
times the inertia of the flexed-elbow arm in that study, and the damping
ratio is the matched quantity.

### ISS-069 - Access violation in the Plant Model and RK4 tab

- **Report (first run of UI v2):** pressing Plant 1 or Plant 2 under
  Impulse Response raised "access violation at 0x00cb8d07: read of
  address 0x00000040". Afterwards the chart of the tab reacted only after
  several clicks, could not be zoomed or panned, and its legend check boxes
  did nothing.
- **Analysis:** the tab had one chart for both responses. After every run
  `UpdateLegend` hid the series without points (`ShowInLegend := False`)
  while the legend showed check boxes; the impulse run hid three of the
  five series. The ZN tabs, where every series always receives points so
  the legend never changes, did not fail. The same address and symptoms
  (a nil read at offset 0x40 while painting, a chart that stays broken)
  appeared in Assignment 1 when series behind a check-box legend changed
  (ISS-020). The cause is therefore the legend keeping items of series it
  no longer shows _(inference: no call stack was captured; the TeeChart
  source is not available)_. Every further paint raised the error again,
  and every error opened a dialog, which explains the unresponsive chart.
- **Fix (UI v3):** the tab has two charts, Runge Kutta Output (impulse
  response and its peak) above and the step response with the tangent
  below, so each chart only holds series it always shows. The legends are
  fixed in the form and never changed at run time (`UpdateLegend`
  removed in every tab). `Application.OnException` appends each unexpected
  error to `ZNTuning_error.log` next to the exe and shows the same error at
  most once every 2 s.
- **If it recurs:** press _Break_ in the debugger notification, copy the
  Call Stack window, and send it with `ZNTuning_error.log`.
- **Retest (2026-11-16):** Impulse Response and Step Response for both
  plants, legend check boxes and zoom work without an error.

### ISS-070 - Chart navigation

- **Report:** the charts could not be zoomed with the mouse wheel.
- **Analysis:** UI v2 swallowed the wheel over a chart to avoid the
  EInvalidCast of TeeChart's wheel scrolling (ISS-019) but did not zoom.
  The drag zoom of TeeChart was available, but nothing in the window said
  so, and a new run kept the old zoom.
- **Fix (UI v3):** the wheel zooms at the cursor (Shift + wheel: time axis
  only), a drag to the lower right zooms into a box, a right drag pans and
  a double click restores the full view. Every new run starts with the full
  view. The help card of tab 1 and the first log lines explain the mouse
  actions.

### ISS-071 - Equation window could not be scrolled

- **Report:** the equation window opened, but the sheet could not be moved
  with the mouse or the touchpad.
- **Analysis:** a `TScrollBox` does not scroll with the wheel by itself,
  and the image had no drag handling, so only the scroll bars worked.
- **Fix (UI v3):** `TFormEquations.MouseWheelHandler` scrolls with the
  wheel or a two-finger swipe (Shift: sideways), a left drag moves the
  sheet, Ctrl + wheel or a pinch zooms between 50 % and 250 %, and a double
  click returns to 100 %. A line at the bottom of the window lists these
  actions and shows the zoom.

### ISS-072 - Delphi hints after the UI v2 build

- **H2077** `ZNModel.pas`: the start value of `LY` in `SimulatePLoop`, added
  for ISS-058, is overwritten in the first pass of the loop and never read
  after it. Removed; the other two start values are still needed.
- **H2443** `Unit1.pas`: the inline function `Point` lives in
  `System.Types`, which was not in the uses list. Added to `Unit1.pas` and
  `Unit2.pas`. Results of `TestZN` are unchanged (0 failures, identical
  output).

### ISS-068 (update, session 2) - Literature targets after reading the sources

I read the open full text of Chang and co-workers (ICRA 2021,
doi 10.1109/ICRA48506.2021.9561776) and of Hwang and co-workers (IEEE Trans.
Biomed. Eng. 71(10), 2833 to 2841, 2024), and the parts of Zhang and
co-workers (J Orthop Res 18(1), 94 to 100, 2000) that are quoted openly.

1. Zhang and co-workers measured about the glenohumeral abduction axis in
   the scapular plane, starting at 45 deg abduction, and give a relaxed
   stiffness of about 30 Nm/rad that rises to about 180 Nm/rad with
   contraction, while the damping ratio stays almost constant. This is the
   frontal target (k_lit = 30 Nm/rad).
2. Hwang and co-workers report relaxed stiffness in the horizontal
   flexion-extension direction for 15 postures at 45, 67.5 and 90 deg
   flexion. The mean of the 45 deg level, 17.4 Nm/rad, is the closest value
   to a hanging arm and is my sagittal target. The direction is not the
   sagittal axis of my model, so this value is a proxy.
3. Chang and co-workers do not map pitch and yaw to anatomical axes. Their
   arm was not supported against gravity (about 45 deg abduction, elbow at
   90 deg, EMG below 5 % MVC). From their stiffness, damping and inertia the
   damping ratio of the four directions is 0.70, 0.97, 0.86 and 0.52, mean
   0.76. I use 0.76 in both planes.

No source measured a relaxed hanging arm, and none states whether the
gravity stiffness is inside the reported value. The report states that these
studies support the order of magnitude of C and k only and do not validate
the numbers of my model. With the targets above the iteration gives
C = 6.0487 Nms/rad and k = 17.4001 Nm/rad (sagittal) and C = 7.2298 Nms/rad
and k = 30.0001 Nm/rad (frontal) in three runs each. C is larger than the
measured damping because my straight arm has three to five times the inertia
of the flexed-elbow arms of those studies, and the damping ratio is the
matched quantity.

### ISS-073 - Damping ratio from the release amplitude

The first version of `MeasureFreeResponse` used the release amplitude x0
(30 deg) and the first excursion x1 for the logarithmic decrement. The first
swing from 30 deg is not yet in the linear range of sin(theta), so the
measured damping ratio was about 0.2 % too high and the identified C and k
missed the linear targets by up to 0.3 %. The Python cross-check found it,
because it computes wn and zeta of the identified C and k with the linear
formulas. The measurement now uses the two extrema after the release, x1
and x2, and the period between the first and the third crossing of the rest
angle. After the change the iteration returns k = k_lit within 1e-5 and
zeta within 1e-6. Test case C4 checks the measurement on an exact damped
oscillation.

### ISS-074 - Gain choice of Problem 3 and the settling time

Higher gains always lower the RMSE, so "low RMSE" alone does not pick a gain
set. The grid search (Kp 2 to 40, Ki 0 to 40, Kd 0.1 to 1, 140 sets per
plane) keeps the sets with RMSE below 0.75 deg whose error settles inside the
0.75 deg band, and chooses the one with the smallest peak torque. Result
(Dempster arm, 0.25 Hz, 8 s) Kp = 10, Ki = 40, Kd = 0.1 (sagittal, RMSE 0.40
deg, ts 0.089 s) and Kp = 10, Ki = 20, Kd = 0.25 (frontal, RMSE 0.70 deg, ts
0.148 s). The frontal peak of 100.2 N m at t = 0 is Kp times the initial
error of 10 deg (cosine reference), the transient that the settling time
measures. For a sine reference the settling time is the last time |e| leaves
the band. With the same gains the sagittal error at 0.5 Hz and 1 Hz never
stays inside the band (no settling time, RMSE 0.72 and 1.32 deg), which is
the case for the adaptation of Problem 4. The report explains both points.

### ISS-075 - Parallel sessions on ISSUES.md and CHANGELOG.md

The Final Project and Assignment 3 were worked on in two sessions at the same
time. ISS-069 to ISS-072 (A3) were written after ISS-062 to ISS-068 (FP), and
my first FP code referred to an FP issue as ISS-069. I changed that reference
to ISS-073. Rule from now on: every session reads the newest ISSUES.md and
CHANGELOG.md right before it adds an entry, takes the next free number at that
moment, and never rewrites entries of the other session.

### ISS-076 - References chapter not filled

- **Found by:** my own review of the report (session 5): the chapter
  REFERENCES contained only the word REFS, although the text cites [1] to
  [8].
- **Cause:** `build_report.py` replaces the placeholder `@@REFS@@`, but
  `report_part3.md` contained `REFS` without the markers, so nothing was
  replaced and no error was raised. The reports of sessions 1 to 4 had the
  same gap.
- **Fix:** the report I had edited in Word was completed by `fix_report.py`,
  which inserts the eight IEEE entries in the order of first citation
  (checked against the numbers in the text) and changes nothing else. The
  source now uses `@@REFS@@`, and `build_report.py` stops with an error
  when the placeholder is missing.

### ISS-077 - First Delphi 13 build of the FP program

- **Found in:** the first build of `Final Project/Program`. Message
  `Unit1.pas(1598): E2018 Record, object or class type required`, then
  `F2063 Could not compile used unit 'Unit1.pas'`.
- **Cause:** `edtFreqList.Text.Split(...)` in `btnSweepClick`. `TEdit.Text`
  is a `TCaption`, which is declared as a distinct string type, and the
  string helper with `Split` is attached to `string` only. The Free Pascal
  test never compiles `Unit1.pas`, so CI could not see this.
- **Fix:** the text is copied to a local `string` first, then split.
- **Second finding in the same screenshot:** the settings key
  "Torque limit (N m, 0 = off)" contains "=", which `TValueListEditor` uses
  between key and value, so the designer showed the row cut in two. The key
  is now "Torque limit (N m, 0 is off)" in the form and in the code.
- **Lesson:** a form unit that only Delphi compiles needs a build in the IDE
  before it is handed over. I now search the UI units for string helper
  calls on `Text` and `Caption` before every delivery.

### ISS-078 - UI v2 of the FP program

- **Request:** livelier design (hover and press effects, varied gradients,
  own colours for groups of buttons, EXIT red, CLEAR green), working chart
  interaction, and error handling for inputs and accidental clicks.
- **Changes:** every card has a title strip that is a real panel of the
  form (visible in the Form Designer with its colour), painted at run time
  as a horizontal gradient with a light top line and a dark base line. The
  page header has a three-stop gradient and an amber base line. Buttons use
  nine colour groups, fade towards white within about 0.1 s while the mouse
  is over them, look raised (light upper edge, shadow below) and pressed
  (darker inverted gradient, inner shadow, caption moved by one pixel),
  and turn grey while disabled. The tabs highlight on hover. The table
  choice and the adaptation mode are radio groups, so their items and the
  default are visible in the designer.
- **Charts:** a `TChart` interposer marks the point of the visible series
  nearest to the cursor. A dotted cross-hair and a value box with the
  series name and both axis values are drawn in `ChartAfterDraw`. Left drag
  zooms, right drag pans, the wheel zooms at the cursor, a double click
  shows the full view, and the legend check boxes hide or show a line. The
  legends themselves are never changed at run time (A3 ISS-069).
- **Busy guard:** every computation runs between `BeginWork` and `EndWork`.
  All action buttons except EXIT and CLEAR are disabled meanwhile, and the
  clicks made during the work are delivered while they are still disabled,
  so they are dropped instead of starting a second run.
- **New input checks:** fewer than 50 steps per reference cycle (refused),
  a run shorter than one cycle, a settling band not smaller than the
  amplitude, a torque limit below the static torque needed for the largest
  target angle, C and k identified for another arm mass (warning once per
  plane), a non-integer iteration count, release angles above 90 deg, a
  target damping ratio close to 1, all learning rates 0, and grids of more
  than 100000 steps per run. Editing any input after a run marks the shown
  results as out of date.
- **Status:** written without a Delphi build in my environment; to be
  retested in the IDE.

### ISS-079 - Bd of the lecture bilinear formula

- **Found in:** problem sheet of Assignment 4 and the MPC slides (p. 11):
  Bd = (I - T/2 A)^-1 B T/(1 - T/2), Cd = C, Dd = D.
- **Check:** this formula reproduces every printed entry of Ad and Bd on
  the sheet (relative difference 2e-15). The standard bilinear form
  Bd = (I - T/2 A)^-1 B T misses the sheet by exactly T/2 = 5e-4.
- **Origin:** in the slide derivation the input term (z + 1)(T/2) B U is
  replaced by T/(1 - T/2) B U. That is (z + 1)/2 with z = (1 + T/2)/(1 - T/2),
  the image of s = 1 rad/s. The factor adds a time (T in s) to a pure number,
  so it is not dimensionally consistent, and it scales the input gain by
  1/(1 - T/2): 1.0005 at T = 1 ms, 1.0526 at T = 0.1 s.
- **Decision:** the program uses the lecture formula by default (the sheet
  asks for it) and offers the standard form and the exact zero-order hold
  for comparison. The report explains the difference. Problem 2 data made
  with the lecture formula reach a steady value of 1.0526 instead of 1.

### ISS-080 - Lecturer program MPC.exe is empty

- **Found in:** `Materials/MPC Simulator`: `MPC.exe` has 0 bytes, and
  `MPC.zip` holds the same 0-byte file. The download from MyITS Classroom
  is also 0 bytes. The lecturer said in class that a working copy will be
  sent.
- **Mitigation:** section 2.3 compares my program with the output files of
  the lecturer (`svdku1.dat`, `svdku123456.dat`) instead. To be repeated
  when the working program arrives.
- **Update (2026-11-28):** a working `MPC.exe` (794,624 bytes, MD5
  603f37e44d18a168d8142876f5b72ad7) and new output files (`state space
  model.dat`, `MPC Design.dat`, `MPC observer Design.dat`) are in the
  folder. Section 2.3.4 and Table 2.4 of the report now compare with the
  program itself (ISS-091). Resolved.

### ISS-081 - SVD of the lecture material

- **Found in:** `Singular Value Decomposition.txt` (the `svdcmp` routine of
  Numerical Recipes, Pascal version by J-P Moreau). The singular values come
  out unsorted (`svdku1.dat`: 0.71, 7.89, 6.57), so the order of a
  realisation cannot be read from the first entries.
- **Decision:** I wrote my own one-sided Jacobi SVD in `MPCModel.pas`
  (sorted, descending, first entry of each column of U negative or zero as
  in the lecturer's output). The Numerical Recipes code is not copied, as
  its licence does not allow publishing it in this repository.
- **Check:** `TestMPC` case C5 reproduces `svdku1.dat` to 6 decimals (up to
  the sign of a column) with |U S V^T - A| = 3e-15.

### ISS-082 - Typing errors on the problem sheet of Assignment 4

- `Det(lambda I - Am - Kob Cm)` needs brackets: the matrix of the error
  system is A - Kob C, so the polynomial is det(lambda I - (A - Kob C)).
- The open-loop error equation is printed as
  `x~(k+1) = Am (xm(k) - x^m(k)) - Am x~m(k)`; it should read
  `x~(k+1) = Am (xm(k) - x^m(k)) = Am x~m(k)`.
- I use the corrected forms in the program and the report and mention the
  correction once.

### ISS-083 - Plant of Problem 3 and the lecturer's Hankel data

- **Finding:** with step data of Problem 2 made by the lecture bilinear
  formula (T = 0.1 s), a 4 x 4 Hankel matrix of Markov parameters and the
  balanced split of the SVD, the Ho-Kalman model is
  A = [1.2009 -0.2486; 0.2486 0.7407], B = [-0.1152; 0.0903],
  C = [-0.1152 -0.0903], which is the plant of Problem 3 to three decimals.
  Zero-order-hold data give B1 = -0.1125 and do not match.
- `svdku123456.dat` is the SVD of this 4 x 4 Hankel matrix (printed with two
  decimals). Its U agrees with mine to 1.8e-4 only; RK4, Euler and rounded
  data did not close the gap, so the lecturer's data generator is not known.
- **Update (2026-11-28):** the working `MPC.exe` shows the generator. It
  integrates the plant with the Runge-Kutta-Nystrom method at 0.1 s for 150
  samples, and it passes the stage time to the argument that the right-hand
  side uses as the input, so the four stages see u = 1, 1.05, 1.05 and 1.1
  and the data settle at 1.05. Replaying this integrator reproduces
  `state space model.dat` within 4.9e-8, and the U of the 4 x 4 Hankel
  matrix of these data matches `svdku123456.dat` to 1.9e-6. The Ho-Kalman
  model of these data rounds to the same plant of Problem 3. Resolved.
- **Use:** Problem 3 is checked against Problem 2 in `TestMPC` (C6), and the
  report presents the three problems as one chain.

### ISS-084 - Close eigenvalues from the characteristic polynomial

- **Found by:** `TestMPC` case C3. The eigenvalues of Ad of system 1 are
  1.002002, 1 and 0.998002. Roots of the characteristic polynomial came out
  as 1.00000000011, an error of 1e-10, because roots 0.002 apart are badly
  conditioned in the coefficients.
- **Fix:** for n > 2, `Eigenvalues` shifts by the mean diagonal entry and
  scales by the norm, (A - cI)/s, so the roots are of order one and well
  apart. The error is now 1e-16. The 2 x 2 case uses the closed form.

### ISS-085 - Invalid property value when Delphi 13 opened the A4 form

- **Found in:** the first opening of `Project1` in Delphi 13. Message
  `Error reading serP2Sigma.XValues.Order: Invalid property value`.
- **Cause:** I write `Unit1.dfm` with a small generator script. Its helper for
  line series took the marker size as the eighth argument, after the list
  order, and five calls passed the size as the seventh. The form therefore
  held `XValues.Order = 5` (serP2Sigma) and `XValues.Order = 3` (serP3ErrObs,
  serP3ErrOpen, serP3Xo1, serP3Xo2), while the property only accepts
  `loNone`, `loAscending` or `loDescending`. My earlier check compared object
  names and event handlers only, not property values.
- **Fix:** the list order is now a keyword-only argument of the helper, and
  the form was written again. New check before every delivery: every
  property of the generated form is compared with the properties that
  Delphi itself wrote into the forms of Assignments 1 to 3 and the Final
  Project, by class, name and kind of value (number, identifier, string,
  set). The A4 form now has no mismatch.
- **Also changed:** the singular value chart plots log10 sigma on a linear
  axis instead of a logarithmic TeeChart axis, which has no valid range while
  its series are empty (after CLEAR). `MatExp` uses `IntPower` instead of
  `Power` (no overload choice between integer and real exponent), and
  `LMinv` in `Discretise` is initialised before the `try` block (Delphi hint
  W1036 as in ISS-058).
- **Status:** to be retested in the IDE. Ignoring the message must be
  avoided, because Delphi would then drop the series from the form.
- **Retest (2026-11-23):** the form opened without the message, all three
  tabs ran, and Delphi saved the form again in its own property order
  (`Explicit*` sizes, default values dropped). Resolved.

### ISS-086 - Integer overflow in the chart hover of the A4 program

- **Found in:** Problem 1, system 1, after Discretise. Moving the mouse over
  the charts raised `EIntOverflow` (Integer overflow). The program went on
  after the message, so the error was not fatal.
- **Cause:** the hover helper of the `TChart` interposer searches the point
  nearest to the mouse and computed `Sqr(ASer.CalcXPos(AIdx) - X)`. Both
  operands are `Integer`, so `Sqr` returned an `Integer`. A series point far
  outside the visible axis range (for example a point of the unit circle
  while the pole chart is scaled or zoomed close to the poles of system 1)
  lies tens of thousands of pixels away. A distance above 46341 pixels gives
  a square above 2^31 - 1, and overflow checking (on in the Debug build)
  raised the exception.
- **Fix:** the pixel offsets are now computed as `Double` (`1.0 *
  CalcXPos - X`), points more than 40 pixels away in x or y are skipped
  before the square, and the initial best distance is `Sqr(1.0 *
  CMaxDist)`. The cross-hair routine needed no change, because it only
  draws a point that the hover search accepted.
- **Status:** retested on 2026-11-25, no overflow with hover and wheel zoom.
  Resolved.

### ISS-087 - Reset button of Problem 1 cut off on the laptop screen

- **Found in:** Problem 1 at 125 % display scaling. The button below
  Discretise and Step and impulse was only partly visible.
- **Cause:** the side panel holds four cards aligned to the top. Their
  heights (172, 196, 150, 108 pixels plus margins) needed 650 pixels, while
  the laptop leaves about 620 logical pixels for the panel when the window
  is maximised with the taskbar shown. The third button sat in a second row.
- **Fix:** the three buttons share one row (Discretise, Step and impulse,
  Reset model) and the cards were tightened (162, 190, 164, 76 pixels), so
  the panel needs 616 pixels. The change was made on top of the form that
  Delphi saved, so the IDE edits (subtitle caption, property order) are
  kept. The caption "Reset model" is shorter; its hint still says that it
  loads the selected system.
- **Status:** retested on 2026-11-25, all three buttons fully visible.
  Resolved.

### ISS-088 - Invisible eigenvalue markers on the pole chart of Problem 1

- **Found in:** the chart export `mpc_tsp1.png` that I saved during the
  retest of ISS-085 (system 2). The pole chart showed only the unit circle,
  and the legend entry Eigenvalues of Ad had no symbol. The axis labels read
  0.999, 0.999, 1, 1.001, 1.001.
- **Cause:** the eigenvalue series used the marker style `psDiagCross` with
  `Pointer.Pen.Visible = False`. A cross has no filled area and is drawn
  with the pen only, so nothing was drawn, in the chart and in the legend.
  The axis is only about 0.005 wide around z = 1 and the default label
  format keeps three decimals.
- **Fix:** filled circles (`psCircle`, size 4) in the series colour, and
  `AxisValuesFormat = '0.0000'` for both axes of the pole chart, set in
  `PlotPoles` after the axis range.
- **Consequence for the report:** the screenshots of Figures 2.1 and 2.2 were
  taken before the fix and show the pole chart without markers. They have to
  be taken again.
- **Status:** retested on 2026-11-25, dots and four-decimal labels shown,
  screenshots retaken. Resolved.

### ISS-089 - Pole chart of Problem 1: straight unit circle and lost view

- **Found in:** my retest on 2026-11-25. After Discretise the unit circle of
  the pole chart is drawn as an almost vertical line. After clicking the
  legend check box of the unit circle twice, the chart showed the whole
  circle, and the poles of both systems sat in one dot at z = 1.
- **Cause:** the vertical line is intended. `PlotPoles` sets the axes to the
  poles, which lie within 0.003 of z = 1 at T = 0.001 s, so the axes are
  only about 0.005 wide and the circle near z = 1 is a nearly straight
  line. The jump to the whole circle was not intended. Two quick clicks on
  a legend check box arrive at the chart as a double click, and the double
  click handler reset both axes to automatic. At that scale all poles are
  less than one pixel apart, so they merge into one dot at (1, 0). The
  values were correct in both views.
- **Fix:** `ChartDblClick` ignores double clicks on the legend
  (`Legend.Clicked`). On the pole chart a double click now switches between
  the whole unit circle and the view around the poles, which `PlotPoles`
  stores in `FPoleView`. CLEAR forgets that view. `PlotPoles` writes a log
  line that explains the scaled view. The charts of Problems 2 and 3 use
  automatic axes and had only the legend double click, which now changes
  nothing.
- **Status:** to be retested in the IDE (Problem 1, both systems, legend
  boxes, double click twice, CLEAR).

### ISS-090 - Pulse convention of the impulse response of Problem 1

- **Found in:** comparison with an earlier student program, whose impulse
  response of system 2 has an amplitude of about 0.001 against 1 in mine.
- **Cause:** two conventions, both valid. The lecture defines the unit pulse
  as u(0) = 1, whose response is the sequence of Markov parameters g(k),
  the same quantity that Problem 2 identifies. The continuous impulse
  response g(t) = C exp(At) B belongs to a Dirac impulse of area 1, whose
  one-sample counterpart has the height 1/T. Both responses come from the
  same linear simulation and differ by the factor T only.
- **Decision:** the program keeps both. The check box "Impulse as a pulse of
  area 1: u(0) = 1/T" is ticked by default, because the sheet asks for an
  impulse response and only this scale can be compared with cos 2t.
  Unticked, the program gives the Markov parameters of the lecture
  convention (chart title "unit pulse u(0) = 1 (Markov parameters)").
  With the lecture output equation (Cd = C, Dd = 0) both start with y(0) = 0,
  one sample later than g(0) = CB = 1. The report explains both in Sections
  2.2.1 and 2.3.1.
- **Status:** documented.

### ISS-091 - Working lecturer program compared with mine

- **Found in:** `Materials/MPC Simulator/MPC.exe`, the working version
  released after the first submission. It is a Delphi 7 program without
  source, so I read its forms from the executable resources, its strings and
  the machine code of the button handlers, and I replayed the numerical parts
  in Python. The analysis notes stay outside the repository.
- **Same as mine:** the lecture formula Ad = (I - T/2 A)^-1 (I + T/2 A),
  Bd = (I - T/2 A)^-1 B T / (1 - T/2), Cd = C (Ad and Bd of system 1 equal the
  sheet), a 4 x 4 Hankel matrix of Markov parameters with the balanced SVD
  split, and the observer error matrix A - Kob C. For its default poles 0.851
  and 0.872 it prints Kob = [-1.094; -1.025], and my closed form gives
  -1.093695 and -1.024723.
- **Choices that differ:** system 2 is discretised with T = 0.1 s (mine 0.001
  s, editable), 150 samples per run, the impulse is the unit pulse u(0) = 1
  (ISS-090), the Problem 2 data come from the integrator of ISS-083, and the
  observer runs inside the predictive controller (nc = 4, np = 20).
- **Defects in the reference:** (1) the simulation loops of the
  Discretization button reset only the first two states, so for the
  third-order system 1 the third state of the step run carries into the
  impulse run and the impulse curve rises to 0.0728 at 0.15 s instead of
  0.00196 (my replay of that loop gives 0.07275, as in its chart); a repeated
  click also starts the step run from the old state. (2) The stage time of
  the Runge-Kutta-Nystrom routine enters as the plant input (ISS-083).
  (3) The output is computed after the state update, so the value at t = kT
  is C x(k+1), one sample early. Misspelled captions ("Fisrt", "Continous",
  "Obserber", "Estimattion") are cosmetic.
- **Consequence:** no change to my program. Section 2.3.4, Table 2.4 and a
  paragraph in Section 2.4 of the report describe the comparison.
- **Status:** documented.

### ISS-092 - Derivative of the LSE example on the sheet

- **Found in:** the problem sheet of Assignment 5, LSE example with
  y = sin(2 pi f t): dy/df is printed as t cos(2 pi f t).
- **Analysis:** d/df sin(2 pi f t) = 2 pi t cos(2 pi f t). The missing factor
  only rescales the adaptation coefficient, so the sheet form works with
  mu0 = 2.8 and the exact form with mu0 = 2.8 / (2 pi). With the exact form
  and mu0 = 2.8 the frequency runs away to 17.9 Hz (a different local minimum
  of J, since J of a sine has many minima in f).
- **Resolution:** the LSE tab offers both forms, the sheet form is the
  default (it reproduces the chart of the sheet: within 1 % from sample 28).
  Checked by TestKnee case C13.
- **Status:** documented.

### ISS-093 - Sign of the k3 term

- **Found in:** the passive torque of the sheet,
  tau_p = -c theta' + k1 exp(-k2 (theta - phi1)) + k3 exp(k4 (theta - phi2)),
  with theta measured from the horizontal (figure of the sheet and the limb
  equation of the lecture paper).
- **Analysis:** for theta > phi2 the term grows with theta. With k3 > 0 it
  pushes the leg further into flexion, so the simulation leaves any plausible
  range within about 0.6 s (TestKnee C7). With k3 < 0 it resists flexion and
  balances gravity at the rest angle.
- **Decision:** the formula is kept exactly as on the sheet and k3 starts at
  -1. The identification gives k3 = -2.25 N m. The program warns when k3 > 0
  and stops such a run without an exception (exponent limit, range check).
- **Status:** documented.

### ISS-094 - phi1 and phi2 are not identifiable together with k1 and k3

- **Analysis:** k1 exp(-k2 (theta - phi1)) = (k1 exp(k2 phi1)) exp(-k2 theta),
  so d theta''/d phi1 = k1 k2 d theta''/d k1 and, because the sensitivity
  equations are linear in this forcing, s_phi1 = k1 k2 s_k1 for all t
  (likewise s_phi2 = -k3 k4 s_k3). TestKnee C6 confirms both to 1e-15. J has
  a valley of equal values along these directions. Earlier programs report
  phi values that stay near their start values.
- **Resolution:** phi1 = 10 deg and phi2 = 70 deg are fixed by default. Their
  check boxes remain so that the valley can be shown (C11: seven parameters
  give the same RMSE with different phi).
- **Status:** resolved.

### ISS-095 - Sampling period of the data file

- **Analysis:** the time column alternates between steps of 0.047 s (1042
  times) and 0.046 s (149 times). The mean is 0.0468749 s = 3/64 s
  (21.33 Hz) within 1e-7 s, so the time stamps are rounded to milliseconds.
- **Resolution:** the model runs with the mean period and an RK4 step of
  T/4 (error below 1e-4 deg against T/64, TestKnee C3). A fixed step of
  0.047 s drifts by 37 ms over 300 samples.
- **Status:** resolved.

### ISS-096 - Three trials in the data file

- **Analysis:** the file starts at the rest angle (72.9 deg), the leg is lifted
  by hand, held near full extension and released three times (t = 3.281,
  23.297 and 42.656 s). Each trial ends in rest at about 73 deg before the next
  lift.
- **Resolution:** `DetectTrials` finds each release (last sample of a
  plateau below 20 deg before a rise of more than 1 deg per sample) and
  limits a trial to 256 samples or the next lift. The program fits one trial
  or all three.
- **Status:** resolved.

### ISS-097 - Inertia in the earlier programs

- **Found in:** the senior programs and a classmate's program (reference
  only). The denominator is m l^2/4 + I with I = m l^2/4 + m l^2/12, which is
  7/12 m l^2 instead of the rod value m l^2/3 about the knee. In one version
  I is computed before m is set, so I = 0.
- **Consequence:** none for my program, which uses the foot and leg segment
  of Winter (I = m (0.735 L)^2). Documented in the report comparison.
- **Status:** documented.

### ISS-098 - Torque scaling in the earlier programs

- **Analysis:** the earlier programs multiply the passive torque by pi/180
  and divide the k3 term by 50, and they measure the angle from the vertical
  (90 deg minus the data) with gravity as sin(theta). The unit factors make
  the identified values incomparable with N m, N m s/rad and 1/rad. The 1/50
  factor appears to tame the flexion-assisting sign of ISS-093.
- **Status:** documented.

### ISS-099 - Objective and stop criterion in the earlier programs

- **Analysis:** the error is accumulated with its sign (e = e + error) and
  J = 1/2 (sum e)^2. Positive and negative errors cancel, so the stop
  criterion (absolute mean error at most 0.001) can be met with a poor fit. The classmate's
  report states RMSE = 9.967 deg at that point. My J = 1/2 sum e^2 cannot
  cancel.
- **Status:** documented.

### ISS-100 - Gradient, step and start in the earlier programs

- **Analysis:** the update uses the partial derivative of theta'' at the last
  state of an epoch instead of d theta(t_k)/dp over the whole trial. The step
  is fixed at 0.047 s with one Runge-Kutta-Nystrom step per sample, and each epoch
  restarts at theta_v = 73 deg (17 deg from the horizontal) while the data
  window starts at 7 deg. TestKnee C14 replays that formulation with the
  reported parameters: RMSE 10.76 deg over 305 samples.
- **Status:** documented.

### ISS-101 - Mass regression and 3D scene of the earlier programs

- **Analysis:** m = 0.044 BW - 1.60 (1.04 kg at 60 kg) has no source in the
  programs or reports. Winter gives 0.061 BW = 3.66 kg for the foot and leg.
  The OpenGL scene is a hand with fingers taken over from another program,
  and the classmate's version declares the quadric objects without
  `gluNewQuadric`. My view draws the bench, thigh, shank and foot from the
  same anthropometry and pose as the model (`KneePose`).
- **Status:** documented.

### ISS-102 - Two minima of J

- **Analysis:** with phi fixed, gradient descent ends in one of two minima
  that differ only in the extension term: k1 = -3.37 N m, k2 = 7.2 /rad
  (J = 0.0951 rad^2, RMSE 1.56 deg) or k1 = -0.2 N m, k2 = 73 /rad
  (J = 0.116 rad^2, RMSE 1.72 deg). Which one is reached depends on mu0 and the
  start of k1 (TestKnee C12). c, k3 and k4 agree within 5 % in both.
- **Decision:** the default start (k1 = 0.1) and mu0 = 0.5 reach the lower
  minimum. The report shows both.
- **Status:** documented.

### ISS-103 - Plain gradient descent and parameter scaling

- **Analysis:** the parameters differ by two orders of magnitude in their
  effect on theta, so one mu for all of them is either unstable for c or far
  too slow for k2. Plain descent with mu0 = 0.1 still has RMSE 1.59 deg after
  5000 iterations.
- **Resolution:** each step is divided by sum s_i^2 (diagonal of the
  Gauss-Newton matrix, Equation 2.5), limited to 25 % of the absolute value of p_i and rejected
  with mu0 halved when J would grow. The sheet's mu(k) = mu0 / (1 + k / tau)
  is kept. Plain descent stays selectable.
- **Status:** resolved.

### ISS-104 - First real build of the A5 program

- **Found:** 2026-11-29, Delphi 13 CE, Win32 Debug: 0 errors, 0 warnings,
  0 hints. On a 1456 x 819 screen the 880 px high form was cut off, and the
  wheel did not scroll the input column (a TScrollBox does not scroll with the
  wheel by itself, as in A3 ISS-071).
- **Resolution:** the form opens maximized and MouseWheelHandler scrolls the
  column when the cursor is inside it. Rebuilt and rerun: identification of
  trial 1 gives the same values as the Free Pascal test (172 iterations,
  RMSE 1.5616 deg). The OpenGL view, animation, analysis tab, LSE tab,
  equation sheet and the k3 > 0 warning work.
- **Status:** resolved.

### ISS-105 - Data file and CI

- **Analysis:** `passsive2 (1).DAT` comes from the lecturer. The CI test
  (a5-model-regression) reads it, so the test only runs if the file is in
  the repository.
- **Resolution (2026-11-30):** I decided to commit the 19 KB data file, so
  the CI test runs on the same data as the program and the report.
- **Status:** resolved.

### ISS-106 - Release instant and the extension term

- **Analysis:** the release lies somewhere inside one sampling period. The
  model starts at the last plateau sample with theta' = 0. Starting one sample
  later changes the fit noticeably, and the identified extension term is
  negative (k1 < 0): near full extension it holds the leg back for about
  0.2 s, which describes the release by hand rather than tissue stiffness.
- **Status:** documented (limitation discussed in the report).

### ISS-107 - 3D view size, real-time run and parameter file

- **Analysis:** after running the first version I found the 3D view too
  small (one quarter of the first tab, about 600 x 180 px) and hidden on the
  other tabs. The earlier student programs run the swing on a timer from a
  Start button until Stop, update the parameters once per epoch, and save
  and reload c, k1 to k4, phase_1 and phase_2 in parameter.txt. My program
  only had a fast identification and a playback.
- **Resolution:** the 3D view is now a column outside the tabs (about
  410 x 490 px on a 1456 x 819 screen, width adjustable with a splitter),
  with yaw, pitch and distance track bars, an axis cross (x forward, y up,
  z lateral) and labels in the scene. START REAL-TIME (caption STOP while it
  runs) draws the swing sample by sample at x1 to x100 on the 3D view and on
  the charts of both tabs, pass after pass, until it is pressed again. With
  the box ticked one LSE iteration is made after each pass; TestKnee C17
  shows that this gives the same parameters as Identify. Save parameters and
  Load parameters write and read the seven values of Equation 1.4 and the
  subject (TestKnee C16, which also reads a parameter.txt of the earlier
  programs).
- **Status:** resolved.

### ISS-108 - Font lists and overflow checking

- **Analysis:** the labels use wglUseFontBitmaps for the codes 32 to 255 and
  glListBase(base - 32). The debug build checks overflow, and with a list
  base below 32 the subtraction left the unsigned range (EIntOverflow), so
  the 3D view switched to its 2D fallback.
- **Resolution:** one display list per code from 0 to 255 and
  glListBase(base), so no offset is subtracted. Rebuilt with 0 errors, 0
  warnings and 0 hints; the OpenGL view with labels runs.
- **Status:** resolved.

### ISS-109 - Message log scrolling

- **Analysis:** the newest message was added at the end of the read-only
  RichEdit, but EM_SCROLLCARET does not scroll a box without focus, so the
  log kept showing its first lines.
- **Resolution:** WM_VSCROLL with SB_BOTTOM after every message.
- **Status:** resolved.

### ISS-110 - Reference figures of the problem material

- **Analysis:** the program showed only my own derivation sheets. The
  figures that the problems are built on (equivalent circuit, APG equations,
  transmission lines, difference formulas, results of the lecturer's
  simulator, figures of the 1952 paper) were not visible in the program, so
  it was not clear which part starts from which given material. The
  repository policy (.gitignore) does not redistribute lecturer slides or
  papers.
- **Resolution (UI v4.4):** a fourth unit, `FigureViewer.pas` with
  `FigureViewer.dfm`, one page per figure (15 pages). The pictures are
  cropped and scaled from the PDFs, never redrawn, and stored in the form as
  TPngImage, so they are visible in the Form Designer. Every page states the
  source (slide number or page and figure number of the paper) and the tab
  or sheet that uses the figure. The purple Reference figures button in the
  toolbar and in tab 6 and the key F2 open the page of the active tab. Only
  short attributed excerpts are stored, the PDFs stay ignored, and the
  .gitignore header names this exception. In the three screenshots of the
  lecturer's simulator the name in the window title is masked, so the
  lecturer stays anonymous in the repository as before. The IEEE papers of
  Problem 4 are not used (their figures are results of other models).
- **Status:** resolved. Screenshots of the README and the report still show
  the toolbar without the new button until they are taken again.

### ISS-111 - Final Project: 3D view at the root and real-time run

- **Analysis:** after running UI v2 I found the 3D arm too small and hidden
  in tab 4, drawn without a hand, joint axes or labels, and only able to
  replay a finished batch run. The charts that belong to the arm (flexion,
  abduction, torque, error, cycle RMSE, gains, target and realized angle,
  phase plots) were only filled by batch runs. The lecturer program shows a
  large arm with a ball shoulder, an elbow and a hand on a purple scene.
- **Resolution (UI v3):** `ShoulderModel.pas` has a class `TTrackStepper`
  that advances the closed loop one sample at a time, and
  `SimulateTracking` now runs on it, so the golden output stayed identical.
  The 3D view is a root column left of the tabs (splitter, track bars for
  yaw, pitch and distance, check boxes for target arm, planes and labels)
  and stays visible on every tab. `ArmView.pas` draws a humeral head, a
  tapered upper arm, the elbow with its hinge ring and axis, the forearm,
  the palm, four fingers of three phalanges and a thumb, the flexion and
  abduction axes, angle arcs, the sagittal and frontal planes, bitmap font
  labels, a HUD and an axis cross on a purple gradient. The moving arm is
  the left arm, so the frame (x lateral, y up, z anterior) is right-handed
  and the picture is not mirrored. Start runs both planes in real time
  (stopwatch, catch-up steps of dt, at most 0.25 s behind) until Stop, with
  optional adaptation, and fills every chart of tabs 2, 3 and 4 (last 10 s
  on the time axes). A zoom or pan stops the scrolling of that chart until
  a double click. Buttons that cannot be used are disabled while a batch
  computation or the real-time run is active. Test case C12 shows that the
  stepper gives the numbers of `SimulateTracking`. The message log now
  scrolls with WM_VSCROLL (lesson of ISS-109).
- **Status:** resolved in the sources, waiting for the build and run in
  Delphi 13.

### ISS-112 - Final Project: passive real-time run, running RMSE, reference figures and report fixes

- **Analysis:** after running UI v3 I found four gaps. The real-time run
  only had the active case, so the passive movement test of Problem 2
  (release without torque, return to rest) could not be watched in the 3D
  view. The RMSE was only a number after a run, not a curve that grows with
  the run. The program did not show which given figure each part starts
  from. Word reported unreadable content (Endnotes 1) in the report, and
  the report had two equation numbers on one line, equations wider than the
  page, figures at the left margin and arrows in Figures 1.3 and 2.1 that
  ended inside or beside the boxes. The first build of the new version
  stopped in Unit1 because a new local `LRmse` (TChartSeries) clashed with
  the existing `LRMSE` (TEdit), and Delphi ignores letter case.
- **Resolution (UI v3.1):** `TTrackStepper.SetPassive` turns a stepper into
  the passive release (theta = release angle, omega = 0, tau = 0, error =
  deviation from rest, no adaptation). Start passive in the root column
  releases both arms from the release angle of tab 1 in real time and also
  fills the passive chart of tab 1. `SimulateTracking` stores the running
  RMSE with every sample (`TResponse.RmseDeg`), and the error chart of tab 2
  draws it for batch and real-time runs. Test case C12 now checks the stored
  running RMSE and the passive stepper against `SimulatePassive` (both
  exact). `FigureViewer.pas` and `FigureViewer.dfm` follow ISS-110 with ten
  figures (handout and controller lecture), opened by the purple Ref.
  figures button, the same button on the equation sheet and F2. The
  lecturer's initials in the window title of the lecturer program
  screenshot are masked. The local variable is renamed `LRunRmse`, and a
  check of every routine found no other clash. The report build removes
  the endnote settings that pointed to a missing part, centres the picture
  paragraphs, gives every equation its own number with long ones split
  into aligned rows, and draws Figures 1.3 and 2.1 with orthogonal lines
  whose arrow tips end on the box edges.
- **Follow-up (same session):** the rebuilt program ran, but both real-time
  runs always moved the sagittal and the frontal plane together. A radio
  group `rgLivePlane` in the root column now chooses the sagittal plane
  only, the frontal plane only or both, for the active and the passive run,
  as the Sagittal, Frontal and Sag-Front batch runs of tab 2 do. A plane
  that is not chosen gets no stepper, its arm stays at rest, its curves are
  not drawn, and the transversal phase angle is only drawn with both
  planes. The choice and the adaptation switch are locked during a run.
- **Status:** resolved in the sources, waiting for the rebuild in Delphi 13
  and the check of the report in Word.

### ISS-113 - Assignment 4: reference figures of the problem material

- **Analysis:** the program of Assignment 4 showed only my own equation
  sheet. The figures that the three problems are built on (block diagrams
  of the problem sheet, the lecture slides on discretisation, the step
  response model and the observer, the two pages of the Ho-Kalman step
  response realisation, the pages of the lecturer program) were not visible
  in the program, so it was not clear that each core part starts from the
  given material and not from my own design. The repository policy
  (.gitignore) does not redistribute the sheet or the slides.
- **Resolution (session 6):** a fourth unit, `FigureViewer.pas` with
  `FigureViewer.dfm`, following ISS-110. It has one page per figure (14
  pages). R1 to R8 are the primary figures, R9 to R14 additional references
  for questions. The slides and pages were rendered at 150 dpi, the
  pictures of the sheet were taken from the Word file as embedded, then
  cropped, scaled to at most 1200 x 900 px and reduced to a palette,
  never redrawn. They are stored in the form as TPngImage, so they are
  visible in the Form Designer. Every page states the source and the tab
  that uses the figure. The purple Reference figures button in the header
  (Tag 9, deep purple) and in the equation window and the key F2 open the
  first figure of the active tab (R2, R4 or R7). The form is not
  auto-created and is freed in `FormDestroy` of the main form. In the three
  screenshots of MPC.exe the lecturer's initials in the window title are
  masked with the colour of the title bar. To fit the button, the title of
  the main window is 2 px smaller and the help line of the equation window
  is shorter. `MPCModel.pas` is unchanged. Both new forms and the patched
  forms pass `checkdfm2.py`, and `FigureViewer.pas` and `Unit2.pas` compile
  with Free Pascal against stub units. The report has one new paragraph in
  Section 2.2, and the Unit1.pas listings were renumbered (778 listing
  lines checked against the files).
- **Status:** resolved in the sources, waiting for the rebuild in Delphi 13.
  Screenshots of the report still show the header without the new button
  until they are taken again.

### ISS-114 - Invalid pointer operation at exit after the reference figure window

- **Symptom (reported 2026-12-02, Assignment 1, Assignment 4 and the Final
  Project):** with and without the debugger, opening the Reference figures
  window, closing it and then pressing EXIT or the X button of the main
  window raised `EInvalidPointer` ("Invalid pointer operation"). Without
  opening the window, the program closed cleanly.
- **Cause:** `ShowReferenceFigures` creates the window with
  `TFigureViewerForm.Create(Application)`, so the Application owns it, and
  `CloseReferenceFigures` frees it with `FreeAndNil(GFigureForm)` from the
  `FormDestroy` of the main form. At exit the Application frees its
  components in reverse order of creation (last created first). The figure
  window, created after the main form and the equation window, is therefore
  freed first, but the global `GFigureForm` keeps pointing at it. When the
  main form is freed next, its `FormDestroy` calls `CloseReferenceFigures`,
  which frees the same object a second time. The equation sheets of
  Assignment 1 did not have this problem because their destructor already
  clears their global entry.
- **Resolution:** `TFigureViewerForm` has a destructor that sets
  `GFigureForm := nil` when it is the registered instance, so whichever
  path frees the window first, the second path finds `nil`. Applied to
  `FigureViewer.pas` of Assignment 1 and Assignment 4 (no form file
  change). The Final Project received the same patch in its own session
  (destructor declared in the public section, implemented after
  `{ TFigureViewerForm }`, no form file change). Every new reference figure
  window (Assignment 2, 3 and 5) uses the destructor from the start.
- **Status:** resolved in the sources of Assignment 1 and Assignment 4,
  waiting for the rebuild in Delphi 13 and the test (open the window, close
  it, EXIT; open it, X button; open it and leave it open, EXIT). Final
  Project patched the same way, waiting for its rebuild and the same three
  tests.

### ISS-115 - Assignment 5: reference figures of the problem material

- **Problem:** the program and the report explain the model, the
  identification loop and the sine example with my own equation sheet. The
  figures that the five problems are built on (pendulum test and measured
  knee angle of the problem sheet, its Least Squared Error loop, error
  surface and sine example, the leg model with the motion equation of the
  lecture on FES gait control) were not visible in the program, so it was
  not clear that each core part starts from the given material and not
  from my own design. The repository policy (.gitignore) does not
  redistribute the sheet or the slides.
- **Resolution (session 3):** a new unit, `FigureViewer.pas` with
  `FigureViewer.dfm`, following ISS-110 and ISS-113. It has one page per
  figure (8 pages). R1 to R6 are the primary figures, R7 and R8 additional
  references. The pictures of the sheet were taken from the Word file as
  embedded, and slides 53, 59 and 63 were rendered at 150 dpi and kept
  whole. Everything was scaled to at most 1200 x 900 px and reduced to a
  palette, never redrawn, and stored in the form as TPngImage, so it is
  visible in the Form Designer. Every page states the source and the part
  of the program that uses it. The purple Reference figures button in the
  header (Tag 17, deep purple) and the key F2 open the figure of the active
  tab (R2, R3 or R6), and the button in the equation window opens R4. The
  form is not auto-created, is freed in `FormDestroy` of the main form and
  clears its global reference in its destructor (ISS-114). To fit the
  button, the title of the main window is 2 px smaller and the help line of
  the equation window is shorter. `KneeModel.pas`, `LseDemo.pas` and
  `KneeView.pas` are unchanged, so the CI test and its golden file stay as
  they are. The three forms pass `checkdfm2.py`, and `FigureViewer.pas` and
  `Unit2.pas` compile with Free Pascal against stub units. The report has a
  new paragraph in Section 2.2 and reference [14] (the lecture slides), and
  the Unit1.pas listings were renumbered (763 listing lines of 19 listings
  checked against the files).
- **Status:** resolved in the sources, waiting for the rebuild in Delphi 13,
  the exit test and the PDF export of the report. The screenshots of the
  report still show the header without the new button.
### ISS-116 - Final Project: lecturer revision (body at 0° of abduction, frontal target, see-through trunk, equation numbers)

- **Revision notes (2026-12-06):** 0° of abduction must not press the arm
  into the body; touching the body is a negative angle, so the arm never
  passes through the trunk and the passive rest position lies just clear of
  it. The body in the 3D view should be transparent, because the active and
  the passive swing go behind it. For every report with derivations the
  equation numbers must be flush right while the equation stays centred,
  and a derivation should read like a worked answer on paper.
- **Findings:** at 0° the 3D arm overlapped the trunk by about 2.7 cm
  (shoulder at x = 19 cm, chest 34 cm wide). The frontal reference of the
  lecturer screenshot, 10 cos(2πft), reaches −10° in every cycle, 10° into
  the trunk by the lecturer's own convention, and its step at t = 0 caused
  the 100 N m start torque. The free frontal release undershoots to −0.75°.
  Nothing in the model kept the frontal arm out of the trunk. Extension
  (negative flexion) is hidden behind the opaque trunk in the front view.
- **Resolution, model (`ShoulderModel.pas`):** `TPassiveParams` has
  `HasStop` and `StopDeg`; `ApplyBodyStop` runs after every RKN step of
  `SimulatePassive` and `TTrackStepper.Step` and clamps θ < 0 to 0 with
  θ̇ = max(θ̇, 0) (rigid, inelastic). `PlaneHasBodyStop` gives the stop to
  the frontal plane only; `IdentifyPassive` runs without it, because the
  measurement needs the free swing. Contact steps are counted
  (`TResponse.Contacts`, `TTrackMetrics.ContactSteps`). New reference kind
  `rkOneMinusCos`: r = A (1 − cos 2πft), 0 to 2A, default A = 10° (same
  20° swing as the screenshot, starts at rest). `ReferenceRangeDeg` gives
  the range of a reference. `GridSearchGains` also requires zero contact
  steps; the frontal default gains become Kp 10, Ki 5, Kd 1 (without the
  rule the choice would be Kp 15, Ki 0, Kd 1 with 37 contact steps).
- **Resolution, program (`Unit1.pas`, `ArmView.pas`, forms):** `ReadPassive`
  sets the stop; `CheckRelease` refuses a negative frontal release angle;
  `ReadReference` refuses a negative frontal amplitude and warns from the
  range; contact steps are logged for batch and real-time runs; the passive
  test measures ωn and ζ on the same release without the stop. The trunk is
  30 cm wide and the shoulder joint sits at x = 21 cm, so the hanging arm is
  1.3 cm clear of the trunk at 0°. New check box "See-through body"
  (`cbTransparentBody`, on by default): trunk, head and right arm are drawn
  after the arm with alpha 0.30, without depth writes and with back-face
  culling. Root panel 20 px taller for the new row. Hints and the phase
  plot help text follow the new reference. Equation sheet: numbers flush
  right (`\tag` in `gather*`), body stop row under Eq. 1.8, new Eq. 1.13.
- **Resolution, tests:** C11 now uses a torque limit of 10 N m (30 N m is
  never reached without the start step) and checks that the loop saturates;
  new C13 checks the reference range, the stop only in the frontal plane,
  the release with and without the stop, stepper equal to `SimulatePassive`
  with the stop, and tracking never below 0°. `crosscheck.py` models the
  new reference and the stop and compares 19 numbers. Golden output
  regenerated.
- **Resolution, report:** patched in place by
  `Report/source/revisions/rev2_patch.py` (the Word file stays the master):
  all 17 numbered equations in borderless three-column tables (centred
  equation, number flush right); Section 1.3 rewritten as a step-by-step
  derivation with the body stop; Section 1.6 and Eq. 1.13 with the shifted
  target; all frontal numbers, Tables 2.1, 2.2, 2.4 to 2.9 (Table 2.9
  recomputed as Sag-Front batch runs of 8 s with the default gains), the
  data figures 2.5, 2.7, 2.9 and 2.10, Section 2.4 and Chapter III; every
  listing regenerated with the new line numbers, and listings of
  `PlaneHasBodyStop`, `ApplyBodyStop`, `DefaultReference`, `ReferenceDeg`,
  `ReferenceRangeDeg`, `TForm1.CheckRelease` and `TArmView.Render` added.
- **Status:** resolved in the sources, the test and the report text.
  Waiting for the rebuild in Delphi 13, the new screenshots (Figures 2.2,
  2.3, 2.4, 2.6, 2.8, 2.11 to 2.15) and the PDF export.

### ISS-150 - Assignment 4: submission zip bundled report and build intermediates

- **Source:** Lecturer revision note (2026-12-06) and PRD R-A4-1 / R-G7.
- **Analysis:** The root archive `5023231017_Jeremia Christ Immanuel Manalu_Assignment 4_MPC Experimental Step.zip` (12,623,694 B, 46 entries) included `Report/*.docx`, `Report/*.pdf`, the copyrighted problem sheet, four `Win32/Debug/*.dcu` files, `MPCSteps_error.log`, `Project1.dproj.local`, and three `Program/__history/` backups.
- **Resolution:** I backed up the old archive to `Claude outputs/a4_r2_backup/root/`, wrote `Report/source/revisions/round2/make_zip_a4.py`, and rebuilt the root zip with `Program/`, `Data/`, and `README.md` only (23 clean files including `Win32/Debug/Project1.exe`), leaving the report DOCX and PDF separate. `make_zip_a4.py` asserts `testzip()` integrity, required Delphi project/source/form files, and zero leaked report or intermediate entries.

### ISS-151 - Assignment 4: corrupted line numbers and omitted blocks in Unit1.pas report listings

- **Source:** Round-2 audit of the master report `word/document.xml` against `Program/Unit1.pas`.
- **Analysis:** In commit `269e7b9`, `Report/source/revisions/session6/renum_a4.py` matched the first `DecValTok` run per line when renumbering shifted `Unit1.pas` listings. On six lines whose line number was not styled as `DecValTok`, five line numbers stayed stale (`btnP1SimulateClick` line 1240 shown as `1216`, `TChart.MouseMove` lines 508 to 510 shown as `495` to `497`, `btnP3GainClick` line 1570 shown as `1546`), and in `btnP2IdentifyClick` line 1423 stayed `1399` while the integer literal `Min(1, High(LR.SVD.S))` was corrupted into `Min(1423, High(LR.SVD.S))`. The source file `Unit1.pas` itself was unaffected. In addition, all four `Unit1.pas` listings carried seven `{ lines ... omitted }` blocks.
- **Resolution:** `Report/source/revisions/round2/patch_a4_r2.py` regenerated all four `Unit1.pas` routines (`btnP1SimulateClick` L1227 to L1273, `TChart.MouseMove` L499 to L570, `btnP2IdentifyClick` L1346 to L1432, and `btnP3GainClick` L1527 to L1572) in full directly from `Unit1.pas` with zero omit markers and passed line-by-line verification.

### ISS-152 - Assignment 4: missing numerical helper listings of MPCModel.pas

- **Source:** Lecturer revision note (2026-12-06) and PRD R-A4-2.
- **Analysis:** While `SVDJacobi` (L1074 to L1227), `MatInverse` (L313 to L364), `Eigenvalues`, `Discretise`, `Simulate`, `ExactSampled`, `StepData`, `MarkovFromStep`, `Hankel`, `HoKalman`, `ObserverGain2`, and `SimulateObserver` were already complete in Section 2.2 (12 routines), the matrix product (`MatMul`), transpose (`MatTranspose`), basic matrix helpers, determinant, infinity norm, matrix exponential (`MatExp`), submatrix slicers, complex arithmetic, Faddeev-LeVerrier (`CharPoly`), Durand-Kerner (`PolyRoots`), and `HoKalmanText` were missing.
- **Resolution:** I inserted nine new `1 x 1` syntax-highlighted listing boxes into Section 2.2 covering `MatCreate` to `MatScale` (L190 to L281), `MatMul` and `MatTranspose` (L283 to L309), `MatDet` to `MatMaxRelDiff` (L367 to L452), `MatExp` (L456 to L480), `MatColumn` and `MatRow` (L482 to L498), `Cx` to `CAbs` (L563 to L595), `CharPoly` to `PolyDerivEval` (L601 to L641), `PolyRoots` and `SortComplex` (L645 to L708), and `HoKalmanText` (L1314 to L1369), keeping the default 8 pt `SourceCode` font size untouched. Total verified listings reached 25 boxes and 1,326 lines with zero mismatches.

### ISS-153 - Assignment 4: inline equation numbers and compressed derivations

- **Source:** Lecturer revision note (2026-12-06) and PRD R-G5.
- **Analysis:** None of the 29 numbered display equations (Equations 1.1 to 1.20 and 2.1 to 2.9) used a three-column layout. All numbers sat inside `m:oMathPara` after quad spaces. Furthermore, Section 2.2.1 omitted intermediate algebra and worked matrix numbers, Section 2.2.2 omitted the Ho-Kalman pseudoinverse and Jacobi rotation derivations, and Section 2.2.3 skipped determinant expansion, cancellation of `K1 K2 C1 C2`, the proof of `det M = -det O`, and line-by-line numeric substitution.
- **Resolution:** `patch_a4_r2.py` wrapped all 29 numbered equations in borderless three-column tables (`964`, `7098`, and `964` twips), stripped trailing quad spaces cleanly, preserved `#FFF2A8` shading on highlighted equations, split the five widest numbered equations (`2.1`, `2.3`, `2.6`, `2.7`, `2.9`) onto two centred lines inside their middle cell to prevent clipping, and added unnumbered exam-style intermediate derivation lines (avoiding pandoc `aligned` ampersands). Visual PDF preview confirmed zero clipping and zero literal ampersands.

### ISS-154 - Assignment 4: expanded experimental trials and full OMML matrix displays

- **Source:** Class revision note (2026-12-07) and PRD R-A4-3 / R-G6.
- **Analysis:** Section 2.3 lacked a sampling-time sweep comparing `O(T)` lecture gain bias against `O(T^2)` standard bilinear error and exact ZOH, omitted full OMML displays for several discrete and intermediate Ho-Kalman/observer matrices, did not test rectangular Hankel shapes, multi-order continuous plants, or noisy step data, and omitted the observer speed-versus-sensor-noise trade-off and a consolidated parameter register.
- **Resolution:** I wrote `Report/source/revisions/round2/trial_a4.dpr` compiled with Free Pascal 3.2.2 against the unmodified `Program/MPCModel.pas` (so `Project1.exe` and CI required no changes) and generated 14 CSV datasets plus four 300-DPI figures (`figs_r2.py`). I patched Sections 2.3, 2.4, and Chapter III (keeping three conclusion paragraphs) with full OMML matrices (15 and 10 significant digits), Tables 2.2 to 2.13 (including 20-trial Monte Carlo noise runs and a 9-regime observer pole/noise sweep with zero-IC steady-state amplification), and Figures 2.4, 2.7, 2.8, and 2.11.

### ISS-155 - Assignment 4: round-2 Revision Log page

- **Source:** Class revision note (2026-12-07) and PRD R-G4.
- **Analysis:** The master report ended at References with no consolidated Revision Log table summarising the round-2 notes.
- **Resolution:** I appended a dedicated `REVISION LOG` page (`Table R.1`) after References mapping every lecturer note (2026-12-06) and class note (2026-12-07) for Assignment 4 to the implemented changes, sections, tables, figures, and issue IDs (`ISS-150` to `ISS-155`). The top-right cover attendance box (`--blank` mode) remains scheduled for the final packaging pass (P9).

### ISS-156 - Assignment 4: Word unreadable-content warning from duplicate PNG content type

- **Source:** Student check of the round-2 DOCX (`83b0b1a`) in Microsoft Word 16.0 (`"Word found unreadable content"` repair prompt on open).
- **Analysis:** In `Report/source/revisions/round2/patch_a4_r2.py`, the guard `if 'Extension="png"' not in ct_text.lower():` mixed an uppercase `E` against a lowercased XML string, so it always evaluated to true and prepended a second `<Default Extension="png" ContentType="image/png"/>` element into `[Content_Types].xml`. ECMA-376 Part 2 forbids duplicate `Default` extension mappings. LibreOffice tolerated the duplicate silently during headless preview, whereas Microsoft Word flagged the package as corrupted. Inspection of the remaining 22 OOXML checks also surfaced three minor attributes to normalise (partial `w:cnfStyle` attributes on table header rows, `w:tblLook w:val="0000"` instead of `"0600"` on three-column equation tables, and identical `id` values shared between `wp:docPr` and `pic:cNvPr` on the four added figures). The PDF exported after Word recovery still retained all 57 pages and 22 images.
- **Resolution:** I replaced the naive substring check in `patch_a4_r2.py` with `lxml.etree` inspection of `[Content_Types].xml`, leaving `ct_bytes` untouched when `png` is already declared and asserting zero duplicate `Default/@Extension` or `Override/@PartName` entries. I also added the full 12 `w:cnfStyle` attributes in `make_data_table`, aligned `make_eq_table` to `w:tblLook w:val="0600"`, and assigned distinct `pic:cNvPr` IDs (`docpr_id + 1`) drawn above both `wp:docPr` and `pic:cNvPr` maxima. I rebuilt the master DOCX cleanly from the pre-round-2 backup and verified three controls with Microsoft Word 16.0 COM (`OpenNoRepairDialog`): pre-round-2 master passed (33 pages), the `83b0b1a` package failed (`The file appears to be corrupted.`), and the rebuilt package (`2,894,959 B`, MD5 `D2558AA2455B02AB4F24B1F600D450F5`) opened without repair (57 pages, 58 tables, 22 inline shapes, 817 `OMath` objects). The student later added manual edits, renamed the revision heading to `REVISION`, and exported PDF (`b247619`, 58 pages).

### ISS-157 - Assignment 4: blank top-right cover attendance box

- **Source:** Class revision note (2026-12-07), PRD R-G1, and student instruction (2026-12-08) to apply the blank cover box early for manual pen entry after printing.
- **Analysis:** The `b247619` master DOCX (`3,082,546 B`, MD5 `5A63B3D5E32EB1C2329750F48DC81188`) had a single A4 section with no headers or footers and lacked the top-right attendance and online submission box on page 1.
- **Resolution:** After backing up `b247619` to `Claude outputs/a4_r2_backup/after_b247619/`, I applied `add_attendance_box.py --item A4 --blank --strict-source` to place the two-column right-aligned table (`Kehadiran` 1500 twips, `Online submission` 2100 twips, `#F2F2F2` header fill, `0.75 pt` black border, blank `420`-twip value row) in a first-page header (`word/header1.xml`, `w:headerReference w:type="first"`, `w:titlePg`). The `w:body` SHA-256 digest stayed identical (`d01047f1b1d8c054`, 426 nodes), keeping every manual student edit intact. Verified with Microsoft Word 16.0 COM `OpenNoRepairDialog` (58 pages, zero repair warnings, box on page 1 only, page 2 header clean).

### ISS-158 - Assignment 4: authentic Delphi 13 CE screenshot addendum and Demo Handout PDF

- **Source:** Final round-2 addendum request (2026-12-08) requiring live Delphi 13 CE GUI screenshots after `Table R.1` and a refreshed Round-2 Demo Handout PDF.
- **Analysis:** Chapter II still showed pre-Session-6 screenshots (`Figures 2.1, 2.2, 2.5, 2.9`) without the purple `Reference figures (F2)` header button (`ISS-113`), without live Round-2 demonstration views, and without the `Equations (F1)` pop-up window. The local gitignored root `A4 MPC Experimental Steps Demo Handout.pdf` (`2026-12-02`, 8 pages, MD5 `44C9746BDA243AB549B75AE76D896A01`) lacked the Round-2 trial findings, full code map, and `Section R.1` index, and carried stale table numbers (`Tables 2.2, 2.3, 2.4` instead of `2.5, 2.10, 2.12`).
- **Resolution:** I confirmed `Program/Win32/Debug/Project1.exe` (`2026-12-08 12:53:00`, `18,988,570 B`) was newer than every `.pas` and `.dfm` source file and backed up the student-saved DOCX (`3,080,298 B`, MD5 `5193619F4CA8715A79DEB6D64B89C912`), PDF (`3,986,161 B`, MD5 `1F92C7F1B8535F7681CAE921B5808309`), and old Demo Handout PDF into `Claude outputs/a4_r2b_backup/`. Using Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`, DPI-aware, non-focus-stealing `SW_SHOWNOACTIVATE`, `PostMessageW`, auto-dismiss for `#32770` and `TMessageForm`, clean `WM_CLOSE` exit `rc = 0`, 0 remaining processes), I captured 8 live screenshots (`fig2_r2_gui_*.png`, own GUI and LaTeX sheet only, no copyrighted slide crops) into `Report/source/fig/` and visually inspected all 8 PNGs, retaking scroll offsets and widening `TFormEquations` to `1280 x 1020` so matrices, logs, and the toolbar rendered cleanly. I wrote `Report/source/revisions/round2/patch_a4_r2b_screenshots.py` to patch the DOCX in place: verified heading `REVISION`, kept every element before `REVISION` byte-identical (`SHA-256 = 2e3ee391db7236bb`), kept `word/header1.xml` untouched, appended one tracking row (`ISS-156, ISS-157, ISS-158`) to `Table R.1`, and added `Section R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)` with explicit `11 pt` Times New Roman `Table R.2` and framed `Figures R.1` to `R.8` (2 per page, unique `wp:docPr` IDs `30/30`, 0 duplicate `[Content_Types].xml` entries, 0 em/en dashes). Verified and exported PDF via Microsoft Word 16.0 COM `OpenNoRepairDialog` (63 pages, 59 tables, 30 inline shapes, 817 `OMath` objects, zero repair warnings, DOCX `4,118,577 B` MD5 `4437235B5C9716542B0F6F561668502A`, PDF `5,149,272 B` MD5 `BD4C3D3AE74F955C662F17C041BD3EE3`), visually checking pages 1 and 57 to 63. I also rebuilt the gitignored root `A4 MPC Experimental Steps Demo Handout.pdf` via Word COM (7 balanced pages, `407,661 B`, MD5 `6819FF95C95CEBD449FB97DDB2C0BB1C`, 0 backticks, 0 em/en dashes, 0 raw LaTeX, 45 live `.pas` line numbers verified, all 7 pages visually inspected) and synced the gitignored root program zip via `make_zip_a4.py`.

### ISS-159 - Assignment 4: Batch-2 Load .dat file workflow, Section R.2 addendum, and Demo Handout

- **Source:** Batch-2 (Kloter 2) demonstration revision note (2026-12-10) requesting a button to reload saved Ho-Kalman parameter and step-data files, plus explanatory prose, Hankel-matrix variations (printed matrices and figure), step-by-step calculation walkthrough, and consolidated trial comparisons added strictly on the `REVISION` pages.
- **Analysis:** Problem 2 previously supported only `Save .dat file` (`HoKalmanText`) without a reload control, so verifying saved experiments required regenerating step data manually. In addition, the `REVISION` section needed a self-contained addendum for the follow-up demo without touching Chapters I to III, References, the blank cover attendance box, or `Section R.1`.
- **Resolution:** I backed up all touched source, verification, report, and handout files to `Claude outputs/a4_r2c_backup/`. In `Program/MPCModel.pas` (`1,739` lines), I added `THoKalmanDat` (lines 83 to 97) and the pure parser `ParseHoKalmanDat` (lines 1518 to 1737), handling UTF-8 BOM stripping, `#` header extraction (`a1, a0, b0`, `T`, method, `k x l`, `tol`, `n`), plain two-column `k S(k)` external files, and strict consecutive-index, finite-value, and `k + l + 1 <= N` validation. In `Program/Unit1.dfm` (`2,093` lines) and `Program/Unit1.pas` (`1,954` lines), I added `btnP2Load` (`Load .dat file`) beside `btnP2Save`, moved `btnP2ToObserver` to a full-width third row, added design-time `OpenDialogDAT`, and implemented `TForm1.btnP2LoadClick` (lines 1782 to 1952), passing `checkdfm2.py` (`100/100`) and `checkdfm_strict.py` (0 overlaps). I extended `Program/Verification/TestMPC.dpr` with `CaseC10` (7 deterministic checks, `49/49` passing in Free Pascal 3.2.2) and appended the matching LF lines to `TestMPC_output.txt` (`142` lines) while preserving lines 1 to 133 for Linux CI parity. After the student rebuilt `Program/Win32/Debug/Project1.exe` (`2026-12-10 16:20:27`, `19,007,852 B`), I captured two authentic live Delphi 13 CE screenshots (`fig2_r2_gui_p2_load_h44.png` and `fig2_r2_gui_p2_load_h10.png`) showing lossless `CLEAR` and reload round-trips (`2.50E-13` fit on `H 4x4` and `6.13E-14` on `H 10x10`) and plotted a 300-DPI four-panel Hankel sweep figure (`fig2_r2_hankel_variations.png`, clean `2x2` to `10x10` plus 100-run Monte Carlo at `sigma_n = 1E-3` showing `40.7x` lower pole error and `109x` lower RMSE at `10x10` vs `4x4`). I wrote `Report/source/revisions/round2/patch_a4_r2c_kloter2.py` to patch the master DOCX in place: verified `prefix_sha256 = 2e3ee391db7236bb` (Chapters I to III, References, `word/header1.xml`, and `Section R.1` byte-identical), appended the `ISS-159` row to `Table R.1`, and added `Section R.2` (`Listings R.1` to `R.3` covering 406 exact post-edit lines, `Figures R.9` to `R.11`, `Tables R.3`, `R.4a`, `R.4b`, and `R.5` at `11 pt` Times New Roman, and printed OMML matrices `H 2x2` to `H 10x10` and `(A, B, C)`). Verified and exported via Microsoft Word 16.0 COM `OpenNoRepairDialog` (79 pages, 66 tables, 33 inline shapes, 1008 `OMath` objects, zero repair warnings, DOCX `5,001,110 B` MD5 `8867BF250D597F6D41BAFE8BF144E18D`, PDF `6,126,825 B` MD5 `4AADD06BD8D0B746BA81D6AAB22BF14D`), visually inspected pages 57, 58, 64 to 66, and 71 to 79, rebuilt the gitignored root 5-page Demo Handout PDF (`381,896 B`, MD5 `492A1C90652E54384163310A67472AEE`, 47 live `.pas` line checks, all 5 pages visually verified), and rebuilt the root submission zip via `make_zip_a4.py`.

### ISS-160 - Assignment 5: clinical angle convention and extended hyperextension torque range

- **Source:** Course lecturer revision note (2026-12-06) requiring negative angle for hyperextension and 0 deg for full extension, cross-checked against ISS-093.
- **Analysis:** In the seated pendulum test the thigh rests horizontally on the bench (`Hip = (-ThighLength, 0, 0)`), so the horizontal model angle `theta` already equals the neutral-zero clinical knee angle `theta_clin` (0 deg full extension, positive flexion, 90 deg vertical, negative hyperextension raising the shank upward). Earlier student programs measured `theta_v = 90 deg - theta` from the downward vertical. Every sample in `passsive2 (1).DAT` lies inside `[2.8337, 112.2724]` deg with zero negative values, yet the static torque plot stopped at 0 deg and the UI, 3D overlay, equation sheet, and report did not state the clinical equivalence and vertical conversion explicitly.
- **Resolution:** I kept the horizontal coordinate (`theta = theta_clin`) and added `ClinicalAngleDeg`, `VerticalAngleDeg`, `AngleRegionText`, and `C_TORQUE_MIN_DEG = -15.0` / `C_TORQUE_MAX_DEG = 130.0` in `Program/KneeModel.pas`. I updated axis captions on all charts, widened `StaticEquilibrium` to `[-15, 150]` deg and `PlotTorques` to `[-15, 130]` deg (with a 200 N m GDI+ overflow guard and auto-framing over `[-35, 18]` N m), enriched `ResultText`, regenerated `Program/Resources/sheet_equations.png` (embedded in `Unit2.dfm`) and `fig1_1_r2.png`, and added verification case `C18` in `Program/Verification/TestKnee.dpr`.

### ISS-161 - Assignment 5: runaway hyperextension from full extension with unconstrained k1 < 0

- **Source:** Hyperextension boundary audit triggered by the 2026-12-06 lecturer note, analogous to the shoulder body stop in Final Project (`ISS-116`).
- **Analysis:** On trial 1 the unconstrained fit (`c = 0.3137`, `k1 = -3.3689`, `k2 = 7.2087`, `k3 = -2.2469`, `k4 = 1.7307`) generates `-11.855` N m from the extension term at `theta = 0` deg versus `+9.099` N m from gravity, producing a net static torque of `-3.027` N m (unstable zero crossing between 2 and 3 deg, dropping to `-13.407` N m at `-5` deg and `-32.957` N m at `-10` deg). Releasing the unconstrained model from `theta0 = 0` deg without a boundary accelerates into hyperextension and hits the divergence guard after 5 samples (0.23 s).
- **Resolution:** I added an optional rigid inelastic hyperextension stop `ApplyHyperStop` (default enabled at `C_DEFAULT_HYPER_STOP_DEG = -5.0` deg, zero rebound, inward boundary sensitivities zeroed on contact, contact sub-step counter `Contacts` in `TSimResult` and `TEvaluation`) and an optional `NonNegK1` bound (`Constrain k1 >= 0`, default unchecked) in `Program/KneeModel.pas`, wired to `chkHyperStop`, `vleOpt`, and `chkNonNegK1` in `Unit1.pas`/`.dfm` and rendered as a coral-red stop line and zone arc in `KneeView.pas`. At `-5` deg the stop clamps a 0 deg release cleanly (1010 contacts over 12 s) with zero contacts on measured trials 1 to 3. Enabling `k1 >= 0` gives `k1 = 0`, 58 iterations, `+8.667` N m at 0 deg, zero contacts, and RMSE 3.4672 deg. Verified by `TestKnee` case `C19` and documented in Section 2.3.9 and Figure 2.13.

### ISS-162 - Assignment 5: target RMSE stopping (0.5 and 0.1 deg), measured floor, and synthetic trials

- **Source:** Class revision note (2026-12-07) asking how many iterations are needed for RMSE targets of 0.5 deg and 0.1 deg.
- **Analysis:** On `passsive2 (1).DAT` the resting tail (last 2 s, 43 samples) has standard deviation 0.1181 deg (trial 1), 0.1382 deg (trial 2), and 0.1254 deg (trial 3), while pre-release plateaus vary by 0.1379 to 0.3142 deg. Therefore 0.1 deg sits strictly below the sensor noise floor. Meanwhile 0.5 deg is unreachable (1.5616 to 1.7808 deg full-trial RMSE) because of sub-sample manual release and structural mismatch (2.76 to 3.21 deg in 0 to 2 s and 0.65 to 0.98 deg in 8 to 12 s where the linear damper keeps oscillating after the real knee stops).
- **Resolution:** I added `TargetRmseDeg` (default 0 disabled) and `isTargetReached` (including immediate iteration-0 checks and an explicit unreached-target message on non-target exit) to `TKneeIdentifier` in `Program/KneeModel.pas` and `vleOpt` in `Unit1.dfm`. I created four demo-ready synthetic `.DAT` files in `Data/` (`synth_noise000.DAT`, `synth_noise005.DAT`, `synth_noise020.DAT`, `synth_noise050.DAT`, physiological ground truth `c = 0.32`, `k1 = 1.50`, `k2 = 6.00`, `k3 = -2.25`, `k4 = 1.73`, 9-sample pre-release plateau so `DetectTrials` locks onto sample 9). Using `trials_a5.dpr` (Free Pascal SSE2), I generated 74 target/trial/mu0 runs plus a 10-level noise sweep matching `sigma * sqrt((N - 5) / N) = 0.9902 * sigma` (Synthetic ID hits 0.5 and 0.1 deg in 38 and 102 iterations at `mu0 = 0.5`, Synthetic Phys in 32 and 50 iterations at `mu0 = 1.0`, plain GD at `mu0 = 0.1` needs 1801 and 1127 iterations for 0.5 deg and misses 0.1 deg in 5000). Verified by `TestKnee` case `C20` (56 total checks, 0 failures) and documented in Section 2.3.10, Tables 2.7 to 2.9, and Figure 2.14.

### ISS-163 - Assignment 5: full Biomodelling-style derivations in Sections 1.2 and 2.2.2

- **Source:** Class revision note (2026-12-07) requesting long, worked exam-style derivations matching the Biomodelling course.
- **Analysis:** Sections 1.2 and 2.2.2 originally stated the motion equation and sensitivity formulas concisely without intermediate steps connecting centre-of-mass kinematics, kinetic and potential energy, canonical `M theta'' + C theta' + G = tau`, squared error `V = (theta_x - theta)^2` versus `J = V / 2`, partial derivatives of angular acceleration, and explicit component-wise parameter updates.
- **Resolution:** I authored `Report/source/revisions/round2/a5_r2_derivations.py` expanding Section 1.2 (COM kinematics, parallel-axis inertia, `T`, `V`, `L`, Euler-Lagrange differentiation, canonical `M/C/G` form, vertical-angle transform, rigid inelastic stop energy dissipation) and Section 2.2.2 (`V` versus `J` bridge, state-space form, forward sensitivity ODEs, step-by-step partial derivatives for states and all seven parameters, chain rule for `dV/dp_i` and `dJ/dp_i`, explicit update equations for `c`, `k1` to `k4`, `phi1`, `phi2`, uniqueness proof of Equation 2.6 collinearity, and diagonal Gauss-Newton unit scaling). All intermediate steps are unnumbered and existing equation numbers `(1.1)` to `(1.8)` and `(2.1)` to `(2.9)` remain unchanged in strict order.

### ISS-164 - Assignment 5: flush-right three-column OMML equations, extended trials, listings, and Revision Log

- **Source:** Course lecturer note (2026-12-06) and class revision notes (2026-12-07).
- **Analysis:** In the baseline 36-page master DOCX, 0 of 29 display equations used a three-column flush-right table. Section 2.3 covered only two subjects and lacked fixed-versus-identified subset trials, release-instant shift checks, and a consolidated Revision Log page.
- **Resolution:** I wrote `Report/source/revisions/round2/patch_a5_r2.py` to patch the master DOCX in place from its pre-round-2 backup: converted all 17 numbered equations into borderless three-column OMML tables (`964`, `7098`, `964` twips, `#FFF2A8` shading with subtle white horizontal dividers on the 13 implemented equations, `w:tblLook w:val="0600"`, Equation 2.3 split onto three centred lines to prevent horizontal clipping, leading `m:eqArr` `&` alignment tokens stripped, `\underbrace` replaced by explicit identification to render cleanly in both Word and LibreOffice), added Section 2.3.11 (6-subject BW/BH grid from 50/160 to 95/185 showing 1.4035 to 1.8861 deg RMSE and exact mass scaling, plus 10 parameter-subset and +/-1 sample release-shift trials in Tables 2.10 and 2.11 and Figure 2.15), updated Section 2.4 and Chapter III (3 paragraphs), regenerated all 19 code listings plus 1 new helpers/stop listing (20 total) with exact line numbers, appended a `REVISION LOG` page (`Table R.1`), and installed the blank top-right cover attendance box (`Kehadiran` and `Online submission`, `word/header1.xml`, page 1 only, byte-identical to Assignment 4) via `add_attendance_box.py --item A5 --blank --strict-source` for handwritten `O`/`X` marking after printing (pre-box backup MD5 `F0DA94FEC8AEC1E250D149637900088E`). Verified with `lxml` OOXML checks (zero duplicate `Default` extensions, zero broken `rId`s, zero em/en dashes), LibreOffice headless preview, and Microsoft Word 16.0 COM (`OpenNoRepairDialog` exited with code 0 and zero repair dialog: 46 pages, 49 tables, 25 inline shapes, 727 `OMath` objects, `3,906,622 B`, MD5 `0F8C9F4B5E414CAC796AFC9C56B76B18`). Student PDF re-export pending.

### ISS-165 - Assignment 5: 3D OpenGL label clipping and measured-leg overlay blend

- **Source:** Student screenshot during round-2 Delphi 13 build verification (2026-12-07).
- **Analysis:** On the 3D panel right edge, long labels (`hyperext. stop`, `theta = 0 deg (full ext.)`) clipped horizontally. In addition, the semi-transparent orange measured leg (`alpha = 0.40`) overlapped the blue model leg at `t = 0`, producing a teal blend that looked like a separate turquoise leg.
- **Resolution:** I shortened and repositioned the 3D anchor labels in `Program/KneeView.pas` (`DrawSceneLabels`), added an unclipped bottom HUD legend (`0=full ext., <0=hyperext., theta_v=90-theta`), and lowered the orange measured-leg alpha from `0.40` to `0.28` so both silhouettes stay distinct while overlapping (still toggleable via the Measured check box).

### ISS-166 - Assignment 5: parameter carry-over between runs and disabled Stop button in real time

- **Source:** Student feedback during round-2 Delphi 13 build verification (2026-12-07).
- **Analysis:** After running `Identify`, `ShowParams` wrote the identified values back into `vleParams`, so a second `Identify` run started from the previous optimum and ended in 10 to 15 iterations unless the user restarted the program. Neither `CLEAR` nor `Load data` restored default starting parameters. Also, `StartRealTime` disabled the top `Stop` button, leaving only the `STOP` toggle on the real-time button.
- **Resolution:** In `Program/Unit1.pas`, I made `CLEAR` (`btnClearClick`) and `Load data` (`LoadDataFile`, which also clamps `rgTrial.ItemIndex` to 0 on single-trial files such as `synth_noise*.DAT`) reset `vleParams` to default starting values, tracked `FParamsFromIdent` so repeated `Identify` logs an orange `WARNING` when reusing a warm start, and kept the top `btnStop` enabled during `START REAL-TIME` to cancel either pendulum real-time playback or LSE animation.

### ISS-167 - Assignment 5: unified real-time animation including Tab 3 LSE example

- **Source:** Student feedback during round-2 Delphi 13 build verification (2026-12-07 and 2026-12-08).
- **Analysis:** Pressing `Run LSE` on tab 3 (`tsLse`) filled all sine-frequency adaptation curves in one frame, and pressing the main `START REAL-TIME` button only drove tabs 1 and 2 instead of running all three tabs simultaneously. An intermediate context-aware split ran tab 3 separately from tabs 1 and 2, which did not match the requirement that one press of `START REAL-TIME` animates every tab together.
- **Resolution:** I unified `START REAL-TIME` (`StartRealTime`, `RTBeginPass`, `tmrRTTimer`, `StopRealTime`) in `Program/Unit1.pas` (`3,109 lines`, MD5 `5BD164C310BB2BBBE818A526E466B844`) with shared helpers `ClearLseCharts`, `PrepareLse`, and `AddLseSamples` (zero `.dfm` changes beyond `tmrLse` and `chkLseAnimate`): pressing `START REAL-TIME` from any tab now computes `FLseRes` once, fixes all four tab 3 axes, and drives the 3D view, tabs 1 and 2 pendulum curves, and tab 3 sine-frequency LSE curves simultaneously in lockstep per pass (`Int64` proportional mapping against `FRTDrawn / FRun.Count`, resetting each pass for `N <= 5000` so switching to tab 3 at any speed always shows live progression without 10 Hz flicker, and disabling `vleLse` and `rgLseForm` while busy). Live `cbSpeed` edits adjust the shared pass clock, `RTStatusText` appends `LSE sample k/N, f = ... Hz` while viewing tab 3, and pressing `STOP` or the top `Stop` completes the final pass on all three tabs and logs the LSE summary once. Standalone `Run LSE` keeps `chkLseAnimate` for independent wall-clock `Ts` playback via `tmrLse`. Rebuilt in Delphi 13 CE (`2026-12-08 14:40:26`, `18,976,614 B`) and verified live in `ISS-168`.

### ISS-168 - Assignment 5: authentic Delphi 13 CE screenshot addendum (Section R.1) and Round-2 Demo Handout PDF

- **Source:** Final round-2 packaging step (2026-12-08) after rebuilding `Program/Win32/Debug/Project1.exe` in RAD Studio Delphi 13 Florence CE (`2026-12-08 14:40:26`, `+5,512.8 s` newer than `Unit1.pas`).
- **Analysis:** Chapters I and II still carried pre-round-2 UI screenshots, so the updated controls (`Reference figures (F2)`, `-5 deg` stop line and `0.28` alpha measured overlay, enlarged `vleOpt` with `Stop: target RMSE (deg)`, `Constrain k1 >= 0`, warm-start `WARNING`, extended `[-15, 130] deg` static torque chart, synthetic target-hit verification, unified `START REAL-TIME` across all three tabs, and regenerated STIX equation sheet) had no visual record in the printed report. The local gitignored root `A5 Knee Joint Model Parameter Identification Demo Handout.pdf` (`2026-12-02`, 8 pages, MD5 `9DE668F0ECA4AC2AF6A388FE8A29C075`) also retained stale line numbers (`42 PASS`) and raw LaTeX text.
- **Resolution:** I backed up the student-saved master DOCX (`4,144,113 B`, MD5 `6825B98E8652BA1E16E40A05CC71616E`), report PDF (`5,083,190 B`, MD5 `359ACA4ECA13735F22EA7F8D60BBDC5F`, 48 pages), and old Demo Handout PDF into `Claude outputs/a5_r2b_backup/`. Using Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`, DPI-aware, non-focus-stealing `SW_SHOWNOACTIVATE`, `PostMessageW`, automatic `#32770` dismissal, clean `WM_CLOSE` exit `rc = 0`, 0 remaining processes), I captured 10 live screenshots (`fig2_r2_gui_*.png`) directly from `Program/Win32/Debug/Project1.exe` into `Report/source/fig/` and visually inspected every PNG (retaking `Figure R.2` banner clearance and `Figure R.3` log scroll to expose the orange warm-start warning). I wrote `Report/source/revisions/round2/rev2b_append_screenshots.py` to patch the master DOCX strictly in place: confirmed heading `REVISION`, preserved every element before `REVISION` byte-for-byte (`SHA-256 = 1d6c36c255929b97`), appended the `ISS-168` row to `Table R.1`, and added `Section R.1 Updated Program Screenshots (Delphi 13 CE, Round 2)` with an explicit `11 pt` Times New Roman cross-reference `Table R.2` and framed `Figures R.1` to `R.10` (2 per page, unique `wp:docPr` and `pic:cNvPr` IDs, 0 duplicate `[Content_Types].xml` entries, 0 em/en dashes). Verified with Microsoft Word 16.0 COM (`OpenNoRepairDialog` exit code 0, zero repair warnings: 54 pages, 50 tables, 35 inline shapes, 727 `OMath` objects, DOCX `6,644,892 B` MD5 `12DF4B18ACDAE95D4F534CAD285A9F3E`) and exported `Report/*.pdf` (`7,780,795 B`, MD5 `D6EA380103B722AEBFA19267E6BCA992`, visually inspected pages 1 and 48 to 54). I also rebuilt the gitignored root `A5 Knee Joint Model Parameter Identification Demo Handout.pdf` via Word COM (exact 6 balanced pages, `408,368 B`, MD5 `5C48518790A2FAF49563C31C703CEE3D`, 0 literal backticks, 0 em/en dashes, 0 raw LaTeX, all 52 `.pas` line numbers verified live against source, all 6 pages visually checked).

### ISS-140 - Assignment 3: submission zip bundled report and build intermediates

- **Source:** Course lecturer revision note (2026-12-06) and PRD R-G7. Also checked the old handover status claiming the report PDF had not been pushed.
- **Analysis:** Git history confirmed `Report/5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Ziegler-Nichols PID Method for Control System.pdf` was already committed and pushed in `836703f` (33 pages, 3,535,359 B). However, the gitignored root archive `5023231017_Jeremia Christ Immanuel Manalu_Assignment 3_Preliminary.zip` (37 entries, 12,573,993 B compressed) bundled `Report/*.docx`, `Report/*.pdf`, the copyrighted problem sheet (`preliminary assignment week 11-2.*`), three `Win32/Debug/*.dcu` files, `Project1.dproj.local`, and two `Program/__history/` backups.
- **Resolution:** I backed up the prior archive to `Claude outputs/a3_r2_backup/root/`, wrote `Report/source/revisions/round2/make_zip_a3.py`, and rebuilt the root zip with `Program/` (including `Win32/Debug/Project1.exe` and no build intermediates) plus the updated `README.md` only (14 entries, 6,211,789 B, MD5 `961DCAB621F4ED897CEAB58451F6F0AC`, verified by `testzip()` and forbidden-entry checks). The report DOCX and PDF stay separate.

### ISS-141 - Assignment 3: missing direct Plant 1 versus Plant 2 conclusion and incomplete comparison tables

- **Source:** Class revision note (2026-12-07) and PRD R-A3-1.
- **Analysis:** In the 33-page master DOCX, Section 2.4 and Chapter III compared Method 1 against Method 2 and explained PI instability on plant 1, yet never directly answered which plant responds better to ZN PID, where oscillations occur, or how phase and gain margins compare. `Table 2.1` reported slightly stale simulated values for plant 1 at `theta = 0.1 s` (`5.0274` and `2.5914 s`) compared with the Free Pascal golden output `TestZN_output.txt` (`5.0270` and `2.5915 s`) and omitted the `Tu` notation alias for `Pu`. `Table 2.2` lacked rise time `tr`, `ISE`, peak control effort, oscillation count `Npk`, decay ratio, and frequency-domain margins (`PM` and `GM`).
- **Resolution:** I corrected `Table 2.1` to `5.0270` and `2.5915 s` with `Pu (Tu)` labels, expanded `Table 2.2` (12 loops with `tr`, `ISE`, peak control effort, and `Npk` peaks above +2 %, plus the 120 s proportional settling check showing plant 1 settles at `30.80` / `30.81 s`), added a direct side-by-side comparison `Table 2.3` with continuous `PM`, `GM`, and decay ratio (cross-checked in Python to within 0.01 deg and 0.01 dB), added the open-loop Bode plot `Figure 2.14` (`fig2_r2_bode_margins.png`), added `Ku` oscillation bracketing (`Table 2.4` and `Figure 2.15`, `Q4/Q3 = 1.0010` at `Ku_sim`), and added explicit verdicts in Section 2.4 and Chapter III (keeping three conclusion paragraphs): plant 2 responds better overall in stability, speed (`12x` to `22x` faster settling), integral error, and rapid oscillation decay (`PM` around 36 deg), whereas plant 1 rings persistently (PI unstable with `PM = -4.9` and `-2.5` deg, PID 4 to 7 peaks) yet gives lower percentage overshoot under Method 2 PID (`51.1 %` against `60.8 %`) and lower peak control effort (`3.27` against `7.47`) because plant 2 has a left-half-plane zero at `s = -0.5`.

### ISS-142 - Assignment 3: extended time-step, dead-time, and manual-tuning trials plus corrected ZOH remark

- **Source:** Class revision note (2026-12-07) and PRD R-A3-1 / R-G6.
- **Analysis:** `Table 2.4` previously tested only two integration steps (`1 ms` and `10 ms`) at `theta = 0` and did not test `h` at `theta = 0.1 s`. `Table 2.3` tested only three dead times (`0.05`, `0.10`, `0.20 s`), and no comparison with manual PID tuning existed. In addition, Section 2.3.2 attributed the slightly lower `Ku_sim` (`-0.45 %` at `h = 1 ms`) to slow oscillation decay below `Ku`, which would actually push a growth threshold slightly higher rather than lower.
- **Resolution:** I wrote `Report/source/revisions/round2/trial_a3.dpr` compiled with Free Pascal 3.2.2 against the unmodified `Program/ZNModel.pas` (so `Project1.exe` and CI stayed unchanged, with local `TestZN.exe` verified at 0 failures) and plotted three 300-DPI Okabe-Ito figures via `figs_r2.py`. Section 2.3.4 now presents a 9-step `h` sweep (`0.5` to `50 ms`) at `theta = 0` (`Table 2.5`, `Ku * h = 1.000` to `1.005`) and at `theta = 0.1 s` (`Table 2.6`, `Figure 2.16`, proving that `Ku_sim` tracks `Ku(theta_q + h/2)` from `TDelayLine` rounding plus zero-order hold half-step lag within 0.11 % on plant 1, including the non-monotonic steps at `15 ms` and `30 ms`, while plant 2 PID overshoot rises to `131.0 %` and `ts = 9.30 s` at `50 ms`), a 7-point `theta` sweep from `0.02` to `1.00 s` over 60 s (`Table 2.7`, `Figure 2.17`, showing plant 1 Method 2 PI stabilises at `theta >= 0.20 s` while Method 1 PID destabilises at `theta = 1.00 s` with `PM = -16.5` deg), and a comparison of classic ZN against conservative modified ZN and manual PID sets (`Table 2.8`, `Figure 2.18`, cutting overshoot to `0.0 %` to `15.6 %` and verifying high-frequency divergence on plant 2 at `Kd = 0.55 s > 0.5 s` where `2 Kd = 1.10 > 1`).

### ISS-143 - Assignment 3: inline equation numbers, split Eq. 1.15, and compressed derivations

- **Source:** Course lecturer revision note (2026-12-06) and PRD R-G5.
- **Analysis:** All 32 numbered display equations (`1.1` to `1.17` and `2.1` to `2.15`) in the master DOCX sat inside 33 bare `m:oMathPara` paragraphs with inline quad spaces rather than borderless three-column tables. Equation `1.15` had its number orphaned on a separate paragraph (`child 56`), wide equations risked clipping inside a 7098-twip centre column, and Section 2.2 skipped intermediate exam-style algebra (Laplace steps, partial fractions for `2.5`, product-rule differentiation for `2.6` to `2.10`, canonical initial jumps for `2.11`, and Routh-Hurwitz arrays plus Padé PI poles for `2.13` to `2.15`).
- **Resolution:** `Report/source/revisions/round2/patch_a3_r2.py` wrapped all 32 numbered equations in borderless three-column fixed tables (`964`, `7098`, and `964` twips, `w:tblLook w:val="0600"`), merged split Eq. `(1.15)`, preserved `#FFF2A8` shading across all three cells on highlighted equations, split eight wide equations (`1.5`, `1.11`, `1.15`, `1.17`, `2.1`, `2.2`, `2.3`, `2.5`) onto multiple centred lines, avoided unary leading `=` in OMML runs, and inserted unnumbered exam-style derivation steps in Sections 2.2.1 to 2.2.4 (including the PI cubic/Padé right-half-plane poles and the `Kd < 0.5 s` bound on plant 2) while keeping all existing equation numbers intact.

### ISS-144 - Assignment 3: omitted lines and missing helper listings in Section 2.2

- **Source:** Course lecturer revision note (2026-12-06) and repository listing rules.
- **Analysis:** In Section 2.2.5, the `Unit1.pas` listings for `ZN1Identify` (omitting lines 973 to 986 and 989 to 995) and `RunClosed` (omitting lines 916 to 960) contained three omission comments, and the Method 2 UI handlers were absent. In `ZNModel.pas`, `DefaultSettings`, `PlantAccel`, `TransferPhase`, `TransferMagnitude`, `TDelayLine`, `PrepareResponse`/`StoreSample`/`FinishResponse`, and `SimulatePLoop` were not listed.
- **Resolution:** `patch_a3_r2.py` regenerated `ZN1Identify` (L965 to L1003) and `RunClosed` (L882 to L961) in full without omissions and added complete listings of all remaining `ZNModel.pas` routines plus `Unit1.pas` Method 2 handlers (`ZN2Identify` L1066 to L1111, `ZN2Gains` L1114 to L1134, `btnZN2Plant1Click` L1136 to L1141, `btnZN2TestKuClick` L1158 to L1201), preserving default 8 pt `SourceCode` font size (`sz=16`). Automated line-by-line verification passed on all 29 code boxes (878 lines, 0 mismatches, 0 omits).

### ISS-145 - Assignment 3: round-2 Revision Log page and blank cover attendance box

- **Source:** Class revision note (2026-12-07) and PRD R-G1 / R-G4.
- **Analysis:** The master report ended at References with no consolidated Revision Log page and lacked the top-right cover attendance box (`Kehadiran` and `Online submission`).
- **Resolution:** I appended a page-broken `REVISION LOG` (`Table R.1`) after References mapping all 2026-12-06 lecturer and 2026-12-07 class notes for Assignment 3 to `ISS-140` to `ISS-145`, and inserted the top-right first-page header attendance box (`word/header1.xml`) in `--blank` mode for handwritten `O` / `X` marking after printing (Week 11, 12th November 2026) using `add_attendance_box.py` with zero changes to `w:body`. Verified cover and Section 2.1 SHA-256 digests unchanged, 13 XML/rels parts valid, zero duplicate `[Content_Types].xml` entries, zero em/en dashes, and Microsoft Word 16.0 COM `OpenNoRepairDialog` passed with zero repair dialog (49 pages, 73 tables, 22 inline shapes, 755 `OMath` objects, 4,998,470 B, MD5 `408D8F8B2980CD8AB26E48417B455D40`). Word PDF re-export is pending by the student.

### ISS-130 - Assignment 2: submission zip bundled report, stale lock file, and build intermediates

- **Source:** Course lecturer revision note (2026-12-06) and PRD R-G7.
- **Analysis:** The gitignored root submission archive `5023231017_Jeremia Christ Immanuel Manalu_Assignment 2_Lagrangian and Hamiltonian Mechanics.zip` (8,766,899 B, MD5 `4739970DE3786D1747F3E34B6D46BA1F`) bundled `Report/*.docx`, `Report/*.pdf`, a stale Word lock file (`~$23231017_Jeremia Christ Immanuel Manalu_Assignment 1_HH Model.docx`), the copyrighted assignment sheet (`lagrangian-Hamiltonian Assignment#2.pdf`), `docs/img/` files, three `Win32/Debug/*.dcu` files, `Project1.dproj.local`, and `Program/__history/`.
- **Resolution:** I backed up the prior archive to `Claude outputs/a2_r2_backup/root/`, wrote `Report/source/revisions/round2/make_zip_a2.py`, and rebuilt the archive containing only `Program/` (sources, forms, resources, project files, verification test, built `Win32/Debug/Project1.exe`) and the updated `README.md` (14 files, 5,969,940 B, MD5 `63AFB0E21ABB75D9E498DB59AD73622F`, verified with `testzip()` and forbidden-entry assertions). The report DOCX and PDF remain separate.

### ISS-131 - Assignment 2: inline equation numbers and manual drawing underbraces on Equations (2.22) and (2.24)

- **Source:** Course lecturer revision note (2026-12-06), class revision note (2026-12-07), and PRD R-G5 / R-A2-1.
- **Analysis:** In the baseline 14-page master DOCX (`A722CAA1BE4FDF23D033AD8649488280`), all 32 numbered equations (`1.1` to `1.8` in Chapter I and `2.1` to `2.24` in Chapter II) placed equation numbers inline using quad spaces rather than borderless three-column flush-right tables. Consecutive yellow `#FFF2A8` highlighted equations merged with no visual separation. Wide two-row blocks (`(2.22)` and `(2.24)`) had been manually wrapped in giant parentheses with floating Word drawing underbraces pointing down to centred numbers, and several unnumbered displays (`2.2.1`, `2.2.2`, `2.2.4`) wrapped mid-equation or nearly touched the right margin.
- **Resolution:** I wrote `Report/source/revisions/round2/patch_a2_r2.py` with `fragments_a2_r2.py` to wrap all 32 numbered equations into fixed borderless three-column OMML tables (`964`, `7098`, and `964` twips, `w:tblLook w:val="0600"`), keeping yellow `#FFF2A8` fills across all three cells on the 20 key equations separated by thin white vertical spacers (`60` to `70` twips). I replaced the manual parentheses and drawing underbraces on `(2.22)` and `(2.24)` with clean single-equation-per-row displays vertically aligned to flush-right numbers, and split every multi-line unnumbered derivation step to one full equation per row. All 32 original equation numbers remain unchanged.

### ISS-132 - Assignment 2: compressed equation-only derivations and missing intermediate steps

- **Source:** Course lecturer revision note (2026-12-06), class revision note (2026-12-07), and `Materials/Lagrangian and Hamiltonian Mechanics.pdf` (slides 3 and 10).
- **Analysis:** Section 1.3 stated Hamilton's equations without showing the total-differential derivation on lecture slide 10, and `Table 1.1` listed four rows (omitting slide 3's configuration space versus phase space row). Section 2.2 stacked equations as raw equation-only blocks with summary prose appended afterward rather than worked exam-style steps, and omitted several intermediate steps: explicit chain-rule differentiation under the integral sign, explicit boundary-term evaluation for `(2.3)`, bump-function `C^1` smoothness, dimensional unit checks in Problem 1(a), the cylindrical derivation of `xdot^2 + ydot^2 = rhodot^2 + rho^2 phidot^2`, rod-tension constraint elimination for `r`, power-rule momentum partials of `H`, dummy integration variable `tau` in `(2.23)`, and the cubic turning-angle equation referenced by the verification table.
- **Resolution:** I added the `Space` row to `Table 1.1` (matching 12 pt font size), inserted the slide-10 total-differential derivation of Hamilton's equations (including `dH/dt = -dL/dt` partial relation) before Equation `(1.6)`, and rewrote Sections 2.2.1 to 2.2.5 in worked exam style with short connecting sentences before every step and all missing intermediate algebra explicit, including the cubic turning-angle derivation and quadratic reduction for `thetadot0 = 0` (`alpha_min = 13.719 deg`).

### ISS-133 - Assignment 2: incomplete PendulumModel.pas code listings in Section 2.2.6

- **Source:** Course lecturer completeness note (2026-12-06) and repository listing rules.
- **Analysis:** Section 2.2.6 displayed only three routines (`LagrangeRHS`, `HamiltonRHS`, `RK4Step`) in a single merged box and explicitly omitted `Simulate` as well as the public interface types and seven supporting helper functions (`DefaultParams`, `DefaultSettings`, `EnergyOfLagrangeState`, `EnergyOfHamiltonState`, `ConicalRate`, `ExactPlanarPeriod`, `ThetaPeriod`).
- **Resolution:** I added a routine map (`Table 2.1`, shifting the original baseline comparison table from `Table 2.1` to `Table 2.2` for strict sequential IEEE numbering) and listed the interface types plus all 11 routines of the unmodified `Program/PendulumModel.pas` (12 individual `1x1` grey code boxes, 254 lines total, 8 pt Consolas `sz=16`, exact file line numbers, `<w:cantSplit/>` on routines of at most 22 lines). Automated line-by-line verification matched `PendulumModel.pas` with 0 mismatches and 0 omissions.

### ISS-134 - Assignment 2: extended round-2 numerical trials (planar, 3D regimes, RK4 step h, scaling)

- **Source:** Class revision note (2026-12-07) and PRD R-G6.
- **Analysis:** Section 2.3 previously contained only two plots (`Figure 2.1` and `Figure 2.2`) and one seven-row summary table, without sweeps over planar amplitude, diverse 3D initial conditions, RK4 step-size `h` convergence and long-horizon secular energy drift, or physical scaling parameters.
- **Resolution:** I wrote `Report/source/revisions/round2/trials_a2.dpr` compiled with Free Pascal 3.2.2 (`-O2 -CfSSE2`) against the unmodified `Program/PendulumModel.pas` (local `TestPendulum.exe` passed 0 failures and matched `TestPendulum_output.txt` bit-for-bit across all 17 lines) and `figs_r2.py` to plot four 300-DPI figures (`fig2_3_planar_sweep.png` to `fig2_6_param_scaling.png`). Added Sections 2.3.2 to 2.3.5 (`Tables 2.3` to `2.7`): planar sweep (`5` to `170` deg, period up to `4.893524 s` or `+143.94 %`, rel. error `<= 1.51e-9`), nine 3D regimes (sub-conical, conical `30` and `60` deg, super-conical `phidot0 = 6.0`, polar kick `thetadot0 = -1.5`, above-equator `110` deg, turning angles within `6.25e-5 deg` of exact cubic roots), RK4 step-size sweep (`50` to `0.2` ms over `20` s, verifying `O(h^4)` state convergence, `O(h^5)` Hamilton secular energy drift crossover, and opposite 100 s drift signs: `-1.23e-4 mgl` for Hamilton vs `+2.04e-5 mgl` for Lagrange driven by `+6.09e-5 kg m^2/s` angular momentum drift at `10` ms), and parameter scaling (`m` invariance over `0.5` to `5` kg, `l` from `0.25` to `4` m, planetary `g` from Moon to Jupiter). Updated Section 2.4 and Chapter III (3 paragraphs).

### ISS-135 - Assignment 2: fixed-step RK4 overflow near the spherical-coordinate polar axis

- **Source:** Near-singularity stress test in round 2 (`trials_a2.dpr`, Trial 5).
- **Analysis:** While `LagrangeRHS` (line 111) and `HamiltonRHS` (line 127) guard exact planar motion (`phidot = 0`, `p_phi = 0`), small nonzero azimuthal spins drive the bob arbitrarily close to `sin(theta) = 0`. At `alpha0 = 60` deg and `phidot0 = 0.01` rad/s (`alpha_min = 0.13720 deg`, theoretical `peak |phidot| ~ 1307 rad/s`), fixed-step RK4 at the default step `h = 1.0` ms takes a single-step azimuthal rotation `h * phidot_peak > 1.3` rad and triggers a floating-point overflow (`EOverflow`).
- **Resolution:** Documented honestly in Section 2.3.6 (`Table 2.8`, `Figure 2.7` / `fig2_7_singularity.png`) and Section 2.4 without altering `PendulumModel.pas`. Reducing `h` five-fold to `0.2` ms recovers smooth integration (`alpha_min = 0.13725 deg`, `peak |phidot| = 1307.33 rad/s`, `max |dE_H|/(mgl) = 7.73e-4`), and matches `(phidot0 = 0.05, h = 1.0 ms)` at the identical dimensionless step `h * phidot_peak = 0.262 rad` (`7.7338e-4` vs `7.7336e-4`). This empirically reinforces why the Final Project avoids spherical coordinates at the hanging rest posture.

### ISS-136 - Assignment 2: round-2 Revision Log page, blank cover attendance box, and handout note correction

- **Source:** Class revision note (2026-12-07), PRD R-G1 / R-G4, and audit of `A2 Lagrangian and Hamiltonian Demo Handout.pdf`.
- **Analysis:** The baseline master DOCX ended at References with no `REVISION LOG` page and lacked the top-right cover attendance box (`Kehadiran` and `Online submission`). In addition, page 1 of the old demo handout cited `Chapter I, Eq. (1.1) to (1.23)` instead of `(1.1)` to `(1.8)`.
- **Resolution:** I appended a page-broken `REVISION LOG` (`Table R.1`) after References mapping every 2026-12-06 lecturer and 2026-12-07 class note for Assignment 2, and inserted the top-right first-page header attendance box (`word/header1.xml`) in `--blank` mode for handwritten `O` / `X` marking after printing (Week 10, 5th November 2026) via `add_attendance_box.py` (`body_sha256` unchanged `5b8a057a0c6475eb`). Verified cover (`4adc4e811e889128`) and Section 2.1 (`63bdb531b50ebe58`) digests verbatim, all XML/rels parts valid, zero duplicate `[Content_Types].xml` entries (`4` Default, `10` Override), zero missing styles, zero em/en dashes, and Microsoft Word 16.0 COM `OpenNoRepairDialog` passed with zero repair dialog (33 pages, 55 tables, 11 inline shapes, 854 `OMath` objects, `2,573,303 B`, MD5 `C8F148E97CB0B1F71C50E0F563A9075E`). Recorded the handout correction and round-2 demo notes in `.agents/handover/status/A2_demo_handout_r2_notes.md`. Superseded by `ISS-137` for the final 34-page Core plus Appendix A layout and rebuilt demo handout PDF. Word PDF re-export is pending by the student.

### ISS-137 - Assignment 2: core derivation report separation, optional Appendix A, and rebuilt demo handout

- **Source:** Student scope check against the Assignment 2 problem sheet and an anonymous earlier senior reference report (`ISS-040`), 2026-12-08.
- **Analysis:** The Assignment 2 problem sheet asks exclusively for analytical derivations (Hamilton's principle equivalence, `p = dL/d(thetadot)`, `pdot = F`, 3D pendulum `T` and `V`, and Lagrangian plus Hamiltonian equations of motion). Embedding the optional RK4 subsection, `PendulumModel.pas` source listings, baseline presets, and five numerical trial suites inside Chapters I and II inflated the core submission with supplementary programming material. Meanwhile, the gitignored root `A2 Lagrangian and Hamiltonian Demo Handout.pdf` still rendered raw LaTeX strings inside monospace boxes and kept the stale `Eq. (1.1) to (1.23)` reference.
- **Resolution:** I refactored `Report/source/revisions/round2/fragments_a2_r2.py` and `patch_a2_r2.py` (patching from the original pre-round-2 backup `A722CAA1BE4FDF23D033AD8649488280`, with the earlier 33-page round-2 pass preserved under `Claude outputs/a2_r2_backup/after_r2_pass1/`) so the master DOCX splits cleanly into two printable segments. Pages 1 to 19 form the self-contained pure-derivation core report (Cover with blank top-right `Kehadiran` and `Online submission` box, Chapter I Sections 1.1 to 1.4 with Eqs. `1.1` to `1.7`, Chapter II Section 2.1 verbatim, Section 2.2 worked exam-style derivations with Eqs. `2.1` to `2.24`, Section 2.3 analytical discussion with unsplit summary `Table 2.1`, three-paragraph Chapter III Conclusion, References, and single-page `REVISION LOG` `Table R.1`). Pages 20 to 34 form `APPENDIX A. OPTIONAL NUMERICAL VERIFICATION PROGRAM`, starting on a new page with a boxed notice and holding RK4 theory (`Appendix A.1`, retaining `Eq. 1.8` numbering so `PendulumModel.pas` line 137 comments stay exact), complete `PendulumModel.pas` listings (`Appendix A.2`, `Table A.1`, 12 code boxes, 254 lines), baseline presets (`Appendix A.3`, re-labelled `Figures A.1` and `A.2`, `Table A.2`), the five trial suites (`Appendix A.4` to `A.8`, `Tables A.3` to `A.8`, `Figures A.3` to `A.7`), and numerical discussion (`Appendix A.9`). Kept `Program/` unmodified and fixed all three visual defects spotted on the intermediate v3 preview (callout space preserve, `Equation (1.8) above` wording, `keep_all=True` on `Table 2.1`). Verified 34-page v4 master DOCX (`2,576,153 B`, MD5 `8F5563DD2178972A6DB8A79E53C06022`, backed up under `Claude outputs/a2_r2_backup/after_r2_v4/`) and extended with `Appendix B` in `ISS-138`.

### ISS-138 - Assignment 2: 12 pt table font preservation, caption dots removal, and full pure-math Appendix B

- **Source:** Student feedback and formatting inspection (2026-12-08) requesting a full standalone pure-derivation appendix behind `Appendix A`, preservation of 11 to 12 pt table fonts, and no trailing period on `Figure` and `Table` caption labels.
- **Analysis:** Between round-2 passes, the student manually edited the 34-page v4 DOCX in Word (saved safely in backup `Claude outputs/a2_r2_backup/after_r2_v4/`, MD5 `CE817479894FF8F37FE470294E2BA01C`, 39 pages in PDF) to strip all small direct `w:sz` table font overrides (`14` to `16` half-pts) so every table inherits the document's `Compact` 12 pt style (`sz=24`). Re-running `patch_a2_r2.py --apply` from the original 14-page backup had temporarily overwritten that manual edit. In addition, the first `Appendix B` draft was too terse with too much explanatory prose, and all 20 existing captions carried trailing periods (`Figure 1.1.`, `Table 2.1.`, `Table R.1.`).
- **Resolution:** I added `--patch-user` to `Report/source/revisions/round2/patch_a2_r2.py` (and switched `make_data_table()` default to `font_sz=None` so full rebuilds also inherit 12 pt `Compact`) to patch **in place** directly on top of the student's backed-up v4 DOCX (`CE817479894FF8F37FE470294E2BA01C`), preserving all manual Word edits, `word/header1.xml`, and all 12 data tables at full 12 pt (`sz=[]` verified). I stripped the trailing period from all 20 existing `CaptionText` index labels and emitted `Figure B.1` without a trailing period (21 captions verified clean). I rewrote `APP_B_ITEMS` into `APPENDIX B. FULL ANALYTICAL DERIVATIONS` placed directly behind `Appendix A` (pages 40 to 47): `B.1` presents full problem statements first (with reused vector `Figure B.1` via `rId10` / `media/image3.png`), followed by `B.2` to `B.6` giving complete step-by-step derivations (`Eqs. B.1` to `B.26`, including Hamilton's principle bump-function proof, general coordinate inertia `M`, virtual work `dW + dV = 0`, full spherical and cylindrical kinetic-energy expansions, `r`-coordinate rod-tension check `B.16`, full Lagrangian and Hamiltonian partial derivatives, algebraic equivalence, `dH/dt = 0`, time integration `B.25`, special cases, and cubic turning-angle equation `B.26` with numerical check) using only short italic transition labels and minimal paragraphs, avoiding every error in `ISS-040`. Cloned the user's `Table R.1` row XML to insert the `ISS-138` row at 12 pt. Verified final 47-page master DOCX (`2,612,546 B`, MD5 `B4CF426EA94F042F66482BCD62121285`: Core `1` to `21`, `Appendix A` `22` to `39`, `Appendix B` `40` to `47`) via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`OK_NO_REPAIR`, 47 pages, 84 tables, 12 inline shapes, 1,045 `OMath` objects, zero duplicate content types, zero em/en dashes, zero `\underbrace` glyphs in `Appendix B`, zero name leaks). Updated the gitignored root `A2 Lagrangian and Hamiltonian Demo Handout.pdf` (`6` pages, `165` native `OMath`, `470,427 B`, MD5 `9142AA44E457B4EEBEAB3944494B816F`), both A2 READMEs, and the clean root submission zip (`14` files, `5,970,377 B`, MD5 `C24A94220573B3F4C3969FE49048FBD9`). Word PDF re-export of `Report/*.pdf` is pending by the student.

### ISS-120 - Assignment 1: passive cable velocity NaN and parabolic first-wave peak tracking

- **Source:** Class revision note (2026-12-07) and PRD R-A1-1.
- **Analysis:** `SimulateCable` in `Assignment 1_HH Model/Program/HHModel.pas` previously computed conduction velocity only from upward `0 mV` crossings (`TCross`) between 25 % and 75 % of the axon length. On the default lecturer-scale passive cable (`a = 5 um`, `L = 2 mm`, `h = 0.4 mm`, `k = 0.01 ms`, APG drive `-10 uA/cm2`), nodes 1 to 5 peak at `-9.49` to `-51.90 mV` (never reaching `0 mV`), so `VelocityMs` returned `NaN`. On multi-wave active trains in the supernormal phase (`15` to `20 ms` interval), Wave 2 peaks higher than Wave 1 (`33.40` vs `33.03 mV`), so naive global `argmax` risks cross-wave aliasing.
- **Resolution:** I added `FirstPeakVm`, three-point parabolically interpolated `TPeak`, `PeakVelocityMs` (25 % to 75 %), and pure helper `SegmentPeakVelocityMs` (`v = 10 * dx / dt_peak` in m/s) to `HHModel.pas`. Each node locks its first wave once depolarization exceeds `PEAK_MIN_DEPOL = 0.05 mV` (above the `~0.007 mV` resting drift of `VL = -10.613 mV`) and drops below 50 % of its own peak. `PeakVm` (global maximum) is preserved untouched. Extended `TestHH.dpr`, updated `TestHH_output.txt` (zero diffs across all 51 prior lines, 4 new round-2 lines, verified bit-identical under both x87 and `-CfSSE2` Free Pascal 3.2.2 builds), and added four independent checks in `crosscheck.py` (0 failures).

### ISS-121 - Assignment 1: peak voltage envelope Vpeak(x) and local velocity readout on Tab 5

- **Source:** Class revision note (2026-12-07) and PRD R-A1-1.
- **Analysis:** Tab 5 plotted `Vm(t)` (`chtAPPTime`), instantaneous spatial snapshots `Vm(x)` (`chtAPPSpace`), and the space-time view (`pnlAPPView`), with no peak-amplitude curve (`mV` vs `x`). The memo `ReportCable` listed only `x`, `peak Vm`, and `t(Vm=0 mV)`.
- **Resolution:** I upgraded the main form to UI v4.5 with minimal `.dfm` edits. I added one design-time `TFastLineSeries` (`serPeakEnv`, Okabe-Ito vermillion `24277`, `Tag = 1`, total 49 series) to `chtAPPSpace` using only TeeChart properties already saved by Delphi 13, dashed in code (`psDash`) to draw `peak envelope Vpeak(x)` with legend check box, zoom, pan, and cursor readout. I expanded `ReportCable` in `Unit1.pas` to print both `Velocity (0 mV crossing)` and `Velocity (dx/dt_peak)`, first-wave amplitude retention (`%` of `x = 0`), and columns `x(mm)`, `peakVm(mV)`, `amp(mV)`, `t_peak(ms)`, `v_seg(m/s)`, and `t0(ms)`. Verified `Unit1.dfm` and `FigureViewer.dfm` with `checkdfm2.py` (`174/174` and `99/99` objects, depth `0`, pure ASCII, zero case-insensitive duplicate identifiers). Local Delphi build (`Shift+F9`) and Tab 5 screenshot retake are pending.

### ISS-122 - Assignment 1: flush-right OMML equation tables, exam-style derivations, and v4.5 code listings

- **Source:** Lecturer revision note (2026-12-06) and PRD R-G5.
- **Analysis:** All 40 existing display equations (`1.1` to `1.16`, `2.1` to `2.22`, `2.21a`, `2.21b`) in the Word master report sat inside body paragraphs with equation labels embedded inside `m:oMath` via em-quad spaces rather than borderless three-column flush-right tables. Section 2.2.3 compacted several algebraic transitions (Ohm and KCL elimination, odd Taylor cancellation, ghost nodes, Euler half-angle identity, Crank-Nicolson von Neumann step) and omitted a steady-state passive attenuation derivation. Editing `HHModel.pas` and `Unit1.pas` for UI v4.5 also shifted line numbers in the code listings.
- **Resolution:** I wrote `Report/source/revisions/round2/patch_a1_r2.py` (with `new_eqs.md` compiled by Pandoc 3.14 and schema-ordered via `schemafix.py`) to patch the master copy in place from backup `9C068C5B6101315EA0B1C68400C9F80E`. All 40 original equations (preserving trailing symbols `i`, `v`, `i`, and `0` on Eqs. `1.14`, `2.1`, `2.5`, and `2.21b`) and 24 newly added equations now sit inside 64 borderless three-column OMML tables (964, 7098, and 964 twips, zero loose `m:oMathPara`). Added unnumbered intermediate steps across Section 2.2.3, Step 9 deriving `lambda`, finite sealed-end `cosh` profile, and asymptotic impulse speed `v_inf = 2*lambda/tau_m` (Eqs. `2.21c` to `2.21e`), plus Eqs. `(2.23)` to `(2.25)` in Section 2.2.4. Wide intermediate equations were split across lines after visual preview inspection caught right-edge clipping on `EQ_2_21e_step`. Remapped all unchanged `HHModel.pas` and `Unit1.pas` listing lines and regenerated full syntax-highlighted listings for `DefaultCableParams`, `SegmentPeakVelocityMs`, `SimulateCable`, `PlotCable`, and `ReportCable` (1,466 numbered lines verified with 0 mismatches).

### ISS-123 - Assignment 1: round-2 propagation trial suite, "Reason?" analysis, Revision Log, and blank cover box

- **Source:** Class revision note (2026-12-07) and PRD R-A1-1, R-G1, R-G4, R-G6.
- **Analysis:** Section 2.3.5 contained only a five-row parameter table (`Table 2.5`), did not explain why amplitude attenuates only on passive or subthreshold cables or why `v_seg = dx / dt_peak` accelerates near the far end (`1.25` to `3.60 m/s`), and listed `2.91, 17.84, 32.49, 47.12 ms` without distinguishing `0 mV` crossing times from peak times (`3.14, 18.07, 32.72, 47.36 ms`). The report also lacked a `REVISION LOG` page and the top-right cover attendance box.
- **Resolution:** I wrote headless FPC runner `trial_a1.dpr` (linked directly to `HHModel.pas`, writing nine CSVs under gitignored `Report/source/data/`) and `figs_r2.py` (generating 300-DPI Okabe-Ito figures `fig2_11_r2_atten_vel.png` to `fig2_14_r2_bc_schemes.png`). Added Section 2.3.6 (`Tables 2.6` to `2.11`, `Figures 2.11` to `2.14`) covering canonical profiles (`passive 2 mm` FTCS and CN vs `passive 6 mm` vs `active 2 mm` vs `60 mm` squid active, passive, and subthreshold, also clarifying `dx/|dV|` in `mm/mV` vs `v = dx/dt_peak` in `m/s`), stimulus amplitude and 3-pulse frequency sweeps (2:1 block at 5 to 8 ms, slowing to `9.78 m/s`, supernormal `12.23 m/s` at 20 ms) plus APG waves 1 to 4, radius and `Ri` sweeps (`v / sqrt(a) = 0.7895 m/(s*um^0.5)` exact to 4 digits, `v * sqrt(Ri)` within 1.2 %), temperature sweep (`6.3` to `28.0 deg C`, active heat-block overshoot collapse and passive AC capacitive attenuation `17.14 %` to `6.48 %`), and FTCS vs Crank-Nicolson stability (`ISS-012`) plus cable-length sweep `L = 1.2` to `6.0 mm` proving the `3.49` to `3.78 m/s` velocity jump always follows the sealed end (`ISS-013`). Expanded Section 2.4, kept Chapter III at 3 paragraphs, appended the `REVISION LOG` page after References, and inserted the blank top-right first-page header attendance box via `add_attendance_box.py --blank`. Verified all XML/rels valid, zero duplicate `[Content_Types].xml` entries, zero em/en dashes, LibreOffice preview pages visually inspected, and Microsoft Word 16.0 COM `OpenNoRepairDialog` passed cleanly (68 pages, 66 tables, 20 inline shapes, 548 `OMath` objects, `3,137,092 B`, MD5 `5F181C5614315E6E317A863B3EE8F89B`). Word PDF re-export is pending.

### ISS-170 - Final Project: passive swing oscillation visibility, body-stop restitution, and Codman preset

- **Source:** Live program test (2026-12-07) and revision round 2 item 1.
- **Analysis:** Released from 30 deg, the frontal arm reached 0 deg at 0.428 s and stayed motionless because the literature impedance targets (k_fro = 30.0 N m/rad from 3.4 deg peak-to-peak PRBS servo perturbations, zeta = 0.76) yield only 2.54 % linear free overshoot (-0.75 deg nonlinear), and the inelastic body stop (e = 0) removed inward velocity completely. Even a pure gravity rod drops from 30 to 0 deg in 0.339 s, and lowering zeta alone while keeping e = 0 only hits 0 deg earlier (0.192 s) with zero rebound.
- **Resolution:** I preserved the untouched literature identification targets as the default (zeta = 0.76, theta0 = 0, e = 0). I extended `TPassiveParams` with Newtonian `Restitution` (`e` in `[0, 0.95]` in UI, Eq. 1.8a in `ApplyBodyStop`), added `DampingForZeta` (Eq. 1.9a) in `ShoulderModel.pas`, and added three preset buttons on Tab 1 of `Unit1.dfm` and `Unit1.pas`, namely `Low damp. demo` (zeta = 0.15, current k, e = 0.50, yielding 4 rebounds >= 0.2 deg with first peak 9.26 deg and settling 1.149 s), `Codman pendulum` (k = 2.0 N m/rad, zeta = 0.15, C = 0.8237 N m s/rad, e = 0.50, slower relaxed-arm demo with settling 4.535 s sagittal and 1.991 s frontal), and `Lit. default` (zeta = 0.76, literature k, e = 0). Verified in `TestShoulder.dpr` (`C14`), `crosscheck.py`, and report Section 2.3.9 (`Tables 2.10` and `2.11`, `Figure 2.16`).

### ISS-171 - Final Project: active start angle and per-plane release controls

- **Source:** Live program test (2026-12-07) and revision round 2 item 2.
- **Analysis:** Active PID tracking always started at 0 deg, matching both references at t = 0 (`r_sag(0) = r_fro(0) = 0`), so the closed-loop pull-in transient and gain-dependent overshoot were never visible. In addition, passive release shared a single edit box across both planes.
- **Resolution:** I added an optional `AStartDeg: Double = 0.0` parameter to `TTrackStepper.Create` and `SimulateTracking` (clamped at `StopDeg` when negative in the frontal plane, zero derivative kick at t = 0 so `tau(0) = (Kp + Ki * h) * e(0)`) so batch and real-time trajectories stay identical (`C12` and `C14` exact diff `0`). I split the UI inputs into per-plane `edtStartSag` (-60 to 180 deg), `edtStartFro` (0 to 180 deg), `edtRelSag` (-60 to 180 deg), and `edtRelFro` (0 to 180 deg) with `ReadRelease` and `ReadStartAngle`. Documented in report Section 2.3.10 (`Table 2.12`, `Figure 2.17`).

### ISS-172 - Final Project: AAOS normative shoulder ROM limits and CheckRun static torque bug

- **Source:** Live program test (2026-12-07) and revision round 2 item 3.
- **Analysis:** The program previously accepted ad-hoc release angles from -170 to 170 deg with an inaccurate warning claiming the model degraded above 90 deg. Inspection of `CheckRun` also uncovered a bug that clamped the linear spring term `k * theta` at 90 deg when checking static holding torque, underestimating frontal 180 deg torque as 59.12 N m instead of the exact 94.25 N m (a 35.13 N m shortfall against the simulated 96.35 N m peak).
- **Resolution:** I verified normative shoulder ROM against AAOS (1965, added as Reference [14]) and added `PlaneROMDeg` in `ShoulderModel.pas` returning -60 to 180 deg (sagittal extension to flexion) and 0 to 180 deg (frontal abduction). Hard limits apply to release and active start angles, reference amplitudes check `abs(A_sag) <= 180` (warning when `r < -60 deg`) and `0 < A_fro <= 90` (`2A <= 180 deg`), and the > 90 deg warning now states accurately that gravity passes the horizontal peak while the nonlinear pendulum remains valid (only small-angle linearisation breaks down and anatomical scapula rotation is omitted). I removed the erroneous 90 deg clamp on `k * theta` in `CheckRun`. Documented in report Section 2.3.11 (`Tables 2.13` and `2.14`, `Figure 2.18`).

### ISS-173 - Final Project: live parameter editing during real-time active and passive runs

- **Source:** Live program test (2026-12-07) and revision round 2 item 4.
- **Analysis:** Changing passive coefficients, reference amplitude or frequency, or PID gains previously required stopping and restarting the run. Naive frequency updates via `2 * pi * f_new * t` cause an abrupt phase jump and derivative torque spike, and amplitude steps fire a large backward-difference derivative kick `Kd * delta_r / h`.
- **Resolution:** I added `ReferenceDegAtPhase`, `TTrackStepper.UpdatePassive`, `TTrackStepper.UpdateReference`, and `TTrackStepper.UpdateGains` in `ShoulderModel.pas`. Frequency edits anchor accumulated phase modulo `2 * pi` (Eq. 1.13a, preventing an 8.79 deg sagittal jump in the 16 s trial), and amplitude steps set `FResetDeriv` for one sample (suppressing a 1060.66 N m derivative impulse spike). In `Unit1.pas` and `Unit1.dfm`, I added `ApplyLiveParams`, `btnLiveApply`, `Enter` (`LiveParamKeyDown`) and `OnExit` (`LiveParamExit`) triggers, preset live hooks, and non-modal `ReadNumberSilent` validation that ignores invalid inputs and writes timestamped `[t = x.xxx s]` `INFO` or `WARNING` entries without stopping the run. During live adaptation (`FLiveAdapt = True`), `SetGainEditsLocked` locks the six PID gain boxes read-only (tinted background), displays the live adapted gains, and restores pre-run baseline gains on Stop. Documented in report Section 2.3.12 (`Table 2.15`, `Figure 2.19`).

### ISS-174 - Final Project: closed elliptic-cylinder 3D trunk geometry

- **Source:** Class revision note (2026-12-07) and revision round 2 item 5.
- **Analysis:** `ArmView.DrawBody` previously drew the chest, abdomen, and pelvis as rectangular boxes (`DrawBox`), whereas class revision notes requested cylindrical trunk geometry while keeping the 1.3 cm resting abduction gap and See-through body mode.
- **Resolution:** I added `TArmView.DrawEllipticCylinder` in `ArmView.pas` and replaced the rectangular trunk in `DrawBody` with closed elliptic cylinders for chest (`Rx = 15.0`, `Rz = 9.0`, `H = 36.0 cm`), abdomen (`13.0 x 8.0 x 26.0 cm`), pelvis (`15.0 x 8.5 x 12.0 cm`), and a circular neck (`R = 4.8`, `H = 7.0 cm`), keeping the scaled ellipsoid head, resting right arm, and exact `21.0 - 15.0 - 4.7 = 1.3 cm` gap at 0 deg abduction. Each cylinder applies `glRotatef(90, 1, 0, 0)` (determinant +1) with `GLU_OUTSIDE` on the side wall and bottom cap (normal `-y`) and `GLU_INSIDE` on the top cap (normal `+y`) to preserve counter-clockwise winding for `GL_CULL_FACE` in See-through mode. Documented in report Section 2.2.5.

### ISS-175 - Final Project: independent sagittal and frontal reference frequencies

- **Source:** Class revision note (2026-12-07) and revision round 2 item 6.
- **Analysis:** Both planes previously shared a single `edtFreq` edit box, restricting transversal phase plots (`theta_sag` against `theta_fro`) to 1:1 ellipses.
- **Resolution:** I split `edtFreq` into independent `edtFreqSag` and `edtFreqFro` controls (both default `0.25 Hz`), updated Eq. `(1.13)`, `UpdatePeakSpeed`, `btnUseAdaptedClick` (updating only the adapted plane frequency), and `lblViewHelp`. Added 8 s and 20 s trials in report Section 2.3.13 (`Table 2.16`, `Figure 2.20`) with `f_sag = 0.25 Hz` fixed and `f_fro` from `0.10` to `1.00 Hz`, confirming complete decoupling (`RMSE_sag` strictly invariant at `0.4005 deg` over 8 s and `0.3986 deg` over 20 s) and closed Lissajous figures (5:2 knot, 1:1 ellipse, 1:2 parabolic branch, 1:4 four-lobe curve).

### ISS-176 - Final Project: malformed DFM ShowHint lines, 2 px button overlap, and strict DFM validator

- **Source:** Delphi 13 CE IDE form load error screenshot (2026-12-07).
- **Analysis:** Opening `Project1.dproj` failed with `Error reading edtRelFro.ShowHint: Invalid property value.` because two edits in `Unit1.dfm` (`edtRelFro` and `btnPasLitDef`) dropped `True` and the `Hint =` key, assigning the hint string directly to boolean `ShowHint`. Existing `checkdfm2.py` checked only nesting depth and field-name parity, not property value types or control overlap.
- **Resolution:** I restored `ShowHint = True` and `Hint =` on both controls and wrote a reusable validator (`.agents/handover/tools/checkdfm_strict.py`, checking 4,509+ property value types, unique `TabOrder`, identifier legality, and bounding-box collisions) plus a Free Pascal RTL `Classes.ObjectTextToBinary` round-trip check (`DfmCheck.dpr`). The strict validator also caught a 2 px vertical overlap between `btnLiveApply` (`Top = 105`) and `cbShowPlanes`/`cbShowLabels` (`Bottom = 107`), resolved by placing `btnLiveApply` at `Top = 108, Height = 23` inside `pnlLiveCtrl` (`Height = 216`). Confirmed clean load, build (`Shift+F9`), and live execution in Delphi 13 CE (`285/285` objects, `0` strict issues, RTL round-trip `191222 -> 86057 -> 191089 B`). Documented in report Section 2.2.6. Also patched the master report DOCX in place via `rev3_patch.py` (`69` pages, `11 pt` data tables matching `12 pt` existing tables, blank cover attendance box, and `REVISION` page after References). Word PDF re-export after screenshot retakes is pending.

### ISS-177 - Final Project: authentic Delphi 13 CE screenshot addendum (Section R.1) and Round-2 Demo Handout PDF

- **Source:** Student follow-up request (2026-12-08) after building `Final Project/Program/Win32/Debug/Project1.exe` in RAD Studio Delphi 13 CE.
- **Analysis:** Fabricating mock GUI images would risk visual mismatch against the live program during demonstration. Because the real compiled `Project1.exe` (`2026-12-08 16:13:54`, newer than all `.pas` and `.dfm` edits) was available locally, authentic screenshots could be captured directly from the running Delphi application without stealing foreground focus via Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`), which captures both VCL TeeChart plots and live hardware-accelerated OpenGL 1.1 rendering. Appending them after `Table R.1` preserves the original pre-round-2 figures in Chapters I and II for step-by-step revision traceability.
- **Resolution:** I captured 11 authentic live screenshots from `Win32/Debug/Project1.exe` into `Final Project/Report/source/fig/fig2_r2_gui_*.png` (covering the main window active run, side-by-side solid vs see-through closed elliptic-cylinder 3D trunk with `1.3 cm` gap, `Equations (F1)` sheet, Tab 1 identification and passive presets, live passive `Low damp. demo` rebound, live passive `Codman pendulum`, Tab 2 non-zero start angles `-30` and `+45 deg`, Tab 3 speed sweep and `1 Hz` adaptation, live `1 Hz` adaptation with six locked read-only tinted PID boxes and timestamped live-edit log, Tab 4 `1:4` four-lobe Lissajous curve, and Case 1 `BW = 60 kg, BH = 170 cm` after dismissing the two once-only `C, k` mismatch dialogs). I visually verified all 11 PNGs, then patched the user-saved master DOCX (`2426B019...`, backed up to `Claude outputs/fp_r2_round2b_backup/`) in place via `Report/source/revisions/rev3b_append_screenshots.py`, keeping all 387 pre-`REVISION` body nodes byte-for-byte identical, adding the `ISS-177` row to `Table R.1`, and appending `Section R.1` (`Table R.2` at `11 pt` plus `Figures R.1` to `R.11`, 2 per page). Validated cleanly with Microsoft Word 16.0 COM `OpenNoRepairDialog` (`0` repair warnings, `76` pages, `73` tables, `40` inline shapes, `810` `OMath` objects, `0` XML errors, `0` em/en dashes, `8,694,892 B`, MD5 `839DDC41279214F1EE7E940AF890BC86`) and exported the matching 76-page report PDF (`9,326,305 B`, MD5 `E2497059A02A635130B1043872AE8EC9`). I also generated the updated 6-page local `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` at the repository root (gitignored by `/*Demo Handout.pdf`, old copy backed up) with exact Round-2 line numbers, equations, demo script, questions and answers, and `Section R.1` index.

### ISS-124 - Assignment 1: authentic Delphi 13 CE screenshot replacement, Section R.1, and Round-2 Demo Handout PDF

- **Source:** Final round-2 polish request (2026-12-09) after rebuilding `Assignment 1_HH Model/Program/Win32/Debug/Project1.exe` in RAD Studio Delphi 13 CE (`UI v4.5`, built `2026-12-09 00:18:35`, `21,390,665 B`, newer than all `.pas` and `.dfm` files).
- **Analysis:** Before the Delphi rebuild, Section 2.3.6 embedded four Python matplotlib plots (`fig2_11_r2_atten_vel.png` to `fig2_14_r2_bc_schemes.png`) and Section 2.3.5 kept two older v4.3 Tab 5 captures (`Figures 2.7` and `2.10`) without the `serPeakEnv` envelope or expanded six-column `memAPP` table. Because the master report was already 70 pages, appending all 12 new captures as extra pages would bloat the document unnecessarily. Replacing the four Python plots and two older Tab 5 captures directly in place keeps the report compact while reserving `Section R.1` for the cross-reference table and the two genuinely new interface elements (`Reference figures` purple toolbar button and `TFigureViewerForm` window). During capture I also confirmed that on fresh `Project1.exe` instances before running a simulation, TeeChart Standard retains design-time legend strings (`x = 0.00` to `2.00 mm` and `t = 8.60` to `51.40 ms`) beneath `chtAPPTime` and `chtAPPSpace` across non-default `L` or `TEnd` runs even though `PlotCable` updates `Series.Title`. Every plotted trace, axis limit, viridis heat map, and `memAPP` readout matches the active trial parameters. I documented that cosmetic TeeChart behaviour explicitly in `Section R.1` instead of altering any screenshot.
- **Resolution:** I captured 12 authentic non-focus-stealing GUI screenshots (`1920x1040` main window cropped to `1906x1033`, `1466x913` `TFigureViewerForm` with `Fit to window` checked) directly from `Win32/Debug/Project1.exe` using Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`, per-monitor DPI-aware, `PostMessageW`, clean `WM_CLOSE` exit with `code = 0` on every instance, `0` processes left running) into `Assignment 1_HH Model/Report/source/fig/fig2_r2_gui_*.png`. I visually inspected every PNG and retook affected shots so `figviewer` displays the full slide R11 cable equation, `tab5_lecturer` displays all six `memAPP` rows including `v_seg = 3.605 m/s`, and `ftcs_refused` shows a clean unpopulated background behind the live stability-guard error dialog. Using `Report/source/revisions/round2/rev2b_patch_gui_screenshots.py`, I patched the manually saved master DOCX (`MD5 5A4A9CECC1B2C2E30484AABE9C4C3441`, backed up to `Claude outputs/a1_r2b_backup/`) in place, verifying `285` untouched pre-`REVISION` blocks byte-for-byte identical (updating only three stale subpanel `(c)`/`(d)` prose references), purging the six replaced `word/media/image*.png` payloads, keeping the `REVISION` heading, appending the `ISS-124` row to `Table R.1`, and adding `Section R.1` (`Table R.2` in explicit `11 pt` Times New Roman on one page with unbroken filenames, plus framed `Figures R.1` and `R.2` on page 74). Validated and exported via Microsoft Word 16.0 COM `OpenNoRepairDialog` with zero repair warnings and zero leaked `WINWORD.EXE` processes (`3,467,341 B`, DOCX MD5 `DD7B004514B0955794DED99D8542C282`, PDF `74` pages, `67` tables, `26` inline shapes, `546` `OMath` objects, `4,194,295 B`, MD5 `52057AC12AAA79F58BD8937E27D1612A`, `0` duplicate `[Content_Types].xml`, `0` em/en dashes, unique `wp:docPr` IDs). I also rebuilt the gitignored local root `A1 HH Model Demo Handout.pdf` (`5` balanced pages, `229,942 B`, MD5 `BF61CBBF3590EC1A2765C226B1A136AD`, `37` live-verified `.pas` routine line numbers, `0` literal backticks, `0` em/en dashes, old v4.3 copy backed up) and visually checked all modified report pages and all five handout pages with `pdftoppm`.

### ISS-146 - Assignment 3: authentic Delphi 13 CE screenshot replacement, Section R.1, and Round-2 Demo Handout PDF

- **Source:** Final round-2 addendum request (2026-12-09) verified against compiled `Assignment 3_Preliminary/Program/Win32/Debug/Project1.exe` (`2026-12-02 20:24:48`, `18,119,667 B`, strictly newer than all `.pas` and `.dfm` files).
- **Analysis:** After the earlier round-2 patch (`ISS-140` to `ISS-145`) and my manual Word pass (`52` pages, saved `2026-12-08 15:32:15`), Section 2.3 still showed eight Python-plotted time-domain figures (`Figures 2.10` to `2.13` and `2.15` to `2.18`). Appending a second duplicate gallery would inflate the already long report, so I replaced all eight Python time-domain figures directly in place with authentic live Delphi 13 CE captures while keeping `Figure 2.14` analytical because `Unit1.dfm` plots time-domain responses only. During capture I also discovered a subtle 32-bit x87 precision effect at `Unit1.pas` lines 288 and 688: untyped `const C_MAX_DT = 0.05` is compiled as 80-bit `Extended` while `ASettings.Dt` is 64-bit `Double`, so `Double(0.05)` exceeds `Extended(0.05)` and triggers an input-validation error dialog in `Project1.exe`. Because the Delphi code remains unmodified in round 2, I captured the coarse-step demonstration at `h = 0.0499 s` (`N = 2`, `OS = 130.50 %`, `ts = 8.88 s`, matching the `h = 0.05 s` FPC driver trial `131.04 %`, `9.30 s`) and recorded this behaviour transparently in the caption and Demo Handout. I also verified that `Unit1.pas` computes ZN gains from four-decimal displayed `TEdit` fields (`R`, `L`, `Ku`, `Pu`), explaining fourth-decimal UI readouts such as `Kp = 2.5283` versus `2.5281` and `Ki = 11.4465` versus `11.4476`.
- **Resolution:** I backed up the manually saved master DOCX (`5,238,601 B`, MD5 `0E423965FB4F2756DD3928BFD0544B10`), prior 52-page PDF (`5,003,361 B`, MD5 `2A748693B9088E7501451D4D2606AD42`), and old root Demo Handout PDF (`147,138 B`, MD5 `A6BC96759E1F08CB39E50885363C7B1C`) to `Claude outputs/a3_r2b_backup/`. I captured 24 authentic non-focus-stealing GUI screenshots (`1920x1040`, cropped 7 px outer Win11 drop shadow to `1906x1033`) directly from live `Project1.exe` using Win32 `PrintWindow` (`PW_RENDERFULLCONTENT = 2`, per-monitor DPI-aware, `PostMessageW`, clean `WM_CLOSE` exit `rc = 0`, `0` remaining processes), visually inspected every image, retook the coarse-step panel (`h = 0.0499 s`) and Plant 1 `theta = 0.20 s` Method 2 PI panel (`Kp = 1.1508`, `Ki = 0.4044`, `Kd = 0.0000`, `OS = 34.82 %`), and aligned all subpanel label bars with exact four-decimal GUI `TEdit` values. Using `Report/source/revisions/round2/patch_a3_r2b_screenshots.py`, I patched the master DOCX in place (`7,557,078 B`, MD5 `E786F188E8BE1DE2E9B6DDC98D4AE8BF`), replacing `Figures 2.10` to `2.13` and `2.15` to `2.18` with eight stacked captures (`fig2_10_gui.png` to `fig2_18_gui.png`, 22 panels), updating `Figure 2.14`'s analytical note, verifying Cover, Section 2.1, Chapter III, and References text digests bit-identical, keeping the exact `REVISION` heading, appending the `ISS-146` row to `Table R.1` inheriting the table's default paragraph style (matching `ISS-141` to `ISS-145`), and adding `Section R.1` with explicit `11 pt` Times New Roman `Table R.2` on page 59 and paired framed captures `Figure R.1` (`fig_r2_p1_manual_b_gui.png`, Plant 1 Manual B `OS = 0.00 %`) and `Figure R.2` (`fig_r2_p2_dt030_gui.png`, Plant 2 `h = 30 ms` non-monotonic `N = 3`, `OS = 82.83 %`) on page 60. All 15 XML and relationship parts validated with zero duplicate `[Content_Types].xml` entries, unique `wp:docPr` IDs, and zero em or en dashes. Microsoft Word 16.0 COM `OpenNoRepairDialog` opened without repair warnings and exported `Report/*.pdf` (`60` pages, `74` tables, `24` inline shapes, `750` `OMath` objects, `8,963,029 B`, MD5 `D55D8FBA4147F84B1B4CD0F3AE8B65E2`), inspected visually via `pdftoppm`. I also rebuilt the gitignored local root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`5` balanced pages, `440,623 B`, MD5 `139247EB176BD4C7FF8CC936E28AE42F`, `51` live-verified `.pas` routine line numbers, `0` literal backticks, `0` em or en dashes, all five pages visually inspected) and marked `ISS-145` fully `Resolved`.

### ISS-125 - Assignment 1: multi-dx inter-node delay, cumulative delay, and spatial-step sensitivity tab (UI v4.6)

- **Source:** Demonstration feedback (2026-12-09) requesting a spatial-step delay plot (`dt` vs `x`), extended to pair inter-node delay with cumulative arrival delay (`dt` vs `dx` from `(0, 0)`), local segment velocity (`v_seg = dx / dt`), and multi-`dx` sensitivity in one click.
- **Analysis:** In UI v4.5, Tab 5 printed `t_peak` and `v_seg` only in the `memAPP` text table for a single active spatial step `dx`. Plotting arbitrary non-divisor `dx` values would silently shift cable length `L` through `N = Round(L / dx) + 1`, and testing `dx = 0.10 mm` (`r = 0.706 > 0.5`) on the 2 mm cable or `dx = 0.50 mm` (`r = 1.345 > 0.5`) on the 60 mm cable violates FTCS stability (`ISS-012`). During initial v4.6 screenshot verification I also caught a TeeChart Standard regression where calling `Legend.Items.Clear` inside `FinishChart` or `UpdateAPPFrame` emptied the legend box on charts that had already painted once.
- **Resolution:** I backed up all 13 pre-round-2c files to `Claude outputs/a1_r2c_backup/`. In `Program/HHModel.pas` (`1,293` lines), I added `TCableDelayCurves`, `BuildCableDelayCurves` (line 823), and `ChooseCableDxSweepMm` (line 880, restricting sweeps to exact integer divisors of `L` that satisfy active-scheme stability: `0.20, 0.25, 0.40, 0.50, 1.00 mm` in FTCS plus `0.10 mm` in Crank-Nicolson on 2 mm, and `1.00, 1.50, 2.00, 3.00 mm` in FTCS plus `0.50 mm` in Crank-Nicolson on 60 mm). In `Program/Unit1.dfm` (`15,681` lines, validated with `checkdfm2.py` `208/208`, `checkdfm_strict.py` `209` nodes with zero new issues, and FPC RTL `ObjectTextToBinary` round-trip) and `Program/Unit1.pas` (`3,573` lines), I added checkbox `chkAutoDxSweep` (default checked) on Tab 5 and dedicated Tab 6 (`6. APP Delay / dx`, shifting `Model and Equations` to Tab 7, total 7 tabs, 17 TeeCharts, 67 series) containing three coupled six-series charts (`chtDelaySeg`, `chtDelayCum`, `chtDelayVel`), `memDelaySummary`, and CSV export, all populated automatically from a single click of Tab 5 `Run APP simulation`. I removed `Legend.Items.Clear` from `FinishChart` and `UpdateAPPFrame`, synced `Legend.Visible` with `ShowInLegend`, and broadened `ChartGetLegendText` so dynamic series titles render cleanly on first paint (noting that TeeChart Standard still caches the initial legend item count if curve count changes within one process). I extended `TestHH.dpr`, regenerated the `70`-line CRLF `TestHH_output.txt` (`55/55` prior lines unchanged, FPC 3.2.2 `-O2` x87 and `-CfSSE2` bit-identical `MD5 A8D04DA055D46E32522AF2015614B295`), and passed `crosscheck.py` (`39/39 PASS`). After rebuilding `Win32/Debug/Project1.exe` (`21,430,314 B`, `2026-12-09 22:17:13`) in Delphi 13 CE, I captured four authentic `1906x1033` screenshots (`fig2_r2c_gui_tab5_v46_lec.png`, `fig2_r2c_gui_tab6_lec_ftcs.png`, `fig2_r2c_gui_tab6_lec_cn.png`, `fig2_r2c_gui_tab6_squid_cn.png`, zero processes remaining), patched the master DOCX in place via `Report/source/revisions/round2/rev2c_patch_delay_dx.py` (`4,045,378 B`, MD5 `DDE698B10B207A449EF5CB6F4FD2AF91`, `1,491` code lines verified with zero mismatches, `303` untouched pre-`REVISION` blocks and `8` `Section R.1` elements byte-for-byte identical, `ISS-125` row in `Table R.1`, and `Section R.2` with `11 pt` `Tables R.3` and `R.4` plus framed `Figures R.3` to `R.6`), exported `Report/*.pdf` via Word 16.0 COM `OpenNoRepairDialog` (`79` pages, `69` tables, `30` inline shapes, `546` `OMath` objects, `4,995,456 B`, MD5 `4B3203AFA7FC753D006DF5EE43B0911A`, zero repair warnings, `WINWORD_NEW_LEAKED=0`), and rebuilt the local gitignored root `A1 HH Model Demo Handout.pdf` (`5` balanced pages, `12` tables, `236,660 B`, MD5 `0462196E63A14F4AAB96E02D6ECD2583`, `45` live-verified `.pas` line numbers, zero backticks, zero em or en dashes). Visually inspected cover page 1, regenerated listing pages 38 to 41, `REVISION`, `Section R.1`, all `Section R.2` pages 76 to 79, and all five handout pages via `pdftoppm`.

### ISS-178 - Final Project: centered symmetric frontal mode, calibrated 3D trunk clearance (StopDeg = -4.5 deg), and phase-plot centering

- **Source:** Demonstration feedback (2026-12-09) requesting a centered transversal Lissajous plot with origin `(0, 0)` at the centre of the axes and symmetric frontal excursion bounded just before trunk contact instead of only the shifted `1 - cos` `[0, 20] deg` offset.
- **Analysis:** In the `ISS-116` baseline, `r_fro(t) = A_fro * (1 - cos(2*pi*f_fro*t))` shifted the frontal mean to `+10 deg`, placing the transversal loop away from the origin. Analytical 3D collision checks against `ArmView.DrawArm` and `DrawBody` also revealed that with the original geometry, the medial protrusion of the elbow axis pin (`x_L = -5.3 cm`) penetrated the chest (`Rx = 15.0 cm`) at `-1.37 deg` and the curled fingers (`-10 deg`/phalanx) hit the pelvis (`Rx = 15.0 cm`) well before `-4.5 deg`. Furthermore, `serPhaseReal` used a subsampled `TPointSeries` (`LI mod 4 = 0`), leaving dotted gaps on higher-frequency Lissajous curves.
- **Resolution:** I backed up all 16 pre-round-2c files to `Claude outputs/fp_r2c_backup/`. In `Program/ArmView.pas` (`1,041` lines, MD5 `85C4BF1A7933AF0EABBF2B5063B57555`), I trimmed the medial elbow pin end from `x_L = -5.3` to `-3.5 cm` (keeping `+5.3 cm` lateral), reduced resting finger curl from `-10` to `-3 deg`/phalanx, set `C_SHOULDER_X = 21.2 cm`, and set pelvis lateral semi-axis `Rx = 14.2 cm` (keeping chest `Rx = 15.0 cm`). Analytical clearance verification across every arm segment confirmed `+0.821 cm` resting clearance at `0 deg`, `+0.332 cm` solid-arm clearance (`+0.119 cm` for the `1.06x` target arm) at `-4.0 deg`, and exact first trunk contact by the middle finger at `-4.512 deg`, calibrating `StopDeg = -4.5 deg`. In `Program/ShoulderModel.pas` (`1,275` lines, MD5 `6B6F2BF9B6FBFE98085E8DC0855CCD79`), I added `TReference.PhaseDeg`, `CenteredFrontalReference` (`r_fro(t) = A_fro * sin(2*pi*f_fro*t + phi_fro)`), and `FrontalStopDeg` (`-4.5 deg` centered, `0.0 deg` shifted `1 - cos`), updated `PlaneROMDeg` to support `StopDeg..180 deg`, and updated `TTrackStepper.UpdateReference` to set `FResetDeriv := True` when `PhaseDeg` changes live. In `Program/Unit1.dfm` (`5,385` lines, MD5 `A9A2805B40C28698EE2828FFCBB65600`, validated by `checkdfm2.py`, `checkdfm_strict.py`, and FPC RTL `ObjectTextToBinary` round-trip with zero issues) and `Program/Unit1.pas` (`4,123` lines, MD5 `CCE50D8E244D416B7BEE4F01D845E456`), I added frontal mode selector `rgFroRefMode` (default `Centered sym. (-A..+A, stop -4.5 deg)` with `A_fro = 4 deg`, `Phase front. = 90 deg`, plus backward-compatible `Shifted 1-cos (0..2A, ISS-116)` with `A_fro = 10 deg`, `StopDeg = 0 deg`), `SyncFrontalStartAngle` (auto-syncing `edtStartFro` to `r_fro(0)` while keeping manual override), full-resolution `TLineSeries` for `serPhaseReal`, and `ApplyCenteredPhaseAxes` plus thin `x = 0` and `y = 0` crosshairs in `ChartAfterDraw`. Extended `TestShoulder.dpr` with `CaseC15` (`15` cases, `151` CRLF lines, `84` `[PASS]`, `0` failures, all `132` prior `C1..C14` lines bit-exact, MD5 `6A7CCEC74F03A68B7C9338945621B71C`) and `crosscheck.py` (`25/25 PASS`, `0` failures). Rebuilt and verified cleanly in RAD Studio Delphi 13 Florence CE.

### ISS-179 - Final Project: expanded centered Lissajous trials, authentic Delphi 13 CE captures, Section R.2 report addendum, and Round-2c Demo Handout PDF

- **Source:** Demonstration feedback (2026-12-09) requesting a broader matrix of centered Lissajous frequency ratios, a four-frequency sagittal sweep (`0.25, 0.50, 0.75, 1.00 Hz` at fixed `f_fro = 0.25 Hz`), explicit symmetric versus shifted `1 - cos` comparison, explanatory prose on the `REVISION` pages, and authentic live Delphi 13 CE screenshots.
- **Analysis:** Expanding `Section R.2` directly after untouched `Section R.1` preserves full chronological traceability across Rounds 1, 2, and 2c. For rational frequency ratios `p:q` with `x = A_fro * sin(q*u + phi)` and `y = A_sag * sin(p*u)`, exact degeneracy into open Chebyshev curves occurs at `p*phi = 0 (mod pi)` when `p + q` is even (`1:1`, `3:1` at `0 deg`) or `p*phi = pi/2 (mod pi)` when `p + q` is odd (`2:1` at `45 deg`, `4:1` at `22.5 deg`, `3:2` at `90 deg`). Conversely, `3:2`, `5:4`, and `9:8` reach maximum closed-loop opening at `phi = 0 deg`. In addition, all 39 Section 2.2 Pascal code listings required line-number resynchronisation after the `ISS-178` edits.
- **Resolution:** I extended `Report/source/figdata.dpr` (`Revision3c`, 23 trials saved to gitignored `Report/source/data/r3c_lissajous_summary.csv`) and `Report/source/figs.py` to generate three 300-DPI figures (`fig2_r2c_lissajous_grid.png` 3x3 harmonic gallery `1:1` to `9:8`, `fig2_r2c_lissajous_sweep.png` 2x4 four-frequency sagittal sweep closed vs degenerate open, and `fig2_r2c_lissajous_modes.png` 2x3 centered symmetric vs shifted `1 - cos`). From the rebuilt `Program/Win32/Debug/Project1.exe` on the interactive desktop, I captured six authentic Delphi 13 CE screenshots (`fig2_r2c_gui_liss_1_1_90.png`, `fig2_r2c_gui_liss_2_1_90.png`, `fig2_r2c_gui_liss_2_1_45.png`, `fig2_r2c_gui_liss_3_2_0.png`, `fig2_r2c_gui_liss_4_1_90.png` at `1906x1033`, plus `fig2_r2c_gui_3d_neg4.png` at `1152x581` showing opaque and see-through OpenGL 1.1 close-ups frozen at `-4.0 deg` abduction confirming zero trunk penetration). Using `Report/source/revisions/rev3c_patch.py`, I patched the master DOCX (`11,577,806 B`, MD5 `CDBBB66278D5152D6B38395DEA909028`) in place from `Claude outputs/fp_r2c_backup/`, resynchronising all 39 Section 2.2 code listings to current `.pas` line numbers, leaving `Section R.1` untouched, adding `ISS-178` and `ISS-179` rows to `Table R.1` (`11 pt` TNR), and appending `Section R.2` (four explanatory paragraphs, 19-row `11 pt` `Table R.3` fitting cleanly on one page, and `Figures R.12` to `R.20`). Audited cleanly (`68` valid XML/ZIP parts, `50` unique `wp:docPr` IDs, `0` em/en dashes), validated and exported via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`0` repair warnings, `85` pages, `74` tables, `49` inline shapes, `810` `OMath` objects, PDF `11,728,048 B`, MD5 `D78BE43B6EFD9BDAC8E82500EC53B0CA`), and visually inspected pages `70` and `77` to `85` via `pdftoppm`. I also rebuilt the gitignored local root `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` (`5` balanced pages, `6` tables, `309,122 B`, MD5 `CE13342FFE91395E4C17EF306849BAD6`, `0` backticks, `0` em/en dashes, all 5 pages visually inspected).

### ISS-126 - Assignment 1: Kloter 2 passive-only propagation sweeps, 3D delta-x progressive playback, Both-mode AV fix, Section R.3, and 6-page Demo Handout (UI v4.8)

- **Source:** Kloter 2 demonstration revision feedback (2026-12-10) covering propagation speed influence on discrete cable nodes, 3D `delta x` representation, replacing the term delay with propagation across Tab 6, simplifying the velocity chart title, providing passive-only curves extending to `50 mm` with `t(x)` and `dt(x)` plots, and isolating new addendum figures to passive cables in `REVISION`.
- **Analysis:** First, calling `Both t(x) and dt(x) [active dx]` after plotting five sweep curves raised a TeeChart Standard `EAccessViolation` (read of address `0x00000040` in `DrawItemSymbol`) because `OnGetLegendText` left `Legend.Items.Custom = True` with five cached entries while active series dropped to two. Second, fixing `L = 2 mm` across a multi-`dx` sweep made cumulative propagation curves overlap tightly, whereas fixing five segments (`a = 50 um`, `dx = 0.40, 0.60, 0.80, 1.00 mm`, `L = 2, 3, 4, 5 mm`, `lambda = 3.229 mm`) visibly fans the curves out while demonstrating sealed-end weakening as `L` exceeds `lambda`. Third, a `50 mm` passive cable cannot use `a = 5 um` (`lambda = 1.021 mm`, attenuation `exp(-50/1.021) ~ 5e-22`), so extending passive probes cleanly to `0, 1, 10, 20, 30, 40, 50 mm` requires `a = 238 um` (`lambda = 7.045 mm`, 100 % passive RC, amplitude `105.264` down to `0.062 mV`, above the `0.05 mV` parabolic threshold). Fourth, the 3D waterfall and mesh on Tab 5 previously rendered the full time window statically rather than sweeping progressively during `Play` and omitted a boxed `Nodes (dx = ...)` legend.
- **Resolution:** I backed up all 14 pre-round-2d files to `Claude outputs/a1_r2d_backup/` (including the manually saved master DOCX `MD5 F8F628A0FE221C3BAAFA30D062FC18A5`). In `Program/HHModel.pas` (`1,322` lines, pure ASCII, MD5 `08C90420A3918951D29E978F1B8F23E9`), I extended `TCableDelayCurves` with `TPeakMs` and `FirstPeakVm` in `BuildCableDelayCurves` (line 825) and extended `ChooseCableDxSweepMm` (line 891) for `L = 5 mm` and `L = 50 mm`. In `Program/Unit1.pas` (`4,052` lines, MD5 `97256336918CEBE0ADD60594B5981D01`) and `Program/Unit1.dfm` (`1,050,066 B`, MD5 `DF3152942C8952DC37ED98092A2785B2`, validated by `checkdfm2.py` and FPC RTL `ObjectTextToBinary` round-trip), I renamed Tab 6 to `6. APP Propagation (dx)` and replaced all user-facing delay labels with propagation, simplified the velocity title to `Velocity vs position (x)`, cleared `AChart.Legend.Items.Clear` and `AChart.Legend.Items.Custom := False` in `FinishChart` (line 1211) and `ClearChart` (line 1262) to eliminate the TeeChart access violation, added `FixedNodeCableParams` (line 1074, startup default `5 nodes: dx=0.4..1.0 mm, a=50 um, L=2..5 mm`) alongside `Fixed L = 2 / 5 / 50 mm` passive presets (`cmbPassiveLen`) and `Cumulative dt(x)` / `Absolute t(x)` / `Both t(x) and dt(x)` Y-axis modes (`cmbPropYMode`) with `PlotPropagationCharts` (line 2529) and `RunAndPlotDelaySweep` (line 2716) reporting linear-regression `v_reg = 1/slope` and `Node Probe Points`, and upgraded Tab 5 `DrawSpaceTime`, `DrawWaterfall`, and `DrawMesh` (lines 3250, 3396, 3594) to default `3D waterfall` with progressive real-time `Play` sweep and boxed `Nodes (dx = 0.40 mm)` legend. Extended `TestHH.dpr` (`MD5 2494EFD987EE998EBDA6FFFBE3571A36`), regenerated the `82`-line CRLF `TestHH_output.txt` (`MD5 A511B7BF7FEBFF541AE0611556C21B26`, x87 and `-CfSSE2` bit-identical), and passed `crosscheck.py` (`46/46 PASS`, max `|dt_peak|` error `0.00066 ms`). After rebuilding `Win32/Debug/Project1.exe` (`21,542,952 B`, `2026-12-10 16:19:08`) in Delphi 13 CE, I ran a live stress test across `Play` and all preset and Y-axis transitions (`0` dialogs, `0` error log entries, `0` remaining processes) and captured four passive-only authentic `1906x1033` screenshots (`fig2_r2d_gui_tab5_3d_passive.png`, `fig2_r2d_gui_tab6_5nodes_v48.png`, `fig2_r2d_gui_tab6_50mm_cum.png`, `fig2_r2d_gui_tab6_50mm_both.png`). Using `Report/source/revisions/round2/rev2d_patch_kloter2.py`, I patched the master DOCX in place (`4,876,914 B`, MD5 `D96C85B63459B2ED326B52339F1B4F20`), remapping all nine Section 2.2 Pascal listings (`1,497` lines, `0` mismatches), verifying `303` untouched pre-`REVISION` blocks and `28` `Section R.1` plus `Section R.2` elements byte-for-byte identical, appending `ISS-126` to `Table R.1`, and adding passive-only `Section R.3` (`11 pt` `Tables R.5` and `R.6` fitting cleanly on page 83 plus framed `Figures R.7` to `R.10` on pages 84 to 85). Exported `Report/*.pdf` via Word 16.0 COM `OpenNoRepairDialog` (`85` pages, `5,911,632 B`, MD5 `930BF45EBCD78D471C0ED9955A35B19A`, `WINWORD_NEW_LEAKED=0`) and rebuilt the gitignored local root `A1 HH Model Demo Handout.pdf` (`6` balanced pages including Page 6 Kloter 2 targeted demo script, `265,425 B`, MD5 `8FB11F1E6322174A35DB469B2F20BBAE`, `53` live-verified `.pas` line numbers, zero backticks, zero stray asterisks, zero em or en dashes). Visually inspected cover page 1, `Table R.1`, all `Section R.3` pages, and all six handout pages via `pdftoppm`.

### ISS-147 - Assignment 3: Batch 2 demo revision addendum in REVISION (Section R.2, Table R.3, Figures R.3 and R.4) and 6-page Demo Handout

- **Source:** Batch 2 demonstration revision feedback (2026-12-10) requiring three explicit items to be documented and explained inside the `REVISION` pages only without modifying Chapters I through III: (1) optimal Ziegler-Nichols method selection for Plant 1 versus Plant 2 (noting when Plant 1 already works with ZN Method 1 versus when Plant 2 requires ZN Method 2 to find optimal `Ku` and `Pu`), (2) direct comparison of ZN Method 1 and ZN Method 2 results on rise time (`tr`), overshoot (`%OS`), and steady-state error (`ess`), and (3) reporting exactly one unique ultimate gain `Ku` per plant.
- **Analysis:** Evaluating both the delay-free (`theta = 0`) and nominal transport-delay (`theta = 0.1 s`) operating regimes against `ZNModel.pas` and live `Project1.exe` clarifies all three points cleanly. For Plant 1 at `theta = 0`, the open-loop step response already forms an S-shaped reaction curve (`R = 0.7115 1/s`, `L = 0.4559 s`, `T = 1.4061 s`), so ZN Method 1 PID (`Kp = 3.6994`, `Ki = 4.0573`, `Kd = 0.8433`, `tr = 0.575 s`, `OS = 61.11 %`, `ts = 18.52 s`, zero asymptotic `ess`) is the sole valid ZN method and ZN Method 2 is unnecessary because no finite continuous `Ku` exists (simulated `Ku = 1/h` is a ZOH artefact). At `theta = 0.1 s`, ZN Method 1 PID remains stable with slightly faster `tr` (`0.606 s`), but ZN Method 2 PID from the single physical `Ku = 5.0495` (`Pu = 2.5865 s`) strictly improves damping (`OS` drops from `63.9 %` to `51.1 %`, `ts` drops from `21.66 s` to `12.07 s`, peaks drop from `7` to `4`, and `PM` rises from `12.8` to `21.5 deg`). For Plant 2, `theta = 0` breaks ZN Method 1 (`y'(0+) = 2.0`, `L = 0`, `1/(RL)` diverges), and at `theta = 0.1 s` ZN Method 1 PID is over-aggressive (`OS = 74.4 %`, `|u|max = 9.03`, `GM = 3.0 dB`), so ZN Method 2 tuning from the single optimal `Ku = 8.1609` and paired `Pu = 0.3850 s` is clearly optimal (`OS` drops to `60.8 %`, `1` damped peak, `|u|max = 7.47`, `GM = 5.0 dB`, `ts = 1.01 s`, `ess = 0.0000`). Furthermore, Plant 1 ZN1 PI at `theta = 0` has dominant closed-loop pole real part `-0.0077` (barely Hurwitz-stable, `OS = 192.03 %`, unsettled at `30 s`), and both ZN1 and ZN2 PI go unstable at `theta = 0.1 s`.
- **Resolution:** I backed up the post-round-2b master DOCX (`MD5 E786F188E8BE1DE2E9B6DDC98D4AE8BF`), 60-page PDF (`MD5 D55D8FBA4147F84B1B4CD0F3AE8B65E2`), 5-page Demo Handout PDF (`MD5 139247EB176BD4C7FF8CC936E28AE42F`), and logs to `Claude outputs/a3_r2c_backup/`. From compiled `Program/Win32/Debug/Project1.exe` (`2026-12-10 00:11:22`, `18,119,667 B`, strictly newer than all sources), I captured two new authentic `1906x1033` screenshots (`fig_r2c_p1_th0_zn1_pid_gui.png` showing Plant 1 at `theta = 0` under ZN Method 1 PID and `fig_r2c_p2_zn2_single_ku_gui.png` showing Plant 2 at `theta = 0.1 s` with single optimal `Ku = 8.1609` and `Pu = 0.3850 s` driving ZN Method 2 PID, zero processes left running) and visually verified both PNGs. Using `Report/source/revisions/round2/patch_a3_r2c_kloter2.py`, I patched the master DOCX in place (`7,896,172 B`, MD5 `3C0EB7C5CE3431CFBBF18E0FD4DA12BC`), proving all `383` XML elements before `REVISION` 100 % byte-identical (`SHA-256 03c90f6676f4bc74`), appending `ISS-147` to `Table R.1`, adding `Figures R.3` and `R.4` to `Table R.2` (tightened so all 15 rows remain on page 60 at `11 pt` Times New Roman), and appending `Section R.2` (`Subsections R.2.1` to `R.2.3` explanatory prose, `11 pt` Times New Roman `Table R.3` comparing ZN1 versus ZN2 on `tr`, `%OS`, `ess`, and `ts`, and paired framed `Figures R.3` and `R.4` on page 65). Validated all 15 XML and relationship parts (`0` duplicate `[Content_Types].xml`, unique `wp:docPr` IDs, `0` em or en dashes), exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`65` pages, `75` tables, `26` inline shapes, `750` `OMath` objects, `9,334,996 B`, MD5 `8961AB3D37D74840E5486B408DA0A866`, zero repair warnings), and visually checked pages 58 to 65 via `pdftoppm`. I also rebuilt the gitignored local root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`6` balanced pages including dedicated Page 6 Batch 2 Quick-Defence card and 2-minute live micro-script, `466,904 B`, MD5 `D5CA15643F81D7203663C1687178553D`, `51` live-verified `.pas` line numbers, zero backticks, zero em or en dashes) and visually inspected the updated handout pages.

### ISS-148 - Assignment 3: Batch 2 REVISION extension (Ku/Pu acquisition via Kp adaptation, dedicated per-plant tables R.4 to R.8, and final-page verdict and limitations)

- **Source:** Follow-up Batch 2 preparation request (2026-12-10) asking to add inside the `REVISION` section only: (1) an explicit explanation and progression table of how `Ku` and `Pu` are acquired by adapting `Kp` in pure proportional mode (`Ki = Kd = 0`) and then converted into a stable closed-loop ZN2 PID response, (2) four dedicated per-plant and per-method tables covering Plant 1 ZN Method 1 response, Plant 1 ZN Method 2 response, Plant 2 ZN Method 2 response, and Plant 2 ZN Method 1 gains and response, and (3) a final concluding section on the last page stating which plant performs best across both ZN methods together with the technical limitations encountered.
- **Analysis:** Verifying the pure proportional loop (`Ki = 0`, `Kd = 0`) of `ZNModel.pas` (`PLoopGrows`, `SimulatePLoop`, `ZNMethod2`) at `theta = 0.1 s` and `h = 1 ms` confirms that monotonic `Kp` bracketing transitions cleanly from damped decay (`Q4/Q3 < 1`) through a single sustained-oscillation threshold (`Q4/Q3 = 1.001`: Plant 1 `Ku,sim = 5.0270`, `Pu,sim = 2.5915 s` versus analytic `5.0495`, `2.5865 s`; Plant 2 `Ku,sim = 8.1218`, `Pu,sim = 0.3868 s` versus analytic `8.1609`, `0.3850 s`) to rapid divergence (`Q4/Q3 > 1`), after which substituting `(Ku, Pu)` into `GainsMethod2` stabilizes both loops with zero steady-state error (`ts = 12.07 s` on Plant 1, `1.01 s` on Plant 2). Separating all four plant-method tables highlights why Plant 2 dominates across both ZN methods once realistic dead time `theta = 0.1 s` is present (all six controllers stable, 9 to 10 times faster `tr`, 12 to 22 times faster `ts`, 7 to 11 times lower IAE, single-peak ZN2 PID), whereas under the delay-free `theta = 0` model Plant 1 is the only plant that accepts ZN1 directly (`L = 0.4559 s`) while Plant 2 is inapplicable to both methods (`L = 0`, phase strictly above `-90 deg`) and continuous ZN2 fails on both plants without dead time (any finite `Ku` found at `theta = 0` is a solver or ZOH discretization artefact).
- **Resolution:** I backed up the live master DOCX (`7,917,097 B`, MD5 `3F85BEE0CE620453F3792771130EF5D0`), 65-page PDF, 6-page Demo Handout PDF, and logs to `Claude outputs/a3_r2d_backup/`. Using `Report/source/revisions/round2/patch_a3_r2d_kloter2_ext.py`, I patched the master DOCX strictly in place (`7,914,464 B`, MD5 `05927367AA69DD0B35CBA0F122B8160B`), proving all `383` pre-`REVISION` XML elements 100 % byte-identical (`SHA-256 05185f9f2f937119`), appending `ISS-148` to `Table R.1`, and appending `Subsection R.2.4` (`Table R.4` on page 66), `Subsection R.2.5` (`Tables R.5` and `R.6` on page 67, `Tables R.7` and `R.8` on page 68, all explicit `11 pt` Times New Roman with zero table splits), and `Subsection R.2.6` on the final page (page 69) presenting the best-plant verdict and five technical limitations. Validated all 15 XML and relationship parts (`0` duplicate `[Content_Types].xml`, unique `wp:docPr` IDs, `0` em or en dashes), exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`69` pages, `80` tables, `26` inline shapes, `750` `OMath` objects, `9,410,104 B`, MD5 `6A4D18358FD8694A9D998A7E1FD8FAD7`, zero repair warnings), and visually inspected pages 66 to 69 via `pdftoppm`. Rebuilt the gitignored local root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`6` balanced pages, `468,598 B`, MD5 `E38CE70F789E72AD693911C9E0D6592B`, `51` live-verified `.pas` lines, visually checked), resynchronised the clean root submission ZIP (`14` entries, `6,212,359 B`, MD5 `E145F8939FFD083B8E6383B18D680B5D`), and updated `CHANGELOG.md`, `Assignment 3_Preliminary/README.md`, `round2/README.md`, and `.agents/handover/status/A3_status.md`.

### ISS-149 - Assignment 3: post-ZN manual PID optimization trials, live Delphi captures (Figures R.5 and R.6), and explicit ZN adequacy conclusion (Subsection R.2.7)

- **Source:** Lecturer follow-up guidance relayed before the next demonstration (2026-12-11) allowing and requesting further manual PID tuning trials starting from the best classic Ziegler-Nichols (ZN1 and ZN2) results of both plants until optimal PID performance is achieved, recording complete experimental trial tables, and stating explicitly in the Conclusion whether classic ZN1 and ZN2 alone already produce optimal responses on both plants or whether manual PID retuning is still required.
- **Analysis:** Classic Ziegler-Nichols Method 1 and Method 2 are quarter-amplitude-decay heuristics rather than true closed-loop optima, leaving `51.14 %` to `74.42 %` overshoot on both plants and sluggish `12.07 s` to `21.66 s` settling on Plant 1 (`PM = 12.8` to `21.5 deg`). Starting from the best classic ZN baselines at `h = 1 ms` and `TEnd = 30 s` in exact RK4-Nystrom parity with `ZNModel.pas`, reducing integral gain `Ki` and reshaping `(Kp, Kd)` transforms both loops cleanly. On Plant 1 at `theta = 0`, manual Opt B (`Kp = 3.00, Ki = 1.00, Kd = 2.50`) eliminates overshoot (`0.00 %` from `61.11 %`) and cuts `2 %` settling `8.3` times (`18.52` to `2.22 s`, `IAE = 1.000`, `PM = 77.6 deg`). On Plant 1 at `theta = 0.1 s`, retuning from ZN2 PID (`3.0297, 2.3427, 0.9795`) to Opt A (`2.80, 1.00, 2.20`) gives `OS = 0.67 %`, `ts = 1.93 s` (`6.25` times faster), `IAE = 1.006`, `PM = 60.1 deg`, `GM = 16.7 dB`, while Opt B (`3.00, 1.00, 2.40`) achieves exact zero overshoot (`0.00 %`), `ts = 2.06 s` (`5.86` times faster than ZN2 and `3.46` times faster than earlier Manual B), `IAE = 1.000`, `ess = 0.0000`, and `PM = 60.2 deg`. On Plant 2 at `theta = 0.1 s`, retuning from ZN2 PID (`4.8965, 25.4390, 0.2356`) while strictly respecting the neutral-delay bound `Kd < 0.5 s` reaches Opt A (`3.50, 4.40, 0.14`), cutting overshoot by `92.3 %` (`60.84 %` to `4.66 %`), shortening settling (`1.01` to `0.85 s`), lowering `IAE` (`0.320` to `0.270`), reducing peak control effort by `47.3 %` (`7.47` to `3.94`), and widening stability margins (`PM = 63.8 deg`, `GM = 8.0 dB`). Driving Plant 2 strictly to `0.00 %` overshoot (`3.50, 3.00, 0.15`) lengthens settling to `4.19 s` because the left-half-plane zero `(2s + 1)` introduces a slow closed-loop tail, proving Opt A is the superior practical balance.
- **Resolution:** I backed up the pre-round-2e live master DOCX (`7,921,230 B`, MD5 `DF6165019DB5137A5087C700786C6915`), 69-page PDF, 6-page Demo Handout PDF, and logs to `Claude outputs/a3_r2e_backup/`. From unmodified compiled `Program/Win32/Debug/Project1.exe` (`2026-12-10 00:11:22`, `18,119,667 B`, strictly newer than all sources), I captured two new authentic `1906x1033` Delphi 13 CE screenshots (`fig_r2e_p1_opt_manual_gui.png`, MD5 `CE94E72EA613790371B68045D4621A1E`, showing Plant 1 Opt B `3.00, 1.00, 2.40` with live readouts `tr = 1.222 s, OS = 0.00 %, ts = 2.06 s, ess = 0.0000, IAE = 1.0000`, and `fig_r2e_p2_opt_manual_gui.png`, MD5 `9C35F6B4CDB14A6F3B14172BE77C11BA`, showing Plant 2 Opt A `3.50, 4.40, 0.14` with live readouts `tr = 0.131 s, OS = 4.67 %, ts = 0.85 s, IAE = 0.2694`, zero remaining processes) and visually verified both PNGs. Using `Report/source/revisions/round2/patch_a3_r2e_manual_opt.py` (`709` lines, `34,879 B`, MD5 `CDE6E824A78A7A7FB6561E1F915354D7`), I patched the master DOCX strictly in place (`8,251,164 B`, MD5 `919D5B0CBA2753A06E1322EEEC9D920C`), verifying all `383` pre-`REVISION` XML elements 100 % byte-identical (`SHA-256 ee31fa8ae0106def`), stripping duplicated `w14:paraId` attributes on cloned rows, appending `ISS-149` to `Table R.1`, adding `Figures R.5` and `R.6` to `Table R.2` (all 17 rows cleanly on page 60 at `11 pt` TNR), inserting `Subsection R.2.6` (`11 pt` TNR `Table R.9` on page 69, `Table R.10` on page 70, and paired framed `Figures R.5` and `R.6` on page 71), and renumbering and updating the final Conclusion `Subsection R.2.7` (pages 72 to 73) to state explicitly that classic ZN1 and ZN2 alone are non-optimal on both plants and manual PID retuning is required. Validated all 15 XML and relationship parts (`0` duplicate `[Content_Types].xml`, unique `wp:docPr` and `w14:paraId` IDs, `0` em or en dashes), exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`73` pages, `82` tables, `28` inline shapes, `750` `OMath` objects, `9,796,232 B`, MD5 `05DFFC4986518D016FEC3579A925C6A5`, zero repair warnings), and visually inspected pages `59`, `60`, and `69` to `73` via `pdftoppm`. I also rebuilt the gitignored local root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`6` balanced pages with `QB4`, updated `9.1` and `9.2`, and `ISS-149`, `473,492 B`, MD5 `7FB0E65FD07A11E7B46AD7544649A442`, `51` live-verified `.pas` lines, visually checked), resynchronised the clean root submission ZIP (`14` entries, `6,212,649 B`, MD5 `5A8139F70D24B118EFCFE15A66181051`), and updated `CHANGELOG.md`, `Assignment 3_Preliminary/README.md`, `round2/README.md`, and `.agents/handover/status/A3_status.md`.

### ISS-190 - Final Project: stop-free frontal mode (C, k tuning), C = 0 k = 0 collision, frontal Lissajous sweep, Section R.3, and Round-2d Demo Handout PDF

- **Source:** Batch 2 demonstration revision feedback (2026-12-10) asking not to artificially clamp the frontal body limit and instead tune passive damping `C` and stiffness `k` so the passive frontal swing clears the 3D trunk naturally, together with student follow-up requests to demonstrate explicit `C = 0, k = 0` trunk penetration, add the reciprocal frontal-frequency Lissajous sweep (`f_sag = 0.25 Hz` fixed, `f_fro = 0.25, 0.50, 0.75, 1.00 Hz`) comparing `Phase front. = 0` versus `90 deg`, and pair every real Delphi 13 CE screenshot in `Section R.3` with a dedicated explanatory paragraph.
- **Analysis:** Disabling the frontal rigid stop (`HasStop = False`) lets passive dynamics reveal how `(C, k)` alone governs trunk clearance relative to the calibrated `-4.512 deg` 3D torso boundary (`ISS-178`). At `C = 0, k = 0`, pure undamped gravity (`T = 1.354 s`) swings symmetrically to `-30.000 deg` from a `30 deg` release (`-90.000 deg` from `90 deg`), visibly penetrating the 3D trunk (`-29.86 deg` live). By contrast, the identified literature default (`k = 30.0001 N m/rad`, `C = 7.2298 N m s/rad`, `zeta = 0.76`) already clears `-4.512 deg` without any stop across the full AAOS ROM (`30 -> -0.752`, `90 -> -2.049`, `180 -> -3.184 deg`), and critical damping (`zeta = 1.0`, `C = 9.5129 N m s/rad` at `k = 30.0`) yields strictly monotonic non-negative decay (`0.000 deg`). Raising `k` at fixed `C = 7.2298` reduces `zeta = C / (2 * sqrt((k + m*g*l/2) * Io))` and penetrates the trunk above `k = 78.6 N m/rad` (`-4.563 deg` at `k = 80`, `-6.744 deg` at `k = 120`). On Tab 4, sweeping `f_fro` at fixed `f_sag = 0.25 Hz` (`y = A_sag sin(u)`, `x = A_fro sin(n u + phi_fro)`) closes even `1:n` ratios (`1:2`, `1:4`) at `phi_fro = 0 deg` and odd `1:n` ratios (`1:1`, `1:3`) at `phi_fro = 90 deg`, while every run stays clear of `-4.5 deg` (`min_fro` in `[-3.79, -3.74] deg`, `HasStop = False`).
- **Resolution:** I backed up all 13 pre-round-2d files to `Claude outputs/fp_r2d_backup/`. Leaving `Program/ShoulderModel.pas` and `Program/ArmView.pas` numerically untouched (`C1..C15` bit-exact), I updated `Program/Unit1.dfm` (`195,457 B`, `5,433` lines, MD5 `95919FDE523904905274FC6CDD2E3F4B`, verified by `checkdfm2.py` `290/290`, `checkdfm_strict.py` `291` nodes `0` issues, and FPC RTL `ObjectTextToBinary` round-trip) and `Program/Unit1.pas` (`147,958 B`, `4,233` lines, MD5 `17F1CC67BD2CC0EFCA9BD475E9A3FC84`) to add optional checkbox `cbBodyStop` (default `Checked = False`), preset button `btnPasCritDamp` (`Crit. damp (z=1)`), `UpdateBodyStopControls` (line 2691), `cbBodyStopClick` (line 2701), `btnPasCritDampClick` (line 2720), and non-clamping `WARNING`/`INFO` trunk-clearance diagnostics in `RunPassive` (line 2513) and `StopLive` (line 3836, via `FLiveMinThetaDeg`). Extended `TestShoulder.dpr` (`42,514 B`, `977` lines, MD5 `49FAE4F16355E9D27DBE9B521CB10123`) with `CaseC16`, regenerated `TestShoulder_output.txt` (`11,822 B`, `162` CRLF lines, `93 [PASS]`, `150/150` prior lines bit-exact, MD5 `77BE8DBD545621FD2D6686658E69B9AE`), and extended `crosscheck.py` (`14,116 B`, `391` lines, `27/27 PASS`, MD5 `42D9B5601B4D40B10AD1FCA8D717EE17`). Extended `Report/source/figdata.dpr` (`47,722 B`, `1,056` lines, MD5 `43B1E787BFE85B58C1B771E6F89E68F6`) and `Report/source/figs.py` (`41,203 B`, `989` lines, MD5 `C8E95759D1B25AF6A35D1C68C93A93EC`) to generate 300-DPI `fig2_r2d_unstopped_ck.png` (MD5 `3E4BB624146CAD82BF4C115AFD246A87`) and `fig2_r2d_liss_fro_sweep.png` (MD5 `90D940EF2564EA4D55CDC21462F27F24`). After rebuilding `Program/Win32/Debug/Project1.exe` in RAD Studio Delphi 13 CE, I captured six authentic `1906x1033` screenshots (`fig2_r2d_gui_tab1_safe.png`, `fig2_r2d_gui_tab1_lowdamp_warn.png`, `fig2_r2d_gui_tab1_ck0_collision.png`, `fig2_r2d_gui_liss_1_2_0.png`, `fig2_r2d_gui_liss_1_3_90.png`, `fig2_r2d_gui_liss_1_4_0.png`) and visually inspected every PNG. Using `Report/source/revisions/rev3d_patch.py` (`28,845 B`, `576` lines, MD5 `14200ED61E8F36F9336E73F1829A6360`), I patched the master DOCX in place (`13,453,526 B`, MD5 `0D42A41E094575B7F91CFD1EC65DC2E9`), resynchronising all 39 Section 2.2 Pascal code listings, leaving `Section R.1` and `Section R.2` untouched, appending `ISS-190` to `Table R.1`, and adding `Section R.3` (three intro paragraphs, `11 pt` TNR `Table R.4` [16 rows] and `Table R.5` [8 rows], `Figures R.21` to `R.28` with `<w:pageBreakBefore/>` and zero blank pages, and a dedicated explanatory paragraph for every live Delphi screenshot). Audited cleanly (`58` unique `wp:docPr` IDs, `0` em/en dashes), exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`94` pages, `76` tables, `57` inline shapes, `810` `OMath` objects, `13,679,417 B`, MD5 `FF6040958703143B2A3F3579C01BC6E6`, `0` warnings), and rebuilt the gitignored local root `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` (`5` pages, `6` tables, `310,090 B`, MD5 `9C1B869513CEB0603AB251730F18F2B9`, `0` backticks, `0` em/en dashes). Visually inspected `Table R.1`, all `Section R.3` pages (`86` to `94`), and all five handout pages via `pdftoppm`.

### ISS-169 - Assignment 5: Kloter 2 locked-iteration target-error training, 48-run parameter variation sweep, global lower-bound proof, Section R.2, and 7-page Demo Handout

- **Source:** Kloter 2 demonstration revision feedback (2026-12-10) asking to tune `c, k1..k4, phi1, phi2`, and `mu0` toward `0.5 deg` and `0.1 deg` target RMSE, remove the editable iteration limit so stopping is driven strictly by target RMSE rather than an iteration cap (with a locked read-only iteration counter caption, live plateau warning, and manual `Stop`), include full parameter-variation convergence and target-reachability comparison tables across `c, k1..k4, phi1, phi2, mu0, tau`, save the best identified parameters in `Data/` for instant demonstration, and document the complete explanation, tables, and live GUI screenshots strictly inside the `REVISION` pages without modifying Chapters I through III.
- **Analysis:** Evaluating `passsive2 (1).DAT` (`BW = 60 kg, BH = 170 cm`) exposed two coupled effects. First, the initial `0.375 s` (`8` samples) after threshold detection contains the manual hand-release transient, which inflated Trial 1 RMSE to `1.5616 deg` and forced unconstrained `k1 = -3.3689 N m < 0` at `Release offset = 0`. Advancing the free-swing fit start to `Release offset = 8` (`t = 3.656 s`, `N = 248`, `theta0 = 67.58 deg`, `omega0 = +4.8630 rad/s`) lowers Trial 1 RMSE to `1.0980 deg` while recovering physiological positive extension stiffness `k1 = +4.6535 N m > 0` (`+5 N m` at `0 deg`). Second, independent second-order Trust-Region Reflective nonlinear least-squares verification proved that `1.0979 deg` is the exact 5-parameter global lower bound of Equations `(1.3)` and `(1.4)` on Trial 1 at offset 8 (`1.0946 deg` freeing all 9 variables including `phi1, phi2, theta0, omega0`, and `1.0945 deg` additionally freeing `grav/I` equivalent to `BH = 153.4 cm`). A 48-run Free Pascal sweep varying `c, k1..k4, phi1, phi2, mu0, tau` confirms that `TKneeIdentifier` with backtracking adaptive `mu` scaling hits `1.0980 deg` (within `0.0001 deg` of the global minimum) across every valid measured starting point, so repeating Save/Recall checkpoints with reduced `mu` cannot break the `1.0979 deg` floor. The optimal residual exhibits strong periodic structure (`lag-1 autocorrelation = 0.952`, spectral peaks `0.86 to 1.12 Hz`, segment RMS rising to `1.461 deg` over `5 to 8 s`), consistent with dry Coulomb friction rather than pure linear viscous damping. Adding one diagnostic Coulomb friction term `-fc * tanh(omega / 0.1)` with `fc = 0.1493 N m` (`1.6 %` of `m g l_c = 9.10 N m`) cuts Trial 1 RMSE below `0.5 deg` to `0.4878 deg`. Meanwhile, resting-tail sensor noise over the final `2 s` is `0.1181 deg` (Trial 1), `0.1382 deg` (Trial 2), and `0.1254 deg` (Trial 3), placing `0.1 deg` strictly below sensor noise. I kept Equation `(1.4)` unchanged in the Delphi solver so the program stays faithful to the course specification while reporting this proof transparently in `Section R.2`.
- **Resolution:** I backed up all pre-Kloter-2 files to `Claude outputs/a5_kloter2_backup/` (pre-patch DOCX MD5 `12DF4B18ACDAE95D4F534CAD285A9F3E`) and all pre-locked-iteration program sources to `Claude outputs/a5_kloter2_v2_backup/`. In `Program/KneeModel.pas` (`1,349` lines, `46,895 B`, MD5 `9E4C32299DD3919C997E5B34C65C0488`), I extended `DetectTrials` (line 456) with `AReleaseOffset: Integer = 0`, added `StopOnPlateau: Boolean` and `PlateauReached: Boolean` / `PlateauIter: Integer` / `PlateauRmseDeg: Double` tracking in `TKneeIdentifier.Create` (line 1125) and `TKneeIdentifier.Step` (line 1220), and updated `DefaultIdentOpt` (`TargetRmseDeg = 0.5`, `MaxIter = 0` unbounded, `StopOnPlateau = False`) so the solver stops automatically only when `RMSE <= TargetRmseDeg` while flagging plateau convergence live. In `Program/Unit1.dfm` (`90,923 B`, `2,772` lines, MD5 `28FBB2F6029F6CA5CFDB75CC9A3736FA`, verified `nodes=146, issues=0` by `checkdfm_strict.py`) and `Program/Unit1.pas` (`3,210` lines, `106,431 B`, MD5 `DBB4814E899BD0E7157EBA580A9F4826`, `0` duplicate identifiers), I removed the editable iteration-cap row from `vleOpt` (keeping `Target RMSE (deg)` on row 1 default `0.5`, `mu0`, `tau`, and `Release offset (samples)` on row 4 default `8` with automatic `0` on `synth*` in `LoadDataFile` line 1273), added the locked read-only live caption `lblIterCount` updated by `UpdateIterLabel` (line 1667), updated `tmrIdentTimer` (line 1875) to emit a once-per-run bold orange plateau `WARNING` and pace at `250 ms` so live charts stay running until manual `Stop` (unless `Target RMSE` is reached), and kept bold orange `WARNING` logging in `FinishIdent` (line 1952). Extended `Program/Verification/TestKnee.dpr` (`1,080` lines, `41,654 B`, MD5 `2F8304A31D315A6E16C4ED4C78F59A45`) with `Case C21` and `Case C22` (`22` cases, `66 PASS`, `0 FAIL` in FPC 3.2.2 `-Mdelphi -O2 -CfSSE2`) and updated `TestKnee_output.txt` (`154` CRLF lines, `11,487 B`, `C1..C21` lines `1..146` byte-identical, MD5 `B2E5054D20876D7317DC5C65DC3BB984`). Verified five native parameter presets in `Data/` (`knee_parameters.txt`, `best_measured_trial1_off8.txt`, `best_measured_trial1_off0.txt`, `best_synth_target05.txt`, `best_synth_target01.txt`). After rebuilding `Program/Win32/Debug/Project1.exe` (`2026-12-10 22:46:28`, `18,986,968 B`, MD5 `221975A444F8D7B03E0F4D1FF2D4CB8A`) in RAD Studio Delphi 13 CE, I re-captured four live `1906x1033` screenshots (`fig2_r2c_gui_measured_off8_top.png`, `fig2_r2c_gui_measured_off8_analysis.png`, `fig2_r2c_gui_synth_target05.png`, `fig2_r2c_gui_synth_target01.png`, zero processes remaining) and visually inspected every PNG. Using `Report/source/revisions/round2/rev2c_kloter2_patch.py` (`871` lines, `50,035 B`, MD5 `A0BC564169A955171DEE790D4308C6B0`), I patched the master DOCX strictly in place (`7,609,387 B`, MD5 `BD95406F296310128A4B8610937D5FD5`), proving everything before `REVISION` (`PREFIX_SHA256 = 1d6c36c255929b97`) and `Section R.1` (`SEC_R1_SHA256 = 638d0aa22dada5d5`) byte-identical, appending `ISS-169` to `Table R.1`, and adding `Section R.2` (`Subsections R.2.1` to `R.2.4`, `11 pt` Times New Roman `Tables R.3` to `R.7` including the 48-run variation sweep across `c, k1..k4, phi1, phi2, mu0, tau`, global floor proof, preset vectors, and screenshot index, plus framed `Figures R.11` to `R.14`). Exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`62` pages, `55` tables, `39` inline shapes, `727` `OMath` objects, `9,136,302 B`, MD5 `5A0CAC3EFFFCAC3BBF3BA84920F95379`, `0` repair warnings) and rebuilt the gitignored local root `A5 Knee Joint Model Parameter Identification Demo Handout.pdf` (`7` balanced pages including dedicated Page 7 Kloter 2 Quick-Defence Card, `15` tables, `434,305 B`, MD5 `C76DBA6F22D4205DC4189B99E8F8172D`, `59` live-verified `.pas` line numbers, `0` backticks, `0` em or en dashes). Visually inspected `Table R.1`, all eight `Section R.2` pages (`pp. 55` to `62`), and all seven handout pages via `pdftoppm`.

### ISS-191 - Assignment 5: Demo-2 revision (2026-12-14) deep training, live chart RMSE/Epoch HUD, mu0 analysis, lowest-RMSE floor diagnosis, Section R.3, and 7-page Demo Handout

- **Source:** Second live demonstration feedback (2026-12-14) requesting six targeted improvements for Assignment 5: (1) sustained deep training without premature slowing, (2) plotting all training curves and printing every varied and identified parameter (`c, k1..k4, phi1, phi2, mu0, tau`) in the report, (3) displaying initial (pre-training) RMSE, live RMSE, Target RMSE, and per-trial RMSE (`Trial 1`, `Trial 2`, `Trial 3`, and `All 3 combined`) directly on the trial chart during Recall (`Load parameters`), `Identify`, and `START REAL-TIME`, (4) stating the exact sample count `N` and time span `N x T` per epoch explicitly, (5) providing a dedicated quantitative analysis of `mu0`, and (6) achieving the lowest possible RMSE while rigorously explaining the floor relative to `0.7 deg` benchmarks.
- **Analysis:** Under unmodified Equations `(1.3)` and `(1.4)` (`BW = 60 kg, BH = 170 cm`, Winter `L = 0.246 BH`), sustained Free Pascal deep training (up to `10,000` iterations, verified live past `30,905` iterations in Delphi 13 CE) and second-order TRF optimization confirm exact global 5-parameter lower bounds over the full free-swing window (`Release offset = 8`, `1 epoch = N = 248 x 46.875 ms = 11.625 s`, or `744 x 46.875 ms = 34.875 s` for `All 3 combined`): `1.0979 deg` (Trial 1), `1.1302 deg` (Trial 2), `1.0581 deg` (Trial 3), and `1.1184 deg` (All 3), all with physiological `k1 > 0` and viscous damping pinned at `c = 0.2941 to 0.2943 N m s/rad` across all 26 measured parameter variations. A nine-point `mu0` sweep (`0.01 to 10.0`) proves `mu0 = 0.50` is optimal for measured data (`0` halving rejections, fastest `236`-iteration convergence to the lower `1.5616 deg` basin at `off = 0`), while `mu0 = 1.00 to 2.00` is optimal for noiseless synthetic target-RMSE runs (`48 to 50` iterations to `0.1 deg`), and `mu0 >= 1.0` at `off = 0` (or `>= 5.0` on synthetic) jumps into a steep secondary basin (`k2 = 60 to 73`). Reaching `~0.7 deg` on `passsive2 (1).DAT` requires either (a) advancing `Release offset` to `60` (`1 epoch = 196 x 46.875 ms = 9.188 s`), which reaches **`0.7145 deg`** under pure Equations `(1.3)-(1.4)` (trading away the first `2.81 s` large-amplitude swings), or (b) adding non-viscous friction outside the course model (power-law damping `alpha = 0.770 -> 0.8647 deg`, fixed-IC Coulomb `fc = 0.0884 N m -> 0.7742 deg` on T1 and `0.7372 deg` on T3, or Coulomb `fc = 0.1493 N m` with free `(theta0, omega0)` -> `0.4877 deg`, clarifying the precision of `Table R.5` in `Section R.2`). Under confirmed Opsi 1, I kept Equations `(1.3)-(1.4)` strictly unmodified in Delphi.
- **Resolution:** I backed up all 10 pre-Demo-2 baseline files to `Claude outputs/a5_kloter3_backup/` (pre-patch DOCX MD5 `5E04D48E7AA8184EC123B450E4376459`). In `Program/KneeModel.pas` (`1,357` lines, `47,270 B`, MD5 `DBAA719D3AA6B4E83090F8370015F0C6`), I added `TrialRmseDeg: TVector` to `TEvaluation` (`Evaluate` line 808) and exposed `TKneeIdentifier.Calm` without changing any prior numerical output. In `Program/Unit1.dfm` (`2,789` lines, `91,508 B`, MD5 `9124333848C408BA76BB26839EAC6F66`, verified `nodes=147, issues=0` by `checkdfm_strict.py`) and `Program/Unit1.pas` (`3,553` lines, `118,132 B`, MD5 `5129D96ADCC0620C1EC8BF9921270FC6`, `0` duplicate identifiers), I added `lblEpochInfo` in `cardData`, upgraded `chtFit` to a two-line title, implemented `EpochSummaryText` (line 1709), `CurrentTargetRmse` (line 1728), `UpdateFitHud` (line 1739), and `DrawFitHud` (line 1781, invoked from `ChartAfterDraw` line 1007) to render a live colour-coded numeric HUD box (`Epoch N x T`, `RMSE init -> RMSE live`, `Target RMSE`, `Iter`, `mu`, and per-trial `T1, T2, T3`) inside `chtFit`, added instant auto-evaluation and plotting on `Load parameters` (Recall, `btnLoadParamsClick` line 3095), expanded `Release offset (samples)` to `0..100` (`ReadTrials` line 1245), and kept `tmrIdentTimer` (line 2148) at full `60 ms` batch speed until `MuScale <= 1e-9` or `Calm >= 200` for sustained deep training. Extended `Program/Verification/TestKnee.dpr` (`1,157` lines, `44,633 B`, MD5 `C13D8174F9E5E9080C60AE15AFB6CE8A`) with `Case C23` (`23` cases, `69 PASS, 0 FAIL` in FPC 3.2.2 `-Mdelphi -O2 -CfSSE2`, `C1..C22` byte-identical) and updated `TestKnee_output.txt` (`162` CRLF lines, `12,102 B`, MD5 `2797F46D0695F3F64A5D2D61ED75FF56`). Generated two additional verified presets in `Data/` (`best_measured_all3_off8.txt` MD5 `75C5932F6854FB75C235EB576FD88146` and `best_measured_trial1_off60.txt` MD5 `F46A48972FB507E48B3B570B22129F51`). Ran the full Free Pascal deep-training sweep and rendered four 300-DPI analytical figures via `Report/source/revisions/round2/figs_r3_demo2.py` (`443` lines, MD5 `C6D0497614ABDFE76EB04A51B59ADAD2`): `fig2_r3_training_curves.png`, `fig2_r3_mu0_analysis.png`, `fig2_r3_trials_rmse_hud.png`, and `fig2_r3_floor_window_diag.png`. After rebuilding `Program/Win32/Debug/Project1.exe` (`2026-12-15 23:13:28`, `19,002,523 B`, MD5 `23C19279FDFFA4BDDBBC9B938F070CE5`) in RAD Studio Delphi 13 CE, I captured four live `1906x1033` GUI screenshots (`fig2_r3_gui_recall_hud.png`, `fig2_r3_gui_all3_realtime_hud.png`, `fig2_r3_gui_deep_live_hud.png`, `fig2_r3_gui_off60_hud.png`, zero processes remaining) and visually verified all eight PNGs. Using `Report/source/revisions/round2/rev2d_demo2_patch.py` (`902` lines, `48,545 B`, MD5 `48FA741DD2C53815BF17D7990C7D9545`), I patched the master DOCX strictly in place (`10,839,719 B`, MD5 `EC7CEE97C122D7A727A6738F012ACAF9`), proving everything before `REVISION` (`60dd3f79dbaa2bc1`), `Section R.1` (`77d95dc2bfa3f136`), and `Section R.2` (`a2ddd2f4812e8600`) byte-identical, appending `ISS-191` to `Table R.1`, and inserting `Section R.3` (`Subsections R.3.1` to `R.3.5`, `11 pt` Times New Roman `Tables R.8` to `R.11`, and `Figures R.15` to `R.22`). Exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`72` pages, `59` tables, `47` inline shapes, `727` `OMath` objects, `11,138,280 B`, MD5 `D63F178A29447A1C639BE42BA696C1A1`, `0` repair warnings, `0` sparse pages) and rebuilt the gitignored local root `A5 Knee Joint Model Parameter Identification Demo Handout.pdf` (`7` balanced pages with dedicated Page 7 Demo-2 Quick-Defence Card, `15` tables, `433,405 B`, MD5 `3544ABAB4A889E5E828097A1A21C91B8`, `64` live-verified `.pas` line numbers, `0` backticks, `0` em or en dashes). Visually verified all updated report pages and all seven handout pages via `pdftoppm`.

### ISS-192 - Final Project: exponential passive frontal barrier, non-zero passive torque plots, wide [-10, +10] deg active tracking from (0, 0), and real-time 3D transversal sync

- **Source:** Second demonstration evaluation feedback (2026-12-14) plus student visibility refinements requiring six program changes: (1) non-zero rising and decaying passive joint torque during passive tests instead of a flat zero torque chart, (2) exponential passive frontal elastic resistance `k1 * exp(-k2 * (theta - theta_lim))`, (3) editable `k1`, `k2`, and `theta_lim` with a smooth literature-like `90 deg` frontal drop preset, (4) mandatory `(0, 0)` active startup for both sagittal and frontal planes, (5) enlarged frontal active oscillation amplitude of at least `10 deg` (`[-10, +10] deg`) with zero 3D torso penetration, and (6) real-time transversal plane angle rendering synchronized directly with the 3D arm during both `Start active` and `Replay`.
- **Analysis:** Previously, `SimulatePassive` and `TTrackStepper.Step` recorded only the active muscle torque (`0 N m` during passive release), leaving the torque chart flat at zero. Adding a dedicated `PassiveTorque` function and `TauPas` output channel preserves active PID torque metrics while exposing the true passive restoring moment. For passive frontal drops from `90 deg`, replacing the linear spring `-k * theta` (which starts at `-47.12 N m` pulling downward) with the Davy and Audu (1987) lower-ROM exponential barrier `-C * omega + k1 * exp(-k2 * (theta - theta_lim))` starts near `0.000 N m` so gravity initiates the fall, rises smoothly near the trunk (`+9.69 N m` at `C = 3.5, k1 = 10, k2 = 20, theta_lim = -5 deg`), and decays to static equilibrium (`+0.62 N m` at `2.96 deg`). To allow `[-10, +10] deg` active abduction without chest or pelvis penetration, `ArmView.pas` applies a realistic `+6.0 deg` anatomical resting abduction offset (mirrored symmetrically on the right resting arm), placing model `-10.0 deg` at geometric `-4.0 deg` (`+0.332 cm` trunk clearance) and first trunk contact at `-10.512 deg` (`C_FRO_STOP_WIDE = -10.5`). Keeping linear `(C, k)` during active PID and `IdentifyPassive` keeps all 16 prior CI regression cases `C1..C16` bit-for-bit identical.
- **Resolution:** I backed up all 15 pre-round-3 files to `Claude outputs/fp_r3_backup/`. In `Program/ShoulderModel.pas` (`1,328` lines, `49,873 B`, MD5 `DEBB2E574F570B488104247454D3F085`), I added `PassiveTorque` (line 544), updated `JointAccel` (line 565), added `UseExp`, `K1`, `K2`, and `ThetaLimDeg` to `TPassiveParams`, added `TauPas` to `TResponse` and `TTrackSample` (`SimulatePassive` line 747, `TTrackStepper.Step` line 1044), and defined `C_FRO_REST_OFFSET = 6.0`, `C_FRO_STOP_WIDE = -10.5`, `C_FRO_AMP_WIDE = 10.0`, and `C_EXP_C_DEFAULT = 3.5`. In `Program/ArmView.pas` (`1,045` lines, `35,098 B`, MD5 `F22415068273F060C645C27B8A0F0D64`), I applied `C_REST_ABD_OFFSET = 6.0` symmetrically across `DrawArm`, `DrawRestingArm`, `DrawAxes`, and `DrawSceneLabels`. In `Program/Unit1.dfm` (`5,660` lines, `198,992 B`, MD5 `C89A16C32B164D588CEA2452452E15CD`, validated by `checkdfm2.py` `302/302 OK`, `checkdfm_strict.py` `303` nodes `0` issues, and FPC RTL `ObjectTextToBinary` round-trip) and `Program/Unit1.pas` (`4,523` lines, `154,011 B`, MD5 `48C01836515F42F35798BC9E1E42BB5A`, `0` duplicate identifiers), I added `chtPasTorque` (`serPasTauSag`, `serPasTauFro`) on Tab 1, `cbExpFro` (checked by default), `edtExpK1/K2/Lim`, `btnPasExpDemo` (`Exp. frontal drop demo (90 deg, C=3.5)`), automatic `chtTorque` passive-torque switching on Tab 2 during `Start passive`, default `edtAmpFro = '10'` and `edtStartFro = '0'` (never overwritten to `r_fro(0)`), and the live orange `serPhaseNow` (`Current arm (3D)`) marker on Tab 4 updated in lockstep with `RenderView` in both `AddLivePoint`/`tmrLiveTimer` and progressive `btnPlayClick`/`tmrAnimTimer` replay. Extended `Program/Verification/TestShoulder.dpr` (`1,111` lines, `48,318 B`, MD5 `B0EE03E9E579DC0B16998A631E0A474C`) with `CaseC17`, regenerated `TestShoulder_output.txt` (`178` CRLF lines, `13,394 B`, `103 [PASS]`, `0 [FAIL]`, all `162/162` prior `C1..C16` lines bit-exact, MD5 `191C70B74AD112F30411652BBF33EAD4`), and extended `crosscheck.py` (`439` lines, `16,277 B`, `30/30 PASS`, `0` failures, MD5 `D8C96A42FC57FE2F033E161AF4F6E920`). Rebuilt and verified live in RAD Studio Delphi 13 Florence CE.

### ISS-193 - Final Project: exponential stiffness rate k2 analysis, wide centered Lissajous trials, Section R.5 addendum, and 4-page Demo Handout PDF

- **Source:** Second demonstration evaluation feedback (2026-12-14) requesting a quantitative analysis of the exponential decay rate `k2` in passive frontal resistance, validation of non-zero passive joint torque and wide `[-10, +10] deg` centered active tracking starting strictly from `(0, 0)`, preservation of manual `Section R.4` (`Figures R.29..R.31`) in the master Word report, and a refreshed Demo Handout PDF.
- **Analysis:** Sweeping `k2` across `5, 10, 15, 20, 30, 45, 60 1/rad` (`90 deg` frontal release, `k1 = 10 N m`, `theta_lim = -5 deg`, `HasStop = False`) reveals how `1/k2` governs the characteristic angular width of the passive tissue barrier. At low `k2 = 5 1/rad`, the broad exponential tail lifts the static equilibrium where `k1 * exp(-k2 * (theta_eq - theta_lim)) = (m g l / 2) sin(theta_eq)` to `+11.45 deg`; raising `k2` pulls `theta_eq` monotonically downward (`6.47`, `4.25`, `2.96`, `1.55`, `0.59`, `0.21 deg`). Under moderate damping (`C = 3.5 N m s/rad`), viscous braking absorbs the fall energy before barrier impact so peak passive torque stays smooth and flat (`9.73` to `9.69 N m`, `min = -0.71 deg` at `k2 = 20`). Under low damping (`C = 2.0 N m s/rad`), the arm strikes the wall at speed, driving peak passive torque monotonically from `10.60 N m` (`k2 = 5`) to `25.67 N m` (`k2 = 20`) and `76.48 N m` (`k2 = 60`) while clearing `-10.5 deg` across all values (`min = -7.68 deg` worst case). For wide centered active tracking (`A_fro = 10 deg`, `A_sag = 30 deg`, `Start = (0, 0)`), zero-phase ratios (`1:2`, `3:2`, `1:4`) start with zero initial error (`RMSE_fro = 0.466` to `0.509 deg`), while `90 deg` ratios (`1:1`, `2:1`, `1:3`) pull smoothly from `(0, 0)` into the centered loop (`settled RMSE_fro = 0.479` to `0.499 deg`), with all six ratios strictly clear of `-10.5 deg` (`min = -9.42 deg`).
- **Resolution:** I extended `Report/source/figdata.dpr` (`1,231` lines, `55,079 B`, MD5 `B08B5548D34B3088400F4A15F1C5F025`, `Revision3e`) and `Report/source/figs.py` (`1,166` lines, `50,473 B`, MD5 `F393AE5F148FAB9FFAFCD156EE0EA2C3`) to generate three 300-DPI analytical figures (`fig2_r3_exp_k2_sweep.png` MD5 `D459C685110582F72B546C7ECAF3CBDF`, `fig2_r3_passive_compare.png` MD5 `A10CCFBE377876200B2D5ADA83BA3EBA`, and `fig2_r3_wide_lissajous.png` MD5 `4CF53F6D59087A6F7CEC602CFF52001E`). From the rebuilt Delphi 13 CE `Program/Win32/Debug/Project1.exe` on the interactive desktop, I captured five authentic `1906x1033` screenshots (`fig2_r3_gui_tab1_exp_c35.png`, `fig2_r3_gui_tab1_exp_k2_high.png`, `fig2_r3_gui_tab2_passive_torque.png`, `fig2_r3_gui_tab4_wide_1_1.png`, and `fig2_r3_gui_tab4_wide_1_2_0.png`) and visually inspected all eight PNGs. Using `Report/source/revisions/rev3e_patch.py` (`575` lines, `30,246 B`, MD5 `6D1DC6893F84A845A71345A665110520`), I patched the master DOCX strictly in place from `Claude outputs/fp_r3_backup/` (`16,380,929 B`, MD5 `340F1C1395FB87A5F8CB38E28A1F3DAE`), resynchronising all `39` Section 2.2 Pascal code listings to current line numbers, keeping `Sections R.1..R.4` (including the student's manual `Section R.4` and `Figures R.29..R.31`) untouched, appending `ISS-192` and `ISS-193` rows to `Table R.1`, and appending `Section R.5` (`4` intro paragraphs, `11 pt` TNR `Table R.6` [14 rows] and `Table R.7` [6 rows] with zero table splits, and `Figures R.32..R.39` each paired with a dedicated explanatory paragraph). Audited cleanly (`90` ZIP parts, `69` unique `wp:docPr` IDs, `0` dashes in `Section R.5`, `0` leaks), exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`107` pages, `78` tables, `68` inline shapes, `810` `OMath` objects, `16,323,567 B`, MD5 `0D9A3F5659FB84BE1959ABCC6CE9074A`, `0` repair warnings), and rebuilt the gitignored local root `FP Shoulder Joint Movement Model Simulation Demo Handout.pdf` (`4` balanced pages, `6` tables, `299,259 B`, MD5 `D09230E3FF91E6FD3EEC9E544CC4B953`, `0` backticks, `0` em or en dashes). Visually inspected `Table R.1`, `Section R.5` tables and figures, and all four handout pages via `pdftoppm`.

### ISS-195 - Assignment 3: Demo-2 revision (2026-12-14 and 2026-12-16) Peak Time tp, Save/Load Params with 9 presets, gradual K and capped-Ku sweeps, Section R.3, and 7-page Demo Handout

- **Source:** Second live demonstration feedback (2026-12-14) and subsequent batch revision notes (2026-12-16) requesting: (1) explicit reporting of all six step-response metrics (`ess`, peak value `ymax`, peak time `tp`, `%OS`, `tr`, and `ts`) in both the Delphi 13 CE GUI and the report under identical plant and simulation parameters, (2) `Save Params` and `Load Params` (`.txt`/`.dat`) buttons with pre-saved presets for rapid live demonstration, (3) open-loop gain `K` sweep showing the smallest gain (`K = 1.00`) that reaches target `r = 1` with explicit `R`, `L`, and `tau`, (4) gradual-`Kp` comparison proving PID oscillation damping strictly outperforms P and PI at every equal gain, (5) low-to-high pure-P `Kp` sweep for ZN2 and capped sub-critical `K_test <= Kp,ZN1` detuning (`Ku = 1.5, 1.8, 2.0`) to keep `%OS` low without excessive proportional gain, and (6) strictly appending all new evidence on new pages inside `REVISION` without modifying Chapters I through III or `Sections R.1` and `R.2`.
- **Analysis:** Evaluating both plants under identical parameters (`theta = 0.1 s`, `h = 1 ms`, `TEnd = 30 s`, `x0 = 1`, `r = 1`) resolves every question cleanly. In open loop, scaling static gain `K` from `0.50` to `1.50` shows `y_inf = K`, so `K = 1.00` is the exact minimum gain reaching setpoint `r = 1` (with `R = 0.7115 1/s`, `L = 0.5559 s`, `tau = 1.4055 s` on Plant 1 and `R = 2.0000 1/s`, `L = 0.1000 s`, `tau = 0.5000 s` on Plant 2). Sweeping proportional gain `Kp` from `0.50` to `3.00` in Tab 2 proves PID strictly suppresses overshoot and settling time relative to P and PI at every equal `Kp` (`Kp = 2.00` on Plant 1 gives PID `OS = 1.90 %, ts = 2.15 s` versus P `OS = 52.89 %, ess = 0.3333` and PI `OS = 89.20 %, ts = 24.49 s`). In Tab 3 pure-P trials (`Ki = Kd = 0`), a Type-0 plant obeys `y_inf = Kp / (1 + Kp) < 1`, so pure P cannot reach unity steady state (`Kp = 2.0` gives `y_inf = 0.6667`, `ess = 0.3333`). Lowering the Tab 3 `Ku` input from the true marginal-stability gain (`5.0495`) to sub-critical capped `K_test <= Kp,ZN1 = 3.0342` cuts ZN2 PID overshoot sharply on Plant 1 (`Ku = 2.00 -> OS = 12.19 %, ts = 10.32 s`, `Ku = 1.80 -> OS = 6.47 %`, `Ku = 1.50 -> OS = 0.00 %`), and fine manual low-`Kp = 2.00` PID tuning reaches `OS = 0.94 %, ymax = 1.0094, tp = 2.920 s, tr = 1.428 s, ts = 2.29 s, ess = 0.0000` on Plant 1 (`2.00, 0.88, 1.88`) and `OS = 0.89 %, ymax = 1.0089, tp = 0.925 s, tr = 0.370 s, ts = 4.50 s, ess = 0.0000` on Plant 2 (`2.00, 2.40, 0.10`, or balanced `3.50, 4.40, 0.14` with `OS = 4.66 %, ts = 0.85 s`). Dead time `theta` governs ZN2 directly because `theta = 0` gives `Ku = infinity` on both plants while raising `theta` from `0.02 s` to `1.00 s` drops `Ku` monotonically (`25.04` to `0.62` on Plant 1 and `39.59` to `1.07` on Plant 2).
- **Resolution:** I backed up all 13 pre-Round-3 files to `Claude outputs/a3_r3_backup/` (pre-patch DOCX MD5 `39C48FF3457008D2645FB6237BA97984`, 73-page PDF MD5 `57E1FA6CEF629440F7F558CA0A279BC4`). In `Program/ZNModel.pas` (`1,063` lines, `34,084 B`, MD5 `5065C10E58BA6C82755F7DCBAFF220E7`), I added `TParamPreset`, `DefaultPreset` (line 809), `FormatPresetText` (line 825), and `ParsePresetText` (line 861) using portable `{$IFDEF FPC}` / `TFormatSettings.Invariant` formatting and `{$IFDEF UNICODE}` BOM handling without modifying any prior numerical routine (`C1..C9` bit-identical). In `Program/Unit1.dfm` (`94,817 B`, MD5 `67112FE0DB2EF443E1D24B3AE1E8D703`, verified by `checkdfm2.py` `objects 157 fields 157 pngs 0 depth 0 OK` and FPC RTL `ObjectTextToBinary` round-trip `bin=46720 B`) and `Program/Unit1.pas` (`1,589` lines, `51,986 B`, MD5 `18A674D311312CA8349A2C1079AED9A5`, `0` case-insensitive duplicate identifiers), I added `edtZN1Tp`/`lblZN1Tp` and `edtZN2Tp`/`lblZN2Tp` (`Peak Time tp (s)`), relabelled `Peak Value (ymax)` and `Steady-state error (ess)`, added `btnSaveParams` and `btnLoadParams` in `cardSettings` with `SaveDialogParams`/`OpenDialogParams`, `FLoadingPreset`, `PresetDataDir` (line 1392), `ApplyPreset` (line 1406), `btnSaveParamsClick` (line 1485), and `btnLoadParamsClick` (line 1558), and fixed `C_MAX_DT: Double = 0.05` (line 301). Extended `Program/Verification/TestZN.dpr` (`16,808 B`, MD5 `2278BC80F433359C1F4A0AAE4CC1D0F5`) with `CaseC10` (6 preset and `PeakTime` checks) and updated `TestZN_output.txt` (`77` CRLF lines, `6,013 B`, MD5 `747E2459EE0B40F90EAE187CFE2DE07E`, FPC 3.2.2 `-Mdelphi -O2 -CfSSE2` `0 warnings, 0 failures`, `C1..C9` byte-identical). Generated and round-trip verified 9 demo presets in `Assignment 3_Preliminary/Data/` (`01_p1_zn1_pid_baseline.txt` through `09_p2_opt_balanced_best.txt`, `9/9 PASS`). Rendered 300-DPI `Report/source/fig/fig_r3_sweeps_k_ku.png` (`943,839 B`, MD5 `F9D2FA3089FD44EC60BAC045CCD4884F`) and, after rebuilding `Program/Win32/Debug/Project1.exe` (`2026-12-16 13:17:50`, `18,143,627 B`) in RAD Studio Delphi 13 CE, captured four authentic `1906x1033` live GUI screenshots (`fig_r3_p1_zn1_gradual_pid_gui.png`, `fig_r3_p1_zn2_low_ku2_gui.png`, `fig_r3_p1_opt_lowkp2_gui.png`, `fig_r3_p2_opt_lowkp2_gui.png`, zero remaining processes) and visually verified all five PNGs. Using `Report/source/revisions/round2/patch_a3_r3_demo2.py` (`48,419 B`, MD5 `036FB2327011D935C31B9B2E807AAC98`), I patched the master DOCX strictly in place (`9,878,800 B`, MD5 `0B4F6724F55573451CEE79F522AB82A1`), proving all `383` pre-`REVISION` elements (`SHA-256 225fa6225aa33f43`) and all `53` `Section R.1` plus `Section R.2` elements (`SHA-256 5230f334fe3815d2`) 100 % byte-identical, appending `ISS-195` to `Table R.1` (`p. 60`), and appending `Section R.3` (`pp. 75` to `82`, `11 pt` TNR `Tables R.11..R.15`, `Fig. R.7`, and framed `Figures R.8..R.11`, zero split tables, zero wrapped filenames). Validated 15 XML/rels parts (`0` duplicate `[Content_Types].xml`, unique `wp:docPr` and `w14:paraId` IDs, `0` em or en dashes), exported `Report/*.pdf` via Microsoft Word 16.0 COM `OpenNoRepairDialog` (`82` pages, `87` tables, `33` inline shapes, `750` `OMath` objects, `11,040,553 B`, MD5 `31E22B90F4AA49DA2897951F2E16BFF5`, `0` repair warnings), rebuilt the gitignored local root `A3 Ziegler-Nichols PID Demo Handout.pdf` (`7` balanced pages including Page 7 Demo 3 Quick-Defence card, `493,920 B`, MD5 `AADFAD831643E3096D120B76E1F66C7E`, `57` live-verified `.pas` lines plus `Unit1.pas:301/701`, visually checked), updated `make_zip_a3.py` to pack `Data/*.txt`, rebuilt the clean root submission ZIP (`23` entries, `6,229,032 B`, MD5 `210481DEE61483282C95B0D3EC6B5715`), and updated `CHANGELOG.md`, `Assignment 3_Preliminary/README.md`, `round2/README.md`, and `.agents/handover/status/A3_status.md`.

### ISS-127 - Assignment 1: dedicated firing-frequency chart on Tab 4, explicit propagation axis equations on Tab 6, passive 4 mm 3D mesh trials, and Section R.4 (UI v4.9)

- **Source:** Follow-up refinement (2026-12-12) requesting explicit mathematical formulas on Tab 6 propagation Y-axis titles (`dt = t_j - t_(j-1)` and `dt = t - t0`), a dedicated firing-frequency chart against `Jin`, and passive 3D mesh documentation at `L = 4.0 mm` across both the Step current and Lecturer staircase Tab 1 APG protocols in `REVISION`.
- **Analysis:** Previously, Tab 4 combined steady inter-pulse interval and firing frequency onto a single dual-axis chart, while Tab 6 Y-axis titles omitted the explicit difference definitions. Extending the passive RC cable (`a = 50 um`, `h = 0.40 mm`, `lambda = 3.229 mm`, explicit FTCS `r = 0.4414`) from `L = 2.0 mm` (`76.1 %` retention) to `L = 4.0 mm` (`L / lambda = 1.24`, `11` nodes) makes electrotonic attenuation clearly visible across the ridges of the Tab 5 `3D mesh` (`35.26` to `-28.57 mV`, `39.4 %` retention under Step current and `34.06` to `-29.09 mV`, `39.3 %` under Lecturer staircase).
- **Resolution:** I backed up all pre-round-2e files to `Claude outputs/a1_r2e_backup/`. Keeping `Program/HHModel.pas` numerically untouched, I upgraded `Unit1.dfm` and `Unit1.pas` to `UI v4.9` (`18` TeeCharts), splitting Tab 4 top row via `gpISITop` into side-by-side `chtISI` and dedicated `chtISIFreq` (`Firing frequency f = 1000 / ISI vs Jin`, rising from `58.33` to `120.11 Hz` before block at `-55 uA/cm2`) and adding explicit `dt` formulas to `chtDelaySeg` and `chtDelayCum`. After rebuilding in Delphi 13 CE, I captured eight authentic `1906x1033` screenshots (`fig2_r2e_gui_tab4_cf_freq.png`, `tab1_step.png`, `tab5_mesh_step_4mm.png`, `tab6_prop_step_4mm.png`, `tab1_staircase.png`, `tab5_mesh_stair_4mm.png`, `tab6_prop_stair_4mm.png`, `tab6_prop_step_4mm_both.png`), patched the master DOCX in place via `Report/source/revisions/round2/rev2e_patch_r2e.py` (`53,156 B`, MD5 `63F32CC13125ED97D85B0CC81D55ACC6`, appending `ISS-127` to `Table R.1` and adding `Section R.4` with `11 pt` `Tables R.7` to `R.9` and framed `Figures R.11` to `R.18`), exported the `96`-page PDF via Word 16.0 COM (`0` repair warnings), and updated the 6-page Demo Handout PDF.

### ISS-128 - Assignment 1: Demo 2 revisions (full-axon passive 10 mm red 3D mesh, Tab 6 six-node stacked charts, dense 26/51-node Tab 7 sweeps, dimmed Tab 5 pulse rows, Section R.5, and 6-page Demo Handout, UI v5.2)

- **Source:** Second live demonstration feedback (2026-12-14 and 2026-12-16) requesting: (1) full-axon passive 3D mesh matching the reference `HH Simulation` slide 11 layout and synchronized with the three propagation charts (`t(x)`, `dt(x)`, `v(x)`), (2) six dedicated stacked per-`dx` node charts alongside the 3D mesh, (3) denser multi-node curves matching the full 3D axon span, (4) complete removal of every delay or lag string across all visible UI titles and axes, (5) dimming inactive Tab 5 pulse-only rows to around `40 %` contrast when Tab 1 APG drives `x = 0` while restoring editability on mode change, and (6) documenting Tab 1 `t_off` and `Jin` variations together with propagation-speed `dt` tightening and non-uniform Wave 1 versus Wave 2..N peak heights in `Section R.5`.
- **Analysis:** On a passive RC cable (`a = 50 um`, `Ri = 35.4 ohm.cm`, `Cm = 1 uF/cm2`, `gm = 0.6773 mS/cm2`, `D = 0.07062 cm2/ms`, `lambda = 3.229 mm`), setting the default cable to `L = 10.0 mm` with `h = dx = 0.40 mm` and `k = 0.01 ms` (`26` nodes, `25` segments, FTCS `r = 0.4414 <= 0.5`, `L / lambda = 3.10`) resolves full electrotonic decay (`35.26` down to `-65.05 mV`, `4.7 %` retention) across both the red 3D mesh and all 26 propagation points while enabling dense 51-node sweeps at `L = 20 mm` (`v_reg = 4.69 m/s`) and `L = 50 mm` (`a = 238 um`, `v_reg = 10.34 m/s`). Enlarging axon radius `a` from `5` to `50` and `238 um` raises `D` proportionally and compresses per-millimeter `dt/mm` from `0.81` to `0.23` and `0.097 ms/mm` so peaks advance faster rightward, while sealed-end reflection (`dv/dx = 0`) compresses terminal `dt_seg` down to `0.0112 ms` (`v_end = 35.58 m/s` at `10 mm`, `67.85 m/s` at `50 mm`). Non-uniform spike peak heights over time (`35.26` vs `25.85 mV` at `-10 uA/cm2`, `36.65` vs `18.55 mV` at `-25 uA/cm2`, `37.49` vs `11.26 mV` at `-40 uA/cm2`) arise from relative refractoriness at `x = 0` (incomplete `h` recovery and elevated `n`) and propagate linearly down every passive node strip. Finally, when `Excitation = APG waveform (tab 1)` enforces `v[0,n] = V_APG(t_n)`, the five pulse-only rows in `vleAPP` (`Stimulus Jin`, `Stimulus duration`, `Stimulated length`, `Number of current pulses`, `Pulse interval`) are bypassed by `SimulateCable`, so dimming and locking them prevents confusing no-op edits without removing them from the form.
- **Resolution:** I backed up all nine pre-round-2f files to `Claude outputs/a1_r2f_backup/` (Master DOCX MD5 `9EE7C44CCAF411E0ED5A0A0FFDA70C2D`, 96-page PDF MD5 `0872A5A1076031D705BAF18D3F2E3292`). In `Program/HHModel.pas` (`1,340` lines, `44,467 B`, MD5 `3F9D9C672242766CC631D0E9105DF373`), I extended `ChooseCableDxSweepMm` (line 891) with exact-divisor grids for `L = 10 mm` (`0.40, 0.50, 1.00, 2.00 mm` FTCS plus `0.20 mm` CN) and `L = 20 mm` (`0.40, 0.50, 1.00, 2.00, 4.00 mm` FTCS plus `0.20 mm` CN). Extended `Program/Verification/TestHH.dpr` (`204` lines, MD5 `EBC377FF47B5E9DC88CA41C8E98C9A2C`), regenerated the `93`-line CRLF `TestHH_output.txt` (`5,647 B`, MD5 `6B66D58FBEC96CCD4D5AF38266000B89`, `82/82` prior lines bit-exact, FPC 3.2.2 `-O2` x87 equal to `-CfSSE2`), and extended `crosscheck.py` (`310` lines, MD5 `6AD3661F56A866A275522FC19F7D9309`, `53/53 PASS`, max `|dt_peak|` error `0.00030 ms`). In `Program/Unit1.dfm` (`1,073,983 B`, `16,396` lines, MD5 `D87E40B6BF07404401CF8EF1BCAEABC7`, verified by `checkdfm_strict.py` `nodes=237` with zero new issues and FPC RTL `ObjectTextToBinary` round-trip `DFM_RTL_OK`) and `Program/Unit1.pas` (`4,478` lines, `157,298 B`, MD5 `579934D69AECD964D4339C5A6DA3B4EB`, pure ASCII, zero duplicate identifiers, zero visible delay or lag strings), I upgraded to `UI v5.2` (`8` tabs, `24` TeeCharts, `73` series): set default passive cable to `L = 10.0 mm` (`26` nodes, `a = 50 um`, `dx = 0.40 mm`) with vivid red full-axon `DrawMesh` (line 3945, `RGB(216, 30, 30)`, `Azimuth 30`, `Elevation 45`, `C_MAX_NODES = 65`, `C_MAX_FRAMES = 180`), added Tab 6 (`6. APP Nodes (6x dx)`, `tsAPPNodes`) with six stacked auto-scaled red TeeCharts (`chtNode1..6`, `PlotNodeStrips` line 2624, `cmbNodesModeChange` line 2669) beside full-height `pbNodes3D`, shifted propagation sweeps to Tab 7 (`10`, `20`, `50`, `2 mm`, and 5-node presets, `Both` mode default on startup), and added dynamic row dimming (`IsAPPParamActive` line 1217, `UpdateAPPEditorState` line 1230, `rgAPPModeClick` line 1246, `vleAPPDrawCell` line 1253). After rebuilding `Program/Win32/Debug/Project1.exe` (`2026-12-16 14:06:54`, `21,576,367 B`) in RAD Studio Delphi 13 CE, I captured eight authentic `1906x1033` screenshots (`fig2_r2f_gui_tab5_10mm_mesh.png`, `tab6_nodes_full10.png`, `tab6_nodes_consec.png`, `tab7_prop_10mm_both.png`, `tab7_prop_10mm_cum.png`, `tab6_nodes_toff25_j25.png`, `tab7_prop_20mm_51pts.png`, `tab7_prop_50mm_fast.png`, `ERROR_LOG_DELTA=0`, zero processes remaining) and visually inspected every PNG. Using `Report/source/revisions/round2/rev2f_patch_r2f.py` (`1,004` lines, `54,843 B`, MD5 `35D57E48F8F37D850C0314D79C6B9F42`), I patched the master DOCX strictly in place (`7,614,456 B`, MD5 `93212F16257C4C42B17B8401248DE485`), regenerating the five modified Section 2.2 listings (`ApplyAPPPreset`, `btnPresetLecturerClick`, `btnRunAPPClick`, `PlotCable`, `ReportCable`) and remapping all other lines (`1,575` lines verified with zero mismatches), proving all `303` untouched pre-`REVISION` blocks and all `71` `Section R.1` to `R.4` elements byte-for-byte identical, appending `ISS-128` to `Table R.1`, and appending `Section R.5` (`11 pt` TNR `Tables R.10` to `R.12` and framed `Figures R.19` to `R.26`). Exported `Report/*.pdf` via Word 16.0 COM `OpenNoRepairDialog` (`104` pages, `77` tables, `56` inline shapes, `546` `OMath` objects, `10,152,386 B`, MD5 `CFAC7DFD2CBB2AF2817CAFBCF1AD4344`, `0` repair warnings, `WINWORD_NEW_LEAKED=0`) and rebuilt the gitignored local root `A1 HH Model Demo Handout.pdf` (`6` balanced pages including Page 6 Demo 2 targeted script, `16` tables, `267,178 B`, MD5 `A51E550507BC5EEF2A93585922939496`, `61` live-verified `.pas` line numbers, zero backticks, zero stray asterisks, zero em or en dashes). Visually inspected cover page 1, `Table R.1` continuation, all `Section R.5` pages (`97` to `104`), and all six handout pages via `pdftoppm`.

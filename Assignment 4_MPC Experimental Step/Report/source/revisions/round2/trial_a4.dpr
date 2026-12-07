program trial_a4;

{
  Round 2 numerical trial driver for Assignment 4 (MPC Experimental Steps).
  Compiles against the unmodified numerical unit Program/MPCModel.pas and
  writes all trial CSV datasets plus a full-precision matrix summary text
  file under Report/source/data/ (gitignored).

  Usage:
    fpc -O2 -Fu../../../Program -FU<tmp> -FE<tmp> trial_a4.dpr
    trial_a4 <out_dir>
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, MPCModel;

var
  GOutDir: string;
  GRngState: QWord = 20261207;
  GHasSpare: Boolean = False;
  GSpare: Double = 0.0;
  GSummary: TextFile;

procedure SeedRng(ASeed: QWord);
begin
  GRngState := ASeed;
  GHasSpare := False;
  GSpare := 0.0;
end;

{ SplitMix64-style deterministic PRNG in (0, 1) for reproducible Gaussian noise. }
function NextUniform: Double;
var
  LZ: QWord;
begin
  GRngState := GRngState + QWord($9E3779B97F4A7C15);
  LZ := GRngState;
  LZ := (LZ xor (LZ shr 30)) * QWord($BF58476D1CE4E5B9);
  LZ := (LZ xor (LZ shr 27)) * QWord($94D049BB133111EB);
  LZ := LZ xor (LZ shr 31);
  Result := ((LZ shr 11) + 0.5) / 9007199254740992.0; { 2^53 }
end;

function NextGauss: Double;
var
  LU1, LU2, LR, LTheta: Double;
begin
  if GHasSpare then
  begin
    GHasSpare := False;
    Exit(GSpare);
  end;
  LU1 := NextUniform;
  LU2 := NextUniform;
  LR := Sqrt(-2.0 * Ln(LU1));
  LTheta := 2.0 * Pi * LU2;
  GSpare := LR * Sin(LTheta);
  GHasSpare := True;
  Result := LR * Cos(LTheta);
end;

function JoinCsv(const AItems: array of string): string;
var
  LI: Integer;
begin
  Result := '';
  for LI := 0 to High(AItems) do
  begin
    if LI > 0 then
      Result := Result + ',';
    Result := Result + AItems[LI];
  end;
end;

function S15(AV: Double): string;
begin
  Result := FmtG(AV, 15);
end;

function S12(AV: Double): string;
begin
  Result := FmtG(AV, 12);
end;

function S10(AV: Double): string;
begin
  Result := FmtG(AV, 10);
end;

procedure DumpMatrix(const ALabel: string; const AM: TMatrix; ADigits: Integer = 15);
var
  LI, LJ: Integer;
  LLine: string;
begin
  Writeln(GSummary, ALabel, ' (', MatRows(AM), 'x', MatCols(AM), '):');
  for LI := 0 to MatRows(AM) - 1 do
  begin
    LLine := '  ';
    for LJ := 0 to MatCols(AM) - 1 do
    begin
      if LJ > 0 then
        LLine := LLine + '  |  ';
      LLine := LLine + FmtG(AM[LI][LJ], ADigits);
    end;
    Writeln(GSummary, LLine);
  end;
end;

procedure DumpEig(const ALabel: string; const AZ: TComplexArray);
var
  LI: Integer;
begin
  Write(GSummary, ALabel, ': ');
  for LI := 0 to High(AZ) do
  begin
    if LI > 0 then
      Write(GSummary, '; ');
    Write(GSummary, ComplexToText(AZ[LI], 15), ' (|z|=', S15(CAbs(AZ[LI])),
      ', ang=', S15(ArcTan2(AZ[LI].Im, AZ[LI].Re)), ')');
  end;
  Writeln(GSummary);
end;

function VecRmse(const AA, AB: TVector; AStart: Integer = 0): Double;
var
  LI, LN: Integer;
  LSum: Double;
begin
  LSum := 0.0;
  LN := 0;
  for LI := AStart to Min(High(AA), High(AB)) do
  begin
    LSum := LSum + Sqr(AA[LI] - AB[LI]);
    Inc(LN);
  end;
  if LN = 0 then
    Result := 0.0
  else
    Result := Sqrt(LSum / LN);
end;

function VecMaxAbs(const AA, AB: TVector; AStart: Integer = 0): Double;
var
  LI: Integer;
begin
  Result := 0.0;
  for LI := AStart to Min(High(AA), High(AB)) do
    Result := Max(Result, Abs(AA[LI] - AB[LI]));
end;

function DcGain(const AD: TStateModel): Double;
var
  LN: Integer;
begin
  LN := ModelOrder(AD);
  Result := MatMul(MatMul(AD.C, MatInverse(MatSub(MatIdentity(LN), AD.A))), AD.B)[0][0] + AD.D[0][0];
end;

procedure RunProblem1;
const
  CTSys1: array[0..7] of Double = (0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05, 0.1, 0.2);
  CTSys2: array[0..8] of Double = (0.0002, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5);
  CMethodTags: array[TDiscreteMethod] of string = ('lecture', 'standard', 'zoh');
var
  LM1, LM2, LD: TStateModel;
  LMethod: TDiscreteMethod;
  LI, LK, LN: Integer;
  LT, LRelStep, LRelImp, LMaxErrS, LMaxErrI, LPeakS, LAng, LOmegaD, LWarpRel, LFac: Double;
  LRStep, LRImp, LExS, LExI, LRLec, LRStd, LRZoh: TResponse;
  LZ: TComplexArray;
  LF: TextFile;
  LImA, LInv, LIpA: TMatrix;
begin
  LM1 := ModelP1System1;
  LM2 := ModelP1System2;

  Writeln(GSummary, '=== PROBLEM 1 FULL MATRICES ===');
  { Intermediate steps for worked exam derivation of System 1 at T = 0.001 s }
  LImA := MatSub(MatIdentity(3), MatScale(LM1.A, 0.0005));
  LIpA := MatAdd(MatIdentity(3), MatScale(LM1.A, 0.0005));
  LInv := MatInverse(LImA);
  DumpMatrix('Sys1 I - (T/2)A (T=0.001)', LImA, 15);
  DumpMatrix('Sys1 (I - (T/2)A)^-1 (T=0.001)', LInv, 15);
  DumpMatrix('Sys1 I + (T/2)A (T=0.001)', LIpA, 15);
  Writeln(GSummary, 'Sys1 det(I - (T/2)A) = ', S15(MatDet(LImA)));
  DumpMatrix('Sys1 (I - (T/2)A)^-1 B (T=0.001)', MatMul(LInv, LM1.B), 15);

  for LMethod := dmLecture to dmZOH do
  begin
    LD := Discretise(LM1, 0.001, LMethod);
    Writeln(GSummary, '--- Sys1 T=0.001 ', CMethodTags[LMethod], ' ---');
    DumpMatrix('Ad', LD.A, 15);
    DumpMatrix('Bd', LD.B, 15);
    DumpMatrix('Cd', LD.C, 15);
    DumpEig('eig(Ad)', Eigenvalues(LD.A));
  end;

  { System 2 intermediate and full matrices at T=0.001 and T=0.1 }
  LImA := MatSub(MatIdentity(2), MatScale(LM2.A, 0.0005));
  LInv := MatInverse(LImA);
  DumpMatrix('Sys2 I - (T/2)A (T=0.001)', LImA, 15);
  DumpMatrix('Sys2 (I - (T/2)A)^-1 (T=0.001)', LInv, 15);
  Writeln(GSummary, 'Sys2 det(I - (T/2)A) = ', S15(MatDet(LImA)));

  for LMethod := dmLecture to dmZOH do
  begin
    LD := Discretise(LM2, 0.001, LMethod);
    Writeln(GSummary, '--- Sys2 T=0.001 ', CMethodTags[LMethod], ' ---');
    DumpMatrix('Ad', LD.A, 15);
    DumpMatrix('Bd', LD.B, 15);
    DumpEig('eig(Ad)', Eigenvalues(LD.A));
  end;
  for LMethod := dmLecture to dmZOH do
  begin
    LD := Discretise(LM2, 0.1, LMethod);
    Writeln(GSummary, '--- Sys2 T=0.1 ', CMethodTags[LMethod], ' ---');
    DumpMatrix('Ad', LD.A, 15);
    DumpMatrix('Bd', LD.B, 15);
    DumpEig('eig(Ad)', Eigenvalues(LD.A));
  end;

  { Singularity edge-case tests }
  Writeln(GSummary, '--- Singularity checks ---');
  try
    Discretise(LM1, 1.0, dmTustin);
    Writeln(GSummary, 'Sys1 T=1.0 standard: UNEXPECTED SUCCESS');
  except
    on E: EMPCError do
      Writeln(GSummary, 'Sys1 T=1.0 standard rejected: ', E.Message);
  end;
  try
    Discretise(LM2, 2.0, dmLecture);
    Writeln(GSummary, 'Sys2 T=2.0 lecture: UNEXPECTED SUCCESS');
  except
    on E: EMPCError do
      Writeln(GSummary, 'Sys2 T=2.0 lecture rejected: ', E.Message);
  end;

  { Sweep T for System 1 (t_end = 3.0 s) }
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p1_tsweep_sys1.csv');
  Rewrite(LF);
  Writeln(LF, 'T_s,method,N,gain_factor,z_max,y_step_3s,y_step_exact_3s,rel_err_step_3s,y_pulse_area1_3s,y_pulse_unit_3s,y_imp_exact_3s,rel_err_imp_3s');
  for LI := 0 to High(CTSys1) do
  begin
    LT := CTSys1[LI];
    LN := Round(3.0 / LT);
    LExS := ExactSampled(LM1, LN, LT, ikStep, 1.0);
    LExI := ExactSampled(LM1, LN, LT, ikPulse, 1.0);
    for LMethod := dmLecture to dmZOH do
    begin
      LD := Discretise(LM1, LT, LMethod);
      LZ := Eigenvalues(LD.A);
      LRStep := Simulate(LD, LN, LT, ikStep, 1.0);
      LRImp := Simulate(LD, LN, LT, ikPulse, 1.0 / LT);
      if LMethod = dmLecture then
        LFac := 1.0 / (1.0 - 0.5 * LT)
      else
        LFac := 1.0;
      LRelStep := Abs(LRStep.Y[LN] - LExS.Y[LN]) / Abs(LExS.Y[LN]);
      LRelImp := Abs(LRImp.Y[LN] - LExI.Y[LN]) / Abs(LExI.Y[LN]);
      Writeln(LF, JoinCsv([
        S10(LT), CMethodTags[LMethod], IntToStr(LN), S10(LFac), S15(LZ[0].Re),
        S15(LRStep.Y[LN]), S15(LExS.Y[LN]), S10(LRelStep),
        S15(LRImp.Y[LN]), S15(LRImp.Y[LN] * LT), S15(LExI.Y[LN]), S10(LRelImp)
      ]));
    end;
  end;
  CloseFile(LF);

  { Sweep T for System 2 (t_end = 10.0 s) }
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p1_tsweep_sys2.csv');
  Rewrite(LF);
  Writeln(LF, 'T_s,method,N,gain_factor,abs_z_minus_1,angle_rad,omega_T,omega_d,warp_rel_err,step_peak,max_err_step,rmse_step,max_err_imp_k1,g1_unit_pulse');
  for LI := 0 to High(CTSys2) do
  begin
    LT := CTSys2[LI];
    LN := Round(10.0 / LT);
    LExS := ExactSampled(LM2, LN, LT, ikStep, 1.0);
    LExI := ExactSampled(LM2, LN, LT, ikPulse, 1.0);
    for LMethod := dmLecture to dmZOH do
    begin
      LD := Discretise(LM2, LT, LMethod);
      LZ := Eigenvalues(LD.A);
      LAng := Abs(ArcTan2(LZ[0].Im, LZ[0].Re));
      LOmegaD := LAng / LT;
      LWarpRel := (LOmegaD - 2.0) / 2.0;
      LRStep := Simulate(LD, LN, LT, ikStep, 1.0);
      LRImp := Simulate(LD, LN, LT, ikPulse, 1.0 / LT);
      if LMethod = dmLecture then
        LFac := 1.0 / (1.0 - 0.5 * LT)
      else
        LFac := 1.0;
      LPeakS := MaxValue(LRStep.Y);
      LMaxErrS := VecMaxAbs(LRStep.Y, LExS.Y, 0);
      LMaxErrI := VecMaxAbs(LRImp.Y, LExI.Y, 1);
      Writeln(LF, JoinCsv([
        S10(LT), CMethodTags[LMethod], IntToStr(LN), S10(LFac), S10(CAbs(LZ[0]) - 1.0),
        S15(LAng), S10(2.0 * LT), S15(LOmegaD), S10(LWarpRel),
        S15(LPeakS), S10(LMaxErrS), S10(VecRmse(LRStep.Y, LExS.Y, 0)),
        S10(LMaxErrI), S15(LRImp.Y[1] * LT)
      ]));
    end;
  end;
  CloseFile(LF);

  { System 2 waveform comparison at T = 0.1 s (visible gain + frequency warping) }
  LT := 0.1;
  LN := 100;
  LRLec := Simulate(Discretise(LM2, LT, dmLecture), LN, LT, ikStep, 1.0);
  LRStd := Simulate(Discretise(LM2, LT, dmTustin), LN, LT, ikStep, 1.0);
  LRZoh := Simulate(Discretise(LM2, LT, dmZOH), LN, LT, ikStep, 1.0);
  LExS := ExactSampled(LM2, LN, LT, ikStep, 1.0);
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p1_sys2_wave_T01.csv');
  Rewrite(LF);
  Writeln(LF, 't_s,step_lecture,step_standard,step_zoh,step_exact');
  for LK := 0 to LN do
    Writeln(LF, JoinCsv([S10(LK * LT), S15(LRLec.Y[LK]), S15(LRStd.Y[LK]), S15(LRZoh.Y[LK]), S15(LExS.Y[LK])]));
  CloseFile(LF);

  { Also System 2 waveform at T = 0.2 s for clearer phase lag illustration }
  LT := 0.2;
  LN := 50;
  LRLec := Simulate(Discretise(LM2, LT, dmLecture), LN, LT, ikStep, 1.0);
  LRStd := Simulate(Discretise(LM2, LT, dmTustin), LN, LT, ikStep, 1.0);
  LRZoh := Simulate(Discretise(LM2, LT, dmZOH), LN, LT, ikStep, 1.0);
  LExS := ExactSampled(LM2, LN, LT, ikStep, 1.0);
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p1_sys2_wave_T02.csv');
  Rewrite(LF);
  Writeln(LF, 't_s,step_lecture,step_standard,step_zoh,step_exact');
  for LK := 0 to LN do
    Writeln(LF, JoinCsv([S10(LK * LT), S15(LRLec.Y[LK]), S15(LRStd.Y[LK]), S15(LRZoh.Y[LK]), S15(LExS.Y[LK])]));
  CloseFile(LF);
end;

procedure RunProblem2;
const
  CMethodTags: array[TDiscreteMethod] of string = ('lecture', 'standard', 'zoh');
  CTVals: array[0..4] of Double = (0.02, 0.05, 0.1, 0.2, 0.5);
  CHRows: array[0..10] of Integer = (2, 3, 4, 6, 8, 12, 16, 4, 6, 4, 8);
  CHCols: array[0..10] of Integer = (2, 3, 4, 6, 8, 12, 16, 6, 4, 8, 4);
  CNoise: array[0..8] of Double = (0.0, 1e-6, 1e-5, 1e-4, 5e-4, 1e-3, 5e-3, 1e-2, 5e-2);
  CNoiseSizes: array[0..3] of Integer = (4, 8, 12, 16);
var
  LP, LD, LPlant: TStateModel;
  LMethod: TDiscreteMethod;
  LS, LSNoisy, LN1e3, LN1e2: TVector;
  LHK, LHKF, LH1, LH2, LH3, LH4, LH5: THoKalman;
  LZ: TComplexArray;
  LSvd3: TSVD;
  LA3: TMatrix;
  LF, LFsv, LFw, LFmc: TextFile;
  LI, LJ, LK, LR, LC, LOrd, LTrial, LAuto1, LAuto2, LAuto3, LValidMc: Integer;
  LT, LSig, LPoleErr, LRmseClean, LMaxClean, LRmseNoisy, LRatio23: Double;
  LMcPoleSum, LMcPoleSq, LMcRmseSum, LMcRmseSq, LMcMaxSum, LMcSig3Sum: Double;
  LName: string;
  LReStr, LImStr: string;

  function CountOrder(const ASig: TVector; ATol: Double): Integer;
  var
    LIi: Integer;
  begin
    Result := 0;
    if (Length(ASig) = 0) or (ASig[0] <= 0) then
      Exit;
    for LIi := 0 to High(ASig) do
      if ASig[LIi] > ATol * ASig[0] then
        Inc(Result);
  end;

  function PairPoleErr(const AZ, ARef: TComplexArray): Double;
  var
    LD1, LD2: Double;
  begin
    if (Length(AZ) < 2) or (Length(ARef) < 2) then
      Exit(NaN);
    LD1 := Max(Hypot(AZ[0].Re - ARef[0].Re, AZ[0].Im - ARef[0].Im),
               Hypot(AZ[1].Re - ARef[1].Re, AZ[1].Im - ARef[1].Im));
    LD2 := Max(Hypot(AZ[0].Re - ARef[1].Re, AZ[0].Im - ARef[1].Im),
               Hypot(AZ[1].Re - ARef[0].Re, AZ[1].Im - ARef[0].Im));
    Result := Min(LD1, LD2);
  end;

begin
  Writeln(GSummary, '');
  Writeln(GSummary, '=== PROBLEM 2 FULL MATRICES (DEFAULT: T=0.1, N=40, H4x4) ===');
  { train1.dat SVD reference check }
  LA3 := MatFromArray(3, 3, [-6, 3, 4, 4, 5, 1, 1, 1, 1]);
  LSvd3 := SVDJacobi(LA3);
  Writeln(GSummary, 'train1.dat Jacobi sweeps = ', LSvd3.Sweeps);
  Writeln(GSummary, 'train1.dat sigma = ', S15(LSvd3.S[0]), ', ', S15(LSvd3.S[1]), ', ', S15(LSvd3.S[2]));
  DumpMatrix('train1.dat U', LSvd3.U, 10);
  DumpMatrix('train1.dat V', LSvd3.V, 10);

  LP := ModelP2Plant;
  for LMethod := dmLecture to dmZOH do
  begin
    LD := Discretise(LP, 0.1, LMethod);
    LS := StepData(LP, 0.1, LMethod, 40);
    LHK := HoKalman(LS, 4, 4, 0, 1e-8);
    Writeln(GSummary, '--- P2 ', CMethodTags[LMethod], ' T=0.1 N=40 H4x4 (DC=', S15(DcGain(LD)), ', sweeps=', LHK.SVD.Sweeps, ') ---');
    if LMethod = dmLecture then
    begin
      Writeln(GSummary, 'S(0..10) and g(0..10):');
      for LK := 0 to 10 do
        Writeln(GSummary, '  k=', LK, '  S=', S15(LHK.Data[LK]), '  g=', S15(LHK.G[LK]));
      DumpMatrix('Analytic Ad', LD.A, 15);
      DumpMatrix('Analytic Bd', LD.B, 15);
      DumpMatrix('H (4x4)', LHK.H, 10);
      DumpMatrix('H_up (4x4)', LHK.HUp, 10);
      DumpMatrix('U (4x4)', LHK.SVD.U, 10);
      Writeln(GSummary, 'sigma = ', S15(LHK.SVD.S[0]), ', ', S15(LHK.SVD.S[1]), ', ', S15(LHK.SVD.S[2]), ', ', S15(LHK.SVD.S[3]));
      DumpMatrix('V (4x4)', LHK.SVD.V, 10);
      DumpMatrix('Ok (4x2)', LHK.Obs, 10);
      DumpMatrix('Cl (2x4)', LHK.Ctr, 10);
    end;
    DumpMatrix('A_hat', LHK.Model.A, 15);
    DumpMatrix('B_hat', LHK.Model.B, 15);
    DumpMatrix('C_hat', LHK.Model.C, 15);
    DumpMatrix('D_hat', LHK.Model.D, 15);
    DumpEig('eig(A_hat)', LHK.Eig);
    Writeln(GSummary, 'max_step_err = ', S10(LHK.MaxStepError));
  end;

  { T1: Method x T sweep (N=60, H4x4) }
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p2_methods_T.csv');
  Rewrite(LF);
  Writeln(LF, 'T_s,method,N,dc_gain,sigma1,sigma2,sigma3,sigma4,sweeps,order,A11,A12,A21,A22,B1,B2,C1,C2,eig_re,eig_im,eig_abs,eig_err,max_step_err');
  for LI := 0 to High(CTVals) do
  begin
    LT := CTVals[LI];
    for LMethod := dmLecture to dmZOH do
    begin
      LD := Discretise(LP, LT, LMethod);
      LZ := Eigenvalues(LD.A);
      LS := StepData(LP, LT, LMethod, 60);
      LHK := HoKalman(LS, 4, 4, 0, 1e-8);
      Writeln(LF, JoinCsv([
        S10(LT), CMethodTags[LMethod], '60', S10(DcGain(LD)),
        S10(LHK.SVD.S[0]), S10(LHK.SVD.S[1]), S10(LHK.SVD.S[2]), S10(LHK.SVD.S[3]),
        IntToStr(LHK.SVD.Sweeps), IntToStr(LHK.Order),
        S10(LHK.Model.A[0][0]), S10(LHK.Model.A[0][1]), S10(LHK.Model.A[1][0]), S10(LHK.Model.A[1][1]),
        S10(LHK.Model.B[0][0]), S10(LHK.Model.B[1][0]),
        S10(LHK.Model.C[0][0]), S10(LHK.Model.C[0][1]),
        S15(LHK.Eig[0].Re), S15(Abs(LHK.Eig[0].Im)), S15(CAbs(LHK.Eig[0])),
        S10(PairPoleErr(LHK.Eig, LZ)), S10(LHK.MaxStepError)
      ]));
    end;
  end;
  CloseFile(LF);

  { T2: Hankel size & shape (square + rectangular) and forced order (N=60, T=0.1, lecture) }
  LS := StepData(LP, 0.1, dmLecture, 60);
  LD := Discretise(LP, 0.1, dmLecture);
  LZ := Eigenvalues(LD.A);
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p2_hankel_size.csv');
  Rewrite(LF);
  Writeln(LF, 'k,l,shape,sweeps,order,sigma1,sigma2,sigma3,sigma4,A11,A12,A21,A22,B1,B2,C1,C2,eig_err,max_step_err');
  for LI := 0 to High(CHRows) do
  begin
    LR := CHRows[LI];
    LC := CHCols[LI];
    LHK := HoKalman(LS, LR, LC, 0, 1e-8);
    if LR = LC then LName := 'square'
    else if LR > LC then LName := 'tall'
    else LName := 'wide';
    if Length(LHK.SVD.S) >= 3 then LReStr := S10(LHK.SVD.S[2]) else LReStr := '';
    if Length(LHK.SVD.S) >= 4 then LImStr := S10(LHK.SVD.S[3]) else LImStr := '';
    Writeln(LF, JoinCsv([
      IntToStr(LR), IntToStr(LC), LName, IntToStr(LHK.SVD.Sweeps), IntToStr(LHK.Order),
      S10(LHK.SVD.S[0]), S10(LHK.SVD.S[1]), LReStr, LImStr,
      S10(LHK.Model.A[0][0]), S10(LHK.Model.A[0][1]), S10(LHK.Model.A[1][0]), S10(LHK.Model.A[1][1]),
      S10(LHK.Model.B[0][0]), S10(LHK.Model.B[1][0]),
      S10(LHK.Model.C[0][0]), S10(LHK.Model.C[0][1]),
      S10(PairPoleErr(LHK.Eig, LZ)), S10(LHK.MaxStepError)
    ]));
  end;
  CloseFile(LF);

  { Forced order n = 1, 2, 3, 4 on clean H4x4 (N=40) }
  LS := StepData(LP, 0.1, dmLecture, 40);
  Writeln(GSummary, '--- P2 Forced order on clean H4x4 (T=0.1, N=40, lecture) ---');
  for LOrd := 1 to 4 do
  begin
    LHKF := HoKalman(LS, 4, 4, LOrd, 1e-8);
    if LHKF.Ok then
    begin
      Writeln(GSummary, '  n=', LOrd, ' OK: max_step_err=', S10(LHKF.MaxStepError),
        ' rmse=', S10(VecRmse(LHKF.ModelStep, LS)));
      DumpMatrix('    A', LHKF.Model.A, 10);
      DumpEig('    eig', LHKF.Eig);
    end
    else
      Writeln(GSummary, '  n=', LOrd, ' REJECTED: ', LHKF.Reason);
  end;

  { T3: Alternative continuous plants (T=0.1, N=60, H6x6, ZOH and Lecture) }
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p2_plants.csv');
  Rewrite(LF);
  Writeln(LF, 'plant,true_order,method,T_s,id_order,sweeps,sigma1,sigma2,sigma3,sigma4,max_step_err,eigs_identified,eigs_analytic');
  for LI := 0 to 4 do
  begin
    case LI of
      0: begin
           LName := 'Underdamped (a1=0.5 a0=1)';
           LPlant := ModelP2Plant;
         end;
      1: begin
           LName := 'Undamped P1-Sys2 (w=2 y=xdot)';
           LPlant := ModelP1System2;
         end;
      2: begin
           LName := 'Critically damped (a1=2 a0=1)';
           LPlant.A := MatFromArray(2, 2, [0, 1, -1, -2]);
           LPlant.B := MatFromArray(2, 1, [0, 1]);
           LPlant.C := MatFromArray(1, 2, [1, 0]);
           LPlant.D := MatFromArray(1, 1, [0]);
         end;
      3: begin
           LName := 'Overdamped (a1=3 a0=2)';
           LPlant.A := MatFromArray(2, 2, [0, 1, -2, -3]);
           LPlant.B := MatFromArray(2, 1, [0, 1]);
           LPlant.C := MatFromArray(1, 2, [1, 0]);
           LPlant.D := MatFromArray(1, 1, [0]);
         end;
      4: begin
           LName := 'Third-order (s=-1 -2 -3)';
           LPlant.A := MatFromArray(3, 3, [0, 1, 0, 0, 0, 1, -6, -11, -6]);
           LPlant.B := MatFromArray(3, 1, [0, 0, 6]);
           LPlant.C := MatFromArray(1, 3, [1, 0, 0]);
           LPlant.D := MatFromArray(1, 1, [0]);
         end;
    end;
    for LMethod := dmLecture to dmZOH do
    begin
      if LMethod = dmTustin then Continue;
      LD := Discretise(LPlant, 0.1, LMethod);
      LZ := Eigenvalues(LD.A);
      LS := StepData(LPlant, 0.1, LMethod, 60);
      LHK := HoKalman(LS, 6, 6, 0, 1e-8);
      LReStr := '';
      for LK := 0 to High(LHK.Eig) do
      begin
        if LK > 0 then LReStr := LReStr + ' ; ';
        LReStr := LReStr + ComplexToText(LHK.Eig[LK], 7);
      end;
      LImStr := '';
      for LK := 0 to High(LZ) do
      begin
        if LK > 0 then LImStr := LImStr + ' ; ';
        LImStr := LImStr + ComplexToText(LZ[LK], 7);
      end;
      Writeln(LF, JoinCsv([
        LName, IntToStr(ModelOrder(LPlant)), CMethodTags[LMethod], '0.1',
        IntToStr(LHK.Order), IntToStr(LHK.SVD.Sweeps),
        S10(LHK.SVD.S[0]), S10(LHK.SVD.S[1]), S10(LHK.SVD.S[2]), S10(LHK.SVD.S[3]),
        S10(LHK.MaxStepError), '"' + LReStr + '"', '"' + LImStr + '"'
      ]));
    end;
  end;
  CloseFile(LF);

  { Also dump full 3rd-order realized matrices (dmLecture, H6x6) }
  LPlant.A := MatFromArray(3, 3, [0, 1, 0, 0, 0, 1, -6, -11, -6]);
  LPlant.B := MatFromArray(3, 1, [0, 0, 6]);
  LPlant.C := MatFromArray(1, 3, [1, 0, 0]);
  LPlant.D := MatFromArray(1, 1, [0]);
  LHK := HoKalman(StepData(LPlant, 0.1, dmLecture, 60), 6, 6, 0, 1e-8);
  Writeln(GSummary, '--- P2 Third-order plant (s=-1,-2,-3, dmLecture, T=0.1, H6x6) ---');
  Writeln(GSummary, 'sigma = ', S10(LHK.SVD.S[0]), ', ', S10(LHK.SVD.S[1]), ', ', S10(LHK.SVD.S[2]), ', ', S10(LHK.SVD.S[3]));
  DumpMatrix('A3_hat', LHK.Model.A, 10);
  DumpMatrix('B3_hat', LHK.Model.B, 10);
  DumpMatrix('C3_hat', LHK.Model.C, 10);
  DumpEig('eig(A3_hat)', LHK.Eig);

  { T4: Gaussian measurement noise on Problem 2 step data (N=80, T=0.1, dmLecture, k>=1 noisy) }
  LS := StepData(LP, 0.1, dmLecture, 80);
  LD := Discretise(LP, 0.1, dmLecture);
  LZ := Eigenvalues(LD.A);

  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p2_noise.csv');
  Rewrite(LF);
  Writeln(LF, 'sigma_n,k_hankel,sigma1,sigma2,sigma3,sigma4,ratio_s2_s3,auto_1e8,auto_1e2,auto_5e2,eig1_re,eig1_im,eig1_abs,pole_err,rmse_clean,max_err_clean,rmse_noisy,A11,A12,A21,A22');

  AssignFile(LFsv, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p2_noise_sv.csv');
  Rewrite(LFsv);
  Writeln(LFsv, 'sigma_n,k_hankel,idx,sigma');

  AssignFile(LFw, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p2_noise_wave.csv');
  Rewrite(LFw);
  Writeln(LFw, 'k,t_s,clean,noisy_1e3,fit_1e3_h4_n2,fit_1e3_h12_n2,fit_1e3_h8_n4,noisy_1e2,fit_1e2_h4_n2,fit_1e2_h12_n2');

  for LI := 0 to High(CNoise) do
  begin
    LSig := CNoise[LI];
    SeedRng(20261207);
    SetLength(LSNoisy, Length(LS));
    LSNoisy[0] := LS[0];
    for LK := 1 to High(LS) do
      LSNoisy[LK] := LS[LK] + LSig * NextGauss;

    for LJ := 0 to High(CNoiseSizes) do
    begin
      LR := CNoiseSizes[LJ];
      LHK := HoKalman(LSNoisy, LR, LR, 2, 1e-8); { forced n=2 }
      for LK := 0 to High(LHK.SVD.S) do
        if (LR = 8) or ((LR = 4) and (LK < 4)) then
          Writeln(LFsv, JoinCsv([S10(LSig), IntToStr(LR), IntToStr(LK + 1), S15(LHK.SVD.S[LK])]));
      LAuto1 := CountOrder(LHK.SVD.S, 1e-8);
      LAuto2 := CountOrder(LHK.SVD.S, 1e-2);
      LAuto3 := CountOrder(LHK.SVD.S, 5e-2);
      if LHK.SVD.S[2] > 0 then LRatio23 := LHK.SVD.S[1] / LHK.SVD.S[2] else LRatio23 := 1e30;
      LPoleErr := PairPoleErr(LHK.Eig, LZ);
      LRmseClean := VecRmse(LHK.ModelStep, LS);
      LMaxClean := VecMaxAbs(LHK.ModelStep, LS);
      LRmseNoisy := VecRmse(LHK.ModelStep, LSNoisy);
      Writeln(LF, JoinCsv([
        S10(LSig), IntToStr(LR),
        S10(LHK.SVD.S[0]), S10(LHK.SVD.S[1]), S10(LHK.SVD.S[2]), S10(LHK.SVD.S[3]),
        S10(LRatio23), IntToStr(LAuto1), IntToStr(LAuto2), IntToStr(LAuto3),
        S10(LHK.Eig[0].Re), S10(LHK.Eig[0].Im), S10(CAbs(LHK.Eig[0])),
        S10(LPoleErr), S10(LRmseClean), S10(LMaxClean), S10(LRmseNoisy),
        S10(LHK.Model.A[0][0]), S10(LHK.Model.A[0][1]), S10(LHK.Model.A[1][0]), S10(LHK.Model.A[1][1])
      ]));
    end;
  end;
  CloseFile(LF);
  CloseFile(LFsv);

  { Waveforms for noise plot (sigma_n = 1e-3 and 1e-2, seed 20261207) }
  begin
    SetLength(LN1e3, Length(LS));
    SetLength(LN1e2, Length(LS));
    LN1e3[0] := LS[0];
    LN1e2[0] := LS[0];
    SeedRng(20261207);
    for LK := 1 to High(LS) do
    begin
      LT := NextGauss;
      LN1e3[LK] := LS[LK] + 1e-3 * LT;
      LN1e2[LK] := LS[LK] + 1e-2 * LT;
    end;
    LH1 := HoKalman(LN1e3, 4, 4, 2, 1e-8);
    LH2 := HoKalman(LN1e3, 12, 12, 2, 1e-8);
    LH3 := HoKalman(LN1e3, 8, 8, 4, 1e-8);
    LH4 := HoKalman(LN1e2, 4, 4, 2, 1e-8);
    LH5 := HoKalman(LN1e2, 12, 12, 2, 1e-8);
    for LK := 0 to High(LS) do
      Writeln(LFw, JoinCsv([
        IntToStr(LK), S10(LK * 0.1), S15(LS[LK]),
        S15(LN1e3[LK]), S15(LH1.ModelStep[LK]), S15(LH2.ModelStep[LK]), S15(LH3.ModelStep[LK]),
        S15(LN1e2[LK]), S15(LH4.ModelStep[LK]), S15(LH5.ModelStep[LK])
      ]));
    CloseFile(LFw);

    Writeln(GSummary, '--- P2 Forced order on noisy H8x8 (sigma_n=1e-3 and 1e-2, seed=20261207) ---');
    for LOrd := 1 to 4 do
    begin
      LHKF := HoKalman(LN1e3, 8, 8, LOrd, 1e-8);
      Writeln(GSummary, '  sig=1e-3 n=', LOrd, ' rmse_clean=', S10(VecRmse(LHKF.ModelStep, LS)),
        ' rmse_noisy=', S10(VecRmse(LHKF.ModelStep, LN1e3)),
        ' max_abs_z=', S10(CAbs(LHKF.Eig[0])));
      DumpEig('    eigs', LHKF.Eig);
    end;
    for LOrd := 1 to 4 do
    begin
      LHKF := HoKalman(LN1e2, 8, 8, LOrd, 1e-8);
      Writeln(GSummary, '  sig=1e-2 n=', LOrd, ' rmse_clean=', S10(VecRmse(LHKF.ModelStep, LS)),
        ' rmse_noisy=', S10(VecRmse(LHKF.ModelStep, LN1e2)),
        ' max_abs_z=', S10(CAbs(LHKF.Eig[0])));
      DumpEig('    eigs', LHKF.Eig);
    end;
  end;

  { 20-trial Monte Carlo summary for sigma_n = 1e-4, 1e-3, 1e-2 across k=l=4,8,12,16 }
  AssignFile(LFmc, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p2_noise_mc.csv');
  Rewrite(LFmc);
  Writeln(LFmc, 'sigma_n,k_hankel,trials,mean_sig3,mean_pole_err,sd_pole_err,mean_rmse_clean,sd_rmse_clean,mean_max_clean');
  for LI := 0 to 2 do
  begin
    case LI of
      0: LSig := 1e-4;
      1: LSig := 1e-3;
      2: LSig := 1e-2;
    end;
    for LJ := 0 to High(CNoiseSizes) do
    begin
      LR := CNoiseSizes[LJ];
      LMcPoleSum := 0; LMcPoleSq := 0;
      LMcRmseSum := 0; LMcRmseSq := 0;
      LMcMaxSum := 0; LMcSig3Sum := 0;
      LValidMc := 0;
      for LTrial := 1 to 20 do
      begin
        SeedRng(QWord(20261200) + QWord(LTrial) * 1009);
        SetLength(LSNoisy, Length(LS));
        LSNoisy[0] := LS[0];
        for LK := 1 to High(LS) do
          LSNoisy[LK] := LS[LK] + LSig * NextGauss;
        LHK := HoKalman(LSNoisy, LR, LR, 2, 1e-8);
        if LHK.Ok then
        begin
          Inc(LValidMc);
          LPoleErr := PairPoleErr(LHK.Eig, LZ);
          LRmseClean := VecRmse(LHK.ModelStep, LS);
          LMaxClean := VecMaxAbs(LHK.ModelStep, LS);
          LMcPoleSum := LMcPoleSum + LPoleErr;
          LMcPoleSq := LMcPoleSq + Sqr(LPoleErr);
          LMcRmseSum := LMcRmseSum + LRmseClean;
          LMcRmseSq := LMcRmseSq + Sqr(LRmseClean);
          LMcMaxSum := LMcMaxSum + LMaxClean;
          LMcSig3Sum := LMcSig3Sum + LHK.SVD.S[2];
        end;
      end;
      Writeln(LFmc, JoinCsv([
        S10(LSig), IntToStr(LR), IntToStr(LValidMc),
        S10(LMcSig3Sum / LValidMc),
        S10(LMcPoleSum / LValidMc),
        S10(Sqrt(Max(0.0, LMcPoleSq / LValidMc - Sqr(LMcPoleSum / LValidMc)))),
        S10(LMcRmseSum / LValidMc),
        S10(Sqrt(Max(0.0, LMcRmseSq / LValidMc - Sqr(LMcRmseSum / LValidMc)))),
        S10(LMcMaxSum / LValidMc)
      ]));
    end;
  end;
  CloseFile(LFmc);
end;

procedure RunProblem3;
const
  CP1: array[0..8] of Double = (0.95, 0.872, 0.80, 0.75, 0.50, 0.30, 0.0, -0.40, 1.05);
  CP2: array[0..8] of Double = (0.90, 0.851, 0.70, 0.75, 0.40, 0.20, 0.0, -0.50, 0.80);
  CLab: array[0..8] of string = (
    'slow', 'lecturer_exe', 'sheet', 'repeated', 'fast', 'very_fast', 'deadbeat', 'alternating', 'unstable'
  );
var
  LP, LPExact, LPH8, LPZoh, LPPend: TStateModel;
  LG: TObserverGain;
  LRun: TObserverRun;
  LX0, LXh0, LX, LXo, LXn, LXon, LErrN: TVector;
  LObs, LM, LKC, LAerr, LAerr2: TMatrix;
  LF, LFw: TextFile;
  LI, LK, LFirst01, LFirst001, LJ: Integer;
  LV, LY, LYo, LPeakErr, LRmseSS, LMaxSS, LKNorm, LUVal: Double;
  LWaves: array[0..5] of TVector;
begin
  Writeln(GSummary, '');
  Writeln(GSummary, '=== PROBLEM 3 FULL MATRICES ===');
  LP := ModelP3Plant;
  LG := ObserverGain2(LP.A, LP.C, 0.8, 0.7);
  LObs := MatCreate(2, 2);
  LObs[0][0] := LP.C[0][0]; LObs[0][1] := LP.C[0][1];
  LObs[1][0] := LP.C[0][0] * LP.A[0][0] + LP.C[0][1] * LP.A[1][0];
  LObs[1][1] := LP.C[0][0] * LP.A[0][1] + LP.C[0][1] * LP.A[1][1];
  LM := MatFromArray(2, 2, [
    LP.C[0][0], LP.C[0][1],
    LP.C[0][0] * LP.A[1][1] - LP.C[0][1] * LP.A[1][0],
    LP.A[0][0] * LP.C[0][1] - LP.A[0][1] * LP.C[0][0]
  ]);
  LKC := MatMul(MatFromArray(2, 1, [LG.K[0], LG.K[1]]), LP.C);
  LAerr := MatSub(LP.A, LKC);
  DumpMatrix('P3 A', LP.A, 15);
  DumpMatrix('P3 B', LP.B, 15);
  DumpMatrix('P3 C', LP.C, 15);
  DumpMatrix('P3 Observability O=[C;CA]', LObs, 15);
  DumpMatrix('P3 Coeff matrix M', LM, 15);
  Writeln(GSummary, 'det(O) = ', S15(LG.DetObs), '  det(M) = ', S15(LG.DetM));
  Writeln(GSummary, 'tr(A) = ', S15(LP.A[0][0] + LP.A[1][1]), '  det(A) = ', S15(MatDet(LP.A)));
  Writeln(GSummary, 'alpha = ', S15(LG.Alpha), '  beta = ', S15(LG.Beta));
  Writeln(GSummary, 'Kob = [', S15(LG.K[0]), '; ', S15(LG.K[1]), ']');
  DumpMatrix('P3 Kob*C', LKC, 15);
  DumpMatrix('P3 A - Kob*C', LAerr, 15);
  DumpEig('eig(A)', LG.EigPlant);
  DumpEig('eig(A - Kob*C)', LG.EigError);

  { Deadbeat verification (A - Kob C)^2 = 0 }
  LG := ObserverGain2(LP.A, LP.C, 0.0, 0.0);
  LAerr := MatSub(LP.A, MatMul(MatFromArray(2, 1, [LG.K[0], LG.K[1]]), LP.C));
  LAerr2 := MatMul(LAerr, LAerr);
  Writeln(GSummary, 'Deadbeat Kob = [', S15(LG.K[0]), '; ', S15(LG.K[1]), ']');
  DumpMatrix('Deadbeat A - Kob*C', LAerr, 12);
  DumpMatrix('Deadbeat (A - Kob*C)^2', LAerr2, 10);

  { T1 + T2: Extended pole sweep + sensor noise trade-off (sigma_v = 1e-3, k=40..100) }
  SetLength(LX0, 2); LX0[0] := 1.0; LX0[1] := 0.0;
  SetLength(LXh0, 2); LXh0[0] := 0.0; LXh0[1] := 0.0;
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p3_poles.csv');
  Rewrite(LF);
  Writeln(LF, 'label,p1,p2,K1,K2,norm_K,alpha,beta,peak_err,err_k5,err_k10,err_k20,err_k30,first_lt_001,first_lt_0001,noise_ss_rmse_1e3,noise_ss_max_1e3');
  for LI := 0 to High(CP1) do
  begin
    LG := ObserverGain2(LP.A, LP.C, CP1[LI], CP2[LI]);
    LRun := SimulateObserver(LP, LG.K, LX0, LXh0, 1.0, 60);
    LPeakErr := MaxValue(LRun.ErrObs);
    LFirst01 := -1;
    LFirst001 := -1;
    for LK := 0 to 60 do
    begin
      if (LFirst01 < 0) and (LRun.ErrObs[LK] < 0.01) then LFirst01 := LK;
      if (LFirst001 < 0) and (LRun.ErrObs[LK] < 0.001) then LFirst001 := LK;
    end;
    LKNorm := Hypot(LG.K[0], LG.K[1]);

    { Pure sensor noise amplification run: x0 = xhat0 = [0, 0]^T (no initial
      transient bias), y_meas(k) = C x(k) + v(k), sigma_v = 0.001, 200 steps }
    SeedRng(20261209);
    SetLength(LX, 2); SetLength(LXo, 2);
    LX[0] := 0.0; LX[1] := 0.0;
    LXo[0] := 0.0; LXo[1] := 0.0;
    SetLength(LXn, 2); SetLength(LXon, 2);
    SetLength(LErrN, 201);
    for LK := 0 to 200 do
    begin
      LErrN[LK] := Hypot(LX[0] - LXo[0], LX[1] - LXo[1]);
      LV := 1e-3 * NextGauss;
      LY := LP.C[0][0] * LX[0] + LP.C[0][1] * LX[1] + LV;
      LYo := LP.C[0][0] * LXo[0] + LP.C[0][1] * LXo[1];
      for LJ := 0 to 1 do
      begin
        LXn[LJ] := LP.A[LJ][0] * LX[0] + LP.A[LJ][1] * LX[1] + LP.B[LJ][0];
        LXon[LJ] := LP.A[LJ][0] * LXo[0] + LP.A[LJ][1] * LXo[1] + LP.B[LJ][0] + LG.K[LJ] * (LY - LYo);
      end;
      LX[0] := LXn[0]; LX[1] := LXn[1];
      LXo[0] := LXon[0]; LXo[1] := LXon[1];
    end;
    LRmseSS := 0; LMaxSS := 0;
    for LK := 50 to 200 do
    begin
      LRmseSS := LRmseSS + Sqr(LErrN[LK]);
      LMaxSS := Max(LMaxSS, LErrN[LK]);
    end;
    LRmseSS := Sqrt(LRmseSS / 151.0);

    Writeln(LF, JoinCsv([
      CLab[LI], S10(CP1[LI]), S10(CP2[LI]), S15(LG.K[0]), S15(LG.K[1]), S10(LKNorm),
      S10(LG.Alpha), S10(LG.Beta), S10(LPeakErr),
      S10(LRun.ErrObs[5]), S10(LRun.ErrObs[10]), S10(LRun.ErrObs[20]), S10(LRun.ErrObs[30]),
      IntToStr(LFirst01), IntToStr(LFirst001), S10(LRmseSS), S10(LMaxSS)
    ]));

    { Save selected curves for plotting }
    case LI of
      0: LWaves[0] := LRun.ErrObs; { slow 0.95, 0.90 }
      1: LWaves[1] := LRun.ErrObs; { lecturer 0.872, 0.851 }
      2: LWaves[2] := LRun.ErrObs; { sheet 0.80, 0.70 }
      4: LWaves[3] := LRun.ErrObs; { fast 0.50, 0.40 }
      6: LWaves[4] := LRun.ErrObs; { deadbeat 0, 0 }
      7: LWaves[5] := LRun.ErrObs; { alternating -0.4, -0.5 }
    end;
  end;
  CloseFile(LF);

  AssignFile(LFw, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p3_poles_wave.csv');
  Rewrite(LFw);
  Writeln(LFw, 'k,slow,lecturer,sheet,fast,deadbeat,alternating,open_loop');
  LG := ObserverGain2(LP.A, LP.C, 0.8, 0.7);
  LRun := SimulateObserver(LP, LG.K, LX0, LXh0, 1.0, 60);
  for LK := 0 to 60 do
    Writeln(LFw, JoinCsv([
      IntToStr(LK), S10(LWaves[0][LK]), S10(LWaves[1][LK]), S10(LWaves[2][LK]),
      S10(LWaves[3][LK]), S10(LWaves[4][LK]), S10(LWaves[5][LK]), S10(LRun.ErrOpen[LK])
    ]));
  CloseFile(LFw);

  { T3: Multiple plants + model rounding mismatch + input independence }
  LPExact := HoKalman(StepData(ModelP2Plant, 0.1, dmLecture, 40), 4, 4, 0, 1e-8).Model;
  LPH8 := HoKalman(StepData(ModelP2Plant, 0.1, dmLecture, 60), 8, 8, 0, 1e-8).Model;
  LPZoh := HoKalman(StepData(ModelP2Plant, 0.1, dmZOH, 40), 4, 4, 0, 1e-8).Model;
  LPPend := ModelPendulumSlides;

  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'trial_p3_plants.csv');
  Rewrite(LF);
  Writeln(LF, 'plant,p1,p2,det_obs,alpha,beta,K1,K2,eig_err_max_diff,err_k10,err_k20');
  for LI := 0 to 4 do
  begin
    case LI of
      0: begin LG := ObserverGain2(LP.A, LP.C, 0.8, 0.7); LRun := SimulateObserver(LP, LG.K, LX0, LXh0, 1.0, 30); Writeln(LF, JoinCsv(['Sheet 3-dec', '0.8', '0.7', S12(LG.DetObs), S10(LG.Alpha), S10(LG.Beta), S12(LG.K[0]), S12(LG.K[1]), S10(Max(Abs(LG.EigError[0].Re-0.8), Abs(LG.EigError[1].Re-0.7))), S10(LRun.ErrObs[10]), S10(LRun.ErrObs[20])])); end;
      1: begin LG := ObserverGain2(LPExact.A, LPExact.C, 0.8, 0.7); LRun := SimulateObserver(LPExact, LG.K, LX0, LXh0, 1.0, 30); Writeln(LF, JoinCsv(['Ho-Kalman H4x4 exact', '0.8', '0.7', S12(LG.DetObs), S10(LG.Alpha), S10(LG.Beta), S12(LG.K[0]), S12(LG.K[1]), S10(Max(Abs(LG.EigError[0].Re-0.8), Abs(LG.EigError[1].Re-0.7))), S10(LRun.ErrObs[10]), S10(LRun.ErrObs[20])])); end;
      2: begin LG := ObserverGain2(LPH8.A, LPH8.C, 0.8, 0.7); LRun := SimulateObserver(LPH8, LG.K, LX0, LXh0, 1.0, 30); Writeln(LF, JoinCsv(['Ho-Kalman H8x8 lecture', '0.8', '0.7', S12(LG.DetObs), S10(LG.Alpha), S10(LG.Beta), S12(LG.K[0]), S12(LG.K[1]), S10(Max(Abs(LG.EigError[0].Re-0.8), Abs(LG.EigError[1].Re-0.7))), S10(LRun.ErrObs[10]), S10(LRun.ErrObs[20])])); end;
      3: begin LG := ObserverGain2(LPZoh.A, LPZoh.C, 0.8, 0.7); LRun := SimulateObserver(LPZoh, LG.K, LX0, LXh0, 1.0, 30); Writeln(LF, JoinCsv(['Ho-Kalman H4x4 ZOH', '0.8', '0.7', S12(LG.DetObs), S10(LG.Alpha), S10(LG.Beta), S12(LG.K[0]), S12(LG.K[1]), S10(Max(Abs(LG.EigError[0].Re-0.8), Abs(LG.EigError[1].Re-0.7))), S10(LRun.ErrObs[10]), S10(LRun.ErrObs[20])])); end;
      4: begin LG := ObserverGain2(LPPend.A, LPPend.C, 0.1, 0.2); LRun := SimulateObserver(LPPend, LG.K, LX0, LXh0, 1.0, 30); Writeln(LF, JoinCsv(['Slide pendulum', '0.1', '0.2', S12(LG.DetObs), S10(LG.Alpha), S10(LG.Beta), S12(LG.K[0]), S12(LG.K[1]), S10(Max(Abs(LG.EigError[0].Re-0.2), Abs(LG.EigError[1].Re-0.1))), S10(LRun.ErrObs[10]), S10(LRun.ErrObs[20])])); end;
    end;
  end;
  CloseFile(LF);

  { Input independence check and initial state check }
  Writeln(GSummary, '--- P3 Input independence (u=0, 1, 5) ---');
  LG := ObserverGain2(LP.A, LP.C, 0.8, 0.7);
  for LI := 0 to 2 do
  begin
    case LI of 0: LUVal := 0.0; 1: LUVal := 1.0; 2: LUVal := 5.0; end;
    LRun := SimulateObserver(LP, LG.K, LX0, LXh0, LUVal, 30);
    Writeln(GSummary, '  u=', S10(LUVal), ' err(10)=', S15(LRun.ErrObs[10]), ' err(20)=', S15(LRun.ErrObs[20]), ' err(30)=', S15(LRun.ErrObs[30]));
  end;

  { Model-plant rounding mismatch: true plant = LPExact, observer uses rounded LP + its Kob }
  LX := Copy(LX0);
  LXo := Copy(LXh0);
  SetLength(LXn, 2); SetLength(LXon, 2);
  LMaxSS := 0;
  for LK := 0 to 100 do
  begin
    if LK >= 50 then
      LMaxSS := Max(LMaxSS, Hypot(LX[0] - LXo[0], LX[1] - LXo[1]));
    LY := LPExact.C[0][0] * LX[0] + LPExact.C[0][1] * LX[1];
    LYo := LP.C[0][0] * LXo[0] + LP.C[0][1] * LXo[1];
    for LJ := 0 to 1 do
    begin
      LXn[LJ] := LPExact.A[LJ][0] * LX[0] + LPExact.A[LJ][1] * LX[1] + LPExact.B[LJ][0];
      LXon[LJ] := LP.A[LJ][0] * LXo[0] + LP.A[LJ][1] * LXo[1] + LP.B[LJ][0] + LG.K[LJ] * (LY - LYo);
    end;
    LX[0] := LXn[0]; LX[1] := LXn[1];
    LXo[0] := LXon[0]; LXo[1] := LXon[1];
  end;
  Writeln(GSummary, 'Rounding mismatch steady-state max ||x - xhat|| (k=50..100) = ', S10(LMaxSS));
end;

begin
  if ParamCount < 1 then
  begin
    Writeln('Usage: trial_a4 <output_dir>');
    Halt(1);
  end;
  GOutDir := ParamStr(1);
  ForceDirectories(GOutDir);
  AssignFile(GSummary, IncludeTrailingPathDelimiter(GOutDir) + 'trial_summary.txt');
  Rewrite(GSummary);
  try
    RunProblem1;
    RunProblem2;
    RunProblem3;
  finally
    CloseFile(GSummary);
  end;
  Writeln('trial_a4 completed successfully -> ', GOutDir);
end.

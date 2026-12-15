program TestKnee;

{
  Console test of KneeModel.pas and LseDemo.pas (Biocybernetics
  Assignment 5). Compiled with Free Pascal in CI; the output is compared
  with the golden file TestKnee_output.txt, and the exit code is the
  number of failed acceptance checks. The data file is passed as the
  first argument (default: ../../passsive2 (1).DAT). With "--csv <folder>"
  the curves used for the report figures are also written as CSV files.

  Cases
    C1   data file: samples, sampling period, trials and releases
    C2   anthropometry of the foot and leg segment (Winter)
    C3   RK4 step size: error against h = T/64 and the order of the method
    C4   no passive torque: mechanical energy is conserved
    C5   sensitivities against central finite differences
    C6   phi1 and phi2 cannot be identified together with k1 and k3
    C7   the literal formula with k3 > 0 and an exponent overflow are
         handled without an exception
    C8   identification of trial 1 with the default settings
    C9   trials 2, 3 and all three together
    C10  body weight only scales c, k1 and k3
    C11  all seven parameters ticked
    C12  adaptation coefficient mu0, scaled and plain gradient descent
    C13  LSE example of the sheet (sine frequency)
    C14  replay of the earlier student formulation (values only)
    C15  rest angle of the identified model and the pose of the 3D view
    C16  parameter file (Save parameters / Load parameters): round trip,
         keys of the earlier student programs, partial and broken files
    C17  real-time run: sample index of a pass, and one iteration per
         pass gives the same result as the batch identification
    C18  angle convention helpers: theta = theta_clin, theta_v = 90 - theta,
         hyperextension, full extension and flexion labels (ISS-160)
    C19  hyperextension stop at -5 deg and optional k1 >= 0 bound (ISS-161)
    C20  target RMSE stopping on measured and synthetic data (ISS-162)
    C21  release offset (examiner-hand transient removal) and target-RMSE
         diagnostic warning when stopping above target (ISS-169)
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, KneeModel, LseDemo;

var
  GFailures: Integer = 0;
  GCsvDir: string = '';
  GData: TKneeData;
  GTrials: TTrialArray;

procedure Check(const AName: string; ACondition: Boolean; AValue: Double);
begin
  if ACondition then
    Writeln('[PASS] ', AName, ' = ', FmtG(AValue, 8))
  else
  begin
    Writeln('[FAIL] ', AName, ' = ', FmtG(AValue, 8));
    Inc(GFailures);
  end;
end;

function One(AIndex: Integer): TTrialArray;
begin
  SetLength(Result, 1);
  Result[0] := GTrials[AIndex];
end;

function ParamText(const AP: TParams): string;
var
  LI: Integer;
begin
  Result := '';
  for LI := 0 to C_NPAR - 1 do
  begin
    if LI > 0 then
      Result := Result + ', ';
    if LI >= C_PAR_PHI1 then
      Result := Result + ParamName(LI) + ' = ' + FmtG(RadToDeg(AP[LI]), 6) + ' deg'
    else
      Result := Result + ParamName(LI) + ' = ' + FmtG(AP[LI], 6);
  end;
end;

procedure WriteCsv(const AName, AHeader: string; const ACols: array of TVector);
var
  LF: TextFile;
  LI, LJ, LN: Integer;
  LLine: string;
begin
  if GCsvDir = '' then
    Exit;
  LN := MaxInt;
  for LJ := 0 to High(ACols) do
    LN := Min(LN, Length(ACols[LJ]));
  AssignFile(LF, IncludeTrailingPathDelimiter(GCsvDir) + AName + '.csv');
  Rewrite(LF);
  Writeln(LF, AHeader);
  for LI := 0 to LN - 1 do
  begin
    LLine := '';
    for LJ := 0 to High(ACols) do
    begin
      if LJ > 0 then
        LLine := LLine + ',';
      LLine := LLine + FmtG(ACols[LJ][LI], 10);
    end;
    Writeln(LF, LLine);
  end;
  CloseFile(LF);
end;

function Identify(const ATrials: TTrialArray; const AA: TAnthro; const AP: TParams; const AMask: TParamMask;
  const ASet: TIdentSettings; out AJ0: Double): TKneeIdentifier;
begin
  Result := TKneeIdentifier.Create(GData, ATrials, AA, AP, AMask, C_DEFAULT_SUBSTEPS, ASet);
  AJ0 := Result.Eval.J;
  while Result.Step do
    ;
end;

procedure C1;
var
  LI, L46, L47: Integer;
  LDt: Double;
begin
  Writeln('C1 data file passsive2 (1).DAT');
  L46 := 0;
  L47 := 0;
  for LI := 1 to GData.Count - 1 do
  begin
    LDt := GData.T[LI] - GData.T[LI - 1];
    if Abs(LDt - 0.046) < 1.0e-9 then
      Inc(L46)
    else if Abs(LDt - 0.047) < 1.0e-9 then
      Inc(L47);
  end;
  Writeln('C1 samples ', GData.Count, ', skipped lines ', GData.Skipped, ', t = ', FmtG(GData.T[0], 6), ' to ',
    FmtG(GData.T[GData.Count - 1], 8), ' s');
  Writeln('C1 steps of 0.046 s: ', L46, ', of 0.047 s: ', L47, ', mean period ', FmtG(GData.Period, 10),
    ' s, 3/64 s = 0.046875');
  Check('C1 samples', GData.Count = 1192, GData.Count);
  Check('C1 every step is 0.046 or 0.047 s', L46 + L47 = GData.Count - 1, L46 + L47);
  Check('C1 mean period - 3/64 s', Abs(GData.Period - 3.0 / 64.0) < 1.0e-6, GData.Period - 3.0 / 64.0);
  for LI := 0 to High(GTrials) do
    Writeln('C1 trial ', LI + 1, ': release sample ', GTrials[LI].Release, ' at t = ', FmtG(GTrials[LI].TRelease, 6),
      ' s, theta0 = ', FmtG(RadToDeg(GTrials[LI].Theta0), 7), ' deg, ', GTrials[LI].Count, ' samples');
  Check('C1 trials found', Length(GTrials) = 3, Length(GTrials));
  if Length(GTrials) = 3 then
    Check('C1 releases at samples 70, 497, 910', (GTrials[0].Release = 70) and (GTrials[1].Release = 497) and
      (GTrials[2].Release = 910), GTrials[0].Release);
end;

procedure C2;
var
  LA: TAnthro;
begin
  LA := MakeAnthro(60, 170, 9.81);
  Writeln('C2 BW 60 kg, BH 170 cm: m = ', FmtG(LA.Mass, 6), ' kg, L = ', FmtG(LA.Length, 6), ' m, lc = ',
    FmtG(LA.Lc, 6), ' m, I = ', FmtG(LA.Inertia, 6), ' kg m^2, m g lc = ', FmtG(LA.GravTorque, 6), ' N m');
  Writeln('C2 small oscillation about 73 deg without passive torque: period ',
    FmtG(2 * Pi / Sqrt(LA.GravTorque * Sin(DegToRad(73)) / LA.Inertia), 5), ' s (data about 1.03 s)');
  Check('C2 m = 0.061 BW', Abs(LA.Mass - 3.66) < 1.0e-12, LA.Mass);
  Check('C2 I = m (0.735 L)^2', Abs(LA.Inertia - 3.66 * Sqr(0.735 * 0.4182)) < 1.0e-12, LA.Inertia);
  LA := MakeAnthro(74, 171, 9.81);
  Writeln('C2 BW 74 kg, BH 171 cm: m = ', FmtG(LA.Mass, 6), ' kg, L = ', FmtG(LA.Length, 6), ' m, lc = ',
    FmtG(LA.Lc, 6), ' m, I = ', FmtG(LA.Inertia, 6), ' kg m^2, m g lc = ', FmtG(LA.GravTorque, 6), ' N m');
end;

procedure C3;
var
  LA: TAnthro;
  LP: TParams;
  LRef, LSim: TSimResult;
  LN, LK, LS: Integer;
  LErr: array [0 .. 2] of Double;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LP := DefaultParams;
  LP[C_PAR_C] := 0.3136;
  LP[C_PAR_K1] := -3.37;
  LP[C_PAR_K2] := 7.2;
  LP[C_PAR_K3] := -2.247;
  LP[C_PAR_K4] := 1.73;
  LN := GTrials[0].Count;
  LRef := Simulate(LA, LP, GTrials[0].Theta0, 0, GData.Period, LN, 64, False);
  for LS := 0 to 2 do
  begin
    LSim := Simulate(LA, LP, GTrials[0].Theta0, 0, GData.Period, LN, 1 shl LS, False);
    LErr[LS] := 0;
    for LK := 0 to LN - 1 do
      LErr[LS] := Max(LErr[LS], Abs(RadToDeg(LSim.Theta[LK] - LRef.Theta[LK])));
    Writeln('C3 h = T/', 1 shl LS, ' = ', FmtG(GData.Period / (1 shl LS), 6), ' s: max |theta - theta(T/64)| = ',
      FmtG(LErr[LS], 4), ' deg');
  end;
  Check('C3 h = T/4 error below 0.001 deg', LErr[2] < 1.0e-3, LErr[2]);
  Check('C3 error ratio T/2 to T/4 (fourth order: 16)', (LErr[1] / LErr[2] > 10) and (LErr[1] / LErr[2] < 22),
    LErr[1] / LErr[2]);
end;

procedure C4;
var
  LA: TAnthro;
  LP: TParams;
  LSim: TSimResult;
  LK: Integer;
  LE0, LDrift: Double;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LP := DefaultParams;
  LP[C_PAR_C] := 0;
  LP[C_PAR_K1] := 0;
  LP[C_PAR_K3] := 0;
  LSim := Simulate(LA, LP, GTrials[0].Theta0, 0, GData.Period, 256, 4, False);
  LE0 := MechanicalEnergy(LA, LSim.Theta[0], LSim.Omega[0]);
  LDrift := 0;
  for LK := 0 to 255 do
    LDrift := Max(LDrift, Abs(MechanicalEnergy(LA, LSim.Theta[LK], LSim.Omega[LK]) - LE0));
  Writeln('C4 gravity only: E = 1/2 I theta''^2 - m g lc sin(theta), E(0) = ', FmtG(LE0, 8), ' J, swing up to ',
    FmtG(RadToDeg(MaxValue(LSim.Theta)), 6), ' deg');
  Check('C4 max |E - E(0)| / |E(0)| over 12 s', LDrift / Abs(LE0) < 1.0e-5, LDrift / Abs(LE0));
end;

procedure C5C6;
var
  LA: TAnthro;
  LP, LPp, LPm: TParams;
  LSim, LSp, LSm: TSimResult;
  LI, LK, LN: Integer;
  LD, LFd, LErr, LScale, LMaxErr, LCol, LColMax: Double;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LP := DefaultParams;
  LP[C_PAR_C] := 0.3136;
  LP[C_PAR_K1] := -3.37;
  LP[C_PAR_K2] := 7.2;
  LP[C_PAR_K3] := -2.247;
  LP[C_PAR_K4] := 1.73;
  LN := GTrials[0].Count;
  LSim := Simulate(LA, LP, GTrials[0].Theta0, 0, GData.Period, LN, 4, True);
  LMaxErr := 0;
  for LI := 0 to C_NPAR - 1 do
  begin
    LD := 1.0e-6 * Max(Abs(LP[LI]), 1.0);
    LPp := LP;
    LPm := LP;
    LPp[LI] := LP[LI] + LD;
    LPm[LI] := LP[LI] - LD;
    LSp := Simulate(LA, LPp, GTrials[0].Theta0, 0, GData.Period, LN, 4, False);
    LSm := Simulate(LA, LPm, GTrials[0].Theta0, 0, GData.Period, LN, 4, False);
    LErr := 0;
    LScale := 0;
    for LK := 0 to LN - 1 do
    begin
      LFd := (LSp.Theta[LK] - LSm.Theta[LK]) / (2 * LD);
      LErr := Max(LErr, Abs(LFd - LSim.Sens[LI][LK]));
      LScale := Max(LScale, Abs(LSim.Sens[LI][LK]));
    end;
    Writeln('C5 d theta / d ', ParamName(LI), ': max |s| = ', FmtG(LScale, 6), ', max |s - finite difference| / max |s| = ',
      FmtG(LErr / LScale, 3));
    LMaxErr := Max(LMaxErr, LErr / LScale);
  end;
  Check('C5 sensitivities match finite differences (relative)', LMaxErr < 1.0e-5, LMaxErr);
  LColMax := 0;
  LScale := 0;
  for LK := 0 to LN - 1 do
  begin
    LCol := Abs(LSim.Sens[C_PAR_PHI1][LK] - LP[C_PAR_K1] * LP[C_PAR_K2] * LSim.Sens[C_PAR_K1][LK]);
    LColMax := Max(LColMax, LCol);
    LScale := Max(LScale, Abs(LSim.Sens[C_PAR_PHI1][LK]));
  end;
  Check('C6 s_phi1 = k1 k2 s_k1 (relative)', LColMax / LScale < 1.0e-10, LColMax / LScale);
  LColMax := 0;
  LScale := 0;
  for LK := 0 to LN - 1 do
  begin
    LCol := Abs(LSim.Sens[C_PAR_PHI2][LK] + LP[C_PAR_K3] * LP[C_PAR_K4] * LSim.Sens[C_PAR_K3][LK]);
    LColMax := Max(LColMax, LCol);
    LScale := Max(LScale, Abs(LSim.Sens[C_PAR_PHI2][LK]));
  end;
  Check('C6 s_phi2 = -k3 k4 s_k3 (relative)', LColMax / LScale < 1.0e-10, LColMax / LScale);
end;

procedure C7;
var
  LA: TAnthro;
  LP: TParams;
  LSim: TSimResult;
  LRaised: Boolean;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LP := DefaultParams;
  LP[C_PAR_K3] := 2.0;
  LRaised := False;
  try
    LSim := Simulate(LA, LP, GTrials[0].Theta0, 0, GData.Period, 256, 4, True);
  except
    LRaised := True;
  end;
  Writeln('C7 k3 = +2 (literal sign, flexion-assisting): Ok = ', LSim.Ok, ', samples ', LSim.Done, ' of 256, ',
    LSim.Msg);
  Check('C7 k3 > 0: no exception and the run is stopped', (not LRaised) and (not LSim.Ok), LSim.Done);
  LP := DefaultParams;
  LP[C_PAR_K4] := 400.0;
  LRaised := False;
  try
    LSim := Simulate(LA, LP, GTrials[0].Theta0, 0, GData.Period, 256, 4, True);
  except
    LRaised := True;
  end;
  Writeln('C7 k4 = 400: clamped exponentials ', LSim.Clamped, ', Ok = ', LSim.Ok, ', samples ', LSim.Done);
  Check('C7 exponent limit used without an exception', (not LRaised) and (LSim.Clamped > 0), LSim.Clamped);
end;

procedure C8;
var
  LA: TAnthro;
  LId: TKneeIdentifier;
  LJ0: Double;
  LK: Integer;
  LT, LD, LM, LE: TVector;
  LSet: TIdentSettings;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LSet := DefaultIdentSettings;
  LId := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
  try
    Writeln('C8 start: ', ParamText(DefaultParams));
    Writeln('C8 J0 = ', FmtG(LJ0, 8), ' rad^2, RMSE0 = ', FmtG(LId.HistRmse[0], 6), ' deg');
    Writeln('C8 ', StatusText(LId.Status), ' after ', LId.Iter, ' iterations (', LId.Accepted, ' accepted, ',
      LId.Rejected, ' rejected)');
    Writeln('C8 result: ', ParamText(LId.Params));
    Writeln('C8 J = ', FmtG(LId.Eval.J, 8), ' rad^2, RMSE = ', FmtG(LId.Eval.RmseDeg, 6), ' deg, max |e| = ',
      FmtG(LId.Eval.MaxAbsDeg, 6), ' deg');
    Check('C8 converged', LId.Status = isConverged, LId.Iter);
    Check('C8 RMSE below 2 deg', LId.Eval.RmseDeg < 2.0, LId.Eval.RmseDeg);
    Check('C8 J decreased monotonically', MinValue(LId.HistJ) = LId.Eval.J, LId.Eval.J / LJ0);
    Check('C8 k3 < 0 (flexion-resisting term)', LId.Params[C_PAR_K3] < 0, LId.Params[C_PAR_K3]);
    SetLength(LT, GTrials[0].Count);
    SetLength(LD, GTrials[0].Count);
    SetLength(LM, GTrials[0].Count);
    SetLength(LE, GTrials[0].Count);
    for LK := 0 to GTrials[0].Count - 1 do
    begin
      LT[LK] := GData.T[GTrials[0].Release + LK];
      LD[LK] := GData.ThetaDeg[GTrials[0].Release + LK];
      LM[LK] := RadToDeg(LId.Eval.Sims[0].Theta[LK]);
      LE[LK] := LD[LK] - LM[LK];
    end;
    WriteCsv('a5_fit_trial1', 't_s,data_deg,model_deg,error_deg', [LT, LD, LM, LE]);
    WriteCsv('a5_J_trial1', 'iteration,J,rmse_deg,mu', [LId.HistMu, LId.HistJ, LId.HistRmse, LId.HistMu]);
    WriteCsv('a5_params_trial1', 'c,k1,k2,k3,k4', [LId.HistParam(0), LId.HistParam(1), LId.HistParam(2),
      LId.HistParam(3), LId.HistParam(4)]);
  finally
    LId.Free;
  end;
end;

procedure C9;
var
  LA: TAnthro;
  LId: TKneeIdentifier;
  LJ0: Double;
  LI: Integer;
  LName: string;
  LTr: TTrialArray;
begin
  LA := MakeAnthro(60, 170, 9.81);
  for LI := 1 to 3 do
  begin
    if LI < 3 then
    begin
      LTr := One(LI);
      LName := 'trial ' + IntToStr(LI + 1);
    end
    else
    begin
      LTr := GTrials;
      LName := 'all three trials';
    end;
    LId := Identify(LTr, LA, DefaultParams, DefaultMask, DefaultIdentSettings, LJ0);
    try
      Writeln('C9 ', LName, ': ', StatusText(LId.Status), ', ', LId.Iter, ' iterations, J = ', FmtG(LId.Eval.J, 7),
        ', RMSE = ', FmtG(LId.Eval.RmseDeg, 5), ' deg');
      Writeln('C9   ', ParamText(LId.Params));
      Check('C9 ' + LName + ' RMSE below 3 deg', LId.Eval.RmseDeg < 3.0, LId.Eval.RmseDeg);
    finally
      LId.Free;
    end;
  end;
end;

procedure C10;
var
  LA60, LA74: TAnthro;
  LP, LP74: TParams;
  LId: TKneeIdentifier;
  LE60, LE74: TEvaluation;
  LJ0, LR: Double;
begin
  { theta'' = (m g lc cos(theta) + tau_p) / I: m g lc and I are both
    proportional to m, so c, k1 and k3 scaled with m give the same motion }
  LA60 := MakeAnthro(60, 170, 9.81);
  LA74 := MakeAnthro(74, 170, 9.81);
  LR := 74.0 / 60.0;
  LId := Identify(One(0), LA60, DefaultParams, DefaultMask, DefaultIdentSettings, LJ0);
  try
    LP := LId.Params;
  finally
    LId.Free;
  end;
  LP74 := LP;
  LP74[C_PAR_C] := LR * LP[C_PAR_C];
  LP74[C_PAR_K1] := LR * LP[C_PAR_K1];
  LP74[C_PAR_K3] := LR * LP[C_PAR_K3];
  LE60 := Evaluate(GData, One(0), LA60, LP, C_DEFAULT_SUBSTEPS, False);
  LE74 := Evaluate(GData, One(0), LA74, LP74, C_DEFAULT_SUBSTEPS, False);
  Writeln('C10 BW 74 kg, BH 170 cm with c, k1, k3 of BW 60 kg times 74/60: J = ', FmtG(LE74.J, 10), ' (BW 60 kg: ',
    FmtG(LE60.J, 10), ')');
  Check('C10 same J after scaling c, k1, k3 with the body weight (relative difference)',
    Abs(LE74.J - LE60.J) / LE60.J < 1.0e-10, Abs(LE74.J - LE60.J) / LE60.J);
  LA74 := MakeAnthro(74, 171, 9.81);
  LId := Identify(One(0), LA74, DefaultParams, DefaultMask, DefaultIdentSettings, LJ0);
  try
    Writeln('C10 BW 74 kg, BH 171 cm (own case), default start: ', StatusText(LId.Status), ', ', LId.Iter,
      ' iterations, RMSE = ', FmtG(LId.Eval.RmseDeg, 5), ' deg');
    Writeln('C10   ', ParamText(LId.Params));
    Writeln('C10   ratios to BW 60 kg, BH 170 cm: c ', FmtG(LId.Params[C_PAR_C] / LP[C_PAR_C], 5), ', k3 ',
      FmtG(LId.Params[C_PAR_K3] / LP[C_PAR_K3], 5), ', k4 ', FmtG(LId.Params[C_PAR_K4] / LP[C_PAR_K4], 5),
      ' (mass ratio 74/60 = ', FmtG(LR, 5), ')');
  finally
    LId.Free;
  end;
end;

procedure C11;
var
  LA: TAnthro;
  LMask: TParamMask;
  LId: TKneeIdentifier;
  LJ0: Double;
  LI: Integer;
begin
  LA := MakeAnthro(60, 170, 9.81);
  for LI := 0 to C_NPAR - 1 do
    LMask[LI] := True;
  LId := Identify(One(0), LA, DefaultParams, LMask, DefaultIdentSettings, LJ0);
  try
    Writeln('C11 seven parameters: ', StatusText(LId.Status), ', ', LId.Iter, ' iterations, RMSE = ',
      FmtG(LId.Eval.RmseDeg, 5), ' deg');
    Writeln('C11   ', ParamText(LId.Params));
    Writeln('C11   k1 exp(k2 phi1) = ', FmtG(LId.Params[C_PAR_K1] * Exp(LId.Params[C_PAR_K2] * LId.Params[C_PAR_PHI1]), 6),
      ', k3 exp(-k4 phi2) = ', FmtG(LId.Params[C_PAR_K3] * Exp(-LId.Params[C_PAR_K4] * LId.Params[C_PAR_PHI2]), 6));
  finally
    LId.Free;
  end;
end;

procedure C12;
const
  CMu: array [0 .. 4] of Double = (0.05, 0.5, 5.0, 50.0, 500.0);
  CPlain: array [0 .. 2] of Double = (0.001, 0.01, 0.1);
var
  LA: TAnthro;
  LSet: TIdentSettings;
  LId: TKneeIdentifier;
  LJ0: Double;
  LI: Integer;
begin
  LA := MakeAnthro(60, 170, 9.81);
  for LI := 0 to High(CMu) do
  begin
    LSet := DefaultIdentSettings;
    LSet.Mu0 := CMu[LI];
    LId := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
    try
      Writeln('C12 scaled, mu0 = ', FmtG(CMu[LI], 4), ': ', StatusText(LId.Status), ', ', LId.Iter, ' iterations (',
        LId.Rejected, ' rejected), J = ', FmtG(LId.Eval.J, 6), ', RMSE = ', FmtG(LId.Eval.RmseDeg, 5), ' deg, k1 = ',
        FmtG(LId.Params[C_PAR_K1], 4), ', k2 = ', FmtG(LId.Params[C_PAR_K2], 4));
    finally
      LId.Free;
    end;
  end;
  for LI := 0 to High(CPlain) do
  begin
    LSet := DefaultIdentSettings;
    LSet.Mu0 := CPlain[LI];
    LSet.Scaled := False;
    LId := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
    try
      Writeln('C12 plain, mu0 = ', FmtG(CPlain[LI], 4), ': ', StatusText(LId.Status), ', ', LId.Iter,
        ' iterations (', LId.Rejected, ' rejected), J = ', FmtG(LId.Eval.J, 6), ', RMSE = ',
        FmtG(LId.Eval.RmseDeg, 5), ' deg');
    finally
      LId.Free;
    end;
  end;
end;

procedure C13;
var
  LR: TLseResult;
begin
  LR := RunLseDemo(1.68, 1.0, 0.01, 2.8, 43, 200, True);
  Writeln('C13 sheet form dy/df = t cos(2 pi f t), mu0 = 2.8, tau = 43: f = ', FmtG(LR.FinalFreq, 8),
    ' Hz, within 1 % from sample ', LR.SettleSample);
  Check('C13 sheet form reaches 1.68 Hz', Abs(LR.FinalFreq - 1.68) < 1.0e-3, LR.FinalFreq);
  WriteCsv('a5_lse_sheet', 'k,plant,model,error,dJdf,mu,f', [LR.K, LR.Plant, LR.Model, LR.Error, LR.Grad, LR.Mu,
    LR.Freq]);
  LR := RunLseDemo(1.68, 1.0, 0.01, 2.8, 43, 200, False);
  Writeln('C13 exact form 2 pi t cos(2 pi f t), same mu0: f = ', FmtG(LR.FinalFreq, 6), ' Hz (step 2 pi larger)');
  Check('C13 exact form with the same mu0 misses 1.68 Hz', Abs(LR.FinalFreq - 1.68) > 0.1, LR.FinalFreq);
  LR := RunLseDemo(1.68, 1.0, 0.01, 2.8 / (2 * Pi), 43, 200, False);
  Writeln('C13 exact form, mu0 = 2.8 / (2 pi): f = ', FmtG(LR.FinalFreq, 8), ' Hz, within 1 % from sample ',
    LR.SettleSample);
  Check('C13 exact form with mu0 / (2 pi) reaches 1.68 Hz', Abs(LR.FinalFreq - 1.68) < 1.0e-3, LR.FinalFreq);
end;

{ The earlier programs measure the angle from the vertical
  (theta_v = 90 deg - theta), use dt = 0.047 s, a Runge-Kutta-Nystrom
  step of one sample, m = 0.044 BW - 1.60, l = 0.517 m, the denominator
  m l^2/4 + I with I = m l^2/4 + m l^2/12, and the torque line
    tau = -C theta' + k1 exp(-k2 (theta - phi1)) + k3 exp(k4 (theta - phi2)) / 50
    theta'' = (tau pi/180 - m g l/2 sin theta) / (m l^2/4 + I)
  with phi in degrees converted inside the exponent. Each epoch restarts
  at theta_v = 73 deg and compares with 90 - y(67 + n), n < 305. }
procedure C14;
const
  CDt = 0.047;
var
  LM, LL, LI, LDen, LTh, LOm, LK1, LK2, LK3, LK4, LSq, LE, LC, LA1, LA2, LA3, LA4, LP1, LP2: Double;
  LN: Integer;

  function Acc(ATh, AOm: Double): Double;
  var
    LTau: Double;
  begin
    LTau := -LC * AOm + LA1 * Exp(-LA2 * (ATh - LP1 / 180 * Pi)) + LA3 * Exp(LA4 * (ATh - LP2 / 180 * Pi)) / 50;
    Result := (LTau / 180 * Pi - LM * 9.8 * LL / 2 * Sin(ATh)) / LDen;
  end;

begin
  LM := 0.044 * 60 - 1.60;
  LL := 0.517;
  LI := LM * Sqr(LL) / 4 + LM * Sqr(LL) / 12;
  LDen := LM * Sqr(LL) / 4 + LI;
  LC := 8.914831407539;
  LA1 := 53.094941133575;
  LA2 := 4.850740444632;
  LA3 := 4.351006286465;
  LA4 := 14.936148495263;
  LP1 := 13.369419388720;
  LP2 := 67.165221794310;
  Writeln('C14 earlier formulation: m = ', FmtG(LM, 4), ' kg, l = 0.517 m, denominator = ', FmtG(LDen, 5),
    ' kg m^2 = 7/12 m l^2 (m l^2/3 = ', FmtG(LM * Sqr(LL) / 3, 5), ')');
  LTh := DegToRad(73);
  LOm := 0;
  LSq := 0;
  for LN := 0 to 304 do
  begin
    LE := (90 - GData.ThetaDeg[67 + LN]) - RadToDeg(LTh);
    LSq := LSq + Sqr(LE);
    LK1 := 0.5 * CDt * Acc(LTh, LOm);
    LK2 := 0.5 * CDt * Acc(LTh + 0.5 * CDt * (LOm + 0.5 * LK1), LOm + LK1);
    LK3 := 0.5 * CDt * Acc(LTh + 0.5 * CDt * (LOm + 0.5 * LK1), LOm + LK2);
    LK4 := 0.5 * CDt * Acc(LTh + CDt * (LOm + LK3), LOm + 2 * LK3);
    LTh := LTh + CDt * (LOm + (LK1 + LK2 + LK3) / 3);
    LOm := LOm + (LK1 + 2 * LK2 + 2 * LK3 + LK4) / 3;
  end;
  Writeln('C14 replay with the reported parameters: RMSE = ', FmtG(Sqrt(LSq / 305), 5), ' deg over 305 samples, ',
    'start error ', FmtG((90 - GData.ThetaDeg[67]) - 73, 4), ' deg, final theta_v = ', FmtG(RadToDeg(LTh), 5), ' deg');
end;

procedure C15;
var
  LA: TAnthro;
  LId: TKneeIdentifier;
  LJ0, LEq, LRest: Double;
  LK: Integer;
  LFound: Boolean;
  LPose: TKneePose;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LId := Identify(One(0), LA, DefaultParams, DefaultMask, DefaultIdentSettings, LJ0);
  try
    LRest := 0;
    for LK := GTrials[0].Count - 43 to GTrials[0].Count - 1 do
      LRest := LRest + GData.ThetaDeg[GTrials[0].Release + LK];
    LRest := LRest / 43;
    LFound := StaticEquilibrium(LA, LId.Params, LEq);
    Check('C15 rest angle of the model found (deg)', LFound, RadToDeg(LEq));
    Writeln('C15 rest angle: model ', FmtG(RadToDeg(LEq), 6), ' deg, data (last 2 s of trial 1) ', FmtG(LRest, 6), ' deg');
    Check('C15 model rest angle within 1 deg of the data', Abs(RadToDeg(LEq) - LRest) < 1.0, RadToDeg(LEq) - LRest);
  finally
    LId.Free;
  end;
  LPose := KneePose(LA, DegToRad(90));
  Check('C15 pose at 90 deg: ankle straight below the knee (|x| < 1e-12 m)', Abs(LPose.Ankle.X) < 1.0e-12, 0);
  Check('C15 pose at 90 deg: ankle depth = L (m)', Abs(LPose.Ankle.Y + LA.Length) < 1.0e-12, -LPose.Ankle.Y);
  LPose := KneePose(LA, 0);
  Check('C15 pose at 0 deg: centre of mass at lc in front of the knee (m)', Abs(LPose.Com.X - LA.Lc) < 1.0e-12,
    LPose.Com.X);
  Check('C15 pose at 0 deg: toes point up (foot direction y)', LPose.FootDir.Y > 0.999, LPose.FootDir.Y);
end;

procedure C16;
var
  LA: TAnthro;
  LId: TKneeIdentifier;
  LJ0, LMax: Double;
  LLines: TTextLines;
  LF: TParamFile;
  LMsg: string;
  LI: Integer;
  LOk, LAll: Boolean;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LId := Identify(One(0), LA, DefaultParams, DefaultMask, DefaultIdentSettings, LJ0);
  try
    LLines := ParamFileLines(LId.Params, 60, 170, ['test comment']);
    LOk := ParseParamFile(LLines, DefaultParams, LF, LMsg);
    LMax := 0;
    LAll := True;
    for LI := 0 to C_NPAR - 1 do
    begin
      LMax := Max(LMax, Abs(LF.Params[LI] - LId.Params[LI]) / Max(1.0e-12, Abs(LId.Params[LI])));
      LAll := LAll and LF.Found[LI];
    end;
    Writeln('C16 file of the identified parameters (', Length(LLines), ' lines):');
    for LI := 0 to High(LLines) do
      Writeln('C16   ', LLines[LI]);
    Check('C16 round trip: all seven read back (largest relative difference)', LOk and LAll and (LMax < 1.0e-10),
      LMax);
    Check('C16 round trip: subject read back (BW kg)', LF.HasBody and (LF.BodyMass = 60) and (LF.BodyHeightCm = 170),
      LF.BodyMass);
  finally
    LId.Free;
  end;
  { parameter.txt of an earlier student program }
  LLines := ['C=8.942303468546', 'k1=54.7217489253611', 'k2=4.83410430622102', 'k3=4.35100937855856',
    'k4=14.9361364416359', 'phase_1=13.7438962017486', 'phase_2=67.1650208454214'];
  LOk := ParseParamFile(LLines, DefaultParams, LF, LMsg);
  Writeln('C16 earlier file: ', LMsg, ' earlier keys ', BoolToStr(LF.EarlierKeys, True), ', phi1 = ',
    FmtG(RadToDeg(LF.Params[C_PAR_PHI1]), 8), ' deg');
  Check('C16 earlier keys C, phase_1 and phase_2 read (phi1 in deg)', LOk and LF.EarlierKeys and
    (Abs(RadToDeg(LF.Params[C_PAR_PHI1]) - 13.7438962017486) < 1.0e-9), RadToDeg(LF.Params[C_PAR_PHI1]));
  { only one value, comma as decimal separator }
  LLines := ['# partial', 'k1 (N m) = 0,25'];
  LOk := ParseParamFile(LLines, DefaultParams, LF, LMsg);
  Writeln('C16 partial file: ', LMsg);
  Check('C16 partial file: k1 read, the others keep the start values', LOk and LF.Found[C_PAR_K1] and
    not LF.Found[C_PAR_C] and (LF.Params[C_PAR_K1] = 0.25) and (LF.Params[C_PAR_C] = DefaultParams[C_PAR_C]),
    LF.Params[C_PAR_K1]);
  LLines := ['k2=abc', 'c=0.4'];
  LOk := ParseParamFile(LLines, DefaultParams, LF, LMsg);
  Writeln('C16 broken file: ', LMsg);
  Check('C16 broken number is refused', not LOk, Ord(LOk));
  LLines := ['hello', 'x=1'];
  LOk := ParseParamFile(LLines, DefaultParams, LF, LMsg);
  Writeln('C16 file without parameters: ', LMsg);
  Check('C16 file without parameters is refused', not LOk, Ord(LOk));
end;

procedure C17;
var
  LA: TAnthro;
  LBatch, LRt: TKneeIdentifier;
  LJ0, LT, LMax: Double;
  LPasses, LTicks, LIdx, LI: Integer;
begin
  Check('C17 pass index after 1 s at x1 (T = 3/64 s)', PassSampleIndex(1.0, 1.0, 3.0 / 64.0, 256) = 21,
    PassSampleIndex(1.0, 1.0, 3.0 / 64.0, 256));
  Check('C17 pass index after 1 s at x20 is capped at the pass length', PassSampleIndex(1.0, 20.0, 3.0 / 64.0, 256) =
    256, PassSampleIndex(1.0, 20.0, 3.0 / 64.0, 256));
  Check('C17 pass index for a zero period is 0', PassSampleIndex(1.0, 1.0, 0.0, 256) = 0, 0);
  LA := MakeAnthro(60, 170, 9.81);
  LBatch := Identify(One(0), LA, DefaultParams, DefaultMask, DefaultIdentSettings, LJ0);
  LRt := TKneeIdentifier.Create(GData, One(0), LA, DefaultParams, DefaultMask, C_DEFAULT_SUBSTEPS,
    DefaultIdentSettings);
  try
    { timer ticks of 15 ms at x20: a pass ends when its sample index reaches
      the trial length, then one iteration is made }
    LPasses := 0;
    LTicks := 0;
    LT := 0;
    while (LRt.Status = isRunning) and (LPasses < 100000) do
    begin
      LT := LT + 0.015;
      Inc(LTicks);
      LIdx := PassSampleIndex(LT, 20.0, GData.Period, GTrials[0].Count);
      if LIdx >= GTrials[0].Count then
      begin
        LRt.Step;
        Inc(LPasses);
        LT := 0;
      end;
    end;
    LMax := 0;
    for LI := 0 to C_NPAR - 1 do
      LMax := Max(LMax, Abs(LRt.Params[LI] - LBatch.Params[LI]));
    Writeln('C17 real time x20: ', LPasses, ' passes, ', LTicks, ' ticks of 15 ms (', FmtF(LTicks * 0.015, '0.0'),
      ' s), ', StatusText(LRt.Status), ', RMSE = ', FmtG(LRt.Eval.RmseDeg, 6), ' deg');
    Check('C17 one iteration per pass: same parameters as the batch run (largest difference)',
      (LRt.Status = LBatch.Status) and (LRt.Iter = LBatch.Iter) and (LMax = 0), LMax);
  finally
    LRt.Free;
    LBatch.Free;
  end;
end;

procedure C18;
var
  LPoseNeg: TKneePose;
  LA: TAnthro;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LPoseNeg := KneePose(LA, DegToRad(-10.0));
  Writeln('C18 angle convention (horizontal thigh): theta = theta_clin, theta_v = 90 - theta');
  Writeln('C18   -10 deg -> ', AngleRegionText(-10.0), ', theta_v = ', FmtF(VerticalAngleDeg(-10.0), '0.0'),
    ' deg, ankle y = ', FmtF(LPoseNeg.Ankle.Y, '0.0000'), ' m (> 0 above horizontal)');
  Writeln('C18     0 deg -> ', AngleRegionText(0.0), ', theta_v = ', FmtF(VerticalAngleDeg(0.0), '0.0'), ' deg');
  Writeln('C18    90 deg -> ', AngleRegionText(90.0), ', theta_v = ', FmtF(VerticalAngleDeg(90.0), '0.0'), ' deg');
  Check('C18 clinical angle equals horizontal angle at -10 deg', Abs(ClinicalAngleDeg(-10.0) - (-10.0)) < 1.0e-12,
    ClinicalAngleDeg(-10.0));
  Check('C18 vertical angle conversion at 73 deg', Abs(VerticalAngleDeg(73.0) - 17.0) < 1.0e-12,
    VerticalAngleDeg(73.0));
  Check('C18 negative angle raises ankle above horizontal (m)', LPoseNeg.Ankle.Y > 0.05, LPoseNeg.Ankle.Y);
  Check('C18 region labels match neutral-zero convention',
    (AngleRegionText(-5.0) = 'hyperextension') and (AngleRegionText(0.0) = 'full extension') and
    (AngleRegionText(73.0) = 'flexion'), 1);
end;

procedure C19;
var
  LA: TAnthro;
  LSet: TIdentSettings;
  LId, LIdPos: TKneeIdentifier;
  LJ0, LDamp, LExt, LFlex, LNet0, LMinDeg, LMaxDeg: Double;
  LSimFree, LSimStop, LSimPos: TSimResult;
  LK: Integer;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LSet := DefaultIdentSettings;
  LId := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
  try
    TorqueParts(0.0, 0.0, LId.Params, LDamp, LExt, LFlex);
    LNet0 := LA.GravTorque + LExt + LFlex;
    Writeln('C19 trial 1 default contacts = ', LId.Eval.Contacts, ', net static torque at 0 deg = ',
      FmtF(LNet0, '0.000'), ' N m');
    Check('C19 trial 1 does not touch -5 deg stop (contacts = 0)', LId.Eval.Contacts = 0, LId.Eval.Contacts);
    Check('C19 unconstrained k1 < 0 gives negative net torque at 0 deg (N m)', LNet0 < 0.0, LNet0);
    LSimFree := Simulate(LA, LId.Params, 0.0, 0.0, GData.Period, 256, C_DEFAULT_SUBSTEPS, False, False, -5.0);
    LSimStop := Simulate(LA, LId.Params, 0.0, 0.0, GData.Period, 256, C_DEFAULT_SUBSTEPS, False, True, -5.0);
    LMinDeg := 1.0e9;
    for LK := 0 to LSimStop.Done - 1 do
      LMinDeg := Min(LMinDeg, RadToDeg(LSimStop.Theta[LK]));
    Writeln('C19 release at 0 deg, stop OFF: Ok = ', LSimFree.Ok, ', done = ', LSimFree.Done,
      '; stop ON (-5 deg): Ok = ', LSimStop.Ok, ', min theta = ', FmtF(LMinDeg, '0.000'),
      ' deg, contacts = ', LSimStop.Contacts);
    Check('C19 release at 0 deg without stop diverges', not LSimFree.Ok, LSimFree.Done);
    Check('C19 release at 0 deg with -5 deg stop stays clamped', LSimStop.Ok and (Abs(LMinDeg - (-5.0)) < 1.0e-9) and
      (LSimStop.Contacts > 0), LSimStop.Contacts);
  finally
    LId.Free;
  end;
  LSet := DefaultIdentSettings;
  LSet.NonNegK1 := True;
  LIdPos := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
  try
    LSimPos := Simulate(LA, LIdPos.Params, 0.0, 0.0, GData.Period, 256, C_DEFAULT_SUBSTEPS, False, True, -5.0);
    LMinDeg := 1.0e9;
    LMaxDeg := -1.0e9;
    for LK := 0 to LSimPos.Done - 1 do
    begin
      LMinDeg := Min(LMinDeg, RadToDeg(LSimPos.Theta[LK]));
      LMaxDeg := Max(LMaxDeg, RadToDeg(LSimPos.Theta[LK]));
    end;
    Writeln('C19 trial 1 with k1 >= 0: ', StatusText(LIdPos.Status), ', ', LIdPos.Iter, ' iterations, RMSE = ',
      FmtF(LIdPos.Eval.RmseDeg, '0.0000'), ' deg, k1 = ', FmtG(LIdPos.Params[C_PAR_K1], 5),
      ', release at 0 deg range [', FmtF(LMinDeg, '0.00'), ', ', FmtF(LMaxDeg, '0.00'), '] deg');
    Check('C19 constrained k1 >= 0 enforced', LIdPos.Params[C_PAR_K1] >= 0.0, LIdPos.Params[C_PAR_K1]);
    Check('C19 constrained k1 >= 0 release at 0 deg stays >= 0 without contact',
      LSimPos.Ok and (LSimPos.Contacts = 0) and (LMinDeg >= -1.0e-9), LMinDeg);
  finally
    LIdPos.Free;
  end;
end;

procedure C20;
var
  LA: TAnthro;
  LSet: TIdentSettings;
  LBase, LMeas, LSyn05, LSyn01, LImm: TKneeIdentifier;
  LJ0: Double;
  LSynSim: TSimResult;
  LSynData: TKneeData;
  LSynTr: TTrialArray;
  LK: Integer;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LSet := DefaultIdentSettings;
  LBase := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
  try
    { Measured trial 1 cannot reach 0.5 deg }
    LSet := DefaultIdentSettings;
    LSet.TargetRmseDeg := 0.5;
    LMeas := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
    try
      Writeln('C20 measured trial 1 target 0.5 deg: ', StatusText(LMeas.Status), ', ', LMeas.Iter,
        ' iterations, RMSE = ', FmtF(LMeas.Eval.RmseDeg, '0.0000'), ' deg');
      Check('C20 measured trial 1 does not falsely hit 0.5 deg target',
        (LMeas.Status = isConverged) and (LMeas.Eval.RmseDeg > 0.5), LMeas.Eval.RmseDeg);
    finally
      LMeas.Free;
    end;
    { Immediate stop when initial RMSE is already below target }
    LSet := DefaultIdentSettings;
    LSet.TargetRmseDeg := 20.0;
    LImm := Identify(One(0), LA, DefaultParams, DefaultMask, LSet, LJ0);
    try
      Check('C20 target 20 deg reached immediately at iter 0',
        (LImm.Status = isTargetReached) and (LImm.Iter = 0), LImm.Iter);
    finally
      LImm.Free;
    end;
    { Synthetic noiseless trial from identified trial 1 parameters }
    LSynSim := Simulate(LA, LBase.Params, GTrials[0].Theta0, 0.0, GData.Period, 256, C_DEFAULT_SUBSTEPS, False);
    LSynData.FileName := 'synthetic_noiseless';
    LSynData.Count := 256;
    LSynData.Skipped := 0;
    LSynData.Period := GData.Period;
    SetLength(LSynData.T, 256);
    SetLength(LSynData.ThetaDeg, 256);
    for LK := 0 to 255 do
    begin
      LSynData.T[LK] := LK * GData.Period;
      LSynData.ThetaDeg[LK] := RadToDeg(LSynSim.Theta[LK]);
    end;
    SetLength(LSynTr, 1);
    LSynTr[0].Release := 0;
    LSynTr[0].Count := 256;
    LSynTr[0].TRelease := 0.0;
    LSynTr[0].Theta0 := GTrials[0].Theta0;
    LSynTr[0].Omega0 := 0.0;

    LSet := DefaultIdentSettings;
    LSet.TargetRmseDeg := 0.5;
    LSyn05 := TKneeIdentifier.Create(LSynData, LSynTr, LA, DefaultParams, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
    try
      while LSyn05.Step do
        ;
      Writeln('C20 synthetic noiseless target 0.5 deg (mu0=0.5): ', StatusText(LSyn05.Status), ', ', LSyn05.Iter,
        ' iterations, RMSE = ', FmtF(LSyn05.Eval.RmseDeg, '0.0000'), ' deg');
      Check('C20 synthetic noiseless reaches 0.5 deg target',
        (LSyn05.Status = isTargetReached) and (LSyn05.Eval.RmseDeg <= 0.5), LSyn05.Iter);
    finally
      LSyn05.Free;
    end;

    LSet := DefaultIdentSettings;
    LSet.TargetRmseDeg := 0.1;
    LSyn01 := TKneeIdentifier.Create(LSynData, LSynTr, LA, DefaultParams, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
    try
      while LSyn01.Step do
        ;
      Writeln('C20 synthetic noiseless target 0.1 deg (mu0=0.5): ', StatusText(LSyn01.Status), ', ', LSyn01.Iter,
        ' iterations, RMSE = ', FmtF(LSyn01.Eval.RmseDeg, '0.0000'), ' deg');
      Check('C20 synthetic noiseless reaches 0.1 deg target',
        (LSyn01.Status = isTargetReached) and (LSyn01.Eval.RmseDeg <= 0.1), LSyn01.Iter);
    finally
      LSyn01.Free;
    end;
  finally
    LBase.Free;
  end;
end;

procedure C21;
var
  LA: TAnthro;
  LOff, LOneOff: TTrialArray;
  LP: TParams;
  LSet: TIdentSettings;
  LId, LCap: TKneeIdentifier;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LOff := DetectTrials(GData, C_DEFAULT_SAMPLES, C_DEFAULT_RELEASE_OFFSET);
  Writeln('C21 release offset ', C_DEFAULT_RELEASE_OFFSET, ' (',
    FmtF(C_DEFAULT_RELEASE_OFFSET * GData.Period, '0.000'), ' s): trial 1 start sample ',
    LOff[0].Release, ', count ', LOff[0].Count, ', theta0 = ',
    FmtF(RadToDeg(LOff[0].Theta0), '0.00'), ' deg, omega0 = ',
    FmtF(LOff[0].Omega0, '0.0000'), ' rad/s');
  Check('C21 offset 8 shifts trial 1 release to sample 78',
    (Length(LOff) = 3) and (LOff[0].Release = 78) and (LOff[0].Count = 248), LOff[0].Release);
  Check('C21 offset 8 initial velocity omega0 > 4 rad/s (rad/s)',
    (LOff[0].Omega0 > 4.0) and (LOff[0].Omega0 < 6.0), LOff[0].Omega0);

  SetLength(LOneOff, 1);
  LOneOff[0] := LOff[0];
  LP := DefaultParams;
  LP[C_PAR_C] := 0.30;
  LP[C_PAR_K1] := 4.50;
  LP[C_PAR_K2] := 0.35;
  LP[C_PAR_K3] := -5.50;
  LP[C_PAR_K4] := 0.58;
  LSet := DefaultIdentSettings;
  LSet.TargetRmseDeg := 0.5;
  LId := TKneeIdentifier.Create(GData, LOneOff, LA, LP, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
  try
    while LId.Step do
      ;
    Writeln('C21 measured trial 1 offset 8 (tuned start, target 0.5 deg): ', StatusText(LId.Status), ', ',
      LId.Iter, ' iterations, RMSE = ', FmtF(LId.Eval.RmseDeg, '0.0000'), ' deg, k1 = ',
      FmtF(LId.Params[C_PAR_K1], '0.00000'));
    Check('C21 offset 8 tuned RMSE below 1.15 deg (above 0.5 deg floor)',
      (LId.Status = isConverged) and (LId.Eval.RmseDeg < 1.15) and (LId.Eval.RmseDeg > 0.5), LId.Eval.RmseDeg);
    Check('C21 offset 8 yields physiological positive k1 > 0 (N m)',
      LId.Params[C_PAR_K1] > 0.0, LId.Params[C_PAR_K1]);
    Check('C21 convergence above target triggers diagnostic message',
      Pos('above target RMSE', LId.Msg) > 0, 1);
  finally
    LId.Free;
  end;

  LSet := DefaultIdentSettings;
  LSet.TargetRmseDeg := 0.5;
  LSet.MaxIter := 50;
  LCap := TKneeIdentifier.Create(GData, LOneOff, LA, DefaultParams, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
  try
    while LCap.Step do
      ;
    Check('C21 safety cap reached above target triggers diagnostic message',
      (LCap.Status = isMaxIter) and (Pos('above target RMSE', LCap.Msg) > 0), LCap.Iter);
  finally
    LCap.Free;
  end;
end;

procedure C22;
var
  LA: TAnthro;
  LOff, LOneOff, LSynTr: TTrialArray;
  LP, LTrue: TParams;
  LSet: TIdentSettings;
  LId, LSynId: TKneeIdentifier;
  LSynSim: TSimResult;
  LSynData: TKneeData;
  LK, LExtra: Integer;
begin
  LA := MakeAnthro(60, 170, 9.81);
  LOff := DetectTrials(GData, C_DEFAULT_SAMPLES, C_DEFAULT_RELEASE_OFFSET);
  SetLength(LOneOff, 1);
  LOneOff[0] := LOff[0];
  LP := DefaultParams;
  LP[C_PAR_C] := 0.30;
  LP[C_PAR_K1] := 4.50;
  LP[C_PAR_K2] := 0.35;
  LP[C_PAR_K3] := -5.50;
  LP[C_PAR_K4] := 0.58;

  { Locked-iteration / manual-stop mode: MaxIter = 0, StopOnPlateau = False }
  LSet := DefaultIdentSettings;
  LSet.MaxIter := 0;
  LSet.StopOnPlateau := False;
  LSet.TargetRmseDeg := 0.5;
  LId := TKneeIdentifier.Create(GData, LOneOff, LA, LP, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
  try
    LExtra := 0;
    while (LId.Status = isRunning) and (LExtra < 10) do
    begin
      LId.Step;
      if LId.PlateauReached then
        Inc(LExtra);
    end;
    Writeln('C22 locked-iter plateau mode (off=8, target 0.5 deg): plateau at iter ', LId.PlateauIter,
      ', kept running to iter ', LId.Iter, ', RMSE = ', FmtF(LId.Eval.RmseDeg, '0.0000'), ' deg');
    Check('C22 plateau detected and solver keeps running live until manual Stop',
      (LId.Status = isRunning) and LId.PlateauReached and (LId.PlateauIter > 0) and
      (LId.Iter = LId.PlateauIter + 9) and (Pos('plateau', LowerCase(LId.PlateauMsg)) > 0), LId.Iter);
    Check('C22 plateau RMSE matches measured floor (~1.10 deg > 0.5 deg target)',
      (LId.Eval.RmseDeg > 0.5) and (LId.Eval.RmseDeg < 1.15), LId.Eval.RmseDeg);
    LId.Stop('Manual Stop after plateau warning.');
    Check('C22 manual Stop transitions running plateau cleanly to isStopped',
      LId.Status = isStopped, LId.Iter);
  finally
    LId.Free;
  end;

  { Same locked-iteration mode on noiseless synthetic data MUST auto-stop at Target RMSE }
  LTrue := DefaultParams;
  LTrue[C_PAR_C] := 0.35;
  LTrue[C_PAR_K1] := 1.20;
  LTrue[C_PAR_K2] := 3.20;
  LTrue[C_PAR_K3] := -1.80;
  LTrue[C_PAR_K4] := 2.40;
  LSynSim := Simulate(LA, LTrue, GTrials[0].Theta0, 0.0, GData.Period, 256, C_DEFAULT_SUBSTEPS, False);
  LSynData.FileName := 'synthetic_c22';
  LSynData.Skipped := 0;
  LSynData.Period := GData.Period;
  SetLength(LSynData.T, 256);
  SetLength(LSynData.ThetaDeg, 256);
  for LK := 0 to 255 do
  begin
    LSynData.T[LK] := LK * GData.Period;
    LSynData.ThetaDeg[LK] := RadToDeg(LSynSim.Theta[LK]);
  end;
  SetLength(LSynTr, 1);
  LSynTr[0].Release := 0;
  LSynTr[0].Count := 256;
  LSynTr[0].TRelease := 0.0;
  LSynTr[0].Theta0 := GTrials[0].Theta0;
  LSynTr[0].Omega0 := 0.0;

  LSynId := TKneeIdentifier.Create(LSynData, LSynTr, LA, DefaultParams, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
  try
    while LSynId.Step do
      ;
    Writeln('C22 locked-iter synthetic target 0.5 deg: ', StatusText(LSynId.Status), ', ', LSynId.Iter,
      ' iterations, RMSE = ', FmtF(LSynId.Eval.RmseDeg, '0.0000'), ' deg');
    Check('C22 locked-iter mode auto-stops when Target RMSE 0.5 deg is reached',
      (LSynId.Status = isTargetReached) and (not LSynId.PlateauReached) and (LSynId.Eval.RmseDeg <= 0.5),
      LSynId.Iter);
  finally
    LSynId.Free;
  end;
end;

{ C23: Demo-2 revision (ISS-191) verification: per-trial RMSE consistency in
  All-3 combined evaluation, deep-training Trial 3 off=8 convergence, and
  deep-offset off=60 (< 0.85 deg) under pure Equations 1.3-1.4. }
procedure C23;
var
  LA: TAnthro;
  LAll8, LTr3, LTr60: TTrialArray;
  LP: TParams;
  LSet: TIdentSettings;
  LId: TKneeIdentifier;
  LEv: TEvaluation;
  LSumSq, LRecomb: Double;
  LI, LTotalN: Integer;
begin
  Writeln;
  Writeln('Case C23: Per-trial RMSE breakdown, Trial 3 off=8, and off=60 window (ISS-191)');
  LA := MakeAnthro(60, 170, 9.81);
  LP := DefaultParams;
  LP[C_PAR_C] := 0.30;
  LP[C_PAR_K1] := 4.50;
  LP[C_PAR_K2] := 0.35;
  LP[C_PAR_K3] := -5.50;
  LP[C_PAR_K4] := 0.58;

  LAll8 := DetectTrials(GData, C_DEFAULT_SAMPLES, C_DEFAULT_RELEASE_OFFSET);
  LEv := Evaluate(GData, LAll8, LA, LP, C_DEFAULT_SUBSTEPS, False);
  LSumSq := 0.0;
  LTotalN := 0;
  for LI := 0 to High(LAll8) do
  begin
    LSumSq := LSumSq + LAll8[LI].Count * Sqr(LEv.TrialRmseDeg[LI]);
    Inc(LTotalN, LAll8[LI].Count);
  end;
  LRecomb := Sqrt(LSumSq / Max(1, LTotalN));
  Writeln('C23 All-3 off=8 per-trial RMSE: T1 = ', FmtF(LEv.TrialRmseDeg[0], '0.0000'),
    ', T2 = ', FmtF(LEv.TrialRmseDeg[1], '0.0000'), ', T3 = ', FmtF(LEv.TrialRmseDeg[2], '0.0000'),
    ' deg -> combined = ', FmtF(LEv.RmseDeg, '0.0000'), ' deg (N = ', LTotalN, ')');
  Check('C23 TrialRmseDeg has 3 entries matching combined RMSE to 1e-12',
    (Length(LEv.TrialRmseDeg) = 3) and (Abs(LRecomb - LEv.RmseDeg) < 1.0e-12), Abs(LRecomb - LEv.RmseDeg));

  SetLength(LTr3, 1);
  LTr3[0] := LAll8[2];
  LSet := DefaultIdentSettings;
  LSet.MaxIter := 2000;
  LSet.TargetRmseDeg := 0.0;
  LSet.StopOnPlateau := True;
  LId := TKneeIdentifier.Create(GData, LTr3, LA, LP, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
  try
    while LId.Step do
      ;
    Writeln('C23 Trial 3 off=8 (N = ', LTr3[0].Count, '): RMSE = ', FmtF(LId.Eval.RmseDeg, '0.0000'),
      ' deg, k1 = ', FmtF(LId.Params[C_PAR_K1], '0.0000'), ' N m (', LId.Iter, ' iter)');
    Check('C23 Trial 3 off=8 achieves physiological k1 > 0 and RMSE < 1.07 deg',
      (LId.Eval.RmseDeg < 1.07) and (LId.Params[C_PAR_K1] > 0.0), LId.Eval.RmseDeg);
  finally
    LId.Free;
  end;

  LAll8 := DetectTrials(GData, C_DEFAULT_SAMPLES, 60);
  SetLength(LTr60, 1);
  LTr60[0] := LAll8[0];
  LSet.MaxIter := 3000;
  LSet.Tau := 3000;
  LId := TKneeIdentifier.Create(GData, LTr60, LA, LP, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
  try
    while LId.Step do
      ;
    Writeln('C23 Trial 1 off=60 (N = ', LTr60[0].Count, '): RMSE = ', FmtF(LId.Eval.RmseDeg, '0.0000'),
      ' deg, k1 = ', FmtF(LId.Params[C_PAR_K1], '0.0000'), ' N m (', LId.Iter, ' iter)');
    Check('C23 Trial 1 off=60 reaches < 0.85 deg under pure Eq. 1.3-1.4 with k1 > 0',
      (LId.Eval.RmseDeg < 0.85) and (LId.Params[C_PAR_K1] > 0.0), LId.Eval.RmseDeg);
  finally
    LId.Free;
  end;
end;

var
  LMsg, LFile: string;
  LI: Integer;
begin
  LFile := '../../passsive2 (1).DAT';
  LI := 1;
  while LI <= ParamCount do
  begin
    if ParamStr(LI) = '--csv' then
    begin
      GCsvDir := ParamStr(LI + 1);
      Inc(LI);
    end
    else
      LFile := ParamStr(LI);
    Inc(LI);
  end;
  if not LoadKneeData(LFile, GData, LMsg) then
  begin
    Writeln('Data file: ', LMsg);
    Halt(100);
  end;
  GTrials := DetectTrials(GData, C_DEFAULT_SAMPLES);
  if Length(GTrials) < 3 then
  begin
    Writeln('Fewer than three trials found.');
    Halt(101);
  end;
  C1;
  C2;
  C3;
  C4;
  C5C6;
  C7;
  C8;
  C9;
  C10;
  C11;
  C12;
  C13;
  C14;
  C15;
  C16;
  C17;
  C18;
  C19;
  C20;
  C21;
  C22;
  C23;
  Writeln;
  Writeln('Failed checks: ', GFailures);
  Halt(GFailures);
end.

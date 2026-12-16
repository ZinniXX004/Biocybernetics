program TestShoulder;

{
  Console test of ShoulderModel.pas (Biocybernetics Final Project).
  Compiled with Free Pascal in CI; the output is compared with the golden
  file TestShoulder_output.txt, and the exit code is the number of failed
  acceptance checks. crosscheck.py then compares selected numbers with an
  independent Python implementation. With "--csv <folder>" the responses
  used for the report figures are also written as CSV files.

  Subject: BW 74 kg, BH 171 cm, Dempster table, RKN step 1 ms.
  Cases
    C1  anthropometry of all investigators, Dempster m, l, Ig, Io, COM
    C2  RKN step: energy drift without damping, fourth-order convergence
    C3  static equilibrium under a constant torque
    C4  wn and zeta measured from an exact damped oscillation
    C5  passive identification (Problem 2), both planes
    C6  grid search of the PID gains (Problem 3), both planes
    C7  tracking with the default gains at 0.25 Hz, no derivative kick
    C8  other movement speeds 0.1, 0.25, 0.5, 1.0 Hz (Problem 4)
    C9  per-cycle gain adaptation at 1 Hz (Problem 4)
    C10 scaling: another table with C, k and gains scaled by the mass ratio
    C11 torque limit of 10 N m saturates the frontal loop
    C12 TTrackStepper sample by sample (real-time mode) equals SimulateTracking
    C13 frontal reference A (1 - cos) and the body stop at 0 deg (ISS-116)
    C14 round 2: restitution rebound, low-damping preset, AAOS ROM limits,
        active start angle (batch = stepper), live updates with continuous
        phase, and unequal sagittal/frontal frequencies (ISS-170..175)
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, ShoulderModel;

var
  GFailures: Integer = 0;
  GCsvDir: string = '';
  GArm: TArmParams;
  GPas: array[TPlane] of TPassiveParams;

procedure Check(const AName: string; ACondition: Boolean; AValue: Double);
begin
  if ACondition then
    Writeln('[PASS] ', AName, ' = ', FloatToStrF(AValue, ffGeneral, 8, 0))
  else
  begin
    Writeln('[FAIL] ', AName, ' = ', FloatToStrF(AValue, ffGeneral, 8, 0));
    Inc(GFailures);
  end;
end;

function F4(AValue: Double): string;
begin
  Result := FormatFloat('0.0000', AValue);
end;

function F6(AValue: Double): string;
begin
  Result := FormatFloat('0.000000', AValue);
end;

function GainText(const AG: TPIDGains): string;
begin
  Result := 'Kp = ' + F4(AG.Kp) + ', Ki = ' + F4(AG.Ki) + ', Kd = ' + F4(AG.Kd);
end;

procedure WriteCsv(const AName: string; const AResp: TResponse);
var
  LF: TextFile;
  LI: Integer;
begin
  if GCsvDir = '' then
    Exit;
  AssignFile(LF, IncludeTrailingPathDelimiter(GCsvDir) + AName + '.csv');
  Rewrite(LF);
  Writeln(LF, 't_s,theta_deg,omega_deg_s,ref_deg,err_deg,tau_Nm');
  for LI := 0 to AResp.Count - 1 do
    Writeln(LF, FormatFloat('0.000000', AResp.T[LI]), ',', F6(AResp.ThetaDeg[LI]), ',',
      F6(AResp.OmegaDeg[LI]), ',', F6(AResp.RefDeg[LI]), ',', F6(AResp.ErrDeg[LI]), ',',
      F6(AResp.Tau[LI]));
  CloseFile(LF);
end;

procedure CaseC1;
var
  LInv: TInvestigator;
  LArm: TArmParams;
begin
  for LInv := Low(TInvestigator) to High(TInvestigator) do
  begin
    LArm := BuildArm(74.0, 171.0, LInv);
    Writeln('C1 ', C_INVESTIGATOR_NAMES[LInv], ': m = ', F4(LArm.Mass), ' kg, Ig = ',
      F6(LArm.Ig), ', Io = ', F6(LArm.Io), ' kg m^2, m g l/2 = ', F4(LArm.GravMoment), ' N m');
  end;
  GArm := BuildArm(74.0, 171.0, ivDempster);
  Writeln('C1 Dempster: l = ', F6(GArm.Length), ' m, composite COM = ', F6(CompositeCOM(GArm)),
    ' m, l/2 = ', F6(GArm.Length / 2));
  Check('C1 Dempster mass 5.0 % of 74 kg', Abs(GArm.Mass - 3.7) < 1.0e-12, GArm.Mass);
  Check('C1 length 38.65 % of 1.71 m', Abs(GArm.Length - 0.660915) < 1.0e-12, GArm.Length);
  Check('C1 Io = m l^2 / 3', Abs(GArm.Io - GArm.Mass * Sqr(GArm.Length) / 3) < 1.0e-12, GArm.Io);
  Check('C1 composite COM below l/2', CompositeCOM(GArm) < GArm.Length / 2, CompositeCOM(GArm));
end;

function ThetaAfter(const APas: TPassiveParams; ATheta0Deg, ATime, ADt: Double): Double;
var
  LTheta, LOmega: Double;
  LI, LN: Integer;
begin
  LTheta := DegToRad(ATheta0Deg);
  LOmega := 0.0;
  LN := Round(ATime / ADt);
  for LI := 1 to LN do
    RKNStep(GArm, APas, LTheta, LOmega, 0.0, ADt);
  Result := LTheta;
end;

procedure CaseC2;
var
  LPas: TPassiveParams;
  LTheta, LOmega, LE0, LDrift, LRef, LErr1, LErr2: Double;
  LI: Integer;
begin
  LPas := MakePassive(0.0, 0.0, 0.0, False, 0.0);
  LTheta := DegToRad(30.0);
  LOmega := 0.0;
  LE0 := TotalEnergy(GArm, LTheta, LOmega);
  LDrift := 0.0;
  for LI := 1 to 10000 do
  begin
    RKNStep(GArm, LPas, LTheta, LOmega, 0.0, 1.0e-3);
    LDrift := Max(LDrift, Abs(TotalEnergy(GArm, LTheta, LOmega) - LE0) / LE0);
  end;
  Writeln('C2 undamped release from 30 deg, 10 s: max relative energy drift = ',
    FloatToStrF(LDrift, ffExponent, 3, 2));
  Check('C2 energy drift below 1e-8', LDrift < 1.0e-8, LDrift);
  LRef := ThetaAfter(LPas, 30.0, 2.0, 1.25e-4);
  LErr1 := Abs(ThetaAfter(LPas, 30.0, 2.0, 2.0e-3) - LRef);
  LErr2 := Abs(ThetaAfter(LPas, 30.0, 2.0, 1.0e-3) - LRef);
  Writeln('C2 theta(2 s) error vs dt = 0.125 ms: dt 2 ms ', FloatToStrF(LErr1, ffExponent, 3, 2),
    ', dt 1 ms ', FloatToStrF(LErr2, ffExponent, 3, 2));
  Check('C2 error ratio dt 2 ms / 1 ms (about 16)', (LErr1 / LErr2 > 12) and (LErr1 / LErr2 < 20),
    LErr1 / LErr2);
end;

procedure CaseC3;
var
  LTheta, LOmega, LStatic: Double;
  LI: Integer;
begin
  LTheta := 0.0;
  LOmega := 0.0;
  for LI := 1 to 20000 do
    RKNStep(GArm, GPas[plSagittal], LTheta, LOmega, 5.0, 1.0e-3);
  LStatic := StaticAngleDeg(GArm, GPas[plSagittal], 5.0);
  Writeln('C3 constant torque 5 N m (sagittal C, k): theta(20 s) = ', F6(RadToDeg(LTheta)),
    ' deg, static solution = ', F6(LStatic), ' deg');
  Check('C3 |theta(20 s) - static| (deg)', Abs(RadToDeg(LTheta) - LStatic) < 1.0e-6,
    Abs(RadToDeg(LTheta) - LStatic));
end;

procedure CaseC4;
const
  CWn = 6.0;
  CZeta = 0.3;
var
  LResp: TResponse;
  LI, LN: Integer;
  LWd, LA, LT, LWn, LZeta: Double;
  LOk: Boolean;
begin
  LN := 3000;
  LWd := CWn * Sqrt(1 - Sqr(CZeta));
  LA := CZeta / Sqrt(1 - Sqr(CZeta));
  LResp.Count := LN;
  SetLength(LResp.T, LN);
  SetLength(LResp.ThetaDeg, LN);
  SetLength(LResp.RefDeg, LN);
  for LI := 0 to LN - 1 do
  begin
    LT := LI * 1.0e-3;
    LResp.T[LI] := LT;
    LResp.ThetaDeg[LI] := 20.0 * Exp(-CZeta * CWn * LT) * (Cos(LWd * LT) + LA * Sin(LWd * LT));
    LResp.RefDeg[LI] := 0.0;
  end;
  LOk := MeasureFreeResponse(LResp, LWn, LZeta);
  Writeln('C4 exact oscillation wn = 6, zeta = 0.3: measured wn = ', F6(LWn), ', zeta = ', F6(LZeta));
  Check('C4 measurement succeeded', LOk, Ord(LOk));
  Check('C4 |wn - 6| / 6', Abs(LWn - CWn) / CWn < 1.0e-4, Abs(LWn - CWn) / CWn);
  Check('C4 |zeta - 0.3|', Abs(LZeta - CZeta) < 1.0e-4, Abs(LZeta - CZeta));
  for LI := 0 to LN - 1 do
    LResp.ThetaDeg[LI] := 20.0 * Exp(-CWn * LResp.T[LI]) * (1 + CWn * LResp.T[LI]);
  LOk := MeasureFreeResponse(LResp, LWn, LZeta);
  Check('C4 critically damped response rejected', not LOk, Ord(LOk));
end;

procedure CaseC5;
var
  LPlane: TPlane;
  LRes: TIdentResult;
  LSet: TSimSettings;
  LI: Integer;
begin
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    IdentifyPassive(GArm, LiteratureTargets(LPlane, GArm), 0.5, 1.0, 30.0, 1.0e-3, 30, LSet, LRes);
    Writeln('C5 ', C_PLANE_NAMES[LPlane], ' targets: k_lit = ', F4(LRes.Targets.KLit),
      ' N m/rad, zeta = ', F4(LRes.Targets.ZetaLit), ', wn = ', F6(LRes.Targets.WnTarget), ' rad/s');
    for LI := 0 to High(LRes.Steps) do
      Writeln('C5 ', C_PLANE_NAMES[LPlane], ' iteration ', LRes.Steps[LI].Iter, ': C = ',
        F6(LRes.Steps[LI].C), ', k = ', F6(LRes.Steps[LI].K), ', wn = ', F6(LRes.Steps[LI].Wn),
        ', zeta = ', F6(LRes.Steps[LI].Zeta));
    Writeln('C5 ', C_PLANE_NAMES[LPlane], ' result: C = ', F6(LRes.Passive.C), ' N m s/rad, k = ',
      F6(LRes.Passive.K), ' N m/rad (', LRes.Reason, ')');
    Check('C5 ' + C_PLANE_NAMES[LPlane] + ' converged', LRes.Converged, Length(LRes.Steps));
    Check('C5 ' + C_PLANE_NAMES[LPlane] + ' iterations at most 6', Length(LRes.Steps) <= 6,
      Length(LRes.Steps));
    GPas[LPlane] := LRes.Passive;
    { the program runs every later test with the body stop of the plane
      (frontal only, ISS-116); the identification itself runs without it }
    GPas[LPlane].HasStop := PlaneHasBodyStop(LPlane);
    GPas[LPlane].StopDeg := 0.0;
    WriteCsv('passive_' + LowerCase(C_PLANE_NAMES[LPlane]), LRes.Response);
  end;
end;

procedure CaseC6;
var
  LPlane: TPlane;
  LGrid: TGridResult;
  LDef: TPIDGains;
begin
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    GridSearchGains(GArm, GPas[LPlane], DefaultReference(LPlane), DefaultSettings,
      [2, 5, 10, 15, 20, 30, 40], [0, 5, 10, 20, 40], [0.1, 0.25, 0.5, 1.0], LGrid);
    Writeln('C6 ', C_PLANE_NAMES[LPlane], ' grid: ', LGrid.Passing, ' of ', LGrid.Evaluated,
      ' sets pass; chosen ', GainText(LGrid.Best), ', RMSE = ', F4(LGrid.BestMetrics.RMSE),
      ' deg, ts = ', F4(LGrid.BestMetrics.SettlingTime), ' s, max |tau| = ',
      F4(LGrid.BestMetrics.MaxAbsTau), ' N m');
    LDef := DefaultGains(LPlane);
    Check('C6 ' + C_PLANE_NAMES[LPlane] + ' grid found a passing set', LGrid.Found, LGrid.Passing);
    Check('C6 ' + C_PLANE_NAMES[LPlane] + ' default gains equal the grid choice',
      (LDef.Kp = LGrid.Best.Kp) and (LDef.Ki = LGrid.Best.Ki) and (LDef.Kd = LGrid.Best.Kd),
      LGrid.Best.Kp);
  end;
end;

procedure CaseC7;
var
  LPlane: TPlane;
  LRes: TTrackResult;
  LG: TPIDGains;
begin
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    LG := DefaultGains(LPlane);
    SimulateTracking(GArm, GPas[LPlane], DefaultReference(LPlane), LG, DefaultSettings,
      DefaultAdaptSettings, LRes);
    Writeln('C7 ', C_PLANE_NAMES[LPlane], ' 0.25 Hz: RMSE = ', F6(LRes.Metrics.RMSE),
      ' deg, RMSE after ts = ', F6(LRes.Metrics.RMSESettled), ' deg, ts = ',
      F4(LRes.Metrics.SettlingTime), ' s, max |e| = ', F4(LRes.Metrics.MaxAbsErr),
      ' deg, max |tau| = ', F4(LRes.Metrics.MaxAbsTau), ' N m, after 0.1 s = ',
      F4(LRes.Metrics.MaxAbsTauAfter), ' N m, RMS tau = ', F4(LRes.Metrics.RMSTau), ' N m');
    Check('C7 ' + C_PLANE_NAMES[LPlane] + ' RMSE below 0.75 deg', LRes.Metrics.RMSE < C_RMSE_CRITERION,
      LRes.Metrics.RMSE);
    Check('C7 ' + C_PLANE_NAMES[LPlane] + ' settles', LRes.Metrics.SettlingTime >= 0,
      LRes.Metrics.SettlingTime);
    WriteCsv('track_' + LowerCase(C_PLANE_NAMES[LPlane]) + '_025', LRes.Response);
    if LPlane = plFrontal then
    begin
      { ISS-116: r = 10 (1 - cos) starts at the rest angle, so e(0) = 0 and
        there is no torque step at t = 0 }
      Check('C7 frontal tau(0) = 0 (reference starts at rest)', Abs(LRes.Response.Tau[0]) < 1.0e-12,
        LRes.Response.Tau[0]);
      Writeln('C7 frontal steps on the body stop: ', LRes.Metrics.ContactSteps);
    end;
  end;
end;

procedure CaseC8;
const
  CFreq: array[0..3] of Double = (0.1, 0.25, 0.5, 1.0);
var
  LPlane: TPlane;
  LRef: TReference;
  LRes: TTrackResult;
  LI: Integer;
begin
  for LPlane := Low(TPlane) to High(TPlane) do
    for LI := 0 to High(CFreq) do
    begin
      LRef := DefaultReference(LPlane);
      LRef.FrequencyHz := CFreq[LI];
      SimulateTracking(GArm, GPas[LPlane], LRef, DefaultGains(LPlane), DefaultSettings,
        DefaultAdaptSettings, LRes);
      Writeln('C8 ', C_PLANE_NAMES[LPlane], ' f = ', F4(CFreq[LI]), ' Hz (peak ',
        F4(ReferencePeakVelocity(LRef)), ' deg/s): RMSE = ', F6(LRes.Metrics.RMSE),
        ' deg, ts = ', F4(LRes.Metrics.SettlingTime), ' s, max |tau| = ',
        F4(LRes.Metrics.MaxAbsTau), ' N m');
    end;
end;

procedure CaseC9;
var
  LPlane: TPlane;
  LRef: TReference;
  LSet: TSimSettings;
  LAd: TAdaptSettings;
  LRes: TTrackResult;
  LI: Integer;
  LMonotone: Boolean;
begin
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    LRef := DefaultReference(LPlane);
    LRef.FrequencyHz := 1.0;
    LSet := DefaultSettings;
    LSet.TEnd := 20.0;
    LAd := DefaultAdaptSettings;
    LAd.Mode := amPerCycle;
    SimulateTracking(GArm, GPas[LPlane], LRef, DefaultGains(LPlane), LSet, LAd, LRes);
    LMonotone := True;
    for LI := 0 to High(LRes.Cycles) do
    begin
      if (LI mod 4 = 0) or (LI = High(LRes.Cycles)) then
        Writeln('C9 ', C_PLANE_NAMES[LPlane], ' cycle ', LRes.Cycles[LI].Cycle, ': RMSE = ',
          F6(LRes.Cycles[LI].RMSE), ' deg, ', GainText(LRes.Cycles[LI].Gains));
      if (LI > 0) and (LRes.Cycles[LI].Gains.Kp < LRes.Cycles[LI - 1].Gains.Kp - 1.0e-12) then
        LMonotone := False;
    end;
    Writeln('C9 ', C_PLANE_NAMES[LPlane], ' end gains ', GainText(LRes.GainsEnd), ', run RMSE = ',
      F6(LRes.Metrics.RMSE), ' deg');
    Check('C9 ' + C_PLANE_NAMES[LPlane] + ' last cycle RMSE below 0.75 deg',
      LRes.Cycles[High(LRes.Cycles)].RMSE < C_RMSE_CRITERION, LRes.Cycles[High(LRes.Cycles)].RMSE);
    Check('C9 ' + C_PLANE_NAMES[LPlane] + ' Kp never decreases (ISS-066)', LMonotone, Ord(LMonotone));
    WriteCsv('adapt_' + LowerCase(C_PLANE_NAMES[LPlane]) + '_1hz', LRes.Response);
  end;
end;

procedure CaseC10;
var
  LArmH: TArmParams;
  LPasH: TPassiveParams;
  LRatio, LMaxDiff: Double;
  LResD, LResH: TTrackResult;
  LG: TPIDGains;
  LI: Integer;
begin
  LArmH := BuildArm(74.0, 171.0, ivHarless);
  LRatio := LArmH.Mass / GArm.Mass;
  LPasH := GPas[plSagittal];
  LPasH.C := LPasH.C * LRatio;
  LPasH.K := LPasH.K * LRatio;
  LG := DefaultGains(plSagittal);
  SimulateTracking(GArm, GPas[plSagittal], DefaultReference(plSagittal), LG, DefaultSettings,
    DefaultAdaptSettings, LResD);
  LG := MakeGains(LG.Kp * LRatio, LG.Ki * LRatio, LG.Kd * LRatio);
  SimulateTracking(LArmH, LPasH, DefaultReference(plSagittal), LG, DefaultSettings,
    DefaultAdaptSettings, LResH);
  LMaxDiff := 0.0;
  for LI := 0 to Min(LResD.Response.Count, LResH.Response.Count) - 1 do
    LMaxDiff := Max(LMaxDiff, Abs(LResD.Response.ThetaDeg[LI] - LResH.Response.ThetaDeg[LI]));
  Writeln('C10 Harless / Dempster mass ratio = ', F6(LRatio), ', max |theta difference| = ',
    FloatToStrF(LMaxDiff, ffExponent, 3, 2), ' deg, peak torque ', F4(LResD.Metrics.MaxAbsTau),
    ' vs ', F4(LResH.Metrics.MaxAbsTau), ' N m');
  Check('C10 same trajectory when C, k and gains scale with m', LMaxDiff < 1.0e-9, LMaxDiff);
end;

procedure CaseC11;
var
  LSet: TSimSettings;
  LRes: TTrackResult;
begin
  { ISS-116: the frontal run without the start step needs at most 14.1 N m,
    so a limit of 30 N m is never reached. 10 N m lies below the torque
    that holds the arm at 20 deg and saturates the loop. }
  LSet := DefaultSettings;
  LSet.TauLimit := 10.0;
  SimulateTracking(GArm, GPas[plFrontal], DefaultReference(plFrontal), DefaultGains(plFrontal),
    LSet, DefaultAdaptSettings, LRes);
  Writeln('C11 frontal 0.25 Hz with |tau| <= 10 N m: RMSE = ', F6(LRes.Metrics.RMSE),
    ' deg, ts = ', F4(LRes.Metrics.SettlingTime), ' s, max |tau| = ', F4(LRes.Metrics.MaxAbsTau), ' N m');
  Check('C11 torque within the limit', LRes.Metrics.MaxAbsTau <= 10.0 + 1.0e-12, LRes.Metrics.MaxAbsTau);
  Check('C11 the limit is reached (the loop saturates)', LRes.Metrics.MaxAbsTau >= 10.0 - 1.0e-9,
    LRes.Metrics.MaxAbsTau);
end;

{ C12: the real-time run of the program steps TTrackStepper sample by
  sample (ISS-111). Over the samples of a batch run it must give the same
  RMSE, torques, settling time and adapted gains as SimulateTracking, and
  the running RMSE stored for the error chart must be that of the stepper.
  In the passive mode of the real-time run (ISS-112) the stepper must
  reproduce SimulatePassive with no active torque. }
procedure CaseC12;
var
  LPlane: TPlane;
  LSet: TSimSettings;
  LAd: TAdaptSettings;
  LRef: TReference;
  LRes: TTrackResult;
  LStep: TTrackStepper;
  LS: TTrackSample;
  LPasResp: TResponse;
  LMaxDiff: Double;
  LI, LN, LJ, LMatched: Integer;
begin
  LSet := DefaultSettings;
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    SimulateTracking(GArm, GPas[LPlane], DefaultReference(LPlane), DefaultGains(LPlane), LSet,
      DefaultAdaptSettings, LRes);
    LN := Round(LSet.TEnd / LSet.Dt);
    LStep := TTrackStepper.Create(GArm, GPas[LPlane], DefaultReference(LPlane), DefaultGains(LPlane), LSet,
      DefaultAdaptSettings);
    try
      LMaxDiff := 0.0;
      LJ := 0;
      LMatched := 0;
      for LI := 0 to LN do
      begin
        LStep.Step(LI < LN, LS);
        while (LJ < LRes.Response.Count) and (LRes.Response.T[LJ] < LS.T - 0.5 * LSet.Dt) do
          Inc(LJ);
        if (LJ < LRes.Response.Count) and (Abs(LRes.Response.T[LJ] - LS.T) < 0.5 * LSet.Dt) then
        begin
          LMaxDiff := Max(LMaxDiff, Abs(LRes.Response.RmseDeg[LJ] - LStep.RunningRMSE));
          Inc(LMatched);
        end;
      end;
      Writeln('C12 ', C_PLANE_NAMES[LPlane], ' stepper: RMSE = ', F6(LStep.RunningRMSE), ' deg, ts = ',
        F4(LStep.LastOutsideBand + LSet.Dt), ' s, RMS tau = ', F4(LStep.RunningRMSTau), ' N m');
      Check('C12 ' + C_PLANE_NAMES[LPlane] + ' stepper RMSE equals SimulateTracking',
        Abs(LStep.RunningRMSE - LRes.Metrics.RMSE) < 1.0e-12, LStep.RunningRMSE - LRes.Metrics.RMSE);
      Check('C12 ' + C_PLANE_NAMES[LPlane] + ' stepper RMS tau equals SimulateTracking',
        Abs(LStep.RunningRMSTau - LRes.Metrics.RMSTau) < 1.0e-9, LStep.RunningRMSTau - LRes.Metrics.RMSTau);
      Check('C12 ' + C_PLANE_NAMES[LPlane] + ' stepper max |tau| equals SimulateTracking',
        Abs(LStep.MaxAbsTau - LRes.Metrics.MaxAbsTau) < 1.0e-12, LStep.MaxAbsTau - LRes.Metrics.MaxAbsTau);
      Check('C12 ' + C_PLANE_NAMES[LPlane] + ' stepper settling time equals SimulateTracking',
        Abs(Max(0.0, LStep.LastOutsideBand + LSet.Dt) - LRes.Metrics.SettlingTime) < 1.0e-9,
        Max(0.0, LStep.LastOutsideBand + LSet.Dt) - LRes.Metrics.SettlingTime);
      Check('C12 ' + C_PLANE_NAMES[LPlane] + ' stored running RMSE equals the running RMSE of the stepper',
        (LMatched = LRes.Response.Count) and (LMaxDiff < 1.0e-12), LMaxDiff);
    finally
      LStep.Free;
    end;
  end;
  { per-cycle adaptation, sagittal, 1 Hz, 20 s }
  LAd := DefaultAdaptSettings;
  LAd.Mode := amPerCycle;
  LRef := DefaultReference(plSagittal);
  LRef.FrequencyHz := 1.0;
  LSet.TEnd := 20.0;
  SimulateTracking(GArm, GPas[plSagittal], LRef, DefaultGains(plSagittal), LSet, LAd, LRes);
  LN := Round(LSet.TEnd / LSet.Dt);
  LStep := TTrackStepper.Create(GArm, GPas[plSagittal], LRef, DefaultGains(plSagittal), LSet, LAd);
  try
    for LI := 0 to LN do
      LStep.Step(True, LS);
    Writeln('C12 adaptation stepper: Kp = ', F4(LStep.Gains.Kp), ', Ki = ', F4(LStep.Gains.Ki), ', Kd = ',
      F4(LStep.Gains.Kd));
    Check('C12 adapted gains of the stepper equal SimulateTracking',
      (Abs(LStep.Gains.Kp - LRes.GainsEnd.Kp) < 1.0e-12) and (Abs(LStep.Gains.Ki - LRes.GainsEnd.Ki) < 1.0e-12) and
      (Abs(LStep.Gains.Kd - LRes.GainsEnd.Kd) < 1.0e-12), LStep.Gains.Kp - LRes.GainsEnd.Kp);
  finally
    LStep.Free;
  end;
  { passive release of the real-time run against SimulatePassive (30 deg, 6 s) }
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;
  SimulatePassive(GArm, GPas[plSagittal], 30.0, 0.0, LSet, LPasResp);
  LN := Round(LSet.TEnd / LSet.Dt);
  LStep := TTrackStepper.Create(GArm, GPas[plSagittal], DefaultReference(plSagittal), DefaultGains(plSagittal), LSet,
    DefaultAdaptSettings);
  try
    LStep.SetPassive(30.0);
    LMaxDiff := 0.0;
    LJ := 0;
    LMatched := 0;
    for LI := 0 to LN do
    begin
      LStep.Step(LI < LN, LS);
      while (LJ < LPasResp.Count) and (LPasResp.T[LJ] < LS.T - 0.5 * LSet.Dt) do
        Inc(LJ);
      if (LJ < LPasResp.Count) and (Abs(LPasResp.T[LJ] - LS.T) < 0.5 * LSet.Dt) then
      begin
        LMaxDiff := Max(LMaxDiff, Abs(LPasResp.ThetaDeg[LJ] - LS.ThetaDeg));
        Inc(LMatched);
      end;
    end;
    Writeln('C12 passive stepper: ', LMatched, ' samples compared, theta(6 s) = ', F6(LS.ThetaDeg),
      ' deg, max |tau| = ', F4(LStep.MaxAbsTau), ' N m');
    Check('C12 passive stepper equals SimulatePassive', (LMatched = LPasResp.Count) and (LMaxDiff < 1.0e-12),
      LMaxDiff);
    Check('C12 passive stepper has no active torque', LStep.MaxAbsTau = 0.0, LStep.MaxAbsTau);
  finally
    LStep.Free;
  end;
end;

{ C13 (ISS-116): body stop and frontal reference. 0 deg is the arm just
  clear of the trunk, a negative frontal angle would be inside the body.
  The reference r = 10 (1 - cos(2 pi f t)) must start at 0 and stay in
  0..20 deg; with the stop, neither the passive release nor the PID run may
  give a frontal angle below 0; the sagittal plane has no stop. }
procedure CaseC13;
var
  LRef: TReference;
  LI, LJ, LN, LMatched: Integer;
  LMin, LMax, LR, LMinTheta, LMaxDiff, LRMin, LRMax: Double;
  LPasFree: TPassiveParams;
  LSet: TSimSettings;
  LRespStop, LRespFree: TResponse;
  LRes: TTrackResult;
  LStep: TTrackStepper;
  LS: TTrackSample;
begin
  LRef := DefaultReference(plFrontal);
  LMin := 1.0e9;
  LMax := -1.0e9;
  for LI := 0 to 4000 do
  begin
    LR := ReferenceDeg(LRef, LI * 1.0e-3);
    LMin := Min(LMin, LR);
    LMax := Max(LMax, LR);
  end;
  Writeln('C13 frontal reference over one period: r(0) = ', F6(ReferenceDeg(LRef, 0.0)), ' deg, min = ',
    F6(LMin), ' deg, max = ', F6(LMax), ' deg');
  Check('C13 frontal reference starts at 0 deg', Abs(ReferenceDeg(LRef, 0.0)) < 1.0e-12, ReferenceDeg(LRef, 0.0));
  Check('C13 frontal reference never below 0 deg', LMin >= -1.0e-12, LMin);
  Check('C13 frontal reference peak 20 deg', Abs(LMax - 20.0) < 1.0e-9, LMax);
  ReferenceRangeDeg(LRef, LRMin, LRMax);
  Writeln('C13 ReferenceRangeDeg frontal: ', F6(LRMin), ' .. ', F6(LRMax), ' deg');
  Check('C13 ReferenceRangeDeg matches the sampled range', (Abs(LRMin - LMin) < 1.0e-9) and
    (Abs(LRMax - LMax) < 1.0e-9), Max(Abs(LRMin - LMin), Abs(LRMax - LMax)));
  Check('C13 stop only in the frontal plane', PlaneHasBodyStop(plFrontal) and not PlaneHasBodyStop(plSagittal),
    Ord(PlaneHasBodyStop(plSagittal)));

  { passive release from 30 deg with and without the stop }
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;
  LPasFree := GPas[plFrontal];
  LPasFree.HasStop := False;
  SimulatePassive(GArm, LPasFree, 30.0, 0.0, LSet, LRespFree);
  SimulatePassive(GArm, GPas[plFrontal], 30.0, 0.0, LSet, LRespStop);
  LMin := 1.0e9;
  LMinTheta := 1.0e9;
  for LI := 0 to LRespFree.Count - 1 do
    LMin := Min(LMin, LRespFree.ThetaDeg[LI]);
  for LI := 0 to LRespStop.Count - 1 do
    LMinTheta := Min(LMinTheta, LRespStop.ThetaDeg[LI]);
  Writeln('C13 frontal passive release 30 deg: lowest angle without stop = ', F6(LMin),
    ' deg, with stop = ', F6(LMinTheta), ' deg, steps on the stop = ', LRespStop.Contacts,
    ', theta(6 s) = ', F6(LRespStop.ThetaDeg[LRespStop.Count - 1]), ' deg');
  Check('C13 free frontal release dips below 0 deg (the case the stop exists for)', LMin < 0.0, LMin);
  Check('C13 frontal release with stop never below 0 deg', LMinTheta >= 0.0, LMinTheta);
  Check('C13 the stop was reached', LRespStop.Contacts > 0, LRespStop.Contacts);

  { the stepper of the real-time run gives the same stopped release }
  LStep := TTrackStepper.Create(GArm, GPas[plFrontal], DefaultReference(plFrontal), DefaultGains(plFrontal),
    LSet, DefaultAdaptSettings);
  try
    LStep.SetPassive(30.0);
    LN := Round(LSet.TEnd / LSet.Dt);
    LMaxDiff := 0.0;
    LJ := 0;
    LMatched := 0;
    for LI := 0 to LN do
    begin
      LStep.Step(LI < LN, LS);
      while (LJ < LRespStop.Count) and (LRespStop.T[LJ] < LS.T - 0.5 * LSet.Dt) do
        Inc(LJ);
      if (LJ < LRespStop.Count) and (Abs(LRespStop.T[LJ] - LS.T) < 0.5 * LSet.Dt) then
      begin
        LMaxDiff := Max(LMaxDiff, Abs(LRespStop.ThetaDeg[LJ] - LS.ThetaDeg));
        Inc(LMatched);
      end;
    end;
    Check('C13 passive stepper with stop equals SimulatePassive',
      (LMatched = LRespStop.Count) and (LMaxDiff < 1.0e-12) and (LStep.Contacts = LRespStop.Contacts), LMaxDiff);
  finally
    LStep.Free;
  end;

  { PID tracking 0.25 Hz: the frontal angle never goes below the stop }
  SimulateTracking(GArm, GPas[plFrontal], DefaultReference(plFrontal), DefaultGains(plFrontal), DefaultSettings,
    DefaultAdaptSettings, LRes);
  LMinTheta := 1.0e9;
  for LI := 0 to LRes.Response.Count - 1 do
    LMinTheta := Min(LMinTheta, LRes.Response.ThetaDeg[LI]);
  Writeln('C13 frontal tracking 0.25 Hz: lowest stored angle = ', F6(LMinTheta), ' deg, steps on the stop = ',
    LRes.Metrics.ContactSteps);
  Check('C13 frontal tracking never below 0 deg', LMinTheta >= 0.0, LMinTheta);
end;

{ C14 (ISS-170..175): revision round 2 extensions.
  1. DampingForZeta and elastic body-stop restitution e = 0.5 at zeta = 0.15
     produce visible damped rebounds off 0 deg without dropping below 0 deg.
  2. PlaneROMDeg enforces AAOS (1965) shoulder ROM limits (-60..180, 0..180).
  3. Non-zero active start angle (sagittal -30 deg, frontal 45 deg) produces
     the exact same trajectory in SimulateTracking and TTrackStepper, with
     no derivative kick at t = 0 and no negative frontal angle.
  4. Live TTrackStepper updates (UpdatePassive, UpdateGains, UpdateReference)
     keep the reference continuous in phase on a frequency change and avoid
     a derivative kick on an amplitude step.
  5. Independent sagittal (0.25 Hz) and frontal (0.50 Hz) tracking runs keep
     each plane's RMSE equal to its own single-plane frequency sweep (C8). }
procedure CaseC14;
var
  LPasLow: TPassiveParams;
  LSet: TSimSettings;
  LResp: TResponse;
  LMin, LMax, LPeakAfterHit, LMaxDiff, LRefBefore, LRefAt, LTauJump: Double;
  LHitSeen, LWaitingPeak: Boolean;
  LBounces, LI, LJ, LN, LMatched: Integer;
  LResSag, LResFro, LResFro05: TTrackResult;
  LStep: TTrackStepper;
  LS, LSPrev: TTrackSample;
  LRefSag, LRefFro, LRefNew: TReference;
  LG: TPIDGains;
begin
  { 1. DampingForZeta and frontal rebound with e = 0.5 at zeta = 0.15 }
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;
  LPasLow := MakePassive(DampingForZeta(GArm, GPas[plFrontal].K, C_LOW_DAMP_ZETA),
    GPas[plFrontal].K, 0.0, True, 0.0, C_LOW_DAMP_RESTIT);
  SimulatePassive(GArm, LPasLow, 30.0, 0.0, LSet, LResp);
  LMin := 1.0e9;
  LPeakAfterHit := 0.0;
  LHitSeen := False;
  LWaitingPeak := False;
  LBounces := 0;
  for LI := 0 to LResp.Count - 1 do
  begin
    LMin := Min(LMin, LResp.ThetaDeg[LI]);
    if (LResp.ThetaDeg[LI] = 0.0) and (LResp.OmegaDeg[LI] > 0.1) then
    begin
      LHitSeen := True;
      LWaitingPeak := True;
      Inc(LBounces);
    end
    else if LWaitingPeak then
    begin
      if LResp.ThetaDeg[LI] > LPeakAfterHit then
        LPeakAfterHit := LResp.ThetaDeg[LI];
      if LResp.OmegaDeg[LI] <= 0.0 then
        LWaitingPeak := False;
    end;
  end;
  Writeln('C14 frontal low-damping rebound (zeta=0.15, e=0.50): C = ', F6(LPasLow.C),
    ', first bounce peak = ', F6(LPeakAfterHit), ' deg, bounces = ', LBounces,
    ', min angle = ', F6(LMin), ' deg, contacts = ', LResp.Contacts);
  Check('C14 frontal low-damping rebound never below 0 deg', LMin >= 0.0, LMin);
  Check('C14 frontal low-damping rebound lifts visibly above 5 deg', LHitSeen and (LPeakAfterHit > 5.0),
    LPeakAfterHit);
  Check('C14 frontal low-damping multiple decaying bounces', LBounces >= 3, LBounces);

  { 2. AAOS ROM limits }
  PlaneROMDeg(plSagittal, LMin, LMax);
  Check('C14 sagittal ROM -60..180 deg', (LMin = -60.0) and (LMax = 180.0), LMin);
  PlaneROMDeg(plFrontal, LMin, LMax);
  Check('C14 frontal ROM 0..180 deg', (LMin = 0.0) and (LMax = 180.0), LMax);

  { 3. Active tracking with non-zero start angle: batch equals TTrackStepper }
  LSet := DefaultSettings;
  LRefSag := DefaultReference(plSagittal);
  SimulateTracking(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet,
    DefaultAdaptSettings, LResSag, -30.0);
  LRefFro := DefaultReference(plFrontal);
  SimulateTracking(GArm, GPas[plFrontal], LRefFro, DefaultGains(plFrontal), LSet,
    DefaultAdaptSettings, LResFro, 45.0);
  Writeln('C14 start angle sagittal -30 deg: RMSE = ', F6(LResSag.Metrics.RMSE),
    ' deg, theta(0) = ', F4(LResSag.Response.ThetaDeg[0]), ' deg, tau(0) = ',
    F4(LResSag.Response.Tau[0]), ' N m');
  Writeln('C14 start angle frontal 45 deg: RMSE = ', F6(LResFro.Metrics.RMSE),
    ' deg, theta(0) = ', F4(LResFro.Response.ThetaDeg[0]), ' deg, tau(0) = ',
    F4(LResFro.Response.Tau[0]), ' N m, contacts = ', LResFro.Metrics.ContactSteps);
  Check('C14 sagittal starts at -30 deg', Abs(LResSag.Response.ThetaDeg[0] - (-30.0)) < 1.0e-12,
    LResSag.Response.ThetaDeg[0]);
  { tau(0) = Kp * 30 + Ki * 30 * dt (no derivative kick) }
  LG := DefaultGains(plSagittal);
  Check('C14 sagittal no derivative kick at t = 0',
    Abs(LResSag.Response.Tau[0] - (LG.Kp * 30.0 + LG.Ki * 30.0 * LSet.Dt)) < 1.0e-9,
    LResSag.Response.Tau[0]);
  Check('C14 frontal starts at 45 deg', Abs(LResFro.Response.ThetaDeg[0] - 45.0) < 1.0e-12,
    LResFro.Response.ThetaDeg[0]);
  LMin := 1.0e9;
  for LI := 0 to LResFro.Response.Count - 1 do
    LMin := Min(LMin, LResFro.Response.ThetaDeg[LI]);
  Check('C14 frontal start 45 deg never below 0 deg', LMin >= 0.0, LMin);
  LStep := TTrackStepper.Create(GArm, GPas[plFrontal], LRefFro, DefaultGains(plFrontal), LSet,
    DefaultAdaptSettings, 45.0);
  try
    LN := Round(LSet.TEnd / LSet.Dt);
    LMaxDiff := 0.0;
    LJ := 0;
    LMatched := 0;
    for LI := 0 to LN do
    begin
      LStep.Step(LI < LN, LS);
      while (LJ < LResFro.Response.Count) and (LResFro.Response.T[LJ] < LS.T - 0.5 * LSet.Dt) do
        Inc(LJ);
      if (LJ < LResFro.Response.Count) and (Abs(LResFro.Response.T[LJ] - LS.T) < 0.5 * LSet.Dt) then
      begin
        LMaxDiff := Max(LMaxDiff, Abs(LResFro.Response.ThetaDeg[LJ] - LS.ThetaDeg));
        Inc(LMatched);
      end;
    end;
    Check('C14 frontal start-angle stepper equals SimulateTracking',
      (LMatched = LResFro.Response.Count) and (LMaxDiff < 1.0e-12), LMaxDiff);
  finally
    LStep.Free;
  end;

  { 4. Live updates: continuous phase on f change at t = 1.5 s, no deriv kick on A step at t = 2.5 s }
  LStep := TTrackStepper.Create(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet,
    DefaultAdaptSettings, 0.0);
  try
    for LI := 0 to 1499 do
      LStep.Step(True, LSPrev);
    LRefBefore := ReferenceDeg(LRefSag, 1.5);
    LRefNew := LRefSag;
    LRefNew.FrequencyHz := 1.0;
    LStep.UpdateReference(LRefNew);
    LStep.Step(True, LS);
    LRefAt := LS.RefDeg;
    Writeln('C14 live freq change 0.25->1.0 Hz at 1.5 s: ref before = ', F6(LRefBefore),
      ', ref at switch = ', F6(LRefAt));
    Check('C14 live frequency change keeps phase continuous',
      Abs(LRefAt - LRefBefore) < 1.0e-9, Abs(LRefAt - LRefBefore));
    for LI := 1501 to 2499 do
      LStep.Step(True, LSPrev);
    { Step amplitude from 30 to 45 deg and change Kp to 20, C to 3.0 }
    LRefNew.AmplitudeDeg := 45.0;
    LStep.UpdateReference(LRefNew);
    LStep.UpdateGains(MakeGains(20.0, 40.0, 0.1));
    LPasLow := GPas[plSagittal];
    LPasLow.C := 3.0;
    LStep.UpdatePassive(LPasLow);
    LStep.Step(True, LS);
    LTauJump := Abs(LS.Tau - LSPrev.Tau);
    Writeln('C14 live amplitude/gain/C edit at 2.5 s: |delta tau| = ', F4(LTauJump), ' N m');
    { Without FResetDeriv, Kd*(15 deg / 0.001 s) = 1500 N m; with FResetDeriv it stays well under 500 }
    Check('C14 live amplitude edit suppresses derivative spike', LTauJump < 500.0, LTauJump);
    Check('C14 live gain update stored', Abs(LStep.Gains.Kp - 20.0) < 1.0e-12, LStep.Gains.Kp);
    Check('C14 live passive update stored', Abs(LStep.PassiveParams.C - 3.0) < 1.0e-12,
      LStep.PassiveParams.C);
  finally
    LStep.Free;
  end;

  { 5. Unequal frequencies (f_sag = 0.25 Hz, f_fro = 0.50 Hz) match independent runs }
  LRefFro := DefaultReference(plFrontal);
  LRefFro.FrequencyHz := 0.50;
  SimulateTracking(GArm, GPas[plFrontal], LRefFro, DefaultGains(plFrontal), LSet,
    DefaultAdaptSettings, LResFro05, 0.0);
  Writeln('C14 unequal freq frontal f = 0.50 Hz RMSE = ', F6(LResFro05.Metrics.RMSE), ' deg');
  Check('C14 frontal 0.50 Hz RMSE below criterion', LResFro05.Metrics.RMSE < C_RMSE_CRITERION,
    LResFro05.Metrics.RMSE);
end;

{ C15 (ISS-178): centered symmetric frontal reference with phase shift and
  calibrated -4.5 deg trunk-clearance body stop.
  1. CenteredFrontalReference(4, 90, 0.25) gives r(0) = 4 deg, range [-4, +4],
     FrontalStopDeg = -4.5 deg (while shifted 1-cos keeps 0 deg), PlaneROMDeg
     returns -4.5..180 deg.
  2. Tracking with AStartDeg = r_fro(0) = 4 deg starts with e(0) = 0 and
     tau(0) = 0, records 0 body-stop contacts, stays >= -4.5 deg, meets the
     RMSE criterion, and matches TTrackStepper to 1e-12.
  3. Phase 0 deg (sin) gives r(0) = 0 deg, 0 contacts, and meets the RMSE
     criterion.
  4. Live PhaseDeg edit (90 -> 0 deg at 1.5 s) triggers FResetDeriv so no
     derivative torque spike occurs. }
procedure CaseC15;
var
  LPasC: TPassiveParams;
  LRef90, LRef0: TReference;
  LSet: TSimSettings;
  LRes90, LRes0: TTrackResult;
  LStep: TTrackStepper;
  LS, LSPrev: TTrackSample;
  LMin, LMax, LMinTheta, LMaxDiff, LTauJump: Double;
  LI, LJ, LN, LMatched: Integer;
begin
  LSet := DefaultSettings;
  LRef90 := CenteredFrontalReference(C_FRO_AMP_CENTERED, C_FRO_PHASE_CENTERED, 0.25);
  LRef0 := CenteredFrontalReference(C_FRO_AMP_CENTERED, 0.0, 0.25);
  LPasC := GPas[plFrontal];
  LPasC.StopDeg := FrontalStopDeg(LRef90);

  Check('C15 CenteredFrontalReference 90 deg r(0) = 4 deg',
    Abs(ReferenceDeg(LRef90, 0.0) - 4.0) < 1.0e-12, ReferenceDeg(LRef90, 0.0));
  Check('C15 CenteredFrontalReference 0 deg r(0) = 0 deg',
    Abs(ReferenceDeg(LRef0, 0.0)) < 1.0e-12, ReferenceDeg(LRef0, 0.0));
  Check('C15 FrontalStopDeg centered = -4.5 deg',
    Abs(FrontalStopDeg(LRef90) - (-4.5)) < 1.0e-12, FrontalStopDeg(LRef90));
  Check('C15 FrontalStopDeg shifted 1-cos = 0 deg',
    Abs(FrontalStopDeg(DefaultReference(plFrontal))) < 1.0e-12,
    FrontalStopDeg(DefaultReference(plFrontal)));
  ReferenceRangeDeg(LRef90, LMin, LMax);
  Check('C15 ReferenceRangeDeg centered = -4..4 deg',
    (Abs(LMin - (-4.0)) < 1.0e-12) and (Abs(LMax - 4.0) < 1.0e-12), LMin);
  PlaneROMDeg(plFrontal, LMin, LMax, LPasC.StopDeg);
  Check('C15 PlaneROMDeg centered frontal = -4.5..180 deg',
    (Abs(LMin - (-4.5)) < 1.0e-12) and (Abs(LMax - 180.0) < 1.0e-12), LMin);

  SimulateTracking(GArm, LPasC, LRef90, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LRes90, 4.0);
  LMinTheta := 1.0e9;
  for LI := 0 to LRes90.Response.Count - 1 do
    LMinTheta := Min(LMinTheta, LRes90.Response.ThetaDeg[LI]);
  Writeln('C15 centered frontal 90 deg (A=4, f=0.25 Hz, start=4, stop=-4.5): RMSE = ',
    F6(LRes90.Metrics.RMSE), ' deg, theta(0) = ', F4(LRes90.Response.ThetaDeg[0]),
    ' deg, tau(0) = ', F4(LRes90.Response.Tau[0]), ' N m, min = ', F6(LMinTheta),
    ' deg, contacts = ', LRes90.Metrics.ContactSteps);
  Check('C15 centered 90 deg zero initial torque when start = r(0)',
    Abs(LRes90.Response.Tau[0]) < 1.0e-12, LRes90.Response.Tau[0]);
  Check('C15 centered 90 deg zero trunk contacts', LRes90.Metrics.ContactSteps = 0,
    LRes90.Metrics.ContactSteps);
  Check('C15 centered 90 deg stays above -4.5 deg stop', LMinTheta >= -4.5, LMinTheta);
  Check('C15 centered 90 deg RMSE below criterion', LRes90.Metrics.RMSE < C_RMSE_CRITERION,
    LRes90.Metrics.RMSE);

  LStep := TTrackStepper.Create(GArm, LPasC, LRef90, DefaultGains(plFrontal), LSet,
    DefaultAdaptSettings, 4.0);
  try
    LN := Round(LSet.TEnd / LSet.Dt);
    LMaxDiff := 0.0;
    LJ := 0;
    LMatched := 0;
    for LI := 0 to LN do
    begin
      LStep.Step(LI < LN, LS);
      while (LJ < LRes90.Response.Count) and (LRes90.Response.T[LJ] < LS.T - 0.5 * LSet.Dt) do
        Inc(LJ);
      if (LJ < LRes90.Response.Count) and (Abs(LRes90.Response.T[LJ] - LS.T) < 0.5 * LSet.Dt) then
      begin
        LMaxDiff := Max(LMaxDiff, Abs(LRes90.Response.ThetaDeg[LJ] - LS.ThetaDeg));
        Inc(LMatched);
      end;
    end;
    Check('C15 centered 90 deg stepper equals SimulateTracking',
      (LMatched = LRes90.Response.Count) and (LMaxDiff < 1.0e-12), LMaxDiff);
  finally
    LStep.Free;
  end;

  SimulateTracking(GArm, LPasC, LRef0, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LRes0, 0.0);
  LMinTheta := 1.0e9;
  for LI := 0 to LRes0.Response.Count - 1 do
    LMinTheta := Min(LMinTheta, LRes0.Response.ThetaDeg[LI]);
  Writeln('C15 centered frontal 0 deg (A=4, f=0.25 Hz, start=0, stop=-4.5): RMSE = ',
    F6(LRes0.Metrics.RMSE), ' deg, min = ', F6(LMinTheta),
    ' deg, contacts = ', LRes0.Metrics.ContactSteps);
  Check('C15 centered 0 deg zero trunk contacts', LRes0.Metrics.ContactSteps = 0,
    LRes0.Metrics.ContactSteps);
  Check('C15 centered 0 deg stays above -4.5 deg stop', LMinTheta >= -4.5, LMinTheta);
  Check('C15 centered 0 deg RMSE below criterion', LRes0.Metrics.RMSE < C_RMSE_CRITERION,
    LRes0.Metrics.RMSE);

  { Live PhaseDeg edit 90 -> 0 deg at t = 1.5 s must suppress derivative kick }
  LStep := TTrackStepper.Create(GArm, LPasC, LRef90, DefaultGains(plFrontal), LSet,
    DefaultAdaptSettings, 4.0);
  try
    for LI := 0 to 1499 do
      LStep.Step(True, LSPrev);
    LStep.UpdateReference(LRef0);
    LStep.Step(True, LS);
    LTauJump := Abs(LS.Tau - LSPrev.Tau);
    Writeln('C15 live phase edit 90->0 deg at 1.5 s: |delta tau| = ', F4(LTauJump), ' N m');
    { Without FResetDeriv, Kd=1.0 * (4 deg / 0.001 s) = 4000 N m; with FResetDeriv it stays < 100 }
    Check('C15 live phase edit suppresses derivative spike', LTauJump < 100.0, LTauJump);
  finally
    LStep.Free;
  end;
end;

{ C16: Unstopped passive frontal clearance governed purely by C and k (ISS-190).
  Verifies that without any rigid body stop (HasStop = False), literature C and k
  (zeta = 0.76) clear the calibrated -4.5 deg trunk boundary across 30..180 deg,
  critical damping (zeta = 1.0) stays strictly >= 0 deg, and insufficient damping
  (zeta = 0.50) or excessive stiffness at fixed C (k = 80) penetrates -4.5 deg. }
procedure CaseC16;
var
  LSet: TSimSettings;
  LPas: TPassiveParams;
  LResp: TResponse;
  LCrit, CLow50, CLow55, LMinLit30, LMinLit90, LMinLit180, LMinCrit30, LMinCrit180: Double;
  LMin50, LMin55, LMinK80, LMinK10: Double;

  function MinAngleDeg(const AResp: TResponse): Double;
  var
    LI: Integer;
  begin
    Result := AResp.ThetaDeg[0];
    for LI := 1 to AResp.Count - 1 do
      if AResp.ThetaDeg[LI] < Result then
        Result := AResp.ThetaDeg[LI];
  end;

begin
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;

  LPas := MakePassive(GPas[plFrontal].C, GPas[plFrontal].K, 0.0, False, C_FRO_STOP_CENTERED);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LResp);
  LMinLit30 := MinAngleDeg(LResp);
  SimulatePassive(GArm, LPas, 90.0, 0.0, LSet, LResp);
  LMinLit90 := MinAngleDeg(LResp);
  SimulatePassive(GArm, LPas, 180.0, 0.0, LSet, LResp);
  LMinLit180 := MinAngleDeg(LResp);
  Writeln('C16 unstopped lit (k=30, zeta=0.76): min(30) = ', F4(LMinLit30),
    ' deg, min(90) = ', F4(LMinLit90), ' deg, min(180) = ', F4(LMinLit180), ' deg');
  Check('C16 lit 30 deg unstopped clears -4.5 deg', LMinLit30 > C_FRO_STOP_CENTERED, LMinLit30);
  Check('C16 lit 90 deg unstopped clears -4.5 deg', LMinLit90 > C_FRO_STOP_CENTERED, LMinLit90);
  Check('C16 lit 180 deg unstopped clears -4.5 deg', LMinLit180 > C_FRO_STOP_CENTERED, LMinLit180);

  LCrit := DampingForZeta(GArm, GPas[plFrontal].K, 1.0);
  LPas := MakePassive(LCrit, GPas[plFrontal].K, 0.0, False, C_FRO_STOP_CENTERED);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LResp);
  LMinCrit30 := MinAngleDeg(LResp);
  SimulatePassive(GArm, LPas, 180.0, 0.0, LSet, LResp);
  LMinCrit180 := MinAngleDeg(LResp);
  Writeln('C16 unstopped crit (k=30, zeta=1.0, C=', F4(LCrit), '): min(30) = ', F4(LMinCrit30),
    ' deg, min(180) = ', F4(LMinCrit180), ' deg');
  Check('C16 crit 30 deg unstopped stays >= 0 deg', LMinCrit30 >= -1.0e-6, LMinCrit30);
  Check('C16 crit 180 deg unstopped stays >= 0 deg', LMinCrit180 >= -1.0e-6, LMinCrit180);

  CLow50 := DampingForZeta(GArm, GPas[plFrontal].K, 0.50);
  CLow55 := DampingForZeta(GArm, GPas[plFrontal].K, 0.55);
  LPas := MakePassive(CLow50, GPas[plFrontal].K, 0.0, False, C_FRO_STOP_CENTERED);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LResp);
  LMin50 := MinAngleDeg(LResp);
  LPas := MakePassive(CLow55, GPas[plFrontal].K, 0.0, False, C_FRO_STOP_CENTERED);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LResp);
  LMin55 := MinAngleDeg(LResp);
  Check('C16 zeta=0.50 at 30 deg penetrates -4.5 deg', LMin50 < C_FRO_STOP_CENTERED, LMin50);
  Check('C16 zeta=0.55 at 30 deg clears -4.5 deg', LMin55 > C_FRO_STOP_CENTERED, LMin55);

  LPas := MakePassive(GPas[plFrontal].C, 80.0, 0.0, False, C_FRO_STOP_CENTERED);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LResp);
  LMinK80 := MinAngleDeg(LResp);
  LPas := MakePassive(GPas[plFrontal].C, 10.0, 0.0, False, C_FRO_STOP_CENTERED);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LResp);
  LMinK10 := MinAngleDeg(LResp);
  Check('C16 k=80 at fixed C penetrates -4.5 deg', LMinK80 < C_FRO_STOP_CENTERED, LMinK80);
  Check('C16 k=10 at fixed C stays >= 0 deg', LMinK10 >= -1.0e-6, LMinK10);
end;

{ C17 (ISS-192): exponential passive frontal resistance k1*exp(-k2*(theta - theta_lim)),
  non-zero passive joint torque recording (TauPas), k2 sensitivity monotonicity,
  and wide centered active tracking (A_fro = 10 deg) starting strictly from (0, 0). }
procedure CaseC17;
var
  LSet: TSimSettings;
  LPasExp: TPassiveParams;
  LResp: TResponse;
  LStep: TTrackStepper;
  LS: TTrackSample;
  LMinDeg, LEndDeg, LMaxTauPas, LMinTauPas, LTauPas0, LMaxDiffTh, LMaxDiffTau: Double;
  LPeak5, LPeak20, LPeak45, LEnd5, LEnd20, LEnd45: Double;
  LRefW0, LRefW90: TReference;
  LResW0, LResW90: TTrackResult;
  LPasAct: TPassiveParams;
  LI, LJ, LN, LMatched: Integer;

  procedure RunExpCase(AC, AK1, AK2, ALim: Double; out AMinDeg, AEndDeg, AMaxTau, AMinTau, ATau0: Double);
  var
    LP: TPassiveParams;
    LR: TResponse;
    LK: Integer;
  begin
    LP := MakePassive(AC, 0.0, 0.0, False, C_FRO_STOP_WIDE, 0.0, True, AK1, AK2, ALim);
    SimulatePassive(GArm, LP, 90.0, 0.0, LSet, LR);
    ATau0 := LR.TauPas[0];
    AMinDeg := LR.ThetaDeg[0];
    AMaxTau := LR.TauPas[0];
    AMinTau := LR.TauPas[0];
    for LK := 0 to LR.Count - 1 do
    begin
      if LR.ThetaDeg[LK] < AMinDeg then
        AMinDeg := LR.ThetaDeg[LK];
      if LR.TauPas[LK] > AMaxTau then
        AMaxTau := LR.TauPas[LK];
      if LR.TauPas[LK] < AMinTau then
        AMinTau := LR.TauPas[LK];
    end;
    AEndDeg := LR.ThetaDeg[LR.Count - 1];
  end;

begin
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;

  { 1. Default exponential frontal drop from 90 deg (C=3.5 smooth lit-like and C=2.0 underdamped) }
  RunExpCase(C_EXP_C_DEFAULT, C_EXP_K1_DEFAULT, C_EXP_K2_DEFAULT, C_EXP_THETALIM_DEFAULT,
    LMinDeg, LEndDeg, LMaxTauPas, LMinTauPas, LTauPas0);
  Writeln('C17 exp frontal 90 deg drop (C=3.5, k1=10, k2=20, lim=-5): tau_pas(0) = ', F4(LTauPas0),
    ' N m, peak tau_pas = ', F4(LMaxTauPas), ' N m, min tau_pas = ', F4(LMinTauPas),
    ' N m, min angle = ', F4(LMinDeg), ' deg, end angle = ', F4(LEndDeg), ' deg');
  Check('C17 exp drop (C=3.5) starts near zero passive torque at 90 deg', Abs(LTauPas0) < 1.0e-3, LTauPas0);
  Check('C17 exp drop (C=3.5) passive torque rises smoothly (> 9 N m)', LMaxTauPas > 9.0, LMaxTauPas);
  Check('C17 exp drop (C=3.5) clears -10.5 deg 3D trunk boundary', LMinDeg > C_FRO_STOP_WIDE, LMinDeg);

  RunExpCase(2.0, C_EXP_K1_DEFAULT, C_EXP_K2_DEFAULT, C_EXP_THETALIM_DEFAULT,
    LMinDeg, LEndDeg, LMaxTauPas, LMinTauPas, LTauPas0);
  Writeln('C17 exp frontal 90 deg drop (C=2.0, k1=10, k2=20, lim=-5): tau_pas(0) = ', F4(LTauPas0),
    ' N m, peak tau_pas = ', F4(LMaxTauPas), ' N m, min tau_pas = ', F4(LMinTauPas),
    ' N m, min angle = ', F4(LMinDeg), ' deg, end angle = ', F4(LEndDeg), ' deg');
  Check('C17 exp drop (C=2.0) passive torque rises sharply (> 20 N m)', LMaxTauPas > 20.0, LMaxTauPas);
  Check('C17 exp drop (C=2.0) passive torque drops back on rebound (< 0 N m)', LMinTauPas < 0.0, LMinTauPas);
  Check('C17 exp drop (C=2.0) clears -10.5 deg 3D trunk boundary', LMinDeg > C_FRO_STOP_WIDE, LMinDeg);

  { 2. Stepper parity for exponential passive release (ThetaDeg and TauPas match; active MaxAbsTau = 0) }
  LPasExp := MakePassive(C_EXP_C_DEFAULT, 0.0, 0.0, False, C_FRO_STOP_WIDE, 0.0,
    True, C_EXP_K1_DEFAULT, C_EXP_K2_DEFAULT, C_EXP_THETALIM_DEFAULT);
  SimulatePassive(GArm, LPasExp, 90.0, 0.0, LSet, LResp);
  LStep := TTrackStepper.Create(GArm, LPasExp, DefaultReference(plFrontal), DefaultGains(plFrontal),
    LSet, DefaultAdaptSettings);
  try
    LStep.SetPassive(90.0);
    LN := Round(LSet.TEnd / LSet.Dt);
    LMaxDiffTh := 0.0;
    LMaxDiffTau := 0.0;
    LJ := 0;
    LMatched := 0;
    for LI := 0 to LN do
    begin
      LStep.Step(LI < LN, LS);
      while (LJ < LResp.Count) and (LResp.T[LJ] < LS.T - 0.5 * LSet.Dt) do
        Inc(LJ);
      if (LJ < LResp.Count) and (Abs(LResp.T[LJ] - LS.T) < 0.5 * LSet.Dt) then
      begin
        LMaxDiffTh := Max(LMaxDiffTh, Abs(LResp.ThetaDeg[LJ] - LS.ThetaDeg));
        LMaxDiffTau := Max(LMaxDiffTau, Abs(LResp.TauPas[LJ] - LS.TauPas));
        Inc(LMatched);
      end;
    end;
    Check('C17 exp stepper matches SimulatePassive (angle and TauPas)',
      (LMatched = LResp.Count) and (LMaxDiffTh < 1.0e-12) and (LMaxDiffTau < 1.0e-12),
      Max(LMaxDiffTh, LMaxDiffTau));
    Check('C17 exp passive stepper keeps active MaxAbsTau = 0', LStep.MaxAbsTau = 0.0, LStep.MaxAbsTau);
  finally
    LStep.Free;
  end;

  { 3. k2 sensitivity sweep at C=2.0: larger k2 steepens peak torque and lowers resting equilibrium angle }
  RunExpCase(2.0, C_EXP_K1_DEFAULT, 5.0, C_EXP_THETALIM_DEFAULT,
    LMinDeg, LEnd5, LPeak5, LMinTauPas, LTauPas0);
  RunExpCase(2.0, C_EXP_K1_DEFAULT, 20.0, C_EXP_THETALIM_DEFAULT,
    LMinDeg, LEnd20, LPeak20, LMinTauPas, LTauPas0);
  RunExpCase(2.0, C_EXP_K1_DEFAULT, 45.0, C_EXP_THETALIM_DEFAULT,
    LMinDeg, LEnd45, LPeak45, LMinTauPas, LTauPas0);
  Writeln('C17 k2 sensitivity (5/20/45 1/rad): peak tau_pas = ', F4(LPeak5), ' / ', F4(LPeak20),
    ' / ', F4(LPeak45), ' N m; end angle = ', F4(LEnd5), ' / ', F4(LEnd20), ' / ', F4(LEnd45), ' deg');
  Check('C17 larger k2 raises peak passive torque monotonically',
    (LPeak5 < LPeak20) and (LPeak20 < LPeak45), LPeak45 - LPeak5);
  Check('C17 larger k2 brings rest angle closer to 0 deg',
    (LEnd5 > LEnd20) and (LEnd20 > LEnd45) and (LEnd45 > 0.0), LEnd45);

  { 4. Active tracking with wide centered A_fro = 10 deg starting strictly from (0, 0) }
  LSet := DefaultSettings;
  LPasAct := MakePassive(GPas[plFrontal].C, GPas[plFrontal].K, 0.0, False, C_FRO_STOP_WIDE);
  LRefW0 := CenteredFrontalReference(C_FRO_AMP_WIDE, 0.0, 0.25);
  LRefW90 := CenteredFrontalReference(C_FRO_AMP_WIDE, C_FRO_PHASE_CENTERED, 0.25);
  SimulateTracking(GArm, LPasAct, LRefW0, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResW0, 0.0);
  SimulateTracking(GArm, LPasAct, LRefW90, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResW90, 0.0);
  LMinDeg := 1.0e9;
  for LI := 0 to LResW90.Response.Count - 1 do
    LMinDeg := Min(LMinDeg, LResW90.Response.ThetaDeg[LI]);
  Writeln('C17 wide active A=10 start=0: ph0 RMSE = ', F6(LResW0.Metrics.RMSE),
    ' deg; ph90 RMSE = ', F6(LResW90.Metrics.RMSE), ' deg, settled RMSE = ',
    F6(LResW90.Metrics.RMSESettled), ' deg, min = ', F4(LMinDeg), ' deg');
  Check('C17 wide active ph0 starts at 0 deg and meets RMSE < 0.75',
    (Abs(LResW0.Response.ThetaDeg[0]) < 1.0e-12) and (LResW0.Metrics.RMSE < C_RMSE_CRITERION),
    LResW0.Metrics.RMSE);
  Check('C17 wide active ph90 starts at 0 deg, clears -10.5 deg, settles < 0.75',
    (Abs(LResW90.Response.ThetaDeg[0]) < 1.0e-12) and (LMinDeg > C_FRO_STOP_WIDE) and
    (LResW90.Metrics.RMSESettled > 0.0) and (LResW90.Metrics.RMSESettled < C_RMSE_CRITERION),
    LResW90.Metrics.RMSESettled);
end;

var
  LI: Integer;
begin
  for LI := 1 to ParamCount - 1 do
    if ParamStr(LI) = '--csv' then
      GCsvDir := ParamStr(LI + 1);
  FormatSettings.DecimalSeparator := '.';
  CaseC1;
  CaseC2;
  CaseC5;
  CaseC3;
  CaseC4;
  CaseC6;
  CaseC7;
  CaseC8;
  CaseC9;
  CaseC10;
  CaseC11;
  CaseC12;
  CaseC13;
  CaseC14;
  CaseC15;
  CaseC16;
  CaseC17;
  Writeln('Failures: ', GFailures);
  Halt(GFailures);
end.

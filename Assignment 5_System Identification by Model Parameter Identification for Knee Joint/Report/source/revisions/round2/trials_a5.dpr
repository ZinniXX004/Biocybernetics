program trials_a5;

{
  trials_a5.dpr - Generates demo-ready synthetic .DAT files in Data/ and
  runs the full revision round 2 trial suite for the Assignment 5 report
  using KneeModel.pas directly (ISS-160 to ISS-164).

  Build (Free Pascal):
    fpc -O2 -Mdelphi -Fu../../../../Program trials_a5.dpr
  Run (from Assignment 5 root):
    trials_a5.exe "passsive2 (1).DAT" "Data" "Report/source/data"
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, KneeModel;

var
  GRngState: QWord = 20261207;

function NextUniform: Double;
begin
  { Deterministic 64-bit LCG (Knuth / MMIX constants) }
  GRngState := GRngState * QWord(6364136223846793005) + QWord(1442695040888963407);
  Result := ((GRngState shr 11) + 0.5) / 9007199254740992.0;
end;

function NextGauss: Double;
var
  LU1, LU2: Double;
begin
  LU1 := NextUniform;
  LU2 := NextUniform;
  if LU1 < 1.0e-15 then
    LU1 := 1.0e-15;
  Result := Sqrt(-2.0 * Ln(LU1)) * Cos(2.0 * Pi * LU2);
end;

function BuildSynthData(const AAnthro: TAnthro; const ATrue: TParams; ATheta0Rad, APeriod: Double;
  ACount: Integer; ASigmaDeg: Double; ASeed: QWord; const AName: string): TKneeData;
var
  LSim: TSimResult;
  LK: Integer;
begin
  GRngState := ASeed;
  LSim := Simulate(AAnthro, ATrue, ATheta0Rad, 0.0, APeriod, ACount, C_DEFAULT_SUBSTEPS, False, False, -5.0);
  if not LSim.Ok then
  begin
    Writeln('FATAL: synthetic simulation failed for ', AName, ': ', LSim.Msg);
    Halt(10);
  end;
  Result.FileName := AName;
  Result.Count := ACount;
  Result.Skipped := 0;
  Result.Period := APeriod;
  SetLength(Result.T, ACount);
  SetLength(Result.ThetaDeg, ACount);
  for LK := 0 to ACount - 1 do
  begin
    Result.T[LK] := LK * APeriod;
    if (LK = 0) or (ASigmaDeg <= 0.0) then
      Result.ThetaDeg[LK] := RadToDeg(LSim.Theta[LK])
    else
      Result.ThetaDeg[LK] := RadToDeg(LSim.Theta[LK]) + ASigmaDeg * NextGauss;
  end;
end;

procedure WriteSynthDatFile(const AFilePath: string; const AAnthro: TAnthro; const ATrue: TParams;
  ATheta0Rad, APeriod: Double; ASigmaDeg: Double; ASeed: QWord);
const
  CPlateau = 10; { indices 0..9 held at theta0; release at index 9 -> 256 samples }
var
  LSyn, LCheck: TKneeData;
  LTr: TTrialArray;
  LF: TextFile;
  LK: Integer;
  LMsg: string;
begin
  LSyn := BuildSynthData(AAnthro, ATrue, ATheta0Rad, APeriod, C_DEFAULT_SAMPLES, ASigmaDeg, ASeed, AFilePath);
  AssignFile(LF, AFilePath);
  Rewrite(LF);
  try
    Writeln(LF, '# Synthetic knee pendulum dataset (Biocybernetics Assignment 5, ISS-162)');
    Writeln(LF, '# BW = ', FmtG(AAnthro.BodyMass, 5), ' kg, BH = ', FmtG(100 * AAnthro.BodyHeight, 5),
      ' cm, T = ', FmtG(APeriod, 10), ' s, sigma = ', FmtF(ASigmaDeg, '0.00'), ' deg, seed = ', ASeed);
    Writeln(LF, '# True: c=', FmtG(ATrue[C_PAR_C], 6), ', k1=', FmtG(ATrue[C_PAR_K1], 6),
      ', k2=', FmtG(ATrue[C_PAR_K2], 6), ', k3=', FmtG(ATrue[C_PAR_K3], 6),
      ', k4=', FmtG(ATrue[C_PAR_K4], 6), ', phi1=', FmtG(RadToDeg(ATrue[C_PAR_PHI1]), 5),
      ' deg, phi2=', FmtG(RadToDeg(ATrue[C_PAR_PHI2]), 5), ' deg');
    Writeln(LF, '# Columns: time_s  theta_deg (horizontal = clinical, 0 = full ext., < 0 = hyperext.)');
    for LK := 0 to CPlateau - 2 do
      Writeln(LF, FmtF(LK * APeriod, '0.000000'), #9, FmtF(RadToDeg(ATheta0Rad), '0.000000'));
    for LK := 0 to C_DEFAULT_SAMPLES - 1 do
      Writeln(LF, FmtF((CPlateau - 1 + LK) * APeriod, '0.000000'), #9, FmtF(LSyn.ThetaDeg[LK], '0.000000'));
  finally
    CloseFile(LF);
  end;
  if not LoadKneeData(AFilePath, LCheck, LMsg) then
  begin
    Writeln('FATAL: reload failed for ', AFilePath, ': ', LMsg);
    Halt(11);
  end;
  LTr := DetectTrials(LCheck, C_DEFAULT_SAMPLES);
  Writeln('Wrote ', ExtractFileName(AFilePath), ': rows=', LCheck.Count, ', trials=', Length(LTr),
    ', rel=', LTr[0].Release, ', count=', LTr[0].Count, ', theta0=', FmtF(RadToDeg(LTr[0].Theta0), '0.0000'));
  if (Length(LTr) <> 1) or (LTr[0].Release <> CPlateau - 1) or (LTr[0].Count <> C_DEFAULT_SAMPLES) then
  begin
    Writeln('WARNING: DetectTrials mismatch on ', AFilePath);
    Halt(12);
  end;
end;

function SingleTrial0(ATheta0Rad: Double): TTrialArray;
begin
  SetLength(Result, 1);
  Result[0].Release := 0;
  Result[0].Count := C_DEFAULT_SAMPLES;
  Result[0].TRelease := 0.0;
  Result[0].Theta0 := ATheta0Rad;
end;

function RunIdent(const AData: TKneeData; const ATr: TTrialArray; const AA: TAnthro; const AP: TParams;
  const AMask: TParamMask; const ASet: TIdentSettings): TKneeIdentifier;
begin
  Result := TKneeIdentifier.Create(AData, ATr, AA, AP, AMask, C_DEFAULT_SUBSTEPS, ASet);
  while Result.Step do
    ;
end;

function BoolYN(AB: Boolean): string;
begin
  if AB then
    Result := 'Yes'
  else
    Result := 'No';
end;

function SampleStd(const AX: array of Double; AFrom, ATo: Integer): Double;
var
  LI, LN: Integer;
  LM, LS: Double;
begin
  LN := ATo - AFrom + 1;
  LM := 0.0;
  for LI := AFrom to ATo do
    LM := LM + AX[LI];
  LM := LM / LN;
  LS := 0.0;
  for LI := AFrom to ATo do
    LS := LS + Sqr(AX[LI] - LM);
  Result := Sqrt(LS / (LN - 1));
end;

function SegRmse(const AData: TKneeData; const ATr: TTrial; const ASim: TSimResult; AFrom, ATo: Integer): Double;
var
  LI, LN: Integer;
  LS: Double;
begin
  LS := 0.0;
  LN := ATo - AFrom + 1;
  for LI := AFrom to ATo do
    LS := LS + Sqr(AData.ThetaDeg[ATr.Release + LI] - RadToDeg(ASim.Theta[LI]));
  Result := Sqrt(LS / LN);
end;

var
  LDatPath, LDataDir, LOutDir, LMsg: string;
  LMeas: TKneeData;
  LTr, LOne, LSynTr: TTrialArray;
  LA, LA2: TAnthro;
  LPTrueId, LPTruePhys, LP0, LPP: TParams;
  LMask: TParamMask;
  LSet: TIdentSettings;
  LId, LId2: TKneeIdentifier;
  LF: TextFile;
  LSynId0, LSynPh0, LSynPh005, LSynPh020, LSynPh050: TKneeData;
  LI, LJ, LK, LMaxLen: Integer;
  LTgt, LMu, LSigma, LFloor, LEq, LDamp, LExt, LFlex, LNet0, LDeg, LTh, LGrav: Double;
  LSimFree, LSimStop5, LSimStop0, LSimK1Pos, LSimPhys: TSimResult;
  LHMeas, LHSynId0, LHSynPh0, LHSynPh005, LHSynPh020, LHSynPh050: TVector;
const
  CMus: array [0 .. 3] of Double = (0.1, 0.5, 1.0, 5.0);
  CSigmas: array [0 .. 9] of Double = (0.0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50, 1.00, 1.50);
  CBWs: array [0 .. 5] of Double = (50, 60, 74, 74, 85, 95);
  CBHs: array [0 .. 5] of Double = (160, 170, 170, 171, 180, 185);
  CSubLabels: array [0 .. 5] of string = ('Light (50/160)', 'Default (60/170)', 'Mass-scaled (74/170)',
    'Own subject (74/171)', 'Tall-heavy (85/180)', 'Heavy (95/185)');
  CSubNames: array [0 .. 9] of string = (
    'c only (1 par)',
    'c, k3, k4 (3 par; k1,k2 fixed)',
    '5 par default (k1 free)',
    '5 par constrained k1 >= 0',
    '4 par (c,k3,k4,k2; k1=0 fixed)',
    '6 par (+ phi1)',
    '6 par (+ phi2)',
    '7 par (all incl. phi1, phi2)',
    '5 par, release sample 69 (-1)',
    '5 par, release sample 71 (+1)'
  );
  procedure EmitTargetPair(const ACase, AScaling: string; AMu0: Double; const AD: TKneeData;
    const AT: TTrialArray; AScaled: Boolean);
  var
    LS: TIdentSettings;
    LRun: TKneeIdentifier;
    LHit05, LHit01: Boolean;
    LIt05, LAcc05, LRej05, LIt01, LAcc01, LRej01: Integer;
    LRm05, LRm01: Double;
    LP05, LP01: TParams;
  begin
    LS := DefaultIdentSettings;
    LS.Mu0 := AMu0;
    LS.Scaled := AScaled;
    LS.TargetRmseDeg := 0.0;
    LS.MaxIter := 5000;
    LHit05 := False; LHit01 := False;
    LIt05 := 0; LAcc05 := 0; LRej05 := 0; LRm05 := 0;
    LIt01 := 0; LAcc01 := 0; LRej01 := 0; LRm01 := 0;
    LRun := TKneeIdentifier.Create(AD, AT, LA, DefaultParams, DefaultMask, C_DEFAULT_SUBSTEPS, LS);
    try
      while LRun.Step do
      begin
        if (not LHit05) and (LRun.Eval.RmseDeg <= 0.5) then
        begin
          LHit05 := True; LIt05 := LRun.Iter; LAcc05 := LRun.Accepted; LRej05 := LRun.Rejected;
          LRm05 := LRun.Eval.RmseDeg; LP05 := LRun.Params;
        end;
        if (not LHit01) and (LRun.Eval.RmseDeg <= 0.1) then
        begin
          LHit01 := True; LIt01 := LRun.Iter; LAcc01 := LRun.Accepted; LRej01 := LRun.Rejected;
          LRm01 := LRun.Eval.RmseDeg; LP01 := LRun.Params;
          Break;
        end;
      end;
      if (not LHit05) and (LRun.Eval.RmseDeg <= 0.5) then
      begin
        LHit05 := True; LIt05 := LRun.Iter; LAcc05 := LRun.Accepted; LRej05 := LRun.Rejected;
        LRm05 := LRun.Eval.RmseDeg; LP05 := LRun.Params;
      end;
      if (not LHit01) and (LRun.Eval.RmseDeg <= 0.1) then
      begin
        LHit01 := True; LIt01 := LRun.Iter; LAcc01 := LRun.Accepted; LRej01 := LRun.Rejected;
        LRm01 := LRun.Eval.RmseDeg; LP01 := LRun.Params;
      end;
      if LHit05 then
        Writeln(LF, '0.5,', ACase, ',', AScaling, ',', FmtG(AMu0, 4), ',RMSE target reached,',
          LIt05, ',', LAcc05, ',', LRej05, ',', FmtF(LRm05, '0.0000'), ',Yes,',
          FmtF(LP05[C_PAR_C], '0.0000'), ',', FmtF(LP05[C_PAR_K1], '0.0000'), ',',
          FmtF(LP05[C_PAR_K2], '0.0000'), ',', FmtF(LP05[C_PAR_K3], '0.0000'), ',',
          FmtF(LP05[C_PAR_K4], '0.0000'))
      else
        Writeln(LF, '0.5,', ACase, ',', AScaling, ',', FmtG(AMu0, 4), ',', StatusText(LRun.Status), ',',
          LRun.Iter, ',', LRun.Accepted, ',', LRun.Rejected, ',', FmtF(LRun.Eval.RmseDeg, '0.0000'), ',No,',
          FmtF(LRun.Params[C_PAR_C], '0.0000'), ',', FmtF(LRun.Params[C_PAR_K1], '0.0000'), ',',
          FmtF(LRun.Params[C_PAR_K2], '0.0000'), ',', FmtF(LRun.Params[C_PAR_K3], '0.0000'), ',',
          FmtF(LRun.Params[C_PAR_K4], '0.0000'));
      if LHit01 then
        Writeln(LF, '0.1,', ACase, ',', AScaling, ',', FmtG(AMu0, 4), ',RMSE target reached,',
          LIt01, ',', LAcc01, ',', LRej01, ',', FmtF(LRm01, '0.0000'), ',Yes,',
          FmtF(LP01[C_PAR_C], '0.0000'), ',', FmtF(LP01[C_PAR_K1], '0.0000'), ',',
          FmtF(LP01[C_PAR_K2], '0.0000'), ',', FmtF(LP01[C_PAR_K3], '0.0000'), ',',
          FmtF(LP01[C_PAR_K4], '0.0000'))
      else
        Writeln(LF, '0.1,', ACase, ',', AScaling, ',', FmtG(AMu0, 4), ',', StatusText(LRun.Status), ',',
          LRun.Iter, ',', LRun.Accepted, ',', LRun.Rejected, ',', FmtF(LRun.Eval.RmseDeg, '0.0000'), ',No,',
          FmtF(LRun.Params[C_PAR_C], '0.0000'), ',', FmtF(LRun.Params[C_PAR_K1], '0.0000'), ',',
          FmtF(LRun.Params[C_PAR_K2], '0.0000'), ',', FmtF(LRun.Params[C_PAR_K3], '0.0000'), ',',
          FmtF(LRun.Params[C_PAR_K4], '0.0000'));
      Flush(LF);
    finally
      LRun.Free;
    end;
  end;

  function CountMask(const AM: TParamMask): Integer;
  var
    K: Integer;
  begin
    Result := 0;
    for K := 0 to C_NPAR - 1 do
      if AM[K] then
        Inc(Result);
  end;

begin
  if ParamCount < 3 then
  begin
    Writeln('Usage: trials_a5 <passsive2.DAT> <DataDir> <OutCsvDir>');
    Halt(1);
  end;
  LDatPath := ParamStr(1);
  LDataDir := IncludeTrailingPathDelimiter(ParamStr(2));
  LOutDir := IncludeTrailingPathDelimiter(ParamStr(3));
  ForceDirectories(LDataDir);
  ForceDirectories(LOutDir);

  if not LoadKneeData(LDatPath, LMeas, LMsg) then
  begin
    Writeln('Load failed: ', LMsg);
    Halt(2);
  end;
  LTr := DetectTrials(LMeas, C_DEFAULT_SAMPLES);
  LA := MakeAnthro(60, 170, 9.81);
  SetLength(LOne, 1);
  LOne[0] := LTr[0];

  { Baseline Trial 1 identified parameters }
  LId := RunIdent(LMeas, LOne, LA, DefaultParams, DefaultMask, DefaultIdentSettings);
  LPTrueId := LId.Params;
  LHMeas := LId.HistRmse;
  LId.Free;

  { Physiological known parameters (k1 > 0 opposes hyperextension) }
  LPTruePhys := DefaultParams;
  LPTruePhys[C_PAR_C] := 0.32;
  LPTruePhys[C_PAR_K1] := 1.50;
  LPTruePhys[C_PAR_K2] := 6.00;
  LPTruePhys[C_PAR_K3] := -2.25;
  LPTruePhys[C_PAR_K4] := 1.73;

  { 1. Generate 4 demo-ready synthetic .DAT files in Data/ }
  WriteSynthDatFile(LDataDir + 'synth_noise000.DAT', LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, 0.00, 1001);
  WriteSynthDatFile(LDataDir + 'synth_noise005.DAT', LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, 0.05, 1002);
  WriteSynthDatFile(LDataDir + 'synth_noise020.DAT', LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, 0.20, 1003);
  WriteSynthDatFile(LDataDir + 'synth_noise050.DAT', LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, 0.50, 1004);

  { Build in-memory synthetic datasets matching those seeds }
  LSynTr := SingleTrial0(LTr[0].Theta0);
  LSynId0 := BuildSynthData(LA, LPTrueId, LTr[0].Theta0, LMeas.Period, C_DEFAULT_SAMPLES, 0.00, 2001, 'syn_id_0');
  LSynPh0 := BuildSynthData(LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, C_DEFAULT_SAMPLES, 0.00, 1001, 'syn_ph_0');
  LSynPh005 := BuildSynthData(LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, C_DEFAULT_SAMPLES, 0.05, 1002, 'syn_ph_005');
  LSynPh020 := BuildSynthData(LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, C_DEFAULT_SAMPLES, 0.20, 1003, 'syn_ph_020');
  LSynPh050 := BuildSynthData(LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, C_DEFAULT_SAMPLES, 0.50, 1004, 'syn_ph_050');

  { 2. r2_target_rmse.csv (single pass extracts exact 0.5 and 0.1 deg crossings) }
  AssignFile(LF, LOutDir + 'r2_target_rmse.csv');
  Rewrite(LF);
  Writeln(LF, 'target_deg,case,scaling,mu0,status,iter,accepted,rejected,final_rmse_deg,reached,c,k1,k2,k3,k4');
  for LJ := 0 to High(CMus) do
  begin
    LMu := CMus[LJ];
    LOne[0] := LTr[0]; EmitTargetPair('Measured Trial 1', 'scaled', LMu, LMeas, LOne, True);
    LOne[0] := LTr[1]; EmitTargetPair('Measured Trial 2', 'scaled', LMu, LMeas, LOne, True);
    LOne[0] := LTr[2]; EmitTargetPair('Measured Trial 3', 'scaled', LMu, LMeas, LOne, True);
    if (LMu = 0.5) or (LMu = 1.0) then
      EmitTargetPair('Measured All 3', 'scaled', LMu, LMeas, LTr, True);
    EmitTargetPair('Synthetic ID (sigma=0)', 'scaled', LMu, LSynId0, LSynTr, True);
    EmitTargetPair('Synthetic Phys (sigma=0)', 'scaled', LMu, LSynPh0, LSynTr, True);
    EmitTargetPair('Synthetic Phys (sigma=0.05)', 'scaled', LMu, LSynPh005, LSynTr, True);
    EmitTargetPair('Synthetic Phys (sigma=0.20)', 'scaled', LMu, LSynPh020, LSynTr, True);
    EmitTargetPair('Synthetic Phys (sigma=0.50)', 'scaled', LMu, LSynPh050, LSynTr, True);
    Writeln('  done mu0 = ', FmtG(LMu, 4));
  end;
  LOne[0] := LTr[0]; EmitTargetPair('Measured Trial 1', 'plain', 0.1, LMeas, LOne, False);
  EmitTargetPair('Synthetic ID (sigma=0)', 'plain', 0.1, LSynId0, LSynTr, False);
  EmitTargetPair('Synthetic Phys (sigma=0)', 'plain', 0.1, LSynPh0, LSynTr, False);
  CloseFile(LF);
  Writeln('Wrote r2_target_rmse.csv');

  { 3. r2_noise_floor.csv (single pass per sigma) }
  AssignFile(LF, LOutDir + 'r2_noise_floor.csv');
  Rewrite(LF);
  Writeln(LF, 'sigma_deg,theo_floor_deg,iter_conv,final_rmse_deg,iter_05,reached_05,iter_01,reached_01,c,k1,k2,k3,k4,err_c_pct,err_k1_pct,err_k3_pct');
  for LI := 0 to High(CSigmas) do
  begin
    LSigma := CSigmas[LI];
    LSynPh0 := BuildSynthData(LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, C_DEFAULT_SAMPLES, LSigma, 3000 + LI, 'nf');
    LFloor := LSigma * Sqrt((C_DEFAULT_SAMPLES - 5.0) / C_DEFAULT_SAMPLES);
    LSet := DefaultIdentSettings;
    LSet.MaxIter := 5000;
    LId := TKneeIdentifier.Create(LSynPh0, LSynTr, LA, DefaultParams, DefaultMask, C_DEFAULT_SUBSTEPS, LSet);
    LJ := -1; LK := -1;
    while LId.Step do
    begin
      if (LJ < 0) and (LId.Eval.RmseDeg <= 0.5) then LJ := LId.Iter;
      if (LK < 0) and (LId.Eval.RmseDeg <= 0.1) then LK := LId.Iter;
    end;
    if (LJ < 0) and (LId.Eval.RmseDeg <= 0.5) then LJ := LId.Iter;
    if (LK < 0) and (LId.Eval.RmseDeg <= 0.1) then LK := LId.Iter;
    Writeln(LF, FmtF(LSigma, '0.00'), ',', FmtF(LFloor, '0.0000'), ',', LId.Iter, ',',
      FmtF(LId.Eval.RmseDeg, '0.0000'), ',',
      IfThen(LJ >= 0, LJ, LId.Iter), ',', BoolYN(LJ >= 0), ',',
      IfThen(LK >= 0, LK, LId.Iter), ',', BoolYN(LK >= 0), ',',
      FmtF(LId.Params[C_PAR_C], '0.0000'), ',', FmtF(LId.Params[C_PAR_K1], '0.0000'), ',',
      FmtF(LId.Params[C_PAR_K2], '0.0000'), ',', FmtF(LId.Params[C_PAR_K3], '0.0000'), ',',
      FmtF(LId.Params[C_PAR_K4], '0.0000'), ',',
      FmtF(100.0 * Abs(LId.Params[C_PAR_C] - LPTruePhys[C_PAR_C]) / Abs(LPTruePhys[C_PAR_C]), '0.00'), ',',
      FmtF(100.0 * Abs(LId.Params[C_PAR_K1] - LPTruePhys[C_PAR_K1]) / Abs(LPTruePhys[C_PAR_K1]), '0.00'), ',',
      FmtF(100.0 * Abs(LId.Params[C_PAR_K3] - LPTruePhys[C_PAR_K3]) / Abs(LPTruePhys[C_PAR_K3]), '0.00'));
    LId.Free;
  end;
  CloseFile(LF);
  Writeln('Wrote r2_noise_floor.csv');

  { Restore LSynPh0 noiseless for convergence trajectories }
  LSynPh0 := BuildSynthData(LA, LPTruePhys, LTr[0].Theta0, LMeas.Period, C_DEFAULT_SAMPLES, 0.00, 1001, 'syn_ph_0');

  { 4. r2_conv_synth.csv }
  LSet := DefaultIdentSettings;
  LSet.MaxIter := 500;
  LId := RunIdent(LSynId0, LSynTr, LA, DefaultParams, DefaultMask, LSet); LHSynId0 := LId.HistRmse; LId.Free;
  LId := RunIdent(LSynPh0, LSynTr, LA, DefaultParams, DefaultMask, LSet); LHSynPh0 := LId.HistRmse; LId.Free;
  LId := RunIdent(LSynPh005, LSynTr, LA, DefaultParams, DefaultMask, LSet); LHSynPh005 := LId.HistRmse; LId.Free;
  LId := RunIdent(LSynPh020, LSynTr, LA, DefaultParams, DefaultMask, LSet); LHSynPh020 := LId.HistRmse; LId.Free;
  LId := RunIdent(LSynPh050, LSynTr, LA, DefaultParams, DefaultMask, LSet); LHSynPh050 := LId.HistRmse; LId.Free;
  LMaxLen := Max(Length(LHMeas), Max(Length(LHSynId0), Max(Length(LHSynPh0),
    Max(Length(LHSynPh005), Max(Length(LHSynPh020), Length(LHSynPh050))))));
  AssignFile(LF, LOutDir + 'r2_conv_synth.csv');
  Rewrite(LF);
  Writeln(LF, 'iter,meas_t1,syn_id_0,syn_ph_0,syn_ph_005,syn_ph_020,syn_ph_050');
  for LI := 0 to LMaxLen - 1 do
  begin
    Write(LF, LI, ',');
    if LI < Length(LHMeas) then Write(LF, FmtF(LHMeas[LI], '0.0000')); Write(LF, ',');
    if LI < Length(LHSynId0) then Write(LF, FmtF(LHSynId0[LI], '0.0000')); Write(LF, ',');
    if LI < Length(LHSynPh0) then Write(LF, FmtF(LHSynPh0[LI], '0.0000')); Write(LF, ',');
    if LI < Length(LHSynPh005) then Write(LF, FmtF(LHSynPh005[LI], '0.0000')); Write(LF, ',');
    if LI < Length(LHSynPh020) then Write(LF, FmtF(LHSynPh020[LI], '0.0000')); Write(LF, ',');
    if LI < Length(LHSynPh050) then Write(LF, FmtF(LHSynPh050[LI], '0.0000'));
    Writeln(LF);
  end;
  CloseFile(LF);
  Writeln('Wrote r2_conv_synth.csv');

  { 5. r2_bwbh_grid.csv }
  LOne[0] := LTr[0];
  AssignFile(LF, LOutDir + 'r2_bwbh_grid.csv');
  Rewrite(LF);
  Writeln(LF, 'label,bw_kg,bh_cm,m_kg,L_m,lc_m,I_kgm2,mglc_nm,iter,rmse_deg,c,k1,k2,k3,k4,rest_deg');
  for LI := 0 to High(CBWs) do
  begin
    LA2 := MakeAnthro(CBWs[LI], CBHs[LI], 9.81);
    LId := RunIdent(LMeas, LOne, LA2, DefaultParams, DefaultMask, DefaultIdentSettings);
    if not StaticEquilibrium(LA2, LId.Params, LEq) then
      LEq := NaN;
    Writeln(LF, CSubLabels[LI], ',', FmtF(CBWs[LI], '0'), ',', FmtF(CBHs[LI], '0'), ',',
      FmtF(LA2.Mass, '0.000'), ',', FmtF(LA2.Length, '0.0000'), ',', FmtF(LA2.Lc, '0.0000'), ',',
      FmtF(LA2.Inertia, '0.0000'), ',', FmtF(LA2.GravTorque, '0.000'), ',',
      LId.Iter, ',', FmtF(LId.Eval.RmseDeg, '0.0000'), ',',
      FmtF(LId.Params[C_PAR_C], '0.0000'), ',', FmtF(LId.Params[C_PAR_K1], '0.0000'), ',',
      FmtF(LId.Params[C_PAR_K2], '0.0000'), ',', FmtF(LId.Params[C_PAR_K3], '0.0000'), ',',
      FmtF(LId.Params[C_PAR_K4], '0.0000'), ',', FmtF(RadToDeg(LEq), '0.00'));
    LId.Free;
  end;
  CloseFile(LF);
  Writeln('Wrote r2_bwbh_grid.csv');

  { 6. r2_param_subsets.csv }
  AssignFile(LF, LOutDir + 'r2_param_subsets.csv');
  Rewrite(LF);
  Writeln(LF, 'subset,active,status,iter,rmse_deg,max_err_deg,c,k1,k2,k3,k4,phi1_deg,phi2_deg,rest_deg,net_tau0_nm');
  for LI := 0 to High(CSubNames) do
  begin
    LP0 := DefaultParams;
    LMask := DefaultMask;
    LSet := DefaultIdentSettings;
    LOne[0] := LTr[0];
    case LI of
      0: begin
        for LJ := 0 to C_NPAR - 1 do LMask[LJ] := LJ = C_PAR_C;
      end;
      1: begin
        LMask[C_PAR_K1] := False; LMask[C_PAR_K2] := False;
      end;
      2: ;
      3: LSet.NonNegK1 := True;
      4: begin
        LP0[C_PAR_K1] := 0.0; LMask[C_PAR_K1] := False;
      end;
      5: LMask[C_PAR_PHI1] := True;
      6: LMask[C_PAR_PHI2] := True;
      7: begin
        LMask[C_PAR_PHI1] := True; LMask[C_PAR_PHI2] := True;
      end;
      8: begin
        LOne[0].Release := LTr[0].Release - 1;
        LOne[0].TRelease := LMeas.T[LOne[0].Release];
        LOne[0].Theta0 := DegToRad(LMeas.ThetaDeg[LOne[0].Release]);
      end;
      9: begin
        LOne[0].Release := LTr[0].Release + 1;
        LOne[0].TRelease := LMeas.T[LOne[0].Release];
        LOne[0].Theta0 := DegToRad(LMeas.ThetaDeg[LOne[0].Release]);
      end;
    end;
    LId := RunIdent(LMeas, LOne, LA, LP0, LMask, LSet);
    if not StaticEquilibrium(LA, LId.Params, LEq) then LEq := NaN;
    TorqueParts(0.0, 0.0, LId.Params, LDamp, LExt, LFlex);
    LNet0 := LA.GravTorque + LExt + LFlex;
    Writeln(LF, '"', CSubNames[LI], '",', CountMask(LMask), ',', StatusText(LId.Status), ',', LId.Iter, ',',
      FmtF(LId.Eval.RmseDeg, '0.0000'), ',', FmtF(LId.Eval.MaxAbsDeg, '0.000'), ',',
      FmtF(LId.Params[C_PAR_C], '0.0000'), ',', FmtF(LId.Params[C_PAR_K1], '0.0000'), ',',
      FmtF(LId.Params[C_PAR_K2], '0.0000'), ',', FmtF(LId.Params[C_PAR_K3], '0.0000'), ',',
      FmtF(LId.Params[C_PAR_K4], '0.0000'), ',',
      FmtF(RadToDeg(LId.Params[C_PAR_PHI1]), '0.00'), ',', FmtF(RadToDeg(LId.Params[C_PAR_PHI2]), '0.00'), ',',
      FmtF(RadToDeg(LEq), '0.00'), ',', FmtF(LNet0, '0.000'));
    if LI = 3 then
      LPP := LId.Params; { save k1 >= 0 identified params }
    LId.Free;
  end;
  CloseFile(LF);
  Writeln('Wrote r2_param_subsets.csv');

  { 7. r2_hyper_stop.csv (release at theta0 = 0 deg) }
  LSimFree := Simulate(LA, LPTrueId, 0.0, 0.0, LMeas.Period, 86, C_DEFAULT_SUBSTEPS, False, False, -5.0);
  LSimStop5 := Simulate(LA, LPTrueId, 0.0, 0.0, LMeas.Period, 86, C_DEFAULT_SUBSTEPS, False, True, -5.0);
  LSimStop0 := Simulate(LA, LPTrueId, 0.0, 0.0, LMeas.Period, 86, C_DEFAULT_SUBSTEPS, False, True, 0.0);
  LSimK1Pos := Simulate(LA, LPP, 0.0, 0.0, LMeas.Period, 86, C_DEFAULT_SUBSTEPS, False, True, -5.0);
  LSimPhys := Simulate(LA, LPTruePhys, 0.0, 0.0, LMeas.Period, 86, C_DEFAULT_SUBSTEPS, False, True, -5.0);
  AssignFile(LF, LOutDir + 'r2_hyper_stop.csv');
  Rewrite(LF);
  Writeln(LF, 't_s,free_k1neg_deg,stop_m5_deg,stop_0_deg,k1ge0_deg,phys_k1pos_deg');
  for LK := 0 to 85 do
  begin
    Write(LF, FmtF(LK * LMeas.Period, '0.0000'), ',');
    if LK < LSimFree.Done then Write(LF, FmtF(RadToDeg(LSimFree.Theta[LK]), '0.0000'));
    Writeln(LF, ',', FmtF(RadToDeg(LSimStop5.Theta[LK]), '0.0000'), ',',
      FmtF(RadToDeg(LSimStop0.Theta[LK]), '0.0000'), ',',
      FmtF(RadToDeg(LSimK1Pos.Theta[LK]), '0.0000'), ',',
      FmtF(RadToDeg(LSimPhys.Theta[LK]), '0.0000'));
  end;
  CloseFile(LF);
  Writeln('Wrote r2_hyper_stop.csv (free done=', LSimFree.Done, ', stop-5 contacts=', LSimStop5.Contacts,
    ', stop0 contacts=', LSimStop0.Contacts, ')');

  { 8. r2_torque_ext.csv ([-15, 130] deg) }
  AssignFile(LF, LOutDir + 'r2_torque_ext.csv');
  Rewrite(LF);
  Writeln(LF, 'theta_deg,theta_v_deg,grav_nm,sum_id_nm,ext_id_nm,flex_id_nm,sum_k1ge0_nm,sum_phys_nm');
  for LI := -30 to 260 do
  begin
    LDeg := 0.5 * LI;
    LTh := DegToRad(LDeg);
    LGrav := LA.GravTorque * Cos(LTh);
    TorqueParts(LTh, 0.0, LPTrueId, LDamp, LExt, LFlex);
    Write(LF, FmtF(LDeg, '0.0'), ',', FmtF(VerticalAngleDeg(LDeg), '0.0'), ',',
      FmtF(LGrav, '0.0000'), ',', FmtF(LGrav + LExt + LFlex, '0.0000'), ',',
      FmtF(LExt, '0.0000'), ',', FmtF(LFlex, '0.0000'), ',');
    TorqueParts(LTh, 0.0, LPP, LDamp, LExt, LFlex);
    Write(LF, FmtF(LGrav + LExt + LFlex, '0.0000'), ',');
    TorqueParts(LTh, 0.0, LPTruePhys, LDamp, LExt, LFlex);
    Writeln(LF, FmtF(LGrav + LExt + LFlex, '0.0000'));
  end;
  CloseFile(LF);
  Writeln('Wrote r2_torque_ext.csv');

  { 9. r2_tail_residuals.csv }
  AssignFile(LF, LOutDir + 'r2_tail_residuals.csv');
  Rewrite(LF);
  Writeln(LF, 'trial,rmse_all_deg,rmse_0_2s_deg,rmse_2_8s_deg,rmse_8_12s_deg,tail_2s_std_deg,pre_plateau_std_deg');
  for LI := 0 to 2 do
  begin
    LOne[0] := LTr[LI];
    LId := RunIdent(LMeas, LOne, LA, DefaultParams, DefaultMask, DefaultIdentSettings);
    Writeln(LF, LI + 1, ',',
      FmtF(SegRmse(LMeas, LTr[LI], LId.Eval.Sims[0], 0, 255), '0.0000'), ',',
      FmtF(SegRmse(LMeas, LTr[LI], LId.Eval.Sims[0], 0, 42), '0.0000'), ',',
      FmtF(SegRmse(LMeas, LTr[LI], LId.Eval.Sims[0], 43, 170), '0.0000'), ',',
      FmtF(SegRmse(LMeas, LTr[LI], LId.Eval.Sims[0], 171, 255), '0.0000'), ',',
      FmtF(SampleStd(LMeas.ThetaDeg, LTr[LI].Release + 213, LTr[LI].Release + 255), '0.0000'), ',',
      FmtF(SampleStd(LMeas.ThetaDeg, LTr[LI].Release - 10, LTr[LI].Release), '0.0000'));
    LId.Free;
  end;
  CloseFile(LF);
  Writeln('Wrote r2_tail_residuals.csv');
  Writeln('ALL ROUND 2 TRIALS COMPLETED.');
end.

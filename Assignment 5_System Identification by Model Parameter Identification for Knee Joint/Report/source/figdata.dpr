program figdata;

{
  figdata.dpr - writes the CSV files behind the report figures of
  Assignment 5 (Report/source/figs.py draws them). Uses the numerical units
  of the program, so every curve in the report is the program's own result.

  Build (Free Pascal, from this folder):
    fpc -Mdelphi -Fu../../Program figdata.dpr
  Run:
    ./figdata "../../passsive2 (1).DAT" data
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, KneeModel, LseDemo;

var
  GDir: string;

procedure Csv(const AName, AHeader: string; const ACols: array of TVector);
var
  LF: TextFile;
  LN, LI, LJ: Integer;
  LLine: string;
begin
  LN := 0;
  for LJ := 0 to High(ACols) do
    LN := Max(LN, Length(ACols[LJ]));
  AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + AName + '.csv');
  Rewrite(LF);
  Writeln(LF, AHeader);
  for LI := 0 to LN - 1 do
  begin
    LLine := '';
    for LJ := 0 to High(ACols) do
    begin
      if LJ > 0 then
        LLine := LLine + ',';
      if LI < Length(ACols[LJ]) then
        LLine := LLine + FmtG(ACols[LJ][LI], 10);
    end;
    Writeln(LF, LLine);
  end;
  CloseFile(LF);
end;

function Run(const AData: TKneeData; const ATr: TTrialArray; const AA: TAnthro; const AP: TParams;
  const ASet: TIdentSettings): TKneeIdentifier;
begin
  Result := TKneeIdentifier.Create(AData, ATr, AA, AP, DefaultMask, C_DEFAULT_SUBSTEPS, ASet);
  while Result.Step do
    ;
end;

var
  LData: TKneeData;
  LMsg: string;
  LTr, LOne: TTrialArray;
  LA: TAnthro;
  LId, LIdA, LIdP: TKneeIdentifier;
  LSet: TIdentSettings;
  LE0: TEvaluation;
  LN, LK, LI: Integer;
  LT, LD, LS, LM, LES, LEM, LOD, LOM, LTh, LG, LX, LF, LSum, LEq: TVector;
  LDamp, LExt, LFlex, LTheta: Double;
  LR1, LR2, LR3: TLseResult;
begin
  if ParamCount < 2 then
  begin
    Writeln('usage: figdata <data file> <output folder>');
    Halt(1);
  end;
  GDir := ParamStr(2);
  if not LoadKneeData(ParamStr(1), LData, LMsg) then
  begin
    Writeln(LMsg);
    Halt(2);
  end;
  LTr := DetectTrials(LData, C_DEFAULT_SAMPLES);
  SetLength(LOne, 1);
  LOne[0] := LTr[0];
  LA := MakeAnthro(60, 170, 9.81);

  { whole data file and the releases }
  SetLength(LT, LData.Count);
  SetLength(LD, LData.Count);
  for LI := 0 to LData.Count - 1 do
  begin
    LT[LI] := LData.T[LI];
    LD[LI] := LData.ThetaDeg[LI];
  end;
  SetLength(LX, Length(LTr));
  SetLength(LS, Length(LTr));
  for LI := 0 to High(LTr) do
  begin
    LX[LI] := LTr[LI].TRelease;
    LS[LI] := RadToDeg(LTr[LI].Theta0);
  end;
  Csv('data_all', 't_s,theta_deg', [LT, LD]);
  Csv('releases', 't_s,theta0_deg', [LX, LS]);

  { trial 1: start values, identified model, residuals, phase plane }
  LE0 := Evaluate(LData, LOne, LA, DefaultParams, C_DEFAULT_SUBSTEPS, False);
  LSet := DefaultIdentSettings;
  LId := Run(LData, LOne, LA, DefaultParams, LSet);
  LN := LOne[0].Count;
  SetLength(LT, LN);
  SetLength(LD, LN);
  SetLength(LS, LN);
  SetLength(LM, LN);
  SetLength(LES, LN);
  SetLength(LEM, LN);
  SetLength(LOD, LN);
  SetLength(LOM, LN);
  for LK := 0 to LN - 1 do
  begin
    LT[LK] := LData.T[LOne[0].Release + LK];
    LD[LK] := LData.ThetaDeg[LOne[0].Release + LK];
    LS[LK] := RadToDeg(LE0.Sims[0].Theta[LK]);
    LM[LK] := RadToDeg(LId.Eval.Sims[0].Theta[LK]);
    LES[LK] := LD[LK] - LS[LK];
    LEM[LK] := LD[LK] - LM[LK];
    LOM[LK] := RadToDeg(LId.Eval.Sims[0].Omega[LK]);
    if (LK > 0) and (LK < LN - 1) then
      LOD[LK] := (LData.ThetaDeg[LOne[0].Release + LK + 1] - LData.ThetaDeg[LOne[0].Release + LK - 1]) /
        (2 * LData.Period)
    else
      LOD[LK] := NaN;
  end;
  Csv('fit_trial1', 't_s,data_deg,start_deg,model_deg,e_start_deg,e_model_deg,omega_data_dps,omega_model_dps',
    [LT, LD, LS, LM, LES, LEM, LOD, LOM]);

  { torques against theta for the identified parameters }
  SetLength(LTh, 261);
  SetLength(LG, 261);
  SetLength(LX, 261);
  SetLength(LF, 261);
  SetLength(LSum, 261);
  for LI := 0 to 260 do
  begin
    LTh[LI] := 0.5 * LI;
    TorqueParts(DegToRad(LTh[LI]), 0, LId.Params, LDamp, LExt, LFlex);
    LG[LI] := LA.GravTorque * Cos(DegToRad(LTh[LI]));
    LX[LI] := LExt;
    LF[LI] := LFlex;
    LSum[LI] := LG[LI] + LExt + LFlex;
  end;
  SetLength(LEq, 1);
  if StaticEquilibrium(LA, LId.Params, LTheta) then
    LEq[0] := RadToDeg(LTheta)
  else
    LEq[0] := NaN;
  Csv('torque_static', 'theta_deg,gravity_nm,ext_nm,flex_nm,sum_nm', [LTh, LG, LX, LF, LSum]);
  Csv('rest_angle', 'theta_deg', [LEq]);

  { J per iteration: default (minimum B), mu0 = 5 (minimum A), plain gradient }
  LSet := DefaultIdentSettings;
  LSet.Mu0 := 5;
  LIdA := Run(LData, LOne, LA, DefaultParams, LSet);
  LSet := DefaultIdentSettings;
  LSet.Scaled := False;
  LSet.Mu0 := 0.1;
  LIdP := Run(LData, LOne, LA, DefaultParams, LSet);
  Csv('hist_default', 'J,rmse_deg,c,k1,k2,k3,k4', [LId.HistJ, LId.HistRmse, LId.HistParam(0), LId.HistParam(1),
    LId.HistParam(2), LId.HistParam(3), LId.HistParam(4)]);
  Csv('hist_mu5', 'J,rmse_deg,c,k1,k2,k3,k4', [LIdA.HistJ, LIdA.HistRmse, LIdA.HistParam(0), LIdA.HistParam(1),
    LIdA.HistParam(2), LIdA.HistParam(3), LIdA.HistParam(4)]);
  Csv('hist_plain', 'J,rmse_deg', [LIdP.HistJ, LIdP.HistRmse]);
  Writeln('default: ', StatusText(LId.Status), ' ', LId.Iter, ' iterations, RMSE ', FmtG(LId.Eval.RmseDeg, 6));
  Writeln('mu0 = 5: ', StatusText(LIdA.Status), ' ', LIdA.Iter, ' iterations, RMSE ', FmtG(LIdA.Eval.RmseDeg, 6));
  Writeln('plain:   ', StatusText(LIdP.Status), ' ', LIdP.Iter, ' iterations, RMSE ', FmtG(LIdP.Eval.RmseDeg, 6));

  { LSE example of the sheet }
  LR1 := RunLseDemo(1.68, 1, 0.01, 2.8, 43, 200, True);
  LR2 := RunLseDemo(1.68, 1, 0.01, 2.8, 43, 200, False);
  LR3 := RunLseDemo(1.68, 1, 0.01, 2.8 / (2 * Pi), 43, 200, False);
  Csv('lse', 'f_sheet,f_exact,f_exact_scaled,mu_sheet,e_sheet', [LR1.Freq, LR2.Freq, LR3.Freq, LR1.Mu, LR1.Error]);
  Writeln('LSE: ', FmtG(LR1.FinalFreq, 6), ' ', FmtG(LR2.FinalFreq, 6), ' ', FmtG(LR3.FinalFreq, 6));
  LId.Free;
  LIdA.Free;
  LIdP.Free;
end.

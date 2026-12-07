program figdata;

{
  Data of the report figures and tables (Biocybernetics Final Project).
  Uses the numerical unit of the program, ShoulderModel.pas, so every
  number of the report comes from the same code as the program.

    fpc -Mdelphi -Fu../../Program figdata.dpr
    ./figdata data
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, ShoulderModel;

var
  GDir: string;
  GArm: TArmParams;
  GPas: array[TPlane] of TPassiveParams;
  GOut: TextFile;

function F(AValue: Double): string;
begin
  Result := FormatFloat('0.000000', AValue);
end;

procedure OpenCsv(const AName, AHeader: string);
begin
  AssignFile(GOut, IncludeTrailingPathDelimiter(GDir) + AName + '.csv');
  Rewrite(GOut);
  Writeln(GOut, AHeader);
end;

procedure Resp(const AName: string; const AR: TResponse);
var
  LI: Integer;
  LF: TextFile;
begin
  AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + AName + '.csv');
  Rewrite(LF);
  Writeln(LF, 't_s,theta_deg,omega_deg_s,ref_deg,err_deg,tau_Nm');
  for LI := 0 to AR.Count - 1 do
    Writeln(LF, F(AR.T[LI]), ',', F(AR.ThetaDeg[LI]), ',', F(AR.OmegaDeg[LI]), ',', F(AR.RefDeg[LI]), ',',
      F(AR.ErrDeg[LI]), ',', F(AR.Tau[LI]));
  CloseFile(LF);
end;

procedure Passive;
var
  LPlane: TPlane;
  LSet: TSimSettings;
  LRes: TIdentResult;
  LR0: TResponse;
  LP0: TPassiveParams;
  LI: Integer;
begin
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;
  OpenCsv('ident', 'plane,iter,C,k,wn,zeta,wn_err,zeta_err');
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    IdentifyPassive(GArm, LiteratureTargets(LPlane, GArm), 0.5, 1.0, 30.0, 1.0e-3, 30, LSet, LRes);
    GPas[LPlane] := LRes.Passive;
    { the identification runs without the body stop; the runs below use it (ISS-116) }
    GPas[LPlane].HasStop := PlaneHasBodyStop(LPlane);
    GPas[LPlane].StopDeg := 0.0;
    for LI := 0 to High(LRes.Steps) do
      Writeln(GOut, Ord(LPlane), ',', LRes.Steps[LI].Iter, ',', F(LRes.Steps[LI].C), ',', F(LRes.Steps[LI].K), ',',
        F(LRes.Steps[LI].Wn), ',', F(LRes.Steps[LI].Zeta), ',', F(LRes.Steps[LI].WnErr), ',',
        F(LRes.Steps[LI].ZetaErr));
  end;
  CloseFile(GOut);
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    SimulatePassive(GArm, GPas[LPlane], 30.0, 0.0, LSet, LR0);
    Resp('passive_' + IntToStr(Ord(LPlane)), LR0);
    Writeln('passive ', C_PLANE_NAMES[LPlane], ': contacts ', LR0.Contacts);
  end;
  { frontal release without the body, for comparison }
  LP0 := GPas[plFrontal];
  LP0.HasStop := False;
  SimulatePassive(GArm, LP0, 30.0, 0.0, LSet, LR0);
  Resp('passive_1_free', LR0);
  LP0 := MakePassive(0.5, 1.0, 0.0, False, 0.0);
  SimulatePassive(GArm, LP0, 30.0, 0.0, LSet, LR0);
  Resp('passive_start', LR0);
end;

procedure Tracking;
const
  CFreq: array[0..3] of Double = (0.1, 0.25, 0.5, 1.0);
var
  LPlane: TPlane;
  LRes: TTrackResult;
  LRef: TReference;
  LI: Integer;
begin
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    SimulateTracking(GArm, GPas[LPlane], DefaultReference(LPlane), DefaultGains(LPlane), DefaultSettings,
      DefaultAdaptSettings, LRes);
    Resp('track_' + IntToStr(Ord(LPlane)), LRes.Response);
    Writeln('track ', C_PLANE_NAMES[LPlane], ': RMSE ', F(LRes.Metrics.RMSE), ', after ts ', F(LRes.Metrics.RMSESettled),
      ', ts ', F(LRes.Metrics.SettlingTime), ', max e ', F(LRes.Metrics.MaxAbsErr), ', max tau ',
      F(LRes.Metrics.MaxAbsTau), ', after 0.1 s ', F(LRes.Metrics.MaxAbsTauAfter), ', RMS tau ', F(LRes.Metrics.RMSTau),
      ', contacts ', LRes.Metrics.ContactSteps);
  end;
  OpenCsv('sweep', 'plane,f_hz,peak_deg_s,rmse_deg,rmse_settled,ts_s,max_tau,max_tau_after');
  for LPlane := Low(TPlane) to High(TPlane) do
    for LI := 0 to High(CFreq) do
    begin
      LRef := DefaultReference(LPlane);
      LRef.FrequencyHz := CFreq[LI];
      SimulateTracking(GArm, GPas[LPlane], LRef, DefaultGains(LPlane), DefaultSettings, DefaultAdaptSettings, LRes);
      Writeln(GOut, Ord(LPlane), ',', F(CFreq[LI]), ',', F(ReferencePeakVelocity(LRef)), ',', F(LRes.Metrics.RMSE), ',',
        F(LRes.Metrics.RMSESettled), ',', F(LRes.Metrics.SettlingTime), ',', F(LRes.Metrics.MaxAbsTau), ',',
        F(LRes.Metrics.MaxAbsTauAfter));
      if CFreq[LI] = 1.0 then
        Resp('track1hz_' + IntToStr(Ord(LPlane)), LRes.Response);
    end;
  CloseFile(GOut);
end;

procedure Adapt;
var
  LPlane: TPlane;
  LRef: TReference;
  LSet: TSimSettings;
  LAd: TAdaptSettings;
  LRes: TTrackResult;
  LI: Integer;
begin
  OpenCsv('adapt_cycles', 'plane,mode,cycle,rmse,kp,ki,kd');
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    LRef := DefaultReference(LPlane);
    LRef.FrequencyHz := 1.0;
    LSet := DefaultSettings;
    LSet.TEnd := 20.0;
    LAd := DefaultAdaptSettings;
    LAd.Mode := amPerCycle;
    SimulateTracking(GArm, GPas[LPlane], LRef, DefaultGains(LPlane), LSet, LAd, LRes);
    for LI := 0 to High(LRes.Cycles) do
      Writeln(GOut, Ord(LPlane), ',1,', LRes.Cycles[LI].Cycle, ',', F(LRes.Cycles[LI].RMSE), ',',
        F(LRes.Cycles[LI].Gains.Kp), ',', F(LRes.Cycles[LI].Gains.Ki), ',', F(LRes.Cycles[LI].Gains.Kd));
    Writeln('adapt ', C_PLANE_NAMES[LPlane], ' per cycle: end Kp ', F(LRes.GainsEnd.Kp), ' Ki ', F(LRes.GainsEnd.Ki),
      ' Kd ', F(LRes.GainsEnd.Kd), ' run RMSE ', F(LRes.Metrics.RMSE));
    Resp('adapt_' + IntToStr(Ord(LPlane)), LRes.Response);
    LAd.Mode := amPerSample;
    SimulateTracking(GArm, GPas[LPlane], LRef, DefaultGains(LPlane), LSet, LAd, LRes);
    for LI := 0 to High(LRes.Cycles) do
      Writeln(GOut, Ord(LPlane), ',2,', LRes.Cycles[LI].Cycle, ',', F(LRes.Cycles[LI].RMSE), ',',
        F(LRes.Cycles[LI].Gains.Kp), ',', F(LRes.Cycles[LI].Gains.Ki), ',', F(LRes.Cycles[LI].Gains.Kd));
    Writeln('adapt ', C_PLANE_NAMES[LPlane], ' per sample: end Kp ', F(LRes.GainsEnd.Kp), ' Ki ', F(LRes.GainsEnd.Ki),
      ' Kd ', F(LRes.GainsEnd.Kd), ' run RMSE ', F(LRes.Metrics.RMSE), ' last cycle ',
      F(LRes.Cycles[High(LRes.Cycles)].RMSE));
  end;
  CloseFile(GOut);
end;

{ Parameter variations of Section 2.3 (printed, not plotted). }
procedure Variations;
var
  LSet: TSimSettings;
  LRes: TTrackResult;
  LRef: TReference;
  LArm: TArmParams;
  LInv: TInvestigator;
  LDt: Double;
  LAd: TAdaptSettings;
begin
  for LDt in [0.002, 0.001, 0.0005] do
  begin
    LSet := DefaultSettings;
    LSet.Dt := LDt;
    SimulateTracking(GArm, GPas[plSagittal], DefaultReference(plSagittal), DefaultGains(plSagittal), LSet,
      DefaultAdaptSettings, LRes);
    Write('var dt ', F(LDt), ' sag RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime));
    SimulateTracking(GArm, GPas[plFrontal], DefaultReference(plFrontal), DefaultGains(plFrontal), LSet,
      DefaultAdaptSettings, LRes);
    Writeln(' fro RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime), ' max tau ',
      F(LRes.Metrics.MaxAbsTau));
  end;
  { other tables with the C, k and gains of the Dempster arm (not scaled) }
  for LInv := Low(TInvestigator) to High(TInvestigator) do
  begin
    LArm := BuildArm(74.0, 171.0, LInv);
    SimulateTracking(LArm, GPas[plSagittal], DefaultReference(plSagittal), DefaultGains(plSagittal), DefaultSettings,
      DefaultAdaptSettings, LRes);
    Write('var table ', C_INVESTIGATOR_NAMES[LInv], ' m ', F(LArm.Mass), ' sag RMSE ', F(LRes.Metrics.RMSE), ' ts ',
      F(LRes.Metrics.SettlingTime), ' maxtau ', F(LRes.Metrics.MaxAbsTau));
    SimulateTracking(LArm, GPas[plFrontal], DefaultReference(plFrontal), DefaultGains(plFrontal), DefaultSettings,
      DefaultAdaptSettings, LRes);
    Writeln(' fro RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime));
  end;
  { torque limits }
  for LDt in [100.0, 30.0, 20.0] do
  begin
    LSet := DefaultSettings;
    LSet.TauLimit := LDt;
    SimulateTracking(GArm, GPas[plFrontal], DefaultReference(plFrontal), DefaultGains(plFrontal), LSet,
      DefaultAdaptSettings, LRes);
    Write('var taulim ', F(LDt), ' fro RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime), ' maxtau ',
      F(LRes.Metrics.MaxAbsTau));
    SimulateTracking(GArm, GPas[plSagittal], DefaultReference(plSagittal), DefaultGains(plSagittal), LSet,
      DefaultAdaptSettings, LRes);
    Writeln(' sag RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime));
  end;
  { larger amplitude }
  LRef := DefaultReference(plSagittal);
  LRef.AmplitudeDeg := 60.0;
  SimulateTracking(GArm, GPas[plSagittal], LRef, DefaultGains(plSagittal), DefaultSettings, DefaultAdaptSettings, LRes);
  Writeln('var amp60 sag RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime), ' maxtau ',
    F(LRes.Metrics.MaxAbsTau));
  { adaptation at 0.5 Hz, sagittal }
  LRef := DefaultReference(plSagittal);
  LRef.FrequencyHz := 0.5;
  LSet := DefaultSettings;
  LSet.TEnd := 20.0;
  LAd := DefaultAdaptSettings;
  LAd.Mode := amPerCycle;
  SimulateTracking(GArm, GPas[plSagittal], LRef, DefaultGains(plSagittal), LSet, LAd, LRes);
  Writeln('var adapt05 sag first ', F(LRes.Cycles[0].RMSE), ' last ', F(LRes.Cycles[High(LRes.Cycles)].RMSE), ' Kp ',
    F(LRes.GainsEnd.Kp));
  { adaptation with the freeze below 0.5 deg }
  LRef.FrequencyHz := 1.0;
  LAd.StopRMSE := 0.5;
  SimulateTracking(GArm, GPas[plSagittal], LRef, DefaultGains(plSagittal), LSet, LAd, LRes);
  Writeln('var adaptfreeze sag last ', F(LRes.Cycles[High(LRes.Cycles)].RMSE), ' Kp ', F(LRes.GainsEnd.Kp));
end;

{ Revision 2 (ISS-116): frontal cases with the new reference and the body
  stop, and Table 2.9 (BW and BH of my own cases, C and k of the 74 kg arm,
  default gains, Sag-Front batch run of 8 s). }
procedure Revision2;
const
  CBW: array[0..2] of Double = (60.0, 80.0, 85.0);
  CBH: array[0..2] of Double = (170.0, 168.0, 180.0);
var
  LSet: TSimSettings;
  LRes: TTrackResult;
  LRef: TReference;
  LArm: TArmParams;
  LAd: TAdaptSettings;
  LPlane: TPlane;
  LI: Integer;
  LZeta: Double;
begin
  for LI := 0 to 2 do
  begin
    LArm := BuildArm(CBW[LI], CBH[LI], ivDempster);
    Write('case ', LI + 1, ' BW ', F(CBW[LI]), ' BH ', F(CBH[LI]), ' m ', F(LArm.Mass), ' Io ', F(LArm.Io));
    for LPlane := Low(TPlane) to High(TPlane) do
    begin
      SimulateTracking(LArm, GPas[LPlane], DefaultReference(LPlane), DefaultGains(LPlane), DefaultSettings,
        DefaultAdaptSettings, LRes);
      LZeta := GPas[LPlane].C / (2.0 * Sqrt((GPas[LPlane].K + LArm.GravMoment) * LArm.Io));
      Write(' | ', C_PLANE_NAMES[LPlane], ' RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime),
        ' maxtau ', F(LRes.Metrics.MaxAbsTau), ' zeta ', F(LZeta), ' contacts ', LRes.Metrics.ContactSteps);
    end;
    Writeln;
  end;
  { frontal amplitude 30 deg: target 0 to 60 deg }
  LRef := DefaultReference(plFrontal);
  LRef.AmplitudeDeg := 30.0;
  SimulateTracking(GArm, GPas[plFrontal], LRef, DefaultGains(plFrontal), DefaultSettings, DefaultAdaptSettings, LRes);
  Writeln('var ampfro30 RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime), ' maxtau ',
    F(LRes.Metrics.MaxAbsTau), ' contacts ', LRes.Metrics.ContactSteps);
  { frontal adaptation at 0.5 Hz and with the freeze }
  LRef := DefaultReference(plFrontal);
  LRef.FrequencyHz := 0.5;
  LSet := DefaultSettings;
  LSet.TEnd := 20.0;
  LAd := DefaultAdaptSettings;
  LAd.Mode := amPerCycle;
  SimulateTracking(GArm, GPas[plFrontal], LRef, DefaultGains(plFrontal), LSet, LAd, LRes);
  Writeln('var adapt05 fro first ', F(LRes.Cycles[0].RMSE), ' last ', F(LRes.Cycles[High(LRes.Cycles)].RMSE), ' Kp ',
    F(LRes.GainsEnd.Kp));
  LRef.FrequencyHz := 1.0;
  LAd.StopRMSE := 0.5;
  SimulateTracking(GArm, GPas[plFrontal], LRef, DefaultGains(plFrontal), LSet, LAd, LRes);
  Writeln('var adaptfreeze fro last ', F(LRes.Cycles[High(LRes.Cycles)].RMSE), ' Kp ', F(LRes.GainsEnd.Kp));
  { frontal tracking with Ki = 0 touches the body }
  SimulateTracking(GArm, GPas[plFrontal], DefaultReference(plFrontal), MakeGains(15.0, 0.0, 1.0), DefaultSettings,
    DefaultAdaptSettings, LRes);
  Writeln('var froKi0 RMSE ', F(LRes.Metrics.RMSE), ' ts ', F(LRes.Metrics.SettlingTime), ' contacts ',
    LRes.Metrics.ContactSteps);
end;

begin
  FormatSettings.DecimalSeparator := '.';
  GDir := 'data';
  if ParamCount > 0 then
    GDir := ParamStr(1);
  ForceDirectories(GDir);
  GArm := BuildArm(74.0, 171.0, ivDempster);
  Passive;
  Tracking;
  Adapt;
  Variations;
  Revision2;
end.

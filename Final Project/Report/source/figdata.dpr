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

{ Revision 3 (round 2, ISS-170 to ISS-175): numerical trials and CSV data
  for the new figures and tables in Section 2.3. }
procedure Revision3;
const
  CZetas: array[0..5] of Double = (0.10, 0.15, 0.20, 0.40, 0.76, 1.20);
  CEs: array[0..5] of Double = (0.0, 0.2, 0.4, 0.5, 0.6, 0.8);
  CStartSag: array[0..4] of Double = (-60.0, -30.0, 0.0, 45.0, 90.0);
  CStartFro: array[0..3] of Double = (0.0, 20.0, 45.0, 90.0);
  CRomSag: array[0..7] of Double = (-60.0, -30.0, 30.0, 60.0, 90.0, 120.0, 150.0, 180.0);
  CRomFro: array[0..4] of Double = (30.0, 90.0, 120.0, 150.0, 180.0);
  CFroFreqs: array[0..4] of Double = (0.10, 0.25, 0.50, 0.75, 1.00);
var
  LSet: TSimSettings;
  LPas: TPassiveParams;
  LR: TResponse;
  LRes, LResSag, LResFro: TTrackResult;
  LRef, LRefSag, LRefFro: TReference;
  LG: TPIDGains;
  LStepSag, LStepFro: TTrackStepper;
  LSSag, LSFro, LSPrev: TTrackSample;
  LF: TextFile;
  LI, LJ, LCross, LBounces, LN: Integer;
  LZ, LE, LC, LWn, LTd, LTZero, LTSet, LMinD, LMaxD, LPeak1, LPeak2, LPeak3: Double;
  LWaitPeak: Boolean;
  LCurPeak, LNaiveRefJump, LNaiveTauKick, LExactStatic, LOldStatic, LRad, LCrit: Double;
  LTag: string;

  procedure AnalysePassive(const AR: TResponse; AHasStop: Boolean; out ATZero, ATSet, AMinD, APeak1,
    APeak2, APeak3: Double; out ACross, ABounces: Integer);
  var
    LK, LBIdx: Integer;
    LWait: Boolean;
    LPk: Double;
    LPks: array[0..2] of Double;
  begin
    ATZero := -1.0;
    ATSet := 0.0;
    AMinD := 1.0e9;
    ACross := 0;
    ABounces := 0;
    LBIdx := 0;
    LPks[0] := 0.0; LPks[1] := 0.0; LPks[2] := 0.0;
    LWait := False;
    LPk := 0.0;
    for LK := 0 to AR.Count - 1 do
    begin
      if Abs(AR.ThetaDeg[LK]) > 0.75 then
        ATSet := AR.T[LK] + 0.001;
      if AR.ThetaDeg[LK] < AMinD then
        AMinD := AR.ThetaDeg[LK];
      if LK > 0 then
      begin
        if (ATZero < 0.0) and ((AR.ThetaDeg[LK - 1] * AR.ThetaDeg[LK] <= 0.0) and
          (AR.ThetaDeg[LK - 1] <> 0.0)) then
          ATZero := AR.T[LK];
        if (not AHasStop) and (AR.ThetaDeg[LK - 1] * AR.ThetaDeg[LK] < 0.0) then
          Inc(ACross);
      end;
      if AHasStop then
      begin
        if (AR.ThetaDeg[LK] = 0.0) and (AR.OmegaDeg[LK] > 0.5) then
        begin
          LWait := True;
          LPk := 0.0;
        end
        else if LWait then
        begin
          if AR.ThetaDeg[LK] > LPk then
            LPk := AR.ThetaDeg[LK];
          if AR.OmegaDeg[LK] <= 0.0 then
          begin
            if LPk >= 0.2 then
              Inc(ABounces);
            if LBIdx <= 2 then
            begin
              LPks[LBIdx] := LPk;
              Inc(LBIdx);
            end;
            LWait := False;
          end;
        end;
      end;
    end;
    if AHasStop then
    begin
      APeak1 := LPks[0];
      APeak2 := LPks[1];
      APeak3 := LPks[2];
    end
    else
    begin
      APeak1 := Abs(AMinD);
      APeak2 := 0.0;
      APeak3 := 0.0;
    end;
  end;

  procedure SaveShort(const AName: string; const AR: TResponse; AStride: Integer);
  var
    LK: Integer;
    LOut: TextFile;
  begin
    AssignFile(LOut, IncludeTrailingPathDelimiter(GDir) + AName + '.csv');
    Rewrite(LOut);
    Writeln(LOut, 't_s,theta_deg,omega_deg_s,ref_deg,err_deg,tau_Nm');
    for LK := 0 to AR.Count - 1 do
      if (LK mod AStride = 0) or (LK = AR.Count - 1) then
        Writeln(LOut, F(AR.T[LK]), ',', F(AR.ThetaDeg[LK]), ',', F(AR.OmegaDeg[LK]), ',',
          F(AR.RefDeg[LK]), ',', F(AR.ErrDeg[LK]), ',', F(AR.Tau[LK]));
    CloseFile(LOut);
  end;

  function FirstOvershoot(const AR: TResponse; AStartDeg: Double): Double;
  var
    LK: Integer;
    LSgn, LErr: Double;
  begin
    Result := 0.0;
    if AR.Count = 0 then Exit;
    LSgn := Sign(AR.RefDeg[0] - AStartDeg);
    if LSgn = 0.0 then Exit;
    for LK := 0 to AR.Count - 1 do
    begin
      if AR.T[LK] > 1.5 then Break;
      LErr := (AR.ThetaDeg[LK] - AR.RefDeg[LK]) * LSgn;
      if LErr > Result then
        Result := LErr;
    end;
  end;

begin
  Writeln('=== R3 TRIAL A: PASSIVE DAMPING AND RESTITUTION ===');
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;
  OpenCsv('r3_passive_summary', 'case,plane,k,zeta,e,C,wn,Td,t_zero,t_settle,min_deg,cross_or_bounce,peak1,peak2,peak3,contacts');
  for LI := 0 to High(CZetas) do
  begin
    LZ := CZetas[LI];
    LTag := IntToStr(Round(LZ * 100));
    { Sagittal free }
    LC := DampingForZeta(GArm, GPas[plSagittal].K, LZ);
    LWn := Sqrt((GPas[plSagittal].K + GArm.GravMoment) / GArm.Io);
    if LZ < 1.0 then LTd := 2.0 * Pi / (LWn * Sqrt(1.0 - Sqr(LZ))) else LTd := -1.0;
    LPas := MakePassive(LC, GPas[plSagittal].K, 0.0, False, 0.0, 0.0);
    SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LR);
    AnalysePassive(LR, False, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
    Writeln(GOut, 'sag_z', LTag, ',sag,', F(LPas.K), ',', F(LZ), ',0,', F(LC), ',', F(LWn), ',', F(LTd), ',',
      F(LTZero), ',', F(LTSet), ',', F(LMinD), ',', LCross, ',', F(LPeak1), ',0,0,', LR.Contacts);
    SaveShort('r3_pas_sag_z' + LTag, LR, 5);

    { Frontal stop e = 0 }
    LC := DampingForZeta(GArm, GPas[plFrontal].K, LZ);
    LWn := Sqrt((GPas[plFrontal].K + GArm.GravMoment) / GArm.Io);
    if LZ < 1.0 then LTd := 2.0 * Pi / (LWn * Sqrt(1.0 - Sqr(LZ))) else LTd := -1.0;
    LPas := MakePassive(LC, GPas[plFrontal].K, 0.0, True, 0.0, 0.0);
    SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LR);
    AnalysePassive(LR, True, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
    Writeln(GOut, 'fro_e0_z', LTag, ',fro_e0,', F(LPas.K), ',', F(LZ), ',0,', F(LC), ',', F(LWn), ',', F(LTd), ',',
      F(LTZero), ',', F(LTSet), ',', F(LMinD), ',', LBounces, ',', F(LPeak1), ',', F(LPeak2), ',', F(LPeak3), ',', LR.Contacts);
    if (LI = 1) or (LI = 4) then
      SaveShort('r3_pas_fro_e0_z' + LTag, LR, 5);

    { Frontal stop e = 0.5 }
    LPas.Restitution := 0.50;
    SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LR);
    AnalysePassive(LR, True, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
    Writeln(GOut, 'fro_e50_z', LTag, ',fro_e50,', F(LPas.K), ',', F(LZ), ',0.5,', F(LC), ',', F(LWn), ',', F(LTd), ',',
      F(LTZero), ',', F(LTSet), ',', F(LMinD), ',', LBounces, ',', F(LPeak1), ',', F(LPeak2), ',', F(LPeak3), ',', LR.Contacts);
    if LI = 1 then
      SaveShort('r3_pas_fro_e50_z15', LR, 5);
  end;
  { Codman pendulum preset: k = 2.0, zeta = 0.15 }
  LC := DampingForZeta(GArm, 2.0, 0.15);
  LWn := Sqrt((2.0 + GArm.GravMoment) / GArm.Io);
  LTd := 2.0 * Pi / (LWn * Sqrt(1.0 - Sqr(0.15)));
  LPas := MakePassive(LC, 2.0, 0.0, False, 0.0, 0.0);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LR);
  AnalysePassive(LR, False, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
  Writeln(GOut, 'codman_sag,sag,2.0,0.15,0,', F(LC), ',', F(LWn), ',', F(LTd), ',',
    F(LTZero), ',', F(LTSet), ',', F(LMinD), ',', LCross, ',', F(LPeak1), ',0,0,0');
  SaveShort('r3_pas_codman_sag', LR, 5);
  LPas := MakePassive(LC, 2.0, 0.0, True, 0.0, 0.50);
  SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LR);
  AnalysePassive(LR, True, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
  Writeln(GOut, 'codman_fro,fro_e50,2.0,0.15,0.5,', F(LC), ',', F(LWn), ',', F(LTd), ',',
    F(LTZero), ',', F(LTSet), ',', F(LMinD), ',', LBounces, ',', F(LPeak1), ',', F(LPeak2), ',', F(LPeak3), ',', LR.Contacts);
  SaveShort('r3_pas_codman_fro', LR, 5);
  CloseFile(GOut);

  { Restitution sweep at frontal zeta = 0.15 }
  OpenCsv('r3_restit_sweep', 'e,bounces,peak1,peak2,peak3,t_settle,contacts');
  LC := DampingForZeta(GArm, GPas[plFrontal].K, 0.15);
  for LI := 0 to High(CEs) do
  begin
    LE := CEs[LI];
    LPas := MakePassive(LC, GPas[plFrontal].K, 0.0, True, 0.0, LE);
    SimulatePassive(GArm, LPas, 30.0, 0.0, LSet, LR);
    AnalysePassive(LR, True, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
    Writeln(GOut, F(LE), ',', LBounces, ',', F(LPeak1), ',', F(LPeak2), ',', F(LPeak3), ',', F(LTSet), ',', LR.Contacts);
    if (LI = 0) or (LI = 2) or (LI = 3) or (LI = 5) then
      SaveShort('r3_pas_fro_e' + IntToStr(Round(LE * 100)), LR, 5);
  end;
  CloseFile(GOut);

  Writeln('=== R3 TRIAL B: ACTIVE START ANGLE AND GAIN TRANSIENT ===');
  LSet := DefaultSettings;
  OpenCsv('r3_start_angle', 'plane,label,start_deg,kp,ki,kd,tau0,max_tau,overshoot_deg,ts_s,rmse_deg,rmse_settled,contacts');
  for LI := 0 to High(CStartSag) do
  begin
    LG := DefaultGains(plSagittal);
    SimulateTracking(GArm, GPas[plSagittal], DefaultReference(plSagittal), LG, LSet, DefaultAdaptSettings, LRes, CStartSag[LI]);
    Writeln(GOut, 'sag,def,', F(CStartSag[LI]), ',', F(LG.Kp), ',', F(LG.Ki), ',', F(LG.Kd), ',',
      F(LRes.Response.Tau[0]), ',', F(LRes.Metrics.MaxAbsTau), ',', F(FirstOvershoot(LRes.Response, CStartSag[LI])), ',',
      F(LRes.Metrics.SettlingTime), ',', F(LRes.Metrics.RMSE), ',', F(LRes.Metrics.RMSESettled), ',', LRes.Metrics.ContactSteps);
    SaveShort('r3_start_sag_' + IntToStr(Round(CStartSag[LI])), LRes.Response, 2);
  end;
  for LI := 0 to High(CStartFro) do
  begin
    LG := DefaultGains(plFrontal);
    SimulateTracking(GArm, GPas[plFrontal], DefaultReference(plFrontal), LG, LSet, DefaultAdaptSettings, LRes, CStartFro[LI]);
    Writeln(GOut, 'fro,def,', F(CStartFro[LI]), ',', F(LG.Kp), ',', F(LG.Ki), ',', F(LG.Kd), ',',
      F(LRes.Response.Tau[0]), ',', F(LRes.Metrics.MaxAbsTau), ',', F(FirstOvershoot(LRes.Response, CStartFro[LI])), ',',
      F(LRes.Metrics.SettlingTime), ',', F(LRes.Metrics.RMSE), ',', F(LRes.Metrics.RMSESettled), ',', LRes.Metrics.ContactSteps);
    SaveShort('r3_start_fro_' + IntToStr(Round(CStartFro[LI])), LRes.Response, 2);
  end;
  { Gain comparisons from start sag = -30 deg and fro = +45 deg }
  for LI := 0 to 3 do
  begin
    case LI of
      0: begin LG := MakeGains(2.0, 5.0, 0.05); LTag := 'low'; end;
      1: begin LG := MakeGains(10.0, 40.0, 0.0); LTag := 'kd0'; end;
      2: begin LG := MakeGains(10.0, 40.0, 0.1); LTag := 'default'; end;
    else
      begin LG := MakeGains(30.0, 40.0, 0.1); LTag := 'high'; end;
    end;
    SimulateTracking(GArm, GPas[plSagittal], DefaultReference(plSagittal), LG, LSet, DefaultAdaptSettings, LRes, -30.0);
    Writeln(GOut, 'sag,', LTag, ',-30,', F(LG.Kp), ',', F(LG.Ki), ',', F(LG.Kd), ',',
      F(LRes.Response.Tau[0]), ',', F(LRes.Metrics.MaxAbsTau), ',', F(FirstOvershoot(LRes.Response, -30.0)), ',',
      F(LRes.Metrics.SettlingTime), ',', F(LRes.Metrics.RMSE), ',', F(LRes.Metrics.RMSESettled), ',', LRes.Metrics.ContactSteps);
    SaveShort('r3_gain_sag_' + LTag, LRes.Response, 2);
  end;
  for LI := 0 to 3 do
  begin
    case LI of
      0: begin LG := MakeGains(2.0, 2.0, 0.05); LTag := 'low'; end;
      1: begin LG := MakeGains(15.0, 20.0, 0.0); LTag := 'kd0'; end;
      2: begin LG := MakeGains(10.0, 5.0, 1.0); LTag := 'default'; end;
    else
      begin LG := MakeGains(30.0, 5.0, 1.0); LTag := 'high'; end;
    end;
    SimulateTracking(GArm, GPas[plFrontal], DefaultReference(plFrontal), LG, LSet, DefaultAdaptSettings, LRes, 45.0);
    Writeln(GOut, 'fro,', LTag, ',45,', F(LG.Kp), ',', F(LG.Ki), ',', F(LG.Kd), ',',
      F(LRes.Response.Tau[0]), ',', F(LRes.Metrics.MaxAbsTau), ',', F(FirstOvershoot(LRes.Response, 45.0)), ',',
      F(LRes.Metrics.SettlingTime), ',', F(LRes.Metrics.RMSE), ',', F(LRes.Metrics.RMSESettled), ',', LRes.Metrics.ContactSteps);
    SaveShort('r3_gain_fro_' + LTag, LRes.Response, 2);
  end;
  CloseFile(GOut);

  Writeln('=== R3 TRIAL C: LARGE AAOS ROM ===');
  LSet.TEnd := 6.0;
  OpenCsv('r3_rom_passive', 'plane,rel_deg,zeta,e,t_zero,t_settle,peak1,wn_meas,zeta_meas,contacts');
  for LI := 0 to High(CRomSag) do
  begin
    LC := DampingForZeta(GArm, GPas[plSagittal].K, 0.15);
    LPas := MakePassive(LC, GPas[plSagittal].K, 0.0, False, 0.0, 0.0);
    SimulatePassive(GArm, LPas, CRomSag[LI], 0.0, LSet, LR);
    AnalysePassive(LR, False, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
    if not MeasureFreeResponse(LR, LWn, LZ) then begin LWn := -1; LZ := -1; end;
    if CRomSag[LI] < 0 then
    begin
      LMaxD := -1.0e9;
      for LJ := 0 to LR.Count - 1 do
        if LR.ThetaDeg[LJ] > LMaxD then LMaxD := LR.ThetaDeg[LJ];
      LPeak1 := LMaxD;
    end;
    Writeln(GOut, 'sag,', F(CRomSag[LI]), ',0.15,0,', F(LTZero), ',', F(LTSet), ',', F(LPeak1), ',',
      F(LWn), ',', F(LZ), ',0');
    if (LI in [0, 2, 4, 5, 6, 7]) then
      SaveShort('r3_rom_sag_' + IntToStr(Round(CRomSag[LI])), LR, 5);
  end;
  for LI := 0 to High(CRomFro) do
  begin
    LC := DampingForZeta(GArm, GPas[plFrontal].K, 0.15);
    LPas := MakePassive(LC, GPas[plFrontal].K, 0.0, True, 0.0, 0.50);
    SimulatePassive(GArm, LPas, CRomFro[LI], 0.0, LSet, LR);
    AnalysePassive(LR, True, LTZero, LTSet, LMinD, LPeak1, LPeak2, LPeak3, LCross, LBounces);
    LPas.HasStop := False;
    SimulatePassive(GArm, LPas, CRomFro[LI], 0.0, LSet, LR);
    if not MeasureFreeResponse(LR, LWn, LZ) then begin LWn := -1; LZ := -1; end;
    Writeln(GOut, 'fro,', F(CRomFro[LI]), ',0.15,0.5,', F(LTZero), ',', F(LTSet), ',', F(LPeak1), ',',
      F(LWn), ',', F(LZ), ',', LBounces);
  end;
  CloseFile(GOut);

  { Large-ROM active tracking and static holding torque check (CheckRun fix) }
  LSet := DefaultSettings;
  OpenCsv('r3_rom_active', 'plane,amp_deg,range_min,range_max,rmse_deg,ts_s,max_tau,exact_static_Nm,old_clamped_Nm');
  for LI := 0 to 3 do
  begin
    LRef := DefaultReference(plSagittal);
    case LI of
      0: LRef.AmplitudeDeg := 30.0;
      1: LRef.AmplitudeDeg := 60.0;
      2: LRef.AmplitudeDeg := 90.0;
    else LRef.AmplitudeDeg := 120.0;
    end;
    ReferenceRangeDeg(LRef, LMinD, LMaxD);
    LRad := DegToRad(Max(Abs(LMinD), Abs(LMaxD)));
    LExactStatic := Abs(GArm.GravMoment * Sin(LRad) + GPas[plSagittal].K * LRad);
    if GPas[plSagittal].K < GArm.GravMoment then
    begin
      LCrit := ArcCos(-GPas[plSagittal].K / GArm.GravMoment);
      if LCrit < LRad then LExactStatic := Max(LExactStatic, Abs(GArm.GravMoment * Sin(LCrit) + GPas[plSagittal].K * LCrit));
    end;
    LOldStatic := GArm.GravMoment * Sin(Min(LRad, 0.5 * Pi)) + GPas[plSagittal].K * Min(LRad, 0.5 * Pi);
    SimulateTracking(GArm, GPas[plSagittal], LRef, DefaultGains(plSagittal), LSet, DefaultAdaptSettings, LRes);
    Writeln(GOut, 'sag,', F(LRef.AmplitudeDeg), ',', F(LMinD), ',', F(LMaxD), ',', F(LRes.Metrics.RMSE), ',',
      F(LRes.Metrics.SettlingTime), ',', F(LRes.Metrics.MaxAbsTau), ',', F(LExactStatic), ',', F(LOldStatic));
  end;
  for LI := 0 to 3 do
  begin
    LRef := DefaultReference(plFrontal);
    case LI of
      0: LRef.AmplitudeDeg := 10.0;
      1: LRef.AmplitudeDeg := 45.0;
      2: LRef.AmplitudeDeg := 60.0;
    else LRef.AmplitudeDeg := 90.0;
    end;
    ReferenceRangeDeg(LRef, LMinD, LMaxD);
    LRad := DegToRad(Max(Abs(LMinD), Abs(LMaxD)));
    LExactStatic := Abs(GArm.GravMoment * Sin(LRad) + GPas[plFrontal].K * LRad);
    LOldStatic := GArm.GravMoment * Sin(Min(LRad, 0.5 * Pi)) + GPas[plFrontal].K * Min(LRad, 0.5 * Pi);
    SimulateTracking(GArm, GPas[plFrontal], LRef, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LRes);
    Writeln(GOut, 'fro,', F(LRef.AmplitudeDeg), ',', F(LMinD), ',', F(LMaxD), ',', F(LRes.Metrics.RMSE), ',',
      F(LRes.Metrics.SettlingTime), ',', F(LRes.Metrics.MaxAbsTau), ',', F(LExactStatic), ',', F(LOldStatic));
  end;
  CloseFile(GOut);

  Writeln('=== R3 TRIAL D: LIVE PARAMETER EDIT SEQUENCE (16 s) ===');
  LSet := DefaultSettings;
  LSet.TEnd := 16.0;
  LRefSag := DefaultReference(plSagittal);
  LRefFro := DefaultReference(plFrontal);
  LStepSag := TTrackStepper.Create(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet, DefaultAdaptSettings, 0.0);
  LStepFro := TTrackStepper.Create(GArm, GPas[plFrontal], LRefFro, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, 0.0);
  AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + 'r3_live_seq.csv');
  Rewrite(LF);
  Writeln(LF, 't_s,ref_sag,th_sag,err_sag,tau_sag,ref_fro,th_fro,err_fro,tau_fro');
  LN := Round(16.0 / LSet.Dt);
  for LI := 0 to LN do
  begin
    if LI = 3500 then
    begin
      LNaiveRefJump := Abs(30.0 * Sin(2.0 * Pi * 0.50 * 3.5) - 30.0 * Sin(2.0 * Pi * 0.25 * 3.5));
      LRefSag.FrequencyHz := 0.50;
      LRefFro.FrequencyHz := 1.00;
      LStepSag.UpdateReference(LRefSag);
      LStepFro.UpdateReference(LRefFro);
      Writeln('live t=3.5s freq edit: naive sag jump = ', F(LNaiveRefJump), ' deg');
    end
    else if LI = 6500 then
    begin
      LNaiveTauKick := 0.1 * (Abs(45.0 - 30.0) * Abs(Sin(2.0 * Pi * 0.25 * 3.5 + 2.0 * Pi * 0.50 * 3.0))) / LSet.Dt;
      LRefSag.AmplitudeDeg := 45.0;
      LRefFro.AmplitudeDeg := 20.0;
      LStepSag.UpdateReference(LRefSag);
      LStepFro.UpdateReference(LRefFro);
      Writeln('live t=6.5s amp edit: naive sag deriv kick = ', F(LNaiveTauKick), ' Nm');
    end
    else if LI = 9500 then
    begin
      LStepSag.UpdateGains(MakeGains(25.0, 40.0, 0.1));
      LStepFro.UpdateGains(MakeGains(25.0, 5.0, 1.0));
    end
    else if LI = 12500 then
    begin
      LPas := GPas[plSagittal];
      LPas.C := DampingForZeta(GArm, LPas.K, 0.15);
      LStepSag.UpdatePassive(LPas);
      LPas := GPas[plFrontal];
      LPas.C := DampingForZeta(GArm, LPas.K, 0.15);
      LPas.Restitution := 0.50;
      LStepFro.UpdatePassive(LPas);
    end;
    LStepSag.Step(LI < LN, LSSag);
    LStepFro.Step(LI < LN, LSFro);
    if (LI = 3500) or (LI = 6500) or (LI = 9500) or (LI = 12500) then
      Writeln('live sample ', LI, ' (t=', F(LSSag.T), '): sag ref=', F(LSSag.RefDeg), ' tau=', F(LSSag.Tau),
        ' (prev ', F(LSPrev.Tau), ') | fro ref=', F(LSFro.RefDeg), ' tau=', F(LSFro.Tau));
    LSPrev := LSSag;
    if (LI mod 5 = 0) or (LI = LN) then
      Writeln(LF, F(LSSag.T), ',', F(LSSag.RefDeg), ',', F(LSSag.ThetaDeg), ',', F(LSSag.ErrDeg), ',',
        F(LSSag.Tau), ',', F(LSFro.RefDeg), ',', F(LSFro.ThetaDeg), ',', F(LSFro.ErrDeg), ',', F(LSFro.Tau));
  end;
  CloseFile(LF);
  LStepSag.Free;
  LStepFro.Free;

  Writeln('=== R3 TRIAL E: UNEQUAL FREQUENCIES / LISSAJOUS ===');
  OpenCsv('r3_lissajous_summary', 'f_sag,f_fro,ratio,rmse_sag_8s,rmse_fro_8s,ts_sag_8s,ts_fro_8s,max_tau_fro_8s,rmse_sag_20s,rmse_fro_20s');
  LSet := DefaultSettings;
  LRefSag := DefaultReference(plSagittal);
  LRefSag.FrequencyHz := 0.25;
  SimulateTracking(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet, DefaultAdaptSettings, LResSag);
  for LI := 0 to High(CFroFreqs) do
  begin
    LRefFro := DefaultReference(plFrontal);
    LRefFro.FrequencyHz := CFroFreqs[LI];
    LSet.TEnd := 8.0;
    LSet.MaxStored := 4000;
    SimulateTracking(GArm, GPas[plFrontal], LRefFro, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResFro);
    { 20 s run for closed Lissajous curves (LCM of 4 s and 10 s is 20 s) }
    LSet.TEnd := 20.0;
    LSet.MaxStored := 4000;
    SimulateTracking(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet, DefaultAdaptSettings, LRes);
    SimulateTracking(GArm, GPas[plFrontal], LRefFro, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResFro);
    LCurPeak := LResFro.Metrics.RMSE;
    if LI in [0, 1, 2, 4] then
    begin
      AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + 'r3_liss_' + IntToStr(Round(CFroFreqs[LI] * 100)) + '.csv');
      Rewrite(LF);
      Writeln(LF, 't_s,ref_fro,ref_sag,th_fro,th_sag');
      for LJ := 0 to Min(LRes.Response.Count, LResFro.Response.Count) - 1 do
        Writeln(LF, F(LRes.Response.T[LJ]), ',', F(LResFro.Response.RefDeg[LJ]), ',',
          F(LRes.Response.RefDeg[LJ]), ',', F(LResFro.Response.ThetaDeg[LJ]), ',',
          F(LRes.Response.ThetaDeg[LJ]));
      CloseFile(LF);
    end;
    { 8 s frontal metrics (comparable to Table 2.6) }
    LSet.TEnd := 8.0;
    SimulateTracking(GArm, GPas[plFrontal], LRefFro, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResFro);
    Writeln(GOut, '0.25,', F(CFroFreqs[LI]), ',', F(CFroFreqs[LI] / 0.25), ',',
      F(LResSag.Metrics.RMSE), ',', F(LResFro.Metrics.RMSE), ',',
      F(LResSag.Metrics.SettlingTime), ',', F(LResFro.Metrics.SettlingTime), ',',
      F(LResFro.Metrics.MaxAbsTau), ',', F(LRes.Metrics.RMSE), ',',
      F(LCurPeak));
  end;
  CloseFile(GOut);
  Writeln('=== R3 DONE ===');
end;

{ Revision 3c (round 2c, ISS-178 / ISS-179): centered symmetric Lissajous
  harmonic grid (9 ratios), 4-frequency sagittal sweep (0.25..1.00 Hz at
  fixed f_fro = 0.25 Hz, 90 deg closed vs 0 deg open), and centered vs
  shifted 1-cos comparison. }
procedure Revision3c;
type
  TLissCase = record
    Tag: string;
    Group: string;
    Ratio: string;
    FSag, FFro: Double;
    PhaseDeg: Double;
    Centered: Boolean;
    TDisc, TEnd: Double;
  end;
const
  CCases: array[0..22] of TLissCase = (
    { 9 harmonic musical ratios, centered symmetric, maximally closed phase (phi = 90 deg, or 0 deg when p odd and q even) }
    (Tag: 'r3c_h_1_1'; Group: 'harmonic'; Ratio: '1:1'; FSag: 0.25; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_h_2_1'; Group: 'harmonic'; Ratio: '2:1'; FSag: 0.50; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_h_3_2'; Group: 'harmonic'; Ratio: '3:2'; FSag: 0.30; FFro: 0.20; PhaseDeg: 0.0; Centered: True; TDisc: 2.0; TEnd: 12.0),
    (Tag: 'r3c_h_4_3'; Group: 'harmonic'; Ratio: '4:3'; FSag: 0.20; FFro: 0.15; PhaseDeg: 90.0; Centered: True; TDisc: 2.0; TEnd: 22.0),
    (Tag: 'r3c_h_5_3'; Group: 'harmonic'; Ratio: '5:3'; FSag: 0.25; FFro: 0.15; PhaseDeg: 90.0; Centered: True; TDisc: 2.0; TEnd: 22.0),
    (Tag: 'r3c_h_5_4'; Group: 'harmonic'; Ratio: '5:4'; FSag: 0.25; FFro: 0.20; PhaseDeg: 0.0; Centered: True; TDisc: 2.0; TEnd: 22.0),
    (Tag: 'r3c_h_6_5'; Group: 'harmonic'; Ratio: '6:5'; FSag: 0.30; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 2.0; TEnd: 22.0),
    (Tag: 'r3c_h_8_5'; Group: 'harmonic'; Ratio: '8:5'; FSag: 0.40; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 2.0; TEnd: 22.0),
    (Tag: 'r3c_h_9_8'; Group: 'harmonic'; Ratio: '9:8'; FSag: 0.45; FFro: 0.40; PhaseDeg: 0.0; Centered: True; TDisc: 2.0; TEnd: 22.0),
    { 4-frequency sagittal sweep (0.25, 0.50, 0.75, 1.00 Hz) at fixed f_fro = 0.25 Hz, 90 deg closed }
    (Tag: 'r3c_sw90_25'; Group: 'sweep_closed'; Ratio: '1:1'; FSag: 0.25; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sw90_50'; Group: 'sweep_closed'; Ratio: '2:1'; FSag: 0.50; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sw90_75'; Group: 'sweep_closed'; Ratio: '3:1'; FSag: 0.75; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sw90_100'; Group: 'sweep_closed'; Ratio: '4:1'; FSag: 1.00; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    { 4-frequency sagittal sweep at fixed f_fro = 0.25 Hz, degenerate open phase (0, 45, 0, 22.5 deg) }
    (Tag: 'r3c_sw0_25'; Group: 'sweep_open'; Ratio: '1:1'; FSag: 0.25; FFro: 0.25; PhaseDeg: 0.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sw0_50'; Group: 'sweep_open'; Ratio: '2:1'; FSag: 0.50; FFro: 0.25; PhaseDeg: 45.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sw0_75'; Group: 'sweep_open'; Ratio: '3:1'; FSag: 0.75; FFro: 0.25; PhaseDeg: 0.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sw0_100'; Group: 'sweep_open'; Ratio: '4:1'; FSag: 1.00; FFro: 0.25; PhaseDeg: 22.5; Centered: True; TDisc: 4.0; TEnd: 8.0),
    { Mode & axis-swap comparison: centered sym. vs shifted 1-cos for 1:1, 2:1, 1:2 }
    (Tag: 'r3c_sym_1_1'; Group: 'cmp_sym'; Ratio: '1:1'; FSag: 0.25; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sym_2_1'; Group: 'cmp_sym'; Ratio: '2:1'; FSag: 0.50; FFro: 0.25; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_sym_1_2'; Group: 'cmp_sym'; Ratio: '1:2'; FSag: 0.25; FFro: 0.50; PhaseDeg: 90.0; Centered: True; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_shf_1_1'; Group: 'cmp_shf'; Ratio: '1:1'; FSag: 0.25; FFro: 0.25; PhaseDeg: 0.0; Centered: False; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_shf_2_1'; Group: 'cmp_shf'; Ratio: '2:1'; FSag: 0.50; FFro: 0.25; PhaseDeg: 0.0; Centered: False; TDisc: 4.0; TEnd: 8.0),
    (Tag: 'r3c_shf_1_2'; Group: 'cmp_shf'; Ratio: '1:2'; FSag: 0.25; FFro: 0.50; PhaseDeg: 0.0; Centered: False; TDisc: 4.0; TEnd: 8.0)
  );
var
  LI, LJ, LN: Integer;
  LSet: TSimSettings;
  LPasFro: TPassiveParams;
  LRefSag, LRefFro: TReference;
  LResSag, LResFro: TTrackResult;
  LStartFro, LMinFro, LMaxFro: Double;
  LF: TextFile;
  LC: TLissCase;
begin
  Writeln('=== R3C: CENTERED LISSAJOUS & SWEEP TRIALS (ISS-179) ===');
  OpenCsv('r3c_lissajous_summary',
    'tag,group,ratio,mode,phase_deg,f_sag,f_fro,start_fro,stop_deg,rmse_sag,rmse_fro,min_fro,max_fro,contacts_fro,max_tau_sag,max_tau_fro');
  for LI := 0 to High(CCases) do
  begin
    LC := CCases[LI];
    LSet := DefaultSettings;
    LSet.TEnd := LC.TEnd;
    LSet.MaxStored := 8000;
    LRefSag := DefaultReference(plSagittal);
    LRefSag.FrequencyHz := LC.FSag;
    LPasFro := GPas[plFrontal];
    if LC.Centered then
    begin
      LRefFro := CenteredFrontalReference(C_FRO_AMP_CENTERED, LC.PhaseDeg, LC.FFro);
      LPasFro.StopDeg := C_FRO_STOP_CENTERED;
    end
    else
    begin
      LRefFro := DefaultReference(plFrontal);
      LRefFro.FrequencyHz := LC.FFro;
      LPasFro.StopDeg := 0.0;
    end;
    LStartFro := ReferenceDeg(LRefFro, 0.0);
    SimulateTracking(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet, DefaultAdaptSettings, LResSag, 0.0);
    SimulateTracking(GArm, LPasFro, LRefFro, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResFro, LStartFro);

    LMinFro := 1.0e9;
    LMaxFro := -1.0e9;
    LN := Min(LResSag.Response.Count, LResFro.Response.Count);
    AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + LC.Tag + '.csv');
    Rewrite(LF);
    Writeln(LF, 't_s,ref_fro,ref_sag,th_fro,th_sag');
    for LJ := 0 to LN - 1 do
    begin
      if LResFro.Response.ThetaDeg[LJ] < LMinFro then LMinFro := LResFro.Response.ThetaDeg[LJ];
      if LResFro.Response.ThetaDeg[LJ] > LMaxFro then LMaxFro := LResFro.Response.ThetaDeg[LJ];
      if LResSag.Response.T[LJ] >= LC.TDisc - 1.0e-9 then
        Writeln(LF, F(LResSag.Response.T[LJ]), ',', F(LResFro.Response.RefDeg[LJ]), ',',
          F(LResSag.Response.RefDeg[LJ]), ',', F(LResFro.Response.ThetaDeg[LJ]), ',',
          F(LResSag.Response.ThetaDeg[LJ]));
    end;
    CloseFile(LF);

    if LC.Centered then
      Writeln(GOut, LC.Tag, ',', LC.Group, ',', LC.Ratio, ',centered,', F(LC.PhaseDeg), ',',
        F(LC.FSag), ',', F(LC.FFro), ',', F(LStartFro), ',', F(LPasFro.StopDeg), ',',
        F(LResSag.Metrics.RMSE), ',', F(LResFro.Metrics.RMSE), ',', F(LMinFro), ',', F(LMaxFro), ',',
        LResFro.Metrics.ContactSteps, ',', F(LResSag.Metrics.MaxAbsTau), ',', F(LResFro.Metrics.MaxAbsTau))
    else
      Writeln(GOut, LC.Tag, ',', LC.Group, ',', LC.Ratio, ',shifted,', F(LC.PhaseDeg), ',',
        F(LC.FSag), ',', F(LC.FFro), ',', F(LStartFro), ',', F(LPasFro.StopDeg), ',',
        F(LResSag.Metrics.RMSE), ',', F(LResFro.Metrics.RMSE), ',', F(LMinFro), ',', F(LMaxFro), ',',
        LResFro.Metrics.ContactSteps, ',', F(LResSag.Metrics.MaxAbsTau), ',', F(LResFro.Metrics.MaxAbsTau));
  end;
  CloseFile(GOut);
  Writeln('=== R3C DONE ===');
end;

{ Revision 3d (ISS-190): Unstopped passive frontal dynamics (incl. C=0, k=0) and
  frontal-frequency Lissajous sweep (f_sag = 0.25 Hz fixed, f_fro = 0.25..1.00 Hz) }
procedure Revision3d;
type
  TFroLissCase = record
    Tag: string;
    Ratio: string;
    FFro: Double;
    PhaseDeg: Double;
    Closed: Integer;
  end;
const
  CZetas: array[0..5] of Double = (0.15, 0.30, 0.50, 0.55, 0.76, 1.00);
  CZTags: array[0..5] of string = ('r3d_z_015', 'r3d_z_030', 'r3d_z_050', 'r3d_z_055', 'r3d_z_076', 'r3d_z_100');
  CKs: array[0..5] of Double = (10.0, 20.0, 30.0, 50.0, 80.0, 120.0);
  CKTags: array[0..5] of string = ('r3d_k_10', 'r3d_k_20', 'r3d_k_30', 'r3d_k_50', 'r3d_k_80', 'r3d_k_120');
  CRels: array[0..2] of Double = (30.0, 90.0, 180.0);
  CFroLiss: array[0..7] of TFroLissCase = (
    (Tag: 'r3d_fsw0_25';  Ratio: '1:1'; FFro: 0.25; PhaseDeg: 0.0;  Closed: 0),
    (Tag: 'r3d_fsw0_50';  Ratio: '1:2'; FFro: 0.50; PhaseDeg: 0.0;  Closed: 1),
    (Tag: 'r3d_fsw0_75';  Ratio: '1:3'; FFro: 0.75; PhaseDeg: 0.0;  Closed: 0),
    (Tag: 'r3d_fsw0_100'; Ratio: '1:4'; FFro: 1.00; PhaseDeg: 0.0;  Closed: 1),
    (Tag: 'r3d_fsw90_25'; Ratio: '1:1'; FFro: 0.25; PhaseDeg: 90.0; Closed: 1),
    (Tag: 'r3d_fsw90_50'; Ratio: '1:2'; FFro: 0.50; PhaseDeg: 90.0; Closed: 0),
    (Tag: 'r3d_fsw90_75'; Ratio: '1:3'; FFro: 0.75; PhaseDeg: 90.0; Closed: 1),
    (Tag: 'r3d_fsw90_100'; Ratio: '1:4'; FFro: 1.00; PhaseDeg: 90.0; Closed: 0)
  );
var
  LSet: TSimSettings;
  LPas, LPasFro: TPassiveParams;
  LR: TResponse;
  LRefSag, LRefFro: TReference;
  LResSag, LResFro: TTrackResult;
  LFL: TFroLissCase;
  LI, LJ, LK, LN: Integer;
  LC, LKV, LZ, LMinD, LTMin, LTSet, LWn, LZMeas, LLo, LHi, LMid, LC30, LC90, LC180, LCCrit: Double;
  LStartFro, LMinFro, LMaxFro: Double;
  LF: TextFile;

  procedure RunOne(AC, AK, ARel: Double; out AMinD, ATMin, ATSet, AWn, AZMeas: Double; const ASaveTag: string);
  var
    LIdx: Integer;
    LLastOut: Double;
  begin
    LPas := MakePassive(AC, AK, 0.0, False, C_FRO_STOP_CENTERED);
    SimulatePassive(GArm, LPas, ARel, 0.0, LSet, LR);
    AMinD := LR.ThetaDeg[0];
    ATMin := 0.0;
    LLastOut := -1.0;
    for LIdx := 0 to LR.Count - 1 do
    begin
      if LR.ThetaDeg[LIdx] < AMinD then
      begin
        AMinD := LR.ThetaDeg[LIdx];
        ATMin := LR.T[LIdx];
      end;
      if Abs(LR.ThetaDeg[LIdx]) > 0.75 then
        LLastOut := LR.T[LIdx];
    end;
    if LLastOut < 0 then ATSet := 0.0 else ATSet := LLastOut + LSet.Dt;
    if not MeasureFreeResponse(LR, AWn, AZMeas) then
    begin
      AWn := -1.0;
      AZMeas := -1.0;
    end;
    if ASaveTag <> '' then
    begin
      AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + ASaveTag + '.csv');
      Rewrite(LF);
      Writeln(LF, 't_s,th_deg');
      for LIdx := 0 to LR.Count - 1 do
        if (LIdx mod 2 = 0) or (LIdx = LR.Count - 1) then
          Writeln(LF, F(LR.T[LIdx]), ',', F(LR.ThetaDeg[LIdx]));
      CloseFile(LF);
    end;
  end;

  function FindCMin(AK, ARel: Double): Double;
  var
    LIter: Integer;
    LM, LTM, LTS, LWM, LZM: Double;
  begin
    LLo := 0.1;
    LHi := DampingForZeta(GArm, AK, 1.05);
    for LIter := 1 to 28 do
    begin
      LMid := 0.5 * (LLo + LHi);
      RunOne(LMid, AK, ARel, LM, LTM, LTS, LWM, LZM, '');
      if LM > C_FRO_STOP_CENTERED then
        LHi := LMid
      else
        LLo := LMid;
    end;
    Result := LHi;
  end;

begin
  Writeln('=== R3D: UNSTOPPED PASSIVE FRONTAL C/k ANALYSIS (ISS-190) ===');
  LSet := DefaultSettings;
  LSet.TEnd := 3.0;
  OpenCsv('r3d_unstopped_summary', 'group,k_Nm_rad,C_Nms_rad,zeta_lin,rel_deg,min_deg,t_min_s,t_settle_s,wn_meas,zeta_meas,clear_neg45');
  { Pure undamped gravity pendulum (C = 0, k = 0, no body stop): severe trunk collision }
  for LJ := 0 to High(CRels) do
  begin
    if LJ = 0 then
      RunOne(0.0, 0.0, CRels[LJ], LMinD, LTMin, LTSet, LWn, LZMeas, 'r3d_ck0')
    else
      RunOne(0.0, 0.0, CRels[LJ], LMinD, LTMin, LTSet, LWn, LZMeas, '');
    if LMinD > C_FRO_STOP_CENTERED then LK := 1 else LK := 0;
    Writeln(GOut, 'ck_zero,0.000000,0.000000,0.000000,',
      F(CRels[LJ]), ',', F(LMinD), ',', F(LTMin), ',', F(LTSet), ',', F(LWn), ',', F(LZMeas), ',', LK);
  end;
  for LI := 0 to High(CZetas) do
  begin
    LC := DampingForZeta(GArm, GPas[plFrontal].K, CZetas[LI]);
    for LJ := 0 to High(CRels) do
    begin
      if (LJ = 0) and (LI in [0, 2, 4, 5]) then
        RunOne(LC, GPas[plFrontal].K, CRels[LJ], LMinD, LTMin, LTSet, LWn, LZMeas, CZTags[LI])
      else
        RunOne(LC, GPas[plFrontal].K, CRels[LJ], LMinD, LTMin, LTSet, LWn, LZMeas, '');
      if LMinD > C_FRO_STOP_CENTERED then LK := 1 else LK := 0;
      Writeln(GOut, 'zeta_sweep,', F(GPas[plFrontal].K), ',', F(LC), ',', F(CZetas[LI]), ',',
        F(CRels[LJ]), ',', F(LMinD), ',', F(LTMin), ',', F(LTSet), ',', F(LWn), ',', F(LZMeas), ',', LK);
    end;
  end;
  for LI := 0 to High(CKs) do
  begin
    LZ := GPas[plFrontal].C / (2.0 * Sqrt((CKs[LI] + GArm.GravMoment) * GArm.Io));
    if LI in [0, 2, 3, 4] then
      RunOne(GPas[plFrontal].C, CKs[LI], 30.0, LMinD, LTMin, LTSet, LWn, LZMeas, CKTags[LI])
    else
      RunOne(GPas[plFrontal].C, CKs[LI], 30.0, LMinD, LTMin, LTSet, LWn, LZMeas, '');
    if LMinD > C_FRO_STOP_CENTERED then LK := 1 else LK := 0;
    Writeln(GOut, 'k_sweep,', F(CKs[LI]), ',', F(GPas[plFrontal].C), ',', F(LZ), ',30.000000,',
      F(LMinD), ',', F(LTMin), ',', F(LTSet), ',', F(LWn), ',', F(LZMeas), ',', LK);
  end;
  CloseFile(GOut);

  OpenCsv('r3d_boundary', 'k_Nm_rad,C_min_30,C_min_90,C_min_180,C_crit');
  for LI := 0 to 24 do
  begin
    LKV := 2.0 + LI * 5.0;
    LC30 := FindCMin(LKV, 30.0);
    LC90 := FindCMin(LKV, 90.0);
    LC180 := FindCMin(LKV, 180.0);
    LCCrit := DampingForZeta(GArm, LKV, 1.0);
    Writeln(GOut, F(LKV), ',', F(LC30), ',', F(LC90), ',', F(LC180), ',', F(LCCrit));
  end;
  CloseFile(GOut);

  { Frontal-frequency Lissajous sweep (f_sag = 0.25 Hz fixed, f_fro = 0.25..1.00 Hz,
    Phase front. = 0 deg vs 90 deg, stop-free default HasStop = False) }
  OpenCsv('r3d_liss_fro_summary',
    'tag,ratio,phase_deg,closed,f_sag,f_fro,start_fro,rmse_sag,rmse_fro,min_fro,max_fro,max_tau_sag,max_tau_fro');
  for LI := 0 to High(CFroLiss) do
  begin
    LFL := CFroLiss[LI];
    LSet := DefaultSettings;
    LSet.TEnd := 8.0;
    LSet.MaxStored := 8000;
    LRefSag := DefaultReference(plSagittal);
    LRefSag.FrequencyHz := 0.25;
    LPasFro := GPas[plFrontal];
    LPasFro.HasStop := False;
    LPasFro.StopDeg := C_FRO_STOP_CENTERED;
    LRefFro := CenteredFrontalReference(C_FRO_AMP_CENTERED, LFL.PhaseDeg, LFL.FFro);
    LStartFro := ReferenceDeg(LRefFro, 0.0);
    SimulateTracking(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet, DefaultAdaptSettings, LResSag, 0.0);
    SimulateTracking(GArm, LPasFro, LRefFro, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResFro, LStartFro);
    LMinFro := 1.0e9;
    LMaxFro := -1.0e9;
    LN := Min(LResSag.Response.Count, LResFro.Response.Count);
    AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + LFL.Tag + '.csv');
    Rewrite(LF);
    Writeln(LF, 't_s,ref_fro,ref_sag,th_fro,th_sag');
    for LJ := 0 to LN - 1 do
    begin
      if LResFro.Response.ThetaDeg[LJ] < LMinFro then LMinFro := LResFro.Response.ThetaDeg[LJ];
      if LResFro.Response.ThetaDeg[LJ] > LMaxFro then LMaxFro := LResFro.Response.ThetaDeg[LJ];
      if LResSag.Response.T[LJ] >= 4.0 - 1.0e-9 then
        Writeln(LF, F(LResSag.Response.T[LJ]), ',', F(LResFro.Response.RefDeg[LJ]), ',',
          F(LResSag.Response.RefDeg[LJ]), ',', F(LResFro.Response.ThetaDeg[LJ]), ',',
          F(LResSag.Response.ThetaDeg[LJ]));
    end;
    CloseFile(LF);
    Writeln(GOut, LFL.Tag, ',', LFL.Ratio, ',', F(LFL.PhaseDeg), ',', LFL.Closed, ',0.250000,',
      F(LFL.FFro), ',', F(LStartFro), ',', F(LResSag.Metrics.RMSE), ',', F(LResFro.Metrics.RMSE), ',',
      F(LMinFro), ',', F(LMaxFro), ',', F(LResSag.Metrics.MaxAbsTau), ',', F(LResFro.Metrics.MaxAbsTau));
  end;
  CloseFile(GOut);
  Writeln('=== R3D DONE ===');
end;

{ Round 3 (ISS-192 / ISS-193): exponential passive frontal resistance
  tau_pas = -C*omega + k1*exp(-k2*(theta - theta_lim)) from 90 deg drop
  (k2 sensitivity at C=3.5 and C=2.0, plus comparison against linear literature
  and C=0 k=0), and wide centered active Lissajous (A_fro = 10 deg, start (0,0)). }
procedure Revision3e;
type
  TWLissCase = record
    Tag, Ratio: string;
    FSag, FFro, PhaseDeg: Double;
  end;
const
  CK2s: array[0..6] of Double = (5.0, 10.0, 15.0, 20.0, 30.0, 45.0, 60.0);
  CK2Tags: array[0..6] of string = ('5', '10', '15', '20', '30', '45', '60');
  CWLiss: array[0..5] of TWLissCase = (
    (Tag: 'r3e_wliss_1_1_90'; Ratio: '1:1'; FSag: 0.25; FFro: 0.25; PhaseDeg: 90.0),
    (Tag: 'r3e_wliss_2_1_90'; Ratio: '2:1'; FSag: 0.50; FFro: 0.25; PhaseDeg: 90.0),
    (Tag: 'r3e_wliss_1_2_0';  Ratio: '1:2'; FSag: 0.25; FFro: 0.50; PhaseDeg:  0.0),
    (Tag: 'r3e_wliss_3_2_0';  Ratio: '3:2'; FSag: 0.375; FFro: 0.25; PhaseDeg:  0.0),
    (Tag: 'r3e_wliss_1_3_90'; Ratio: '1:3'; FSag: 0.25; FFro: 0.75; PhaseDeg: 90.0),
    (Tag: 'r3e_wliss_1_4_0';  Ratio: '1:4'; FSag: 0.25; FFro: 1.00; PhaseDeg:  0.0)
  );
var
  LSet: TSimSettings;
  LPas, LPasFro: TPassiveParams;
  LR: TResponse;
  LRefSag, LRefFro: TReference;
  LResSag, LResFro: TTrackResult;
  LWC: TWLissCase;
  LF: TextFile;
  LI, LJ, LN, LOscPeaks: Integer;
  LC, LK2, LMinDeg, LTMin, LRebDeg, LEndDeg, LMinTau, LMaxTau, LTMaxTau, LMaxExp, LPrevOm: Double;
  LPassedMin: Boolean;
  LMinFro, LMaxFro: Double;

  procedure SavePasCsv(const ATag: string; const AResp: TResponse);
  var
    LK: Integer;
  begin
    AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + ATag + '.csv');
    Rewrite(LF);
    Writeln(LF, 't_s,th_deg,tau_pas');
    for LK := 0 to AResp.Count - 1 do
      if (LK mod 2 = 0) or (LK = AResp.Count - 1) then
        Writeln(LF, F(AResp.T[LK]), ',', F(AResp.ThetaDeg[LK]), ',', F(AResp.TauPas[LK]));
    CloseFile(LF);
  end;

  procedure RunExp(AC, AK1, AK2, ALim: Double; const ASaveTag: string);
  var
    LK: Integer;
    LEx, LExpVal: Double;
  begin
    LPas := MakePassive(AC, 0.0, 0.0, False, C_FRO_STOP_WIDE, 0.0, True, AK1, AK2, ALim);
    SimulatePassive(GArm, LPas, 90.0, 0.0, LSet, LR);
    LMinDeg := LR.ThetaDeg[0];
    LTMin := 0.0;
    LMaxTau := LR.TauPas[0];
    LTMaxTau := 0.0;
    LMinTau := LR.TauPas[0];
    LMaxExp := 0.0;
    LRebDeg := -999.0;
    LPassedMin := False;
    LOscPeaks := 0;
    LPrevOm := 0.0;
    for LK := 0 to LR.Count - 1 do
    begin
      if LR.ThetaDeg[LK] < LMinDeg then
      begin
        LMinDeg := LR.ThetaDeg[LK];
        LTMin := LR.T[LK];
      end;
      if LR.TauPas[LK] > LMaxTau then
      begin
        LMaxTau := LR.TauPas[LK];
        LTMaxTau := LR.T[LK];
      end;
      if LR.TauPas[LK] < LMinTau then
        LMinTau := LR.TauPas[LK];
      LEx := EnsureRange(-AK2 * (DegToRad(LR.ThetaDeg[LK]) - DegToRad(ALim)), -60.0, 60.0);
      LExpVal := AK1 * Exp(LEx);
      if LExpVal > LMaxExp then
        LMaxExp := LExpVal;
      if (LK > 10) and (LPrevOm < 0.0) and (LR.OmegaDeg[LK] >= 0.0) then
        LPassedMin := True;
      if LPassedMin and (LR.ThetaDeg[LK] > LRebDeg) then
        LRebDeg := LR.ThetaDeg[LK];
      if (LK > 10) and (LPrevOm > 0.0) and (LR.OmegaDeg[LK] <= 0.0) then
        Inc(LOscPeaks);
      LPrevOm := LR.OmegaDeg[LK];
    end;
    LEndDeg := LR.ThetaDeg[LR.Count - 1];
    if LRebDeg < -900.0 then
      LRebDeg := LEndDeg;
    if ASaveTag <> '' then
      SavePasCsv(ASaveTag, LR);
  end;

begin
  Writeln('=== R3E: EXPONENTIAL PASSIVE FRONTAL (k2 ANALYSIS) & WIDE LISSAJOUS (ISS-192/192) ===');
  LSet := DefaultSettings;
  LSet.TEnd := 6.0;

  OpenCsv('r3e_k2_summary',
    'regime,C_Nms_rad,k1_Nm,k2_invrad,theta_lim_deg,min_deg,t_min_s,rebound_deg,end_deg,min_tau_Nm,peak_tau_Nm,t_peak_tau_s,peak_exp_Nm,osc_peaks');
  for LJ := 0 to 1 do
  begin
    if LJ = 0 then LC := 3.5 else LC := 2.0;
    for LI := 0 to High(CK2s) do
    begin
      LK2 := CK2s[LI];
      if LJ = 0 then
        RunExp(LC, C_EXP_K1_DEFAULT, LK2, C_EXP_THETALIM_DEFAULT, 'r3e_exp_c35_k' + CK2Tags[LI])
      else
        RunExp(LC, C_EXP_K1_DEFAULT, LK2, C_EXP_THETALIM_DEFAULT, 'r3e_exp_c20_k' + CK2Tags[LI]);
      if LJ = 0 then
        Writeln(GOut, 'C35,', F(LC), ',', F(C_EXP_K1_DEFAULT), ',', F(LK2), ',', F(C_EXP_THETALIM_DEFAULT), ',',
          F(LMinDeg), ',', F(LTMin), ',', F(LRebDeg), ',', F(LEndDeg), ',', F(LMinTau), ',', F(LMaxTau), ',',
          F(LTMaxTau), ',', F(LMaxExp), ',', LOscPeaks)
      else
        Writeln(GOut, 'C20,', F(LC), ',', F(C_EXP_K1_DEFAULT), ',', F(LK2), ',', F(C_EXP_THETALIM_DEFAULT), ',',
          F(LMinDeg), ',', F(LTMin), ',', F(LRebDeg), ',', F(LEndDeg), ',', F(LMinTau), ',', F(LMaxTau), ',',
          F(LTMaxTau), ',', F(LMaxExp), ',', LOscPeaks);
    end;
  end;
  CloseFile(GOut);

  { Passive 90 deg drop baselines for comparison: linear literature (C=7.23, k=30) and undamped C=0, k=0 }
  LPas := MakePassive(GPas[plFrontal].C, GPas[plFrontal].K, 0.0, False, C_FRO_STOP_WIDE);
  SimulatePassive(GArm, LPas, 90.0, 0.0, LSet, LR);
  SavePasCsv('r3e_pas_lit90', LR);
  LPas := MakePassive(0.0, 0.0, 0.0, False, C_FRO_STOP_WIDE);
  SimulatePassive(GArm, LPas, 90.0, 0.0, LSet, LR);
  SavePasCsv('r3e_pas_ck0_90', LR);

  { Wide centered active Lissajous (A_fro = 10 deg, A_sag = 30 deg, start strictly (0, 0)) }
  OpenCsv('r3e_wide_liss_summary',
    'tag,ratio,f_sag,f_fro,phase_deg,rmse_sag,rmse_fro,rmse_fro_settled,ts_fro,min_fro,max_fro,max_tau_sag,max_tau_fro');
  for LI := 0 to High(CWLiss) do
  begin
    LWC := CWLiss[LI];
    LSet := DefaultSettings;
    LSet.TEnd := 8.0;
    LSet.MaxStored := 8000;
    LRefSag := DefaultReference(plSagittal);
    LRefSag.FrequencyHz := LWC.FSag;
    LPasFro := MakePassive(GPas[plFrontal].C, GPas[plFrontal].K, 0.0, False, C_FRO_STOP_WIDE);
    LRefFro := CenteredFrontalReference(C_FRO_AMP_WIDE, LWC.PhaseDeg, LWC.FFro);
    SimulateTracking(GArm, GPas[plSagittal], LRefSag, DefaultGains(plSagittal), LSet, DefaultAdaptSettings, LResSag, 0.0);
    SimulateTracking(GArm, LPasFro, LRefFro, DefaultGains(plFrontal), LSet, DefaultAdaptSettings, LResFro, 0.0);
    LMinFro := 1.0e9;
    LMaxFro := -1.0e9;
    LN := Min(LResSag.Response.Count, LResFro.Response.Count);
    AssignFile(LF, IncludeTrailingPathDelimiter(GDir) + LWC.Tag + '.csv');
    Rewrite(LF);
    Writeln(LF, 't_s,ref_fro,ref_sag,th_fro,th_sag');
    for LJ := 0 to LN - 1 do
    begin
      if LResFro.Response.ThetaDeg[LJ] < LMinFro then LMinFro := LResFro.Response.ThetaDeg[LJ];
      if LResFro.Response.ThetaDeg[LJ] > LMaxFro then LMaxFro := LResFro.Response.ThetaDeg[LJ];
      if (LJ mod 2 = 0) or (LJ = LN - 1) then
        Writeln(LF, F(LResSag.Response.T[LJ]), ',', F(LResFro.Response.RefDeg[LJ]), ',',
          F(LResSag.Response.RefDeg[LJ]), ',', F(LResFro.Response.ThetaDeg[LJ]), ',',
          F(LResSag.Response.ThetaDeg[LJ]));
    end;
    CloseFile(LF);
    Writeln(GOut, LWC.Tag, ',', LWC.Ratio, ',', F(LWC.FSag), ',', F(LWC.FFro), ',', F(LWC.PhaseDeg), ',',
      F(LResSag.Metrics.RMSE), ',', F(LResFro.Metrics.RMSE), ',', F(LResFro.Metrics.RMSESettled), ',',
      F(LResFro.Metrics.SettlingTime), ',', F(LMinFro), ',', F(LMaxFro), ',',
      F(LResSag.Metrics.MaxAbsTau), ',', F(LResFro.Metrics.MaxAbsTau));
  end;
  CloseFile(GOut);
  Writeln('=== R3E DONE ===');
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
  Revision3;
  Revision3c;
  Revision3d;
  Revision3e;
end.

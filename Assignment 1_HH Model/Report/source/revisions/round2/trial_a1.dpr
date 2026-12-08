program trial_a1;
{
  trial_a1.dpr - Headless round-2 propagation trial suite for Assignment 1.
  Links directly against HHModel.pas (identical numerical core to Delphi) and
  writes CSV tables to Assignment 1_HH Model/Report/source/data/.
}
{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, HHModel;

const
  DATA_DIR = 'Assignment 1_HH Model' + PathDelim + 'Report' + PathDelim +
    'source' + PathDelim + 'data' + PathDelim;
  GM_UI = 0.6773;  // RoundTo(RestingConductance(DefaultHHParams), -4) as in Unit1

function FmtF(const V: Double; const Dec: Integer): string;
begin
  if IsNan(V) or IsInfinite(V) then
    Result := ''
  else
    Result := FloatToStrF(V, ffFixed, 15, Dec);
end;

procedure FindWindowPeak(const CR: TCableResult; const Node: Integer;
  const T0, T1: Double; out PeakVm, TPeak: Double);
var
  K, BestK, FirstK, LastK: Integer;
  Y0, Y1, Y2, Den, Delta, DtFrame: Double;
begin
  BestK := -1;
  FirstK := -1;
  LastK := -1;
  PeakVm := -1.0E30;
  TPeak := NaN;
  for K := 0 to CR.NSaved - 1 do
  begin
    if (CR.T[K] >= T0 - 1.0E-9) and (CR.T[K] <= T1 + 1.0E-9) then
    begin
      if FirstK < 0 then FirstK := K;
      LastK := K;
      if CR.Vm[K][Node] > PeakVm then
      begin
        PeakVm := CR.Vm[K][Node];
        BestK := K;
      end;
    end;
  end;
  if (BestK < 0) or (PeakVm <= V_REST_ABS + 0.05) then
  begin
    if BestK < 0 then PeakVm := NaN;
    Exit;
  end;
  if (BestK > FirstK) and (BestK < LastK) and (CR.NSaved > 1) then
  begin
    Y0 := CR.Vm[BestK - 1][Node];
    Y1 := CR.Vm[BestK][Node];
    Y2 := CR.Vm[BestK + 1][Node];
    Den := Y0 - 2.0 * Y1 + Y2;
    DtFrame := CR.T[BestK + 1] - CR.T[BestK];
    if Den < -1.0E-15 then
    begin
      Delta := 0.5 * (Y0 - Y2) / Den;
      if Delta < -0.5 then Delta := -0.5
      else if Delta > 0.5 then Delta := 0.5;
      TPeak := CR.T[BestK] + Delta * DtFrame;
    end
    else
      TPeak := CR.T[BestK];
  end
  else
    TPeak := CR.T[BestK];
end;

procedure WriteProfile(var F: TextFile; const CaseName: string;
  const CR: TCableResult);
var
  J: Integer;
  Amp0, Amp, Ratio, VSeg, DvDx, DxDv, DxMm, Dv: Double;
begin
  Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
  for J := 0 to CR.NNodes - 1 do
  begin
    Amp := CR.FirstPeakVm[J] - V_REST_ABS;
    if Amp0 > 1.0E-6 then Ratio := 100.0 * Amp / Amp0 else Ratio := NaN;
    if J = 0 then
    begin
      VSeg := NaN;
      DvDx := NaN;
      DxDv := NaN;
    end
    else
    begin
      VSeg := SegmentPeakVelocityMs(CR, J - 1, J);
      DxMm := (CR.X[J] - CR.X[J - 1]) * 10.0;
      Dv := CR.FirstPeakVm[J] - CR.FirstPeakVm[J - 1];
      DvDx := Dv / DxMm;
      if Abs(Dv) > 1.0E-4 then DxDv := DxMm / Abs(Dv) else DxDv := NaN;
    end;
    Writeln(F, CaseName, ',', J, ',',
      FmtF(CR.X[J] * 10.0, 3), ',',
      FmtF(CR.PeakVm[J], 4), ',',
      FmtF(CR.FirstPeakVm[J], 4), ',',
      FmtF(Amp, 4), ',',
      FmtF(Ratio, 3), ',',
      FmtF(CR.TPeak[J], 4), ',',
      FmtF(VSeg, 4), ',',
      FmtF(DvDx, 4), ',',
      FmtF(DxDv, 5), ',',
      FmtF(CR.TCross[J], 4), ',',
      FmtF(CR.LambdaCm * 10.0, 4), ',',
      FmtF(CR.D, 6), ',',
      FmtF(CR.R, 5));
  end;
end;

procedure RunCanonicalProfiles;
var
  F, FW: TextFile;
  HP: THHParams;
  St: TStimulus;
  APG: TAPGResult;
  CP: TCableParams;
  CR: TCableResult;
  W, J: Integer;
  WStart: array[0..3] of Double = (0.0, 14.0, 28.0, 42.0);
  WEnd: array[0..3] of Double = (14.0, 28.0, 42.0, 58.0);
  Pk, Tp, PrevTp, VSeg: Double;
begin
  HP := DefaultHHParams;
  St := DefaultStimulus;
  St.Kind := skStep; St.JLevel := -10.0; St.TOn := 1.0; St.TOff := 61.0;
  SimulateAPG(HP, St, 0.01, 60.0, imCoupledRK4, APG);

  AssignFile(F, DATA_DIR + 'r2_profiles.csv');
  Rewrite(F);
  Writeln(F, 'case,node,x_mm,peak_vm_mV,first_peak_mV,amp_mV,amp_ratio_pct,t_peak_ms,v_seg_ms,dv_dx_mV_mm,dx_per_dv_mm_mV,t_cross_ms,lambda_mm,D_cm2_ms,r_diff');

  { 1. Lecturer passive 2 mm FTCS }
  CP := DefaultCableParams;
  CP.RadiusUm := 5.0; CP.LengthCm := 0.2; CP.DxCm := 0.04; CP.Dt := 0.01;
  CP.TEnd := 60.0; CP.Mode := cmPassive; CP.GmPassive := GM_UI;
  CP.Scheme := csExplicitFTCS; CP.Drive := cdVoltageTrace; CP.DriveV := Copy(APG.V);
  CP.SaveEvery := 1;
  SimulateCable(HP, CP, CR);
  WriteProfile(F, 'passive_lec_2mm_ftcs', CR);

  { Also save wave 1..4 breakdown for lecturer passive 2 mm }
  AssignFile(FW, DATA_DIR + 'r2_trial1_waves.csv');
  Rewrite(FW);
  Writeln(FW, 'wave,node,x_mm,peak_vm_mV,amp_mV,t_peak_ms,v_seg_ms');
  for W := 0 to 3 do
  begin
    PrevTp := NaN;
    for J := 0 to CR.NNodes - 1 do
    begin
      FindWindowPeak(CR, J, WStart[W], WEnd[W], Pk, Tp);
      if (J > 0) and (not IsNan(PrevTp)) and (not IsNan(Tp)) and (Tp > PrevTp) then
        VSeg := 0.4 / (Tp - PrevTp)
      else
        VSeg := NaN;
      Writeln(FW, W + 1, ',', J, ',', FmtF(CR.X[J] * 10.0, 2), ',',
        FmtF(Pk, 4), ',', FmtF(Pk - V_REST_ABS, 4), ',',
        FmtF(Tp, 4), ',', FmtF(VSeg, 4));
      PrevTp := Tp;
    end;
  end;
  CloseFile(FW);

  { 2. Lecturer passive 2 mm CN fine grid h = 0.1 mm }
  CP.DxCm := 0.01; CP.TEnd := 20.0; CP.Scheme := csCrankNicolson; CP.SaveEvery := 5;
  SimulateCable(HP, CP, CR);
  WriteProfile(F, 'passive_lec_2mm_cn_fine', CR);

  { 3. Lecturer passive long cable 6 mm FTCS }
  CP.LengthCm := 0.6; CP.DxCm := 0.04; CP.TEnd := 20.0; CP.Scheme := csExplicitFTCS;
  SimulateCable(HP, CP, CR);
  WriteProfile(F, 'passive_lec_6mm_ftcs', CR);

  { 4. Lecturer active 2 mm CN fine grid h = 0.1 mm }
  CP.LengthCm := 0.2; CP.DxCm := 0.01; CP.TEnd := 20.0;
  CP.Mode := cmActiveHH; CP.Scheme := csCrankNicolson;
  SimulateCable(HP, CP, CR);
  WriteProfile(F, 'active_lec_2mm_cn', CR);

  { 5. Squid active 60 mm FTCS }
  CP := DefaultCableParams; CP.GmPassive := GM_UI; CP.SaveEvery := 5;
  SimulateCable(HP, CP, CR);
  WriteProfile(F, 'active_squid_60mm_ftcs', CR);

  { 6. Squid passive 60 mm FTCS short pulse }
  CP.Mode := cmPassive;
  SimulateCable(HP, CP, CR);
  WriteProfile(F, 'passive_squid_60mm_pulse', CR);

  { 7. Squid active subthreshold pulse (-30 uA/cm2) }
  CP := DefaultCableParams; CP.StimAmp := -30.0; CP.GmPassive := GM_UI; CP.SaveEvery := 5;
  SimulateCable(HP, CP, CR);
  WriteProfile(F, 'active_squid_subthresh', CR);

  CloseFile(F);
  Writeln('Wrote r2_profiles.csv and r2_trial1_waves.csv');
end;

procedure RunTrial1Stimulus;
const
  Amps: array[0..8] of Double = (-20, -30, -40, -50, -80, -100, -150, -300, -500);
  Ints: array[0..8] of Double = (5, 6, 8, 10, 12, 15, 20, 25, 30);
  Steps: array[0..4] of Double = (-5, -7, -10, -20, -40);
var
  FA, FF, FP: TextFile;
  HP: THHParams;
  St: TStimulus;
  APG: TAPGResult;
  CP: TCableParams;
  CR: TCableResult;
  I, PIdx: Integer;
  Amp0, AmpMid, AmpEnd, Pk15, Tp15, Pk45, Tp45, VP, FreqHz, MeanISI: Double;
  NS: Integer;
begin
  HP := DefaultHHParams;

  { 1A: Pulse amplitude sweep on active squid cable }
  AssignFile(FA, DATA_DIR + 'r2_trial1a_amp.csv');
  Rewrite(FA);
  Writeln(FA, 'stim_amp_uA_cm2,propagates,peak_x0_mV,peak_x15_mV,peak_x30_mV,peak_x45_mV,peak_x60_mV,ratio_mid_pct,v_cross_ms,v_peak_ms,tp15_ms,tp45_ms');
  for I := 0 to High(Amps) do
  begin
    CP := DefaultCableParams; CP.StimAmp := Amps[I]; CP.TEnd := 15.0; CP.SaveEvery := 10;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpMid := CR.FirstPeakVm[30] - V_REST_ABS;
    Writeln(FA, FmtF(Amps[I], 1), ',',
      Ord(not IsNan(CR.VelocityMs)), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',',
      FmtF(CR.FirstPeakVm[15], 3), ',',
      FmtF(CR.FirstPeakVm[30], 3), ',',
      FmtF(CR.FirstPeakVm[45], 3), ',',
      FmtF(CR.FirstPeakVm[60], 3), ',',
      FmtF(100.0 * AmpMid / Max(1.0E-9, Amp0), 2), ',',
      FmtF(CR.VelocityMs, 4), ',',
      FmtF(CR.PeakVelocityMs, 4), ',',
      FmtF(CR.TPeak[15], 4), ',',
      FmtF(CR.TPeak[45], 4));
  end;
  CloseFile(FA);

  { 1B: 3-pulse train frequency/interval sweep on active squid cable }
  AssignFile(FF, DATA_DIR + 'r2_trial1b_freq.csv');
  Rewrite(FF);
  Writeln(FF, 'interval_ms,freq_Hz,pulse,peak_x15_mV,tp15_ms,peak_x45_mV,tp45_ms,v_peak_ms,fired_at_x45');
  for I := 0 to High(Ints) do
  begin
    CP := DefaultCableParams;
    CP.PulseCount := 3;
    CP.PulseInterval := Ints[I];
    CP.TEnd := 2.0 * Ints[I] + 12.0;
    CP.SaveEvery := 1;
    SimulateCable(HP, CP, CR);
    FreqHz := 1000.0 / Ints[I];
    for PIdx := 0 to 2 do
    begin
      FindWindowPeak(CR, 15, PIdx * Ints[I] + 0.5, PIdx * Ints[I] + Min(Ints[I] - 0.1, 7.0), Pk15, Tp15);
      FindWindowPeak(CR, 45, PIdx * Ints[I] + 2.5, PIdx * Ints[I] + Min(Ints[I] + 2.5, 10.5), Pk45, Tp45);
      if (Pk15 > 0.0) and (Pk45 > 0.0) and (not IsNan(Tp15)) and (not IsNan(Tp45)) and (Tp45 > Tp15) then
        VP := 30.0 / (Tp45 - Tp15)
      else
        VP := NaN;
      Writeln(FF, FmtF(Ints[I], 1), ',', FmtF(FreqHz, 2), ',', PIdx + 1, ',',
        FmtF(Pk15, 3), ',', FmtF(Tp15, 4), ',',
        FmtF(Pk45, 3), ',', FmtF(Tp45, 4), ',',
        FmtF(VP, 4), ',', Ord(Pk45 > 0.0));
    end;
  end;
  CloseFile(FF);

  { 1C: APG step amplitude sweep on lecturer passive 2 mm cable }
  AssignFile(FP, DATA_DIR + 'r2_trial1c_apg_passive.csv');
  Rewrite(FP);
  Writeln(FP, 'jin_uA_cm2,apg_spikes_60ms,steady_isi_ms,steady_freq_Hz,peak_x0_mV,peak_x04_mV,peak_x08_mV,peak_x12_mV,peak_x16_mV,peak_x20_mV,amp_ret_pct,v_peak_25_75_ms,v_seg01_ms,v_seg12_ms,v_seg23_ms,v_seg34_ms,v_seg45_ms');
  for I := 0 to High(Steps) do
  begin
    St := DefaultStimulus;
    St.Kind := skStep; St.JLevel := Steps[I]; St.TOn := 1.0; St.TOff := 61.0;
    SimulateAPG(HP, St, 0.01, 60.0, imCoupledRK4, APG);
    SteadyFiring(HP, Steps[I], 0.01, 200.0, 50.0, imCoupledRK4, NS, MeanISI);
    if not IsNan(MeanISI) then FreqHz := 1000.0 / MeanISI else FreqHz := NaN;
    CP := DefaultCableParams;
    CP.RadiusUm := 5.0; CP.LengthCm := 0.2; CP.DxCm := 0.04; CP.Dt := 0.01;
    CP.TEnd := 60.0; CP.Mode := cmPassive; CP.GmPassive := GM_UI;
    CP.Scheme := csExplicitFTCS; CP.Drive := cdVoltageTrace; CP.DriveV := Copy(APG.V);
    CP.SaveEvery := 10;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpEnd := CR.FirstPeakVm[5] - V_REST_ABS;
    Writeln(FP, FmtF(Steps[I], 1), ',', Length(APG.SpikeTimes), ',',
      FmtF(MeanISI, 3), ',', FmtF(FreqHz, 2), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',',
      FmtF(CR.FirstPeakVm[1], 3), ',',
      FmtF(CR.FirstPeakVm[2], 3), ',',
      FmtF(CR.FirstPeakVm[3], 3), ',',
      FmtF(CR.FirstPeakVm[4], 3), ',',
      FmtF(CR.FirstPeakVm[5], 3), ',',
      FmtF(100.0 * AmpEnd / Amp0, 2), ',',
      FmtF(CR.PeakVelocityMs, 4), ',',
      FmtF(SegmentPeakVelocityMs(CR, 0, 1), 4), ',',
      FmtF(SegmentPeakVelocityMs(CR, 1, 2), 4), ',',
      FmtF(SegmentPeakVelocityMs(CR, 2, 3), 4), ',',
      FmtF(SegmentPeakVelocityMs(CR, 3, 4), 4), ',',
      FmtF(SegmentPeakVelocityMs(CR, 4, 5), 4));
  end;
  CloseFile(FP);
  Writeln('Wrote r2_trial1a/b/c CSVs');
end;

procedure RunTrial2GeomAndRi;
const
  RadAct: array[0..7] of Double = (1, 2, 5, 10, 25, 50, 100, 238);
  RadPas: array[0..5] of Double = (1, 2, 5, 10, 20, 50);
  Ris: array[0..3] of Double = (17.7, 35.4, 70.8, 141.6);
var
  F: TextFile;
  HP: THHParams;
  St: TStimulus;
  APG: TAPGResult;
  CP: TCableParams;
  CR: TCableResult;
  I: Integer;
  Scale, Amp0, AmpEnd: Double;
begin
  HP := DefaultHHParams;
  St := DefaultStimulus;
  St.Kind := skStep; St.JLevel := -10.0; St.TOn := 1.0; St.TOff := 61.0;
  SimulateAPG(HP, St, 0.01, 25.0, imCoupledRK4, APG);

  AssignFile(F, DATA_DIR + 'r2_trial2_geom_ri.csv');
  Rewrite(F);
  Writeln(F, 'group,radius_um,diam_um,Ri_ohm_cm,L_mm,dx_mm,ri_ohm_cm_len,cm_uF_cm,D_cm2_ms,lambda_mm,peak_start_mV,peak_mid_mV,peak_end_mV,amp_ret_pct,v_cross_ms,v_peak_ms,v_over_sqrt_a,v_times_sqrt_Ri');

  { 2A: Active HH radius sweep with geometrically matched cable length L = 6*sqrt(a/238) cm, 60 segments }
  for I := 0 to High(RadAct) do
  begin
    Scale := Sqrt(RadAct[I] / 238.0);
    CP := DefaultCableParams;
    CP.RadiusUm := RadAct[I];
    CP.LengthCm := 6.0 * Scale;
    CP.DxCm := CP.LengthCm / 60.0;
    CP.StimLengthCm := 2.0 * CP.DxCm;
    CP.Dt := 0.005;
    CP.TEnd := 12.0;
    CP.Mode := cmActiveHH;
    CP.GmPassive := GM_UI;
    CP.Scheme := csCrankNicolson;
    CP.SaveEvery := 20;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpEnd := CR.FirstPeakVm[CR.NNodes - 1] - V_REST_ABS;
    Writeln(F, 'active_radius,', FmtF(RadAct[I], 1), ',', FmtF(2.0 * RadAct[I], 1), ',',
      FmtF(CP.RiOhmCm, 2), ',', FmtF(CP.LengthCm * 10.0, 3), ',', FmtF(CP.DxCm * 10.0, 4), ',',
      FmtF(CR.RiPerLen, 1), ',', FmtF(CR.CmPerLen, 6), ',', FmtF(CR.D, 6), ',',
      FmtF(CR.LambdaCm * 10.0, 4), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',', FmtF(CR.FirstPeakVm[30], 3), ',', FmtF(CR.FirstPeakVm[60], 3), ',',
      FmtF(100.0 * AmpEnd / Amp0, 2), ',',
      FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4), ',',
      FmtF(CR.PeakVelocityMs / Sqrt(RadAct[I]), 4), ',',
      FmtF(CR.PeakVelocityMs * Sqrt(CP.RiOhmCm), 3));
  end;

  { 2B: Passive lecturer 2 mm radius sweep (CN so large a stays stable) }
  for I := 0 to High(RadPas) do
  begin
    CP := DefaultCableParams;
    CP.RadiusUm := RadPas[I];
    CP.LengthCm := 0.2; CP.DxCm := 0.04; CP.Dt := 0.01; CP.TEnd := 25.0;
    CP.Mode := cmPassive; CP.GmPassive := GM_UI;
    CP.Scheme := csCrankNicolson; CP.Drive := cdVoltageTrace; CP.DriveV := Copy(APG.V);
    CP.SaveEvery := 10;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpEnd := CR.FirstPeakVm[CR.NNodes - 1] - V_REST_ABS;
    Writeln(F, 'passive_radius,', FmtF(RadPas[I], 1), ',', FmtF(2.0 * RadPas[I], 1), ',',
      FmtF(CP.RiOhmCm, 2), ',', FmtF(CP.LengthCm * 10.0, 3), ',', FmtF(CP.DxCm * 10.0, 4), ',',
      FmtF(CR.RiPerLen, 1), ',', FmtF(CR.CmPerLen, 6), ',', FmtF(CR.D, 6), ',',
      FmtF(CR.LambdaCm * 10.0, 4), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',', FmtF(CR.FirstPeakVm[2], 3), ',', FmtF(CR.FirstPeakVm[5], 3), ',',
      FmtF(100.0 * AmpEnd / Amp0, 2), ',',
      FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4), ',',
      FmtF(CR.PeakVelocityMs / Sqrt(RadPas[I]), 4), ',',
      FmtF(CR.PeakVelocityMs * Sqrt(CP.RiOhmCm), 3));
  end;

  { 2C: Ri sweep on active squid (CN for r > 0.5 at low Ri) }
  for I := 0 to High(Ris) do
  begin
    CP := DefaultCableParams;
    CP.RiOhmCm := Ris[I]; CP.Dt := 0.005; CP.TEnd := 20.0;
    CP.GmPassive := GM_UI; CP.Scheme := csCrankNicolson; CP.SaveEvery := 20;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpEnd := CR.FirstPeakVm[CR.NNodes - 1] - V_REST_ABS;
    Writeln(F, 'active_Ri,', FmtF(CP.RadiusUm, 1), ',', FmtF(2.0 * CP.RadiusUm, 1), ',',
      FmtF(Ris[I], 2), ',', FmtF(CP.LengthCm * 10.0, 3), ',', FmtF(CP.DxCm * 10.0, 4), ',',
      FmtF(CR.RiPerLen, 1), ',', FmtF(CR.CmPerLen, 6), ',', FmtF(CR.D, 6), ',',
      FmtF(CR.LambdaCm * 10.0, 4), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',', FmtF(CR.FirstPeakVm[30], 3), ',', FmtF(CR.FirstPeakVm[60], 3), ',',
      FmtF(100.0 * AmpEnd / Amp0, 2), ',',
      FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4), ',',
      FmtF(CR.PeakVelocityMs / Sqrt(CP.RadiusUm), 4), ',',
      FmtF(CR.PeakVelocityMs * Sqrt(Ris[I]), 3));
  end;

  { 2D: Ri sweep on passive lecturer 2 mm (CN) }
  for I := 0 to High(Ris) do
  begin
    CP := DefaultCableParams;
    CP.RadiusUm := 5.0; CP.RiOhmCm := Ris[I];
    CP.LengthCm := 0.2; CP.DxCm := 0.04; CP.Dt := 0.01; CP.TEnd := 25.0;
    CP.Mode := cmPassive; CP.GmPassive := GM_UI;
    CP.Scheme := csCrankNicolson; CP.Drive := cdVoltageTrace; CP.DriveV := Copy(APG.V);
    CP.SaveEvery := 10;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpEnd := CR.FirstPeakVm[CR.NNodes - 1] - V_REST_ABS;
    Writeln(F, 'passive_Ri,', FmtF(CP.RadiusUm, 1), ',', FmtF(2.0 * CP.RadiusUm, 1), ',',
      FmtF(Ris[I], 2), ',', FmtF(CP.LengthCm * 10.0, 3), ',', FmtF(CP.DxCm * 10.0, 4), ',',
      FmtF(CR.RiPerLen, 1), ',', FmtF(CR.CmPerLen, 6), ',', FmtF(CR.D, 6), ',',
      FmtF(CR.LambdaCm * 10.0, 4), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',', FmtF(CR.FirstPeakVm[2], 3), ',', FmtF(CR.FirstPeakVm[5], 3), ',',
      FmtF(100.0 * AmpEnd / Amp0, 2), ',',
      FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4), ',',
      FmtF(CR.PeakVelocityMs / Sqrt(CP.RadiusUm), 4), ',',
      FmtF(CR.PeakVelocityMs * Sqrt(Ris[I]), 3));
  end;

  CloseFile(F);
  Writeln('Wrote r2_trial2_geom_ri.csv');
end;

procedure RunTrial3Temperature;
const
  Temps: array[0..6] of Double = (6.3, 10.0, 15.0, 18.5, 22.0, 25.0, 28.0);
var
  F: TextFile;
  HP: THHParams;
  St: TStimulus;
  APG: TAPGResult;
  CP: TCableParams;
  CR: TCableResult;
  I: Integer;
  Phi, Amp0, AmpEnd: Double;
begin
  AssignFile(F, DATA_DIR + 'r2_trial3_temp.csv');
  Rewrite(F);
  Writeln(F, 'group,temp_C,phi,dt_ms,peak_x0_mV,peak_mid_mV,peak_end_mV,amp_ret_pct,v_cross_ms,v_peak_ms,propagates');

  for I := 0 to High(Temps) do
  begin
    HP := DefaultHHParams; HP.TempC := Temps[I];
    Phi := TemperatureFactor(HP);
    { Active squid axon, fine dt = 0.0025 ms for explicit gating accuracy at high T }
    CP := DefaultCableParams; CP.Dt := 0.0025; CP.TEnd := 12.0; CP.SaveEvery := 40;
    CP.StimAmp := -200.0; CP.GmPassive := GM_UI;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpEnd := CR.FirstPeakVm[CR.NNodes - 1] - V_REST_ABS;
    Writeln(F, 'active_squid,', FmtF(Temps[I], 1), ',', FmtF(Phi, 4), ',',
      FmtF(CP.Dt, 4), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',', FmtF(CR.FirstPeakVm[30], 3), ',', FmtF(CR.FirstPeakVm[60], 3), ',',
      FmtF(100.0 * AmpEnd / Amp0, 2), ',',
      FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4), ',',
      Ord(not IsNan(CR.VelocityMs)));

    { Passive lecturer 2 mm cable driven by temperature-matched APG waveform (gm fixed) }
    St := DefaultStimulus;
    St.Kind := skStep; St.JLevel := -15.0; St.TOn := 1.0; St.TOff := 25.0;
    SimulateAPG(HP, St, 0.005, 20.0, imCoupledRK4, APG);
    CP := DefaultCableParams;
    CP.RadiusUm := 5.0; CP.LengthCm := 0.2; CP.DxCm := 0.04; CP.Dt := 0.005; CP.TEnd := 20.0;
    CP.Mode := cmPassive; CP.GmPassive := GM_UI;
    CP.Scheme := csExplicitFTCS; CP.Drive := cdVoltageTrace; CP.DriveV := Copy(APG.V);
    CP.SaveEvery := 20;
    SimulateCable(HP, CP, CR);
    Amp0 := CR.FirstPeakVm[0] - V_REST_ABS;
    AmpEnd := CR.FirstPeakVm[CR.NNodes - 1] - V_REST_ABS;
    Writeln(F, 'passive_lec_apg,', FmtF(Temps[I], 1), ',', FmtF(Phi, 4), ',',
      FmtF(CP.Dt, 4), ',',
      FmtF(CR.FirstPeakVm[0], 3), ',', FmtF(CR.FirstPeakVm[2], 3), ',', FmtF(CR.FirstPeakVm[5], 3), ',',
      FmtF(100.0 * AmpEnd / Amp0, 2), ',',
      FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4), ',',
      Ord(Length(APG.SpikeTimes) > 0));
  end;
  CloseFile(F);
  Writeln('Wrote r2_trial3_temp.csv');
end;

procedure RunTrial4NumericsAndBC;
const
  HSquid: array[0..3] of Double = (0.2, 0.1, 0.05, 0.025);
  HLec: array[0..2] of Double = (0.04, 0.02, 0.01);
  Lens: array[0..5] of Double = (0.12, 0.16, 0.20, 0.28, 0.40, 0.60);
var
  FN, FL: TextFile;
  HP: THHParams;
  St: TStimulus;
  APG: TAPGResult;
  CP: TCableParams;
  CR: TCableResult;
  I: Integer;
  Sch: TCableScheme;
  SchStr: string;
  KMax: Double;
begin
  HP := DefaultHHParams;
  St := DefaultStimulus;
  St.Kind := skStep; St.JLevel := -10.0; St.TOn := 1.0; St.TOff := 61.0;
  SimulateAPG(HP, St, 0.01, 20.0, imCoupledRK4, APG);

  AssignFile(FN, DATA_DIR + 'r2_trial4a_schemes.csv');
  Rewrite(FN);
  Writeln(FN, 'case,scheme,dx_mm,dt_ms,r_diff,k_max_ms,stable,peak_mid_mV,peak_end_mV,v_cross_ms,v_peak_ms');

  for I := 0 to High(HSquid) do
    for Sch := csExplicitFTCS to csCrankNicolson do
    begin
      if Sch = csExplicitFTCS then SchStr := 'FTCS' else SchStr := 'CN';
      CP := DefaultCableParams; CP.DxCm := HSquid[I]; CP.Dt := 0.01;
      CP.Scheme := Sch; CP.GmPassive := GM_UI; CP.SaveEvery := 20;
      SimulateCable(HP, CP, CR);
      KMax := 0.5 * Sqr(CP.DxCm) / CR.D;
      if CR.Stable then
        Writeln(FN, 'squid_active,', SchStr, ',', FmtF(HSquid[I] * 10.0, 2), ',',
          FmtF(CP.Dt, 4), ',', FmtF(CR.R, 4), ',', FmtF(KMax, 5), ',1,',
          FmtF(CR.FirstPeakVm[CR.NNodes div 2], 3), ',',
          FmtF(CR.FirstPeakVm[CR.NNodes - 1], 3), ',',
          FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4))
      else
        Writeln(FN, 'squid_active,', SchStr, ',', FmtF(HSquid[I] * 10.0, 2), ',',
          FmtF(CP.Dt, 4), ',', FmtF(CR.R, 4), ',', FmtF(KMax, 5), ',0,,,,');
    end;

  for I := 0 to High(HLec) do
    for Sch := csExplicitFTCS to csCrankNicolson do
    begin
      if Sch = csExplicitFTCS then SchStr := 'FTCS' else SchStr := 'CN';
      CP := DefaultCableParams;
      CP.RadiusUm := 5.0; CP.LengthCm := 0.2; CP.DxCm := HLec[I]; CP.Dt := 0.01; CP.TEnd := 20.0;
      CP.Mode := cmPassive; CP.GmPassive := GM_UI; CP.Scheme := Sch;
      CP.Drive := cdVoltageTrace; CP.DriveV := Copy(APG.V); CP.SaveEvery := 20;
      SimulateCable(HP, CP, CR);
      KMax := 0.5 * Sqr(CP.DxCm) / CR.D;
      if CR.Stable then
        Writeln(FN, 'lec_passive,', SchStr, ',', FmtF(HLec[I] * 10.0, 2), ',',
          FmtF(CP.Dt, 4), ',', FmtF(CR.R, 4), ',', FmtF(KMax, 5), ',1,',
          FmtF(CR.FirstPeakVm[CR.NNodes div 2], 3), ',',
          FmtF(CR.FirstPeakVm[CR.NNodes - 1], 3), ',',
          FmtF(CR.VelocityMs, 4), ',', FmtF(CR.PeakVelocityMs, 4))
      else
        Writeln(FN, 'lec_passive,', SchStr, ',', FmtF(HLec[I] * 10.0, 2), ',',
          FmtF(CP.Dt, 4), ',', FmtF(CR.R, 4), ',', FmtF(KMax, 5), ',0,,,,');
    end;
  CloseFile(FN);

  { 4B: Cable length sweep proving sealed-end velocity jump migrates with L }
  AssignFile(FL, DATA_DIR + 'r2_trial4b_length_bc.csv');
  Rewrite(FL);
  Writeln(FL, 'L_mm,L_over_lambda,n_nodes,peak_x08_mV,peak_end_mV,v_seg_04_08_ms,v_seg_penult_ms,v_seg_last_ms,v_peak_25_75_ms');
  for I := 0 to High(Lens) do
  begin
    CP := DefaultCableParams;
    CP.RadiusUm := 5.0; CP.LengthCm := Lens[I]; CP.DxCm := 0.04; CP.Dt := 0.01; CP.TEnd := 20.0;
    CP.Mode := cmPassive; CP.GmPassive := GM_UI; CP.Scheme := csExplicitFTCS;
    CP.Drive := cdVoltageTrace; CP.DriveV := Copy(APG.V); CP.SaveEvery := 20;
    SimulateCable(HP, CP, CR);
    Writeln(FL, FmtF(Lens[I] * 10.0, 2), ',', FmtF(Lens[I] / CR.LambdaCm, 3), ',',
      CR.NNodes, ',',
      FmtF(CR.FirstPeakVm[2], 3), ',',
      FmtF(CR.FirstPeakVm[CR.NNodes - 1], 3), ',',
      FmtF(SegmentPeakVelocityMs(CR, 1, 2), 4), ',',
      FmtF(SegmentPeakVelocityMs(CR, CR.NNodes - 3, CR.NNodes - 2), 4), ',',
      FmtF(SegmentPeakVelocityMs(CR, CR.NNodes - 2, CR.NNodes - 1), 4), ',',
      FmtF(CR.PeakVelocityMs, 4));
  end;
  CloseFile(FL);
  Writeln('Wrote r2_trial4a/b CSVs');
end;

begin
  FormatSettings.DecimalSeparator := '.';
  ForceDirectories(DATA_DIR);
  RunCanonicalProfiles;
  RunTrial1Stimulus;
  RunTrial2GeomAndRi;
  RunTrial3Temperature;
  RunTrial4NumericsAndBC;
  Writeln('ALL A1 ROUND-2 TRIALS COMPLETE.');
end.

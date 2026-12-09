program trial_a3;

{
  Standalone Free Pascal trial driver for Assignment 3 revision round 2.
  Calls unmodified Program/ZNModel.pas and writes CSV datasets into the
  target folder (default: ../../data, which is gitignored).

  Usage:
    fpc -O2 -Fu../../../Program -FU. -FE. trial_a3.dpr
    ./trial_a3 ../../data

  Outputs:
    r2_baseline.csv         Unified Plant 1 vs Plant 2 comparison (theta = 0.1 s)
    r2_baseline_p_long.csv  Plant 1 and Plant 2 P-only loops over 120 s
    r2_dt_theta0.csv        Time-step h sweep at theta = 0 (Ku artefact)
    r2_dt_theta01.csv       Time-step h sweep at theta = 0.1 s (Ku, Pu, M1, PID)
    r2_theta_sweep.csv      Dead-time theta sweep (0.02 to 1.00 s)
    r2_tuning_compare.csv   ZN M1/M2 vs scaled and manual PID tuning
    r2_ku_bracket.csv       P-only decay/growth ratio around Ku (0.85, 1.00, 1.10)
    r2_curve_*.csv          Time-series traces for round-2 report figures
    r2_summary.txt          Human-readable key metrics log
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}

uses
  SysUtils, Math, ZNModel;

var
  GOutDir: string;
  GLog: TextFile;

function FStr(AV: Double; const AFmt: string = '0.0000'): string;
begin
  if IsNan(AV) or IsInfinite(AV) then
    Result := 'nan'
  else
    Result := FormatFloat(AFmt, AV);
end;

function PlantNum(AP: TPlantKind): Integer;
begin
  if AP = pkPlant1 then
    Result := 1
  else
    Result := 2;
end;

procedure WriteRespCsv(const AFile: string; const AR: TResponse);
var
  LF: TextFile;
  LI: Integer;
begin
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + AFile);
  Rewrite(LF);
  Writeln(LF, 't_s,y,ydot,u');
  for LI := 0 to AR.Count - 1 do
    Writeln(LF,
      FormatFloat('0.000000', AR.T[LI]), ',',
      FormatFloat('0.000000000', AR.Y[LI]), ',',
      FormatFloat('0.000000000', AR.YDot[LI]), ',',
      FormatFloat('0.000000000', AR.U[LI]));
  CloseFile(LF);
end;

{ Compute oscillation metrics directly on stored response AR at closed-loop metrics AM.
  - OscPeaks: local maxima of y strictly exceeding y_final * (1 + 0.02) (above +2% band),
    counted up to settling time if settled (or full run otherwise).
  - OscCycles: crossings of y_final after first reach of y_final, divided by 2 (full cycles).
  - DecayRatio: (peak2 - y_final) / (peak1 - y_final) for first two peaks above y_final,
    or -1 if fewer than two peaks exist above y_final.
  - UMaxAbs: peak absolute control effort |u(t)| over the simulated run. }
procedure ExtraOscMetrics(const AR: TResponse; const AM: TMetrics;
  out AOscPeaks: Integer; out AOscCycles: Double; out ADecayRatio, AUMaxAbs: Double);
var
  LI, LCross, LPkAboveCount: Integer;
  LYf, LUpper, LTStop, LPk1, LPk2, LPrev, LCur: Double;
  LReached: Boolean;
begin
  AOscPeaks := 0;
  AOscCycles := 0.0;
  ADecayRatio := -1.0;
  AUMaxAbs := 0.0;
  if AR.Count < 3 then
    Exit;
  for LI := 0 to AR.Count - 1 do
    if Abs(AR.U[LI]) > AUMaxAbs then
      AUMaxAbs := Abs(AR.U[LI]);
  if not AM.Stable then
    Exit;
  LYf := AM.YFinal;
  LUpper := LYf + 0.02 * Abs(LYf);
  if AM.SettlingTime > 0.0 then
    LTStop := AM.SettlingTime
  else
    LTStop := AR.T[AR.Count - 1];

  LPkAboveCount := 0;
  LPk1 := 0.0;
  LPk2 := 0.0;
  for LI := 1 to AR.Count - 2 do
  begin
    if (AR.Y[LI] > AR.Y[LI - 1]) and (AR.Y[LI] >= AR.Y[LI + 1]) then
    begin
      if (AR.T[LI] <= LTStop + 1.0e-9) and (AR.Y[LI] > LUpper) then
        Inc(AOscPeaks);
      if AR.Y[LI] > LYf + 1.0e-4 then
      begin
        Inc(LPkAboveCount);
        if LPkAboveCount = 1 then
          LPk1 := AR.Y[LI]
        else if LPkAboveCount = 2 then
          LPk2 := AR.Y[LI];
      end;
    end;
  end;
  if (LPkAboveCount >= 2) and (LPk1 - LYf > 1.0e-9) then
    ADecayRatio := (LPk2 - LYf) / (LPk1 - LYf);

  LCross := 0;
  LReached := False;
  for LI := 1 to AR.Count - 1 do
  begin
    if AR.T[LI] > LTStop + 1.0e-9 then
      Break;
    LPrev := AR.Y[LI - 1] - LYf;
    LCur := AR.Y[LI] - LYf;
    if not LReached then
    begin
      if (LPrev < 0.0) and (LCur >= 0.0) then
        LReached := True;
    end
    else
    begin
      if ((LPrev < 0.0) and (LCur >= 0.0)) or ((LPrev > 0.0) and (LCur <= 0.0)) then
        Inc(LCross);
    end;
  end;
  AOscCycles := 0.5 * LCross;
end;

{ Exact continuous open-loop frequency response L(jw) = C(jw) G(jw) exp(-j w theta),
  where C(jw) = Kp + j (w Kd - Ki / w). Unwrapped phase starts at 0 (P) or -pi/2 (PI/PID). }
procedure LoopFreqResp(AP: TPlantKind; const AG: TGains; ATheta, AW: Double;
  out AMag, APhase: Double);
var
  LCRe, LCIm, LCMag, LCPh, LGMag, LGPh: Double;
begin
  LCRe := AG.Kp;
  LCIm := AW * AG.Kd - AG.Ki / AW;
  LCMag := Sqrt(Sqr(LCRe) + Sqr(LCIm));
  LCPh := ArcTan2(LCIm, LCRe);
  LGMag := TransferMagnitude(AP, AW);
  LGPh := TransferPhase(AP, AW);
  AMag := LCMag * LGMag;
  APhase := LCPh + LGPh - AW * ATheta;
end;

{ Scan log-spaced frequencies on [1e-3, 500] rad/s to extract worst-case (minimum)
  phase margin PM (deg) at gain crossings |L|=1, and gain margin GM (dB, linear)
  at phase crossings phase = -pi (first crossing above w = 1e-3). }
procedure ComputeMargins(AP: TPlantKind; const AG: TGains; ATheta: Double;
  out AWgc, APMdeg, AWpc, AGMlin, AGMdB: Double);
const
  CN = 40000;
  CWMin = 1.0e-3;
  CWMax = 500.0;
var
  LI: Integer;
  LLogMin, LLogMax, LW1, LW2, LM1, LM2, LP1, LP2: Double;
  LLo, LHi, LMid, LMm, LPhMid, LPM: Double;
  LK: Integer;
  LHasPM, LHasGM: Boolean;
begin
  AWgc := -1.0;
  APMdeg := 999.0;
  AWpc := -1.0;
  AGMlin := 1.0e9;
  AGMdB := 999.0;
  LHasPM := False;
  LHasGM := False;
  LLogMin := Ln(CWMin);
  LLogMax := Ln(CWMax);
  LW1 := CWMin;
  LoopFreqResp(AP, AG, ATheta, LW1, LM1, LP1);
  for LI := 1 to CN do
  begin
    LW2 := Exp(LLogMin + (LLogMax - LLogMin) * LI / CN);
    LoopFreqResp(AP, AG, ATheta, LW2, LM2, LP2);
    { Gain crossover |L(jw)| = 1 (downward or upward) }
    if ((LM1 - 1.0) * (LM2 - 1.0) <= 0.0) and (Abs(LM2 - LM1) > 0.0) then
    begin
      LLo := LW1;
      LHi := LW2;
      for LK := 1 to 40 do
      begin
        LMid := 0.5 * (LLo + LHi);
        LoopFreqResp(AP, AG, ATheta, LMid, LMm, LPhMid);
        if (LM1 - 1.0) * (LMm - 1.0) <= 0.0 then
          LHi := LMid
        else
          LLo := LMid;
      end;
      LMid := 0.5 * (LLo + LHi);
      LoopFreqResp(AP, AG, ATheta, LMid, LMm, LPhMid);
      LPM := (Pi + LPhMid) * 180.0 / Pi;
      if (not LHasPM) or (LPM < APMdeg) then
      begin
        LHasPM := True;
        APMdeg := LPM;
        AWgc := LMid;
      end;
    end;
    { Phase crossover angle L(jw) = -pi }
    if ((LP1 + Pi) * (LP2 + Pi) <= 0.0) and (Abs(LP2 - LP1) > 0.0) then
    begin
      LLo := LW1;
      LHi := LW2;
      for LK := 1 to 40 do
      begin
        LMid := 0.5 * (LLo + LHi);
        LoopFreqResp(AP, AG, ATheta, LMid, LMm, LPhMid);
        if (LP1 + Pi) * (LPhMid + Pi) <= 0.0 then
          LHi := LMid
        else
          LLo := LMid;
      end;
      LMid := 0.5 * (LLo + LHi);
      LoopFreqResp(AP, AG, ATheta, LMid, LMm, LPhMid);
      if (LMm > 1.0e-12) and ((not LHasGM) or (1.0 / LMm < AGMlin)) then
      begin
        LHasGM := True;
        AGMlin := 1.0 / LMm;
        AGMdB := 20.0 * Log10(AGMlin);
        AWpc := LMid;
      end;
    end;
    LW1 := LW2;
    LM1 := LM2;
    LP1 := LP2;
  end;
  if not LHasPM then
  begin
    AWgc := -1.0;
    APMdeg := 999.0;
  end;
  if not LHasGM then
  begin
    AWpc := -1.0;
    AGMlin := -1.0;
    AGMdB := 999.0;
  end;
end;

{ Compute peak-to-peak amplitude of Q3 and Q4 of a P-only response for Ku bracketing. }
procedure Q3Q4PeakToPeak(const AR: TResponse; out AP2P3, AP2P4: Double);
var
  LI, LN: Integer;
  LMin3, LMax3, LMin4, LMax4: Double;
begin
  LN := AR.Count;
  LMin3 := MaxDouble; LMax3 := -MaxDouble;
  LMin4 := MaxDouble; LMax4 := -MaxDouble;
  for LI := LN div 2 to LN - 1 do
    if LI < (3 * LN) div 4 then
    begin
      LMin3 := Min(LMin3, AR.Y[LI]);
      LMax3 := Max(LMax3, AR.Y[LI]);
    end
    else
    begin
      LMin4 := Min(LMin4, AR.Y[LI]);
      LMax4 := Max(LMax4, AR.Y[LI]);
    end;
  AP2P3 := LMax3 - LMin3;
  AP2P4 := LMax4 - LMin4;
end;

procedure RunBaseline;
var
  LF, LFL: TextFile;
  LS: TSimSettings;
  LP: TPlantKind;
  LM1: array[TPlantKind] of TMethod1Result;
  LM2: array[TPlantKind] of TMethod2Result;
  LMethod: TZNMethod;
  LC: TControllerKind;
  LTbl: TGainTable;
  LR: TClosedLoopResult;
  LOscPk: Integer;
  LOscCyc, LDR, LUMax, LWgc, LPM, LWpc, LGMlin, LGMdB: Double;
begin
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'r2_baseline.csv');
  Rewrite(LF);
  Writeln(LF, 'plant,method,controller,R,L,T,K,Ku_an,Pu_an,wu_an,Ku_sim,Pu_sim,' +
    'Kp,Ki,Kd,stable,diverged,y_final,ess,y_max,t_peak,OS_pct,tr_s,ts_s,IAE,ISE,' +
    'u_max_abs,osc_peaks_2pct,osc_cycles,decay_ratio,w_gc,PM_deg,w_pc,GM_lin,GM_dB');

  LS := DefaultSettings;
  Writeln(GLog, '=== BASELINE (theta=0.1 s, dt=0.001 s, TEnd=30 s) ===');
  for LP := pkPlant1 to pkPlant2 do
  begin
    ZNMethod1(LP, LS, LM1[LP]);
    ZNMethod2(LP, LS, LM2[LP]);
    Writeln(GLog, Format('P%d id: R=%.6f L=%.6f T=%.6f K=%.6f | Ku_an=%.6f Pu_an=%.6f wu=%.6f | Ku_sim=%.6f Pu_sim=%.6f',
      [PlantNum(LP), LM1[LP].R, LM1[LP].L, LM1[LP].T, LM1[LP].K,
       LM2[LP].Ku, LM2[LP].Pu, LM2[LP].Wu, LM2[LP].KuSim, LM2[LP].PuSim]));
    for LMethod := zmMethod1 to zmMethod2 do
    begin
      if LMethod = zmMethod1 then
        LTbl := GainsMethod1(LM1[LP].R, LM1[LP].L)
      else
        LTbl := GainsMethod2(LM2[LP].Ku, LM2[LP].Pu);
      for LC := ckP to ckPID do
      begin
        SimulateClosedLoop(LP, LTbl[LC], LS, LR);
        ExtraOscMetrics(LR.Response, LR.Metrics, LOscPk, LOscCyc, LDR, LUMax);
        ComputeMargins(LP, LTbl[LC], LS.DeadTime, LWgc, LPM, LWpc, LGMlin, LGMdB);
        Writeln(LF, Format('%d,M%d,%s,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,' +
          '%.6f,%.6f,%.6f,%d,%d,%.6f,%.6f,%.6f,%.6f,%.4f,%.6f,%.4f,%.6f,%.6f,' +
          '%.6f,%d,%.2f,%.4f,%.6f,%.4f,%.6f,%.4f,%.4f',
          [PlantNum(LP), Ord(LMethod) + 1, C_CONTROLLER_NAMES[LC],
           LM1[LP].R, LM1[LP].L, LM1[LP].T, LM1[LP].K,
           LM2[LP].Ku, LM2[LP].Pu, LM2[LP].Wu, LM2[LP].KuSim, LM2[LP].PuSim,
           LTbl[LC].Kp, LTbl[LC].Ki, LTbl[LC].Kd,
           Ord(LR.Metrics.Stable), Ord(LR.Metrics.Diverged),
           LR.Metrics.YFinal, LR.Metrics.SteadyError, LR.Metrics.YMax,
           LR.Metrics.PeakTime, LR.Metrics.Overshoot, LR.Metrics.RiseTime,
           LR.Metrics.SettlingTime, LR.Metrics.IAE, LR.Metrics.ISE,
           LUMax, LOscPk, LOscCyc, LDR, LWgc, LPM, LWpc, LGMlin, LGMdB]));
        Writeln(GLog, Format('  P%d M%d %-3s: Kp=%.4f Ki=%.4f Kd=%.4f | stab=%d OS=%.2f%% tr=%.4f ts=%.2f ess=%.4f IAE=%.4f ISE=%.4f umax=%.3f pk=%d dr=%.3f PM=%.2fdeg GM=%.2fdB',
          [PlantNum(LP), Ord(LMethod) + 1, C_CONTROLLER_NAMES[LC],
           LTbl[LC].Kp, LTbl[LC].Ki, LTbl[LC].Kd,
           Ord(LR.Metrics.Stable), LR.Metrics.Overshoot, LR.Metrics.RiseTime,
           LR.Metrics.SettlingTime, LR.Metrics.SteadyError, LR.Metrics.IAE, LR.Metrics.ISE,
           LUMax, LOscPk, LDR, LPM, LGMdB]));
      end;
    end;
  end;
  CloseFile(LF);

  { Extended 120 s run for Plant 1 P-only settling time check }
  AssignFile(LFL, IncludeTrailingPathDelimiter(GOutDir) + 'r2_baseline_p_long.csv');
  Rewrite(LFL);
  Writeln(LFL, 'plant,method,Kp,TEnd,y_final,ess,OS_pct,tr_s,ts_s,osc_peaks_2pct,decay_ratio');
  LS := DefaultSettings;
  LS.TEnd := 120.0;
  for LP := pkPlant1 to pkPlant2 do
    for LMethod := zmMethod1 to zmMethod2 do
    begin
      if LMethod = zmMethod1 then
        LTbl := GainsMethod1(LM1[LP].R, LM1[LP].L)
      else
        LTbl := GainsMethod2(LM2[LP].Ku, LM2[LP].Pu);
      SimulateClosedLoop(LP, LTbl[ckP], LS, LR);
      ExtraOscMetrics(LR.Response, LR.Metrics, LOscPk, LOscCyc, LDR, LUMax);
      Writeln(LFL, Format('%d,M%d,%.6f,%.1f,%.6f,%.6f,%.4f,%.6f,%.4f,%d,%.4f',
        [PlantNum(LP), Ord(LMethod) + 1, LTbl[ckP].Kp, LS.TEnd,
         LR.Metrics.YFinal, LR.Metrics.SteadyError, LR.Metrics.Overshoot,
         LR.Metrics.RiseTime, LR.Metrics.SettlingTime, LOscPk, LDR]));
      Writeln(GLog, Format('  Long120 P%d M%d P: yf=%.5f ess=%.5f ts=%.2f s pk=%d dr=%.4f',
        [PlantNum(LP), Ord(LMethod) + 1, LR.Metrics.YFinal, LR.Metrics.SteadyError,
         LR.Metrics.SettlingTime, LOscPk, LDR]));
    end;
  CloseFile(LFL);
end;

procedure RunKuBracket;
const
  CFacP1: array[0..3] of Double = (0.85, 1.00, 1.10, -1.0);
  CFacP2: array[0..3] of Double = (0.90, 1.00, 1.05, -1.0);
  CTags: array[0..3] of string = ('low', 'sim', 'high', 'an');
var
  LF: TextFile;
  LS: TSimSettings;
  LP: TPlantKind;
  LI: Integer;
  LM2: TMethod2Result;
  LFac, LKp, LMeasPu, LP2P3, LP2P4, LRatio: Double;
  LResp: TResponse;
  LGrows: Boolean;
begin
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'r2_ku_bracket.csv');
  Rewrite(LF);
  Writeln(LF, 'plant,tag,factor_vs_kusim,Kp,Ku_an,Ku_sim,Pu_an,Pu_meas,p2p_q3,p2p_q4,ratio_q4_q3,grows');
  LS := DefaultSettings;
  LS.TEnd := 40.0;
  Writeln(GLog, '=== KU BRACKET (theta=0.1 s, TEnd=40 s, referenced to Ku_sim plus Ku_an) ===');
  for LP := pkPlant1 to pkPlant2 do
  begin
    ZNMethod2(LP, LS, LM2);
    for LI := 0 to 3 do
    begin
      if LP = pkPlant1 then
        LFac := CFacP1[LI]
      else
        LFac := CFacP2[LI];
      if LFac < 0.0 then
      begin
        LKp := LM2.Ku;
        LFac := LM2.Ku / LM2.KuSim;
      end
      else
        LKp := LFac * LM2.KuSim;
      LMeasPu := SimulatePLoop(LP, LS, LKp, LResp);
      LGrows := PLoopGrows(LP, LS, LKp);
      Q3Q4PeakToPeak(LResp, LP2P3, LP2P4);
      if LP2P3 > 1.0e-12 then
        LRatio := LP2P4 / LP2P3
      else
        LRatio := 0.0;
      Writeln(LF, Format('%d,%s,%.5f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%d',
        [PlantNum(LP), CTags[LI], LFac, LKp, LM2.Ku, LM2.KuSim, LM2.Pu,
         LMeasPu, LP2P3, LP2P4, LRatio, Ord(LGrows)]));
      if LI <= 2 then
        WriteRespCsv(Format('r2_curve_ku_p%d_%s.csv', [PlantNum(LP), CTags[LI]]), LResp);
      Writeln(GLog, Format('  P%d %-4s (%.4fxKu_sim, Kp=%.4f): Pu_meas=%.4f s, Q3=%.4f, Q4=%.4f, Q4/Q3=%.4f, grows=%d',
        [PlantNum(LP), CTags[LI], LFac, LKp, LMeasPu, LP2P3, LP2P4, LRatio, Ord(LGrows)]));
    end;
  end;
  CloseFile(LF);
end;

procedure RunDtSweep;
const
  CDts: array[0..8] of Double = (0.0005, 0.001, 0.002, 0.005, 0.01, 0.015, 0.02, 0.03, 0.05);
var
  LF0, LF1: TextFile;
  LS: TSimSettings;
  LP: TPlantKind;
  LI, LBufSteps, LOscPk: Integer;
  LM1: TMethod1Result;
  LM2: TMethod2Result;
  LKuAn, LPuAn, LWuAn, LKuZOH, LPuZOH, LWuZOH, LDelayEff: Double;
  LG2: TGainTable;
  LCL: TClosedLoopResult;
  LOscCyc, LDR, LUMax: Double;
  LDtTag: string;
begin
  { A1: theta = 0 (numerical artefact) }
  AssignFile(LF0, IncludeTrailingPathDelimiter(GOutDir) + 'r2_dt_theta0.csv');
  Rewrite(LF0);
  Writeln(LF0, 'plant,h_s,sim_found,Ku_sim,Ku_times_h,Pu_sim,Pu_over_h');
  Writeln(GLog, '=== TRIAL A1: TIME STEP h SWEEP AT theta = 0 ===');
  for LP := pkPlant1 to pkPlant2 do
    for LI := 0 to High(CDts) do
    begin
      LS := DefaultSettings;
      LS.DeadTime := 0.0;
      LS.Dt := CDts[LI];
      ZNMethod2(LP, LS, LM2);
      Writeln(LF0, Format('%d,%.4f,%d,%.6f,%.6f,%.6f,%.2f',
        [PlantNum(LP), LS.Dt, Ord(LM2.SimFound), LM2.KuSim,
         LM2.KuSim * LS.Dt, LM2.PuSim, LM2.PuSim / LS.Dt]));
      Writeln(GLog, Format('  P%d h=%.4f s: Ku_sim=%.3f (Ku*h=%.4f), Pu_sim=%.4f s (%.1f steps)',
        [PlantNum(LP), LS.Dt, LM2.KuSim, LM2.KuSim * LS.Dt, LM2.PuSim, LM2.PuSim / LS.Dt]));
    end;
  CloseFile(LF0);

  { A2: theta = 0.1 s (effect of h on M1, M2 Ku/Pu, delay rounding, ZOH h/2, and fixed M2 PID) }
  AssignFile(LF1, IncludeTrailingPathDelimiter(GOutDir) + 'r2_dt_theta01.csv');
  Rewrite(LF1);
  Writeln(LF1, 'plant,h_s,buf_steps,theta_quant,R_m1,L_m1,T_m1,Ku_an,Pu_an,Ku_zoh,Pu_zoh,' +
    'Ku_sim,Pu_sim,Ku_err_pct,Pu_err_pct,Pu_over_h,' +
    'pid_stable,pid_diverged,pid_OS_pct,pid_tr_s,pid_ts_s,pid_ess,pid_IAE,pid_ISE,pid_umax,pid_osc_pk');
  Writeln(GLog, '=== TRIAL A2: TIME STEP h SWEEP AT theta = 0.1 s ===');
  for LP := pkPlant1 to pkPlant2 do
  begin
    CriticalGainAnalytic(LP, 0.1, LKuAn, LPuAn, LWuAn);
    LG2 := GainsMethod2(LKuAn, LPuAn);
    for LI := 0 to High(CDts) do
    begin
      LS := DefaultSettings;
      LS.DeadTime := 0.1;
      LS.Dt := CDts[LI];
      LBufSteps := Round(LS.DeadTime / LS.Dt);
      LDelayEff := LBufSteps * LS.Dt;
      CriticalGainAnalytic(LP, LDelayEff + 0.5 * LS.Dt, LKuZOH, LPuZOH, LWuZOH);
      ZNMethod1(LP, LS, LM1);
      ZNMethod2(LP, LS, LM2);
      SimulateClosedLoop(LP, LG2[ckPID], LS, LCL);
      ExtraOscMetrics(LCL.Response, LCL.Metrics, LOscPk, LOscCyc, LDR, LUMax);
      Writeln(LF1, Format('%d,%.4f,%d,%.4f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,' +
        '%.6f,%.6f,%.4f,%.4f,%.2f,%d,%d,%.4f,%.6f,%.4f,%.6f,%.6f,%.6f,%.6f,%d',
        [PlantNum(LP), LS.Dt, LBufSteps, LDelayEff,
         LM1.R, LM1.L, LM1.T, LKuAn, LPuAn, LKuZOH, LPuZOH,
         LM2.KuSim, LM2.PuSim,
         (LM2.KuSim / LKuAn - 1.0) * 100.0, (LM2.PuSim / LPuAn - 1.0) * 100.0,
         LM2.PuSim / LS.Dt,
         Ord(LCL.Metrics.Stable), Ord(LCL.Metrics.Diverged),
         LCL.Metrics.Overshoot, LCL.Metrics.RiseTime, LCL.Metrics.SettlingTime,
         LCL.Metrics.SteadyError, LCL.Metrics.IAE, LCL.Metrics.ISE, LUMax, LOscPk]));
      Writeln(GLog, Format('  P%d h=%.4f (N=%d, tq=%.3f): Ku_sim=%.4f (%.2f%% vs an, zoh=%.4f), Pu_sim=%.4f (%.2f%%), PID stab=%d OS=%.2f%% ts=%.2f IAE=%.4f',
        [PlantNum(LP), LS.Dt, LBufSteps, LDelayEff,
         LM2.KuSim, (LM2.KuSim / LKuAn - 1.0) * 100.0, LKuZOH,
         LM2.PuSim, (LM2.PuSim / LPuAn - 1.0) * 100.0,
         Ord(LCL.Metrics.Stable), LCL.Metrics.Overshoot, LCL.Metrics.SettlingTime, LCL.Metrics.IAE]));
      if (Abs(LS.Dt - 0.001) < 1e-6) or (Abs(LS.Dt - 0.01) < 1e-6) or
         (Abs(LS.Dt - 0.02) < 1e-6) or (Abs(LS.Dt - 0.05) < 1e-6) then
      begin
        LDtTag := StringReplace(FormatFloat('0.000', LS.Dt), '.', '', [rfReplaceAll]);
        WriteRespCsv(Format('r2_curve_dt_p%d_h%s.csv', [PlantNum(LP), LDtTag]), LCL.Response);
      end;
    end;
  end;
  CloseFile(LF1);
end;

procedure RunThetaSweep;
const
  CThetas: array[0..6] of Double = (0.02, 0.05, 0.10, 0.20, 0.30, 0.50, 1.00);
var
  LF: TextFile;
  LS: TSimSettings;
  LP: TPlantKind;
  LI, LPk1, LPk2: Integer;
  LM1: TMethod1Result;
  LKu, LPu, LWu: Double;
  LG1, LG2: TGainTable;
  LR1, LR2, LPI1, LPI2: TClosedLoopResult;
  LCyc1, LDR1, LU1, LCyc2, LDR2, LU2: Double;
  LWgc1, LPM1, LWpc1, LGM1, LGMdB1: Double;
  LWgc2, LPM2, LWpc2, LGM2, LGMdB2: Double;
  LThTag: string;
begin
  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'r2_theta_sweep.csv');
  Rewrite(LF);
  Writeln(LF, 'plant,theta_s,R,L,T,L_over_T,Ku_an,Pu_an,wu_an,' +
    'm1_pi_stab,m2_pi_stab,' +
    'm1_Kp,m1_Ki,m1_Kd,m1_stab,m1_OS,m1_tr,m1_ts,m1_ess,m1_IAE,m1_umax,m1_pk,m1_PM,m1_GM_dB,' +
    'm2_Kp,m2_Ki,m2_Kd,m2_stab,m2_OS,m2_tr,m2_ts,m2_ess,m2_IAE,m2_umax,m2_pk,m2_PM,m2_GM_dB');
  Writeln(GLog, '=== TRIAL B: DEAD TIME theta SWEEP (dt=0.001 s, TEnd=60 s) ===');
  for LP := pkPlant1 to pkPlant2 do
    for LI := 0 to High(CThetas) do
    begin
      LS := DefaultSettings;
      LS.DeadTime := CThetas[LI];
      LS.TEnd := 60.0;
      ZNMethod1(LP, LS, LM1);
      CriticalGainAnalytic(LP, LS.DeadTime, LKu, LPu, LWu);
      LG1 := GainsMethod1(LM1.R, LM1.L);
      LG2 := GainsMethod2(LKu, LPu);
      SimulateClosedLoop(LP, LG1[ckPI], LS, LPI1);
      SimulateClosedLoop(LP, LG2[ckPI], LS, LPI2);
      SimulateClosedLoop(LP, LG1[ckPID], LS, LR1);
      SimulateClosedLoop(LP, LG2[ckPID], LS, LR2);
      ExtraOscMetrics(LR1.Response, LR1.Metrics, LPk1, LCyc1, LDR1, LU1);
      ExtraOscMetrics(LR2.Response, LR2.Metrics, LPk2, LCyc2, LDR2, LU2);
      ComputeMargins(LP, LG1[ckPID], LS.DeadTime, LWgc1, LPM1, LWpc1, LGM1, LGMdB1);
      ComputeMargins(LP, LG2[ckPID], LS.DeadTime, LWgc2, LPM2, LWpc2, LGM2, LGMdB2);
      Writeln(LF, Format('%d,%.2f,%.6f,%.6f,%.6f,%.4f,%.6f,%.6f,%.6f,%d,%d,' +
        '%.4f,%.4f,%.4f,%d,%.2f,%.4f,%.2f,%.5f,%.4f,%.3f,%d,%.2f,%.2f,' +
        '%.4f,%.4f,%.4f,%d,%.2f,%.4f,%.2f,%.5f,%.4f,%.3f,%d,%.2f,%.2f',
        [PlantNum(LP), LS.DeadTime, LM1.R, LM1.L, LM1.T, LM1.L / LM1.T,
         LKu, LPu, LWu, Ord(LPI1.Metrics.Stable), Ord(LPI2.Metrics.Stable),
         LG1[ckPID].Kp, LG1[ckPID].Ki, LG1[ckPID].Kd, Ord(LR1.Metrics.Stable),
         LR1.Metrics.Overshoot, LR1.Metrics.RiseTime, LR1.Metrics.SettlingTime,
         LR1.Metrics.SteadyError, LR1.Metrics.IAE, LU1, LPk1, LPM1, LGMdB1,
         LG2[ckPID].Kp, LG2[ckPID].Ki, LG2[ckPID].Kd, Ord(LR2.Metrics.Stable),
         LR2.Metrics.Overshoot, LR2.Metrics.RiseTime, LR2.Metrics.SettlingTime,
         LR2.Metrics.SteadyError, LR2.Metrics.IAE, LU2, LPk2, LPM2, LGMdB2]));
      Writeln(GLog, Format('  P%d th=%.2f L/T=%.3f Ku=%.3f Pu=%.3f PI(M1=%d,M2=%d) | M1 PID: stab=%d OS=%.1f%% ts=%.2f PM=%.1f | M2 PID: stab=%d OS=%.1f%% ts=%.2f PM=%.1f',
        [PlantNum(LP), LS.DeadTime, LM1.L / LM1.T, LKu, LPu,
         Ord(LPI1.Metrics.Stable), Ord(LPI2.Metrics.Stable),
         Ord(LR1.Metrics.Stable), LR1.Metrics.Overshoot, LR1.Metrics.SettlingTime, LPM1,
         Ord(LR2.Metrics.Stable), LR2.Metrics.Overshoot, LR2.Metrics.SettlingTime, LPM2]));
      if (Abs(LS.DeadTime - 0.05) < 1e-6) or (Abs(LS.DeadTime - 0.10) < 1e-6) or
         (Abs(LS.DeadTime - 0.20) < 1e-6) or (Abs(LS.DeadTime - 0.50) < 1e-6) then
      begin
        LThTag := StringReplace(FormatFloat('0.00', LS.DeadTime), '.', '', [rfReplaceAll]);
        WriteRespCsv(Format('r2_curve_th_p%d_m2_%s.csv', [PlantNum(LP), LThTag]), LR2.Response);
      end;
    end;
  CloseFile(LF);
end;

procedure RunTuningCompare;
type
  TTuneSpec = record
    Plant: TPlantKind;
    Tag: string;
    LabelText: string;
    Kp, Ki, Kd: Double;
    SaveCurve: Boolean;
  end;
var
  LF: TextFile;
  LS: TSimSettings;
  LM1: array[TPlantKind] of TMethod1Result;
  LKu1, LPu1, LWu1, LKu2, LPu2, LWu2: Double;
  LG1_1, LG2_1, LG1_2, LG2_2: TGainTable;
  LSpecs: array[0..11] of TTuneSpec;
  LI, LPk: Integer;
  LG: TGains;
  LR: TClosedLoopResult;
  LCyc, LDR, LUMax, LWgc, LPM, LWpc, LGM, LGMdB: Double;

  procedure SetSpec(AIdx: Integer; AP: TPlantKind; const ATag, ALab: string;
    AKp, AKi, AKd: Double; ASave: Boolean);
  begin
    LSpecs[AIdx].Plant := AP;
    LSpecs[AIdx].Tag := ATag;
    LSpecs[AIdx].LabelText := ALab;
    LSpecs[AIdx].Kp := AKp;
    LSpecs[AIdx].Ki := AKi;
    LSpecs[AIdx].Kd := AKd;
    LSpecs[AIdx].SaveCurve := ASave;
  end;

begin
  LS := DefaultSettings;
  ZNMethod1(pkPlant1, LS, LM1[pkPlant1]);
  ZNMethod1(pkPlant2, LS, LM1[pkPlant2]);
  CriticalGainAnalytic(pkPlant1, 0.1, LKu1, LPu1, LWu1);
  CriticalGainAnalytic(pkPlant2, 0.1, LKu2, LPu2, LWu2);
  LG1_1 := GainsMethod1(LM1[pkPlant1].R, LM1[pkPlant1].L);
  LG2_1 := GainsMethod2(LKu1, LPu1);
  LG1_2 := GainsMethod1(LM1[pkPlant2].R, LM1[pkPlant2].L);
  LG2_2 := GainsMethod2(LKu2, LPu2);

  { Plant 1 tuning cases }
  SetSpec(0, pkPlant1, 'p1_zn1', 'ZN Method 1 (classic)',
    LG1_1[ckPID].Kp, LG1_1[ckPID].Ki, LG1_1[ckPID].Kd, True);
  SetSpec(1, pkPlant1, 'p1_zn2', 'ZN Method 2 (classic)',
    LG2_1[ckPID].Kp, LG2_1[ckPID].Ki, LG2_1[ckPID].Kd, True);
  SetSpec(2, pkPlant1, 'p1_zn2_so', 'Modified ZN (some OS: 0.33 Ku)',
    0.33 * LKu1, 0.66 * LKu1 / LPu1, 0.11 * LKu1 * LPu1, True);
  SetSpec(3, pkPlant1, 'p1_zn2_no', 'Modified ZN (no OS: 0.20 Ku)',
    0.20 * LKu1, 0.40 * LKu1 / LPu1, (0.20 / 3.0) * LKu1 * LPu1, True);
  SetSpec(4, pkPlant1, 'p1_man_bal', 'Manual A (balanced fast-damped)',
    1.80, 1.00, 1.20, True);
  SetSpec(5, pkPlant1, 'p1_man_low', 'Manual B (overdamped / low OS)',
    1.20, 0.65, 1.35, True);

  { Plant 2 tuning cases (including high-Kd relative-degree-1 edge case) }
  SetSpec(6, pkPlant2, 'p2_zn1', 'ZN Method 1 (classic)',
    LG1_2[ckPID].Kp, LG1_2[ckPID].Ki, LG1_2[ckPID].Kd, True);
  SetSpec(7, pkPlant2, 'p2_zn2', 'ZN Method 2 (classic)',
    LG2_2[ckPID].Kp, LG2_2[ckPID].Ki, LG2_2[ckPID].Kd, True);
  SetSpec(8, pkPlant2, 'p2_zn2_so', 'Modified ZN (some OS: 0.33 Ku)',
    0.33 * LKu2, 0.66 * LKu2 / LPu2, 0.11 * LKu2 * LPu2, True);
  SetSpec(9, pkPlant2, 'p2_man_bal', 'Manual A (balanced low-OS)',
    1.80, 4.20, 0.08, True);
  SetSpec(10, pkPlant2, 'p2_man_low', 'Manual B (minimal OS)',
    1.00, 1.80, 0.02, True);
  SetSpec(11, pkPlant2, 'p2_high_kd', 'Edge case (high Kd = 0.55 > 0.5)',
    LG2_2[ckPID].Kp, LG2_2[ckPID].Ki, 0.55, False);

  AssignFile(LF, IncludeTrailingPathDelimiter(GOutDir) + 'r2_tuning_compare.csv');
  Rewrite(LF);
  Writeln(LF, 'plant,tag,label,Kp,Ki,Kd,stable,diverged,OS_pct,tr_s,ts_s,ess,IAE,ISE,' +
    'u_max_abs,osc_peaks_2pct,osc_cycles,decay_ratio,PM_deg,GM_dB');
  Writeln(GLog, '=== TRIAL C: ZN VS MODIFIED ZN & MANUAL TUNING (theta=0.1 s, dt=0.001 s) ===');
  for LI := 0 to High(LSpecs) do
  begin
    LG.Kp := LSpecs[LI].Kp;
    LG.Ki := LSpecs[LI].Ki;
    LG.Kd := LSpecs[LI].Kd;
    SimulateClosedLoop(LSpecs[LI].Plant, LG, LS, LR);
    ExtraOscMetrics(LR.Response, LR.Metrics, LPk, LCyc, LDR, LUMax);
    ComputeMargins(LSpecs[LI].Plant, LG, LS.DeadTime, LWgc, LPM, LWpc, LGM, LGMdB);
    Writeln(LF, Format('%d,%s,"%s",%.4f,%.4f,%.4f,%d,%d,%.2f,%.4f,%.2f,%.5f,%.4f,%.4f,%.3f,%d,%.2f,%.4f,%.2f,%.2f',
      [PlantNum(LSpecs[LI].Plant), LSpecs[LI].Tag, LSpecs[LI].LabelText,
       LG.Kp, LG.Ki, LG.Kd, Ord(LR.Metrics.Stable), Ord(LR.Metrics.Diverged),
       LR.Metrics.Overshoot, LR.Metrics.RiseTime, LR.Metrics.SettlingTime,
       LR.Metrics.SteadyError, LR.Metrics.IAE, LR.Metrics.ISE,
       LUMax, LPk, LCyc, LDR, LPM, LGMdB]));
    Writeln(GLog, Format('  P%d %-32s Kp=%.3f Ki=%.3f Kd=%.3f | stab=%d OS=%.1f%% tr=%.3f ts=%.2f ess=%.4f IAE=%.3f umax=%.2f pk=%d PM=%.1fdeg GM=%.1fdB',
      [PlantNum(LSpecs[LI].Plant), LSpecs[LI].LabelText, LG.Kp, LG.Ki, LG.Kd,
       Ord(LR.Metrics.Stable), LR.Metrics.Overshoot, LR.Metrics.RiseTime,
       LR.Metrics.SettlingTime, LR.Metrics.SteadyError, LR.Metrics.IAE,
       LUMax, LPk, LPM, LGMdB]));
    if LSpecs[LI].SaveCurve then
      WriteRespCsv('r2_curve_tune_' + LSpecs[LI].Tag + '.csv', LR.Response);
  end;
  CloseFile(LF);
end;

begin
  FormatSettings.DecimalSeparator := '.';
  if ParamCount >= 1 then
    GOutDir := ParamStr(1)
  else
    GOutDir := '../../data';
  ForceDirectories(GOutDir);
  AssignFile(GLog, IncludeTrailingPathDelimiter(GOutDir) + 'r2_summary.txt');
  Rewrite(GLog);
  try
    RunBaseline;
    RunKuBracket;
    RunDtSweep;
    RunThetaSweep;
    RunTuningCompare;
    Writeln(GLog, 'DONE.');
  finally
    CloseFile(GLog);
  end;
  Writeln('trial_a3 completed -> ', GOutDir);
end.

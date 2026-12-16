program TestHH;
{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}
{$APPTYPE CONSOLE}
uses SysUtils, Math, HHModel;
var
  P: THHParams; St: TStimulus; R: TAPGResult; I, NS: Integer; ISI, Th, Th0: Double;
  CP: TCableParams; CR: TCableResult; DC: TCableDelayCurves; DxSw: TDoubleArray;
  Js: array[0..7] of Double = (-2,-3,-5,-7,-10,-20,-40,-100);
  Iv: array[0..8] of Double = (2,4,6,8,10,12,15,20,30); Pk, SumDt: Double; M: TIntegrator; M2: TCableScheme; K: Integer;
begin
  FormatSettings.DecimalSeparator := '.';
  P := DefaultHHParams;
  Writeln('gm_rest=', RestingConductance(P):0:4);
  Writeln('ExpRatio(0)=', ExpRatio(0):0:6, ' ExpRatio(1e-5)=', ExpRatio(1e-5):0:8, ' alpha_m(-25)=', ComputeRates(-25,1).Am:0:6, ' alpha_n(-10)=', ComputeRates(-10,1).An:0:6);
  for M := imCoupledRK4 to imLecturerRK4 do
  begin
    Writeln('--- method ', Ord(M));
    for I := 0 to 7 do
    begin
      St := DefaultStimulus; St.Kind := skStep; St.JLevel := Js[I]; St.TOn := 1; St.TOff := 1000;
      SimulateAPG(P, St, 0.01, 100, M, R);
      Write('J=', Js[I]:0:0, ' spikes=', Length(R.SpikeTimes));
      if Length(R.SpikeTimes) > 1 then Write(' lastISI=', R.SpikeTimes[High(R.SpikeTimes)]-R.SpikeTimes[High(R.SpikeTimes)-1]:0:3);
      if Length(R.SpikePeaks) > 0 then Write(' peak1=', R.SpikePeaks[0]:0:2, ' t1=', R.SpikeTimes[0]:0:2);
      Writeln;
    end;
    St.Kind := skLecturerStaircase; SimulateAPG(P, St, 0.01, 61, M, R);
    Write('staircase spikes:'); for I := 0 to High(R.SpikeTimes) do Write(' ', R.SpikeTimes[I]:0:2); Writeln;
  end;
  Th0 := SinglePulseThreshold(P, -1, 0.5, 500, 0.01, imCoupledRK4);
  Writeln('single pulse threshold (0.5ms) = ', Th0:0:3);
  for I := 0 to 8 do
  begin
    Th := SecondPulseThreshold(P, -40, 0.5, Iv[I], 500, 0.01, imCoupledRK4);
    SecondSpikeOccurs(P, -40, -40, 0.5, Iv[I], 0.01, imCoupledRK4, Pk);
    Writeln('interval ', Iv[I]:0:1, ' thr2=', Th:0:3, ' peak2(J2=-40)=', Pk:0:2);
  end;
  for I := 0 to 7 do begin SteadyFiring(P, Js[I], 0.01, 200, 50, imCoupledRK4, NS, ISI); Writeln('steady J=',Js[I]:0:0,' n=',NS,' ISI=',ISI:0:3); end;
  CP := DefaultCableParams; SimulateCable(P, CP, CR);
  Writeln('cable active: D=',CR.D:0:4,' r=',CR.R:0:4,' N=',CR.NNodes,' frames=',CR.NSaved,' vel=',CR.VelocityMs:0:3,' lambda=',CR.LambdaCm:0:4, ' peak0=',CR.PeakVm[0]:0:1,' peakMid=',CR.PeakVm[CR.NNodes div 2]:0:1, ' tc15=',CR.TCross[15]:0:3,' tc45=',CR.TCross[45]:0:3);
  CP.Mode := cmPassive; SimulateCable(P, CP, CR);
  Writeln('cable passive: vel=',CR.VelocityMs:0:3,' peak0=',CR.PeakVm[0]:0:2,' p5=',CR.PeakVm[5]:0:2,' p10=',CR.PeakVm[10]:0:2,' p15=',CR.PeakVm[15]:0:2);
  CP := DefaultCableParams; CP.DxCm := 0.05; SimulateCable(P, CP, CR); Writeln('dx=0.05 stable=', CR.Stable, ' r=', CR.R:0:3);
  CP.Dt := 0.0025; SimulateCable(P, CP, CR); Writeln('dx=0.05 dt=0.0025 vel=', CR.VelocityMs:0:3);
  CP := DefaultCableParams; P.TempC := 18.5; CP.Dt := 0.005; SimulateCable(P, CP, CR); Writeln('T=18.5 vel=', CR.VelocityMs:0:3);
  { session 8: Crank-Nicolson, current-pulse train, APG waveform at x = 0 }
  P := DefaultHHParams;
  CP := DefaultCableParams; CP.Scheme := csCrankNicolson; SimulateCable(P, CP, CR);
  Writeln('CN squid: stable=', CR.Stable, ' vel=', CR.VelocityMs:0:3, ' peakMid=', CR.PeakVm[CR.NNodes div 2]:0:2);
  CP.DxCm := 0.05; SimulateCable(P, CP, CR);
  Writeln('CN squid dx=0.05 dt=0.01: r=', CR.R:0:3, ' stable=', CR.Stable, ' vel=', CR.VelocityMs:0:3);
  CP := DefaultCableParams; CP.PulseCount := 3; CP.PulseInterval := 15; CP.TEnd := 45; SimulateCable(P, CP, CR);
  Writeln('pulse train x3: frames=', CR.NSaved, ' vel=', CR.VelocityMs:0:3, ' last frame Vm(mid)=', CR.Vm[CR.NSaved - 1][CR.NNodes div 2]:0:2);
  St := DefaultStimulus; St.Kind := skStep; St.JLevel := -10; St.TOn := 1; St.TOff := 61;
  SimulateAPG(P, St, 0.01, 60, imCoupledRK4, R);
  CP := DefaultCableParams; CP.RadiusUm := 5; CP.LengthCm := 0.2; CP.DxCm := 0.04; CP.Dt := 0.01; CP.TEnd := 60;
  CP.Mode := cmPassive; CP.Drive := cdVoltageTrace; CP.DriveV := Copy(R.V);
  for M2 := csExplicitFTCS to csCrankNicolson do
  begin
    CP.Scheme := M2; SimulateCable(P, CP, CR);
    Write('lecturer passive APG drive scheme ', Ord(M2), ': r=', CR.R:0:4, ' lambda(mm)=', 10 * CR.LambdaCm:0:3, ' peaks');
    for I := 0 to CR.NNodes - 1 do Write(' ', CR.PeakVm[I]:0:1);
    Writeln;
  end;
  CP.Mode := cmActiveHH; CP.Scheme := csCrankNicolson; CP.DxCm := 0.01; SimulateCable(P, CP, CR);
  Writeln('lecturer active APG drive CN dx=0.1mm (r>0.5): vel=', CR.VelocityMs:0:3, ' peakEnd=', CR.PeakVm[CR.NNodes - 1]:0:2);
  { round 2 (ISS-120): first-wave parabolic peak time and peak-arrival velocity }
  P := DefaultHHParams;
  CP := DefaultCableParams; SimulateCable(P, CP, CR);
  Writeln('r2 squid active peakVel=', CR.PeakVelocityMs:0:3, ' tp15=', CR.TPeak[15]:0:4, ' tp45=', CR.TPeak[45]:0:4);
  CP.PulseCount := 3; CP.PulseInterval := 15; CP.TEnd := 45; SimulateCable(P, CP, CR);
  Writeln('r2 squid pulse x3 peakVel=', CR.PeakVelocityMs:0:3, ' tp15=', CR.TPeak[15]:0:4, ' tp45=', CR.TPeak[45]:0:4, ' firstPk15=', CR.FirstPeakVm[15]:0:2, ' maxPk15=', CR.PeakVm[15]:0:2);
  St := DefaultStimulus; St.Kind := skStep; St.JLevel := -10; St.TOn := 1; St.TOff := 61;
  SimulateAPG(P, St, 0.01, 60, imCoupledRK4, R);
  CP := DefaultCableParams; CP.RadiusUm := 5; CP.LengthCm := 0.2; CP.DxCm := 0.04; CP.Dt := 0.01; CP.TEnd := 60;
  CP.Mode := cmPassive; CP.Drive := cdVoltageTrace; CP.DriveV := Copy(R.V); CP.Scheme := csExplicitFTCS;
  SimulateCable(P, CP, CR);
  Write('r2 lecturer passive peakVel=', CR.PeakVelocityMs:0:3, ' tpeaks');
  for I := 0 to CR.NNodes - 1 do Write(' ', CR.TPeak[I]:0:4);
  Write(' vsegs');
  for I := 0 to CR.NNodes - 2 do Write(' ', SegmentPeakVelocityMs(CR, I, I + 1):0:3);
  Writeln;
  CP.LengthCm := 0.6; CP.TEnd := 20; SimulateCable(P, CP, CR);
  Write('r2 lecturer passive L6mm peakVel=', CR.PeakVelocityMs:0:3, ' vsegs0_4');
  for I := 0 to 4 do Write(' ', SegmentPeakVelocityMs(CR, I, I + 1):0:3);
  Writeln;
  { round 2c (ISS-125): multi-dx sweep divisors and delay/velocity curve helpers }
  DxSw := ChooseCableDxSweepMm(2.0, 0.4, csExplicitFTCS);
  Write('r2c sweep lec ftcs:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(2.0, 0.4, csCrankNicolson);
  Write('r2c sweep lec cn:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(60.0, 1.0, csExplicitFTCS);
  Write('r2c sweep squid ftcs:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(60.0, 1.0, csCrankNicolson);
  Write('r2c sweep squid cn:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;

  { Lecturer passive 2 mm exact-divisor dx sweep (FTCS + CN 0.10 mm) }
  P := DefaultHHParams;
  St := DefaultStimulus; St.Kind := skStep; St.JLevel := -10; St.TOn := 1; St.TOff := 61;
  SimulateAPG(P, St, 0.01, 20, imCoupledRK4, R);
  DxSw := ChooseCableDxSweepMm(2.0, 0.4, csCrankNicolson);
  for K := 0 to High(DxSw) do
  begin
    CP := DefaultCableParams; CP.RadiusUm := 5; CP.LengthCm := 0.2; CP.DxCm := DxSw[K] / 10.0;
    CP.Dt := 0.01; CP.TEnd := 20; CP.Mode := cmPassive; CP.Drive := cdVoltageTrace;
    CP.DriveV := Copy(R.V); CP.SaveEvery := 2000;
    if DxSw[K] < 0.15 then CP.Scheme := csCrankNicolson else CP.Scheme := csExplicitFTCS;
    SimulateCable(P, CP, CR);
    BuildCableDelayCurves(CR, DC);
    SumDt := 0.0;
    for I := 0 to DC.NSegments - 1 do SumDt := SumDt + DC.DtSegMs[I];
    Writeln('r2c lec dx=', DxSw[K]:0:2, ' scheme=', Ord(CP.Scheme), ' N=', CR.NNodes,
      ' r=', CR.R:0:4, ' peakVel=', CR.PeakVelocityMs:0:3,
      ' dtEnd=', DC.DtSegMs[DC.NSegments - 1]:0:4,
      ' dtTot=', DC.DtCumMs[DC.NNodes - 1]:0:4,
      ' sumDt=', SumDt:0:4,
      ' vEnd=', DC.VSegMs[DC.NSegments - 1]:0:3,
      ' ret=', DC.RetentionEndPct:0:2);
  end;

  { Squid active 60 mm exact-divisor dx sweep (FTCS + CN 0.50 mm) }
  DxSw := ChooseCableDxSweepMm(60.0, 1.0, csCrankNicolson);
  for K := 0 to High(DxSw) do
  begin
    CP := DefaultCableParams; CP.DxCm := DxSw[K] / 10.0; CP.SaveEvery := 1200;
    if DxSw[K] < 0.75 then CP.Scheme := csCrankNicolson else CP.Scheme := csExplicitFTCS;
    SimulateCable(P, CP, CR);
    BuildCableDelayCurves(CR, DC);
    SumDt := 0.0;
    for I := 0 to DC.NSegments - 1 do SumDt := SumDt + DC.DtSegMs[I];
    Writeln('r2c squid dx=', DxSw[K]:0:2, ' scheme=', Ord(CP.Scheme), ' N=', CR.NNodes,
      ' r=', CR.R:0:4, ' peakVel=', CR.PeakVelocityMs:0:3,
      ' dtEnd=', DC.DtSegMs[DC.NSegments - 1]:0:4,
      ' dtTot=', DC.DtCumMs[DC.NNodes - 1]:0:4,
      ' sumDt=', SumDt:0:4,
      ' vEnd=', DC.VSegMs[DC.NSegments - 1]:0:3,
      ' ret=', DC.RetentionEndPct:0:2);
  end;

  { round 2d (ISS-126): passive 5 mm / 50 mm exact-divisor sweeps and 50 mm probe nodes }
  DxSw := ChooseCableDxSweepMm(5.0, 0.5, csExplicitFTCS);
  Write('r2d sweep len5 ftcs:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(5.0, 0.5, csCrankNicolson);
  Write('r2d sweep len5 cn:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(50.0, 1.0, csExplicitFTCS);
  Write('r2d sweep len50 ftcs:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(50.0, 1.0, csCrankNicolson);
  Write('r2d sweep len50 cn:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;

  P := DefaultHHParams;
  St := DefaultStimulus; St.Kind := skStep; St.JLevel := -10; St.TOn := 1; St.TOff := 61;
  SimulateAPG(P, St, 0.01, 20, imCoupledRK4, R);
  CP := DefaultCableParams; CP.RadiusUm := 238; CP.LengthCm := 5.0; CP.DxCm := 0.1;
  CP.Dt := 0.01; CP.TEnd := 20; CP.Mode := cmPassive; CP.Drive := cdVoltageTrace;
  CP.DriveV := Copy(R.V); CP.Scheme := csExplicitFTCS; CP.SaveEvery := 2000;
  SimulateCable(P, CP, CR);
  BuildCableDelayCurves(CR, DC);
  Writeln('r2d passive50 summary: r=', CR.R:0:4, ' lambda=', 10.0 * CR.LambdaCm:0:3,
    ' peakVel=', CR.PeakVelocityMs:0:3, ' dtTot=', DC.DtCumMs[DC.NNodes - 1]:0:4,
    ' ret=', DC.RetentionEndPct:0:4);
  for K := 0 to 6 do
  begin
    if K = 0 then I := 0
    else if K = 1 then I := 1
    else I := (K - 1) * 10;
    Writeln('r2d passive50 probe x=', DC.XCumMm[I]:0:1,
      ' Vpeak=', DC.FirstPeakVm[I]:0:3,
      ' amp=', DC.FirstPeakVm[I] - V_REST_ABS:0:3,
      ' tpeak=', DC.TPeakMs[I]:0:4,
      ' dtcum=', DC.DtCumMs[I]:0:4);
  end;

  { round 2f (ISS-128): passive 10 mm (26 nodes) and 20 mm (51 nodes) exact-divisor sweeps }
  DxSw := ChooseCableDxSweepMm(10.0, 0.4, csExplicitFTCS);
  Write('r2f sweep len10 ftcs:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(10.0, 0.4, csCrankNicolson);
  Write('r2f sweep len10 cn:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(20.0, 0.4, csExplicitFTCS);
  Write('r2f sweep len20 ftcs:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;
  DxSw := ChooseCableDxSweepMm(20.0, 0.4, csCrankNicolson);
  Write('r2f sweep len20 cn:'); for I := 0 to High(DxSw) do Write(' ', DxSw[I]:0:2); Writeln;

  CP := DefaultCableParams; CP.RadiusUm := 50; CP.LengthCm := 1.0; CP.DxCm := 0.04;
  CP.Dt := 0.01; CP.TEnd := 20; CP.Mode := cmPassive; CP.Drive := cdVoltageTrace;
  CP.DriveV := Copy(R.V); CP.Scheme := csExplicitFTCS; CP.SaveEvery := 2000;
  SimulateCable(P, CP, CR);
  BuildCableDelayCurves(CR, DC);
  SumDt := 0.0;
  for I := 0 to DC.NSegments - 1 do SumDt := SumDt + DC.DtSegMs[I];
  Writeln('r2f passive10 summary: N=', CR.NNodes, ' r=', CR.R:0:4,
    ' lambda=', 10.0 * CR.LambdaCm:0:3, ' peakVel=', CR.PeakVelocityMs:0:3,
    ' dtEnd=', DC.DtSegMs[DC.NSegments - 1]:0:4,
    ' dtTot=', DC.DtCumMs[DC.NNodes - 1]:0:4,
    ' sumDt=', SumDt:0:4, ' ret=', DC.RetentionEndPct:0:2);
  for K := 0 to 5 do
  begin
    I := K * 5;
    Writeln('r2f passive10 probe x=', DC.XCumMm[I]:0:1,
      ' Vpeak=', DC.FirstPeakVm[I]:0:3,
      ' amp=', DC.FirstPeakVm[I] - V_REST_ABS:0:3,
      ' tpeak=', DC.TPeakMs[I]:0:4,
      ' dtcum=', DC.DtCumMs[I]:0:4);
  end;
end.

unit KneeModel;

{
  KneeModel.pas - Numerical core of the knee joint parameter
  identification program (Biocybernetics Assignment 5).

  Author : Jeremia Christ Immanuel Manalu (5023231017)

  The unit contains no user-interface code, so it is compiled and tested
  with Free Pascal in CI (Verification/TestKnee.dpr).

  Model (report Chapter I)
    The shank and foot swing about the knee as one rigid body. The knee
    angle theta is measured from the horizontal, which coincides with the
    fixed horizontal thigh in the seated pendulum test (ISS-160). Thus
    theta = theta_clin: 0 deg is full extension, theta > 0 is flexion
    (90 deg = hanging straight down), and theta < 0 is hyperextension
    (shank lifted above horizontal). The vertical-referenced angle of
    earlier programs is theta_v = 90 deg - theta.

      I theta'' = m g lc cos(theta) + tau_p                        (1.3)
      tau_p = -c theta' + k1 exp(-k2 (theta - phi1))
                        + k3 exp( k4 (theta - phi2))               (1.4)

    tau_p is the passive joint torque written exactly as on the sheet.
    With theta from the horizontal, k3 must come out negative: the term
    resists flexion beyond phi2 (report Section 2.4). An optional rigid
    inelastic hyperextension stop (theta >= HyperStopDeg, default -5 deg)
    and an optional physiological bound k1 >= 0 guard against runaway
    hyperextension near full extension (ISS-161).

  Identification (Least Squared Error)
    e_k = theta_data(t_k) - theta_model(t_k)
    J = 1/2 sum e_k^2  (= 1/2 sum V_k, where V_k = e_k^2)
    dJ/dp_i = -sum e_k s_i(t_k),  s_i = d theta / d p_i
    p_i <- p_i - mu(k) D_i dJ/dp_i,  mu(k) = mu0 / (1 + k / tau)

    The sensitivities s_i are integrated with the same RK4 steps as the
    state (forward sensitivity equations), so the gradient is exact for
    the discretised model. D_i is 1 (plain gradient descent) or the
    inverse of sum s_i^2 (diagonal scaling, default). Identification can
    also stop as soon as RMSE <= TargetRmseDeg when TargetRmseDeg > 0
    (ISS-162).

  Guards
    Every exponential is evaluated through SafeExp (argument limited to
    +/- C_EXP_LIMIT). A simulation stops with Ok = False when theta or
    theta' leave the plausible range or a value is not finite; the
    identification then rejects the trial step and halves mu0. No
    floating point exception leaves this unit.
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}

interface

uses
  SysUtils, Math;

const
  C_NPAR = 7;
  C_PAR_C = 0;
  C_PAR_K1 = 1;
  C_PAR_K2 = 2;
  C_PAR_K3 = 3;
  C_PAR_K4 = 4;
  C_PAR_PHI1 = 5;
  C_PAR_PHI2 = 6;
  C_NSTATE = 2 + 2 * C_NPAR;      { theta, omega, s_i, v_i }
  C_EXP_LIMIT = 60.0;             { |argument| of exp, e^60 = 1.1e26 }
  C_THETA_LIMIT = 10.0;           { rad, about 573 deg }
  C_OMEGA_LIMIT = 1000.0;         { rad/s }
  C_DEFAULT_SAMPLES = 256;        { 12 s at 21.33 Hz, inside every trial }
  C_DEFAULT_SUBSTEPS = 4;
  C_DEFAULT_RELEASE_OFFSET = 8;   { samples after release (~0.375 s) to skip examiner hand transient (ISS-169) }
  C_DEFAULT_HYPER_STOP_DEG = -5.0; { deg, physiological hyperextension stop (ISS-161) }
  C_TORQUE_MIN_DEG = -15.0;        { deg, lower bound of static torque curve (ISS-160) }
  C_TORQUE_MAX_DEG = 130.0;        { deg, upper bound of static torque curve }
  { keys of the input table and of the parameter file }
  C_PARAM_KEYS: array [0 .. C_NPAR - 1] of string = ('c (N m s/rad)', 'k1 (N m)', 'k2 (1/rad)', 'k3 (N m)',
    'k4 (1/rad)', 'phi1 (deg)', 'phi2 (deg)');
  C_FILE_KEY_BW = 'Body weight BW (kg)';
  C_FILE_KEY_BH = 'Body height BH (cm)';

type
  TVector = array of Double;
  { c (N m s/rad), k1 (N m), k2 (1/rad), k3 (N m), k4 (1/rad),
    phi1 (rad), phi2 (rad) }
  TParams = array [0 .. C_NPAR - 1] of Double;
  TParamMask = array [0 .. C_NPAR - 1] of Boolean;
  TState = array [0 .. C_NSTATE - 1] of Double;

  TKneeData = record
    FileName: string;
    T: TVector;           { time (s) }
    ThetaDeg: TVector;    { knee angle from the horizontal (deg) }
    Count: Integer;
    Skipped: Integer;     { lines that were not two numbers }
    Period: Double;       { mean sampling period (s) }
  end;

  { One pendulum trial: the leg is held near full extension and released.
    Release is the start sample of the fitted window (release index plus
    optional ReleaseOffset). When ReleaseOffset > 0, Omega0 is estimated by
    a central finite difference from the data (ISS-169). }
  TTrial = record
    Release: Integer;
    Count: Integer;
    TRelease: Double;
    Theta0: Double;       { rad }
    Omega0: Double;       { rad/s }
  end;

  TTrialArray = array of TTrial;

  { Foot and leg segment (Winter): mass 0.061 BW, length knee to ankle
    0.246 BH, centre of mass 0.606 L from the knee, radius of gyration
    about the knee 0.735 L. Thigh and foot sizes are used by the 3D view
    only. }
  TAnthro = record
    BodyMass: Double;     { kg }
    BodyHeight: Double;   { m }
    Gravity: Double;      { m/s^2 }
    Mass: Double;         { kg }
    Length: Double;       { m }
    Lc: Double;           { m }
    Inertia: Double;      { kg m^2 about the knee }
    GravTorque: Double;   { m g lc (N m) }
    ThighLength: Double;  { m, 0.245 BH }
    FootLength: Double;   { m, 0.152 BH }
    FootHeight: Double;   { m, 0.039 BH }
  end;

  TVec3 = record
    X, Y, Z: Double;
  end;

  { Points of the leg for the 3D view (m). x points forward along the
    extended leg, y up, z to the side; the knee is the origin and the
    thigh lies on the bench along -x. Every point follows from theta and
    the anthropometry, so the picture is the model of Equation 1.3. }
  TKneePose = record
    ThetaDeg: Double;
    Hip, Knee, Ankle, Heel, Toe, Com: TVec3;
    ShankDir: TVec3;      { (cos theta, -sin theta, 0) }
    FootDir: TVec3;       { (sin theta, cos theta, 0), foot at 90 deg to the shank }
  end;

  TSimResult = record
    Ok: Boolean;
    Msg: string;
    Count: Integer;       { samples requested }
    Done: Integer;        { samples computed (Count when Ok) }
    Theta: TVector;       { rad }
    Omega: TVector;       { rad/s }
    Tau: TVector;         { passive torque (N m) }
    Sens: array [0 .. C_NPAR - 1] of TVector;  { d theta / d p_i }
    Clamped: Integer;     { exponentials that hit the limit }
    Contacts: Integer;    { sub-steps that hit the hyperextension stop (ISS-161) }
  end;

  TSimArray = array of TSimResult;

  TEvaluation = record
    Ok: Boolean;
    Msg: string;
    J: Double;            { 1/2 sum e^2 (rad^2) }
    RmseDeg: Double;
    MaxAbsDeg: Double;
    Samples: Integer;
    Grad: TParams;        { dJ/dp_i }
    Hess: TParams;        { sum s_i^2, diagonal of the Gauss-Newton matrix }
    Clamped: Integer;
    Contacts: Integer;    { total sub-steps that hit the hyperextension stop }
    TrialRmseDeg: TVector; { per-trial RMSE in deg (ISS-191) }
    Sims: TSimArray;      { one per trial }
  end;

  TIdentSettings = record
    Mu0: Double;          { adaptation coefficient at k = 0 }
    Tau: Double;          { decay constant of mu(k) (iterations) }
    MaxIter: Integer;     { 0 = unlimited (Target RMSE or manual Stop); > 0 = cap }
    RelTol: Double;       { plateau threshold: (J_old - J_new) / J_old < RelTol ... }
    Patience: Integer;    { ... in this many accepted iterations in a row }
    Scaled: Boolean;      { D_i = 1 / sum s_i^2 instead of 1 }
    StepCap: Double;      { |dp_i| <= StepCap max(|p_i|, floor_i) }
    TargetRmseDeg: Double; { stop when RMSE <= TargetRmseDeg, 0 = disabled (ISS-162) }
    StopOnPlateau: Boolean; { True = stop on calm/stall; False = warn and keep running (ISS-169) }
    NonNegK1: Boolean;    { enforce k1 >= 0 extension-resisting bound (ISS-161) }
    HasHyperStop: Boolean; { enforce rigid inelastic hyperextension stop (ISS-161) }
    HyperStopDeg: Double; { hyperextension limit in deg, <= 0 (ISS-161) }
  end;

  TIdentStatus = (isRunning, isConverged, isTargetReached, isMaxIter, isStalled, isStopped, isFailed);

  TTextLines = array of string;

  { Content of a parameter file (Save parameters / Load parameters). phi1
    and phi2 are stored in the file in deg and held here in rad. }
  TParamFile = record
    Params: TParams;
    Found: TParamMask;    { parameters present in the file }
    HasBody: Boolean;     { body weight and height present }
    BodyMass: Double;     { kg }
    BodyHeightCm: Double; { cm }
    EarlierKeys: Boolean; { keys of the earlier student programs (phase_1, phase_2) }
  end;

  TKneeIdentifier = class
  private
    FData: TKneeData;
    FTrials: TTrialArray;
    FAnthro: TAnthro;
    FMask: TParamMask;
    FSubSteps: Integer;
    FSet: TIdentSettings;
    FParams: TParams;
    FEval: TEvaluation;
    FIter: Integer;
    FAccepted: Integer;
    FRejected: Integer;
    FCalm: Integer;
    FMuScale: Double;
    FMu: Double;
    FStatus: TIdentStatus;
    FMsg: string;
    FPlateauReached: Boolean;
    FPlateauIter: Integer;
    FPlateauMsg: string;
    FHistJ: TVector;
    FHistRmse: TVector;
    FHistMu: TVector;
    FHistP: array [0 .. C_NPAR - 1] of TVector;
    procedure Record_;
  public
    constructor Create(const AData: TKneeData; const ATrials: TTrialArray; const AAnthro: TAnthro;
      const AParams: TParams; const AMask: TParamMask; ASubSteps: Integer; const ASettings: TIdentSettings);
    { One iteration: a trial step that is accepted when J does not grow,
      otherwise rejected with mu0 halved. Returns True while running. }
    function Step: Boolean;
    procedure Stop(const AReason: string);
    property Params: TParams read FParams;
    property Eval: TEvaluation read FEval;
    property Iter: Integer read FIter;
    property Accepted: Integer read FAccepted;
    property Rejected: Integer read FRejected;
    property Calm: Integer read FCalm;
    property Mu: Double read FMu;
    property MuScale: Double read FMuScale;
    property Settings: TIdentSettings read FSet;
    property Status: TIdentStatus read FStatus;
    property Msg: string read FMsg;
    property PlateauReached: Boolean read FPlateauReached;
    property PlateauIter: Integer read FPlateauIter;
    property PlateauMsg: string read FPlateauMsg;
    property HistJ: TVector read FHistJ;
    property HistRmse: TVector read FHistRmse;
    property HistMu: TVector read FHistMu;
    function HistParam(AIndex: Integer): TVector;
  end;

{ Formatting }
function Fs: TFormatSettings;
function FmtG(AValue: Double; ADigits: Integer = 15): string;
function FmtF(AValue: Double; const AFormat: string): string;

{ Data }
function LoadKneeData(const AFileName: string; out AData: TKneeData; out AMsg: string): Boolean;
function DetectTrials(const AData: TKneeData; AMaxSamples: Integer; AReleaseOffset: Integer = 0): TTrialArray;

{ Model }
function MakeAnthro(ABodyMass, ABodyHeightCm, AGravity: Double): TAnthro;
function DefaultParams: TParams;
function DefaultMask: TParamMask;
function DefaultIdentSettings: TIdentSettings;
function ParamName(AIndex: Integer): string;
function ParamUnit(AIndex: Integer): string;
function SafeExp(AX: Double; var AClamped: Integer): Double;
procedure TorqueParts(ATheta, AOmega: Double; const AP: TParams; out ADamp, AExt, AFlex: Double);
function PassiveTorque(ATheta, AOmega: Double; const AP: TParams; var AClamped: Integer): Double;
function ClinicalAngleDeg(AThetaDeg: Double): Double;
function VerticalAngleDeg(AThetaDeg: Double): Double;
function AngleRegionText(AThetaDeg: Double): string;
function ApplyHyperStop(AHasStop: Boolean; AStopRad: Double; var ATheta, AOmega: Double): Boolean;
function Simulate(const AAnthro: TAnthro; const AP: TParams; ATheta0, AOmega0, APeriod: Double;
  ACount, ASubSteps: Integer; AWithSens: Boolean; AHasStop: Boolean = False;
  AStopDeg: Double = C_DEFAULT_HYPER_STOP_DEG): TSimResult;
function Evaluate(const AData: TKneeData; const ATrials: TTrialArray; const AAnthro: TAnthro;
  const AP: TParams; ASubSteps: Integer; AWithSens: Boolean; AHasStop: Boolean = False;
  AStopDeg: Double = C_DEFAULT_HYPER_STOP_DEG): TEvaluation;
function MechanicalEnergy(const AAnthro: TAnthro; ATheta, AOmega: Double): Double;
function KneePose(const AAnthro: TAnthro; ATheta: Double): TKneePose;
function StaticEquilibrium(const AAnthro: TAnthro; const AP: TParams; out ATheta: Double): Boolean;
function StatusText(AStatus: TIdentStatus): string;

{ Parameter file: one "key=value" line per value, lines starting with #
  or ; are comments. ParamFileLines writes the keys of C_PARAM_KEYS
  (phi in deg) and the subject; ParseParamFile also accepts the short
  names (c, k1 .. k4, phi1, phi2), the keys of the earlier student
  programs (C, phase_1, phase_2, both in deg) and ',' as decimal
  separator. Keys that are missing keep the value of AStart. }
function ParamFileLines(const AP: TParams; ABodyMass, ABodyHeightCm: Double;
  const AComments: array of string): TTextLines;
function ParseParamFile(const ALines: TTextLines; const AStart: TParams; out AFile: TParamFile;
  out AMsg: string): Boolean;

{ Real-time run: index of the sample reached after AElapsed seconds of wall
  clock at ASpeed times the real speed, at most ACount. }
function PassSampleIndex(AElapsed, ASpeed, APeriod: Double; ACount: Integer): Integer;

implementation

function Fs: TFormatSettings;
begin
{$IFDEF FPC}
  Result := DefaultFormatSettings;
{$ELSE}
  Result := TFormatSettings.Invariant;
{$ENDIF}
  Result.DecimalSeparator := '.';
  Result.ThousandSeparator := ',';
end;

function FmtG(AValue: Double; ADigits: Integer): string;
var
  LP, LExp: Integer;
  LMant: string;
begin
  if IsNan(AValue) then
    Exit('NaN');
  if IsInfinite(AValue) then
  begin
    if AValue > 0 then
      Exit('Inf');
    Exit('-Inf');
  end;
  Result := FloatToStrF(AValue, ffGeneral, ADigits, 0, Fs);
  LP := Pos('E', Result);
  if LP > 0 then
  begin
    LMant := Copy(Result, 1, LP - 1);
    LExp := StrToInt(Copy(Result, LP + 1, MaxInt));
    Result := LMant + 'E' + IntToStr(LExp);
  end;
end;

function FmtF(AValue: Double; const AFormat: string): string;
begin
  if IsNan(AValue) or IsInfinite(AValue) then
    Exit(FmtG(AValue));
  Result := FormatFloat(AFormat, AValue, Fs);
end;

function Finite(AX: Double): Boolean;
begin
  Result := not (IsNan(AX) or IsInfinite(AX));
end;

{ Data }

{ Two numbers per line (time in s, angle in deg), separated by tabs or
  spaces. A comma is read as the decimal point when the line has no dot.
  Lines that are not two numbers (headers, blank lines) are counted and
  skipped. }
function LoadKneeData(const AFileName: string; out AData: TKneeData; out AMsg: string): Boolean;
var
  LF: TextFile;
  LLine, LA, LB: string;
  LP, LN: Integer;
  LT, LY: Double;
begin
  Result := False;
  AData.FileName := AFileName;
  AData.T := nil;
  AData.ThetaDeg := nil;
  AData.Count := 0;
  AData.Skipped := 0;
  AData.Period := 0.0;
  AMsg := '';
  if not FileExists(AFileName) then
  begin
    AMsg := 'File not found: ' + AFileName;
    Exit;
  end;
  LN := 0;
  SetLength(AData.T, 4096);
  SetLength(AData.ThetaDeg, 4096);
  AssignFile(LF, AFileName);
  try
    Reset(LF);
    try
      while not Eof(LF) do
      begin
        Readln(LF, LLine);
        LLine := Trim(StringReplace(LLine, #9, ' ', [rfReplaceAll]));
        if (Pos('.', LLine) = 0) and (Pos(',', LLine) > 0) then
          LLine := StringReplace(LLine, ',', '.', [rfReplaceAll]);
        LP := Pos(' ', LLine);
        if LP = 0 then
        begin
          if LLine <> '' then
            Inc(AData.Skipped);
          Continue;
        end;
        LA := Trim(Copy(LLine, 1, LP - 1));
        LB := Trim(Copy(LLine, LP + 1, MaxInt));
        LP := Pos(' ', LB);
        if LP > 0 then
          LB := Copy(LB, 1, LP - 1);
        if not (TryStrToFloat(LA, LT, Fs) and TryStrToFloat(LB, LY, Fs)) or not Finite(LT) or
          not Finite(LY) then
        begin
          Inc(AData.Skipped);
          Continue;
        end;
        if (LN > 0) and (LT <= AData.T[LN - 1]) then
        begin
          AMsg := 'Time does not increase at line ' + IntToStr(LN + AData.Skipped + 1) + ' (t = ' +
            FmtG(LT, 8) + ' s).';
          Exit;
        end;
        if LN >= Length(AData.T) then
        begin
          SetLength(AData.T, 2 * LN);
          SetLength(AData.ThetaDeg, 2 * LN);
        end;
        AData.T[LN] := LT;
        AData.ThetaDeg[LN] := LY;
        Inc(LN);
      end;
    finally
      CloseFile(LF);
    end;
  except
    on E: Exception do
    begin
      AMsg := 'The file could not be read: ' + E.Message;
      Exit;
    end;
  end;
  SetLength(AData.T, LN);
  SetLength(AData.ThetaDeg, LN);
  AData.Count := LN;
  if LN < 20 then
  begin
    AMsg := 'The file has only ' + IntToStr(LN) + ' data lines (time and angle).';
    Exit;
  end;
  AData.Period := (AData.T[LN - 1] - AData.T[0]) / (LN - 1);
  Result := True;
end;

{ A release is the last sample of a plateau near full extension (five
  samples below 20 deg that change by less than 1 deg per sample) before
  a rise of more than 1 deg per sample. A trial ends after AMaxSamples
  samples, at the next release, or when the leg is lifted again (angle
  below 50 deg more than 6 s after the release). }
function DetectTrials(const AData: TKneeData; AMaxSamples: Integer; AReleaseOffset: Integer): TTrialArray;
const
  CLow = 20.0;
  CRise = 1.0;
  CLift = 50.0;
  CQuiet = 128;
var
  LI, LJ, LN, LStart, LEnd, LOff: Integer;
  LPlateau: Boolean;
  LRel: array of Integer;
  LY: TVector;
begin
  Result := nil;
  LY := AData.ThetaDeg;
  LRel := nil;
  LOff := Max(0, AReleaseOffset);
  LI := 5;
  while LI < AData.Count - 1 do
  begin
    LPlateau := (LY[LI] < CLow) and (LY[LI + 1] - LY[LI] > CRise) and (LY[LI] - LY[LI - 1] <= CRise);
    if LPlateau then
      for LJ := LI - 5 to LI - 1 do
        if (LY[LJ] >= CLow) or (Abs(LY[LJ + 1] - LY[LJ]) > CRise) then
          LPlateau := False;
    if LPlateau then
    begin
      SetLength(LRel, Length(LRel) + 1);
      LRel[High(LRel)] := LI;
      Inc(LI, CQuiet);
    end
    else
      Inc(LI);
  end;
  SetLength(Result, Length(LRel));
  for LI := 0 to High(LRel) do
  begin
    LEnd := Min(AData.Count, LRel[LI] + AMaxSamples);
    if LI < High(LRel) then
      LEnd := Min(LEnd, LRel[LI + 1]);
    for LJ := LRel[LI] + CQuiet to LEnd - 1 do
      if LY[LJ] < CLift then
      begin
        LEnd := LJ;
        Break;
      end;
    LStart := LRel[LI];
    if (LOff > 0) and (LEnd - LRel[LI] > 20) then
      LStart := Min(LRel[LI] + LOff, LEnd - 20);
    LN := LEnd - LStart;
    Result[LI].Release := LStart;
    Result[LI].Count := LN;
    Result[LI].TRelease := AData.T[LStart];
    Result[LI].Theta0 := DegToRad(LY[LStart]);
    if (LStart > LRel[LI]) and (LStart > 0) and (LStart < AData.Count - 1) and
      (AData.T[LStart + 1] > AData.T[LStart - 1]) then
      Result[LI].Omega0 := DegToRad(LY[LStart + 1] - LY[LStart - 1]) / (AData.T[LStart + 1] - AData.T[LStart - 1])
    else
      Result[LI].Omega0 := 0.0;
  end;
end;

{ Model }

function MakeAnthro(ABodyMass, ABodyHeightCm, AGravity: Double): TAnthro;
begin
  Result.BodyMass := ABodyMass;
  Result.BodyHeight := ABodyHeightCm / 100.0;
  Result.Gravity := AGravity;
  Result.Mass := 0.061 * ABodyMass;
  Result.Length := 0.246 * Result.BodyHeight;
  Result.Lc := 0.606 * Result.Length;
  Result.Inertia := Result.Mass * Sqr(0.735 * Result.Length);
  Result.GravTorque := Result.Mass * AGravity * Result.Lc;
  Result.ThighLength := 0.245 * Result.BodyHeight;
  Result.FootLength := 0.152 * Result.BodyHeight;
  Result.FootHeight := 0.039 * Result.BodyHeight;
end;

function DefaultParams: TParams;
begin
  Result[C_PAR_C] := 0.5;
  Result[C_PAR_K1] := 0.1;
  Result[C_PAR_K2] := 5.0;
  Result[C_PAR_K3] := -1.0;
  Result[C_PAR_K4] := 3.0;
  Result[C_PAR_PHI1] := DegToRad(10.0);
  Result[C_PAR_PHI2] := DegToRad(70.0);
end;

function DefaultMask: TParamMask;
var
  LI: Integer;
begin
  for LI := 0 to C_NPAR - 1 do
    Result[LI] := LI <= C_PAR_K4;
end;

function DefaultIdentSettings: TIdentSettings;
begin
  Result.Mu0 := 0.5;
  Result.Tau := 1000.0;
  Result.MaxIter := 5000;
  Result.RelTol := 1.0e-7;
  Result.Patience := 10;
  Result.Scaled := True;
  Result.StepCap := 0.25;
  Result.TargetRmseDeg := 0.0;
  Result.StopOnPlateau := True;
  Result.NonNegK1 := False;
  Result.HasHyperStop := True;
  Result.HyperStopDeg := C_DEFAULT_HYPER_STOP_DEG;
end;

function ParamName(AIndex: Integer): string;
const
  CNames: array [0 .. C_NPAR - 1] of string = ('c', 'k1', 'k2', 'k3', 'k4', 'phi1', 'phi2');
begin
  Result := CNames[AIndex];
end;

function ParamUnit(AIndex: Integer): string;
const
  CUnits: array [0 .. C_NPAR - 1] of string = ('N m s/rad', 'N m', '1/rad', 'N m', '1/rad', 'rad', 'rad');
begin
  Result := CUnits[AIndex];
end;

function SafeExp(AX: Double; var AClamped: Integer): Double;
begin
  if AX > C_EXP_LIMIT then
  begin
    Inc(AClamped);
    AX := C_EXP_LIMIT;
  end
  else if AX < -C_EXP_LIMIT then
    AX := -C_EXP_LIMIT;
  Result := Exp(AX);
end;

procedure TorqueParts(ATheta, AOmega: Double; const AP: TParams; out ADamp, AExt, AFlex: Double);
var
  LClamped: Integer;
begin
  LClamped := 0;
  ADamp := -AP[C_PAR_C] * AOmega;
  AExt := AP[C_PAR_K1] * SafeExp(-AP[C_PAR_K2] * (ATheta - AP[C_PAR_PHI1]), LClamped);
  AFlex := AP[C_PAR_K3] * SafeExp(AP[C_PAR_K4] * (ATheta - AP[C_PAR_PHI2]), LClamped);
end;

function PassiveTorque(ATheta, AOmega: Double; const AP: TParams; var AClamped: Integer): Double;
begin
  Result := -AP[C_PAR_C] * AOmega + AP[C_PAR_K1] * SafeExp(-AP[C_PAR_K2] * (ATheta - AP[C_PAR_PHI1]),
    AClamped) + AP[C_PAR_K3] * SafeExp(AP[C_PAR_K4] * (ATheta - AP[C_PAR_PHI2]), AClamped);
end;

{ Right-hand side of the state and sensitivity equations (report
  Equations 2.1 to 2.3):
    theta' = omega
    omega' = alpha = (m g lc cos theta + tau_p) / I
    s_i'   = v_i
    v_i'   = alpha_theta s_i + alpha_omega v_i + alpha_p_i }
procedure Deriv(const AY: TState; const AA: TAnthro; const AP: TParams; AWithSens: Boolean;
  out ADy: TState; var AClamped: Integer);
var
  LTh, LOm, LE1, LE3, LInvI, LAth, LAom: Double;
  LAp: TParams;
  LI: Integer;
begin
  LTh := AY[0];
  LOm := AY[1];
  LInvI := 1.0 / AA.Inertia;
  LE1 := SafeExp(-AP[C_PAR_K2] * (LTh - AP[C_PAR_PHI1]), AClamped);
  LE3 := SafeExp(AP[C_PAR_K4] * (LTh - AP[C_PAR_PHI2]), AClamped);
  ADy[0] := LOm;
  ADy[1] := (AA.GravTorque * Cos(LTh) - AP[C_PAR_C] * LOm + AP[C_PAR_K1] * LE1 + AP[C_PAR_K3] * LE3) * LInvI;
  if not AWithSens then
  begin
    for LI := 2 to C_NSTATE - 1 do
      ADy[LI] := 0.0;
    Exit;
  end;
  LAth := (-AA.GravTorque * Sin(LTh) - AP[C_PAR_K1] * AP[C_PAR_K2] * LE1 + AP[C_PAR_K3] * AP[C_PAR_K4] * LE3) *
    LInvI;
  LAom := -AP[C_PAR_C] * LInvI;
  LAp[C_PAR_C] := -LOm * LInvI;
  LAp[C_PAR_K1] := LE1 * LInvI;
  LAp[C_PAR_K2] := -AP[C_PAR_K1] * (LTh - AP[C_PAR_PHI1]) * LE1 * LInvI;
  LAp[C_PAR_K3] := LE3 * LInvI;
  LAp[C_PAR_K4] := AP[C_PAR_K3] * (LTh - AP[C_PAR_PHI2]) * LE3 * LInvI;
  LAp[C_PAR_PHI1] := AP[C_PAR_K1] * AP[C_PAR_K2] * LE1 * LInvI;
  LAp[C_PAR_PHI2] := -AP[C_PAR_K3] * AP[C_PAR_K4] * LE3 * LInvI;
  for LI := 0 to C_NPAR - 1 do
  begin
    ADy[2 + LI] := AY[2 + C_NPAR + LI];
    ADy[2 + C_NPAR + LI] := LAth * AY[2 + LI] + LAom * AY[2 + C_NPAR + LI] + LAp[LI];
  end;
end;

{ Angle convention helpers (ISS-160). Because the thigh rests horizontally
  on the bench in the pendulum test, the horizontal model angle theta equals
  the neutral-zero clinical knee angle: 0 deg = full extension, > 0 =
  flexion, < 0 = hyperextension. Earlier student programs used the vertical
  reference theta_v = 90 deg - theta. }
function ClinicalAngleDeg(AThetaDeg: Double): Double;
begin
  Result := AThetaDeg;
end;

function VerticalAngleDeg(AThetaDeg: Double): Double;
begin
  Result := 90.0 - AThetaDeg;
end;

function AngleRegionText(AThetaDeg: Double): string;
begin
  if AThetaDeg < -0.05 then
    Result := 'hyperextension'
  else if Abs(AThetaDeg) <= 0.05 then
    Result := 'full extension'
  else
    Result := 'flexion';
end;

{ Rigid inelastic physiological hyperextension stop (ISS-161, analogous to
  the Final Project body stop): if ATheta drops below AStopRad, clamp to
  AStopRad and zero any inward velocity (AOmega < 0). }
function ApplyHyperStop(AHasStop: Boolean; AStopRad: Double; var ATheta, AOmega: Double): Boolean;
begin
  Result := False;
  if AHasStop and (ATheta < AStopRad) then
  begin
    ATheta := AStopRad;
    if AOmega < 0.0 then
      AOmega := 0.0;
    Result := True;
  end;
end;

{ Classical RK4 with ASubSteps steps per sample period (h = T / n). The
  sample k is the state at t = k T after the release; sample 0 is the
  initial state. When AHasStop is True, a rigid inelastic stop at AStopDeg
  limits hyperextension after every sub-step (ISS-161). }
function Simulate(const AAnthro: TAnthro; const AP: TParams; ATheta0, AOmega0, APeriod: Double;
  ACount, ASubSteps: Integer; AWithSens: Boolean; AHasStop: Boolean; AStopDeg: Double): TSimResult;
var
  LY, LK1, LK2, LK3, LK4, LTmp: TState;
  LH, LStopRad: Double;
  LK, LS, LI, LN: Integer;

  procedure Store(AIdx: Integer);
  var
    LJ: Integer;
  begin
    Result.Theta[AIdx] := LY[0];
    Result.Omega[AIdx] := LY[1];
    Result.Tau[AIdx] := PassiveTorque(LY[0], LY[1], AP, Result.Clamped);
    if AWithSens then
      for LJ := 0 to C_NPAR - 1 do
        Result.Sens[LJ][AIdx] := LY[2 + LJ];
    Result.Done := AIdx + 1;
  end;

  function Healthy: Boolean;
  var
    LJ: Integer;
  begin
    Result := Finite(LY[0]) and Finite(LY[1]) and (Abs(LY[0]) <= C_THETA_LIMIT) and
      (Abs(LY[1]) <= C_OMEGA_LIMIT);
    if Result and AWithSens then
      for LJ := 2 to C_NSTATE - 1 do
        if not Finite(LY[LJ]) or (Abs(LY[LJ]) > 1.0e12) then
          Exit(False);
  end;

begin
  Result.Ok := False;
  Result.Msg := '';
  Result.Count := ACount;
  Result.Done := 0;
  Result.Clamped := 0;
  Result.Contacts := 0;
  LN := Max(ACount, 1);
  SetLength(Result.Theta, LN);
  SetLength(Result.Omega, LN);
  SetLength(Result.Tau, LN);
  for LI := 0 to C_NPAR - 1 do
    if AWithSens then
      SetLength(Result.Sens[LI], LN)
    else
      Result.Sens[LI] := nil;
  if (AAnthro.Inertia <= 0.0) or (APeriod <= 0.0) or (ASubSteps < 1) or (ACount < 1) then
  begin
    Result.Msg := 'Invalid simulation settings (inertia, period, sub-steps or sample count).';
    Exit;
  end;
  for LI := 0 to C_NSTATE - 1 do
    LY[LI] := 0.0;
  LY[0] := ATheta0;
  LY[1] := AOmega0;
  LStopRad := DegToRad(AStopDeg);
  if ApplyHyperStop(AHasStop, LStopRad, LY[0], LY[1]) then
    Inc(Result.Contacts);
  LH := APeriod / ASubSteps;
  try
    Store(0);
    for LK := 1 to ACount - 1 do
    begin
      for LS := 1 to ASubSteps do
      begin
        Deriv(LY, AAnthro, AP, AWithSens, LK1, Result.Clamped);
        for LI := 0 to C_NSTATE - 1 do
          LTmp[LI] := LY[LI] + 0.5 * LH * LK1[LI];
        Deriv(LTmp, AAnthro, AP, AWithSens, LK2, Result.Clamped);
        for LI := 0 to C_NSTATE - 1 do
          LTmp[LI] := LY[LI] + 0.5 * LH * LK2[LI];
        Deriv(LTmp, AAnthro, AP, AWithSens, LK3, Result.Clamped);
        for LI := 0 to C_NSTATE - 1 do
          LTmp[LI] := LY[LI] + LH * LK3[LI];
        Deriv(LTmp, AAnthro, AP, AWithSens, LK4, Result.Clamped);
        for LI := 0 to C_NSTATE - 1 do
          LY[LI] := LY[LI] + LH / 6.0 * (LK1[LI] + 2.0 * LK2[LI] + 2.0 * LK3[LI] + LK4[LI]);
        if ApplyHyperStop(AHasStop, LStopRad, LY[0], LY[1]) then
        begin
          Inc(Result.Contacts);
          if AWithSens then
            for LI := 0 to C_NPAR - 1 do
            begin
              LY[2 + LI] := 0.0;
              if LY[2 + C_NPAR + LI] < 0.0 then
                LY[2 + C_NPAR + LI] := 0.0;
            end;
        end;
        if not Healthy then
        begin
          Result.Msg := 'The simulation left the plausible range at t = ' + FmtF((LK - 1 + LS / ASubSteps) *
            APeriod, '0.000') + ' s (|theta| > ' + FmtG(C_THETA_LIMIT, 3) + ' rad, |theta''| > ' +
            FmtG(C_OMEGA_LIMIT, 4) + ' rad/s or a value that is not finite).';
          Exit;
        end;
      end;
      Store(LK);
    end;
    Result.Ok := True;
  except
    on E: EMathError do
      Result.Msg := 'Floating point error in the simulation at sample ' + IntToStr(Result.Done) + ': ' +
        E.Message;
  end;
end;

function Evaluate(const AData: TKneeData; const ATrials: TTrialArray; const AAnthro: TAnthro;
  const AP: TParams; ASubSteps: Integer; AWithSens: Boolean; AHasStop: Boolean; AStopDeg: Double): TEvaluation;
var
  LT, LK, LI, LIdx: Integer;
  LE, LSq, LTrSq: Double;
  LSim: TSimResult;
begin
  Result.Ok := False;
  Result.Msg := '';
  Result.J := Infinity;
  Result.RmseDeg := Infinity;
  Result.MaxAbsDeg := Infinity;
  Result.Samples := 0;
  Result.Clamped := 0;
  Result.Contacts := 0;
  for LI := 0 to C_NPAR - 1 do
  begin
    Result.Grad[LI] := 0.0;
    Result.Hess[LI] := 0.0;
  end;
  SetLength(Result.Sims, Length(ATrials));
  SetLength(Result.TrialRmseDeg, Length(ATrials));
  for LT := 0 to High(ATrials) do
    Result.TrialRmseDeg[LT] := Infinity;
  if Length(ATrials) = 0 then
  begin
    Result.Msg := 'No trial selected.';
    Exit;
  end;
  LSq := 0.0;
  Result.MaxAbsDeg := 0.0;
  for LT := 0 to High(ATrials) do
  begin
    LSim := Simulate(AAnthro, AP, ATrials[LT].Theta0, ATrials[LT].Omega0, AData.Period, ATrials[LT].Count, ASubSteps,
      AWithSens, AHasStop, AStopDeg);
    Result.Sims[LT] := LSim;
    Inc(Result.Clamped, LSim.Clamped);
    Inc(Result.Contacts, LSim.Contacts);
    if not LSim.Ok then
    begin
      Result.Msg := 'Trial ' + IntToStr(LT + 1) + ': ' + LSim.Msg;
      Result.J := Infinity;
      Exit;
    end;
    LTrSq := 0.0;
    for LK := 0 to ATrials[LT].Count - 1 do
    begin
      LIdx := ATrials[LT].Release + LK;
      LE := DegToRad(AData.ThetaDeg[LIdx]) - LSim.Theta[LK];
      LSq := LSq + Sqr(LE);
      LTrSq := LTrSq + Sqr(LE);
      Result.MaxAbsDeg := Max(Result.MaxAbsDeg, Abs(RadToDeg(LE)));
      if AWithSens then
        for LI := 0 to C_NPAR - 1 do
        begin
          Result.Grad[LI] := Result.Grad[LI] - LE * LSim.Sens[LI][LK];
          Result.Hess[LI] := Result.Hess[LI] + Sqr(LSim.Sens[LI][LK]);
        end;
    end;
    Result.TrialRmseDeg[LT] := RadToDeg(Sqrt(LTrSq / Max(1, ATrials[LT].Count)));
    Inc(Result.Samples, ATrials[LT].Count);
  end;
  Result.J := 0.5 * LSq;
  Result.RmseDeg := RadToDeg(Sqrt(LSq / Max(1, Result.Samples)));
  Result.Ok := Finite(Result.J);
  if not Result.Ok then
    Result.Msg := 'J is not finite.';
end;

function MechanicalEnergy(const AAnthro: TAnthro; ATheta, AOmega: Double): Double;
begin
  { potential energy -m g lc sin(theta): the centre of mass is lc sin(theta)
    below the knee }
  Result := 0.5 * AAnthro.Inertia * Sqr(AOmega) - AAnthro.GravTorque * Sin(ATheta);
end;

function Vec3(AX, AY, AZ: Double): TVec3;
begin
  Result.X := AX;
  Result.Y := AY;
  Result.Z := AZ;
end;

function KneePose(const AAnthro: TAnthro; ATheta: Double): TKneePose;
var
  LU, LF: TVec3;
  LAnkle, LSole: Double;
begin
  Result.ThetaDeg := RadToDeg(ATheta);
  LU := Vec3(Cos(ATheta), -Sin(ATheta), 0);
  LF := Vec3(Sin(ATheta), Cos(ATheta), 0);
  Result.ShankDir := LU;
  Result.FootDir := LF;
  Result.Knee := Vec3(0, 0, 0);
  Result.Hip := Vec3(-AAnthro.ThighLength, 0, 0);
  LAnkle := AAnthro.Length;
  LSole := AAnthro.Length + AAnthro.FootHeight;
  Result.Ankle := Vec3(LAnkle * LU.X, LAnkle * LU.Y, 0);
  Result.Heel := Vec3(LSole * LU.X - 0.2 * AAnthro.FootLength * LF.X,
    LSole * LU.Y - 0.2 * AAnthro.FootLength * LF.Y, 0);
  Result.Toe := Vec3(LSole * LU.X + 0.8 * AAnthro.FootLength * LF.X,
    LSole * LU.Y + 0.8 * AAnthro.FootLength * LF.Y, 0);
  Result.Com := Vec3(AAnthro.Lc * LU.X, AAnthro.Lc * LU.Y, 0);
end;

{ theta in (-15 deg, 150 deg) where m g lc cos(theta) + tau_p(theta, 0) = 0,
  found by a scan in 0.5 deg steps and bisection; the first root where the
  torque turns from positive (falling) to negative is the stable rest
  angle of the leg. Unstable roots (negative to positive, such as near
  2.4 deg when k1 < 0) are skipped. }
function StaticEquilibrium(const AAnthro: TAnthro; const AP: TParams; out ATheta: Double): Boolean;
var
  LA, LB, LM, LFa, LFm: Double;
  LI, LClamped: Integer;

  function Torque(ATh: Double): Double;
  begin
    Result := AAnthro.GravTorque * Cos(ATh) + PassiveTorque(ATh, 0.0, AP, LClamped);
  end;

begin
  Result := False;
  ATheta := NaN;
  LClamped := 0;
  LA := DegToRad(C_TORQUE_MIN_DEG);
  LFa := Torque(LA);
  for LI := Round(2.0 * C_TORQUE_MIN_DEG) + 1 to 300 do
  begin
    LB := DegToRad(0.5 * LI);
    LFm := Torque(LB);
    if (LFa > 0) and (LFm <= 0) then
    begin
      while LB - LA > 1.0e-10 do
      begin
        LM := 0.5 * (LA + LB);
        if Torque(LM) > 0 then
          LA := LM
        else
          LB := LM;
      end;
      ATheta := 0.5 * (LA + LB);
      Exit(True);
    end;
    LA := LB;
    LFa := LFm;
  end;
end;

function StatusText(AStatus: TIdentStatus): string;
begin
  case AStatus of
    isRunning:
      Result := 'running';
    isConverged:
      Result := 'converged';
    isTargetReached:
      Result := 'RMSE target reached';
    isMaxIter:
      Result := 'maximum iterations';
    isStalled:
      Result := 'stalled';
    isStopped:
      Result := 'stopped by the user';
  else
    Result := 'failed';
  end;
end;

{ Parameter file }

function ParamFileLines(const AP: TParams; ABodyMass, ABodyHeightCm: Double;
  const AComments: array of string): TTextLines;
var
  LI, LN: Integer;
begin
  SetLength(Result, 4 + Length(AComments) + C_NPAR);
  Result[0] := '# Passive knee torque parameters (Equation 1.4), Biocybernetics Assignment 5';
  Result[1] := '# tau_p = -c theta'' + k1 exp(-k2 (theta - phi1)) + k3 exp(k4 (theta - phi2)), theta from the horizontal';
  LN := 2;
  for LI := 0 to High(AComments) do
  begin
    Result[LN] := '# ' + AComments[LI];
    Inc(LN);
  end;
  for LI := 0 to C_NPAR - 1 do
  begin
    if LI >= C_PAR_PHI1 then
      Result[LN] := C_PARAM_KEYS[LI] + '=' + FmtG(RadToDeg(AP[LI]), 12)
    else
      Result[LN] := C_PARAM_KEYS[LI] + '=' + FmtG(AP[LI], 12);
    Inc(LN);
  end;
  Result[LN] := C_FILE_KEY_BW + '=' + FmtG(ABodyMass, 10);
  Result[LN + 1] := C_FILE_KEY_BH + '=' + FmtG(ABodyHeightCm, 10);
end;

{ Name of a line without its unit, in lower case: 'k1 (N m)' -> 'k1'. }
function BareKey(const AKey: string): string;
var
  LP: Integer;
begin
  Result := LowerCase(Trim(AKey));
  LP := Pos('(', Result);
  if LP > 0 then
    Result := Trim(Copy(Result, 1, LP - 1));
end;

function ParseParamFile(const ALines: TTextLines; const AStart: TParams; out AFile: TParamFile;
  out AMsg: string): Boolean;
var
  LI, LEq, LIdx, LCount: Integer;
  LLine, LKey, LText, LBad: string;
  LV: Double;
  LHasBW, LHasBH: Boolean;
begin
  AFile.Params := AStart;
  for LI := 0 to C_NPAR - 1 do
    AFile.Found[LI] := False;
  AFile.HasBody := False;
  AFile.BodyMass := 0;
  AFile.BodyHeightCm := 0;
  AFile.EarlierKeys := False;
  LHasBW := False;
  LHasBH := False;
  LCount := 0;
  LBad := '';
  for LI := 0 to High(ALines) do
  begin
    LLine := Trim(ALines[LI]);
    if (LLine = '') or (LLine[1] = '#') or (LLine[1] = ';') then
      Continue;
    LEq := Pos('=', LLine);
    if LEq < 2 then
      Continue;
    LKey := BareKey(Copy(LLine, 1, LEq - 1));
    LText := Trim(StringReplace(Copy(LLine, LEq + 1, MaxInt), ',', '.', [rfReplaceAll]));
    LIdx := -1;
    if LKey = 'c' then
      LIdx := C_PAR_C
    else if LKey = 'k1' then
      LIdx := C_PAR_K1
    else if LKey = 'k2' then
      LIdx := C_PAR_K2
    else if LKey = 'k3' then
      LIdx := C_PAR_K3
    else if LKey = 'k4' then
      LIdx := C_PAR_K4
    else if (LKey = 'phi1') or (LKey = 'phase_1') then
      LIdx := C_PAR_PHI1
    else if (LKey = 'phi2') or (LKey = 'phase_2') then
      LIdx := C_PAR_PHI2
    else if (LKey <> 'body weight bw') and (LKey <> 'bw') and (LKey <> 'body height bh') and (LKey <> 'bh') then
      Continue;
    if not TryStrToFloat(LText, LV, Fs) or not Finite(LV) then
    begin
      LBad := LBad + ' "' + LLine + '"';
      Continue;
    end;
    if LIdx < 0 then
    begin
      if (LKey = 'body weight bw') or (LKey = 'bw') then
      begin
        AFile.BodyMass := LV;
        LHasBW := True;
      end
      else
      begin
        AFile.BodyHeightCm := LV;
        LHasBH := True;
      end;
      Continue;
    end;
    if LIdx >= C_PAR_PHI1 then
    begin
      if Abs(LV) > 180 then
      begin
        LBad := LBad + ' "' + LLine + '" (phi must lie between -180 and 180 deg)';
        Continue;
      end;
      if Pos('phase', LKey) = 1 then
        AFile.EarlierKeys := True;
      LV := DegToRad(LV);
    end;
    AFile.Params[LIdx] := LV;
    if not AFile.Found[LIdx] then
      Inc(LCount);
    AFile.Found[LIdx] := True;
  end;
  AFile.HasBody := LHasBW and LHasBH;
  if AFile.HasBody and ((AFile.BodyMass < 10) or (AFile.BodyMass > 300) or (AFile.BodyHeightCm < 50) or
    (AFile.BodyHeightCm > 250)) then
  begin
    AFile.HasBody := False;
    LBad := LBad + ' (body weight or height out of range, ignored)';
  end;
  Result := (LCount > 0) and (LBad = '');
  if LCount = 0 then
    AMsg := 'No parameter (c, k1, k2, k3, k4, phi1, phi2) was found in the file.'
  else if LBad <> '' then
    AMsg := 'Lines that are not valid numbers:' + LBad
  else
  begin
    AMsg := IntToStr(LCount) + ' of ' + IntToStr(C_NPAR) + ' parameters read';
    if LCount < C_NPAR then
      AMsg := AMsg + ' (the others keep their current value)';
    AMsg := AMsg + '.';
  end;
end;

function PassSampleIndex(AElapsed, ASpeed, APeriod: Double; ACount: Integer): Integer;
var
  LX: Double;
begin
  Result := 0;
  if (ACount <= 0) or not Finite(AElapsed) or not Finite(ASpeed) or (APeriod <= 0) or (AElapsed <= 0) or
    (ASpeed <= 0) then
    Exit;
  LX := AElapsed * ASpeed / APeriod;
  if LX >= ACount then
    Exit(ACount);
  Result := Trunc(LX);
end;

{ TKneeIdentifier }

constructor TKneeIdentifier.Create(const AData: TKneeData; const ATrials: TTrialArray;
  const AAnthro: TAnthro; const AParams: TParams; const AMask: TParamMask; ASubSteps: Integer;
  const ASettings: TIdentSettings);
var
  LI: Integer;
  LAny: Boolean;
begin
  inherited Create;
  FData := AData;
  FTrials := ATrials;
  FAnthro := AAnthro;
  FParams := AParams;
  FMask := AMask;
  FSubSteps := ASubSteps;
  FSet := ASettings;
  FMuScale := 1.0;
  FMu := FSet.Mu0;
  FStatus := isRunning;
  FMsg := '';
  FPlateauReached := False;
  FPlateauIter := 0;
  FPlateauMsg := '';
  LAny := False;
  for LI := 0 to C_NPAR - 1 do
    LAny := LAny or FMask[LI];
  if FSet.NonNegK1 and (FParams[C_PAR_K1] < 0.0) then
    FParams[C_PAR_K1] := 0.0;
  FEval := Evaluate(FData, FTrials, FAnthro, FParams, FSubSteps, True, FSet.HasHyperStop, FSet.HyperStopDeg);
  if not LAny then
  begin
    FStatus := isFailed;
    FMsg := 'No parameter is ticked for identification.';
  end
  else if (FSet.TargetRmseDeg < 0.0) or not Finite(FSet.TargetRmseDeg) then
  begin
    FStatus := isFailed;
    FMsg := 'Target RMSE must be 0 (disabled) or a positive value in deg.';
  end
  else if FSet.HasHyperStop and ((FSet.HyperStopDeg < -90.0) or (FSet.HyperStopDeg > 0.0) or
    not Finite(FSet.HyperStopDeg)) then
  begin
    FStatus := isFailed;
    FMsg := 'Hyperextension stop angle must lie between -90 and 0 deg.';
  end
  else if not FEval.Ok then
  begin
    FStatus := isFailed;
    FMsg := 'The initial parameters do not give a valid simulation. ' + FEval.Msg;
  end
  else if (FSet.Mu0 <= 0.0) or (FSet.Tau <= 0.0) or (FSet.MaxIter < 0) then
  begin
    FStatus := isFailed;
    FMsg := 'mu0 and tau must be positive and MaxIter must be >= 0 (0 = unlimited).';
  end
  else if (FSet.TargetRmseDeg > 0.0) and (FEval.RmseDeg <= FSet.TargetRmseDeg) then
  begin
    FStatus := isTargetReached;
    FMsg := 'Initial RMSE already at or below target ' + FmtF(FSet.TargetRmseDeg, '0.####') + ' deg (RMSE = ' +
      FmtF(FEval.RmseDeg, '0.####') + ' deg).';
  end;
  Record_;
end;

procedure TKneeIdentifier.Record_;
var
  LN, LI: Integer;
begin
  LN := Length(FHistJ);
  SetLength(FHistJ, LN + 1);
  SetLength(FHistRmse, LN + 1);
  SetLength(FHistMu, LN + 1);
  FHistJ[LN] := FEval.J;
  FHistRmse[LN] := FEval.RmseDeg;
  FHistMu[LN] := FMu;
  for LI := 0 to C_NPAR - 1 do
  begin
    SetLength(FHistP[LI], LN + 1);
    FHistP[LI][LN] := FParams[LI];
  end;
end;

function TKneeIdentifier.HistParam(AIndex: Integer): TVector;
begin
  Result := FHistP[AIndex];
end;

procedure TKneeIdentifier.Stop(const AReason: string);
begin
  if FStatus = isRunning then
  begin
    FStatus := isStopped;
    FMsg := AReason;
  end;
end;

function TKneeIdentifier.Step: Boolean;
const
  CFloor: array [0 .. C_NPAR - 1] of Double = (0.05, 0.05, 0.5, 0.05, 0.5, 0.02, 0.02);
var
  LTrial: TParams;
  LEval: TEvaluation;
  LI: Integer;
  LStep, LCap, LRel: Double;
begin
  Result := FStatus = isRunning;
  if not Result then
    Exit;
  if (FSet.MaxIter > 0) and (FIter >= FSet.MaxIter) then
  begin
    FStatus := isMaxIter;
    if (FSet.TargetRmseDeg > 0.0) and (FEval.RmseDeg > FSet.TargetRmseDeg) then
      FMsg := 'Safety cap reached (' + IntToStr(FSet.MaxIter) + ' iterations) above target RMSE (' +
        FmtF(FEval.RmseDeg, '0.0000') + ' deg > target ' + FmtF(FSet.TargetRmseDeg, '0.####') +
        ' deg): check parameter/mu0 tuning, release offset, or model/sensor noise floor.'
    else
      FMsg := 'Safety cap reached (' + IntToStr(FSet.MaxIter) + ' iterations).';
    Exit(False);
  end;
  Inc(FIter);
  { adaptation coefficient of the sheet, k = accepted iterations }
  FMu := FMuScale * FSet.Mu0 / (1.0 + FAccepted / FSet.Tau);
  LTrial := FParams;
  for LI := 0 to C_NPAR - 1 do
  begin
    if not FMask[LI] then
      Continue;
    if FSet.Scaled then
      LStep := -FMu * FEval.Grad[LI] / (FEval.Hess[LI] + 1.0e-12)
    else
      LStep := -FMu * FEval.Grad[LI];
    LCap := FSet.StepCap * Max(Abs(FParams[LI]), CFloor[LI]);
    LStep := EnsureRange(LStep, -LCap, LCap);
    LTrial[LI] := FParams[LI] + LStep;
  end;
  { physical bounds: damping and both exponential rates are not negative;
    optional k1 >= 0 enforces extension-resisting passive torque (ISS-161) }
  LTrial[C_PAR_C] := Max(LTrial[C_PAR_C], 0.0);
  if FSet.NonNegK1 then
    LTrial[C_PAR_K1] := Max(LTrial[C_PAR_K1], 0.0);
  LTrial[C_PAR_K2] := Max(LTrial[C_PAR_K2], 0.0);
  LTrial[C_PAR_K4] := Max(LTrial[C_PAR_K4], 0.0);
  LEval := Evaluate(FData, FTrials, FAnthro, LTrial, FSubSteps, True, FSet.HasHyperStop, FSet.HyperStopDeg);
  if LEval.Ok and (LEval.J <= FEval.J) then
  begin
    LRel := (FEval.J - LEval.J) / Max(FEval.J, 1.0e-300);
    FParams := LTrial;
    FEval := LEval;
    Inc(FAccepted);
    if LRel < FSet.RelTol then
      Inc(FCalm)
    else
      FCalm := 0;
    Record_;
    if (FSet.TargetRmseDeg > 0.0) and (FEval.RmseDeg <= FSet.TargetRmseDeg) then
    begin
      FStatus := isTargetReached;
      FMsg := 'RMSE reached target ' + FmtF(FSet.TargetRmseDeg, '0.####') + ' deg (final ' +
        FmtF(FEval.RmseDeg, '0.####') + ' deg).';
    end
    else if FCalm >= FSet.Patience then
    begin
      if FSet.StopOnPlateau or (FSet.TargetRmseDeg <= 0.0) then
      begin
        FStatus := isConverged;
        if (FSet.TargetRmseDeg > 0.0) and (FEval.RmseDeg > FSet.TargetRmseDeg) then
          FMsg := 'Converged above target RMSE (' + FmtF(FEval.RmseDeg, '0.0000') + ' deg > target ' +
            FmtF(FSet.TargetRmseDeg, '0.####') + ' deg; relative change of J below ' + FmtG(FSet.RelTol, 3) + ' in ' +
            IntToStr(FSet.Patience) + ' accepted iterations): check parameter/mu0 tuning, release offset, or ' +
            'model/sensor noise floor.'
        else
          FMsg := 'Relative change of J below ' + FmtG(FSet.RelTol, 3) + ' in ' + IntToStr(FSet.Patience) +
            ' accepted iterations.';
      end
      else if not FPlateauReached then
      begin
        FPlateauReached := True;
        FPlateauIter := FIter;
        FPlateauMsg := 'Convergence plateau reached at iteration ' + IntToStr(FIter) + ' (RMSE = ' +
          FmtF(FEval.RmseDeg, '0.0000') + ' deg > target ' + FmtF(FSet.TargetRmseDeg, '0.####') +
          ' deg; relative dJ < ' + FmtG(FSet.RelTol, 3) + ' for ' + IntToStr(FSet.Patience) +
          ' accepted iterations). Solver keeps running live; press Stop manually when ready to inspect or retune ' +
          'parameters/mu0.';
      end;
    end;
  end
  else
  begin
    Inc(FRejected);
    FMuScale := 0.5 * FMuScale;
    if not LEval.Ok then
      FMsg := 'Step rejected (simulation failed, mu0 halved): ' + LEval.Msg
    else
      FMsg := 'Step rejected (J would grow, mu0 halved).';
    if FMuScale < 1.0e-9 then
    begin
      if FSet.StopOnPlateau or (FSet.TargetRmseDeg <= 0.0) then
      begin
        FStatus := isStalled;
        if (FSet.TargetRmseDeg > 0.0) and (FEval.RmseDeg > FSet.TargetRmseDeg) then
          FMsg := 'Stalled above target RMSE (' + FmtF(FEval.RmseDeg, '0.0000') + ' deg > target ' +
            FmtF(FSet.TargetRmseDeg, '0.####') + ' deg; mu0 reduced below 1e-9 of start): check parameter/mu0 tuning, ' +
            'release offset, or model/sensor noise floor.'
        else
          FMsg := 'No step reduces J any more (mu0 reduced below 1e-9 of its start value): a minimum ' +
            'of J for the ticked parameters.';
      end
      else
      begin
        FMuScale := 1.0e-9;
        if not FPlateauReached then
        begin
          FPlateauReached := True;
          FPlateauIter := FIter;
          FPlateauMsg := 'Convergence plateau reached at iteration ' + IntToStr(FIter) + ' (RMSE = ' +
            FmtF(FEval.RmseDeg, '0.0000') + ' deg > target ' + FmtF(FSet.TargetRmseDeg, '0.####') +
            ' deg; adaptive step scale reached 1e-9). Solver keeps running live; press Stop manually when ready to ' +
            'inspect or retune parameters/mu0.';
        end;
      end;
    end;
  end;
  Result := FStatus = isRunning;
end;

end.

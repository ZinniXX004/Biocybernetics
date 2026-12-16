unit ShoulderModel;

{
  ShoulderModel.pas - Numerical core of the shoulder joint movement model
  (Biocybernetics Final Project, Shoulder Joint Movement Model Simulation).

  Author : Jeremia Christ Immanuel Manalu (5023231017)

  The unit contains no user-interface code, so it is compiled and tested
  with Free Pascal in CI (Verification/TestShoulder.dpr).

  Model (report Chapter I and Section 2.2)
    The whole arm (upper arm, lower arm and hand) is one uniform rod of mass
    m and length l that rotates about the shoulder. The same planar model is
    used for the sagittal plane (flexion and extension) and for the frontal
    plane (abduction and adduction); only the passive parameters and the
    reference differ between the planes.
      m  = (sum of segment weight %) BW / 100            report Equation 1.1
      l  = (sum of segment length %) BH / 100            report Equation 1.2
      Ig = m l^2 / 12,  Io = Ig + m (l/2)^2 = m l^2 / 3  report Equations 1.3, 1.4
    The Lagrangian L = 1/2 Io thetadot^2 - m g (l/2)(1 - cos theta) with the
    generalized force Q = tau - C thetadot - k (theta - theta0) gives
      Io thetaddot = tau - m g (l/2) sin theta - C thetadot - k (theta - theta0)
                                                         report Equation 1.8
    theta is measured from the hanging position (rad inside the model, deg
    at the interface). Integration uses the Runge-Kutta-Nystroem form of the
    controller slides with the torque held constant over one step.

  Controller (report Equations 1.14 and 1.15)
    Positional PID of the "Tracking Control" slide, error in degrees and
    torque in N m:
      e = r - theta,  de = (e - e_old)/dt,  ie = ie + e dt,
      tau = Kp e + Ki ie + Kd de
    e_old starts at the first error, so there is no derivative kick at t = 0.

  Adaptation (report Equations 1.16 and 1.17, ISS-066)
    p = p - eta dV/dp with V = 1/(2N) sum e^2 over one reference cycle (the
    handout V divided by the constant N). The gradient uses the MIT-rule
    approximation with a positive plant sensitivity:
      dV/dKp = -mean(e e),  dV/dKi = -mean(e ie),  dV/dKd = -mean(e de).
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}

interface

type
  TPlane = (plSagittal, plFrontal);

  { Investigators of the handout table that cover all three arm segments.
    Fischer is left out because the lower arm and hand cells are empty. }
  TInvestigator = (ivHarless, ivBrauneFischer, ivDempster, ivClauser, ivHall);

  { rkOneMinusCos: r = offset + A (1 - cos(2 pi f t)), the frontal reference
    of ISS-116, which starts at rest and never goes below the offset }
  TRefKind = (rkSine, rkCosine, rkOneMinusCos);

  TAdaptMode = (amNone, amPerCycle, amPerSample);

  TSegmentPercent = record
    UpperArm, LowerArm, Hand: Double;
  end;

  TArmParams = record
    BW: Double;          { body weight (kg) }
    BH: Double;          { body height (m) }
    Investigator: TInvestigator;
    Mass: Double;        { m (kg) }
    Length: Double;      { l (m) }
    Ig: Double;          { inertia about the centre of mass (kg m^2) }
    Io: Double;          { inertia about the shoulder (kg m^2) }
    GravMoment: Double;  { m g l/2 (N m) }
  end;

  TPassiveParams = record
    C: Double;           { viscous coefficient (N m s/rad) }
    K: Double;           { elastic coefficient (N m/rad) }
    Theta0Deg: Double;   { rest angle of the passive spring (deg) }
    HasStop: Boolean;    { body contact: theta may not go below StopDeg (ISS-116) }
    StopDeg: Double;     { angle at which the arm meets the body (deg) }
    Restitution: Double; { coefficient of restitution e in [0, 1) at the body stop (ISS-170) }
    UseExp: Boolean;     { exponential frontal barrier k1*exp(-k2*(theta - theta_lim)) replaces linear k (ISS-192) }
    K1: Double;          { exponential passive torque scale at theta = ThetaLimDeg (N m) }
    K2: Double;          { exponential stiffness decay rate (1/rad) }
    ThetaLimDeg: Double; { anatomical adduction limit angle theta_lim (deg) }
  end;

  TPIDGains = record
    Kp: Double;          { N m/deg }
    Ki: Double;          { N m/(deg s) }
    Kd: Double;          { N m s/deg }
  end;

  TReference = record
    Kind: TRefKind;
    AmplitudeDeg: Double;
    FrequencyHz: Double;
    OffsetDeg: Double;
    PhaseDeg: Double;    { phase of rkSine and rkCosine (deg), 0 = plain sine/cosine (ISS-178) }
  end;

  TSimSettings = record
    Dt: Double;           { integration step (s) }
    TEnd: Double;         { simulated time (s) }
    SettleBandDeg: Double;{ |e| band of the settling time (deg) }
    TauLimit: Double;     { torque saturation (N m), 0 = no limit }
    MaxStored: Integer;   { stored samples for plotting }
  end;

  TAdaptSettings = record
    Mode: TAdaptMode;
    EtaKp, EtaKi, EtaKd: Double;   { learning rates }
    GainMin, GainMax: TPIDGains;   { bounds after every update }
    StopRMSE: Double;              { freeze gains below this cycle RMSE, 0 = never }
  end;

  TPassiveTargets = record
    KLit: Double;        { literature joint stiffness (N m/rad) }
    ZetaLit: Double;     { literature damping ratio }
    WnTarget: Double;    { sqrt((KLit + m g l/2)/Io) (rad/s) }
  end;

  TResponse = record
    Count: Integer;
    T, ThetaDeg, OmegaDeg, RefDeg, ErrDeg, Tau, TauPas: array of Double;
    RmseDeg: array of Double;      { running RMSE of the tracking runs (0 elsewhere) }
    Contacts: Integer;             { steps that ended on the body stop (ISS-116) }
  end;

  TIdentStep = record
    Iter: Integer;
    C, K: Double;
    Wn, Zeta: Double;
    WnErr, ZetaErr: Double;
  end;

  TIdentResult = record
    Converged: Boolean;
    Reason: string;
    Targets: TPassiveTargets;
    Steps: array of TIdentStep;
    Passive: TPassiveParams;
    Response: TResponse;   { free response with the final C and K }
  end;

  TCycleRecord = record
    Cycle: Integer;
    TStart: Double;
    RMSE: Double;
    Gains: TPIDGains;     { gains used during this cycle }
  end;

  TTrackMetrics = record
    RMSE: Double;            { whole run (deg) }
    RMSESettled: Double;     { from the settling time to the end (deg), -1 if never settled }
    SettlingTime: Double;    { last time |e| > band (s), -1 if |e| never stays in the band }
    MaxAbsErr: Double;
    MaxAbsTau: Double;
    MaxAbsTauAfter: Double;  { after the first 0.1 s }
    RMSTau: Double;
    Diverged: Boolean;
    ContactSteps: Integer;   { steps that ended on the body stop (ISS-116) }
  end;

  TTrackResult = record
    Gains0: TPIDGains;       { gains at t = 0 }
    GainsEnd: TPIDGains;     { gains at the end (equal without adaptation) }
    Metrics: TTrackMetrics;
    Response: TResponse;
    Cycles: array of TCycleRecord;
  end;

  { One sample of the closed loop, produced by TTrackStepper.Step. }
  TTrackSample = record
    T: Double;
    ThetaDeg, OmegaDeg, RefDeg, ErrDeg, Tau, TauPas: Double;
    Gains: TPIDGains;          { gains used for this sample }
    CycleClosed: Boolean;      { a reference cycle ended with this sample }
    Cycle: TCycleRecord;       { that cycle, valid when CycleClosed }
  end;

  { Closed loop of Problems 3 and 4 advanced one step at a time. The
    batch routine SimulateTracking and the real-time mode of the program
    use the same stepper, so both give the same numbers. }
  TTrackStepper = class
  private
    FArm: TArmParams;
    FPas: TPassiveParams;
    FRef: TReference;
    FSettings: TSimSettings;
    FAdapt: TAdaptSettings;
    FGains: TPIDGains;
    FIndex: Int64;
    FTheta, FOmega, FIe, FErrOld: Double;
    FPhaseBase, FPhaseT0: Double;  { phase anchor for continuous live frequency changes (ISS-173) }
    FResetDeriv: Boolean;          { suppress one-step derivative spike after live amplitude jump }
    FCycleSteps, FInCycle: Integer;
    FGradKp, FGradKi, FGradKd, FCycE2: Double;
    FFrozen: Boolean;
    FPassive: Boolean;
    FCycle: TCycleRecord;
    FDiverged: Boolean;
    FSumE2, FSumTau2: Double;
    FCount: Int64;
    FLastOutT: Double;
    FMaxAbsTau: Double;
    FContacts: Integer;
    procedure CloseCycle(out ARec: TCycleRecord);
    function GetSimTime: Double;
  public
    constructor Create(const AArm: TArmParams; const APas: TPassiveParams; const ARef: TReference;
      const AGains: TPIDGains; const ASettings: TSimSettings; const AAdapt: TAdaptSettings;
      AStartDeg: Double = 0.0);
    procedure SetPassive(AReleaseDeg: Double);
    procedure UpdatePassive(const APas: TPassiveParams);
    procedure UpdateReference(const ARef: TReference);
    procedure UpdateGains(const AGains: TPIDGains);
    function Step(AIntegrate: Boolean; out ASample: TTrackSample): Boolean;
    function ClosePartialCycle(out ARec: TCycleRecord): Boolean;
    function RunningRMSE: Double;
    function RunningRMSTau: Double;
    property Gains: TPIDGains read FGains;
    property PassiveParams: TPassiveParams read FPas;
    property Reference: TReference read FRef;
    property SimTime: Double read GetSimTime;
    property Diverged: Boolean read FDiverged;
    property SampleCount: Int64 read FCount;
    property LastOutsideBand: Double read FLastOutT;   { -1 if |e| never left the band }
    property MaxAbsTau: Double read FMaxAbsTau;
    property Passive: Boolean read FPassive;
    property Contacts: Integer read FContacts;   { steps that ended on the body stop }
  end;

  TGridResult = record
    Found: Boolean;          { at least one gain set met the criterion }
    Best: TPIDGains;
    BestMetrics: TTrackMetrics;
    Evaluated: Integer;
    Passing: Integer;
  end;

const
  C_GRAVITY = 9.81;
  C_RMSE_CRITERION = 0.75;   { deg, handout Problem 4 }
  C_ROM_SAG_MIN = -60.0;     { deg, AAOS (1965) shoulder extension limit (ISS-172) }
  C_ROM_SAG_MAX = 180.0;     { deg, AAOS (1965) shoulder flexion limit (ISS-172) }
  C_ROM_FRO_MIN = 0.0;       { deg, arm just clear of the trunk (ISS-116, ISS-172) }
  C_ROM_FRO_MAX = 180.0;     { deg, AAOS (1965) shoulder abduction limit (ISS-172) }
  C_FRO_STOP_CENTERED = -4.5;     { deg, trunk contact without rest offset (ISS-178, kept for C15/C16) }
  C_FRO_AMP_CENTERED = 4.0;       { deg, ISS-178 centered frontal amplitude (kept for C15) }
  C_FRO_AMP_CENTERED_MAX = 4.5;   { deg, ISS-178 centered max amplitude }
  C_FRO_PHASE_CENTERED = 90.0;    { deg, 90 = cosine: closed Lissajous loops (ISS-178) }
  C_FRO_REST_OFFSET = 6.0;        { deg, anatomical resting abduction offset in 3D view (ISS-192) }
  C_FRO_STOP_WIDE = -10.5;        { deg, 3D trunk contact with +6 deg rest offset: -4.51 - 6.0 (ISS-192) }
  C_FRO_AMP_WIDE = 10.0;          { deg, default centered frontal amplitude >= 10 deg (ISS-192) }
  C_FRO_AMP_WIDE_MAX = 10.5;      { deg, largest centered amplitude clear of -10.5 deg trunk contact (ISS-192) }
  C_EXP_K1_DEFAULT = 10.0;        { N m, default frontal exponential barrier scale k1 (ISS-192) }
  C_EXP_K2_DEFAULT = 20.0;        { 1/rad, default frontal exponential decay rate k2 (ISS-192) }
  C_EXP_THETALIM_DEFAULT = -5.0;  { deg, default frontal exponential threshold theta_lim (ISS-192) }
  C_EXP_C_DEFAULT = 3.5;          { N m s/rad, moderate damping preset for smooth literature-like 90 deg exp drop (ISS-192) }
  C_MAX_RESTITUTION = 0.95;  { upper UI limit for body-stop restitution e (ISS-170) }
  C_LOW_DAMP_ZETA = 0.15;    { low-damping demo preset damping ratio (ISS-170) }
  C_LOW_DAMP_RESTIT = 0.50;  { low-damping demo preset frontal restitution e (ISS-170) }
  C_LENGTH_PERCENT: TSegmentPercent = (UpperArm: 17.20; LowerArm: 15.70; Hand: 5.75);
  C_INVESTIGATOR_NAMES: array[TInvestigator] of string =
    ('Harless', 'Braune and Fischer', 'Dempster', 'Clauser et al.', 'Hall');
  C_PLANE_NAMES: array[TPlane] of string = ('Sagittal', 'Frontal');

function SegmentWeightPercent(AInv: TInvestigator): TSegmentPercent;
function SegmentCOMPercent(AInv: TInvestigator): TSegmentPercent;
function BuildArm(ABW, ABHcm: Double; AInv: TInvestigator): TArmParams;
function CompositeCOM(const AArm: TArmParams): Double;

function DefaultSettings: TSimSettings;
function DefaultReference(APlane: TPlane): TReference;
function CenteredFrontalReference(AAmplitudeDeg, APhaseDeg, AFrequencyHz: Double): TReference;
function FrontalStopDeg(const ARef: TReference): Double;
function DefaultGains(APlane: TPlane): TPIDGains;
function DefaultAdaptSettings: TAdaptSettings;
function LiteratureTargets(APlane: TPlane; const AArm: TArmParams): TPassiveTargets;
function MakeGains(AKp, AKi, AKd: Double): TPIDGains;
function MakePassive(AC, AK, ATheta0Deg: Double; AHasStop: Boolean; AStopDeg: Double;
  ARestitution: Double = 0.0; AUseExp: Boolean = False; AK1: Double = 0.0;
  AK2: Double = 0.0; AThetaLimDeg: Double = 0.0): TPassiveParams;
function PlaneHasBodyStop(APlane: TPlane): Boolean;
procedure PlaneROMDeg(APlane: TPlane; out AMinDeg, AMaxDeg: Double;
  AFrontalStopDeg: Double = 0.0);
function DampingForZeta(const AArm: TArmParams; AK, AZeta: Double): Double;
function PassiveTorque(const APas: TPassiveParams; ATheta, AOmega: Double): Double;

function JointAccel(const AArm: TArmParams; const APas: TPassiveParams;
  ATheta, AOmega, ATau: Double): Double;
procedure RKNStep(const AArm: TArmParams; const APas: TPassiveParams;
  var ATheta, AOmega: Double; ATau, ADt: Double);
function ApplyBodyStop(const APas: TPassiveParams; var ATheta, AOmega: Double): Boolean;
function ReferenceDegAtPhase(const ARef: TReference; APhaseRad: Double): Double;
function ReferenceDeg(const ARef: TReference; AT: Double): Double;
function ReferencePeakVelocity(const ARef: TReference): Double;
procedure ReferenceRangeDeg(const ARef: TReference; out AMinDeg, AMaxDeg: Double);
function TotalEnergy(const AArm: TArmParams; ATheta, AOmega: Double): Double;
function StaticAngleDeg(const AArm: TArmParams; const APas: TPassiveParams; ATau: Double): Double;

procedure SimulatePassive(const AArm: TArmParams; const APas: TPassiveParams;
  ATheta0Deg, AOmega0Deg: Double; const ASettings: TSimSettings; out AResp: TResponse);
function MeasureFreeResponse(const AResp: TResponse; out AWn, AZeta: Double): Boolean;
procedure IdentifyPassive(const AArm: TArmParams; const ATargets: TPassiveTargets;
  AC0, AK0, AReleaseDeg, ATol: Double; AMaxIter: Integer;
  const ASettings: TSimSettings; out AResult: TIdentResult);

procedure SimulateTracking(const AArm: TArmParams; const APas: TPassiveParams;
  const ARef: TReference; const AGains: TPIDGains; const ASettings: TSimSettings;
  const AAdapt: TAdaptSettings; out AResult: TTrackResult; AStartDeg: Double = 0.0);
procedure GridSearchGains(const AArm: TArmParams; const APas: TPassiveParams;
  const ARef: TReference; const ASettings: TSimSettings;
  const AKp, AKi, AKd: array of Double; out AResult: TGridResult);

implementation

uses
  SysUtils, Math;

const
  C_DIVERGE_DEG = 1.0e4;   { |theta| above this stops a run }

function MakeGains(AKp, AKi, AKd: Double): TPIDGains;
begin
  Result.Kp := AKp;
  Result.Ki := AKi;
  Result.Kd := AKd;
end;

function MakePassive(AC, AK, ATheta0Deg: Double; AHasStop: Boolean; AStopDeg: Double;
  ARestitution: Double = 0.0; AUseExp: Boolean = False; AK1: Double = 0.0;
  AK2: Double = 0.0; AThetaLimDeg: Double = 0.0): TPassiveParams;
begin
  Result.C := AC;
  Result.K := AK;
  Result.Theta0Deg := ATheta0Deg;
  Result.HasStop := AHasStop;
  Result.StopDeg := AStopDeg;
  Result.Restitution := EnsureRange(ARestitution, 0.0, 0.99);
  Result.UseExp := AUseExp;
  Result.K1 := Max(0.0, AK1);
  Result.K2 := Max(0.0, AK2);
  Result.ThetaLimDeg := AThetaLimDeg;
end;

function PlaneHasBodyStop(APlane: TPlane): Boolean;
begin
  { ISS-116: 0 deg is the arm hanging just clear of the trunk and a negative
    angle means the arm is in the body. In the frontal plane adduction below
    0 deg is blocked by the trunk; in the sagittal plane a negative angle is
    extension behind the trunk, which the body does not block. }
  Result := APlane = plFrontal;
end;

procedure PlaneROMDeg(APlane: TPlane; out AMinDeg, AMaxDeg: Double;
  AFrontalStopDeg: Double);
begin
  { Normative shoulder complex ROM limits (AAOS, 1965; ISS-172):
    sagittal -60 deg (extension) to 180 deg (flexion),
    frontal 0 deg (clear of trunk) to 180 deg (abduction). The lower frontal
    limit is the body stop angle AFrontalStopDeg (0 deg for the shifted
    reference of ISS-116, -4.5 deg for the centred reference of ISS-178). }
  if APlane = plSagittal then
  begin
    AMinDeg := C_ROM_SAG_MIN;
    AMaxDeg := C_ROM_SAG_MAX;
  end
  else
  begin
    AMinDeg := Min(C_ROM_FRO_MIN, AFrontalStopDeg);
    AMaxDeg := C_ROM_FRO_MAX;
  end;
end;

function DampingForZeta(const AArm: TArmParams; AK, AZeta: Double): Double;
begin
  { Viscous damping C = 2 zeta sqrt((k + m g l/2) Io) from the linearised
    relation of Equation 1.9 (ISS-170). }
  Result := 2.0 * Max(0.0, AZeta) * Sqrt(Max(0.0, (Max(0.0, AK) + AArm.GravMoment) * AArm.Io));
end;

function SegmentWeightPercent(AInv: TInvestigator): TSegmentPercent;
begin
  { Handout table "Segment weights as percentage of body weight". }
  case AInv of
    ivHarless:
      begin Result.UpperArm := 3.2;  Result.LowerArm := 1.7; Result.Hand := 0.9;  end;
    ivBrauneFischer:
      begin Result.UpperArm := 3.3;  Result.LowerArm := 2.1; Result.Hand := 0.8;  end;
    ivClauser:
      begin Result.UpperArm := 2.6;  Result.LowerArm := 1.6; Result.Hand := 0.7;  end;
    ivHall:
      begin Result.UpperArm := 3.25; Result.LowerArm := 1.8; Result.Hand := 0.65; end;
  else
    begin Result.UpperArm := 2.8; Result.LowerArm := 1.6; Result.Hand := 0.6; end;
  end;
end;

function SegmentCOMPercent(AInv: TInvestigator): TSegmentPercent;
begin
  { Handout table of the centre of gravity (Dempster and Hall columns);
    the other investigators use the Dempster column. }
  if AInv = ivHall then
  begin
    Result.UpperArm := 43.6;
    Result.LowerArm := 43.0;
    Result.Hand := 46.8;
  end
  else
  begin
    Result.UpperArm := 43.6;
    Result.LowerArm := 43.0;
    Result.Hand := 49.4;
  end;
end;

function BuildArm(ABW, ABHcm: Double; AInv: TInvestigator): TArmParams;
var
  LW: TSegmentPercent;
begin
  LW := SegmentWeightPercent(AInv);
  Result.BW := ABW;
  Result.BH := ABHcm / 100.0;
  Result.Investigator := AInv;
  Result.Mass := (LW.UpperArm + LW.LowerArm + LW.Hand) * ABW / 100.0;
  Result.Length := (C_LENGTH_PERCENT.UpperArm + C_LENGTH_PERCENT.LowerArm +
    C_LENGTH_PERCENT.Hand) * Result.BH / 100.0;
  Result.Ig := Result.Mass * Sqr(Result.Length) / 12.0;
  Result.Io := Result.Ig + Result.Mass * Sqr(Result.Length / 2.0);
  Result.GravMoment := Result.Mass * C_GRAVITY * Result.Length / 2.0;
end;

function CompositeCOM(const AArm: TArmParams): Double;
var
  LW, LC: TSegmentPercent;
  LLu, LLl, LLh, LMass: Double;
begin
  { Distance of the arm centre of mass from the shoulder when the three
    segments keep their own centres (discussion of ISS-064). }
  LW := SegmentWeightPercent(AArm.Investigator);
  LC := SegmentCOMPercent(AArm.Investigator);
  LLu := C_LENGTH_PERCENT.UpperArm * AArm.BH / 100.0;
  LLl := C_LENGTH_PERCENT.LowerArm * AArm.BH / 100.0;
  LLh := C_LENGTH_PERCENT.Hand * AArm.BH / 100.0;
  LMass := LW.UpperArm + LW.LowerArm + LW.Hand;
  Result := (LW.UpperArm * LC.UpperArm / 100.0 * LLu +
    LW.LowerArm * (LLu + LC.LowerArm / 100.0 * LLl) +
    LW.Hand * (LLu + LLl + LC.Hand / 100.0 * LLh)) / LMass;
end;

function DefaultSettings: TSimSettings;
begin
  Result.Dt := 1.0e-3;
  Result.TEnd := 8.0;
  Result.SettleBandDeg := C_RMSE_CRITERION;
  Result.TauLimit := 0.0;
  Result.MaxStored := 4000;
end;

function DefaultReference(APlane: TPlane): TReference;
begin
  { Read off the lecturer screenshot of the handout (ISS-065). }
  Result.FrequencyHz := 0.25;
  Result.OffsetDeg := 0.0;
  Result.PhaseDeg := 0.0;
  if APlane = plSagittal then
  begin
    Result.Kind := rkSine;
    Result.AmplitudeDeg := 30.0;
  end
  else
  begin
    { ISS-116: the screenshot shows 10 cos(2 pi f t), which reaches -10 deg,
      inside the trunk. The same 20 deg swing is shifted to 0..20 deg:
      r = 10 (1 - cos(2 pi f t)), which also starts at the rest angle. }
    Result.Kind := rkOneMinusCos;
    Result.AmplitudeDeg := 10.0;
  end;
end;

function CenteredFrontalReference(AAmplitudeDeg, APhaseDeg, AFrequencyHz: Double): TReference;
begin
  { ISS-178: centred symmetric frontal reference r = A sin(2 pi f t + phi)
    operating in [-A, +A] clear of the calibrated -4.5 deg body stop so the
    transversal Lissajous plot sits symmetrically about (0, 0). }
  Result.Kind := rkSine;
  Result.OffsetDeg := 0.0;
  Result.AmplitudeDeg := AAmplitudeDeg;
  Result.PhaseDeg := APhaseDeg;
  Result.FrequencyHz := AFrequencyHz;
end;

function FrontalStopDeg(const ARef: TReference): Double;
begin
  { ISS-178: shifted 1-cos keeps the original 0 deg stop (ISS-116); centred
    symmetric modes use the calibrated -4.5 deg trunk-clearance stop. }
  if ARef.Kind = rkOneMinusCos then
    Result := 0.0
  else
    Result := C_FRO_STOP_CENTERED;
end;

function DefaultGains(APlane: TPlane): TPIDGains;
begin
  { Result of the grid search of Problem 3 (report Table 2.4, test case C6). }
  if APlane = plSagittal then
    Result := MakeGains(10.0, 40.0, 0.1)
  else
    Result := MakeGains(10.0, 5.0, 1.0);   { ISS-116: grid result with the new reference and the body stop }
end;

function DefaultAdaptSettings: TAdaptSettings;
begin
  Result.Mode := amNone;
  Result.EtaKp := 5.0;
  Result.EtaKi := 5.0;
  Result.EtaKd := 0.05;
  Result.GainMin := MakeGains(0.0, 0.0, 0.0);
  Result.GainMax := MakeGains(60.0, 80.0, 3.0);
  Result.StopRMSE := 0.0;
end;

function LiteratureTargets(APlane: TPlane; const AArm: TArmParams): TPassiveTargets;
begin
  { ISS-068. Frontal: relaxed stiffness of about 30 N m/rad about the
    glenohumeral abduction axis (Zhang et al., 2000). Sagittal: relaxed
    stiffness 17.4 N m/rad, mean of the 45 deg flexion postures in the
    horizontal flexion-extension direction (Hwang et al., 2024), used as a
    proxy because no relaxed value for the sagittal axis was found. Both
    planes use the damping ratio 0.76, the mean of the four directions of
    Chang et al. (2021); Zhang et al. report an almost constant damping
    ratio over contraction levels. These values support the choice, they do
    not measure this arm. }
  if APlane = plSagittal then
    Result.KLit := 17.4
  else
    Result.KLit := 30.0;
  Result.ZetaLit := 0.76;
  Result.WnTarget := Sqrt((Result.KLit + AArm.GravMoment) / AArm.Io);
end;

function PassiveTorque(const APas: TPassiveParams; ATheta, AOmega: Double): Double;
var
  LExpArg: Double;
begin
  { Net passive joint torque acting on the arm segment (N m, positive in the
    flexion/abduction direction; ISS-192):
      linear mode:      tau_pas = -C * omega - k * (theta - theta0)
      exponential mode: tau_pas = -C * omega + k1 * exp(-k2 * (theta - theta_lim))
    In exponential frontal mode (Davy & Audu 1987 form), the lower-ROM
    exponential resistance replaces the constant linear spring so the arm
    falls under gravity at large angles and develops a smooth rising passive
    torque as theta approaches theta_lim. }
  if APas.UseExp then
  begin
    LExpArg := EnsureRange(-APas.K2 * (ATheta - DegToRad(APas.ThetaLimDeg)), -60.0, 60.0);
    Result := -APas.C * AOmega + APas.K1 * Exp(LExpArg);
  end
  else
    Result := -APas.C * AOmega - APas.K * (ATheta - DegToRad(APas.Theta0Deg));
end;

function JointAccel(const AArm: TArmParams; const APas: TPassiveParams;
  ATheta, AOmega, ATau: Double): Double;
begin
  { Report Equation 1.8 solved for the angular acceleration (rad/s^2).
    The linear branch keeps the original operation order bit-exact for C1..C16. }
  if APas.UseExp then
    Result := (ATau - AArm.GravMoment * Sin(ATheta) + PassiveTorque(APas, ATheta, AOmega)) / AArm.Io
  else
    Result := (ATau - AArm.GravMoment * Sin(ATheta) - APas.C * AOmega -
      APas.K * (ATheta - DegToRad(APas.Theta0Deg))) / AArm.Io;
end;

procedure RKNStep(const AArm: TArmParams; const APas: TPassiveParams;
  var ATheta, AOmega: Double; ATau, ADt: Double);
var
  LK1, LK2, LK3, LK4: Double;
begin
  { Runge-Kutta-Nystroem step of the controller slide (report Equation 1.12):
    k = (h/2) f(...), theta += h (omega + (k1 + k2 + k3)/3),
    omega += (k1 + 2 k2 + 2 k3 + k4)/3. }
  LK1 := 0.5 * ADt * JointAccel(AArm, APas, ATheta, AOmega, ATau);
  LK2 := 0.5 * ADt * JointAccel(AArm, APas, ATheta + 0.5 * ADt * (AOmega + 0.5 * LK1),
    AOmega + LK1, ATau);
  LK3 := 0.5 * ADt * JointAccel(AArm, APas, ATheta + 0.5 * ADt * (AOmega + 0.5 * LK1),
    AOmega + LK2, ATau);
  LK4 := 0.5 * ADt * JointAccel(AArm, APas, ATheta + ADt * (AOmega + LK3),
    AOmega + 2.0 * LK3, ATau);
  ATheta := ATheta + ADt * (AOmega + (LK1 + LK2 + LK3) / 3.0);
  AOmega := AOmega + (LK1 + 2.0 * LK2 + 2.0 * LK3 + LK4) / 3.0;
end;

function ApplyBodyStop(const APas: TPassiveParams; var ATheta, AOmega: Double): Boolean;
var
  LE: Double;
begin
  { Body contact (report Equation 1.8, ISS-116, ISS-170): a step that ends
    below StopDeg is put back on the stop. An inward velocity (omega < 0)
    is scaled and reversed by the coefficient of restitution e in [0, 1):
    e = 0 gives rigid inelastic contact (default), e > 0 gives a damped
    rebound off the trunk. Returns True when the step hit the stop. }
  Result := False;
  if APas.HasStop and (ATheta < DegToRad(APas.StopDeg)) then
  begin
    ATheta := DegToRad(APas.StopDeg);
    if AOmega < 0.0 then
    begin
      LE := EnsureRange(APas.Restitution, 0.0, 0.99);
      if LE > 0.0 then
        AOmega := -LE * AOmega
      else
        AOmega := 0.0;
    end;
    Result := True;
  end;
end;

function ReferenceDegAtPhase(const ARef: TReference; APhaseRad: Double): Double;
var
  LPhase: Double;
begin
  LPhase := APhaseRad;
  if ARef.PhaseDeg <> 0.0 then
    LPhase := LPhase + DegToRad(ARef.PhaseDeg);
  case ARef.Kind of
    rkSine:
      Result := ARef.OffsetDeg + ARef.AmplitudeDeg * Sin(LPhase);
    rkCosine:
      Result := ARef.OffsetDeg + ARef.AmplitudeDeg * Cos(LPhase);
  else
    { rkOneMinusCos (report Equation 1.13): starts at the offset with zero
      velocity and swings between the offset and offset + 2 A }
    Result := ARef.OffsetDeg + ARef.AmplitudeDeg * (1.0 - Cos(APhaseRad));
  end;
end;

function ReferenceDeg(const ARef: TReference; AT: Double): Double;
begin
  Result := ReferenceDegAtPhase(ARef, 2.0 * Pi * ARef.FrequencyHz * AT);
end;

function ReferencePeakVelocity(const ARef: TReference): Double;
begin
  { Largest angular velocity of the reference (deg/s), the movement speed of
    Problem 4. The same 2 pi f |A| for all three kinds. }
  Result := 2.0 * Pi * ARef.FrequencyHz * Abs(ARef.AmplitudeDeg);
end;

procedure ReferenceRangeDeg(const ARef: TReference; out AMinDeg, AMaxDeg: Double);
begin
  { Smallest and largest angle the reference asks for (deg). The sine and
    the cosine swing over offset -/+ |A|; A (1 - cos) runs from the offset
    to offset + 2A, so its range lies on one side of the offset (ISS-116). }
  if ARef.Kind = rkOneMinusCos then
  begin
    AMinDeg := Min(ARef.OffsetDeg, ARef.OffsetDeg + 2.0 * ARef.AmplitudeDeg);
    AMaxDeg := Max(ARef.OffsetDeg, ARef.OffsetDeg + 2.0 * ARef.AmplitudeDeg);
  end
  else
  begin
    AMinDeg := ARef.OffsetDeg - Abs(ARef.AmplitudeDeg);
    AMaxDeg := ARef.OffsetDeg + Abs(ARef.AmplitudeDeg);
  end;
end;

function TotalEnergy(const AArm: TArmParams; ATheta, AOmega: Double): Double;
begin
  Result := 0.5 * AArm.Io * Sqr(AOmega) + AArm.GravMoment * (1.0 - Cos(ATheta));
end;

function StaticAngleDeg(const AArm: TArmParams; const APas: TPassiveParams; ATau: Double): Double;
var
  LLo, LHi, LMid, LF: Double;
  LI: Integer;
begin
  { Equilibrium of a constant torque: tau = m g l/2 sin(theta) - tau_pas(theta, 0),
    solved by bisection on (-pi, pi). }
  LLo := -Pi;
  LHi := Pi;
  for LI := 1 to 200 do
  begin
    LMid := 0.5 * (LLo + LHi);
    if APas.UseExp then
      LF := AArm.GravMoment * Sin(LMid) - PassiveTorque(APas, LMid, 0.0) - ATau
    else
      LF := AArm.GravMoment * Sin(LMid) + APas.K * (LMid - DegToRad(APas.Theta0Deg)) - ATau;
    if LF > 0 then
      LHi := LMid
    else
      LLo := LMid;
  end;
  Result := RadToDeg(0.5 * (LLo + LHi));
end;

function StoreStride(const ASettings: TSimSettings; ASteps: Integer): Integer;
begin
  if (ASettings.MaxStored <= 0) or (ASteps <= ASettings.MaxStored) then
    Result := 1
  else
    Result := (ASteps + ASettings.MaxStored - 1) div ASettings.MaxStored;
end;

procedure InitResponse(var AResp: TResponse; ACapacity: Integer);
begin
  AResp.Count := 0;
  SetLength(AResp.T, ACapacity);
  SetLength(AResp.ThetaDeg, ACapacity);
  SetLength(AResp.OmegaDeg, ACapacity);
  SetLength(AResp.RefDeg, ACapacity);
  SetLength(AResp.ErrDeg, ACapacity);
  SetLength(AResp.Tau, ACapacity);
  SetLength(AResp.TauPas, ACapacity);
  SetLength(AResp.RmseDeg, ACapacity);
  AResp.Contacts := 0;
end;

procedure StoreSample(var AResp: TResponse; AT, ATheta, AOmega, ARef, AErr, ATau: Double;
  ATauPas: Double = 0.0);
begin
  if AResp.Count >= Length(AResp.T) then
    Exit;
  AResp.T[AResp.Count] := AT;
  AResp.ThetaDeg[AResp.Count] := RadToDeg(ATheta);
  AResp.OmegaDeg[AResp.Count] := RadToDeg(AOmega);
  AResp.RefDeg[AResp.Count] := ARef;
  AResp.ErrDeg[AResp.Count] := AErr;
  AResp.Tau[AResp.Count] := ATau;
  AResp.TauPas[AResp.Count] := ATauPas;
  Inc(AResp.Count);
end;

procedure TrimResponse(var AResp: TResponse);
begin
  SetLength(AResp.T, AResp.Count);
  SetLength(AResp.ThetaDeg, AResp.Count);
  SetLength(AResp.OmegaDeg, AResp.Count);
  SetLength(AResp.RefDeg, AResp.Count);
  SetLength(AResp.ErrDeg, AResp.Count);
  SetLength(AResp.Tau, AResp.Count);
  SetLength(AResp.TauPas, AResp.Count);
  SetLength(AResp.RmseDeg, AResp.Count);
end;

procedure SimulatePassive(const AArm: TArmParams; const APas: TPassiveParams;
  ATheta0Deg, AOmega0Deg: Double; const ASettings: TSimSettings; out AResp: TResponse);
var
  LSteps, LStride, LI: Integer;
  LTheta, LOmega: Double;
begin
  { Passive movement test: the relaxed arm is released from ATheta0Deg and
    moves under gravity and the passive torque only (active tau = 0). Every
    step is stored, because MeasureFreeResponse needs full resolution, and
    TauPas records the net passive resisting torque (ISS-192). }
  LSteps := Round(ASettings.TEnd / ASettings.Dt);
  LStride := 1;
  InitResponse(AResp, LSteps div LStride + 1);
  LTheta := DegToRad(ATheta0Deg);
  LOmega := DegToRad(AOmega0Deg);
  for LI := 0 to LSteps do
  begin
    if LI mod LStride = 0 then
      StoreSample(AResp, LI * ASettings.Dt, LTheta, LOmega, APas.Theta0Deg,
        APas.Theta0Deg - RadToDeg(LTheta), 0.0, PassiveTorque(APas, LTheta, LOmega));
    if LI < LSteps then
    begin
      RKNStep(AArm, APas, LTheta, LOmega, 0.0, ASettings.Dt);
      if ApplyBodyStop(APas, LTheta, LOmega) then
        Inc(AResp.Contacts);
    end;
  end;
  TrimResponse(AResp);
end;

function CrossingTime(const AResp: TResponse; ARest: Double; AIdx: Integer): Double;
var
  LS0, LS1: Double;
begin
  { linear interpolation of the crossing between samples AIdx - 1 and AIdx }
  LS0 := AResp.ThetaDeg[AIdx - 1] - ARest;
  LS1 := AResp.ThetaDeg[AIdx] - ARest;
  Result := AResp.T[AIdx - 1] + LS0 / (LS0 - LS1) * (AResp.T[AIdx] - AResp.T[AIdx - 1]);
end;

function ExtremumBetween(const AResp: TResponse; ARest: Double; AFrom, ATo: Integer): Double;
var
  LI, LK: Integer;
  LYm, LY0, LYp, LDen: Double;
begin
  { largest |theta - rest| between two crossings, refined by the parabola
    through the largest sample and its two neighbours }
  LK := AFrom;
  for LI := AFrom to ATo do
    if Abs(AResp.ThetaDeg[LI] - ARest) > Abs(AResp.ThetaDeg[LK] - ARest) then
      LK := LI;
  Result := Abs(AResp.ThetaDeg[LK] - ARest);
  if (LK > 0) and (LK < AResp.Count - 1) then
  begin
    LYm := Abs(AResp.ThetaDeg[LK - 1] - ARest);
    LY0 := Result;
    LYp := Abs(AResp.ThetaDeg[LK + 1] - ARest);
    LDen := LYm - 2.0 * LY0 + LYp;
    if LDen < 0.0 then
      Result := LY0 - Sqr(LYp - LYm) / (8.0 * LDen);
  end;
end;

function MeasureFreeResponse(const AResp: TResponse; out AWn, AZeta: Double): Boolean;
var
  LRest, LX1, LX2, LTd, LDelta, LWd: Double;
  LI, LFound: Integer;
  LZ: array[0..2] of Integer;
  LS0, LS1: Double;
begin
  { Natural frequency and damping ratio from the released response
    (report Equation 1.10). The first three crossings of the rest
    angle span one damped period Td. The two extrema between them, x1 and
    x2, are half a period apart, so their ratio is the logarithmic
    decrement over half a period:
      d = ln(x1 / x2),  zeta = d / sqrt(pi^2 + d^2),  wn = (2 pi / Td) / sqrt(1 - zeta^2).
    The release amplitude itself is not used, because the first swing from
    a large angle is not yet in the linear range of sin(theta) (ISS-073). }
  Result := False;
  AWn := 0.0;
  AZeta := 0.0;
  if AResp.Count < 4 then
    Exit;
  LRest := AResp.RefDeg[0];
  LFound := 0;
  for LI := 1 to AResp.Count - 1 do
  begin
    LS0 := AResp.ThetaDeg[LI - 1] - LRest;
    LS1 := AResp.ThetaDeg[LI] - LRest;
    if (LS0 <> 0.0) and (Sign(LS0) <> Sign(LS1)) then
    begin
      LZ[LFound] := LI;
      Inc(LFound);
      if LFound = 3 then
        Break;
    end;
  end;
  if LFound < 3 then
    Exit;   { no oscillation (zeta >= 1 or too short a run) }
  LX1 := ExtremumBetween(AResp, LRest, LZ[0], LZ[1]);
  LX2 := ExtremumBetween(AResp, LRest, LZ[1], LZ[2]);
  if (LX1 <= 0.0) or (LX2 <= 0.0) or (LX2 >= LX1) then
    Exit;
  LTd := CrossingTime(AResp, LRest, LZ[2]) - CrossingTime(AResp, LRest, LZ[0]);
  LDelta := Ln(LX1 / LX2);
  AZeta := LDelta / Sqrt(Sqr(Pi) + Sqr(LDelta));
  LWd := 2.0 * Pi / LTd;
  AWn := LWd / Sqrt(1.0 - Sqr(AZeta));
  Result := True;
end;

procedure IdentifyPassive(const AArm: TArmParams; const ATargets: TPassiveTargets;
  AC0, AK0, AReleaseDeg, ATol: Double; AMaxIter: Integer;
  const ASettings: TSimSettings; out AResult: TIdentResult);
var
  LIter: Integer;
  LWn, LZeta: Double;
  LStep: TIdentStep;
begin
  { Iterative computational experiment of Problem 2 (report Section 2.2.2, Equation 1.11).
    Each iteration runs the passive test, measures wn and zeta and corrects
    k and C with the linearised relations wn^2 = (k + m g l/2)/Io and
    2 zeta wn = C/Io:
      k_new = k + Io (wn_t^2 - wn^2),  C_new = C + 2 Io (zeta_t wn_t - zeta wn).
    The iteration stops when both relative errors are below ATol. }
  AResult.Targets := ATargets;
  AResult.Converged := False;
  AResult.Reason := 'maximum number of iterations reached';
  SetLength(AResult.Steps, 0);
  { The identification observes the free oscillation about the rest angle,
    so it runs without the body stop (ISS-116); the stop is a constraint of
    the trunk, not part of the passive joint torque. }
  AResult.Passive := MakePassive(Max(0.0, AC0), Max(0.0, AK0), 0.0, False, 0.0);
  for LIter := 0 to AMaxIter - 1 do
  begin
    SimulatePassive(AArm, AResult.Passive, AReleaseDeg, 0.0, ASettings, AResult.Response);
    if not MeasureFreeResponse(AResult.Response, LWn, LZeta) then
    begin
      { No second crossing: the arm is (over)damped. Halve C and retry. }
      LStep.Iter := LIter;
      LStep.C := AResult.Passive.C;
      LStep.K := AResult.Passive.K;
      LStep.Wn := 0.0;
      LStep.Zeta := 1.0;
      LStep.WnErr := 1.0;
      LStep.ZetaErr := 1.0;
      SetLength(AResult.Steps, Length(AResult.Steps) + 1);
      AResult.Steps[High(AResult.Steps)] := LStep;
      AResult.Passive.C := 0.5 * AResult.Passive.C;
      Continue;
    end;
    LStep.Iter := LIter;
    LStep.C := AResult.Passive.C;
    LStep.K := AResult.Passive.K;
    LStep.Wn := LWn;
    LStep.Zeta := LZeta;
    LStep.WnErr := (LWn - ATargets.WnTarget) / ATargets.WnTarget;
    LStep.ZetaErr := (LZeta - ATargets.ZetaLit) / ATargets.ZetaLit;
    SetLength(AResult.Steps, Length(AResult.Steps) + 1);
    AResult.Steps[High(AResult.Steps)] := LStep;
    if (Abs(LStep.WnErr) < ATol) and (Abs(LStep.ZetaErr) < ATol) then
    begin
      AResult.Converged := True;
      AResult.Reason := 'converged';
      Exit;
    end;
    AResult.Passive.K := Max(0.0, AResult.Passive.K +
      AArm.Io * (Sqr(ATargets.WnTarget) - Sqr(LWn)));
    AResult.Passive.C := Max(0.0, AResult.Passive.C +
      2.0 * AArm.Io * (ATargets.ZetaLit * ATargets.WnTarget - LZeta * LWn));
  end;
  SimulatePassive(AArm, AResult.Passive, AReleaseDeg, 0.0, ASettings, AResult.Response);
end;

function ClampGains(const AG, AMin, AMax: TPIDGains): TPIDGains;
begin
  Result.Kp := EnsureRange(AG.Kp, AMin.Kp, AMax.Kp);
  Result.Ki := EnsureRange(AG.Ki, AMin.Ki, AMax.Ki);
  Result.Kd := EnsureRange(AG.Kd, AMin.Kd, AMax.Kd);
end;

{ TTrackStepper }

constructor TTrackStepper.Create(const AArm: TArmParams; const APas: TPassiveParams;
  const ARef: TReference; const AGains: TPIDGains; const ASettings: TSimSettings;
  const AAdapt: TAdaptSettings; AStartDeg: Double = 0.0);
begin
  inherited Create;
  FArm := AArm;
  FPas := APas;
  FRef := ARef;
  FSettings := ASettings;
  FAdapt := AAdapt;
  FGains := AGains;
  FTheta := DegToRad(AStartDeg);
  if FPas.HasStop and (FTheta < DegToRad(FPas.StopDeg)) then
    FTheta := DegToRad(FPas.StopDeg);
  FOmega := 0.0;
  FPhaseBase := 0.0;
  FPhaseT0 := 0.0;
  FResetDeriv := False;
  if ARef.FrequencyHz > 0 then
    FCycleSteps := Max(1, Round(1.0 / (ARef.FrequencyHz * ASettings.Dt)))
  else
    FCycleSteps := High(Integer);
  FCycle.Cycle := 0;
  FCycle.TStart := 0.0;
  FCycle.Gains := FGains;
  FLastOutT := -1.0;
end;

function TTrackStepper.GetSimTime: Double;
begin
  Result := FIndex * FSettings.Dt;
end;

{ End of a reference cycle: its RMSE is recorded and, in the per-cycle
  mode, every gain moves by -eta dV/dp (report Equations 1.16 and 1.17). }
procedure TTrackStepper.CloseCycle(out ARec: TCycleRecord);
begin
  FCycle.RMSE := Sqrt(FCycE2 / FInCycle);
  ARec := FCycle;
  if (FAdapt.StopRMSE > 0) and (FCycle.RMSE < FAdapt.StopRMSE) then
    FFrozen := True;
  if (FAdapt.Mode = amPerCycle) and (not FFrozen) then
    FGains := ClampGains(MakeGains(
      FGains.Kp - FAdapt.EtaKp * FGradKp / FInCycle,
      FGains.Ki - FAdapt.EtaKi * FGradKi / FInCycle,
      FGains.Kd - FAdapt.EtaKd * FGradKd / FInCycle),
      FAdapt.GainMin, FAdapt.GainMax);
  FGradKp := 0.0;
  FGradKi := 0.0;
  FGradKd := 0.0;
  FCycE2 := 0.0;
  FInCycle := 0;
  FCycle.Cycle := FCycle.Cycle + 1;
  FCycle.TStart := FIndex * FSettings.Dt;   { FIndex already points at the next sample }
  FCycle.Gains := FGains;
end;

{ Passive release of the real-time run (Problem 2): the arm starts at rest
  at AReleaseDeg and moves with tau = 0 (SimulatePassive sample by sample,
  test case C12). Call it before the first Step. }
procedure TTrackStepper.SetPassive(AReleaseDeg: Double);
begin
  FPassive := True;
  FTheta := DegToRad(AReleaseDeg);
  if FPas.HasStop and (FTheta < DegToRad(FPas.StopDeg)) then
    FTheta := DegToRad(FPas.StopDeg);
  FOmega := 0.0;
  FAdapt.Mode := amNone;
  FCycleSteps := High(Integer);   { no reference cycles }
end;

{ Live parameter updates during a real-time run (ISS-173). }
procedure TTrackStepper.UpdatePassive(const APas: TPassiveParams);
begin
  FPas := APas;
  FPas.Restitution := EnsureRange(FPas.Restitution, 0.0, 0.99);
end;

procedure TTrackStepper.UpdateReference(const ARef: TReference);
var
  LTNow, LTwoPi: Double;
begin
  { Anchor the phase at the current simulation time when f changes so the
    reference stays C0 continuous without a phase jump or derivative spike. }
  LTNow := FIndex * FSettings.Dt;
  if not SameValue(ARef.FrequencyHz, FRef.FrequencyHz, 1.0e-12) then
  begin
    LTwoPi := 2.0 * Pi;
    FPhaseBase := FPhaseBase + LTwoPi * FRef.FrequencyHz * (LTNow - FPhaseT0);
    FPhaseBase := FPhaseBase - LTwoPi * Floor(FPhaseBase / LTwoPi);
    FPhaseT0 := LTNow;
    if ARef.FrequencyHz > 0 then
      FCycleSteps := Max(1, Round(1.0 / (ARef.FrequencyHz * FSettings.Dt)))
    else
      FCycleSteps := High(Integer);
  end;
  if (not SameValue(ARef.AmplitudeDeg, FRef.AmplitudeDeg, 1.0e-12)) or
    (not SameValue(ARef.OffsetDeg, FRef.OffsetDeg, 1.0e-12)) or
    (not SameValue(ARef.PhaseDeg, FRef.PhaseDeg, 1.0e-12)) or
    (ARef.Kind <> FRef.Kind) then
    FResetDeriv := True;
  FRef := ARef;
end;

procedure TTrackStepper.UpdateGains(const AGains: TPIDGains);
begin
  FGains := AGains;
  FCycle.Gains := FGains;
end;

{ One sample at t = n dt: reference, error, PID torque (report Equation
  1.14), adaptation and, when AIntegrate is True, one RKN step of
  Equation 1.8 to t = (n + 1) dt. Returns False once the arm has
  diverged. }
function TTrackStepper.Step(AIntegrate: Boolean; out ASample: TTrackSample): Boolean;
var
  LT, LRef, LErr, LDe, LIeTrial, LTau, LTauRaw: Double;
begin
  Result := not FDiverged;
  ASample.CycleClosed := False;
  if FDiverged then
    Exit;
  LT := FIndex * FSettings.Dt;
  if FPassive then
  begin
    { passive release (Problem 2): no active torque; the error is the
      deviation from the rest angle theta0 }
    LRef := FPas.Theta0Deg;
    LErr := LRef - RadToDeg(FTheta);
    LDe := 0.0;
    LTau := 0.0;
  end
  else
  begin
    if FPhaseT0 = 0.0 then
      LRef := ReferenceDeg(FRef, LT)
    else
      LRef := ReferenceDegAtPhase(FRef, FPhaseBase + 2.0 * Pi * FRef.FrequencyHz * (LT - FPhaseT0));
    LErr := LRef - RadToDeg(FTheta);
    if (FIndex = 0) or FResetDeriv then
    begin
      FErrOld := LErr;   { no derivative kick at t = 0 (ISS-056) or on live amplitude step (ISS-173) }
      FResetDeriv := False;
    end;
    LDe := (LErr - FErrOld) / FSettings.Dt;
    FErrOld := LErr;
    LIeTrial := FIe + LErr * FSettings.Dt;
    LTauRaw := FGains.Kp * LErr + FGains.Ki * LIeTrial + FGains.Kd * LDe;
    if (FSettings.TauLimit > 0) and (Abs(LTauRaw) > FSettings.TauLimit) then
    begin
      { saturated: the integrator is only updated when the error pulls the
        torque back inside the limit (conditional integration) }
      LTau := Sign(LTauRaw) * FSettings.TauLimit;
      if Sign(LErr) <> Sign(LTauRaw) then
        FIe := LIeTrial;
    end
    else
    begin
      LTau := LTauRaw;
      FIe := LIeTrial;
    end;
  end;

  ASample.T := LT;
  ASample.ThetaDeg := RadToDeg(FTheta);
  ASample.OmegaDeg := RadToDeg(FOmega);
  ASample.RefDeg := LRef;
  ASample.ErrDeg := LErr;
  ASample.Tau := LTau;
  ASample.TauPas := PassiveTorque(FPas, FTheta, FOmega);
  ASample.Gains := FGains;
  FSumE2 := FSumE2 + Sqr(LErr);
  FSumTau2 := FSumTau2 + Sqr(LTau);
  Inc(FCount);
  if Abs(LErr) > FSettings.SettleBandDeg then
    FLastOutT := LT;
  FMaxAbsTau := Max(FMaxAbsTau, Abs(LTau));

  { adaptation (report Equations 1.16 and 1.17) }
  FCycE2 := FCycE2 + Sqr(LErr);
  FGradKp := FGradKp - LErr * LErr;
  FGradKi := FGradKi - LErr * FIe;
  FGradKd := FGradKd - LErr * LDe;
  Inc(FInCycle);
  if FAdapt.Mode = amPerSample then
  begin
    if not FFrozen then
      FGains := ClampGains(MakeGains(
        FGains.Kp - FAdapt.EtaKp * (-LErr * LErr) * FSettings.Dt,
        FGains.Ki - FAdapt.EtaKi * (-LErr * FIe) * FSettings.Dt,
        FGains.Kd - FAdapt.EtaKd * (-LErr * LDe) * FSettings.Dt),
        FAdapt.GainMin, FAdapt.GainMax);
    FGradKp := 0.0;
    FGradKi := 0.0;
    FGradKd := 0.0;
  end;
  Inc(FIndex);
  if FInCycle >= FCycleSteps then
  begin
    CloseCycle(ASample.Cycle);
    ASample.CycleClosed := True;
  end;

  if AIntegrate then
  begin
    RKNStep(FArm, FPas, FTheta, FOmega, LTau, FSettings.Dt);
    if ApplyBodyStop(FPas, FTheta, FOmega) then
      Inc(FContacts);
    if (Abs(FTheta) > DegToRad(C_DIVERGE_DEG)) or IsNan(FTheta) then
      FDiverged := True;
  end;
end;

{ At the end of a batch run: a last partial cycle of at least half a
  period is recorded too. }
function TTrackStepper.ClosePartialCycle(out ARec: TCycleRecord): Boolean;
begin
  Result := (FInCycle > 0) and (2 * FInCycle >= FCycleSteps);
  if Result then
    CloseCycle(ARec);
end;

function TTrackStepper.RunningRMSE: Double;
begin
  if FCount > 0 then
    Result := Sqrt(FSumE2 / FCount)
  else
    Result := 0.0;
end;

function TTrackStepper.RunningRMSTau: Double;
begin
  if FCount > 0 then
    Result := Sqrt(FSumTau2 / FCount)
  else
    Result := 0.0;
end;

procedure SimulateTracking(const AArm: TArmParams; const APas: TPassiveParams;
  const ARef: TReference; const AGains: TPIDGains; const ASettings: TSimSettings;
  const AAdapt: TAdaptSettings; out AResult: TTrackResult; AStartDeg: Double = 0.0);
var
  LSteps, LStride, LI, LLastOut: Integer;
  LSumE2, LSumTau2, LSumE2Settled: Double;
  LErrs: array of Double;
  LSettledCount: Integer;
  LStepper: TTrackStepper;
  LS: TTrackSample;
  LRec: TCycleRecord;

  procedure AddCycle(const ACycle: TCycleRecord);
  begin
    SetLength(AResult.Cycles, Length(AResult.Cycles) + 1);
    AResult.Cycles[High(AResult.Cycles)] := ACycle;
  end;

begin
  { Closed-loop tracking of Problems 3 and 4 (report Sections 2.2.3, 2.2.4). }
  AResult.Gains0 := AGains;
  LSteps := Round(ASettings.TEnd / ASettings.Dt);
  LStride := StoreStride(ASettings, LSteps + 1);
  InitResponse(AResult.Response, LSteps div LStride + 2);
  SetLength(AResult.Cycles, 0);
  SetLength(LErrs, LSteps + 1);
  FillChar(AResult.Metrics, SizeOf(AResult.Metrics), 0);
  LSumE2 := 0.0;
  LSumTau2 := 0.0;
  LStepper := TTrackStepper.Create(AArm, APas, ARef, AGains, ASettings, AAdapt, AStartDeg);
  try
    for LI := 0 to LSteps do
    begin
      LStepper.Step(LI < LSteps, LS);
      LErrs[LI] := LS.ErrDeg;
      LSumE2 := LSumE2 + Sqr(LS.ErrDeg);
      LSumTau2 := LSumTau2 + Sqr(LS.Tau);
      AResult.Metrics.MaxAbsErr := Max(AResult.Metrics.MaxAbsErr, Abs(LS.ErrDeg));
      AResult.Metrics.MaxAbsTau := Max(AResult.Metrics.MaxAbsTau, Abs(LS.Tau));
      if LS.T >= 0.1 then
        AResult.Metrics.MaxAbsTauAfter := Max(AResult.Metrics.MaxAbsTauAfter, Abs(LS.Tau));
      if LI mod LStride = 0 then
      begin
        StoreSample(AResult.Response, LS.T, DegToRad(LS.ThetaDeg), DegToRad(LS.OmegaDeg), LS.RefDeg,
          LS.ErrDeg, LS.Tau, LS.TauPas);
        AResult.Response.RmseDeg[AResult.Response.Count - 1] := Sqrt(LSumE2 / (LI + 1));
      end;
      if LS.CycleClosed then
        AddCycle(LS.Cycle);
      if (LI = LSteps) and LStepper.ClosePartialCycle(LRec) then
        AddCycle(LRec);
      if LStepper.Diverged then
      begin
        AResult.Metrics.Diverged := True;
        LSteps := LI + 1;
        Break;
      end;
    end;
    AResult.GainsEnd := LStepper.Gains;
    AResult.Metrics.ContactSteps := LStepper.Contacts;
  finally
    LStepper.Free;
  end;
  TrimResponse(AResult.Response);

  AResult.Metrics.RMSE := Sqrt(LSumE2 / (LSteps + 1));
  AResult.Metrics.RMSTau := Sqrt(LSumTau2 / (LSteps + 1));
  { settling time: last sample outside the band }
  LLastOut := -1;
  for LI := 0 to Min(LSteps, High(LErrs)) do
    if Abs(LErrs[LI]) > ASettings.SettleBandDeg then
      LLastOut := LI;
  if AResult.Metrics.Diverged or (LLastOut >= Min(LSteps, High(LErrs))) then
  begin
    AResult.Metrics.SettlingTime := -1.0;
    AResult.Metrics.RMSESettled := -1.0;
  end
  else
  begin
    AResult.Metrics.SettlingTime := (LLastOut + 1) * ASettings.Dt;
    LSumE2Settled := 0.0;
    LSettledCount := 0;
    for LI := LLastOut + 1 to Min(LSteps, High(LErrs)) do
    begin
      LSumE2Settled := LSumE2Settled + Sqr(LErrs[LI]);
      Inc(LSettledCount);
    end;
    if LSettledCount > 0 then
      AResult.Metrics.RMSESettled := Sqrt(LSumE2Settled / LSettledCount)
    else
      AResult.Metrics.RMSESettled := -1.0;
  end;
end;

procedure GridSearchGains(const AArm: TArmParams; const APas: TPassiveParams;
  const ARef: TReference; const ASettings: TSimSettings;
  const AKp, AKi, AKd: array of Double; out AResult: TGridResult);
var
  LA, LB, LC: Integer;
  LRes: TTrackResult;
  LAdapt: TAdaptSettings;
  LSettings: TSimSettings;
  LBestRMSE: Double;
  LBestRMSEGains: TPIDGains;
  LBestRMSEMetrics: TTrackMetrics;
begin
  { Problem 3 gain search (report Section 2.2.3). Every gain set of the grid
    is simulated. A set passes when its RMSE is below the criterion, its
    error settles inside the settling band before the end of the run and it
    never drives the arm against the body stop (ISS-116). Among
    the passing sets the one with the smallest peak torque is chosen (the
    lowest effort that meets the handout criterion). If no set passes, the set with the lowest RMSE is
    returned and Found stays False. }
  LAdapt := DefaultAdaptSettings;
  LAdapt.Mode := amNone;
  LSettings := ASettings;
  LSettings.MaxStored := 2;
  AResult.Found := False;
  AResult.Evaluated := 0;
  AResult.Passing := 0;
  LBestRMSE := MaxDouble;
  FillChar(LBestRMSEMetrics, SizeOf(LBestRMSEMetrics), 0);
  LBestRMSEGains := MakeGains(0, 0, 0);
  for LA := 0 to High(AKp) do
    for LB := 0 to High(AKi) do
      for LC := 0 to High(AKd) do
      begin
        SimulateTracking(AArm, APas, ARef, MakeGains(AKp[LA], AKi[LB], AKd[LC]),
          LSettings, LAdapt, LRes);
        Inc(AResult.Evaluated);
        if LRes.Metrics.Diverged then
          Continue;
        if LRes.Metrics.RMSE < LBestRMSE then
        begin
          LBestRMSE := LRes.Metrics.RMSE;
          LBestRMSEGains := LRes.Gains0;
          LBestRMSEMetrics := LRes.Metrics;
        end;
        if (LRes.Metrics.RMSE < C_RMSE_CRITERION) and (LRes.Metrics.SettlingTime >= 0) and
          (LRes.Metrics.ContactSteps = 0) then
        begin
          Inc(AResult.Passing);
          if (not AResult.Found) or
            (LRes.Metrics.MaxAbsTau < AResult.BestMetrics.MaxAbsTau - 1.0e-9) or
            ((Abs(LRes.Metrics.MaxAbsTau - AResult.BestMetrics.MaxAbsTau) <= 1.0e-9) and
             (LRes.Metrics.RMSE < AResult.BestMetrics.RMSE)) then
          begin
            AResult.Found := True;
            AResult.Best := LRes.Gains0;
            AResult.BestMetrics := LRes.Metrics;
          end;
        end;
      end;
  if not AResult.Found then
  begin
    AResult.Best := LBestRMSEGains;
    AResult.BestMetrics := LBestRMSEMetrics;
  end;
end;

end.

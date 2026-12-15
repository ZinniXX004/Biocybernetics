unit Unit1;

{
  Unit1.pas - Main form of the knee joint model parameter identification
  program (Biocybernetics Assignment 5).

  Author : Jeremia Christ Immanuel Manalu (5023231017)

  Layout
    Left column   Run card (Simulate, fast Identify, Stop, START REAL-TIME
        with its speed) above the inputs of the active tab: data, subject,
        the seven values of Equation 1.4 with Save parameters and Load
        parameters, and the gradient descent settings.
    Right column  OpenGL view of the knee (KneeView.pas) with the camera
        controls. It sits outside the tabs, so it stays visible on every
        tab and follows every run.
    Tabs
      Knee joint identification   data and model angle (Equation 1.3), J
          and RMSE per iteration (Equation 1.7), parameter trajectories
      Torque, phase plane and residual   torques against theta with the
          rest angle and the present state, phase plane, residual e(t)
          and tau_p(t)
      LSE example   the sine frequency example of the problem sheet

  Real-time run (START REAL-TIME, then STOP)
    The swing of the selected trial is drawn sample by sample at the
    chosen speed (x1 = the 12 s of a trial take 12 s) on the 3D view and on
    the charts of both tabs, pass after pass, until STOP is pressed. With
    "Update the parameters after each pass" one LSE iteration (Equation
    2.5) is made at the end of every pass, as the earlier student programs
    update their parameters once per epoch; after convergence the run goes
    on with the identified values. Identify gives the same parameters
    without the animation (TestKnee C17).

  Every control and chart is designed in Unit1.dfm. Buttons and cards are
  TPanels; the interposer class below only paints them (gradient, hover and
  pressed state) according to their Tag, so they stay visible in the Form
  Designer. Tag 20 is the OpenGL host, painted by OnGLPaint only. The code
  reads the inputs and fills the series.

  The identification runs a few iterations per timer tick, so the window
  stays responsive; Stop ends it and keeps the best parameters so far.

  Keys and mouse: F1 opens the equation sheet (Unit2), F2 the figures of
  the problem sheet and the lectures behind the active tab (FigureViewer,
  purple button Reference figures). Over a chart the
  nearest point shows its values, the wheel zooms at the cursor (Shift +
  wheel: x axis only), a drag to the lower right zooms into a box, a right
  drag pans and a double click restores the full view. On the 3D view a
  left drag orbits the camera, the wheel zooms and a double click resets
  the view. Only the knee angle of the model moves in the 3D view.
}

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, System.Types, System.Math, System.UITypes, Vcl.Graphics, Vcl.Controls,
  Vcl.Forms, Vcl.Dialogs, Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.Grids, Vcl.ValEdit,
  Vcl.ComCtrls, Vcl.GraphUtil, Vcl.Imaging.pngimage, VCLTee.TeEngine,
  VCLTee.TeeProcs, VCLTee.Chart, VCLTee.Series, VclTee.TeeGDIPlus, KneeModel, LseDemo, KneeView;

type
  { Interposer: the TPanels of Unit1.dfm become this class at run time.
    Tag 0 = normal panel, 1 to 9 = button colours, 11 = page header,
    10 and 12 to 16 = card with a gradient title strip whose colour shows
    the role of the card: 10 actions (blue), 12 editable inputs (green),
    13 messages and warnings (red to orange), 14 computed results (teal).
    Button Tag 9 = START REAL-TIME (orange); while it runs the Tag is 3
    (red) and the caption STOP. Button Tag 17 = Reference figures (deep
    purple).
    Tag 20 = OpenGL host: no background erase, painted by OnGLPaint. }
  TPanel = class(Vcl.ExtCtrls.TPanel)
  private
    FHover: Boolean;
    FDown: Boolean;
    function IsButton: Boolean;
    function IsCard: Boolean;
    procedure CMMouseEnter(var Message: TMessage); message CM_MOUSEENTER;
    procedure CMMouseLeave(var Message: TMessage); message CM_MOUSELEAVE;
    procedure CMEnabledChanged(var Message: TMessage); message CM_ENABLEDCHANGED;
    procedure WMEraseBkgnd(var Message: TWMEraseBkgnd); message WM_ERASEBKGND;
  protected
    procedure Paint; override;
    procedure MouseDown(Button: TMouseButton; Shift: TShiftState; X, Y: Integer); override;
    procedure MouseUp(Button: TMouseButton; Shift: TShiftState; X, Y: Integer); override;
  public
    OnGLPaint: TNotifyEvent;
  end;

  { Interposer: every TChart of Unit1.dfm. While the mouse moves over the
    plot area without a pressed button, the point of the visible series
    nearest to the cursor is marked; TForm1.ChartAfterDraw draws the
    cross-hair and the value box. }
  TChart = class(VCLTee.Chart.TChart)
  private
    FHoverSeries: TChartSeries;
    FHoverIndex: Integer;
    procedure SetHover(ASeries: TChartSeries; AIndex: Integer);
    procedure CMMouseLeave(var Message: TMessage); message CM_MOUSELEAVE;
  protected
    procedure MouseMove(Shift: TShiftState; X, Y: Integer); override;
  end;

  { One run (simulation or identification result) laid out for plotting:
    X is the time axis (s), the angles are in deg, NaN where the model
    stopped early. }
  TRunCurves = record
    Count: Integer;
    X: TVector;
    DataDeg: TVector;
    ModelDeg: TVector;
    OmegaDeg: TVector;    { model theta' (deg/s) }
    DataOmegaDeg: TVector; { measured theta' by central difference (deg/s) }
    Tau: TVector;         { passive torque (N m) }
  end;

  TForm1 = class(TForm)
    lblTitle: TLabel;
    lblSubtitle: TLabel;
    btnEquations: TPanel;
    btnReference: TPanel;
    btnExportCSV: TPanel;
    btnExportPNG: TPanel;
    btnClear: TPanel;
    btnExit: TPanel;
    pnlHeader: TPanel;
    redResult: TRichEdit;
    cardResult: TPanel;
    redLog: TRichEdit;
    cardLog: TPanel;
    pnlBottom: TPanel;
    btnSimulate: TPanel;
    btnIdentify: TPanel;
    btnStop: TPanel;
    btnRealTime: TPanel;
    cbSpeed: TComboBox;
    chkRTUpdate: TCheckBox;
    cardRun: TPanel;
    lblDataFile: TLabel;
    rgTrial: TRadioGroup;
    vleData: TValueListEditor;
    btnLoad: TPanel;
    lblEpochInfo: TLabel;
    cardData: TPanel;
    vleBody: TValueListEditor;
    btnPresetDefault: TPanel;
    btnPresetOwn: TPanel;
    cardBody: TPanel;
    vleParams: TValueListEditor;
    lblIdentify: TLabel;
    chkIdC: TCheckBox;
    chkIdK1: TCheckBox;
    chkIdK2: TCheckBox;
    chkIdK3: TCheckBox;
    chkIdK4: TCheckBox;
    chkIdPhi1: TCheckBox;
    chkIdPhi2: TCheckBox;
    btnDefaults: TPanel;
    btnSaveParams: TPanel;
    btnLoadParams: TPanel;
    cardParams: TPanel;
    vleOpt: TValueListEditor;
    lblIterCount: TLabel;
    chkScaled: TCheckBox;
    chkNonNegK1: TCheckBox;
    chkHyperStop: TCheckBox;
    cardOpt: TPanel;
    sbxIdSide: TScrollBox;
    lblYaw: TLabel;
    tbYaw: TTrackBar;
    lblYawVal: TLabel;
    lblPitch: TLabel;
    tbPitch: TTrackBar;
    lblPitchVal: TLabel;
    lblZoom: TLabel;
    tbZoom: TTrackBar;
    lblZoomVal: TLabel;
    btnResetView: TPanel;
    chkLabels3D: TCheckBox;
    pnlCam: TPanel;
    btnPlay: TPanel;
    tbAnim: TTrackBar;
    chkGhost: TCheckBox;
    chkSlow: TCheckBox;
    lblAnim: TLabel;
    pnlAnim: TPanel;
    pnlGL: TPanel;
    lblLegend3D: TLabel;
    cardView: TPanel;
    splView: TSplitter;
    serData: TPointSeries;
    serStart: TFastLineSeries;
    serModel: TFastLineSeries;
    serCursor: TFastLineSeries;
    chtFit: TChart;
    serJ: TFastLineSeries;
    serRmse: TFastLineSeries;
    chtJ: TChart;
    serPc: TFastLineSeries;
    serPk1: TFastLineSeries;
    serPk2: TFastLineSeries;
    serPk3: TFastLineSeries;
    serPk4: TFastLineSeries;
    serPphi1: TFastLineSeries;
    serPphi2: TFastLineSeries;
    chtParam: TChart;
    gpIdent: TGridPanel;
    pnlIdBg: TPanel;
    tsIdent: TTabSheet;
    serTGrav: TFastLineSeries;
    serTExt: TFastLineSeries;
    serTFlex: TFastLineSeries;
    serTSum: TFastLineSeries;
    serTEq: TPointSeries;
    serTNow: TPointSeries;
    chtTorque: TChart;
    serPhData: TPointSeries;
    serPhModel: TFastLineSeries;
    chtPhase: TChart;
    serErr: TFastLineSeries;
    serErrStart: TFastLineSeries;
    chtErr: TChart;
    serTauP: TFastLineSeries;
    serTauG: TFastLineSeries;
    chtTauT: TChart;
    gpAn: TGridPanel;
    pnlAnBg: TPanel;
    tsAnalysis: TTabSheet;
    vleLse: TValueListEditor;
    rgLseForm: TRadioGroup;
    cardLseIn: TPanel;
    btnLseRun: TPanel;
    btnLseDefaults: TPanel;
    chkLseAnimate: TCheckBox;
    cardLseRun: TPanel;
    pnlLseSide: TPanel;
    serLsePlant: TFastLineSeries;
    serLseModel: TFastLineSeries;
    chtLseOut: TChart;
    serLseErr: TFastLineSeries;
    serLseGrad: TFastLineSeries;
    chtLseErr: TChart;
    serLseMu: TFastLineSeries;
    chtLseMu: TChart;
    serLseF: TFastLineSeries;
    serLseFsys: TFastLineSeries;
    chtLseF: TChart;
    gpLse: TGridPanel;
    pnlLseBg: TPanel;
    tsLse: TTabSheet;
    pnlSide: TPanel;
    PageControl1: TPageControl;
    pnlWork: TPanel;
    StatusBar1: TStatusBar;
    SaveDialogCSV: TSaveDialog;
    SaveDialogPNG: TSaveDialog;
    OpenDialogDat: TOpenDialog;
    tmrIdent: TTimer;
    tmrAnim: TTimer;
    tmrRT: TTimer;
    tmrLse: TTimer;
    SaveDialogParam: TSaveDialog;
    OpenDialogParam: TOpenDialog;
    procedure FormCreate(Sender: TObject);
    procedure FormDestroy(Sender: TObject);
    procedure FormKeyDown(Sender: TObject; var Key: Word; Shift: TShiftState);
    procedure btnEquationsClick(Sender: TObject);
    procedure btnReferenceClick(Sender: TObject);
    procedure btnExportCSVClick(Sender: TObject);
    procedure btnExportPNGClick(Sender: TObject);
    procedure btnClearClick(Sender: TObject);
    procedure btnExitClick(Sender: TObject);
    procedure rgTrialClick(Sender: TObject);
    procedure btnLoadClick(Sender: TObject);
    procedure btnPresetDefaultClick(Sender: TObject);
    procedure btnPresetOwnClick(Sender: TObject);
    procedure btnDefaultsClick(Sender: TObject);
    procedure btnSimulateClick(Sender: TObject);
    procedure btnIdentifyClick(Sender: TObject);
    procedure btnStopClick(Sender: TObject);
    procedure btnPlayClick(Sender: TObject);
    procedure tbAnimChange(Sender: TObject);
    procedure chkGhostClick(Sender: TObject);
    procedure pnlGLDblClick(Sender: TObject);
    procedure pnlGLMouseDown(Sender: TObject; Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
    procedure pnlGLMouseMove(Sender: TObject; Shift: TShiftState; X, Y: Integer);
    procedure pnlGLMouseUp(Sender: TObject; Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
    procedure pnlGLResize(Sender: TObject);
    procedure ChartAfterDraw(Sender: TObject);
    procedure ChartDblClick(Sender: TObject);
    procedure btnLseRunClick(Sender: TObject);
    procedure btnLseDefaultsClick(Sender: TObject);
    procedure PageControl1Change(Sender: TObject);
    procedure tmrIdentTimer(Sender: TObject);
    procedure tmrAnimTimer(Sender: TObject);
    procedure btnRealTimeClick(Sender: TObject);
    procedure cbSpeedChange(Sender: TObject);
    procedure tmrRTTimer(Sender: TObject);
    procedure tmrLseTimer(Sender: TObject);
    procedure btnSaveParamsClick(Sender: TObject);
    procedure btnLoadParamsClick(Sender: TObject);
    procedure tbCameraChange(Sender: TObject);
    procedure btnResetViewClick(Sender: TObject);
  private
    FData: TKneeData;
    FHaveData: Boolean;
    FSamplesUsed: Integer;      { samples per trial used by DetectTrials }
    FOffsetUsed: Integer;       { release offset (samples) used by DetectTrials (ISS-169) }
    FTrials: TTrialArray;       { all trials of the data file }
    FSel: TTrialArray;          { trials of the last run }
    FAnthro: TAnthro;           { subject of the last run }
    FIdent: TKneeIdentifier;    { running identification, nil otherwise }
    FStopRequest: Boolean;
    FPlateauWarned: Boolean;
    FTickCount: Integer;
    FPlotted: Integer;          { history points already in the J and parameter charts }
    FEval: TEvaluation;         { last simulation or identification result }
    FHaveEval: Boolean;
    FParams: TParams;           { parameters of FEval }
    FIdentText: string;         { summary line of the last identification }
    FRun: TRunCurves;           { FEval laid out for plotting and animation }
    FView: TKneeView;
    FGLFailed: Boolean;
    FDragging: Boolean;
    FDragPt: TPoint;
    FAnimIndex: Integer;
    FAnimTick: Cardinal;
    FAnimStartIndex: Integer;
    FSyncTrack: Boolean;
    FLastError: string;         { last unexpected error and when it was shown }
    FLastErrorTime: TDateTime;
    FSyncCam: Boolean;          { camera track bars set by the program }
    FRTActive: Boolean;         { real-time run in progress }
    FRTPass: Integer;           { passes started }
    FRTDrawn: Integer;          { samples of the present pass already drawn }
    FRTPassTick: Cardinal;      { start of the present pass (ms) }
    FRTRunTick: Cardinal;       { start of the run (ms) }
    FHasHyperStop: Boolean;     { active hyperextension stop for simulation and 3D view }
    FHyperStopDeg: Double;      { active hyperextension stop limit (deg, <= 0) }
    FParamsFromIdent: Boolean;  { True when vleParams holds a prior identification result (ISS-166) }
    FHasInitRmse: Boolean;      { True once initial/recall RMSE is known for the chtFit HUD (ISS-191) }
    FInitRmseDeg: Double;       { RMSE before training (or at recall/simulate) }
    FTargetRmseShown: Double;   { Target RMSE shown on the chtFit HUD }
    FHudMode: string;           { 'Recall', 'Simulate', 'Identify', 'Real-Time', 'Idle' }
    FLastMu0: Double;
    FLastMu: Double;
    FLastIter: Integer;
    FLastPlateau: Boolean;
    FLastTargetHit: Boolean;
    FLseActive: Boolean;        { standalone LSE sample animation running on Tab 3 (ISS-167) }
    FRTLseReady: Boolean;       { True when Tab 3 LSE charts run together with START REAL-TIME }
    FLseRes: TLseResult;
    FLseFsys: Double;
    FLseTs: Double;
    FLseIdx: Integer;
    FLseStartTick: Cardinal;
    procedure AppException(Sender: TObject; E: Exception);
    procedure SetStatus(const AText: string);
    procedure Log(const ALevel, AText: string);
    procedure Warn(const AText: string);
    procedure Fail(const AText: string);
    function ReadValue(AVle: TValueListEditor; const AKey: string; out AValue: Double): Boolean;
    function ReadRange(AVle: TValueListEditor; const AKey: string; AMin, AMax: Double; out AValue: Double): Boolean;
    function ReadCount(AVle: TValueListEditor; const AKey: string; AMin, AMax: Integer; out AValue: Integer): Boolean;
    function ReadAnthro(out AAnthro: TAnthro): Boolean;
    function ReadParams(out AP: TParams): Boolean;
    function ReadMask(out AMask: TParamMask): Boolean;
    function ReadHyperStop(out AHasStop: Boolean; out AStopDeg: Double): Boolean;
    function ReadSettings(out ASet: TIdentSettings): Boolean;
    function ReadTrials(out ASel: TTrialArray; out ASubSteps: Integer): Boolean;
    procedure ShowParams(const AP: TParams);
    function LoadDataFile(const AFileName: string; AQuiet: Boolean): Boolean;
    procedure FindDefaultData;
    procedure SetBusy(ABusy: Boolean);
    procedure ClearChart(AChart: TChart);
    procedure ResetChart(AChart: TChart);
    procedure ClearRunOutputs;
    procedure ZoomAxis(AAxis: TChartAxis; const AFactor, ACenter: Double);
    procedure ZoomChart(AChart: TChart; const AFactor: Double; const APoint: TPoint; AXOnly: Boolean);
    function TrialX(ATrial, AK: Integer): Double;
    function MakeCurves(const AEval: TEvaluation): TRunCurves;
    procedure PlotData;
    procedure PlotRun(const AEval: TEvaluation; AStart: Boolean);
    procedure PlotTorques(const AP: TParams);
    procedure UpdateIdentCharts;
    procedure UpdateIterLabel(AIter: Integer; const ADetail: string; AColor: TColor);
    function EpochSummaryText: string;
    function CurrentTargetRmse: Double;
    procedure UpdateFitHud;
    procedure DrawFitHud(AChart: TChart);
    procedure FinishIdent;
    function ResultText: string;
    procedure ShowResult;
    procedure SetAnimIndex(AIndex: Integer);
    procedure StopAnim;
    procedure GLPaint(Sender: TObject);
    procedure DrawFallback(ACanvas: TCanvas; const AScene: TKneeScene);
    function ActiveCharts: TArray<TChart>;
    procedure ClearLseCharts;
    function PrepareLse(AFixAxes: Boolean): Boolean;
    procedure AddLseSamples(ATarget: Integer);
    procedure FinishLseLog(AStopped: Boolean);
    procedure StopLseAnim(ACancelled: Boolean);
    procedure RunLseAction(AAnimate: Boolean);
    procedure ShowSidePanels;
    procedure UpdateCameraLabels;
    procedure UpdateCameraControls;
    function RTSpeed: Double;
    function RTRunTime: string;
    function RTStatusText: string;
    procedure SetRTButton(ARunning: Boolean);
    procedure StartRealTime;
    procedure StopRealTime;
    procedure RTBeginPass;
    procedure RTEndPass;
    function RTAddSample(AIndex: Integer): Boolean;
    procedure RTFixAxes;
  public
    { first reference figure (FigureViewer) for the active tab }
    function FigureForActiveTab: Integer;
    procedure MouseWheelHandler(var Message: TMessage); override;
  end;

var
  Form1: TForm1;

implementation

{$R *.dfm}

uses
  Unit2, FigureViewer;

const
  C_KEY_SAMPLES = 'Samples per trial';
  C_KEY_SUB = 'RK4 sub-steps per sample';
  C_KEY_OFFSET = 'Release offset (samples)';
  C_KEY_BW = 'Body weight BW (kg)';
  C_KEY_BH = 'Body height BH (cm)';
  C_KEY_G = 'Gravity g (m/s^2)';
  C_KEY_MU0 = 'Adaptation mu0 (-)';
  C_KEY_TAU = 'Decay tau (iterations)';
  C_KEY_RELTOL = 'Plateau detect: rel. dJ';
  C_KEY_CALM = 'Plateau detect: calm iters';
  C_KEY_TGTRMSE = 'Target RMSE (deg)';
  C_KEY_CAP = 'Step cap (fraction of |p|)';
  C_KEY_HYPERSTOP = 'Hyperextension stop (deg)';
  C_KEY_FSYS = 'System frequency f_sys (Hz)';
  C_KEY_F0 = 'Start frequency f0 (Hz)';
  C_KEY_TS = 'Sampling time Ts (s)';
  C_KEY_N = 'Samples N';
  C_KEY_LSEMU = 'Adaptation mu0 (-)';
  C_KEY_LSETAU = 'Decay tau (samples)';
  { C_PARAM_KEYS (keys of the parameter table and file) is in KneeModel }
  C_SPEEDS: array [0 .. 6] of Double = (1, 2, 5, 10, 20, 50, 100);
  C_PARAM_FILE = 'knee_parameters.txt';
  C_TAG_CARD = 10;
  C_TAG_HEADER = 11;
  C_TAG_CARD_LAST = 16;
  C_TAG_GL = 20;
  C_TAG_REFERENCE = 17;
  C_CARD_STRIP = 26;
  C_ZOOM_IN = 0.8;
  C_ZOOM_OUT = 1.25;
  C_TICK_BUDGET_MS = 60;
  { the same unexpected error is shown at most once in this time (days) }
  C_ERROR_PAUSE = 2.0 / 86400.0;
  C_ERROR_LOG = 'KneeIdent_error.log';
  C_DATA_NAMES: array [0 .. 2] of string = ('passsive2 (1).DAT', 'passsive2.DAT', 'passive2.DAT');

{ Linear mix of two colours, AT = 0 gives A, AT = 1 gives B. }
function MixColor(A, B: TColor; AT: Double): TColor;
var
  LA, LB: Longint;
begin
  LA := ColorToRGB(A);
  LB := ColorToRGB(B);
  Result := RGB(Round(GetRValue(LA) + (GetRValue(LB) - GetRValue(LA)) * AT),
    Round(GetGValue(LA) + (GetGValue(LB) - GetGValue(LA)) * AT),
    Round(GetBValue(LA) + (GetBValue(LB) - GetBValue(LA)) * AT));
end;

{ TPanel interposer }

function TPanel.IsButton: Boolean;
begin
  Result := ((Tag >= 1) and (Tag <= 9)) or (Tag = C_TAG_REFERENCE);
end;

function TPanel.IsCard: Boolean;
begin
  Result := (Tag = C_TAG_CARD) or ((Tag > C_TAG_HEADER) and (Tag <= C_TAG_CARD_LAST));
end;

procedure TPanel.CMMouseEnter(var Message: TMessage);
begin
  inherited;
  if IsButton then
  begin
    FHover := True;
    Invalidate;
  end;
end;

procedure TPanel.CMMouseLeave(var Message: TMessage);
begin
  inherited;
  if IsButton then
  begin
    FHover := False;
    FDown := False;
    Invalidate;
  end;
end;

procedure TPanel.CMEnabledChanged(var Message: TMessage);
begin
  inherited;
  if IsButton then
  begin
    FDown := False;
    Invalidate;
  end;
end;

procedure TPanel.WMEraseBkgnd(var Message: TWMEraseBkgnd);
begin
  if Tag = C_TAG_GL then
    Message.Result := 1
  else
    inherited;
end;

procedure TPanel.MouseDown(Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
begin
  if IsButton and Enabled and (Button = mbLeft) then
  begin
    FDown := True;
    Invalidate;
  end;
  inherited;
end;

procedure TPanel.MouseUp(Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
begin
  if IsButton then
  begin
    FDown := False;
    Invalidate;
  end;
  inherited;
end;

procedure TPanel.Paint;
var
  LRect, LStrip: TRect;
  LTop, LBottom: TColor;
begin
  if Tag = C_TAG_GL then
  begin
    if Assigned(OnGLPaint) then
      OnGLPaint(Self)
    else
      inherited Paint;
    Exit;
  end;
  if Tag = 0 then
  begin
    inherited Paint;
    Exit;
  end;
  LRect := ClientRect;
  if Tag = C_TAG_HEADER then
  begin
    GradientFillCanvas(Canvas, RGB(0, 77, 64), RGB(21, 101, 192), LRect, gdHorizontal);
    Exit;
  end;
  if IsCard then
  begin
    case Tag of
      12:
        begin
          LTop := RGB(27, 94, 32);
          LBottom := RGB(102, 187, 106);
        end;
      13:
        begin
          LTop := RGB(183, 28, 28);
          LBottom := RGB(245, 124, 0);
        end;
      14:
        begin
          LTop := RGB(0, 96, 100);
          LBottom := RGB(38, 166, 154);
        end;
    else
      LTop := RGB(13, 71, 161);
      LBottom := RGB(66, 165, 245);
    end;
    Canvas.Brush.Color := Color;
    Canvas.FillRect(LRect);
    LStrip := Rect(0, 0, Width, C_CARD_STRIP);
    GradientFillCanvas(Canvas, LTop, LBottom, LStrip, gdHorizontal);
    Canvas.Brush.Style := bsClear;
    Canvas.Font.Name := 'Segoe UI Semibold';
    Canvas.Font.Height := -13;
    Canvas.Font.Style := [];
    Canvas.Font.Color := clWhite;
    Canvas.TextOut(10, (C_CARD_STRIP - Canvas.TextHeight('Ag')) div 2, Caption);
    Canvas.Pen.Color := MixColor(LTop, clWhite, 0.65);
    Canvas.Rectangle(LRect);
    Exit;
  end;
  { buttons: top and bottom colour of the vertical gradient by group
    1 compute (blue), 2 export (teal), 3 EXIT and running STOP (red),
    4 presets (slate), 5 equations (purple), 6 data and files (amber),
    7 CLEAR (green), 8 stop (indigo), 9 START REAL-TIME (orange),
    17 reference figures (deep purple) }
  case Tag of
    9:
      begin
        LTop := RGB(255, 138, 101);
        LBottom := RGB(216, 67, 21);
      end;
    C_TAG_REFERENCE:
      begin
        LTop := RGB(126, 87, 194);
        LBottom := RGB(69, 39, 160);
      end;
    2:
      begin
        LTop := RGB(38, 166, 154);
        LBottom := RGB(0, 105, 92);
      end;
    3:
      begin
        LTop := RGB(239, 83, 80);
        LBottom := RGB(183, 28, 28);
      end;
    4:
      begin
        LTop := RGB(120, 144, 156);
        LBottom := RGB(69, 90, 100);
      end;
    5:
      begin
        LTop := RGB(171, 71, 188);
        LBottom := RGB(106, 27, 154);
      end;
    6:
      begin
        LTop := RGB(255, 179, 0);
        LBottom := RGB(230, 120, 0);
      end;
    7:
      begin
        LTop := RGB(102, 187, 106);
        LBottom := RGB(27, 94, 32);
      end;
    8:
      begin
        LTop := RGB(121, 134, 203);
        LBottom := RGB(40, 53, 147);
      end;
  else
    LTop := RGB(66, 165, 245);
    LBottom := RGB(13, 71, 161);
  end;
  if not Enabled then
  begin
    LTop := RGB(200, 200, 200);
    LBottom := RGB(160, 160, 160);
  end
  else if FDown then
  begin
    { pressed: darker and the gradient turned upside down }
    LTop := MixColor(LBottom, clBlack, 0.25);
    LBottom := MixColor(LTop, clWhite, 0.15);
  end
  else if FHover then
  begin
    LTop := MixColor(LTop, clWhite, 0.30);
    LBottom := MixColor(LBottom, clWhite, 0.20);
  end;
  GradientFillCanvas(Canvas, LTop, LBottom, LRect, gdVertical);
  Canvas.Brush.Style := bsClear;
  Canvas.Pen.Color := MixColor(LBottom, clBlack, 0.3);
  Canvas.Rectangle(LRect);
  if FHover and not FDown then
  begin
    Canvas.Pen.Color := MixColor(LTop, clWhite, 0.6);
    Canvas.Rectangle(Rect(1, 1, Width - 1, Height - 1));
  end;
  Canvas.Font.Assign(Font);
  if FDown then
    OffsetRect(LRect, 1, 1);
  DrawText(Canvas.Handle, PChar(Caption), -1, LRect, DT_CENTER or DT_VCENTER or DT_SINGLELINE or
    DT_END_ELLIPSIS);
end;

{ TChart interposer }

procedure TChart.SetHover(ASeries: TChartSeries; AIndex: Integer);
begin
  if (ASeries = FHoverSeries) and (AIndex = FHoverIndex) then
    Exit;
  FHoverSeries := ASeries;
  FHoverIndex := AIndex;
  Invalidate;
end;

procedure TChart.CMMouseLeave(var Message: TMessage);
begin
  inherited;
  SetHover(nil, -1);
end;

{ Nearest point of the visible series (screen distance). Series with
  ascending x are searched by bisection, the others (phase plane, rest
  angle) by a scan. Points farther than 40 pixels are not marked. The
  pixel offsets are squared as Double (A4 ISS-086). }
procedure TChart.MouseMove(Shift: TShiftState; X, Y: Integer);
const
  CMaxDist = 40;
var
  LI, LS, LLo, LHi, LMid, LBestIdx: Integer;
  LSer, LBestSer: TChartSeries;
  LXv, LBest: Double;

  procedure Probe(ASer: TChartSeries; AIdx: Integer);
  var
    LDx, LDy, LDist: Double;
  begin
    if (AIdx < 0) or (AIdx >= ASer.Count) then
      Exit;
    LDx := 1.0 * ASer.CalcXPos(AIdx) - X;
    LDy := 1.0 * ASer.CalcYPos(AIdx) - Y;
    if (Abs(LDx) > CMaxDist) or (Abs(LDy) > CMaxDist) then
      Exit;
    LDist := Sqr(LDx) + Sqr(LDy);
    if LDist < LBest then
    begin
      LBest := LDist;
      LBestSer := ASer;
      LBestIdx := AIdx;
    end;
  end;

begin
  inherited;
  if (ssLeft in Shift) or (ssRight in Shift) or (ssMiddle in Shift) or
    not PtInRect(ChartRect, Point(X, Y)) then
  begin
    SetHover(nil, -1);
    Exit;
  end;
  LBest := Sqr(1.0 * CMaxDist);
  LBestSer := nil;
  LBestIdx := -1;
  for LS := 0 to SeriesCount - 1 do
  begin
    LSer := Series[LS];
    if (not LSer.Active) or (LSer.Count = 0) or not LSer.ShowInLegend then
      Continue;
    if LSer.XValues.Order = loAscending then
    begin
      LXv := LSer.GetHorizAxis.CalcPosPoint(X);
      LLo := 0;
      LHi := LSer.Count - 1;
      while LHi - LLo > 1 do
      begin
        LMid := (LLo + LHi) div 2;
        if LSer.XValue[LMid] < LXv then
          LLo := LMid
        else
          LHi := LMid;
      end;
      for LI := LLo - 2 to LHi + 2 do
        Probe(LSer, LI);
    end
    else
      for LI := 0 to LSer.Count - 1 do
        Probe(LSer, LI);
  end;
  if LBestSer <> nil then
    SetHover(LBestSer, LBestIdx)
  else
    SetHover(nil, -1);
end;

{ TForm1: general }

procedure TForm1.FormCreate(Sender: TObject);
begin
  FormatSettings.DecimalSeparator := '.';
  Application.OnException := AppException;
  FView := TKneeView.Create;
  pnlGL.OnGLPaint := GLPaint;
  FAnthro := MakeAnthro(60, 170, 9.81);
  FSamplesUsed := C_DEFAULT_SAMPLES;
  FOffsetUsed := C_DEFAULT_RELEASE_OFFSET;
  FHasHyperStop := True;
  FHyperStopDeg := C_DEFAULT_HYPER_STOP_DEG;
  FParamsFromIdent := False;
  FPlateauWarned := False;
  FHasInitRmse := False;
  FInitRmseDeg := NaN;
  FTargetRmseShown := 0.5;
  FHudMode := 'Idle';
  FLastMu0 := 0.5;
  FLastMu := 0.5;
  FLastIter := 0;
  FLastPlateau := False;
  FLastTargetHit := False;
  FLseActive := False;
  FRTLseReady := False;
  lblIterCount.Hint := 'Read-only live iteration counter (no editable cap). Stops automatically only when ' +
    'Target RMSE is reached, or manually via Stop.';
  lblIterCount.ShowHint := True;
  UpdateIterLabel(0, ' | Target RMSE or manual Stop', RGB(38, 50, 56));
  Log('INFO', 'Ready. Load data (or the file found next to the program), choose a trial, then Simulate or ' +
    'Identify. Play animates the result in the 3D view.');
  Log('INFO', 'Angle convention (horizontal thigh): theta = theta_clin (0 deg = full extension, > 0 = flexion, ' +
    '< 0 = hyperextension; vertical reference theta_v = 90 - theta).');
  Log('INFO', 'Charts: hover = nearest value, wheel = zoom at the cursor, Shift + wheel = x axis only, drag to ' +
    'the lower right = zoom box, right drag = pan, double click = full view, legend boxes hide or show a line.');
  Log('INFO', 'START REAL-TIME runs the 3D view and the charts of all three tabs (including the LSE example) ' +
    'simultaneously until STOP is pressed.');
  UpdateCameraControls;
  SetRTButton(False);
  ShowSidePanels;
  FindDefaultData;
  SetStatus('Ready. F1 shows the equations, F2 the reference figures.');
end;

procedure TForm1.FormDestroy(Sender: TObject);
begin
  tmrIdent.Enabled := False;
  tmrAnim.Enabled := False;
  tmrRT.Enabled := False;
  tmrLse.Enabled := False;
  FRTActive := False;
  FRTLseReady := False;
  FLseActive := False;
  FreeAndNil(FIdent);
  pnlGL.OnGLPaint := nil;
  FreeAndNil(FView);
  // the figure window is owned by the application, not by this form
  CloseReferenceFigures;
end;

procedure TForm1.FormKeyDown(Sender: TObject; var Key: Word; Shift: TShiftState);
begin
  if Key = VK_F1 then
  begin
    btnEquationsClick(nil);
    Key := 0;
  end
  else if Key = VK_F2 then
  begin
    btnReferenceClick(nil);
    Key := 0;
  end;
end;

{ Unexpected errors end up here instead of closing the program; each one
  is appended to KneeIdent_error.log next to the exe and shown at most
  once every 2 s (A3 ISS-069). }
procedure TForm1.AppException(Sender: TObject; E: Exception);
var
  LText: string;
  LWriter: TStreamWriter;
begin
  LText := E.ClassName + ': ' + E.Message;
  try
    LWriter := TStreamWriter.Create(ExtractFilePath(ParamStr(0)) + C_ERROR_LOG, True, TEncoding.UTF8);
    try
      LWriter.WriteLine(FormatDateTime('yyyy-mm-dd hh:nn:ss', Now) + ' ' + LText);
    finally
      LWriter.Free;
    end;
  except
    { a read-only folder must not raise a second error from this handler }
    on Exception do
      ;
  end;
  if (LText = FLastError) and (Now - FLastErrorTime < C_ERROR_PAUSE) then
    Exit;
  FLastError := LText;
  FLastErrorTime := Now;
  Log('ERROR', LText);
  MessageDlg('Unexpected error: ' + E.Message + sLineBreak + 'The program keeps running. ' +
    'Details are in ' + C_ERROR_LOG + ' next to the program.', mtError, [mbOK], 0);
end;

function IsInside(AControl, AContainer: TControl): Boolean;
begin
  Result := False;
  while AControl <> nil do
  begin
    if AControl = AContainer then
      Exit(True);
    AControl := AControl.Parent;
  end;
end;

{ A wheel over a chart zooms at the cursor (TeeChart's own wheel scrolling
  is never reached, A1 ISS-019); over the input column it scrolls the
  column and over the 3D view it moves the camera. }
procedure TForm1.MouseWheelHandler(var Message: TMessage);
var
  LWin: TWinControl;
  LDelta: SmallInt;
begin
  LWin := FindVCLWindow(Mouse.CursorPos);
  LDelta := SmallInt(HiWord(Message.WParam));
  if LWin is TChart then
  begin
    if LDelta > 0 then
      ZoomChart(TChart(LWin), C_ZOOM_IN, LWin.ScreenToClient(Mouse.CursorPos),
        (LoWord(Message.WParam) and MK_SHIFT) <> 0)
    else if LDelta < 0 then
      ZoomChart(TChart(LWin), C_ZOOM_OUT, LWin.ScreenToClient(Mouse.CursorPos),
        (LoWord(Message.WParam) and MK_SHIFT) <> 0);
    Message.Result := 1;
  end
  else if IsInside(LWin, sbxIdSide) then
  begin
    { a TScrollBox does not scroll with the wheel by itself (A3 ISS-071) }
    sbxIdSide.VertScrollBar.Position := sbxIdSide.VertScrollBar.Position - LDelta div 2;
    Message.Result := 1;
  end
  else if (LWin = pnlGL) and (FView <> nil) then
  begin
    if LDelta > 0 then
      FView.Distance := Max(0.6, FView.Distance * 0.9)
    else if LDelta < 0 then
      FView.Distance := Min(5.0, FView.Distance / 0.9);
    UpdateCameraControls;
    pnlGL.Invalidate;
    Message.Result := 1;
  end
  else
    inherited MouseWheelHandler(Message);
end;

procedure TForm1.ZoomAxis(AAxis: TChartAxis; const AFactor, ACenter: Double);
var
  LMin, LMax: Double;
begin
  LMin := AAxis.Minimum;
  LMax := AAxis.Maximum;
  if LMax <= LMin then
    Exit;
  AAxis.SetMinMax(ACenter + (LMin - ACenter) * AFactor, ACenter + (LMax - ACenter) * AFactor);
end;

procedure TForm1.ZoomChart(AChart: TChart; const AFactor: Double; const APoint: TPoint; AXOnly: Boolean);
var
  LCx, LCy: Double;
begin
  if AChart.SeriesCount = 0 then
    Exit;
  if PtInRect(AChart.ChartRect, APoint) then
  begin
    LCx := AChart.BottomAxis.CalcPosPoint(APoint.X);
    LCy := AChart.LeftAxis.CalcPosPoint(APoint.Y);
  end
  else
  begin
    LCx := 0.5 * (AChart.BottomAxis.Minimum + AChart.BottomAxis.Maximum);
    LCy := 0.5 * (AChart.LeftAxis.Minimum + AChart.LeftAxis.Maximum);
  end;
  ZoomAxis(AChart.BottomAxis, AFactor, LCx);
  if not AXOnly and not AChart.LeftAxis.Logarithmic then
    ZoomAxis(AChart.LeftAxis, AFactor, LCy);
end;

procedure TForm1.ResetChart(AChart: TChart);
begin
  AChart.BottomAxis.Automatic := True;
  AChart.LeftAxis.Automatic := True;
  AChart.RightAxis.Automatic := True;
  AChart.Invalidate;
end;

{ A double click restores the full view. Two quick clicks on a legend
  check box also arrive as a double click; they only hide and show the
  line and must not change the axes (A4 ISS-089). }
procedure TForm1.ChartDblClick(Sender: TObject);
var
  LChart: TChart;
  LP: TPoint;
begin
  if not (Sender is TChart) then
    Exit;
  LChart := TChart(Sender);
  LP := LChart.ScreenToClient(Mouse.CursorPos);
  if LChart.Legend.Visible and (LChart.Legend.Clicked(LP.X, LP.Y) >= 0) then
    Exit;
  ResetChart(LChart);
end;

{ Cross-hair and value box of the point marked by the TChart interposer,
  plus the live Epoch / RMSE HUD overlay on chtFit (ISS-191). }
procedure TForm1.ChartAfterDraw(Sender: TObject);
var
  LChart: TChart;
  LSer: TChartSeries;
  LIdx, LX, LY, LW, LH, LBx, LBy, LLine: Integer;
  LT1, LT2: string;
  LR: TRect;
begin
  if not (Sender is TChart) then
    Exit;
  LChart := TChart(Sender);
  if (LChart = chtFit) and FHaveData then
    DrawFitHud(LChart);
  LSer := LChart.FHoverSeries;
  LIdx := LChart.FHoverIndex;
  if (LSer = nil) or (LIdx < 0) or (LIdx >= LSer.Count) or not LSer.Active then
    Exit;
  LR := LChart.ChartRect;
  LX := LSer.CalcXPos(LIdx);
  LY := LSer.CalcYPos(LIdx);
  if not PtInRect(LR, Point(LX, LY)) then
    Exit;
  with LChart.Canvas do
  begin
    Pen.Width := 1;
    Pen.Style := psDot;
    Pen.Color := RGB(120, 144, 156);
    MoveTo(LX, LR.Top);
    LineTo(LX, LR.Bottom);
    MoveTo(LR.Left, LY);
    LineTo(LR.Right, LY);
    Pen.Style := psSolid;
    Pen.Width := 2;
    Pen.Color := LSer.SeriesColor;
    Brush.Style := bsSolid;
    Brush.Color := clWhite;
    Ellipse(LX - 5, LY - 5, LX + 5, LY + 5);
    LT1 := LSer.Title;
    LT2 := LSer.GetHorizAxis.Title.Caption + ' = ' + FmtG(LSer.XValue[LIdx], 8) + ',  ' +
      LSer.GetVertAxis.Title.Caption + ' = ' + FmtG(LSer.YValue[LIdx], 8);
    Font.Name := 'Segoe UI';
    Font.Size := 9;
    Font.Style := [fsBold];
    Font.Color := RGB(38, 50, 56);
    LLine := TextHeight('Ag');
    LW := Max(TextWidth(LT1), TextWidth(LT2)) + 16;
    LH := 2 * LLine + 10;
    LBx := LX + 12;
    LBy := LY - LH - 10;
    if LBx + LW > LR.Right then
      LBx := LX - LW - 12;
    if LBy < LR.Top then
      LBy := LY + 12;
    Pen.Width := 1;
    Pen.Color := LSer.SeriesColor;
    Brush.Style := bsSolid;
    Brush.Color := RGB(255, 253, 231);
    Rectangle(LBx, LBy, LBx + LW, LBy + LH);
    TextOut(LBx + 8, LBy + 4, LT1);
    Font.Style := [];
    TextOut(LBx + 8, LBy + 4 + LLine, LT2);
  end;
end;

procedure TForm1.SetStatus(const AText: string);
begin
  StatusBar1.Panels[0].Text := AText;
end;

{ One line of the message log, coloured by its level: INFO grey,
  WARNING orange and bold, ERROR red and bold. }
procedure TForm1.Log(const ALevel, AText: string);
begin
  redLog.SelStart := redLog.GetTextLen;
  redLog.SelLength := 0;
  if ALevel = 'ERROR' then
  begin
    redLog.SelAttributes.Color := RGB(198, 40, 40);
    redLog.SelAttributes.Style := [fsBold];
  end
  else if ALevel = 'WARNING' then
  begin
    redLog.SelAttributes.Color := RGB(230, 81, 0);
    redLog.SelAttributes.Style := [fsBold];
  end
  else
  begin
    redLog.SelAttributes.Color := RGB(55, 71, 79);
    redLog.SelAttributes.Style := [];
  end;
  redLog.SelText := FormatDateTime('hh:nn:ss', Now) + ' ' + ALevel + ': ' + AText + sLineBreak;
  redLog.Perform(EM_SCROLLCARET, 0, 0);
  { the caret alone does not scroll a read-only box without focus }
  redLog.Perform(WM_VSCROLL, SB_BOTTOM, 0);
  SetStatus(ALevel + ': ' + AText);
end;

procedure TForm1.Warn(const AText: string);
begin
  Log('WARNING', AText);
  MessageDlg(AText, mtWarning, [mbOK], 0);
end;

procedure TForm1.Fail(const AText: string);
begin
  Log('ERROR', AText);
  MessageDlg(AText, mtError, [mbOK], 0);
end;

{ Input helpers. Numbers accept '.' or ',' as decimal separator. }

function TForm1.ReadValue(AVle: TValueListEditor; const AKey: string; out AValue: Double): Boolean;
var
  LText: string;
begin
  LText := Trim(StringReplace(AVle.Values[AKey], ',', '.', [rfReplaceAll]));
  Result := TryStrToFloat(LText, AValue, Fs) and not IsNan(AValue) and not IsInfinite(AValue);
  if not Result then
    Fail('"' + LText + '" is not a number (' + AKey + ').');
end;

function TForm1.ReadRange(AVle: TValueListEditor; const AKey: string; AMin, AMax: Double;
  out AValue: Double): Boolean;
begin
  Result := ReadValue(AVle, AKey, AValue);
  if Result and ((AValue < AMin) or (AValue > AMax)) then
  begin
    Fail(AKey + ' must lie between ' + FmtG(AMin, 6) + ' and ' + FmtG(AMax, 6) + ' (entered: ' + FmtG(AValue, 8) +
      ').');
    Result := False;
  end;
end;

function TForm1.ReadCount(AVle: TValueListEditor; const AKey: string; AMin, AMax: Integer;
  out AValue: Integer): Boolean;
var
  LText: string;
begin
  LText := Trim(AVle.Values[AKey]);
  Result := TryStrToInt(LText, AValue) and (AValue >= AMin) and (AValue <= AMax);
  if not Result then
    Fail(AKey + ' must be a whole number from ' + IntToStr(AMin) + ' to ' + IntToStr(AMax) +
      ' (entered: "' + LText + '").');
end;

function TForm1.ReadAnthro(out AAnthro: TAnthro): Boolean;
var
  LBW, LBH, LG: Double;
begin
  Result := ReadRange(vleBody, C_KEY_BW, 10, 300, LBW) and ReadRange(vleBody, C_KEY_BH, 50, 250, LBH) and
    ReadRange(vleBody, C_KEY_G, 0.1, 30, LG);
  if Result then
    AAnthro := MakeAnthro(LBW, LBH, LG);
end;

{ The seven values of Equation 1.4; phi1 and phi2 are entered in deg.
  Values that make the model physically doubtful only give a warning in
  the log, because showing what they do is part of the assignment. }
function TForm1.ReadParams(out AP: TParams): Boolean;
var
  LI: Integer;
begin
  Result := False;
  for LI := 0 to C_NPAR - 1 do
    if not ReadRange(vleParams, C_PARAM_KEYS[LI], -1.0e6, 1.0e6, AP[LI]) then
      Exit;
  if (Abs(AP[C_PAR_PHI1]) > 180) or (Abs(AP[C_PAR_PHI2]) > 180) then
  begin
    Fail('phi1 and phi2 are knee angles in deg and must lie between -180 and 180.');
    Exit;
  end;
  AP[C_PAR_PHI1] := DegToRad(AP[C_PAR_PHI1]);
  AP[C_PAR_PHI2] := DegToRad(AP[C_PAR_PHI2]);
  if AP[C_PAR_K3] > 0 then
    Log('WARNING', 'k3 > 0: with theta from the horizontal the k3 term then pulls the leg further into flexion ' +
      'beyond phi2, and the simulation usually leaves the plausible range (Section 2.4).');
  if AP[C_PAR_C] < 0 then
    Log('WARNING', 'c < 0 adds energy to the swing (negative damping).');
  if (AP[C_PAR_K2] < 0) or (AP[C_PAR_K4] < 0) then
    Log('WARNING', 'k2 or k4 < 0 turns the exponential around: the term then grows on the wrong side of phi.');
  Result := True;
end;

function TForm1.ReadMask(out AMask: TParamMask): Boolean;
var
  LI: Integer;
begin
  AMask[C_PAR_C] := chkIdC.Checked;
  AMask[C_PAR_K1] := chkIdK1.Checked;
  AMask[C_PAR_K2] := chkIdK2.Checked;
  AMask[C_PAR_K3] := chkIdK3.Checked;
  AMask[C_PAR_K4] := chkIdK4.Checked;
  AMask[C_PAR_PHI1] := chkIdPhi1.Checked;
  AMask[C_PAR_PHI2] := chkIdPhi2.Checked;
  Result := False;
  for LI := 0 to C_NPAR - 1 do
    Result := Result or AMask[LI];
  if not Result then
    Fail('Tick at least one parameter under "Identify".');
end;

function TForm1.ReadHyperStop(out AHasStop: Boolean; out AStopDeg: Double): Boolean;
begin
  AHasStop := chkHyperStop.Checked;
  Result := ReadRange(vleOpt, C_KEY_HYPERSTOP, -45.0, 0.0, AStopDeg);
  if Result then
  begin
    FHasHyperStop := AHasStop;
    FHyperStopDeg := AStopDeg;
  end;
end;

function TForm1.ReadSettings(out ASet: TIdentSettings): Boolean;
var
  LCalm: Integer;
begin
  ASet := DefaultIdentSettings;
  Result := ReadRange(vleOpt, C_KEY_MU0, 1.0e-12, 1.0e6, ASet.Mu0) and
    ReadRange(vleOpt, C_KEY_TAU, 1.0e-6, 1.0e12, ASet.Tau) and
    ReadRange(vleOpt, C_KEY_RELTOL, 0, 1, ASet.RelTol) and
    ReadCount(vleOpt, C_KEY_CALM, 1, 100000, LCalm) and
    ReadRange(vleOpt, C_KEY_TGTRMSE, 0, 180, ASet.TargetRmseDeg) and
    ReadRange(vleOpt, C_KEY_CAP, 0.001, 10, ASet.StepCap) and
    ReadHyperStop(ASet.HasHyperStop, ASet.HyperStopDeg);
  if Result then
  begin
    { Iteration count is locked (no cap); when Target RMSE > 0, plateau emits a live
      warning and keeps running until Target RMSE is reached or Stop is pressed. }
    ASet.MaxIter := 0;
    ASet.StopOnPlateau := ASet.TargetRmseDeg <= 0.0;
    ASet.Patience := LCalm;
    ASet.Scaled := chkScaled.Checked;
    ASet.NonNegK1 := chkNonNegK1.Checked;
  end;
end;

{ Trials of the radio group. A changed sample count detects the trials
  again. }
function TForm1.ReadTrials(out ASel: TTrialArray; out ASubSteps: Integer): Boolean;
var
  LN, LOff, LIdx: Integer;
begin
  Result := False;
  ASel := nil;
  if not FHaveData then
  begin
    Fail('Load the data file first (Load data).');
    Exit;
  end;
  if not (ReadCount(vleData, C_KEY_SAMPLES, 20, 5000, LN) and ReadCount(vleData, C_KEY_SUB, 1, 64, ASubSteps) and
    ReadCount(vleData, C_KEY_OFFSET, 0, 100, LOff)) then
    Exit;
  if (LN <> FSamplesUsed) or (LOff <> FOffsetUsed) then
  begin
    FSamplesUsed := LN;
    FOffsetUsed := LOff;
    FTrials := DetectTrials(FData, LN, LOff);
    Log('INFO', 'Trials updated: up to ' + IntToStr(LN) + ' samples, release offset ' + IntToStr(LOff) +
      ' samples (' + FmtF(LOff * FData.Period, '0.000') + ' s).');
  end;
  LIdx := rgTrial.ItemIndex;
  if LIdx = 3 then
    ASel := Copy(FTrials, 0, Length(FTrials))
  else if (LIdx >= 0) and (LIdx < Length(FTrials)) then
  begin
    SetLength(ASel, 1);
    ASel[0] := FTrials[LIdx];
  end;
  Result := Length(ASel) > 0;
  if not Result then
    Fail('The data file has ' + IntToStr(Length(FTrials)) + ' trial(s); trial ' + IntToStr(LIdx + 1) +
      ' does not exist.');
end;

procedure TForm1.ShowParams(const AP: TParams);
var
  LI: Integer;
begin
  vleParams.Strings.BeginUpdate;
  try
    for LI := 0 to C_NPAR - 1 do
      if LI >= C_PAR_PHI1 then
        vleParams.Values[C_PARAM_KEYS[LI]] := FmtG(RadToDeg(AP[LI]), 6)
      else
        vleParams.Values[C_PARAM_KEYS[LI]] := FmtG(AP[LI], 6);
  finally
    vleParams.Strings.EndUpdate;
  end;
end;

{ Data }

function TForm1.LoadDataFile(const AFileName: string; AQuiet: Boolean): Boolean;
var
  LData: TKneeData;
  LMsg, LBase: string;
  LN, LOff, LI: Integer;
  LSynth: Boolean;
begin
  Result := False;
  if not LoadKneeData(AFileName, LData, LMsg) then
  begin
    if AQuiet then
      Log('INFO', LMsg)
    else
      Fail(LMsg);
    Exit;
  end;
  FData := LData;
  FHaveData := True;
  if not TryStrToInt(Trim(vleData.Values[C_KEY_SAMPLES]), LN) or (LN < 20) or (LN > 5000) then
    LN := C_DEFAULT_SAMPLES;
  LBase := LowerCase(ExtractFileName(AFileName));
  LSynth := Copy(LBase, 1, 6) = 'synth_';
  if LSynth then
    LOff := 0
  else if not TryStrToInt(Trim(vleData.Values[C_KEY_OFFSET]), LOff) or (LOff < 0) or (LOff > 100) then
    LOff := C_DEFAULT_RELEASE_OFFSET
  else if not AQuiet then
    LOff := C_DEFAULT_RELEASE_OFFSET;
  vleData.Values[C_KEY_OFFSET] := IntToStr(LOff);
  FSamplesUsed := LN;
  FOffsetUsed := LOff;
  FTrials := DetectTrials(FData, LN, LOff);
  lblDataFile.Caption := ExtractFileName(AFileName) + ': ' + IntToStr(FData.Count) + ' samples, T = ' +
    FmtF(1000 * FData.Period, '0.000') + ' ms, ' + IntToStr(Length(FTrials)) + ' trial(s)';
  Log('INFO', 'Data: ' + AFileName + ', ' + IntToStr(FData.Count) + ' samples from ' + FmtG(FData.T[0], 6) + ' to ' +
    FmtG(FData.T[FData.Count - 1], 8) + ' s, mean period ' + FmtG(FData.Period, 8) + ' s, ' + IntToStr(FData.Skipped) +
    ' line(s) skipped.');
  if LSynth then
    Log('INFO', 'Synthetic data file detected: Release offset set to 0 samples (ideal release at omega0 = 0).')
  else
    Log('INFO', 'Release offset = ' + IntToStr(LOff) + ' samples (' + FmtF(LOff * FData.Period, '0.000') +
      ' s after release to skip examiner-hand transient; set to 0 for full swing from t = 0).');
  for LI := 0 to High(FTrials) do
    Log('INFO', 'Trial ' + IntToStr(LI + 1) + ': start at t = ' + FmtG(FTrials[LI].TRelease, 6) + ' s (sample ' +
      IntToStr(FTrials[LI].Release) + '), theta0 = ' + FmtF(RadToDeg(FTrials[LI].Theta0), '0.00') + ' deg, omega0 = ' +
      FmtF(FTrials[LI].Omega0, '0.000') + ' rad/s, ' + IntToStr(FTrials[LI].Count) + ' samples.');
  if Length(FTrials) = 0 then
    Warn('No release was found (a plateau below 20 deg followed by a rise of more than 1 deg per sample).')
  else if (rgTrial.ItemIndex >= Length(FTrials)) and not ((rgTrial.ItemIndex = 3) and (Length(FTrials) >= 2)) then
    rgTrial.ItemIndex := 0;
  if not AQuiet then
  begin
    ShowParams(DefaultParams);
    FParamsFromIdent := False;
    Log('INFO', 'Start parameters reset to defaults for the loaded data file.');
  end;
  ClearRunOutputs;
  PlotData;
  UpdateFitHud;
  Result := True;
end;

{ The data file is searched next to the program and in the folders above
  it (the exe is built into Program\Win32\Debug). }
procedure TForm1.FindDefaultData;
var
  LDirs: array [0 .. 4] of string;
  LI, LJ: Integer;
  LFile: string;
begin
  LDirs[0] := ExtractFilePath(ParamStr(0));
  LDirs[1] := LDirs[0] + '..\..\';
  LDirs[2] := LDirs[0] + '..\..\..\';
  LDirs[3] := IncludeTrailingPathDelimiter(GetCurrentDir);
  LDirs[4] := LDirs[3] + '..\';
  for LI := 0 to High(LDirs) do
    for LJ := 0 to High(C_DATA_NAMES) do
    begin
      LFile := ExpandFileName(LDirs[LI] + C_DATA_NAMES[LJ]);
      if FileExists(LFile) then
      begin
        LoadDataFile(LFile, True);
        Exit;
      end;
    end;
  Log('INFO', 'No data file found next to the program. Use Load data.');
end;

procedure TForm1.btnLoadClick(Sender: TObject);
begin
  if FHaveData then
    OpenDialogDat.InitialDir := ExtractFilePath(FData.FileName);
  if OpenDialogDat.Execute then
    LoadDataFile(OpenDialogDat.FileName, False);
end;

procedure TForm1.rgTrialClick(Sender: TObject);
begin
  if not FHaveData or (FIdent <> nil) then
    Exit;
  ClearRunOutputs;
  PlotData;
  UpdateFitHud;
  Log('INFO', rgTrial.Items[rgTrial.ItemIndex] + ' selected (1 epoch = ' + EpochSummaryText +
    '). Simulate, Identify, or Load parameters for this trial.');
end;

procedure TForm1.btnPresetDefaultClick(Sender: TObject);
begin
  vleBody.Values[C_KEY_BW] := '60';
  vleBody.Values[C_KEY_BH] := '170';
  Log('INFO', 'Subject BW 60 kg, BH 170 cm (default, as in the earlier programs).');
end;

procedure TForm1.btnPresetOwnClick(Sender: TObject);
begin
  vleBody.Values[C_KEY_BW] := '74';
  vleBody.Values[C_KEY_BH] := '171';
  Log('INFO', 'Subject BW 74 kg, BH 171 cm (my own values). Both m g lc and I grow with m, so for the same ' +
    'motion only c, k1 and k3 scale with the mass; BH changes the motion through L (Section 2.3).');
end;

procedure TForm1.btnDefaultsClick(Sender: TObject);
begin
  ShowParams(DefaultParams);
  chkIdC.Checked := True;
  chkIdK1.Checked := True;
  chkIdK2.Checked := True;
  chkIdK3.Checked := True;
  chkIdK4.Checked := True;
  chkIdPhi1.Checked := False;
  chkIdPhi2.Checked := False;
  FParamsFromIdent := False;
  Log('INFO', 'Default start values: c = 0.5, k1 = 0.1, k2 = 5, k3 = -1, k4 = 3, phi1 = 10 deg, phi2 = 70 deg; ' +
    'phi1 and phi2 fixed.');
end;

procedure TForm1.SetBusy(ABusy: Boolean);
var
  LCtrl: TControl;
begin
  for LCtrl in TArray<TControl>.Create(btnSimulate, btnIdentify, btnRealTime, btnLoad, btnPresetDefault, btnPresetOwn,
    btnDefaults, btnLoadParams, btnClear, btnLseRun, btnLseDefaults, chkLseAnimate, vleLse, rgLseForm, btnPlay,
    vleData, vleBody, vleParams, vleOpt, rgTrial, chkIdC, chkIdK1, chkIdK2, chkIdK3, chkIdK4, chkIdPhi1, chkIdPhi2,
    chkScaled, chkNonNegK1, chkHyperStop, chkRTUpdate) do
    LCtrl.Enabled := not ABusy;
  if ABusy then
    Screen.Cursor := crAppStart
  else
    Screen.Cursor := crDefault;
end;

{ Charts and curves }

{ The series are designed on the form and kept for the life of the
  program; clearing removes their points only (A1 ISS-020, A3 ISS-069). }
procedure TForm1.ClearChart(AChart: TChart);
var
  LI: Integer;
begin
  AChart.SetHover(nil, -1);
  for LI := 0 to AChart.SeriesCount - 1 do
    AChart.Series[LI].Clear;
  ResetChart(AChart);
end;

procedure TForm1.ClearRunOutputs;
var
  LChart: TChart;
begin
  StopAnim;
  for LChart in TArray<TChart>.Create(chtFit, chtJ, chtParam, chtTorque, chtPhase, chtErr, chtTauT) do
    ClearChart(LChart);
  FHaveEval := False;
  FRun := Default(TRunCurves);
  FIdentText := '';
  redResult.Clear;
  tbAnim.Max := 1;
  FAnimIndex := 0;
  FPlateauWarned := False;
  FHasInitRmse := False;
  FInitRmseDeg := NaN;
  FHudMode := 'Idle';
  FLastIter := 0;
  FLastPlateau := False;
  FLastTargetHit := False;
  UpdateIterLabel(0, ' | Target RMSE or manual Stop', RGB(38, 50, 56));
  lblAnim.Caption := 't = 0.000 s';
  UpdateFitHud;
  pnlGL.Invalidate;
end;

{ Time axis: the time of the data file for one trial (as on the chart of
  the sheet); for all trials the trials are put back to back, each
  starting 0 s after the end of the previous one. }
function TForm1.TrialX(ATrial, AK: Integer): Double;
var
  LI, LOffset: Integer;
begin
  if Length(FSel) = 1 then
    Exit(FData.T[FSel[0].Release + AK]);
  LOffset := 0;
  for LI := 0 to ATrial - 1 do
    Inc(LOffset, FSel[LI].Count);
  Result := (LOffset + AK) * FData.Period;
end;

function TForm1.MakeCurves(const AEval: TEvaluation): TRunCurves;
var
  LT, LK, LN, LIdx, LR: Integer;
begin
  LN := 0;
  for LT := 0 to High(FSel) do
    Inc(LN, FSel[LT].Count);
  Result.Count := LN;
  SetLength(Result.X, LN);
  SetLength(Result.DataDeg, LN);
  SetLength(Result.ModelDeg, LN);
  SetLength(Result.OmegaDeg, LN);
  SetLength(Result.DataOmegaDeg, LN);
  SetLength(Result.Tau, LN);
  LIdx := 0;
  for LT := 0 to High(FSel) do
  begin
    LR := FSel[LT].Release;
    for LK := 0 to FSel[LT].Count - 1 do
    begin
      Result.X[LIdx] := TrialX(LT, LK);
      Result.DataDeg[LIdx] := FData.ThetaDeg[LR + LK];
      if (LK > 0) and (LK < FSel[LT].Count - 1) then
        Result.DataOmegaDeg[LIdx] := (FData.ThetaDeg[LR + LK + 1] - FData.ThetaDeg[LR + LK - 1]) /
          (2 * FData.Period)
      else
        Result.DataOmegaDeg[LIdx] := NaN;
      if (LT <= High(AEval.Sims)) and (LK < AEval.Sims[LT].Done) then
      begin
        Result.ModelDeg[LIdx] := RadToDeg(AEval.Sims[LT].Theta[LK]);
        Result.OmegaDeg[LIdx] := RadToDeg(AEval.Sims[LT].Omega[LK]);
        Result.Tau[LIdx] := AEval.Sims[LT].Tau[LK];
      end
      else
      begin
        Result.ModelDeg[LIdx] := NaN;
        Result.OmegaDeg[LIdx] := NaN;
        Result.Tau[LIdx] := NaN;
      end;
      Inc(LIdx);
    end;
  end;
end;

procedure TForm1.PlotData;
var
  LT, LK: Integer;
  LSel: TTrialArray;
  LIdx: Integer;
begin
  serData.Clear;
  if not FHaveData then
    Exit;
  LIdx := rgTrial.ItemIndex;
  if LIdx = 3 then
    LSel := Copy(FTrials, 0, Length(FTrials))
  else if (LIdx >= 0) and (LIdx < Length(FTrials)) then
  begin
    SetLength(LSel, 1);
    LSel[0] := FTrials[LIdx];
  end
  else
    Exit;
  FSel := LSel;
  if Length(FSel) = 1 then
    chtFit.BottomAxis.Title.Caption := 't (s)'
  else
    chtFit.BottomAxis.Title.Caption := 't (s), trials back to back';
  chtErr.BottomAxis.Title.Caption := chtFit.BottomAxis.Title.Caption;
  chtTauT.BottomAxis.Title.Caption := chtFit.BottomAxis.Title.Caption;
  for LT := 0 to High(FSel) do
    for LK := 0 to FSel[LT].Count - 1 do
      serData.AddXY(TrialX(LT, LK), FData.ThetaDeg[FSel[LT].Release + LK]);
end;

{ AStart = True: the curve of the start parameters (dashed). Otherwise the
  current model with the phase plane, residual and torques, and the arrays
  of the animation. }
procedure TForm1.PlotRun(const AEval: TEvaluation; AStart: Boolean);
var
  LC: TRunCurves;
  LI: Integer;
begin
  LC := MakeCurves(AEval);
  if AStart then
  begin
    serStart.Clear;
    serErrStart.Clear;
    for LI := 0 to LC.Count - 1 do
      if not IsNan(LC.ModelDeg[LI]) then
      begin
        serStart.AddXY(LC.X[LI], LC.ModelDeg[LI]);
        serErrStart.AddXY(LC.X[LI], LC.DataDeg[LI] - LC.ModelDeg[LI]);
      end;
    Exit;
  end;
  FRun := LC;
  for LI := 0 to chtPhase.SeriesCount - 1 do
    chtPhase.Series[LI].Clear;
  serModel.Clear;
  serErr.Clear;
  serTauP.Clear;
  serTauG.Clear;
  for LI := 0 to LC.Count - 1 do
  begin
    if not IsNan(LC.DataOmegaDeg[LI]) then
      serPhData.AddXY(LC.DataDeg[LI], LC.DataOmegaDeg[LI]);
    if IsNan(LC.ModelDeg[LI]) then
      Continue;
    serModel.AddXY(LC.X[LI], LC.ModelDeg[LI]);
    serErr.AddXY(LC.X[LI], LC.DataDeg[LI] - LC.ModelDeg[LI]);
    serPhModel.AddXY(LC.ModelDeg[LI], LC.OmegaDeg[LI]);
    serTauP.AddXY(LC.X[LI], LC.Tau[LI]);
    serTauG.AddXY(LC.X[LI], FAnthro.GravTorque * Cos(DegToRad(LC.ModelDeg[LI])));
  end;
  tbAnim.Max := Max(1, LC.Count - 1);
  SetAnimIndex(EnsureRange(FAnimIndex, 0, LC.Count - 1));
end;

{ Static torques of Equations 1.3 and 1.4 (theta' = 0) from -15 to 130 deg
  (showing the hyperextension zone theta < 0, ISS-160) and the rest angle
  where they cancel. Values beyond +/- 200 N m are omitted to prevent GDI+
  overflow when k2 is large (for example minimum A). }
procedure TForm1.PlotTorques(const AP: TParams);
const
  CPlotLimit = 200.0;
  CViewMin = -35.0;
  CViewMax = 18.0;
var
  LI: Integer;
  LDeg, LTh, LDamp, LExt, LFlex, LGrav, LSum, LEq: Double;
  LClipped: Boolean;
begin
  ClearChart(chtTorque);
  LClipped := False;
  for LI := Round(2.0 * C_TORQUE_MIN_DEG) to Round(2.0 * C_TORQUE_MAX_DEG) do
  begin
    LDeg := 0.5 * LI;
    LTh := DegToRad(LDeg);
    TorqueParts(LTh, 0.0, AP, LDamp, LExt, LFlex);
    LGrav := FAnthro.GravTorque * Cos(LTh);
    LSum := LGrav + LExt + LFlex;
    serTGrav.AddXY(LDeg, LGrav);
    if Abs(LExt) <= CPlotLimit then
      serTExt.AddXY(LDeg, LExt)
    else
      LClipped := True;
    if Abs(LFlex) <= CPlotLimit then
      serTFlex.AddXY(LDeg, LFlex)
    else
      LClipped := True;
    if Abs(LSum) <= CPlotLimit then
      serTSum.AddXY(LDeg, LSum)
    else
      LClipped := True;
    if (LExt < CViewMin) or (LExt > CViewMax) or (LFlex < CViewMin) or (LFlex > CViewMax) then
      LClipped := True;
  end;
  if StaticEquilibrium(FAnthro, AP, LEq) then
    serTEq.AddXY(RadToDeg(LEq), 0.0);
  chtTorque.BottomAxis.SetMinMax(C_TORQUE_MIN_DEG, C_TORQUE_MAX_DEG);
  if LClipped then
    chtTorque.LeftAxis.SetMinMax(CViewMin, CViewMax);
end;

procedure TForm1.UpdateIdentCharts;
var
  LI: Integer;
  LJ, LR, LP0, LP1, LP2, LP3, LP4, LP5, LP6: TVector;
begin
  if FIdent = nil then
    Exit;
  LJ := FIdent.HistJ;
  LR := FIdent.HistRmse;
  LP0 := FIdent.HistParam(0);
  LP1 := FIdent.HistParam(1);
  LP2 := FIdent.HistParam(2);
  LP3 := FIdent.HistParam(3);
  LP4 := FIdent.HistParam(4);
  LP5 := FIdent.HistParam(5);
  LP6 := FIdent.HistParam(6);
  for LI := FPlotted to High(LJ) do
  begin
    if LJ[LI] > 0 then
      serJ.AddXY(LI, LJ[LI]);
    serRmse.AddXY(LI, LR[LI]);
    serPc.AddXY(LI, LP0[LI]);
    serPk1.AddXY(LI, LP1[LI]);
    serPk2.AddXY(LI, LP2[LI]);
    serPk3.AddXY(LI, LP3[LI]);
    serPk4.AddXY(LI, LP4[LI]);
    serPphi1.AddXY(LI, LP5[LI]);
    serPphi2.AddXY(LI, LP6[LI]);
  end;
  FPlotted := Length(LJ);
end;

procedure TForm1.UpdateIterLabel(AIter: Integer; const ADetail: string; AColor: TColor);
begin
  lblIterCount.Caption := 'Iterations (locked): ' + IntToStr(AIter) + ADetail;
  lblIterCount.Font.Color := AColor;
end;

function TForm1.EpochSummaryText: string;
var
  LI, LTotal: Integer;
  LMs, LSec: Double;
begin
  if (not FHaveData) or (Length(FSel) = 0) then
    Exit('N = - (load data)');
  LTotal := 0;
  for LI := 0 to High(FSel) do
    Inc(LTotal, FSel[LI].Count);
  LMs := 1000.0 * FData.Period;
  LSec := LTotal * FData.Period;
  if Length(FSel) = 1 then
    Result := 'N = ' + IntToStr(LTotal) + ' x ' + FmtF(LMs, '0.000') + ' ms = ' + FmtF(LSec, '0.000') + ' s'
  else
    Result := 'N = ' + IntToStr(LTotal) + ' (' + IntToStr(Length(FSel)) + 'x' + IntToStr(FSel[0].Count) + ') x ' +
      FmtF(LMs, '0.000') + ' ms = ' + FmtF(LSec, '0.000') + ' s';
end;

function TForm1.CurrentTargetRmse: Double;
var
  LText: string;
  LV: Double;
begin
  Result := FTargetRmseShown;
  LText := Trim(StringReplace(vleOpt.Values[C_KEY_TGTRMSE], ',', '.', [rfReplaceAll]));
  if TryStrToFloat(LText, LV, Fs) and (not IsNan(LV)) and (not IsInfinite(LV)) and (LV >= 0.0) then
    Result := LV;
end;

procedure TForm1.UpdateFitHud;
var
  LEpoch, LLine2, LTgtStr: string;
  LTgt: Double;
begin
  LEpoch := EpochSummaryText;
  if FHaveData and (Length(FSel) > 0) then
    lblEpochInfo.Caption := '1 epoch: ' + LEpoch
  else
    lblEpochInfo.Caption := '1 epoch = N x T (load data)';
  LTgt := CurrentTargetRmse;
  FTargetRmseShown := LTgt;
  if LTgt > 0.0 then
    LTgtStr := FmtG(LTgt, 4) + ' deg'
  else
    LTgtStr := 'off';
  if FHaveEval and FEval.Ok then
  begin
    if (FHudMode = 'Identify') or (FHudMode = 'Real-Time') then
      LLine2 := 'Epoch: ' + LEpoch + '  |  RMSE0: ' + FmtF(FInitRmseDeg, '0.0000') + ' -> Live: ' +
        FmtF(FEval.RmseDeg, '0.0000') + ' deg  |  Target: ' + LTgtStr
    else
      LLine2 := 'Epoch: ' + LEpoch + '  |  RMSE (' + FHudMode + '): ' + FmtF(FEval.RmseDeg, '0.0000') +
        ' deg  |  Target: ' + LTgtStr;
  end
  else
    LLine2 := 'Epoch: ' + LEpoch + '  |  RMSE: -  |  Target: ' + LTgtStr;
  chtFit.Title.Text.BeginUpdate;
  try
    chtFit.Title.Text.Clear;
    chtFit.Title.Text.Add('Knee angle: data and model (Equation 1.3)');
    chtFit.Title.Text.Add(LLine2);
  finally
    chtFit.Title.Text.EndUpdate;
  end;
  chtFit.Invalidate;
end;

{ Draws a crisp live HUD box inside the upper-right plot area of chtFit so
  initial RMSE, live RMSE, Target RMSE, per-trial breakdown, and Epoch N x T
  stay directly visible on the chart during Recall, Simulate, Identify, and
  START REAL-TIME (and in PNG exports / screenshots, ISS-191). }
procedure TForm1.DrawFitHud(AChart: TChart);
var
  LR: TRect;
  LLines: array [0 .. 3] of string;
  LNLines, LI, LLineH, LW, LH, LBx, LBy: Integer;
  LBorder, LBg, LTextCol: TColor;
  LTgt: Double;
  LStateTag, LPerTrial: string;
begin
  LR := AChart.ChartRect;
  if (LR.Right - LR.Left < 240) or (LR.Bottom - LR.Top < 90) then
    Exit;
  LTgt := FTargetRmseShown;
  LNLines := 0;
  LLines[LNLines] := 'Epoch: ' + EpochSummaryText;
  Inc(LNLines);
  if FHaveEval and FEval.Ok then
  begin
    if (FHudMode = 'Identify') or (FHudMode = 'Real-Time') then
    begin
      LLines[LNLines] := 'RMSE init: ' + FmtF(FInitRmseDeg, '0.0000') + ' deg  ->  Live: ' +
        FmtF(FEval.RmseDeg, '0.0000') + ' deg';
      Inc(LNLines);
      if FLastTargetHit or ((LTgt > 0.0) and (FEval.RmseDeg <= LTgt)) then
        LStateTag := 'TARGET REACHED'
      else if FLastPlateau then
        LStateTag := 'PLATEAU > target'
      else if (FIdent <> nil) or FRTActive then
        LStateTag := 'RUNNING'
      else
        LStateTag := 'STOPPED';
      if LTgt > 0.0 then
        LLines[LNLines] := 'Target: ' + FmtG(LTgt, 4) + ' deg [' + LStateTag + ']  |  Iter: ' +
          IntToStr(FLastIter) + '  |  mu = ' + FmtG(FLastMu, 3)
      else
        LLines[LNLines] := 'Target: off [' + LStateTag + ']  |  Iter: ' + IntToStr(FLastIter) +
          '  |  mu = ' + FmtG(FLastMu, 3);
      Inc(LNLines);
    end
    else
    begin
      LLines[LNLines] := 'RMSE (' + FHudMode + '): ' + FmtF(FEval.RmseDeg, '0.0000') + ' deg  |  max|e|: ' +
        FmtF(FEval.MaxAbsDeg, '0.000') + ' deg';
      Inc(LNLines);
      if LTgt > 0.0 then
      begin
        if FEval.RmseDeg <= LTgt then
          LStateTag := 'AT/BELOW TARGET'
        else
          LStateTag := 'ABOVE TARGET';
        LLines[LNLines] := 'Target RMSE: ' + FmtG(LTgt, 4) + ' deg  [' + LStateTag + ']';
      end
      else
        LLines[LNLines] := 'Target RMSE: off  |  Offset: ' + IntToStr(FOffsetUsed) + ' samples';
      Inc(LNLines);
    end;
    if Length(FEval.TrialRmseDeg) > 1 then
    begin
      LPerTrial := 'Trials:';
      for LI := 0 to High(FEval.TrialRmseDeg) do
      begin
        if LI > 0 then
          LPerTrial := LPerTrial + ' |';
        LPerTrial := LPerTrial + ' T' + IntToStr(LI + 1) + ' ' + FmtF(FEval.TrialRmseDeg[LI], '0.000');
      end;
      LLines[LNLines] := LPerTrial + ' deg';
      Inc(LNLines);
    end;
    if FLastTargetHit or ((LTgt > 0.0) and (FEval.RmseDeg <= LTgt)) then
    begin
      LBorder := RGB(46, 125, 50);
      LBg := RGB(232, 245, 233);
      LTextCol := RGB(27, 94, 32);
    end
    else if FLastPlateau then
    begin
      LBorder := RGB(230, 81, 0);
      LBg := RGB(255, 243, 224);
      LTextCol := RGB(191, 54, 12);
    end
    else if (FIdent <> nil) or FRTActive then
    begin
      LBorder := RGB(21, 101, 192);
      LBg := RGB(227, 242, 253);
      LTextCol := RGB(13, 71, 161);
    end
    else
    begin
      LBorder := RGB(84, 110, 122);
      LBg := RGB(248, 250, 252);
      LTextCol := RGB(38, 50, 56);
    end;
  end
  else
  begin
    LLines[LNLines] := 'RMSE: press Simulate, Identify, or Load parameters';
    Inc(LNLines);
    LBorder := RGB(144, 164, 174);
    LBg := RGB(250, 251, 252);
    LTextCol := RGB(69, 90, 100);
  end;

  with AChart.Canvas do
  begin
    Font.Name := 'Segoe UI';
    Font.Size := 8;
    Font.Style := [fsBold];
    LLineH := TextHeight('Ag') + 2;
    LW := 0;
    for LI := 0 to LNLines - 1 do
      LW := Max(LW, TextWidth(LLines[LI]));
    Inc(LW, 18);
    LH := LNLines * LLineH + 10;
    LBx := Max(LR.Left + 6, LR.Right - LW - 8);
    LBy := LR.Top + 6;
    Pen.Style := psSolid;
    Pen.Width := 2;
    Pen.Color := LBorder;
    Brush.Style := bsSolid;
    Brush.Color := LBg;
    Rectangle(LBx, LBy, LBx + LW, LBy + LH);
    Brush.Style := bsClear;
    for LI := 0 to LNLines - 1 do
    begin
      if LI = 1 then
      begin
        Font.Style := [fsBold];
        Font.Color := LTextCol;
      end
      else
      begin
        Font.Style := [];
        Font.Color := RGB(38, 50, 56);
      end;
      TextOut(LBx + 9, LBy + 5 + LI * LLineH, LLines[LI]);
    end;
  end;
end;

function TForm1.ResultText: string;
var
  LS: TStringBuilder;
  LI, LK, LN: Integer;
  LEq, LRest, LDamp0, LExt0, LFlex0, LNet0: Double;
begin
  LS := TStringBuilder.Create;
  try
    LS.AppendLine('Subject: BW ' + FmtG(FAnthro.BodyMass, 5) + ' kg, BH ' + FmtG(100 * FAnthro.BodyHeight, 5) +
      ' cm -> m = ' + FmtF(FAnthro.Mass, '0.000') + ' kg, L = ' + FmtF(FAnthro.Length, '0.0000') + ' m, lc = ' +
      FmtF(FAnthro.Lc, '0.0000') + ' m, I = ' + FmtF(FAnthro.Inertia, '0.00000') + ' kg m^2, m g lc = ' +
      FmtF(FAnthro.GravTorque, '0.000') + ' N m');
    LS.AppendLine('Angle convention: theta = theta_clin (0 deg = full ext., > 0 = flexion, < 0 = hyperext.; ' +
      'theta_v = 90 - theta)');
    LS.AppendLine('Epoch definition: 1 epoch = ' + EpochSummaryText + ' (1 full pass over selected trial(s))');
    for LI := 0 to High(FSel) do
      LS.AppendLine('Trial: start at t = ' + FmtG(FSel[LI].TRelease, 6) + ' s (offset ' + IntToStr(FOffsetUsed) +
        ' samples), theta0 = ' + FmtF(ClinicalAngleDeg(RadToDeg(FSel[LI].Theta0)), '0.00') + ' deg (' +
        AngleRegionText(RadToDeg(FSel[LI].Theta0)) + ', theta_v = ' +
        FmtF(VerticalAngleDeg(RadToDeg(FSel[LI].Theta0)), '0.00') + ' deg), omega0 = ' +
        FmtF(FSel[LI].Omega0, '0.000') + ' rad/s, ' + IntToStr(FSel[LI].Count) + ' samples, T = ' +
        FmtF(1000 * FData.Period, '0.000') + ' ms');
    LS.Append('Parameters:');
    for LI := 0 to C_NPAR - 1 do
      if LI >= C_PAR_PHI1 then
        LS.Append(' ' + ParamName(LI) + ' = ' + FmtG(RadToDeg(FParams[LI]), 6) + ' deg')
      else
        LS.Append(' ' + ParamName(LI) + ' = ' + FmtG(FParams[LI], 6) + ' ' + ParamUnit(LI) + ',');
    LS.AppendLine;
    if FEval.Ok then
    begin
      LS.AppendLine('J = ' + FmtG(FEval.J, 8) + ' rad^2, RMSE = ' + FmtF(FEval.RmseDeg, '0.0000') + ' deg, max |e| = ' +
        FmtF(FEval.MaxAbsDeg, '0.000') + ' deg over ' + IntToStr(FEval.Samples) + ' samples');
      if Length(FEval.TrialRmseDeg) > 1 then
      begin
        LS.Append('Per-trial RMSE:');
        for LI := 0 to High(FEval.TrialRmseDeg) do
          LS.Append('  Trial ' + IntToStr(LI + 1) + ' = ' + FmtF(FEval.TrialRmseDeg[LI], '0.0000') + ' deg');
        LS.AppendLine;
      end;
    end
    else
      LS.AppendLine('Simulation stopped: ' + FEval.Msg);
    if FHasHyperStop then
      LS.AppendLine('Hyperextension stop: ON at ' + FmtF(FHyperStopDeg, '0.#') + ' deg (contact sub-steps: ' +
        IntToStr(FEval.Contacts) + ')')
    else
      LS.AppendLine('Hyperextension stop: OFF');
    TorqueParts(0.0, 0.0, FParams, LDamp0, LExt0, LFlex0);
    LNet0 := FAnthro.GravTorque + LExt0 + LFlex0;
    if LNet0 < 0.0 then
      LS.AppendLine('Full-extension check (theta = 0 deg): net static torque = ' + FmtF(LNet0, '0.00') +
        ' N m (< 0, pulls into hyperextension if released near 0 deg due to k1 < 0).');
    if FEval.Clamped > 0 then
      LS.AppendLine('Exponent limit used ' + IntToStr(FEval.Clamped) + ' times (|argument| > 60).');
    if FIdentText <> '' then
      LS.AppendLine(FIdentText);
    if StaticEquilibrium(FAnthro, FParams, LEq) then
    begin
      LRest := 0;
      LN := 0;
      for LI := 0 to High(FSel) do
        for LK := Max(0, FSel[LI].Count - 43) to FSel[LI].Count - 1 do
        begin
          LRest := LRest + FData.ThetaDeg[FSel[LI].Release + LK];
          Inc(LN);
        end;
      LS.AppendLine('Rest angle of the model (theta'' = 0, Eq. 2.8): ' + FmtF(RadToDeg(LEq), '0.00') +
        ' deg (theta_v = ' + FmtF(VerticalAngleDeg(RadToDeg(LEq)), '0.00') + ' deg); data last 2 s: ' +
        FmtF(LRest / Max(1, LN), '0.00') + ' deg');
    end
    else
      LS.AppendLine('The model has no stable rest angle between -15 and 150 deg with these parameters.');
    Result := LS.ToString;
  finally
    LS.Free;
  end;
end;

procedure TForm1.ShowResult;
begin
  redResult.Lines.BeginUpdate;
  try
    redResult.Lines.Text := ResultText;
  finally
    redResult.Lines.EndUpdate;
  end;
  redResult.SelStart := 0;
  redResult.Perform(EM_SCROLLCARET, 0, 0);
end;

{ Simulation and identification }

procedure TForm1.btnSimulateClick(Sender: TObject);
var
  LSel: TTrialArray;
  LSub: Integer;
  LA: TAnthro;
  LP: TParams;
  LHasStop: Boolean;
  LStopDeg: Double;
begin
  if FIdent <> nil then
    Exit;
  if not (ReadTrials(LSel, LSub) and ReadAnthro(LA) and ReadParams(LP) and ReadHyperStop(LHasStop, LStopDeg)) then
    Exit;
  StopAnim;
  FSel := LSel;
  FAnthro := LA;
  FParams := LP;
  PlotData;
  serStart.Clear;
  serErrStart.Clear;
  FEval := Evaluate(FData, FSel, FAnthro, FParams, LSub, False, LHasStop, LStopDeg);
  FHaveEval := True;
  FIdentText := '';
  FHasInitRmse := FEval.Ok;
  FInitRmseDeg := FEval.RmseDeg;
  FHudMode := 'Simulate';
  FLastPlateau := False;
  FLastTargetHit := FEval.Ok and (CurrentTargetRmse > 0.0) and (FEval.RmseDeg <= CurrentTargetRmse);
  PlotRun(FEval, False);
  PlotTorques(FParams);
  ShowResult;
  UpdateFitHud;
  if FEval.Ok then
  begin
    Log('INFO', 'Simulation: J = ' + FmtG(FEval.J, 8) + ' rad^2, RMSE = ' + FmtF(FEval.RmseDeg, '0.000') +
      ' deg (RK4, h = T/' + IntToStr(LSub) + ').');
    if FEval.Contacts > 0 then
      Log('WARNING', 'Hyperextension stop at ' + FmtF(LStopDeg, '0.#') + ' deg hit on ' +
        IntToStr(FEval.Contacts) + ' sub-steps.');
  end
  else
    Warn('The simulation stopped early and is drawn up to that point. ' + FEval.Msg);
  pnlGL.Invalidate;
end;

procedure TForm1.btnIdentifyClick(Sender: TObject);
var
  LSel: TTrialArray;
  LSub: Integer;
  LA: TAnthro;
  LP: TParams;
  LMask: TParamMask;
  LSet: TIdentSettings;
begin
  if FIdent <> nil then
    Exit;
  if not (ReadTrials(LSel, LSub) and ReadAnthro(LA) and ReadParams(LP) and ReadMask(LMask) and
    ReadSettings(LSet)) then
    Exit;
  if (LMask[C_PAR_PHI1] and LMask[C_PAR_K1]) or (LMask[C_PAR_PHI2] and LMask[C_PAR_K3]) then
    Log('WARNING', 'phi1 with k1 (or phi2 with k3) cannot be identified together: d theta/d phi1 = k1 k2 ' +
      'd theta/d k1 (Equation 2.6). J has a valley of equal values and the result depends on the start.');
  if FParamsFromIdent then
    Log('WARNING', 'Warm start: starting from the previous identified parameters in the table (press ' +
      '"Default start values" or CLEAR first for a fresh run from default start values).');
  StopAnim;
  if FLseActive then
    StopLseAnim(True);
  FSel := LSel;
  FAnthro := LA;
  PlotData;
  FIdent := TKneeIdentifier.Create(FData, FSel, FAnthro, LP, LMask, LSub, LSet);
  if FIdent.Status = isFailed then
  begin
    Fail(FIdent.Msg);
    FreeAndNil(FIdent);
    Exit;
  end;
  ClearChart(chtJ);
  ClearChart(chtParam);
  FPlotted := 0;
  FTickCount := 0;
  FStopRequest := False;
  FPlateauWarned := False;
  tmrIdent.Interval := 40;
  FParams := LP;
  FEval := FIdent.Eval;
  FHaveEval := True;
  FHasInitRmse := True;
  FInitRmseDeg := FEval.RmseDeg;
  FTargetRmseShown := LSet.TargetRmseDeg;
  FHudMode := 'Identify';
  FLastMu0 := LSet.Mu0;
  FLastMu := FIdent.Mu;
  FLastIter := 0;
  FLastPlateau := False;
  FLastTargetHit := FIdent.Status = isTargetReached;
  if LSet.NonNegK1 and (LP[C_PAR_K1] < 0.0) then
    Log('INFO', 'Constrain k1 >= 0 is ticked: initial k1 clamped from ' + FmtG(LP[C_PAR_K1], 5) + ' to 0 N m.');
  PlotRun(FEval, True);
  PlotRun(FEval, False);
  PlotTorques(FParams);
  UpdateIdentCharts;
  UpdateIterLabel(0, ' | running (target ' + FmtG(LSet.TargetRmseDeg, 4) + ' deg)', RGB(13, 71, 161));
  UpdateFitHud;
  Log('INFO', 'Identification started (1 epoch = ' + EpochSummaryText + ', iterations locked, no cap): J0 = ' +
    FmtG(FEval.J, 8) + ' rad^2, RMSE0 = ' + FmtF(FEval.RmseDeg, '0.0000') + ' deg, mu0 = ' + FmtG(LSet.Mu0, 6) +
    ', tau = ' + FmtG(LSet.Tau, 6) + ', scaling ' + BoolToStr(LSet.Scaled, True) + ', target RMSE = ' +
    FmtG(LSet.TargetRmseDeg, 5) + ' deg, k1>=0 ' + BoolToStr(LSet.NonNegK1, True) + '.');
  if FIdent.Status <> isRunning then
  begin
    FinishIdent;
    Exit;
  end;
  SetBusy(True);
  tmrIdent.Enabled := True;
end;

procedure TForm1.btnStopClick(Sender: TObject);
begin
  if FRTActive then
    StopRealTime
  else if FLseActive then
    StopLseAnim(True)
  else if FIdent <> nil then
  begin
    FStopRequest := True;
    Log('INFO', 'Stop requested.');
  end
  else if tmrAnim.Enabled then
    StopAnim;
end;

{ A few iterations per tick (about 60 ms), then the charts are updated and
  the window handles its messages. The timer is off while a tick runs. }
procedure TForm1.tmrIdentTimer(Sender: TObject);
var
  LStart: Cardinal;
  LRunning: Boolean;
begin
  tmrIdent.Enabled := False;
  if FIdent = nil then
    Exit;
  try
    if FStopRequest then
      FIdent.Stop('Stopped by the user after ' + IntToStr(FIdent.Iter) + ' iterations.');
    LRunning := FIdent.Status = isRunning;
    if LRunning then
    begin
      if FIdent.PlateauReached and ((FIdent.MuScale <= 1.0e-9) or (FIdent.Calm >= 200)) then
      begin
        { Fully saturated plateau: pace at 1 step per 250 ms so charts stay visibly live with low CPU }
        LRunning := FIdent.Step;
        tmrIdent.Interval := 250;
      end
      else
      begin
        { Keep running full 60 ms batches during active descent and deep valley traversal (ISS-191) }
        LStart := GetTickCount;
        while LRunning and (GetTickCount - LStart < C_TICK_BUDGET_MS) do
        begin
          LRunning := FIdent.Step;
          if FIdent.PlateauReached and not FPlateauWarned then
            Break;
        end;
      end;
    end;
    UpdateIdentCharts;
    Inc(FTickCount);
    FParams := FIdent.Params;
    FEval := FIdent.Eval;
    FLastIter := FIdent.Iter;
    FLastMu := FIdent.Mu;
    FLastPlateau := FIdent.PlateauReached;
    FLastTargetHit := FIdent.Status = isTargetReached;
    if FIdent.PlateauReached and not FPlateauWarned then
    begin
      FPlateauWarned := True;
      Log('WARNING', FIdent.PlateauMsg);
      PlotRun(FEval, False);
      PlotTorques(FParams);
      ShowParams(FParams);
      ShowResult;
      pnlGL.Invalidate;
    end
    else if FTickCount mod 5 = 0 then
    begin
      PlotRun(FEval, False);
      PlotTorques(FParams);
      ShowParams(FParams);
      pnlGL.Invalidate;
    end;
    UpdateFitHud;
    if FIdent.PlateauReached then
      UpdateIterLabel(FIdent.Iter, ' | PLATEAU > target (press Stop)', RGB(230, 81, 0))
    else
      UpdateIterLabel(FIdent.Iter, ' | RMSE ' + FmtF(FIdent.Eval.RmseDeg, '0.000') + ' deg', RGB(13, 71, 161));
    if FIdent.PlateauReached then
      SetStatus('PLATEAU at iter ' + IntToStr(FIdent.Iter) + ' (started iter ' + IntToStr(FIdent.PlateauIter) +
        '): RMSE = ' + FmtF(FIdent.Eval.RmseDeg, '0.0000') + ' deg > target ' +
        FmtG(FIdent.Settings.TargetRmseDeg, 4) + ' deg. Running live; press Stop manually.')
    else
      SetStatus('Iteration ' + IntToStr(FIdent.Iter) + ' (' + IntToStr(FIdent.Rejected) + ' rejected), J = ' +
        FmtG(FIdent.Eval.J, 7) + ' rad^2, RMSE = ' + FmtF(FIdent.Eval.RmseDeg, '0.0000') + ' deg, mu = ' +
        FmtG(FIdent.Mu, 4));
    if not LRunning then
      FinishIdent;
  except
    on E: Exception do
    begin
      Log('ERROR', 'Identification stopped by an error: ' + E.ClassName + ': ' + E.Message +
        '. The best parameters so far are kept.');
      FinishIdent;
    end;
  end;
  if FIdent <> nil then
    tmrIdent.Enabled := True;
end;

procedure TForm1.FinishIdent;
var
  LJ0: Double;
begin
  if FIdent = nil then
    Exit;
  tmrIdent.Interval := 40;
  UpdateIdentCharts;
  FParams := FIdent.Params;
  FEval := FIdent.Eval;
  FHaveEval := True;
  LJ0 := FIdent.HistJ[0];
  FIdentText := 'Identification: ' + StatusText(FIdent.Status) + ' after ' + IntToStr(FIdent.Iter) + ' iterations (' +
    IntToStr(FIdent.Accepted) + ' accepted, ' + IntToStr(FIdent.Rejected) + ' rejected), J0 = ' + FmtG(LJ0, 7) +
    ' -> J = ' + FmtG(FEval.J, 7) + ' rad^2 (' + FmtF(100 * FEval.J / LJ0, '0.00') + ' %), last mu = ' +
    FmtG(FIdent.Mu, 4) + '. ' + FIdent.Msg;
  if FIdent.Status = isTargetReached then
    UpdateIterLabel(FIdent.Iter, ' | TARGET REACHED (' + FmtF(FEval.RmseDeg, '0.000') + ' deg)', RGB(46, 125, 50))
  else if (FIdent.Settings.TargetRmseDeg > 0.0) and (FEval.RmseDeg > FIdent.Settings.TargetRmseDeg) then
    UpdateIterLabel(FIdent.Iter, ' | stopped > target (' + FmtF(FEval.RmseDeg, '0.000') + ' deg)', RGB(230, 81, 0))
  else
    UpdateIterLabel(FIdent.Iter, ' | ' + StatusText(FIdent.Status) + ' (' + FmtF(FEval.RmseDeg, '0.000') + ' deg)',
      RGB(38, 50, 56));
  ShowParams(FParams);
  FParamsFromIdent := True;
  FLastIter := FIdent.Iter;
  FLastMu := FIdent.Mu;
  FLastPlateau := FIdent.PlateauReached;
  FLastTargetHit := FIdent.Status = isTargetReached;
  PlotRun(FEval, False);
  PlotTorques(FParams);
  ShowResult;
  UpdateFitHud;
  if (FIdent.Settings.TargetRmseDeg > 0.0) and (FEval.RmseDeg > FIdent.Settings.TargetRmseDeg) then
    Log('WARNING', FIdentText + ' Target RMSE ' + FmtG(FIdent.Settings.TargetRmseDeg, 4) + ' deg not reached (final ' +
      FmtF(FEval.RmseDeg, '0.0000') + ' deg).')
  else if FIdent.Status in [isConverged, isTargetReached, isStalled, isStopped] then
    Log('INFO', FIdentText)
  else
    Log('WARNING', FIdentText);
  if FEval.Contacts > 0 then
    Log('WARNING', 'Hyperextension stop hit on ' + IntToStr(FEval.Contacts) +
      ' sub-steps in the final simulation; sensitivities are approximate during stop contact.');
  FreeAndNil(FIdent);
  { a real-time run goes on with the final parameters and stays busy }
  if not FRTActive then
    SetBusy(False);
  pnlGL.Invalidate;
end;

{ Animation and 3D view }

procedure TForm1.SetAnimIndex(AIndex: Integer);
var
  LX: Double;
begin
  if FRun.Count = 0 then
    Exit;
  FAnimIndex := EnsureRange(AIndex, 0, FRun.Count - 1);
  FSyncTrack := True;
  try
    tbAnim.Position := FAnimIndex;
  finally
    FSyncTrack := False;
  end;
  LX := FRun.X[FAnimIndex];
  serCursor.Clear;
  if serData.Count > 0 then
  begin
    serCursor.AddXY(LX, serData.MinYValue);
    serCursor.AddXY(LX, serData.MaxYValue);
  end;
  if IsNan(FRun.ModelDeg[FAnimIndex]) then
    lblAnim.Caption := 't = ' + FmtF(LX, '0.000') + ' s, model stopped'
  else
    lblAnim.Caption := 't = ' + FmtF(LX, '0.000') + ' s   theta ' + FmtF(FRun.ModelDeg[FAnimIndex], '0.0') +
      ' deg (' + AngleRegionText(FRun.ModelDeg[FAnimIndex]) + '), data ' + FmtF(FRun.DataDeg[FAnimIndex], '0.0') +
      ' deg   tau_p = ' + FmtF(FRun.Tau[FAnimIndex], '0.00') + ' N m';
  pnlGL.Invalidate;
end;

procedure TForm1.StopAnim;
begin
  tmrAnim.Enabled := False;
  btnPlay.Caption := 'Play';
end;

procedure TForm1.btnPlayClick(Sender: TObject);
begin
  if FRTActive then
    Exit;
  if tmrAnim.Enabled then
  begin
    StopAnim;
    Exit;
  end;
  if FRun.Count < 2 then
  begin
    Warn('Run Simulate or Identify first; the animation plays the simulated swing.');
    Exit;
  end;
  if FAnimIndex >= FRun.Count - 1 then
    SetAnimIndex(0);
  FAnimStartIndex := FAnimIndex;
  FAnimTick := GetTickCount;
  btnPlay.Caption := 'Pause';
  tmrAnim.Enabled := True;
end;

{ Real-time playback: the sample index follows the elapsed time. }
procedure TForm1.tmrAnimTimer(Sender: TObject);
var
  LElapsed: Double;
  LIdx: Integer;
begin
  if (FRun.Count < 2) or (FData.Period <= 0) then
  begin
    StopAnim;
    Exit;
  end;
  LElapsed := (GetTickCount - FAnimTick) / 1000.0;
  if chkSlow.Checked then
    LElapsed := 0.25 * LElapsed;
  LIdx := FAnimStartIndex + Trunc(LElapsed / FData.Period);
  if LIdx >= FRun.Count - 1 then
  begin
    LIdx := FRun.Count - 1;
    StopAnim;
  end;
  SetAnimIndex(LIdx);
end;

procedure TForm1.tbAnimChange(Sender: TObject);
begin
  if FSyncTrack or (FRun.Count = 0) then
    Exit;
  if tmrAnim.Enabled then
    StopAnim;
  SetAnimIndex(tbAnim.Position);
end;

procedure TForm1.chkGhostClick(Sender: TObject);
begin
  pnlGL.Invalidate;
end;

procedure TForm1.pnlGLDblClick(Sender: TObject);
begin
  if FView <> nil then
    FView.ResetCamera;
  UpdateCameraControls;
  pnlGL.Invalidate;
end;

procedure TForm1.pnlGLMouseDown(Sender: TObject; Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
begin
  if Button = mbLeft then
  begin
    FDragging := True;
    FDragPt := Point(X, Y);
  end;
end;

procedure TForm1.pnlGLMouseMove(Sender: TObject; Shift: TShiftState; X, Y: Integer);
begin
  if not FDragging or (FView = nil) then
    Exit;
  FView.Yaw := FView.Yaw + 0.5 * (X - FDragPt.X);
  { yaw stays between -180 and 180 deg, the range of its track bar }
  while FView.Yaw > 180 do
    FView.Yaw := FView.Yaw - 360;
  while FView.Yaw < -180 do
    FView.Yaw := FView.Yaw + 360;
  FView.Pitch := EnsureRange(FView.Pitch + 0.4 * (Y - FDragPt.Y), -5.0, 85.0);
  FDragPt := Point(X, Y);
  UpdateCameraControls;
  pnlGL.Invalidate;
end;

procedure TForm1.pnlGLMouseUp(Sender: TObject; Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
begin
  FDragging := False;
end;

procedure TForm1.pnlGLResize(Sender: TObject);
begin
  pnlGL.Invalidate;
end;

{ The 3D view is outside the tabs and keeps running; only the input
  column follows the tab. }
procedure TForm1.PageControl1Change(Sender: TObject);
begin
  ShowSidePanels;
end;

{ The scene of the current animation sample. Without a run the leg hangs
  at 90 deg, the vertical of the protractor. }
procedure TForm1.GLPaint(Sender: TObject);
var
  LScene: TKneeScene;
  LI: Integer;
begin
  if (FView = nil) or not pnlGL.HandleAllocated then
    Exit;
  LScene.Anthro := FAnthro;
  LScene.ThetaModel := DegToRad(90);
  LScene.ThetaData := DegToRad(90);
  LScene.TauP := 0;
  LScene.HasModel := True;
  LScene.HasData := False;
  LScene.ShowData := chkGhost.Checked;
  LScene.ShowLabels := chkLabels3D.Checked;
  LScene.HasHyperStop := FHasHyperStop;
  LScene.HyperStopDeg := FHyperStopDeg;
  if FRTActive then
    LScene.Caption := 'REAL TIME ' + cbSpeed.Text + ', pass ' + IntToStr(FRTPass) + ', sample ' + IntToStr(FRTDrawn) +
      ' of ' + IntToStr(FRun.Count) + ', run time ' + RTRunTime
  else if tmrAnim.Enabled then
    LScene.Caption := 'Playback of the last run'
  else
    LScene.Caption := '';
  if FRun.Count > 0 then
  begin
    LI := EnsureRange(FAnimIndex, 0, FRun.Count - 1);
    LScene.HasModel := not IsNan(FRun.ModelDeg[LI]);
    if LScene.HasModel then
    begin
      LScene.ThetaModel := DegToRad(FRun.ModelDeg[LI]);
      LScene.TauP := FRun.Tau[LI];
    end;
    LScene.ThetaData := DegToRad(FRun.DataDeg[LI]);
    LScene.HasData := True;
  end;
  if not FGLFailed then
  begin
    if FView.Render(pnlGL.Handle, pnlGL.ClientWidth, pnlGL.ClientHeight, LScene) then
      Exit;
    FGLFailed := True;
    Log('WARNING', '3D view not available (' + FView.LastError + '). A 2D side view is drawn instead.');
  end;
  DrawFallback(pnlGL.Canvas, LScene);
end;

{ Side view (x forward, y up) with the same pose as the 3D view, used when
  OpenGL cannot be started on this computer. }
procedure TForm1.DrawFallback(ACanvas: TCanvas; const AScene: TKneeScene);
var
  LW, LH, LOx, LOy: Integer;
  LS: Double;
  LPose: TKneePose;

  function P(const AV: TVec3): TPoint;
  begin
    Result := Point(LOx + Round(LS * AV.X), LOy - Round(LS * AV.Y));
  end;

  procedure Leg(const APose: TKneePose; AColor: TColor; AWidth: Integer);
  begin
    ACanvas.Pen.Color := AColor;
    ACanvas.Pen.Width := AWidth;
    ACanvas.MoveTo(P(APose.Knee).X, P(APose.Knee).Y);
    ACanvas.LineTo(P(APose.Ankle).X, P(APose.Ankle).Y);
    ACanvas.MoveTo(P(APose.Heel).X, P(APose.Heel).Y);
    ACanvas.LineTo(P(APose.Toe).X, P(APose.Toe).Y);
  end;

begin
  LW := pnlGL.ClientWidth;
  LH := pnlGL.ClientHeight;
  ACanvas.Brush.Color := RGB(38, 48, 56);
  ACanvas.FillRect(Rect(0, 0, LW, LH));
  LS := 0.8 * Min(LW, LH) / Max(0.5, AScene.Anthro.Length + AScene.Anthro.FootHeight + 0.1);
  LOx := LW div 2;
  LOy := Round(0.25 * LH);
  ACanvas.Pen.Color := RGB(140, 107, 77);
  ACanvas.Pen.Width := 6;
  ACanvas.MoveTo(LOx - Round(LS * (AScene.Anthro.ThighLength + 0.12)), LOy + 12);
  ACanvas.LineTo(LOx - Round(LS * 0.04), LOy + 12);
  ACanvas.Pen.Color := RGB(204, 168, 140);
  ACanvas.Pen.Width := 10;
  ACanvas.MoveTo(LOx - Round(LS * AScene.Anthro.ThighLength), LOy);
  ACanvas.LineTo(LOx, LOy);
  ACanvas.Pen.Style := psDot;
  ACanvas.Pen.Width := 1;
  ACanvas.Pen.Color := clSilver;
  ACanvas.MoveTo(LOx, LOy);
  ACanvas.LineTo(LOx + Round(LS * 0.6), LOy);
  ACanvas.Pen.Style := psSolid;
  if AScene.HasData and AScene.ShowData then
    Leg(KneePose(AScene.Anthro, AScene.ThetaData), RGB(230, 159, 0), 5);
  if AScene.HasModel then
  begin
    LPose := KneePose(AScene.Anthro, AScene.ThetaModel);
    Leg(LPose, RGB(0, 114, 178), 8);
    ACanvas.Brush.Color := RGB(213, 94, 0);
    ACanvas.Pen.Width := 1;
    ACanvas.Pen.Color := RGB(213, 94, 0);
    ACanvas.Ellipse(P(LPose.Com).X - 5, P(LPose.Com).Y - 5, P(LPose.Com).X + 5, P(LPose.Com).Y + 5);
  end;
  ACanvas.Brush.Style := bsClear;
  ACanvas.Font.Color := clWhite;
  ACanvas.Font.Name := 'Segoe UI';
  ACanvas.Font.Height := -12;
  ACanvas.TextOut(8, 6, '2D side view (OpenGL not available)');
  ACanvas.Brush.Style := bsSolid;
end;

{ Input column of the active tab: the knee inputs or those of the LSE
  example. The Run card above it stays, so STOP is always reachable. }
procedure TForm1.ShowSidePanels;
var
  LLse: Boolean;
begin
  LLse := PageControl1.ActivePage = tsLse;
  pnlLseSide.Visible := LLse;
  sbxIdSide.Visible := not LLse;
end;

{ Camera of the 3D view: track bars, mouse and wheel change the same
  values (yaw about the vertical y axis, pitch about the horizontal x
  axis, distance in m). }
procedure TForm1.UpdateCameraLabels;
begin
  if FView = nil then
    Exit;
  lblYawVal.Caption := FmtF(FView.Yaw, '0') + ' deg';
  lblPitchVal.Caption := FmtF(FView.Pitch, '0') + ' deg';
  lblZoomVal.Caption := FmtF(FView.Distance, '0.0') + ' m';
end;

procedure TForm1.UpdateCameraControls;
begin
  if FView = nil then
    Exit;
  FSyncCam := True;
  try
    tbYaw.Position := Round(FView.Yaw);
    tbPitch.Position := Round(FView.Pitch);
    tbZoom.Position := Round(10 * FView.Distance);
  finally
    FSyncCam := False;
  end;
  UpdateCameraLabels;
end;

procedure TForm1.tbCameraChange(Sender: TObject);
begin
  if FSyncCam or (FView = nil) then
    Exit;
  FView.Yaw := tbYaw.Position;
  FView.Pitch := tbPitch.Position;
  FView.Distance := tbZoom.Position / 10;
  UpdateCameraLabels;
  pnlGL.Invalidate;
end;

procedure TForm1.btnResetViewClick(Sender: TObject);
begin
  if FView <> nil then
    FView.ResetCamera;
  UpdateCameraControls;
  pnlGL.Invalidate;
end;

{ Real-time run }

function TForm1.RTSpeed: Double;
begin
  if (cbSpeed.ItemIndex >= 0) and (cbSpeed.ItemIndex <= High(C_SPEEDS)) then
    Result := C_SPEEDS[cbSpeed.ItemIndex]
  else
    Result := 1;
end;

function TForm1.RTRunTime: string;
var
  LSec: Cardinal;
begin
  LSec := (GetTickCount - FRTRunTick) div 1000;
  Result := Format('%d:%.2d', [LSec div 60, LSec mod 60]);
end;

function TForm1.RTStatusText: string;
begin
  Result := 'Real time ' + cbSpeed.Text + ': pass ' + IntToStr(FRTPass) + ', sample ' + IntToStr(FRTDrawn) + ' of ' +
    IntToStr(FRun.Count) + ', run time ' + RTRunTime;
  if FIdent <> nil then
    Result := Result + ', iteration ' + IntToStr(FIdent.Iter) + ' (' + IntToStr(FIdent.Rejected) + ' rejected), J = ' +
      FmtG(FIdent.Eval.J, 7) + ' rad^2, RMSE = ' + FmtF(FIdent.Eval.RmseDeg, '0.0000') + ' deg'
  else if FEval.Ok then
    Result := Result + ', RMSE of this swing = ' + FmtF(FEval.RmseDeg, '0.0000') + ' deg';
  if FRTLseReady and (PageControl1.ActivePage = tsLse) and (FLseIdx > 0) then
    Result := Result + ', LSE sample ' + IntToStr(FLseIdx) + '/' + IntToStr(FLseRes.Count) + ', f = ' +
      FmtF(FLseRes.Freq[FLseIdx - 1], '0.0000') + ' Hz';
end;

procedure TForm1.SetRTButton(ARunning: Boolean);
begin
  if ARunning then
  begin
    btnRealTime.Caption := 'STOP';
    btnRealTime.Tag := 3;
  end
  else
  begin
    btnRealTime.Caption := 'START REAL-TIME';
    btnRealTime.Tag := 9;
  end;
  btnRealTime.Invalidate;
end;

procedure TForm1.btnRealTimeClick(Sender: TObject);
begin
  if FRTActive then
    StopRealTime
  else
    StartRealTime;
end;

{ A changed speed keeps the present sample: the start of the pass is
  moved so that the elapsed time at the new speed reaches it. }
procedure TForm1.cbSpeedChange(Sender: TObject);
begin
  if FRTActive then
  begin
    FRTPassTick := GetTickCount - Cardinal(Round(1000.0 * FRTDrawn * FData.Period / RTSpeed));
    Log('INFO', 'Real-time speed ' + cbSpeed.Text + '.');
  end
  else if FLseActive then
  begin
    FLseStartTick := GetTickCount - Cardinal(Round(1000.0 * FLseIdx * FLseTs / RTSpeed));
    Log('INFO', 'LSE real-time speed ' + cbSpeed.Text + '.');
  end;
end;

procedure TForm1.StartRealTime;
var
  LSel: TTrialArray;
  LSub: Integer;
  LA: TAnthro;
  LP: TParams;
  LMask: TParamMask;
  LSet: TIdentSettings;
  LUpdate: Boolean;
  LHasStop: Boolean;
  LStopDeg: Double;
begin
  if (FIdent <> nil) or FRTActive then
    Exit;
  if not (ReadTrials(LSel, LSub) and ReadAnthro(LA) and ReadParams(LP) and ReadHyperStop(LHasStop, LStopDeg)) then
    Exit;
  LUpdate := chkRTUpdate.Checked;
  if LUpdate and not (ReadMask(LMask) and ReadSettings(LSet)) then
    Exit;
  if LUpdate and ((LMask[C_PAR_PHI1] and LMask[C_PAR_K1]) or (LMask[C_PAR_PHI2] and LMask[C_PAR_K3])) then
    Log('WARNING', 'phi1 with k1 (or phi2 with k3) cannot be identified together (Equation 2.6); the result depends ' +
      'on the start.');
  StopAnim;
  if FLseActive then
    StopLseAnim(True);
  if not PrepareLse(True) then
    Exit;
  FRTLseReady := FLseRes.Count > 0;
  FSel := LSel;
  FAnthro := LA;
  FParams := LP;
  PlotData;
  ClearChart(chtJ);
  ClearChart(chtParam);
  FPlotted := 0;
  FPlateauWarned := False;
  FIdentText := '';
  if LUpdate then
  begin
    FIdent := TKneeIdentifier.Create(FData, FSel, FAnthro, LP, LMask, LSub, LSet);
    if FIdent.Status = isFailed then
    begin
      Fail(FIdent.Msg);
      FreeAndNil(FIdent);
      Exit;
    end;
    FEval := FIdent.Eval;
    FHasInitRmse := True;
    FInitRmseDeg := FEval.RmseDeg;
    FTargetRmseShown := LSet.TargetRmseDeg;
    FHudMode := 'Real-Time';
    FLastMu0 := LSet.Mu0;
    FLastMu := FIdent.Mu;
    FLastIter := FIdent.Iter;
    FLastPlateau := False;
    FLastTargetHit := FIdent.Status = isTargetReached;
    UpdateIdentCharts;
    UpdateIterLabel(FIdent.Iter, ' | RT (target ' + FmtG(LSet.TargetRmseDeg, 4) + ' deg)', RGB(13, 71, 161));
    if FIdent.Status <> isRunning then
      Log('INFO', FIdent.Msg);
  end
  else
  begin
    FEval := Evaluate(FData, FSel, FAnthro, FParams, LSub, False, LHasStop, LStopDeg);
    FHasInitRmse := FEval.Ok;
    FInitRmseDeg := FEval.RmseDeg;
    FHudMode := 'Real-Time';
    FLastIter := 0;
    FLastPlateau := False;
    FLastTargetHit := FEval.Ok and (CurrentTargetRmse > 0.0) and (FEval.RmseDeg <= CurrentTargetRmse);
  end;
  FHaveEval := True;
  if not FEval.Ok then
    Log('WARNING', 'With these values the swing stops early (' + FEval.Msg + '); every pass ends there.');
  PlotRun(FEval, True);
  PlotTorques(FParams);
  ShowResult;
  UpdateFitHud;
  FRTActive := True;
  FRTPass := 0;
  FRTRunTick := GetTickCount;
  SetBusy(True);
  btnRealTime.Enabled := True;
  btnStop.Enabled := True;
  tbAnim.Enabled := False;
  SetRTButton(True);
  RTBeginPass;
  if LUpdate then
    Log('INFO', 'Real-time run started across all three tabs at ' + cbSpeed.Text + ': one knee LSE iteration after ' +
      'each pass of ' + FmtF(FRun.Count * FData.Period, '0.00') + ' s, with Tab 3 sine LSE (N = ' +
      IntToStr(FLseRes.Count) + ') swept in lockstep. Press STOP to end it; the best parameters are kept.')
  else
    Log('INFO', 'Real-time run started across all three tabs at ' + cbSpeed.Text + ' (no knee update, Tab 3 sine ' +
      'LSE N = ' + IntToStr(FLseRes.Count) + ' in lockstep). Press STOP to end it.');
  tmrRT.Enabled := True;
end;

{ Ends the run. The identification, if any, keeps its best parameters,
  and the complete curves of the last pass are drawn. }
procedure TForm1.StopRealTime;
var
  LLast: Integer;
  LChart: TChart;
  LPasses: Integer;
  LTime: string;
begin
  tmrRT.Enabled := False;
  if not FRTActive then
    Exit;
  LLast := FRTDrawn - 1;
  LPasses := FRTPass;
  LTime := RTRunTime;
  FRTActive := False;
  try
    if FIdent <> nil then
    begin
      FIdent.Stop('Real-time run stopped by the user after ' + IntToStr(FIdent.Iter) + ' iterations.');
      FinishIdent;
    end
    else
    begin
      PlotRun(FEval, False);
      ShowResult;
    end;
  finally
    if FRTLseReady then
    begin
      AddLseSamples(FLseRes.Count);
      for LChart in TArray<TChart>.Create(chtLseOut, chtLseErr, chtLseMu, chtLseF) do
        ResetChart(LChart);
      FRTLseReady := False;
      FinishLseLog(False);
    end;
    for LChart in TArray<TChart>.Create(chtFit, chtErr, chtTauT, chtPhase) do
      ResetChart(LChart);
    serTNow.Clear;
    SetRTButton(False);
    btnStop.Enabled := True;
    tbAnim.Enabled := True;
    SetBusy(False);
  end;
  if LLast >= 0 then
    SetAnimIndex(LLast);
  Log('INFO', 'Real-time run stopped after ' + IntToStr(LPasses) + ' pass(es), run time ' + LTime + '. Play or the ' +
    'time bar shows the last swing again.');
  pnlGL.Invalidate;
end;

procedure RTSetRange(AAxis: TChartAxis; AMin, AMax: Double);
var
  LPad: Double;
begin
  if IsNan(AMin) or IsNan(AMax) or (AMax < AMin) then
  begin
    AAxis.Automatic := True;
    Exit;
  end;
  LPad := 0.05 * (AMax - AMin);
  if LPad < 1.0e-6 then
    LPad := 1.0;
  AAxis.SetMinMax(AMin - LPad, AMax + LPad);
end;

{ The axes are fixed to the whole pass before it is drawn, so they do not
  jump while the curves grow. }
procedure TForm1.RTFixAxes;
var
  LI: Integer;
  LE, LG: Double;
  LEMin, LEMax, LTMin, LTMax, LPxMin, LPxMax, LPyMin, LPyMax: Double;
  LChart: TChart;

  procedure Take(AV: Double; var AMin, AMax: Double);
  begin
    if IsNan(AV) then
      Exit;
    if IsNan(AMin) or (AV < AMin) then
      AMin := AV;
    if IsNan(AMax) or (AV > AMax) then
      AMax := AV;
  end;

begin
  if FRun.Count < 2 then
    Exit;
  LEMin := NaN;
  LEMax := NaN;
  LTMin := NaN;
  LTMax := NaN;
  LPxMin := NaN;
  LPxMax := NaN;
  LPyMin := NaN;
  LPyMax := NaN;
  for LI := 0 to FRun.Count - 1 do
  begin
    Take(FRun.DataDeg[LI], LPxMin, LPxMax);
    Take(FRun.DataOmegaDeg[LI], LPyMin, LPyMax);
    if IsNan(FRun.ModelDeg[LI]) then
      Continue;
    LE := FRun.DataDeg[LI] - FRun.ModelDeg[LI];
    LG := FAnthro.GravTorque * Cos(DegToRad(FRun.ModelDeg[LI]));
    Take(LE, LEMin, LEMax);
    Take(FRun.Tau[LI], LTMin, LTMax);
    Take(LG, LTMin, LTMax);
    Take(FRun.ModelDeg[LI], LPxMin, LPxMax);
    Take(FRun.OmegaDeg[LI], LPyMin, LPyMax);
  end;
  for LI := 0 to serErrStart.Count - 1 do
    Take(serErrStart.YValue[LI], LEMin, LEMax);
  for LChart in TArray<TChart>.Create(chtFit, chtErr, chtTauT) do
    LChart.BottomAxis.SetMinMax(FRun.X[0], FRun.X[FRun.Count - 1]);
  RTSetRange(chtErr.LeftAxis, LEMin, LEMax);
  RTSetRange(chtTauT.LeftAxis, LTMin, LTMax);
  RTSetRange(chtPhase.BottomAxis, LPxMin, LPxMax);
  RTSetRange(chtPhase.LeftAxis, LPyMin, LPyMax);
end;

{ Start of a pass: the curves of the model are emptied and grow again
  from the release; the data stay. }
procedure TForm1.RTBeginPass;
var
  LI: Integer;
begin
  FRun := MakeCurves(FEval);
  Inc(FRTPass);
  FRTDrawn := 0;
  FRTPassTick := GetTickCount;
  serModel.Clear;
  serErr.Clear;
  serPhModel.Clear;
  serPhData.Clear;
  serTauP.Clear;
  serTauG.Clear;
  serTNow.Clear;
  for LI := 0 to FRun.Count - 1 do
    if not IsNan(FRun.DataOmegaDeg[LI]) then
      serPhData.AddXY(FRun.DataDeg[LI], FRun.DataOmegaDeg[LI]);
  tbAnim.Max := Max(1, FRun.Count - 1);
  RTFixAxes;
  if FRTLseReady and ((FRTPass = 1) or (FLseRes.Count <= 5000)) then
    ClearLseCharts;
end;

{ One sample of the present pass on every chart. False when the model
  stopped before this sample (the pass then ends). }
function TForm1.RTAddSample(AIndex: Integer): Boolean;
var
  LX, LM: Double;
begin
  LM := FRun.ModelDeg[AIndex];
  Result := not IsNan(LM);
  if not Result then
    Exit;
  LX := FRun.X[AIndex];
  serModel.AddXY(LX, LM);
  serErr.AddXY(LX, FRun.DataDeg[AIndex] - LM);
  serPhModel.AddXY(LM, FRun.OmegaDeg[AIndex]);
  serTauP.AddXY(LX, FRun.Tau[AIndex]);
  serTauG.AddXY(LX, FAnthro.GravTorque * Cos(DegToRad(LM)));
end;

{ End of a pass: with the update ticked, one LSE iteration (accepted or
  rejected with mu0 halved, Equation 2.5); then the next pass starts with
  the present parameters. }
procedure TForm1.RTEndPass;
begin
  if FIdent <> nil then
  begin
    if FIdent.Status = isRunning then
      FIdent.Step;
    UpdateIdentCharts;
    FParams := FIdent.Params;
    FEval := FIdent.Eval;
    FLastIter := FIdent.Iter;
    FLastMu := FIdent.Mu;
    FLastPlateau := FIdent.PlateauReached;
    FLastTargetHit := FIdent.Status = isTargetReached;
    ShowParams(FParams);
    PlotTorques(FParams);
    if FIdent.PlateauReached and not FPlateauWarned then
    begin
      FPlateauWarned := True;
      Log('WARNING', FIdent.PlateauMsg);
    end;
    if FIdent.PlateauReached then
      UpdateIterLabel(FIdent.Iter, ' | PLATEAU > target (press STOP)', RGB(230, 81, 0))
    else
      UpdateIterLabel(FIdent.Iter, ' | RT RMSE ' + FmtF(FEval.RmseDeg, '0.000') + ' deg', RGB(13, 71, 161));
    if FIdent.Status <> isRunning then
    begin
      FinishIdent;
      Log('INFO', 'The real-time run goes on with these parameters until STOP is pressed.');
    end;
  end;
  ShowResult;
  UpdateFitHud;
  RTBeginPass;
end;

{ The sample of the present pass follows the wall clock at the chosen
  speed (KneeModel.PassSampleIndex), so the swing takes its real time at
  x1 whatever the timer resolution is. }
procedure TForm1.tmrRTTimer(Sender: TObject);
var
  LTarget, LI, LK, LLseTarget: Integer;
  LEnd: Boolean;
begin
  tmrRT.Enabled := False;
  if not FRTActive then
    Exit;
  try
    if FRun.Count = 0 then
    begin
      Warn('The real-time run has no samples to show and was stopped.');
      StopRealTime;
      Exit;
    end;
    LTarget := PassSampleIndex((GetTickCount - FRTPassTick) / 1000.0, RTSpeed, FData.Period, FRun.Count);
    LEnd := False;
    LI := FRTDrawn;
    while LI < LTarget do
    begin
      if not RTAddSample(LI) then
      begin
        LEnd := True;
        Break;
      end;
      Inc(LI);
    end;
    FRTDrawn := LI;
    if FRTDrawn > 0 then
    begin
      LK := FRTDrawn - 1;
      SetAnimIndex(LK);
      serTNow.Clear;
      serTNow.AddXY(FRun.ModelDeg[LK], FAnthro.GravTorque * Cos(DegToRad(FRun.ModelDeg[LK])) + FRun.Tau[LK]);
    end;
    if FRTLseReady and (FLseIdx < FLseRes.Count) then
    begin
      if LEnd or (FRTDrawn >= FRun.Count) then
        LLseTarget := FLseRes.Count
      else
        LLseTarget := Integer((Int64(FRTDrawn) * Int64(FLseRes.Count)) div Int64(FRun.Count));
      if LLseTarget > FLseIdx then
        AddLseSamples(LLseTarget);
    end;
    if LEnd or (FRTDrawn >= FRun.Count) then
      RTEndPass;
    SetStatus(RTStatusText);
  except
    on E: Exception do
    begin
      Log('ERROR', 'Real-time run stopped by an error: ' + E.ClassName + ': ' + E.Message +
        '. The best parameters so far are kept.');
      StopRealTime;
    end;
  end;
  if FRTActive then
    tmrRT.Enabled := True;
end;

{ Parameter file (as parameter.txt of the earlier programs, which hold c,
  k1 to k4 and both phi): the seven values of Equation 1.4 and the
  subject. When the table still shows the last result, the values are
  written with full precision. }
procedure TForm1.btnSaveParamsClick(Sender: TObject);
var
  LP: TParams;
  LBW, LBH: Double;
  LSame: Boolean;
  LI: Integer;
  LShown: string;
  LComments: TTextLines;
  LLines: TTextLines;
  LList: TStringList;
begin
  if not (ReadParams(LP) and ReadRange(vleBody, C_KEY_BW, 10, 300, LBW) and
    ReadRange(vleBody, C_KEY_BH, 50, 250, LBH)) then
    Exit;
  LSame := FHaveEval;
  for LI := 0 to C_NPAR - 1 do
  begin
    if LI >= C_PAR_PHI1 then
      LShown := FmtG(RadToDeg(FParams[LI]), 6)
    else
      LShown := FmtG(FParams[LI], 6);
    LSame := LSame and (LShown = Trim(vleParams.Values[C_PARAM_KEYS[LI]]));
  end;
  SetLength(LComments, 1);
  LComments[0] := 'Saved ' + FormatDateTime('yyyy-mm-dd hh:nn:ss', Now);
  if LSame then
  begin
    LP := FParams;
    SetLength(LComments, 2);
    if FEval.Ok then
      LComments[1] := 'Last result for these values: J = ' + FmtG(FEval.J, 8) + ' rad^2, RMSE = ' +
        FmtF(FEval.RmseDeg, '0.0000') + ' deg over ' + IntToStr(FEval.Samples) + ' samples'
    else
      LComments[1] := 'Last result for these values: the simulation stopped early';
    if FIdentText <> '' then
    begin
      SetLength(LComments, 3);
      LComments[2] := FIdentText;
    end;
  end;
  SaveDialogParam.FileName := C_PARAM_FILE;
  if SaveDialogParam.InitialDir = '' then
    SaveDialogParam.InitialDir := ExtractFilePath(ParamStr(0));
  if not SaveDialogParam.Execute then
    Exit;
  LLines := ParamFileLines(LP, LBW, LBH, LComments);
  LList := TStringList.Create;
  try
    for LI := 0 to High(LLines) do
      LList.Add(LLines[LI]);
    try
      LList.SaveToFile(SaveDialogParam.FileName, TEncoding.UTF8);
      Log('INFO', 'Parameters saved to ' + SaveDialogParam.FileName + ' (c, k1 to k4, phi1, phi2 and the subject).');
    except
      on E: Exception do
        Fail('The parameter file could not be written: ' + E.Message);
    end;
  finally
    LList.Free;
  end;
end;

procedure TForm1.btnLoadParamsClick(Sender: TObject);
var
  LStart: TParams;
  LV: Double;
  LI, LSub: Integer;
  LList: TStringList;
  LLines: TTextLines;
  LF: TParamFile;
  LSel: TTrialArray;
  LA: TAnthro;
  LHasStop: Boolean;
  LStopDeg: Double;
  LMsg, LText, LRmseMsg: string;
begin
  if (FIdent <> nil) or FRTActive then
    Exit;
  if OpenDialogParam.InitialDir = '' then
    OpenDialogParam.InitialDir := ExtractFilePath(ParamStr(0));
  if not OpenDialogParam.Execute then
    Exit;
  { values of the table that are not in the file stay as they are }
  LStart := DefaultParams;
  for LI := 0 to C_NPAR - 1 do
  begin
    LText := Trim(StringReplace(vleParams.Values[C_PARAM_KEYS[LI]], ',', '.', [rfReplaceAll]));
    if TryStrToFloat(LText, LV, Fs) and not IsNan(LV) and not IsInfinite(LV) then
      if LI >= C_PAR_PHI1 then
        LStart[LI] := DegToRad(LV)
      else
        LStart[LI] := LV;
  end;
  LList := TStringList.Create;
  try
    try
      LList.LoadFromFile(OpenDialogParam.FileName);
    except
      on E: Exception do
      begin
        Fail('The parameter file could not be read: ' + E.Message);
        Exit;
      end;
    end;
    SetLength(LLines, LList.Count);
    for LI := 0 to LList.Count - 1 do
      LLines[LI] := LList[LI];
  finally
    LList.Free;
  end;
  if not ParseParamFile(LLines, LStart, LF, LMsg) then
  begin
    Fail('No parameters were loaded from ' + ExtractFileName(OpenDialogParam.FileName) + ': ' + LMsg);
    Exit;
  end;
  ShowParams(LF.Params);
  if LF.HasBody then
  begin
    vleBody.Values[C_KEY_BW] := FmtG(LF.BodyMass, 6);
    vleBody.Values[C_KEY_BH] := FmtG(LF.BodyHeightCm, 6);
    LMsg := LMsg + ' Subject BW ' + FmtG(LF.BodyMass, 6) + ' kg, BH ' + FmtG(LF.BodyHeightCm, 6) + ' cm.';
  end;
  FParamsFromIdent := False;
  if LF.EarlierKeys then
    Log('WARNING', 'The file uses the keys of the earlier student programs (C, phase_1, phase_2). Those programs ' +
      'measure theta from the vertical and scale the torque by pi/180 and the k3 term by 1/50, so their values do ' +
      'not describe Equation 1.4 of this program (report Section 2.4).');
  if LF.Params[C_PAR_K3] > 0 then
    Log('WARNING', 'k3 > 0 pulls the leg further into flexion beyond phi2 (theta from the horizontal); the ' +
      'simulation usually leaves the plausible range.');
  { Auto-evaluate and plot recalled parameters immediately so the trial chart
    displays live recall RMSE and Epoch N x T without an extra click (ISS-191). }
  if FHaveData and ReadTrials(LSel, LSub) and ReadAnthro(LA) and ReadHyperStop(LHasStop, LStopDeg) then
  begin
    StopAnim;
    FSel := LSel;
    FAnthro := LA;
    FParams := LF.Params;
    PlotData;
    serStart.Clear;
    serErrStart.Clear;
    FEval := Evaluate(FData, FSel, FAnthro, FParams, LSub, False, LHasStop, LStopDeg);
    FHaveEval := True;
    FIdentText := 'Recalled from ' + ExtractFileName(OpenDialogParam.FileName);
    FHasInitRmse := FEval.Ok;
    FInitRmseDeg := FEval.RmseDeg;
    FHudMode := 'Recall';
    FLastPlateau := False;
    FLastTargetHit := FEval.Ok and (CurrentTargetRmse > 0.0) and (FEval.RmseDeg <= CurrentTargetRmse);
    PlotRun(FEval, False);
    PlotTorques(FParams);
    ShowResult;
    UpdateFitHud;
    pnlGL.Invalidate;
    if FEval.Ok then
      LRmseMsg := ' Recall RMSE = ' + FmtF(FEval.RmseDeg, '0.0000') + ' deg (1 epoch = ' + EpochSummaryText + ').'
    else
      LRmseMsg := ' Recall simulation stopped early: ' + FEval.Msg;
    Log('INFO', 'Loaded ' + OpenDialogParam.FileName + ': ' + LMsg + LRmseMsg);
  end
  else
    Log('INFO', 'Loaded ' + OpenDialogParam.FileName + ': ' + LMsg + ' Simulate or START REAL-TIME shows the swing ' +
      'with these values.');
end;

{ LSE example of the sheet }

procedure TForm1.ClearLseCharts;
var
  LChart: TChart;
begin
  for LChart in TArray<TChart>.Create(chtLseOut, chtLseErr, chtLseMu, chtLseF) do
    ClearChart(LChart);
  FLseIdx := 0;
end;

function TForm1.PrepareLse(AFixAxes: Boolean): Boolean;
var
  LFsys, LF0, LTs, LMu0, LTau: Double;
  LN, LK: Integer;
  LChart: TChart;
  LEMin, LEMax, LMMin, LMMax, LFMin, LFMax: Double;

  procedure Grow(var AMin, AMax: Double; AVal: Double);
  begin
    if IsNan(AVal) or IsInfinite(AVal) then
      Exit;
    if AVal < AMin then
      AMin := AVal;
    if AVal > AMax then
      AMax := AVal;
  end;

begin
  Result := False;
  if not (ReadRange(vleLse, C_KEY_FSYS, 1.0e-3, 1.0e3, LFsys) and ReadRange(vleLse, C_KEY_F0, -1.0e3, 1.0e3, LF0) and
    ReadRange(vleLse, C_KEY_TS, 1.0e-6, 10, LTs) and ReadCount(vleLse, C_KEY_N, 2, 1000000, LN) and
    ReadRange(vleLse, C_KEY_LSEMU, 0, 1.0e6, LMu0) and ReadRange(vleLse, C_KEY_LSETAU, 1.0e-6, 1.0e12, LTau)) then
    Exit;
  if LFsys * LTs > 0.5 then
    Log('WARNING', 'f_sys Ts > 0.5: the system output is sampled below the Nyquist rate.');
  FLseRes := RunLseDemo(LFsys, LF0, LTs, LMu0, LTau, LN, rgLseForm.ItemIndex = 0);
  FLseFsys := LFsys;
  FLseTs := LTs;
  ClearLseCharts;
  if AFixAxes and (FLseRes.Count > 1) then
  begin
    LEMin := Infinity; LEMax := -Infinity;
    LMMin := Infinity; LMMax := -Infinity;
    LFMin := LFsys; LFMax := LFsys;
    for LK := 0 to FLseRes.Count - 1 do
    begin
      Grow(LEMin, LEMax, FLseRes.Error[LK]);
      Grow(LEMin, LEMax, FLseRes.Grad[LK]);
      Grow(LMMin, LMMax, FLseRes.Mu[LK]);
      Grow(LFMin, LFMax, FLseRes.Freq[LK]);
    end;
    for LChart in TArray<TChart>.Create(chtLseOut, chtLseErr, chtLseMu, chtLseF) do
      LChart.BottomAxis.SetMinMax(0, FLseRes.Count - 1);
    chtLseOut.LeftAxis.SetMinMax(-1.15, 1.15);
    RTSetRange(chtLseErr.LeftAxis, LEMin, LEMax);
    RTSetRange(chtLseMu.LeftAxis, LMMin, LMMax);
    RTSetRange(chtLseF.LeftAxis, LFMin, LFMax);
  end;
  Result := True;
end;

procedure TForm1.AddLseSamples(ATarget: Integer);
var
  LK, LStop: Integer;
begin
  LStop := Min(ATarget, FLseRes.Count);
  for LK := FLseIdx to LStop - 1 do
  begin
    serLsePlant.AddXY(LK, FLseRes.Plant[LK]);
    serLseModel.AddXY(LK, FLseRes.Model[LK]);
    serLseErr.AddXY(LK, FLseRes.Error[LK]);
    serLseGrad.AddXY(LK, FLseRes.Grad[LK]);
    serLseMu.AddXY(LK, FLseRes.Mu[LK]);
    serLseF.AddXY(LK, FLseRes.Freq[LK]);
    serLseFsys.AddXY(LK, FLseFsys);
  end;
  if LStop > FLseIdx then
    FLseIdx := LStop;
end;

procedure TForm1.FinishLseLog(AStopped: Boolean);
begin
  if not FLseRes.Ok then
  begin
    Warn('LSE example stopped: ' + FLseRes.Msg);
    Exit;
  end;
  if AStopped then
    Log('INFO', 'LSE animation stopped at sample ' + IntToStr(FLseIdx) + ' of ' + IntToStr(FLseRes.Count) + '.')
  else if FLseRes.SettleSample >= 0 then
    Log('INFO', 'LSE example: f = ' + FmtG(FLseRes.FinalFreq, 8) + ' Hz after ' + IntToStr(FLseRes.Count) +
      ' samples, within 1 % of f_sys from sample ' + IntToStr(FLseRes.SettleSample) + '.')
  else
    Log('WARNING', 'LSE example: f = ' + FmtG(FLseRes.FinalFreq, 8) + ' Hz after ' + IntToStr(FLseRes.Count) +
      ' samples, not within 1 % of f_sys (mu0 too large or too small, or f0 too far: J of a sine has many local ' +
      'minima in f).');
end;

procedure TForm1.StopLseAnim(ACancelled: Boolean);
var
  LChart: TChart;
begin
  tmrLse.Enabled := False;
  if not FLseActive then
    Exit;
  FLseActive := False;
  btnLseRun.Caption := 'Run LSE';
  btnLseRun.Tag := 1;
  btnLseRun.Invalidate;
  vleLse.Enabled := True;
  rgLseForm.Enabled := True;
  btnLseDefaults.Enabled := True;
  chkLseAnimate.Enabled := True;
  for LChart in TArray<TChart>.Create(chtLseOut, chtLseErr, chtLseMu, chtLseF) do
    ResetChart(LChart);
  FinishLseLog(ACancelled);
  SetStatus('Ready. F1 shows the equations, F2 the reference figures.');
end;

procedure TForm1.tmrLseTimer(Sender: TObject);
var
  LEnd: Integer;
begin
  if not FLseActive then
  begin
    tmrLse.Enabled := False;
    Exit;
  end;
  LEnd := PassSampleIndex((GetTickCount - FLseStartTick) / 1000.0, RTSpeed, FLseTs, FLseRes.Count);
  if (LEnd = FLseIdx) and (FLseIdx = 0) then
    LEnd := 1;
  AddLseSamples(LEnd);
  if FLseIdx > 0 then
    SetStatus('LSE real-time ' + cbSpeed.Text + ': sample ' + IntToStr(FLseIdx) + ' of ' + IntToStr(FLseRes.Count) +
      ', f = ' + FmtF(FLseRes.Freq[FLseIdx - 1], '0.0000') + ' Hz (target ' + FmtG(FLseFsys, 5) + ' Hz)');
  if FLseIdx >= FLseRes.Count then
    StopLseAnim(False);
end;

procedure TForm1.RunLseAction(AAnimate: Boolean);
begin
  if (FIdent <> nil) or FRTActive then
    Exit;
  if FLseActive then
  begin
    StopLseAnim(True);
    Exit;
  end;
  if not PrepareLse(AAnimate) then
    Exit;
  if (not AAnimate) or (FLseRes.Count <= 1) then
  begin
    AddLseSamples(FLseRes.Count);
    FinishLseLog(False);
    Exit;
  end;
  FLseStartTick := GetTickCount;
  FLseActive := True;
  vleLse.Enabled := False;
  rgLseForm.Enabled := False;
  btnLseDefaults.Enabled := False;
  chkLseAnimate.Enabled := False;
  btnLseRun.Enabled := True;
  btnLseRun.Caption := 'Stop LSE';
  btnLseRun.Tag := 3;
  btnLseRun.Invalidate;
  tmrLse.Enabled := True;
end;

procedure TForm1.btnLseRunClick(Sender: TObject);
begin
  RunLseAction(chkLseAnimate.Checked);
end;

procedure TForm1.btnLseDefaultsClick(Sender: TObject);
begin
  vleLse.Values[C_KEY_FSYS] := '1.68';
  vleLse.Values[C_KEY_F0] := '1';
  vleLse.Values[C_KEY_TS] := '0.01';
  vleLse.Values[C_KEY_N] := '200';
  vleLse.Values[C_KEY_LSEMU] := '2.8';
  vleLse.Values[C_KEY_LSETAU] := '43';
  rgLseForm.ItemIndex := 0;
  Log('INFO', 'LSE example defaults: f_sys = 1.68 Hz, f0 = 1 Hz, Ts = 0.01 s, N = 200, mu0 = 2.8, tau = 43, ' +
    'derivative of the sheet.');
end;

{ Header buttons }

procedure TForm1.btnEquationsClick(Sender: TObject);
begin
  FormEquations.Show;
  FormEquations.BringToFront;
end;

{ Figures of the problem sheet and the lectures (FigureViewer.pas), opened
  at the first figure of the active tab: R2 measured knee angle, R3 leg
  model and motion equation, R6 LSE example. Also opened by F2; the
  equation sheet opens R4, the LSE identification loop. }
procedure TForm1.btnReferenceClick(Sender: TObject);
begin
  ShowReferenceFigures(Self, FigureForActiveTab);
end;

function TForm1.FigureForActiveTab: Integer;
begin
  if PageControl1.ActivePage = tsAnalysis then
    Result := FIG_TORQUE
  else if PageControl1.ActivePage = tsLse then
    Result := FIG_LSE
  else
    Result := FIG_IDENT;
end;

procedure TForm1.btnExitClick(Sender: TObject);
begin
  Close;
end;

procedure TForm1.btnClearClick(Sender: TObject);
var
  LChart: TChart;
begin
  if (FIdent <> nil) or FRTActive then
    Exit;
  if FLseActive then
    StopLseAnim(True);
  if MessageDlg('Clear every chart, result and message, and reset start parameters to defaults?',
    mtConfirmation, [mbYes, mbNo], 0) <> mrYes then
    Exit;
  ClearRunOutputs;
  for LChart in TArray<TChart>.Create(chtLseOut, chtLseErr, chtLseMu, chtLseF) do
    ClearChart(LChart);
  ShowParams(DefaultParams);
  chkIdC.Checked := True;
  chkIdK1.Checked := True;
  chkIdK2.Checked := True;
  chkIdK3.Checked := True;
  chkIdK4.Checked := True;
  chkIdPhi1.Checked := False;
  chkIdPhi2.Checked := False;
  chkNonNegK1.Checked := False;
  FParamsFromIdent := False;
  PlotData;
  redLog.Clear;
  Log('INFO', 'All outputs cleared and start parameters reset to defaults (data file and optimisation settings kept).');
end;

function TForm1.ActiveCharts: TArray<TChart>;
begin
  if PageControl1.ActivePage = tsAnalysis then
    Result := TArray<TChart>.Create(chtTorque, chtPhase, chtErr, chtTauT)
  else if PageControl1.ActivePage = tsLse then
    Result := TArray<TChart>.Create(chtLseOut, chtLseErr, chtLseMu, chtLseF)
  else
    Result := TArray<TChart>.Create(chtFit, chtJ, chtParam);
end;

{ Every series with points of the active tab, one row per point: chart,
  series, x, y. The result text is saved next to it as _result.txt. }
procedure TForm1.btnExportCSVClick(Sender: TObject);
var
  LWriter: TStreamWriter;
  LChart: TChart;
  LI, LJ, LRows: Integer;
  LTxt: string;
begin
  LRows := 0;
  for LChart in ActiveCharts do
    for LI := 0 to LChart.SeriesCount - 1 do
      if LChart.Series[LI].ShowInLegend then
        Inc(LRows, LChart.Series[LI].Count);
  if LRows = 0 then
  begin
    Warn('Nothing to export on this tab yet: run a computation first.');
    Exit;
  end;
  SaveDialogCSV.FileName := 'knee_' + LowerCase(PageControl1.ActivePage.Name) + '.csv';
  if not SaveDialogCSV.Execute then
    Exit;
  try
    LWriter := TStreamWriter.Create(SaveDialogCSV.FileName, False, TEncoding.UTF8);
    try
      LWriter.WriteLine('chart,series,x,y');
      for LChart in ActiveCharts do
        for LI := 0 to LChart.SeriesCount - 1 do
          if LChart.Series[LI].ShowInLegend then
            for LJ := 0 to LChart.Series[LI].Count - 1 do
              LWriter.WriteLine(LChart.Name + ',"' + LChart.Series[LI].Title + '",' +
                FmtG(LChart.Series[LI].XValue[LJ], 15) + ',' + FmtG(LChart.Series[LI].YValue[LJ], 15));
    finally
      LWriter.Free;
    end;
    Log('INFO', 'Saved ' + IntToStr(LRows) + ' points to ' + SaveDialogCSV.FileName);
    if (PageControl1.ActivePage <> tsLse) and (Trim(redResult.Lines.Text) <> '') then
    begin
      LTxt := ChangeFileExt(SaveDialogCSV.FileName, '') + '_result.txt';
      redResult.Lines.SaveToFile(LTxt, TEncoding.UTF8);
      Log('INFO', 'Saved the result text to ' + LTxt);
    end;
  except
    on E: Exception do
      Fail('The file could not be written: ' + E.Message);
  end;
end;

{ The charts of the active tab as one PNG, in the layout of the window
  (the 3D view is not part of the image). }
procedure TForm1.btnExportPNGClick(Sender: TObject);
var
  LBmp: TBitmap;
  LPng: TPngImage;
  LChart: TChart;
  LCharts: TArray<TChart>;
  LW, LH: Integer;
begin
  LCharts := ActiveCharts;
  SaveDialogPNG.FileName := 'knee_' + LowerCase(PageControl1.ActivePage.Name) + '.png';
  if not SaveDialogPNG.Execute then
    Exit;
  try
    LBmp := TBitmap.Create;
    try
      LBmp.PixelFormat := pf24bit;
      LW := 0;
      LH := 0;
      for LChart in LCharts do
      begin
        LW := Max(LW, LChart.Left + LChart.Width);
        LH := Max(LH, LChart.Top + LChart.Height);
      end;
      LBmp.SetSize(LW, LH);
      LBmp.Canvas.Brush.Color := clWhite;
      LBmp.Canvas.FillRect(Rect(0, 0, LW, LH));
      for LChart in LCharts do
        LChart.Draw(LBmp.Canvas, Rect(LChart.Left, LChart.Top, LChart.Left + LChart.Width,
          LChart.Top + LChart.Height));
      LPng := TPngImage.Create;
      try
        LPng.Assign(LBmp);
        LPng.SaveToFile(SaveDialogPNG.FileName);
      finally
        LPng.Free;
      end;
    finally
      LBmp.Free;
    end;
    Log('INFO', 'Saved ' + SaveDialogPNG.FileName);
  except
    on E: Exception do
      Fail('The PNG file could not be written: ' + E.Message);
  end;
end;

end.

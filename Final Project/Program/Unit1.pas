unit Unit1;

{
  Unit1.pas - Main form of the shoulder joint movement model program
  (Biocybernetics Final Project, Shoulder Joint Movement Model Simulation).

  Author : Jeremia Christ Immanuel Manalu (5023231017)

  Root column (left, visible on every tab): the OpenGL arm and the
  real-time run. The radio group chooses the sagittal plane, the frontal
  plane or both. Start active steps them with the PID inputs of the tabs in
  wall-clock time until Stop; Start passive releases the arm from the
  release angle of tab 1 without torque, so it swings back to rest.
  The 3D arm and the charts of tabs 1 to 4 follow the run (last 10 s on the
  time axes), the error chart with the running RMSE. Replay plays the last
  batch run of tab 2.
  One tab per part of the handout:
    Model and Passive Test   Problems 1 and 2: m, l, Ig, Io of the arm from
                             BW, BH and the segment table, passive release
                             test and the iteration of C and k
    PID Tracking             Problem 3: PID torque in Equation 1.8, target
                             vs realized angle, torque, error, RMSE, ts,
                             grid search of Kp, Ki, Kd
    Speed and Adaptation     Problem 4: other movement speeds, adaptation
                             p = p - eta dV/dp of every gain
    Phase Plots              transversal phase angle and phase planes
  The numerical work is done by ShoulderModel.pas (no user interface; the
  batch runs and the real-time run use the same TTrackStepper), the 3D
  view by ArmView.pas and the equation sheet by Unit2.pas.

  Every control, chart, series and legend is designed in Unit1.dfm. Buttons
  and cards are TPanels; the interposer class below only paints them
  (gradient, hover and pressed state) according to their Tag, so they stay
  visible in the Form Designer. The code reads the inputs and fills the
  series. Legends are never changed at run time (A3 ISS-069).

  UI v2 (ISS-077, ISS-078): every card has a title strip that is a real
  panel of the form, buttons fade in on hover and look pressed while held,
  each button group has its own colour (EXIT red, CLEAR green), the charts
  mark the nearest point with a cross-hair and a value box, and every
  computation disables the action buttons until it has finished, so clicks
  made meanwhile are dropped instead of starting a second run.

  UI v3 (ISS-111): the 3D view moved out of the tabs into the root column
  (width adjustable with a splitter), with a detailed hand, the rotation
  axes, angle arcs, planes and labels, and the real-time run fills every
  chart that belongs to the arm while it runs.

  UI v3.1 (ISS-112): passive real-time run (Problem 2) next to the active
  one, the running RMSE on the error chart in batch and real-time runs, the
  reference figures window of Assignment 1 (ISS-110), and the choice of the
  sagittal plane, the frontal plane or both for the real-time runs.

  Keys and mouse: F1 opens the equation sheet, F2 (or the purple Ref.
  figures button) the figures of the handout and the lecture slides that
  belong to the active tab (FigureViewer.pas). Over a chart the wheel zooms
  at the cursor (Shift + wheel: time axis only), a drag to the lower right
  zooms into a box, a right drag pans and a double click restores the full
  view. A left drag on the 3D view turns the camera.
}

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, System.Types, System.Math, System.UITypes, System.Diagnostics, Vcl.Graphics, Vcl.Controls,
  Vcl.Forms, Vcl.Dialogs, Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.Grids, Vcl.ValEdit,
  Vcl.ComCtrls, Vcl.GraphUtil, Vcl.Imaging.pngimage, VCLTee.TeEngine,
  VCLTee.TeeProcs, VCLTee.Chart, VCLTee.Series, VclTee.TeeGDIPlus, ShoulderModel, ArmView;

type
  { Interposer: the TPanels of Unit1.dfm become this class at run time.
    Tag 0 = normal panel, 1 to 9 = buttons (1 blue, 2 teal, 3 red, 4 slate,
    5 purple, 6 orange, 7 green, 8 indigo, 9 cyan), 11 = page header,
    10 and 12 to 16 = card bodies, 30 to 36 = the title strip of a card,
    whose colour shows the role of the card (30 actions, 32 editable inputs,
    33 messages and warnings, 34 computed results, 35 help, 36 performance).
    Tag 20 = OpenGL host, painted by OnGLPaint only.
    The strips and buttons have their own colour in Unit1.dfm, so the Form
    Designer already shows the layout; at run time this class paints the
    gradients. A button brightens smoothly while the mouse is over it (a
    short fade driven by its own timer), looks lifted with a light top edge
    and a shadow below, and is drawn pressed (darker, inverted gradient,
    inner shadow, caption moved by one pixel) while the left button is held. }
  TPanel = class(Vcl.ExtCtrls.TPanel)
  private
    FHover: Boolean;
    FDown: Boolean;
    FGlow: Double;          { 0 = normal, 1 = full hover brightness }
    FFade: TTimer;
    function IsButton: Boolean;
    function IsCard: Boolean;
    function IsStrip: Boolean;
    procedure StartFade;
    procedure FadeTick(Sender: TObject);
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
    that lies nearest to the cursor is marked; TForm1.ChartAfterDraw draws
    the cross-hair and the value box. Zoom (left drag), pan (right drag),
    the legend check boxes and the wheel zoom of TForm1 stay as in TeeChart. }
  TChart = class(VCLTee.Chart.TChart)
  private
    FHoverSeries: TChartSeries;
    FHoverIndex: Integer;
    FUserView: Boolean;   { zoomed or panned by the user: no automatic scrolling }
    procedure SetHover(ASeries: TChartSeries; AIndex: Integer);
    procedure CMMouseLeave(var Message: TMessage); message CM_MOUSELEAVE;
  protected
    procedure MouseMove(Shift: TShiftState; X, Y: Integer); override;
  end;

  { What the 3D view shows. }
  TViewMode = (vmRest, vmLive, vmReplay);

  TForm1 = class(TForm)
    pnlHeader: TPanel;
    lblTitle: TLabel;
    lblSubtitle: TLabel;
    btnEquations: TPanel;
    btnRefFigures: TPanel;
    btnExportCSV: TPanel;
    btnExportPNG: TPanel;
    btnClear: TPanel;
    btnExit: TPanel;
    pnlLive: TPanel;
    cardLive: TPanel;
    cardLiveStrip: TPanel;
    pnlGL: TPanel;
    pnlLiveCtrl: TPanel;
    btnLiveStart: TPanel;
    btnLivePassive: TPanel;
    rgLivePlane: TRadioGroup;
    btnLiveStop: TPanel;
    btnPlay: TPanel;
    btnPause: TPanel;
    cbLiveAdapt: TCheckBox;
    cbShowTarget: TCheckBox;
    cbShowPlanes: TCheckBox;
    cbShowLabels: TCheckBox;
    cbTransparentBody: TCheckBox;
    btnLiveApply: TPanel;
    lblLiveTime: TLabel;
    lblLiveInfo: TLabel;
    lblYaw: TLabel;
    tbYaw: TTrackBar;
    lblPitch: TLabel;
    tbPitch: TTrackBar;
    lblZoom: TLabel;
    tbZoom: TTrackBar;
    btnCamReset: TPanel;
    splLive: TSplitter;
    pnlMain: TPanel;
    PageControl1: TPageControl;
    tsPassive: TTabSheet;
    pnlPassiveBg: TPanel;
    sbxPasSide: TScrollBox;
    sbxPasSideInner: TPanel;
    cardSubject: TPanel;
    cardSubjectStrip: TPanel;
    rgTable: TRadioGroup;
    lblBW: TLabel;
    edtBW: TEdit;
    lblBH: TLabel;
    edtBH: TEdit;
    vleParams: TValueListEditor;
    btnApplyModel: TPanel;
    cardArm: TPanel;
    cardArmStrip: TPanel;
    lblMass: TLabel;
    edtMass: TEdit;
    lblLength: TLabel;
    edtLength: TEdit;
    lblIg: TLabel;
    edtIg: TEdit;
    lblIo: TLabel;
    edtIo: TEdit;
    lblGrav: TLabel;
    edtGrav: TEdit;
    lblCOM: TLabel;
    edtCOM: TEdit;
    cardPasParam: TPanel;
    cardPasParamStrip: TPanel;
    lblRelSag: TLabel;
    edtRelSag: TEdit;
    lblRelFro: TLabel;
    edtRelFro: TEdit;
    lblC0: TLabel;
    edtC0: TEdit;
    lblK0: TLabel;
    edtK0: TEdit;
    lblTol: TLabel;
    edtTol: TEdit;
    lblMaxIter: TLabel;
    edtMaxIter: TEdit;
    cardTargets: TPanel;
    cardTargetsStrip: TPanel;
    lblKLitSag: TLabel;
    edtKLitSag: TEdit;
    lblZetaSag: TLabel;
    edtZetaSag: TEdit;
    lblKLitFro: TLabel;
    edtKLitFro: TEdit;
    lblZetaFro: TLabel;
    edtZetaFro: TEdit;
    btnIdentSag: TPanel;
    btnIdentFro: TPanel;
    cardPasUsed: TPanel;
    cardPasUsedStrip: TPanel;
    lblCSag: TLabel;
    edtCSag: TEdit;
    lblKSag: TLabel;
    edtKSag: TEdit;
    lblCFro: TLabel;
    edtCFro: TEdit;
    lblKFro: TLabel;
    edtKFro: TEdit;
    cbExpFro: TCheckBox;
    lblExpK1: TLabel;
    edtExpK1: TEdit;
    lblExpK2: TLabel;
    edtExpK2: TEdit;
    lblExpLim: TLabel;
    edtExpLim: TEdit;
    cbBodyStop: TCheckBox;
    lblRestit: TLabel;
    edtRestit: TEdit;
    lblWn: TLabel;
    edtWn: TEdit;
    lblZeta: TLabel;
    edtZeta: TEdit;
    btnPasSag: TPanel;
    btnPasFro: TPanel;
    btnPasLowDamp: TPanel;
    btnPasLitDef: TPanel;
    btnPasCodman: TPanel;
    btnPasCritDamp: TPanel;
    btnPasExpDemo: TPanel;
    gpPassive: TGridPanel;
    chtPassive: TChart;
    serPasSag: TFastLineSeries;
    serPasFro: TFastLineSeries;
    chtPasTorque: TChart;
    serPasTauSag: TFastLineSeries;
    serPasTauFro: TFastLineSeries;
    pnlIdent: TPanel;
    lblIdentHead: TLabel;
    pnlIdentBody: TPanel;
    lvIdent: TListView;
    tsPID: TTabSheet;
    pnlPIDBg: TPanel;
    sbxPIDSide: TScrollBox;
    sbxPIDSideInner: TPanel;
    cardRun: TPanel;
    cardRunStrip: TPanel;
    btnRunSag: TPanel;
    btnRunFro: TPanel;
    btnRunBoth: TPanel;
    lblRunNote: TLabel;
    cardRef: TPanel;
    cardRefStrip: TPanel;
    rgFroRefMode: TRadioGroup;
    lblAmpSag: TLabel;
    edtAmpSag: TEdit;
    lblAmpFro: TLabel;
    edtAmpFro: TEdit;
    lblPhaseFro: TLabel;
    edtPhaseFro: TEdit;
    lblFreqSag: TLabel;
    edtFreqSag: TEdit;
    lblFreqFro: TLabel;
    edtFreqFro: TEdit;
    lblStartSag: TLabel;
    edtStartSag: TEdit;
    lblStartFro: TLabel;
    edtStartFro: TEdit;
    lblPeakVel: TLabel;
    cardGains: TPanel;
    cardGainsStrip: TPanel;
    lblGainHead: TLabel;
    lblKp: TLabel;
    edtKpSag: TEdit;
    edtKpFro: TEdit;
    lblKi: TLabel;
    edtKiSag: TEdit;
    edtKiFro: TEdit;
    lblKd: TLabel;
    edtKdSag: TEdit;
    edtKdFro: TEdit;
    btnGrid: TPanel;
    btnDefaults: TPanel;
    cardPerf: TPanel;
    cardPerfStrip: TPanel;
    lblPerfHead: TLabel;
    lblPRMSE: TLabel;
    edtPRMSESag: TEdit;
    edtPRMSEFro: TEdit;
    lblPRMSESet: TLabel;
    edtPRMSESetSag: TEdit;
    edtPRMSESetFro: TEdit;
    lblPTs: TLabel;
    edtPTsSag: TEdit;
    edtPTsFro: TEdit;
    lblPTau: TLabel;
    edtPTauSag: TEdit;
    edtPTauFro: TEdit;
    lblPTauRms: TLabel;
    edtPTauRmsSag: TEdit;
    edtPTauRmsFro: TEdit;
    lblCriterion: TLabel;
    gpPID: TGridPanel;
    chtFlex: TChart;
    serFlexTarget: TFastLineSeries;
    serFlexReal: TFastLineSeries;
    chtAbd: TChart;
    serAbdTarget: TFastLineSeries;
    serAbdReal: TFastLineSeries;
    chtTorque: TChart;
    serTauSag: TFastLineSeries;
    serTauFro: TFastLineSeries;
    chtError: TChart;
    serErrSag: TFastLineSeries;
    serErrFro: TFastLineSeries;
    serRmseSag: TFastLineSeries;
    serRmseFro: TFastLineSeries;
    serBandUp: TFastLineSeries;
    serBandLo: TFastLineSeries;
    tsAdapt: TTabSheet;
    pnlAdaptBg: TPanel;
    sbxAdSide: TScrollBox;
    sbxAdSideInner: TPanel;
    cardSweep: TPanel;
    cardSweepStrip: TPanel;
    lblFreqList: TLabel;
    edtFreqList: TEdit;
    btnSweep: TPanel;
    cardAdaptSet: TPanel;
    cardAdaptSetStrip: TPanel;
    rgAdaptMode: TRadioGroup;
    lblAdFreq: TLabel;
    edtAdFreq: TEdit;
    lblAdTime: TLabel;
    edtAdTime: TEdit;
    lblEtaKp: TLabel;
    edtEtaKp: TEdit;
    lblEtaKi: TLabel;
    edtEtaKi: TEdit;
    lblEtaKd: TLabel;
    edtEtaKd: TEdit;
    lblKpMax: TLabel;
    edtKpMax: TEdit;
    lblKiMax: TLabel;
    edtKiMax: TEdit;
    lblKdMax: TLabel;
    edtKdMax: TEdit;
    lblStopRMSE: TLabel;
    edtStopRMSE: TEdit;
    cardAdaptRun: TPanel;
    cardAdaptRunStrip: TPanel;
    btnAdaptSag: TPanel;
    btnAdaptFro: TPanel;
    btnUseAdapted: TPanel;
    cardAdaptRes: TPanel;
    cardAdaptResStrip: TPanel;
    lblAdKp: TLabel;
    edtAdKp: TEdit;
    lblAdKi: TLabel;
    edtAdKi: TEdit;
    lblAdKd: TLabel;
    edtAdKd: TEdit;
    lblAdFirst: TLabel;
    edtAdFirst: TEdit;
    lblAdLast: TLabel;
    edtAdLast: TEdit;
    gpAdapt: TGridPanel;
    chtSweep: TChart;
    serSweepSag: TLineSeries;
    serSweepFro: TLineSeries;
    serSweepLimit: TFastLineSeries;
    chtCycle: TChart;
    serCycleSag: TLineSeries;
    serCycleFro: TLineSeries;
    serCycleLimit: TFastLineSeries;
    chtGains: TChart;
    serGainKpSag: TLineSeries;
    serGainKiSag: TLineSeries;
    serGainKdSag: TLineSeries;
    serGainKpFro: TLineSeries;
    serGainKiFro: TLineSeries;
    serGainKdFro: TLineSeries;
    chtAdaptTrack: TChart;
    serAdTargetSag: TFastLineSeries;
    serAdRealSag: TFastLineSeries;
    serAdTargetFro: TFastLineSeries;
    serAdRealFro: TFastLineSeries;
    tsView: TTabSheet;
    pnlViewBg: TPanel;
    sbxViewSide: TScrollBox;
    sbxViewSideInner: TPanel;
    cardViewHelp: TPanel;
    cardViewHelpStrip: TPanel;
    lblViewHelp: TLabel;
    gpPhase: TGridPanel;
    chtPhase: TChart;
    serPhaseTarget: TLineSeries;
    serPhaseReal: TLineSeries;
    serPhaseNow: TLineSeries;
    chtPhasePlane: TChart;
    serPPSag: TLineSeries;
    serPPFro: TLineSeries;
    cardLog: TPanel;
    cardLogStrip: TPanel;
    redLog: TRichEdit;
    StatusBar1: TStatusBar;
    SaveDialogCSV: TSaveDialog;
    SaveDialogPNG: TSaveDialog;
    tmrAnim: TTimer;
    tmrLive: TTimer;
    procedure FormCreate(Sender: TObject);
    procedure FormDestroy(Sender: TObject);
    procedure FormKeyDown(Sender: TObject; var Key: Word; Shift: TShiftState);
    procedure btnEquationsClick(Sender: TObject);
    procedure btnRefFiguresClick(Sender: TObject);
    procedure btnExportCSVClick(Sender: TObject);
    procedure btnExportPNGClick(Sender: TObject);
    procedure btnClearClick(Sender: TObject);
    procedure btnExitClick(Sender: TObject);
    procedure rgTableClick(Sender: TObject);
    procedure btnApplyModelClick(Sender: TObject);
    procedure btnIdentSagClick(Sender: TObject);
    procedure btnIdentFroClick(Sender: TObject);
    procedure btnPasSagClick(Sender: TObject);
    procedure btnPasFroClick(Sender: TObject);
    procedure cbExpFroClick(Sender: TObject);
    procedure cbBodyStopClick(Sender: TObject);
    procedure btnPasLowDampClick(Sender: TObject);
    procedure btnPasLitDefClick(Sender: TObject);
    procedure btnPasCodmanClick(Sender: TObject);
    procedure btnPasCritDampClick(Sender: TObject);
    procedure btnPasExpDemoClick(Sender: TObject);
    procedure ChartDblClick(Sender: TObject);
    procedure ChartAfterDraw(Sender: TObject);
    procedure InputChanged(Sender: TObject);
    procedure rgFroRefModeClick(Sender: TObject);
    procedure LiveParamExit(Sender: TObject);
    procedure LiveParamKeyDown(Sender: TObject; var Key: Word; Shift: TShiftState);
    procedure btnRunSagClick(Sender: TObject);
    procedure btnRunFroClick(Sender: TObject);
    procedure btnRunBothClick(Sender: TObject);
    procedure btnGridClick(Sender: TObject);
    procedure btnDefaultsClick(Sender: TObject);
    procedure btnSweepClick(Sender: TObject);
    procedure btnAdaptSagClick(Sender: TObject);
    procedure btnAdaptFroClick(Sender: TObject);
    procedure btnUseAdaptedClick(Sender: TObject);
    procedure btnPlayClick(Sender: TObject);
    procedure btnPauseClick(Sender: TObject);
    procedure btnCamResetClick(Sender: TObject);
    procedure CameraChange(Sender: TObject);
    procedure pnlGLMouseDown(Sender: TObject; Button: TMouseButton; Shift: TShiftState;
      X, Y: Integer);
    procedure pnlGLMouseMove(Sender: TObject; Shift: TShiftState; X, Y: Integer);
    procedure pnlGLMouseUp(Sender: TObject; Button: TMouseButton; Shift: TShiftState;
      X, Y: Integer);
    procedure pnlGLResize(Sender: TObject);
    procedure tmrAnimTimer(Sender: TObject);
    procedure PageControl1Change(Sender: TObject);
    procedure btnLiveStartClick(Sender: TObject);
    procedure btnLivePassiveClick(Sender: TObject);
    procedure btnLiveStopClick(Sender: TObject);
    procedure btnLiveApplyClick(Sender: TObject);
    procedure tmrLiveTimer(Sender: TObject);
    procedure ViewOptionClick(Sender: TObject);
  private
    FReady: Boolean;               { FormCreate finished (events of the form loading are ignored) }
    FBusyDepth: Integer;           { > 0 while a computation runs }
    FArm: TArmParams;
    FView: TArmView;
    FRun: array[TPlane] of TTrackResult;
    FHaveRun: array[TPlane] of Boolean;
    FBothRun: Boolean;             { FRun holds a Sag-Front run of equal length }
    FPasMass: array[TPlane] of Double;   { arm mass for which C and k were identified }
    FPasWarned: array[TPlane] of Boolean;
    FAnimIndex: Integer;
    FReplayPlotted: Integer;
    FAdaptGains: TPIDGains;
    FAdaptPlane: TPlane;
    FHaveAdapt: Boolean;
    FDragging: Boolean;
    FDragStart: TPoint;
    FDragYaw, FDragPitch: Integer;
    FUpdatingCamera: Boolean;
    FLastError: string;
    FLastErrorTime: TDateTime;
    FViewMode: TViewMode;
    FGLWarned: Boolean;
    { real-time run }
    FLive: array[TPlane] of TTrackStepper;
    FLiveRunning: Boolean;
    FLiveAdapt: Boolean;
    FLivePassive: Boolean;         { passive release (Problem 2) instead of tracking }
    FLivePlanes: set of TPlane;    { planes of the real-time run (rgLivePlane) }
    FLiveWatch: TStopwatch;
    FLiveSkew: Double;             { s of wall-clock time dropped because the computer fell behind }
    FLiveDt: Double;
    FLiveBand: Double;
    FLiveStride: Integer;          { steps between two chart points }
    FLiveStep: Int64;              { steps done }
    FLiveTicks: Integer;
    FLiveLast: array[TPlane] of TTrackSample;
    FLiveSetSum: array[TPlane] of Double;   { sum of e^2 since |e| last left the band }
    FLiveSetN: array[TPlane] of Int64;
    FLiveStartGains: array[TPlane] of TPIDGains;  { pre-run gains restored after live adaptation }
    FLiveMinThetaDeg: array[TPlane] of Double;    { lowest angle reached during live run (ISS-190) }
    FUpdatingLiveEdits: Boolean;
    FLastLiveWarn: string;
    procedure AppException(Sender: TObject; E: Exception);
    procedure SetStatus(const AText: string);
    procedure Log(const ALevel, AText: string);
    procedure Warn(const AText: string);
    procedure Fail(const AText: string);
    procedure BeginWork(const AWhat: string);
    procedure EndWork;
    function ReadNumber(AEdit: TEdit; const AName: string; AMin, AMax: Double;
      out AValue: Double): Boolean;
    function ReadNumberSilent(AEdit: TEdit; const AName: string; AMin, AMax: Double;
      out AValue: Double; out AErr: string): Boolean;
    function ReadKey(const AKey: string; AMin, AMax: Double; out AValue: Double): Boolean;
    function ReadModel: Boolean;
    function ReadSettings(out ASettings: TSimSettings): Boolean;
    function ReadPassive(APlane: TPlane; out APas: TPassiveParams;
      AForActive: Boolean = False): Boolean;
    function CheckRelease(APlane: TPlane; AReleaseDeg: Double): Boolean;
    function ReadRelease(APlane: TPlane; out AReleaseDeg: Double): Boolean;
    function ReadStartAngle(APlane: TPlane; out AStartDeg: Double): Boolean;
    procedure WarnLargeAngle(APlane: TPlane; AAngleDeg: Double; const AContext: string;
      AForIdent: Boolean);
    function ReadReference(APlane: TPlane; out ARef: TReference): Boolean;
    function IsCenteredFrontal: Boolean;
    function CurrentFrontalStopDeg: Double;
    procedure SyncFrontalStartAngle;
    procedure ApplyCenteredPhaseAxes(AChart: TChart);
    procedure ApplyLivePhaseAxes(const ASagRef, AFroRef: TReference);
    procedure SetPhaseNow(AAbdDeg, AFlexDeg: Double);
    procedure UpdateExpFroControls;
    procedure UpdateBodyStopControls;
    function ReadGains(APlane: TPlane; out AGains: TPIDGains): Boolean;
    function CheckRun(APlane: TPlane; const ASettings: TSimSettings; const APas: TPassiveParams;
      const ARef: TReference): Boolean;
    procedure SetGainEditsLocked(ALocked: Boolean);
    procedure ApplyLiveParams(ASender: TObject; AReportNoChange: Boolean = False);
    procedure ShowArm;
    procedure ShowGains(APlane: TPlane; const AGains: TPIDGains);
    procedure UpdatePeakSpeed;
    procedure ClearChart(AChart: TChart);
    procedure ZoomAxis(AAxis: TChartAxis; const AFactor, ACenter: Double);
    procedure ZoomChart(AChart: TChart; const AFactor: Double; const APoint: TPoint; AXOnly: Boolean);
    procedure ResetChart(AChart: TChart);
    procedure RunPassive(APlane: TPlane);
    procedure RunIdentify(APlane: TPlane);
    function RunTracking(APlane: TPlane): Boolean;
    procedure ShowTracking(APlane: TPlane);
    procedure ShowCriterion;
    procedure ShowPhase;
    procedure RunAdapt(APlane: TPlane);
    procedure GLPaint(Sender: TObject);
    procedure RenderView;
    function ActiveCharts: TArray<TChart>;
    procedure UpdateButtons;
    function FigureForActiveTab: Integer;
    procedure OpenReferenceFigures;
    procedure ChartUserView(Sender: TObject);
    function ReadAdapt(out AAdapt: TAdaptSettings): Boolean;
    procedure ClearLiveCharts;
    procedure StartLive(APassive: Boolean);
    function LivePlaneText: string;
    procedure StopLive(const AReason: string);
    procedure AddLivePoint(const ASag, AFro: TTrackSample);
    procedure AddLiveCycle(APlane: TPlane; const ACycle: TCycleRecord);
    procedure TrimLiveCharts(ATime: Double);
    procedure ShowLivePerformance;
  public
    procedure MouseWheelHandler(var Message: TMessage); override;
  end;

var
  Form1: TForm1;

implementation

{$R *.dfm}

uses
  Unit2, FigureViewer;

const
  C_KEY_DT = 'Time step dt (s)';
  C_KEY_TEND = 'Simulation time (s)';
  C_KEY_BAND = 'Settling band (deg)';
  C_KEY_TAULIM = 'Torque limit (N m, 0 is off)';
  C_MAX_STEPS = 2000000;
  C_MAX_DT = 0.01;
  C_LARGE_TORQUE = 100.0;     { N m, above this a warning is logged }
  C_TAG_CARD = 10;
  C_TAG_HEADER = 11;
  C_TAG_CARD_LAST = 16;
  C_TAG_GL = 20;
  C_TAG_STRIP = 30;
  C_MIN_STEPS_PER_CYCLE = 50;
  C_ZOOM_IN = 0.8;
  C_ZOOM_OUT = 1.25;
  C_ERROR_PAUSE = 2.0 / 86400.0;
  C_ERROR_LOG = 'ShoulderModel_error.log';
  C_PLANE_SHORT: array[TPlane] of string = ('sagittal', 'frontal');
  C_TABLE_DEFAULT = 2;        { Dempster }
  C_LIVE_WINDOW = 10.0;       { s shown on the time axes during the real-time run }
  C_LIVE_POINT_DT = 0.01;     { s between two chart points of the real-time run }
  C_LIVE_MAX_LAG = 0.25;      { s the real-time run may fall behind before time is dropped }
  C_LIVE_MAX_CYCLES = 300;    { cycles kept on the cycle charts }
  C_COLOR_EDIT = 15269119;    { editable green-tinted TEdit background }
  C_COLOR_READONLY = 15855596;{ read-only TEdit background }
  C_CODMAN_K = 2.0;           { N m/rad, low mid-range stiffness for Codman pendulum preset (ISS-170) }

function Fmt(AValue: Double; const AFormat: string = '0.0000'): string;
begin
  Result := FormatFloat(AFormat, AValue, TFormatSettings.Invariant);
end;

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

{ Top and bottom colour of the vertical gradient of button Tag ATag. }
procedure ButtonColors(ATag: Integer; out ATop, ABottom: TColor);
begin
  case ATag of
    2: begin ATop := RGB(38, 166, 154); ABottom := RGB(0, 105, 92); end;      { teal }
    3: begin ATop := RGB(239, 83, 80); ABottom := RGB(183, 28, 28); end;      { red, EXIT }
    4: begin ATop := RGB(120, 144, 156); ABottom := RGB(55, 71, 79); end;     { slate }
    5: begin ATop := RGB(186, 104, 200); ABottom := RGB(106, 27, 154); end;   { purple }
    6: begin ATop := RGB(255, 183, 77); ABottom := RGB(230, 81, 0); end;      { orange }
    7: begin ATop := RGB(102, 187, 106); ABottom := RGB(27, 94, 32); end;     { green, CLEAR }
    8: begin ATop := RGB(121, 134, 203); ABottom := RGB(40, 53, 147); end;    { indigo }
    9: begin ATop := RGB(77, 208, 225); ABottom := RGB(0, 131, 143); end;     { cyan }
  else
    ATop := RGB(100, 181, 246);                                                { blue }
    ABottom := RGB(13, 71, 161);
  end;
end;

{ Left and right colour of the title strip of a card with role ARole (10 to 16). }
procedure StripColors(ARole: Integer; out ALeft, ARight: TColor);
begin
  case ARole of
    12: begin ALeft := RGB(27, 94, 32); ARight := RGB(129, 199, 132); end;     { inputs }
    13: begin ALeft := RGB(183, 28, 28); ARight := RGB(255, 152, 0); end;      { messages }
    14: begin ALeft := RGB(0, 77, 64); ARight := RGB(77, 182, 172); end;       { results }
    15: begin ALeft := RGB(38, 50, 56); ARight := RGB(144, 164, 174); end;     { help }
    16: begin ALeft := RGB(49, 27, 146); ARight := RGB(149, 117, 205); end;    { performance }
  else
    ALeft := RGB(13, 71, 161);                                                  { actions }
    ARight := RGB(100, 181, 246);
  end;
end;

{ TPanel interposer }

function TPanel.IsButton: Boolean;
begin
  Result := (Tag >= 1) and (Tag <= 9);
end;

function TPanel.IsCard: Boolean;
begin
  Result := (Tag = C_TAG_CARD) or ((Tag > C_TAG_HEADER) and (Tag <= C_TAG_CARD_LAST));
end;

function TPanel.IsStrip: Boolean;
begin
  Result := (Tag >= C_TAG_STRIP) and (Tag <= C_TAG_STRIP + 6);
end;

procedure TPanel.StartFade;
begin
  if FFade = nil then
  begin
    FFade := TTimer.Create(Self);
    FFade.Interval := 15;
    FFade.OnTimer := FadeTick;
  end;
  FFade.Enabled := True;
end;

{ One step of the hover fade: about 0.1 s from normal to full brightness. }
procedure TPanel.FadeTick(Sender: TObject);
var
  LTarget: Double;
begin
  if FHover and Enabled then
    LTarget := 1.0
  else
    LTarget := 0.0;
  if FGlow < LTarget then
    FGlow := Min(LTarget, FGlow + 0.18)
  else
    FGlow := Max(LTarget, FGlow - 0.18);
  if SameValue(FGlow, LTarget) then
    FFade.Enabled := False;
  Invalidate;
end;

procedure TPanel.CMMouseEnter(var Message: TMessage);
begin
  inherited;
  if IsButton then
  begin
    FHover := True;
    StartFade;
  end;
end;

procedure TPanel.CMMouseLeave(var Message: TMessage);
begin
  inherited;
  if IsButton then
  begin
    FHover := False;
    FDown := False;
    StartFade;
  end;
end;

procedure TPanel.CMEnabledChanged(var Message: TMessage);
begin
  inherited;
  if IsButton then
  begin
    if not Enabled then
    begin
      FDown := False;
      FGlow := 0.0;
    end;
    Invalidate;
  end;
end;

{ The OpenGL host must not be cleared by Windows before OpenGL draws. }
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
    Update;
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
  LRect, LHalf: TRect;
  LTop, LBottom, LMid: TColor;
  LGlow: Double;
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
    { three colour stops: navy, indigo, teal }
    LHalf := Rect(0, 0, Width div 2, Height);
    GradientFillCanvas(Canvas, RGB(13, 40, 120), RGB(48, 63, 159), LHalf, gdHorizontal);
    LHalf := Rect(Width div 2, 0, Width, Height);
    GradientFillCanvas(Canvas, RGB(48, 63, 159), RGB(0, 131, 143), LHalf, gdHorizontal);
    Canvas.Pen.Color := RGB(255, 193, 7);
    Canvas.MoveTo(0, Height - 2);
    Canvas.LineTo(Width, Height - 2);
    Canvas.Pen.Color := RGB(255, 143, 0);
    Canvas.MoveTo(0, Height - 1);
    Canvas.LineTo(Width, Height - 1);
    Exit;
  end;
  if IsStrip then
  begin
    StripColors(Tag - C_TAG_STRIP + 10, LTop, LBottom);
    GradientFillCanvas(Canvas, LTop, LBottom, LRect, gdHorizontal);
    { gloss: a light upper line and a dark base line }
    Canvas.Pen.Color := MixColor(LTop, clWhite, 0.35);
    Canvas.MoveTo(0, 0);
    Canvas.LineTo(Width, 0);
    Canvas.Pen.Color := MixColor(LTop, clBlack, 0.35);
    Canvas.MoveTo(0, Height - 1);
    Canvas.LineTo(Width, Height - 1);
    Canvas.Brush.Style := bsClear;
    Canvas.Font.Assign(Font);
    Canvas.TextOut(10, (Height - Canvas.TextHeight('Ag')) div 2, Trim(Caption));
    Exit;
  end;
  if IsCard then
  begin
    StripColors(Tag, LTop, LBottom);
    Canvas.Brush.Color := Color;
    Canvas.FillRect(LRect);
    Canvas.Brush.Style := bsClear;
    Canvas.Pen.Color := MixColor(LTop, clWhite, 0.6);
    Canvas.Rectangle(LRect);
    Exit;
  end;
  if not IsButton then
  begin
    inherited Paint;
    Exit;
  end;
  ButtonColors(Tag, LTop, LBottom);
  LGlow := EnsureRange(FGlow, 0.0, 1.0);
  if not Enabled then
  begin
    LTop := RGB(207, 216, 220);
    LBottom := RGB(144, 164, 174);
  end
  else if FDown then
  begin
    { pressed: darker and the gradient turned upside down }
    LMid := LTop;
    LTop := MixColor(LBottom, clBlack, 0.30);
    LBottom := MixColor(LMid, clBlack, 0.05);
  end
  else
  begin
    { hover: the colours fade towards white, like a lit key }
    LTop := MixColor(LTop, clWhite, 0.32 * LGlow);
    LBottom := MixColor(LBottom, clWhite, 0.22 * LGlow);
  end;
  GradientFillCanvas(Canvas, LTop, LBottom, LRect, gdVertical);
  Canvas.Brush.Style := bsClear;
  if FDown then
  begin
    { inner shadow on the upper and left edge }
    Canvas.Pen.Color := MixColor(LTop, clBlack, 0.45);
    Canvas.MoveTo(0, Height - 1);
    Canvas.LineTo(0, 0);
    Canvas.LineTo(Width, 0);
    Canvas.Pen.Color := MixColor(LTop, clBlack, 0.25);
    Canvas.MoveTo(1, Height - 1);
    Canvas.LineTo(1, 1);
    Canvas.LineTo(Width, 1);
  end
  else
  begin
    { raised: light upper edge, darker lower edge }
    Canvas.Pen.Color := MixColor(LTop, clWhite, 0.45 + 0.25 * LGlow);
    Canvas.MoveTo(1, 1);
    Canvas.LineTo(Width - 1, 1);
    Canvas.Pen.Color := MixColor(LBottom, clBlack, 0.40);
    Canvas.MoveTo(0, Height - 1);
    Canvas.LineTo(Width, Height - 1);
    Canvas.Pen.Color := MixColor(LBottom, clBlack, 0.20);
    Canvas.MoveTo(Width - 1, 0);
    Canvas.LineTo(Width - 1, Height);
  end;
  if (LGlow > 0.05) and not FDown and Enabled then
  begin
    Canvas.Pen.Color := MixColor(LTop, clWhite, 0.4 + 0.5 * LGlow);
    Canvas.Rectangle(Rect(2, 2, Width - 2, Height - 2));
  end;
  Canvas.Font.Assign(Font);
  if not Enabled then
    Canvas.Font.Color := RGB(96, 125, 139);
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

{ Nearest point of the active series to the cursor (screen distance). The
  series with ascending x are searched by bisection, the others (phase
  plots) by a scan with a stride. Points farther than 40 pixels are not
  marked. }
procedure TChart.MouseMove(Shift: TShiftState; X, Y: Integer);
const
  CMaxDist = 40;
var
  LI, LS, LLo, LHi, LMid, LStep, LBestIdx: Integer;
  LSer, LBestSer: TChartSeries;
  LXv, LD, LBest: Double;

  procedure Probe(ASer: TChartSeries; AIdx: Integer);
  var
    LDist: Double;
  begin
    if (AIdx < 0) or (AIdx >= ASer.Count) then
      Exit;
    LDist := Sqr(ASer.CalcXPos(AIdx) - X) + Sqr(ASer.CalcYPos(AIdx) - Y);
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
  LBest := Sqr(CMaxDist);
  LBestSer := nil;
  LBestIdx := -1;
  for LS := 0 to SeriesCount - 1 do
  begin
    LSer := Series[LS];
    if (not LSer.Active) or (LSer.Count = 0) then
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
    begin
      LStep := Max(1, LSer.Count div 2000);
      LI := 0;
      while LI < LSer.Count do
      begin
        Probe(LSer, LI);
        Inc(LI, LStep);
      end;
    end;
  end;
  LD := LBest;
  if (LBestSer <> nil) and (LD < Sqr(CMaxDist)) then
    SetHover(LBestSer, LBestIdx)
  else
    SetHover(nil, -1);
end;

{ TForm1: general }

procedure TForm1.FormCreate(Sender: TObject);
var
  LDefaultArm: TArmParams;
  LI: Integer;
begin
  FormatSettings.DecimalSeparator := '.';
  Application.OnException := AppException;
  if rgTable.ItemIndex < 0 then
    rgTable.ItemIndex := C_TABLE_DEFAULT;
  if rgAdaptMode.ItemIndex < 0 then
    rgAdaptMode.ItemIndex := 0;
  FView := TArmView.Create;
  pnlGL.OnGLPaint := GLPaint;
  FViewMode := vmRest;
  for LI := 0 to ComponentCount - 1 do
    if Components[LI] is TChart then
    begin
      TChart(Components[LI]).OnZoom := ChartUserView;
      TChart(Components[LI]).OnScroll := ChartUserView;
    end;
  FAdaptPlane := plSagittal;
  { the C and k typed in the form were identified for the default arm }
  LDefaultArm := BuildArm(74.0, 171.0, ivDempster);
  FPasMass[plSagittal] := LDefaultArm.Mass;
  FPasMass[plFrontal] := LDefaultArm.Mass;
  if ReadModel then
    ShowArm;
  serPhaseNow.LinePen.Visible := False;
  serPhaseNow.Pointer.HorizSize := 6;
  serPhaseNow.Pointer.VertSize := 6;
  UpdateExpFroControls;
  UpdateBodyStopControls;
  UpdatePeakSpeed;
  Log('INFO', 'Ready. Left: 3D arm; Start active or Start passive runs the sagittal plane, the frontal plane or ' +
    'both in real time until Stop. Tab 1: arm ' +
    'model and passive test (Problems 1, 2). Tab 2: PID tracking (Problem 3). Tab 3: other speeds ' +
    'and adaptation (Problem 4). Tab 4: phase plots.');
  Log('INFO', 'Defaults: Dempster table, C and k from the passive identification, gains from the ' +
    'grid search. Every value in a green card can be edited.');
  Log('INFO', 'Charts: hover = nearest value, wheel = zoom at the cursor, Shift + wheel = time ' +
    'axis only, left drag to the lower right = zoom box, right drag = pan, double click = full ' +
    'view, legend check boxes = show or hide a line.');
  UpdateButtons;
  FReady := True;
end;

procedure TForm1.FormDestroy(Sender: TObject);
var
  LPlane: TPlane;
begin
  tmrAnim.Enabled := False;
  tmrLive.Enabled := False;
  FLiveRunning := False;
  for LPlane := Low(TPlane) to High(TPlane) do
    FreeAndNil(FLive[LPlane]);
  pnlGL.OnGLPaint := nil;
  FreeAndNil(FView);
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
    OpenReferenceFigures;
    Key := 0;
  end;
end;

{ Unexpected errors end up here instead of closing the program. Each one
  is appended to ShoulderModel_error.log next to the exe; the same error is
  shown at most once every 2 s. }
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
    { writing the log must never raise a second error from this handler }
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

{ A wheel over a chart zooms at the cursor, so TeeChart's own wheel
  scrolling (EInvalidCast in A1, ISS-019) never runs. }
procedure TForm1.MouseWheelHandler(var Message: TMessage);
var
  LWin: TWinControl;
  LDelta: SmallInt;
begin
  LWin := FindVCLWindow(Mouse.CursorPos);
  if LWin is TChart then
  begin
    LDelta := SmallInt(HiWord(Message.WParam));
    if LDelta > 0 then
      ZoomChart(TChart(LWin), C_ZOOM_IN, LWin.ScreenToClient(Mouse.CursorPos),
        (LoWord(Message.WParam) and MK_SHIFT) <> 0)
    else if LDelta < 0 then
      ZoomChart(TChart(LWin), C_ZOOM_OUT, LWin.ScreenToClient(Mouse.CursorPos),
        (LoWord(Message.WParam) and MK_SHIFT) <> 0);
    Message.Result := 1;
  end
  else if LWin = pnlGL then
  begin
    LDelta := SmallInt(HiWord(Message.WParam));
    if LDelta > 0 then
      tbZoom.Position := tbZoom.Position - 10
    else if LDelta < 0 then
      tbZoom.Position := tbZoom.Position + 10;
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
  AChart.FUserView := True;
  ZoomAxis(AChart.BottomAxis, AFactor, LCx);
  if not AXOnly then
    ZoomAxis(AChart.LeftAxis, AFactor, LCy);
end;

procedure TForm1.ResetChart(AChart: TChart);
begin
  AChart.FUserView := False;
  AChart.BottomAxis.Automatic := True;
  AChart.LeftAxis.Automatic := True;
  AChart.RightAxis.Automatic := True;
  AChart.Invalidate;
end;

procedure TForm1.ChartDblClick(Sender: TObject);
begin
  if Sender is TChart then
  begin
    ResetChart(TChart(Sender));
    if ((Sender = chtPhase) or (Sender = chtPhasePlane)) and IsCenteredFrontal then
      ApplyCenteredPhaseAxes(TChart(Sender));
  end;
end;

{ Cross-hair and value box of the point marked by the TChart interposer,
  plus zero reference axes on the transversal and phase-plane charts (ISS-178). }
procedure TForm1.ChartAfterDraw(Sender: TObject);
var
  LChart: TChart;
  LSer: TChartSeries;
  LIdx, LX, LY, LX0, LY0, LW, LH, LBx, LBy, LLine: Integer;
  LT1, LT2: string;
  LR: TRect;
begin
  if not (Sender is TChart) then
    Exit;
  LChart := TChart(Sender);
  LR := LChart.ChartRect;
  if (LChart = chtPhase) or (LChart = chtPhasePlane) then
  begin
    with LChart.Canvas do
    begin
      Pen.Width := 1;
      Pen.Style := psSolid;
      Pen.Color := RGB(176, 190, 197);
      if (LChart.BottomAxis.Minimum < 0.0) and (LChart.BottomAxis.Maximum > 0.0) then
      begin
        LX0 := LChart.BottomAxis.CalcPosValue(0.0);
        if (LX0 > LR.Left) and (LX0 < LR.Right) then
        begin
          MoveTo(LX0, LR.Top);
          LineTo(LX0, LR.Bottom);
        end;
      end;
      if (LChart.LeftAxis.Minimum < 0.0) and (LChart.LeftAxis.Maximum > 0.0) then
      begin
        LY0 := LChart.LeftAxis.CalcPosValue(0.0);
        if (LY0 > LR.Top) and (LY0 < LR.Bottom) then
        begin
          MoveTo(LR.Left, LY0);
          LineTo(LR.Right, LY0);
        end;
      end;
    end;
  end;
  LSer := LChart.FHoverSeries;
  LIdx := LChart.FHoverIndex;
  if (LSer = nil) or (LIdx < 0) or (LIdx >= LSer.Count) or not LSer.Active then
    Exit;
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
    LT2 := LSer.GetHorizAxis.Title.Caption + ' = ' + Fmt(LSer.XValue[LIdx], '0.####') + ',  ' +
      LSer.GetVertAxis.Title.Caption + ' = ' + Fmt(LSer.YValue[LIdx], '0.####');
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

{ Any edit of an input: the shown results no longer belong to the inputs. }
procedure TForm1.InputChanged(Sender: TObject);
begin
  if (not FReady) or FUpdatingLiveEdits then
    Exit;
  UpdatePeakSpeed;
  if FLiveRunning then
  begin
    SetStatus('Press Enter, leave the box, or click Apply live to update the running simulation.');
    Exit;
  end;
  if FHaveRun[plSagittal] or FHaveRun[plFrontal] then
  begin
    lblCriterion.Caption := 'Inputs changed after the last run: press a Run button again.';
    lblCriterion.Font.Color := RGB(230, 81, 0);
  end;
end;

function TForm1.IsCenteredFrontal: Boolean;
begin
  Result := rgFroRefMode.ItemIndex <> 1;
end;

function TForm1.CurrentFrontalStopDeg: Double;
begin
  if IsCenteredFrontal then
    Result := C_FRO_STOP_WIDE
  else
    Result := 0.0;
end;

{ Keep active tracking start angle at (0, 0) by default (ISS-192).
  Manual edits to edtStartFro remain possible for non-zero start experiments. }
procedure TForm1.SyncFrontalStartAngle;
begin
  FUpdatingLiveEdits := True;
  try
    edtStartFro.Text := '0';
  finally
    FUpdatingLiveEdits := False;
  end;
end;

procedure TForm1.SetPhaseNow(AAbdDeg, AFlexDeg: Double);
begin
  serPhaseNow.Clear;
  serPhaseNow.AddXY(AAbdDeg, AFlexDeg);
end;

procedure TForm1.ApplyLivePhaseAxes(const ASagRef, AFroRef: TReference);
var
  LFroMin, LFroMax, LSagMin, LSagMax, LMaxX, LMaxY, LPad: Double;
begin
  if chtPhase.FUserView then
    Exit;
  ReferenceRangeDeg(AFroRef, LFroMin, LFroMax);
  ReferenceRangeDeg(ASagRef, LSagMin, LSagMax);
  if IsCenteredFrontal then
  begin
    LMaxX := Max(1.0, Max(Abs(LFroMin), Abs(LFroMax)) * 1.15);
    LMaxY := Max(1.0, Max(Abs(LSagMin), Abs(LSagMax)) * 1.15);
    chtPhase.BottomAxis.Automatic := False;
    chtPhase.LeftAxis.Automatic := False;
    chtPhase.BottomAxis.SetMinMax(-LMaxX, LMaxX);
    chtPhase.LeftAxis.SetMinMax(-LMaxY, LMaxY);
  end
  else
  begin
    LPad := Max(1.0, (LFroMax - LFroMin) * 0.12);
    LMaxY := Max(1.0, Max(Abs(LSagMin), Abs(LSagMax)) * 1.15);
    chtPhase.BottomAxis.Automatic := False;
    chtPhase.LeftAxis.Automatic := False;
    chtPhase.BottomAxis.SetMinMax(Min(0.0, LFroMin) - LPad, LFroMax + LPad);
    chtPhase.LeftAxis.SetMinMax(-LMaxY, LMaxY);
  end;
end;

{ Set symmetric [-M, +M] axis bounds around (0, 0) on a phase chart so the
  origin sits dead-centre (ISS-178). }
procedure TForm1.ApplyCenteredPhaseAxes(AChart: TChart);
var
  LI, LJ: Integer;
  LSer: TChartSeries;
  LMaxX, LMaxY: Double;
  LHasPts: Boolean;
begin
  if AChart.FUserView then
    Exit;
  LMaxX := 0.0;
  LMaxY := 0.0;
  LHasPts := False;
  for LI := 0 to AChart.SeriesCount - 1 do
  begin
    LSer := AChart.Series[LI];
    if not LSer.Active then
      Continue;
    for LJ := 0 to LSer.Count - 1 do
    begin
      LMaxX := Max(LMaxX, Abs(LSer.XValue[LJ]));
      LMaxY := Max(LMaxY, Abs(LSer.YValue[LJ]));
      LHasPts := True;
    end;
  end;
  if not LHasPts then
  begin
    ResetChart(AChart);
    Exit;
  end;
  LMaxX := Max(1.0, LMaxX * 1.12);
  LMaxY := Max(1.0, LMaxY * 1.12);
  AChart.BottomAxis.Automatic := False;
  AChart.LeftAxis.Automatic := False;
  AChart.BottomAxis.SetMinMax(-LMaxX, LMaxX);
  AChart.LeftAxis.SetMinMax(-LMaxY, LMaxY);
end;

procedure TForm1.rgFroRefModeClick(Sender: TObject);
begin
  if (not FReady) or FUpdatingLiveEdits then
    Exit;
  FUpdatingLiveEdits := True;
  try
    if IsCenteredFrontal then
    begin
      edtPhaseFro.Enabled := True;
      edtPhaseFro.ReadOnly := False;
      edtPhaseFro.Color := C_COLOR_EDIT;
      edtAmpFro.Text := Fmt(C_FRO_AMP_WIDE, '0.#');
      edtPhaseFro.Text := Fmt(C_FRO_PHASE_CENTERED, '0.#');
      edtAmpFro.Hint := 'r = A sin(2 pi f_fro t + phi), symmetric [-A, +A]; 0 < A <= 10.5 deg ' +
        '(trunk contact at -10.5 deg), live editable';
      edtStartFro.Hint := 'Initial frontal angle for active tracking (default 0 deg so active starts at (0, 0)), ' +
        'ROM: -10.5 to 180 deg';
    end
    else
    begin
      edtPhaseFro.Enabled := False;
      edtPhaseFro.ReadOnly := True;
      edtPhaseFro.Color := C_COLOR_READONLY;
      edtAmpFro.Text := '10';
      edtPhaseFro.Text := '0';
      edtAmpFro.Hint := 'r = A (1 - cos(2 pi f_fro t)), runs from 0 to 2A; 0 < A <= 90 deg ' +
        '(AAOS abduction 180 deg), live editable';
      edtStartFro.Hint := 'Initial frontal angle for active tracking (default 0 deg), ' +
        'AAOS ROM: 0 to 180 deg';
    end;
  finally
    FUpdatingLiveEdits := False;
  end;
  SyncFrontalStartAngle;
  UpdatePeakSpeed;
  if FLiveRunning then
    ApplyLiveParams(rgFroRefMode, True)
  else if IsCenteredFrontal then
    Log('INFO', 'Frontal mode: centered symmetric (-A..+A, default A = 10 deg, phase = 90 deg, ' +
      '3D clearance to -10.5 deg, active start (0, 0)).')
  else
    Log('INFO', 'Frontal mode: shifted 1-cos (0..2A, default A = 10 deg, body stop at 0 deg, ISS-116).');
end;

procedure TForm1.LiveParamExit(Sender: TObject);
begin
  if FReady and FLiveRunning and (not FUpdatingLiveEdits) then
    ApplyLiveParams(Sender, False);
end;

procedure TForm1.LiveParamKeyDown(Sender: TObject; var Key: Word; Shift: TShiftState);
begin
  if (Key = VK_RETURN) and FReady and FLiveRunning and (not FUpdatingLiveEdits) then
  begin
    ApplyLiveParams(Sender, True);
    Key := 0;
  end;
end;

procedure TForm1.btnLiveApplyClick(Sender: TObject);
begin
  if FLiveRunning then
    ApplyLiveParams(nil, True);
end;

{ Every computation runs between BeginWork and EndWork. The action buttons
  (all but EXIT and CLEAR) are disabled meanwhile; EndWork lets Windows
  deliver the clicks made during the work while the buttons are still
  disabled, so these clicks are dropped instead of starting a second run. }
procedure TForm1.BeginWork(const AWhat: string);
begin
  Inc(FBusyDepth);
  if FBusyDepth > 1 then
    Exit;
  tmrAnim.Enabled := False;
  SetStatus('Working: ' + AWhat + ' ...');
  Screen.Cursor := crHourGlass;
  UpdateButtons;
  Update;
end;

procedure TForm1.EndWork;
begin
  if FBusyDepth <= 0 then
    Exit;
  Dec(FBusyDepth);
  if FBusyDepth > 0 then
    Exit;
  try
    Application.ProcessMessages;
  finally
    UpdateButtons;
    Screen.Cursor := crDefault;
  end;
end;

{ Checks of combinations of inputs before a tracking run. Returns False
  only for combinations that cannot give a meaningful result. }
function TForm1.CheckRun(APlane: TPlane; const ASettings: TSimSettings; const APas: TPassiveParams;
  const ARef: TReference): Boolean;
var
  LStepsPerCycle, LNeed, LMin, LMax, LMaxRad, LCritRad: Double;
begin
  Result := False;
  LStepsPerCycle := 1.0 / (ARef.FrequencyHz * ASettings.Dt);
  if LStepsPerCycle < C_MIN_STEPS_PER_CYCLE then
  begin
    Fail(C_PLANE_NAMES[APlane] + ': dt = ' + Fmt(ASettings.Dt, '0.####') + ' s gives only ' +
      Fmt(LStepsPerCycle, '0') + ' steps per reference cycle at f = ' + Fmt(ARef.FrequencyHz, '0.###') +
      ' Hz. Use at least ' + IntToStr(C_MIN_STEPS_PER_CYCLE) + ' steps (smaller dt or lower f).');
    Exit;
  end;
  if ASettings.TEnd * ARef.FrequencyHz < 1.0 then
    Log('WARNING', C_PLANE_NAMES[APlane] + ': the run is shorter than one reference cycle, so the ' +
      'RMSE describes only part of the movement.');
  if ASettings.SettleBandDeg >= Abs(ARef.AmplitudeDeg) then
    Log('WARNING', 'The settling band is not smaller than the amplitude; the settling time then ' +
      'says little.');
  if ASettings.TauLimit > 0 then
  begin
    { Exact peak static holding torque |m g l/2 sin(theta) + k theta| over
      the target range [LMin, LMax], without clamping k theta at 90 deg (ISS-172). }
    ReferenceRangeDeg(ARef, LMin, LMax);
    LMaxRad := DegToRad(Max(Abs(LMin), Abs(LMax)));
    LNeed := Abs(FArm.GravMoment * Sin(LMaxRad) + APas.K * LMaxRad);
    if (FArm.GravMoment > 0) and (APas.K < FArm.GravMoment) then
    begin
      LCritRad := ArcCos(-APas.K / FArm.GravMoment);
      if LCritRad < LMaxRad then
        LNeed := Max(LNeed, Abs(FArm.GravMoment * Sin(LCritRad) + APas.K * LCritRad));
    end;
    if ASettings.TauLimit < LNeed then
      Warn(C_PLANE_NAMES[APlane] + ': the torque limit ' + Fmt(ASettings.TauLimit, '0.#') +
        ' N m is below the ' + Fmt(LNeed, '0.#') + ' N m needed to hold the largest target angle. ' +
        'The arm cannot reach the target; the run continues to show this.');
  end;
  Result := True;
end;

procedure TForm1.ClearChart(AChart: TChart);
var
  LI: Integer;
begin
  AChart.SetHover(nil, -1);
  for LI := 0 to AChart.SeriesCount - 1 do
    AChart.Series[LI].Clear;
  ResetChart(AChart);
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
  { EM_SCROLLCARET does not scroll a box without focus (A5 ISS-109) }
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

{ Input reading. '.' and ',' are both accepted as decimal separator; a
  value outside [AMin, AMax] is refused with a message. }

function TForm1.ReadNumberSilent(AEdit: TEdit; const AName: string; AMin, AMax: Double;
  out AValue: Double; out AErr: string): Boolean;
var
  LText: string;
begin
  AErr := '';
  LText := Trim(StringReplace(AEdit.Text, ',', '.', [rfReplaceAll]));
  Result := TryStrToFloat(LText, AValue, TFormatSettings.Invariant) and not IsNan(AValue) and
    not IsInfinite(AValue);
  if not Result then
    AErr := AName + ': "' + AEdit.Text + '" is not a number.'
  else if (AValue < AMin) or (AValue > AMax) then
  begin
    Result := False;
    AErr := AName + ' must lie between ' + Fmt(AMin, '0.####') + ' and ' + Fmt(AMax, '0.####') +
      ' (value ' + Fmt(AValue, '0.####') + ').';
  end;
end;

function TForm1.ReadNumber(AEdit: TEdit; const AName: string; AMin, AMax: Double;
  out AValue: Double): Boolean;
var
  LErr: string;
begin
  Result := ReadNumberSilent(AEdit, AName, AMin, AMax, AValue, LErr);
  if not Result then
  begin
    Fail(LErr);
    if AEdit.CanFocus then
      AEdit.SetFocus;
  end;
end;

function TForm1.ReadKey(const AKey: string; AMin, AMax: Double; out AValue: Double): Boolean;
var
  LText: string;
begin
  LText := Trim(StringReplace(vleParams.Values[AKey], ',', '.', [rfReplaceAll]));
  Result := TryStrToFloat(LText, AValue, TFormatSettings.Invariant) and not IsNan(AValue) and
    not IsInfinite(AValue);
  if not Result then
    Fail('"' + LText + '" is not a number (' + AKey + ').')
  else if (AValue < AMin) or (AValue > AMax) then
  begin
    Result := False;
    Fail(AKey + ' must lie between ' + Fmt(AMin, '0.####') + ' and ' + Fmt(AMax, '0.####') + '.');
  end;
end;

{ Problem 1: arm from BW, BH and the selected table. }
function TForm1.ReadModel: Boolean;
var
  LBW, LBH: Double;
  LInv: TInvestigator;
begin
  Result := False;
  if not (ReadNumber(edtBW, 'Body weight BW (kg)', 20, 300, LBW) and
    ReadNumber(edtBH, 'Body height BH (cm)', 100, 250, LBH)) then
    Exit;
  if (LBW < 35) or (LBW > 150) then
    Log('WARNING', 'BW = ' + Fmt(LBW, '0.#') + ' kg lies outside the usual adult range; the ' +
      'segment tables were measured on adults.');
  if (LBH < 140) or (LBH > 210) then
    Log('WARNING', 'BH = ' + Fmt(LBH, '0.#') + ' cm lies outside the usual adult range.');
  if rgTable.ItemIndex < 0 then
    rgTable.ItemIndex := C_TABLE_DEFAULT;
  LInv := TInvestigator(rgTable.ItemIndex);
  FArm := BuildArm(LBW, LBH, LInv);
  FView.SetArmLengths(LBH);
  Result := True;
end;

procedure TForm1.ShowArm;
begin
  edtMass.Text := Fmt(FArm.Mass);
  edtLength.Text := Fmt(FArm.Length);
  edtIg.Text := Fmt(FArm.Ig, '0.00000');
  edtIo.Text := Fmt(FArm.Io, '0.00000');
  edtGrav.Text := Fmt(FArm.GravMoment);
  edtCOM.Text := Fmt(CompositeCOM(FArm));
end;

function TForm1.ReadSettings(out ASettings: TSimSettings): Boolean;
begin
  Result := False;
  ASettings := DefaultSettings;
  if not (ReadKey(C_KEY_DT, 1.0e-5, C_MAX_DT, ASettings.Dt) and
    ReadKey(C_KEY_TEND, 0.5, 600, ASettings.TEnd) and
    ReadKey(C_KEY_BAND, 1.0e-3, 30, ASettings.SettleBandDeg) and
    ReadKey(C_KEY_TAULIM, 0, 1.0e4, ASettings.TauLimit)) then
    Exit;
  if ASettings.TEnd / ASettings.Dt > C_MAX_STEPS then
  begin
    Fail('Too many steps (more than ' + IntToStr(C_MAX_STEPS) + '): increase dt or shorten the run.');
    Exit;
  end;
  if ASettings.Dt > 0.002 then
    Log('WARNING', 'dt = ' + Fmt(ASettings.Dt, '0.####') + ' s is coarser than the 1 ms of the ' +
      'report; the derivative term and the RMSE change with dt.');
  Result := True;
end;

function TForm1.ReadPassive(APlane: TPlane; out APas: TPassiveParams;
  AForActive: Boolean = False): Boolean;
var
  LE, LK1, LK2, LLim: Double;
begin
  APas.Theta0Deg := 0.0;
  { Optional frontal body stop (ISS-190): unchecked by default so passive
    frontal clearance is governed purely by physical resistance and gravity. }
  APas.HasStop := PlaneHasBodyStop(APlane) and cbBodyStop.Checked;
  if APlane = plFrontal then
    APas.StopDeg := CurrentFrontalStopDeg
  else
    APas.StopDeg := 0.0;
  APas.Restitution := 0.0;
  APas.UseExp := False;
  APas.K1 := 0.0;
  APas.K2 := 0.0;
  APas.ThetaLimDeg := 0.0;
  if APlane = plSagittal then
    Result := ReadNumber(edtCSag, 'C sagittal', 0, 1.0e4, APas.C) and
      ReadNumber(edtKSag, 'k sagittal', 0, 1.0e5, APas.K)
  else
  begin
    Result := ReadNumber(edtCFro, 'C frontal', 0, 1.0e4, APas.C) and
      ReadNumber(edtKFro, 'k frontal', 0, 1.0e5, APas.K);
    if Result and (not AForActive) and cbExpFro.Checked then
    begin
      Result := ReadNumber(edtExpK1, 'Exp. scale k1 (N m)', 0, 1.0e4, LK1) and
        ReadNumber(edtExpK2, 'Exp. rate k2 (1/rad)', 0, 200, LK2) and
        ReadNumber(edtExpLim, 'Exp. theta_lim (deg)', -45, 45, LLim);
      if Result then
      begin
        APas.UseExp := True;
        APas.K1 := LK1;
        APas.K2 := LK2;
        APas.ThetaLimDeg := LLim;
      end;
    end;
    if Result and cbBodyStop.Checked then
    begin
      Result := ReadNumber(edtRestit, 'Stop restitution e', 0, C_MAX_RESTITUTION, LE);
      if Result then
        APas.Restitution := LE;
    end;
  end;
  if Result and (APas.C = 0) then
    Log('WARNING', 'C ' + C_PLANE_SHORT[APlane] + ' = 0: the passive arm is undamped.');
  if Result and (Abs(FArm.Mass - FPasMass[APlane]) > 1.0e-9 * Max(1.0, FArm.Mass)) and
    not FPasWarned[APlane] then
  begin
    FPasWarned[APlane] := True;
    Warn('C and k of the ' + C_PLANE_SHORT[APlane] + ' plane were identified for an arm of ' +
      Fmt(FPasMass[APlane], '0.000') + ' kg; the current arm has ' + Fmt(FArm.Mass, '0.000') +
      ' kg. The run uses them anyway. Press "Identify ' + C_PLANE_SHORT[APlane] + '" on tab 1 to ' +
      'update C and k for this arm (this message appears once).');
  end;
end;

function TForm1.CheckRelease(APlane: TPlane; AReleaseDeg: Double): Boolean;
var
  LMin, LMax: Double;
begin
  { Per-plane AAOS (1965) shoulder ROM limits (ISS-116, ISS-172, ISS-178). }
  PlaneROMDeg(APlane, LMin, LMax, CurrentFrontalStopDeg);
  if PlaneHasBodyStop(APlane) and (AReleaseDeg < LMin) then
  begin
    Fail('A ' + C_PLANE_SHORT[APlane] + ' angle below ' + Fmt(LMin, '0.#') + ' deg puts the arm inside ' +
      'the trunk (body stop at ' + Fmt(LMin, '0.#') + ' deg, abduction ROM: ' + Fmt(LMin, '0.#') +
      ' to 180 deg).');
    Exit(False);
  end;
  if (AReleaseDeg < LMin) or (AReleaseDeg > LMax) then
  begin
    Fail(C_PLANE_NAMES[APlane] + ' angle ' + Fmt(AReleaseDeg, '0.##') + ' deg lies outside the normal ' +
      'AAOS shoulder ROM (' + Fmt(LMin, '0.#') + ' to ' + Fmt(LMax, '0.#') + ' deg).');
    Exit(False);
  end;
  Result := True;
end;

procedure TForm1.WarnLargeAngle(APlane: TPlane; AAngleDeg: Double; const AContext: string;
  AForIdent: Boolean);
begin
  if Abs(AAngleDeg) <= 90.0 then
    Exit;
  if AForIdent then
    Log('WARNING', C_PLANE_NAMES[APlane] + ' ' + AContext + ' (' + Fmt(AAngleDeg, '0.#') + ' deg) passes ' +
      'horizontal (90 deg): the gravity torque m g (l/2) sin(theta) decreases towards 180 deg. The ' +
      'nonlinear pendulum model remains valid, while the first swing exceeds the small-angle linearisation ' +
      'used to define wn and zeta.')
  else
    Log('INFO', C_PLANE_NAMES[APlane] + ' ' + AContext + ' (' + Fmt(AAngleDeg, '0.#') + ' deg) passes ' +
      'horizontal (90 deg): gravity torque peaks at 90 deg and decreases towards 180 deg. The nonlinear ' +
      'pendulum equation stays valid; anatomically, elevation above 90 deg also involves scapular rotation.');
end;

function TForm1.ReadRelease(APlane: TPlane; out AReleaseDeg: Double): Boolean;
var
  LEdit: TEdit;
  LMin, LMax: Double;
begin
  PlaneROMDeg(APlane, LMin, LMax, CurrentFrontalStopDeg);
  if APlane = plSagittal then
    LEdit := edtRelSag
  else
    LEdit := edtRelFro;
  Result := ReadNumber(LEdit, 'Release ' + C_PLANE_SHORT[APlane] + ' (deg)', -360, 360, AReleaseDeg);
  if not Result then
    Exit;
  if not CheckRelease(APlane, AReleaseDeg) then
  begin
    if LEdit.CanFocus then
      LEdit.SetFocus;
    Exit(False);
  end;
  if AReleaseDeg = 0 then
  begin
    Fail('Release ' + C_PLANE_SHORT[APlane] + ' = 0 deg gives no movement (the arm already rests at 0 deg).');
    if LEdit.CanFocus then
      LEdit.SetFocus;
    Exit(False);
  end;
  if (APlane = plFrontal) and (AReleaseDeg = LMax) then
    Log('INFO', 'Frontal release at 180 deg: sin(180 deg) = 0, so the passive elastic torque k theta starts the swing.');
end;

function TForm1.ReadStartAngle(APlane: TPlane; out AStartDeg: Double): Boolean;
var
  LEdit: TEdit;
begin
  if APlane = plSagittal then
    LEdit := edtStartSag
  else
    LEdit := edtStartFro;
  Result := ReadNumber(LEdit, 'Start angle ' + C_PLANE_SHORT[APlane] + ' (deg)', -360, 360, AStartDeg);
  if not Result then
    Exit;
  if not CheckRelease(APlane, AStartDeg) then
  begin
    if LEdit.CanFocus then
      LEdit.SetFocus;
    Exit(False);
  end;
  WarnLargeAngle(APlane, AStartDeg, 'start angle', False);
end;

function TForm1.ReadReference(APlane: TPlane; out ARef: TReference): Boolean;
var
  LAmp, LFreq, LPhase, LMin, LMax: Double;
begin
  ARef := DefaultReference(APlane);
  LPhase := 0.0;
  if APlane = plSagittal then
    Result := ReadNumber(edtAmpSag, 'Amplitude sagittal (deg)', -180, 180, LAmp) and
      ReadNumber(edtFreqSag, 'Frequency sagittal f (Hz)', 0.01, 5, LFreq)
  else if IsCenteredFrontal then
    Result := ReadNumber(edtAmpFro, 'Amplitude frontal (deg)', -180, 180, LAmp) and
      ReadNumber(edtPhaseFro, 'Phase frontal (deg)', -360, 360, LPhase) and
      ReadNumber(edtFreqFro, 'Frequency frontal f (Hz)', 0.01, 5, LFreq)
  else
    Result := ReadNumber(edtAmpFro, 'Amplitude frontal (deg)', -180, 180, LAmp) and
      ReadNumber(edtFreqFro, 'Frequency frontal f (Hz)', 0.01, 5, LFreq);
  if not Result then
    Exit;
  if LAmp = 0 then
  begin
    Fail('The amplitude must not be 0 (no movement to track).');
    Exit(False);
  end;
  if (APlane = plFrontal) and IsCenteredFrontal then
  begin
    if (LAmp <= 0) or (LAmp > C_FRO_AMP_WIDE_MAX) then
    begin
      Fail('In centered frontal mode, amplitude must satisfy 0 < A <= ' +
        Fmt(C_FRO_AMP_WIDE_MAX, '0.#') + ' deg so the symmetric swing [-A, +A] stays clear ' +
        'of the calibrated 3D trunk boundary at ' + Fmt(C_FRO_STOP_WIDE, '0.#') + ' deg.');
      Exit(False);
    end;
    ARef := CenteredFrontalReference(LAmp, LPhase, LFreq);
  end
  else
  begin
    if (ARef.Kind = rkOneMinusCos) and (LAmp < 0) then
    begin
      Fail('The ' + C_PLANE_SHORT[APlane] + ' amplitude must be positive. The ' + C_PLANE_SHORT[APlane] +
        ' target A (1 - cos 2 pi f t) runs from 0 to 2A deg; a negative A would drive the arm into the ' +
        'trunk (negative abduction).');
      Exit(False);
    end;
    if (ARef.Kind = rkOneMinusCos) and (LAmp > 0.5 * C_ROM_FRO_MAX) then
    begin
      Fail('Frontal amplitude must be at most 90 deg, because A (1 - cos 2 pi f t) reaches 2A = 180 deg ' +
        '(AAOS abduction ROM limit).');
      Exit(False);
    end;
    ARef.AmplitudeDeg := LAmp;
    ARef.FrequencyHz := LFreq;
  end;
  ReferenceRangeDeg(ARef, LMin, LMax);
  if (APlane = plSagittal) and (LMin < C_ROM_SAG_MIN) then
    Log('WARNING', 'Sagittal target swings to ' + Fmt(LMin, '0.#') + ' deg extension, beyond the normal ' +
      'AAOS extension ROM (-60 deg). The run continues with the symmetric sine reference.');
  WarnLargeAngle(APlane, Max(Abs(LMin), Abs(LMax)), 'target peak', False);
  if LFreq > 2 then
    Log('WARNING', C_PLANE_NAMES[APlane] + ' f = ' + Fmt(LFreq, '0.##') + ' Hz is faster than a usual voluntary arm movement.');
end;

function TForm1.ReadGains(APlane: TPlane; out AGains: TPIDGains): Boolean;
begin
  if APlane = plSagittal then
    Result := ReadNumber(edtKpSag, 'Kp sagittal', 0, 1.0e5, AGains.Kp) and
      ReadNumber(edtKiSag, 'Ki sagittal', 0, 1.0e5, AGains.Ki) and
      ReadNumber(edtKdSag, 'Kd sagittal', 0, 1.0e4, AGains.Kd)
  else
    Result := ReadNumber(edtKpFro, 'Kp frontal', 0, 1.0e5, AGains.Kp) and
      ReadNumber(edtKiFro, 'Ki frontal', 0, 1.0e5, AGains.Ki) and
      ReadNumber(edtKdFro, 'Kd frontal', 0, 1.0e4, AGains.Kd);
  if Result and (AGains.Kp = 0) and (AGains.Ki = 0) and (AGains.Kd = 0) then
    Log('WARNING', 'All ' + C_PLANE_SHORT[APlane] + ' gains are 0: the arm only moves passively.');
end;

procedure TForm1.ShowGains(APlane: TPlane; const AGains: TPIDGains);
begin
  if APlane = plSagittal then
  begin
    edtKpSag.Text := Fmt(AGains.Kp, '0.####');
    edtKiSag.Text := Fmt(AGains.Ki, '0.####');
    edtKdSag.Text := Fmt(AGains.Kd, '0.####');
  end
  else
  begin
    edtKpFro.Text := Fmt(AGains.Kp, '0.####');
    edtKiFro.Text := Fmt(AGains.Ki, '0.####');
    edtKdFro.Text := Fmt(AGains.Kd, '0.####');
  end;
end;

procedure TForm1.UpdatePeakSpeed;
var
  LAs, LAf, LFs, LFf: Double;
begin
  if TryStrToFloat(StringReplace(edtAmpSag.Text, ',', '.', [rfReplaceAll]), LAs, TFormatSettings.Invariant) and
    TryStrToFloat(StringReplace(edtAmpFro.Text, ',', '.', [rfReplaceAll]), LAf, TFormatSettings.Invariant) and
    TryStrToFloat(StringReplace(edtFreqSag.Text, ',', '.', [rfReplaceAll]), LFs, TFormatSettings.Invariant) and
    TryStrToFloat(StringReplace(edtFreqFro.Text, ',', '.', [rfReplaceAll]), LFf, TFormatSettings.Invariant) then
    lblPeakVel.Caption := 'Peak speed: sagittal ' + Fmt(2 * Pi * LFs * Abs(LAs), '0.0') +
      ' deg/s, frontal ' + Fmt(2 * Pi * LFf * Abs(LAf), '0.0') + ' deg/s';
end;

procedure TForm1.SetGainEditsLocked(ALocked: Boolean);
var
  LEdit: TEdit;
  LCol: TColor;
begin
  if ALocked then
    LCol := C_COLOR_READONLY
  else
    LCol := C_COLOR_EDIT;
  for LEdit in TArray<TEdit>.Create(edtKpSag, edtKiSag, edtKdSag, edtKpFro, edtKiFro, edtKdFro) do
  begin
    LEdit.ReadOnly := ALocked;
    LEdit.Color := LCol;
  end;
end;

{ Push edited C, k, e, reference and PID gains into the running steppers
  without interrupting the real-time loop (ISS-173). Invalid edits are ignored
  and written as a WARNING with the current run time. }
procedure TForm1.ApplyLiveParams(ASender: TObject; AReportNoChange: Boolean = False);
var
  LT, LVal, LStepsPerCycle, LMin, LMax: Double;
  LErr, LStamp, LMsg: string;
  LChanged, LAnyWarn: Boolean;
  LPas: TPassiveParams;
  LRef: TReference;
  LGains: TPIDGains;
  LPlane: TPlane;
  LAll: Boolean;

  procedure LiveWarn(const AText: string);
  begin
    LAnyWarn := True;
    if AText <> FLastLiveWarn then
    begin
      FLastLiveWarn := AText;
      Log('WARNING', LStamp + ' Live edit ignored: ' + AText);
    end;
  end;

  function Wants(ACtrl: TObject): Boolean;
  begin
    Result := LAll or (ASender = ACtrl);
  end;

begin
  if not FLiveRunning then
    Exit;
  LT := FLiveStep * FLiveDt;
  LStamp := '[t = ' + Fmt(LT, '0.000') + ' s]';
  LAll := ASender = nil;
  LChanged := False;
  LAnyWarn := False;

  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    if FLive[LPlane] = nil then
      Continue;
    LPas := FLive[LPlane].PassiveParams;
    if LPlane = plSagittal then
    begin
      if Wants(edtCSag) then
      begin
        if ReadNumberSilent(edtCSag, 'C sagittal', 0, 1.0e4, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.C, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (sagittal): C ' + Fmt(LPas.C) + ' -> ' + Fmt(LVal) + ' N m s/rad.');
            LPas.C := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
      if Wants(edtKSag) then
      begin
        if ReadNumberSilent(edtKSag, 'k sagittal', 0, 1.0e5, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.K, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (sagittal): k ' + Fmt(LPas.K) + ' -> ' + Fmt(LVal) + ' N m/rad.');
            LPas.K := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
    end
    else
    begin
      if Wants(edtCFro) then
      begin
        if ReadNumberSilent(edtCFro, 'C frontal', 0, 1.0e4, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.C, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal): C ' + Fmt(LPas.C) + ' -> ' + Fmt(LVal) + ' N m s/rad.');
            LPas.C := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
      if Wants(edtKFro) then
      begin
        if ReadNumberSilent(edtKFro, 'k frontal', 0, 1.0e5, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.K, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal): k ' + Fmt(LPas.K) + ' -> ' + Fmt(LVal) + ' N m/rad.');
            LPas.K := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
      if FLivePassive and Wants(cbExpFro) then
      begin
        if LPas.UseExp <> cbExpFro.Checked then
        begin
          LPas.UseExp := cbExpFro.Checked;
          if LPas.UseExp then
          begin
            if ReadNumberSilent(edtExpK1, 'Exp. k1', 0, 1.0e4, LVal, LErr) then
              LPas.K1 := LVal;
            if ReadNumberSilent(edtExpK2, 'Exp. k2', 0, 200, LVal, LErr) then
              LPas.K2 := LVal;
            if ReadNumberSilent(edtExpLim, 'Exp. theta_lim', -45, 45, LVal, LErr) then
              LPas.ThetaLimDeg := LVal;
            Log('INFO', LStamp + ' Live update (frontal passive): exponential barrier enabled (k1 = ' +
              Fmt(LPas.K1, '0.##') + ' N m, k2 = ' + Fmt(LPas.K2, '0.##') + ' 1/rad, theta_lim = ' +
              Fmt(LPas.ThetaLimDeg, '0.##') + ' deg).');
          end
          else
            Log('INFO', LStamp + ' Live update (frontal passive): linear spring k = ' + Fmt(LPas.K) + ' N m/rad enabled.');
          LChanged := True;
        end;
      end;
      if FLivePassive and cbExpFro.Checked and Wants(edtExpK1) then
      begin
        if ReadNumberSilent(edtExpK1, 'Exp. scale k1 (N m)', 0, 1.0e4, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.K1, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal passive): k1 ' + Fmt(LPas.K1, '0.##') + ' -> ' +
              Fmt(LVal, '0.##') + ' N m.');
            LPas.K1 := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
      if FLivePassive and cbExpFro.Checked and Wants(edtExpK2) then
      begin
        if ReadNumberSilent(edtExpK2, 'Exp. rate k2 (1/rad)', 0, 200, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.K2, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal passive): k2 ' + Fmt(LPas.K2, '0.##') + ' -> ' +
              Fmt(LVal, '0.##') + ' 1/rad.');
            LPas.K2 := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
      if FLivePassive and cbExpFro.Checked and Wants(edtExpLim) then
      begin
        if ReadNumberSilent(edtExpLim, 'Exp. theta_lim (deg)', -45, 45, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.ThetaLimDeg, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal passive): theta_lim ' + Fmt(LPas.ThetaLimDeg, '0.##') +
              ' -> ' + Fmt(LVal, '0.##') + ' deg.');
            LPas.ThetaLimDeg := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
      if Wants(cbBodyStop) then
      begin
        if LPas.HasStop <> cbBodyStop.Checked then
        begin
          LPas.HasStop := cbBodyStop.Checked;
          if LPas.HasStop then
            Log('INFO', LStamp + ' Live update (frontal): rigid body stop enabled at ' +
              Fmt(LPas.StopDeg, '0.#') + ' deg.')
          else
            Log('INFO', LStamp + ' Live update (frontal): rigid body stop disabled (clearance governed by C and k).');
          LChanged := True;
        end;
      end;
      if Wants(edtRestit) and cbBodyStop.Checked then
      begin
        if ReadNumberSilent(edtRestit, 'Stop restitution e', 0, C_MAX_RESTITUTION, LVal, LErr) then
        begin
          if not SameValue(LVal, LPas.Restitution, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal): stop restitution e ' +
              Fmt(LPas.Restitution, '0.###') + ' -> ' + Fmt(LVal, '0.###') + '.');
            LPas.Restitution := LVal;
            LChanged := True;
          end;
        end
        else
          LiveWarn(LErr);
      end;
      if Wants(rgFroRefMode) then
      begin
        LVal := CurrentFrontalStopDeg;
        if not SameValue(LVal, LPas.StopDeg, 1.0e-9) then
        begin
          Log('INFO', LStamp + ' Live update (frontal): body stop ' +
            Fmt(LPas.StopDeg, '0.#') + ' -> ' + Fmt(LVal, '0.#') + ' deg.');
          LPas.StopDeg := LVal;
          LChanged := True;
        end;
      end;
    end;
    FLive[LPlane].UpdatePassive(LPas);

    if FLivePassive then
      Continue;

    { Reference amplitude and frequency (phase continuous on f change) }
    LRef := FLive[LPlane].Reference;
    if LPlane = plSagittal then
    begin
      if Wants(edtAmpSag) then
      begin
        if not ReadNumberSilent(edtAmpSag, 'Amplitude sagittal (deg)', -180, 180, LVal, LErr) then
          LiveWarn(LErr)
        else if LVal = 0 then
          LiveWarn('Amplitude sagittal must not be 0.')
        else if not SameValue(LVal, LRef.AmplitudeDeg, 1.0e-9) then
        begin
          Log('INFO', LStamp + ' Live update (sagittal): A ' + Fmt(LRef.AmplitudeDeg, '0.###') + ' -> ' +
            Fmt(LVal, '0.###') + ' deg.');
          LRef.AmplitudeDeg := LVal;
          ReferenceRangeDeg(LRef, LMin, LMax);
          if LMin < C_ROM_SAG_MIN then
            Log('WARNING', LStamp + ' Sagittal target reaches ' + Fmt(LMin, '0.#') +
              ' deg extension (beyond AAOS -60 deg ROM).');
          LChanged := True;
        end;
      end;
      if Wants(edtFreqSag) then
      begin
        if not ReadNumberSilent(edtFreqSag, 'Frequency sagittal (Hz)', 0.01, 5, LVal, LErr) then
          LiveWarn(LErr)
        else
        begin
          LStepsPerCycle := 1.0 / (LVal * FLiveDt);
          if LStepsPerCycle < C_MIN_STEPS_PER_CYCLE then
            LiveWarn('Frequency sagittal ' + Fmt(LVal, '0.###') + ' Hz gives fewer than ' +
              IntToStr(C_MIN_STEPS_PER_CYCLE) + ' steps per cycle.')
          else if not SameValue(LVal, LRef.FrequencyHz, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (sagittal): f ' + Fmt(LRef.FrequencyHz, '0.###') + ' -> ' +
              Fmt(LVal, '0.###') + ' Hz (phase continuous).');
            LRef.FrequencyHz := LVal;
            LChanged := True;
          end;
        end;
      end;
    end
    else
    begin
      if Wants(rgFroRefMode) then
      begin
        if IsCenteredFrontal and (LRef.Kind = rkOneMinusCos) then
        begin
          LRef.Kind := rkSine;
          LRef.OffsetDeg := 0.0;
          LRef.AmplitudeDeg := C_FRO_AMP_WIDE;
          LRef.PhaseDeg := C_FRO_PHASE_CENTERED;
          Log('INFO', LStamp + ' Live update (frontal): mode -> centered symmetric (A = 10 deg, phase = 90 deg).');
          LChanged := True;
        end
        else if (not IsCenteredFrontal) and (LRef.Kind <> rkOneMinusCos) then
        begin
          LRef.Kind := rkOneMinusCos;
          LRef.OffsetDeg := 0.0;
          LRef.AmplitudeDeg := 10.0;
          LRef.PhaseDeg := 0.0;
          Log('INFO', LStamp + ' Live update (frontal): mode -> shifted 1-cos (A = 10 deg, ISS-116).');
          LChanged := True;
        end;
      end;
      if Wants(edtAmpFro) then
      begin
        if not ReadNumberSilent(edtAmpFro, 'Amplitude frontal (deg)', -180, 180, LVal, LErr) then
          LiveWarn(LErr)
        else if LRef.Kind = rkOneMinusCos then
        begin
          if LVal <= 0 then
            LiveWarn('Amplitude frontal must be positive (0 < A <= 90 deg).')
          else if LVal > 0.5 * C_ROM_FRO_MAX then
            LiveWarn('Amplitude frontal must be at most 90 deg (2A <= 180 deg AAOS ROM).')
          else if not SameValue(LVal, LRef.AmplitudeDeg, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal): A ' + Fmt(LRef.AmplitudeDeg, '0.###') + ' -> ' +
              Fmt(LVal, '0.###') + ' deg.');
            LRef.AmplitudeDeg := LVal;
            LChanged := True;
          end;
        end
        else
        begin
          if (LVal <= 0) or (LVal > C_FRO_AMP_WIDE_MAX) then
            LiveWarn('Centered frontal amplitude must satisfy 0 < A <= ' +
              Fmt(C_FRO_AMP_WIDE_MAX, '0.#') + ' deg (trunk boundary -10.5 deg).')
          else if not SameValue(LVal, LRef.AmplitudeDeg, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal): A ' + Fmt(LRef.AmplitudeDeg, '0.###') + ' -> ' +
              Fmt(LVal, '0.###') + ' deg.');
            LRef.AmplitudeDeg := LVal;
            LChanged := True;
          end;
        end;
      end;
      if Wants(edtPhaseFro) and (LRef.Kind <> rkOneMinusCos) then
      begin
        if not ReadNumberSilent(edtPhaseFro, 'Phase frontal (deg)', -360, 360, LVal, LErr) then
          LiveWarn(LErr)
        else if not SameValue(LVal, LRef.PhaseDeg, 1.0e-9) then
        begin
          Log('INFO', LStamp + ' Live update (frontal): phase ' + Fmt(LRef.PhaseDeg, '0.##') + ' -> ' +
            Fmt(LVal, '0.##') + ' deg.');
          LRef.PhaseDeg := LVal;
          LChanged := True;
        end;
      end;
      if Wants(edtFreqFro) then
      begin
        if not ReadNumberSilent(edtFreqFro, 'Frequency frontal (Hz)', 0.01, 5, LVal, LErr) then
          LiveWarn(LErr)
        else
        begin
          LStepsPerCycle := 1.0 / (LVal * FLiveDt);
          if LStepsPerCycle < C_MIN_STEPS_PER_CYCLE then
            LiveWarn('Frequency frontal ' + Fmt(LVal, '0.###') + ' Hz gives fewer than ' +
              IntToStr(C_MIN_STEPS_PER_CYCLE) + ' steps per cycle.')
          else if not SameValue(LVal, LRef.FrequencyHz, 1.0e-9) then
          begin
            Log('INFO', LStamp + ' Live update (frontal): f ' + Fmt(LRef.FrequencyHz, '0.###') + ' -> ' +
              Fmt(LVal, '0.###') + ' Hz (phase continuous).');
            LRef.FrequencyHz := LVal;
            LChanged := True;
          end;
        end;
      end;
    end;
    FLive[LPlane].UpdateReference(LRef);

    { Manual PID gains are locked when gradient adaptation is running }
    if not FLiveAdapt then
    begin
      LGains := FLive[LPlane].Gains;
      if LPlane = plSagittal then
      begin
        if Wants(edtKpSag) then
          if ReadNumberSilent(edtKpSag, 'Kp sagittal', 0, 1.0e5, LVal, LErr) then
          begin
            if not SameValue(LVal, LGains.Kp, 1.0e-9) then
            begin
              Log('INFO', LStamp + ' Live update (sagittal): Kp ' + Fmt(LGains.Kp, '0.####') + ' -> ' + Fmt(LVal, '0.####') + '.');
              LGains.Kp := LVal;
              LChanged := True;
            end;
          end
          else
            LiveWarn(LErr);
        if Wants(edtKiSag) then
          if ReadNumberSilent(edtKiSag, 'Ki sagittal', 0, 1.0e5, LVal, LErr) then
          begin
            if not SameValue(LVal, LGains.Ki, 1.0e-9) then
            begin
              Log('INFO', LStamp + ' Live update (sagittal): Ki ' + Fmt(LGains.Ki, '0.####') + ' -> ' + Fmt(LVal, '0.####') + '.');
              LGains.Ki := LVal;
              LChanged := True;
            end;
          end
          else
            LiveWarn(LErr);
        if Wants(edtKdSag) then
          if ReadNumberSilent(edtKdSag, 'Kd sagittal', 0, 1.0e4, LVal, LErr) then
          begin
            if not SameValue(LVal, LGains.Kd, 1.0e-9) then
            begin
              Log('INFO', LStamp + ' Live update (sagittal): Kd ' + Fmt(LGains.Kd, '0.####') + ' -> ' + Fmt(LVal, '0.####') + '.');
              LGains.Kd := LVal;
              LChanged := True;
            end;
          end
          else
            LiveWarn(LErr);
      end
      else
      begin
        if Wants(edtKpFro) then
          if ReadNumberSilent(edtKpFro, 'Kp frontal', 0, 1.0e5, LVal, LErr) then
          begin
            if not SameValue(LVal, LGains.Kp, 1.0e-9) then
            begin
              Log('INFO', LStamp + ' Live update (frontal): Kp ' + Fmt(LGains.Kp, '0.####') + ' -> ' + Fmt(LVal, '0.####') + '.');
              LGains.Kp := LVal;
              LChanged := True;
            end;
          end
          else
            LiveWarn(LErr);
        if Wants(edtKiFro) then
          if ReadNumberSilent(edtKiFro, 'Ki frontal', 0, 1.0e5, LVal, LErr) then
          begin
            if not SameValue(LVal, LGains.Ki, 1.0e-9) then
            begin
              Log('INFO', LStamp + ' Live update (frontal): Ki ' + Fmt(LGains.Ki, '0.####') + ' -> ' + Fmt(LVal, '0.####') + '.');
              LGains.Ki := LVal;
              LChanged := True;
            end;
          end
          else
            LiveWarn(LErr);
        if Wants(edtKdFro) then
          if ReadNumberSilent(edtKdFro, 'Kd frontal', 0, 1.0e4, LVal, LErr) then
          begin
            if not SameValue(LVal, LGains.Kd, 1.0e-9) then
            begin
              Log('INFO', LStamp + ' Live update (frontal): Kd ' + Fmt(LGains.Kd, '0.####') + ' -> ' + Fmt(LVal, '0.####') + '.');
              LGains.Kd := LVal;
              LChanged := True;
            end;
          end
          else
            LiveWarn(LErr);
      end;
      FLive[LPlane].UpdateGains(LGains);
    end
    else if AReportNoChange and (ASender <> nil) and
      ((ASender = edtKpSag) or (ASender = edtKiSag) or (ASender = edtKdSag) or
       (ASender = edtKpFro) or (ASender = edtKiFro) or (ASender = edtKdFro)) then
    begin
      LMsg := LStamp + ' Manual PID gain edits are locked while adaptation is active.';
      SetStatus(LMsg);
      Exit;
    end;
  end;

  if LChanged then
  begin
    FLastLiveWarn := '';
    UpdatePeakSpeed;
    if (not FLivePassive) and (FLivePlanes = [plSagittal, plFrontal]) and
      (FLive[plSagittal] <> nil) and (FLive[plFrontal] <> nil) then
      ApplyLivePhaseAxes(FLive[plSagittal].Reference, FLive[plFrontal].Reference);
  end
  else if AReportNoChange and (not LAnyWarn) then
    SetStatus(LStamp + ' Live parameters already match the current boxes.');
end;

{ Header buttons }

procedure TForm1.btnEquationsClick(Sender: TObject);
begin
  FormEquations.Show;
  FormEquations.BringToFront;
end;

{ Reference figures of the handout and the lecture slides (FigureViewer.pas) }

function TForm1.FigureForActiveTab: Integer;
begin
  if PageControl1.ActivePage = tsPassive then
    Result := FIG_MODEL
  else if PageControl1.ActivePage = tsPID then
    Result := FIG_PID
  else if PageControl1.ActivePage = tsAdapt then
    Result := FIG_ADAPT
  else if PageControl1.ActivePage = tsView then
    Result := FIG_PROGRAM
  else
    Result := FIG_PROBLEMS;
end;

procedure TForm1.OpenReferenceFigures;
var
  LFigure: Integer;
begin
  LFigure := FigureForActiveTab;
  try
    ShowReferenceFigures(Self, LFigure);
    SetStatus('Reference figure opened: ' + ReferenceFigureTitle(LFigure));
  except
    on E: Exception do
      Fail('The reference figures could not be opened: ' + E.Message);
  end;
end;

procedure TForm1.btnRefFiguresClick(Sender: TObject);
begin
  OpenReferenceFigures;
end;

procedure TForm1.btnExitClick(Sender: TObject);
begin
  Close;
end;

procedure TForm1.btnClearClick(Sender: TObject);
var
  LChart: TChart;
  LEdit: TEdit;
begin
  StopLive('CLEAR');
  tmrAnim.Enabled := False;
  for LChart in TArray<TChart>.Create(chtPassive, chtPasTorque, chtFlex, chtAbd, chtTorque, chtError,
    chtSweep, chtCycle, chtGains, chtAdaptTrack, chtPhase, chtPhasePlane) do
    ClearChart(LChart);
  for LEdit in TArray<TEdit>.Create(edtWn, edtZeta, edtPRMSESag, edtPRMSEFro, edtPRMSESetSag,
    edtPRMSESetFro, edtPTsSag, edtPTsFro, edtPTauSag, edtPTauFro, edtPTauRmsSag, edtPTauRmsFro,
    edtAdKp, edtAdKi, edtAdKd, edtAdFirst, edtAdLast) do
    LEdit.Text := '';
  lvIdent.Items.Clear;
  lblCriterion.Caption := 'Criterion RMSE < 0.75 deg: not simulated yet';
  lblCriterion.Font.Color := RGB(38, 50, 56);
  lblLiveTime.Caption := 'Real-time run: stopped (t = 0.000 s)';
  lblLiveInfo.Caption := 'RMSE so far: sagittal -, frontal -';
  FViewMode := vmRest;
  FHaveRun[plSagittal] := False;
  FHaveRun[plFrontal] := False;
  FBothRun := False;
  FHaveAdapt := False;
  FAnimIndex := 0;
  redLog.Clear;
  RenderView;
  Log('INFO', 'All outputs cleared (inputs kept).');
end;

function TForm1.ActiveCharts: TArray<TChart>;
begin
  if PageControl1.ActivePage = tsPID then
    Result := TArray<TChart>.Create(chtFlex, chtAbd, chtTorque, chtError)
  else if PageControl1.ActivePage = tsAdapt then
    Result := TArray<TChart>.Create(chtSweep, chtCycle, chtGains, chtAdaptTrack)
  else if PageControl1.ActivePage = tsView then
    Result := TArray<TChart>.Create(chtPhase, chtPhasePlane)
  else
    Result := TArray<TChart>.Create(chtPassive, chtPasTorque);
end;

{ Every series with points of the active tab, one row per point:
  chart, series, x, y. }
procedure TForm1.btnExportCSVClick(Sender: TObject);
var
  LWriter: TStreamWriter;
  LChart: TChart;
  LI, LJ, LRows: Integer;
begin
  LRows := 0;
  for LChart in ActiveCharts do
    for LI := 0 to LChart.SeriesCount - 1 do
      Inc(LRows, LChart.Series[LI].Count);
  if LRows = 0 then
  begin
    Warn('Nothing to export on this tab yet: run a simulation first.');
    Exit;
  end;
  SaveDialogCSV.FileName := 'shoulder_' + LowerCase(PageControl1.ActivePage.Name) + '.csv';
  if not SaveDialogCSV.Execute then
    Exit;
  try
    LWriter := TStreamWriter.Create(SaveDialogCSV.FileName, False, TEncoding.UTF8);
    try
      LWriter.WriteLine('chart,series,x,y');
      for LChart in ActiveCharts do
        for LI := 0 to LChart.SeriesCount - 1 do
          for LJ := 0 to LChart.Series[LI].Count - 1 do
            LWriter.WriteLine(LChart.Name + ',"' + LChart.Series[LI].Title + '",' +
              Fmt(LChart.Series[LI].XValue[LJ], '0.000000') + ',' +
              Fmt(LChart.Series[LI].YValue[LJ], '0.000000000'));
    finally
      LWriter.Free;
    end;
    Log('INFO', 'Saved ' + IntToStr(LRows) + ' points to ' + SaveDialogCSV.FileName);
  except
    on E: Exception do
      Fail('The CSV file could not be written: ' + E.Message);
  end;
end;

{ The charts of the active tab as one PNG, in the layout of the window. }
procedure TForm1.btnExportPNGClick(Sender: TObject);
var
  LBmp: TBitmap;
  LPng: TPngImage;
  LChart: TChart;
  LCharts: TArray<TChart>;
  LOrigin: TPoint;
  LW, LH: Integer;
begin
  LCharts := ActiveCharts;
  SaveDialogPNG.FileName := 'shoulder_' + LowerCase(PageControl1.ActivePage.Name) + '.png';
  if not SaveDialogPNG.Execute then
    Exit;
  try
    LBmp := TBitmap.Create;
    try
      LBmp.PixelFormat := pf24bit;
      LW := 0;
      LH := 0;
      for LChart in LCharts do
        if Length(LCharts) = 1 then
        begin
          LW := LChart.Width;
          LH := LChart.Height;
        end
        else
        begin
          LW := Max(LW, LChart.Left + LChart.Width);
          LH := Max(LH, LChart.Top + LChart.Height);
        end;
      LBmp.SetSize(LW, LH);
      LBmp.Canvas.Brush.Color := clWhite;
      LBmp.Canvas.FillRect(Rect(0, 0, LW, LH));
      for LChart in LCharts do
      begin
        LOrigin := Point(LChart.Left, LChart.Top);
        if Length(LCharts) = 1 then
          LOrigin := Point(0, 0);
        LChart.Draw(LBmp.Canvas, Rect(LOrigin.X, LOrigin.Y, LOrigin.X + LChart.Width,
          LOrigin.Y + LChart.Height));
      end;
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

{ Tab 1: Problems 1 and 2 }

procedure TForm1.rgTableClick(Sender: TObject);
begin
  if FReady then
    btnApplyModelClick(Sender);
end;

procedure TForm1.btnApplyModelClick(Sender: TObject);
begin
  if not ReadModel then
    Exit;
  ShowArm;
  Log('INFO', 'Arm (' + C_INVESTIGATOR_NAMES[FArm.Investigator] + '): m = ' + Fmt(FArm.Mass) +
    ' kg, l = ' + Fmt(FArm.Length) + ' m, Ig = ' + Fmt(FArm.Ig, '0.00000') + ', Io = ' +
    Fmt(FArm.Io, '0.00000') + ' kg m^2.');
  if FArm.Investigator <> ivDempster then
    Log('WARNING', 'C, k and the gains were found for the Dempster arm. With another table the ' +
      'torques scale with m; run the identification again (report Section 2.3).');
  RenderView;
end;

procedure TForm1.RunPassive(APlane: TPlane);
var
  LPas, LPasFree: TPassiveParams;
  LSet: TSimSettings;
  LRelease, LWn, LZeta, LMinDeg, LMaxTauPas, LMinTauPas: Double;
  LResp, LRespFree: TResponse;
  LSeries, LTauSeries: TChartSeries;
  LI: Integer;
begin
  if not (ReadModel and ReadSettings(LSet) and ReadPassive(APlane, LPas, False) and
    ReadRelease(APlane, LRelease)) then
    Exit;
  WarnLargeAngle(APlane, LRelease, 'release angle', True);
  LSet.TEnd := Max(LSet.TEnd, 6.0);
  SimulatePassive(FArm, LPas, LRelease, 0.0, LSet, LResp);
  LMinDeg := LRelease;
  LMaxTauPas := LResp.TauPas[0];
  LMinTauPas := LResp.TauPas[0];
  for LI := 0 to LResp.Count - 1 do
  begin
    if LResp.ThetaDeg[LI] < LMinDeg then
      LMinDeg := LResp.ThetaDeg[LI];
    if LResp.TauPas[LI] > LMaxTauPas then
      LMaxTauPas := LResp.TauPas[LI];
    if LResp.TauPas[LI] < LMinTauPas then
      LMinTauPas := LResp.TauPas[LI];
  end;
  { wn and zeta belong to the free linear pendulum. When the optional body
    stop is checked, measure wn and zeta on the same release without the stop. }
  if LPas.HasStop then
  begin
    LPasFree := LPas;
    LPasFree.HasStop := False;
    SimulatePassive(FArm, LPasFree, LRelease, 0.0, LSet, LRespFree);
  end
  else
    LRespFree := LResp;
  if APlane = plSagittal then
  begin
    LSeries := serPasSag;
    LTauSeries := serPasTauSag;
  end
  else
  begin
    LSeries := serPasFro;
    LTauSeries := serPasTauFro;
  end;
  LSeries.Clear;
  LTauSeries.Clear;
  LSeries.BeginUpdate;
  LTauSeries.BeginUpdate;
  try
    for LI := 0 to LResp.Count - 1 do
      if (LI mod Max(1, LResp.Count div 3000) = 0) or (LI = LResp.Count - 1) then
      begin
        LSeries.AddXY(LResp.T[LI], LResp.ThetaDeg[LI]);
        LTauSeries.AddXY(LResp.T[LI], LResp.TauPas[LI]);
      end;
  finally
    LSeries.EndUpdate;
    LTauSeries.EndUpdate;
  end;
  ResetChart(chtPassive);
  ResetChart(chtPasTorque);
  if (APlane = plFrontal) and (not LPas.HasStop) then
  begin
    if LMinDeg < C_FRO_STOP_WIDE then
      Log('WARNING', 'Passive test frontal (no body stop): arm reached ' + Fmt(LMinDeg, '0.00') +
        ' deg (< ' + Fmt(C_FRO_STOP_WIDE, '0.#') + ' deg 3D trunk boundary). Raise C, k1, or k2 ' +
        'to prevent trunk penetration.')
    else if LPas.UseExp then
      Log('INFO', 'Passive test frontal (exponential k1 = ' + Fmt(LPas.K1, '0.##') + ' N m, k2 = ' +
        Fmt(LPas.K2, '0.##') + ' 1/rad, theta_lim = ' + Fmt(LPas.ThetaLimDeg, '0.##') + ' deg, C = ' +
        Fmt(LPas.C) + '): min ' + Fmt(LMinDeg, '0.00') + ' deg (>= ' + Fmt(C_FRO_STOP_WIDE, '0.#') +
        ' deg 3D clearance), end ' + Fmt(LResp.ThetaDeg[LResp.Count - 1], '0.00') + ' deg, passive torque [' +
        Fmt(LMinTauPas, '0.00') + ', ' + Fmt(LMaxTauPas, '0.00') + '] N m.')
    else
      Log('INFO', 'Passive test frontal (no body stop): lowest angle ' + Fmt(LMinDeg, '0.000') +
        ' deg (>= ' + Fmt(C_FRO_STOP_WIDE, '0.#') + ' deg trunk boundary); peak passive torque ' +
        Fmt(LMaxTauPas, '0.00') + ' N m.');
  end
  else if LResp.Contacts > 0 then
  begin
    if LPas.Restitution > 0.0 then
      Log('INFO', 'Passive test ' + C_PLANE_SHORT[APlane] + ': the arm hit the body stop at ' +
        Fmt(LPas.StopDeg, '0.#') + ' deg and rebounded with e = ' + Fmt(LPas.Restitution, '0.##') +
        ' (' + IntToStr(LResp.Contacts) + ' contact step(s)). wn and zeta below are measured on ' +
        'the free swing without the stop.')
    else
      Log('INFO', 'Passive test ' + C_PLANE_SHORT[APlane] + ': the arm reached the body at ' +
        Fmt(LPas.StopDeg, '0.#') + ' deg and stays there (' + IntToStr(LResp.Contacts) +
        ' step(s) on the body stop). wn and zeta below are measured on the same release without the body.');
  end;
  if LPas.UseExp then
  begin
    edtWn.Text := '';
    edtZeta.Text := '';
  end
  else if MeasureFreeResponse(LRespFree, LWn, LZeta) then
  begin
    edtWn.Text := Fmt(LWn);
    edtZeta.Text := Fmt(LZeta);
    Log('INFO', 'Passive test ' + C_PLANE_SHORT[APlane] + ' (C = ' + Fmt(LPas.C) + ', k = ' + Fmt(LPas.K) +
      '): wn = ' + Fmt(LWn) + ' rad/s, zeta = ' + Fmt(LZeta) + ', min ' + Fmt(LMinDeg, '0.000') +
      ' deg, final ' + Fmt(LResp.ThetaDeg[LResp.Count - 1], '0.000') + ' deg, tau_pas peak ' +
      Fmt(LMaxTauPas, '0.00') + ' N m.');
  end
  else
  begin
    edtWn.Text := '';
    edtZeta.Text := '';
    if LMinDeg >= -1.0e-6 then
      Log('INFO', 'Passive test ' + C_PLANE_SHORT[APlane] + ' (C = ' + Fmt(LPas.C) + ', k = ' + Fmt(LPas.K) +
        '): critically damped or overdamped (zeta >= 1.0), monotonic return with zero negative undershoot ' +
        '(min ' + Fmt(LMinDeg, '0.000') + ' deg, final ' + Fmt(LResp.ThetaDeg[LResp.Count - 1], '0.000') +
        ' deg, tau_pas peak ' + Fmt(LMaxTauPas, '0.00') + ' N m).')
    else
      Log('WARNING', 'Passive test ' + C_PLANE_SHORT[APlane] + ': the arm does not swing through the ' +
        'rest angle twice (zeta >= 1 or a too short run), so wn and zeta cannot be measured.');
  end;
end;

procedure TForm1.btnPasSagClick(Sender: TObject);
begin
  BeginWork('passive test, sagittal');
  try
    RunPassive(plSagittal);
  finally
    EndWork;
  end;
end;

procedure TForm1.btnPasFroClick(Sender: TObject);
begin
  BeginWork('passive test, frontal');
  try
    RunPassive(plFrontal);
  finally
    EndWork;
  end;
end;

{ Demo preset for visible damped oscillations in both planes (ISS-170):
  sets C from Equation 1.9 for zeta = 0.15 using the current k and arm, and
  frontal stop restitution e = 0.50. Literature targets remain unchanged. }
procedure TForm1.btnPasLowDampClick(Sender: TObject);
var
  LKSag, LKFro, LCSag, LCFro: Double;
  LErr: string;
begin
  if (not FLiveRunning) and (not ReadModel) then
    Exit;
  if not ReadNumberSilent(edtKSag, 'k sagittal', 0, 1.0e5, LKSag, LErr) then
    LKSag := LiteratureTargets(plSagittal, FArm).KLit;
  if not ReadNumberSilent(edtKFro, 'k frontal', 0, 1.0e5, LKFro, LErr) then
    LKFro := LiteratureTargets(plFrontal, FArm).KLit;
  LCSag := DampingForZeta(FArm, LKSag, C_LOW_DAMP_ZETA);
  LCFro := DampingForZeta(FArm, LKFro, C_LOW_DAMP_ZETA);
  FUpdatingLiveEdits := True;
  try
    edtCSag.Text := Fmt(LCSag);
    edtCFro.Text := Fmt(LCFro);
    edtRestit.Text := Fmt(C_LOW_DAMP_RESTIT, '0.##');
  finally
    FUpdatingLiveEdits := False;
  end;
  if FLiveRunning then
    ApplyLiveParams(nil, False)
  else
    Log('INFO', 'Low damping demo preset applied: zeta = ' + Fmt(C_LOW_DAMP_ZETA, '0.##') +
      ' (C sag. = ' + Fmt(LCSag) + ', C front. = ' + Fmt(LCFro) + ' N m s/rad), frontal stop e = ' +
      Fmt(C_LOW_DAMP_RESTIT, '0.##') + '. Literature targets were not changed.');
end;

{ Restore literature passive C and k (zeta = 0.76) and inelastic stop (e = 0)
  for the current arm (ISS-170). }
procedure TForm1.btnPasLitDefClick(Sender: TObject);
var
  LTSag, LTFro: TPassiveTargets;
  LCSag, LCFro: Double;
begin
  if (not FLiveRunning) and (not ReadModel) then
    Exit;
  LTSag := LiteratureTargets(plSagittal, FArm);
  LTFro := LiteratureTargets(plFrontal, FArm);
  LCSag := DampingForZeta(FArm, LTSag.KLit, LTSag.ZetaLit);
  LCFro := DampingForZeta(FArm, LTFro.KLit, LTFro.ZetaLit);
  FUpdatingLiveEdits := True;
  try
    edtCSag.Text := Fmt(LCSag);
    edtKSag.Text := Fmt(LTSag.KLit);
    edtCFro.Text := Fmt(LCFro);
    edtKFro.Text := Fmt(LTFro.KLit);
    edtRestit.Text := '0';
  finally
    FUpdatingLiveEdits := False;
  end;
  FPasMass[plSagittal] := FArm.Mass;
  FPasMass[plFrontal] := FArm.Mass;
  FPasWarned[plSagittal] := False;
  FPasWarned[plFrontal] := False;
  if FLiveRunning then
    ApplyLiveParams(nil, False)
  else
    Log('INFO', 'Literature passive defaults restored (zeta = 0.76, e = 0): sagittal C = ' + Fmt(LCSag) +
      ', k = ' + Fmt(LTSag.KLit) + '; frontal C = ' + Fmt(LCFro) + ', k = ' + Fmt(LTFro.KLit) + '.');
end;

{ Relaxed Codman pendulum demo preset (ISS-170): low mid-range stiffness
  k = 2.0 N m/rad, zeta = 0.15 and frontal stop restitution e = 0.50, giving
  a slower, longer free oscillation (~4.5 s sagittal, ~2.0 s frontal).
  Literature targets stay unchanged. }
procedure TForm1.UpdateExpFroControls;
var
  LEn: Boolean;
  LCol: TColor;
begin
  LEn := cbExpFro.Checked;
  if LEn then
    LCol := C_COLOR_EDIT
  else
    LCol := C_COLOR_READONLY;
  edtExpK1.Enabled := LEn;
  edtExpK1.ReadOnly := not LEn;
  edtExpK1.Color := LCol;
  edtExpK2.Enabled := LEn;
  edtExpK2.ReadOnly := not LEn;
  edtExpK2.Color := LCol;
  edtExpLim.Enabled := LEn;
  edtExpLim.ReadOnly := not LEn;
  edtExpLim.Color := LCol;
end;

procedure TForm1.cbExpFroClick(Sender: TObject);
begin
  UpdateExpFroControls;
  if not FReady then
    Exit;
  if FLiveRunning and FLivePassive then
    ApplyLiveParams(cbExpFro, True)
  else if cbExpFro.Checked then
    Log('INFO', 'Exponential passive frontal resistance enabled: tau_exp = k1 * exp(-k2 * (theta - theta_lim)) ' +
      '(applies to passive frontal runs; active PID continues using linear C and k).')
  else
    Log('INFO', 'Exponential passive frontal resistance disabled (linear k frontal active for passive tests).');
end;

procedure TForm1.UpdateBodyStopControls;
begin
  edtRestit.Enabled := cbBodyStop.Checked;
  edtRestit.ReadOnly := not cbBodyStop.Checked;
  if cbBodyStop.Checked then
    edtRestit.Color := C_COLOR_EDIT
  else
    edtRestit.Color := C_COLOR_READONLY;
end;

procedure TForm1.cbBodyStopClick(Sender: TObject);
begin
  UpdateBodyStopControls;
  if not FReady then
    Exit;
  if FLiveRunning then
    ApplyLiveParams(cbBodyStop, True)
  else if cbBodyStop.Checked then
    Log('INFO', 'Frontal rigid body stop enabled at ' + Fmt(CurrentFrontalStopDeg, '0.#') +
      ' deg (restitution e is now editable).')
  else
    Log('INFO', 'Frontal rigid body stop disabled (ISS-190/191): passive frontal clearance is governed ' +
      'by C, k / exponential barrier and gravity (3D trunk boundary ' +
      Fmt(C_FRO_STOP_WIDE, '0.#') + ' deg).');
end;

{ Critically damped preset (ISS-190): sets C from Equation 1.9a for zeta = 1.0
  using the current k and arm so passive frontal release decays monotonically
  with zero negative undershoot (theta >= 0 deg) without any body stop. }
procedure TForm1.btnPasCritDampClick(Sender: TObject);
var
  LKSag, LKFro, LCSag, LCFro: Double;
  LErr: string;
begin
  if (not FLiveRunning) and (not ReadModel) then
    Exit;
  if not ReadNumberSilent(edtKSag, 'k sagittal', 0, 1.0e5, LKSag, LErr) then
    LKSag := LiteratureTargets(plSagittal, FArm).KLit;
  if not ReadNumberSilent(edtKFro, 'k frontal', 0, 1.0e5, LKFro, LErr) then
    LKFro := LiteratureTargets(plFrontal, FArm).KLit;
  LCSag := DampingForZeta(FArm, LKSag, 1.0);
  LCFro := DampingForZeta(FArm, LKFro, 1.0);
  FUpdatingLiveEdits := True;
  try
    edtCSag.Text := Fmt(LCSag);
    edtCFro.Text := Fmt(LCFro);
  finally
    FUpdatingLiveEdits := False;
  end;
  if FLiveRunning then
    ApplyLiveParams(nil, False)
  else
    Log('INFO', 'Critical damping preset applied (zeta = 1.0, zero negative undershoot without a body stop): ' +
      'C sag. = ' + Fmt(LCSag) + ' (k = ' + Fmt(LKSag) + '), C front. = ' + Fmt(LCFro) +
      ' N m s/rad (k = ' + Fmt(LKFro) + ' N m/rad).');
end;

procedure TForm1.btnPasExpDemoClick(Sender: TObject);
begin
  if (not FLiveRunning) and (not ReadModel) then
    Exit;
  FUpdatingLiveEdits := True;
  try
    cbExpFro.Checked := True;
    cbBodyStop.Checked := False;
    edtRelFro.Text := '90';
    edtCFro.Text := Fmt(C_EXP_C_DEFAULT, '0.#');
    edtExpK1.Text := Fmt(C_EXP_K1_DEFAULT, '0.#');
    edtExpK2.Text := Fmt(C_EXP_K2_DEFAULT, '0.#');
    edtExpLim.Text := Fmt(C_EXP_THETALIM_DEFAULT, '0.#');
  finally
    FUpdatingLiveEdits := False;
  end;
  UpdateExpFroControls;
  UpdateBodyStopControls;
  if FLiveRunning then
    ApplyLiveParams(nil, False)
  else
    Log('INFO', 'Exponential frontal drop preset applied: release 90 deg, C = ' + Fmt(C_EXP_C_DEFAULT, '0.#') +
      ' N m s/rad, k1 = ' + Fmt(C_EXP_K1_DEFAULT, '0.#') + ' N m, k2 = ' + Fmt(C_EXP_K2_DEFAULT, '0.#') +
      ' 1/rad, theta_lim = ' + Fmt(C_EXP_THETALIM_DEFAULT, '0.#') +
      ' deg (rigid stop off). Press Passive test front. or Start passive.');
end;

procedure TForm1.btnPasCodmanClick(Sender: TObject);
var
  LC: Double;
begin
  if (not FLiveRunning) and (not ReadModel) then
    Exit;
  LC := DampingForZeta(FArm, C_CODMAN_K, C_LOW_DAMP_ZETA);
  FUpdatingLiveEdits := True;
  try
    edtCSag.Text := Fmt(LC);
    edtKSag.Text := Fmt(C_CODMAN_K);
    edtCFro.Text := Fmt(LC);
    edtKFro.Text := Fmt(C_CODMAN_K);
    edtRestit.Text := Fmt(C_LOW_DAMP_RESTIT, '0.##');
  finally
    FUpdatingLiveEdits := False;
  end;
  if FLiveRunning then
    ApplyLiveParams(nil, False)
  else
    Log('INFO', 'Codman pendulum preset applied: k = ' + Fmt(C_CODMAN_K, '0.#') +
      ' N m/rad, zeta = ' + Fmt(C_LOW_DAMP_ZETA, '0.##') + ' (C = ' + Fmt(LC) +
      ' N m s/rad), frontal stop e = ' + Fmt(C_LOW_DAMP_RESTIT, '0.##') +
      '. Literature targets were not changed.');
end;

procedure TForm1.RunIdentify(APlane: TPlane);
var
  LSet: TSimSettings;
  LTargets: TPassiveTargets;
  LRelease, LC0, LK0, LTol, LMaxIter, LKLit, LZeta: Double;
  LRes: TIdentResult;
  LItem: TListItem;
  LI: Integer;
  LSeries: TChartSeries;
begin
  if not (ReadModel and ReadSettings(LSet) and
    ReadRelease(APlane, LRelease) and
    ReadNumber(edtC0, 'Start C', 0, 1.0e4, LC0) and ReadNumber(edtK0, 'Start k', 0, 1.0e5, LK0) and
    ReadNumber(edtTol, 'Tolerance', 1.0e-6, 0.2, LTol) and
    ReadNumber(edtMaxIter, 'Max. iterations', 1, 200, LMaxIter)) then
    Exit;
  if APlane = plSagittal then
  begin
    if not (ReadNumber(edtKLitSag, 'k_lit sagittal', 0, 1.0e4, LKLit) and
      ReadNumber(edtZetaSag, 'zeta sagittal', 0.01, 0.99, LZeta)) then
      Exit;
  end
  else if not (ReadNumber(edtKLitFro, 'k_lit frontal', 0, 1.0e4, LKLit) and
    ReadNumber(edtZetaFro, 'zeta frontal', 0.01, 0.99, LZeta)) then
    Exit;
  if Frac(LMaxIter) <> 0 then
  begin
    Fail('Max. iterations must be a whole number.');
    Exit;
  end;
  WarnLargeAngle(APlane, LRelease, 'release angle', True);
  if LZeta > 0.95 then
    Log('WARNING', 'zeta close to 1: the arm hardly swings through the rest angle, so the ' +
      'measurement of wn and zeta may fail.');
  { the passive test needs a few damped periods, independent of the PID run time }
  LSet.TEnd := Max(LSet.TEnd, 6.0);
  LTargets := LiteratureTargets(APlane, FArm);
  LTargets.KLit := LKLit;
  LTargets.ZetaLit := LZeta;
  LTargets.WnTarget := Sqrt((LKLit + FArm.GravMoment) / FArm.Io);
  IdentifyPassive(FArm, LTargets, LC0, LK0, LRelease, LTol, Round(LMaxIter), LSet, LRes);
  for LI := 0 to High(LRes.Steps) do
  begin
    LItem := lvIdent.Items.Add;
    LItem.Caption := C_PLANE_NAMES[APlane];
    LItem.SubItems.Add(IntToStr(LRes.Steps[LI].Iter));
    LItem.SubItems.Add(Fmt(LRes.Steps[LI].C));
    LItem.SubItems.Add(Fmt(LRes.Steps[LI].K));
    LItem.SubItems.Add(Fmt(LRes.Steps[LI].Wn));
    LItem.SubItems.Add(Fmt(LRes.Steps[LI].Zeta));
    LItem.SubItems.Add(Fmt(100 * LRes.Steps[LI].WnErr, '0.000'));
    LItem.SubItems.Add(Fmt(100 * LRes.Steps[LI].ZetaErr, '0.000'));
  end;
  if APlane = plSagittal then
  begin
    edtCSag.Text := Fmt(LRes.Passive.C);
    edtKSag.Text := Fmt(LRes.Passive.K);
    LSeries := serPasSag;
  end
  else
  begin
    edtCFro.Text := Fmt(LRes.Passive.C);
    edtKFro.Text := Fmt(LRes.Passive.K);
    LSeries := serPasFro;
  end;
  LSeries.Clear;
  for LI := 0 to LRes.Response.Count - 1 do
    if (LI mod Max(1, LRes.Response.Count div 3000) = 0) then
      LSeries.AddXY(LRes.Response.T[LI], LRes.Response.ThetaDeg[LI]);
  ResetChart(chtPassive);
  if Length(LRes.Steps) > 0 then
  begin
    edtWn.Text := Fmt(LRes.Steps[High(LRes.Steps)].Wn);
    edtZeta.Text := Fmt(LRes.Steps[High(LRes.Steps)].Zeta);
  end;
  if LRes.Converged then
  begin
    FPasMass[APlane] := FArm.Mass;
    FPasWarned[APlane] := False;
  end;
  if LRes.Converged then
    Log('INFO', 'Identification ' + C_PLANE_SHORT[APlane] + ' converged in ' + IntToStr(Length(LRes.Steps)) +
      ' runs: C = ' + Fmt(LRes.Passive.C) + ' N m s/rad, k = ' + Fmt(LRes.Passive.K) + ' N m/rad (target wn = ' +
      Fmt(LTargets.WnTarget) + ' rad/s, zeta = ' + Fmt(LZeta) + ').')
  else
    Warn('Identification ' + C_PLANE_SHORT[APlane] + ' did not converge (' + LRes.Reason + '). The last ' +
      'C and k are shown; try other start values or a larger tolerance.');
end;

procedure TForm1.btnIdentSagClick(Sender: TObject);
begin
  BeginWork('identification of C and k, sagittal');
  try
    RunIdentify(plSagittal);
  finally
    EndWork;
  end;
end;

procedure TForm1.btnIdentFroClick(Sender: TObject);
begin
  BeginWork('identification of C and k, frontal');
  try
    RunIdentify(plFrontal);
  finally
    EndWork;
  end;
end;

{ Tab 2: Problem 3 }

function TForm1.RunTracking(APlane: TPlane): Boolean;
var
  LSet: TSimSettings;
  LPas: TPassiveParams;
  LRef: TReference;
  LGains: TPIDGains;
  LStart: Double;
begin
  Result := False;
  if not (ReadModel and ReadSettings(LSet) and ReadPassive(APlane, LPas, True) and
    ReadReference(APlane, LRef) and ReadStartAngle(APlane, LStart) and
    ReadGains(APlane, LGains) and CheckRun(APlane, LSet, LPas, LRef)) then
    Exit;
  SimulateTracking(FArm, LPas, LRef, LGains, LSet, DefaultAdaptSettings, FRun[APlane], LStart);
  FHaveRun[APlane] := not FRun[APlane].Metrics.Diverged;
  if FRun[APlane].Metrics.Diverged then
  begin
    Fail('The ' + C_PLANE_SHORT[APlane] + ' run diverged (angle above 10000 deg). Lower the gains or ' +
      'the time step.');
    Exit;
  end;
  if LStart <> 0.0 then
    Log('INFO', C_PLANE_NAMES[APlane] + ' batch tracking started from ' + Fmt(LStart, '0.##') + ' deg.');
  ShowTracking(APlane);
  Result := True;
end;

procedure TForm1.ShowTracking(APlane: TPlane);
var
  LTarget, LReal, LTau, LErr, LRunRmse: TChartSeries;
  LRes: TTrackResult;
  LI: Integer;
  LBand, LTEnd: Double;
  LM: TTrackMetrics;
  LRMSE, LSet, LTs, LTauMax, LTauRms: TEdit;
begin
  LRes := FRun[APlane];
  LM := LRes.Metrics;
  if APlane = plSagittal then
  begin
    LTarget := serFlexTarget;
    LReal := serFlexReal;
    LTau := serTauSag;
    LErr := serErrSag;
    LRunRmse := serRmseSag;
    LRMSE := edtPRMSESag;
    LSet := edtPRMSESetSag;
    LTs := edtPTsSag;
    LTauMax := edtPTauSag;
    LTauRms := edtPTauRmsSag;
  end
  else
  begin
    LTarget := serAbdTarget;
    LReal := serAbdReal;
    LTau := serTauFro;
    LErr := serErrFro;
    LRunRmse := serRmseFro;
    LRMSE := edtPRMSEFro;
    LSet := edtPRMSESetFro;
    LTs := edtPTsFro;
    LTauMax := edtPTauFro;
    LTauRms := edtPTauRmsFro;
  end;
  LTarget.Clear;
  LReal.Clear;
  LTau.Clear;
  LErr.Clear;
  LRunRmse.Clear;
  for LI := 0 to LRes.Response.Count - 1 do
  begin
    LTarget.AddXY(LRes.Response.T[LI], LRes.Response.RefDeg[LI]);
    LReal.AddXY(LRes.Response.T[LI], LRes.Response.ThetaDeg[LI]);
    LTau.AddXY(LRes.Response.T[LI], LRes.Response.Tau[LI]);
    LErr.AddXY(LRes.Response.T[LI], LRes.Response.ErrDeg[LI]);
    { running RMSE of Equation 1.15 up to this sample }
    LRunRmse.AddXY(LRes.Response.T[LI], LRes.Response.RmseDeg[LI]);
  end;
  { settling band of Equation 1.15 }
  LBand := 0.75;
  TryStrToFloat(StringReplace(vleParams.Values[C_KEY_BAND], ',', '.', [rfReplaceAll]), LBand,
    TFormatSettings.Invariant);
  LTEnd := LRes.Response.T[LRes.Response.Count - 1];
  serBandUp.Clear;
  serBandLo.Clear;
  serBandUp.AddXY(0, LBand);
  serBandUp.AddXY(LTEnd, LBand);
  serBandLo.AddXY(0, -LBand);
  serBandLo.AddXY(LTEnd, -LBand);
  ResetChart(chtFlex);
  ResetChart(chtAbd);
  chtTorque.Title.Text.Text := 'Joint torque (PID controller output)';
  ResetChart(chtTorque);
  ResetChart(chtError);

  LRMSE.Text := Fmt(LM.RMSE);
  if LM.SettlingTime >= 0 then
  begin
    LSet.Text := Fmt(LM.RMSESettled);
    LTs.Text := Fmt(LM.SettlingTime, '0.000');
  end
  else
  begin
    LSet.Text := 'n/a';
    LTs.Text := 'none';
  end;
  LTauMax.Text := Fmt(LM.MaxAbsTau, '0.00');
  LTauRms.Text := Fmt(LM.RMSTau, '0.00');
  Log('INFO', C_PLANE_NAMES[APlane] + ' run (Kp = ' + Fmt(LRes.Gains0.Kp, '0.###') + ', Ki = ' +
    Fmt(LRes.Gains0.Ki, '0.###') + ', Kd = ' + Fmt(LRes.Gains0.Kd, '0.###') + '): RMSE = ' + Fmt(LM.RMSE) +
    ' deg, ts = ' + LTs.Text + ' s, max |tau| = ' + Fmt(LM.MaxAbsTau, '0.00') + ' N m.');
  if LM.SettlingTime < 0 then
    Log('WARNING', C_PLANE_NAMES[APlane] + ': |e| does not stay inside the settling band before the end ' +
      'of the run, so there is no settling time (a longer run or larger gains may help).');
  if LM.ContactSteps > 0 then
    Log('WARNING', C_PLANE_NAMES[APlane] + ': the arm reached the body stop near ' +
      Fmt(CurrentFrontalStopDeg, '0.#') + ' deg for ' + IntToStr(LM.ContactSteps) +
      ' step(s). Ki pulls the arm back up; raise Ki or Kp.');
  if LM.MaxAbsTauAfter > C_LARGE_TORQUE then
    Log('WARNING', C_PLANE_NAMES[APlane] + ': torque above ' + Fmt(C_LARGE_TORQUE, '0') + ' N m after ' +
      'the start, more than a shoulder usually produces in this movement.')
  else if LM.MaxAbsTau > C_LARGE_TORQUE then
    Log('INFO', C_PLANE_NAMES[APlane] + ': the torque peak of ' + Fmt(LM.MaxAbsTau, '0.0') + ' N m at ' +
      't = 0 comes from the initial error (Kp e(0)); it is the transient measured by ts.');
  ShowCriterion;
end;

procedure TForm1.ShowCriterion;
var
  LText: string;
  LPass: Boolean;
  LPlane: TPlane;
begin
  LText := '';
  LPass := True;
  for LPlane := Low(TPlane) to High(TPlane) do
    if FHaveRun[LPlane] then
    begin
      if LText <> '' then
        LText := LText + ', ';
      LText := LText + C_PLANE_SHORT[LPlane] + ' ' + Fmt(FRun[LPlane].Metrics.RMSE, '0.000');
      LPass := LPass and (FRun[LPlane].Metrics.RMSE < C_RMSE_CRITERION);
    end;
  if LText = '' then
  begin
    lblCriterion.Caption := 'Criterion RMSE < 0.75 deg: not simulated yet';
    lblCriterion.Font.Color := RGB(38, 50, 56);
  end
  else if LPass then
  begin
    lblCriterion.Caption := 'RMSE < 0.75 deg met (' + LText + ' deg)';
    lblCriterion.Font.Color := RGB(46, 125, 50);
  end
  else
  begin
    lblCriterion.Caption := 'RMSE < 0.75 deg NOT met (' + LText + ' deg)';
    lblCriterion.Font.Color := RGB(198, 40, 40);
    Log('WARNING', 'The RMSE criterion of Problem 4 is not met; raise the gains or use the ' +
      'adaptation of tab 3.');
  end;
end;

procedure TForm1.ShowPhase;
var
  LI, LN: Integer;
begin
  serPhaseTarget.Clear;
  serPhaseReal.Clear;
  serPhaseNow.Clear;
  serPPSag.Clear;
  serPPFro.Clear;
  if FHaveRun[plSagittal] then
    for LI := 0 to FRun[plSagittal].Response.Count - 1 do
      serPPSag.AddXY(FRun[plSagittal].Response.ThetaDeg[LI], FRun[plSagittal].Response.OmegaDeg[LI]);
  if FHaveRun[plFrontal] then
    for LI := 0 to FRun[plFrontal].Response.Count - 1 do
      serPPFro.AddXY(FRun[plFrontal].Response.ThetaDeg[LI], FRun[plFrontal].Response.OmegaDeg[LI]);
  if FBothRun then
  begin
    LN := Min(FRun[plSagittal].Response.Count, FRun[plFrontal].Response.Count);
    for LI := 0 to LN - 1 do
    begin
      serPhaseTarget.AddXY(FRun[plFrontal].Response.RefDeg[LI], FRun[plSagittal].Response.RefDeg[LI]);
      serPhaseReal.AddXY(FRun[plFrontal].Response.ThetaDeg[LI], FRun[plSagittal].Response.ThetaDeg[LI]);
    end;
    if LN > 0 then
      SetPhaseNow(FRun[plFrontal].Response.ThetaDeg[LN - 1], FRun[plSagittal].Response.ThetaDeg[LN - 1]);
  end;
  ResetChart(chtPhase);
  ResetChart(chtPhasePlane);
  if IsCenteredFrontal then
  begin
    ApplyCenteredPhaseAxes(chtPhase);
    ApplyCenteredPhaseAxes(chtPhasePlane);
  end;
end;

procedure TForm1.btnRunSagClick(Sender: TObject);
begin
  BeginWork('PID tracking, sagittal');
  try
    FBothRun := False;
    if RunTracking(plSagittal) then
      ShowPhase;
  finally
    EndWork;
  end;
end;

procedure TForm1.btnRunFroClick(Sender: TObject);
begin
  BeginWork('PID tracking, frontal');
  try
    FBothRun := False;
    if RunTracking(plFrontal) then
      ShowPhase;
  finally
    EndWork;
  end;
end;

procedure TForm1.btnRunBothClick(Sender: TObject);
begin
  BeginWork('PID tracking, both planes');
  try
    FBothRun := False;
    if RunTracking(plSagittal) and RunTracking(plFrontal) then
    begin
      FBothRun := True;
      FAnimIndex := FRun[plSagittal].Response.Count - 1;
      FViewMode := vmReplay;
      Log('INFO', 'Sag-Front run ready: tab 4 shows the transversal phase angle; Replay batch run ' +
        'plays it on the 3D arm.');
    end;
    ShowPhase;
    RenderView;
  finally
    EndWork;
  end;
end;

procedure TForm1.btnGridClick(Sender: TObject);
var
  LSet: TSimSettings;
  LPas: TPassiveParams;
  LRef: TReference;
  LGrid: TGridResult;
  LPlane: TPlane;
begin
  if not (ReadModel and ReadSettings(LSet)) then
    Exit;
  if LSet.TEnd / LSet.Dt > 100000 then
  begin
    Fail('The grid simulates 140 runs per plane; use at most 100000 steps per run (for example ' +
      'dt = 1 ms and 100 s).');
    Exit;
  end;
  BeginWork('grid search of Kp, Ki, Kd');
  try
    for LPlane := Low(TPlane) to High(TPlane) do
    begin
      if not (ReadPassive(LPlane, LPas, True) and ReadReference(LPlane, LRef) and
        CheckRun(LPlane, LSet, LPas, LRef)) then
        Exit;
      GridSearchGains(FArm, LPas, LRef, LSet, [2, 5, 10, 15, 20, 30, 40], [0, 5, 10, 20, 40],
        [0.1, 0.25, 0.5, 1.0], LGrid);
      ShowGains(LPlane, LGrid.Best);
      if LGrid.Found then
        Log('INFO', 'Grid ' + C_PLANE_SHORT[LPlane] + ': ' + IntToStr(LGrid.Passing) + ' of ' +
          IntToStr(LGrid.Evaluated) + ' gain sets meet RMSE < 0.75 deg, settle and never touch the ' +
          'body; lowest peak torque: Kp = ' +
          Fmt(LGrid.Best.Kp, '0.##') + ', Ki = ' + Fmt(LGrid.Best.Ki, '0.##') + ', Kd = ' +
          Fmt(LGrid.Best.Kd, '0.##') + ' (RMSE ' + Fmt(LGrid.BestMetrics.RMSE) + ' deg, max |tau| ' +
          Fmt(LGrid.BestMetrics.MaxAbsTau, '0.0') + ' N m).')
      else
        Warn('Grid ' + C_PLANE_SHORT[LPlane] + ': no gain set of the grid meets the criterion; the set with ' +
          'the lowest RMSE (' + Fmt(LGrid.BestMetrics.RMSE) + ' deg) is shown.');
    end;
    btnRunBothClick(nil);
  finally
    EndWork;
  end;
end;

procedure TForm1.btnDefaultsClick(Sender: TObject);
begin
  ShowGains(plSagittal, DefaultGains(plSagittal));
  ShowGains(plFrontal, DefaultGains(plFrontal));
  Log('INFO', 'Default gains restored (grid search result for the Dempster arm).');
end;

{ Tab 3: Problem 4 }

procedure TForm1.btnSweepClick(Sender: TObject);
var
  LText: string;
  LParts: TArray<string>;
  LFreqs: TArray<Double>;
  LPart: string;
  LF: Double;
  LSet: TSimSettings;
  LPas: TPassiveParams;
  LRef: TReference;
  LGains: TPIDGains;
  LRes: TTrackResult;
  LPlane: TPlane;
  LSeries: TChartSeries;
  LI: Integer;
begin
  { Text is a TCaption, a distinct string type without the string helper,
    so it is copied to a string first (E2018 of the first build, ISS-077) }
  LText := edtFreqList.Text;
  LParts := LText.Split([',', ';', ' '], TStringSplitOptions.ExcludeEmpty);
  SetLength(LFreqs, 0);
  for LPart in LParts do
  begin
    if not TryStrToFloat(Trim(LPart), LF, TFormatSettings.Invariant) or (LF <= 0) or (LF > 5) then
    begin
      Fail('"' + LPart + '" is not a frequency between 0 and 5 Hz (use a point as decimal separator ' +
        'and commas between values).');
      Exit;
    end;
    LFreqs := LFreqs + [LF];
  end;
  if Length(LFreqs) = 0 then
  begin
    Fail('Enter at least one frequency.');
    Exit;
  end;
  if Length(LFreqs) > 20 then
  begin
    Fail('At most 20 frequencies per sweep.');
    Exit;
  end;
  if not (ReadModel and ReadSettings(LSet)) then
    Exit;
  if 1.0 / (MaxValue(LFreqs) * LSet.Dt) < C_MIN_STEPS_PER_CYCLE then
  begin
    Fail('dt is too coarse for ' + Fmt(MaxValue(LFreqs), '0.###') + ' Hz (fewer than ' +
      IntToStr(C_MIN_STEPS_PER_CYCLE) + ' steps per cycle).');
    Exit;
  end;
  BeginWork('speed sweep');
  try
    serSweepSag.Clear;
    serSweepFro.Clear;
    serSweepLimit.Clear;
    for LPlane := Low(TPlane) to High(TPlane) do
    begin
      if not (ReadPassive(LPlane, LPas, True) and ReadReference(LPlane, LRef) and ReadGains(LPlane, LGains)) then
        Exit;
      if LPlane = plSagittal then
        LSeries := serSweepSag
      else
        LSeries := serSweepFro;
      for LI := 0 to High(LFreqs) do
      begin
        LRef.FrequencyHz := LFreqs[LI];
        SimulateTracking(FArm, LPas, LRef, LGains, LSet, DefaultAdaptSettings, LRes, 0.0);
        if LRes.Metrics.Diverged then
        begin
          Log('WARNING', C_PLANE_NAMES[LPlane] + ' f = ' + Fmt(LFreqs[LI], '0.###') + ' Hz diverged.');
          Continue;
        end;
        LSeries.AddXY(LFreqs[LI], LRes.Metrics.RMSE);
        if LRes.Metrics.SettlingTime >= 0 then
          Log('INFO', C_PLANE_NAMES[LPlane] + ' f = ' + Fmt(LFreqs[LI], '0.###') + ' Hz (peak ' +
            Fmt(ReferencePeakVelocity(LRef), '0.0') + ' deg/s): RMSE = ' + Fmt(LRes.Metrics.RMSE) +
            ' deg, ts = ' + Fmt(LRes.Metrics.SettlingTime, '0.000') + ' s.')
        else
          Log('INFO', C_PLANE_NAMES[LPlane] + ' f = ' + Fmt(LFreqs[LI], '0.###') + ' Hz (peak ' +
            Fmt(ReferencePeakVelocity(LRef), '0.0') + ' deg/s): RMSE = ' + Fmt(LRes.Metrics.RMSE) +
            ' deg, no settling time.');
        if LRes.Metrics.RMSE >= C_RMSE_CRITERION then
          Log('WARNING', C_PLANE_NAMES[LPlane] + ' f = ' + Fmt(LFreqs[LI], '0.###') + ' Hz misses the ' +
            'criterion with fixed gains: a case for the adaptation.');
      end;
    end;
    serSweepLimit.AddXY(MinValue(LFreqs), C_RMSE_CRITERION);
    serSweepLimit.AddXY(MaxValue(LFreqs), C_RMSE_CRITERION);
    ResetChart(chtSweep);
  finally
    EndWork;
  end;
end;

procedure TForm1.RunAdapt(APlane: TPlane);
var
  LSet: TSimSettings;
  LPas: TPassiveParams;
  LRef: TReference;
  LGains: TPIDGains;
  LAd: TAdaptSettings;
  LFreq, LTime: Double;
  LRes: TTrackResult;
  LI: Integer;
  LHitMax: Boolean;
  LCyc, LKp, LKi, LKd, LTgt, LReal: TChartSeries;
begin
  if not (ReadModel and ReadSettings(LSet) and ReadPassive(APlane, LPas, True) and
    ReadReference(APlane, LRef) and ReadGains(APlane, LGains)) then
    Exit;
  if not (ReadNumber(edtAdFreq, 'Test frequency (Hz)', 0.01, 5, LFreq) and
    ReadNumber(edtAdTime, 'Run time (s)', 1, 600, LTime) and ReadAdapt(LAd)) then
    Exit;
  if LTime * LFreq < 2 then
  begin
    Fail('The run must contain at least two reference cycles (run time x frequency >= 2).');
    Exit;
  end;
  if LTime / LSet.Dt > C_MAX_STEPS then
  begin
    Fail('Too many steps for the adaptation run: shorten the run time or increase dt.');
    Exit;
  end;
  if (LGains.Kp > LAd.GainMax.Kp) or (LGains.Ki > LAd.GainMax.Ki) or (LGains.Kd > LAd.GainMax.Kd) then
    Log('WARNING', 'A start gain lies above its upper bound; it is cut to the bound at the first update.');
  if 1.0 / (LFreq * LSet.Dt) < C_MIN_STEPS_PER_CYCLE then
  begin
    Fail('dt is too coarse for the test frequency (fewer than ' + IntToStr(C_MIN_STEPS_PER_CYCLE) +
      ' steps per cycle).');
    Exit;
  end;
  LRef.FrequencyHz := LFreq;
  LSet.TEnd := LTime;
  SimulateTracking(FArm, LPas, LRef, LGains, LSet, LAd, LRes, 0.0);
  if LRes.Metrics.Diverged then
  begin
    Fail('The adaptation run diverged; lower the learning rates or the upper bounds.');
    Exit;
  end;
  if APlane = plSagittal then
  begin
    LCyc := serCycleSag;
    LKp := serGainKpSag;
    LKi := serGainKiSag;
    LKd := serGainKdSag;
    LTgt := serAdTargetSag;
    LReal := serAdRealSag;
  end
  else
  begin
    LCyc := serCycleFro;
    LKp := serGainKpFro;
    LKi := serGainKiFro;
    LKd := serGainKdFro;
    LTgt := serAdTargetFro;
    LReal := serAdRealFro;
  end;
  { a batch adaptation shows one plane; the series of the other plane are emptied }
  ClearChart(chtCycle);
  ClearChart(chtGains);
  ClearChart(chtAdaptTrack);
  for LI := 0 to High(LRes.Cycles) do
  begin
    LCyc.AddXY(LRes.Cycles[LI].Cycle, LRes.Cycles[LI].RMSE);
    LKp.AddXY(LRes.Cycles[LI].Cycle, LRes.Cycles[LI].Gains.Kp);
    LKi.AddXY(LRes.Cycles[LI].Cycle, LRes.Cycles[LI].Gains.Ki);
    LKd.AddXY(LRes.Cycles[LI].Cycle, LRes.Cycles[LI].Gains.Kd);
  end;
  if Length(LRes.Cycles) > 0 then
  begin
    serCycleLimit.AddXY(0, C_RMSE_CRITERION);
    serCycleLimit.AddXY(LRes.Cycles[High(LRes.Cycles)].Cycle, C_RMSE_CRITERION);
    edtAdFirst.Text := Fmt(LRes.Cycles[0].RMSE);
    edtAdLast.Text := Fmt(LRes.Cycles[High(LRes.Cycles)].RMSE);
  end;
  for LI := 0 to LRes.Response.Count - 1 do
  begin
    LTgt.AddXY(LRes.Response.T[LI], LRes.Response.RefDeg[LI]);
    LReal.AddXY(LRes.Response.T[LI], LRes.Response.ThetaDeg[LI]);
  end;
  edtAdKp.Text := Fmt(LRes.GainsEnd.Kp);
  edtAdKi.Text := Fmt(LRes.GainsEnd.Ki);
  edtAdKd.Text := Fmt(LRes.GainsEnd.Kd);
  FAdaptGains := LRes.GainsEnd;
  FAdaptPlane := APlane;
  FHaveAdapt := True;
  Log('INFO', 'Adaptation ' + C_PLANE_SHORT[APlane] + ' at ' + Fmt(LFreq, '0.###') + ' Hz: Kp ' +
    Fmt(LGains.Kp, '0.###') + ' -> ' + Fmt(LRes.GainsEnd.Kp, '0.###') + ', Ki ' + Fmt(LGains.Ki, '0.###') +
    ' -> ' + Fmt(LRes.GainsEnd.Ki, '0.###') + ', Kd ' + Fmt(LGains.Kd, '0.###') + ' -> ' +
    Fmt(LRes.GainsEnd.Kd, '0.###') + '; cycle RMSE ' + edtAdFirst.Text + ' -> ' + edtAdLast.Text + ' deg.');
  LHitMax := (LRes.GainsEnd.Kp >= LAd.GainMax.Kp) or (LRes.GainsEnd.Ki >= LAd.GainMax.Ki) or
    (LRes.GainsEnd.Kd >= LAd.GainMax.Kd);
  if LHitMax then
    Log('WARNING', 'A gain reached its upper bound. The gradient rule lets Kp grow without limit ' +
      '(ISS-066); the bound, not the rule, stopped it.');
  if (Length(LRes.Cycles) > 0) and (LRes.Cycles[High(LRes.Cycles)].RMSE >= C_RMSE_CRITERION) then
    Log('WARNING', 'The last cycle still misses RMSE < 0.75 deg; run longer or raise the learning rates.');
end;

procedure TForm1.btnAdaptSagClick(Sender: TObject);
begin
  BeginWork('adaptation, sagittal');
  try
    RunAdapt(plSagittal);
  finally
    EndWork;
  end;
end;

procedure TForm1.btnAdaptFroClick(Sender: TObject);
begin
  BeginWork('adaptation, frontal');
  try
    RunAdapt(plFrontal);
  finally
    EndWork;
  end;
end;

procedure TForm1.btnUseAdaptedClick(Sender: TObject);
begin
  if not FHaveAdapt then
  begin
    Warn('Run an adaptation first.');
    Exit;
  end;
  ShowGains(FAdaptPlane, FAdaptGains);
  if FAdaptPlane = plSagittal then
    edtFreqSag.Text := edtAdFreq.Text
  else
    edtFreqFro.Text := edtAdFreq.Text;
  UpdatePeakSpeed;
  Log('INFO', 'Adapted ' + C_PLANE_SHORT[FAdaptPlane] + ' gains and frequency copied to the ' +
    'PID tab.');
end;

{ 3D view (root column) }

procedure TForm1.GLPaint(Sender: TObject);
begin
  RenderView;
end;

{ The arm of the real-time run, of the replay of the last batch run or at
  rest, with the camera of the track bars. }
procedure TForm1.RenderView;
var
  LScene: TArmScene;
  LI: Integer;
  LHave: Boolean;
  LText: string;
begin
  if (FView = nil) or not pnlGL.HandleAllocated or not pnlGL.Showing then
    Exit;
  LScene := DefaultArmScene;
  LScene.ShowPlanes := cbShowPlanes.Checked;
  LScene.ShowLabels := cbShowLabels.Checked;
  LScene.TransparentBody := cbTransparentBody.Checked;
  LScene.ShowTarget := False;
  case FViewMode of
    vmLive:
      begin
        LScene.FlexDeg := FLiveLast[plSagittal].ThetaDeg;
        LScene.AbdDeg := FLiveLast[plFrontal].ThetaDeg;
        LScene.TargetFlexDeg := FLiveLast[plSagittal].RefDeg;
        LScene.TargetAbdDeg := FLiveLast[plFrontal].RefDeg;
        LScene.ShowTarget := cbShowTarget.Checked;
        if FLivePassive then
          LText := 'Passive release'
        else
          LText := 'Active run';
        if FLiveRunning then
          LScene.Caption := LText + ', ' + LivePlaneText + ': t = ' + Fmt(FLiveLast[plSagittal].T, '0.00') +
            ' s (Stop ends the run)'
        else
          LScene.Caption := LText + ' stopped at t = ' + Fmt(FLiveLast[plSagittal].T, '0.00') + ' s';
        LScene.Info := lblLiveInfo.Caption;
      end;
    vmReplay:
      begin
        LHave := False;
        if FHaveRun[plSagittal] and (FRun[plSagittal].Response.Count > 0) then
        begin
          LI := EnsureRange(FAnimIndex, 0, FRun[plSagittal].Response.Count - 1);
          LScene.FlexDeg := FRun[plSagittal].Response.ThetaDeg[LI];
          LScene.TargetFlexDeg := FRun[plSagittal].Response.RefDeg[LI];
          LScene.Caption := 'Replay of the last batch run: t = ' + Fmt(FRun[plSagittal].Response.T[LI], '0.00') + ' s';
          LHave := True;
        end;
        if FHaveRun[plFrontal] and (FRun[plFrontal].Response.Count > 0) then
        begin
          LI := EnsureRange(FAnimIndex, 0, FRun[plFrontal].Response.Count - 1);
          LScene.AbdDeg := FRun[plFrontal].Response.ThetaDeg[LI];
          LScene.TargetAbdDeg := FRun[plFrontal].Response.RefDeg[LI];
          LScene.Caption := 'Replay of the last batch run: t = ' + Fmt(FRun[plFrontal].Response.T[LI], '0.00') + ' s';
          LHave := True;
        end;
        LScene.ShowTarget := LHave and cbShowTarget.Checked;
        if not LHave then
          LScene.Caption := 'No batch run to replay';
      end;
  else
    LScene.Caption := 'Arm at rest. Choose the planes, then Start active or Start passive (real time until Stop).';
  end;
  FView.Yaw := tbYaw.Position;
  FView.Pitch := tbPitch.Position;
  FView.Distance := tbZoom.Position;
  if not FView.Render(pnlGL.Handle, pnlGL.ClientWidth, pnlGL.ClientHeight, LScene) and
    (FView.LastError <> '') and not FGLWarned then
  begin
    FGLWarned := True;
    Log('WARNING', '3D view: ' + FView.LastError);
  end;
end;

procedure TForm1.btnPlayClick(Sender: TObject);
var
  LN: Integer;
begin
  if FLiveRunning then
    Exit;
  if not (FHaveRun[plSagittal] or FHaveRun[plFrontal]) then
  begin
    Warn('Nothing to replay: press Sag-Front (or Sagittal or Frontal) on the PID tab first.');
    Exit;
  end;
  if not FBothRun then
    Log('INFO', 'Only one plane was simulated last; the other plane stays at 0 deg in the view.')
  else
  begin
    { Draw transversal plane angle progressively in real time alongside the 3D arm (ISS-192). }
    LN := Min(FRun[plSagittal].Response.Count, FRun[plFrontal].Response.Count);
    serPhaseReal.Clear;
    serPhaseNow.Clear;
    FReplayPlotted := -1;
    if LN > 0 then
    begin
      serPhaseReal.AddXY(FRun[plFrontal].Response.ThetaDeg[0], FRun[plSagittal].Response.ThetaDeg[0]);
      SetPhaseNow(FRun[plFrontal].Response.ThetaDeg[0], FRun[plSagittal].Response.ThetaDeg[0]);
      FReplayPlotted := 0;
    end;
    chtPhase.Invalidate;
  end;
  FViewMode := vmReplay;
  FAnimIndex := 0;
  tmrAnim.Enabled := True;
end;

procedure TForm1.btnPauseClick(Sender: TObject);
begin
  tmrAnim.Enabled := False;
end;

procedure TForm1.tmrAnimTimer(Sender: TObject);
var
  LCount, LStep, LI, LLimit: Integer;
  LResp: TResponse;
begin
  if FHaveRun[plSagittal] then
    LResp := FRun[plSagittal].Response
  else if FHaveRun[plFrontal] then
    LResp := FRun[plFrontal].Response
  else
  begin
    tmrAnim.Enabled := False;
    Exit;
  end;
  LCount := LResp.Count;
  if LCount < 2 then
  begin
    tmrAnim.Enabled := False;
    Exit;
  end;
  { real-time playback: advance by the samples of one timer interval }
  LStep := Max(1, Round(tmrAnim.Interval / 1000.0 / (LResp.T[1] - LResp.T[0])));
  Inc(FAnimIndex, LStep);
  if FAnimIndex >= LCount then
  begin
    FAnimIndex := LCount - 1;
    tmrAnim.Enabled := False;
  end;
  if FBothRun then
  begin
    LLimit := Min(FAnimIndex, Min(FRun[plSagittal].Response.Count, FRun[plFrontal].Response.Count) - 1);
    if LLimit > FReplayPlotted then
    begin
      chtPhase.AutoRepaint := False;
      try
        for LI := FReplayPlotted + 1 to LLimit do
          serPhaseReal.AddXY(FRun[plFrontal].Response.ThetaDeg[LI], FRun[plSagittal].Response.ThetaDeg[LI]);
        SetPhaseNow(FRun[plFrontal].Response.ThetaDeg[LLimit], FRun[plSagittal].Response.ThetaDeg[LLimit]);
        FReplayPlotted := LLimit;
      finally
        chtPhase.AutoRepaint := True;
        chtPhase.Invalidate;
      end;
    end;
  end;
  lblLiveTime.Caption := 'Replay of the last batch run: t = ' + Fmt(LResp.T[FAnimIndex], '0.000') + ' s';
  RenderView;
end;

procedure TForm1.btnCamResetClick(Sender: TObject);
begin
  FUpdatingCamera := True;
  try
    tbYaw.Position := 35;
    tbPitch.Position := 15;
    tbZoom.Position := 235;
  finally
    FUpdatingCamera := False;
  end;
  RenderView;
end;

procedure TForm1.CameraChange(Sender: TObject);
begin
  if not FUpdatingCamera then
    RenderView;
end;

procedure TForm1.pnlGLMouseDown(Sender: TObject; Button: TMouseButton; Shift: TShiftState;
  X, Y: Integer);
begin
  if Button <> mbLeft then
    Exit;
  FDragging := True;
  FDragStart := Point(X, Y);
  FDragYaw := tbYaw.Position;
  FDragPitch := tbPitch.Position;
end;

procedure TForm1.pnlGLMouseMove(Sender: TObject; Shift: TShiftState; X, Y: Integer);
begin
  if not FDragging then
    Exit;
  FUpdatingCamera := True;
  try
    tbYaw.Position := EnsureRange(FDragYaw + (X - FDragStart.X) div 2, tbYaw.Min, tbYaw.Max);
    tbPitch.Position := EnsureRange(FDragPitch + (Y - FDragStart.Y) div 2, tbPitch.Min, tbPitch.Max);
  finally
    FUpdatingCamera := False;
  end;
  RenderView;
end;

procedure TForm1.pnlGLMouseUp(Sender: TObject; Button: TMouseButton; Shift: TShiftState;
  X, Y: Integer);
begin
  FDragging := False;
end;

procedure TForm1.pnlGLResize(Sender: TObject);
begin
  RenderView;
end;

procedure TForm1.PageControl1Change(Sender: TObject);
begin
  { the 3D view stays visible on every tab; only the status line changes }
  SetStatus('Tab: ' + PageControl1.ActivePage.Caption);
end;

{ Buttons that may be pressed now: during a batch computation only EXIT
  and CLEAR; during the real-time run (active or passive) Stop, the
  camera reset, the equation sheet, the reference figures and the exports;
  otherwise everything but Stop. }
procedure TForm1.UpdateButtons;
var
  LI: Integer;
  LBtn: TPanel;
  LOn: Boolean;
begin
  for LI := 0 to ComponentCount - 1 do
    if (Components[LI] is TPanel) and TPanel(Components[LI]).IsButton then
    begin
      LBtn := TPanel(Components[LI]);
      if (LBtn = btnExit) or (LBtn = btnClear) then
        LOn := True
      else if FBusyDepth > 0 then
        LOn := False
      else if FLiveRunning then
        LOn := (LBtn = btnLiveStop) or (LBtn = btnLiveApply) or (LBtn = btnPasLowDamp) or
          (LBtn = btnPasLitDef) or (LBtn = btnPasCodman) or (LBtn = btnPasCritDamp) or
          (LBtn = btnPasExpDemo) or
          (LBtn = btnCamReset) or (LBtn = btnEquations) or (LBtn = btnRefFigures) or
          (LBtn = btnExportCSV) or (LBtn = btnExportPNG)
      else
        LOn := (LBtn <> btnLiveStop) and (LBtn <> btnLiveApply);
      if LBtn.Enabled <> LOn then
        LBtn.Enabled := LOn;
    end;
  { the plane choice and the adaptation switch are read at Start }
  rgLivePlane.Enabled := not FLiveRunning;
  cbLiveAdapt.Enabled := not FLiveRunning;
end;

{ A zoom or a pan by the user stops the automatic scrolling of a chart
  during the real-time run; a double click gives it back. }
procedure TForm1.ChartUserView(Sender: TObject);
begin
  if Sender is TChart then
    TChart(Sender).FUserView := True;
end;

procedure TForm1.ViewOptionClick(Sender: TObject);
begin
  RenderView;
end;

{ Learning rates, bounds and update mode of the adaptation card (tab 3). }
function TForm1.ReadAdapt(out AAdapt: TAdaptSettings): Boolean;
begin
  AAdapt := DefaultAdaptSettings;
  Result := ReadNumber(edtEtaKp, 'eta Kp', 0, 1.0e4, AAdapt.EtaKp) and
    ReadNumber(edtEtaKi, 'eta Ki', 0, 1.0e4, AAdapt.EtaKi) and
    ReadNumber(edtEtaKd, 'eta Kd', 0, 1.0e3, AAdapt.EtaKd) and
    ReadNumber(edtKpMax, 'Kp max', 0, 1.0e5, AAdapt.GainMax.Kp) and
    ReadNumber(edtKiMax, 'Ki max', 0, 1.0e5, AAdapt.GainMax.Ki) and
    ReadNumber(edtKdMax, 'Kd max', 0, 1.0e4, AAdapt.GainMax.Kd) and
    ReadNumber(edtStopRMSE, 'Freeze below', 0, 100, AAdapt.StopRMSE);
  if not Result then
    Exit;
  if (AAdapt.EtaKp = 0) and (AAdapt.EtaKi = 0) and (AAdapt.EtaKd = 0) then
    Log('WARNING', 'All learning rates are 0: the gains stay fixed.');
  if rgAdaptMode.ItemIndex = 1 then
    AAdapt.Mode := amPerSample
  else
    AAdapt.Mode := amPerCycle;
end;

{ Real-time run (root column) }

{ The charts that the real-time run fills, emptied and set to the full view. }
procedure TForm1.ClearLiveCharts;
var
  LChart: TChart;
begin
  for LChart in TArray<TChart>.Create(chtFlex, chtAbd, chtTorque, chtError, chtCycle, chtGains,
    chtAdaptTrack, chtPhase, chtPhasePlane) do
    ClearChart(LChart);
  if FLivePassive then
  begin
    ClearChart(chtPassive);
    ClearChart(chtPasTorque);
  end;
end;

procedure TForm1.btnLiveStartClick(Sender: TObject);
begin
  StartLive(False);
end;

procedure TForm1.btnLivePassiveClick(Sender: TObject);
begin
  StartLive(True);
end;

{ Real-time run until Stop in the plane or planes chosen in rgLivePlane
  (sagittal only, frontal only or both). Active (APassive False): the PID
  of tab 2 tracks the reference (Problem 3), adapted with the settings of
  tab 3 if the check box is on (Problem 4). Passive (APassive True): the
  arm is released from the release angle of tab 1 with no torque and
  returns to the rest angle through the passive damping and stiffness of
  Equation 1.8 (Problem 2). Both modes step the same TTrackStepper; a plane
  that is not chosen gets no stepper and its arm stays at rest. }
procedure TForm1.StartLive(APassive: Boolean);
var
  LSet: TSimSettings;
  LPas: array[TPlane] of TPassiveParams;
  LRef: array[TPlane] of TReference;
  LGains: array[TPlane] of TPIDGains;
  LAd: TAdaptSettings;
  LPlane: TPlane;
  LPlanes: set of TPlane;
  LInitDeg: array[TPlane] of Double;
  LInitInfo: string;
begin
  if FLiveRunning or (FBusyDepth > 0) then
    Exit;
  tmrAnim.Enabled := False;
  case rgLivePlane.ItemIndex of
    0:
      LPlanes := [plSagittal];
    1:
      LPlanes := [plFrontal];
  else
    LPlanes := [plSagittal, plFrontal];
  end;
  if not (ReadModel and ReadSettings(LSet)) then
    Exit;
  { the run lasts until Stop; the simulation time only enters the checks }
  LSet.TEnd := 1.0e6;
  LInitDeg[plSagittal] := 0.0;
  LInitDeg[plFrontal] := 0.0;
  LAd := DefaultAdaptSettings;
  if APassive then
  begin
    for LPlane in LPlanes do
    begin
      if not (ReadRelease(LPlane, LInitDeg[LPlane]) and ReadPassive(LPlane, LPas[LPlane], False)) then
        Exit;
      WarnLargeAngle(LPlane, LInitDeg[LPlane], 'release angle', False);
      { reference and gains are not used in the passive mode }
      LRef[LPlane] := DefaultReference(LPlane);
      LGains[LPlane] := DefaultGains(LPlane);
    end;
    LAd.Mode := amNone;
  end
  else
  begin
    for LPlane in LPlanes do
      if not (ReadPassive(LPlane, LPas[LPlane], True) and ReadReference(LPlane, LRef[LPlane]) and
        ReadStartAngle(LPlane, LInitDeg[LPlane]) and ReadGains(LPlane, LGains[LPlane]) and
        CheckRun(LPlane, LSet, LPas[LPlane], LRef[LPlane])) then
        Exit;
    if cbLiveAdapt.Checked and not ReadAdapt(LAd) then
      Exit;
  end;
  FLivePassive := APassive;
  FLivePlanes := LPlanes;
  FLiveAdapt := (not APassive) and cbLiveAdapt.Checked;
  FLastLiveWarn := '';
  if LSet.Dt < 2.0e-4 then
    Log('WARNING', 'dt = ' + Fmt(LSet.Dt, '0.#####') + ' s: the computer may not keep up with the ' +
      'clock; the run then slows down instead of skipping time.');
  ClearLiveCharts;
  if APassive then
    chtTorque.Title.Text.Text := 'Passive joint torque (active tau = 0; showing passive resistance)'
  else
    chtTorque.Title.Text.Text := 'Joint torque (PID controller output)';
  if (not APassive) and (LPlanes = [plSagittal, plFrontal]) then
  begin
    ApplyLivePhaseAxes(LRef[plSagittal], LRef[plFrontal]);
    SetPhaseNow(LInitDeg[plFrontal], LInitDeg[plSagittal]);
  end;
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    FreeAndNil(FLive[LPlane]);
    { a plane that is not chosen stays at rest (angle 0, no torque) }
    FLiveLast[LPlane] := Default(TTrackSample);
    FLiveSetSum[LPlane] := 0.0;
    FLiveSetN[LPlane] := 0;
    FLiveMinThetaDeg[LPlane] := LInitDeg[LPlane];
    if not (LPlane in LPlanes) then
      Continue;
    FLiveStartGains[LPlane] := LGains[LPlane];
    FLive[LPlane] := TTrackStepper.Create(FArm, LPas[LPlane], LRef[LPlane], LGains[LPlane], LSet, LAd,
      LInitDeg[LPlane]);
    if APassive then
    begin
      FLive[LPlane].SetPassive(LInitDeg[LPlane]);
      FLiveLast[LPlane].ThetaDeg := LInitDeg[LPlane];
      FLiveLast[LPlane].RefDeg := LPas[LPlane].Theta0Deg;
    end
    else
    begin
      FLiveLast[LPlane].ThetaDeg := LInitDeg[LPlane];
      FLiveLast[LPlane].RefDeg := ReferenceDeg(LRef[LPlane], 0.0);
      FLiveLast[LPlane].Gains := LGains[LPlane];
    end;
  end;
  if FLiveAdapt then
    SetGainEditsLocked(True);
  FLiveDt := LSet.Dt;
  FLiveBand := LSet.SettleBandDeg;
  FLiveStride := Max(1, Round(C_LIVE_POINT_DT / LSet.Dt));
  FLiveStep := 0;
  FLiveSkew := 0.0;
  FLiveTicks := 0;
  FLiveRunning := True;
  FViewMode := vmLive;
  FLiveWatch := TStopwatch.StartNew;
  UpdateButtons;
  tmrLive.Enabled := True;
  LInitInfo := '';
  for LPlane in LPlanes do
  begin
    if LInitInfo <> '' then
      LInitInfo := LInitInfo + ', ';
    LInitInfo := LInitInfo + C_PLANE_SHORT[LPlane] + ' ' + Fmt(LInitDeg[LPlane], '0.##') + ' deg';
  end;
  if APassive then
    Log('INFO', 'Passive real-time run started (' + LivePlaneText + ', release ' + LInitInfo +
      '). C, k and e can be edited live (Enter, leave box, Apply live, or presets). Press Stop to end it.')
  else if FLiveAdapt then
    Log('INFO', 'Active real-time run started (' + LivePlaneText + ', start ' + LInitInfo +
      ') with adaptation (' + rgAdaptMode.Items[rgAdaptMode.ItemIndex] +
      '). PID gain boxes are locked and show live adapted gains; C, k, e, A and f are live editable.')
  else
    Log('INFO', 'Active real-time run started (' + LivePlaneText + ', start ' + LInitInfo +
      '). C, k, e, A, f and PID gains can be edited live (Enter, leave box, or Apply live). Press Stop to end it.');
end;

function TForm1.LivePlaneText: string;
begin
  if FLivePlanes = [plSagittal] then
    Result := 'sagittal plane only'
  else if FLivePlanes = [plFrontal] then
    Result := 'frontal plane only'
  else
    Result := 'both planes';
end;

procedure TForm1.btnLiveStopClick(Sender: TObject);
begin
  StopLive('Stop pressed');
end;

procedure TForm1.StopLive(const AReason: string);
var
  LPlane: TPlane;
  LText, LMode: string;
begin
  if not FLiveRunning then
    Exit;
  tmrLive.Enabled := False;
  FLiveRunning := False;
  ShowLivePerformance;
  LText := '';
  for LPlane := Low(TPlane) to High(TPlane) do
    if FLive[LPlane] <> nil then
    begin
      if FLivePassive then
      begin
        LText := LText + ' ' + C_PLANE_NAMES[LPlane] + ': angle ' + Fmt(FLiveLast[LPlane].ThetaDeg, '0.000') +
          ' deg';
        if FLive[LPlane].LastOutsideBand < 0 then
          LText := LText + ', inside the band from the start'
        else if FLiveSetN[LPlane] > 0 then
          LText := LText + ', inside the band since t = ' + Fmt(FLive[LPlane].LastOutsideBand + FLiveDt, '0.000') +
            ' s'
        else
          LText := LText + ', not yet inside the band';
      end
      else
      begin
        LText := LText + ' ' + C_PLANE_NAMES[LPlane] + ': RMSE ' + Fmt(FLive[LPlane].RunningRMSE) +
          ' deg, max |tau| ' + Fmt(FLive[LPlane].MaxAbsTau, '0.00') + ' N m';
        if FLiveAdapt then
          LText := LText + ', end gains Kp ' + Fmt(FLive[LPlane].Gains.Kp, '0.###') + ', Ki ' +
            Fmt(FLive[LPlane].Gains.Ki, '0.###') + ', Kd ' + Fmt(FLive[LPlane].Gains.Kd, '0.###');
      end;
      if FLive[LPlane].Contacts > 0 then
        LText := LText + ', ' + IntToStr(FLive[LPlane].Contacts) + ' step(s) on the body stop'
      else if (LPlane = plFrontal) and (not FLive[LPlane].PassiveParams.HasStop) then
        LText := LText + ', min ' + Fmt(FLiveMinThetaDeg[plFrontal], '0.00') + ' deg (no stop)';
      LText := LText + '.';
    end;
  if FLivePassive then
    LMode := 'Passive real-time run (' + LivePlaneText + ')'
  else
    LMode := 'Active real-time run (' + LivePlaneText + ')';
  Log('INFO', LMode + ' stopped (' + AReason + ') at t = ' + Fmt(FLiveLast[plSagittal].T, '0.000') +
    ' s.' + LText);
  if (FLive[plFrontal] <> nil) and (not FLive[plFrontal].PassiveParams.HasStop) and
    (FLiveMinThetaDeg[plFrontal] < C_FRO_STOP_WIDE) then
    Log('WARNING', 'Frontal run without body stop reached ' + Fmt(FLiveMinThetaDeg[plFrontal], '0.00') +
      ' deg (< ' + Fmt(C_FRO_STOP_WIDE, '0.#') + ' deg 3D trunk boundary). Raise C, k1, or k2 ' +
      'to prevent trunk penetration.');
  if FLiveAdapt then
  begin
    SetGainEditsLocked(False);
    FUpdatingLiveEdits := True;
    try
      for LPlane in FLivePlanes do
        ShowGains(LPlane, FLiveStartGains[LPlane]);
    finally
      FUpdatingLiveEdits := False;
    end;
  end;
  for LPlane := Low(TPlane) to High(TPlane) do
    FreeAndNil(FLive[LPlane]);
  lblLiveTime.Caption := LMode + ': stopped at t = ' + Fmt(FLiveLast[plSagittal].T, '0.000') + ' s';
  UpdateButtons;
  RenderView;
end;

{ Points of one stored sample (every C_LIVE_POINT_DT s) on every chart of
  the chosen planes, with the running RMSE of the steppers (Equation 1.15
  up to now). }
procedure TForm1.AddLivePoint(const ASag, AFro: TTrackSample);
var
  LT: Double;
begin
  LT := ASag.T;
  if plSagittal in FLivePlanes then
  begin
    serFlexTarget.AddXY(LT, ASag.RefDeg);
    serFlexReal.AddXY(LT, ASag.ThetaDeg);
    if FLivePassive then
    begin
      serTauSag.AddXY(LT, ASag.TauPas);
      serPasSag.AddXY(LT, ASag.ThetaDeg);
      serPasTauSag.AddXY(LT, ASag.TauPas);
    end
    else
      serTauSag.AddXY(LT, ASag.Tau);
    serErrSag.AddXY(LT, ASag.ErrDeg);
    serRmseSag.AddXY(LT, FLive[plSagittal].RunningRMSE);
    serAdTargetSag.AddXY(LT, ASag.RefDeg);
    serAdRealSag.AddXY(LT, ASag.ThetaDeg);
    serPPSag.AddXY(ASag.ThetaDeg, ASag.OmegaDeg);
  end;
  if plFrontal in FLivePlanes then
  begin
    serAbdTarget.AddXY(LT, AFro.RefDeg);
    serAbdReal.AddXY(LT, AFro.ThetaDeg);
    if FLivePassive then
    begin
      serTauFro.AddXY(LT, AFro.TauPas);
      serPasFro.AddXY(LT, AFro.ThetaDeg);
      serPasTauFro.AddXY(LT, AFro.TauPas);
    end
    else
      serTauFro.AddXY(LT, AFro.Tau);
    serErrFro.AddXY(LT, AFro.ErrDeg);
    serRmseFro.AddXY(LT, FLive[plFrontal].RunningRMSE);
    serAdTargetFro.AddXY(LT, AFro.RefDeg);
    serAdRealFro.AddXY(LT, AFro.ThetaDeg);
    serPPFro.AddXY(AFro.ThetaDeg, AFro.OmegaDeg);
  end;
  { the transversal phase angle needs both planes and moves in real time with the 3D arm (ISS-192) }
  if FLivePlanes = [plSagittal, plFrontal] then
  begin
    serPhaseTarget.AddXY(AFro.RefDeg, ASag.RefDeg);
    serPhaseReal.AddXY(AFro.ThetaDeg, ASag.ThetaDeg);
    SetPhaseNow(AFro.ThetaDeg, ASag.ThetaDeg);
  end;
end;

{ One closed reference cycle: its RMSE and the gains used during it. }
procedure TForm1.AddLiveCycle(APlane: TPlane; const ACycle: TCycleRecord);
var
  LCyc, LKp, LKi, LKd, LSer: TChartSeries;
  LLast: Double;
begin
  if APlane = plSagittal then
  begin
    LCyc := serCycleSag;
    LKp := serGainKpSag;
    LKi := serGainKiSag;
    LKd := serGainKdSag;
  end
  else
  begin
    LCyc := serCycleFro;
    LKp := serGainKpFro;
    LKi := serGainKiFro;
    LKd := serGainKdFro;
  end;
  LCyc.AddXY(ACycle.Cycle, ACycle.RMSE);
  LKp.AddXY(ACycle.Cycle, ACycle.Gains.Kp);
  LKi.AddXY(ACycle.Cycle, ACycle.Gains.Ki);
  LKd.AddXY(ACycle.Cycle, ACycle.Gains.Kd);
  for LSer in TArray<TChartSeries>.Create(LCyc, LKp, LKi, LKd) do
    while LSer.Count > C_LIVE_MAX_CYCLES do
      LSer.Delete(0);
  LLast := Max(1.0, ACycle.Cycle);
  serCycleLimit.Clear;
  serCycleLimit.AddXY(Max(0.0, LLast - C_LIVE_MAX_CYCLES), C_RMSE_CRITERION);
  serCycleLimit.AddXY(LLast, C_RMSE_CRITERION);
end;

{ Only the last C_LIVE_WINDOW s stay on the charts; the time axes scroll
  with the run unless the user has zoomed or panned that chart. }
procedure TForm1.TrimLiveCharts(ATime: Double);
var
  LMin: Double;
  LMaxPts: Integer;
  LSer: TChartSeries;
  LChart: TChart;
begin
  LMin := ATime - C_LIVE_WINDOW;
  for LSer in TArray<TChartSeries>.Create(serFlexTarget, serFlexReal, serAbdTarget, serAbdReal, serTauSag,
    serTauFro, serErrSag, serErrFro, serRmseSag, serRmseFro, serAdTargetSag, serAdRealSag, serAdTargetFro,
    serAdRealFro) do
    while (LSer.Count > 0) and (LSer.XValue[0] < LMin) do
      LSer.Delete(0);
  { the passive charts of tab 1 keep their batch curves during an active run }
  if FLivePassive then
    for LSer in TArray<TChartSeries>.Create(serPasSag, serPasFro, serPasTauSag, serPasTauFro) do
      while (LSer.Count > 0) and (LSer.XValue[0] < LMin) do
        LSer.Delete(0);
  LMaxPts := Round(C_LIVE_WINDOW / (FLiveStride * FLiveDt)) + 1;
  for LSer in TArray<TChartSeries>.Create(serPhaseTarget, serPhaseReal, serPPSag, serPPFro) do
    while LSer.Count > LMaxPts do
      LSer.Delete(0);
  serBandUp.Clear;
  serBandLo.Clear;
  serBandUp.AddXY(Max(0.0, LMin), FLiveBand);
  serBandUp.AddXY(Max(C_LIVE_WINDOW, ATime), FLiveBand);
  serBandLo.AddXY(Max(0.0, LMin), -FLiveBand);
  serBandLo.AddXY(Max(C_LIVE_WINDOW, ATime), -FLiveBand);
  for LChart in TArray<TChart>.Create(chtFlex, chtAbd, chtTorque, chtError, chtAdaptTrack) do
    if not LChart.FUserView then
      LChart.BottomAxis.SetMinMax(Max(0.0, LMin), Max(C_LIVE_WINDOW, ATime));
  if FLivePassive then
  begin
    if not chtPassive.FUserView then
      chtPassive.BottomAxis.SetMinMax(Max(0.0, LMin), Max(C_LIVE_WINDOW, ATime));
    if not chtPasTorque.FUserView then
      chtPasTorque.BottomAxis.SetMinMax(Max(0.0, LMin), Max(C_LIVE_WINDOW, ATime));
  end;
  if IsCenteredFrontal then
  begin
    if FLivePassive and (FLivePlanes = [plSagittal, plFrontal]) and (not chtPhase.FUserView) then
      ApplyCenteredPhaseAxes(chtPhase);
    if not chtPhasePlane.FUserView then
      ApplyCenteredPhaseAxes(chtPhasePlane);
  end;
end;

{ Performance card of tab 2, the criterion label and the two lines under
  the 3D view, from the running sums of the steppers. }
procedure TForm1.ShowLivePerformance;
var
  LPlane: TPlane;
  LRMSE, LSet, LTs, LTauMax, LTauRms: TEdit;
  LPass: Boolean;
  LLag, LInfo: string;
begin
  if FLivePassive then
  begin
    { passive release: no tracking, so the performance card of tab 2 and
      the criterion label keep the last batch values }
    LInfo := '';
    for LPlane in FLivePlanes do
    begin
      if LInfo <> '' then
        LInfo := LInfo + ', ';
      LInfo := LInfo + C_PLANE_NAMES[LPlane] + ' ' + Fmt(FLiveLast[LPlane].ThetaDeg, '0.000') + ' deg (rest ' +
        Fmt(FLiveLast[LPlane].RefDeg, '0.#') + ')';
    end;
    lblLiveInfo.Caption := 'Angle: ' + LInfo;
    if FLiveSkew > 0.0 then
      LLag := ', ' + Fmt(FLiveSkew, '0.0') + ' s behind the clock'
    else
      LLag := '';
    if FLiveRunning then
      lblLiveTime.Caption := 'Passive release: t = ' + Fmt(FLiveLast[plSagittal].T, '0.000') + ' s (running' +
        LLag + ')';
    Exit;
  end;
  LPass := True;
  for LPlane := Low(TPlane) to High(TPlane) do
  begin
    if FLive[LPlane] = nil then
      Continue;
    if LPlane = plSagittal then
    begin
      LRMSE := edtPRMSESag;
      LSet := edtPRMSESetSag;
      LTs := edtPTsSag;
      LTauMax := edtPTauSag;
      LTauRms := edtPTauRmsSag;
    end
    else
    begin
      LRMSE := edtPRMSEFro;
      LSet := edtPRMSESetFro;
      LTs := edtPTsFro;
      LTauMax := edtPTauFro;
      LTauRms := edtPTauRmsFro;
    end;
    LRMSE.Text := Fmt(FLive[LPlane].RunningRMSE);
    if FLiveSetN[LPlane] > 0 then
      LSet.Text := Fmt(Sqrt(FLiveSetSum[LPlane] / FLiveSetN[LPlane]))
    else
      LSet.Text := 'n/a';
    { settling time so far: just after the last sample outside the band }
    if FLive[LPlane].LastOutsideBand < 0 then
      LTs.Text := '0.000'
    else if FLiveSetN[LPlane] > 0 then
      LTs.Text := Fmt(FLive[LPlane].LastOutsideBand + FLiveDt, '0.000')
    else
      LTs.Text := 'none';
    LTauMax.Text := Fmt(FLive[LPlane].MaxAbsTau, '0.00');
    LTauRms.Text := Fmt(FLive[LPlane].RunningRMSTau, '0.00');
    if FLiveAdapt then
    begin
      FUpdatingLiveEdits := True;
      try
        ShowGains(LPlane, FLive[LPlane].Gains);
      finally
        FUpdatingLiveEdits := False;
      end;
    end;
    LPass := LPass and (FLive[LPlane].RunningRMSE < C_RMSE_CRITERION);
  end;
  LInfo := '';
  for LPlane in FLivePlanes do
  begin
    if FLive[LPlane] = nil then
      Exit;
    if LInfo <> '' then
      LInfo := LInfo + ', ';
    LInfo := LInfo + C_PLANE_NAMES[LPlane] + ' ' + Fmt(FLive[LPlane].RunningRMSE, '0.000') + ' deg (Kp ' +
      Fmt(FLive[LPlane].Gains.Kp, '0.0') + ')';
  end;
  if LInfo = '' then
    Exit;
  lblLiveInfo.Caption := 'RMSE so far: ' + LInfo;
  if FLiveSkew > 0.0 then
    LLag := ', ' + Fmt(FLiveSkew, '0.0') + ' s behind the clock'
  else
    LLag := '';
  if FLiveRunning then
    lblLiveTime.Caption := 'Active run: t = ' + Fmt(FLiveLast[plSagittal].T, '0.000') + ' s (running' + LLag + ')';
  if LPass then
  begin
    lblCriterion.Caption := 'Real-time run: RMSE < 0.75 deg met so far (' + LInfo + ')';
    lblCriterion.Font.Color := RGB(46, 125, 50);
  end
  else
  begin
    lblCriterion.Caption := 'Real-time run: RMSE < 0.75 deg NOT met so far (' + LInfo + ')';
    lblCriterion.Font.Color := RGB(198, 40, 40);
  end;
end;

{ One timer tick of the real-time run: the chosen planes are stepped with the
  same TTrackStepper as the batch runs (so the numbers are those of
  SimulateTracking, or of SimulatePassive in the passive mode) until the
  simulated time reaches the wall-clock time.
  If the computer falls more than C_LIVE_MAX_LAG s behind, the missing
  time is dropped (counted in FLiveSkew) instead of being caught up. }
procedure TForm1.tmrLiveTimer(Sender: TObject);
var
  LTarget, LT: Double;
  LN, LI: Integer;
  LPlane: TPlane;
  LS: array[TPlane] of TTrackSample;
  LChart: TChart;
  LCharts: TArray<TChart>;
  LDiverged: Boolean;
begin
  if not FLiveRunning or (FLivePlanes = []) then
  begin
    tmrLive.Enabled := False;
    Exit;
  end;
  try
    LTarget := FLiveWatch.Elapsed.TotalSeconds - FLiveSkew;
    LT := FLiveStep * FLiveDt;
    if LTarget - LT > C_LIVE_MAX_LAG then
    begin
      FLiveSkew := FLiveSkew + (LTarget - LT - C_LIVE_MAX_LAG);
      LTarget := LT + C_LIVE_MAX_LAG;
    end;
    LN := Trunc((LTarget - LT) / FLiveDt);
    if LN <= 0 then
      Exit;
    LCharts := TArray<TChart>.Create(chtFlex, chtAbd, chtTorque, chtError, chtCycle, chtGains, chtAdaptTrack,
      chtPhase, chtPhasePlane, chtPassive, chtPasTorque);
    for LChart in LCharts do
      LChart.AutoRepaint := False;
    try
      for LI := 1 to LN do
      begin
        for LPlane := Low(TPlane) to High(TPlane) do
        begin
          if not (LPlane in FLivePlanes) then
          begin
            { plane not chosen: the arm stays at rest, only the time moves }
            LS[LPlane] := FLiveLast[LPlane];
            LS[LPlane].T := FLiveStep * FLiveDt;
            Continue;
          end;
          FLive[LPlane].Step(True, LS[LPlane]);
          if LS[LPlane].ThetaDeg < FLiveMinThetaDeg[LPlane] then
            FLiveMinThetaDeg[LPlane] := LS[LPlane].ThetaDeg;
          if Abs(LS[LPlane].ErrDeg) > FLiveBand then
          begin
            FLiveSetSum[LPlane] := 0.0;
            FLiveSetN[LPlane] := 0;
          end
          else
          begin
            FLiveSetSum[LPlane] := FLiveSetSum[LPlane] + Sqr(LS[LPlane].ErrDeg);
            Inc(FLiveSetN[LPlane]);
          end;
          if LS[LPlane].CycleClosed then
            AddLiveCycle(LPlane, LS[LPlane].Cycle);
        end;
        if FLiveStep mod FLiveStride = 0 then
          AddLivePoint(LS[plSagittal], LS[plFrontal]);
        Inc(FLiveStep);
        FLiveLast[plSagittal] := LS[plSagittal];
        FLiveLast[plFrontal] := LS[plFrontal];
        LDiverged := False;
        for LPlane in FLivePlanes do
          LDiverged := LDiverged or FLive[LPlane].Diverged;
        if LDiverged then
        begin
          StopLive('divergence');
          Fail('The real-time run diverged (angle above 10000 deg). Lower the gains, the learning rates ' +
            'or the time step.');
          Exit;
        end;
      end;
      TrimLiveCharts(FLiveLast[plSagittal].T);
    finally
      for LChart in LCharts do
      begin
        LChart.AutoRepaint := True;
        LChart.Invalidate;
      end;
    end;
    Inc(FLiveTicks);
    if FLiveTicks mod 6 = 0 then
      ShowLivePerformance;
    RenderView;
  except
    on E: Exception do
    begin
      StopLive('error');
      Fail('The real-time run stopped: ' + E.ClassName + ': ' + E.Message);
    end;
  end;
end;

end.

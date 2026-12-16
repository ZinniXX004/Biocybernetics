unit Unit1;

{
  Unit1.pas - Main form of the Hodgkin-Huxley neuron simulator (UI v5.2).

  Course : Biocybernetics (EB234701), Class Q - Assignment 1
  Author : Jeremia Christ Immanuel Manalu (5023231017)

  Tabs
    1. APG (RK4)            : action potential generation, Problem 1
    2. Gating Phase Plots   : m, h, n against Vm, steady states, time constants
    3. Refractory Period    : paired-pulse threshold sweep, Problem 1
    4. C-F Converter        : input level programs the inter-pulse interval
    5. APP (Cable)          : action potential propagation, Problem 3; the
                              axon is excited by current pulses or by the
                              APG waveform of tab 1 imposed at x = 0
    6. APP Propagation (dx) : multi-dx inter-node propagation dt(x), cumulative
                              propagation dt(x) and peak time t(x), velocity vs
                              position (x), passive length presets (2/5/50 mm),
                              and node probe table (auto-populated by tab 5)
    7. Model and Equations  : HH constants shared by all tabs and the six
                              mathematical sheets (Problem 2 = sheet 5)

  Mathematical sheets
    Every equation and derivation is a LaTeX-rendered PNG shown in its own
    window (EquationViewer.pas). Tab 6 lists all six sheets; the Theory
    buttons of tabs 1-5 and F1 open the sheet that belongs to the tab.

  Reference figures
    The figures the program is built on (lecture slides and Hodgkin and
    Huxley 1952) are shown in a separate window (FigureViewer.pas). The
    purple Reference figures button of the toolbar and F2 open the
    figure of the active tab; tab 6 has the same button.

  Design rules applied in this unit
    - Colour: Okabe-Ito palette for categorical series (colour-blind safe),
      viridis for ordered series (recording position, time, |Jin|).
      Sodium-related traces use warm colours, potassium-related traces use
      blue, leakage uses green, the stimulus uses grey.
    - Line width adapts to the number of series in a chart (2 px for up to
      four series, 1 px otherwise); emphasised series keep 3 px.
    - Every chart is designed in Unit1.dfm (visible in the Form Designer):
      2D, bold title, axis titles with units, light grid, legend at the
      bottom with check boxes (click to hide/show a series) and its series
      with their colours. The code only fills the series with data; the
      parameter editors, the model summary and the rendered equations of
      tab 6 are also part of the form.
    - Interaction: drag right-down = zoom box, drag left-up or double-click =
      reset, right-drag = pan, mouse wheel = zoom at the cursor (Shift +
      wheel = time axis only), toolbar buttons act on the chart under the
      mouse, F5 runs the active tab, every tab has a Clear button. Time
      axes of the four APG charts are
      synchronised. The status bar shows the cursor coordinates.
    - Buttons are flat TPanel controls with role colours (primary blue,
      secondary grey, success green, danger red, info teal for a sheet,
      reference purple for the source figures) and hover/pressed shades.
    - Unhandled exceptions are written to HHSimulator_error.log next to the
      executable (Application.OnException) and reported once per 2 s.
    - Lengths of the cable (tab 5) are entered and shown in mm; HHModel
      works in cm (conversion factor C_MM_PER_CM).
    - All numerical work is delegated to HHModel.pas.
}

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, System.Types, System.Math, System.UITypes, Vcl.Graphics,
  Vcl.Controls, Vcl.Forms, Vcl.Dialogs, Vcl.StdCtrls, Vcl.ExtCtrls,
  Vcl.ComCtrls, Vcl.Grids, Vcl.ValEdit, Vcl.Clipbrd, Vcl.Imaging.pngimage,
  VCLTee.TeEngine, VCLTee.TeeProcs, VCLTee.Chart, VCLTee.Series, HHModel,
  EquationViewer, FigureViewer;

const
  { recording sites (and Vm(x) snapshots) designed on the form in tab 5 }
  C_MAX_SITES = 8;
  { six stacked per-node Vm(t) strips designed in tab 6 (HH-Sim layout) }
  C_NODE_STRIPS = 6;
  { maximum simultaneous dx comparison curves designed in tab 7 }
  C_MAX_DX_SWEEP = 6;

type
  { Visual role of a flat (TPanel-based) button }
  TButtonKind = (bkPrimary, bkSecondary, bkDanger, bkSuccess, bkInfo,
    bkReference);

  { Layers of a 3D space-time view: the surface is cached, the overlay
    (time-slider profile and caption) is redrawn on every frame }
  TSpaceLayer = (slSurface, slOverlay);

  { Cached result of one spatial step dx inside the Tab 6 multi-dx sweep }
  TDxSweepItem = record
    DxMm: Double;
    LengthMm: Double;
    Stable: Boolean;
    R: Double;
    NNodes: Integer;
    PeakVelMs: Double;
    VRegMs: Double;
    VEndMs: Double;
    DtEndMs: Double;
    DtTotMs: Double;
    IsActive: Boolean;
    Curves: TCableDelayCurves;
  end;

  TForm1 = class(TForm)
    pnlChartTools: TPanel;
    btnZoomIn: TPanel;
    btnZoomOut: TPanel;
    btnZoomReset: TPanel;
    btnSavePNG: TPanel;
    btnCopyChart: TPanel;
    btnRefFigures: TPanel;
    btnExit: TPanel;
    lblActiveChart: TLabel;
    lblChartHelp: TLabel;
    StatusBar1: TStatusBar;
    PageControl1: TPageControl;
    tsAPG: TTabSheet;
    tsPhase: TTabSheet;
    tsRefractory: TTabSheet;
    tsISI: TTabSheet;
    tsAPP: TTabSheet;
    tsAPPNodes: TTabSheet;
    tsAPPDelay: TTabSheet;
    tsModel: TTabSheet;
    pnlAPGLeft: TPanel;
    rgProtocol: TRadioGroup;
    rgMethod: TRadioGroup;
    vleAPG: TValueListEditor;
    pnlAPGButtons: TPanel;
    btnRunAPG: TPanel;
    btnExportAPG: TPanel;
    btnClearAPG: TPanel;
    btnTheoryAPG: TPanel;
    memAPG: TMemo;
    splAPG: TSplitter;
    gpAPG: TGridPanel;
    chtVm: TChart;
    serVm: TFastLineSeries;
    serJin: TFastLineSeries;
    chtCurrents: TChart;
    serJNa: TFastLineSeries;
    serJK: TFastLineSeries;
    serJL: TFastLineSeries;
    chtGates: TChart;
    serM: TFastLineSeries;
    serH: TFastLineSeries;
    serN: TFastLineSeries;
    chtConductance: TChart;
    serGNa: TFastLineSeries;
    serGK: TFastLineSeries;
    pnlPhaseTop: TPanel;
    btnTheoryPhase: TPanel;
    btnClearPhase: TPanel;
    lblPhaseInfo: TLabel;
    gpPhase: TGridPanel;
    chtPhaseM: TChart;
    serTrajM: TPointSeries;
    serInfM: TFastLineSeries;
    chtPhaseH: TChart;
    serTrajH: TPointSeries;
    serInfH: TFastLineSeries;
    chtPhaseN: TChart;
    serTrajN: TPointSeries;
    serInfN: TFastLineSeries;
    chtTau: TChart;
    serTauM: TFastLineSeries;
    serTauH: TFastLineSeries;
    serTauN: TFastLineSeries;
    pnlRefLeft: TPanel;
    vleRef: TValueListEditor;
    pnlRefButtons: TPanel;
    btnRunRef: TPanel;
    btnExportRef: TPanel;
    btnClearRef: TPanel;
    btnTheoryRef: TPanel;
    pnlRefExample: TPanel;
    lblRefInterval: TLabel;
    tbRefInterval: TTrackBar;
    memRef: TMemo;
    splRef: TSplitter;
    gpRef: TGridPanel;
    chtRefThreshold: TChart;
    serRefThr: TLineSeries;
    serRefBase: TLineSeries;
    serRefPeak: TLineSeries;
    chtRefExample: TChart;
    serRefEx1: TFastLineSeries;
    serRefEx2: TFastLineSeries;
    serRefEx3: TFastLineSeries;
    pnlISILeft: TPanel;
    vleISI: TValueListEditor;
    pnlISIButtons: TPanel;
    btnRunISI: TPanel;
    btnExportISI: TPanel;
    btnClearISI: TPanel;
    btnTheoryISI: TPanel;
    memISI: TMemo;
    splISI: TSplitter;
    gpISI: TGridPanel;
    gpISITop: TGridPanel;
    chtISI: TChart;
    serISI: TLineSeries;
    chtISIFreq: TChart;
    serFreq: TLineSeries;
    chtISITraces: TChart;
    serTraceA: TFastLineSeries;
    serTraceB: TFastLineSeries;
    serTraceC: TFastLineSeries;
    pnlAPPLeft: TPanel;
    rgCableMode: TRadioGroup;
    rgAPPDrive: TRadioGroup;
    rgAPPScheme: TRadioGroup;
    pnlAPPPresets: TPanel;
    btnPresetSquid: TPanel;
    btnPresetLecturer: TPanel;
    pnlAPPOptions: TPanel;
    chkAutoDxSweep: TCheckBox;
    vleAPP: TValueListEditor;
    pnlAPPButtons: TPanel;
    btnRunAPP: TPanel;
    btnExportAPP: TPanel;
    btnClearAPP: TPanel;
    pnlAPPSheets: TPanel;
    btnSheetCable: TPanel;
    btnSheetFD: TPanel;
    memAPP: TMemo;
    splAPP: TSplitter;
    pnlAPPRight: TPanel;
    pnlAPPTimeBar: TPanel;
    btnPlay: TPanel;
    tbAPPTime: TTrackBar;
    lblAPPTime: TLabel;
    gpAPP: TGridPanel;
    chtAPPTime: TChart;
    serSite1: TFastLineSeries;
    serSite2: TFastLineSeries;
    serSite3: TFastLineSeries;
    serSite4: TFastLineSeries;
    serSite5: TFastLineSeries;
    serSite6: TFastLineSeries;
    serSite7: TFastLineSeries;
    serSite8: TFastLineSeries;
    serTimeCursor: TLineSeries;
    chtAPPSpace: TChart;
    serSnap1: TFastLineSeries;
    serSnap2: TFastLineSeries;
    serSnap3: TFastLineSeries;
    serSnap4: TFastLineSeries;
    serSnap5: TFastLineSeries;
    serSnap6: TFastLineSeries;
    serSnap7: TFastLineSeries;
    serSnap8: TFastLineSeries;
    serLiveProfile: TFastLineSeries;
    serPeakEnv: TFastLineSeries;
    pnlAPPView: TPanel;
    pnlAPPViewTools: TPanel;
    rgAPPView: TRadioGroup;
    lblYaw: TLabel;
    tbYaw: TTrackBar;
    lblPitch: TLabel;
    tbPitch: TTrackBar;
    pbSpaceTime: TPaintBox;
    pnlNodesTop: TPanel;
    lblNodesMode: TLabel;
    lblNodesInfo: TLabel;
    btnRunNodes: TPanel;
    cmbNodesMode: TComboBox;
    gpNodesMain: TGridPanel;
    gpAPPNodes: TGridPanel;
    chtNode1: TChart;
    serNode1: TFastLineSeries;
    chtNode2: TChart;
    serNode2: TFastLineSeries;
    chtNode3: TChart;
    serNode3: TFastLineSeries;
    chtNode4: TChart;
    serNode4: TFastLineSeries;
    chtNode5: TChart;
    serNode5: TFastLineSeries;
    chtNode6: TChart;
    serNode6: TFastLineSeries;
    pnlNodes3D: TPanel;
    pbNodes3D: TPaintBox;
    pnlDelayTop: TPanel;
    btnRunDelay: TPanel;
    btnExportDelay: TPanel;
    btnClearDelay: TPanel;
    btnTheoryDelay: TPanel;
    lblDelayInfo: TLabel;
    lblPassiveLen: TLabel;
    cmbPassiveLen: TComboBox;
    lblPropYMode: TLabel;
    cmbPropYMode: TComboBox;
    gpDelay: TGridPanel;
    chtDelaySeg: TChart;
    serDelaySeg1: TLineSeries;
    serDelaySeg2: TLineSeries;
    serDelaySeg3: TLineSeries;
    serDelaySeg4: TLineSeries;
    serDelaySeg5: TLineSeries;
    serDelaySeg6: TLineSeries;
    chtDelayCum: TChart;
    serDelayCum1: TLineSeries;
    serDelayCum2: TLineSeries;
    serDelayCum3: TLineSeries;
    serDelayCum4: TLineSeries;
    serDelayCum5: TLineSeries;
    serDelayCum6: TLineSeries;
    chtDelayVel: TChart;
    serDelayVel1: TLineSeries;
    serDelayVel2: TLineSeries;
    serDelayVel3: TLineSeries;
    serDelayVel4: TLineSeries;
    serDelayVel5: TLineSeries;
    serDelayVel6: TLineSeries;
    pnlDelaySummary: TPanel;
    lblDelaySummary: TLabel;
    memDelaySummary: TMemo;
    pnlModelLeft: TPanel;
    vleModel: TValueListEditor;
    pnlModelButtons: TPanel;
    btnResetModel: TPanel;
    pnlSheets: TPanel;
    lblSheets: TLabel;
    btnSheet1: TPanel;
    btnSheet2: TPanel;
    btnSheet3: TPanel;
    btnSheet4: TPanel;
    btnSheet5: TPanel;
    btnSheet6: TPanel;
    btnSheetFigures: TPanel;
    lblSheetsNote: TLabel;
    memModelInfo: TMemo;
    sbEquations: TScrollBox;
    imgEquations: TImage;
    imgNomenclature: TImage;
    SaveDialog1: TSaveDialog;
    SaveDialogPNG: TSaveDialog;
    tmrPlay: TTimer;
    tmrRefDebounce: TTimer;
    procedure FormCreate(Sender: TObject);
    procedure FormDestroy(Sender: TObject);
    procedure FormKeyDown(Sender: TObject; var Key: Word; Shift: TShiftState);
    procedure btnExitClick(Sender: TObject);
    procedure btnZoomInClick(Sender: TObject);
    procedure btnZoomOutClick(Sender: TObject);
    procedure btnZoomResetClick(Sender: TObject);
    procedure btnSavePNGClick(Sender: TObject);
    procedure btnCopyChartClick(Sender: TObject);
    procedure rgProtocolClick(Sender: TObject);
    procedure btnRunAPGClick(Sender: TObject);
    procedure btnExportAPGClick(Sender: TObject);
    procedure btnRunRefClick(Sender: TObject);
    procedure btnExportRefClick(Sender: TObject);
    procedure tbRefIntervalChange(Sender: TObject);
    procedure tmrRefDebounceTimer(Sender: TObject);
    procedure btnRunISIClick(Sender: TObject);
    procedure btnExportISIClick(Sender: TObject);
    procedure btnRunAPPClick(Sender: TObject);
    procedure btnExportAPPClick(Sender: TObject);
    procedure btnPlayClick(Sender: TObject);
    procedure tbAPPTimeChange(Sender: TObject);
    procedure tmrPlayTimer(Sender: TObject);
    procedure rgAPPViewClick(Sender: TObject);
    procedure tbViewChange(Sender: TObject);
    procedure pbSpaceTimePaint(Sender: TObject);
    procedure pbNodes3DPaint(Sender: TObject);
    procedure pbNodes3DMouseMove(Sender: TObject; Shift: TShiftState; X, Y: Integer);
    procedure cmbNodesModeChange(Sender: TObject);
    procedure btnResetModelClick(Sender: TObject);
    procedure btnSheetClick(Sender: TObject);
    procedure btnRefFiguresClick(Sender: TObject);
    procedure btnPresetSquidClick(Sender: TObject);
    procedure btnPresetLecturerClick(Sender: TObject);
    procedure btnClearAPGClick(Sender: TObject);
    procedure btnClearPhaseClick(Sender: TObject);
    procedure btnClearRefClick(Sender: TObject);
    procedure btnClearISIClick(Sender: TObject);
    procedure btnClearAPPClick(Sender: TObject);
    procedure btnExportDelayClick(Sender: TObject);
    procedure btnClearDelayClick(Sender: TObject);
    procedure cmbPassiveLenChange(Sender: TObject);
    procedure cmbPropYModeChange(Sender: TObject);
    { chart events, assigned to every chart in Unit1.dfm }
    procedure ChartMouseMove(Sender: TObject; Shift: TShiftState; X, Y: Integer);
    procedure ChartDblClick(Sender: TObject);
    procedure ChartZoomed(Sender: TObject);
    procedure ChartUnzoomed(Sender: TObject);
  private
    FFmt: TFormatSettings;
    FAPG: TAPGResult;
    FAPGValid: Boolean;
    FAPGStore: TStringList;
    FCable: TCableResult;
    FCableValid: Boolean;
    FAPPFrame: Integer;
    FHeatMap: TBitmap;
    FSpaceBuffer: TBitmap;      // off-screen image of the whole view
    FSpaceCache: TBitmap;       // cached 3D surface (waterfall or mesh)
    FNodes3DBuffer: TBitmap;    // off-screen image of tab 6 3D mesh mirror
    FSpaceCacheKey: string;     // view|yaw|pitch|width|height|run of the cache
    FCableRunId: Integer;       // incremented by every APP run
    FHeatRect: TRect;
    FRefInterval, FRefThreshold, FRefPeak: TDoubleArray;
    FRefBaseline: Double;
    FISIJin, FISIValue: TDoubleArray;
    FISICount: array of Integer;
    FBusy: Boolean;
    FSyncing: Boolean;
    FCharts: array of TChart;
    FActiveTarget: TControl;
    { design-time series of Unit1.dfm grouped for loops }
    FRefExSeries: array[0..2] of TFastLineSeries;
    FTraceSeries: array[0..2] of TFastLineSeries;
    FSiteSeries: array[0..C_MAX_SITES - 1] of TFastLineSeries;
    FSnapSeries: array[0..C_MAX_SITES - 1] of TFastLineSeries;
    FNodeCharts: array[0..C_NODE_STRIPS - 1] of TChart;
    FNodeSeries: array[0..C_NODE_STRIPS - 1] of TFastLineSeries;
    FDelaySegSeries: array[0..C_MAX_DX_SWEEP - 1] of TLineSeries;
    FDelayCumSeries: array[0..C_MAX_DX_SWEEP - 1] of TLineSeries;
    FDelayVelSeries: array[0..C_MAX_DX_SWEEP - 1] of TLineSeries;
    FDelaySweep: array of TDxSweepItem;
    FLogFile: string;
    FLastErrorText: string;
    FLastErrorTick: Cardinal;
    { flat buttons, error log }
    procedure StyleFlatButton(AButton: TPanel; AKind: TButtonKind);
    procedure StyleAllButtons;
    procedure FlatButtonEnter(Sender: TObject);
    procedure FlatButtonLeave(Sender: TObject);
    procedure FlatButtonDown(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
    procedure FlatButtonUp(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
    procedure AppException(Sender: TObject; E: Exception);
    procedure AppendLog(const ALevel, AMsg: string);
    procedure PlotPhase(const AParams: THHParams);
    function SheetForControl(Sender: TObject): Integer;
    function SheetForActiveTab: Integer;
    procedure OpenSheet(AIndex: Integer);
    function FigureForActiveTab: Integer;
    procedure OpenReferenceFigures;
    procedure FillAPPEditor(const ACable: TCableParams; ASites: Integer);
    procedure ApplyAPPPreset(const ACable: TCableParams; AMode, ADrive,
      AScheme: Integer);
    function PassiveFullCableParams: TCableParams;
    function FixedNodeCableParams: TCableParams;
    function LecturerCableParams: TCableParams;
    function ActiveAPGProtocolSummary: string;
    procedure BuildAPGStimulus(out AStim: TStimulus);
    { parameter editors }
    procedure InitModelEditor;
    procedure InitAPGStore;
    procedure RebuildAPGEditor;
    procedure InitAPPEditor;
    function IsAPPParamActive(const AKey: string): Boolean;
    procedure UpdateAPPEditorState;
    procedure rgAPPModeClick(Sender: TObject);
    procedure vleAPPDrawCell(Sender: TObject; ACol, ARow: LongInt;
      Rect: TRect; State: TGridDrawState);
    procedure SetupEditor(AEditor: TValueListEditor);
    procedure AddParam(AEditor: TValueListEditor; const AKey: string;
      const AValue: Double);
    function ParamValue(AEditor: TValueListEditor; const AKey: string): Double;
    function ParamInt(AEditor: TValueListEditor; const AKey: string): Integer;
    function ReadModelParams: THHParams;
    function SelectedMethod: TIntegrator;
    function FloatText(const AValue: Double; const ADigits: Integer = 3): string;
    { charts (titles, axes, legends and series are designed in Unit1.dfm) }
    procedure RegisterChart(AChart: TChart; AGroup: Integer);
    procedure FinishChart(AChart: TChart);
    procedure ClearChart(AChart: TChart);
    procedure ChartGetLegendText(Sender: TCustomAxisPanel;
      LegendStyle: TLegendStyle; Index: Integer; var LegendText: string);
    { chart interaction }
    procedure SpaceTimeMouseMove(Sender: TObject; Shift: TShiftState;
      X, Y: Integer);
    procedure SetActiveTarget(AControl: TControl);
    procedure ZoomAxis(AAxis: TChartAxis; const AFactor, ACenter: Double);
    procedure ZoomChart(AChart: TChart; const AFactor: Double;
      AUseCursor: Boolean; const APoint: TPoint; AXOnly: Boolean = False);
    procedure ResetChart(AChart: TChart);
    procedure SyncGroup(ASource: TChart; AReset: Boolean);
    function RenderActiveTarget: TBitmap;
    { results }
    procedure PlotAPG;
    procedure ReportAPG(const AStim: TStimulus; const ADt, ATEnd: Double);
    procedure RunRefExample;
    function RefExampleInterval: Double;
    procedure PlotCable(ASites: Integer);
    procedure PlotNodeStrips;
    procedure ReportCable(const AParams: TCableParams);
    procedure RunAndPlotDelaySweep(const AParams: THHParams;
      const ABaseCable: TCableParams);
    procedure PlotPropagationCharts;
    procedure ClearDelayAnalysis;
    procedure UpdateAPPFrame;
    procedure StopPlay;
    procedure BuildHeatMap;
    procedure DrawSpaceTime(ACanvas: TCanvas; AWidth, AHeight: Integer);
    procedure DrawHeatMap(ACanvas: TCanvas; AWidth, AHeight: Integer);
    procedure DrawWaterfall(ACanvas: TCanvas; AWidth, AHeight: Integer;
      ALayer: TSpaceLayer);
    procedure DrawMesh(ACanvas: TCanvas; AWidth, AHeight: Integer;
      ALayer: TSpaceLayer);
    procedure PaintSpaceTimeBuffered;
    procedure RefreshSpaceTime;
    procedure SaveLines(ALines: TStrings; const ADefaultName: string);
    procedure ShowError(const AMsg: string);
    procedure SetStatus(const AMsg: string);
    procedure SetReadout(const AMsg: string);
  public
    { every mouse-wheel message of the form passes through here first }
    procedure MouseWheelHandler(var Message: TMessage); override;
  end;

var
  Form1: TForm1;

implementation

{$R *.dfm}

type
  { access to protected mouse events of TControl (OnMouseEnter, ...) }
  TControlAccess = class(TControl);

const
  { flat button palette: normal / hover / pressed, text }
  { order: primary (blue), secondary (grey), danger (red), success (green),
    info (teal, opens a mathematical sheet), reference (purple, opens the
    figures of the lecture slides and the 1952 paper) }
  C_BTN_FACE: array[TButtonKind] of TColor = (
    TColor($00B27200), TColor($00E8E8E8), TColor($002828C6), TColor($00327D2E),
    TColor($006B7900), TColor($009A3D6A));
  C_BTN_HOVER: array[TButtonKind] of TColor = (
    TColor($008C5A00), TColor($00D6D6D6), TColor($001F1FA3), TColor($00245E22),
    TColor($005C6900), TColor($007B3054));
  C_BTN_DOWN: array[TButtonKind] of TColor = (
    TColor($00734A00), TColor($00C4C4C4), TColor($00181880), TColor($001B4A1A),
    TColor($00404D00), TColor($005E2440));
  C_BTN_TEXT: array[TButtonKind] of TColor = (
    clWhite, TColor($00333333), clWhite, clWhite, clWhite, clWhite);
  C_ERROR_REPEAT_MS = 2000;   // identical errors are shown once per 2 s
  C_LOG_NAME = 'HHSimulator_error.log';

const
  { Okabe-Ito palette (TColor is $00BBGGRR); the same values are the series
    colours stored in Unit1.dfm }
  C_BLACK = TColor($00000000);
  C_BLUE = TColor($00B27200);        // #0072B2
  C_VERMILLION = TColor($00005ED5);  // #D55E00
  C_ORANGE = TColor($00009FE6);      // #E69F00
  C_GREEN = TColor($00739E00);       // #009E73
  C_SKY = TColor($00E9B456);         // #56B4E9
  C_PURPLE = TColor($00A779CC);      // #CC79A7
  C_STIM = TColor($00606060);        // stimulus (dark grey)
  C_TEXT = TColor($00333333);
  C_LABEL = TColor($00555555);
  C_GRID = TColor($00E6E6E6);

  { line widths }
  C_WIDTH_FEW = 2;      // up to C_FEW_SERIES series in a chart
  C_WIDTH_MANY = 1;
  C_WIDTH_EMPH = 3;     // emphasised series (Tag = C_TAG_EMPH)
  C_FEW_SERIES = 4;
  C_TAG_EMPH = 1;

  { chart groups whose time axes are synchronised }
  C_GROUP_NONE = 0;
  C_GROUP_APG = 1;
  C_GROUP_NODES = 2;

  { zoom }
  C_ZOOM_IN = 0.8;
  C_ZOOM_OUT = 1.25;

  { model parameter keys }
  K_GNA = 'gNa0 (mS/cm2)';
  K_GK = 'gK0 (mS/cm2)';
  K_GL = 'gL0 (mS/cm2)';
  K_VNA = 'VNa (mV, HH sign)';
  K_VK = 'VK (mV, HH sign)';
  K_VL = 'VL (mV, HH sign)';
  K_CM = 'Cm (uF/cm2)';
  K_TEMP = 'Temperature (deg C)';
  { APG keys }
  K_JBASE = 'Jin baseline (uA/cm2)';
  K_JLEVEL = 'Jin step level (uA/cm2)';
  K_TON = 't_on (ms)';
  K_TOFF = 't_off (ms)';
  K_JP1 = 'Pulse 1 level (uA/cm2)';
  K_JP2 = 'Pulse 2 level (uA/cm2)';
  K_PW = 'Pulse width (ms)';
  K_PINT = 'Pulse interval (ms)';
  K_DT = 'Integration step dt (ms)';
  K_TEND = 'Simulation time (ms)';
  { refractory keys }
  K_RJ1 = 'Conditioning pulse J1 (uA/cm2)';
  K_RPW = 'Pulse width (ms)';
  K_RI0 = 'Interval start (ms)';
  K_RI1 = 'Interval end (ms)';
  K_RIS = 'Interval step (ms)';
  K_RJMAX = 'Max |J2| searched (uA/cm2)';
  { inter-pulse interval keys }
  K_IJ0 = 'Jin start (uA/cm2)';
  K_IJ1 = 'Jin end (uA/cm2)';
  K_IJS = 'Jin step magnitude (uA/cm2)';
  K_ITR = 'Run time per level (ms)';
  K_IDIS = 'Discard transient (ms)';
  K_ITA = 'Trace A Jin (uA/cm2)';
  K_ITB = 'Trace B Jin (uA/cm2)';
  K_ITC = 'Trace C Jin (uA/cm2)';
  { cable keys }
  K_CA = 'Axon radius a (um)';
  K_CRI = 'Axoplasm resistivity Ri (ohm.cm)';
  K_CRO = 'External resistance ro (ohm/cm)';
  K_CLEN = 'Axon length (mm)';
  K_CDX = 'Spatial step h (mm)';
  K_CDT = 'Time step k (ms)';
  K_CTEND = 'Simulation time (ms)';
  K_CJ = 'Stimulus Jin (uA/cm2)';
  K_CDUR = 'Stimulus duration (ms)';
  K_CSL = 'Stimulated length (mm)';
  K_CGM = 'Passive gm (mS/cm2)';
  K_CSITES = 'Recording sites (2-8)';
  K_CNP = 'Number of current pulses';
  K_CPI = 'Pulse interval (ms)';
  C_MM_PER_CM = 10.0;           // cable lengths: UI in mm, HHModel in cm
  C_SITES_DEFAULT = 6;
  { indices of the APP radio groups }
  C_MODE_ACTIVE = 0;
  C_MODE_PASSIVE = 1;
  C_DRIVE_PULSES = 0;
  C_DRIVE_APG = 1;
  C_SCHEME_FTCS = 0;
  C_SCHEME_CN = 1;

  { mathematical sheets (EquationViewer) }
  C_SHEET_MEMBRANE = 1;
  C_SHEET_GATING = 2;
  C_SHEET_RK4 = 3;
  C_SHEET_CABLE = 4;
  C_SHEET_FD = 5;
  C_SHEET_ANALYSIS = 6;

  { viridis anchors (R, G, B) }
  C_VIRIDIS: array[0..9, 0..2] of Byte = (
    (68, 1, 84), (72, 40, 120), (62, 74, 137), (49, 104, 142),
    (38, 130, 142), (31, 158, 137), (53, 183, 121), (109, 205, 89),
    (180, 222, 44), (253, 231, 37));
  C_VIRIDIS_LINE_MAX = 0.85;   // keep lines away from low-contrast yellow
  C_VM_LO = -80.0;             // colour-map range of Vm (mV)
  C_VM_HI = 50.0;

  { 3D space-time views }
  C_3D_VBASE = -0.45;          // normalised Vm drawn between -0.45 and +0.45
  C_3D_VSPAN = 0.9;
  C_3D_MARGIN_LEFT = 16;       // fitted drawing area inside the paint box
  C_3D_MARGIN_TOP = 30;        // title line
  C_3D_MARGIN_RIGHT = 110;     // axis labels right of the axis end points
  C_3D_MARGIN_BOTTOM = 28;     // caption line

{ Colour helpers }

function ViridisColor(const AF: Double): TColor;
var
  LPos, LFrac: Double;
  LIdx: Integer;
  LR, LG, LB: Integer;
begin
  LPos := EnsureRange(AF, 0.0, 1.0) * 9.0;
  LIdx := Min(8, Trunc(LPos));
  LFrac := LPos - LIdx;
  LR := Round(C_VIRIDIS[LIdx, 0] + LFrac * (C_VIRIDIS[LIdx + 1, 0] - C_VIRIDIS[LIdx, 0]));
  LG := Round(C_VIRIDIS[LIdx, 1] + LFrac * (C_VIRIDIS[LIdx + 1, 1] - C_VIRIDIS[LIdx, 1]));
  LB := Round(C_VIRIDIS[LIdx, 2] + LFrac * (C_VIRIDIS[LIdx + 1, 2] - C_VIRIDIS[LIdx, 2]));
  Result := TColor(LR or (LG shl 8) or (LB shl 16));
end;

function OrderedLineColor(AIndex, ACount: Integer): TColor;
begin
  // Ordered series (position, time, |Jin|): viridis without the yellow end
  if ACount <= 1 then
    Result := ViridisColor(0.0)
  else
    Result := ViridisColor(C_VIRIDIS_LINE_MAX * AIndex / (ACount - 1));
end;

function VmColor(const AVm: Double): TColor;
begin
  Result := ViridisColor((AVm - C_VM_LO) / (C_VM_HI - C_VM_LO));
end;

{ Form life cycle }

procedure TForm1.FormCreate(Sender: TObject);
var
  LIdx: Integer;
begin
  FFmt := TFormatSettings.Create('en-US');
  FFmt.DecimalSeparator := '.';
  FFmt.ThousandSeparator := ',';
  FHeatMap := TBitmap.Create;
  FHeatMap.PixelFormat := pf24bit;
  FSpaceBuffer := TBitmap.Create;
  FSpaceBuffer.PixelFormat := pf24bit;
  FSpaceCache := TBitmap.Create;
  FSpaceCache.PixelFormat := pf24bit;
  FNodes3DBuffer := TBitmap.Create;
  FNodes3DBuffer.PixelFormat := pf24bit;
  FSpaceCacheKey := '';
  FCableRunId := 0;
  FAPGStore := TStringList.Create;
  FAPGValid := False;
  FCableValid := False;
  FRefBaseline := NaN;
  FBusy := False;
  FSyncing := False;
  FAPPFrame := 0;
  FActiveTarget := nil;
  FLastErrorText := '';
  FLastErrorTick := 0;
  FLogFile := ExtractFilePath(Application.ExeName) + C_LOG_NAME;
  Application.OnException := AppException;
  StyleAllButtons;

  InitModelEditor;
  InitAPGStore;
  RebuildAPGEditor;
  InitAPPEditor;
  // vleRef and vleISI keep the default rows designed in Unit1.dfm

  // Titles, axes, legends, colours and series of every chart are designed
  // in Unit1.dfm; here the charts only join the zoom/export logic.
  RegisterChart(chtVm, C_GROUP_APG);
  RegisterChart(chtCurrents, C_GROUP_APG);
  RegisterChart(chtGates, C_GROUP_APG);
  RegisterChart(chtConductance, C_GROUP_APG);
  RegisterChart(chtPhaseM, C_GROUP_NONE);
  RegisterChart(chtPhaseH, C_GROUP_NONE);
  RegisterChart(chtPhaseN, C_GROUP_NONE);
  RegisterChart(chtTau, C_GROUP_NONE);
  RegisterChart(chtRefThreshold, C_GROUP_NONE);
  RegisterChart(chtRefExample, C_GROUP_NONE);
  RegisterChart(chtISI, C_GROUP_NONE);
  RegisterChart(chtISIFreq, C_GROUP_NONE);
  RegisterChart(chtISITraces, C_GROUP_NONE);
  RegisterChart(chtAPPTime, C_GROUP_NONE);
  RegisterChart(chtAPPSpace, C_GROUP_NONE);
  RegisterChart(chtNode1, C_GROUP_NODES);
  RegisterChart(chtNode2, C_GROUP_NODES);
  RegisterChart(chtNode3, C_GROUP_NODES);
  RegisterChart(chtNode4, C_GROUP_NODES);
  RegisterChart(chtNode5, C_GROUP_NODES);
  RegisterChart(chtNode6, C_GROUP_NODES);
  RegisterChart(chtDelaySeg, C_GROUP_NONE);
  RegisterChart(chtDelayCum, C_GROUP_NONE);
  RegisterChart(chtDelayVel, C_GROUP_NONE);
  // gaps (no AP at an interval or Jin level) are not bridged by a line
  serRefThr.TreatNulls := tnDontPaint;
  serRefPeak.TreatNulls := tnDontPaint;
  serISI.TreatNulls := tnDontPaint;
  serFreq.TreatNulls := tnDontPaint;
  // series used in loops; the example chart keeps three permanent series,
  // freeing and re-creating series while legend check boxes are shown
  // caused an access violation (ISS-020)
  FRefExSeries[0] := serRefEx1;
  FRefExSeries[1] := serRefEx2;
  FRefExSeries[2] := serRefEx3;
  FTraceSeries[0] := serTraceA;
  FTraceSeries[1] := serTraceB;
  FTraceSeries[2] := serTraceC;
  FSiteSeries[0] := serSite1;
  FSiteSeries[1] := serSite2;
  FSiteSeries[2] := serSite3;
  FSiteSeries[3] := serSite4;
  FSiteSeries[4] := serSite5;
  FSiteSeries[5] := serSite6;
  FSiteSeries[6] := serSite7;
  FSiteSeries[7] := serSite8;
  FSnapSeries[0] := serSnap1;
  FSnapSeries[1] := serSnap2;
  FSnapSeries[2] := serSnap3;
  FSnapSeries[3] := serSnap4;
  FSnapSeries[4] := serSnap5;
  FSnapSeries[5] := serSnap6;
  FSnapSeries[6] := serSnap7;
  FSnapSeries[7] := serSnap8;
  FNodeCharts[0] := chtNode1;
  FNodeCharts[1] := chtNode2;
  FNodeCharts[2] := chtNode3;
  FNodeCharts[3] := chtNode4;
  FNodeCharts[4] := chtNode5;
  FNodeCharts[5] := chtNode6;
  FNodeSeries[0] := serNode1;
  FNodeSeries[1] := serNode2;
  FNodeSeries[2] := serNode3;
  FNodeSeries[3] := serNode4;
  FNodeSeries[4] := serNode5;
  FNodeSeries[5] := serNode6;
  for LIdx := 0 to C_NODE_STRIPS - 1 do
  begin
    FNodeCharts[LIdx].Title.Visible := False;
    FNodeCharts[LIdx].Legend.Alignment := laRight;
    FNodeCharts[LIdx].MarginTop := 4;
    if LIdx < C_NODE_STRIPS - 1 then
      FNodeCharts[LIdx].MarginBottom := 2
    else
      FNodeCharts[LIdx].MarginBottom := 4;
  end;
  FDelaySegSeries[0] := serDelaySeg1;
  FDelaySegSeries[1] := serDelaySeg2;
  FDelaySegSeries[2] := serDelaySeg3;
  FDelaySegSeries[3] := serDelaySeg4;
  FDelaySegSeries[4] := serDelaySeg5;
  FDelaySegSeries[5] := serDelaySeg6;
  FDelayCumSeries[0] := serDelayCum1;
  FDelayCumSeries[1] := serDelayCum2;
  FDelayCumSeries[2] := serDelayCum3;
  FDelayCumSeries[3] := serDelayCum4;
  FDelayCumSeries[4] := serDelayCum5;
  FDelayCumSeries[5] := serDelayCum6;
  FDelayVelSeries[0] := serDelayVel1;
  FDelayVelSeries[1] := serDelayVel2;
  FDelayVelSeries[2] := serDelayVel3;
  FDelayVelSeries[3] := serDelayVel4;
  FDelayVelSeries[4] := serDelayVel5;
  FDelayVelSeries[5] := serDelayVel6;
  SetLength(FDelaySweep, 0);
  for LIdx := 0 to C_MAX_DX_SWEEP - 1 do
  begin
    FDelaySegSeries[LIdx].TreatNulls := tnDontPaint;
    FDelayCumSeries[LIdx].TreatNulls := tnDontPaint;
    FDelayVelSeries[LIdx].TreatNulls := tnDontPaint;
  end;

  pbSpaceTime.OnMouseMove := SpaceTimeMouseMove;
  pbNodes3D.OnMouseMove := pbNodes3DMouseMove;
  rgCableMode.OnClick := rgAPPModeClick;
  rgAPPDrive.OnClick := rgAPPModeClick;
  vleAPP.OnDrawCell := vleAPPDrawCell;
  UpdateAPPEditorState;
  rgAPPViewClick(nil);
  tbViewChange(nil);
  tbRefIntervalChange(nil);
  // tab 6: the rendered equations (imgEquations, imgNomenclature) and the
  // plain-text summary (memModelInfo, hidden) are designed in Unit1.dfm

  FBusy := True;
  try
    cmbPassiveLen.ItemIndex := 0;
    cmbPropYMode.ItemIndex := 2;
    cmbNodesMode.ItemIndex := 0;
  finally
    FBusy := False;
  end;
  PageControl1.ActivePage := tsAPG;
  SetStatus('Ready. Units: ms, mV, uA/cm2, mS/cm2, uF/cm2.');
  SetReadout('');
end;

procedure TForm1.FormDestroy(Sender: TObject);
begin
  Application.OnException := nil;
  CloseAllEquationSheets;
  CloseReferenceFigures;
  tmrPlay.Enabled := False;
  tmrRefDebounce.Enabled := False;
  FHeatMap.Free;
  FSpaceBuffer.Free;
  FSpaceCache.Free;
  FNodes3DBuffer.Free;
  FAPGStore.Free;
end;

procedure TForm1.btnExitClick(Sender: TObject);
begin
  Close;
end;

procedure TForm1.FormKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  // F5 runs the simulation of the active tab, F1 opens its theory sheet,
  // F2 its reference figure, Esc stops the APP animation
  if Key = VK_F1 then
  begin
    OpenSheet(SheetForActiveTab);
    Key := 0;
  end
  else if Key = VK_F2 then
  begin
    OpenReferenceFigures;
    Key := 0;
  end
  else if Key = VK_F5 then
  begin
    if PageControl1.ActivePage = tsAPG then
      btnRunAPGClick(nil)
    else if PageControl1.ActivePage = tsPhase then
      btnRunAPGClick(nil)
    else if PageControl1.ActivePage = tsRefractory then
      btnRunRefClick(nil)
    else if PageControl1.ActivePage = tsISI then
      btnRunISIClick(nil)
    else if (PageControl1.ActivePage = tsAPP) or
            (PageControl1.ActivePage = tsAPPNodes) or
            (PageControl1.ActivePage = tsAPPDelay) then
      btnRunAPPClick(nil);
    Key := 0;
  end
  else if Key = VK_ESCAPE then
    StopPlay;
end;

{ Flat buttons (TPanel) and error log }

procedure TForm1.StyleFlatButton(AButton: TPanel; AKind: TButtonKind);
begin
  AButton.ParentBackground := False;
  AButton.BevelOuter := bvNone;
  AButton.Tag := Ord(AKind);
  AButton.Color := C_BTN_FACE[AKind];
  AButton.Font.Name := 'Segoe UI';
  AButton.Font.Size := 9;
  AButton.Font.Color := C_BTN_TEXT[AKind];
  if AKind = bkSecondary then
    AButton.Font.Style := []
  else
    AButton.Font.Style := [fsBold];
  AButton.Cursor := crHandPoint;
  TControlAccess(AButton).OnMouseEnter := FlatButtonEnter;
  TControlAccess(AButton).OnMouseLeave := FlatButtonLeave;
  TControlAccess(AButton).OnMouseDown := FlatButtonDown;
  TControlAccess(AButton).OnMouseUp := FlatButtonUp;
end;

procedure TForm1.StyleAllButtons;
begin
  StyleFlatButton(btnZoomIn, bkSecondary);
  StyleFlatButton(btnZoomOut, bkSecondary);
  StyleFlatButton(btnZoomReset, bkSecondary);
  StyleFlatButton(btnSavePNG, bkSecondary);
  StyleFlatButton(btnCopyChart, bkSecondary);
  StyleFlatButton(btnRefFigures, bkReference);
  StyleFlatButton(btnExit, bkDanger);
  StyleFlatButton(btnRunAPG, bkPrimary);
  StyleFlatButton(btnExportAPG, bkSecondary);
  StyleFlatButton(btnRunRef, bkPrimary);
  StyleFlatButton(btnExportRef, bkSecondary);
  StyleFlatButton(btnRunISI, bkPrimary);
  StyleFlatButton(btnExportISI, bkSecondary);
  StyleFlatButton(btnRunAPP, bkPrimary);
  StyleFlatButton(btnExportAPP, bkSecondary);
  StyleFlatButton(btnPlay, bkSuccess);
  StyleFlatButton(btnRunNodes, bkPrimary);
  StyleFlatButton(btnRunDelay, bkPrimary);
  StyleFlatButton(btnExportDelay, bkSecondary);
  StyleFlatButton(btnClearDelay, bkSecondary);
  StyleFlatButton(btnTheoryDelay, bkInfo);
  StyleFlatButton(btnResetModel, bkSecondary);
  StyleFlatButton(btnPresetSquid, bkSecondary);
  StyleFlatButton(btnClearAPG, bkSecondary);
  StyleFlatButton(btnClearPhase, bkSecondary);
  StyleFlatButton(btnClearRef, bkSecondary);
  StyleFlatButton(btnClearISI, bkSecondary);
  StyleFlatButton(btnClearAPP, bkSecondary);
  StyleFlatButton(btnPresetLecturer, bkSecondary);
  StyleFlatButton(btnTheoryAPG, bkInfo);
  StyleFlatButton(btnTheoryPhase, bkInfo);
  StyleFlatButton(btnTheoryRef, bkInfo);
  StyleFlatButton(btnTheoryISI, bkInfo);
  StyleFlatButton(btnSheetCable, bkInfo);
  StyleFlatButton(btnSheetFD, bkInfo);
  StyleFlatButton(btnSheet1, bkInfo);
  StyleFlatButton(btnSheet2, bkInfo);
  StyleFlatButton(btnSheet3, bkInfo);
  StyleFlatButton(btnSheet4, bkInfo);
  StyleFlatButton(btnSheet5, bkInfo);
  StyleFlatButton(btnSheet6, bkInfo);
  StyleFlatButton(btnSheetFigures, bkReference);
end;

procedure TForm1.FlatButtonEnter(Sender: TObject);
begin
  if Sender is TPanel then
    TPanel(Sender).Color := C_BTN_HOVER[TButtonKind(TPanel(Sender).Tag)];
end;

procedure TForm1.FlatButtonLeave(Sender: TObject);
begin
  if Sender is TPanel then
    TPanel(Sender).Color := C_BTN_FACE[TButtonKind(TPanel(Sender).Tag)];
end;

procedure TForm1.FlatButtonDown(Sender: TObject; Button: TMouseButton;
  Shift: TShiftState; X, Y: Integer);
begin
  if (Sender is TPanel) and (Button = mbLeft) then
    TPanel(Sender).Color := C_BTN_DOWN[TButtonKind(TPanel(Sender).Tag)];
end;

procedure TForm1.FlatButtonUp(Sender: TObject; Button: TMouseButton;
  Shift: TShiftState; X, Y: Integer);
begin
  if Sender is TPanel then
    TPanel(Sender).Color := C_BTN_HOVER[TButtonKind(TPanel(Sender).Tag)];
end;

procedure TForm1.AppendLog(const ALevel, AMsg: string);
var
  LLog: TStreamWriter;
begin
  // best effort: logging must never raise a second exception
  try
    LLog := TStreamWriter.Create(FLogFile, True, TEncoding.UTF8);
    try
      LLog.WriteLine(FormatDateTime('yyyy-mm-dd hh:nn:ss', Now) + ' [' +
        ALevel + '] tab="' + PageControl1.ActivePage.Caption + '" ' + AMsg);
    finally
      LLog.Free;
    end;
  except
    on E: Exception do
      SetStatus('Log file not writable: ' + E.Message);
  end;
end;

procedure TForm1.AppException(Sender: TObject; E: Exception);
var
  LText: string;
  LNow: Cardinal;
begin
  LText := E.ClassName + ': ' + E.Message;
  AppendLog('ERROR', LText);
  SetStatus('Error (logged): ' + LText);
  // a failing repaint would otherwise open one dialog per paint message
  LNow := GetTickCount;
  if (LText <> FLastErrorText) or (LNow - FLastErrorTick > C_ERROR_REPEAT_MS) then
  begin
    FLastErrorText := LText;
    FLastErrorTick := LNow;
    MessageDlg('An unexpected error occurred and was written to' + sLineBreak +
      FLogFile + sLineBreak + sLineBreak + LText, mtError, [mbOK], 0);
  end;
end;

{ Parameter editors (TValueListEditor, Key = Value) }

procedure TForm1.SetupEditor(AEditor: TValueListEditor);
begin
  // column titles and widths are designed in Unit1.dfm
  AEditor.Strings.Clear;
end;

procedure TForm1.AddParam(AEditor: TValueListEditor; const AKey: string;
  const AValue: Double);
begin
  AEditor.Strings.Add(AKey + '=' + FloatToStr(AValue, FFmt));
end;

function TForm1.ParamValue(AEditor: TValueListEditor;
  const AKey: string): Double;
var
  LText: string;
begin
  // Accept both '.' and ',' as decimal separator (Indonesian locale)
  LText := Trim(StringReplace(AEditor.Values[AKey], ',', '.', [rfReplaceAll]));
  if not TryStrToFloat(LText, Result, FFmt) then
    raise EConvertError.CreateFmt('Invalid number "%s" for parameter "%s".',
      [AEditor.Values[AKey], AKey]);
end;

function TForm1.ParamInt(AEditor: TValueListEditor;
  const AKey: string): Integer;
begin
  Result := Round(ParamValue(AEditor, AKey));
end;

procedure TForm1.InitModelEditor;
var
  LParams: THHParams;
begin
  LParams := DefaultHHParams;
  SetupEditor(vleModel);
  AddParam(vleModel, K_GNA, LParams.GNa0);
  AddParam(vleModel, K_GK, LParams.GK0);
  AddParam(vleModel, K_GL, LParams.GL0);
  AddParam(vleModel, K_VNA, LParams.VNa);
  AddParam(vleModel, K_VK, LParams.VK);
  AddParam(vleModel, K_VL, LParams.VL);
  AddParam(vleModel, K_CM, LParams.Cm);
  AddParam(vleModel, K_TEMP, LParams.TempC);
end;

procedure TForm1.InitAPGStore;
begin
  // Values of every APG parameter; only the rows relevant to the selected
  // protocol are shown in vleAPG (see RebuildAPGEditor).
  FAPGStore.Clear;
  FAPGStore.Values[K_JBASE] := '0';
  FAPGStore.Values[K_JLEVEL] := '-10';
  FAPGStore.Values[K_TON] := '1';
  FAPGStore.Values[K_TOFF] := '61';
  FAPGStore.Values[K_JP1] := '-40';
  FAPGStore.Values[K_JP2] := '-40';
  FAPGStore.Values[K_PW] := '0.5';
  FAPGStore.Values[K_PINT] := '15';
  FAPGStore.Values[K_DT] := '0.01';
  FAPGStore.Values[K_TEND] := '70';
  SetupEditor(vleAPG);
end;

procedure TForm1.RebuildAPGEditor;
var
  LKeys: TArray<string>;
  LIdx: Integer;
begin
  // keep what the user typed in the rows that are currently visible
  for LIdx := 0 to vleAPG.Strings.Count - 1 do
    FAPGStore.Values[vleAPG.Strings.Names[LIdx]] :=
      vleAPG.Strings.ValueFromIndex[LIdx];
  case rgProtocol.ItemIndex of
    1:
      LKeys := [K_DT, K_TEND];
    2:
      LKeys := [K_JBASE, K_JP1, K_JP2, K_TON, K_PW, K_PINT, K_DT, K_TEND];
  else
    LKeys := [K_JBASE, K_JLEVEL, K_TON, K_TOFF, K_DT, K_TEND];
  end;
  vleAPG.Strings.BeginUpdate;
  try
    vleAPG.Strings.Clear;
    for LIdx := 0 to High(LKeys) do
      vleAPG.Strings.Add(LKeys[LIdx] + '=' + FAPGStore.Values[LKeys[LIdx]]);
  finally
    vleAPG.Strings.EndUpdate;
  end;
end;

procedure TForm1.InitAPPEditor;
begin
  // Default = full passive RC cable (a = 50 um, lambda = 3.23 mm, dx = 0.40 mm,
  // L = 10.0 mm, 26 nodes = 25 segments, r = 0.4414 <= 0.5 FTCS stable) driven
  // at x = 0 by the active APG waveform of tab 1. Tab 5 3D red wireframe mesh
  // and Tab 6 propagation curves (t(x), dt(x), v(x)) stay 100% synchronized.
  ApplyAPPPreset(PassiveFullCableParams, C_MODE_PASSIVE, C_DRIVE_APG,
    C_SCHEME_FTCS);
end;

function TForm1.PassiveFullCableParams: TCableParams;
begin
  // Full passive RC cable (a = 50 um, Ri = 35.4 ohm.cm, D = 0.07062 cm2/ms,
  // lambda = 3.229 mm): L = 10.0 mm = 3.10 * lambda at dx = 0.40 mm (26 nodes,
  // 25 segments) shows clear full-length electrotonic attenuation (4.7% at x = L)
  // in the 3D red mesh and 25 discrete points on every Tab 6 curve.
  Result := DefaultCableParams;
  Result.RadiusUm := 50.0;
  Result.LengthCm := 1.0;          // 25 * 0.4 mm = 10.0 mm (26 nodes)
  Result.DxCm := 0.04;             // h = 0.40 mm (r = 0.4414 <= 0.5)
  Result.Dt := 0.01;               // k = 10 us
  Result.TEnd := 60.0;
  Result.StimLengthCm := 0.04;
  Result.PulseCount := 4;
  Result.PulseInterval := 15.0;
end;

function TForm1.FixedNodeCableParams: TCableParams;
begin
  // 5-segment passive cable (a = 50 um = 0.005 cm, Ri = 35.4 ohm.cm,
  // D = 0.07062 cm2/ms, lambda = 3.23 mm) so L = 2 mm < lambda exhibits
  // monotone dt_seg decrease and L = 2..5 mm (dx = 0.4..1.0 mm) spans the
  // transition from short sealed-end cable to long passive cable.
  Result := DefaultCableParams;
  Result.RadiusUm := 50.0;
  Result.LengthCm := 0.2;          // 5 * 0.4 mm = 2.0 mm
  Result.DxCm := 0.04;             // h = 0.4 mm (r = 0.4414 <= 0.5)
  Result.Dt := 0.01;               // k = 10 us
  Result.TEnd := 60.0;
  Result.StimLengthCm := 0.04;
  Result.PulseCount := 4;
  Result.PulseInterval := 15.0;
end;

function TForm1.LecturerCableParams: TCableParams;
begin
  // 2 mm cable with dx = 0.4 mm and dt = 10 us as in the lecturer's APP
  // simulation. A radius of 5 um gives a passive length constant of about
  // 1 mm, so the attenuation over 2 mm is of the size shown in the
  // lecturer's result; the HH membrane is unchanged (ISS-023, ISS-029).
  Result := DefaultCableParams;
  Result.RadiusUm := 5.0;
  Result.LengthCm := 0.2;          // 2 mm
  Result.DxCm := 0.04;             // h = 0.4 mm
  Result.Dt := 0.01;               // k = 10 us
  Result.TEnd := 60.0;
  Result.StimLengthCm := 0.04;     // used by the pulse drive only
  Result.PulseCount := 4;
  Result.PulseInterval := 15.0;
end;

procedure TForm1.ApplyAPPPreset(const ACable: TCableParams; AMode, ADrive,
  AScheme: Integer);
begin
  StopPlay;
  FillAPPEditor(ACable, C_SITES_DEFAULT);
  rgCableMode.ItemIndex := AMode;
  rgAPPDrive.ItemIndex := ADrive;
  rgAPPScheme.ItemIndex := AScheme;
  UpdateAPPEditorState;
end;

function TForm1.IsAPPParamActive(const AKey: string): Boolean;
begin
  // Pulse parameters apply only when Excitation = Current pulses;
  // Passive gm applies only when Cable membrane model = Passive RC.
  if (AKey = K_CJ) or (AKey = K_CDUR) or (AKey = K_CSL) or
     (AKey = K_CNP) or (AKey = K_CPI) then
    Result := rgAPPDrive.ItemIndex = C_DRIVE_PULSES
  else if AKey = K_CGM then
    Result := rgCableMode.ItemIndex = C_MODE_PASSIVE
  else
    Result := True;
end;

procedure TForm1.UpdateAPPEditorState;
var
  LRow: Integer;
  LKey: string;
begin
  if vleAPP.EditorMode then
    vleAPP.EditorMode := False;
  for LRow := 1 to vleAPP.RowCount - 1 do
  begin
    LKey := vleAPP.Keys[LRow];
    if LKey <> '' then
      vleAPP.ItemProps[LKey].ReadOnly := not IsAPPParamActive(LKey);
  end;
  vleAPP.Invalidate;
end;

procedure TForm1.rgAPPModeClick(Sender: TObject);
begin
  if csLoading in ComponentState then
    Exit;
  UpdateAPPEditorState;
end;

procedure TForm1.vleAPPDrawCell(Sender: TObject; ACol, ARow: LongInt;
  Rect: TRect; State: TGridDrawState);
var
  LKey, LText: string;
begin
  if (ARow < 1) or (ARow >= vleAPP.RowCount) then
    Exit;
  LKey := vleAPP.Keys[ARow];
  if IsAPPParamActive(LKey) then
    Exit;
  // Dim inactive parameter rows (~40% contrast) so editable vs read-only rows
  // are immediately distinguishable without removing them from the grid.
  vleAPP.Canvas.Brush.Style := bsSolid;
  vleAPP.Canvas.Brush.Color := TColor($00F7F5F3);  // RGB(243, 245, 247)
  vleAPP.Canvas.FillRect(Rect);
  vleAPP.Canvas.Font.Assign(vleAPP.Font);
  vleAPP.Canvas.Font.Color := TColor($00C6BCB4);  // RGB(180, 188, 198)
  LText := vleAPP.Cells[ACol, ARow];
  vleAPP.Canvas.TextRect(Rect, Rect.Left + 4, Rect.Top + 2, LText);
end;

procedure TForm1.FillAPPEditor(const ACable: TCableParams; ASites: Integer);
begin
  // lengths are shown in mm; RoundTo removes binary noise of cm * 10
  SetupEditor(vleAPP);
  AddParam(vleAPP, K_CA, ACable.RadiusUm);
  AddParam(vleAPP, K_CRI, ACable.RiOhmCm);
  AddParam(vleAPP, K_CRO, ACable.RoOhmPerCm);
  AddParam(vleAPP, K_CLEN, RoundTo(ACable.LengthCm * C_MM_PER_CM, -6));
  AddParam(vleAPP, K_CDX, RoundTo(ACable.DxCm * C_MM_PER_CM, -6));
  AddParam(vleAPP, K_CDT, ACable.Dt);
  AddParam(vleAPP, K_CTEND, ACable.TEnd);
  AddParam(vleAPP, K_CJ, ACable.StimAmp);
  AddParam(vleAPP, K_CDUR, ACable.StimDur);
  AddParam(vleAPP, K_CSL, RoundTo(ACable.StimLengthCm * C_MM_PER_CM, -6));
  // gm of the passive cable = chord conductance of the resting HH membrane
  AddParam(vleAPP, K_CGM, RoundTo(RestingConductance(DefaultHHParams), -4));
  AddParam(vleAPP, K_CSITES, ASites);
  AddParam(vleAPP, K_CNP, ACable.PulseCount);
  AddParam(vleAPP, K_CPI, ACable.PulseInterval);
end;

procedure TForm1.btnPresetSquidClick(Sender: TObject);
begin
  ApplyAPPPreset(DefaultCableParams, C_MODE_ACTIVE, C_DRIVE_PULSES,
    C_SCHEME_FTCS);
  SetStatus('Preset: squid giant axon, active cable, one current pulse ' +
    '(a = 238 um, 60 mm axon, h = 1 mm). Press Run APP simulation.');
end;

procedure TForm1.btnPresetLecturerClick(Sender: TObject);
begin
  ApplyAPPPreset(LecturerCableParams, C_MODE_PASSIVE, C_DRIVE_APG,
    C_SCHEME_FTCS);
  FBusy := True;
  try
    cmbPassiveLen.ItemIndex := 3;
  finally
    FBusy := False;
  end;
  SetStatus('Preset: lecturer scale, passive cable driven by the APG ' +
    'waveform of tab 1 (2 mm, a = 5 um, dx = 0.4 mm, dt = 10 us, 60 ms). ' +
    'Press Run APP simulation.');
end;

function TForm1.ActiveAPGProtocolSummary: string;
var
  LStim: TStimulus;
begin
  BuildAPGStimulus(LStim);
  case LStim.Kind of
    skLecturerStaircase:
      Result := 'APG: Lecturer staircase (-5/-10/-20)';
    skPairedPulse:
      Result := Format('APG: Paired pulse (J1=%s, int=%s ms)',
        [FloatText(LStim.JLevel, 1), FloatText(LStim.Interval, 1)]);
  else
    Result := Format('APG: Step %s uA/cm2 (%s-%s ms)',
      [FloatText(LStim.JLevel, 1), FloatText(LStim.TOn, 0),
       FloatText(LStim.TOff, 0)]);
  end;
end;

function TForm1.ReadModelParams: THHParams;
begin
  Result.GNa0 := ParamValue(vleModel, K_GNA);
  Result.GK0 := ParamValue(vleModel, K_GK);
  Result.GL0 := ParamValue(vleModel, K_GL);
  Result.VNa := ParamValue(vleModel, K_VNA);
  Result.VK := ParamValue(vleModel, K_VK);
  Result.VL := ParamValue(vleModel, K_VL);
  Result.Cm := ParamValue(vleModel, K_CM);
  Result.TempC := ParamValue(vleModel, K_TEMP);
  if Result.Cm <= 0.0 then
    raise EConvertError.Create('Cm must be positive.');
  if (Result.GNa0 < 0.0) or (Result.GK0 < 0.0) or (Result.GL0 < 0.0) then
    raise EConvertError.Create('Conductances must not be negative.');
end;

function TForm1.SelectedMethod: TIntegrator;
begin
  if rgMethod.ItemIndex = 1 then
    Result := imLecturerRK4
  else
    Result := imCoupledRK4;
end;

function TForm1.FloatText(const AValue: Double; const ADigits: Integer): string;
begin
  if IsNan(AValue) then
    Result := 'n/a'
  else
    Result := FloatToStrF(AValue, ffFixed, 15, ADigits, FFmt);
end;

{ Chart styling (series are created at run time; the .dfm only holds charts) }

procedure TForm1.RegisterChart(AChart: TChart; AGroup: Integer);
var
  LCount: Integer;
begin
  // Look and series of the chart come from Unit1.dfm (2D, title, axis
  // titles, legend check boxes, Okabe-Ito colours, OnZoom/OnMouseMove...).
  // Registration adds it to the zoom, export and synchronisation logic.
  LCount := Length(FCharts);
  SetLength(FCharts, LCount + 1);
  FCharts[LCount] := AChart;
  AChart.Tag := AGroup;
  AChart.Zoom.Pen.Color := C_BLUE;
  AChart.OnGetLegendText := ChartGetLegendText;
end;

procedure TForm1.FinishChart(AChart: TChart);
var
  LIdx, LShown, LWidth: Integer;
  LSeries: TChartSeries;
  LTitle: string;
  LIsDelayChart, LIsNodeChart: Boolean;
begin
  LIsDelayChart := (AChart = chtDelaySeg) or (AChart = chtDelayCum) or
    (AChart = chtDelayVel);
  LIsNodeChart := (AChart = chtNode1) or (AChart = chtNode2) or
    (AChart = chtNode3) or (AChart = chtNode4) or
    (AChart = chtNode5) or (AChart = chtNode6);
  // adaptive line width: thicker for few series, thinner for many
  LShown := 0;
  for LIdx := 0 to AChart.SeriesCount - 1 do
    if AChart.Series[LIdx].ShowInLegend then
      Inc(LShown);
  for LIdx := 0 to AChart.SeriesCount - 1 do
  begin
    LSeries := AChart.Series[LIdx];
    if LSeries.Tag = C_TAG_EMPH then
      LWidth := C_WIDTH_EMPH
    else if LIsDelayChart or LIsNodeChart or (LShown <= C_FEW_SERIES) then
      LWidth := C_WIDTH_FEW
    else
      LWidth := C_WIDTH_MANY;
    if LSeries is TFastLineSeries then
      TFastLineSeries(LSeries).LinePen.Width := LWidth
    else if LSeries is TLineSeries then
      TLineSeries(LSeries).LinePen.Width := LWidth;
  end;
  // Reset TeeChart Standard's cached Legend.Items and clear Items.Custom
  // before restoring Legend.Visible. Otherwise OnGetLegendText leaves
  // FItems.Custom = True with a stale item count, causing DrawItemSymbol to
  // dereference a nil series (read of 0x00000040) whenever the active
  // ShowInLegend series count decreases (ISS-028, ISS-125, ISS-126).
  for LIdx := 0 to AChart.SeriesCount - 1 do
  begin
    LTitle := AChart.Series[LIdx].Title;
    AChart.Series[LIdx].LegendTitle := LTitle;
    AChart.Series[LIdx].Title := LTitle + ' ';
    AChart.Series[LIdx].Title := LTitle;
  end;
  AChart.Legend.Visible := False;
  AChart.Legend.Items.Clear;
  AChart.Legend.Items.Custom := False;
  if LIsDelayChart or LIsNodeChart then
    AChart.Legend.Visible := LShown >= 1
  else
    AChart.Legend.Visible := LShown > 1;
  ResetChart(AChart);
  AChart.Invalidate;
end;

procedure TForm1.ClearChart(AChart: TChart);
var
  LIdx: Integer;
begin
  // the series are designed on the form and kept for the life of the
  // program; clearing removes their points only (see also ISS-020)
  for LIdx := 0 to AChart.SeriesCount - 1 do
    AChart.Series[LIdx].Clear;
  AChart.Legend.Items.Clear;
  AChart.Legend.Items.Custom := False;
end;

procedure TForm1.ChartGetLegendText(Sender: TCustomAxisPanel;
  LegendStyle: TLegendStyle; Index: Integer; var LegendText: string);
var
  LChart: TChart;
  LIdx, LPos: Integer;
begin
  // Guard against TeeChart Standard retaining design-time legend strings when
  // series titles change dynamically across cable presets (ISS-028, ISS-125).
  if not (Sender is TChart) then
    Exit;
  LChart := TChart(Sender);
  if not (LegendStyle in [lsAuto, lsSeries]) then
    Exit;
  LPos := 0;
  for LIdx := 0 to LChart.SeriesCount - 1 do
    if LChart.Series[LIdx].ShowInLegend and LChart.Series[LIdx].Legend.Visible then
    begin
      if LPos = Index then
      begin
        LegendText := LChart.Series[LIdx].Title;
        Exit;
      end;
      Inc(LPos);
    end;
end;

{ Chart interaction: active target, read-out, zoom, synchronisation, export }

procedure TForm1.SetActiveTarget(AControl: TControl);
begin
  if FActiveTarget = AControl then
    Exit;
  FActiveTarget := AControl;
  if AControl is TChart then
  begin
    if Trim(TChart(AControl).Title.Text.Text) <> '' then
      lblActiveChart.Caption := 'Active chart: ' +
        Trim(TChart(AControl).Title.Text.Text)
    else if TChart(AControl).SeriesCount > 0 then
      lblActiveChart.Caption := 'Active chart: Vm(t) at ' +
        TChart(AControl).Series[0].Title
    else
      lblActiveChart.Caption := 'Active chart: node plot';
  end
  else if (AControl = pbSpaceTime) or (AControl = pbNodes3D) then
    lblActiveChart.Caption := 'Active chart: 3D space-time view'
  else
    lblActiveChart.Caption := 'Active chart: none';
end;

procedure TForm1.ChartMouseMove(Sender: TObject; Shift: TShiftState;
  X, Y: Integer);
var
  LChart: TChart;
begin
  // TeeChart may pass a sender that is not the chart itself: never use 'as'
  if not (Sender is TChart) then
    Exit;
  LChart := TChart(Sender);
  SetActiveTarget(LChart);
  if (LChart.SeriesCount > 0) and PtInRect(LChart.ChartRect, Point(X, Y)) then
    SetReadout(Format('%s = %s   |   %s = %s',
      [LChart.BottomAxis.Title.Caption,
       FloatText(LChart.BottomAxis.CalcPosPoint(X), 3),
       LChart.LeftAxis.Title.Caption,
       FloatText(LChart.LeftAxis.CalcPosPoint(Y), 3)]))
  else
    SetReadout('');
end;

procedure TForm1.ChartDblClick(Sender: TObject);
begin
  if Sender is TChart then
    ResetChart(TChart(Sender));
end;

procedure TForm1.ChartZoomed(Sender: TObject);
begin
  if Sender is TChart then
    SyncGroup(TChart(Sender), False);
end;

procedure TForm1.ChartUnzoomed(Sender: TObject);
begin
  if Sender is TChart then
    SyncGroup(TChart(Sender), True);
end;

procedure TForm1.SyncGroup(ASource: TChart; AReset: Boolean);
var
  LIdx: Integer;
  LTarget: TChart;
begin
  // charts of the same group (same Tag > 0) share the time axis
  if FSyncing or (ASource.Tag = C_GROUP_NONE) then
    Exit;
  FSyncing := True;
  try
    for LIdx := 0 to High(FCharts) do
    begin
      LTarget := FCharts[LIdx];
      if (LTarget <> ASource) and (LTarget.Tag = ASource.Tag) and
         (LTarget.SeriesCount > 0) then
      begin
        if AReset then
          LTarget.BottomAxis.Automatic := True
        else
          LTarget.BottomAxis.SetMinMax(ASource.BottomAxis.Minimum,
            ASource.BottomAxis.Maximum);
      end;
    end;
  finally
    FSyncing := False;
  end;
end;

procedure TForm1.ZoomAxis(AAxis: TChartAxis; const AFactor, ACenter: Double);
var
  LMin, LMax: Double;
begin
  LMin := AAxis.Minimum;
  LMax := AAxis.Maximum;
  if LMax <= LMin then
    Exit;
  AAxis.SetMinMax(ACenter + (LMin - ACenter) * AFactor,
    ACenter + (LMax - ACenter) * AFactor);
end;

procedure TForm1.ZoomChart(AChart: TChart; const AFactor: Double;
  AUseCursor: Boolean; const APoint: TPoint; AXOnly: Boolean);
var
  LInside: Boolean;
  LCx, LCy, LCr: Double;
begin
  if AChart.SeriesCount = 0 then
    Exit;
  LInside := AUseCursor and PtInRect(AChart.ChartRect, APoint);
  if LInside then
  begin
    LCx := AChart.BottomAxis.CalcPosPoint(APoint.X);
    LCy := AChart.LeftAxis.CalcPosPoint(APoint.Y);
    LCr := AChart.RightAxis.CalcPosPoint(APoint.Y);
  end
  else
  begin
    LCx := 0.5 * (AChart.BottomAxis.Minimum + AChart.BottomAxis.Maximum);
    LCy := 0.5 * (AChart.LeftAxis.Minimum + AChart.LeftAxis.Maximum);
    LCr := 0.5 * (AChart.RightAxis.Minimum + AChart.RightAxis.Maximum);
  end;
  ZoomAxis(AChart.BottomAxis, AFactor, LCx);
  if not AXOnly then
  begin
    // a logarithmic axis is zoomed by TeeChart itself (drag box) only
    if not AChart.LeftAxis.Logarithmic then
      ZoomAxis(AChart.LeftAxis, AFactor, LCy);
    ZoomAxis(AChart.RightAxis, AFactor, LCr);
  end;
  SyncGroup(AChart, False);
end;

procedure TForm1.ResetChart(AChart: TChart);
begin
  AChart.BottomAxis.Automatic := True;
  AChart.LeftAxis.Automatic := True;
  AChart.RightAxis.Automatic := True;
  AChart.TopAxis.Automatic := True;
  SyncGroup(AChart, True);
end;

procedure TForm1.MouseWheelHandler(var Message: TMessage);
var
  LWin: TWinControl;
  LDelta: SmallInt;
  LKeys: Word;
  LFactor: Double;
begin
  // VCL routes every WM_MOUSEWHEEL of a child control through the form's
  // MouseWheelHandler first. A wheel over a chart is consumed here (zoom at
  // the cursor) so that TeeChart's own wheel scrolling, which raised
  // EInvalidCast through OnScroll (ISS-019), never runs. Any other control
  // (memo, grid, scroll box) keeps the default VCL behaviour.
  LWin := FindVCLWindow(Mouse.CursorPos);
  if LWin is TChart then
  begin
    LDelta := SmallInt(HiWord(Message.WParam));
    LKeys := LoWord(Message.WParam);
    if LDelta > 0 then
      LFactor := C_ZOOM_IN
    else
      LFactor := C_ZOOM_OUT;
    ZoomChart(TChart(LWin), LFactor, True,
      LWin.ScreenToClient(Mouse.CursorPos), (LKeys and MK_SHIFT) <> 0);
    Message.Result := 1;
  end
  else
    inherited MouseWheelHandler(Message);
end;

procedure TForm1.btnZoomInClick(Sender: TObject);
begin
  if FActiveTarget is TChart then
    ZoomChart(TChart(FActiveTarget), C_ZOOM_IN, False, Point(0, 0))
  else
    SetStatus('Move the mouse over a chart to select it, then zoom.');
end;

procedure TForm1.btnZoomOutClick(Sender: TObject);
begin
  if FActiveTarget is TChart then
    ZoomChart(TChart(FActiveTarget), C_ZOOM_OUT, False, Point(0, 0))
  else
    SetStatus('Move the mouse over a chart to select it, then zoom.');
end;

procedure TForm1.btnZoomResetClick(Sender: TObject);
begin
  if FActiveTarget is TChart then
    ResetChart(TChart(FActiveTarget))
  else
    SetStatus('Move the mouse over a chart to select it, then reset.');
end;

function TForm1.RenderActiveTarget: TBitmap;
begin
  // caller owns the returned bitmap
  Result := nil;
  if FActiveTarget is TChart then
  begin
    Result := TBitmap.Create;
    Result.PixelFormat := pf24bit;
    Result.SetSize(FActiveTarget.Width, FActiveTarget.Height);
    TChart(FActiveTarget).Draw(Result.Canvas,
      Rect(0, 0, FActiveTarget.Width, FActiveTarget.Height));
  end
  else if FActiveTarget = pbSpaceTime then
  begin
    Result := TBitmap.Create;
    Result.PixelFormat := pf24bit;
    Result.SetSize(pbSpaceTime.Width, pbSpaceTime.Height);
    DrawSpaceTime(Result.Canvas, pbSpaceTime.Width, pbSpaceTime.Height);
  end
  else if FActiveTarget = pbNodes3D then
  begin
    Result := TBitmap.Create;
    Result.PixelFormat := pf24bit;
    Result.SetSize(pbNodes3D.Width, pbNodes3D.Height);
    Result.Canvas.Brush.Color := clWhite;
    Result.Canvas.FillRect(Rect(0, 0, pbNodes3D.Width, pbNodes3D.Height));
    if FCableValid then
    begin
      DrawMesh(Result.Canvas, pbNodes3D.Width, pbNodes3D.Height, slSurface);
      DrawMesh(Result.Canvas, pbNodes3D.Width, pbNodes3D.Height, slOverlay);
    end;
  end;
end;

procedure TForm1.btnSavePNGClick(Sender: TObject);
var
  LBmp: TBitmap;
  LPng: TPngImage;
begin
  LBmp := RenderActiveTarget;
  if LBmp = nil then
  begin
    SetStatus('Move the mouse over a chart to select it, then save.');
    Exit;
  end;
  try
    SaveDialogPNG.FileName := 'chart.png';
    if SaveDialogPNG.Execute then
    begin
      LPng := TPngImage.Create;
      try
        LPng.Assign(LBmp);
        LPng.SaveToFile(SaveDialogPNG.FileName);
      finally
        LPng.Free;
      end;
      SetStatus('Saved ' + SaveDialogPNG.FileName);
    end;
  finally
    LBmp.Free;
  end;
end;

procedure TForm1.btnCopyChartClick(Sender: TObject);
var
  LBmp: TBitmap;
begin
  LBmp := RenderActiveTarget;
  if LBmp = nil then
  begin
    SetStatus('Move the mouse over a chart to select it, then copy.');
    Exit;
  end;
  try
    Clipboard.Assign(LBmp);
    SetStatus('Chart copied to the clipboard.');
  finally
    LBmp.Free;
  end;
end;

procedure TForm1.SetStatus(const AMsg: string);
begin
  StatusBar1.Panels[0].Text := AMsg;
end;

procedure TForm1.SetReadout(const AMsg: string);
begin
  StatusBar1.Panels[1].Text := AMsg;
end;

procedure TForm1.ShowError(const AMsg: string);
begin
  // handled errors (invalid input, unstable scheme, ...) are logged as WARN
  AppendLog('WARN', AMsg);
  SetStatus('Error: ' + AMsg);
  MessageDlg(AMsg, mtError, [mbOK], 0);
end;

procedure TForm1.SaveLines(ALines: TStrings; const ADefaultName: string);
begin
  SaveDialog1.FileName := ADefaultName;
  if SaveDialog1.Execute then
  begin
    ALines.SaveToFile(SaveDialog1.FileName, TEncoding.UTF8);
    SetStatus('Saved ' + SaveDialog1.FileName);
  end;
end;

{ Tab 1 and 2: action potential generation (RK4) and gating phase plots }

procedure TForm1.rgProtocolClick(Sender: TObject);
begin
  if (csLoading in ComponentState) or (FAPGStore = nil) then
    Exit;
  RebuildAPGEditor;
end;

procedure TForm1.BuildAPGStimulus(out AStim: TStimulus);
begin
  // stimulus of tab 1; also used as the source of the APG waveform that
  // drives the cable at x = 0 in tab 5
  AStim := DefaultStimulus;
  case rgProtocol.ItemIndex of
    1:
      AStim.Kind := skLecturerStaircase;
    2:
      begin
        AStim.Kind := skPairedPulse;
        AStim.JBase := ParamValue(vleAPG, K_JBASE);
        AStim.TOn := ParamValue(vleAPG, K_TON);
        AStim.JLevel := ParamValue(vleAPG, K_JP1);
        AStim.JLevel2 := ParamValue(vleAPG, K_JP2);
        AStim.PulseWidth := ParamValue(vleAPG, K_PW);
        AStim.Interval := ParamValue(vleAPG, K_PINT);
        if AStim.PulseWidth <= 0.0 then
          raise EConvertError.Create('Pulse width must be positive.');
        if AStim.Interval < AStim.PulseWidth then
          raise EConvertError.Create(
            'Pulse interval must not be shorter than the pulse width.');
      end;
  else
    AStim.Kind := skStep;
    AStim.JBase := ParamValue(vleAPG, K_JBASE);
    AStim.JLevel := ParamValue(vleAPG, K_JLEVEL);
    AStim.TOn := ParamValue(vleAPG, K_TON);
    AStim.TOff := ParamValue(vleAPG, K_TOFF);
    if AStim.TOff <= AStim.TOn then
      raise EConvertError.Create('t_off must be larger than t_on.');
  end;
end;

procedure TForm1.btnRunAPGClick(Sender: TObject);
var
  LParams: THHParams;
  LStim: TStimulus;
  LDt, LTEnd: Double;
begin
  try
    LParams := ReadModelParams;
    BuildAPGStimulus(LStim);
    LDt := ParamValue(vleAPG, K_DT);
    LTEnd := ParamValue(vleAPG, K_TEND);

    Screen.Cursor := crHourGlass;
    try
      SimulateAPG(LParams, LStim, LDt, LTEnd, SelectedMethod, FAPG);
    finally
      Screen.Cursor := crDefault;
    end;
    FAPGValid := True;
    PlotAPG;
    PlotPhase(LParams);
    ReportAPG(LStim, LDt, LTEnd);
    SetStatus(Format('APG finished: %d samples, %d action potentials.',
      [FAPG.Count, Length(FAPG.SpikeTimes)]));
  except
    on E: Exception do
      ShowError(E.Message);
  end;
end;

procedure TForm1.PlotAPG;
var
  LIdx, LStride: Integer;
begin
  // series of the four APG charts are designed in Unit1.dfm; JL (about
  // +/-25 uA/cm2) is on the right axis because it would be invisible next
  // to JNa and JK (about +/-800 uA/cm2), Jin is on the right axis of chtVm
  ClearChart(chtVm);
  ClearChart(chtCurrents);
  ClearChart(chtGates);
  ClearChart(chtConductance);
  // at most about 8000 points per series keeps TeeChart responsive
  LStride := Max(1, FAPG.Count div 8000);
  LIdx := 0;
  while LIdx < FAPG.Count do
  begin
    serVm.AddXY(FAPG.T[LIdx], FAPG.Vm[LIdx]);
    serJin.AddXY(FAPG.T[LIdx], FAPG.Jin[LIdx]);
    serJNa.AddXY(FAPG.T[LIdx], FAPG.JNa[LIdx]);
    serJK.AddXY(FAPG.T[LIdx], FAPG.JK[LIdx]);
    serJL.AddXY(FAPG.T[LIdx], FAPG.JL[LIdx]);
    serM.AddXY(FAPG.T[LIdx], FAPG.M[LIdx]);
    serH.AddXY(FAPG.T[LIdx], FAPG.H[LIdx]);
    serN.AddXY(FAPG.T[LIdx], FAPG.N[LIdx]);
    serGNa.AddXY(FAPG.T[LIdx], FAPG.GNa[LIdx]);
    serGK.AddXY(FAPG.T[LIdx], FAPG.GK[LIdx]);
    Inc(LIdx, LStride);
  end;
  FinishChart(chtVm);
  FinishChart(chtCurrents);
  FinishChart(chtGates);
  FinishChart(chtConductance);
end;

procedure TForm1.PlotPhase(const AParams: THHParams);
const
  C_VM_FROM = -100.0;   // range of the steady-state curves (mV)
  C_VM_TO = 50.0;
  C_VM_STEP = 0.5;
var
  LIdx, LStride, LCount: Integer;
  LPhi, LVm, LV: Double;
  LRates: THHRates;
begin
  // Phase plots in the style of the senior reference (gate vs Vm), with the
  // steady-state curve x_inf(Vm) for comparison: the loop is the delay of
  // each gate behind x_inf, whose size is set by tau_x(Vm). Trajectories are
  // dots taken at a constant time stride, so the dot spacing shows how fast
  // the state moves (dense = slow recovery, sparse = AP upstroke).
  ClearChart(chtPhaseM);
  ClearChart(chtPhaseH);
  ClearChart(chtPhaseN);
  ClearChart(chtTau);

  LStride := Max(1, FAPG.Count div 4000);
  LIdx := 0;
  while LIdx < FAPG.Count do
  begin
    serTrajM.AddXY(FAPG.Vm[LIdx], FAPG.M[LIdx]);
    serTrajH.AddXY(FAPG.Vm[LIdx], FAPG.H[LIdx]);
    serTrajN.AddXY(FAPG.Vm[LIdx], FAPG.N[LIdx]);
    Inc(LIdx, LStride);
  end;

  LPhi := TemperatureFactor(AParams);
  LCount := Round((C_VM_TO - C_VM_FROM) / C_VM_STEP);
  for LIdx := 0 to LCount do
  begin
    LVm := C_VM_FROM + LIdx * C_VM_STEP;
    LV := V_REST_ABS - LVm;            // HH displacement: v = -(Vm + 70)
    LRates := ComputeRates(LV, LPhi);
    serInfM.AddXY(LVm, LRates.Am / (LRates.Am + LRates.Bm));
    serInfH.AddXY(LVm, LRates.Ah / (LRates.Ah + LRates.Bh));
    serInfN.AddXY(LVm, LRates.An / (LRates.An + LRates.Bn));
    serTauM.AddXY(LVm, 1.0 / (LRates.Am + LRates.Bm));
    serTauH.AddXY(LVm, 1.0 / (LRates.Ah + LRates.Bh));
    serTauN.AddXY(LVm, 1.0 / (LRates.An + LRates.Bn));
  end;
  FinishChart(chtPhaseM);
  FinishChart(chtPhaseH);
  FinishChart(chtPhaseN);
  FinishChart(chtTau);
end;

procedure TForm1.ReportAPG(const AStim: TStimulus; const ADt, ATEnd: Double);
var
  LLines: TStrings;
  LIdx, LCount: Integer;
  LSpan: Double;
begin
  LLines := memAPG.Lines;
  LLines.BeginUpdate;
  try
    LLines.Clear;
    case AStim.Kind of
      skStep:
        LLines.Add(Format('Protocol : step %s uA/cm2, %s-%s ms (baseline %s)',
          [FloatText(AStim.JLevel, 2), FloatText(AStim.TOn, 2),
           FloatText(AStim.TOff, 2), FloatText(AStim.JBase, 2)]));
      skLecturerStaircase:
        LLines.Add('Protocol : lecturer staircase -5/-10/-20/0 uA/cm2 ' +
          '(0-25/25-38/38-50/>50 ms)');
      skPairedPulse:
        LLines.Add(Format('Protocol : paired pulse J1=%s, J2=%s uA/cm2, ' +
          'width %s ms, interval %s ms',
          [FloatText(AStim.JLevel, 2), FloatText(AStim.JLevel2, 2),
           FloatText(AStim.PulseWidth, 2), FloatText(AStim.Interval, 2)]));
    end;
    if SelectedMethod = imCoupledRK4 then
      LLines.Add('Method   : coupled RK4 on [v, m, h, n]')
    else
      LLines.Add('Method   : lecturer sequential RK4');
    LLines.Add(Format('dt = %s ms, T = %s ms, rest Vm = %s mV',
      [FloatText(ADt, 4), FloatText(ATEnd, 1), FloatText(FAPG.Vm[0], 2)]));
    LCount := Length(FAPG.SpikeTimes);
    LLines.Add(Format('Action potentials (Vm crosses 0 mV): %d', [LCount]));
    if LCount > 0 then
    begin
      LLines.Add(' #   t_cross(ms)  t_peak(ms)  Vpeak(mV)  ISI(ms)');
      for LIdx := 0 to LCount - 1 do
        if LIdx = 0 then
          LLines.Add(Format('%2d   %9s   %9s   %8s      -',
            [LIdx + 1, FloatText(FAPG.SpikeCross[LIdx], 2),
             FloatText(FAPG.SpikeTimes[LIdx], 2),
             FloatText(FAPG.SpikePeaks[LIdx], 2)]))
        else
          LLines.Add(Format('%2d   %9s   %9s   %8s  %7s',
            [LIdx + 1, FloatText(FAPG.SpikeCross[LIdx], 2),
             FloatText(FAPG.SpikeTimes[LIdx], 2),
             FloatText(FAPG.SpikePeaks[LIdx], 2),
             FloatText(FAPG.SpikeTimes[LIdx] - FAPG.SpikeTimes[LIdx - 1], 2)]));
      if LCount > 1 then
      begin
        LSpan := FAPG.SpikeTimes[LCount - 1] - FAPG.SpikeTimes[0];
        LLines.Add(Format('Mean ISI = %s ms  ->  mean frequency = %s Hz',
          [FloatText(LSpan / (LCount - 1), 3),
           FloatText(1000.0 * (LCount - 1) / LSpan, 2)]));
      end;
    end;
    if AStim.Kind = skPairedPulse then
    begin
      if LCount >= 2 then
        LLines.Add('Second pulse produced an action potential (outside the ' +
          'refractory period).')
      else
        LLines.Add('Second pulse did NOT produce an action potential: the ' +
          'membrane is refractory at this interval/amplitude.');
    end;
  finally
    LLines.EndUpdate;
  end;
end;

procedure TForm1.btnExportAPGClick(Sender: TObject);
var
  LList: TStringList;
  LIdx: Integer;
begin
  if not FAPGValid then
  begin
    ShowError('Run the APG simulation first.');
    Exit;
  end;
  LList := TStringList.Create;
  try
    LList.Add('t_ms,Jin_uA_cm2,Vm_mV,v_HH_mV,JNa,JK,JL,m,h,n,gNa_mS_cm2,gK_mS_cm2');
    for LIdx := 0 to FAPG.Count - 1 do
      LList.Add(Format('%.4f,%.4f,%.5f,%.5f,%.5f,%.5f,%.5f,%.6f,%.6f,%.6f,%.5f,%.5f',
        [FAPG.T[LIdx], FAPG.Jin[LIdx], FAPG.Vm[LIdx], FAPG.V[LIdx],
         FAPG.JNa[LIdx], FAPG.JK[LIdx], FAPG.JL[LIdx], FAPG.M[LIdx],
         FAPG.H[LIdx], FAPG.N[LIdx], FAPG.GNa[LIdx], FAPG.GK[LIdx]], FFmt));
    SaveLines(LList, 'APG_result.csv');
  finally
    LList.Free;
  end;
end;

{ Tab 3: refractory period (paired-pulse threshold sweep) }

function TForm1.RefExampleInterval: Double;
begin
  // track bar positions are half-milliseconds
  Result := 0.5 * tbRefInterval.Position;
end;

procedure TForm1.tbRefIntervalChange(Sender: TObject);
begin
  // OnChange may fire while the form is still being streamed from the .dfm
  if csLoading in ComponentState then
    Exit;
  lblRefInterval.Caption := Format('Example interval (track bar): %s ms',
    [FloatText(RefExampleInterval, 1)]);
  // restart the debounce timer: the example runs when the slider stops
  tmrRefDebounce.Enabled := False;
  tmrRefDebounce.Enabled := Sender <> nil;
end;

procedure TForm1.tmrRefDebounceTimer(Sender: TObject);
begin
  tmrRefDebounce.Enabled := False;
  RunRefExample;
end;

procedure TForm1.btnRunRefClick(Sender: TObject);
var
  LParams: THHParams;
  LJ1, LWidth, LI0, LI1, LStep, LJMax, LDt, LPeak, LSign: Double;
  LCount, LIdx, LAbsIdx, LRelIdx: Integer;
  LLines: TStrings;
begin
  if FBusy then
    Exit;
  FBusy := True;
  try
    LParams := ReadModelParams;
    LJ1 := ParamValue(vleRef, K_RJ1);
    LWidth := ParamValue(vleRef, K_RPW);
    LI0 := ParamValue(vleRef, K_RI0);
    LI1 := ParamValue(vleRef, K_RI1);
    LStep := ParamValue(vleRef, K_RIS);
    LJMax := Abs(ParamValue(vleRef, K_RJMAX));
    LDt := ParamValue(vleRef, K_DT);
    if (LWidth <= 0.0) or (LStep <= 0.0) or (LI1 < LI0) or (LI0 < LWidth) then
      raise EConvertError.Create('Require width > 0, step > 0, ' +
        'interval start >= width and interval end >= interval start.');
    if LJ1 < 0.0 then
      LSign := -1.0
    else
      LSign := 1.0;
    LCount := Floor((LI1 - LI0) / LStep + 1.0E-9) + 1;
    SetLength(FRefInterval, LCount);
    SetLength(FRefThreshold, LCount);
    SetLength(FRefPeak, LCount);

    Screen.Cursor := crHourGlass;
    try
      FRefBaseline := SinglePulseThreshold(LParams, LSign, LWidth, LJMax, LDt,
        SelectedMethod);
      for LIdx := 0 to LCount - 1 do
      begin
        FRefInterval[LIdx] := LI0 + LIdx * LStep;
        FRefThreshold[LIdx] := SecondPulseThreshold(LParams, LJ1, LWidth,
          FRefInterval[LIdx], LJMax, LDt, SelectedMethod);
        if SecondSpikeOccurs(LParams, LJ1, LJ1, LWidth, FRefInterval[LIdx],
          LDt, SelectedMethod, LPeak) then
          FRefPeak[LIdx] := LPeak
        else
          FRefPeak[LIdx] := NaN;
        SetStatus(Format('Refractory sweep %d / %d', [LIdx + 1, LCount]));
        Application.ProcessMessages;
      end;
    finally
      Screen.Cursor := crDefault;
    end;

    ClearChart(chtRefThreshold);
    for LIdx := 0 to LCount - 1 do
    begin
      if IsNan(FRefThreshold[LIdx]) then
        serRefThr.AddNullXY(FRefInterval[LIdx], 0)
      else
        serRefThr.AddXY(FRefInterval[LIdx], FRefThreshold[LIdx]);
      if IsNan(FRefPeak[LIdx]) then
        serRefPeak.AddNullXY(FRefInterval[LIdx], 0)
      else
        serRefPeak.AddXY(FRefInterval[LIdx], FRefPeak[LIdx]);
    end;
    if not IsNan(FRefBaseline) then
    begin
      serRefBase.AddXY(FRefInterval[0], FRefBaseline);
      serRefBase.AddXY(FRefInterval[LCount - 1], FRefBaseline);
    end;
    FinishChart(chtRefThreshold);

    // absolute refractory: no response up to JMax;
    // relative refractory ends when threshold <= 105 % of the rested value
    LAbsIdx := -1;
    for LIdx := 0 to LCount - 1 do
      if IsNan(FRefThreshold[LIdx]) then
        LAbsIdx := LIdx;
    LRelIdx := -1;
    LIdx := LAbsIdx + 1;
    while (LRelIdx < 0) and (LIdx < LCount) do
    begin
      if (not IsNan(FRefThreshold[LIdx])) and (not IsNan(FRefBaseline)) and
         (FRefThreshold[LIdx] <= 1.05 * FRefBaseline) then
        LRelIdx := LIdx;
      Inc(LIdx);
    end;

    LLines := memRef.Lines;
    LLines.BeginUpdate;
    try
      LLines.Clear;
      LLines.Add(Format('Conditioning pulse J1 = %s uA/cm2, width = %s ms',
        [FloatText(LJ1, 2), FloatText(LWidth, 3)]));
      LLines.Add(Format('Rested single-pulse threshold = %s uA/cm2',
        [FloatText(FRefBaseline, 3)]));
      if LAbsIdx >= 0 then
        LLines.Add(Format('Absolute refractory: no AP up to |J2| = %s for ' +
          'intervals <= %s ms', [FloatText(LJMax, 0),
          FloatText(FRefInterval[LAbsIdx], 2)]))
      else
        LLines.Add('No absolute refractory interval inside the sweep range.');
      if LRelIdx >= 0 then
        LLines.Add(Format('Relative refractory ends at about %s ms ' +
          '(threshold <= 1.05 x rested)', [FloatText(FRefInterval[LRelIdx], 2)]))
      else
        LLines.Add('Threshold did not recover to 1.05 x rested in the range.');
      LLines.Add('');
      LLines.Add(' interval(ms)  |J2|thr(uA/cm2)  thr/rested  peak2(J2=J1)');
      for LIdx := 0 to LCount - 1 do
        if IsNan(FRefThreshold[LIdx]) or IsNan(FRefBaseline) then
          LLines.Add(Format('%10s   %12s   %9s   %8s',
            [FloatText(FRefInterval[LIdx], 2), FloatText(FRefThreshold[LIdx], 3),
             'n/a', FloatText(FRefPeak[LIdx], 2)]))
        else
          LLines.Add(Format('%10s   %12s   %9s   %8s',
            [FloatText(FRefInterval[LIdx], 2), FloatText(FRefThreshold[LIdx], 3),
             FloatText(FRefThreshold[LIdx] / FRefBaseline, 3),
             FloatText(FRefPeak[LIdx], 2)]));
    finally
      LLines.EndUpdate;
    end;
    SetStatus('Refractory sweep finished. Move the track bar to inspect ' +
      'single intervals.');
  except
    on E: Exception do
      ShowError(E.Message);
  end;
  FBusy := False;
  RunRefExample;
end;

procedure TForm1.RunRefExample;
var
  LParams: THHParams;
  LStim: TStimulus;
  LResult: TAPGResult;
  LJ1, LWidth, LInterval, LJMax, LDt, LThr, LSign, LTEnd: Double;

  procedure PlotTrace(ASlot: Integer; const ATitle: string);
  var
    LSeries: TFastLineSeries;
    LIdx: Integer;
  begin
    // the three series are permanent; only their points and titles change
    LSeries := FRefExSeries[ASlot];
    LSeries.BeginUpdate;
    try
      LSeries.Clear;
      for LIdx := 0 to LResult.Count - 1 do
        LSeries.AddXY(LResult.T[LIdx], LResult.Vm[LIdx]);
    finally
      LSeries.EndUpdate;
    end;
    LSeries.Title := ATitle;
    LSeries.Active := True;
  end;

begin
  if FBusy then
    Exit;
  FBusy := True;
  try
    LParams := ReadModelParams;
    LJ1 := ParamValue(vleRef, K_RJ1);
    LWidth := ParamValue(vleRef, K_RPW);
    LInterval := RefExampleInterval;
    LJMax := Abs(ParamValue(vleRef, K_RJMAX));
    LDt := ParamValue(vleRef, K_DT);
    if (LWidth <= 0.0) or (LInterval < LWidth) then
      raise EConvertError.Create('Require width > 0 and interval >= width.');
    if LJ1 < 0.0 then
      LSign := -1.0
    else
      LSign := 1.0;
    LTEnd := 1.0 + LInterval + 20.0;

    LStim := DefaultStimulus;
    LStim.Kind := skPairedPulse;
    LStim.TOn := 1.0;
    LStim.JLevel := LJ1;
    LStim.PulseWidth := LWidth;
    LStim.Interval := LInterval;

    Screen.Cursor := crHourGlass;
    try
      LStim.JLevel2 := 0.0;
      SimulateAPG(LParams, LStim, LDt, LTEnd, SelectedMethod, LResult);
      PlotTrace(0, 'Conditioning pulse only');

      LStim.JLevel2 := LJ1;
      SimulateAPG(LParams, LStim, LDt, LTEnd, SelectedMethod, LResult);
      PlotTrace(1, Format('Test pulse J2 = J1 = %s', [FloatText(LJ1, 1)]));

      LThr := SecondPulseThreshold(LParams, LJ1, LWidth, LInterval, LJMax, LDt,
        SelectedMethod);
      if not IsNan(LThr) then
      begin
        LStim.JLevel2 := LSign * 1.05 * LThr;
        SimulateAPG(LParams, LStim, LDt, LTEnd, SelectedMethod, LResult);
        PlotTrace(2, Format('Test pulse J2 = 1.05 x threshold = %s',
          [FloatText(LStim.JLevel2, 1)]));
        SetStatus(Format('Interval %s ms: test-pulse threshold = %s uA/cm2',
          [FloatText(LInterval, 2), FloatText(LThr, 3)]));
      end
      else
      begin
        // absolute refractory: keep the legend entry, hide the series
        FRefExSeries[2].Clear;
        FRefExSeries[2].Title := Format('No AP up to |J2| = %s ' +
          '(absolute refractory)', [FloatText(LJMax, 0)]);
        FRefExSeries[2].Active := False;
        SetStatus(Format('Interval %s ms lies in the absolute refractory ' +
          'period (no AP up to |J2| = %s).', [FloatText(LInterval, 2),
          FloatText(LJMax, 0)]));
      end;
    finally
      Screen.Cursor := crDefault;
    end;
    FinishChart(chtRefExample);
  except
    on E: Exception do
      ShowError(E.Message);
  end;
  FBusy := False;
end;

procedure TForm1.btnExportRefClick(Sender: TObject);
var
  LList: TStringList;
  LIdx: Integer;
begin
  if Length(FRefInterval) = 0 then
  begin
    ShowError('Run the refractory sweep first.');
    Exit;
  end;
  LList := TStringList.Create;
  try
    LList.Add('interval_ms,threshold_abs_J2_uA_cm2,rested_threshold,peak2_mV');
    for LIdx := 0 to High(FRefInterval) do
      LList.Add(FloatText(FRefInterval[LIdx], 3) + ',' +
        FloatText(FRefThreshold[LIdx], 4) + ',' + FloatText(FRefBaseline, 4) +
        ',' + FloatText(FRefPeak[LIdx], 3));
    SaveLines(LList, 'Refractory_sweep.csv');
  finally
    LList.Free;
  end;
end;

{ Tab 4: C-F converter, Jin level versus inter-pulse interval }

procedure TForm1.btnRunISIClick(Sender: TObject);
var
  LParams: THHParams;
  LJ0, LJ1, LJStep, LTRun, LTDis, LDt, LJ, LISI: Double;
  LCount, LIdx, LSpikes, LRheo, LRep, LBlock, LK: Integer;
  LStim: TStimulus;
  LResult: TAPGResult;
  LLines: TStrings;
  LTraceJ: array[0..2] of Double;
  LSeries: TFastLineSeries;
begin
  if FBusy then
    Exit;
  FBusy := True;
  try
    LParams := ReadModelParams;
    LJ0 := ParamValue(vleISI, K_IJ0);
    LJ1 := ParamValue(vleISI, K_IJ1);
    LJStep := Abs(ParamValue(vleISI, K_IJS));
    LTRun := ParamValue(vleISI, K_ITR);
    LTDis := ParamValue(vleISI, K_IDIS);
    LDt := ParamValue(vleISI, K_DT);
    if (LJStep <= 0.0) or (LTRun <= LTDis) or (LTDis < 0.0) then
      raise EConvertError.Create('Require step > 0 and 0 <= discard < run time.');
    LCount := Floor(Abs(LJ1 - LJ0) / LJStep + 1.0E-9) + 1;
    if LCount > 2000 then
      raise EConvertError.Create('Too many Jin levels (> 2000).');
    SetLength(FISIJin, LCount);
    SetLength(FISIValue, LCount);
    SetLength(FISICount, LCount);

    Screen.Cursor := crHourGlass;
    try
      for LIdx := 0 to LCount - 1 do
      begin
        LJ := LJ0 + Sign(LJ1 - LJ0) * LIdx * LJStep;
        FISIJin[LIdx] := LJ;
        SteadyFiring(LParams, LJ, LDt, LTRun, LTDis, SelectedMethod, LSpikes,
          LISI);
        FISICount[LIdx] := LSpikes;
        FISIValue[LIdx] := LISI;
        if (LIdx mod 5) = 0 then
        begin
          SetStatus(Format('Jin sweep %d / %d', [LIdx + 1, LCount]));
          Application.ProcessMessages;
        end;
      end;
    finally
      Screen.Cursor := crDefault;
    end;

    ClearChart(chtISI);
    ClearChart(chtISIFreq);
    for LIdx := 0 to LCount - 1 do
      if IsNan(FISIValue[LIdx]) then
      begin
        serISI.AddNullXY(Abs(FISIJin[LIdx]), 0);
        serFreq.AddNullXY(Abs(FISIJin[LIdx]), 0);
      end
      else
      begin
        serISI.AddXY(Abs(FISIJin[LIdx]), FISIValue[LIdx]);
        serFreq.AddXY(Abs(FISIJin[LIdx]), 1000.0 / FISIValue[LIdx]);
      end;
    FinishChart(chtISI);
    FinishChart(chtISIFreq);

    // example spike trains, coloured by |Jin| (ordered palette)
    LTraceJ[0] := ParamValue(vleISI, K_ITA);
    LTraceJ[1] := ParamValue(vleISI, K_ITB);
    LTraceJ[2] := ParamValue(vleISI, K_ITC);
    ClearChart(chtISITraces);
    for LK := 0 to 2 do
    begin
      LStim := DefaultStimulus;
      LStim.Kind := skStep;
      LStim.JLevel := LTraceJ[LK];
      LStim.TOn := 0.0;
      LStim.TOff := LTRun + 1.0;
      SimulateAPG(LParams, LStim, LDt, Min(LTRun, 100.0), SelectedMethod,
        LResult);
      LSeries := FTraceSeries[LK];
      LSeries.Title := Format('Jin = %s uA/cm2', [FloatText(LTraceJ[LK], 1)]);
      LIdx := 0;
      while LIdx < LResult.Count do
      begin
        LSeries.AddXY(LResult.T[LIdx], LResult.Vm[LIdx]);
        Inc(LIdx, Max(1, LResult.Count div 6000));
      end;
    end;
    FinishChart(chtISITraces);

    // summary: first AP, onset of repetitive firing, depolarization block
    LRheo := -1;
    LRep := -1;
    LBlock := -1;
    for LIdx := 0 to LCount - 1 do
    begin
      if (LRheo < 0) and (FISICount[LIdx] >= 1) then
        LRheo := LIdx;
      if (LRep < 0) and (not IsNan(FISIValue[LIdx])) then
        LRep := LIdx;
      if (LRep >= 0) and (LBlock < 0) and (LIdx > LRep) and
         IsNan(FISIValue[LIdx]) then
        LBlock := LIdx;
    end;
    LLines := memISI.Lines;
    LLines.BeginUpdate;
    try
      LLines.Clear;
      LLines.Add(Format('Constant Jin applied from t = 0; ISI averaged after %s ms.',
        [FloatText(LTDis, 1)]));
      if LRheo >= 0 then
        LLines.Add(Format('First Jin with at least one AP     : %s uA/cm2',
          [FloatText(FISIJin[LRheo], 2)]));
      if LRep >= 0 then
        LLines.Add(Format('Onset of repetitive (tonic) firing : %s uA/cm2',
          [FloatText(FISIJin[LRep], 2)]));
      if LBlock >= 0 then
        LLines.Add(Format('Repetitive firing lost (block) at  : %s uA/cm2',
          [FloatText(FISIJin[LBlock], 2)]));
      LLines.Add('');
      LLines.Add('  Jin(uA/cm2)  spikes   ISI(ms)   f(Hz)');
      for LIdx := 0 to LCount - 1 do
        if IsNan(FISIValue[LIdx]) then
          LLines.Add(Format('%11s  %6d   %7s   %6s',
            [FloatText(FISIJin[LIdx], 2), FISICount[LIdx], 'n/a', 'n/a']))
        else
          LLines.Add(Format('%11s  %6d   %7s   %6s',
            [FloatText(FISIJin[LIdx], 2), FISICount[LIdx],
             FloatText(FISIValue[LIdx], 3),
             FloatText(1000.0 / FISIValue[LIdx], 2)]));
    finally
      LLines.EndUpdate;
    end;
    SetStatus('Jin sweep finished.');
  except
    on E: Exception do
      ShowError(E.Message);
  end;
  FBusy := False;
end;

procedure TForm1.btnExportISIClick(Sender: TObject);
var
  LList: TStringList;
  LIdx: Integer;
begin
  if Length(FISIJin) = 0 then
  begin
    ShowError('Run the Jin sweep first.');
    Exit;
  end;
  LList := TStringList.Create;
  try
    LList.Add('Jin_uA_cm2,spike_count,mean_ISI_ms,frequency_Hz');
    for LIdx := 0 to High(FISIJin) do
      if IsNan(FISIValue[LIdx]) then
        LList.Add(FloatText(FISIJin[LIdx], 3) + ',' +
          IntToStr(FISICount[LIdx]) + ',n/a,n/a')
      else
        LList.Add(FloatText(FISIJin[LIdx], 3) + ',' +
          IntToStr(FISICount[LIdx]) + ',' + FloatText(FISIValue[LIdx], 4) +
          ',' + FloatText(1000.0 / FISIValue[LIdx], 4));
    SaveLines(LList, 'Jin_vs_ISI.csv');
  finally
    LList.Free;
  end;
end;

{ Tab 5: action potential propagation (cable equation, FTCS or Crank-Nicolson) }

procedure TForm1.btnRunAPPClick(Sender: TObject);
var
  LParams: THHParams;
  LCable: TCableParams;
  LSites: Integer;
  LStim: TStimulus;
  LDrive: TAPGResult;
begin
  StopPlay;
  try
    LParams := ReadModelParams;
    LCable := DefaultCableParams;
    LCable.RadiusUm := ParamValue(vleAPP, K_CA);
    LCable.RiOhmCm := ParamValue(vleAPP, K_CRI);
    LCable.RoOhmPerCm := ParamValue(vleAPP, K_CRO);
    LCable.LengthCm := ParamValue(vleAPP, K_CLEN) / C_MM_PER_CM;
    LCable.DxCm := ParamValue(vleAPP, K_CDX) / C_MM_PER_CM;
    LCable.Dt := ParamValue(vleAPP, K_CDT);
    LCable.TEnd := ParamValue(vleAPP, K_CTEND);
    LCable.StimAmp := ParamValue(vleAPP, K_CJ);
    LCable.StimDur := ParamValue(vleAPP, K_CDUR);
    LCable.StimLengthCm := ParamValue(vleAPP, K_CSL) / C_MM_PER_CM;
    LCable.GmPassive := ParamValue(vleAPP, K_CGM);
    LSites := EnsureRange(ParamInt(vleAPP, K_CSITES), 2, C_MAX_SITES);
    LCable.PulseCount := ParamInt(vleAPP, K_CNP);
    LCable.PulseInterval := ParamValue(vleAPP, K_CPI);
    if rgCableMode.ItemIndex = C_MODE_PASSIVE then
      LCable.Mode := cmPassive
    else
      LCable.Mode := cmActiveHH;
    if rgAPPScheme.ItemIndex = C_SCHEME_CN then
      LCable.Scheme := csCrankNicolson
    else
      LCable.Scheme := csExplicitFTCS;
    if rgAPPDrive.ItemIndex = C_DRIVE_APG then
    begin
      // APG waveform of the tab-1 protocol, computed with the cable time
      // step so that sample n belongs to t = n k
      LCable.Drive := cdVoltageTrace;
      BuildAPGStimulus(LStim);
      SimulateAPG(LParams, LStim, LCable.Dt, LCable.TEnd, SelectedMethod, LDrive);
      LCable.DriveV := Copy(LDrive.V);
    end
    else
      LCable.Drive := cdCurrentPulses;
    // keep roughly 600 stored frames for plotting and animation
    LCable.SaveEvery := Max(1, Round(LCable.TEnd / LCable.Dt) div 600);

    Screen.Cursor := crHourGlass;
    try
      SimulateCable(LParams, LCable, FCable);
    finally
      Screen.Cursor := crDefault;
    end;
    Inc(FCableRunId);   // invalidates the cached 3D surface

    if not FCable.Stable then
    begin
      FCableValid := False;
      RefreshSpaceTime;
      ShowError(Format('Explicit scheme unstable: r = k/((ro+ri) cm h^2) = %s ' +
        '> 0.5. Use k <= %s ms or a larger h (mm).', [FloatText(FCable.R, 3),
        FloatText(0.5 * Sqr(LCable.DxCm) / FCable.D, 5)]));
      Exit;
    end;
    FCableValid := True;
    FAPPFrame := 0;
    PlotCable(LSites);
    BuildHeatMap;
    ReportCable(LCable);
    Screen.Cursor := crHourGlass;
    try
      RunAndPlotDelaySweep(LParams, LCable);
    finally
      Screen.Cursor := crDefault;
    end;
    tbAPPTime.Max := Max(1, FCable.NSaved - 1);
    tbAPPTime.Position := 0;
    UpdateAPPFrame;
    if chkAutoDxSweep.Checked then
      SetStatus(Format('APP finished: %d nodes, %d frames; Tabs 6 & 7 updated with ' +
        '%d dx curves.', [FCable.NNodes, FCable.NSaved, Length(FDelaySweep)]))
    else
      SetStatus(Format('APP finished: %d nodes, %d frames; Tabs 6 & 7 updated ' +
        '(active dx only).', [FCable.NNodes, FCable.NSaved]));
  except
    on E: Exception do
      ShowError(E.Message);
  end;
end;

procedure TForm1.PlotCable(ASites: Integer);
var
  LSeries: TFastLineSeries;
  LIdx, LK, LNode, LFrame: Integer;
begin
  ClearChart(chtAPPTime);
  ClearChart(chtAPPSpace);
  // a coarse grid cannot have more distinct recording sites than nodes;
  // the form holds C_MAX_SITES site and snapshot series, unused ones hide
  ASites := Min(ASites, FCable.NNodes);
  for LIdx := 0 to C_MAX_SITES - 1 do
  begin
    FSiteSeries[LIdx].Active := LIdx < ASites;
    FSiteSeries[LIdx].ShowInLegend := LIdx < ASites;
    FSiteSeries[LIdx].Legend.Visible := LIdx < ASites;
    FSnapSeries[LIdx].Active := LIdx < ASites;
    FSnapSeries[LIdx].ShowInLegend := LIdx < ASites;
    FSnapSeries[LIdx].Legend.Visible := LIdx < ASites;
  end;
  // Vm(t) at evenly spaced recording sites, coloured by position
  for LIdx := 0 to ASites - 1 do
  begin
    LNode := Round(LIdx * (FCable.NNodes - 1) / (ASites - 1));
    LSeries := FSiteSeries[LIdx];
    LSeries.Title := Format('x = %s mm',
      [FloatText(FCable.X[LNode] * C_MM_PER_CM, 2)]);
    LSeries.SeriesColor := OrderedLineColor(LIdx, ASites);
    for LK := 0 to FCable.NSaved - 1 do
      LSeries.AddXY(FCable.T[LK], FCable.Vm[LK][LNode]);
  end;
  // serTimeCursor (vertical line, not in the legend) is set in UpdateAPPFrame
  FinishChart(chtAPPTime);

  // Vm(x) at evenly spaced instants (thin, coloured by time) + live profile
  for LIdx := 1 to ASites do
  begin
    LFrame := Round(LIdx * (FCable.NSaved - 1) / (ASites + 1));
    LSeries := FSnapSeries[LIdx - 1];
    LSeries.Title := Format('t = %s ms', [FloatText(FCable.T[LFrame], 2)]);
    LSeries.SeriesColor := OrderedLineColor(LIdx - 1, ASites);
    for LK := 0 to FCable.NNodes - 1 do
      LSeries.AddXY(FCable.X[LK] * C_MM_PER_CM, FCable.Vm[LFrame][LK]);
  end;
  // peak amplitude envelope Vpeak(x) across all nodes (mV vs x, ISS-120)
  serPeakEnv.Title := 'peak envelope Vpeak(x)';
  serPeakEnv.LinePen.Style := psDash;
  for LK := 0 to FCable.NNodes - 1 do
    serPeakEnv.AddXY(FCable.X[LK] * C_MM_PER_CM, FCable.PeakVm[LK]);
  FinishChart(chtAPPSpace);
  PlotNodeStrips;
end;

procedure TForm1.PlotNodeStrips;
var
  LK, LF, LNode, LMode: Integer;
  LLenMm, LDxMm, LXMm: Double;
begin
  if not FCableValid then
  begin
    for LK := 0 to C_NODE_STRIPS - 1 do
      ClearChart(FNodeCharts[LK]);
    pbNodes3D.Invalidate;
    Exit;
  end;
  LMode := cmbNodesMode.ItemIndex;
  if LMode < 0 then
    LMode := 0;
  LLenMm := FCable.X[FCable.NNodes - 1] * C_MM_PER_CM;
  LDxMm := LLenMm / Max(1, FCable.NNodes - 1);
  for LK := 0 to C_NODE_STRIPS - 1 do
  begin
    ClearChart(FNodeCharts[LK]);
    if LMode = 1 then
      LNode := Min(LK, FCable.NNodes - 1)
    else
      LNode := Round(LK * (FCable.NNodes - 1) / (C_NODE_STRIPS - 1));
    LXMm := FCable.X[LNode] * C_MM_PER_CM;
    FNodeSeries[LK].Title := Format('%s mm', [FloatText(LXMm, 2)]);
    FNodeSeries[LK].Active := True;
    FNodeSeries[LK].ShowInLegend := True;
    FNodeSeries[LK].Legend.Visible := True;
    for LF := 0 to FCable.NSaved - 1 do
      FNodeSeries[LK].AddXY(FCable.T[LF], FCable.Vm[LF][LNode]);
    FinishChart(FNodeCharts[LK]);
  end;
  if LMode = 1 then
    lblNodesInfo.Caption := Format(
      'Consecutive 6 nodes (0..%s mm, step dx=%s mm) | Full axon L=%s mm (%d nodes) | %s',
      [FloatText(FCable.X[Min(C_NODE_STRIPS - 1, FCable.NNodes - 1)] * C_MM_PER_CM, 2),
       FloatText(LDxMm, 2), FloatText(LLenMm, 1), FCable.NNodes, ActiveAPGProtocolSummary])
  else
    lblNodesInfo.Caption := Format(
      'Full axon 6 evenly spaced nodes (0..%s mm, %d nodes, dx=%s mm) | %s',
      [FloatText(LLenMm, 1), FCable.NNodes, FloatText(LDxMm, 2), ActiveAPGProtocolSummary]);
  pbNodes3D.Invalidate;
end;

procedure TForm1.cmbNodesModeChange(Sender: TObject);
begin
  if (csLoading in ComponentState) or FBusy then
    Exit;
  PlotNodeStrips;
end;

procedure TForm1.ReportCable(const AParams: TCableParams);
var
  LLines: TStrings;
  LIdx, LNode, LPrev: Integer;
  LAmp0, LAmpEnd, LAmpNode, LVSeg: Double;
  LVSegText: string;
begin
  LLines := memAPP.Lines;
  LLines.BeginUpdate;
  try
    LLines.Clear;
    if AParams.Mode = cmActiveHH then
      LLines.Add('Mode: ACTIVE cable (HH membrane at every node)')
    else
      LLines.Add(Format('Mode: PASSIVE RC cable (gm = %s mS/cm2)',
        [FloatText(AParams.GmPassive, 4)]));
    if AParams.Drive = cdVoltageTrace then
      LLines.Add('Excitation: ' + ActiveAPGProtocolSummary +
        ' (tab 1) imposed at x = 0')
    else
      LLines.Add(Format('Excitation: %d current pulse(s) of %s uA/cm2, %s ms ' +
        'every %s ms', [AParams.PulseCount, FloatText(AParams.StimAmp, 1),
        FloatText(AParams.StimDur, 2), FloatText(AParams.PulseInterval, 2)]));
    if AParams.Scheme = csCrankNicolson then
      LLines.Add('Scheme: Crank-Nicolson (diffusion), explicit membrane term')
    else
      LLines.Add('Scheme: explicit FTCS (central in x, forward in t)');
    LLines.Add(Format('ri = %s ohm/cm, cm = %s uF/cm',
      [FloatText(FCable.RiPerLen, 1), FloatText(FCable.CmPerLen, 5)]));
    LLines.Add(Format('D = 1/((ro+ri) cm) = %s cm2/ms', [FloatText(FCable.D, 5)]));
    if AParams.Scheme = csCrankNicolson then
      LLines.Add(Format('r = D k / h^2 = %s (no stability limit)',
        [FloatText(FCable.R, 4)]))
    else
      LLines.Add(Format('r = D k / h^2 = %s (stable, limit 0.5)',
        [FloatText(FCable.R, 4)]));
    LLines.Add(Format('Passive length constant lambda = %s mm',
      [FloatText(FCable.LambdaCm * C_MM_PER_CM, 4)]));
    LLines.Add(Format('Velocity (0 mV crossing, 25%%-75%%) = %s m/s',
      [FloatText(FCable.VelocityMs, 3)]));
    LLines.Add(Format('Velocity (dx/dt_peak, 25%%-75%%)    = %s m/s',
      [FloatText(FCable.PeakVelocityMs, 3)]));
    LAmp0 := FCable.FirstPeakVm[0] - V_REST_ABS;
    LAmpEnd := FCable.FirstPeakVm[FCable.NNodes - 1] - V_REST_ABS;
    if LAmp0 > 1.0E-6 then
      LLines.Add(Format('First-wave peak: %s -> %s mV (amp %s%% of x=0)',
        [FloatText(FCable.FirstPeakVm[0], 2),
        FloatText(FCable.FirstPeakVm[FCable.NNodes - 1], 2),
        FloatText(100.0 * LAmpEnd / LAmp0, 1)]));
    LLines.Add('');
    LLines.Add('  x(mm)  peakVm(mV)  amp(mV)  t_peak(ms)  v_seg(m/s)   t0(ms)');
    { Up to 11 evenly spaced nodes; a short cable (for example the 6 nodes
      of the lecturer preset) has fewer, so a node already listed is skipped }
    LPrev := -1;
    for LIdx := 0 to 10 do
    begin
      LNode := Round(LIdx * (FCable.NNodes - 1) / 10);
      if LNode = LPrev then
        Continue;
      LAmpNode := FCable.FirstPeakVm[LNode] - V_REST_ABS;
      if LPrev < 0 then
        LVSegText := '-'
      else
      begin
        LVSeg := SegmentPeakVelocityMs(FCable, LPrev, LNode);
        LVSegText := FloatText(LVSeg, 3);
      end;
      LPrev := LNode;
      LLines.Add(Format('%7s  %10s  %7s  %10s  %10s  %7s',
        [FloatText(FCable.X[LNode] * C_MM_PER_CM, 2),
        FloatText(FCable.FirstPeakVm[LNode], 2),
        FloatText(LAmpNode, 2),
        FloatText(FCable.TPeak[LNode], 3),
        LVSegText,
        FloatText(FCable.TCross[LNode], 3)]));
    end;
  finally
    LLines.EndUpdate;
  end;
end;

procedure TForm1.ClearDelayAnalysis;
var
  LIdx: Integer;
begin
  SetLength(FDelaySweep, 0);
  ClearChart(chtDelaySeg);
  ClearChart(chtDelayCum);
  ClearChart(chtDelayVel);
  for LIdx := 0 to C_MAX_DX_SWEEP - 1 do
  begin
    FDelaySegSeries[LIdx].Active := False;
    FDelaySegSeries[LIdx].ShowInLegend := False;
    FDelaySegSeries[LIdx].Legend.Visible := False;
    FDelayCumSeries[LIdx].Active := False;
    FDelayCumSeries[LIdx].ShowInLegend := False;
    FDelayCumSeries[LIdx].Legend.Visible := False;
    FDelayVelSeries[LIdx].Active := False;
    FDelayVelSeries[LIdx].ShowInLegend := False;
    FDelayVelSeries[LIdx].Legend.Visible := False;
  end;
  memDelaySummary.Clear;
  lblDelayInfo.Caption :=
    'Multi-dx propagation and velocity overlay (auto-updated by Tab 5 ' +
    'Run APP simulation or F5).';
end;

procedure TForm1.PlotPropagationCharts;
const
  C_DX_COLORS: array[0..C_MAX_DX_SWEEP - 1] of TColor = (
    TColor(11694592), TColor(24277), TColor(7577088),
    TColor(10975692), TColor(40934), TColor(3615007));
var
  LIdx, LSlot, LJ, LPlotted, LActiveIdx, LYMode: Integer;
  LTitle: string;
  LYVal, LBaseLen: Double;
  LVaryingLen: Boolean;
begin
  ClearChart(chtDelaySeg);
  ClearChart(chtDelayCum);
  ClearChart(chtDelayVel);
  for LSlot := 0 to C_MAX_DX_SWEEP - 1 do
  begin
    FDelaySegSeries[LSlot].Active := False;
    FDelaySegSeries[LSlot].ShowInLegend := False;
    FDelaySegSeries[LSlot].Legend.Visible := False;
    FDelayCumSeries[LSlot].Active := False;
    FDelayCumSeries[LSlot].ShowInLegend := False;
    FDelayCumSeries[LSlot].Legend.Visible := False;
    FDelayVelSeries[LSlot].Active := False;
    FDelayVelSeries[LSlot].ShowInLegend := False;
    FDelayVelSeries[LSlot].Legend.Visible := False;
  end;

  LYMode := cmbPropYMode.ItemIndex;
  if LYMode < 0 then
    LYMode := 0;

  LVaryingLen := False;
  if Length(FDelaySweep) > 1 then
  begin
    LBaseLen := FDelaySweep[0].LengthMm;
    for LIdx := 1 to High(FDelaySweep) do
      if Abs(FDelaySweep[LIdx].LengthMm - LBaseLen) > 0.05 then
      begin
        LVaryingLen := True;
        Break;
      end;
  end;

  // Top-left (dt_seg vs x) and bottom-left (Velocity vs position x) always plot
  // all stable dx sweep curves.
  LPlotted := 0;
  LActiveIdx := -1;
  for LIdx := 0 to High(FDelaySweep) do
  begin
    if (not FDelaySweep[LIdx].Stable) or (LPlotted >= C_MAX_DX_SWEEP) then
      Continue;
    if FDelaySweep[LIdx].IsActive then
      LActiveIdx := LIdx;
    LSlot := LPlotted;
    Inc(LPlotted);
    if LVaryingLen then
    begin
      if FDelaySweep[LIdx].IsActive then
        LTitle := Format('dx=%s mm (L=%s mm)*',
          [FloatText(FDelaySweep[LIdx].DxMm, 2),
           FloatText(FDelaySweep[LIdx].LengthMm, 1)])
      else
        LTitle := Format('dx=%s mm (L=%s mm)',
          [FloatText(FDelaySweep[LIdx].DxMm, 2),
           FloatText(FDelaySweep[LIdx].LengthMm, 1)]);
    end
    else
    begin
      if FDelaySweep[LIdx].IsActive then
        LTitle := Format('dx=%s mm*', [FloatText(FDelaySweep[LIdx].DxMm, 2)])
      else
        LTitle := Format('dx=%s mm', [FloatText(FDelaySweep[LIdx].DxMm, 2)]);
    end;

    FDelaySegSeries[LSlot].SeriesColor := C_DX_COLORS[LSlot];
    FDelaySegSeries[LSlot].LinePen.Color := C_DX_COLORS[LSlot];
    FDelaySegSeries[LSlot].Title := LTitle;
    FDelaySegSeries[LSlot].Tag := IfThen(FDelaySweep[LIdx].IsActive, C_TAG_EMPH, 0);
    FDelaySegSeries[LSlot].Active := True;
    FDelaySegSeries[LSlot].ShowInLegend := True;
    FDelaySegSeries[LSlot].Legend.Visible := True;

    FDelayVelSeries[LSlot].SeriesColor := C_DX_COLORS[LSlot];
    FDelayVelSeries[LSlot].LinePen.Color := C_DX_COLORS[LSlot];
    FDelayVelSeries[LSlot].Title := LTitle;
    FDelayVelSeries[LSlot].Tag := IfThen(FDelaySweep[LIdx].IsActive, C_TAG_EMPH, 0);
    FDelayVelSeries[LSlot].Active := True;
    FDelayVelSeries[LSlot].ShowInLegend := True;
    FDelayVelSeries[LSlot].Legend.Visible := True;

    for LJ := 0 to FDelaySweep[LIdx].Curves.NSegments - 1 do
    begin
      if not IsNan(FDelaySweep[LIdx].Curves.DtSegMs[LJ]) then
        FDelaySegSeries[LSlot].AddXY(FDelaySweep[LIdx].Curves.XSegMm[LJ],
          FDelaySweep[LIdx].Curves.DtSegMs[LJ]);
      if not IsNan(FDelaySweep[LIdx].Curves.VSegMs[LJ]) then
        FDelayVelSeries[LSlot].AddXY(FDelaySweep[LIdx].Curves.XSegMm[LJ],
          FDelaySweep[LIdx].Curves.VSegMs[LJ]);
    end;

    // Top-right chart in mode 0 (Cumulative dt) or mode 1 (Absolute peak time t)
    if LYMode in [0, 1] then
    begin
      FDelayCumSeries[LSlot].SeriesColor := C_DX_COLORS[LSlot];
      FDelayCumSeries[LSlot].LinePen.Color := C_DX_COLORS[LSlot];
      FDelayCumSeries[LSlot].Title := LTitle;
      FDelayCumSeries[LSlot].Tag := IfThen(FDelaySweep[LIdx].IsActive, C_TAG_EMPH, 0);
      FDelayCumSeries[LSlot].Active := True;
      FDelayCumSeries[LSlot].ShowInLegend := True;
      FDelayCumSeries[LSlot].Legend.Visible := True;
      for LJ := 0 to FDelaySweep[LIdx].Curves.NNodes - 1 do
      begin
        if LYMode = 1 then
          LYVal := FDelaySweep[LIdx].Curves.TPeakMs[LJ]
        else
          LYVal := FDelaySweep[LIdx].Curves.DtCumMs[LJ];
        if not IsNan(LYVal) then
          FDelayCumSeries[LSlot].AddXY(FDelaySweep[LIdx].Curves.XCumMm[LJ], LYVal);
      end;
    end;
  end;

  // Configure top-left and top-right chart titles and mode 2 (Both t(x) and dt(x))
  chtDelaySeg.LeftAxis.Title.Caption :=
    'Inter-node propagation dt = t_j - t_(j-1) (ms)';
  chtDelayCum.BottomAxis.Title.Caption := 'Node position x (mm)';
  case LYMode of
    1:
      begin
        chtDelayCum.Title.Text.Text := 'Peak arrival time t(x) vs position x';
        chtDelayCum.LeftAxis.Title.Caption := 'Peak time t (ms)';
      end;
    2:
      begin
        chtDelayCum.Title.Text.Text :=
          'Peak time t(x) and cumulative propagation dt(x) vs position x';
        chtDelayCum.LeftAxis.Title.Caption :=
          'Time t(x) and dt = t - t0 (ms)';
        if (LActiveIdx < 0) and (Length(FDelaySweep) > 0) then
        begin
          for LIdx := 0 to High(FDelaySweep) do
            if FDelaySweep[LIdx].Stable then
            begin
              LActiveIdx := LIdx;
              Break;
            end;
        end;
        if LActiveIdx >= 0 then
        begin
          // Slot 0: absolute peak time t(x) (vermillion)
          FDelayCumSeries[0].SeriesColor := C_VERMILLION;
          FDelayCumSeries[0].LinePen.Color := C_VERMILLION;
          FDelayCumSeries[0].Title := Format('t(x) peak [dx=%s mm]',
            [FloatText(FDelaySweep[LActiveIdx].DxMm, 2)]);
          FDelayCumSeries[0].Tag := C_TAG_EMPH;
          FDelayCumSeries[0].Active := True;
          FDelayCumSeries[0].ShowInLegend := True;
          FDelayCumSeries[0].Legend.Visible := True;
          // Slot 1: cumulative propagation dt(x) from (0, 0) (blue)
          FDelayCumSeries[1].SeriesColor := C_BLUE;
          FDelayCumSeries[1].LinePen.Color := C_BLUE;
          FDelayCumSeries[1].Title := Format('dt(x) cumul [dx=%s mm]',
            [FloatText(FDelaySweep[LActiveIdx].DxMm, 2)]);
          FDelayCumSeries[1].Tag := C_TAG_EMPH;
          FDelayCumSeries[1].Active := True;
          FDelayCumSeries[1].ShowInLegend := True;
          FDelayCumSeries[1].Legend.Visible := True;
          for LJ := 0 to FDelaySweep[LActiveIdx].Curves.NNodes - 1 do
          begin
            if not IsNan(FDelaySweep[LActiveIdx].Curves.TPeakMs[LJ]) then
              FDelayCumSeries[0].AddXY(FDelaySweep[LActiveIdx].Curves.XCumMm[LJ],
                FDelaySweep[LActiveIdx].Curves.TPeakMs[LJ]);
            if not IsNan(FDelaySweep[LActiveIdx].Curves.DtCumMs[LJ]) then
              FDelayCumSeries[1].AddXY(FDelaySweep[LActiveIdx].Curves.XCumMm[LJ],
                FDelaySweep[LActiveIdx].Curves.DtCumMs[LJ]);
          end;
        end;
      end;
  else
    begin
      chtDelayCum.Title.Text.Text := 'Cumulative propagation dt vs position x';
      chtDelayCum.LeftAxis.Title.Caption :=
        'Cumulative propagation dt = t - t0 (ms)';
    end;
  end;

  FinishChart(chtDelaySeg);
  FinishChart(chtDelayCum);
  FinishChart(chtDelayVel);
end;

procedure TForm1.RunAndPlotDelaySweep(const AParams: THHParams;
  const ABaseCable: TCableParams);
const
  C_PROBES_50: array[0..6] of Double = (0.0, 1.0, 10.0, 20.0, 30.0, 40.0, 50.0);
  C_PROBES_20: array[0..5] of Double = (0.0, 4.0, 8.0, 12.0, 16.0, 20.0);
  C_PROBES_10: array[0..5] of Double = (0.0, 2.0, 4.0, 6.0, 8.0, 10.0);
  C_PROBES_5: array[0..5] of Double = (0.0, 1.0, 2.0, 3.0, 4.0, 5.0);
  C_FIXED5_DX_FTCS: array[0..3] of Double = (0.4, 0.6, 0.8, 1.0);
  C_FIXED5_DX_CN: array[0..4] of Double = (0.2, 0.4, 0.6, 0.8, 1.0);
var
  LDxList: TDoubleArray;
  LCp: TCableParams;
  LRes: TCableResult;
  LLenMm, LActiveDxMm, LKMaxActive, LTargetX, LBestDist, LAmp, LDist: Double;
  LSumX, LSumY, LSumXX, LSumXY, LMeanX, LMeanY, LSlope: Double;
  LIdx, LJ, LPlotted, LActiveIdx, LP, LBestJ, LProbeCount, LValidPts: Integer;
  LFixedNodeMode: Boolean;
  LModeStr, LSchemeStr, LDriveStr, LStatusStr, LActiveMark, LDtSegStr, LVSegStr: string;
  LLines: TStrings;
  LSep: string;
  LProbes: array of Double;
begin
  LLenMm := ABaseCable.LengthCm * C_MM_PER_CM;
  LActiveDxMm := ABaseCable.DxCm * C_MM_PER_CM;
  // Sync Tab 6 passive dropdown if Tab 5 length matches a known preset
  if ABaseCable.Mode = cmPassive then
  begin
    FBusy := True;
    try
      if (Abs(LLenMm - 10.0) < 0.05) and (Abs(ABaseCable.RadiusUm - 50.0) < 1.0) then
        cmbPassiveLen.ItemIndex := 0
      else if (Abs(LLenMm - 20.0) < 0.05) and (Abs(ABaseCable.RadiusUm - 50.0) < 1.0) then
        cmbPassiveLen.ItemIndex := 1
      else if (Abs(LLenMm - 50.0) < 0.5) and (Abs(ABaseCable.RadiusUm - 238.0) < 2.0) then
        cmbPassiveLen.ItemIndex := 2
      else if (Abs(LLenMm - 2.0) < 0.05) and (Abs(ABaseCable.RadiusUm - 5.0) < 0.5) then
        cmbPassiveLen.ItemIndex := 3
      else if (Abs(LLenMm - 5.0 * LActiveDxMm) < 0.05) and
              (Abs(ABaseCable.RadiusUm - 50.0) < 1.0) then
        cmbPassiveLen.ItemIndex := 4;
    finally
      FBusy := False;
    end;
  end;
  LFixedNodeMode := chkAutoDxSweep.Checked and (ABaseCable.Mode = cmPassive) and
    (cmbPassiveLen.ItemIndex = 4) and (Abs(ABaseCable.RadiusUm - 50.0) < 1.0) and
    (Abs(LLenMm - 5.0 * LActiveDxMm) < 0.05);

  if LFixedNodeMode then
  begin
    if ABaseCable.Scheme = csCrankNicolson then
    begin
      SetLength(LDxList, Length(C_FIXED5_DX_CN));
      for LIdx := 0 to High(C_FIXED5_DX_CN) do
        LDxList[LIdx] := C_FIXED5_DX_CN[LIdx];
    end
    else
    begin
      SetLength(LDxList, Length(C_FIXED5_DX_FTCS));
      for LIdx := 0 to High(C_FIXED5_DX_FTCS) do
        LDxList[LIdx] := C_FIXED5_DX_FTCS[LIdx];
    end;
  end
  else if chkAutoDxSweep.Checked then
    LDxList := ChooseCableDxSweepMm(LLenMm, LActiveDxMm, ABaseCable.Scheme)
  else
  begin
    SetLength(LDxList, 1);
    LDxList[0] := LActiveDxMm;
  end;
  if Length(LDxList) = 0 then
  begin
    SetLength(LDxList, 1);
    LDxList[0] := LActiveDxMm;
  end;
  if Length(LDxList) > C_MAX_DX_SWEEP then
    SetLength(LDxList, C_MAX_DX_SWEEP);

  SetLength(FDelaySweep, Length(LDxList));
  LPlotted := 0;
  LActiveIdx := -1;
  for LIdx := 0 to High(LDxList) do
  begin
    FDelaySweep[LIdx].DxMm := LDxList[LIdx];
    if LFixedNodeMode then
      FDelaySweep[LIdx].LengthMm := 5.0 * LDxList[LIdx]
    else
      FDelaySweep[LIdx].LengthMm := LLenMm;
    FDelaySweep[LIdx].IsActive := Abs(LDxList[LIdx] - LActiveDxMm) < 1.0E-4;
    FDelaySweep[LIdx].PeakVelMs := NaN;
    FDelaySweep[LIdx].VRegMs := NaN;
    FDelaySweep[LIdx].VEndMs := NaN;
    FDelaySweep[LIdx].DtEndMs := NaN;
    FDelaySweep[LIdx].DtTotMs := NaN;

    if FDelaySweep[LIdx].IsActive then
      LRes := FCable
    else
    begin
      LCp := ABaseCable;
      LCp.DxCm := LDxList[LIdx] / C_MM_PER_CM;
      if LFixedNodeMode then
        LCp.LengthCm := 5.0 * LCp.DxCm;
      // Only first-wave peak times and peaks are needed for comparison runs
      LCp.SaveEvery := Max(1, Round(LCp.TEnd / LCp.Dt));
      SimulateCable(AParams, LCp, LRes);
    end;

    FDelaySweep[LIdx].Stable := LRes.Stable;
    FDelaySweep[LIdx].R := LRes.R;
    FDelaySweep[LIdx].NNodes := LRes.NNodes;
    if LRes.Stable then
    begin
      Inc(LPlotted);
      if FDelaySweep[LIdx].IsActive then
        LActiveIdx := LIdx;
      BuildCableDelayCurves(LRes, FDelaySweep[LIdx].Curves);
      FDelaySweep[LIdx].PeakVelMs := LRes.PeakVelocityMs;
      if FDelaySweep[LIdx].Curves.NSegments > 0 then
      begin
        LJ := FDelaySweep[LIdx].Curves.NSegments - 1;
        FDelaySweep[LIdx].VEndMs := FDelaySweep[LIdx].Curves.VSegMs[LJ];
        FDelaySweep[LIdx].DtEndMs := FDelaySweep[LIdx].Curves.DtSegMs[LJ];
      end;
      if FDelaySweep[LIdx].Curves.NNodes > 0 then
      begin
        FDelaySweep[LIdx].DtTotMs :=
          FDelaySweep[LIdx].Curves.DtCumMs[FDelaySweep[LIdx].Curves.NNodes - 1];
        // Least-squares linear regression velocity v_reg = 1 / slope of dt_cum(x)
        LSumX := 0.0;
        LSumY := 0.0;
        LValidPts := 0;
        for LJ := 0 to FDelaySweep[LIdx].Curves.NNodes - 1 do
          if not IsNan(FDelaySweep[LIdx].Curves.DtCumMs[LJ]) then
          begin
            LSumX := LSumX + FDelaySweep[LIdx].Curves.XCumMm[LJ];
            LSumY := LSumY + FDelaySweep[LIdx].Curves.DtCumMs[LJ];
            Inc(LValidPts);
          end;
        if LValidPts >= 2 then
        begin
          LMeanX := LSumX / LValidPts;
          LMeanY := LSumY / LValidPts;
          LSumXX := 0.0;
          LSumXY := 0.0;
          for LJ := 0 to FDelaySweep[LIdx].Curves.NNodes - 1 do
            if not IsNan(FDelaySweep[LIdx].Curves.DtCumMs[LJ]) then
            begin
              LSumXX := LSumXX + Sqr(FDelaySweep[LIdx].Curves.XCumMm[LJ] - LMeanX);
              LSumXY := LSumXY + (FDelaySweep[LIdx].Curves.XCumMm[LJ] - LMeanX) *
                (FDelaySweep[LIdx].Curves.DtCumMs[LJ] - LMeanY);
            end;
          if (LSumXX > 1.0E-12) and (LSumXY > 1.0E-12) then
          begin
            LSlope := LSumXY / LSumXX;
            FDelaySweep[LIdx].VRegMs := 1.0 / LSlope;
          end;
        end;
      end;
    end;
  end;

  PlotPropagationCharts;

  if ABaseCable.Mode = cmActiveHH then
    LModeStr := 'ACTIVE HH'
  else
    LModeStr := 'PASSIVE RC';
  if ABaseCable.Scheme = csCrankNicolson then
    LSchemeStr := 'Crank-Nicolson'
  else
    LSchemeStr := 'Explicit FTCS';
  LKMaxActive := 0.5 * Sqr(ABaseCable.DxCm) / Max(1.0E-12, FCable.D);

  if ABaseCable.Drive = cdVoltageTrace then
    LDriveStr := ActiveAPGProtocolSummary
  else
    LDriveStr := Format('Pulses %s uA/cm2', [FloatText(ABaseCable.StimAmp, 1)]);

  if LFixedNodeMode then
    lblDelayInfo.Caption := Format(
      '%s (5 nodes) | %s | %s | a=%s um | %d curve(s)',
      [LModeStr, LSchemeStr, LDriveStr, FloatText(ABaseCable.RadiusUm, 1), LPlotted])
  else
    lblDelayInfo.Caption := Format(
      '%s | %s | %s | L=%s mm (%d nodes), a=%s um | %d curve(s)',
      [LModeStr, LSchemeStr, LDriveStr, FloatText(LLenMm, 1), FCable.NNodes,
      FloatText(ABaseCable.RadiusUm, 1), LPlotted]);

  LLines := memDelaySummary.Lines;
  LLines.BeginUpdate;
  try
    LLines.Clear;
    if LFixedNodeMode then
      LLines.Add(Format('Mode: %s (Fixed 5 segments, L = 5*dx) | %s | a = %s um, k = %s ms',
        [LModeStr, LSchemeStr, FloatText(ABaseCable.RadiusUm, 1),
        FloatText(ABaseCable.Dt, 4)]))
    else
      LLines.Add(Format('Mode: %s | Scheme: %s | L = %s mm (%d nodes), a = %s um, k = %s ms',
        [LModeStr, LSchemeStr, FloatText(LLenMm, 2), FCable.NNodes,
        FloatText(ABaseCable.RadiusUm, 1), FloatText(ABaseCable.Dt, 4)]));
    LLines.Add('Drive: ' + LDriveStr);
    LLines.Add(Format('D = %s cm2/ms, lambda = %s mm | FTCS k_max(active dx) = %s ms',
      [FloatText(FCable.D, 5), FloatText(FCable.LambdaCm * C_MM_PER_CM, 4),
      FloatText(LKMaxActive, 5)]));
    LSep := StringOfChar('-', 78);
    LLines.Add(LSep);
    LLines.Add('  dx(mm)  L(mm)  N  r=Dk/h2  v_reg   v_end  dt_end  dt_tot   A(L)%');
    LLines.Add(LSep);
    for LIdx := 0 to High(FDelaySweep) do
    begin
      if FDelaySweep[LIdx].IsActive then
        LActiveMark := '*'
      else
        LActiveMark := ' ';
      if FDelaySweep[LIdx].Stable then
        LStatusStr := FloatText(FDelaySweep[LIdx].VRegMs, 2)
      else
        LStatusStr := 'r>0.5';
      LLines.Add(Format('%s%6s  %5s %2d  %7s %6s %7s %7s %7s %7s',
        [LActiveMark,
        FloatText(FDelaySweep[LIdx].DxMm, 2),
        FloatText(FDelaySweep[LIdx].LengthMm, 1),
        FDelaySweep[LIdx].NNodes,
        FloatText(FDelaySweep[LIdx].R, 4),
        LStatusStr,
        FloatText(FDelaySweep[LIdx].VEndMs, 2),
        FloatText(FDelaySweep[LIdx].DtEndMs, 3),
        FloatText(FDelaySweep[LIdx].DtTotMs, 3),
        FloatText(FDelaySweep[LIdx].Curves.RetentionEndPct, 1)]));
    end;
    LLines.Add(LSep);
    LLines.Add('* = active Tab 5 run. v_reg = 1/slope of dt_cum(x). Units: m/s, ms, %.');
    if chkAutoDxSweep.Checked and (ABaseCable.Scheme = csExplicitFTCS) then
    begin
      if LFixedNodeMode then
        LLines.Add('Note: FTCS requires dx >= 0.376 mm (r <= 0.5 at a = 50 um); switch to CN for 0.20 mm.')
      else if Abs(LLenMm - 2.0) < 0.05 then
        LLines.Add('Note: dx = 0.10 mm skipped in FTCS (r = 0.706 > 0.5); switch to CN to include.')
      else if (Abs(LLenMm - 10.0) < 0.1) or (Abs(LLenMm - 20.0) < 0.2) then
        LLines.Add('Note: switch to Crank-Nicolson to add dx = 0.20 mm (51 or 101 nodes).')
      else if Abs(LLenMm - 50.0) < 0.5 then
        LLines.Add('Note: dx = 0.50 mm skipped in FTCS (r = 1.345 > 0.5); switch to CN to include.')
      else if Abs(LLenMm - 60.0) < 0.5 then
        LLines.Add('Note: dx = 0.50 mm skipped in FTCS (r = 1.345 > 0.5); switch to CN to include.');
    end;
    if ABaseCable.Mode = cmPassive then
      LLines.Add('Physics: passive RC cable attenuates Vpeak(x) and drops dt_seg at x -> L (dv/dx = 0).')
    else
      LLines.Add('Physics: active HH regenerates the wave at every node; dt_seg and v stay flat in interior.');

    // Node Probe Points for active dx (all nodes when N <= 6; key probes on 50 mm)
    if (LActiveIdx >= 0) and (FDelaySweep[LActiveIdx].Curves.NNodes >= 2) then
    begin
      LLines.Add('');
      LLines.Add(Format('Node Probe Points (active dx = %s mm, L = %s mm):',
        [FloatText(FDelaySweep[LActiveIdx].DxMm, 2),
         FloatText(FDelaySweep[LActiveIdx].LengthMm, 1)]));
      if FDelaySweep[LActiveIdx].Curves.NNodes <= 6 then
      begin
        LLines.Add('Node  x(mm)  Vpeak(mV)  t_peak(ms)  dt_cum(ms)  dt_seg(ms)  v_seg(m/s)');
        for LJ := 0 to FDelaySweep[LActiveIdx].Curves.NNodes - 1 do
        begin
          if LJ = 0 then
          begin
            LDtSegStr := '       -';
            LVSegStr := '        -';
          end
          else
          begin
            LDtSegStr := Format('%8s', [FloatText(FDelaySweep[LActiveIdx].Curves.DtSegMs[LJ - 1], 3)]);
            LVSegStr := Format('%9s', [FloatText(FDelaySweep[LActiveIdx].Curves.VSegMs[LJ - 1], 2)]);
          end;
          LLines.Add(Format('%3d  %6s   %8s    %8s    %8s    %s   %s',
            [LJ,
            FloatText(FDelaySweep[LActiveIdx].Curves.XCumMm[LJ], 2),
            FloatText(FDelaySweep[LActiveIdx].Curves.FirstPeakVm[LJ], 2),
            FloatText(FDelaySweep[LActiveIdx].Curves.TPeakMs[LJ], 3),
            FloatText(FDelaySweep[LActiveIdx].Curves.DtCumMs[LJ], 3),
            LDtSegStr, LVSegStr]));
        end;
      end
      else
      begin
        if Abs(LLenMm - 50.0) < 0.5 then
        begin
          SetLength(LProbes, Length(C_PROBES_50));
          for LP := 0 to High(C_PROBES_50) do
            LProbes[LP] := C_PROBES_50[LP];
        end
        else if Abs(LLenMm - 20.0) < 0.2 then
        begin
          SetLength(LProbes, Length(C_PROBES_20));
          for LP := 0 to High(C_PROBES_20) do
            LProbes[LP] := C_PROBES_20[LP];
        end
        else if Abs(LLenMm - 10.0) < 0.1 then
        begin
          SetLength(LProbes, Length(C_PROBES_10));
          for LP := 0 to High(C_PROBES_10) do
            LProbes[LP] := C_PROBES_10[LP];
        end
        else if Abs(LLenMm - 5.0) < 0.05 then
        begin
          SetLength(LProbes, Length(C_PROBES_5));
          for LP := 0 to High(C_PROBES_5) do
            LProbes[LP] := C_PROBES_5[LP];
        end
        else
        begin
          LProbeCount := Min(6, FDelaySweep[LActiveIdx].Curves.NNodes);
          SetLength(LProbes, LProbeCount);
          for LP := 0 to LProbeCount - 1 do
            LProbes[LP] := LLenMm * LP / Max(1, LProbeCount - 1);
        end;
        LLines.Add('   x(mm)   Vpeak(mV)   amp(mV)   t_peak(ms)   dt_cum(ms)');
        for LP := 0 to High(LProbes) do
        begin
          LTargetX := LProbes[LP];
          LBestJ := 0;
          LBestDist := MaxDouble;
          for LJ := 0 to FDelaySweep[LActiveIdx].Curves.NNodes - 1 do
          begin
            LDist := Abs(FDelaySweep[LActiveIdx].Curves.XCumMm[LJ] - LTargetX);
            if LDist < LBestDist then
            begin
              LBestDist := LDist;
              LBestJ := LJ;
            end;
          end;
          LAmp := FDelaySweep[LActiveIdx].Curves.FirstPeakVm[LBestJ] - V_REST_ABS;
          LLines.Add(Format('%8s  %10s  %8s   %10s   %10s',
            [FloatText(FDelaySweep[LActiveIdx].Curves.XCumMm[LBestJ], 2),
            FloatText(FDelaySweep[LActiveIdx].Curves.FirstPeakVm[LBestJ], 3),
            FloatText(LAmp, 3),
            FloatText(FDelaySweep[LActiveIdx].Curves.TPeakMs[LBestJ], 3),
            FloatText(FDelaySweep[LActiveIdx].Curves.DtCumMs[LBestJ], 3)]));
        end;
      end;
    end;
  finally
    LLines.EndUpdate;
  end;
end;

procedure TForm1.cmbPassiveLenChange(Sender: TObject);
var
  LCable: TCableParams;
  LScheme: Integer;
begin
  if (csLoading in ComponentState) or FBusy then
    Exit;
  LScheme := rgAPPScheme.ItemIndex;
  case cmbPassiveLen.ItemIndex of
    0:
      begin
        // Default: full passive cable L = 10 mm (26 nodes, a = 50 um, dx = 0.40 mm)
        LCable := PassiveFullCableParams;
      end;
    1:
      begin
        // Extended passive cable L = 20 mm (51 nodes, a = 50 um, dx = 0.40 mm)
        LCable := PassiveFullCableParams;
        LCable.LengthCm := 2.0;
      end;
    2:
      begin
        // Fixed 50 mm passive cable at squid radius a = 238 um (lambda = 7.045 mm)
        // so passive peak stays detectable up to x = 50 mm (0, 1, 10..50 mm)
        LCable := LecturerCableParams;
        LCable.RadiusUm := 238.0;
        LCable.LengthCm := 5.0;
        LCable.DxCm := 0.1;
      end;
    3:
      begin
        // Fixed 2 mm lecturer passive preset (a = 5 um, dx = 0.40 mm)
        LCable := LecturerCableParams;
      end;
  else
    begin
      // Index 4: Fixed 5 segments (Nodes 0..5), a = 50 um (lambda = 3.23 mm),
      // sweeps dx = 0.4, 0.6, 0.8, 1.0 mm -> L = 2, 3, 4, 5 mm
      LCable := FixedNodeCableParams;
    end;
  end;
  ApplyAPPPreset(LCable, C_MODE_PASSIVE, C_DRIVE_APG, LScheme);
  chkAutoDxSweep.Checked := True;
  btnRunAPPClick(nil);
end;

procedure TForm1.cmbPropYModeChange(Sender: TObject);
begin
  if (csLoading in ComponentState) or FBusy then
    Exit;
  if Length(FDelaySweep) = 0 then
    Exit;
  PlotPropagationCharts;
end;

procedure TForm1.UpdateAPPFrame;
var
  LIdx: Integer;
  LTime: Double;
begin
  if not FCableValid then
    Exit;
  FAPPFrame := EnsureRange(tbAPPTime.Position, 0, FCable.NSaved - 1);
  LTime := FCable.T[FAPPFrame];
  lblAPPTime.Caption := Format('t = %s ms', [FloatText(LTime, 2)]);
  serLiveProfile.BeginUpdate;
  try
    serLiveProfile.Clear;
    for LIdx := 0 to FCable.NNodes - 1 do
      serLiveProfile.AddXY(FCable.X[LIdx] * C_MM_PER_CM,
        FCable.Vm[FAPPFrame][LIdx]);
    serLiveProfile.Title := Format('time slider: t = %s ms',
      [FloatText(LTime, 2)]);
    serLiveProfile.LegendTitle := serLiveProfile.Title;
  finally
    serLiveProfile.EndUpdate;
  end;
  chtAPPSpace.Invalidate;
  serTimeCursor.Clear;
  serTimeCursor.AddXY(LTime, C_VM_LO - 10.0);
  serTimeCursor.AddXY(LTime, C_VM_HI + 10.0);
  RefreshSpaceTime;
end;

procedure TForm1.tbAPPTimeChange(Sender: TObject);
begin
  if csLoading in ComponentState then
    Exit;
  UpdateAPPFrame;
end;

procedure TForm1.StopPlay;
var
  LWasRunning: Boolean;
begin
  LWasRunning := tmrPlay.Enabled;
  tmrPlay.Enabled := False;
  btnPlay.Caption := 'Play';
  StyleFlatButton(btnPlay, bkSuccess);
  if LWasRunning and FCableValid and (not (csDestroying in ComponentState)) then
    RefreshSpaceTime;
end;

procedure TForm1.btnPlayClick(Sender: TObject);
begin
  if not FCableValid then
  begin
    SetStatus('Run the APP simulation first.');
    Exit;
  end;
  if tmrPlay.Enabled then
    StopPlay
  else
  begin
    if tbAPPTime.Position >= tbAPPTime.Max then
      tbAPPTime.Position := 0;
    btnPlay.Caption := 'Pause';
    StyleFlatButton(btnPlay, bkSecondary);
    tmrPlay.Enabled := True;
  end;
end;

procedure TForm1.tmrPlayTimer(Sender: TObject);
begin
  // about 200 animation steps for the whole simulated time
  if tbAPPTime.Position >= tbAPPTime.Max then
    StopPlay
  else
    tbAPPTime.Position := Min(tbAPPTime.Max,
      tbAPPTime.Position + Max(1, FCable.NSaved div 200));
end;

procedure TForm1.rgAPPViewClick(Sender: TObject);
var
  L3D: Boolean;
begin
  if csLoading in ComponentState then
    Exit;
  L3D := rgAPPView.ItemIndex >= 1;   // 3D waterfall or 3D mesh
  lblYaw.Enabled := L3D;
  tbYaw.Enabled := L3D;
  lblPitch.Enabled := L3D;
  tbPitch.Enabled := L3D;
  RefreshSpaceTime;
end;

procedure TForm1.tbViewChange(Sender: TObject);
begin
  if csLoading in ComponentState then
    Exit;
  lblYaw.Caption := Format('Azimuth %d', [tbYaw.Position]);
  lblPitch.Caption := Format('Elevation %d', [tbPitch.Position]);
  RefreshSpaceTime;
end;

procedure TForm1.BuildHeatMap;
var
  LK, LJ: Integer;
begin
  // width = saved time frames, height = nodes (x = 0 at the bottom row)
  FHeatMap.SetSize(FCable.NSaved, FCable.NNodes);
  for LK := 0 to FCable.NSaved - 1 do
    for LJ := 0 to FCable.NNodes - 1 do
      FHeatMap.Canvas.Pixels[LK, FCable.NNodes - 1 - LJ] :=
        VmColor(FCable.Vm[LK][LJ]);
end;

procedure FitProjection(const ACosA, ASinA, ACosB, ASinB: Double;
  const AArea: TRect; out AScale: Double; out ACx, ACy: Integer);
var
  LMinX, LMaxX, LMinY, LMaxY, LT, LX, LV, LSx, LSy, LZ: Double;
  LI, LJ, LK: Integer;
begin
  // Scale and centre that fit the projected bounding box of the normalised
  // data cube t, x in [-1, 1], Vm in [C_3D_VBASE, C_3D_VBASE + C_3D_VSPAN]
  // into AArea for the current yaw and pitch (no clipping at any angle).
  LMinX := MaxDouble;
  LMaxX := -MaxDouble;
  LMinY := MaxDouble;
  LMaxY := -MaxDouble;
  for LI := 0 to 1 do
    for LJ := 0 to 1 do
      for LK := 0 to 1 do
      begin
        LT := 2 * LI - 1;
        LX := 2 * LJ - 1;
        LV := C_3D_VBASE + LK * C_3D_VSPAN;
        LSx := LT * ACosA + LX * ASinA;
        LZ := -LT * ASinA + LX * ACosA;
        LSy := LV * ACosB + LZ * ASinB;
        LMinX := Min(LMinX, LSx);
        LMaxX := Max(LMaxX, LSx);
        LMinY := Min(LMinY, LSy);
        LMaxY := Max(LMaxY, LSy);
      end;
  AScale := Min((AArea.Right - AArea.Left) / Max(1.0E-6, LMaxX - LMinX),
    (AArea.Bottom - AArea.Top) / Max(1.0E-6, LMaxY - LMinY));
  AScale := Max(1.0, AScale);
  ACx := (AArea.Left + AArea.Right) div 2 - Round(AScale * 0.5 * (LMinX + LMaxX));
  ACy := (AArea.Top + AArea.Bottom) div 2 + Round(AScale * 0.5 * (LMinY + LMaxY));
end;

procedure TForm1.pbSpaceTimePaint(Sender: TObject);
begin
  // WM_PAINT (window exposed or resized): compose off-screen, copy once
  PaintSpaceTimeBuffered;
end;

procedure TForm1.pbNodes3DMouseMove(Sender: TObject; Shift: TShiftState;
  X, Y: Integer);
begin
  SetActiveTarget(pbNodes3D);
  SetReadout('');
end;

procedure TForm1.pbNodes3DPaint(Sender: TObject);
var
  LW, LH: Integer;
begin
  LW := pbNodes3D.Width;
  LH := pbNodes3D.Height;
  if (LW <= 0) or (LH <= 0) then
    Exit;
  FNodes3DBuffer.SetSize(LW, LH);
  FNodes3DBuffer.Canvas.Brush.Style := bsSolid;
  FNodes3DBuffer.Canvas.Brush.Color := clWhite;
  FNodes3DBuffer.Canvas.Pen.Style := psSolid;
  FNodes3DBuffer.Canvas.Pen.Width := 1;
  FNodes3DBuffer.Canvas.Font.Name := 'Segoe UI';
  FNodes3DBuffer.Canvas.Font.Size := 9;
  FNodes3DBuffer.Canvas.Font.Color := C_TEXT;
  FNodes3DBuffer.Canvas.Font.Style := [];
  FNodes3DBuffer.Canvas.FillRect(Rect(0, 0, LW, LH));
  if not FCableValid then
  begin
    FNodes3DBuffer.Canvas.Font.Style := [fsBold];
    FNodes3DBuffer.Canvas.TextOut(16, 12, 'Full-axon 3D mesh of Vm(x, t)');
    FNodes3DBuffer.Canvas.Font.Style := [];
    FNodes3DBuffer.Canvas.TextOut(16, 36, 'Press Run APP simulation (F5) to draw.');
  end
  else
  begin
    DrawMesh(FNodes3DBuffer.Canvas, LW, LH, slSurface);
    FNodes3DBuffer.Canvas.Brush.Style := bsClear;
    FNodes3DBuffer.Canvas.Font.Name := 'Segoe UI';
    FNodes3DBuffer.Canvas.Font.Size := 9;
    FNodes3DBuffer.Canvas.Font.Color := C_TEXT;
    FNodes3DBuffer.Canvas.Font.Style := [];
    DrawMesh(FNodes3DBuffer.Canvas, LW, LH, slOverlay);
  end;
  pbNodes3D.Canvas.Draw(0, 0, FNodes3DBuffer);
end;

procedure TForm1.PaintSpaceTimeBuffered;
var
  LW, LH: Integer;
begin
  LW := pbSpaceTime.Width;
  LH := pbSpaceTime.Height;
  if (LW <= 0) or (LH <= 0) then
    Exit;
  FSpaceBuffer.SetSize(LW, LH);
  DrawSpaceTime(FSpaceBuffer.Canvas, LW, LH);
  pbSpaceTime.Canvas.Draw(0, 0, FSpaceBuffer);
end;

procedure TForm1.RefreshSpaceTime;
begin
  // Animation, time slider, yaw/pitch: draw straight onto the paint box
  // from the off-screen buffer instead of Invalidate. Invalidate makes the
  // parent panel erase the area to white before the view is drawn again,
  // which was the flicker of the 3D views (ISS-026).
  if (PageControl1.ActivePage = tsAPP) and pbSpaceTime.Visible then
    PaintSpaceTimeBuffered
  else
    pbSpaceTime.Invalidate;
  if (PageControl1.ActivePage = tsAPPNodes) and pbNodes3D.Visible then
    pbNodes3DPaint(nil)
  else
    pbNodes3D.Invalidate;
end;

procedure TForm1.DrawSpaceTime(ACanvas: TCanvas; AWidth, AHeight: Integer);

  procedure PrepareCanvas(ATarget: TCanvas);
  begin
    ATarget.Brush.Style := bsSolid;
    ATarget.Brush.Color := clWhite;
    ATarget.Pen.Style := psSolid;
    ATarget.Pen.Width := 1;
    ATarget.Font.Name := 'Segoe UI';
    ATarget.Font.Size := 9;
    ATarget.Font.Color := C_TEXT;
    ATarget.Font.Style := [];
  end;

var
  LKey: string;
begin
  PrepareCanvas(ACanvas);
  if (not FCableValid) or (rgAPPView.ItemIndex < 1) then
  begin
    ACanvas.FillRect(Rect(0, 0, AWidth, AHeight));
    if not FCableValid then
    begin
      ACanvas.Font.Style := [fsBold];
      ACanvas.TextOut(16, 8, 'Space-time view of Vm(x, t)');
      ACanvas.Font.Style := [];
      ACanvas.TextOut(16, 32, 'Run the APP simulation to draw the view.');
    end
    else
      DrawHeatMap(ACanvas, AWidth, AHeight);   // a single StretchDraw
    Exit;
  end;

  // Live playback: draw progressive 3D traces up to FAPPFrame in real time
  if tmrPlay.Enabled then
  begin
    ACanvas.FillRect(Rect(0, 0, AWidth, AHeight));
    if rgAPPView.ItemIndex = 1 then
    begin
      DrawWaterfall(ACanvas, AWidth, AHeight, slSurface);
      PrepareCanvas(ACanvas);
      DrawWaterfall(ACanvas, AWidth, AHeight, slOverlay);
    end
    else
    begin
      DrawMesh(ACanvas, AWidth, AHeight, slSurface);
      PrepareCanvas(ACanvas);
      DrawMesh(ACanvas, AWidth, AHeight, slOverlay);
    end;
    Exit;
  end;

  // 3D views: the surface depends only on the run, the view angles and the
  // size, not on the time slider. It is rendered once into FSpaceCache and
  // re-used; every frame only copies the cache and draws the moving profile.
  LKey := Format('%d|%d|%d|%d|%d|%d', [rgAPPView.ItemIndex, tbYaw.Position,
    tbPitch.Position, AWidth, AHeight, FCableRunId]);
  if LKey <> FSpaceCacheKey then
  begin
    FSpaceCache.SetSize(AWidth, AHeight);
    PrepareCanvas(FSpaceCache.Canvas);
    FSpaceCache.Canvas.FillRect(Rect(0, 0, AWidth, AHeight));
    if rgAPPView.ItemIndex = 1 then
      DrawWaterfall(FSpaceCache.Canvas, AWidth, AHeight, slSurface)
    else
      DrawMesh(FSpaceCache.Canvas, AWidth, AHeight, slSurface);
    FSpaceCacheKey := LKey;
  end;
  ACanvas.Draw(0, 0, FSpaceCache);
  PrepareCanvas(ACanvas);
  if rgAPPView.ItemIndex = 1 then
    DrawWaterfall(ACanvas, AWidth, AHeight, slOverlay)
  else
    DrawMesh(ACanvas, AWidth, AHeight, slOverlay);
end;

procedure TForm1.DrawHeatMap(ACanvas: TCanvas; AWidth, AHeight: Integer);
const
  C_ML = 64;   // margins (pixels)
  C_MR = 80;
  C_MT = 28;
  C_MB = 36;
var
  LPlot: TRect;
  LIdx, LY, LX: Integer;
  LText: string;
begin
  ACanvas.Font.Style := [fsBold];
  ACanvas.TextOut(C_ML, 6, 'Space-time map of Vm (colour = mV, viridis)');
  ACanvas.Font.Style := [];
  LPlot := Rect(C_ML, C_MT, AWidth - C_MR, AHeight - C_MB);
  FHeatRect := LPlot;
  if (LPlot.Right <= LPlot.Left + 10) or (LPlot.Bottom <= LPlot.Top + 10) then
    Exit;
  ACanvas.StretchDraw(LPlot, FHeatMap);
  ACanvas.Brush.Style := bsClear;
  ACanvas.Pen.Color := C_TEXT;
  ACanvas.Pen.Width := 1;
  ACanvas.Rectangle(LPlot);
  // time cursor from the slider
  LX := LPlot.Left + Round(FAPPFrame / Max(1, FCable.NSaved - 1) *
    (LPlot.Right - LPlot.Left));
  ACanvas.Pen.Color := clWhite;
  ACanvas.Pen.Width := 2;
  ACanvas.MoveTo(LX, LPlot.Top);
  ACanvas.LineTo(LX, LPlot.Bottom);
  ACanvas.Pen.Width := 1;
  // axis annotations
  ACanvas.TextOut(LPlot.Left, LPlot.Bottom + 4, '0');
  LText := FloatText(FCable.T[FCable.NSaved - 1], 1) + ' ms';
  ACanvas.TextOut(LPlot.Right - ACanvas.TextWidth(LText), LPlot.Bottom + 4, LText);
  LText := 't (ms)';
  ACanvas.TextOut((LPlot.Left + LPlot.Right - ACanvas.TextWidth(LText)) div 2,
    LPlot.Bottom + 4, LText);
  LText := FloatText(FCable.X[FCable.NNodes - 1] * C_MM_PER_CM, 1) + ' mm';
  ACanvas.TextOut(LPlot.Left - ACanvas.TextWidth(LText) - 4, LPlot.Top, LText);
  LText := '0 mm';
  ACanvas.TextOut(LPlot.Left - ACanvas.TextWidth(LText) - 4,
    LPlot.Bottom - ACanvas.TextHeight(LText), LText);
  LText := 'x (mm)';
  ACanvas.TextOut(LPlot.Left - ACanvas.TextWidth(LText) - 4,
    (LPlot.Top + LPlot.Bottom - ACanvas.TextHeight(LText)) div 2, LText);
  // colour bar
  for LY := LPlot.Top to LPlot.Bottom do
  begin
    ACanvas.Pen.Color := VmColor(C_VM_HI - (C_VM_HI - C_VM_LO) *
      (LY - LPlot.Top) / Max(1, LPlot.Bottom - LPlot.Top));
    ACanvas.MoveTo(LPlot.Right + 12, LY);
    ACanvas.LineTo(LPlot.Right + 26, LY);
  end;
  for LIdx := 0 to 2 do
  begin
    case LIdx of
      0:
        LText := FloatText(C_VM_HI, 0) + ' mV';
      1:
        LText := FloatText(0.5 * (C_VM_HI + C_VM_LO), 0) + ' mV';
    else
      LText := FloatText(C_VM_LO, 0) + ' mV';
    end;
    LY := LPlot.Top + LIdx * (LPlot.Bottom - LPlot.Top) div 2 -
      ACanvas.TextHeight(LText) div 2;
    ACanvas.TextOut(LPlot.Right + 30, LY, LText);
  end;
end;

procedure TForm1.DrawWaterfall(ACanvas: TCanvas; AWidth, AHeight: Integer;
  ALayer: TSpaceLayer);
const
  C_MAX_LINES = 40;
  C_MAX_POINTS = 300;
var
  LCosA, LSinA, LCosB, LSinB, LScale, LTMax, LXMax, LDxMm: Double;
  LCx, LCy, LNodeStep, LFrameStep, LJ, LK, LN, LLine, LLines: Integer;
  LMaxFrame, LRightMargin, LLegCount, LLegW, LLegH, LLegX, LLegY, LI, LNodeIdx: Integer;
  LCurve, LPoly: array of TPoint;
  LText: string;

  function TNorm(AFrame: Integer): Double;
  begin
    Result := 2.0 * FCable.T[AFrame] / LTMax - 1.0;
  end;

  function XNorm(ANode: Integer): Double;
  begin
    Result := 2.0 * FCable.X[ANode] / LXMax - 1.0;
  end;

  function VNorm(const AVm: Double): Double;
  begin
    Result := C_3D_VBASE + C_3D_VSPAN * EnsureRange((AVm - C_VM_LO) /
      (C_VM_HI - C_VM_LO), 0.0, 1.0);
  end;

  function Project(const AT, AX, AV: Double): TPoint;
  var
    LX1, LZ1: Double;
  begin
    // yaw about the vertical (Vm) axis, then pitch about the screen x axis
    LX1 := AT * LCosA + AX * LSinA;
    LZ1 := -AT * LSinA + AX * LCosA;
    Result.X := LCx + Round(LScale * LX1);
    Result.Y := LCy - Round(LScale * (AV * LCosB + LZ1 * LSinB));
  end;

  procedure AxisLine(const AP0, AP1: TPoint; const ALabel: string);
  begin
    ACanvas.MoveTo(AP0.X, AP0.Y);
    ACanvas.LineTo(AP1.X, AP1.Y);
    ACanvas.TextOut(AP1.X + 4, AP1.Y - ACanvas.TextHeight(ALabel) div 2, ALabel);
  end;

begin
  LCosA := Cos(DegToRad(tbYaw.Position));
  LSinA := Sin(DegToRad(tbYaw.Position));
  LCosB := Cos(DegToRad(tbPitch.Position));
  LSinB := Sin(DegToRad(tbPitch.Position));
  if AWidth > 460 then
    LRightMargin := 205
  else
    LRightMargin := C_3D_MARGIN_RIGHT;
  FitProjection(LCosA, LSinA, LCosB, LSinB, Rect(C_3D_MARGIN_LEFT,
    C_3D_MARGIN_TOP, AWidth - LRightMargin, AHeight - C_3D_MARGIN_BOTTOM),
    LScale, LCx, LCy);
  LTMax := Max(1.0E-9, FCable.T[FCable.NSaved - 1]);
  LXMax := Max(1.0E-9, FCable.X[FCable.NNodes - 1]);
  LDxMm := LXMax * C_MM_PER_CM / Max(1, FCable.NNodes - 1);

  if ALayer = slOverlay then
  begin
    // moving part: spatial profile at the slider time (bold black)
    SetLength(LCurve, FCable.NNodes);
    for LJ := 0 to FCable.NNodes - 1 do
      LCurve[LJ] := Project(TNorm(FAPPFrame), XNorm(LJ),
        VNorm(FCable.Vm[FAPPFrame][LJ]));
    ACanvas.Pen.Color := C_BLACK;
    ACanvas.Pen.Width := 2;
    ACanvas.Polyline(LCurve);
    ACanvas.Pen.Width := 1;
    ACanvas.Brush.Style := bsClear;
    if tmrPlay.Enabled then
      LText := Format('Live playback: t = %s / %s ms (bold line = spatial profile Vm(x))',
        [FloatText(FCable.T[FAPPFrame], 2), FloatText(LTMax, 1)])
    else
      LText := Format('Black line: Vm(x) at t = %s ms (click Play for live sweep)',
        [FloatText(FCable.T[FAPPFrame], 2)]);
    ACanvas.TextOut(16, AHeight - ACanvas.TextHeight(LText) - 6, LText);
    Exit;
  end;

  // static part (cached) or progressive live sweep up to FAPPFrame
  ACanvas.Font.Style := [fsBold];
  ACanvas.TextOut(16, 6, Format('3D waterfall of Vm(x, t), dx = %s mm ' +
    '(%d nodes, L = %s mm), yaw %d deg, pitch %d deg',
    [FloatText(LDxMm, 2), FCable.NNodes, FloatText(LXMax * C_MM_PER_CM, 1),
     tbYaw.Position, tbPitch.Position]));
  ACanvas.Font.Style := [];
  LNodeStep := Max(1, Ceil(FCable.NNodes / C_MAX_LINES));
  LFrameStep := Max(1, Ceil(FCable.NSaved / C_MAX_POINTS));
  if tmrPlay.Enabled then
    LMaxFrame := EnsureRange(FAPPFrame, 0, FCable.NSaved - 1)
  else
    LMaxFrame := FCable.NSaved - 1;

  // axes (drawn first so that the curves occlude them)
  ACanvas.Pen.Color := C_LABEL;
  ACanvas.Pen.Width := 1;
  ACanvas.Brush.Style := bsClear;
  AxisLine(Project(-1, -1, C_3D_VBASE), Project(1, -1, C_3D_VBASE),
    'Time = ' + FloatText(LTMax, 1) + ' ms');
  AxisLine(Project(-1, -1, C_3D_VBASE), Project(-1, 1, C_3D_VBASE),
    'Delta x: ' + FloatText(LXMax * C_MM_PER_CM, 1) + ' mm');
  AxisLine(Project(-1, -1, C_3D_VBASE), Project(-1, -1, C_3D_VBASE + C_3D_VSPAN),
    'Vm = ' + FloatText(C_VM_HI, 0) + ' mV');

  // painter's algorithm: the farthest node line is drawn first. Depth of a
  // node line grows with x * cos(yaw) (pitch is restricted to 0..80 deg).
  LLines := (FCable.NNodes - 1) div LNodeStep + 1;
  for LLine := 0 to LLines - 1 do
  begin
    if LCosA >= 0.0 then
      LJ := (LLines - 1 - LLine) * LNodeStep
    else
      LJ := LLine * LNodeStep;
    LN := 0;
    SetLength(LCurve, LMaxFrame div LFrameStep + 3);
    LK := 0;
    while LK <= LMaxFrame do
    begin
      LCurve[LN] := Project(TNorm(LK), XNorm(LJ), VNorm(FCable.Vm[LK][LJ]));
      Inc(LN);
      Inc(LK, LFrameStep);
    end;
    if (LN = 0) or ((LN - 1) * LFrameStep < LMaxFrame) then
    begin
      LCurve[LN] := Project(TNorm(LMaxFrame), XNorm(LJ),
        VNorm(FCable.Vm[LMaxFrame][LJ]));
      Inc(LN);
    end;
    SetLength(LCurve, LN);
    if LN >= 2 then
    begin
      // filled silhouette (hides the curves behind) + coloured outline
      SetLength(LPoly, LN + 2);
      for LK := 0 to LN - 1 do
        LPoly[LK] := LCurve[LK];
      LPoly[LN] := Project(TNorm(LMaxFrame), XNorm(LJ), C_3D_VBASE);
      LPoly[LN + 1] := Project(TNorm(0), XNorm(LJ), C_3D_VBASE);
      ACanvas.Pen.Style := psClear;
      ACanvas.Brush.Style := bsSolid;
      ACanvas.Brush.Color := clWhite;
      ACanvas.Polygon(LPoly);
      ACanvas.Pen.Style := psSolid;
      ACanvas.Pen.Width := 2;
      ACanvas.Pen.Color := OrderedLineColor(LJ, FCable.NNodes);
      ACanvas.Polyline(LCurve);
      ACanvas.Pen.Width := 1;
    end;
  end;

  // Boxed node legend on the right (shows exact dx and each node position)
  if AWidth > 460 then
  begin
    LLegCount := Min(8, FCable.NNodes);
    LLegW := 182;
    LLegH := 30 + LLegCount * 17 + 8;
    LLegX := AWidth - LLegW - 12;
    LLegY := 30;
    ACanvas.Brush.Style := bsSolid;
    ACanvas.Brush.Color := clWhite;
    ACanvas.Pen.Style := psSolid;
    ACanvas.Pen.Color := TColor($CCCCCC);
    ACanvas.Pen.Width := 1;
    ACanvas.Rectangle(LLegX, LLegY, LLegX + LLegW, LLegY + LLegH);
    ACanvas.Brush.Style := bsClear;
    ACanvas.Font.Style := [fsBold];
    ACanvas.Font.Size := 8;
    ACanvas.TextOut(LLegX + 8, LLegY + 6,
      Format('Nodes (dx = %s mm)', [FloatText(LDxMm, 2)]));
    ACanvas.Font.Style := [];
    for LI := 0 to LLegCount - 1 do
    begin
      if FCable.NNodes <= 8 then
        LNodeIdx := LI
      else
        LNodeIdx := Round(LI * (FCable.NNodes - 1) / Max(1, LLegCount - 1));
      ACanvas.Pen.Color := OrderedLineColor(LNodeIdx, FCable.NNodes);
      ACanvas.Pen.Width := 3;
      ACanvas.MoveTo(LLegX + 8, LLegY + 32 + LI * 17);
      ACanvas.LineTo(LLegX + 24, LLegY + 32 + LI * 17);
      ACanvas.Pen.Width := 1;
      if LNodeIdx = 0 then
        LText := Format('Node 0 (%s mm, In)',
          [FloatText(FCable.X[LNodeIdx] * C_MM_PER_CM, 2)])
      else
        LText := Format('Node %d (%s mm)',
          [LNodeIdx, FloatText(FCable.X[LNodeIdx] * C_MM_PER_CM, 2)]);
      ACanvas.TextOut(LLegX + 30, LLegY + 25 + LI * 17, LText);
    end;
    ACanvas.Font.Size := 9;
  end;
  ACanvas.Brush.Style := bsClear;
end;

procedure TForm1.DrawMesh(ACanvas: TCanvas; AWidth, AHeight: Integer;
  ALayer: TSpaceLayer);
const
  C_MAX_NODES = 65;     // draw every node of up to 65-node cables (full axon)
  C_MAX_FRAMES = 180;   // dense time wireframe matching HH-Sim slide 11
  C_MESH_RED = TColor($001E1ED8);   // vivid HH-Sim red (RGB 216, 30, 30)
var
  LCosA, LSinA, LCosB, LSinB, LScaleX, LScaleY, LTMax, LXMax, LDxMm: Double;
  LMinX, LMaxX, LMinY, LMaxY, LT, LX, LV, LSx, LSy, LZ: Double;
  LCx, LCy, LNodeStep, LFrameStep, LNx, LNt, LI, LJ, LK, LRow, LCol, LMaxFrame: Integer;
  LRightMargin, LLegCount, LLegW, LLegH, LLegX, LLegY, LNodeIdx: Integer;
  LArea: TRect;
  LNodes, LFrames: array of Integer;
  LGrid: array of array of TPoint;
  LQuad: array[0..3] of TPoint;
  LCurve: array of TPoint;
  LRowUp, LColUp: Boolean;
  LText: string;

  function Project(const AT, AX, AV: Double): TPoint;
  var
    LX1, LZ1: Double;
  begin
    // Azimuth (Yaw) about Vm, then Elevation (Pitch), scaled to fill the canvas
    LX1 := AT * LCosA + AX * LSinA;
    LZ1 := -AT * LSinA + AX * LCosA;
    Result.X := LCx + Round(LScaleX * LX1);
    Result.Y := LCy - Round(LScaleY * (AV * LCosB + LZ1 * LSinB));
  end;

  function VNorm(const AVm: Double): Double;
  begin
    Result := C_3D_VBASE + C_3D_VSPAN * EnsureRange((AVm - C_VM_LO) /
      (C_VM_HI - C_VM_LO), 0.0, 1.0);
  end;

  procedure AxisLine(const AP0, AP1: TPoint; const ALabel: string);
  begin
    ACanvas.MoveTo(AP0.X, AP0.Y);
    ACanvas.LineTo(AP1.X, AP1.Y);
    ACanvas.TextOut(AP1.X + 4, AP1.Y - ACanvas.TextHeight(ALabel) div 2, ALabel);
  end;

  procedure DrawCell(ARow, ACol: Integer);
  begin
    // Opaque white hidden-surface polygon fill + vivid red wireframe edges
    // matching the HH-Sim APP 3D mesh (slide 11)
    LQuad[0] := LGrid[ARow][ACol];
    LQuad[1] := LGrid[ARow][ACol + 1];
    LQuad[2] := LGrid[ARow + 1][ACol + 1];
    LQuad[3] := LGrid[ARow + 1][ACol];
    ACanvas.Brush.Color := clWhite;
    ACanvas.Pen.Color := C_MESH_RED;
    ACanvas.Polygon(LQuad);
  end;

begin
  // Full-axon wireframe surface Vm(x, t) matching HH-Sim slide 11 (Azimuth 30,
  // Elevation 45, vivid red mesh spanning x = 0..L across all discrete nodes).
  LCosA := Cos(DegToRad(tbYaw.Position));
  LSinA := Sin(DegToRad(tbYaw.Position));
  LCosB := Cos(DegToRad(tbPitch.Position));
  LSinB := Sin(DegToRad(tbPitch.Position));

  LRightMargin := 178;
  if AWidth < 520 then
    LRightMargin := C_3D_MARGIN_RIGHT;
  LArea := Rect(C_3D_MARGIN_LEFT + 12, C_3D_MARGIN_TOP,
    AWidth - LRightMargin, AHeight - C_3D_MARGIN_BOTTOM - 6);

  // Exact bounding box with controlled horizontal expansion (up to 1.65x) so
  // the 3D mesh fills the full wide panel cleanly without clipping at any angle
  LMinX := MaxDouble;
  LMaxX := -MaxDouble;
  LMinY := MaxDouble;
  LMaxY := -MaxDouble;
  for LI := 0 to 1 do
    for LJ := 0 to 1 do
      for LK := 0 to 1 do
      begin
        LT := 2 * LI - 1;
        LX := 2 * LJ - 1;
        LV := C_3D_VBASE + LK * C_3D_VSPAN;
        LSx := LT * LCosA + LX * LSinA;
        LZ := -LT * LSinA + LX * LCosA;
        LSy := LV * LCosB + LZ * LSinB;
        LMinX := Min(LMinX, LSx);
        LMaxX := Max(LMaxX, LSx);
        LMinY := Min(LMinY, LSy);
        LMaxY := Max(LMaxY, LSy);
      end;
  LScaleY := Max(1.0, (LArea.Bottom - LArea.Top) / Max(1.0E-6, LMaxY - LMinY));
  LScaleX := Max(1.0, Min((LArea.Right - LArea.Left) / Max(1.0E-6, LMaxX - LMinX),
    1.65 * LScaleY));
  if LScaleX < LScaleY then
    LScaleY := LScaleX;
  LCx := (LArea.Left + LArea.Right) div 2 - Round(LScaleX * 0.5 * (LMinX + LMaxX));
  LCy := (LArea.Top + LArea.Bottom) div 2 + Round(LScaleY * 0.5 * (LMinY + LMaxY));

  LTMax := Max(1.0E-9, FCable.T[FCable.NSaved - 1]);
  LXMax := Max(1.0E-9, FCable.X[FCable.NNodes - 1]);
  LDxMm := LXMax * C_MM_PER_CM / Max(1, FCable.NNodes - 1);

  // sub-sample only if NNodes > 65; for 26 or 51 nodes every node is drawn
  LNodeStep := Max(1, Ceil((FCable.NNodes - 1) / C_MAX_NODES));
  LFrameStep := Max(1, Ceil((FCable.NSaved - 1) / C_MAX_FRAMES));
  LNx := (FCable.NNodes - 1) div LNodeStep + 1;
  if (LNx - 1) * LNodeStep < FCable.NNodes - 1 then
    Inc(LNx);
  LNt := (FCable.NSaved - 1) div LFrameStep + 1;
  if (LNt - 1) * LFrameStep < FCable.NSaved - 1 then
    Inc(LNt);
  if (LNx < 2) or (LNt < 2) then
    Exit;

  if ALayer = slOverlay then
  begin
    // moving part: spatial profile Vm(x) at the slider time (bold dark blue/black)
    SetLength(LCurve, FCable.NNodes);
    for LI := 0 to FCable.NNodes - 1 do
      LCurve[LI] := Project(2.0 * FCable.T[FAPPFrame] / LTMax - 1.0,
        2.0 * FCable.X[LI] / LXMax - 1.0, VNorm(FCable.Vm[FAPPFrame][LI]));
    ACanvas.Pen.Color := C_BLACK;
    ACanvas.Pen.Width := 2;
    ACanvas.Polyline(LCurve);
    ACanvas.Pen.Width := 1;
    ACanvas.Brush.Style := bsClear;
    LText := Format('Full-axon 3D mesh: %d x-nodes (0.00..%s mm, dx = %s mm), ' +
      '%d t-slices. Black line: Vm(x) at t = %s ms (time slider)',
      [LNx, FloatText(LXMax * C_MM_PER_CM, 2), FloatText(LDxMm, 2), LNt,
       FloatText(FCable.T[FAPPFrame], 2)]);
    ACanvas.TextOut(16, AHeight - ACanvas.TextHeight(LText) - 6, LText);
    Exit;
  end;

  // static part (cached): title, axes, full-axon red mesh, and right-side node box
  ACanvas.Font.Style := [fsBold];
  ACanvas.TextOut(16, 6, Format('3D mesh of Vm(x, t) - full axon L = %s mm ' +
    '(%d nodes, dx = %s mm), Azimuth %d deg, Elevation %d deg',
    [FloatText(LXMax * C_MM_PER_CM, 1), FCable.NNodes, FloatText(LDxMm, 2),
     tbYaw.Position, tbPitch.Position]));
  ACanvas.Font.Style := [];
  SetLength(LNodes, LNx);
  for LI := 0 to LNx - 1 do
    LNodes[LI] := Min(LI * LNodeStep, FCable.NNodes - 1);
  SetLength(LFrames, LNt);
  for LI := 0 to LNt - 1 do
    LFrames[LI] := Min(LI * LFrameStep, FCable.NSaved - 1);

  // projected grid points
  SetLength(LGrid, LNx, LNt);
  for LI := 0 to LNx - 1 do
    for LJ := 0 to LNt - 1 do
      LGrid[LI][LJ] := Project(2.0 * FCable.T[LFrames[LJ]] / LTMax - 1.0,
        2.0 * FCable.X[LNodes[LI]] / LXMax - 1.0,
        VNorm(FCable.Vm[LFrames[LJ]][LNodes[LI]]));

  // axes first, so that the surface occludes them
  ACanvas.Pen.Color := C_LABEL;
  ACanvas.Pen.Width := 1;
  ACanvas.Pen.Style := psSolid;
  ACanvas.Brush.Style := bsClear;
  AxisLine(Project(-1, -1, C_3D_VBASE), Project(1, -1, C_3D_VBASE),
    'Time = ' + FloatText(LTMax, 1) + ' ms');
  AxisLine(Project(-1, -1, C_3D_VBASE), Project(-1, 1, C_3D_VBASE),
    'Axon x = ' + FloatText(LXMax * C_MM_PER_CM, 1) + ' mm');
  AxisLine(Project(-1, -1, C_3D_VBASE), Project(-1, -1, C_3D_VBASE + C_3D_VSPAN),
    'Vm = ' + FloatText(C_VM_HI, 0) + ' mV');

  // Painter's algorithm from far to near (depth z = -t sin(yaw) + x cos(yaw))
  if tmrPlay.Enabled then
    LMaxFrame := EnsureRange(FAPPFrame, 0, FCable.NSaved - 1)
  else
    LMaxFrame := FCable.NSaved - 1;
  LRowUp := LCosA < 0.0;
  LColUp := LSinA > 0.0;
  ACanvas.Brush.Style := bsSolid;
  ACanvas.Pen.Width := 1;
  for LI := 0 to LNx - 2 do
  begin
    if LRowUp then
      LRow := LI
    else
      LRow := LNx - 2 - LI;
    for LJ := 0 to LNt - 2 do
    begin
      if LColUp then
        LCol := LJ
      else
        LCol := LNt - 2 - LJ;
      if LFrames[LCol + 1] > LMaxFrame then
        Continue;
      DrawCell(LRow, LCol);
    end;
  end;

  // Compact boxed node legend on the right showing full axon coverage 0..L
  if AWidth >= 520 then
  begin
    LLegCount := Min(6, FCable.NNodes);
    LLegW := 162;
    LLegH := 28 + LLegCount * 17 + 8;
    LLegX := AWidth - LLegW - 10;
    LLegY := 32;
    ACanvas.Brush.Style := bsSolid;
    ACanvas.Brush.Color := clWhite;
    ACanvas.Pen.Color := TColor($00CBD5E1);
    ACanvas.Pen.Width := 1;
    ACanvas.Rectangle(LLegX, LLegY, LLegX + LLegW, LLegY + LLegH);
    ACanvas.Font.Size := 8;
    ACanvas.Font.Style := [fsBold];
    ACanvas.Font.Color := C_TEXT;
    ACanvas.TextOut(LLegX + 8, LLegY + 6,
      Format('Full axon (dx=%s mm)', [FloatText(LDxMm, 2)]));
    ACanvas.Font.Style := [];
    for LI := 0 to LLegCount - 1 do
    begin
      LNodeIdx := Round(LI * (FCable.NNodes - 1) / Max(1, LLegCount - 1));
      ACanvas.Pen.Color := C_MESH_RED;
      ACanvas.Pen.Width := 2;
      ACanvas.MoveTo(LLegX + 8, LLegY + 30 + LI * 17);
      ACanvas.LineTo(LLegX + 22, LLegY + 30 + LI * 17);
      ACanvas.Pen.Width := 1;
      ACanvas.Brush.Style := bsClear;
      if LNodeIdx = 0 then
        LText := 'N0: 0.00 mm (In)'
      else if LNodeIdx = FCable.NNodes - 1 then
        LText := Format('N%d: %s mm (End)',
          [LNodeIdx, FloatText(FCable.X[LNodeIdx] * C_MM_PER_CM, 2)])
      else
        LText := Format('N%d: %s mm',
          [LNodeIdx, FloatText(FCable.X[LNodeIdx] * C_MM_PER_CM, 2)]);
      ACanvas.TextOut(LLegX + 28, LLegY + 23 + LI * 17, LText);
    end;
    ACanvas.Font.Size := 9;
  end;
  ACanvas.Brush.Style := bsClear;
end;

procedure TForm1.SpaceTimeMouseMove(Sender: TObject; Shift: TShiftState;
  X, Y: Integer);
var
  LFrame, LNode: Integer;
begin
  SetActiveTarget(pbSpaceTime);
  if (not FCableValid) or (rgAPPView.ItemIndex <> 0) or
     (not PtInRect(FHeatRect, Point(X, Y))) then
  begin
    SetReadout('');
    Exit;
  end;
  LFrame := EnsureRange(Round((X - FHeatRect.Left) /
    Max(1, FHeatRect.Right - FHeatRect.Left) * (FCable.NSaved - 1)),
    0, FCable.NSaved - 1);
  LNode := EnsureRange(Round((FHeatRect.Bottom - Y) /
    Max(1, FHeatRect.Bottom - FHeatRect.Top) * (FCable.NNodes - 1)),
    0, FCable.NNodes - 1);
  SetReadout(Format('t = %s ms   |   x = %s mm   |   Vm = %s mV',
    [FloatText(FCable.T[LFrame], 2), FloatText(FCable.X[LNode] * C_MM_PER_CM, 2),
     FloatText(FCable.Vm[LFrame][LNode], 2)]));
end;

procedure TForm1.btnExportAPPClick(Sender: TObject);
var
  LList: TStringList;
  LK, LJ: Integer;
  LLine: string;
begin
  if not FCableValid then
  begin
    ShowError('Run the APP simulation first.');
    Exit;
  end;
  LList := TStringList.Create;
  try
    LLine := 't_ms';
    for LJ := 0 to FCable.NNodes - 1 do
      LLine := LLine + ',Vm_x' + FloatText(FCable.X[LJ] * C_MM_PER_CM, 3) + 'mm';
    LList.Add(LLine);
    for LK := 0 to FCable.NSaved - 1 do
    begin
      LLine := FloatText(FCable.T[LK], 4);
      for LJ := 0 to FCable.NNodes - 1 do
        LLine := LLine + ',' + FloatText(FCable.Vm[LK][LJ], 4);
      LList.Add(LLine);
    end;
    SaveLines(LList, 'APP_result.csv');
  finally
    LList.Free;
  end;
end;

procedure TForm1.btnExportDelayClick(Sender: TObject);
var
  LList: TStringList;
  LIdx, LJ: Integer;
  LDtSeg, LVSeg, LDtCum, LPeak: Double;
begin
  if Length(FDelaySweep) = 0 then
  begin
    ShowError('Run the APP simulation first to populate Tab 6.');
    Exit;
  end;
  LList := TStringList.Create;
  try
    LList.Add('dx_mm,is_active,stable,r_diff,node,x_mm,t_peak_ms,dt_seg_ms,dt_cum_ms,v_seg_ms,retention_end_pct');
    for LIdx := 0 to High(FDelaySweep) do
    begin
      if not FDelaySweep[LIdx].Stable then
        Continue;
      for LJ := 0 to FDelaySweep[LIdx].Curves.NNodes - 1 do
      begin
        if LJ = 0 then
        begin
          LDtSeg := NaN;
          LVSeg := NaN;
        end
        else
        begin
          LDtSeg := FDelaySweep[LIdx].Curves.DtSegMs[LJ - 1];
          LVSeg := FDelaySweep[LIdx].Curves.VSegMs[LJ - 1];
        end;
        LDtCum := FDelaySweep[LIdx].Curves.DtCumMs[LJ];
        LPeak := FDelaySweep[LIdx].Curves.RetentionEndPct;
        LList.Add(Format('%s,%d,1,%s,%d,%s,%s,%s,%s,%s,%s',
          [FloatText(FDelaySweep[LIdx].DxMm, 4),
          Ord(FDelaySweep[LIdx].IsActive),
          FloatText(FDelaySweep[LIdx].R, 5),
          LJ,
          FloatText(FDelaySweep[LIdx].Curves.XCumMm[LJ], 4),
          FloatText(FDelaySweep[LIdx].Curves.TPeakMs[LJ], 5),
          FloatText(LDtSeg, 5),
          FloatText(LDtCum, 5),
          FloatText(LVSeg, 4),
          FloatText(LPeak, 3)]));
      end;
    end;
    SaveLines(LList, 'APP_propagation_dx_sweep.csv');
  finally
    LList.Free;
  end;
end;

{ Tab 7: model parameters }

procedure TForm1.btnResetModelClick(Sender: TObject);
begin
  InitModelEditor;
  SetStatus('Model parameters reset to Hodgkin-Huxley (1952) values.');
end;

{ Clear buttons: remove the results of one tab and return it to its
  initial state (parameters are kept) }

procedure TForm1.btnClearAPGClick(Sender: TObject);
begin
  FAPGValid := False;
  ClearChart(chtVm);
  ClearChart(chtCurrents);
  ClearChart(chtGates);
  ClearChart(chtConductance);
  memAPG.Clear;
  SetReadout('');
  SetStatus('Tab 1 cleared.');
end;

procedure TForm1.btnClearPhaseClick(Sender: TObject);
begin
  ClearChart(chtPhaseM);
  ClearChart(chtPhaseH);
  ClearChart(chtPhaseN);
  ClearChart(chtTau);
  SetReadout('');
  SetStatus('Tab 2 cleared. Run tab 1 or press F5 to draw the phase plots again.');
end;

procedure TForm1.btnClearRefClick(Sender: TObject);
begin
  tmrRefDebounce.Enabled := False;
  SetLength(FRefInterval, 0);
  SetLength(FRefThreshold, 0);
  SetLength(FRefPeak, 0);
  FRefBaseline := NaN;
  ClearChart(chtRefThreshold);
  ClearChart(chtRefExample);
  memRef.Clear;
  SetReadout('');
  SetStatus('Tab 3 cleared.');
end;

procedure TForm1.btnClearISIClick(Sender: TObject);
begin
  SetLength(FISIJin, 0);
  SetLength(FISIValue, 0);
  SetLength(FISICount, 0);
  ClearChart(chtISI);
  ClearChart(chtISIFreq);
  ClearChart(chtISITraces);
  memISI.Clear;
  SetReadout('');
  SetStatus('Tab 4 cleared.');
end;

procedure TForm1.btnClearAPPClick(Sender: TObject);
begin
  StopPlay;
  FCableValid := False;
  FAPPFrame := 0;
  Inc(FCableRunId);           // drops the cached 3D surface
  FSpaceCacheKey := '';
  ClearChart(chtAPPTime);
  ClearChart(chtAPPSpace);
  PlotNodeStrips;
  tbAPPTime.Position := 0;
  lblAPPTime.Caption := 't = 0.00 ms';
  memAPP.Clear;
  ClearDelayAnalysis;
  RefreshSpaceTime;
  SetReadout('');
  SetStatus('Tabs 5, 6 and 7 cleared.');
end;

procedure TForm1.btnClearDelayClick(Sender: TObject);
begin
  ClearDelayAnalysis;
  SetReadout('');
  SetStatus('Tab 7 cleared. Press Run APP simulation or F5 to redraw.');
end;

{ Mathematical sheets (separate windows, EquationViewer.pas) }

function TForm1.SheetForControl(Sender: TObject): Integer;
begin
  // Tag of a flat button holds its colour role, so the sheet is found from
  // the button itself
  if (Sender = btnSheet1) then
    Result := C_SHEET_MEMBRANE
  else if (Sender = btnSheet2) or (Sender = btnTheoryPhase) then
    Result := C_SHEET_GATING
  else if (Sender = btnSheet3) or (Sender = btnTheoryAPG) then
    Result := C_SHEET_RK4
  else if (Sender = btnSheet4) or (Sender = btnSheetCable) or
          (Sender = btnTheoryDelay) then
    Result := C_SHEET_CABLE
  else if (Sender = btnSheet5) or (Sender = btnSheetFD) then
    Result := C_SHEET_FD
  else if (Sender = btnSheet6) or (Sender = btnTheoryRef) or
          (Sender = btnTheoryISI) then
    Result := C_SHEET_ANALYSIS
  else
    Result := 0;
end;

function TForm1.SheetForActiveTab: Integer;
begin
  if PageControl1.ActivePage = tsPhase then
    Result := C_SHEET_GATING
  else if (PageControl1.ActivePage = tsRefractory) or
          (PageControl1.ActivePage = tsISI) then
    Result := C_SHEET_ANALYSIS
  else if (PageControl1.ActivePage = tsAPP) or
          (PageControl1.ActivePage = tsAPPNodes) or
          (PageControl1.ActivePage = tsAPPDelay) then
    Result := C_SHEET_FD
  else if PageControl1.ActivePage = tsModel then
    Result := C_SHEET_MEMBRANE
  else
    Result := C_SHEET_RK4;
end;

procedure TForm1.OpenSheet(AIndex: Integer);
begin
  if (AIndex < SHEET_FIRST) or (AIndex > SHEET_LAST) then
    Exit;
  try
    ShowEquationSheet(Self, AIndex);
    SetStatus(Format('Sheet %d opened: %s', [AIndex, SheetTitle(AIndex)]));
  except
    on E: Exception do
    begin
      AppendLog('ERROR', 'Sheet ' + IntToStr(AIndex) + ': ' + E.Message);
      ShowError('The sheet could not be opened: ' + E.Message);
    end;
  end;
end;

procedure TForm1.btnSheetClick(Sender: TObject);
begin
  OpenSheet(SheetForControl(Sender));
end;

{ Reference figures (lecture slides and the 1952 paper, FigureViewer.pas) }

function TForm1.FigureForActiveTab: Integer;
begin
  if PageControl1.ActivePage = tsAPG then
    Result := FIG_APG
  else if PageControl1.ActivePage = tsPhase then
    Result := FIG_PHASE
  else if PageControl1.ActivePage = tsRefractory then
    Result := FIG_REFRACTORY
  else if PageControl1.ActivePage = tsISI then
    Result := FIG_CF
  else if (PageControl1.ActivePage = tsAPP) or
          (PageControl1.ActivePage = tsAPPNodes) or
          (PageControl1.ActivePage = tsAPPDelay) then
    Result := FIG_APP
  else
    Result := FIG_OVERVIEW;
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
    begin
      AppendLog('ERROR', 'Reference figures: ' + E.Message);
      ShowError('The reference figures could not be opened: ' + E.Message);
    end;
  end;
end;

procedure TForm1.btnRefFiguresClick(Sender: TObject);
begin
  OpenReferenceFigures;
end;

end.

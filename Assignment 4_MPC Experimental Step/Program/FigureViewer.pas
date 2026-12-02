unit FigureViewer;

{
  FigureViewer.pas - Window with the reference figures of the assignment.

  Course : Biocybernetics (EB234701), Class Q - Assignment 4
  Author : Jeremia Christ Immanuel Manalu (5023231017)

  The program is built on figures that were given with the problem: the
  assignment sheet "MPC Experimental Steps", the lecture slides "Model
  Predictive Control" and "State Space Model Program" (Ho-Kalman step
  response model realization) and the lecturer's program MPC.exe. This
  window shows those figures next to the program, one page per figure.
  They are excerpts reproduced unchanged (cropped and scaled only; the
  lecturer's initials in the window title of three MPC.exe screenshots are
  masked, as everywhere in the repository). Every page names its source
  and the part of the program that uses it. R1 to R8 are the primary
  figures, R9 to R14 additional references.

  Form rules
    - Everything is designed in FigureViewer.dfm and visible in the Form
      Designer: one tab per figure with its title, the picture (PNG stored
      in the form), the link to the program and the source line.
    - The form is not auto-created. ShowReferenceFigures creates it once,
      selects the figure that belongs to the active tab of the main form and
      shows it non-modal, owned by the main form.
    - Pictures are shown at 1:1 (scroll bars, mouse wheel) unless "Fit to
      window" is ticked. Left/Right arrows or the buttons change the figure,
      Esc closes the window.
    - The program's own derivations stay in the equation sheet (Unit2.pas);
      this window holds source material only.
}

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Classes,
  System.Types, System.Math, System.UITypes, Vcl.Graphics, Vcl.Controls,
  Vcl.Forms, Vcl.ExtCtrls, Vcl.StdCtrls, Vcl.ComCtrls, Vcl.Dialogs,
  Vcl.Clipbrd, Vcl.Imaging.pngimage;

const
  FIG_FIRST = 1;
  FIG_LAST = 14;
  FIG_PRIMARY_LAST = 8;  // R1..R8 primary figures, R9..R14 additional

  { first figure shown for each tab of the main form }
  FIG_OVERVIEW = 1;      // MPC structure, all problems
  FIG_P1 = 2;            // tab 1, bilinear discretisation
  FIG_P2 = 4;            // tab 2, Ho-Kalman realisation
  FIG_P3 = 7;            // tab 3, observer gain

type
  TFigureViewerForm = class(TForm)
    pnlBar: TPanel;
    lblNote: TLabel;
    btnClose: TPanel;
    btnSavePNG: TPanel;
    btnCopy: TPanel;
    btnNext: TPanel;
    btnPrev: TPanel;
    cbFit: TCheckBox;
    pgFigures: TPageControl;
    tsFig01: TTabSheet;
    lblTitle01: TLabel;
    lblUse01: TLabel;
    lblSource01: TLabel;
    sbFig01: TScrollBox;
    imgFig01: TImage;
    tsFig02: TTabSheet;
    lblTitle02: TLabel;
    lblUse02: TLabel;
    lblSource02: TLabel;
    sbFig02: TScrollBox;
    imgFig02: TImage;
    tsFig03: TTabSheet;
    lblTitle03: TLabel;
    lblUse03: TLabel;
    lblSource03: TLabel;
    sbFig03: TScrollBox;
    imgFig03: TImage;
    tsFig04: TTabSheet;
    lblTitle04: TLabel;
    lblUse04: TLabel;
    lblSource04: TLabel;
    sbFig04: TScrollBox;
    imgFig04: TImage;
    tsFig05: TTabSheet;
    lblTitle05: TLabel;
    lblUse05: TLabel;
    lblSource05: TLabel;
    sbFig05: TScrollBox;
    imgFig05: TImage;
    tsFig06: TTabSheet;
    lblTitle06: TLabel;
    lblUse06: TLabel;
    lblSource06: TLabel;
    sbFig06: TScrollBox;
    imgFig06: TImage;
    tsFig07: TTabSheet;
    lblTitle07: TLabel;
    lblUse07: TLabel;
    lblSource07: TLabel;
    sbFig07: TScrollBox;
    imgFig07: TImage;
    tsFig08: TTabSheet;
    lblTitle08: TLabel;
    lblUse08: TLabel;
    lblSource08: TLabel;
    sbFig08: TScrollBox;
    imgFig08: TImage;
    tsFig09: TTabSheet;
    lblTitle09: TLabel;
    lblUse09: TLabel;
    lblSource09: TLabel;
    sbFig09: TScrollBox;
    imgFig09: TImage;
    tsFig10: TTabSheet;
    lblTitle10: TLabel;
    lblUse10: TLabel;
    lblSource10: TLabel;
    sbFig10: TScrollBox;
    imgFig10: TImage;
    tsFig11: TTabSheet;
    lblTitle11: TLabel;
    lblUse11: TLabel;
    lblSource11: TLabel;
    sbFig11: TScrollBox;
    imgFig11: TImage;
    tsFig12: TTabSheet;
    lblTitle12: TLabel;
    lblUse12: TLabel;
    lblSource12: TLabel;
    sbFig12: TScrollBox;
    imgFig12: TImage;
    tsFig13: TTabSheet;
    lblTitle13: TLabel;
    lblUse13: TLabel;
    lblSource13: TLabel;
    sbFig13: TScrollBox;
    imgFig13: TImage;
    tsFig14: TTabSheet;
    lblTitle14: TLabel;
    lblUse14: TLabel;
    lblSource14: TLabel;
    sbFig14: TScrollBox;
    imgFig14: TImage;
    procedure FormCreate(Sender: TObject);
    procedure FormKeyDown(Sender: TObject; var Key: Word; Shift: TShiftState);
    procedure FormClose(Sender: TObject; var Action: TCloseAction);
    procedure pgFiguresChange(Sender: TObject);
    procedure cbFitClick(Sender: TObject);
    procedure btnPrevClick(Sender: TObject);
    procedure btnNextClick(Sender: TObject);
    procedure btnCopyClick(Sender: TObject);
    procedure btnSavePNGClick(Sender: TObject);
    procedure btnCloseClick(Sender: TObject);
    procedure FlatButtonEnter(Sender: TObject);
    procedure FlatButtonLeave(Sender: TObject);
  private
    FImages: array[FIG_FIRST..FIG_LAST] of TImage;
    FBoxes: array[FIG_FIRST..FIG_LAST] of TScrollBox;
    function ActiveFigure: Integer;
    procedure ApplyFit(AIndex: Integer);
    procedure UpdateCaption;
    procedure FitToWorkArea(AOwnerForm: TForm);
  public
    destructor Destroy; override;
    procedure SelectFigure(AIndex: Integer);
    { every wheel message of this window: scroll the visible figure }
    procedure MouseWheelHandler(var Message: TMessage); override;
  end;

{ Short title of reference figure AIndex (FIG_FIRST..FIG_LAST) }
function ReferenceFigureTitle(AIndex: Integer): string;
{ Creates the window once, selects figure AIndex and shows it non-modal }
procedure ShowReferenceFigures(AOwnerForm: TForm; AIndex: Integer);
{ Frees the window (called by the main form when it is destroyed) }
procedure CloseReferenceFigures;

implementation

{$R *.dfm}

const
  C_AUTHOR_PREFIX = 'Jeremia Christ Immanuel Manalu - 5023231017 - ';

  C_FIG_TITLE: array[FIG_FIRST..FIG_LAST] of string = (
    'Structure of model predictive control',
    'Continuous state-space model, Problem 1',
    'Bilinear discretisation, Ad, Bd, Cd, Dd',
    'Step response model, h = S(i) - S(i-1)',
    'Ho-Kalman steps 1 to 3, Hankel, Ok, Cl',
    'Ho-Kalman step 4, SVD and A, B, C, D',
    'Observer with gain Kob, Problem 3',
    'Observer error and pole placement',
    'Discrete state equations (additional)',
    'Lecturer program, Discretization (additional)',
    'Lecturer program, State Space Model (additional)',
    'Plant and observer, Problem 3 (additional)',
    'Discrete observer in MPC (additional)',
    'Lecturer program, Observer (additional)');

  C_FIG_FILE: array[FIG_FIRST..FIG_LAST] of string = (
    'R01_MPC_Structure.png', 'R02_SS_Block.png', 'R03_Bilinear.png',
    'R04_Step_Model.png', 'R05_SSR_Hankel.png', 'R06_SSR_SVD.png',
    'R07_Observer_Block.png', 'R08_Observer_Error.png',
    'R09_Discrete_SS.png', 'R10_Lecturer_Discretization.png',
    'R11_Lecturer_SS_Model.png', 'R12_Plant_Observer.png',
    'R13_MPC_Observer.png', 'R14_Lecturer_Observer.png');

  { flat button colours (TColor = BGR): light grey and the EXIT red of Unit1 }
  C_FACE_SECONDARY = TColor($00E8E8E8);
  C_HOVER_SECONDARY = TColor($00D6D6D6);
  C_FACE_DANGER = TColor($002828C6);
  C_HOVER_DANGER = TColor($001F1FA3);

  C_IMAGE_MARGIN = 8;
  C_WORKAREA_FRACTION = 0.9;
  C_WHEEL_LINES = 3;
  C_LINE_PIXELS = 20;

var
  GFigureForm: TFigureViewerForm = nil;

function ReferenceFigureTitle(AIndex: Integer): string;
begin
  if (AIndex >= FIG_FIRST) and (AIndex <= FIG_LAST) then
    Result := Format('R%d %s', [AIndex, C_FIG_TITLE[AIndex]])
  else
    Result := '';
end;

procedure ShowReferenceFigures(AOwnerForm: TForm; AIndex: Integer);
begin
  if GFigureForm = nil then
  begin
    GFigureForm := TFigureViewerForm.Create(Application);
    // owned by the main form: stays above it, no extra task-bar button
    if AOwnerForm <> nil then
    begin
      GFigureForm.PopupMode := pmExplicit;
      GFigureForm.PopupParent := AOwnerForm;
    end;
    GFigureForm.FitToWorkArea(AOwnerForm);
  end;
  GFigureForm.SelectFigure(AIndex);
  GFigureForm.Show;
  if GFigureForm.WindowState = wsMinimized then
    GFigureForm.WindowState := wsNormal;
  GFigureForm.BringToFront;
end;

procedure CloseReferenceFigures;
begin
  FreeAndNil(GFigureForm);
end;

{ TFigureViewerForm }

destructor TFigureViewerForm.Destroy;
begin
  // ISS-114: the Application owns this window and frees its components in
  // reverse order of creation, so at exit this window is freed before the
  // main form. Clearing the global here keeps CloseReferenceFigures (called
  // from the main FormDestroy) from freeing it a second time, which raised
  // EInvalidPointer ("Invalid pointer operation") on EXIT or the X button.
  if GFigureForm = Self then
    GFigureForm := nil;
  inherited Destroy;
end;

procedure TFigureViewerForm.FormCreate(Sender: TObject);
var
  LIdx: Integer;
  LComp: TComponent;
begin
  // the pages are designed in the form; the arrays only index them
  for LIdx := FIG_FIRST to FIG_LAST do
  begin
    LComp := FindComponent(Format('imgFig%.2d', [LIdx]));
    if not (LComp is TImage) then
      raise Exception.CreateFmt('imgFig%.2d is missing in FigureViewer.dfm', [LIdx]);
    FImages[LIdx] := TImage(LComp);
    LComp := FindComponent(Format('sbFig%.2d', [LIdx]));
    if not (LComp is TScrollBox) then
      raise Exception.CreateFmt('sbFig%.2d is missing in FigureViewer.dfm', [LIdx]);
    FBoxes[LIdx] := TScrollBox(LComp);
  end;
  for LIdx := FIG_FIRST to FIG_LAST do
    ApplyFit(LIdx);
  UpdateCaption;
end;

function TFigureViewerForm.ActiveFigure: Integer;
begin
  // tab order of pgFigures equals the figure numbers
  Result := pgFigures.ActivePageIndex + FIG_FIRST;
end;

procedure TFigureViewerForm.SelectFigure(AIndex: Integer);
begin
  AIndex := EnsureRange(AIndex, FIG_FIRST, FIG_LAST);
  pgFigures.ActivePageIndex := AIndex - FIG_FIRST;
  UpdateCaption;
end;

procedure TFigureViewerForm.UpdateCaption;
var
  LKind: string;
begin
  Caption := C_AUTHOR_PREFIX + 'Reference Figures - ' +
    ReferenceFigureTitle(ActiveFigure);
  if ActiveFigure <= FIG_PRIMARY_LAST then
    LKind := 'primary figure'
  else
    LKind := 'additional reference';
  lblNote.Caption := Format('Figure R%d of %d (%s). Source material given ' +
    'with the assignment, reproduced unchanged; each page names its source. ' +
    'Left/Right: figure, wheel: scroll, Esc: close.', [ActiveFigure, FIG_LAST, LKind]);
end;

procedure TFigureViewerForm.ApplyFit(AIndex: Integer);
var
  LImg: TImage;
begin
  LImg := FImages[AIndex];
  if cbFit.Checked then
  begin
    // scaled down (never up) to the visible area, aspect ratio kept
    LImg.AutoSize := False;
    LImg.Align := alClient;
    LImg.Stretch := False;
    LImg.Proportional := True;
    LImg.Center := True;
  end
  else
  begin
    // 1:1 pixels; the scroll box scrolls when the picture is larger
    LImg.Align := alNone;
    LImg.Proportional := False;
    LImg.Center := False;
    LImg.Left := C_IMAGE_MARGIN;
    LImg.Top := C_IMAGE_MARGIN;
    LImg.AutoSize := True;
  end;
end;

procedure TFigureViewerForm.FitToWorkArea(AOwnerForm: TForm);
var
  LWork: TRect;
begin
  if AOwnerForm <> nil then
    LWork := Screen.MonitorFromWindow(AOwnerForm.Handle).WorkareaRect
  else
    LWork := Screen.WorkAreaRect;
  // designed size, but never more than 90 % of the work area; centred
  Width := Min(Width, Round(LWork.Width * C_WORKAREA_FRACTION));
  Height := Min(Height, Round(LWork.Height * C_WORKAREA_FRACTION));
  Left := LWork.Left + (LWork.Width - Width) div 2;
  Top := LWork.Top + (LWork.Height - Height) div 2;
end;

procedure TFigureViewerForm.pgFiguresChange(Sender: TObject);
begin
  UpdateCaption;
end;

procedure TFigureViewerForm.cbFitClick(Sender: TObject);
var
  LIdx: Integer;
begin
  for LIdx := FIG_FIRST to FIG_LAST do
    ApplyFit(LIdx);
end;

procedure TFigureViewerForm.btnPrevClick(Sender: TObject);
begin
  if ActiveFigure > FIG_FIRST then
    SelectFigure(ActiveFigure - 1);
end;

procedure TFigureViewerForm.btnNextClick(Sender: TObject);
begin
  if ActiveFigure < FIG_LAST then
    SelectFigure(ActiveFigure + 1);
end;

procedure TFigureViewerForm.btnCopyClick(Sender: TObject);
var
  LBitmap: TBitmap;
  LGraphic: TGraphic;
begin
  LGraphic := FImages[ActiveFigure].Picture.Graphic;
  if (LGraphic = nil) or LGraphic.Empty then
    Exit;
  LBitmap := TBitmap.Create;
  try
    LBitmap.Assign(LGraphic);
    Clipboard.Assign(LBitmap);
  finally
    LBitmap.Free;
  end;
end;

procedure TFigureViewerForm.btnSavePNGClick(Sender: TObject);
var
  LDialog: TSaveDialog;
  LGraphic: TGraphic;
begin
  LGraphic := FImages[ActiveFigure].Picture.Graphic;
  if (LGraphic = nil) or LGraphic.Empty then
    Exit;
  LDialog := TSaveDialog.Create(Self);
  try
    LDialog.DefaultExt := 'png';
    LDialog.Filter := 'PNG images (*.png)|*.png';
    LDialog.Options := [ofOverwritePrompt, ofHideReadOnly, ofEnableSizing];
    LDialog.FileName := C_FIG_FILE[ActiveFigure];
    if LDialog.Execute then
      LGraphic.SaveToFile(LDialog.FileName);
  finally
    LDialog.Free;
  end;
end;

procedure TFigureViewerForm.btnCloseClick(Sender: TObject);
begin
  Close;
end;

procedure TFigureViewerForm.FormClose(Sender: TObject;
  var Action: TCloseAction);
begin
  // hidden, not freed: reopening keeps the selected figure and fit mode
  Action := caHide;
end;

procedure TFigureViewerForm.FormKeyDown(Sender: TObject; var Key: Word;
  Shift: TShiftState);
begin
  case Key of
    VK_ESCAPE:
      begin
        Key := 0;
        Close;
      end;
    VK_LEFT:
      begin
        Key := 0;
        btnPrevClick(nil);
      end;
    VK_RIGHT:
      begin
        Key := 0;
        btnNextClick(nil);
      end;
  end;
end;

procedure TFigureViewerForm.FlatButtonEnter(Sender: TObject);
begin
  if not (Sender is TPanel) then
    Exit;
  if TPanel(Sender).Tag = 1 then
    TPanel(Sender).Color := C_HOVER_DANGER
  else
    TPanel(Sender).Color := C_HOVER_SECONDARY;
end;

procedure TFigureViewerForm.FlatButtonLeave(Sender: TObject);
begin
  if not (Sender is TPanel) then
    Exit;
  if TPanel(Sender).Tag = 1 then
    TPanel(Sender).Color := C_FACE_DANGER
  else
    TPanel(Sender).Color := C_FACE_SECONDARY;
end;

procedure TFigureViewerForm.MouseWheelHandler(var Message: TMessage);
var
  LDelta, LStep: Integer;
  LBox: TScrollBox;
begin
  // the scroll box of the visible figure scrolls with the wheel wherever
  // the focus is; Shift + wheel scrolls horizontally
  LBox := FBoxes[ActiveFigure];
  LDelta := SmallInt(HiWord(Message.WParam));
  LStep := Round(LDelta / WHEEL_DELTA * C_WHEEL_LINES * C_LINE_PIXELS);
  if (LoWord(Message.WParam) and MK_SHIFT) <> 0 then
    LBox.HorzScrollBar.Position := LBox.HorzScrollBar.Position - LStep
  else
    LBox.VertScrollBar.Position := LBox.VertScrollBar.Position - LStep;
  Message.Result := 1;
end;

end.

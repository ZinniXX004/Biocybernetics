"""Session 11: reference figure button in Unit1.pas / Unit1.dfm and the new
unit in Project1.dpr / Project1.dproj. Every replacement must match once."""

import sys


def load(name, enc="ascii"):
    return open(name, encoding=enc, newline="").read().replace("\r\n", "\n")


def save(name, text, enc="ascii"):
    open(name, "w", encoding=enc, newline="").write(text.replace("\n", "\r\n"))


def rep(text, old, new, name):
    n = text.count(old)
    if n != 1:
        sys.exit("%s: %d matches for %r" % (name, n, old[:70]))
    return text.replace(old, new)


# Unit1.pas
p = load("Unit1.pas")
R = [
    (
        "buttons of tabs 1-5 and F1 open the sheet that belongs to the tab.\n",
        "buttons of tabs 1-5 and F1 open the sheet that belongs to the tab.\n"
        "\n"
        "  Reference figures\n"
        "    The figures the program is built on (lecture slides and Hodgkin and\n"
        "    Huxley 1952) are shown in a separate window (FigureViewer.pas). The\n"
        "    purple Reference figures button of the toolbar and F2 open the\n"
        "    figure of the active tab; tab 6 has the same button.\n",
    ),
    (
        "      secondary grey, success green, danger red) and hover/pressed shades.\n",
        "      secondary grey, success green, danger red, info teal for a sheet,\n"
        "      reference purple for the source figures) and hover/pressed shades.\n",
    ),
    (
        "  TButtonKind = (bkPrimary, bkSecondary, bkDanger, bkSuccess, bkInfo);",
        "  TButtonKind = (bkPrimary, bkSecondary, bkDanger, bkSuccess, bkInfo,\n"
        "    bkReference);",
    ),
    (
        "    btnCopyChart: TPanel;\n    btnExit: TPanel;\n",
        "    btnCopyChart: TPanel;\n    btnRefFigures: TPanel;\n    btnExit: TPanel;\n",
    ),
    (
        "    btnSheet6: TPanel;\n    lblSheetsNote: TLabel;\n",
        "    btnSheet6: TPanel;\n    btnSheetFigures: TPanel;\n    lblSheetsNote: TLabel;\n",
    ),
    (
        "    procedure btnSheetClick(Sender: TObject);\n",
        "    procedure btnSheetClick(Sender: TObject);\n"
        "    procedure btnRefFiguresClick(Sender: TObject);\n",
    ),
    (
        "    procedure OpenSheet(AIndex: Integer);\n    procedure FillAPPEditor",
        "    procedure OpenSheet(AIndex: Integer);\n"
        "    function FigureForActiveTab: Integer;\n"
        "    procedure OpenReferenceFigures;\n"
        "    procedure FillAPPEditor",
    ),
    (
        "  VCLTee.TeEngine, VCLTee.TeeProcs, VCLTee.Chart, VCLTee.Series, HHModel,\n  EquationViewer;",
        "  VCLTee.TeEngine, VCLTee.TeeProcs, VCLTee.Chart, VCLTee.Series, HHModel,\n"
        "  EquationViewer, FigureViewer;",
    ),
    (
        "  { order: primary (blue), secondary (grey), danger (red), success (green),\n"
        "    info (teal, opens a mathematical sheet) }\n"
        "  C_BTN_FACE: array[TButtonKind] of TColor = (\n"
        "    TColor($00B27200), TColor($00E8E8E8), TColor($002828C6), TColor($00327D2E),\n"
        "    TColor($006B7900));\n"
        "  C_BTN_HOVER: array[TButtonKind] of TColor = (\n"
        "    TColor($008C5A00), TColor($00D6D6D6), TColor($001F1FA3), TColor($00245E22),\n"
        "    TColor($005C6900));\n"
        "  C_BTN_DOWN: array[TButtonKind] of TColor = (\n"
        "    TColor($00734A00), TColor($00C4C4C4), TColor($00181880), TColor($001B4A1A),\n"
        "    TColor($00404D00));\n"
        "  C_BTN_TEXT: array[TButtonKind] of TColor = (\n"
        "    clWhite, TColor($00333333), clWhite, clWhite, clWhite);\n",
        "  { order: primary (blue), secondary (grey), danger (red), success (green),\n"
        "    info (teal, opens a mathematical sheet), reference (purple, opens the\n"
        "    figures of the lecture slides and the 1952 paper) }\n"
        "  C_BTN_FACE: array[TButtonKind] of TColor = (\n"
        "    TColor($00B27200), TColor($00E8E8E8), TColor($002828C6), TColor($00327D2E),\n"
        "    TColor($006B7900), TColor($009A3D6A));\n"
        "  C_BTN_HOVER: array[TButtonKind] of TColor = (\n"
        "    TColor($008C5A00), TColor($00D6D6D6), TColor($001F1FA3), TColor($00245E22),\n"
        "    TColor($005C6900), TColor($007B3054));\n"
        "  C_BTN_DOWN: array[TButtonKind] of TColor = (\n"
        "    TColor($00734A00), TColor($00C4C4C4), TColor($00181880), TColor($001B4A1A),\n"
        "    TColor($00404D00), TColor($005E2440));\n"
        "  C_BTN_TEXT: array[TButtonKind] of TColor = (\n"
        "    clWhite, TColor($00333333), clWhite, clWhite, clWhite, clWhite);\n",
    ),
    (
        "  CloseAllEquationSheets;\n  tmrPlay.Enabled := False;",
        "  CloseAllEquationSheets;\n  CloseReferenceFigures;\n  tmrPlay.Enabled := False;",
    ),
    (
        "  // F5 runs the simulation of the active tab, F1 opens its theory sheet,\n"
        "  // Esc stops the APP animation\n"
        "  if Key = VK_F1 then\n"
        "  begin\n"
        "    OpenSheet(SheetForActiveTab);\n"
        "    Key := 0;\n"
        "  end\n",
        "  // F5 runs the simulation of the active tab, F1 opens its theory sheet,\n"
        "  // F2 its reference figure, Esc stops the APP animation\n"
        "  if Key = VK_F1 then\n"
        "  begin\n"
        "    OpenSheet(SheetForActiveTab);\n"
        "    Key := 0;\n"
        "  end\n"
        "  else if Key = VK_F2 then\n"
        "  begin\n"
        "    OpenReferenceFigures;\n"
        "    Key := 0;\n"
        "  end\n",
    ),
    (
        "  StyleFlatButton(btnCopyChart, bkSecondary);\n",
        "  StyleFlatButton(btnCopyChart, bkSecondary);\n"
        "  StyleFlatButton(btnRefFigures, bkReference);\n",
    ),
    (
        "  StyleFlatButton(btnSheet6, bkInfo);\n",
        "  StyleFlatButton(btnSheet6, bkInfo);\n"
        "  StyleFlatButton(btnSheetFigures, bkReference);\n",
    ),
    (
        "procedure TForm1.btnSheetClick(Sender: TObject);\n"
        "begin\n"
        "  OpenSheet(SheetForControl(Sender));\n"
        "end;\n",
        "procedure TForm1.btnSheetClick(Sender: TObject);\n"
        "begin\n"
        "  OpenSheet(SheetForControl(Sender));\n"
        "end;\n"
        "\n"
        "{ Reference figures (lecture slides and the 1952 paper, FigureViewer.pas) }\n"
        "\n"
        "function TForm1.FigureForActiveTab: Integer;\n"
        "begin\n"
        "  if PageControl1.ActivePage = tsAPG then\n"
        "    Result := FIG_APG\n"
        "  else if PageControl1.ActivePage = tsPhase then\n"
        "    Result := FIG_PHASE\n"
        "  else if PageControl1.ActivePage = tsRefractory then\n"
        "    Result := FIG_REFRACTORY\n"
        "  else if PageControl1.ActivePage = tsISI then\n"
        "    Result := FIG_CF\n"
        "  else if PageControl1.ActivePage = tsAPP then\n"
        "    Result := FIG_APP\n"
        "  else\n"
        "    Result := FIG_OVERVIEW;\n"
        "end;\n"
        "\n"
        "procedure TForm1.OpenReferenceFigures;\n"
        "var\n"
        "  LFigure: Integer;\n"
        "begin\n"
        "  LFigure := FigureForActiveTab;\n"
        "  try\n"
        "    ShowReferenceFigures(Self, LFigure);\n"
        "    SetStatus('Reference figure opened: ' + ReferenceFigureTitle(LFigure));\n"
        "  except\n"
        "    on E: Exception do\n"
        "    begin\n"
        "      AppendLog('ERROR', 'Reference figures: ' + E.Message);\n"
        "      ShowError('The reference figures could not be opened: ' + E.Message);\n"
        "    end;\n"
        "  end;\n"
        "end;\n"
        "\n"
        "procedure TForm1.btnRefFiguresClick(Sender: TObject);\n"
        "begin\n"
        "  OpenReferenceFigures;\n"
        "end;\n",
    ),
]
for old, new in R:
    p = rep(p, old, new, "Unit1.pas")
save("Unit1.pas", p)

# Unit1.dfm: toolbar button after Copy image, tab 6 button after sheet 6
d = load("Unit1.dfm")
TOOL = """    object btnRefFigures: TPanel
      AlignWithMargins = True
      Left = 484
      Top = 4
      Width = 128
      Height = 30
      Cursor = crHandPoint
      Hint =
        'Figures from the lecture slides and the 1952 paper for the activ' +
        'e tab (F2)'
      Margins.Left = 4
      Margins.Top = 4
      Margins.Right = 2
      Margins.Bottom = 4
      Align = alLeft
      BevelOuter = bvNone
      Caption = 'Reference figures'
      Color = 10108266
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      TabOrder = 5
      OnClick = btnRefFiguresClick
    end
"""
d = rep(
    d,
    "      TabOrder = 4\n      OnClick = btnCopyChartClick\n    end\n",
    "      TabOrder = 4\n      OnClick = btnCopyChartClick\n    end\n" + TOOL,
    "Unit1.dfm",
)
d = rep(
    d,
    "      TabOrder = 5\n      OnClick = btnExitClick\n",
    "      TabOrder = 6\n      OnClick = btnExitClick\n",
    "Unit1.dfm",
)
# active chart label is alClient: it shrinks by the new button
d = rep(
    d,
    "      Left = 480\n      Top = 0\n      Width = 268\n",
    "      Left = 614\n      Top = 0\n      Width = 134\n",
    "Unit1.dfm",
)
d = rep(
    d,
    "      ExplicitLeft = 484\n      ExplicitWidth = 256\n",
    "      ExplicitLeft = 618\n      ExplicitWidth = 122\n",
    "Unit1.dfm",
)
SHEETBTN = """          object btnSheetFigures: TPanel
            AlignWithMargins = True
            Left = 0
            Top = 254
            Width = 388
            Height = 32
            Cursor = crHandPoint
            Hint =
              'Open in a separate window: figures of the lecture slides and of' +
              ' Hodgkin and Huxley (1952) used by the program'
            Margins.Left = 0
            Margins.Right = 0
            Align = alTop
            BevelOuter = bvNone
            Caption = 'Reference figures - lecture slides and HH 1952 paper'
            Color = 10108266
            Font.Charset = DEFAULT_CHARSET
            Font.Color = clWhite
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = [fsBold]
            ParentBackground = False
            ParentFont = False
            TabOrder = 6
            OnClick = btnRefFiguresClick
          end
"""
d = rep(
    d,
    "            TabOrder = 5\n            OnClick = btnSheetClick\n          end\n        end\n",
    "            TabOrder = 5\n            OnClick = btnSheetClick\n          end\n"
    + SHEETBTN
    + "        end\n",
    "Unit1.dfm",
)
d = rep(
    d,
    "          object lblSheetsNote: TLabel\n            Left = 0\n            Top = 251\n",
    "          object lblSheetsNote: TLabel\n            Left = 0\n            Top = 289\n",
    "Unit1.dfm",
)
d = rep(
    d,
    "              'Sheet 5 is the Problem 2 derivation. Yellow boxes mark the equat' +\n"
    "              'ions implemented in the program. F1 opens the sheet of the activ' +\n"
    "              'e tab.'\n",
    "              'Sheet 5 is the Problem 2 derivation. Yellow boxes mark the equat' +\n"
    "              'ions implemented in the program. F1 opens the sheet of the activ' +\n"
    "              'e tab. The purple button (F2) shows the figures of the problem m' +\n"
    "              'aterial that the program follows, with their sources.'\n",
    "Unit1.dfm",
)
d = rep(
    d,
    "            WordWrap = True\n            ExplicitTop = 260\n",
    "            WordWrap = True\n            ExplicitTop = 298\n",
    "Unit1.dfm",
)
save("Unit1.dfm", d)

# project files
pr = load("Project1.dpr")
pr = rep(
    pr,
    "  EquationViewer in 'EquationViewer.pas',\n",
    "  EquationViewer in 'EquationViewer.pas',\n"
    "  FigureViewer in 'FigureViewer.pas' {FigureViewerForm},\n",
    "Project1.dpr",
)
save("Project1.dpr", pr)
pj = load("Project1.dproj", "utf-8")
pj = rep(
    pj,
    '        <DCCReference Include="EquationViewer.pas"/>\n',
    '        <DCCReference Include="EquationViewer.pas"/>\n'
    '        <DCCReference Include="FigureViewer.pas">\n'
    "            <Form>FigureViewerForm</Form>\n"
    "            <FormType>dfm</FormType>\n"
    "        </DCCReference>\n",
    "Project1.dproj",
)
save("Project1.dproj", pj, "utf-8")
print("patched")

"""Assignment 5, session 3: add the reference figure window to the program.

Patches Unit1.pas/.dfm (button btnReference with Tag 17, F2,
FigureForActiveTab, CloseReferenceFigures in FormDestroy), Unit2.pas/.dfm
(button btnReference, F2), Project1.dpr and Project1.dproj (FigureViewer, not
auto-created). KneeModel.pas, LseDemo.pas and KneeView.pas are not touched.
Every replacement must match exactly once; line endings stay CRLF.

Usage: python3 patch_a5.py <program dir in> <program dir out>
"""

import os
import sys

SRC, DST = sys.argv[1:3]
os.makedirs(DST, exist_ok=True)


def load(name, enc="ascii"):
    raw = open(os.path.join(SRC, name), "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    if bom:
        raw = raw[3:]
    return raw.decode(enc).replace("\r\n", "\n"), bom


def save(name, text, bom=False, enc="ascii"):
    data = text.replace("\n", "\r\n").encode(enc)
    if bom:
        data = b"\xef\xbb\xbf" + data
    open(os.path.join(DST, name), "wb").write(data)


def rep(text, old, new, what):
    n = text.count(old)
    if n != 1:
        raise SystemExit("%s: %d matches" % (what, n))
    return text.replace(old, new)


# colours (TColor = BGR): RGB(94, 53, 177) face, RGB(69, 39, 160) hover
PURPLE = 94 + 53 * 256 + 177 * 65536
PURPLE_HOVER = 69 + 39 * 256 + 160 * 65536
assert PURPLE == 0x00B1355E and PURPLE_HOVER == 0x00A02745

# ---------------------------------------------------------------- Unit1.pas
u1, _ = load("Unit1.pas")
u1 = rep(
    u1,
    "  Keys and mouse: F1 opens the equation sheet (Unit2). Over a chart the\n",
    "  Keys and mouse: F1 opens the equation sheet (Unit2), F2 the figures of\n"
    "  the problem sheet and the lectures behind the active tab (FigureViewer,\n"
    "  purple button Reference figures). Over a chart the\n",
    "u1 header",
)
u1 = rep(
    u1,
    "    Button Tag 9 = START REAL-TIME (orange); while it runs the Tag is 3\n"
    "    (red) and the caption STOP.\n",
    "    Button Tag 9 = START REAL-TIME (orange); while it runs the Tag is 3\n"
    "    (red) and the caption STOP. Button Tag 17 = Reference figures (deep\n"
    "    purple).\n",
    "u1 interposer comment",
)
u1 = rep(
    u1,
    "    btnEquations: TPanel;\n",
    "    btnEquations: TPanel;\n    btnReference: TPanel;\n",
    "u1 field",
)
u1 = rep(
    u1,
    "    procedure btnEquationsClick(Sender: TObject);\n",
    "    procedure btnEquationsClick(Sender: TObject);\n"
    "    procedure btnReferenceClick(Sender: TObject);\n",
    "u1 decl ref",
)
u1 = rep(
    u1,
    "  public\n    procedure MouseWheelHandler(var Message: TMessage); override;\n  end;\n\nvar\n  Form1: TForm1;",
    "  public\n"
    "    { first reference figure (FigureViewer) for the active tab }\n"
    "    function FigureForActiveTab: Integer;\n"
    "    procedure MouseWheelHandler(var Message: TMessage); override;\n  end;\n\nvar\n  Form1: TForm1;",
    "u1 public",
)
u1 = rep(u1, "uses\n  Unit2;\n", "uses\n  Unit2, FigureViewer;\n", "u1 uses")
u1 = rep(
    u1,
    "  C_TAG_GL = 20;\n",
    "  C_TAG_GL = 20;\n  C_TAG_REFERENCE = 17;\n",
    "u1 const",
)
u1 = rep(
    u1,
    "  Result := (Tag >= 1) and (Tag <= 9);\n",
    "  Result := ((Tag >= 1) and (Tag <= 9)) or (Tag = C_TAG_REFERENCE);\n",
    "u1 isbutton",
)
u1 = rep(
    u1,
    "    7 CLEAR (green), 8 stop (indigo), 9 START REAL-TIME (orange) }\n",
    "    7 CLEAR (green), 8 stop (indigo), 9 START REAL-TIME (orange),\n"
    "    17 reference figures (deep purple) }\n",
    "u1 colour comment",
)
u1 = rep(
    u1,
    "    9:\n      begin\n        LTop := RGB(255, 138, 101);\n        LBottom := RGB(216, 67, 21);\n      end;\n",
    "    9:\n      begin\n        LTop := RGB(255, 138, 101);\n        LBottom := RGB(216, 67, 21);\n      end;\n"
    "    C_TAG_REFERENCE:\n      begin\n        LTop := RGB(126, 87, 194);\n        LBottom := RGB(69, 39, 160);\n      end;\n",
    "u1 colour 17",
)
u1 = rep(
    u1,
    "  SetStatus('Ready. F1 shows the equations.');\nend;\n",
    "  SetStatus('Ready. F1 shows the equations, F2 the reference figures.');\nend;\n",
    "u1 ready",
)
u1 = rep(
    u1,
    "  pnlGL.OnGLPaint := nil;\n  FreeAndNil(FView);\nend;\n",
    "  pnlGL.OnGLPaint := nil;\n  FreeAndNil(FView);\n"
    "  // the figure window is owned by the application, not by this form\n"
    "  CloseReferenceFigures;\nend;\n",
    "u1 destroy",
)
u1 = rep(
    u1,
    "  if Key = VK_F1 then\n  begin\n    btnEquationsClick(nil);\n    Key := 0;\n  end;\nend;\n",
    "  if Key = VK_F1 then\n  begin\n    btnEquationsClick(nil);\n    Key := 0;\n  end\n"
    "  else if Key = VK_F2 then\n  begin\n    btnReferenceClick(nil);\n    Key := 0;\n  end;\nend;\n",
    "u1 F2",
)
u1 = rep(
    u1,
    "procedure TForm1.btnEquationsClick(Sender: TObject);\nbegin\n  FormEquations.Show;\n"
    "  FormEquations.BringToFront;\nend;\n",
    "procedure TForm1.btnEquationsClick(Sender: TObject);\nbegin\n  FormEquations.Show;\n"
    "  FormEquations.BringToFront;\nend;\n\n"
    "{ Figures of the problem sheet and the lectures (FigureViewer.pas), opened\n"
    "  at the first figure of the active tab: R2 measured knee angle, R3 leg\n"
    "  model and motion equation, R6 LSE example. Also opened by F2; the\n"
    "  equation sheet opens R4, the LSE identification loop. }\n"
    "procedure TForm1.btnReferenceClick(Sender: TObject);\nbegin\n"
    "  ShowReferenceFigures(Self, FigureForActiveTab);\nend;\n\n"
    "function TForm1.FigureForActiveTab: Integer;\nbegin\n"
    "  if PageControl1.ActivePage = tsAnalysis then\n    Result := FIG_TORQUE\n"
    "  else if PageControl1.ActivePage = tsLse then\n    Result := FIG_LSE\n"
    "  else\n    Result := FIG_IDENT;\nend;\n",
    "u1 click",
)
save("Unit1.pas", u1)

# ---------------------------------------------------------------- Unit1.dfm
d1, _ = load("Unit1.dfm")
d1 = rep(
    d1,
    "      Width = 700\n      Height = 30\n"
    "      Caption = 'Knee Joint Model Parameter Identification (Least Squared Error)'\n"
    "      Font.Charset = DEFAULT_CHARSET\n      Font.Color = clWhite\n      Font.Height = -22\n",
    "      Width = 620\n      Height = 27\n"
    "      Caption = 'Knee Joint Model Parameter Identification (Least Squared Error)'\n"
    "      Font.Charset = DEFAULT_CHARSET\n      Font.Color = clWhite\n      Font.Height = -20\n",
    "d1 title",
)
BTN1 = (
    "    object btnReference: TPanel\n"
    "      Tag = 17\n"
    "      Left = 654\n"
    "      Top = 14\n"
    "      Width = 160\n"
    "      Height = 36\n"
    "      Cursor = crHandPoint\n"
    "      Hint = 'Figures of the problem sheet and the lectures behind the active tab (F2)'\n"
    "      Anchors = [akTop, akRight]\n"
    "      BevelOuter = bvNone\n"
    "      Caption = 'Reference figures (F2)'\n"
    "      Color = %d\n"
    "      Font.Charset = DEFAULT_CHARSET\n"
    "      Font.Color = clWhite\n"
    "      Font.Height = -12\n"
    "      Font.Name = 'Segoe UI'\n"
    "      Font.Style = [fsBold]\n"
    "      ParentBackground = False\n"
    "      ParentFont = False\n"
    "      ParentShowHint = False\n"
    "      ShowHint = True\n"
    "      TabOrder = 5\n"
    "      OnClick = btnReferenceClick\n"
    "    end\n"
) % PURPLE
d1 = rep(d1, "    object btnEquations: TPanel\n", BTN1 + "    object btnEquations: TPanel\n", "d1 button")
save("Unit1.dfm", d1)

# ---------------------------------------------------------------- Unit2.pas
u2, _ = load("Unit2.pas")
u2 = rep(
    u2,
    "  by itself, so the wheel is handled in MouseWheelHandler.\n}\n",
    "  by itself, so the wheel is handled in MouseWheelHandler.\n\n"
    "  The purple button Reference figures (or F2) opens the figures of the\n"
    "  problem sheet and the lectures (FigureViewer.pas) at the LSE\n"
    "  identification loop, so every equation can be traced to its source.\n}\n",
    "u2 header",
)
u2 = rep(u2, "    btnClose: TButton;\n", "    btnClose: TButton;\n    btnReference: TPanel;\n", "u2 field")
u2 = rep(
    u2,
    "    procedure imgSheetDblClick(Sender: TObject);\n",
    "    procedure imgSheetDblClick(Sender: TObject);\n"
    "    procedure btnReferenceClick(Sender: TObject);\n"
    "    procedure btnReferenceMouseEnter(Sender: TObject);\n"
    "    procedure btnReferenceMouseLeave(Sender: TObject);\n",
    "u2 decl",
)
u2 = rep(
    u2,
    "{$R *.dfm}\n\nconst\n  C_ZOOM_MIN = 0.5;\n",
    "{$R *.dfm}\n\nuses\n  Unit1, FigureViewer;\n\nconst\n  C_ZOOM_MIN = 0.5;\n",
    "u2 uses",
)
u2 = rep(
    u2,
    "  C_ZOOM_STEP = 1.1;\n",
    "  C_ZOOM_STEP = 1.1;\n"
    "  { Reference figures button: RGB(94, 53, 177), hover RGB(69, 39, 160) }\n"
    "  C_REF_FACE = TColor($00B1355E);\n"
    "  C_REF_HOVER = TColor($00A02745);\n",
    "u2 const",
)
u2 = rep(
    u2,
    "  if Key = VK_ESCAPE then\n  begin\n    Close;\n    Key := 0;\n  end;\nend;\n",
    "  if Key = VK_ESCAPE then\n  begin\n    Close;\n    Key := 0;\n  end\n"
    "  else if Key = VK_F2 then\n  begin\n    btnReferenceClick(nil);\n    Key := 0;\n  end;\nend;\n\n"
    "{ The equations of the sheet start from the LSE identification loop (R4). }\n"
    "procedure TFormEquations.btnReferenceClick(Sender: TObject);\nbegin\n"
    "  ShowReferenceFigures(Form1, FIG_EQUATIONS);\nend;\n\n"
    "procedure TFormEquations.btnReferenceMouseEnter(Sender: TObject);\nbegin\n"
    "  btnReference.Color := C_REF_HOVER;\nend;\n\n"
    "procedure TFormEquations.btnReferenceMouseLeave(Sender: TObject);\nbegin\n"
    "  btnReference.Color := C_REF_FACE;\nend;\n",
    "u2 key",
)
save("Unit2.pas", u2)

# ---------------------------------------------------------------- Unit2.dfm
d2, _ = load("Unit2.dfm")
d2 = rep(
    d2,
    "      Width = 640\n      Height = 15\n"
    "      Caption = 'Wheel or two-finger swipe: scroll   |   left drag: move the sheet   |   "
    "Ctrl + wheel or pinch: zoom   |   double click: 100 %'\n",
    "      Width = 520\n      Height = 15\n"
    "      Caption = 'Wheel or swipe: scroll   |   drag: move   |   "
    "Ctrl + wheel or pinch: zoom   |   double click: 100 %'\n",
    "d2 help",
)
BTN2 = (
    "    object btnReference: TPanel\n"
    "      Left = 600\n"
    "      Top = 7\n"
    "      Width = 150\n"
    "      Height = 30\n"
    "      Cursor = crHandPoint\n"
    "      Hint = 'Figures of the problem sheet and the lectures (F2)'\n"
    "      Anchors = [akTop, akRight]\n"
    "      BevelOuter = bvNone\n"
    "      Caption = 'Reference figures (F2)'\n"
    "      Color = %d\n"
    "      Font.Charset = DEFAULT_CHARSET\n"
    "      Font.Color = clWhite\n"
    "      Font.Height = -12\n"
    "      Font.Name = 'Segoe UI'\n"
    "      Font.Style = [fsBold]\n"
    "      ParentBackground = False\n"
    "      ParentFont = False\n"
    "      ParentShowHint = False\n"
    "      ShowHint = True\n"
    "      TabOrder = 1\n"
    "      OnClick = btnReferenceClick\n"
    "      OnMouseEnter = btnReferenceMouseEnter\n"
    "      OnMouseLeave = btnReferenceMouseLeave\n"
    "    end\n"
) % PURPLE
d2 = rep(d2, "    object btnClose: TButton\n", BTN2 + "    object btnClose: TButton\n", "d2 button")
save("Unit2.dfm", d2)

# ---------------------------------------------------------------- project files
dpr, _ = load("Project1.dpr")
dpr = rep(
    dpr,
    "  Unit2 in 'Unit2.pas' {FormEquations};\n",
    "  Unit2 in 'Unit2.pas' {FormEquations},\n  FigureViewer in 'FigureViewer.pas' {FigureViewerForm};\n",
    "dpr uses",
)
save("Project1.dpr", dpr)

dp, bom = load("Project1.dproj", "utf-8")
dp = rep(
    dp,
    '        <DCCReference Include="Unit2.pas">\n'
    "            <Form>FormEquations</Form>\n"
    "            <FormType>dfm</FormType>\n"
    "        </DCCReference>\n",
    '        <DCCReference Include="Unit2.pas">\n'
    "            <Form>FormEquations</Form>\n"
    "            <FormType>dfm</FormType>\n"
    "        </DCCReference>\n"
    '        <DCCReference Include="FigureViewer.pas">\n'
    "            <Form>FigureViewerForm</Form>\n"
    "            <FormType>dfm</FormType>\n"
    "        </DCCReference>\n",
    "dproj",
)
save("Project1.dproj", dp, bom, "utf-8")
print("patched:", sorted(os.listdir(DST)))

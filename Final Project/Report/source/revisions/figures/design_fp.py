"""Writes FigureViewer.dfm of the Final Project: one tab per reference figure,
PNG stored in the form (TPngImage), title, link to the program and source line
as labels. Adapted from Assignment 1 design11.py (ISS-110).
Usage: python3 design_fp.py fig FigureViewer.dfm"""

import os
import sys
from PIL import Image

FIG_DIR = sys.argv[1] if len(sys.argv) > 1 else "fig"
OUT = sys.argv[2] if len(sys.argv) > 2 else "FigureViewer.dfm"

S_HO = (
    'Project assignment "Shoulder Joint Movement Model Simulation", Biocybernetics (EB234701), '
    "Department of Biomedical Engineering, ITS, first semester 2026/2027"
)
S_C1 = (
    'Course lecture slides "Control Engineering in Biomedical Application 1: Controller", '
    "Biocybernetics (EB234701), Department of Biomedical Engineering, ITS"
)
MASKED = " The lecturer's initials in the window title are masked, as in the rest of the repository."

# file, tab caption, title, use in the program, source
FIGS = [
    (
        "R01_Problems",
        "R1 Problems",
        "The four problems of the Final Project",
        "In this program: Problem 1 is tab 1 (m, l, Ig, Io from BW 74 kg and BH 171 cm), Problem 2 the "
        "passive test and the iteration of C and k on tab 1 and Start passive, Problem 3 tab 2 (PID), "
        "Problem 4 tab 3 (other speeds, RMSE < 0.75 deg, settling time, p = p - eta dV/dp).",
        S_HO + ", page 1 (problem text cropped below the header).",
    ),
    (
        "R02_Pendulum",
        "R2 Pendulum",
        "Single pendulum (uniform rod) model of the arm about the shoulder joint",
        "In this program: tab 1 and Equations 1.3 to 1.8. The arm is one uniform rod of length l "
        "with its weight m g at l/2, so Io = m l^2/3 and the gravity torque is m g (l/2) sin(theta) "
        "(ShoulderModel.pas, one rod per plane).",
        S_HO + ", page 2 (figure of the document).",
    ),
    (
        "R03_Segment_Weights",
        "R3 Weights",
        "Segment weights as percentage of body weight",
        "In this program: tab 1 and Equation 1.1. The Dempster column (upper arm 2.8, lower arm 1.6, "
        "hand 0.6 %) gives m = 5.0 % of BW = 3.70 kg; the other columns are selectable in the "
        "Segment weight table group.",
        S_HO + ", page 3 (table of the document).",
    ),
    (
        "R04_Segment_Lengths",
        "R4 Lengths",
        "Segment lengths as percentage of body height",
        "In this program: tab 1 and Equation 1.2. Upper arm 17.20, lower arm 15.70 and hand 5.75 % "
        "of BH give l = 38.65 % of 171 cm = 0.661 m for the straight arm.",
        S_HO + ", page 3 (table of the document).",
    ),
    (
        "R05_Lagrangian",
        "R5 Lagrangian",
        "Lagrangian method: Lagrange function and Lagrange equation",
        "In this program: the equation sheet (F1) and Equations 1.5 to 1.8. With one rod per plane "
        "the matrix form reduces to one equation, Io theta'' = tau - m g (l/2) sin(theta) - C theta' "
        "- k (theta - theta0).",
        S_C1 + ", slide 19 (whole slide).",
    ),
    (
        "R06_Runge_Kutta",
        "R6 Runge-Kutta",
        "Fourth-order Runge-Kutta method for a second-order equation",
        "In this program: Equation 1.12 and RKNStep in ShoulderModel.pas. Every run (passive, "
        "PID, adaptation, real time) steps theta and theta' with these k1 to k4, dt = 1 ms, tau held "
        "over the step.",
        S_C1 + ", slide 20 (equation column cropped from the slide).",
    ),
    (
        "R07_PID_Loop",
        "R7 PID loop",
        "Classical three-term controller: PID in a closed loop",
        "In this program: tab 2 and the active real-time run. The reference r(t) is the target "
        "angle, the plant is the arm of Equation 1.8, the sensor feeds back theta and the PID output "
        "u(t) is the active joint torque tau.",
        S_C1 + ", slide 23 (whole slide).",
    ),
    (
        "R08_Tracking_Control",
        "R8 Tracking",
        "Tracking control with the discrete PID code of the lecture",
        "In this program: tab 2 and Equation 1.14. TTrackStepper.Step computes e = r - theta, "
        "de = (e - eold)/dt, ie = ie + e dt and u = Kp e + Kd de + Ki ie as in this code, for a "
        "sinusoidal reference.",
        S_C1 + ", slide 45 (whole slide).",
    ),
    (
        "R09_Adaptive_PID",
        "R9 Adaptive PID",
        "Design of an adaptive PID controller by gradient descent",
        "In this program: tab 3 and Equations 1.16 and 1.17. Each gain p = Kp, Ki, Kd moves by "
        "-eta dV/dp with V = (1/2N) sum e^2, per cycle or per sample, the adaptation of Problem 4.",
        S_C1 + ", slide 47 (whole slide).",
    ),
    (
        "R10_Lecturer_Program",
        "R10 Lecturer program",
        "Lecturer program: Sag-Front run with joint torque, angles, error, RMSE and transversal phase angle",
        "In this program: the 3D view of the root column, tab 2 (torque, flexion/extension and "
        "abduction/adduction against target, error with RMSE) and tab 4 (transversal phase angle)."
        + MASKED,
        S_HO + ", page 2 (screenshot of the document).",
    ),
]


def pas_str(s, indent):
    """Delphi DFM string: chunks of at most 64 characters joined by ' +',
    characters above 127 written as #nnn."""
    parts = []
    cur = ""
    for ch in s:
        cur += ch
        if len(cur) >= 64:
            parts.append(cur)
            cur = ""
    if cur:
        parts.append(cur)

    def enc(p):
        out, quoted = "", False
        for ch in p:
            if ord(ch) > 127:
                if quoted:
                    out += "'"
                    quoted = False
                out += "#" + str(ord(ch))
            else:
                if not quoted:
                    out += "'"
                    quoted = True
                out += "''" if ch == "'" else ch
        if quoted:
            out += "'"
        return out

    if len(parts) == 1:
        return enc(parts[0])
    pad = " " * indent
    return "\n" + " +\n".join(pad + enc(p) for p in parts)


def picture_data(path, indent):
    data = b"\x09TPngImage" + open(path, "rb").read()
    hx = data.hex().upper()
    pad = " " * indent
    lines = [pad + hx[i : i + 64] for i in range(0, len(hx), 64)]
    return "{\n" + "\n".join(lines) + "}"


W, H = 1260, 900
L = []
a = L.append
a("object FigureViewerForm: TFigureViewerForm")
a("  Left = 0")
a("  Top = 0")
a("  BorderIcons = [biSystemMenu, biMinimize, biMaximize]")
a(
    "  Caption = "
    + pas_str("Jeremia Christ Immanuel Manalu - 5023231017 - Reference Figures", 4)
)
a("  ClientHeight = %d" % H)
a("  ClientWidth = %d" % W)
a("  Color = clWhite")
a("  Constraints.MinHeight = 400")
a("  Constraints.MinWidth = 720")
a("  Font.Charset = DEFAULT_CHARSET")
a("  Font.Color = clWindowText")
a("  Font.Height = -12")
a("  Font.Name = 'Segoe UI'")
a("  Font.Style = []")
a("  KeyPreview = True")
a("  Position = poDesigned")
a("  ShowHint = True")
a("  OnClose = FormClose")
a("  OnCreate = FormCreate")
a("  OnKeyDown = FormKeyDown")
a("  TextHeight = 15")
# top bar
a("  object pnlBar: TPanel")
a("    Left = 0")
a("    Top = 0")
a("    Width = %d" % W)
a("    Height = 40")
a("    Align = alTop")
a("    BevelOuter = bvNone")
a("    Color = 16115436")
a("    ParentBackground = False")
a("    TabOrder = 0")
a("    object lblNote: TLabel")
a("      AlignWithMargins = True")
a("      Left = 10")
a("      Top = 3")
a("      Width = 658")
a("      Height = 34")
a("      Margins.Left = 10")
a("      Align = alClient")
a("      AutoSize = False")
a(
    "      Caption = "
    + pas_str(
        "Figure R1 of 10. Source material given with the Final Project, "
        "reproduced unchanged; each page names its source.",
        8,
    )
)
a("      EllipsisPosition = epEndEllipsis")
a("      Font.Charset = DEFAULT_CHARSET")
a("      Font.Color = 3355443")
a("      Font.Height = -12")
a("      Font.Name = 'Segoe UI'")
a("      Font.Style = []")
a("      ParentFont = False")
a("      Layout = tlCenter")
a("    end")

# right-aligned controls: rightmost first
right = [
    ("btnClose", "Close", "Close this window (Esc)", 80, "btnCloseClick", True),
    (
        "btnSavePNG",
        "Save PNG...",
        "Save the visible figure as a PNG image",
        100,
        "btnSavePNGClick",
        False,
    ),
    (
        "btnCopy",
        "Copy image",
        "Copy the visible figure to the clipboard",
        100,
        "btnCopyClick",
        False,
    ),
    (
        "cbFit",
        "Fit to window",
        "Scale the figures down to the window (unticked: 1:1 pixels)",
        110,
        "cbFitClick",
        None,
    ),
    ("btnNext", "Next  >", "Next figure (Right arrow)", 80, "btnNextClick", False),
    (
        "btnPrev",
        "<  Previous",
        "Previous figure (Left arrow)",
        90,
        "btnPrevClick",
        False,
    ),
]
x = W
tab = 6
for name, cap, hint, width, ev, danger in right:
    x -= width + 6
    if danger is None:
        a("    object %s: TCheckBox" % name)
        a("      AlignWithMargins = True")
        a("      Left = %d" % (x + 2))
        a("      Top = 6")
        a("      Width = %d" % width)
        a("      Height = 28")
        a("      Hint = " + pas_str(hint, 8))
        a("      Margins.Left = 4")
        a("      Margins.Top = 6")
        a("      Margins.Right = 2")
        a("      Margins.Bottom = 6")
        a("      Align = alRight")
        a("      Caption = " + pas_str(cap, 8))
        a("      TabOrder = %d" % tab)
        a("      OnClick = %s" % ev)
        a("    end")
    else:
        a("    object %s: TPanel" % name)
        a("      AlignWithMargins = True")
        a("      Left = %d" % (x + 2))
        a("      Top = 6")
        a("      Width = %d" % width)
        a("      Height = 28")
        a("      Cursor = crHandPoint")
        a("      Hint = " + pas_str(hint, 8))
        if danger:
            a("      Tag = 1")
        a("      Margins.Left = 4")
        a("      Margins.Top = 6")
        a("      Margins.Right = 2")
        a("      Margins.Bottom = 6")
        a("      Align = alRight")
        a("      BevelOuter = bvNone")
        a("      Caption = " + pas_str(cap, 8))
        a("      Color = %d" % (2631878 if danger else 15263976))
        a("      Font.Charset = DEFAULT_CHARSET")
        a("      Font.Color = %s" % ("clWhite" if danger else "3355443"))
        a("      Font.Height = -12")
        a("      Font.Name = 'Segoe UI'")
        a("      Font.Style = %s" % ("[fsBold]" if danger else "[]"))
        a("      ParentBackground = False")
        a("      ParentFont = False")
        a("      TabOrder = %d" % tab)
        a("      OnClick = %s" % ev)
        a("      OnMouseEnter = FlatButtonEnter")
        a("      OnMouseLeave = FlatButtonLeave")
        a("    end")
    tab -= 1
a("  end")

# page control with one tab per figure
PH = H - 40
a("  object pgFigures: TPageControl")
a("    Left = 0")
a("    Top = 40")
a("    Width = %d" % W)
a("    Height = %d" % PH)
a("    ActivePage = tsFig01")
a("    Align = alClient")
a("    MultiLine = True")
a("    TabOrder = 1")
a("    OnChange = pgFiguresChange")
TW, TH = W - 8, PH - 58  # client of a tab sheet with two tab rows
for k, (fname, tcap, title, use, src) in enumerate(FIGS, start=1):
    nn = "%02d" % k
    im = Image.open(os.path.join(FIG_DIR, fname + ".png"))
    a("    object tsFig%s: TTabSheet" % nn)
    a("      Caption = " + pas_str(tcap, 8))
    a("      object lblTitle%s: TLabel" % nn)
    a("        AlignWithMargins = True")
    a("        Left = 8")
    a("        Top = 6")
    a("        Width = %d" % (TW - 16))
    a("        Height = 20")
    a("        Margins.Left = 8")
    a("        Margins.Top = 6")
    a("        Margins.Right = 8")
    a("        Margins.Bottom = 4")
    a("        Align = alTop")
    a("        Caption = " + pas_str("Figure R%d. %s" % (k, title), 10))
    a("        Font.Charset = DEFAULT_CHARSET")
    a("        Font.Color = clWindowText")
    a("        Font.Height = -15")
    a("        Font.Name = 'Segoe UI'")
    a("        Font.Style = [fsBold]")
    a("        ParentFont = False")
    a("        WordWrap = True")
    a("      end")
    a("      object lblUse%s: TLabel" % nn)
    a("        AlignWithMargins = True")
    a("        Left = 8")
    a("        Top = %d" % (TH - 62))
    a("        Width = %d" % (TW - 16))
    a("        Height = 30")
    a("        Margins.Left = 8")
    a("        Margins.Top = 4")
    a("        Margins.Right = 8")
    a("        Margins.Bottom = 2")
    a("        Align = alBottom")
    a("        Caption = " + pas_str(use, 10))
    a("        Font.Charset = DEFAULT_CHARSET")
    a("        Font.Color = clWindowText")
    a("        Font.Height = -12")
    a("        Font.Name = 'Segoe UI'")
    a("        Font.Style = []")
    a("        ParentFont = False")
    a("        WordWrap = True")
    a("      end")
    a("      object lblSource%s: TLabel" % nn)
    a("        AlignWithMargins = True")
    a("        Left = 8")
    a("        Top = %d" % (TH - 28))
    a("        Width = %d" % (TW - 16))
    a("        Height = 20")
    a("        Margins.Left = 8")
    a("        Margins.Top = 2")
    a("        Margins.Right = 8")
    a("        Margins.Bottom = 6")
    a("        Align = alBottom")
    a("        Caption = " + pas_str("Source: " + src, 10))
    a("        Font.Charset = DEFAULT_CHARSET")
    a("        Font.Color = 5592405")
    a("        Font.Height = -12")
    a("        Font.Name = 'Segoe UI'")
    a("        Font.Style = [fsItalic]")
    a("        ParentFont = False")
    a("        WordWrap = True")
    a("      end")
    a("      object sbFig%s: TScrollBox" % nn)
    a("        Left = 0")
    a("        Top = 30")
    a("        Width = %d" % TW)
    a("        Height = %d" % (TH - 96))
    a("        HorzScrollBar.Tracking = True")
    a("        VertScrollBar.Tracking = True")
    a("        Align = alClient")
    a("        BorderStyle = bsNone")
    a("        Color = clWhite")
    a("        ParentColor = False")
    a("        TabOrder = 0")
    a("        object imgFig%s: TImage" % nn)
    a("          Left = 8")
    a("          Top = 8")
    a("          Width = %d" % im.width)
    a("          Height = %d" % im.height)
    a("          AutoSize = True")
    a(
        "          Picture.Data = "
        + picture_data(os.path.join(FIG_DIR, fname + ".png"), 12)
    )
    a("        end")
    a("      end")
    a("    end")
a("  end")
a("end")
open(OUT, "w", encoding="ascii", newline="\r\n").write("\n".join(L) + "\n")
print(OUT, os.path.getsize(OUT), "bytes,", len(FIGS), "figures")

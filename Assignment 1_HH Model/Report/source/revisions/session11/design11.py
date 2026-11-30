"""Writes FigureViewer.dfm: one tab per reference figure, PNG stored in the
form (TPngImage), title, link to the program and source line as labels.
Run in the folder that holds fig/ (the cropped figures)."""

import os
import sys
from PIL import Image

FIG_DIR = sys.argv[1] if len(sys.argv) > 1 else "fig"
OUT = sys.argv[2] if len(sys.argv) > 2 else "FigureViewer.dfm"

S_HHM = (
    'Course lecture slides "Hodgkin-Huxley Neuron Model", Biocybernetics (EB234701), '
    "Department of Biomedical Engineering, ITS"
)
S_HHS = (
    'Course lecture slides "Hodgkin-Huxley Neuron Model Simulation", Biocybernetics '
    "(EB234701), Department of Biomedical Engineering, ITS"
)
S_HH52 = (
    'A. L. Hodgkin and A. F. Huxley, "A quantitative description of membrane current '
    'and its application to conduction and excitation in nerve," J. Physiol., vol. 117, '
    "no. 4, pp. 500-544, 1952"
)
MASKED = " The lecturer's name in the window title is masked, as in the rest of the repository."

# file, tab caption, title, use in the program, source
FIGS = [
    (
        "ref01_overview",
        "R1 Overview",
        "HH-Sim 1: the four simulated properties, the integration methods and the 10 µs step",
        "In this program: tabs 1 to 5 follow this outline. RK4 with a 10 µs step integrates the "
        "APG, refractory and C-F tabs; tab 5 solves the cable PDE with central (x) and forward (t) "
        "differences. Anode break excitation is not one of the assignment problems (ISS-031).",
        S_HHS + ", slide 2 (whole slide).",
    ),
    (
        "ref02_circuit",
        "R2 Circuit",
        "Equivalent electrical circuit of the axon membrane",
        "In this program: tab 1 and sheet 1. Kirchhoff's current law at this circuit gives "
        "Cm dv/dt = Jin - (JNa + JK + JL), the equation integrated by HHModel.pas; the voltmeter "
        "reading is the Vm plotted in the charts.",
        S_HHM + ", slide 3 (circuit cropped from the slide).",
    ),
    (
        "ref03_hh1952_fig1",
        "R3 HH 1952 Fig. 1",
        "Electrical circuit representing the membrane, Hodgkin and Huxley (1952), Fig. 1",
        "In this program: the original form of the circuit in R2. RNa = 1/gNa and RK = 1/gK vary "
        "with time and membrane potential, the leak and the capacitance are constant, which is how "
        "HHModel.pas computes the three ionic currents.",
        S_HH52 + ", p. 501, Fig. 1 (scanned page, figure and caption cropped).",
    ),
    (
        "ref04_apg_model",
        "R4 APG model",
        "Action potential generation: circuit, membrane equation, rate constants and gating equations",
        "In this program: tab 1 implements these equations (sheets 1 to 3). The gating equations "
        "for m, h and n that the lecturer circled are integrated together with dv/dt by RK4; "
        "vm = -(v + 70) mV is the output alignment of Problem 1.",
        S_HHS + ", slide 5 (whole slide, highlights by the lecturer).",
    ),
    (
        "ref05_apg_result",
        "R5 APG result",
        "Lecturer's simulator: APG result (Cm = 0.001 mF/cm², integration step 10 µs)",
        "In this program: reference for tabs 1 and 2. The Jin step, the current densities, Vm and "
        "the m, h and n loops against Vm are the same quantities that tabs 1 and 2 plot."
        + MASKED,
        S_HHS + ", slide 6 (whole slide).",
    ),
    (
        "ref06_hh1952_fig20",
        "R6 Refractory",
        "Theoretical basis of the refractory period, Hodgkin and Huxley (1952), Fig. 20",
        "In this program: tab 3 repeats this numerical experiment. A conditioning action potential "
        "is followed by a test pulse at increasing intervals, which shows the absolute and the "
        "relative refractory period (sheet 6).",
        S_HH52 + ", p. 534, Fig. 20 (scanned page, figure and caption cropped).",
    ),
    (
        "ref07_cf_condition",
        "R7 C-F condition",
        "Current to frequency converter: purpose and simulation condition",
        "In this program: tab 4 uses this condition (Cm = 1 µF/cm², step 10 µs). It sweeps "
        "Jin from 0 to -100 µA/cm² and draws example trains at -7, -20 and -40 µA/cm²; a "
        "more negative Jin gives a shorter inter-pulse interval.",
        S_HHS + ", slide 7 (whole slide).",
    ),
    (
        "ref08_cf_result",
        "R8 C-F result",
        "Lecturer's simulator: C-F converter result for Jin = -7 to -40 µA/cm²",
        "In this program: reference for tab 4. The spike trains and the gating loops widen and "
        "speed up as |Jin| grows." + MASKED,
        S_HHS + ", slide 8 (whole slide).",
    ),
    (
        "ref09_passive_line",
        "R9 Passive line",
        "Signal propagation (1): passive RC transmission line of a dendrite",
        "In this program: tab 5 passive cable (lecturer preset) and sheet 4. Each segment Δx has "
        "the outside and inside resistances ro and ri and the membrane gm parallel to Cm.",
        S_HHM + ", slide 5 (line cropped from the slide).",
    ),
    (
        "ref10_hh_line",
        "R10 HH line",
        "Signal propagation (2): cable with an HH membrane in every segment",
        "In this program: tab 5 active cable (squid-axon preset). Every node carries the full HH "
        "membrane of tab 1, so the action potential regenerates while it travels.",
        S_HHM + ", slide 7 (line cropped from the slide).",
    ),
    (
        "ref11_app",
        "R11 APP",
        "Action potential propagation: neuron, RC transmission line and the cable equation",
        "In this program: Problem 3 and tab 5. The equation at the bottom of the slide is the cable "
        "equation derived in sheet 4 and solved in tab 5.",
        S_HHS + ", slide 9 (whole slide).",
    ),
    (
        "ref12_heatflow",
        "R12 Heat flow",
        "Integrating a partial differential equation: heat-flow analogy and difference formulas",
        "In this program: Problem 2. The central difference of the second derivative in x and the "
        "forward difference in t are the two formulas of sheet 5 and of the FTCS scheme in tab 5.",
        S_HHM + ", slide 9 (whole slide).",
    ),
    (
        "ref13_pde",
        "R13 PDE solution",
        "Partial differential equation solution with central and forward differences",
        "In this program: Problem 2 result. The explicit update vm(x, t + k) is derived in sheet 5 "
        "and implemented in HHModel.pas for the FTCS scheme of tab 5.",
        S_HHS + ", slide 10 (whole slide).",
    ),
    (
        "ref14_app_result",
        "R14 APP result",
        "Lecturer's simulator: APP result (Cm = 1.6e-9 mF/mm, dt = 10 µs, dx = 0.4 mm)",
        "In this program: reference for the tab 5 lecturer preset (2 mm cable, h = 0.4 mm, "
        "k = 10 µs), with Vm at the recording sites and the 3D view." + MASKED,
        S_HHS + ", slide 11 (whole slide).",
    ),
    (
        "ref15_hh1952_fig17",
        "R15 HH 1952 Fig. 17",
        "Membrane conductance during the propagated action potential, Hodgkin and Huxley (1952), "
        "Fig. 17",
        "In this program: background for the tab 5 active cable. The rising phase of the propagated "
        "spike is carried by gNa and the falling phase by gK, as in the conductances of tab 1.",
        S_HH52 + ", p. 530, Fig. 17 (scanned page, figure and caption cropped).",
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
        "Figure R1 of 15. Source material given with the assignment, "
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

object Form1: TForm1
  Left = 0
  Top = 0
  Caption =
    'Jeremia Christ Immanuel Manalu - 5023231017 - Shoulder Joint' +
    ' Movement Model Simulation (single pendulum, PID, adaptation' +
    ')'
  ClientHeight = 800
  ClientWidth = 1440
  Color = 16117996
  Constraints.MinHeight = 700
  Constraints.MinWidth = 1320
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  KeyPreview = True
  Position = poScreenCenter
  ShowHint = True
  WindowState = wsMaximized
  OnCreate = FormCreate
  OnDestroy = FormDestroy
  OnKeyDown = FormKeyDown
  TextHeight = 15
  object pnlHeader: TPanel
    Left = 0
    Top = 0
    Width = 1440
    Height = 64
    Align = alTop
    BevelOuter = bvNone
    Caption = 'Header'
    Color = 10569485
    ParentBackground = False
    ShowCaption = False
    TabOrder = 0
    Tag = 11
    object lblTitle: TLabel
      Left = 18
      Top = 6
      Width = 640
      Height = 32
      Caption = 'Shoulder Joint Movement Model Simulation'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -24
      Font.Name = 'Segoe UI Semibold'
      Font.Style = []
      ParentFont = False
      Transparent = True
    end
    object lblSubtitle: TLabel
      Left = 18
      Top = 40
      Width = 640
      Height = 15
      Caption =
        'Jeremia Christ Immanuel Manalu (5023231017)  |  Biocyberneti' +
        'cs (EB234701), Class Q'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentFont = False
      Transparent = True
    end
    object btnEquations: TPanel
      Left = 724
      Top = 14
      Width = 120
      Height = 36
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Equations (F1)'
      Color = 11150478
      Cursor = crHandPoint
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      Hint = 'Show the derivation and the equations used by the program'
      TabOrder = 0
      Tag = 5
      OnClick = btnEquationsClick
    end
    object btnRefFigures: TPanel
      Left = 852
      Top = 14
      Width = 130
      Height = 36
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Ref. figures (F2)'
      Color = 11150478
      Cursor = crHandPoint
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      Hint =
        'Reference figures of the handout and the lecture slides for ' +
        'the active tab (F2)'
      TabOrder = 1
      Tag = 5
      OnClick = btnRefFiguresClick
    end
    object btnExportCSV: TPanel
      Left = 990
      Top = 14
      Width = 110
      Height = 36
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Export CSV'
      Color = 11225401
      Cursor = crHandPoint
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      Hint = 'Save the data of the charts on the active tab'
      TabOrder = 2
      Tag = 8
      OnClick = btnExportCSVClick
    end
    object btnExportPNG: TPanel
      Left = 1108
      Top = 14
      Width = 110
      Height = 36
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Export PNG'
      Color = 9405184
      Cursor = crHandPoint
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      Hint = 'Save the charts of the active tab as an image'
      TabOrder = 3
      Tag = 9
      OnClick = btnExportPNGClick
    end
    object btnClear: TPanel
      Left = 1226
      Top = 14
      Width = 100
      Height = 36
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'CLEAR'
      Color = 3308846
      Cursor = crHandPoint
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      Hint = 'Clear every output, chart, table and message'
      TabOrder = 4
      Tag = 7
      OnClick = btnClearClick
    end
    object btnExit: TPanel
      Left = 1334
      Top = 14
      Width = 90
      Height = 36
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'EXIT'
      Color = 3092435
      Cursor = crHandPoint
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      Hint = 'Close the program'
      TabOrder = 5
      Tag = 3
      OnClick = btnExitClick
    end
  end
  object pnlLive: TPanel
    Left = 0
    Top = 64
    Width = 480
    Height = 716
    Align = alLeft
    BevelOuter = bvNone
    Color = 16117996
    Padding.Left = 8
    Padding.Top = 8
    Padding.Right = 0
    Padding.Bottom = 8
    ParentBackground = False
    TabOrder = 1
    object cardLive: TPanel
      AlignWithMargins = True
      Left = 6
      Top = 6
      Width = 288
      Height = 690
      Margins.Left = 0
      Margins.Top = 0
      Margins.Right = 0
      Margins.Bottom = 6
      Align = alClient
      BevelOuter = bvNone
      Caption = '3D arm and real-time simulation'
      Color = 16578805
      Padding.Left = 8
      Padding.Top = 0
      Padding.Right = 8
      Padding.Bottom = 8
      ParentBackground = False
      ShowCaption = False
      TabOrder = 0
      Tag = 10
      object cardLiveStrip: TPanel
        Left = 0
        Top = 0
        Width = 288
        Height = 26
        Align = alTop
        Alignment = taLeftJustify
        BevelOuter = bvNone
        Caption = '  3D arm and real-time simulation'
        Color = 12608789
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -13
        Font.Name = 'Segoe UI Semibold'
        Font.Style = []
        ParentBackground = False
        ParentFont = False
        TabOrder = 0
        Tag = 30
      end
      object pnlGL: TPanel
        Left = 8
        Top = 26
        Width = 456
        Height = 430
        Align = alClient
        BevelOuter = bvNone
        Caption = '3D view of the arm (OpenGL)'
        Color = 4593192
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentBackground = False
        ParentFont = False
        ParentShowHint = False
        ShowHint = True
        Hint = 'Left drag turns the camera, the wheel zooms'
        TabOrder = 1
        Tag = 20
        OnMouseDown = pnlGLMouseDown
        OnMouseMove = pnlGLMouseMove
        OnMouseUp = pnlGLMouseUp
        OnResize = pnlGLResize
      end
      object pnlLiveCtrl: TPanel
        Left = 8
        Top = 450
        Width = 456
        Height = 216
        Align = alBottom
        BevelOuter = bvNone
        Color = 16578805
        ParentBackground = False
        TabOrder = 2
        object btnLiveStart: TPanel
          Left = 12
          Top = 6
          Width = 96
          Height = 32
          BevelOuter = bvNone
          Caption = 'Start active'
          Color = 8096000
          Cursor = crHandPoint
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          Hint =
            'Active run: the chosen plane or planes track the reference w' +
            'ith the PID of tab 2 in real time until Stop'
          TabOrder = 0
          Tag = 2
          OnClick = btnLiveStartClick
        end
        object btnLivePassive: TPanel
          Left = 114
          Top = 6
          Width = 96
          Height = 32
          BevelOuter = bvNone
          Caption = 'Start passive'
          Color = 11225401
          Cursor = crHandPoint
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          Hint =
            'Passive run: the arm is released from the release angles of ' +
            'tab 1 without torque in the chosen plane or planes and retur' +
            'ns to rest in real time until Stop'
          TabOrder = 1
          Tag = 8
          OnClick = btnLivePassiveClick
        end
        object btnLiveStop: TPanel
          Left = 216
          Top = 6
          Width = 58
          Height = 32
          BevelOuter = bvNone
          Caption = 'Stop'
          Color = 31989
          Cursor = crHandPoint
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          Hint = 'End the real-time run'
          TabOrder = 2
          Tag = 6
          OnClick = btnLiveStopClick
        end
        object btnPlay: TPanel
          Left = 280
          Top = 6
          Width = 80
          Height = 32
          BevelOuter = bvNone
          Caption = 'Replay'
          Color = 15042590
          Cursor = crHandPoint
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          Hint =
            'Play the last Sag-Front batch run of the PID tab in the 3D v' +
            'iew'
          TabOrder = 3
          Tag = 1
          OnClick = btnPlayClick
        end
        object btnPause: TPanel
          Left = 366
          Top = 6
          Width = 78
          Height = 32
          BevelOuter = bvNone
          Caption = 'Pause'
          Color = 8023636
          Cursor = crHandPoint
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          Hint = 'Stop the replay'
          TabOrder = 4
          Tag = 4
          OnClick = btnPauseClick
        end
        object rgLivePlane: TRadioGroup
          Left = 12
          Top = 42
          Width = 432
          Height = 40
          Caption = ' Planes of the real-time run '
          Color = 16578805
          Columns = 3
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ItemIndex = 2
          Items.Strings = (
            'Sagittal only'
            'Frontal only'
            'Both planes')
          ParentBackground = False
          ParentColor = False
          ParentFont = False
          TabOrder = 5
        end
        object cbLiveAdapt: TCheckBox
          Left = 12
          Top = 88
          Width = 226
          Height = 19
          Hint =
            'Use the adaptation settings of tab 3 in the real-time run (r' +
            'ead at Start)'
          Caption = 'Adapt Kp, Ki, Kd while running'
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 6
        end
        object cbShowTarget: TCheckBox
          Left = 244
          Top = 88
          Width = 64
          Height = 19
          Hint = 'Show the transparent target arm'
          Caption = 'Target'
          Checked = True
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          State = cbChecked
          TabOrder = 7
          OnClick = ViewOptionClick
        end
        object cbShowPlanes: TCheckBox
          Left = 312
          Top = 88
          Width = 62
          Height = 19
          Hint = 'Show the sagittal and frontal planes'
          Caption = 'Planes'
          Checked = True
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          State = cbChecked
          TabOrder = 8
          OnClick = ViewOptionClick
        end
        object cbShowLabels: TCheckBox
          Left = 378
          Top = 88
          Width = 64
          Height = 19
          Hint = 'Show the names of the axes, planes and joints'
          Caption = 'Labels'
          Checked = True
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          State = cbChecked
          TabOrder = 9
          OnClick = ViewOptionClick
        end
        object cbTransparentBody: TCheckBox
          Left = 12
          Top = 108
          Width = 324
          Height = 19
          Hint =
            'Draw the trunk, head and right arm transparent, so flexion, ' +
            'extension and the passive swing stay visible from every came' +
            'ra angle'
          Caption = 'See-through body (visible behind trunk)'
          Checked = True
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          State = cbChecked
          TabOrder = 10
          OnClick = ViewOptionClick
        end
        object btnLiveApply: TPanel
          Left = 342
          Top = 108
          Width = 102
          Height = 23
          BevelOuter = bvNone
          Caption = 'Apply live'
          Color = 9405184
          Cursor = crHandPoint
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          Hint =
            'Apply edited C, k, e, reference and PID gains to the running' +
            ' real-time simulation (or press Enter)'
          TabOrder = 11
          Tag = 9
          OnClick = btnLiveApplyClick
        end
        object lblLiveTime: TLabel
          Left = 12
          Top = 135
          Width = 432
          Height = 17
          Caption = 'Real-time run: stopped (t = 0.000 s)'
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 10569485
          Font.Height = -13
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentFont = False
          Transparent = True
        end
        object lblLiveInfo: TLabel
          Left = 12
          Top = 153
          Width = 432
          Height = 15
          Caption = 'RMSE so far: sagittal -, frontal -'
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -11
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          Transparent = True
        end
        object lblYaw: TLabel
          Left = 16
          Top = 169
          Width = 116
          Height = 15
          Caption = 'Yaw (about y)'
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          Transparent = True
        end
        object tbYaw: TTrackBar
          Left = 12
          Top = 185
          Width = 120
          Height = 24
          Max = 180
          Min = -180
          Frequency = 10
          Position = 35
          TabOrder = 12
          TickStyle = tsNone
          OnChange = CameraChange
        end
        object lblPitch: TLabel
          Left = 142
          Top = 169
          Width = 116
          Height = 15
          Caption = 'Pitch (about x)'
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          Transparent = True
        end
        object tbPitch: TTrackBar
          Left = 138
          Top = 185
          Width = 120
          Height = 24
          Max = 80
          Min = -80
          Frequency = 10
          Position = 15
          TabOrder = 13
          TickStyle = tsNone
          OnChange = CameraChange
        end
        object lblZoom: TLabel
          Left = 268
          Top = 169
          Width = 116
          Height = 15
          Caption = 'Distance (cm)'
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentFont = False
          Transparent = True
        end
        object tbZoom: TTrackBar
          Left = 264
          Top = 185
          Width = 120
          Height = 24
          Max = 400
          Min = 120
          Frequency = 10
          Position = 235
          TabOrder = 14
          TickStyle = tsNone
          OnChange = CameraChange
        end
        object btnCamReset: TPanel
          Left = 392
          Top = 183
          Width = 52
          Height = 26
          BevelOuter = bvNone
          Caption = 'Reset'
          Color = 8023636
          Cursor = crHandPoint
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          Hint = 'Default view of the 3D arm'
          TabOrder = 15
          Tag = 4
          OnClick = btnCamResetClick
        end
      end
    end
  end
  object splLive: TSplitter
    Left = 480
    Top = 64
    Width = 6
    Height = 716
    Color = 16117996
    MinSize = 360
    ParentColor = False
    ResizeStyle = rsUpdate
  end
  object pnlMain: TPanel
    Left = 486
    Top = 64
    Width = 954
    Height = 716
    Align = alClient
    BevelOuter = bvNone
    Color = 16117996
    Padding.Top = 8
    Padding.Right = 8
    Padding.Bottom = 8
    ParentBackground = False
    TabOrder = 2
    object PageControl1: TPageControl
      Left = 0
      Top = 8
      Width = 946
      Height = 584
      ActivePage = tsPassive
      Align = alClient
      Font.Charset = DEFAULT_CHARSET
      Font.Color = 10569485
      Font.Height = -13
      Font.Name = 'Segoe UI Semibold'
      Font.Style = []
      HotTrack = True
      ParentFont = False
      TabOrder = 0
      OnChange = PageControl1Change
      object tsPassive: TTabSheet
        Caption = 'Model and Passive Test (Problems 1, 2)'
        object pnlPassiveBg: TPanel
          Left = 0
          Top = 0
          Width = 1120
          Height = 740
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          object sbxPasSide: TScrollBox
            Left = 0
            Top = 0
            Width = 318
            Height = 740
            HorzScrollBar.Visible = False
            VertScrollBar.Tracking = True
            Align = alLeft
            BorderStyle = bsNone
            Color = 16117996
            ParentColor = False
            TabOrder = 0
            object sbxPasSideInner: TPanel
              Left = 0
              Top = 0
              Width = 300
              Height = 1294
              Align = alTop
              BevelOuter = bvNone
              Color = 16117996
              Padding.Left = 6
              Padding.Top = 6
              Padding.Right = 6
              Padding.Bottom = 6
              ParentBackground = False
              TabOrder = 0
              object cardSubject: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 322
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Subject and simulation (editable)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 0
                Tag = 12
                object cardSubjectStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Subject and simulation (editable)'
                  Color = 3308846
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 32
                end
                object rgTable: TRadioGroup
                  Left = 8
                  Top = 28
                  Width = 272
                  Height = 66
                  Caption = ' Segment weight table (handout) '
                  Color = 16578805
                  Columns = 2
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ItemIndex = 2
                  Items.Strings = (
                    'Harless'
                    'Braune-Fischer'
                    'Dempster'
                    'Clauser et al.'
                    'Hall')
                  ParentBackground = False
                  ParentColor = False
                  ParentFont = False
                  TabOrder = 1
                  OnClick = rgTableClick
                end
                object lblBW: TLabel
                  Left = 12
                  Top = 104
                  Width = 160
                  Height = 15
                  Caption = 'Body weight BW (kg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtBW: TEdit
                  Left = 176
                  Top = 100
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Body weight of the subject (kg)'
                  TabOrder = 2
                  Text = '74'
                  OnChange = InputChanged
                end
                object lblBH: TLabel
                  Left = 12
                  Top = 132
                  Width = 160
                  Height = 15
                  Caption = 'Body height BH (cm)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtBH: TEdit
                  Left = 176
                  Top = 128
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Body height of the subject (cm)'
                  TabOrder = 3
                  Text = '171'
                  OnChange = InputChanged
                end
                object vleParams: TValueListEditor
                  Left = 8
                  Top = 158
                  Width = 272
                  Height = 116
                  Strings.Strings = (
                    'Time step dt (s)=0.001'
                    'Simulation time (s)=8'
                    'Settling band (deg)=0.75'
                    'Torque limit (N m, 0 is off)=0')
                  TabOrder = 4
                  TitleCaptions.Strings = (
                    'Parameter'
                    'Value')
                  OnStringsChange = InputChanged
                  ColWidths = (
                    175
                    91)
                end
                object btnApplyModel: TPanel
                  Left = 12
                  Top = 282
                  Width = 264
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Apply subject and table'
                  Color = 15042590
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Rebuild m, l, Ig and Io from BW, BH and the table'
                  TabOrder = 5
                  Tag = 1
                  OnClick = btnApplyModelClick
                end
              end
              object cardArm: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 196
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Arm model (Problem 1, computed)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 1
                Tag = 14
                object cardArmStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Arm model (Problem 1, computed)'
                  Color = 7043328
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 34
                end
                object lblMass: TLabel
                  Left = 12
                  Top = 38
                  Width = 160
                  Height = 15
                  Caption = 'Mass m (kg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtMass: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Mass of the whole arm, Equation 1.1'
                  TabOrder = 1
                  Text = ''
                end
                object lblLength: TLabel
                  Left = 12
                  Top = 64
                  Width = 160
                  Height = 15
                  Caption = 'Length l (m)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtLength: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Length of the whole arm, Equation 1.2'
                  TabOrder = 2
                  Text = ''
                end
                object lblIg: TLabel
                  Left = 12
                  Top = 90
                  Width = 160
                  Height = 15
                  Caption = 'Ig (kg m^2)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtIg: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Inertia about the centre of mass, Equation 1.3'
                  TabOrder = 3
                  Text = ''
                end
                object lblIo: TLabel
                  Left = 12
                  Top = 116
                  Width = 160
                  Height = 15
                  Caption = 'Io (kg m^2)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtIo: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Inertia about the shoulder, Equation 1.4'
                  TabOrder = 4
                  Text = ''
                end
                object lblGrav: TLabel
                  Left = 12
                  Top = 142
                  Width = 160
                  Height = 15
                  Caption = 'm g l/2 (N m)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtGrav: TEdit
                  Left = 176
                  Top = 138
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Largest gravity torque (arm horizontal)'
                  TabOrder = 5
                  Text = ''
                end
                object lblCOM: TLabel
                  Left = 12
                  Top = 168
                  Width = 160
                  Height = 15
                  Caption = 'Table COM (m)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtCOM: TEdit
                  Left = 176
                  Top = 164
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Centre of mass from the COM table (uniform rod: l/2)'
                  TabOrder = 6
                  Text = ''
                end
              end
              object cardPasParam: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 196
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Passive test settings (editable)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 2
                Tag = 12
                object cardPasParamStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Passive test settings (editable)'
                  Color = 3308846
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 32
                end
                object lblRelSag: TLabel
                  Left = 12
                  Top = 38
                  Width = 160
                  Height = 15
                  Caption = 'Release sag. (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtRelSag: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Sagittal passive release angle (AAOS ROM: -60 to 180 deg, ' +
                    'non-zero)'
                  TabOrder = 1
                  Text = '30'
                  OnChange = InputChanged
                end
                object lblRelFro: TLabel
                  Left = 12
                  Top = 64
                  Width = 160
                  Height = 15
                  Caption = 'Release front. (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtRelFro: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Frontal passive release angle (AAOS ROM: 0 to 180 deg, abo' +
                    've 0 deg)'
                  TabOrder = 2
                  Text = '30'
                  OnChange = InputChanged
                end
                object lblC0: TLabel
                  Left = 12
                  Top = 90
                  Width = 160
                  Height = 15
                  Caption = 'Start C (N m s/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtC0: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'First guess of the viscous coefficient'
                  TabOrder = 3
                  Text = '0.5'
                  OnChange = InputChanged
                end
                object lblK0: TLabel
                  Left = 12
                  Top = 116
                  Width = 160
                  Height = 15
                  Caption = 'Start k (N m/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtK0: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'First guess of the elastic coefficient'
                  TabOrder = 4
                  Text = '1'
                  OnChange = InputChanged
                end
                object lblTol: TLabel
                  Left = 12
                  Top = 142
                  Width = 160
                  Height = 15
                  Caption = 'Tolerance (-)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtTol: TEdit
                  Left = 176
                  Top = 138
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Relative error of wn and zeta that ends the iteration'
                  TabOrder = 5
                  Text = '0.001'
                  OnChange = InputChanged
                end
                object lblMaxIter: TLabel
                  Left = 12
                  Top = 168
                  Width = 160
                  Height = 15
                  Caption = 'Max. iterations'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtMaxIter: TEdit
                  Left = 176
                  Top = 164
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Upper limit of the iteration count'
                  TabOrder = 6
                  Text = '30'
                  OnChange = InputChanged
                end
              end
              object cardTargets: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 182
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Literature targets (editable)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 3
                Tag = 12
                object cardTargetsStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Literature targets (editable)'
                  Color = 3308846
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 32
                end
                object lblKLitSag: TLabel
                  Left = 12
                  Top = 38
                  Width = 160
                  Height = 15
                  Caption = 'k_lit sagittal (N m/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKLitSag: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Relaxed stiffness target, sagittal (ISS-068)'
                  TabOrder = 1
                  Text = '17.4'
                  OnChange = InputChanged
                end
                object lblZetaSag: TLabel
                  Left = 12
                  Top = 64
                  Width = 160
                  Height = 15
                  Caption = 'zeta sagittal (-)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtZetaSag: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Damping ratio target, sagittal'
                  TabOrder = 2
                  Text = '0.76'
                  OnChange = InputChanged
                end
                object lblKLitFro: TLabel
                  Left = 12
                  Top = 90
                  Width = 160
                  Height = 15
                  Caption = 'k_lit frontal (N m/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKLitFro: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Relaxed stiffness target, frontal (ISS-068)'
                  TabOrder = 3
                  Text = '30'
                  OnChange = InputChanged
                end
                object lblZetaFro: TLabel
                  Left = 12
                  Top = 116
                  Width = 160
                  Height = 15
                  Caption = 'zeta frontal (-)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtZetaFro: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Damping ratio target, frontal'
                  TabOrder = 4
                  Text = '0.76'
                  OnChange = InputChanged
                end
                object btnIdentSag: TPanel
                  Left = 12
                  Top = 142
                  Width = 128
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Identify sagittal'
                  Color = 15042590
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Iterate C and k of the flexor/extensor torque'
                  TabOrder = 5
                  Tag = 1
                  OnClick = btnIdentSagClick
                end
                object btnIdentFro: TPanel
                  Left = 148
                  Top = 142
                  Width = 128
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Identify frontal'
                  Color = 8096000
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Iterate C and k of the abductor/adductor torque'
                  TabOrder = 6
                  Tag = 2
                  OnClick = btnIdentFroClick
                end
              end
              object cardPasUsed: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 356
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Passive torque in use (C, k)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 4
                Tag = 14
                object cardPasUsedStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Passive torque in use (C, k, e)'
                  Color = 7043328
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 34
                end
                object lblCSag: TLabel
                  Left = 12
                  Top = 38
                  Width = 160
                  Height = 15
                  Caption = 'C sagittal (N m s/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtCSag: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Viscous coefficient used by the sagittal model (live editable)'
                  TabOrder = 1
                  Text = '6.0487'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblKSag: TLabel
                  Left = 12
                  Top = 64
                  Width = 160
                  Height = 15
                  Caption = 'k sagittal (N m/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKSag: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Elastic coefficient used by the sagittal model (live editable)'
                  TabOrder = 2
                  Text = '17.4001'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblCFro: TLabel
                  Left = 12
                  Top = 90
                  Width = 160
                  Height = 15
                  Caption = 'C frontal (N m s/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtCFro: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Viscous coefficient used by the frontal model (live editable)'
                  TabOrder = 3
                  Text = '7.2298'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblKFro: TLabel
                  Left = 12
                  Top = 116
                  Width = 160
                  Height = 15
                  Caption = 'k frontal (N m/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKFro: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Elastic coefficient used by the frontal model (live editable)'
                  TabOrder = 4
                  Text = '30.0001'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object cbBodyStop: TCheckBox
                  Left = 12
                  Top = 140
                  Width = 264
                  Height = 19
                  Hint =
                    'Optional rigid stop at -4.5 deg (centered) or 0 deg (1-cos' +
                    '). Leave unchecked so C and k govern frontal clearance (IS' +
                    'S-190)'
                  Caption = 'Rigid body stop (frontal, optional)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 5
                  OnClick = cbBodyStopClick
                end
                object lblRestit: TLabel
                  Left = 12
                  Top = 168
                  Width = 160
                  Height = 15
                  Caption = 'Stop restitution e (-)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtRestit: TEdit
                  Left = 176
                  Top = 164
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint =
                    'Frontal body-stop restitution e in [0, 0.95] (active only ' +
                    'when Rigid body stop is checked)'
                  TabOrder = 6
                  Text = '0'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblWn: TLabel
                  Left = 12
                  Top = 194
                  Width = 160
                  Height = 15
                  Caption = 'Measured wn (rad/s)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtWn: TEdit
                  Left = 176
                  Top = 190
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Natural frequency of the last passive test'
                  TabOrder = 7
                  Text = ''
                end
                object lblZeta: TLabel
                  Left = 12
                  Top = 220
                  Width = 160
                  Height = 15
                  Caption = 'Measured zeta (-)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtZeta: TEdit
                  Left = 176
                  Top = 216
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Damping ratio of the last passive test'
                  TabOrder = 8
                  Text = ''
                end
                object btnPasSag: TPanel
                  Left = 12
                  Top = 248
                  Width = 128
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Passive test sag.'
                  Color = 11225401
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Release the sagittal arm with the C and k above'
                  TabOrder = 9
                  Tag = 8
                  OnClick = btnPasSagClick
                end
                object btnPasFro: TPanel
                  Left = 148
                  Top = 248
                  Width = 128
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Passive test front.'
                  Color = 9405184
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Release the frontal arm with the C and k above'
                  TabOrder = 10
                  Tag = 9
                  OnClick = btnPasFroClick
                end
                object btnPasLowDamp: TPanel
                  Left = 12
                  Top = 284
                  Width = 128
                  Height = 28
                  BevelOuter = bvNone
                  Caption = 'Low damp. demo'
                  Color = 31989
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Set C for zeta = 0.15 and e = 0.50 (shows trunk penetratio' +
                    'n when stop is off, or damped bounce when stop is on)'
                  TabOrder = 11
                  Tag = 6
                  OnClick = btnPasLowDampClick
                end
                object btnPasLitDef: TPanel
                  Left = 148
                  Top = 284
                  Width = 128
                  Height = 28
                  BevelOuter = bvNone
                  Caption = 'Lit. default'
                  Color = 8023636
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Restore literature C and k (zeta = 0.76) for the current a' +
                    'rm (clears -4.5 deg across 30..180 deg without a stop)'
                  TabOrder = 12
                  Tag = 4
                  OnClick = btnPasLitDefClick
                end
                object btnPasCodman: TPanel
                  Left = 12
                  Top = 318
                  Width = 128
                  Height = 28
                  BevelOuter = bvNone
                  Caption = 'Codman (k=2)'
                  Color = 8096000
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Slow relaxed pendulum demo: k = 2.0 N m/rad, zeta = 0.15 (' +
                    'applies live during a run)'
                  TabOrder = 13
                  Tag = 2
                  OnClick = btnPasCodmanClick
                end
                object btnPasCritDamp: TPanel
                  Left = 148
                  Top = 318
                  Width = 128
                  Height = 28
                  BevelOuter = bvNone
                  Caption = 'Crit. damp (z=1)'
                  Color = 5346326
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Set C for critical damping (zeta = 1.0) at current k so pa' +
                    'ssive frontal stays >= 0 deg with zero undershoot (applies' +
                    ' live)'
                  TabOrder = 14
                  Tag = 2
                  OnClick = btnPasCritDampClick
                end
              end
            end
          end
          object gpPassive: TGridPanel
            Left = 300
            Top = 0
            Width = 820
            Height = 740
            Align = alClient
            BevelOuter = bvNone
            ColumnCollection = <
              item
                Value = 100.000000000000000000
              end>
            ControlCollection = <
              item
                Column = 0
                Control = chtPassive
                Row = 0
              end
              item
                Column = 0
                Control = pnlIdent
                Row = 1
              end>
            ParentBackground = False
            RowCollection = <
              item
                Value = 58.000000000000000000
              end
              item
                Value = 42.000000000000000000
              end>
            TabOrder = 1
            object chtPassive: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Passive movement test: joint angle after release (tau = 0)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 't (s)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'theta (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serPasSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'Sagittal (flexion/extension)'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPasFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'Frontal (abduction/adduction)'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object pnlIdent: TPanel
              Left = 0
              Top = 0
              Width = 560
              Height = 330
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              Padding.Top = 28
              ParentBackground = False
              TabOrder = 1
              object lblIdentHead: TLabel
                Left = 8
                Top = 6
                Width = 500
                Height = 17
                Caption = 'Iterations of the passive identification (Problem 2)'
                Font.Charset = DEFAULT_CHARSET
                Font.Color = 10569485
                Font.Height = -13
                Font.Name = 'Segoe UI'
                Font.Style = [fsBold]
                ParentFont = False
                Transparent = True
              end
              object pnlIdentBody: TPanel
                Left = 0
                Top = 28
                Width = 560
                Height = 300
                Align = alClient
                BevelOuter = bvNone
                Color = clWhite
                Padding.Left = 6
                Padding.Right = 6
                Padding.Bottom = 6
                ParentBackground = False
                TabOrder = 0
                object lvIdent: TListView
                  Left = 0
                  Top = 0
                  Width = 560
                  Height = 300
                  Align = alClient
                  BorderStyle = bsNone
                  Columns = <
                    item
                      Caption = 'Plane'
                      Width = 80
                    end
                    item
                      Caption = 'Iter'
                      Width = 40
                    end
                    item
                      Caption = 'C (N m s/rad)'
                      Width = 110
                    end
                    item
                      Caption = 'k (N m/rad)'
                      Width = 100
                    end
                    item
                      Caption = 'wn (rad/s)'
                      Width = 90
                    end
                    item
                      Caption = 'zeta (-)'
                      Width = 80
                    end
                    item
                      Caption = 'wn err (%)'
                      Width = 90
                    end
                    item
                      Caption = 'zeta err (%)'
                      Width = 90
                    end>
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Consolas'
                  Font.Style = []
                  GridLines = True
                  ReadOnly = True
                  RowSelect = True
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Every iteration of the passive identification'
                  TabOrder = 0
                  ViewStyle = vsReport
                end
              end
            end
          end
        end
      end
      object tsPID: TTabSheet
        Caption = 'PID Tracking (Problem 3)'
        object pnlPIDBg: TPanel
          Left = 0
          Top = 0
          Width = 1120
          Height = 740
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          object sbxPIDSide: TScrollBox
            Left = 0
            Top = 0
            Width = 318
            Height = 740
            HorzScrollBar.Visible = False
            VertScrollBar.Tracking = True
            Align = alLeft
            BorderStyle = bsNone
            Color = 16117996
            ParentColor = False
            TabOrder = 0
            object sbxPIDSideInner: TPanel
              Left = 0
              Top = 0
              Width = 300
              Height = 856
              Align = alTop
              BevelOuter = bvNone
              Color = 16117996
              Padding.Left = 6
              Padding.Top = 6
              Padding.Right = 6
              Padding.Bottom = 6
              ParentBackground = False
              TabOrder = 0
              object cardRun: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 112
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Run: target vs realized'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 0
                Tag = 10
                object cardRunStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Run: target vs realized'
                  Color = 12608789
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 30
                end
                object btnRunSag: TPanel
                  Left = 12
                  Top = 34
                  Width = 84
                  Height = 32
                  BevelOuter = bvNone
                  Caption = 'Sagittal'
                  Color = 15042590
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Flexion/extension with the sagittal gains'
                  TabOrder = 1
                  Tag = 1
                  OnClick = btnRunSagClick
                end
                object btnRunFro: TPanel
                  Left = 102
                  Top = 34
                  Width = 84
                  Height = 32
                  BevelOuter = bvNone
                  Caption = 'Frontal'
                  Color = 8096000
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Abduction/adduction with the frontal gains'
                  TabOrder = 2
                  Tag = 2
                  OnClick = btnRunFroClick
                end
                object btnRunBoth: TPanel
                  Left = 192
                  Top = 34
                  Width = 84
                  Height = 32
                  BevelOuter = bvNone
                  Caption = 'Sag-Front'
                  Color = 11150478
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Both planes (also fills the 3D view)'
                  TabOrder = 3
                  Tag = 5
                  OnClick = btnRunBothClick
                end
                object lblRunNote: TLabel
                  Left = 12
                  Top = 72
                  Width = 264
                  Height = 34
                  AutoSize = False
                  Caption = 'The PID torque enters Equation 1.8 at every step.'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -11
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                  WordWrap = True
                end
              end
              object cardRef: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 306
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Reference (editable)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 1
                Tag = 12
                object cardRefStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Reference and start angle'
                  Color = 3308846
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 32
                end
                object rgFroRefMode: TRadioGroup
                  Left = 8
                  Top = 28
                  Width = 272
                  Height = 60
                  Caption = ' Frontal reference mode '
                  Color = 16578805
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ItemIndex = 0
                  Items.Strings = (
                    'Centered sym. (-A..+A, stop -4.5 deg)'
                    'Shifted 1-cos (0..2A, ISS-116)')
                  ParentBackground = False
                  ParentColor = False
                  ParentFont = False
                  TabOrder = 1
                  OnClick = rgFroRefModeClick
                end
                object lblAmpSag: TLabel
                  Left = 12
                  Top = 98
                  Width = 160
                  Height = 15
                  Caption = 'Amplitude sag. (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAmpSag: TEdit
                  Left = 176
                  Top = 94
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'r = A sin(2 pi f_sag t), |A| <= 180 deg, live editable (AA' +
                    'OS extension warning below -60 deg)'
                  TabOrder = 2
                  Text = '30'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblAmpFro: TLabel
                  Left = 12
                  Top = 124
                  Width = 160
                  Height = 15
                  Caption = 'Amplitude front. (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAmpFro: TEdit
                  Left = 176
                  Top = 120
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'r = A sin(2 pi f_fro t + phi), symmetric [-A, +A]; 0 < A <' +
                    '= 4.5 deg (trunk stop at -4.5 deg), live editable'
                  TabOrder = 3
                  Text = '4'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblPhaseFro: TLabel
                  Left = 12
                  Top = 150
                  Width = 160
                  Height = 15
                  Caption = 'Phase front. (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtPhaseFro: TEdit
                  Left = 176
                  Top = 146
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Frontal phase shift phi in r = A sin(2 pi f_fro t + phi): ' +
                    '90 deg = cos (closed Lissajous), 0 deg = sin (open), live editable'
                  TabOrder = 4
                  Text = '90'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblFreqSag: TLabel
                  Left = 12
                  Top = 176
                  Width = 160
                  Height = 15
                  Caption = 'Freq. sag. f (Hz)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtFreqSag: TEdit
                  Left = 176
                  Top = 172
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Sagittal reference frequency (Hz, live editable, phase continuous)'
                  TabOrder = 5
                  Text = '0.25'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblFreqFro: TLabel
                  Left = 12
                  Top = 202
                  Width = 160
                  Height = 15
                  Caption = 'Freq. front. f (Hz)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtFreqFro: TEdit
                  Left = 176
                  Top = 198
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Frontal reference frequency (Hz, live editable, phase continuous)'
                  TabOrder = 6
                  Text = '0.25'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblStartSag: TLabel
                  Left = 12
                  Top = 228
                  Width = 160
                  Height = 15
                  Caption = 'Start sag. (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtStartSag: TEdit
                  Left = 176
                  Top = 224
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Initial sagittal angle for active tracking (batch and live' +
                    '), AAOS ROM: -60 to 180 deg'
                  TabOrder = 7
                  Text = '0'
                  OnChange = InputChanged
                end
                object lblStartFro: TLabel
                  Left = 12
                  Top = 254
                  Width = 160
                  Height = 15
                  Caption = 'Start front. (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtStartFro: TEdit
                  Left = 176
                  Top = 250
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Initial frontal angle for active tracking (auto-synced to ' +
                    'r_fro(0)), ROM: -4.5 to 180 deg'
                  TabOrder = 8
                  Text = '4'
                  OnChange = InputChanged
                end
                object lblPeakVel: TLabel
                  Left = 12
                  Top = 280
                  Width = 264
                  Height = 15
                  Caption = 'Peak speed: sagittal 47.1 deg/s, frontal 6.3 deg/s'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -11
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
              end
              object cardGains: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 180
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'PID gains (editable)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 2
                Tag = 12
                object cardGainsStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  PID gains (editable)'
                  Color = 3308846
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 32
                end
                object lblGainHead: TLabel
                  Left = 100
                  Top = 32
                  Width = 180
                  Height = 15
                  Caption = 'Sagittal        Frontal'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentFont = False
                  Transparent = True
                end
                object lblKp: TLabel
                  Left = 12
                  Top = 56
                  Width = 86
                  Height = 15
                  Caption = 'Kp (N)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKpSag: TEdit
                  Left = 100
                  Top = 52
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Kp sagittal (N m/deg, live editable)'
                  TabOrder = 1
                  Text = '10'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtKpFro: TEdit
                  Left = 192
                  Top = 52
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Kp frontal (N m/deg, live editable)'
                  TabOrder = 2
                  Text = '10'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblKi: TLabel
                  Left = 12
                  Top = 84
                  Width = 86
                  Height = 15
                  Caption = 'Ki (N)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKiSag: TEdit
                  Left = 100
                  Top = 80
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Ki sagittal (N m/(deg s), live editable)'
                  TabOrder = 3
                  Text = '40'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtKiFro: TEdit
                  Left = 192
                  Top = 80
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Ki frontal (N m/(deg s), live editable)'
                  TabOrder = 4
                  Text = '5'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object lblKd: TLabel
                  Left = 12
                  Top = 112
                  Width = 86
                  Height = 15
                  Caption = 'Kd (N)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKdSag: TEdit
                  Left = 100
                  Top = 108
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Kd sagittal (N m s/deg, live editable)'
                  TabOrder = 5
                  Text = '0.1'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtKdFro: TEdit
                  Left = 192
                  Top = 108
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Kd frontal (N m s/deg, live editable)'
                  TabOrder = 6
                  Text = '1'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object btnGrid: TPanel
                  Left = 12
                  Top = 140
                  Width = 172
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Grid search (Problem 3)'
                  Color = 31989
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint =
                    'Simulate a grid of gains and take the lowest peak torque wit' +
                    'h RMSE < 0.75 deg'
                  TabOrder = 7
                  Tag = 6
                  OnClick = btnGridClick
                end
                object btnDefaults: TPanel
                  Left = 192
                  Top = 140
                  Width = 84
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Defaults'
                  Color = 8023636
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Gains found by the grid search'
                  TabOrder = 8
                  Tag = 4
                  OnClick = btnDefaultsClick
                end
              end
              object cardPerf: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 222
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Performance (Problems 3, 4)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 3
                Tag = 16
                object cardPerfStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Performance (Problems 3, 4)'
                  Color = 11021649
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 36
                end
                object lblPerfHead: TLabel
                  Left = 100
                  Top = 32
                  Width = 180
                  Height = 15
                  Caption = 'Sagittal        Frontal'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentFont = False
                  Transparent = True
                end
                object lblPRMSE: TLabel
                  Left = 12
                  Top = 56
                  Width = 86
                  Height = 15
                  Caption = 'RMSE (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtPRMSESag: TEdit
                  Left = 100
                  Top = 52
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMSE (deg) sagittal'
                  TabOrder = 1
                  Text = ''
                end
                object edtPRMSEFro: TEdit
                  Left = 192
                  Top = 52
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMSE (deg) frontal'
                  TabOrder = 2
                  Text = ''
                end
                object lblPRMSESet: TLabel
                  Left = 12
                  Top = 82
                  Width = 86
                  Height = 15
                  Caption = 'RMSE after ts'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtPRMSESetSag: TEdit
                  Left = 100
                  Top = 78
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMSE after ts sagittal'
                  TabOrder = 3
                  Text = ''
                end
                object edtPRMSESetFro: TEdit
                  Left = 192
                  Top = 78
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMSE after ts frontal'
                  TabOrder = 4
                  Text = ''
                end
                object lblPTs: TLabel
                  Left = 12
                  Top = 108
                  Width = 86
                  Height = 15
                  Caption = 'ts (s)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtPTsSag: TEdit
                  Left = 100
                  Top = 104
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'ts (s) sagittal'
                  TabOrder = 5
                  Text = ''
                end
                object edtPTsFro: TEdit
                  Left = 192
                  Top = 104
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'ts (s) frontal'
                  TabOrder = 6
                  Text = ''
                end
                object lblPTau: TLabel
                  Left = 12
                  Top = 134
                  Width = 86
                  Height = 15
                  Caption = 'max |tau| (N m)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtPTauSag: TEdit
                  Left = 100
                  Top = 130
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'max |tau| (N m) sagittal'
                  TabOrder = 7
                  Text = ''
                end
                object edtPTauFro: TEdit
                  Left = 192
                  Top = 130
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'max |tau| (N m) frontal'
                  TabOrder = 8
                  Text = ''
                end
                object lblPTauRms: TLabel
                  Left = 12
                  Top = 160
                  Width = 86
                  Height = 15
                  Caption = 'RMS tau (N m)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtPTauRmsSag: TEdit
                  Left = 100
                  Top = 156
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMS tau (N m) sagittal'
                  TabOrder = 9
                  Text = ''
                end
                object edtPTauRmsFro: TEdit
                  Left = 192
                  Top = 156
                  Width = 84
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMS tau (N m) frontal'
                  TabOrder = 10
                  Text = ''
                end
                object lblCriterion: TLabel
                  Left = 12
                  Top = 184
                  Width = 264
                  Height = 30
                  AutoSize = False
                  Caption = 'Criterion RMSE < 0.75 deg: not simulated yet'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentFont = False
                  Transparent = True
                  WordWrap = True
                end
              end
            end
          end
          object gpPID: TGridPanel
            Left = 300
            Top = 0
            Width = 820
            Height = 740
            Align = alClient
            BevelOuter = bvNone
            ColumnCollection = <
              item
                Value = 50.000000000000000000
              end
              item
                Value = 50.000000000000000000
              end>
            ControlCollection = <
              item
                Column = 0
                Control = chtFlex
                Row = 0
              end
              item
                Column = 1
                Control = chtAbd
                Row = 0
              end
              item
                Column = 0
                Control = chtTorque
                Row = 1
              end
              item
                Column = 1
                Control = chtError
                Row = 1
              end>
            ParentBackground = False
            RowCollection = <
              item
                Value = 50.000000000000000000
              end
              item
                Value = 50.000000000000000000
              end>
            TabOrder = 1
            object chtFlex: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Flexion/Extension (sagittal)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 't (s)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'theta (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serFlexTarget: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Target'
                LinePen.Width = 2
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serFlexReal: TFastLineSeries
                SeriesColor = 12608789
                Title = 'Realized'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtAbd: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Abduction/Adduction (frontal)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 't (s)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'theta (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serAbdTarget: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Target'
                LinePen.Width = 2
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAbdReal: TFastLineSeries
                SeriesColor = 3308846
                Title = 'Realized'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtTorque: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Joint torque (PID output)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 't (s)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'tau (N m)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 2
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serTauSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'tau sagittal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTauFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'tau frontal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtError: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Tracking error e = r - theta and running RMSE')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 't (s)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'e, RMSE (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 3
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serErrSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'error sagittal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serErrFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'error frontal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serRmseSag: TFastLineSeries
                SeriesColor = 10099562
                Title = 'running RMSE sagittal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serRmseFro: TFastLineSeries
                SeriesColor = 27887
                Title = 'running RMSE frontal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serBandUp: TFastLineSeries
                SeriesColor = 10260600
                Title = '+ settling band'
                LinePen.Width = 1
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serBandLo: TFastLineSeries
                SeriesColor = 10260600
                Title = '- settling band'
                LinePen.Width = 1
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
          end
        end
      end
      object tsAdapt: TTabSheet
        Caption = 'Speed and Adaptation (Problem 4)'
        object pnlAdaptBg: TPanel
          Left = 0
          Top = 0
          Width = 1120
          Height = 740
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          object sbxAdSide: TScrollBox
            Left = 0
            Top = 0
            Width = 318
            Height = 740
            HorzScrollBar.Visible = False
            VertScrollBar.Tracking = True
            Align = alLeft
            BorderStyle = bsNone
            Color = 16117996
            ParentColor = False
            TabOrder = 0
            object sbxAdSideInner: TPanel
              Left = 0
              Top = 0
              Width = 300
              Height = 780
              Align = alTop
              BevelOuter = bvNone
              Color = 16117996
              Padding.Left = 6
              Padding.Top = 6
              Padding.Right = 6
              Padding.Bottom = 6
              ParentBackground = False
              TabOrder = 0
              object cardSweep: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 120
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Other movement speeds (Problem 4)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 0
                Tag = 10
                object cardSweepStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Other movement speeds (Problem 4)'
                  Color = 12608789
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 30
                end
                object lblFreqList: TLabel
                  Left = 12
                  Top = 34
                  Width = 264
                  Height = 15
                  Caption = 'Frequencies (Hz), separated by commas'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtFreqList: TEdit
                  Left = 12
                  Top = 52
                  Width = 264
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Reference frequencies of the sweep'
                  TabOrder = 1
                  Text = '0.1, 0.25, 0.5, 1.0'
                  OnChange = InputChanged
                end
                object btnSweep: TPanel
                  Left = 12
                  Top = 82
                  Width = 264
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Run speed sweep (both planes)'
                  Color = 11225401
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Track every frequency with the gains of the PID tab'
                  TabOrder = 2
                  Tag = 8
                  OnClick = btnSweepClick
                end
              end
              object cardAdaptSet: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 334
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Adaptation settings (editable)'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 1
                Tag = 12
                object cardAdaptSetStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Adaptation settings (editable)'
                  Color = 3308846
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 32
                end
                object rgAdaptMode: TRadioGroup
                  Left = 8
                  Top = 28
                  Width = 272
                  Height = 60
                  Caption = ' Update of Kp, Ki, Kd '
                  Color = 16578805
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ItemIndex = 0
                  Items.Strings = (
                    'After every reference cycle'
                    'After every sample')
                  ParentBackground = False
                  ParentColor = False
                  ParentFont = False
                  TabOrder = 1
                end
                object lblAdFreq: TLabel
                  Left = 12
                  Top = 98
                  Width = 160
                  Height = 15
                  Caption = 'Test frequency (Hz)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAdFreq: TEdit
                  Left = 176
                  Top = 94
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Movement speed used for the adaptation'
                  TabOrder = 2
                  Text = '1.0'
                  OnChange = InputChanged
                end
                object lblAdTime: TLabel
                  Left = 12
                  Top = 124
                  Width = 160
                  Height = 15
                  Caption = 'Run time (s)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAdTime: TEdit
                  Left = 176
                  Top = 120
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Length of the adaptation run'
                  TabOrder = 3
                  Text = '20'
                  OnChange = InputChanged
                end
                object lblEtaKp: TLabel
                  Left = 12
                  Top = 150
                  Width = 160
                  Height = 15
                  Caption = 'eta Kp'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtEtaKp: TEdit
                  Left = 176
                  Top = 146
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Learning rate of Kp'
                  TabOrder = 4
                  Text = '5'
                  OnChange = InputChanged
                end
                object lblEtaKi: TLabel
                  Left = 12
                  Top = 176
                  Width = 160
                  Height = 15
                  Caption = 'eta Ki'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtEtaKi: TEdit
                  Left = 176
                  Top = 172
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Learning rate of Ki'
                  TabOrder = 5
                  Text = '5'
                  OnChange = InputChanged
                end
                object lblEtaKd: TLabel
                  Left = 12
                  Top = 202
                  Width = 160
                  Height = 15
                  Caption = 'eta Kd'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtEtaKd: TEdit
                  Left = 176
                  Top = 198
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Learning rate of Kd'
                  TabOrder = 6
                  Text = '0.05'
                  OnChange = InputChanged
                end
                object lblKpMax: TLabel
                  Left = 12
                  Top = 228
                  Width = 160
                  Height = 15
                  Caption = 'Kp max'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKpMax: TEdit
                  Left = 176
                  Top = 224
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Upper bound of Kp (ISS-066)'
                  TabOrder = 7
                  Text = '60'
                  OnChange = InputChanged
                end
                object lblKiMax: TLabel
                  Left = 12
                  Top = 254
                  Width = 160
                  Height = 15
                  Caption = 'Ki max'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKiMax: TEdit
                  Left = 176
                  Top = 250
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Upper bound of Ki'
                  TabOrder = 8
                  Text = '80'
                  OnChange = InputChanged
                end
                object lblKdMax: TLabel
                  Left = 12
                  Top = 280
                  Width = 160
                  Height = 15
                  Caption = 'Kd max'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtKdMax: TEdit
                  Left = 176
                  Top = 276
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Upper bound of Kd'
                  TabOrder = 9
                  Text = '3'
                  OnChange = InputChanged
                end
                object lblStopRMSE: TLabel
                  Left = 12
                  Top = 306
                  Width = 160
                  Height = 15
                  Caption = 'Freeze below (deg, 0 = off)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtStopRMSE: TEdit
                  Left = 176
                  Top = 302
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15269119
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Stop adapting when a cycle RMSE is below this'
                  TabOrder = 10
                  Text = '0'
                  OnChange = InputChanged
                end
              end
              object cardAdaptRun: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 120
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Adapt Kp, Ki, Kd'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 2
                Tag = 10
                object cardAdaptRunStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Adapt Kp, Ki, Kd'
                  Color = 12608789
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 30
                end
                object btnAdaptSag: TPanel
                  Left = 12
                  Top = 34
                  Width = 128
                  Height = 32
                  BevelOuter = bvNone
                  Caption = 'Adapt sagittal'
                  Color = 15042590
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Start from the sagittal gains of the PID tab'
                  TabOrder = 1
                  Tag = 1
                  OnClick = btnAdaptSagClick
                end
                object btnAdaptFro: TPanel
                  Left = 148
                  Top = 34
                  Width = 128
                  Height = 32
                  BevelOuter = bvNone
                  Caption = 'Adapt frontal'
                  Color = 8096000
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Start from the frontal gains of the PID tab'
                  TabOrder = 2
                  Tag = 2
                  OnClick = btnAdaptFroClick
                end
                object btnUseAdapted: TPanel
                  Left = 12
                  Top = 74
                  Width = 264
                  Height = 30
                  BevelOuter = bvNone
                  Caption = 'Copy adapted gains to the PID tab'
                  Color = 31989
                  Cursor = crHandPoint
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  Hint = 'Write the last adapted gains into the PID gain edits'
                  TabOrder = 3
                  Tag = 6
                  OnClick = btnUseAdaptedClick
                end
              end
              object cardAdaptRes: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 170
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'Adaptation result'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 3
                Tag = 14
                object cardAdaptResStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Adaptation result'
                  Color = 7043328
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 34
                end
                object lblAdKp: TLabel
                  Left = 12
                  Top = 38
                  Width = 160
                  Height = 15
                  Caption = 'Kp end'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAdKp: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Kp after the adaptation'
                  TabOrder = 1
                  Text = ''
                end
                object lblAdKi: TLabel
                  Left = 12
                  Top = 64
                  Width = 160
                  Height = 15
                  Caption = 'Ki end'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAdKi: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Ki after the adaptation'
                  TabOrder = 2
                  Text = ''
                end
                object lblAdKd: TLabel
                  Left = 12
                  Top = 90
                  Width = 160
                  Height = 15
                  Caption = 'Kd end'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAdKd: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'Kd after the adaptation'
                  TabOrder = 3
                  Text = ''
                end
                object lblAdFirst: TLabel
                  Left = 12
                  Top = 116
                  Width = 160
                  Height = 15
                  Caption = 'First cycle RMSE (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAdFirst: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMSE of the first reference cycle'
                  TabOrder = 4
                  Text = ''
                end
                object lblAdLast: TLabel
                  Left = 12
                  Top = 142
                  Width = 160
                  Height = 15
                  Caption = 'Last cycle RMSE (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object edtAdLast: TEdit
                  Left = 176
                  Top = 138
                  Width = 100
                  Height = 23
                  Alignment = taRightJustify
                  Color = 15855596
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -13
                  Font.Name = 'Consolas'
                  Font.Style = [fsBold]
                  ParentFont = False
                  ParentShowHint = False
                  ReadOnly = True
                  ShowHint = True
                  Hint = 'RMSE of the last reference cycle'
                  TabOrder = 5
                  Text = ''
                end
              end
            end
          end
          object gpAdapt: TGridPanel
            Left = 300
            Top = 0
            Width = 820
            Height = 740
            Align = alClient
            BevelOuter = bvNone
            ColumnCollection = <
              item
                Value = 50.000000000000000000
              end
              item
                Value = 50.000000000000000000
              end>
            ControlCollection = <
              item
                Column = 0
                Control = chtSweep
                Row = 0
              end
              item
                Column = 1
                Control = chtCycle
                Row = 0
              end
              item
                Column = 0
                Control = chtGains
                Row = 1
              end
              item
                Column = 1
                Control = chtAdaptTrack
                Row = 1
              end>
            ParentBackground = False
            RowCollection = <
              item
                Value = 50.000000000000000000
              end
              item
                Value = 50.000000000000000000
              end>
            TabOrder = 1
            object chtSweep: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'RMSE against movement speed (fixed gains)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'f (Hz)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'RMSE (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serSweepSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serSweepFro: TLineSeries
                SeriesColor = 3308846
                Title = 'Frontal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serSweepLimit: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Criterion 0.75 deg'
                LinePen.Width = 1
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtCycle: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                
'RMSE of every reference cycle (adaptation run or real-time r' +
'un)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'cycle'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'RMSE (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serCycleSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Cycle RMSE sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serCycleFro: TLineSeries
                SeriesColor = 3308846
                Title = 'Cycle RMSE frontal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serCycleLimit: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Criterion 0.75 deg'
                LinePen.Width = 1
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtGains: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Controller parameters per cycle')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'cycle'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'Kp, Ki'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              RightAxis.Grid.Visible = False
              RightAxis.LabelsFormat.Font.Color = 5592405
              RightAxis.LabelsFormat.Font.Height = -11
              RightAxis.LabelsFormat.Font.Name = 'Segoe UI'
              RightAxis.Title.Caption = 'Kd'
              RightAxis.Title.Font.Color = 3355443
              RightAxis.Title.Font.Height = -12
              RightAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 2
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serGainKpSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Kp sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKiSag: TLineSeries
                SeriesColor = 27887
                Title = 'Ki sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKdSag: TLineSeries
                SeriesColor = 9405184
                Title = 'Kd sagittal (right axis)'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                VertAxis = aRightAxis
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKpFro: TLineSeries
                SeriesColor = 2121243
                Title = 'Kp frontal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                LinePen.Style = psDash
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKiFro: TLineSeries
                SeriesColor = 6516365
                Title = 'Ki frontal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                LinePen.Style = psDash
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKdFro: TLineSeries
                SeriesColor = 10099562
                Title = 'Kd frontal (right axis)'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                LinePen.Style = psDash
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = True
                VertAxis = aRightAxis
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtAdaptTrack: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Target and realized angle (adaptation run or real-time run)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 't (s)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'theta (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 3
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serAdTargetSag: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Target sagittal'
                LinePen.Width = 2
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAdRealSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'Realized sagittal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAdTargetFro: TFastLineSeries
                SeriesColor = 27887
                Title = 'Target frontal'
                LinePen.Width = 2
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAdRealFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'Realized frontal'
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
          end
        end
      end
      object tsView: TTabSheet
        Caption = 'Phase Plots (Problems 3, 4)'
        object pnlViewBg: TPanel
          Left = 0
          Top = 0
          Width = 1120
          Height = 740
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          object sbxViewSide: TScrollBox
            Left = 0
            Top = 0
            Width = 318
            Height = 740
            HorzScrollBar.Visible = False
            VertScrollBar.Tracking = True
            Align = alLeft
            BorderStyle = bsNone
            Color = 16117996
            ParentColor = False
            TabOrder = 0
            object sbxViewSideInner: TPanel
              Left = 0
              Top = 0
              Width = 300
              Height = 254
              Align = alTop
              BevelOuter = bvNone
              Color = 16117996
              Padding.Left = 6
              Padding.Top = 6
              Padding.Right = 6
              Padding.Bottom = 6
              ParentBackground = False
              TabOrder = 0
              object cardViewHelp: TPanel
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 288
                Height = 236
                Margins.Left = 0
                Margins.Top = 0
                Margins.Right = 0
                Margins.Bottom = 6
                Align = alTop
                BevelOuter = bvNone
                Caption = 'How to read the phase plots'
                Color = 16578805
                ParentBackground = False
                ShowCaption = False
                TabOrder = 0
                Tag = 15
                object cardViewHelpStrip: TPanel
                  Left = 0
                  Top = 0
                  Width = 288
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  How to read the phase plots'
                  Color = 6576709
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                  Tag = 35
                end
                object lblViewHelp: TLabel
                  Left = 12
                  Top = 34
                  Width = 264
                  Height = 190
                  AutoSize = False
                  Caption =
                    'Transversal phase angle: flexion against abduction at the sa' +
                    'me instant. In centered frontal mode (default, -A..+A, stop ' +
                    '-4.5 deg) the origin (0, 0) sits at the centre: f_sag = f_fr' +
                    'o gives an ellipse (phase 90 deg) or line (0 deg); other rat' +
                    'ios form symmetric Lissajous figures. Phase plane: angular v' +
                    'elocity against angle of each plane.'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -11
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                  WordWrap = True
                end
              end
            end
          end
          object gpPhase: TGridPanel
            Left = 300
            Top = 0
            Width = 820
            Height = 740
            Align = alClient
            BevelOuter = bvNone
            ColumnCollection = <
              item
                Value = 100.000000000000000000
              end>
            ControlCollection = <
              item
                Column = 0
                Control = chtPhase
                Row = 0
              end
              item
                Column = 0
                Control = chtPhasePlane
                Row = 1
              end>
            ParentBackground = False
            RowCollection = <
              item
                Value = 50.000000000000000000
              end
              item
                Value = 50.000000000000000000
              end>
            TabOrder = 1
            object chtPhase: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Transversal phase angle (abduction vs flexion)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'abduction (deg)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'flexion (deg)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serPhaseTarget: TLineSeries
                SeriesColor = 2631878
                Title = 'Target'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                LinePen.Style = psDash
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = False
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPhaseReal: TLineSeries
                SeriesColor = 2121243
                Title = 'Realized'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = False
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtPhasePlane: TChart
              Left = 0
              Top = 0
              Width = 560
              Height = 360
              BackWall.Brush.Style = bsClear
              Legend.Alignment = laBottom
              Legend.CheckBoxes = True
              Legend.Font.Color = 3355443
              Legend.Font.Height = -11
              Legend.Font.Name = 'Segoe UI'
              Legend.Frame.Visible = False
              Legend.LegendStyle = lsSeries
              Title.Font.Color = 10569485
              Title.Font.Name = 'Segoe UI'
              Title.Font.Style = [fsBold]
              Title.Text.Strings = (
                'Phase plane (angle vs angular velocity)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'theta (deg)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'theta dot (deg/s)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              OnAfterDraw = ChartAfterDraw
              OnDblClick = ChartDblClick
              object serPPSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = False
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPPFro: TLineSeries
                SeriesColor = 3308846
                Title = 'Frontal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.HorizSize = 4
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.VertSize = 4
                Pointer.Visible = False
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
          end
        end
      end
    end
    object cardLog: TPanel
      AlignWithMargins = True
      Left = 6
      Top = 6
      Width = 288
      Height = 118
      Margins.Left = 0
      Margins.Top = 0
      Margins.Right = 0
      Margins.Bottom = 6
      Align = alBottom
      BevelOuter = bvNone
      Caption = 'Messages and warnings'
      Color = 15924223
      Padding.Left = 8
      Padding.Top = 0
      Padding.Right = 8
      Padding.Bottom = 8
      ParentBackground = False
      ShowCaption = False
      TabOrder = 1
      Tag = 13
      object cardLogStrip: TPanel
        Left = 0
        Top = 0
        Width = 288
        Height = 26
        Align = alTop
        Alignment = taLeftJustify
        BevelOuter = bvNone
        Caption = '  Messages and warnings'
        Color = 2631878
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWhite
        Font.Height = -13
        Font.Name = 'Segoe UI Semibold'
        Font.Style = []
        ParentBackground = False
        ParentFont = False
        TabOrder = 0
        Tag = 33
      end
      object redLog: TRichEdit
        AlignWithMargins = True
        Left = 8
        Top = 32
        Width = 256
        Height = 160
        Margins.Left = 0
        Margins.Top = 6
        Margins.Right = 0
        Margins.Bottom = 0
        Align = alClient
        BorderStyle = bsNone
        Color = 15924223
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -11
        Font.Name = 'Consolas'
        Font.Style = []
        ParentFont = False
        ReadOnly = True
        ScrollBars = ssVertical
        TabOrder = 1
      end
    end
  end
  object StatusBar1: TStatusBar
    Left = 0
    Top = 780
    Width = 1440
    Height = 20
    Panels = <
      item
        Width = 1200
      end
      item
        Width = 50
      end>
  end
  object SaveDialogCSV: TSaveDialog
    DefaultExt = 'csv'
    Filter = 'CSV files (*.csv)|*.csv|All files (*.*)|*.*'
    Options = [ofOverwritePrompt, ofHideReadOnly, ofEnableSizing]
    Left = 1144
    Top = 8
  end
  object SaveDialogPNG: TSaveDialog
    DefaultExt = 'png'
    Filter = 'PNG images (*.png)|*.png|All files (*.*)|*.*'
    Options = [ofOverwritePrompt, ofHideReadOnly, ofEnableSizing]
    Left = 1232
    Top = 8
  end
  object tmrAnim: TTimer
    Enabled = False
    Interval = 30
    OnTimer = tmrAnimTimer
    Left = 1320
    Top = 8
  end
  object tmrLive: TTimer
    Enabled = False
    Interval = 15
    OnTimer = tmrLiveTimer
    Left = 1408
    Top = 8
  end
end

object Form1: TForm1
  Left = 0
  Top = 0
  Caption = 
    'Jeremia Christ Immanuel Manalu - 5023231017 - Shoulder Joint Mov' +
    'ement Model Simulation (single pendulum, PID, adaptation)'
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
  object pnlHeader: TPanel
    Tag = 11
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
    ExplicitWidth = 1438
    DesignSize = (
      1440
      64)
    object lblTitle: TLabel
      Left = 18
      Top = 6
      Width = 481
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
      Width = 442
      Height = 15
      Caption = 
        'Jeremia Christ Immanuel Manalu (5023231017)  |  Biocybernetics (' +
        'EB234701), Class Q'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentFont = False
      Transparent = True
    end
    object btnEquations: TPanel
      Tag = 5
      Left = 724
      Top = 14
      Width = 120
      Height = 36
      Cursor = crHandPoint
      Hint = 'Show the derivation and the equations used by the program'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Equations (F1)'
      Color = 11150478
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      TabOrder = 0
      OnClick = btnEquationsClick
      ExplicitLeft = 722
    end
    object btnRefFigures: TPanel
      Tag = 5
      Left = 852
      Top = 14
      Width = 130
      Height = 36
      Cursor = crHandPoint
      Hint = 
        'Reference figures of the handout and the lecture slides for the ' +
        'active tab (F2)'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Ref. figures (F2)'
      Color = 11150478
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      TabOrder = 1
      OnClick = btnRefFiguresClick
      ExplicitLeft = 850
    end
    object btnExportCSV: TPanel
      Tag = 8
      Left = 990
      Top = 14
      Width = 110
      Height = 36
      Cursor = crHandPoint
      Hint = 'Save the data of the charts on the active tab'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Export CSV'
      Color = 11225401
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      TabOrder = 2
      OnClick = btnExportCSVClick
      ExplicitLeft = 988
    end
    object btnExportPNG: TPanel
      Tag = 9
      Left = 1108
      Top = 14
      Width = 110
      Height = 36
      Cursor = crHandPoint
      Hint = 'Save the charts of the active tab as an image'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Export PNG'
      Color = 9405184
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      TabOrder = 3
      OnClick = btnExportPNGClick
      ExplicitLeft = 1106
    end
    object btnClear: TPanel
      Tag = 7
      Left = 1226
      Top = 14
      Width = 100
      Height = 36
      Cursor = crHandPoint
      Hint = 'Clear every output, chart, table and message'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'CLEAR'
      Color = 3308846
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      TabOrder = 4
      OnClick = btnClearClick
      ExplicitLeft = 1224
    end
    object btnExit: TPanel
      Tag = 3
      Left = 1334
      Top = 14
      Width = 90
      Height = 36
      Cursor = crHandPoint
      Hint = 'Close the program'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'EXIT'
      Color = 3092435
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      TabOrder = 5
      OnClick = btnExitClick
      ExplicitLeft = 1332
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
    Padding.Bottom = 8
    ParentBackground = False
    TabOrder = 1
    ExplicitHeight = 708
    object cardLive: TPanel
      Tag = 10
      AlignWithMargins = True
      Left = 8
      Top = 8
      Width = 472
      Height = 694
      Margins.Left = 0
      Margins.Top = 0
      Margins.Right = 0
      Margins.Bottom = 6
      Align = alClient
      BevelOuter = bvNone
      Caption = '3D arm and real-time simulation'
      Color = 16578805
      Padding.Left = 8
      Padding.Right = 8
      Padding.Bottom = 8
      ParentBackground = False
      ShowCaption = False
      TabOrder = 0
      ExplicitHeight = 686
      object cardLiveStrip: TPanel
        Tag = 30
        Left = 8
        Top = 0
        Width = 456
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
      end
      object pnlGL: TPanel
        Tag = 20
        Left = 8
        Top = 26
        Width = 456
        Height = 444
        Hint = 'Left drag turns the camera, the wheel zooms'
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
        TabOrder = 1
        OnMouseDown = pnlGLMouseDown
        OnMouseMove = pnlGLMouseMove
        OnMouseUp = pnlGLMouseUp
        OnResize = pnlGLResize
        ExplicitHeight = 436
      end
      object pnlLiveCtrl: TPanel
        Left = 8
        Top = 470
        Width = 456
        Height = 216
        Align = alBottom
        BevelOuter = bvNone
        Color = 16578805
        ParentBackground = False
        TabOrder = 2
        ExplicitTop = 462
        object lblLiveTime: TLabel
          Left = 12
          Top = 135
          Width = 220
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
          Width = 160
          Height = 13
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
          Width = 72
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
        object lblPitch: TLabel
          Left = 142
          Top = 169
          Width = 77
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
        object lblZoom: TLabel
          Left = 268
          Top = 169
          Width = 73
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
        object btnLiveStart: TPanel
          Tag = 2
          Left = 12
          Top = 6
          Width = 96
          Height = 32
          Cursor = crHandPoint
          Hint = 
            'Active run: the chosen plane or planes track the reference with ' +
            'the PID of tab 2 in real time until Stop'
          BevelOuter = bvNone
          Caption = 'Start active'
          Color = 8096000
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 0
          OnClick = btnLiveStartClick
        end
        object btnLivePassive: TPanel
          Tag = 8
          Left = 114
          Top = 6
          Width = 96
          Height = 32
          Cursor = crHandPoint
          Hint = 
            'Passive run: the arm is released from the release angles of tab ' +
            '1 without torque in the chosen plane or planes and returns to re' +
            'st in real time until Stop'
          BevelOuter = bvNone
          Caption = 'Start passive'
          Color = 11225401
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 1
          OnClick = btnLivePassiveClick
        end
        object btnLiveStop: TPanel
          Tag = 6
          Left = 216
          Top = 6
          Width = 58
          Height = 32
          Cursor = crHandPoint
          Hint = 'End the real-time run'
          BevelOuter = bvNone
          Caption = 'Stop'
          Color = 31989
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 2
          OnClick = btnLiveStopClick
        end
        object btnPlay: TPanel
          Tag = 1
          Left = 280
          Top = 6
          Width = 80
          Height = 32
          Cursor = crHandPoint
          Hint = 'Play the last Sag-Front batch run of the PID tab in the 3D view'
          BevelOuter = bvNone
          Caption = 'Replay'
          Color = 15042590
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 3
          OnClick = btnPlayClick
        end
        object btnPause: TPanel
          Tag = 4
          Left = 366
          Top = 6
          Width = 78
          Height = 32
          Cursor = crHandPoint
          Hint = 'Stop the replay'
          BevelOuter = bvNone
          Caption = 'Pause'
          Color = 8023636
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 4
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
            'Use the adaptation settings of tab 3 in the real-time run (read ' +
            'at Start)'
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
            'Draw the trunk, head and right arm transparent, so flexion, exte' +
            'nsion and the passive swing stay visible from every camera angle'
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
          Tag = 9
          Left = 342
          Top = 108
          Width = 102
          Height = 23
          Cursor = crHandPoint
          Hint = 
            'Apply edited C, k, e, reference and PID gains to the running rea' +
            'l-time simulation (or press Enter)'
          BevelOuter = bvNone
          Caption = 'Apply live'
          Color = 9405184
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 11
          OnClick = btnLiveApplyClick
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
          Tag = 4
          Left = 392
          Top = 183
          Width = 52
          Height = 26
          Cursor = crHandPoint
          Hint = 'Default view of the 3D arm'
          BevelOuter = bvNone
          Caption = 'Reset'
          Color = 8023636
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWhite
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = [fsBold]
          ParentBackground = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 15
          OnClick = btnCamResetClick
        end
      end
    end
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
    ExplicitWidth = 952
    ExplicitHeight = 708
    object PageControl1: TPageControl
      Left = 0
      Top = 8
      Width = 946
      Height = 576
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
      ExplicitWidth = 944
      ExplicitHeight = 568
      object tsPassive: TTabSheet
        Caption = 'Model and Passive Test (Problems 1, 2)'
        object pnlPassiveBg: TPanel
          Left = 0
          Top = 0
          Width = 938
          Height = 544
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          ExplicitWidth = 936
          ExplicitHeight = 536
          object sbxPasSide: TScrollBox
            Left = 0
            Top = 0
            Width = 318
            Height = 544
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
              Width = 297
              Height = 1434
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
                Tag = 12
                AlignWithMargins = True
                Left = 6
                Top = 6
                Width = 285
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
                object lblBW: TLabel
                  Left = 12
                  Top = 104
                  Width = 111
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
                object lblBH: TLabel
                  Left = 12
                  Top = 132
                  Width = 111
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
                object cardSubjectStrip: TPanel
                  Tag = 32
                  Left = 0
                  Top = 0
                  Width = 285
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
                object edtBW: TEdit
                  Left = 176
                  Top = 100
                  Width = 100
                  Height = 23
                  Hint = 'Body weight of the subject (kg)'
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
                  TabOrder = 2
                  Text = '74'
                  OnChange = InputChanged
                end
                object edtBH: TEdit
                  Left = 176
                  Top = 128
                  Width = 100
                  Height = 23
                  Hint = 'Body height of the subject (cm)'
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
                  Tag = 1
                  Left = 12
                  Top = 282
                  Width = 264
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Rebuild m, l, Ig and Io from BW, BH and the table'
                  BevelOuter = bvNone
                  Caption = 'Apply subject and table'
                  Color = 15042590
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 5
                  OnClick = btnApplyModelClick
                end
              end
              object cardArm: TPanel
                Tag = 14
                AlignWithMargins = True
                Left = 6
                Top = 334
                Width = 285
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
                object lblMass: TLabel
                  Left = 12
                  Top = 38
                  Width = 65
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
                object lblLength: TLabel
                  Left = 12
                  Top = 64
                  Width = 65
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
                object lblIg: TLabel
                  Left = 12
                  Top = 90
                  Width = 62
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
                object lblIo: TLabel
                  Left = 12
                  Top = 116
                  Width = 62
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
                object lblGrav: TLabel
                  Left = 12
                  Top = 142
                  Width = 72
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
                object lblCOM: TLabel
                  Left = 12
                  Top = 168
                  Width = 81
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
                object cardArmStrip: TPanel
                  Tag = 34
                  Left = 0
                  Top = 0
                  Width = 285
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
                end
                object edtMass: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Hint = 'Mass of the whole arm, Equation 1.1'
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
                  TabOrder = 1
                end
                object edtLength: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Hint = 'Length of the whole arm, Equation 1.2'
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
                  TabOrder = 2
                end
                object edtIg: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Hint = 'Inertia about the centre of mass, Equation 1.3'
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
                  TabOrder = 3
                end
                object edtIo: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Hint = 'Inertia about the shoulder, Equation 1.4'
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
                  TabOrder = 4
                end
                object edtGrav: TEdit
                  Left = 176
                  Top = 138
                  Width = 100
                  Height = 23
                  Hint = 'Largest gravity torque (arm horizontal)'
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
                  TabOrder = 5
                end
                object edtCOM: TEdit
                  Left = 176
                  Top = 164
                  Width = 100
                  Height = 23
                  Hint = 'Centre of mass from the COM table (uniform rod: l/2)'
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
                  TabOrder = 6
                end
              end
              object cardPasParam: TPanel
                Tag = 12
                AlignWithMargins = True
                Left = 6
                Top = 536
                Width = 285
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
                object lblRelSag: TLabel
                  Left = 12
                  Top = 38
                  Width = 94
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
                object lblRelFro: TLabel
                  Left = 12
                  Top = 64
                  Width = 102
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
                object lblC0: TLabel
                  Left = 12
                  Top = 90
                  Width = 99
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
                object lblK0: TLabel
                  Left = 12
                  Top = 116
                  Width = 89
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
                object lblTol: TLabel
                  Left = 12
                  Top = 142
                  Width = 67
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
                object lblMaxIter: TLabel
                  Left = 12
                  Top = 168
                  Width = 77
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
                object cardPasParamStrip: TPanel
                  Tag = 32
                  Left = 0
                  Top = 0
                  Width = 285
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
                end
                object edtRelSag: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Hint = 
                    'Sagittal passive release angle (AAOS ROM: -60 to 180 deg, non-ze' +
                    'ro)'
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
                  TabOrder = 1
                  Text = '30'
                  OnChange = InputChanged
                end
                object edtRelFro: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Hint = 
                    'Frontal passive release angle (AAOS ROM: -10.5 to 180 deg, defau' +
                    'lt 90 deg drop)'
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
                  TabOrder = 2
                  Text = '90'
                  OnChange = InputChanged
                end
                object edtC0: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Hint = 'First guess of the viscous coefficient'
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
                  TabOrder = 3
                  Text = '0.5'
                  OnChange = InputChanged
                end
                object edtK0: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Hint = 'First guess of the elastic coefficient'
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
                  TabOrder = 4
                  Text = '1'
                  OnChange = InputChanged
                end
                object edtTol: TEdit
                  Left = 176
                  Top = 138
                  Width = 100
                  Height = 23
                  Hint = 'Relative error of wn and zeta that ends the iteration'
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
                  TabOrder = 5
                  Text = '0.001'
                  OnChange = InputChanged
                end
                object edtMaxIter: TEdit
                  Left = 176
                  Top = 164
                  Width = 100
                  Height = 23
                  Hint = 'Upper limit of the iteration count'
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
                  TabOrder = 6
                  Text = '30'
                  OnChange = InputChanged
                end
              end
              object cardTargets: TPanel
                Tag = 12
                AlignWithMargins = True
                Left = 6
                Top = 738
                Width = 285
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
                object lblKLitSag: TLabel
                  Left = 12
                  Top = 38
                  Width = 118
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
                object lblZetaSag: TLabel
                  Left = 12
                  Top = 64
                  Width = 78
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
                object lblKLitFro: TLabel
                  Left = 12
                  Top = 90
                  Width = 115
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
                object lblZetaFro: TLabel
                  Left = 12
                  Top = 116
                  Width = 75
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
                object cardTargetsStrip: TPanel
                  Tag = 32
                  Left = 0
                  Top = 0
                  Width = 285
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
                end
                object edtKLitSag: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Hint = 'Relaxed stiffness target, sagittal (ISS-068)'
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
                  TabOrder = 1
                  Text = '17.4'
                  OnChange = InputChanged
                end
                object edtZetaSag: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Hint = 'Damping ratio target, sagittal'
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
                  TabOrder = 2
                  Text = '0.76'
                  OnChange = InputChanged
                end
                object edtKLitFro: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Hint = 'Relaxed stiffness target, frontal (ISS-068)'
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
                  TabOrder = 3
                  Text = '30'
                  OnChange = InputChanged
                end
                object edtZetaFro: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Hint = 'Damping ratio target, frontal'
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
                  TabOrder = 4
                  Text = '0.76'
                  OnChange = InputChanged
                end
                object btnIdentSag: TPanel
                  Tag = 1
                  Left = 12
                  Top = 142
                  Width = 128
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Iterate C and k of the flexor/extensor torque'
                  BevelOuter = bvNone
                  Caption = 'Identify sagittal'
                  Color = 15042590
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 5
                  OnClick = btnIdentSagClick
                end
                object btnIdentFro: TPanel
                  Tag = 2
                  Left = 148
                  Top = 142
                  Width = 128
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Iterate C and k of the abductor/adductor torque'
                  BevelOuter = bvNone
                  Caption = 'Identify frontal'
                  Color = 8096000
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 6
                  OnClick = btnIdentFroClick
                end
              end
              object cardPasUsed: TPanel
                Tag = 14
                AlignWithMargins = True
                Left = 6
                Top = 926
                Width = 285
                Height = 496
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
                object lblCSag: TLabel
                  Left = 12
                  Top = 38
                  Width = 113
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
                object lblKSag: TLabel
                  Left = 12
                  Top = 64
                  Width = 103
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
                object lblCFro: TLabel
                  Left = 12
                  Top = 90
                  Width = 110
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
                object lblKFro: TLabel
                  Left = 12
                  Top = 116
                  Width = 100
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
                object lblExpK1: TLabel
                  Left = 12
                  Top = 168
                  Width = 108
                  Height = 15
                  Caption = 'Exp. scale k1 (N m)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object lblExpK2: TLabel
                  Left = 12
                  Top = 194
                  Width = 114
                  Height = 15
                  Caption = 'Exp. rate k2 (1/rad)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object lblExpLim: TLabel
                  Left = 12
                  Top = 220
                  Width = 121
                  Height = 15
                  Caption = 'Exp. theta_lim (deg)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object lblRestit: TLabel
                  Left = 12
                  Top = 272
                  Width = 106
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
                object lblWn: TLabel
                  Left = 12
                  Top = 298
                  Width = 109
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
                object lblZeta: TLabel
                  Left = 12
                  Top = 324
                  Width = 92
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
                object cardPasUsedStrip: TPanel
                  Tag = 34
                  Left = 0
                  Top = 0
                  Width = 285
                  Height = 26
                  Align = alTop
                  Alignment = taLeftJustify
                  BevelOuter = bvNone
                  Caption = '  Passive torque (C, k, exp, e)'
                  Color = 7043328
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -13
                  Font.Name = 'Segoe UI Semibold'
                  Font.Style = []
                  ParentBackground = False
                  ParentFont = False
                  TabOrder = 0
                end
                object edtCSag: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Hint = 'Viscous coefficient used by the sagittal model (live editable)'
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
                  TabOrder = 1
                  Text = '6.0487'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtKSag: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Hint = 'Elastic coefficient used by the sagittal model (live editable)'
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
                  TabOrder = 2
                  Text = '17.4001'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtCFro: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Hint = 'Viscous coefficient used by the frontal model (live editable)'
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
                  TabOrder = 3
                  Text = '7.2298'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtKFro: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Hint = 'Elastic coefficient used by the frontal model (live editable)'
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
                  TabOrder = 4
                  Text = '30.0001'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object cbExpFro: TCheckBox
                  Left = 12
                  Top = 140
                  Width = 264
                  Height = 19
                  Hint = 
                    'Use exponential passive frontal resistance k1*exp(-k2*(theta - t' +
                    'heta_lim)) during passive tests instead of linear k (ISS-192)'
                  Caption = 'Exp. frontal passive: k1*exp(-k2*(th-lim))'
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
                  TabOrder = 5
                  OnClick = cbExpFroClick
                end
                object edtExpK1: TEdit
                  Left = 176
                  Top = 164
                  Width = 100
                  Height = 23
                  Hint = 'Exponential frontal barrier torque k1 at theta = theta_lim (N m, live editable)'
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
                  TabOrder = 6
                  Text = '10'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtExpK2: TEdit
                  Left = 176
                  Top = 190
                  Width = 100
                  Height = 23
                  Hint = 'Exponential frontal stiffness rate k2 (1/rad, live editable)'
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
                  TabOrder = 7
                  Text = '20'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtExpLim: TEdit
                  Left = 176
                  Top = 216
                  Width = 100
                  Height = 23
                  Hint = 'Exponential frontal threshold angle theta_lim (deg, live editable)'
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
                  TabOrder = 8
                  Text = '-5'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object cbBodyStop: TCheckBox
                  Left = 12
                  Top = 244
                  Width = 264
                  Height = 19
                  Hint = 
                    'Optional rigid stop at -10.5 deg (centered) or 0 deg (1-cos). Le' +
                    'ave unchecked so passive torque governs clearance (ISS-190/191)'
                  Caption = 'Rigid body stop (frontal, optional)'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 9
                  OnClick = cbBodyStopClick
                end
                object edtRestit: TEdit
                  Left = 176
                  Top = 268
                  Width = 100
                  Height = 23
                  Hint = 
                    'Frontal body-stop restitution e in [0, 0.95] (active only when R' +
                    'igid body stop is checked)'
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
                  TabOrder = 10
                  Text = '0'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtWn: TEdit
                  Left = 176
                  Top = 294
                  Width = 100
                  Height = 23
                  Hint = 'Natural frequency of the last passive test'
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
                  TabOrder = 11
                end
                object edtZeta: TEdit
                  Left = 176
                  Top = 320
                  Width = 100
                  Height = 23
                  Hint = 'Damping ratio of the last passive test'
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
                  TabOrder = 12
                end
                object btnPasSag: TPanel
                  Tag = 8
                  Left = 12
                  Top = 352
                  Width = 128
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Release the sagittal arm with the C and k above'
                  BevelOuter = bvNone
                  Caption = 'Passive test sag.'
                  Color = 11225401
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 13
                  OnClick = btnPasSagClick
                end
                object btnPasFro: TPanel
                  Tag = 9
                  Left = 148
                  Top = 352
                  Width = 128
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Release the frontal arm with the passive settings above'
                  BevelOuter = bvNone
                  Caption = 'Passive test front.'
                  Color = 9405184
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 14
                  OnClick = btnPasFroClick
                end
                object btnPasLowDamp: TPanel
                  Tag = 6
                  Left = 12
                  Top = 388
                  Width = 128
                  Height = 28
                  Cursor = crHandPoint
                  Hint = 
                    'Set C for zeta = 0.15 and e = 0.50 (shows trunk penetration when' +
                    ' linear stop is off, or damped bounce when stop is on)'
                  BevelOuter = bvNone
                  Caption = 'Low damp. demo'
                  Color = 31989
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 15
                  OnClick = btnPasLowDampClick
                end
                object btnPasLitDef: TPanel
                  Tag = 4
                  Left = 148
                  Top = 388
                  Width = 128
                  Height = 28
                  Cursor = crHandPoint
                  Hint = 
                    'Restore literature C and k (zeta = 0.76) for the current arm'
                  BevelOuter = bvNone
                  Caption = 'Lit. default'
                  Color = 8023636
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 16
                  OnClick = btnPasLitDefClick
                end
                object btnPasCodman: TPanel
                  Tag = 2
                  Left = 12
                  Top = 422
                  Width = 128
                  Height = 28
                  Cursor = crHandPoint
                  Hint = 
                    'Slow relaxed pendulum demo: k = 2.0 N m/rad, zeta = 0.15 (applie' +
                    's live during a run)'
                  BevelOuter = bvNone
                  Caption = 'Codman (k=2)'
                  Color = 8096000
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 17
                  OnClick = btnPasCodmanClick
                end
                object btnPasCritDamp: TPanel
                  Tag = 2
                  Left = 148
                  Top = 422
                  Width = 128
                  Height = 28
                  Cursor = crHandPoint
                  Hint = 
                    'Set C for critical damping (zeta = 1.0) at current k so passive ' +
                    'frontal stays >= 0 deg with zero undershoot (applies live)'
                  BevelOuter = bvNone
                  Caption = 'Crit. damp (z=1)'
                  Color = 5346326
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 18
                  OnClick = btnPasCritDampClick
                end
                object btnPasExpDemo: TPanel
                  Tag = 6
                  Left = 12
                  Top = 456
                  Width = 264
                  Height = 28
                  Cursor = crHandPoint
                  Hint = 
                    'Exponential frontal drop from 90 deg (C = 3.5, k1 = 10, k2 = 20,' +
                    ' theta_lim = -5 deg): smooth rising passive torque matching lit'
                  BevelOuter = bvNone
                  Caption = 'Exp. frontal drop demo (90 deg, C=3.5)'
                  Color = 31989
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 19
                  OnClick = btnPasExpDemoClick
                end
              end
            end
          end
          object gpPassive: TGridPanel
            Left = 318
            Top = 0
            Width = 620
            Height = 544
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
                Control = chtPasTorque
                Row = 1
              end
              item
                Column = 0
                Control = pnlIdent
                Row = 2
              end>
            ParentBackground = False
            RowCollection = <
              item
                Value = 38.000000000000000000
              end
              item
                Value = 35.000000000000000000
              end
              item
                Value = 27.000000000000000000
              end>
            TabOrder = 1
            ExplicitWidth = 618
            ExplicitHeight = 536
            object chtPassive: TChart
              Left = 0
              Top = 0
              Width = 620
              Height = 207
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
                'Passive movement test: joint angle after release (active tau = 0)')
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              OnDblClick = ChartDblClick
              ExplicitWidth = 618
              ExplicitHeight = 204
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serPasSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'Sagittal (flexion/extension)'
                LinePen.Color = 12608789
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPasFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'Frontal (abduction/adduction)'
                LinePen.Color = 3308846
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtPasTorque: TChart
              Left = 0
              Top = 207
              Width = 620
              Height = 190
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
                'Passive joint torque (damping + elastic/exponential resistance)')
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
              LeftAxis.Title.Caption = 'tau_pas (N m)'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serPasTauSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'Passive torque sagittal (N m)'
                LinePen.Color = 12608789
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPasTauFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'Passive torque frontal (N m)'
                LinePen.Color = 3308846
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object pnlIdent: TPanel
              Left = 0
              Top = 397
              Width = 620
              Height = 147
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              Padding.Top = 28
              ParentBackground = False
              TabOrder = 2
              ExplicitTop = 391
              ExplicitWidth = 618
              ExplicitHeight = 145
              object lblIdentHead: TLabel
                Left = 8
                Top = 6
                Width = 313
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
                Width = 620
                Height = 200
                Align = alClient
                BevelOuter = bvNone
                Color = clWhite
                Padding.Left = 6
                Padding.Right = 6
                Padding.Bottom = 6
                ParentBackground = False
                TabOrder = 0
                ExplicitWidth = 618
                ExplicitHeight = 197
                object lvIdent: TListView
                  Left = 6
                  Top = 0
                  Width = 608
                  Height = 194
                  Hint = 'Every iteration of the passive identification'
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
                Tag = 10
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
                object cardRunStrip: TPanel
                  Tag = 30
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
                end
                object btnRunSag: TPanel
                  Tag = 1
                  Left = 12
                  Top = 34
                  Width = 84
                  Height = 32
                  Cursor = crHandPoint
                  Hint = 'Flexion/extension with the sagittal gains'
                  BevelOuter = bvNone
                  Caption = 'Sagittal'
                  Color = 15042590
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 1
                  OnClick = btnRunSagClick
                end
                object btnRunFro: TPanel
                  Tag = 2
                  Left = 102
                  Top = 34
                  Width = 84
                  Height = 32
                  Cursor = crHandPoint
                  Hint = 'Abduction/adduction with the frontal gains'
                  BevelOuter = bvNone
                  Caption = 'Frontal'
                  Color = 8096000
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 2
                  OnClick = btnRunFroClick
                end
                object btnRunBoth: TPanel
                  Tag = 5
                  Left = 192
                  Top = 34
                  Width = 84
                  Height = 32
                  Cursor = crHandPoint
                  Hint = 'Both planes (also fills the 3D view)'
                  BevelOuter = bvNone
                  Caption = 'Sag-Front'
                  Color = 11150478
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 3
                  OnClick = btnRunBothClick
                end
              end
              object cardRef: TPanel
                Tag = 12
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
                object lblAmpSag: TLabel
                  Left = 12
                  Top = 98
                  Width = 111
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
                object lblAmpFro: TLabel
                  Left = 12
                  Top = 124
                  Width = 119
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
                object lblPhaseFro: TLabel
                  Left = 12
                  Top = 150
                  Width = 94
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
                object lblFreqSag: TLabel
                  Left = 12
                  Top = 176
                  Width = 82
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
                object lblFreqFro: TLabel
                  Left = 12
                  Top = 202
                  Width = 90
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
                object lblStartSag: TLabel
                  Left = 12
                  Top = 228
                  Width = 79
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
                object lblStartFro: TLabel
                  Left = 12
                  Top = 254
                  Width = 87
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
                object lblPeakVel: TLabel
                  Left = 12
                  Top = 280
                  Width = 249
                  Height = 13
                  Caption = 'Peak speed: sagittal 47.1 deg/s, frontal 15.7 deg/s'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -11
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                end
                object cardRefStrip: TPanel
                  Tag = 32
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
                    'Centered sym. (-A..+A, stop -10.5 deg)'
                    'Shifted 1-cos (0..2A, ISS-116)')
                  ParentBackground = False
                  ParentColor = False
                  ParentFont = False
                  TabOrder = 1
                  OnClick = rgFroRefModeClick
                end
                object edtAmpSag: TEdit
                  Left = 176
                  Top = 94
                  Width = 100
                  Height = 23
                  Hint = 
                    'r = A sin(2 pi f_sag t), |A| <= 180 deg, live editable (AAOS ext' +
                    'ension warning below -60 deg)'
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
                  TabOrder = 2
                  Text = '30'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtAmpFro: TEdit
                  Left = 176
                  Top = 120
                  Width = 100
                  Height = 23
                  Hint = 
                    'r = A sin(2 pi f_fro t + phi), symmetric [-A, +A]; 0 < A <= 10.5' +
                    ' deg (trunk contact at -10.5 deg), live editable'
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
                  TabOrder = 3
                  Text = '10'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtPhaseFro: TEdit
                  Left = 176
                  Top = 146
                  Width = 100
                  Height = 23
                  Hint = 
                    'Frontal phase shift phi in r = A sin(2 pi f_fro t + phi): 90 deg' +
                    ' = cos (closed Lissajous), 0 deg = sin (open), live editable'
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
                  TabOrder = 4
                  Text = '90'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtFreqSag: TEdit
                  Left = 176
                  Top = 172
                  Width = 100
                  Height = 23
                  Hint = 
                    'Sagittal reference frequency (Hz, live editable, phase continuou' +
                    's)'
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
                  TabOrder = 5
                  Text = '0.25'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtFreqFro: TEdit
                  Left = 176
                  Top = 198
                  Width = 100
                  Height = 23
                  Hint = 
                    'Frontal reference frequency (Hz, live editable, phase continuous' +
                    ')'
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
                  TabOrder = 6
                  Text = '0.25'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtStartSag: TEdit
                  Left = 176
                  Top = 224
                  Width = 100
                  Height = 23
                  Hint = 
                    'Initial sagittal angle for active tracking (batch and live), AAO' +
                    'S ROM: -60 to 180 deg'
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
                  TabOrder = 7
                  Text = '0'
                  OnChange = InputChanged
                end
                object edtStartFro: TEdit
                  Left = 176
                  Top = 250
                  Width = 100
                  Height = 23
                  Hint = 
                    'Initial frontal angle for active tracking (default 0 deg so acti' +
                    've starts at (0, 0)), ROM: -10.5 to 180 deg'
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
                  TabOrder = 8
                  Text = '0'
                  OnChange = InputChanged
                end
              end
              object cardGains: TPanel
                Tag = 12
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
                object lblGainHead: TLabel
                  Left = 100
                  Top = 32
                  Width = 105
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
                  Width = 34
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
                object lblKi: TLabel
                  Left = 12
                  Top = 84
                  Width = 30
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
                object lblKd: TLabel
                  Left = 12
                  Top = 112
                  Width = 34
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
                object cardGainsStrip: TPanel
                  Tag = 32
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
                end
                object edtKpSag: TEdit
                  Left = 100
                  Top = 52
                  Width = 84
                  Height = 23
                  Hint = 'Kp sagittal (N m/deg, live editable)'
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
                  Hint = 'Kp frontal (N m/deg, live editable)'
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
                  TabOrder = 2
                  Text = '10'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtKiSag: TEdit
                  Left = 100
                  Top = 80
                  Width = 84
                  Height = 23
                  Hint = 'Ki sagittal (N m/(deg s), live editable)'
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
                  Hint = 'Ki frontal (N m/(deg s), live editable)'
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
                  TabOrder = 4
                  Text = '5'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object edtKdSag: TEdit
                  Left = 100
                  Top = 108
                  Width = 84
                  Height = 23
                  Hint = 'Kd sagittal (N m s/deg, live editable)'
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
                  Hint = 'Kd frontal (N m s/deg, live editable)'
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
                  TabOrder = 6
                  Text = '1'
                  OnChange = InputChanged
                  OnExit = LiveParamExit
                  OnKeyDown = LiveParamKeyDown
                end
                object btnGrid: TPanel
                  Tag = 6
                  Left = 12
                  Top = 140
                  Width = 172
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 
                    'Simulate a grid of gains and take the lowest peak torque with RM' +
                    'SE < 0.75 deg'
                  BevelOuter = bvNone
                  Caption = 'Grid search (Problem 3)'
                  Color = 31989
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 7
                  OnClick = btnGridClick
                end
                object btnDefaults: TPanel
                  Tag = 4
                  Left = 192
                  Top = 140
                  Width = 84
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Gains found by the grid search'
                  BevelOuter = bvNone
                  Caption = 'Defaults'
                  Color = 8023636
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 8
                  OnClick = btnDefaultsClick
                end
              end
              object cardPerf: TPanel
                Tag = 16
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
                object lblPerfHead: TLabel
                  Left = 100
                  Top = 32
                  Width = 105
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
                  Width = 61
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
                object lblPRMSESet: TLabel
                  Left = 12
                  Top = 82
                  Width = 69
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
                object lblPTs: TLabel
                  Left = 12
                  Top = 108
                  Width = 25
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
                object lblPTau: TLabel
                  Left = 12
                  Top = 134
                  Width = 82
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
                object lblPTauRms: TLabel
                  Left = 12
                  Top = 160
                  Width = 78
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
                object cardPerfStrip: TPanel
                  Tag = 36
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
                end
                object edtPRMSESag: TEdit
                  Left = 100
                  Top = 52
                  Width = 84
                  Height = 23
                  Hint = 'RMSE (deg) sagittal'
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
                  TabOrder = 1
                end
                object edtPRMSEFro: TEdit
                  Left = 192
                  Top = 52
                  Width = 84
                  Height = 23
                  Hint = 'RMSE (deg) frontal'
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
                  TabOrder = 2
                end
                object edtPRMSESetSag: TEdit
                  Left = 100
                  Top = 78
                  Width = 84
                  Height = 23
                  Hint = 'RMSE after ts sagittal'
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
                  TabOrder = 3
                end
                object edtPRMSESetFro: TEdit
                  Left = 192
                  Top = 78
                  Width = 84
                  Height = 23
                  Hint = 'RMSE after ts frontal'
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
                  TabOrder = 4
                end
                object edtPTsSag: TEdit
                  Left = 100
                  Top = 104
                  Width = 84
                  Height = 23
                  Hint = 'ts (s) sagittal'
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
                  TabOrder = 5
                end
                object edtPTsFro: TEdit
                  Left = 192
                  Top = 104
                  Width = 84
                  Height = 23
                  Hint = 'ts (s) frontal'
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
                  TabOrder = 6
                end
                object edtPTauSag: TEdit
                  Left = 100
                  Top = 130
                  Width = 84
                  Height = 23
                  Hint = 'max |tau| (N m) sagittal'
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
                  TabOrder = 7
                end
                object edtPTauFro: TEdit
                  Left = 192
                  Top = 130
                  Width = 84
                  Height = 23
                  Hint = 'max |tau| (N m) frontal'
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
                  TabOrder = 8
                end
                object edtPTauRmsSag: TEdit
                  Left = 100
                  Top = 156
                  Width = 84
                  Height = 23
                  Hint = 'RMS tau (N m) sagittal'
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
                  TabOrder = 9
                end
                object edtPTauRmsFro: TEdit
                  Left = 192
                  Top = 156
                  Width = 84
                  Height = 23
                  Hint = 'RMS tau (N m) frontal'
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
                  TabOrder = 10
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serFlexTarget: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Target'
                LinePen.Color = 2631878
                LinePen.Style = psDash
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serFlexReal: TFastLineSeries
                SeriesColor = 12608789
                Title = 'Realized'
                LinePen.Color = 12608789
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serAbdTarget: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Target'
                LinePen.Color = 2631878
                LinePen.Style = psDash
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAbdReal: TFastLineSeries
                SeriesColor = 3308846
                Title = 'Realized'
                LinePen.Color = 3308846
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 2
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serTauSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'tau sagittal'
                LinePen.Color = 12608789
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTauFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'tau frontal'
                LinePen.Color = 3308846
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 3
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serErrSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'error sagittal'
                LinePen.Color = 12608789
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serErrFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'error frontal'
                LinePen.Color = 3308846
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serRmseSag: TFastLineSeries
                SeriesColor = 10099562
                Title = 'running RMSE sagittal'
                LinePen.Color = 10099562
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serRmseFro: TFastLineSeries
                SeriesColor = 27887
                Title = 'running RMSE frontal'
                LinePen.Color = 27887
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serBandUp: TFastLineSeries
                SeriesColor = 10260600
                Title = '+ settling band'
                LinePen.Color = 10260600
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serBandLo: TFastLineSeries
                SeriesColor = 10260600
                Title = '- settling band'
                LinePen.Color = 10260600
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
                Tag = 10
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
                object lblFreqList: TLabel
                  Left = 12
                  Top = 34
                  Width = 210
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
                object cardSweepStrip: TPanel
                  Tag = 30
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
                end
                object edtFreqList: TEdit
                  Left = 12
                  Top = 52
                  Width = 264
                  Height = 23
                  Hint = 'Reference frequencies of the sweep'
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
                  TabOrder = 1
                  Text = '0.1, 0.25, 0.5, 1.0'
                  OnChange = InputChanged
                end
                object btnSweep: TPanel
                  Tag = 8
                  Left = 12
                  Top = 82
                  Width = 264
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Track every frequency with the gains of the PID tab'
                  BevelOuter = bvNone
                  Caption = 'Run speed sweep (both planes)'
                  Color = 11225401
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 2
                  OnClick = btnSweepClick
                end
              end
              object cardAdaptSet: TPanel
                Tag = 12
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
                object lblAdFreq: TLabel
                  Left = 12
                  Top = 98
                  Width = 102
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
                object lblAdTime: TLabel
                  Left = 12
                  Top = 124
                  Width = 64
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
                object lblEtaKp: TLabel
                  Left = 12
                  Top = 150
                  Width = 33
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
                object lblEtaKi: TLabel
                  Left = 12
                  Top = 176
                  Width = 29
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
                object lblEtaKd: TLabel
                  Left = 12
                  Top = 202
                  Width = 33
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
                object lblKpMax: TLabel
                  Left = 12
                  Top = 228
                  Width = 39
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
                object lblKiMax: TLabel
                  Left = 12
                  Top = 254
                  Width = 35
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
                object lblKdMax: TLabel
                  Left = 12
                  Top = 280
                  Width = 39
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
                object lblStopRMSE: TLabel
                  Left = 12
                  Top = 306
                  Width = 140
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
                object cardAdaptSetStrip: TPanel
                  Tag = 32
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
                object edtAdFreq: TEdit
                  Left = 176
                  Top = 94
                  Width = 100
                  Height = 23
                  Hint = 'Movement speed used for the adaptation'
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
                  TabOrder = 2
                  Text = '1.0'
                  OnChange = InputChanged
                end
                object edtAdTime: TEdit
                  Left = 176
                  Top = 120
                  Width = 100
                  Height = 23
                  Hint = 'Length of the adaptation run'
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
                  TabOrder = 3
                  Text = '20'
                  OnChange = InputChanged
                end
                object edtEtaKp: TEdit
                  Left = 176
                  Top = 146
                  Width = 100
                  Height = 23
                  Hint = 'Learning rate of Kp'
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
                  TabOrder = 4
                  Text = '5'
                  OnChange = InputChanged
                end
                object edtEtaKi: TEdit
                  Left = 176
                  Top = 172
                  Width = 100
                  Height = 23
                  Hint = 'Learning rate of Ki'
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
                  TabOrder = 5
                  Text = '5'
                  OnChange = InputChanged
                end
                object edtEtaKd: TEdit
                  Left = 176
                  Top = 198
                  Width = 100
                  Height = 23
                  Hint = 'Learning rate of Kd'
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
                  TabOrder = 6
                  Text = '0.05'
                  OnChange = InputChanged
                end
                object edtKpMax: TEdit
                  Left = 176
                  Top = 224
                  Width = 100
                  Height = 23
                  Hint = 'Upper bound of Kp (ISS-066)'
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
                  TabOrder = 7
                  Text = '60'
                  OnChange = InputChanged
                end
                object edtKiMax: TEdit
                  Left = 176
                  Top = 250
                  Width = 100
                  Height = 23
                  Hint = 'Upper bound of Ki'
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
                  TabOrder = 8
                  Text = '80'
                  OnChange = InputChanged
                end
                object edtKdMax: TEdit
                  Left = 176
                  Top = 276
                  Width = 100
                  Height = 23
                  Hint = 'Upper bound of Kd'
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
                  TabOrder = 9
                  Text = '3'
                  OnChange = InputChanged
                end
                object edtStopRMSE: TEdit
                  Left = 176
                  Top = 302
                  Width = 100
                  Height = 23
                  Hint = 'Stop adapting when a cycle RMSE is below this'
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
                  TabOrder = 10
                  Text = '0'
                  OnChange = InputChanged
                end
              end
              object cardAdaptRun: TPanel
                Tag = 10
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
                object cardAdaptRunStrip: TPanel
                  Tag = 30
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
                end
                object btnAdaptSag: TPanel
                  Tag = 1
                  Left = 12
                  Top = 34
                  Width = 128
                  Height = 32
                  Cursor = crHandPoint
                  Hint = 'Start from the sagittal gains of the PID tab'
                  BevelOuter = bvNone
                  Caption = 'Adapt sagittal'
                  Color = 15042590
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 1
                  OnClick = btnAdaptSagClick
                end
                object btnAdaptFro: TPanel
                  Tag = 2
                  Left = 148
                  Top = 34
                  Width = 128
                  Height = 32
                  Cursor = crHandPoint
                  Hint = 'Start from the frontal gains of the PID tab'
                  BevelOuter = bvNone
                  Caption = 'Adapt frontal'
                  Color = 8096000
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 2
                  OnClick = btnAdaptFroClick
                end
                object btnUseAdapted: TPanel
                  Tag = 6
                  Left = 12
                  Top = 74
                  Width = 264
                  Height = 30
                  Cursor = crHandPoint
                  Hint = 'Write the last adapted gains into the PID gain edits'
                  BevelOuter = bvNone
                  Caption = 'Copy adapted gains to the PID tab'
                  Color = 31989
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = clWhite
                  Font.Height = -12
                  Font.Name = 'Segoe UI'
                  Font.Style = [fsBold]
                  ParentBackground = False
                  ParentFont = False
                  ParentShowHint = False
                  ShowHint = True
                  TabOrder = 3
                  OnClick = btnUseAdaptedClick
                end
              end
              object cardAdaptRes: TPanel
                Tag = 14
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
                object lblAdKp: TLabel
                  Left = 12
                  Top = 38
                  Width = 37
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
                object lblAdKi: TLabel
                  Left = 12
                  Top = 64
                  Width = 33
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
                object lblAdKd: TLabel
                  Left = 12
                  Top = 90
                  Width = 37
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
                object lblAdFirst: TLabel
                  Left = 12
                  Top = 116
                  Width = 116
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
                object lblAdLast: TLabel
                  Left = 12
                  Top = 142
                  Width = 115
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
                object cardAdaptResStrip: TPanel
                  Tag = 34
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
                end
                object edtAdKp: TEdit
                  Left = 176
                  Top = 34
                  Width = 100
                  Height = 23
                  Hint = 'Kp after the adaptation'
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
                  TabOrder = 1
                end
                object edtAdKi: TEdit
                  Left = 176
                  Top = 60
                  Width = 100
                  Height = 23
                  Hint = 'Ki after the adaptation'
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
                  TabOrder = 2
                end
                object edtAdKd: TEdit
                  Left = 176
                  Top = 86
                  Width = 100
                  Height = 23
                  Hint = 'Kd after the adaptation'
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
                  TabOrder = 3
                end
                object edtAdFirst: TEdit
                  Left = 176
                  Top = 112
                  Width = 100
                  Height = 23
                  Hint = 'RMSE of the first reference cycle'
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
                  TabOrder = 4
                end
                object edtAdLast: TEdit
                  Left = 176
                  Top = 138
                  Width = 100
                  Height = 23
                  Hint = 'RMSE of the last reference cycle'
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
                  TabOrder = 5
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serSweepSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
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
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serSweepLimit: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Criterion 0.75 deg'
                LinePen.Color = 2631878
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
                'RMSE of every reference cycle (adaptation run or real-time run)')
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serCycleSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Cycle RMSE sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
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
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serCycleLimit: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Criterion 0.75 deg'
                LinePen.Color = 2631878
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 2
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serGainKpSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Kp sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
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
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKdSag: TLineSeries
                SeriesColor = 9405184
                Title = 'Kd sagittal (right axis)'
                VertAxis = aRightAxis
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKpFro: TLineSeries
                SeriesColor = 2121243
                Title = 'Kp frontal'
                Brush.BackColor = clDefault
                LinePen.Style = psDash
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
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
                LinePen.Style = psDash
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.Visible = True
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serGainKdFro: TLineSeries
                SeriesColor = 10099562
                Title = 'Kd frontal (right axis)'
                VertAxis = aRightAxis
                Brush.BackColor = clDefault
                LinePen.Style = psDash
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.Visible = True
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 3
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serAdTargetSag: TFastLineSeries
                SeriesColor = 2631878
                Title = 'Target sagittal'
                LinePen.Color = 2631878
                LinePen.Style = psDash
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAdRealSag: TFastLineSeries
                SeriesColor = 12608789
                Title = 'Realized sagittal'
                LinePen.Color = 12608789
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAdTargetFro: TFastLineSeries
                SeriesColor = 27887
                Title = 'Target frontal'
                LinePen.Color = 27887
                LinePen.Style = psDash
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serAdRealFro: TFastLineSeries
                SeriesColor = 3308846
                Title = 'Realized frontal'
                LinePen.Color = 3308846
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
                Tag = 15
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
                object lblViewHelp: TLabel
                  Left = 12
                  Top = 34
                  Width = 264
                  Height = 190
                  AutoSize = False
                  Caption = 
                    'Transversal phase angle: flexion against abduction drawn in real' +
                    ' time alongside the 3D arm (both Start active and Replay batch r' +
                    'un). The orange dot marks the current 3D arm pose. Active runs s' +
                    'tart at (0, 0); centered mode uses [-10, +10] deg (stop -10.5 de' +
                    'g).'
                  Font.Charset = DEFAULT_CHARSET
                  Font.Color = 3682854
                  Font.Height = -11
                  Font.Name = 'Segoe UI'
                  Font.Style = []
                  ParentFont = False
                  Transparent = True
                  WordWrap = True
                end
                object cardViewHelpStrip: TPanel
                  Tag = 35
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 0
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serPhaseTarget: TLineSeries
                SeriesColor = 2631878
                Title = 'Target'
                Brush.BackColor = clDefault
                LinePen.Style = psDash
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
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
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPhaseNow: TLineSeries
                SeriesColor = 20966
                Title = 'Current arm (3D)'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
                Pointer.Visible = True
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
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serPPSag: TLineSeries
                SeriesColor = 12608789
                Title = 'Sagittal'
                Brush.BackColor = clDefault
                LinePen.Width = 2
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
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
                Pointer.InflateMargins = True
                Pointer.Style = psCircle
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
      Tag = 13
      AlignWithMargins = True
      Left = 0
      Top = 584
      Width = 946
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
      Padding.Right = 8
      Padding.Bottom = 8
      ParentBackground = False
      ShowCaption = False
      TabOrder = 1
      ExplicitTop = 576
      ExplicitWidth = 944
      object cardLogStrip: TPanel
        Tag = 33
        Left = 8
        Top = 0
        Width = 930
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
        ExplicitWidth = 928
      end
      object redLog: TRichEdit
        AlignWithMargins = True
        Left = 8
        Top = 32
        Width = 930
        Height = 78
        Margins.Left = 0
        Margins.Top = 6
        Margins.Right = 0
        Margins.Bottom = 0
        Align = alClient
        BorderStyle = bsNone
        Color = 15924223
        Font.Charset = ANSI_CHARSET
        Font.Color = 3682854
        Font.Height = -11
        Font.Name = 'Consolas'
        Font.Style = []
        ParentFont = False
        ReadOnly = True
        ScrollBars = ssVertical
        TabOrder = 1
        ExplicitWidth = 928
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
    ExplicitTop = 772
    ExplicitWidth = 1438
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

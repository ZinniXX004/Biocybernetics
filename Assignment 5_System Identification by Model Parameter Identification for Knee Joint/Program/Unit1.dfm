object Form1: TForm1
  Left = 0
  Top = 0
  Caption = 
    'Jeremia Christ Immanuel Manalu - 5023231017 - Knee Joint Model P' +
    'arameter Identification (LSE, RK4, OpenGL)'
  ClientHeight = 880
  ClientWidth = 1400
  Color = 16117996
  Constraints.MinHeight = 760
  Constraints.MinWidth = 1200
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  KeyPreview = True
  Position = poScreenCenter
  WindowState = wsMaximized
  ShowHint = True
  OnCreate = FormCreate
  OnDestroy = FormDestroy
  OnKeyDown = FormKeyDown
  TextHeight = 15
  object pnlHeader: TPanel
    Tag = 11
    Left = 0
    Top = 0
    Width = 1400
    Height = 64
    Align = alTop
    BevelOuter = bvNone
    Caption = 'Header'
    Color = 10569485
    ParentBackground = False
    ShowCaption = False
    TabOrder = 0
    object lblTitle: TLabel
      Left = 18
      Top = 6
      Width = 620
      Height = 27
      Caption = 'Knee Joint Model Parameter Identification (Least Squared Error)'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -20
      Font.Name = 'Segoe UI Semibold'
      Font.Style = []
      ParentFont = False
      Transparent = True
    end
    object lblSubtitle: TLabel
      Left = 18
      Top = 40
      Width = 520
      Height = 15
      Caption = 
        'Jeremia Christ Immanuel Manalu (5023231017), Biocybernetics Clas' +
        's Q, Assignment 5'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentFont = False
      Transparent = True
    end
    object btnReference: TPanel
      Tag = 17
      Left = 654
      Top = 14
      Width = 160
      Height = 36
      Cursor = crHandPoint
      Hint = 'Figures of the problem sheet and the lectures behind the active tab (F2)'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Reference figures (F2)'
      Color = 11613534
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
      OnClick = btnReferenceClick
    end
    object btnEquations: TPanel
      Tag = 5
      Left = 822
      Top = 14
      Width = 120
      Height = 36
      Cursor = crHandPoint
      Hint = 'Show the equations and derivations used by the program'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Equations (F1)'
      Color = 12608789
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
    end
    object btnExportCSV: TPanel
      Tag = 2
      Left = 950
      Top = 14
      Width = 110
      Height = 36
      Cursor = crHandPoint
      Hint = 
        'Save the curves of the active tab (CSV) and the result text (TXT' +
        ')'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Export CSV'
      Color = 12608789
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
      OnClick = btnExportCSVClick
    end
    object btnExportPNG: TPanel
      Tag = 2
      Left = 1068
      Top = 14
      Width = 110
      Height = 36
      Cursor = crHandPoint
      Hint = 'Save the charts of the active tab as an image'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'Export PNG'
      Color = 12608789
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
      OnClick = btnExportPNGClick
    end
    object btnClear: TPanel
      Tag = 7
      Left = 1186
      Top = 14
      Width = 90
      Height = 36
      Cursor = crHandPoint
      Hint = 'Clear every chart, result and message (the inputs stay)'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'CLEAR'
      Color = 12608789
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
      OnClick = btnClearClick
    end
    object btnExit: TPanel
      Tag = 3
      Left = 1284
      Top = 14
      Width = 100
      Height = 36
      Cursor = crHandPoint
      Hint = 'Close the program'
      Anchors = [akTop, akRight]
      BevelOuter = bvNone
      Caption = 'EXIT'
      Color = 12608789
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
      OnClick = btnExitClick
    end
  end
  object StatusBar1: TStatusBar
    Left = 0
    Top = 860
    Width = 1400
    Height = 20
    Panels = <
      item
        Width = 1000
      end
      item
        Width = 50
      end>
  end
  object cardView: TPanel
    Tag = 14
    AlignWithMargins = True
    Left = 950
    Top = 70
    Width = 420
    Height = 784
    Margins.Left = 0
    Margins.Top = 6
    Margins.Right = 6
    Margins.Bottom = 6
    Align = alRight
    BevelOuter = bvNone
    Caption = '3D knee model (OpenGL), shown on every tab'
    Color = 16578805
    Constraints.MinWidth = 300
    Padding.Left = 4
    Padding.Top = 28
    Padding.Right = 4
    Padding.Bottom = 4
    ParentBackground = False
    ShowCaption = False
    TabOrder = 1
    object pnlGL: TPanel
      Tag = 20
      Left = 4
      Top = 28
      Width = 436
      Height = 458
      Cursor = crSizeAll
      Hint = 
        'Left drag: orbit the camera (yaw and pitch), wheel: distance, do' +
        'uble click: default view. Only the knee angle moves.'
      Align = alClient
      BevelOuter = bvNone
      Caption = 'OpenGL view of the knee pendulum test'
      Color = 3682854
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentBackground = False
      ParentFont = False
      ParentShowHint = False
      ShowHint = True
      TabOrder = 0
      OnDblClick = pnlGLDblClick
      OnMouseDown = pnlGLMouseDown
      OnMouseMove = pnlGLMouseMove
      OnMouseUp = pnlGLMouseUp
      OnResize = pnlGLResize
    end
    object lblLegend3D: TLabel
      Left = 4
      Top = 486
      Width = 436
      Height = 34
      Align = alBottom
      AutoSize = False
      Caption = 
        'Blue: model   orange (transparent): measured   yellow: theta   r' +
        'ed: centre of mass and m g   purple: tau_p (arrow = direction)'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = 3682854
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentFont = False
      Transparent = True
      WordWrap = True
    end
    object pnlAnim: TPanel
      Left = 4
      Top = 526
      Width = 436
      Height = 74
      Align = alBottom
      BevelOuter = bvNone
      Color = 16578805
      ParentBackground = False
      TabOrder = 1
      object btnPlay: TPanel
        Tag = 1
        Left = 4
        Top = 4
        Width = 70
        Height = 26
        Cursor = crHandPoint
        Hint = 'Play the last simulated swing in real time (Stop ends it)'
        BevelOuter = bvNone
        Caption = 'Play'
        Color = 12608789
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
        OnClick = btnPlayClick
      end
      object tbAnim: TTrackBar
        Left = 80
        Top = 2
        Width = 350
        Height = 30
        Hint = 'Time of the 3D picture (sample)'
        Anchors = [akLeft, akTop, akRight]
        Max = 255
        ParentShowHint = False
        ShowHint = True
        TabOrder = 1
        TickStyle = tsNone
        OnChange = tbAnimChange
      end
      object chkGhost: TCheckBox
        Left = 6
        Top = 34
        Width = 150
        Height = 17
        Hint = 'Transparent orange leg at the measured angle of the data file'
        Caption = 'Show measured angle'
        Checked = True
        Color = 16578805
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentColor = False
        ParentFont = False
        ParentShowHint = False
        ShowHint = True
        State = cbChecked
        TabOrder = 2
        OnClick = chkGhostClick
      end
      object chkSlow: TCheckBox
        Left = 170
        Top = 34
        Width = 150
        Height = 17
        Hint = 'Play the last swing at a quarter of the real speed'
        Caption = 'Slow playback x0.25'
        Color = 16578805
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentColor = False
        ParentFont = False
        ParentShowHint = False
        ShowHint = True
        TabOrder = 3
      end
      object lblAnim: TLabel
        Left = 6
        Top = 54
        Width = 424
        Height = 15
        Caption = 't = 0.000 s'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = [fsBold]
        ParentFont = False
        Transparent = True
      end
    end
    object pnlCam: TPanel
      Left = 4
      Top = 600
      Width = 412
      Height = 86
      Align = alBottom
      BevelOuter = bvNone
      Color = 16578805
      ParentBackground = False
      TabOrder = 2
      object lblYaw: TLabel
        Left = 6
        Top = 7
        Width = 92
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
        Left = 100
        Top = 2
        Width = 172
        Height = 26
        Hint = 'Camera rotation about the vertical y axis (deg)'
        Anchors = [akLeft, akTop, akRight]
        Max = 180
        Min = -180
        ParentShowHint = False
        Position = 25
        ShowHint = True
        TabOrder = 0
        TickStyle = tsNone
        OnChange = tbCameraChange
      end
      object lblYawVal: TLabel
        Left = 276
        Top = 7
        Width = 50
        Height = 15
        Anchors = [akTop, akRight]
        Caption = '25 deg'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        Transparent = True
      end
      object lblPitch: TLabel
        Left = 6
        Top = 33
        Width = 92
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
        Left = 100
        Top = 28
        Width = 172
        Height = 26
        Hint = 'Camera elevation: rotation about the horizontal x axis (deg)'
        Anchors = [akLeft, akTop, akRight]
        Max = 85
        Min = -5
        ParentShowHint = False
        Position = 12
        ShowHint = True
        TabOrder = 1
        TickStyle = tsNone
        OnChange = tbCameraChange
      end
      object lblPitchVal: TLabel
        Left = 276
        Top = 33
        Width = 50
        Height = 15
        Anchors = [akTop, akRight]
        Caption = '12 deg'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        Transparent = True
      end
      object lblZoom: TLabel
        Left = 6
        Top = 59
        Width = 92
        Height = 15
        Caption = 'Distance'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        Transparent = True
      end
      object tbZoom: TTrackBar
        Left = 100
        Top = 54
        Width = 172
        Height = 26
        Hint = 'Camera distance from the scene (0.1 m per step)'
        Anchors = [akLeft, akTop, akRight]
        Max = 50
        Min = 6
        ParentShowHint = False
        Position = 17
        ShowHint = True
        TabOrder = 2
        TickStyle = tsNone
        OnChange = tbCameraChange
      end
      object lblZoomVal: TLabel
        Left = 276
        Top = 59
        Width = 50
        Height = 15
        Anchors = [akTop, akRight]
        Caption = '1.7 m'
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentFont = False
        Transparent = True
      end
      object btnResetView: TPanel
        Tag = 4
        Left = 330
        Top = 4
        Width = 76
        Height = 26
        Cursor = crHandPoint
        Hint = 'Default camera: yaw 25 deg, pitch 12 deg, 1.7 m'
        Anchors = [akTop, akRight]
        BevelOuter = bvNone
        Caption = 'Reset view'
        Color = 12608789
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
        OnClick = btnResetViewClick
      end
      object chkLabels3D: TCheckBox
        Left = 334
        Top = 36
        Width = 72
        Height = 17
        Hint = 'Axis names, angles and torque values in the 3D view'
        Caption = 'Labels'
        Checked = True
        Color = 16578805
        Font.Charset = DEFAULT_CHARSET
        Font.Color = 3682854
        Font.Height = -12
        Font.Name = 'Segoe UI'
        Font.Style = []
        ParentColor = False
        ParentFont = False
        ParentShowHint = False
        ShowHint = True
        State = cbChecked
        TabOrder = 4
        OnClick = chkGhostClick
      end
    end
  end
  object splView: TSplitter
    Left = 945
    Top = 64
    Width = 5
    Height = 796
    Align = alRight
    AutoSnap = False
    Color = 16117996
    MinSize = 300
    ParentColor = False
    ResizeStyle = rsUpdate
  end
  object pnlWork: TPanel
    Left = 0
    Top = 64
    Width = 945
    Height = 796
    Align = alClient
    BevelOuter = bvNone
    Color = 16117996
    ParentBackground = False
    TabOrder = 2
    object pnlBottom: TPanel
      Left = 0
      Top = 666
      Width = 945
      Height = 130
      Align = alBottom
      BevelOuter = bvNone
      Color = 16117996
      ParentBackground = False
      TabOrder = 0
      object cardResult: TPanel
        Tag = 14
        AlignWithMargins = True
        Left = 6
        Top = 0
        Width = 690
        Height = 124
        Margins.Left = 6
        Margins.Top = 0
        Margins.Right = 3
        Margins.Bottom = 6
        Align = alLeft
        BevelOuter = bvNone
        Caption = 'Result (subject, parameters, J and RMSE)'
        Color = 16578805
        Padding.Left = 8
        Padding.Top = 30
        Padding.Right = 8
        Padding.Bottom = 4
        ParentBackground = False
        ShowCaption = False
        TabOrder = 0
        object redResult: TRichEdit
          Left = 8
          Top = 30
          Width = 400
          Height = 60
          Align = alClient
          BorderStyle = bsNone
          Color = 16578805
          Font.Charset = ANSI_CHARSET
          Font.Color = 3682854
          Font.Height = -11
          Font.Name = 'Consolas'
          Font.Style = []
          ParentFont = False
          PlainText = True
          ReadOnly = True
          ScrollBars = ssBoth
          TabOrder = 0
          WordWrap = False
        end
      end
      object cardLog: TPanel
        Tag = 13
        AlignWithMargins = True
        Left = 702
        Top = 0
        Width = 692
        Height = 124
        Margins.Left = 3
        Margins.Top = 0
        Margins.Right = 6
        Margins.Bottom = 6
        Align = alClient
        BevelOuter = bvNone
        Caption = 'Messages and warnings'
        Color = 15924223
        Padding.Left = 8
        Padding.Top = 30
        Padding.Right = 8
        Padding.Bottom = 4
        ParentBackground = False
        ShowCaption = False
        TabOrder = 1
        object redLog: TRichEdit
          Left = 8
          Top = 30
          Width = 400
          Height = 60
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
          TabOrder = 0
        end
      end
    end
    object pnlSide: TPanel
      Left = 0
      Top = 0
      Width = 346
      Height = 666
      Align = alLeft
      BevelOuter = bvNone
      Color = 16117996
      Padding.Left = 6
      Padding.Top = 0
      Padding.Right = 0
      ParentBackground = False
      TabOrder = 1
      object cardRun: TPanel
        Tag = 10
        AlignWithMargins = True
        Left = 6
        Top = 6
        Width = 312
        Height = 132
        Margins.Left = 0
        Margins.Top = 0
        Margins.Right = 0
        Margins.Bottom = 6
        Align = alTop
        BevelOuter = bvNone
        Caption = 'Run (the 3D view and every chart follow it)'
        Color = 16578805
        ParentBackground = False
        ShowCaption = False
        TabOrder = 0
        object btnSimulate: TPanel
          Tag = 1
          Left = 8
          Top = 32
          Width = 96
          Height = 30
          Cursor = crHandPoint
          Hint = 
            'RK4 simulation with the values of the table, J and RMSE (no opti' +
            'misation)'
          BevelOuter = bvNone
          Caption = 'Simulate'
          Color = 12608789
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
          OnClick = btnSimulateClick
        end
        object btnIdentify: TPanel
          Tag = 1
          Left = 108
          Top = 32
          Width = 96
          Height = 30
          Cursor = crHandPoint
          Hint = 
            'Fast Least Squared Error identification of the ticked parameters' +
            ' (no animation)'
          BevelOuter = bvNone
          Caption = 'Identify'
          Color = 12608789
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
          OnClick = btnIdentifyClick
        end
        object btnStop: TPanel
          Tag = 8
          Left = 208
          Top = 32
          Width = 96
          Height = 30
          Cursor = crHandPoint
          Hint = 
            'Stop the fast identification (keeps the best parameters so far) ' +
            'or the playback'
          BevelOuter = bvNone
          Caption = 'Stop'
          Color = 12608789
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
          OnClick = btnStopClick
        end
        object btnRealTime: TPanel
          Tag = 9
          Left = 8
          Top = 68
          Width = 196
          Height = 32
          Cursor = crHandPoint
          Hint = 
            'Run the swing in real time on the 3D view and on the charts of b' +
            'oth tabs, pass after pass, until this button (then STOP) is pres' +
            'sed again. With the box below ticked, one LSE iteration is made ' +
            'after each pass.'
          BevelOuter = bvNone
          Caption = 'START REAL-TIME'
          Color = 12608789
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
          OnClick = btnRealTimeClick
        end
        object cbSpeed: TComboBox
          Left = 208
          Top = 72
          Width = 96
          Height = 23
          Hint = 'Speed of the real-time run: x1 = the 12 s of a trial take 12 s'
          Style = csDropDownList
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ItemIndex = 4
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          TabOrder = 4
          Text = 'x20'
          OnChange = cbSpeedChange
          Items.Strings = (
            'x1 (real time)'
            'x2'
            'x5'
            'x10'
            'x20'
            'x50'
            'x100')
        end
        object chkRTUpdate: TCheckBox
          Left = 10
          Top = 106
          Width = 296
          Height = 17
          Hint = 
            'Ticked: identification in real time (as in the earlier programs)' +
            '. Unticked: the same swing is repeated with the values of the ta' +
            'ble.'
          Caption = 'Update parameters after each pass (LSE)'
          Checked = True
          Color = 16578805
          Font.Charset = DEFAULT_CHARSET
          Font.Color = 3682854
          Font.Height = -12
          Font.Name = 'Segoe UI'
          Font.Style = []
          ParentColor = False
          ParentFont = False
          ParentShowHint = False
          ShowHint = True
          State = cbChecked
          TabOrder = 5
        end
      end
      object sbxIdSide: TScrollBox
        Left = 0
        Top = 144
        Width = 340
        Height = 380
        VertScrollBar.Tracking = True
        Align = alClient
        BorderStyle = bsNone
        Color = 16117996
        Padding.Left = 6
        Padding.Right = 6
        Padding.Bottom = 6
        ParentColor = False
        TabOrder = 1
        object cardData: TPanel
          Tag = 12
          AlignWithMargins = True
          Left = 6
          Top = 0
          Width = 312
          Height = 253
          Margins.Left = 0
          Margins.Top = 0
          Margins.Right = 0
          Margins.Bottom = 6
          Align = alTop
          BevelOuter = bvNone
          Caption = 'Data and trials'
          Color = 16578805
          ParentBackground = False
          ShowCaption = False
          TabOrder = 0
          object lblDataFile: TLabel
            Left = 8
            Top = 30
            Width = 296
            Height = 32
            AutoSize = False
            Caption = 
              'No data loaded. Load data reads the passive pendulum file (time ' +
              'in s, knee angle in deg).'
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentFont = False
            Transparent = True
            WordWrap = True
          end
          object rgTrial: TRadioGroup
            Left = 8
            Top = 64
            Width = 296
            Height = 58
            Caption = 'Trial used for J'
            Columns = 2
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ItemIndex = 0
            Items.Strings = (
              'Trial 1'
              'Trial 2'
              'Trial 3'
              'All three trials')
            ParentBackground = False
            ParentColor = False
            ParentFont = False
            TabOrder = 0
            OnClick = rgTrialClick
          end
          object vleData: TValueListEditor
            Left = 8
            Top = 126
            Width = 296
            Height = 85
            Hint = 
              'A trial starts at release + Release offset (0..100; 8 samples = ' +
              '0.375 s skips examiner-hand transient; 0 = full swing from t = 0)' +
              '. 256 samples = 12 s.'
            ParentShowHint = False
            ShowHint = True
            Strings.Strings = (
              'Samples per trial=256'
              'RK4 sub-steps per sample=4'
              'Release offset (samples)=8')
            TabOrder = 1
            TitleCaptions.Strings = (
              'Parameter'
              'Value')
            ColWidths = (
              170
              120)
          end
          object btnLoad: TPanel
            Tag = 6
            Left = 8
            Top = 215
            Width = 120
            Height = 30
            Cursor = crHandPoint
            Hint = 'Open a data file with two columns: time (s) and knee angle (deg)'
            BevelOuter = bvNone
            Caption = 'Load data'
            Color = 12608789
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
            OnClick = btnLoadClick
          end
          object lblEpochInfo: TLabel
            Left = 134
            Top = 214
            Width = 170
            Height = 32
            AutoSize = False
            Caption = '1 epoch = N x T (load data)'
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 10569485
            Font.Height = -11
            Font.Name = 'Segoe UI'
            Font.Style = [fsBold]
            ParentFont = False
            Transparent = True
            WordWrap = True
          end
        end
        object cardBody: TPanel
          Tag = 12
          AlignWithMargins = True
          Left = 6
          Top = 259
          Width = 312
          Height = 158
          Margins.Left = 0
          Margins.Top = 0
          Margins.Right = 0
          Margins.Bottom = 6
          Align = alTop
          BevelOuter = bvNone
          Caption = 'Subject (anthropometry of the foot and leg)'
          Color = 16578805
          ParentBackground = False
          ShowCaption = False
          TabOrder = 1
          object vleBody: TValueListEditor
            Left = 8
            Top = 32
            Width = 296
            Height = 85
            Hint = 
              'm = 0.061 BW, L = 0.246 BH, lc = 0.606 L, I = m (0.735 L)^2 (Win' +
              'ter, Equation 1.5)'
            ParentShowHint = False
            ShowHint = True
            Strings.Strings = (
              'Body weight BW (kg)=60'
              'Body height BH (cm)=170'
              'Gravity g (m/s^2)=9.81')
            TabOrder = 0
            TitleCaptions.Strings = (
              'Parameter'
              'Value')
            ColWidths = (
              170
              120)
          end
          object btnPresetDefault: TPanel
            Tag = 4
            Left = 8
            Top = 122
            Width = 146
            Height = 28
            Cursor = crHandPoint
            Hint = 'Default subject, as in the earlier student programs'
            BevelOuter = bvNone
            Caption = 'BW 60 kg, BH 170 cm'
            Color = 12608789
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
            OnClick = btnPresetDefaultClick
          end
          object btnPresetOwn: TPanel
            Tag = 4
            Left = 158
            Top = 122
            Width = 146
            Height = 28
            Cursor = crHandPoint
            Hint = 'My own body weight and height (case study)'
            BevelOuter = bvNone
            Caption = 'BW 74 kg, BH 171 cm'
            Color = 12608789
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
            OnClick = btnPresetOwnClick
          end
        end
        object cardParams: TPanel
          Tag = 12
          AlignWithMargins = True
          Left = 6
          Top = 423
          Width = 312
          Height = 336
          Margins.Left = 0
          Margins.Top = 0
          Margins.Right = 0
          Margins.Bottom = 6
          Align = alTop
          BevelOuter = bvNone
          Caption = 'Passive torque, Equation 1.4 (start values)'
          Color = 16578805
          ParentBackground = False
          ShowCaption = False
          TabOrder = 2
          object vleParams: TValueListEditor
            Left = 8
            Top = 32
            Width = 296
            Height = 169
            Hint = 
              'tau_p = -c theta'' + k1 exp(-k2 (theta - phi1)) + k3 exp(k4 (the' +
              'ta - phi2)), theta from the horizontal. k3 < 0 resists flexion. ' +
              'Identify writes the result back here.'
            ParentShowHint = False
            ShowHint = True
            Strings.Strings = (
              'c (N m s/rad)=0.5'
              'k1 (N m)=0.1'
              'k2 (1/rad)=5'
              'k3 (N m)=-1'
              'k4 (1/rad)=3'
              'phi1 (deg)=10'
              'phi2 (deg)=70')
            TabOrder = 0
            TitleCaptions.Strings = (
              'Parameter'
              'Value')
            ColWidths = (
              170
              120)
          end
          object lblIdentify: TLabel
            Left = 10
            Top = 206
            Width = 290
            Height = 15
            Caption = 'Identify (ticked parameters are optimised):'
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentFont = False
            Transparent = True
          end
          object chkIdC: TCheckBox
            Left = 10
            Top = 224
            Width = 70
            Height = 17
            Hint = 'Optimise c'
            Caption = 'c'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 1
          end
          object chkIdK1: TCheckBox
            Left = 82
            Top = 224
            Width = 70
            Height = 17
            Hint = 'Optimise k1'
            Caption = 'k1'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 2
          end
          object chkIdK2: TCheckBox
            Left = 154
            Top = 224
            Width = 70
            Height = 17
            Hint = 'Optimise k2'
            Caption = 'k2'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 3
          end
          object chkIdK3: TCheckBox
            Left = 226
            Top = 224
            Width = 70
            Height = 17
            Hint = 'Optimise k3'
            Caption = 'k3'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 4
          end
          object chkIdK4: TCheckBox
            Left = 10
            Top = 244
            Width = 70
            Height = 17
            Hint = 'Optimise k4'
            Caption = 'k4'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 5
          end
          object chkIdPhi1: TCheckBox
            Left = 82
            Top = 244
            Width = 70
            Height = 17
            Hint = 
              'phi1 cannot be identified together with k1: d theta/d phi1 = k1 ' +
              'k2 d theta/d k1 (Equation 2.6)'
            Caption = 'phi1'
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            TabOrder = 6
          end
          object chkIdPhi2: TCheckBox
            Left = 154
            Top = 244
            Width = 70
            Height = 17
            Hint = 
              'phi2 cannot be identified together with k3: d theta/d phi2 = -k3' +
              ' k4 d theta/d k3 (Equation 2.6)'
            Caption = 'phi2'
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            TabOrder = 7
          end
          object btnDefaults: TPanel
            Tag = 4
            Left = 8
            Top = 268
            Width = 296
            Height = 28
            Cursor = crHandPoint
            Hint = 
              'Start values c = 0.5, k1 = 0.1, k2 = 5, k3 = -1, k4 = 3, phi1 = ' +
              '10 deg, phi2 = 70 deg'
            BevelOuter = bvNone
            Caption = 'Default start values'
            Color = 12608789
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
          object btnSaveParams: TPanel
            Tag = 6
            Left = 8
            Top = 300
            Width = 146
            Height = 28
            Cursor = crHandPoint
            Hint = 
              'Save the seven values of the table (c, k1 to k4, phi1, phi2) and' +
              ' the subject to a text file'
            BevelOuter = bvNone
            Caption = 'Save parameters'
            Color = 12608789
            Font.Charset = DEFAULT_CHARSET
            Font.Color = clWhite
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = [fsBold]
            ParentBackground = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            TabOrder = 9
            OnClick = btnSaveParamsClick
          end
          object btnLoadParams: TPanel
            Tag = 6
            Left = 158
            Top = 300
            Width = 146
            Height = 28
            Cursor = crHandPoint
            Hint = 
              'Read c, k1 to k4, phi1 and phi2 (and the subject) from a paramet' +
              'er file into the table'
            BevelOuter = bvNone
            Caption = 'Load parameters'
            Color = 12608789
            Font.Charset = DEFAULT_CHARSET
            Font.Color = clWhite
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = [fsBold]
            ParentBackground = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            TabOrder = 10
            OnClick = btnLoadParamsClick
          end
        end
        object cardOpt: TPanel
          Tag = 12
          AlignWithMargins = True
          Left = 6
          Top = 765
          Width = 312
          Height = 294
          Margins.Left = 0
          Margins.Top = 0
          Margins.Right = 0
          Margins.Bottom = 6
          Align = alTop
          BevelOuter = bvNone
          Caption = 'Gradient descent, Equations 1.8 and 2.5'
          Color = 16578805
          ParentBackground = False
          ShowCaption = False
          TabOrder = 3
          object vleOpt: TValueListEditor
            Left = 8
            Top = 32
            Width = 296
            Height = 172
            Hint = 
              'Training goal is Target RMSE (deg); 0 disables target stop. Iter' +
              'ations are locked (no cap): solver stops automatically only when' +
              ' Target RMSE is reached, or manually via Stop. mu(k) = mu0 / (1 ' +
              '+ k / tau).'
            ParentShowHint = False
            ShowHint = True
            Strings.Strings = (
              'Target RMSE (deg)=0.5'
              'Adaptation mu0 (-)=0.5'
              'Decay tau (iterations)=1000'
              'Plateau detect: rel. dJ=1E-7'
              'Plateau detect: calm iters=10'
              'Step cap (fraction of |p|)=0.25'
              'Hyperextension stop (deg)=-5')
            TabOrder = 0
            TitleCaptions.Strings = (
              'Parameter'
              'Value')
            ColWidths = (
              170
              120)
          end
          object lblIterCount: TLabel
            Left = 10
            Top = 208
            Width = 296
            Height = 16
            AutoSize = False
            Caption = 'Iterations (locked): 0 | Target RMSE or manual Stop'
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -11
            Font.Name = 'Segoe UI'
            Font.Style = [fsBold]
            ParentFont = False
          end
          object chkScaled: TCheckBox
            Left = 10
            Top = 228
            Width = 296
            Height = 17
            Hint = 
              'Unticked: plain gradient descent p = p - mu dJ/dp (needs a much ' +
              'smaller mu0)'
            Caption = 'Diagonal scaling D_i = 1 / sum s_i^2 (Equation 2.5)'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 1
          end
          object chkNonNegK1: TCheckBox
            Left = 10
            Top = 248
            Width = 296
            Height = 17
            Hint = 
              'Enforce k1 >= 0 so the extension term opposes hyperextension ins' +
              'tead of pulling past 0 deg (ISS-161)'
            Caption = 'Constrain k1 >= 0 (no hyperextension pull)'
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            TabOrder = 2
          end
          object chkHyperStop: TCheckBox
            Left = 10
            Top = 268
            Width = 296
            Height = 17
            Hint = 
              'Rigid inelastic physiological stop at the angle above (<= 0 deg;' +
              ' analog of the Final Project body stop, ISS-161)'
            Caption = 'Hyperextension stop (rigid inelastic)'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 3
          end
        end
      end
      object pnlLseSide: TPanel
        Left = 0
        Top = 144
        Width = 340
        Height = 380
        Align = alClient
        BevelOuter = bvNone
        Color = 16117996
        Padding.Left = 6
        Padding.Right = 6
        Padding.Bottom = 6
        ParentBackground = False
        TabOrder = 2
        Visible = False
        object cardLseIn: TPanel
          Tag = 12
          AlignWithMargins = True
          Left = 6
          Top = 0
          Width = 312
          Height = 252
          Margins.Left = 0
          Margins.Top = 0
          Margins.Right = 0
          Margins.Bottom = 6
          Align = alTop
          BevelOuter = bvNone
          Caption = 'LSE example of the sheet: y = sin(2 pi f t)'
          Color = 16578805
          ParentBackground = False
          ShowCaption = False
          TabOrder = 0
          object vleLse: TValueListEditor
            Left = 8
            Top = 32
            Width = 296
            Height = 148
            Hint = 
              'x = sin(2 pi f_sys t) is the system output, y = sin(2 pi f t) th' +
              'e model; f is adapted at every sample.'
            ParentShowHint = False
            ShowHint = True
            Strings.Strings = (
              'System frequency f_sys (Hz)=1.68'
              'Start frequency f0 (Hz)=1'
              'Sampling time Ts (s)=0.01'
              'Samples N=200'
              'Adaptation mu0 (-)=2.8'
              'Decay tau (samples)=43')
            TabOrder = 0
            TitleCaptions.Strings = (
              'Parameter'
              'Value')
            ColWidths = (
              170
              120)
          end
          object rgLseForm: TRadioGroup
            Left = 8
            Top = 184
            Width = 296
            Height = 60
            Caption = 'Derivative dy/df'
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ItemIndex = 0
            Items.Strings = (
              'Sheet: dy/df = t cos(2 pi f t)'
              'Exact: dy/df = 2 pi t cos(2 pi f t)')
            ParentBackground = False
            ParentColor = False
            ParentFont = False
            TabOrder = 1
          end
        end
        object cardLseRun: TPanel
          Tag = 10
          AlignWithMargins = True
          Left = 6
          Top = 258
          Width = 312
          Height = 100
          Margins.Left = 0
          Margins.Top = 0
          Margins.Right = 0
          Margins.Bottom = 6
          Align = alTop
          BevelOuter = bvNone
          Caption = 'Run'
          Color = 16578805
          ParentBackground = False
          ShowCaption = False
          TabOrder = 1
          object btnLseRun: TPanel
            Tag = 1
            Left = 12
            Top = 34
            Width = 120
            Height = 32
            Cursor = crHandPoint
            Hint = 'Adapt f sample by sample (Equations 1.7, 1.8 and 2.7)'
            BevelOuter = bvNone
            Caption = 'Run LSE'
            Color = 12608789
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
            OnClick = btnLseRunClick
          end
          object btnLseDefaults: TPanel
            Tag = 4
            Left = 140
            Top = 34
            Width = 120
            Height = 32
            Cursor = crHandPoint
            Hint = 'Values that reproduce the chart of the problem sheet'
            BevelOuter = bvNone
            Caption = 'Defaults'
            Color = 12608789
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
            OnClick = btnLseDefaultsClick
          end
          object chkLseAnimate: TCheckBox
            Left = 12
            Top = 74
            Width = 288
            Height = 17
            Hint = 'Draw the four LSE charts sample by sample in real time (Stop cancels)'
            Caption = 'Animate real-time (sample by sample)'
            Checked = True
            Color = 16578805
            Font.Charset = DEFAULT_CHARSET
            Font.Color = 3682854
            Font.Height = -12
            Font.Name = 'Segoe UI'
            Font.Style = []
            ParentColor = False
            ParentFont = False
            ParentShowHint = False
            ShowHint = True
            State = cbChecked
            TabOrder = 2
          end
        end
      end
    end
    object PageControl1: TPageControl
      Left = 346
      Top = 0
      Width = 599
      Height = 666
      ActivePage = tsIdent
      Align = alClient
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWindowText
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentFont = False
      TabOrder = 2
      OnChange = PageControl1Change
      object tsIdent: TTabSheet
        Caption = 'Knee joint identification'
        object pnlIdBg: TPanel
          Left = 0
          Top = 0
          Width = 1392
          Height = 636
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          object gpIdent: TGridPanel
            Left = 0
            Top = 0
            Width = 900
            Height = 560
            Align = alClient
            BevelOuter = bvNone
            TabOrder = 0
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
                ColumnSpan = 2
                Control = chtFit
                Row = 0
              end
              item
                Column = 0
                Control = chtJ
                Row = 1
              end
              item
                Column = 1
                Control = chtParam
                Row = 1
              end>
            ParentBackground = False
            RowCollection = <
              item
                Value = 56.000000000000000000
              end
              item
                Value = 44.000000000000000000
              end>
            object chtFit: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Knee angle: data and model (Equation 1.3)'
                'Epoch: N x T | RMSE init / live | Target: 0.5 deg')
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
              LeftAxis.Title.Caption = 'theta = theta_clin (deg; 0=ext, <0=hyperext)'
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
              object serData: TPointSeries
                SeriesColor = 0
                Title = 'Data'
                ClickableLine = False
                Pointer.HorizSize = 2
                Pointer.InflateMargins = True
                Pointer.Pen.Visible = False
                Pointer.Style = psCircle
                Pointer.VertSize = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serStart: TFastLineSeries
                SeriesColor = 40934
                Title = 'Model (start)'
                LinePen.Color = 40934
                LinePen.Width = 2
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serModel: TFastLineSeries
                SeriesColor = 11694592
                Title = 'Model (current)'
                LinePen.Color = 11694592
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serCursor: TFastLineSeries
                SeriesColor = 24277
                ShowInLegend = False
                Title = 'Time of the 3D picture'
                LinePen.Color = 24277
                LinePen.Width = 1
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtJ: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'J = 1/2 sum e^2 and RMSE per iteration (Eq. 1.7)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'iteration k (-)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Logarithmic = True
              LeftAxis.Title.Caption = 'J (rad^2), log scale'
              LeftAxis.Title.Font.Color = 3355443
              LeftAxis.Title.Font.Height = -12
              LeftAxis.Title.Font.Name = 'Segoe UI'
              RightAxis.LabelsFormat.Font.Color = 24277
              RightAxis.LabelsFormat.Font.Height = -11
              RightAxis.LabelsFormat.Font.Name = 'Segoe UI'
              RightAxis.Title.Caption = 'RMSE (deg)'
              RightAxis.Title.Font.Color = 24277
              RightAxis.Title.Font.Height = -12
              RightAxis.Title.Font.Name = 'Segoe UI'
              View3D = False
              OnAfterDraw = ChartAfterDraw
              Align = alClient
              BevelOuter = bvNone
              Color = clWhite
              TabOrder = 1
              OnDblClick = ChartDblClick
              DefaultCanvas = 'TGDIPlusCanvas'
              ColorPaletteIndex = 13
              object serJ: TFastLineSeries
                SeriesColor = 11694592
                Title = 'J'
                LinePen.Color = 11694592
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serRmse: TFastLineSeries
                SeriesColor = 24277
                Title = 'RMSE (right axis)'
                VertAxis = aRightAxis
                LinePen.Color = 24277
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtParam: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Parameter trajectories p(k)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'iteration k (-)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'parameter value (SI units)'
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
              object serPc: TFastLineSeries
                SeriesColor = 11694592
                Title = 'c (N m s/rad)'
                LinePen.Color = 11694592
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPk1: TFastLineSeries
                SeriesColor = 40934
                Title = 'k1 (N m)'
                LinePen.Color = 40934
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPk2: TFastLineSeries
                SeriesColor = 7577088
                Title = 'k2 (1/rad)'
                LinePen.Color = 7577088
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPk3: TFastLineSeries
                SeriesColor = 24277
                Title = 'k3 (N m)'
                LinePen.Color = 24277
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPk4: TFastLineSeries
                SeriesColor = 10975692
                Title = 'k4 (1/rad)'
                LinePen.Color = 10975692
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPphi1: TFastLineSeries
                SeriesColor = 15316054
                Title = 'phi1 (rad)'
                LinePen.Color = 15316054
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPphi2: TFastLineSeries
                SeriesColor = 10066329
                Title = 'phi2 (rad)'
                LinePen.Color = 10066329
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
      object tsAnalysis: TTabSheet
        Caption = 'Torque, phase plane and residual'
        object pnlAnBg: TPanel
          Left = 0
          Top = 0
          Width = 1392
          Height = 636
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          object gpAn: TGridPanel
            Left = 0
            Top = 0
            Width = 900
            Height = 560
            Align = alClient
            BevelOuter = bvNone
            TabOrder = 0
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
                Control = chtTorque
                Row = 0
              end
              item
                Column = 1
                Control = chtPhase
                Row = 0
              end
              item
                Column = 0
                Control = chtErr
                Row = 1
              end
              item
                Column = 1
                Control = chtTauT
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
            object chtTorque: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Torques versus theta ([-15, 130] deg, Eq. 1.3 and 1.4)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'theta = theta_clin (deg; <0=hyperext)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'torque (N m)'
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
              object serTGrav: TFastLineSeries
                SeriesColor = 0
                Title = 'Gravity m g lc cos(theta)'
                LinePen.Color = 0
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTExt: TFastLineSeries
                SeriesColor = 40934
                Title = 'k1 exp(-k2 (theta - phi1))'
                LinePen.Color = 40934
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTFlex: TFastLineSeries
                SeriesColor = 24277
                Title = 'k3 exp(k4 (theta - phi2))'
                LinePen.Color = 24277
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTSum: TFastLineSeries
                SeriesColor = 11694592
                Title = 'Sum (zero at the rest angle)'
                LinePen.Color = 11694592
                LinePen.Width = 3
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTEq: TPointSeries
                SeriesColor = 7577088
                Title = 'Static equilibrium'
                ClickableLine = False
                Pointer.HorizSize = 5
                Pointer.InflateMargins = True
                Pointer.Pen.Visible = False
                Pointer.Style = psCircle
                Pointer.VertSize = 5
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTNow: TPointSeries
                SeriesColor = 10975692
                Title = 'Now: net torque I theta'''''
                ClickableLine = False
                Pointer.HorizSize = 6
                Pointer.InflateMargins = True
                Pointer.Pen.Visible = False
                Pointer.Style = psCircle
                Pointer.VertSize = 6
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtPhase: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Phase plane')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'theta = theta_clin (deg; <0=hyperext)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'theta'' (deg/s)'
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
              object serPhData: TPointSeries
                SeriesColor = 0
                Title = 'Measured (central difference)'
                ClickableLine = False
                Pointer.HorizSize = 2
                Pointer.InflateMargins = True
                Pointer.Pen.Visible = False
                Pointer.Style = psCircle
                Pointer.VertSize = 2
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serPhModel: TFastLineSeries
                SeriesColor = 11694592
                Title = 'Model'
                LinePen.Color = 11694592
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loNone
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtErr: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Residual e = theta_data - theta_model')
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
              LeftAxis.Title.Caption = 'e (deg)'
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
              object serErr: TFastLineSeries
                SeriesColor = 24277
                Title = 'e (current parameters)'
                LinePen.Color = 24277
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serErrStart: TFastLineSeries
                SeriesColor = 40934
                Title = 'e (start parameters)'
                LinePen.Color = 40934
                LinePen.Width = 1
                LinePen.Style = psDash
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtTauT: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Torques over time (model)')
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
              LeftAxis.Title.Caption = 'torque (N m)'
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
              object serTauP: TFastLineSeries
                SeriesColor = 10975692
                Title = 'Passive torque tau_p'
                LinePen.Color = 10975692
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serTauG: TFastLineSeries
                SeriesColor = 0
                Title = 'Gravity m g lc cos(theta)'
                LinePen.Color = 0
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
      object tsLse: TTabSheet
        Caption = 'LSE example (sine frequency)'
        object pnlLseBg: TPanel
          Left = 0
          Top = 0
          Width = 1392
          Height = 636
          Align = alClient
          BevelOuter = bvNone
          Color = 16117996
          ParentBackground = False
          TabOrder = 0
          object gpLse: TGridPanel
            Left = 0
            Top = 0
            Width = 900
            Height = 560
            Align = alClient
            BevelOuter = bvNone
            TabOrder = 0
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
                Control = chtLseOut
                Row = 0
              end
              item
                Column = 1
                Control = chtLseErr
                Row = 0
              end
              item
                Column = 0
                Control = chtLseMu
                Row = 1
              end
              item
                Column = 1
                Control = chtLseF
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
            object chtLseOut: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'System output x and model output y')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'sample k (-)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'output (-)'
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
              object serLsePlant: TFastLineSeries
                SeriesColor = 24277
                Title = 'System x = sin(2 pi f_sys t)'
                LinePen.Color = 24277
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serLseModel: TFastLineSeries
                SeriesColor = 7577088
                Title = 'Model y = sin(2 pi f t)'
                LinePen.Color = 7577088
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtLseErr: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Error e and gradient dJ/df')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'sample k (-)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'value (-)'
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
              object serLseErr: TFastLineSeries
                SeriesColor = 11694592
                Title = 'e = x - y'
                LinePen.Color = 11694592
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serLseGrad: TFastLineSeries
                SeriesColor = 24277
                Title = 'dJ/df'
                LinePen.Color = 24277
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtLseMu: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Adaptation coefficient mu(k) = mu0 / (1 + k / tau)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'sample k (-)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'mu (-)'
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
              object serLseMu: TFastLineSeries
                SeriesColor = 10975692
                Title = 'mu(k)'
                LinePen.Color = 10975692
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
            end
            object chtLseF: TChart
              Left = 0
              Top = 0
              Width = 520
              Height = 320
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
                'Model frequency f(k)')
              BottomAxis.Grid.Color = 15132390
              BottomAxis.LabelsFormat.Font.Color = 5592405
              BottomAxis.LabelsFormat.Font.Height = -11
              BottomAxis.LabelsFormat.Font.Name = 'Segoe UI'
              BottomAxis.Title.Caption = 'sample k (-)'
              BottomAxis.Title.Font.Color = 3355443
              BottomAxis.Title.Font.Height = -12
              BottomAxis.Title.Font.Name = 'Segoe UI'
              LeftAxis.Grid.Color = 15132390
              LeftAxis.LabelsFormat.Font.Color = 5592405
              LeftAxis.LabelsFormat.Font.Height = -11
              LeftAxis.LabelsFormat.Font.Name = 'Segoe UI'
              LeftAxis.Title.Caption = 'f (Hz)'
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
              object serLseF: TFastLineSeries
                SeriesColor = 11694592
                Title = 'f(k)'
                LinePen.Color = 11694592
                LinePen.Width = 2
                XValues.Name = 'X'
                XValues.Order = loAscending
                YValues.Name = 'Y'
                YValues.Order = loNone
              end
              object serLseFsys: TFastLineSeries
                SeriesColor = 0
                Title = 'f_sys'
                LinePen.Color = 0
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
    end
  end
  object SaveDialogCSV: TSaveDialog
    DefaultExt = 'csv'
    Filter = 'CSV files (*.csv)|*.csv|All files (*.*)|*.*'
    Options = [ofOverwritePrompt, ofHideReadOnly, ofEnableSizing]
    Left = 1100
    Top = 8
  end
  object SaveDialogPNG: TSaveDialog
    DefaultExt = 'png'
    Filter = 'PNG images (*.png)|*.png|All files (*.*)|*.*'
    Options = [ofOverwritePrompt, ofHideReadOnly, ofEnableSizing]
    Left = 1140
    Top = 8
  end
  object OpenDialogDat: TOpenDialog
    DefaultExt = 'dat'
    Filter = 'Data files (*.dat;*.txt)|*.dat;*.txt|All files (*.*)|*.*'
    Options = [ofHideReadOnly, ofFileMustExist, ofEnableSizing]
    Left = 1180
    Top = 8
  end
  object tmrIdent: TTimer
    Enabled = False
    Interval = 1
    OnTimer = tmrIdentTimer
    Left = 1220
    Top = 8
  end
  object tmrAnim: TTimer
    Enabled = False
    Interval = 33
    OnTimer = tmrAnimTimer
    Left = 1260
    Top = 8
  end
  object tmrRT: TTimer
    Enabled = False
    Interval = 15
    OnTimer = tmrRTTimer
    Left = 1300
    Top = 8
  end
  object tmrLse: TTimer
    Enabled = False
    Interval = 18
    OnTimer = tmrLseTimer
    Left = 1300
    Top = 44
  end
  object SaveDialogParam: TSaveDialog
    DefaultExt = 'txt'
    Filter = 'Parameter files (*.txt)|*.txt|All files (*.*)|*.*'
    Options = [ofOverwritePrompt, ofHideReadOnly, ofEnableSizing]
    Left = 1340
    Top = 8
  end
  object OpenDialogParam: TOpenDialog
    DefaultExt = 'txt'
    Filter = 'Parameter files (*.txt)|*.txt|All files (*.*)|*.*'
    Options = [ofHideReadOnly, ofFileMustExist, ofEnableSizing]
    Left = 1380
    Top = 8
  end
end

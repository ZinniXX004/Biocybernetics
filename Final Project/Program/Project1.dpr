program Project1;

uses
  Vcl.Forms,
  ShoulderModel in 'ShoulderModel.pas',
  ArmView in 'ArmView.pas',
  Unit1 in 'Unit1.pas' {Form1},
  Unit2 in 'Unit2.pas' {FormEquations},
  FigureViewer in 'FigureViewer.pas' {FigureViewerForm};

{$R *.res}

begin
  Application.Initialize;
  Application.MainFormOnTaskbar := True;
  Application.Title := 'Shoulder Joint Movement Model Simulation';
  Application.CreateForm(TForm1, Form1);
  Application.CreateForm(TFormEquations, FormEquations);
  Application.Run;
end.

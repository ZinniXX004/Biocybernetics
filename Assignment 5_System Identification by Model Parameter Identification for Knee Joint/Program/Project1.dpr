program Project1;

{ Knee Joint Model Parameter Identification - Biocybernetics Assignment 5
  Jeremia Christ Immanuel Manalu (5023231017) }

uses
  Vcl.Forms,
  KneeModel in 'KneeModel.pas',
  LseDemo in 'LseDemo.pas',
  KneeView in 'KneeView.pas',
  Unit1 in 'Unit1.pas' {Form1},
  Unit2 in 'Unit2.pas' {FormEquations},
  FigureViewer in 'FigureViewer.pas' {FigureViewerForm};

{$R *.res}

begin
  Application.Initialize;
  Application.MainFormOnTaskbar := True;
  Application.Title := 'Knee Joint Model Parameter Identification';
  Application.CreateForm(TForm1, Form1);
  Application.CreateForm(TFormEquations, FormEquations);
  Application.Run;
end.

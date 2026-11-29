unit LseDemo;

{
  LseDemo.pas - The Least Squared Error example of the problem sheet
  (Biocybernetics Assignment 5): the frequency f of a model
  y = sin(2 pi f t) is adapted until it follows the system output
  x = sin(2 pi f_sys t).

  Author : Jeremia Christ Immanuel Manalu (5023231017)

  At every sample k (t = k Ts), as on the sheet:
    e = x - y
    J = 1/2 e^2
    dJ/df = (dJ/de)(de/dy)(dy/df) = e (-1) dy/df
    f <- f - mu(k) dJ/df,   mu(k) = mu0 / (1 + k / tau)

  The sheet writes dy/df = t cos(2 pi f t). The exact derivative is
  2 pi t cos(2 pi f t); the factor 2 pi only rescales mu. Both forms can
  be selected. No user-interface code: tested in Verification/TestKnee.dpr.
}

{$IFDEF FPC}{$MODE DELPHI}{$ENDIF}

interface

uses
  SysUtils, Math, KneeModel;

type
  TLseResult = record
    Ok: Boolean;
    Msg: string;
    Count: Integer;
    K: TVector;           { sample index }
    T: TVector;           { s }
    Plant: TVector;       { x }
    Model: TVector;       { y, computed with f before the update }
    Error: TVector;       { e }
    Grad: TVector;        { dJ/df }
    Mu: TVector;          { mu(k) }
    Freq: TVector;        { f after the update (Hz) }
    FinalFreq: Double;
    SettleSample: Integer; { first sample after which |f - f_sys| < 1 % for good, -1 if never }
  end;

function RunLseDemo(AFSys, AF0, ATs, AMu0, ATau: Double; ACount: Integer; ASheetForm: Boolean): TLseResult;

implementation

function RunLseDemo(AFSys, AF0, ATs, AMu0, ATau: Double; ACount: Integer; ASheetForm: Boolean): TLseResult;
var
  LK: Integer;
  LF, LT, LX, LY, LE, LDy, LG, LMu: Double;
begin
  Result.Ok := False;
  Result.Msg := '';
  Result.Count := 0;
  Result.FinalFreq := AF0;
  Result.SettleSample := -1;
  if (ACount < 2) or (ATs <= 0.0) or (ATau <= 0.0) or (AMu0 < 0.0) then
  begin
    Result.Msg := 'Ts, tau and the sample count must be positive and mu0 not negative.';
    Exit;
  end;
  SetLength(Result.K, ACount);
  SetLength(Result.T, ACount);
  SetLength(Result.Plant, ACount);
  SetLength(Result.Model, ACount);
  SetLength(Result.Error, ACount);
  SetLength(Result.Grad, ACount);
  SetLength(Result.Mu, ACount);
  SetLength(Result.Freq, ACount);
  LF := AF0;
  try
    for LK := 0 to ACount - 1 do
    begin
      LT := LK * ATs;
      LX := Sin(2.0 * Pi * AFSys * LT);
      LY := Sin(2.0 * Pi * LF * LT);
      LE := LX - LY;
      LDy := LT * Cos(2.0 * Pi * LF * LT);
      if not ASheetForm then
        LDy := 2.0 * Pi * LDy;
      LG := LE * (-1.0) * LDy;
      LMu := AMu0 / (1.0 + LK / ATau);
      LF := LF - LMu * LG;
      if IsNan(LF) or IsInfinite(LF) or (Abs(LF) > 1.0e6) then
      begin
        Result.Msg := 'f left the plausible range at sample ' + IntToStr(LK) + ': mu0 is too large.';
        Result.Count := LK;
        Exit;
      end;
      Result.K[LK] := LK;
      Result.T[LK] := LT;
      Result.Plant[LK] := LX;
      Result.Model[LK] := LY;
      Result.Error[LK] := LE;
      Result.Grad[LK] := LG;
      Result.Mu[LK] := LMu;
      Result.Freq[LK] := LF;
      if Abs(LF - AFSys) < 0.01 * Abs(AFSys) then
      begin
        if Result.SettleSample < 0 then
          Result.SettleSample := LK;
      end
      else
        Result.SettleSample := -1;
      Result.Count := LK + 1;
    end;
  except
    on E: EMathError do
    begin
      Result.Msg := 'Floating point error: ' + E.Message;
      Exit;
    end;
  end;
  Result.FinalFreq := LF;
  Result.Ok := True;
end;

end.

unit KneeView;

{
  KneeView.pas - OpenGL view of the knee pendulum test (Biocybernetics
  Assignment 5).

  Author : Jeremia Christ Immanuel Manalu (5023231017)

  The subject sits with the thigh on a bench whose edge is just behind the
  knee; the shank and foot swing freely about the knee, as in the pendulum
  test of the problem sheet. Only the knee angle moves. All lengths come
  from the anthropometry of the model (KneeModel.TAnthro, metres) and the
  pose from KneeModel.KneePose, so the picture is Equation 1.3 itself:

    blue shank and foot   model angle theta(t) (from the horizontal)
    orange, transparent   measured angle of the data file at the same time
    yellow arc            theta, drawn from the horizontal reference line
    red dot and arrow     centre of mass at lc and the weight m g
    purple arc            passive torque tau_p: the arc length is
                          proportional to |tau_p| (25 deg per N m), the
                          arrow shows the direction (towards flexion when
                          tau_p > 0)

  Axes: x forward along the extended leg, y up, z lateral (towards the
  default camera). The camera only orbits (yaw about y, pitch about x)
  and zooms; it does not move the leg. A small axis cross in the lower
  left corner turns with the camera and names the three axes; the upper
  left corner shows the camera angles and the caption of the run. With
  ShowLabels the reference lines, theta, the centre of mass and tau_p are
  labelled in the scene. Text uses Windows bitmap fonts
  (wglUseFontBitmaps); without them (the off-screen test build) the
  picture is drawn without text.

  The rendering context is created on the first Render call and again when
  the window handle of the host panel has changed (the VCL re-created it).
  Every failure returns False with a message instead of raising.
}

interface

uses
  Winapi.Windows, Winapi.OpenGL, System.SysUtils, System.Math, KneeModel;

type
  TKneeScene = record
    Anthro: TAnthro;
    ThetaModel: Double;   { rad }
    ThetaData: Double;    { rad }
    TauP: Double;         { N m }
    HasModel: Boolean;
    HasData: Boolean;
    ShowData: Boolean;
    ShowLabels: Boolean;
    HasHyperStop: Boolean; { draw the physiological hyperextension stop line (ISS-161) }
    HyperStopDeg: Double;  { deg, <= 0 }
    Caption: string;      { second line of the text in the upper left corner }
  end;

  TKneeView = class
  private
    FWnd: HWND;
    FDC: HDC;
    FRC: HGLRC;
    FQuadric: GLUquadricObj;
    FLastError: string;
    FFontBase: GLuint;
    FHasFont: Boolean;
    function InitContext(AWnd: HWND): Boolean;
    procedure InitFont;
    procedure DrawText3(AX, AY, AZ: Double; const AText: string);
    procedure DrawHud(AWidth, AHeight: Integer; const AScene: TKneeScene);
    procedure DrawAxisCross(AWidth, AHeight: Integer);
    procedure DrawSceneLabels(const AScene: TKneeScene);
    procedure FreeContext;
    procedure DrawBox(AW, AH, AD: GLfloat);
    procedure DrawBench(const AA: TAnthro);
    procedure DrawFloor;
    procedure DrawThigh(const AA: TAnthro);
    procedure DrawShankFoot(const AA: TAnthro; ATheta, AInflate: Double; AR, AG, AB, AAlpha: GLfloat);
    procedure DrawArc(ARadius, AFromDeg, AToDeg, AZ: Double; AArrow: Boolean);
    procedure DrawOverlay(const AScene: TKneeScene);
  public
    Yaw: Double;        { deg }
    Pitch: Double;      { deg }
    Distance: Double;   { m }
    constructor Create;
    destructor Destroy; override;
    procedure ResetCamera;
    function Render(AWnd: HWND; AWidth, AHeight: Integer; const AScene: TKneeScene): Boolean;
    property LastError: string read FLastError;
  end;

implementation

const
  C_PLANE_Z = 0.10;          { lateral plane of the protractor, arcs and arrows (m) }
  C_TORQUE_DEG_PER_NM = 25.0;
  C_TORQUE_MAX_DEG = 270.0;
  C_FONT_COUNT = 256;        { one display list per character code 0 to 255 }
  C_FOV_DEG = 35.0;          { vertical field of view of a wide view }

constructor TKneeView.Create;
begin
  inherited Create;
  ResetCamera;
end;

destructor TKneeView.Destroy;
begin
  FreeContext;
  inherited Destroy;
end;

procedure TKneeView.ResetCamera;
begin
  Yaw := 25.0;
  Pitch := 12.0;
  Distance := 1.7;
end;

function TKneeView.InitContext(AWnd: HWND): Boolean;
var
  LPfd: TPixelFormatDescriptor;
  LFormat: Integer;
begin
  Result := False;
  FreeContext;
  FWnd := AWnd;
  FDC := GetDC(AWnd);
  if FDC = 0 then
  begin
    FLastError := 'GetDC failed for the 3D panel.';
    Exit;
  end;
  FillChar(LPfd, SizeOf(LPfd), 0);
  LPfd.nSize := SizeOf(LPfd);
  LPfd.nVersion := 1;
  LPfd.dwFlags := PFD_DRAW_TO_WINDOW or PFD_SUPPORT_OPENGL or PFD_DOUBLEBUFFER;
  LPfd.iPixelType := PFD_TYPE_RGBA;
  LPfd.cColorBits := 32;
  LPfd.cDepthBits := 24;
  LPfd.iLayerType := PFD_MAIN_PLANE;
  LFormat := ChoosePixelFormat(FDC, @LPfd);
  if (LFormat = 0) or not SetPixelFormat(FDC, LFormat, @LPfd) then
  begin
    FLastError := 'No OpenGL pixel format is available for the 3D panel.';
    Exit;
  end;
  FRC := wglCreateContext(FDC);
  if FRC = 0 then
  begin
    FLastError := 'wglCreateContext failed.';
    Exit;
  end;
  if not wglMakeCurrent(FDC, FRC) then
  begin
    FLastError := 'wglMakeCurrent failed.';
    Exit;
  end;
  FQuadric := gluNewQuadric;
  if FQuadric = nil then
  begin
    FLastError := 'gluNewQuadric failed.';
    Exit;
  end;
  gluQuadricNormals(FQuadric, GLU_SMOOTH);
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
  glEnable(GL_LIGHT0);
  glEnable(GL_COLOR_MATERIAL);
  glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE);
  glEnable(GL_NORMALIZE);
  glShadeModel(GL_SMOOTH);
  InitFont;
  FLastError := '';
  Result := True;
end;

{ Bitmap font of the host window for the labels. A failure only switches
  the text off. }
procedure TKneeView.InitFont;
{$IFDEF MSWINDOWS}
var
  LFont, LOld: HFONT;
{$ENDIF}
begin
  FHasFont := False;
{$IFDEF MSWINDOWS}
  LFont := CreateFont(-13, 0, 0, 0, FW_SEMIBOLD, 0, 0, 0, ANSI_CHARSET, OUT_TT_PRECIS, CLIP_DEFAULT_PRECIS,
    ANTIALIASED_QUALITY, FF_DONTCARE or DEFAULT_PITCH, 'Segoe UI');
  if LFont = 0 then
    Exit;
  LOld := SelectObject(FDC, LFont);
  FFontBase := glGenLists(C_FONT_COUNT);
  if FFontBase <> 0 then
  begin
    { lists for the codes 0 to 255, so the list of a character is the base
      plus its code (no offset that could leave the unsigned range) }
    FHasFont := wglUseFontBitmaps(FDC, 0, C_FONT_COUNT, FFontBase);
    { some drivers fail the first call }
    if not FHasFont then
      FHasFont := wglUseFontBitmaps(FDC, 0, C_FONT_COUNT, FFontBase);
    if not FHasFont then
    begin
      glDeleteLists(FFontBase, C_FONT_COUNT);
      FFontBase := 0;
    end;
  end;
  SelectObject(FDC, LOld);
  DeleteObject(LFont);
{$ENDIF}
end;

{ Text at a point of the scene (raster position of the current matrices).
  The colour must be set before the call. }
procedure TKneeView.DrawText3(AX, AY, AZ: Double; const AText: string);
var
  LText: AnsiString;
begin
  if not FHasFont or (AText = '') then
    Exit;
  LText := AnsiString(AText);
  glRasterPos3f(AX, AY, AZ);
  glListBase(FFontBase);
  glCallLists(Length(LText), GL_UNSIGNED_BYTE, PAnsiChar(LText));
end;

procedure TKneeView.FreeContext;
begin
  if FRC <> 0 then
  begin
    wglMakeCurrent(FDC, FRC);
    if FQuadric <> nil then
      gluDeleteQuadric(FQuadric);
    FQuadric := nil;
    if FHasFont then
      glDeleteLists(FFontBase, C_FONT_COUNT);
    FHasFont := False;
    FFontBase := 0;
    wglMakeCurrent(0, 0);
    wglDeleteContext(FRC);
    FRC := 0;
  end;
  if (FDC <> 0) and (FWnd <> 0) then
    ReleaseDC(FWnd, FDC);
  FDC := 0;
  FWnd := 0;
end;

{ Box of size AW x AH x AD centred at the origin. }
procedure TKneeView.DrawBox(AW, AH, AD: GLfloat);
begin
  glPushMatrix;
  glScalef(AW, AH, AD);
  glBegin(GL_QUADS);
    glNormal3f(0, 0, 1);
    glVertex3f(-0.5, -0.5, 0.5); glVertex3f(0.5, -0.5, 0.5);
    glVertex3f(0.5, 0.5, 0.5);   glVertex3f(-0.5, 0.5, 0.5);
    glNormal3f(0, 0, -1);
    glVertex3f(-0.5, -0.5, -0.5); glVertex3f(-0.5, 0.5, -0.5);
    glVertex3f(0.5, 0.5, -0.5);   glVertex3f(0.5, -0.5, -0.5);
    glNormal3f(0, 1, 0);
    glVertex3f(-0.5, 0.5, -0.5); glVertex3f(-0.5, 0.5, 0.5);
    glVertex3f(0.5, 0.5, 0.5);   glVertex3f(0.5, 0.5, -0.5);
    glNormal3f(0, -1, 0);
    glVertex3f(-0.5, -0.5, -0.5); glVertex3f(0.5, -0.5, -0.5);
    glVertex3f(0.5, -0.5, 0.5);   glVertex3f(-0.5, -0.5, 0.5);
    glNormal3f(1, 0, 0);
    glVertex3f(0.5, -0.5, -0.5); glVertex3f(0.5, 0.5, -0.5);
    glVertex3f(0.5, 0.5, 0.5);   glVertex3f(0.5, -0.5, 0.5);
    glNormal3f(-1, 0, 0);
    glVertex3f(-0.5, -0.5, -0.5); glVertex3f(-0.5, -0.5, 0.5);
    glVertex3f(-0.5, 0.5, 0.5);   glVertex3f(-0.5, 0.5, -0.5);
  glEnd;
  glPopMatrix;
end;

{ Bench top under the thigh with its front edge 4 cm behind the knee. The
  posts stand 0.32 m behind the knee, so the leg can swing under the seat
  (the first peak of the data is 112 deg, 22 deg past the vertical). }
procedure TKneeView.DrawBench(const AA: TAnthro);
var
  LTop, LBack, LFront, LFloor: Double;
begin
  LTop := -0.045 * AA.BodyHeight;
  LFront := -0.04;
  LBack := -AA.ThighLength - 0.12;
  LFloor := -0.62;
  glColor4f(0.55, 0.42, 0.30, 1.0);
  glPushMatrix;
  glTranslatef(0.5 * (LFront + LBack), LTop - 0.025, 0);
  DrawBox(LFront - LBack, 0.05, 0.50);
  glPopMatrix;
  glColor4f(0.42, 0.32, 0.23, 1.0);
  glPushMatrix;
  glTranslatef(-0.32, 0.5 * (LTop - 0.05 + LFloor), 0.21);
  DrawBox(0.05, LTop - 0.05 - LFloor, 0.05);
  glPopMatrix;
  glPushMatrix;
  glTranslatef(-0.32, 0.5 * (LTop - 0.05 + LFloor), -0.21);
  DrawBox(0.05, LTop - 0.05 - LFloor, 0.05);
  glPopMatrix;
  glPushMatrix;
  glTranslatef(LBack + 0.03, 0.5 * (LTop - 0.05 + LFloor), 0.21);
  DrawBox(0.05, LTop - 0.05 - LFloor, 0.05);
  glPopMatrix;
  glPushMatrix;
  glTranslatef(LBack + 0.03, 0.5 * (LTop - 0.05 + LFloor), -0.21);
  DrawBox(0.05, LTop - 0.05 - LFloor, 0.05);
  glPopMatrix;
end;

procedure TKneeView.DrawFloor;
var
  LI: Integer;
  LY, LP: GLfloat;
begin
  LY := -0.62;
  glDisable(GL_LIGHTING);
  glLineWidth(1.0);
  glColor3f(0.32, 0.38, 0.42);
  glBegin(GL_LINES);
  for LI := -6 to 6 do
  begin
    LP := 0.1 * LI;
    glVertex3f(LP - 0.2, LY, -0.6);
    glVertex3f(LP - 0.2, LY, 0.6);
    glVertex3f(-0.8, LY, LP);
    glVertex3f(0.4, LY, LP);
  end;
  glEnd;
  glEnable(GL_LIGHTING);
end;

procedure TKneeView.DrawThigh(const AA: TAnthro);
var
  LR: Double;
begin
  LR := 0.045 * AA.BodyHeight;
  glColor4f(0.80, 0.66, 0.55, 1.0);
  glPushMatrix;
  glTranslatef(-AA.ThighLength, 0, 0);
  gluSphere(FQuadric, 1.15 * LR, 32, 24);
  glRotatef(90, 0, 1, 0);
  gluCylinder(FQuadric, 1.1 * LR, 0.8 * LR, AA.ThighLength, 32, 4);
  glPopMatrix;
  { knee joint }
  glColor4f(0.86, 0.86, 0.82, 1.0);
  gluSphere(FQuadric, 0.85 * LR, 32, 24);
end;

{ Shank and foot in the frame of the shank: the frame is turned by -theta
  about z, so its x axis is the shank direction (cos theta, -sin theta, 0)
  of KneePose and its y axis the foot direction (sin theta, cos theta, 0).
  AInflate > 1 thickens the transparent measured leg slightly so that its
  surface does not coincide with the model leg (no z-fighting stripes). }
procedure TKneeView.DrawShankFoot(const AA: TAnthro; ATheta, AInflate: Double; AR, AG, AB, AAlpha: GLfloat);
var
  LR, LFootW: Double;
begin
  LR := 0.045 * AA.BodyHeight * AInflate;
  LFootW := 0.05 * AA.BodyHeight * AInflate;
  glPushMatrix;
  glRotatef(-RadToDeg(ATheta), 0, 0, 1);
  glColor4f(AR, AG, AB, AAlpha);
  glPushMatrix;
  glRotatef(90, 0, 1, 0);
  gluCylinder(FQuadric, 0.75 * LR, 0.48 * LR, AA.Length, 32, 4);
  glPopMatrix;
  glPushMatrix;
  glTranslatef(AA.Length, 0, 0);
  gluSphere(FQuadric, 0.55 * LR, 24, 16);
  glPopMatrix;
  { foot: sole at L + foot height, from 0.2 foot length behind the ankle
    (heel) to 0.8 in front of it (toes) }
  glPushMatrix;
  glTranslatef(AA.Length + 0.5 * AA.FootHeight, 0.3 * AA.FootLength, 0);
  DrawBox(AA.FootHeight * AInflate, AA.FootLength * AInflate, LFootW);
  glPopMatrix;
  glPopMatrix;
end;

{ Arc in the lateral plane z = AZ around the knee. Angles are knee angles
  (deg, from the horizontal, positive downwards). }
procedure TKneeView.DrawArc(ARadius, AFromDeg, AToDeg, AZ: Double; AArrow: Boolean);
var
  LI, LN: Integer;
  LA, LDir: Double;
  LTx, LTy, LPx, LPy, LH: Double;
begin
  LN := Max(2, Ceil(Abs(AToDeg - AFromDeg) / 3.0));
  glBegin(GL_LINE_STRIP);
  for LI := 0 to LN do
  begin
    LA := DegToRad(AFromDeg + (AToDeg - AFromDeg) * LI / LN);
    glVertex3f(ARadius * Cos(LA), -ARadius * Sin(LA), AZ);
  end;
  glEnd;
  if not AArrow or (Abs(AToDeg - AFromDeg) < 1.0) then
    Exit;
  LDir := Sign(AToDeg - AFromDeg);
  LA := DegToRad(AToDeg);
  LPx := ARadius * Cos(LA);
  LPy := -ARadius * Sin(LA);
  { tangent of the arc in the direction of increasing knee angle }
  LTx := -Sin(LA) * LDir;
  LTy := -Cos(LA) * LDir;
  LH := 0.035;
  glBegin(GL_TRIANGLES);
  glVertex3f(LPx + LH * LTx, LPy + LH * LTy, AZ);
  glVertex3f(LPx - 0.5 * LH * LTy - 0.2 * LH * LTx, LPy + 0.5 * LH * LTx - 0.2 * LH * LTy, AZ);
  glVertex3f(LPx + 0.5 * LH * LTy - 0.2 * LH * LTx, LPy - 0.5 * LH * LTx - 0.2 * LH * LTy, AZ);
  glEnd;
end;

procedure TKneeView.DrawOverlay(const AScene: TKneeScene);
var
  LPose: TKneePose;
  LRef, LSweep, LStopRad: Double;
begin
  glDisable(GL_LIGHTING);
  LRef := AScene.Anthro.Length + AScene.Anthro.FootHeight + 0.08;
  { reference lines: horizontal (theta = 0, full extension) and vertical (theta = 90 deg) }
  glEnable(GL_LINE_STIPPLE);
  glLineStipple(2, $AAAA);
  glLineWidth(1.5);
  glColor3f(0.85, 0.88, 0.90);
  glBegin(GL_LINES);
  glVertex3f(0, 0, C_PLANE_Z);
  glVertex3f(LRef, 0, C_PLANE_Z);
  glVertex3f(0, 0, C_PLANE_Z);
  glVertex3f(0, -LRef, C_PLANE_Z);
  glEnd;
  { hyperextension stop line and zone arc above horizontal (theta < 0, ISS-160/161) }
  if AScene.HasHyperStop then
  begin
    LStopRad := DegToRad(AScene.HyperStopDeg);
    glColor3f(0.92, 0.42, 0.36);
    glLineWidth(1.5);
    glBegin(GL_LINES);
    glVertex3f(0, 0, C_PLANE_Z);
    glVertex3f(LRef * Cos(LStopRad), -LRef * Sin(LStopRad), C_PLANE_Z);
    glEnd;
  end;
  glDisable(GL_LINE_STIPPLE);
  glLineWidth(1.5);
  glColor3f(0.92, 0.42, 0.36);
  if AScene.HasHyperStop and (AScene.HyperStopDeg < -0.5) then
    DrawArc(0.18, 0.0, AScene.HyperStopDeg, C_PLANE_Z, False)
  else
    DrawArc(0.18, 0.0, -10.0, C_PLANE_Z, False);
  if AScene.HasModel then
  begin
    LPose := KneePose(AScene.Anthro, AScene.ThetaModel);
    { knee angle of the model (coral-red in hyperextension, yellow in flexion) }
    glLineWidth(3.0);
    if LPose.ThetaDeg < -0.05 then
      glColor3f(0.95, 0.35, 0.30)
    else
      glColor3f(0.94, 0.89, 0.26);
    DrawArc(0.14, 0.0, LPose.ThetaDeg, C_PLANE_Z, False);
    { centre of mass and the weight m g }
    glColor3f(0.84, 0.37, 0.0);
    glPushMatrix;
    glTranslatef(LPose.Com.X, LPose.Com.Y, C_PLANE_Z);
    glEnable(GL_LIGHTING);
    gluSphere(FQuadric, 0.017, 16, 12);
    glDisable(GL_LIGHTING);
    glPopMatrix;
    glLineWidth(3.0);
    glBegin(GL_LINES);
    glVertex3f(LPose.Com.X, LPose.Com.Y, C_PLANE_Z);
    glVertex3f(LPose.Com.X, LPose.Com.Y - 0.14, C_PLANE_Z);
    glEnd;
    glBegin(GL_TRIANGLES);
    glVertex3f(LPose.Com.X, LPose.Com.Y - 0.17, C_PLANE_Z);
    glVertex3f(LPose.Com.X - 0.015, LPose.Com.Y - 0.135, C_PLANE_Z);
    glVertex3f(LPose.Com.X + 0.015, LPose.Com.Y - 0.135, C_PLANE_Z);
    glEnd;
    { passive torque tau_p, starting at the shank }
    LSweep := EnsureRange(C_TORQUE_DEG_PER_NM * AScene.TauP, -C_TORQUE_MAX_DEG, C_TORQUE_MAX_DEG);
    glColor3f(0.80, 0.47, 0.65);
    glLineWidth(3.0);
    DrawArc(0.21, LPose.ThetaDeg, LPose.ThetaDeg + LSweep, C_PLANE_Z, True);
  end;
  if AScene.HasData and AScene.ShowData then
  begin
    LPose := KneePose(AScene.Anthro, AScene.ThetaData);
    glLineWidth(2.0);
    glColor3f(0.90, 0.62, 0.0);
    DrawArc(0.11, 0.0, LPose.ThetaDeg, C_PLANE_Z, False);
  end;
  glLineWidth(1.0);
  glEnable(GL_LIGHTING);
end;

{ Names of the reference lines and the values of theta, m g and tau_p,
  in the plane of the protractor. }
procedure TKneeView.DrawSceneLabels(const AScene: TKneeScene);
var
  LPose: TKneePose;
  LRef, LMid, LSweep, LStopRad: Double;
begin
  if not FHasFont or not AScene.ShowLabels then
    Exit;
  glDisable(GL_LIGHTING);
  glDisable(GL_DEPTH_TEST);
  LRef := AScene.Anthro.Length + AScene.Anthro.FootHeight + 0.08;
  glColor3f(0.85, 0.88, 0.90);
  DrawText3(0.20, -0.042, C_PLANE_Z, '0 deg (full ext.)');
  DrawText3(-0.02, -LRef - 0.03, C_PLANE_Z, '90 deg (vertical)');
  DrawText3(-AScene.Anthro.ThighLength, 0.13, C_PLANE_Z, 'thigh on bench (fixed)');
  if AScene.HasHyperStop then
  begin
    LStopRad := DegToRad(AScene.HyperStopDeg);
    glColor3f(0.95, 0.52, 0.46);
    DrawText3(0.22 * Cos(LStopRad), -0.22 * Sin(LStopRad) + 0.032, C_PLANE_Z,
      'stop ' + FmtF(AScene.HyperStopDeg, '0.#') + ' deg');
  end;
  if AScene.HasModel then
  begin
    LPose := KneePose(AScene.Anthro, AScene.ThetaModel);
    LMid := DegToRad(0.5 * LPose.ThetaDeg);
    if LPose.ThetaDeg < -0.05 then
      glColor3f(0.98, 0.48, 0.42)
    else
      glColor3f(0.94, 0.89, 0.26);
    if (LPose.ThetaDeg >= -0.05) and (LPose.ThetaDeg < 22.0) then
      DrawText3(0.05, -0.095, C_PLANE_Z,
        'theta = ' + FmtF(LPose.ThetaDeg, '0.0') + ' deg (' + AngleRegionText(LPose.ThetaDeg) + ')')
    else if LPose.ThetaDeg < -0.05 then
      DrawText3(0.05, 0.095, C_PLANE_Z,
        'theta = ' + FmtF(LPose.ThetaDeg, '0.0') + ' deg (' + AngleRegionText(LPose.ThetaDeg) + ')')
    else
      DrawText3(0.13 * Cos(LMid) + 0.01, -0.13 * Sin(LMid) + 0.01, C_PLANE_Z,
        'theta = ' + FmtF(LPose.ThetaDeg, '0.0') + ' deg (' + AngleRegionText(LPose.ThetaDeg) + ')');
    glColor3f(0.96, 0.55, 0.25);
    DrawText3(LPose.Com.X + 0.025, LPose.Com.Y - 0.12, C_PLANE_Z, 'm g (COM at lc)');
    LSweep := EnsureRange(C_TORQUE_DEG_PER_NM * AScene.TauP, -C_TORQUE_MAX_DEG, C_TORQUE_MAX_DEG);
    LMid := DegToRad(LPose.ThetaDeg + LSweep);
    glColor3f(0.86, 0.58, 0.76);
    DrawText3(0.27 * Cos(LMid), -0.27 * Sin(LMid), C_PLANE_Z, 'tau_p = ' + FmtF(AScene.TauP, '0.00') + ' N m');
  end;
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
end;

{ Upper left corner: camera angles and the caption of the run. }
procedure TKneeView.DrawHud(AWidth, AHeight: Integer; const AScene: TKneeScene);
begin
  if not FHasFont then
    Exit;
  glDisable(GL_LIGHTING);
  glDisable(GL_DEPTH_TEST);
  glMatrixMode(GL_PROJECTION);
  glPushMatrix;
  glLoadIdentity;
  gluOrtho2D(0, AWidth, 0, AHeight);
  glMatrixMode(GL_MODELVIEW);
  glPushMatrix;
  glLoadIdentity;
  glColor3f(0.80, 0.86, 0.90);
  DrawText3(8, AHeight - 18, 0, 'Camera: yaw ' + FmtF(Yaw, '0') + ' deg (about y), pitch ' + FmtF(Pitch, '0') +
    ' deg (about x), distance ' + FmtF(Distance, '0.00') + ' m');
  if AScene.Caption <> '' then
  begin
    glColor3f(1.0, 0.84, 0.40);
    DrawText3(8, AHeight - 36, 0, AScene.Caption);
  end;
  if AWidth >= 300 then
  begin
    glColor3f(0.70, 0.77, 0.82);
    DrawText3(114, 10, 0, '0=full ext., <0=hyperext., theta_v=90-theta');
  end;
  glPopMatrix;
  glMatrixMode(GL_PROJECTION);
  glPopMatrix;
  glMatrixMode(GL_MODELVIEW);
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
end;

{ Axis cross in the lower left corner, turned like the scene: x forward
  (red), y up (green), z lateral (blue). }
procedure TKneeView.DrawAxisCross(AWidth, AHeight: Integer);
var
  LS: Integer;
begin
  LS := Min(110, Min(AWidth, AHeight) div 3);
  if LS < 40 then
    Exit;
  glEnable(GL_SCISSOR_TEST);
  glScissor(0, 0, LS, LS);
  glClear(GL_DEPTH_BUFFER_BIT);
  glDisable(GL_SCISSOR_TEST);
  glViewport(0, 0, LS, LS);
  glMatrixMode(GL_PROJECTION);
  glLoadIdentity;
  gluPerspective(30.0, 1.0, 0.1, 10.0);
  glMatrixMode(GL_MODELVIEW);
  glLoadIdentity;
  glTranslatef(0, 0, -4.2);
  glRotatef(Pitch, 1, 0, 0);
  glRotatef(-Yaw, 0, 1, 0);
  glDisable(GL_LIGHTING);
  glLineWidth(2.5);
  glBegin(GL_LINES);
  glColor3f(0.94, 0.33, 0.31);
  glVertex3f(0, 0, 0);
  glVertex3f(1, 0, 0);
  glColor3f(0.40, 0.73, 0.42);
  glVertex3f(0, 0, 0);
  glVertex3f(0, 1, 0);
  glColor3f(0.26, 0.65, 0.96);
  glVertex3f(0, 0, 0);
  glVertex3f(0, 0, 1);
  glEnd;
  glLineWidth(1.0);
  if FHasFont then
  begin
    glDisable(GL_DEPTH_TEST);
    glColor3f(0.94, 0.33, 0.31);
    DrawText3(1.12, 0, 0, 'x');
    glColor3f(0.40, 0.73, 0.42);
    DrawText3(0, 1.12, 0, 'y');
    glColor3f(0.26, 0.65, 0.96);
    DrawText3(0, 0, 1.12, 'z');
    glEnable(GL_DEPTH_TEST);
  end;
  glEnable(GL_LIGHTING);
  glViewport(0, 0, AWidth, AHeight);
end;

function TKneeView.Render(AWnd: HWND; AWidth, AHeight: Integer; const AScene: TKneeScene): Boolean;
const
  CLightPos: array [0 .. 3] of GLfloat = (1.5, 2.5, 3.0, 0.0);
  CAmbient: array [0 .. 3] of GLfloat = (0.30, 0.30, 0.32, 1.0);
var
  LAspect, LFov: Double;
begin
  Result := False;
  if (AWnd = 0) or (AWidth < 2) or (AHeight < 2) then
    Exit;
  try
    if (FRC = 0) or (AWnd <> FWnd) then
      if not InitContext(AWnd) then
      begin
        FreeContext;
        Exit;
      end;
    if not wglMakeCurrent(FDC, FRC) then
    begin
      FLastError := 'wglMakeCurrent failed.';
      Exit;
    end;
    glViewport(0, 0, AWidth, AHeight);
    glMatrixMode(GL_PROJECTION);
    glLoadIdentity;
    { a tall panel keeps the width of the scene in view: the vertical field
      of view grows so that the horizontal one stays that of aspect 1.3 }
    LAspect := AWidth / AHeight;
    LFov := C_FOV_DEG;
    if LAspect < 1.3 then
      LFov := Min(75.0, 2.0 * RadToDeg(ArcTan(Tan(DegToRad(0.5 * C_FOV_DEG)) * 1.3 / LAspect)));
    gluPerspective(LFov, LAspect, 0.05, 20.0);
    glMatrixMode(GL_MODELVIEW);
    glLoadIdentity;
    glClearColor(0.15, 0.19, 0.22, 1.0);
    glClear(GL_COLOR_BUFFER_BIT or GL_DEPTH_BUFFER_BIT);
    glTranslatef(0, 0, -Distance);
    glRotatef(Pitch, 1, 0, 0);
    glRotatef(-Yaw, 0, 1, 0);
    glTranslatef(0.05, 0.27, 0);
    glLightfv(GL_LIGHT0, GL_POSITION, @CLightPos[0]);
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, @CAmbient[0]);

    DrawFloor;
    DrawBench(AScene.Anthro);
    DrawThigh(AScene.Anthro);
    if AScene.HasModel then
      DrawShankFoot(AScene.Anthro, AScene.ThetaModel, 1.0, 0.0, 0.45, 0.70, 1.0);
    DrawOverlay(AScene);
    { the measured leg last, transparent and without writing depth }
    if AScene.HasData and AScene.ShowData then
    begin
      glEnable(GL_BLEND);
      glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
      glDepthMask(GL_FALSE);
      DrawShankFoot(AScene.Anthro, AScene.ThetaData, 1.08, 0.90, 0.62, 0.0, 0.28);
      glDepthMask(GL_TRUE);
      glDisable(GL_BLEND);
    end;
    DrawSceneLabels(AScene);
    DrawHud(AWidth, AHeight, AScene);
    DrawAxisCross(AWidth, AHeight);
    SwapBuffers(FDC);
    Result := True;
  except
    on E: Exception do
    begin
      FLastError := E.ClassName + ': ' + E.Message;
      Result := False;
    end;
  end;
end;

end.

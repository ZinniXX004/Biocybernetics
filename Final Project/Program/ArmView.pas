unit ArmView;

{
  ArmView.pas - OpenGL view of the arm (Biocybernetics Final Project).

  Author : Jeremia Christ Immanuel Manalu (5023231017)

  Draws the trunk, the head, the resting right arm and the moving left arm
  on a window handle (the 3D panel of Unit1.dfm). The moving arm is the
  uniform rod of the model drawn with the segment proportions of the length
  table (upper arm 17.20, lower arm 15.70, hand 5.75 % of BH): humeral head,
  tapered upper arm, elbow with its (locked) hinge axis, forearm, wrist,
  palm, four fingers of three phalanges and a thumb of a metacarpal and two
  phalanges. The elbow and the fingers do not move: the model is one rigid
  segment (report Section 1.2).

  Axes (cm of the subject): x lateral (towards the left shoulder), y up,
  z anterior (the trunk faces +z, the nose shows the front). With the left
  arm this frame is right-handed, so the picture is not mirrored. Flexion turns the arm about the x axis
  towards +z, abduction turns it about the z axis towards +x. The sagittal
  and the frontal model are independent; the picture applies abduction
  first and flexion second, so the flexion axis moves with the abducted
  arm.

    skin-coloured arm         realized angles
    red, transparent arm      target angles of the reference
    red rod and arc           flexion axis (x) and the flexion angle
    blue rod and arc          abduction axis (z) and the abduction angle
    green and blue planes     sagittal plane (x = shoulder) and frontal
                              plane (z = 0), transparent
    trunk, head, right arm    see-through when TransparentBody is set, so
                              the arm stays visible behind the trunk

  Abduction 0 deg is the arm in its relaxed anatomical resting posture
  (+6.0 deg geometric lateral clearance from pure vertical, ISS-192): the
  chest is 30 cm wide (x = -15 to 15 cm), the pelvis is 28.4 cm wide
  (x = -14.2 to 14.2 cm), and the shoulder joint sits at x = 21.2 cm. With
  the trimmed medial elbow pin (x_L = -3.5..+5.3 cm), gentle 3 deg/phalanx
  finger curl, and +6.0 deg resting abduction offset, the realized arm stays
  collision-free across [-10.0, +10.0] deg (+0.332 cm clearance at -10.0 deg
  model = -4.0 deg geometric) and first touches the trunk at -10.51 deg.

  The camera orbits the shoulder (yaw about y, pitch about x) and zooms.
  A small axis cross in the lower left corner turns with the camera and
  names the three axes; the upper left corner shows the caption, the two
  angles and the camera. Text uses Windows bitmap fonts (wglUseFontBitmaps);
  without them the picture is drawn without text.

  The rendering context is created on the first Render call and again when
  the window handle of the host panel has changed (the VCL re-created it).
  Every failure returns False with a message instead of raising.
}

interface

uses
  Winapi.Windows, Winapi.OpenGL, System.SysUtils, System.Math;

type
  TArmScene = record
    FlexDeg, AbdDeg: Double;              { realized angles }
    TargetFlexDeg, TargetAbdDeg: Double;  { reference angles }
    ShowTarget: Boolean;
    ShowPlanes: Boolean;
    ShowAxes: Boolean;                    { rotation axes and angle arcs }
    ShowLabels: Boolean;
    TransparentBody: Boolean;             { trunk, head and right arm see-through (ISS-116) }
    Caption: string;                      { first line in the upper left corner }
    Info: string;                         { last line (for example the RMSEs) }
  end;

  TArmView = class
  private
    FWnd: HWND;
    FDC: HDC;
    FRC: HGLRC;
    FQuadric: GLUquadricObj;
    FLastError: string;
    FFontBase: GLuint;
    FHasFont: Boolean;
    FCharW: array [0 .. 255] of Integer;   { pixel width of every character code }
    FRadScale: Double;   { radius factor of the arm parts (the target arm is thicker) }
    FBodyAlpha: GLfloat; { opacity of the trunk, head and right arm }
    procedure BodyColor(AR, AG, AB: GLfloat);
    function InitContext(AWnd: HWND): Boolean;
    procedure InitFont;
    procedure FreeContext;
    procedure DrawText3(AX, AY, AZ: Double; const AText: string; AAlign: Integer = 0;
      ADx: Integer = 0; ADy: Integer = 0);
    procedure DrawBackground;
    procedure DrawBox(AW, AH, AD: GLfloat);
    procedure DrawEllipticCylinder(ARx, ARz, AH: Double; ASlices: Integer = 36);
    procedure DrawSegment(ARadius0, ARadius1, ALength: Double);
    procedure Ball(ARadius: Double; ASlices, AStacks: Integer);
    procedure DrawBody;
    procedure DrawRestingArm;
    procedure DrawFinger(AZ, ALength, ARadius: Double; ACurl: Boolean);
    procedure DrawThumb(ALength: Double);
    procedure DrawHand(ATint: Boolean);
    procedure DrawArm(AFlexDeg, AAbdDeg: Double; ATarget: Boolean);
    procedure DrawRod(ALength, ARadius: Double);
    procedure DrawArc(ARadius, AToDeg: Double; AFrontal: Boolean);
    procedure DrawAxes(const AScene: TArmScene);
    procedure DrawPlanes;
    procedure DrawSceneLabels(const AScene: TArmScene);
    procedure DrawHud(AWidth, AHeight: Integer; const AScene: TArmScene);
    procedure DrawAxisCross(AWidth, AHeight: Integer);
  public
    Yaw: Double;        { deg }
    Pitch: Double;      { deg }
    Distance: Double;   { cm }
    UpperLen, LowerLen, HandLen: Double;   { drawing units (cm of the subject) }
    constructor Create;
    destructor Destroy; override;
    procedure ResetCamera;
    procedure SetArmLengths(ABHcm: Double);
    function Render(AWnd: HWND; AWidth, AHeight: Integer; const AScene: TArmScene): Boolean;
    property LastError: string read FLastError;
  end;

function DefaultArmScene: TArmScene;

implementation

const
  C_FONT_COUNT = 256;      { one display list per character code 0 to 255 }
  C_FOV_DEG = 35.0;
  C_SHOULDER_X = 21.2;     { left shoulder joint (cm); with +6 deg rest offset, contact at -10.51 deg (ISS-192) }
  C_SHOULDER_Y = 40.0;
  C_REST_ABD_OFFSET = 6.0; { deg, anatomical resting abduction offset so [-10, +10] deg clears trunk (ISS-192) }
  C_AXIS_LEN = 16.0;       { half length of a rotation axis rod }
  C_ARC_ABD = 14.0;        { radius of the abduction arc }
  C_ARC_FLEX = 21.0;       { radius of the flexion arc }
  C_PLANE_W = 62.0;        { size of the anatomical planes (lateral or anterior) }
  C_PLANE_TOP = 50.0;      { top and bottom of the planes relative to the shoulder }
  C_PLANE_BOTTOM = -78.0;

  { colours }
  C_SKIN: array [0 .. 2] of GLfloat = (0.93, 0.76, 0.62);
  C_JOINT: array [0 .. 2] of GLfloat = (0.80, 0.84, 0.94);
  C_ELBOW: array [0 .. 2] of GLfloat = (0.98, 0.66, 0.25);
  C_TARGET: array [0 .. 2] of GLfloat = (0.94, 0.33, 0.31);
  C_FLEX: array [0 .. 2] of GLfloat = (0.96, 0.36, 0.36);
  C_ABD: array [0 .. 2] of GLfloat = (0.35, 0.65, 1.00);
  C_TEXT: array [0 .. 2] of GLfloat = (0.92, 0.90, 0.98);
  C_TARGET_ALPHA = 0.33;
  C_BODY_ALPHA = 0.30;     { opacity of the see-through trunk }

function FmtF(AValue: Double; const AFormat: string): string;
begin
  Result := FormatFloat(AFormat, AValue, TFormatSettings.Invariant);
end;

function DefaultArmScene: TArmScene;
begin
  Result.FlexDeg := 0.0;
  Result.AbdDeg := 0.0;
  Result.TargetFlexDeg := 0.0;
  Result.TargetAbdDeg := 0.0;
  Result.ShowTarget := True;
  Result.ShowPlanes := True;
  Result.ShowAxes := True;
  Result.ShowLabels := True;
  Result.TransparentBody := True;
  Result.Caption := '';
  Result.Info := '';
end;

constructor TArmView.Create;
begin
  inherited Create;
  FRadScale := 1.0;
  FBodyAlpha := 1.0;
  ResetCamera;
  SetArmLengths(171.0);
end;

destructor TArmView.Destroy;
begin
  FreeContext;
  inherited Destroy;
end;

procedure TArmView.ResetCamera;
begin
  Yaw := 35.0;
  Pitch := 15.0;
  Distance := 235.0;
end;

procedure TArmView.SetArmLengths(ABHcm: Double);
begin
  UpperLen := 0.1720 * ABHcm;
  LowerLen := 0.1570 * ABHcm;
  HandLen := 0.0575 * ABHcm;
end;

function TArmView.InitContext(AWnd: HWND): Boolean;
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
  glEnable(GL_LIGHT1);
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
procedure TArmView.InitFont;
var
  LFont, LOld: HFONT;
  LI: Integer;
begin
  FHasFont := False;
  for LI := 0 to High(FCharW) do
    FCharW[LI] := 7;
  LFont := CreateFont(-13, 0, 0, 0, FW_SEMIBOLD, 0, 0, 0, ANSI_CHARSET, OUT_TT_PRECIS, CLIP_DEFAULT_PRECIS,
    ANTIALIASED_QUALITY, FF_DONTCARE or DEFAULT_PITCH, 'Segoe UI');
  if LFont = 0 then
    Exit;
  LOld := SelectObject(FDC, LFont);
  { widths for the alignment of the labels; on failure the default 7 px stays }
  if not GetCharWidth32(FDC, 0, 255, FCharW) then
    for LI := 0 to High(FCharW) do
      FCharW[LI] := 7;
  FFontBase := glGenLists(C_FONT_COUNT);
  if FFontBase <> 0 then
  begin
    { lists for the codes 0 to 255, so the list of a character is the base
      plus its code }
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
end;

procedure TArmView.FreeContext;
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

{ Text at a point of the scene (raster position of the current matrices).
  AAlign 0 starts the text at the point, 1 centres it and 2 ends it there;
  ADx and ADy move it by pixels (glBitmap with an empty bitmap only moves
  the raster position). The colour must be set before the call. }
procedure TArmView.DrawText3(AX, AY, AZ: Double; const AText: string; AAlign: Integer = 0;
  ADx: Integer = 0; ADy: Integer = 0);
var
  LText: AnsiString;
  LI, LW: Integer;
begin
  if not FHasFont or (AText = '') then
    Exit;
  LText := AnsiString(AText);
  LW := 0;
  for LI := 1 to Length(LText) do
    Inc(LW, FCharW[Ord(LText[LI])]);
  glRasterPos3f(AX, AY, AZ);
  glBitmap(0, 0, 0, 0, ADx - 0.5 * AAlign * LW, ADy, nil);
  glListBase(FFontBase);
  glCallLists(Length(LText), GL_UNSIGNED_BYTE, PAnsiChar(LText));
end;

{ Vertical purple gradient behind the scene. }
procedure TArmView.DrawBackground;
begin
  glDisable(GL_LIGHTING);
  glDisable(GL_DEPTH_TEST);
  glMatrixMode(GL_PROJECTION);
  glPushMatrix;
  glLoadIdentity;
  gluOrtho2D(0, 1, 0, 1);
  glMatrixMode(GL_MODELVIEW);
  glPushMatrix;
  glLoadIdentity;
  glBegin(GL_QUADS);
    glColor3f(0.10, 0.05, 0.20);
    glVertex2f(0, 0);
    glVertex2f(1, 0);
    glColor3f(0.40, 0.24, 0.60);
    glVertex2f(1, 1);
    glVertex2f(0, 1);
  glEnd;
  glPopMatrix;
  glMatrixMode(GL_PROJECTION);
  glPopMatrix;
  glMatrixMode(GL_MODELVIEW);
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
end;

{ Box of size AW x AH x AD centred at the origin. }
procedure TArmView.DrawBox(AW, AH, AD: GLfloat);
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

{ Closed elliptic cylinder along y from -AH/2 to +AH/2 with semi-axes ARx
  (lateral, x) and ARz (anterior, z). After glRotatef(90, 1, 0, 0) local +z
  points along world -y (down): the cylinder wall (GLU_OUTSIDE) has CCW
  outward winding, the bottom disk at z = AH uses GLU_OUTSIDE (normal -y),
  and the top disk at z = 0 uses GLU_INSIDE (normal +y) so neither cap is
  culled when GL_CULL_FACE is enabled for the see-through trunk (ISS-174).
  GL_NORMALIZE in InitContext keeps the scaled normals unit length. }
procedure TArmView.DrawEllipticCylinder(ARx, ARz, AH: Double; ASlices: Integer = 36);
begin
  glPushMatrix;
  glTranslatef(0, 0.5 * AH, 0);
  glScalef(ARx, 1.0, ARz);
  glRotatef(90, 1, 0, 0);   { local +z becomes world -y }
  gluQuadricOrientation(FQuadric, GLU_OUTSIDE);
  gluCylinder(FQuadric, 1.0, 1.0, AH, ASlices, 2);
  gluQuadricOrientation(FQuadric, GLU_INSIDE);
  gluDisk(FQuadric, 0.0, 1.0, ASlices, 1);   { top cap at world y = +AH/2, normal +y }
  glTranslatef(0, 0, AH);
  gluQuadricOrientation(FQuadric, GLU_OUTSIDE);
  gluDisk(FQuadric, 0.0, 1.0, ASlices, 1);   { bottom cap at world y = -AH/2, normal -y }
  glPopMatrix;
end;

{ Tapered cylinder from the origin along -y; the matrix ends at its far end. }
procedure TArmView.DrawSegment(ARadius0, ARadius1, ALength: Double);
begin
  glPushMatrix;
  glRotatef(90, 1, 0, 0);   { z of the quadric becomes -y }
  gluCylinder(FQuadric, ARadius0 * FRadScale, ARadius1 * FRadScale, ALength, 28, 3);
  glPopMatrix;
  glTranslatef(0, -ALength, 0);
end;

{ Sphere at the origin with the radius factor of the arm parts. }
procedure TArmView.Ball(ARadius: Double; ASlices, AStacks: Integer);
begin
  gluSphere(FQuadric, ARadius * FRadScale, ASlices, AStacks);
end;

{ Trunk, neck and head; the trunk is centred on x = 0, z = 0. }
procedure TArmView.BodyColor(AR, AG, AB: GLfloat);
begin
  glColor4f(AR, AG, AB, FBodyAlpha);
end;

procedure TArmView.DrawBody;
begin
  { Elliptic cylinders closed with disks (ISS-174, ISS-178). The chest
    semi-axis stays 15 cm (width 30 cm), giving a 1.5 cm resting gap to the
    hanging left upper arm at x = 21.2 cm (radius 4.7 cm). The pelvis
    semi-axis is calibrated to 14.2 cm (28.4 cm width) so the full arm and
    hand remain collision-free across [-4.0, +4.0] deg and first touch the
    trunk at -4.51 deg, matching StopDeg = -4.5 deg. }
  BodyColor(0.36, 0.42, 0.58);
  glPushMatrix;   { chest: y = 6..42 cm, 30 x 18 cm elliptic section }
  glTranslatef(0, C_SHOULDER_Y - 16.0, 0);
  DrawEllipticCylinder(15.0, 9.0, 36.0);
  glPopMatrix;
  BodyColor(0.31, 0.36, 0.50);
  glPushMatrix;   { abdomen: y = -20..6 cm, 26 x 16 cm elliptic section }
  glTranslatef(0, C_SHOULDER_Y - 47.0, 0);
  DrawEllipticCylinder(13.0, 8.0, 26.0);
  glPopMatrix;
  BodyColor(0.26, 0.29, 0.40);
  glPushMatrix;   { pelvis: y = -32..-20 cm, 28.4 x 17 cm elliptic section (ISS-178) }
  glTranslatef(0, C_SHOULDER_Y - 66.0, 0);
  DrawEllipticCylinder(14.2, 8.5, 12.0);
  glPopMatrix;
  BodyColor(C_SKIN[0], C_SKIN[1], C_SKIN[2]);
  glPushMatrix;   { neck: closed circular cylinder, y = 42..49 cm }
  glTranslatef(0, C_SHOULDER_Y + 5.5, 0);
  DrawEllipticCylinder(4.8, 4.8, 7.0, 28);
  glPopMatrix;
  glPushMatrix;   { head }
  glTranslatef(0, C_SHOULDER_Y + 19.0, 0.5);
  glScalef(0.85, 1.0, 0.95);
  gluSphere(FQuadric, 10.5, 32, 24);
  glPopMatrix;
  glPushMatrix;   { nose: the face looks along +z }
  glTranslatef(0, C_SHOULDER_Y + 18.0, 9.6);
  gluCylinder(FQuadric, 1.6, 0.4, 3.0, 12, 1);
  glPopMatrix;
  BodyColor(0.20, 0.16, 0.22);
  glPushMatrix;   { eyes }
  glTranslatef(-3.2, C_SHOULDER_Y + 21.5, 8.6);
  gluSphere(FQuadric, 1.1, 10, 8);
  glTranslatef(6.4, 0, 0);
  gluSphere(FQuadric, 1.1, 10, 8);
  glPopMatrix;
end;

{ Right arm hanging along the trunk (not modelled, grey). }
procedure TArmView.DrawRestingArm;
begin
  BodyColor(0.62, 0.60, 0.66);
  glPushMatrix;
  glTranslatef(-C_SHOULDER_X, C_SHOULDER_Y, 0);
  gluSphere(FQuadric, 5.0, 24, 16);
  glRotatef(-C_REST_ABD_OFFSET, 0, 0, 1);
  DrawSegment(4.4, 3.5, UpperLen);
  gluSphere(FQuadric, 3.5, 20, 14);
  DrawSegment(3.4, 2.5, LowerLen);
  gluSphere(FQuadric, 2.6, 16, 12);
  glTranslatef(0, -0.5 * HandLen, 0);
  DrawBox(2.2, HandLen, 6.5);
  glPopMatrix;
end;

{ One finger of three phalanges (0.45, 0.30 and 0.25 of its length) from
  its knuckle at (0, 0, AZ) in the frame of the palm; with ACurl every joint
  bends 3 deg towards the palm side (-x), keeping the relaxed fingers clear
  of the pelvis down to -4.5 deg abduction (ISS-178). }
procedure TArmView.DrawFinger(AZ, ALength, ARadius: Double; ACurl: Boolean);
const
  CFrac: array [0 .. 2] of Double = (0.45, 0.30, 0.25);
var
  LI: Integer;
begin
  glPushMatrix;
  glTranslatef(0, 0, AZ);
  for LI := 0 to 2 do
  begin
    Ball(ARadius * (1.05 - 0.1 * LI), 14, 10);
    if ACurl then
      glRotatef(-3.0, 0, 0, 1);
    DrawSegment(ARadius * (1.0 - 0.1 * LI), ARadius * (0.92 - 0.1 * LI), CFrac[LI] * ALength);
  end;
  Ball(ARadius * 0.72, 12, 8);   { fingertip }
  glPopMatrix;
end;

{ Thumb on the anterior (+z) side of the palm: metacarpal and two
  phalanges, opened 45 deg forwards and 15 deg towards the palm side. }
procedure TArmView.DrawThumb(ALength: Double);
const
  CFrac: array [0 .. 2] of Double = (0.40, 0.33, 0.27);
var
  LI: Integer;
  LR: Double;
begin
  LR := 1.05;
  glPushMatrix;
  glTranslatef(-0.4, -0.12 * HandLen, 2.9);
  glRotatef(-45.0, 1, 0, 0);
  glRotatef(-15.0, 0, 0, 1);
  for LI := 0 to 2 do
  begin
    Ball(LR * (1.1 - 0.1 * LI), 14, 10);
    if LI > 0 then
      glRotatef(-8.0, 0, 0, 1);
    DrawSegment(LR * (1.05 - 0.1 * LI), LR * (0.95 - 0.1 * LI), CFrac[LI] * ALength);
  end;
  Ball(LR * 0.75, 12, 8);
  glPopMatrix;
end;

{ Palm and fingers below the wrist (the matrix is at the wrist, the arm
  hangs along -y, the palm faces the trunk (-x) and the thumb points
  forwards (+z), the neutral position of the forearm). }
procedure TArmView.DrawHand(ATint: Boolean);
var
  LPalm, LFinger: Double;
begin
  LPalm := 0.55 * HandLen;
  LFinger := 0.95 * HandLen;
  if not ATint then
    glColor3f(C_SKIN[0], C_SKIN[1], C_SKIN[2]);
  glPushMatrix;
  glTranslatef(0, -0.5 * LPalm, 0);
  DrawBox(2.3 * FRadScale, LPalm, 7.6 * FRadScale);
  glPopMatrix;
  DrawThumb(0.80 * LFinger);
  glPushMatrix;
  glTranslatef(0, -LPalm, 0);
  DrawFinger(2.75, 0.92 * LFinger, 0.85, True);    { index }
  DrawFinger(0.90, 1.00 * LFinger, 0.88, True);    { middle }
  DrawFinger(-0.95, 0.95 * LFinger, 0.82, True);   { ring }
  DrawFinger(-2.75, 0.76 * LFinger, 0.70, True);   { little }
  glPopMatrix;
end;

{ The left arm from the shoulder at the origin. ATarget draws the
  transparent red arm of the reference (one colour, no axes). }
procedure TArmView.DrawArm(AFlexDeg, AAbdDeg: Double; ATarget: Boolean);

  procedure SetColor(const AC: array of GLfloat);
  begin
    if ATarget then
      glColor4f(C_TARGET[0], C_TARGET[1], C_TARGET[2], C_TARGET_ALPHA)
    else
      glColor4f(AC[0], AC[1], AC[2], 1.0);
  end;

begin
  { the target arm is 6 % thicker, so that it never shares a surface with
    the realized arm (no z-fighting speckles when the error is small) }
  if ATarget then
    FRadScale := 1.06
  else
    FRadScale := 1.0;
  glPushMatrix;
  glRotatef(AAbdDeg + C_REST_ABD_OFFSET, 0, 0, 1);
  glRotatef(-AFlexDeg, 1, 0, 0);
  { humeral head (shoulder ball) }
  SetColor(C_JOINT);
  Ball(5.4, 32, 24);
  { upper arm with a slight biceps bulge }
  SetColor(C_SKIN);
  DrawSegment(4.7, 4.5, 0.45 * UpperLen);
  DrawSegment(4.5, 3.7, 0.55 * UpperLen);
  { elbow: ball, hinge ring and the hinge axis (locked in the model) }
  SetColor(C_ELBOW);
  Ball(3.8, 28, 20);
  if not ATarget then
  begin
    glPushMatrix;
    glRotatef(90, 0, 1, 0);   { z of the quadric becomes x }
    glTranslatef(0, 0, -1.3);
    gluCylinder(FQuadric, 4.6, 4.6, 2.6, 32, 1);
    glColor3f(0.85, 0.85, 0.90);
    { ISS-178: stop the medial end of the elbow axis pin at x_L = -3.5 cm
      (from -1.3 - 2.2) while keeping the lateral +x protrusion to +5.3 cm
      (length 8.8 cm) so the pin clears the chest through -4.5 deg adduction. }
    glTranslatef(0, 0, -2.2);
    gluCylinder(FQuadric, 0.55, 0.55, 8.8, 12, 1);
    glPopMatrix;
  end;
  { forearm and wrist }
  SetColor(C_SKIN);
  DrawSegment(3.7, 2.7, LowerLen);
  Ball(2.8, 24, 16);
  DrawHand(ATarget);
  glPopMatrix;
  FRadScale := 1.0;
end;

{ Rod along x from -ALength to +ALength with a cone at the + end. }
procedure TArmView.DrawRod(ALength, ARadius: Double);
begin
  glPushMatrix;
  glRotatef(90, 0, 1, 0);   { z of the quadric becomes x }
  glTranslatef(0, 0, -ALength);
  gluCylinder(FQuadric, ARadius, ARadius, 2.0 * ALength, 12, 1);
  glTranslatef(0, 0, 2.0 * ALength);
  gluCylinder(FQuadric, 2.4 * ARadius, 0.0, 3.0, 16, 1);
  glPopMatrix;
end;

{ Angle arc from the hanging direction (0 deg) to AToDeg with an arrow
  head. AFrontal False: plane x = 0 of the current frame, positive towards
  +z (flexion). AFrontal True: plane z = 0, positive towards +x
  (abduction). }
procedure TArmView.DrawArc(ARadius, AToDeg: Double; AFrontal: Boolean);

  procedure Vertex(AU, AV: Double);   { AU along +z or +x, AV along y }
  begin
    if AFrontal then
      glVertex3f(AU, AV, 0)
    else
      glVertex3f(0, AV, AU);
  end;

var
  LI, LN: Integer;
  LA, LDir, LH, LPu, LPv, LTu, LTv, LRu, LRv: Double;
begin
  LN := Max(2, Ceil(Abs(AToDeg) / 3.0));
  glBegin(GL_LINE_STRIP);
  for LI := 0 to LN do
  begin
    LA := DegToRad(AToDeg * LI / LN);
    Vertex(ARadius * Sin(LA), -ARadius * Cos(LA));
  end;
  glEnd;
  if Abs(AToDeg) < 2.0 then
    Exit;
  LDir := Sign(AToDeg);
  LA := DegToRad(AToDeg);
  LPu := ARadius * Sin(LA);
  LPv := -ARadius * Cos(LA);
  LTu := Cos(LA) * LDir;   { tangent in the direction of the motion }
  LTv := Sin(LA) * LDir;
  LRu := Sin(LA);          { radial direction }
  LRv := -Cos(LA);
  LH := 2.6;
  glBegin(GL_TRIANGLES);
  Vertex(LPu + LH * LTu, LPv + LH * LTv);
  Vertex(LPu - 0.2 * LH * LTu + 0.5 * LH * LRu, LPv - 0.2 * LH * LTv + 0.5 * LH * LRv);
  Vertex(LPu - 0.2 * LH * LTu - 0.5 * LH * LRu, LPv - 0.2 * LH * LTv - 0.5 * LH * LRv);
  glEnd;
end;

{ Rotation axes through the shoulder and the angle arcs. The abduction
  axis is the fixed z axis; the flexion axis is the x axis of the abducted
  arm. }
procedure TArmView.DrawAxes(const AScene: TArmScene);
begin
  { vertical reference (0 deg, arm hanging) }
  glDisable(GL_LIGHTING);
  glEnable(GL_LINE_STIPPLE);
  glLineStipple(2, $AAAA);
  glLineWidth(1.5);
  glColor3f(0.85, 0.85, 0.92);
  glBegin(GL_LINES);
  glVertex3f(0, -(UpperLen + LowerLen + HandLen) - 4.0, 0);
  glVertex3f(0, 30.0, 0);
  glEnd;
  glDisable(GL_LINE_STIPPLE);
  glEnable(GL_LIGHTING);
  { abduction axis (z) }
  glColor3f(C_ABD[0], C_ABD[1], C_ABD[2]);
  glPushMatrix;
  glRotatef(-90, 0, 1, 0);   { x of the rod becomes z }
  DrawRod(C_AXIS_LEN, 0.45);
  glPopMatrix;
  { the arcs are drawn over the arm (no depth test) so they stay visible }
  glDisable(GL_LIGHTING);
  glDisable(GL_DEPTH_TEST);
  glLineWidth(3.0);
  glPushMatrix;
  glRotatef(C_REST_ABD_OFFSET, 0, 0, 1);
  DrawArc(C_ARC_ABD, AScene.AbdDeg, True);
  glPopMatrix;
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
  { flexion axis (x of the abducted arm) }
  glPushMatrix;
  glRotatef(AScene.AbdDeg + C_REST_ABD_OFFSET, 0, 0, 1);
  glColor3f(C_FLEX[0], C_FLEX[1], C_FLEX[2]);
  DrawRod(C_AXIS_LEN, 0.45);
  glDisable(GL_LIGHTING);
  glDisable(GL_DEPTH_TEST);
  DrawArc(C_ARC_FLEX, AScene.FlexDeg, False);
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
  glPopMatrix;
  glLineWidth(1.0);
end;

{ Transparent sagittal (x = 0) and frontal (z = 0) planes through the
  shoulder, drawn without writing depth. }
procedure TArmView.DrawPlanes;

  procedure Sagittal;
  begin
    glVertex3f(0, C_PLANE_BOTTOM, -0.45 * C_PLANE_W);
    glVertex3f(0, C_PLANE_BOTTOM, C_PLANE_W);
    glVertex3f(0, C_PLANE_TOP, C_PLANE_W);
    glVertex3f(0, C_PLANE_TOP, -0.45 * C_PLANE_W);
  end;

  procedure Frontal;
  begin
    glVertex3f(-0.25 * C_PLANE_W, C_PLANE_BOTTOM, 0);
    glVertex3f(C_PLANE_W, C_PLANE_BOTTOM, 0);
    glVertex3f(C_PLANE_W, C_PLANE_TOP, 0);
    glVertex3f(-0.25 * C_PLANE_W, C_PLANE_TOP, 0);
  end;

begin
  glDisable(GL_LIGHTING);
  glEnable(GL_BLEND);
  glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
  glDepthMask(GL_FALSE);
  glBegin(GL_QUADS);
  glColor4f(0.35, 0.85, 0.45, 0.08);
  Sagittal;
  glColor4f(0.35, 0.60, 1.00, 0.08);
  Frontal;
  glEnd;
  glLineWidth(1.0);
  glColor4f(0.45, 0.95, 0.55, 0.50);
  glBegin(GL_LINE_LOOP);
  Sagittal;
  glEnd;
  glColor4f(0.45, 0.70, 1.00, 0.50);
  glBegin(GL_LINE_LOOP);
  Frontal;
  glEnd;
  glDepthMask(GL_TRUE);
  glDisable(GL_BLEND);
  glEnable(GL_LIGHTING);
end;

{ Names of the axes, planes and joints and the two angles, in the frame
  of the shoulder. }
procedure TArmView.DrawSceneLabels(const AScene: TArmScene);
var
  LMid, LElbowX, LElbowY, LElbowZ, LA, LF: Double;
begin
  if not FHasFont or not AScene.ShowLabels then
    Exit;
  glDisable(GL_LIGHTING);
  glDisable(GL_DEPTH_TEST);
  LA := DegToRad(AScene.AbdDeg + C_REST_ABD_OFFSET);
  if AScene.ShowAxes then
  begin
    glColor3f(C_ABD[0], C_ABD[1], C_ABD[2]);
    DrawText3(0, 0, C_AXIS_LEN + 3.0, 'Abd/Add axis (z)', 0, 6, 2);
    LMid := DegToRad(C_REST_ABD_OFFSET + 0.5 * AScene.AbdDeg);
    DrawText3((C_ARC_ABD + 2.0) * Sin(LMid), -(C_ARC_ABD + 2.0) * Cos(LMid), 0,
      'abd ' + FmtF(AScene.AbdDeg, '0.0') + ' deg', 2, -6, -4);
    glColor3f(C_FLEX[0], C_FLEX[1], C_FLEX[2]);
    DrawText3((C_AXIS_LEN + 3.0) * Cos(LA), (C_AXIS_LEN + 3.0) * Sin(LA), 0, 'Flex/Ext axis (x)', 0, 4, 4);
    LMid := DegToRad(0.5 * AScene.FlexDeg);
    LF := C_ARC_FLEX + 2.0;
    { mid point of the flexion arc in the abducted frame, turned by abd
      about z }
    DrawText3(LF * Cos(LMid) * Sin(LA), -LF * Cos(LMid) * Cos(LA), LF * Sin(LMid),
      'flex ' + FmtF(AScene.FlexDeg, '0.0') + ' deg', 0, 8, -6);
    glColor3f(0.85, 0.85, 0.92);
    DrawText3(0, 30.0, 0, 'y (vertical)', 1, 0, 6);
  end;
  if AScene.ShowPlanes then
  begin
    glColor3f(0.55, 0.98, 0.62);
    DrawText3(0, C_PLANE_BOTTOM, C_PLANE_W, 'Sagittal plane (flexion/extension)', 0, 4, 6);
    glColor3f(0.55, 0.78, 1.00);
    DrawText3(C_PLANE_W, C_PLANE_BOTTOM, 0, 'Frontal plane (abduction/adduction)', 2, -4, 6);
  end;
  { joints: elbow position of the realized arm }
  LF := DegToRad(AScene.FlexDeg);
  LElbowZ := UpperLen * Sin(LF);
  LElbowY := -UpperLen * Cos(LF) * Cos(LA);
  LElbowX := UpperLen * Cos(LF) * Sin(LA);
  glColor3f(C_TEXT[0], C_TEXT[1], C_TEXT[2]);
  DrawText3(0, 6.0, 0, 'Shoulder (GH joint)', 2, -12, 12);
  glColor3f(C_ELBOW[0], C_ELBOW[1], C_ELBOW[2]);
  DrawText3(LElbowX, LElbowY, LElbowZ, 'Elbow (locked)', 0, 14, -4);
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
end;

{ Upper left corner: caption, the two angles, the camera and the info line. }
procedure TArmView.DrawHud(AWidth, AHeight: Integer; const AScene: TArmScene);
var
  LY: Integer;

  procedure Line(AR, AG, AB: GLfloat; const AText: string);
  begin
    if AText = '' then
      Exit;
    glColor3f(AR, AG, AB);
    DrawText3(10, LY, 0, AText);
    Dec(LY, 18);
  end;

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
  LY := AHeight - 20;
  Line(1.0, 0.86, 0.45, AScene.Caption);
  if AScene.ShowTarget then
  begin
    Line(C_FLEX[0], C_FLEX[1], C_FLEX[2], 'Flexion/Extension (sagittal): ' + FmtF(AScene.FlexDeg, '0.00') +
      ' deg, target ' + FmtF(AScene.TargetFlexDeg, '0.00') + ' deg');
    Line(C_ABD[0], C_ABD[1], C_ABD[2], 'Abduction/Adduction (frontal): ' + FmtF(AScene.AbdDeg, '0.00') +
      ' deg, target ' + FmtF(AScene.TargetAbdDeg, '0.00') + ' deg');
  end
  else
  begin
    Line(C_FLEX[0], C_FLEX[1], C_FLEX[2], 'Flexion/Extension (sagittal): ' + FmtF(AScene.FlexDeg, '0.00') + ' deg');
    Line(C_ABD[0], C_ABD[1], C_ABD[2], 'Abduction/Adduction (frontal): ' + FmtF(AScene.AbdDeg, '0.00') + ' deg');
  end;
  Line(0.80, 0.80, 0.90, 'View: yaw ' + FmtF(Yaw, '0') + ' deg (about y), pitch ' + FmtF(Pitch, '0') +
    ' deg (about x), distance ' + FmtF(Distance, '0') + ' cm');
  Line(0.80, 0.95, 0.85, AScene.Info);
  if AScene.ShowTarget then
  begin
    glColor3f(C_TARGET[0], C_TARGET[1], C_TARGET[2]);
    DrawText3(AWidth - 250, 12, 0, 'Transparent red arm: target angles');
  end;
  glPopMatrix;
  glMatrixMode(GL_PROJECTION);
  glPopMatrix;
  glMatrixMode(GL_MODELVIEW);
  glEnable(GL_DEPTH_TEST);
  glEnable(GL_LIGHTING);
end;

{ Axis cross in the lower left corner, turned like the scene: x lateral
  (red), y up (green), z anterior (blue). }
procedure TArmView.DrawAxisCross(AWidth, AHeight: Integer);
var
  LS: Integer;
begin
  LS := Min(120, Min(AWidth, AHeight) div 3);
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
  glTranslatef(0, 0, -4.4);
  glRotatef(Pitch, 1, 0, 0);
  glRotatef(-Yaw, 0, 1, 0);
  glDisable(GL_LIGHTING);
  glLineWidth(2.5);
  glBegin(GL_LINES);
  glColor3f(C_FLEX[0], C_FLEX[1], C_FLEX[2]);
  glVertex3f(0, 0, 0);
  glVertex3f(1, 0, 0);
  glColor3f(0.40, 0.85, 0.42);
  glVertex3f(0, 0, 0);
  glVertex3f(0, 1, 0);
  glColor3f(C_ABD[0], C_ABD[1], C_ABD[2]);
  glVertex3f(0, 0, 0);
  glVertex3f(0, 0, 1);
  glEnd;
  glLineWidth(1.0);
  if FHasFont then
  begin
    glDisable(GL_DEPTH_TEST);
    glColor3f(C_FLEX[0], C_FLEX[1], C_FLEX[2]);
    DrawText3(1.1, 0, 0, 'x lat');
    glColor3f(0.40, 0.85, 0.42);
    DrawText3(0, 1.12, 0, 'y up');
    glColor3f(C_ABD[0], C_ABD[1], C_ABD[2]);
    DrawText3(0, 0, 1.12, 'z ant');
    glEnable(GL_DEPTH_TEST);
  end;
  glEnable(GL_LIGHTING);
  glViewport(0, 0, AWidth, AHeight);
end;

function TArmView.Render(AWnd: HWND; AWidth, AHeight: Integer; const AScene: TArmScene): Boolean;
const
  CLight0: array [0 .. 3] of GLfloat = (1.0, 1.6, 2.2, 0.0);
  CLight1: array [0 .. 3] of GLfloat = (-2.0, 0.5, -1.0, 0.0);
  CDiffuse1: array [0 .. 3] of GLfloat = (0.35, 0.30, 0.45, 1.0);
  CAmbient: array [0 .. 3] of GLfloat = (0.28, 0.26, 0.32, 1.0);
  CSpecular: array [0 .. 3] of GLfloat = (0.25, 0.25, 0.25, 1.0);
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
    glClearColor(0.10, 0.05, 0.20, 1.0);
    glClear(GL_COLOR_BUFFER_BIT or GL_DEPTH_BUFFER_BIT);
    DrawBackground;

    glMatrixMode(GL_PROJECTION);
    glLoadIdentity;
    { a tall panel keeps the width of the scene in view }
    LAspect := AWidth / AHeight;
    LFov := C_FOV_DEG;
    if LAspect < 1.2 then
      LFov := Min(75.0, 2.0 * RadToDeg(ArcTan(Tan(DegToRad(0.5 * C_FOV_DEG)) * 1.2 / LAspect)));
    gluPerspective(LFov, LAspect, 5.0, 3000.0);
    glMatrixMode(GL_MODELVIEW);
    glLoadIdentity;
    glTranslatef(0, 0, -Distance);
    glRotatef(Pitch, 1, 0, 0);
    glRotatef(-Yaw, 0, 1, 0);
    { orbit centre: between the shoulder and the hanging hand }
    glTranslatef(-0.6 * C_SHOULDER_X, -(C_SHOULDER_Y - 24.0), 0);
    glLightfv(GL_LIGHT0, GL_POSITION, @CLight0[0]);
    glLightfv(GL_LIGHT1, GL_POSITION, @CLight1[0]);
    glLightfv(GL_LIGHT1, GL_DIFFUSE, @CDiffuse1[0]);
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, @CAmbient[0]);
    glMaterialfv(GL_FRONT, GL_SPECULAR, @CSpecular[0]);
    glMaterialf(GL_FRONT, GL_SHININESS, 24.0);

    FBodyAlpha := 1.0;
    if not AScene.TransparentBody then
    begin
      DrawBody;
      DrawRestingArm;
    end;
    glPushMatrix;
    glTranslatef(C_SHOULDER_X, C_SHOULDER_Y, 0);
    DrawArm(AScene.FlexDeg, AScene.AbdDeg, False);
    if AScene.ShowAxes then
      DrawAxes(AScene);
    glPopMatrix;
    { see-through trunk after the opaque arm and without writing depth, so
      the arm shows through it in every view (extension behind the trunk,
      ISS-116); back faces are culled to keep the trunk a single layer }
    if AScene.TransparentBody then
    begin
      FBodyAlpha := C_BODY_ALPHA;
      glEnable(GL_BLEND);
      glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
      glDepthMask(GL_FALSE);
      glEnable(GL_CULL_FACE);
      DrawBody;
      DrawRestingArm;
      glDisable(GL_CULL_FACE);
      glDepthMask(GL_TRUE);
      glDisable(GL_BLEND);
      FBodyAlpha := 1.0;
    end;
    glPushMatrix;
    glTranslatef(C_SHOULDER_X, C_SHOULDER_Y, 0);
    { transparent parts last, without writing depth }
    if AScene.ShowTarget then
    begin
      glEnable(GL_BLEND);
      glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
      glDepthMask(GL_FALSE);
      DrawArm(AScene.TargetFlexDeg, AScene.TargetAbdDeg, True);
      glDepthMask(GL_TRUE);
      glDisable(GL_BLEND);
    end;
    if AScene.ShowPlanes then
      DrawPlanes;
    DrawSceneLabels(AScene);
    glPopMatrix;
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

"""Cut the reference figures of the Final Project FigureViewer from the
handout (PDF page 1 at 150 dpi, figures from word/media of the .docx) and the
lecture slides "Control Engineering in Biomedical Application 1" (150 dpi).
Nothing is redrawn: only cropping, scaling (max 1200 x 900 px) and palette
reduction. The initials of the lecturer in the window title of the lecturer
program screenshot are masked with the title-bar colour."""

import os
from PIL import Image, ImageOps

OUT = "fig"
os.makedirs(OUT, exist_ok=True)
MAX_W, MAX_H = 1200, 900


def fit(im):
    s = min(MAX_W / im.width, MAX_H / im.height, 1.0)
    if s < 1.0:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return im


def save_rgb(im, name, colors):
    im = fit(im.convert("RGB"))
    q = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.save(os.path.join(OUT, name + ".png"), optimize=True)


def mask(im, box, sample):
    im = im.convert("RGB")
    im.paste(im.getpixel(sample), box)
    return im


def ink_box(im, region, pad=20, thr=200):
    g = im.convert("L")
    sub = g.crop(region)
    inv = ImageOps.invert(sub.point(lambda v: 255 if v > thr else 0))
    b = inv.getbbox()
    x0, y0 = region[0] + b[0] - pad, region[1] + b[1] - pad
    x1, y1 = region[0] + b[2] + pad, region[1] + b[3] + pad
    return im.crop((max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height)))


# R1 handout page 1: title and Problems 1 to 4 (below the header with the names)
save_rgb(ink_box(Image.open("hi/handout-1.png").convert("RGB"), (60, 370, 1180, 1160)), "R01_Problems", 32)
# R2 to R4 handout figures (word/media of the .docx)
save_rgb(Image.open("media/image3.jpg"), "R02_Pendulum", 32)
save_rgb(Image.open("media/image5.jpg"), "R03_Segment_Weights", 32)
save_rgb(Image.open("media/image6.jpg"), "R04_Segment_Lengths", 32)
# R5 to R9 lecture slides
save_rgb(Image.open("hi/ctrl1-19.png"), "R05_Lagrangian", 64)
save_rgb(Image.open("hi/ctrl1-20.png").crop((1488, 110, 1995, 680)), "R06_Runge_Kutta", 32)
save_rgb(Image.open("hi/ctrl1-23.png"), "R07_PID_Loop", 64)
save_rgb(Image.open("hi/ctrl1-45.png"), "R08_Tracking_Control", 64)
save_rgb(Image.open("hi/ctrl1-47.png"), "R09_Adaptive_PID", 64)
# R10 lecturer program in the handout, initials in the window title masked
save_rgb(mask(Image.open("media/image4.jpg"), (428, 0, 470, 17), (485, 7)), "R10_Lecturer_Program", 128)

for f in sorted(os.listdir(OUT)):
    im = Image.open(os.path.join(OUT, f))
    print(f, im.size, im.mode, os.path.getsize(os.path.join(OUT, f)))

"""Cut the reference figures of Assignment 5 for FigureViewer.

Sources (nothing is redrawn; only scaling to at most 1200 x 900 px and
palette reduction):
  hi/s150-NN.png    slides 53, 59 and 63 of "Control Engineering in
                    Biomedical Application 2", whole slide, 150 dpi
                    (pdftoppm -r 150)
  media/imageN.*    pictures embedded in the problem sheet "Knee joint model
                    parameter identification" (word/media of the .docx),
                    as embedded, no upscaling

Usage: python3 crops_a5.py <hi dir> <media dir> <out dir>
"""

import os
import sys
from PIL import Image

HI, MEDIA, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
MAX_W, MAX_H = 1200, 900


def fit(im):
    s = min(MAX_W / im.width, MAX_H / im.height, 1.0)
    if s < 1.0:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return im


def save(im, name, colors):
    im = fit(im.convert("RGB"))
    q = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.save(os.path.join(OUT, name + ".png"), optimize=True)
    print(name, q.size)


# pictures of the problem sheet, as embedded
for name, src, colors in [
    ("ref01_pendulum_test", "image6.png", 32),
    ("ref02_knee_angle_data", "image7.png", 64),
    ("ref04_lse_loop", "image3.png", 32),
    ("ref05_error_surface", "image1.jpeg", 64),
    ("ref06_lse_example", "image2.png", 64),
]:
    save(Image.open(os.path.join(MEDIA, src)), name, colors)

# lecture slides, whole slide
for name, src in [
    ("ref03_leg_model", "s150-53.png"),
    ("ref07_gradient_adaptation", "s150-63.png"),
    ("ref08_passive_test", "s150-59.png"),
]:
    save(Image.open(os.path.join(HI, src)), name, 128)

"""Cut the reference figures of Assignment 4 for FigureViewer.

Sources (nothing is redrawn; only cropping, scaling, palette reduction and,
for the three screenshots of the lecturer's MPC.exe, masking of "(C) AA" in
the window title with the colour of the title bar):
  hi/mpc-NN.png  slides of "Model Predictive Control", 150 dpi (pdftoppm -r 150)
  hi/ssr-N.png   pages of "State Space Model Program", 150 dpi
  media/imageN.jpg  pictures embedded in the problem sheet (word/media)
  shots/*.png    screenshots of the lecturer's MPC.exe (1917 x 1078 px)

Usage: python3 crops_a4.py <hi dir> <media dir> <shots dir> <out dir>
"""

import os
import sys
from PIL import Image

HI, MEDIA, SHOTS, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
MAX_W, MAX_H = 1200, 900


def fit(im):
    s = min(MAX_W / im.width, MAX_H / im.height, 1.0)
    if s < 1.0:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return im


def save_rgb(im, name, colors):
    im = fit(im.convert("RGB"))
    q = im.quantize(
        colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    q.save(os.path.join(OUT, name + ".png"), optimize=True)


def mask(im, box, sample):
    im = im.convert("RGB")
    im.paste(im.getpixel(sample), box)
    return im


# lecturer slides and SSR pages, whole page
for name, src in [
    ("ref01_mpc_structure", "mpc-16"),
    ("ref03_bilinear", "mpc-11"),
    ("ref04_step_model", "mpc-12"),
    ("ref05_ssr_hankel", "ssr-1"),
    ("ref06_ssr_svd", "ssr-2"),
    ("ref08_observer_error", "mpc-25"),
    ("ref09_discrete_ss", "mpc-10"),
    ("ref13_mpc_observer", "mpc-21"),
]:
    save_rgb(Image.open(os.path.join(HI, src + ".png")), name, 64)

# pictures of the problem sheet, as embedded (no upscaling)
for name, src in [
    ("ref02_ss_block", "image1.jpg"),
    ("ref07_observer_block", "image4.jpg"),
    ("ref12_plant_observer", "image2.jpg"),
]:
    save_rgb(Image.open(os.path.join(MEDIA, src)), name, 64)

# lecturer program: window content x 0..1340, y 0..680; "(C) AA" masked
# boxes found from the dark text columns of rows 9..22 of the title bar
CONTENT = (0, 0, 1340, 680)
for name, src, box, sample in [
    (
        "ref10_lecturer_discretisation",
        "59ff3229-image.png",
        (362, 5, 410, 27),
        (600, 14),
    ),
    ("ref11_lecturer_ssmodel", "bcbc8286-image.png", (472, 5, 520, 27), (700, 14)),
    ("ref14_lecturer_observer", "d2c0233e-image.png", (472, 5, 520, 27), (700, 14)),
]:
    im = mask(Image.open(os.path.join(SHOTS, src)), box, sample)
    save_rgb(im.crop(CONTENT), name, 128)

for f in sorted(os.listdir(OUT)):
    im = Image.open(os.path.join(OUT, f))
    print(f, im.size, im.mode, os.path.getsize(os.path.join(OUT, f)))

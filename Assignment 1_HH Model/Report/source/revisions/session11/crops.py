"""Cut the reference figures for FigureViewer from the lecturer slides and the
1952 paper. Slides: 150 dpi renders in hi/. Paper: rendered here at 300 dpi.
Nothing is redrawn; only cropping, scaling, palette reduction and (for three
screenshots) masking of the lecturer's name in the window title."""

import os
import subprocess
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
    q = im.quantize(
        colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    q.save(os.path.join(OUT, name + ".png"), optimize=True)


def save_gray(im, name):
    im = fit(im.convert("L"))
    q = im.quantize(
        colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    q.save(os.path.join(OUT, name + ".png"), optimize=True)


def mask(im, box, sample):
    im = im.convert("RGB")
    col = im.getpixel(sample)
    im.paste(col, box)
    return im


def ink_box(im, region, pad=24, thr=150):
    sub = im.crop(region)
    inv = ImageOps.invert(sub.point(lambda v: 255 if v > thr else 0))
    b = inv.getbbox()
    x0, y0 = region[0] + b[0] - pad, region[1] + b[1] - pad
    x1, y1 = region[0] + b[2] + pad, region[1] + b[3] + pad
    return im.crop((max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height)))


# lecturer slides, whole slide
for name, src, colors in [
    ("ref01_overview", "hs-02", 64),
    ("ref04_apg_model", "hs-05", 64),
    ("ref07_cf_condition", "hs-07", 64),
    ("ref11_app", "hs-09", 64),
    ("ref13_pde", "hs-10", 64),
    ("ref12_heatflow", "hm-9", 64),
]:
    save_rgb(Image.open("hi/" + src + ".png"), name, colors)

# lecturer simulator screenshots: name in the window title masked
save_rgb(
    mask(Image.open("hi/hs-06.png"), (357, 144, 566, 168), (600, 156)),
    "ref05_apg_result",
    128,
)
save_rgb(
    mask(Image.open("hi/hs-08.png"), (504, 170, 792, 192), (850, 181)),
    "ref08_cf_result",
    128,
)
save_rgb(
    mask(Image.open("hi/hs-11.png"), (383, 282, 592, 310), (650, 296)),
    "ref14_app_result",
    128,
)

# circuit crops from the "Hodgkin-Huxley Neuron Model" slides
save_rgb(Image.open("hi/hm-3.png").crop((245, 350, 1690, 1010)), "ref02_circuit", 64)
save_rgb(
    Image.open("hi/hm-5.png").crop((350, 300, 1570, 990)), "ref09_passive_line", 64
)
save_rgb(Image.open("hi/hm-7.png").crop((350, 370, 1300, 1060)), "ref10_hh_line", 64)

# Hodgkin and Huxley 1952, figures with their captions (page numbers of the PDF)
for page, name, region in [
    (2, "ref03_hh1952_fig1", (100, 415, 1700, 1258)),
    (35, "ref06_hh1952_fig20", (180, 570, 1720, 2000)),
    (31, "ref15_hh1952_fig17", (250, 805, 1720, 1585)),
]:
    base = "p300-" + str(page)
    if not os.path.exists(base + ".png"):
        subprocess.run(
            [
                "pdftoppm",
                "-r",
                "300",
                "-gray",
                "-singlefile",
                "-f",
                str(page),
                "-l",
                str(page),
                "-png",
                "hh45.pdf",
                base,
            ],
            check=True,
        )
    pg = Image.open(base + ".png").convert("L")
    save_gray(ink_box(pg, region), name)

for f in sorted(os.listdir(OUT)):
    im = Image.open(os.path.join(OUT, f))
    print(f, im.size, im.mode, os.path.getsize(os.path.join(OUT, f)))

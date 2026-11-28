"""Write the film frames from the Gemini originals in gemini/ (kept out of git) to img/film/, the 9:16
phone frames (`*-m` in gemini/, aligned to the day frame) and the share image img/og.jpg.

  python3 tools/keyframes.py

The four originals are one edit chain from one camera (see GEMINI.md), about 1376 x 768. The 9:16
frames were generated from the day frame; each is scaled and moved so its media wall lands on the day
frame's (PHONE holds the measured wall points). Without a `*-m` original a centre crop of the wide frame is used.
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "gemini")
OUT = os.path.join(ROOT, "img", "film")
NAMES = ["1-plan", "2-doku", "3-gunduz", "4-aksam"]
WIDE = (1280, 714)
TALL = (720, 1290)
CX = 0.52  # centre of the phone crop on the wide frame (the media wall and the table)


# measured on the 768 x 1376 originals: (point on the wall in the frame, scale to apply) so that the slat
# panel's top-left corner of each frame lands on the day frame's REF point.
REF = (205, 577)
PHONE = {
    "3-gunduz-m": ((205, 577), 1.0),
    "4-aksam-m": ((204, 583), 1.0),
    "2-doku-m": ((141, 532), 0.82),   # shot closer: shrink to match
    "1-plan-m": ((205, 585), 1.0),
}


def align(im, pt, s):
    """Scale by s and move so pt lands on REF. Where the shrunk picture no longer reaches the edge, a heavily
    blurred mirror of it fills in (a soft wash of wall and floor, no doubled objects)."""
    import numpy as np
    from PIL import ImageFilter
    pad = 260
    def padded(img):
        return Image.fromarray(np.pad(np.asarray(img), ((pad, pad), (pad, pad), (0, 0)), mode="reflect"))
    # output (x, y) samples input pt + (out - REF) / s
    coef = (1 / s, 0, pt[0] - REF[0] / s + pad, 0, 1 / s, pt[1] - REF[1] / s + pad)
    sharp = padded(im).transform(im.size, Image.AFFINE, coef, Image.BICUBIC)
    if s >= 1:
        return sharp
    soft = padded(im.filter(ImageFilter.GaussianBlur(45))).transform(im.size, Image.AFFINE, coef, Image.BICUBIC)
    inside = Image.new("L", im.size, 255)
    mask = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    mask.paste(inside, (pad, pad))
    mask = mask.transform(im.size, Image.AFFINE, coef, Image.BILINEAR).filter(ImageFilter.GaussianBlur(14))
    return Image.composite(sharp, soft, mask)


def find(name):
    for ext in (".webp", ".png", ".jpg", ".jpeg"):
        p = os.path.join(SRC, name + ext)
        if os.path.exists(p):
            return p


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in NAMES:
        im = Image.open(find(name)).convert("RGB")
        im.resize(WIDE, Image.LANCZOS).save(os.path.join(OUT, name + ".webp"), "WEBP", quality=86, method=6)
        real = find(name + "-m")
        if real:
            tall = Image.open(real).convert("RGB")
            if name + "-m" in PHONE:
                tall = align(tall, *PHONE[name + "-m"])
            tall = tall.resize(TALL, Image.LANCZOS)
        else:
            s = TALL[1] / im.height
            big = im.resize((round(im.width * s), TALL[1]), Image.LANCZOS)
            x0 = max(0, min(big.width - TALL[0], round(CX * big.width - TALL[0] / 2)))
            tall = big.crop((x0, 0, x0 + TALL[0], TALL[1]))
        tall.save(os.path.join(OUT, name + "-m.webp"), "WEBP", quality=86, method=6)
        print(name, im.size, "->", WIDE, TALL)
    ev = Image.open(find("4-aksam")).convert("RGB")
    h = round(ev.height * 1200 / ev.width)
    ev = ev.resize((1200, h), Image.LANCZOS).crop((0, (h - 630) // 2, 1200, (h - 630) // 2 + 630))
    ev.save(os.path.join(ROOT, "img", "og.jpg"), "JPEG", quality=86, progressive=True)


if __name__ == "__main__":
    main()

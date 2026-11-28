"""Write the film frames from the Gemini originals in gemini/ (kept out of git) to img/film/, the 9:16
phone frames (centre crops of the wide ones, until real 9:16 frames exist) and the share image img/og.jpg.

  python3 tools/keyframes.py

The four originals are one edit chain from one camera (see GEMINI.md), about 1376 x 768. If you later get
true 9:16 versions (`*-m` in gemini/), they are used instead of the crops.
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "gemini")
OUT = os.path.join(ROOT, "img", "film")
NAMES = ["1-plan", "2-doku", "3-gunduz", "4-aksam"]
WIDE = (1280, 714)
TALL = (572, 1024)
CX = 0.52  # centre of the phone crop on the wide frame (the media wall and the table)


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
            tall = Image.open(real).convert("RGB").resize(TALL, Image.LANCZOS)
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

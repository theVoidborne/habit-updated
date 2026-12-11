"""Square product shot for the Breathe Well window, cut from the live poster without its copy.
The strip under the jar is mirrored counter stone and sits behind the card's dark band.

    "../../Kalakaar/.tools/effects-studio/.venv/bin/python" tools/crop_best.py
"""
import os

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "site-live", "cdn", "shop", "files", "Breathe_Well_Infusion_Still_Life.png")
OUT = os.path.join(ROOT, "src", "assets", "cdn", "shop", "t", "25", "assets", "habit-best-breathe.jpg")

top = Image.open(SRC).convert("RGB").crop((65, 235, 1035, 975))
side, h = top.size
square = Image.new("RGB", (side, side))
square.paste(top, (0, 0))
y = h
strip = ImageOps.flip(top.crop((0, h - 80, side, h)))
while y < side:
    square.paste(strip, (0, y))
    strip = ImageOps.flip(strip)
    y += strip.height
square.save(OUT, quality=90)
print("wrote", OUT, square.size)

# the promo banner: the same still life, wide, with no lettering above or below
WIDE = os.path.join(os.path.dirname(OUT), "habit-banner-breathe.jpg")
Image.open(SRC).convert("RGB").crop((38, 238, 1048, 968)).save(WIDE, quality=90)
print("wrote", WIDE)

#!/usr/bin/env python3
"""Generate favicons, app icons and the OG image for Verb Conjugator.
Hard colour #006064 on white / white on colour, letter mark "V"."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLOUR = (0, 96, 100)  # #006064
WHITE = (255, 255, 255)


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def mark(size, bg, fg, letter="V"):
    img = Image.new("RGB", (size, size), bg)
    d = ImageDraw.Draw(img)
    f = font(int(size * 0.72))
    d.text((size / 2, size / 2), letter, font=f, fill=fg, anchor="mm")
    return img


def save(img, name):
    img.save(os.path.join(ROOT, name))
    print("wrote", name, img.size)


save(mark(32, COLOUR, WHITE), "favicon-32.png")
save(mark(16, COLOUR, WHITE), "favicon-16.png")
save(mark(180, COLOUR, WHITE), "apple-touch-icon.png")
save(mark(192, COLOUR, WHITE), "icon-192.png")
save(mark(512, COLOUR, WHITE), "icon-512.png")

# OG image 1200x630: colour field, big mark + name + tagline
og = Image.new("RGB", (1200, 630), COLOUR)
d = ImageDraw.Draw(og)
d.text((80, 150), "V", font=font(300), fill=WHITE)
d.text((330, 190), "Verb Conjugator", font=font(96), fill=WHITE)
d.text((334, 320), "Spanish · French · Portuguese", font=font(52), fill=WHITE)
d.text((334, 400), "Every tense. One page. No sign-up.", font=font(44), fill=WHITE)
os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
og.save(os.path.join(ROOT, "assets", "og.png"))
print("wrote assets/og.png", og.size)

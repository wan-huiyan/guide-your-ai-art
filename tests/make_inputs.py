"""Draw the synthetic start images for first-frame.test.mjs: python3 make_inputs.py <folder>."""
import random
import sys

from PIL import Image, ImageDraw

out = sys.argv[1]
CREAM, INK = (251, 248, 241), (40, 36, 32)

# A drawn character on a flat background, the hard case: most pixels are identical.
art = Image.new("RGB", (1280, 720), CREAM)
d = ImageDraw.Draw(art)
d.ellipse([520, 90, 760, 330], outline=INK, width=8, fill=(245, 205, 175))
d.ellipse([585, 190, 615, 220], fill=INK)
d.ellipse([675, 180, 700, 215], fill=INK)
d.arc([600, 230, 690, 285], 10, 170, fill=INK, width=6)
d.polygon([(560, 330), (720, 330), (800, 600), (480, 600)], fill=(120, 150, 205), outline=INK, width=8)
d.line([(560, 390), (430, 470)], fill=INK, width=14)
d.line([(722, 385), (880, 340)], fill=INK, width=14)
d.rectangle([550, 600, 600, 670], fill=INK)
d.rectangle([680, 600, 750, 660], fill=INK)
d.ellipse([880, 305, 940, 365], fill=(215, 95, 70))
d.ellipse([200, 520, 300, 640], fill=(116, 170, 99))
d.rectangle([1040, 120, 1130, 200], fill=(230, 190, 60))
art.save(out + "/art.png")

# A busy scene: blocks of colour everywhere.
rng = random.Random(7)
scene = Image.new("RGB", (800, 800), (90, 110, 130))
d = ImageDraw.Draw(scene)
for _ in range(160):
    x, y = rng.randrange(800), rng.randrange(800)
    box = [x, y, x + rng.randrange(20, 140), y + rng.randrange(20, 140)]
    getattr(d, rng.choice(["rectangle", "ellipse"]))(box, fill=tuple(rng.randrange(256) for _ in range(3)))
scene.save(out + "/scene.png")

# Same kind of picture, different content.
other = Image.new("RGB", (1280, 720), CREAM)
d = ImageDraw.Draw(other)
d.rectangle([100, 100, 420, 620], fill=(120, 60, 140), outline=INK, width=8)
d.polygon([(700, 80), (1150, 660), (520, 660)], fill=(70, 160, 160), outline=INK, width=8)
other.save(out + "/other.png")

Image.new("RGB", (1280, 720), CREAM).save(out + "/blank.png")

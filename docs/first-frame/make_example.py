#!/usr/bin/env python3
"""Build the README example: a made-up start image, a clip cropped on purpose, and the check's output.

    python3 docs/first-frame/make_example.py

Writes start.png, clip.mp4, output.txt and crop.png next to this file.
Needs ffmpeg, numpy and pillow. Everything here is synthetic.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CHECK = ROOT / "plugins/guide-your-ai-art/skills/guide-your-ai-art/scripts/check_first_frame.py"
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")


def start_image():
    ink, cream = (40, 36, 32), (251, 248, 241)
    image = Image.new("RGB", (1280, 720), cream)
    d = ImageDraw.Draw(image)
    d.ellipse([520, 80, 760, 320], outline=ink, width=8, fill=(245, 205, 175))
    for x in (590, 672):
        d.ellipse([x, 180, x + 26, 212], fill=ink)
    d.arc([600, 222, 690, 278], 10, 170, fill=ink, width=7)
    d.polygon([(560, 320), (720, 320), (800, 600), (480, 600)], fill=(120, 150, 205), outline=ink, width=8)
    d.line([(560, 390), (240, 300)], fill=ink, width=16)
    d.line([(720, 390), (1040, 300)], fill=ink, width=16)
    d.ellipse([170, 230, 270, 330], fill=(215, 95, 70), outline=ink, width=8)   # a balloon in one hand
    d.ellipse([1010, 230, 1110, 330], fill=(116, 170, 99), outline=ink, width=8)  # and one in the other
    for x in (550, 680):
        d.rectangle([x, 600, x + 60, 670], fill=ink)
    return image


def main():
    start = start_image()
    start.save(HERE / "start.png")
    # Do to it what a tool does when it is asked for a square video: crop the middle.
    subprocess.run([FFMPEG, "-y", "-v", "error", "-loop", "1", "-i", str(HERE / "start.png"),
                    "-t", "1", "-r", "8", "-vf", "crop=720:720:280:0,scale=480:480",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(HERE / "clip.mp4")], check=True)
    done = subprocess.run([sys.executable, str(CHECK), "start.png", "clip.mp4"],
                          cwd=HERE, capture_output=True, text=True)
    if done.returncode != 1 or "CROPPED" not in done.stdout:
        sys.exit("expected a CROPPED verdict, got:\n" + done.stdout + done.stderr)
    (HERE / "output.txt").write_text("$ check_first_frame.py start.png clip.mp4\n" + done.stdout)

    # The picture: the start image with the region the check reported.
    x0, x1, y0, y1 = map(int, re.search(r"x (\d+) to (\d+) and y (\d+) to (\d+)", done.stdout).groups())
    marked = start.copy()
    ImageDraw.Draw(marked).rectangle([x0, y0, x1 - 1, y1 - 1], outline=(220, 30, 30), width=10)
    frame = subprocess.run([FFMPEG, "-v", "error", "-i", str(HERE / "clip.mp4"), "-frames:v", "1",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    frame0 = Image.frombytes("RGB", (480, 480), frame.stdout).resize((360, 360))
    sheet = Image.new("RGB", (640 + 30 + 360, 360), (255, 255, 255))
    sheet.paste(marked.resize((640, 360), Image.LANCZOS), (0, 0))
    sheet.paste(frame0, (670, 0))
    ImageDraw.Draw(sheet).rectangle([670, 0, 1029, 359], outline=(220, 30, 30), width=5)
    sheet.save(HERE / "crop.png", optimize=True)
    print(done.stdout)


if __name__ == "__main__":
    main()

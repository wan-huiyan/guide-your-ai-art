#!/usr/bin/env python3
"""Did the video tool crop the picture you gave it?

    python3 check_first_frame.py your_image.png clip.mp4

Takes frame 0 of the clip and finds where it sits in your image.

Verdicts and exit codes:
  0  SAME        frame 0 is your whole picture (resizing and compression are fine)
  1  CROPPED     frame 0 is only part of your picture (the part kept is printed)
  1  PADDED      your whole picture sits inside a larger frame with plain bars
  1  STRETCHED   your whole picture, squeezed to a different shape
  3  CANNOT TELL frame 0 is a different picture, or there is too little detail
  2  an input could not be read

Needs ffmpeg on PATH (or set FFMPEG), numpy and pillow.
"""
import argparse
import os
import subprocess
import sys
import tempfile

try:
    import numpy as np
    from PIL import Image, ImageOps
except ImportError as error:
    print("check_first_frame: needs numpy and pillow (%s)" % error, file=sys.stderr)
    sys.exit(2)

COARSE = 96        # long side of frame 0 during the first search, in pixels
FINE = 200         # long side during the final fit
WORK = 720         # long side of the pictures the final fit reads from
GOOD = 0.90        # correlation needed to call it the same picture
MARGIN = 0.01      # a crop or pad must beat "whole picture" by this much
TOLERANCE = 0.02   # a side off by less than this is rounding, not a change
SMALLEST = 0.35    # smallest crop (or shrink) searched, as a share of the full size
FLAT = 2.0         # standard deviation (0-255) below which there is no detail


class BadInput(Exception):
    pass


def first_frame(clip):
    if not os.path.isfile(clip):
        raise BadInput("no such file: %s" % clip)
    with tempfile.TemporaryDirectory() as folder:
        out = os.path.join(folder, "frame0.png")
        command = [os.environ.get("FFMPEG", "ffmpeg"), "-v", "error", "-i", clip,
                   "-vf", "scale='trunc(iw*sar)':ih,setsar=1", "-frames:v", "1", out]
        try:
            done = subprocess.run(command, capture_output=True, text=True)
        except FileNotFoundError:
            raise BadInput("ffmpeg not found")
        if done.returncode or not os.path.isfile(out):
            raise BadInput("ffmpeg could not read %s: %s" % (clip, done.stderr.strip()))
        with Image.open(out) as image:
            return image.convert("RGB")


def load_input(path, backdrop):
    try:
        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image).convert("RGBA")
    except (OSError, Image.DecompressionBombError) as error:
        raise BadInput("cannot read %s: %s" % (path, error))
    base = Image.new("RGBA", image.size, backdrop + (255,))
    return Image.alpha_composite(base, image).convert("RGB")


def corner_colour(image):
    a = np.asarray(image)
    k = max(1, min(a.shape[:2]) // 20)
    corners = np.concatenate([a[:k, :k], a[:k, -k:], a[-k:, :k], a[-k:, -k:]])
    return tuple(int(v) for v in np.median(corners.reshape(-1, 3), axis=0))


def gray(image):
    return np.asarray(image.convert("L"), dtype=np.float64)


def correlation_map(big, small):
    """Correlation of `small` with every same-sized window of `big` (-1 where a window is flat)."""
    H, W = big.shape
    h, w = small.shape
    t = small - small.mean()
    norm = np.sqrt((t * t).sum())
    product = np.fft.irfft2(np.fft.rfft2(big) * np.fft.rfft2(t[::-1, ::-1], (H, W)), (H, W))
    product = product[h - 1:, w - 1:]

    def window_sums(a):
        s = np.zeros((H + 1, W + 1))
        s[1:, 1:] = a.cumsum(0).cumsum(1)
        return s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]

    variance = window_sums(big * big) - window_sums(big) ** 2 / (h * w)
    ok = variance > h * w * FLAT ** 2
    return np.where(ok, product / (np.sqrt(np.where(ok, variance, 1)) * norm), -1.0)


class Reference:
    """Colour correlation against one fixed image; ignores brightness and contrast shifts."""

    def __init__(self, image):
        self.size = image.size
        self.values, self.energy = self._centred(image)

    @staticmethod
    def _centred(image):
        a = np.array(image, dtype=np.float32).reshape(-1, 3)
        a -= a.mean(axis=0)
        a = a.ravel()
        energy = float(np.dot(a, a))
        return a, energy if energy >= a.size / 3 * FLAT ** 2 else 0.0

    def score(self, image):
        values, energy = self._centred(image)
        if not energy or not self.energy:
            return -1.0
        return float(np.dot(values, self.values)) / (energy * self.energy) ** 0.5


def scaled(image, factor):
    size = (max(1, round(image.width * factor)), max(1, round(image.height * factor)))
    return image.resize(size, Image.BILINEAR)


def coarse_search(source, frame):
    """Best rough placements. Returns [(score, mode, box)]; box is in source pixels for
    'crop' and in frame pixels for 'pad'."""
    small = scaled(frame, COARSE / max(frame.size))
    fw, fh = small.size
    # The largest window with the frame's shape that fits in the source, and
    # the largest size of the whole source that fits in the frame.
    full_w = min(source.width, source.height * frame.width / frame.height)
    fit = min(fw / source.width, fh / source.height)
    found = []
    for share in np.geomspace(SMALLEST, 1.0, 40):
        # Crop: frame 0 is a window of the source.
        factor = fw / (full_w * share)
        resized = scaled(source, factor)
        if resized.width >= fw - 1 and resized.height >= fh - 1:
            resized_w, resized_h = max(resized.width, fw), max(resized.height, fh)
            resized = source.resize((resized_w, resized_h), Image.BILINEAR)
            scores = correlation_map(gray(resized), gray(small))
            y, x = np.unravel_index(np.argmax(scores), scores.shape)
            sx, sy = source.width / resized_w, source.height / resized_h
            found.append((scores[y, x], "crop", (x * sx, y * sy, fw * sx, fh * sy)))
        # Pad: the whole source is a window of frame 0.
        inner = scaled(source, fit * share)
        if 8 <= inner.width <= fw and 8 <= inner.height <= fh:
            scores = correlation_map(gray(small), gray(inner))
            y, x = np.unravel_index(np.argmax(scores), scores.shape)
            sx, sy = frame.width / fw, frame.height / fh
            found.append((scores[y, x], "pad", (x * sx, y * sy, inner.width * sx, inner.height * sy)))
    return found


def refine(source, frame, mode, box):
    """Nudge position and size until the correlation stops improving."""
    outer = source if mode == "crop" else frame
    other = frame if mode == "crop" else source
    shrink = min(1.0, WORK / max(outer.size))
    outer = scaled(outer, shrink)
    x, y, w, h = (v * shrink for v in box)
    ratio = h / w
    reference = Reference(scaled(other, min(1.0, FINE / max(other.size))))

    def clamp(x, y, w):
        w = min(w, outer.width, outer.height / ratio)
        return (min(max(x, 0.0), outer.width - w), min(max(y, 0.0), outer.height - w * ratio), w)

    def score(x, y, w):
        if w < 1 or w * ratio < 1:  # thinner than a pixel: nothing to compare
            return -1.0
        return reference.score(outer.resize(reference.size, Image.BILINEAR,
                                            box=(x, y, x + w, min(outer.height, y + w * ratio))))

    x, y, w = clamp(x, y, w)
    best = score(x, y, w)
    step = outer.width / 80
    anchors = ((0, 0), (1, 0), (0.5, 0.5), (0, 1), (1, 1))  # corners and centre
    while step > outer.width / 1000:
        moves = [(x + step, y, w), (x - step, y, w), (x, y + step, w), (x, y - step, w)]
        moves += [(x - dx * step, y - dy * step * ratio, w + step) for dx, dy in anchors]
        moves += [(x + dx * step, y + dy * step * ratio, w - step) for dx, dy in anchors]
        top, spot = max((score(*c), c) for c in (clamp(*move) for move in moves))
        if top > best + 1e-5:
            best, (x, y, w) = top, spot
        else:
            step /= 2
    return best, tuple(v / shrink for v in (x, y, w, w * ratio))


def bars_are_plain(frame, box):
    """True if everything outside `box` is plain colour, band by band."""
    a = np.asarray(frame, dtype=np.float64)
    x, y, w, h = box
    left, top = int(x), int(y)
    right, bottom = int(np.ceil(x + w)), int(np.ceil(y + h))
    edge = 2  # skip the blurred pixels next to the picture
    bands = [a[:max(0, top - edge)], a[bottom + edge:],
             a[top:bottom, :max(0, left - edge)], a[top:bottom, right + edge:]]
    return all(band.size == 0 or band.std(axis=(0, 1)).max() < 10 for band in bands)


def judge(source, frame):
    """-> (verdict, exit code, explanation lines)"""
    W, H = source.size
    w, h = frame.size
    if gray(source).std() < FLAT or gray(frame).std() < FLAT:
        return "CANNOT TELL", 3, ["one of the pictures is plain colour, so there is nothing to line up"]

    target = Reference(scaled(frame, min(1.0, FINE / max(frame.size))))
    whole = target.score(source.resize(target.size, Image.BILINEAR))

    best = {}
    for mode in ("crop", "pad"):
        rough = sorted((c for c in coarse_search(source, frame) if c[1] == mode),
                       key=lambda c: -c[0])[:2]
        fitted = [refine(source, frame, mode, box) for _, _, box in rough]
        if fitted:
            best[mode] = max(fitted)

    crop_score, crop_box = best.get("crop", (-1.0, None))
    pad_score, pad_box = best.get("pad", (-1.0, None))

    # A crop that keeps (almost) everything is not a crop, and nor is such a pad:
    # its score counts towards "whole picture" instead.
    if crop_box and (crop_box[2] >= W * (1 - TOLERANCE) and crop_box[3] >= H * (1 - TOLERANCE)):
        whole, crop_score = max(whole, crop_score), -1.0
    if pad_box and (pad_box[2] >= w * (1 - TOLERANCE) and pad_box[3] >= h * (1 - TOLERANCE)):
        whole, pad_score = max(whole, pad_score), -1.0
    if pad_box and not bars_are_plain(frame, pad_box):
        pad_score = -1.0

    top = max(crop_score, pad_score)
    if top >= GOOD and top > whole + MARGIN:
        note = "match %.3f (whole picture resized into the frame: %.3f)" % (top, max(whole, 0))
        if crop_score >= pad_score:
            x, y, cw, ch = crop_box
            return "CROPPED", 1, [
                "frame 0 shows x %d to %d and y %d to %d of your %dx%d image" % (
                    round(x), round(x + cw), round(y), round(y + ch), W, H),
                "kept %d%% of the width and %d%% of the height" % (
                    round(100 * cw / W), round(100 * ch / H)),
                "the tool did this to your input; a new prompt will not undo it", note]
        x, y, pw, ph = pad_box
        return "PADDED", 1, [
            "your whole image sits at x %d to %d, y %d to %d of the %dx%d frame" % (
                round(x), round(x + pw), round(y), round(y + ph), w, h),
            "the rest of the frame is plain colour", note]

    if whole >= GOOD:
        stretch = (w / W) / (h / H)
        if abs(stretch - 1) > TOLERANCE:
            return "STRETCHED", 1, [
                "your whole image, %d%% as wide as it should be for its height" % round(100 * stretch),
                "match %.3f" % whole]
        return "SAME", 0, ["frame 0 is your whole image", "match %.3f" % whole]

    return "CANNOT TELL", 3, [
        "frame 0 does not line up with your image (best match %.3f, need %.2f)" % (
            max(whole, top, 0), GOOD),
        "it may be a redrawn or different picture; look at both side by side"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Did the video tool crop your start image?")
    parser.add_argument("image", help="the start image you gave the tool")
    parser.add_argument("clip", help="the video or GIF it returned")
    parser.add_argument("--save-frame", metavar="PNG", help="also save frame 0 here")
    args = parser.parse_args(argv)
    try:
        frame = first_frame(args.clip)
        source = load_input(args.image, corner_colour(frame))
    except BadInput as error:
        print("check_first_frame: %s" % error, file=sys.stderr)
        return 2
    if args.save_frame:
        frame.save(args.save_frame)
    try:
        verdict, code, lines = judge(source, frame)
    except Exception as error:  # Python would exit 1, which here means "cropped"
        print("check_first_frame: could not compare: %r" % error, file=sys.stderr)
        return 2
    print("your image %dx%d, frame 0 %dx%d" % (source.size + frame.size))
    print(verdict)
    for line in lines:
        print("  " + line)
    return code


if __name__ == "__main__":
    sys.exit(main())

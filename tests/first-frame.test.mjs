// check_first_frame.py on clips made here with ffmpeg from synthetic pictures.
// Needs ffmpeg, python3, numpy and pillow. Fails, never skips, without them.
import { test, before } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SCRIPT = resolve(HERE, "../plugins/guide-your-ai-art/skills/guide-your-ai-art/scripts/check_first_frame.py");
const FFMPEG = process.env.FFMPEG || "ffmpeg";
const dir = mkdtempSync(join(tmpdir(), "first-frame-"));
const file = (name) => join(dir, name);

before(() => {
  execFileSync("python3", [join(HERE, "make_inputs.py"), dir]);
});

// A short H.264 clip (lossy, like a generator's output) with `filter` applied to the picture.
function clip(input, filter, name, extra = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26"]) {
  execFileSync(FFMPEG, ["-y", "-v", "error", "-loop", "1", "-i", file(input), "-t", "0.5",
    "-vf", filter, "-r", "8", ...extra, file(name)]);
  return file(name);
}

function check(input, video) {
  const run = spawnSync("python3", [SCRIPT, file(input), video], { encoding: "utf8" });
  const lines = run.stdout.split("\n");
  const region = run.stdout.match(/x (\d+) to (\d+),? (?:and )?y (\d+) to (\d+)/);
  return { code: run.status, verdict: lines[1], region: region && region.slice(1).map(Number),
    text: run.stdout + run.stderr };
}

function expect(result, verdict, code) {
  assert.equal(result.verdict, verdict, result.text);
  assert.equal(result.code, code, result.text);
}

// Each side of the reported region within `slack` pixels of the truth.
function near(result, truth, slack) {
  assert.ok(result.region, result.text);
  truth.forEach((value, i) => assert.ok(Math.abs(result.region[i] - value) <= slack,
    `region ${result.region} should be about ${truth}`));
}

test("resized and compressed is the same picture", () => {
  expect(check("art.png", clip("art.png", "scale=640:360", "same.mp4")), "SAME", 0);
  expect(check("scene.png", clip("scene.png", "scale=512:512", "same2.mp4")), "SAME", 0);
});

test("a slight colour shift is still the same picture", () => {
  expect(check("art.png", clip("art.png", "scale=960:540,eq=brightness=0.04:saturation=1.08", "shift.mp4")), "SAME", 0);
});

test("a couple of pixels of rounding is not a crop", () => {
  expect(check("art.png", clip("art.png", "crop=1276:718,scale=640:360", "round.mp4")), "SAME", 0);
});

test("a centre crop to square is reported with the region kept", () => {
  const result = check("art.png", clip("art.png", "crop=720:720:280:0", "centre.mp4"));
  expect(result, "CROPPED", 1);
  near(result, [280, 1000, 0, 720], 12);
});

test("an off-centre crop is found where it really is", () => {
  const result = check("art.png", clip("art.png", "crop=640:640:330:40,scale=480:480", "off.mp4"));
  expect(result, "CROPPED", 1);
  near(result, [330, 970, 40, 680], 12);
});

test("a zoom with the same shape is a crop", () => {
  const result = check("scene.png", clip("scene.png", "crop=640:640:80:80,scale=800:800", "zoom.mp4"));
  expect(result, "CROPPED", 1);
  near(result, [80, 720, 80, 720], 12);
});

test("a small 6% zoom is still caught", () => {
  expect(check("art.png", clip("art.png", "crop=1204:678:38:21,scale=1280:720", "small.mp4")), "CROPPED", 1);
});

test("the line between rounding and cropping: 1.5% off reads as SAME, 3% as CROPPED", () => {
  expect(check("art.png", clip("art.png", "crop=1260:708:10:6,scale=1280:720", "a15.mp4")), "SAME", 0);
  expect(check("art.png", clip("art.png", "crop=1242:698:19:11,scale=1280:720", "a30.mp4")), "CROPPED", 1);
  expect(check("scene.png", clip("scene.png", "crop=788:788:6:6,scale=800:800", "s15.mp4")), "SAME", 0);
  expect(check("scene.png", clip("scene.png", "crop=776:776:12:12,scale=800:800", "s30.mp4")), "CROPPED", 1);
});

test("bars are reported as padding, not cropping", () => {
  const result = check("art.png", clip("art.png", "scale=640:360,pad=640:640:0:140:black", "bars.mp4"));
  expect(result, "PADDED", 1);
  near(result, [0, 640, 140, 500], 8);
});

test("a squeezed picture is reported as stretched", () => {
  expect(check("art.png", clip("art.png", "scale=720:720", "stretch.mp4")), "STRETCHED", 1);
});

test("a different picture gives no verdict", () => {
  expect(check("art.png", clip("other.png", "scale=640:360", "other.mp4")), "CANNOT TELL", 3);
});

test("a plain picture gives no verdict", () => {
  expect(check("blank.png", clip("blank.png", "scale=640:360", "blank.mp4")), "CANNOT TELL", 3);
});

test("only frame 0 is judged, and GIF clips work", () => {
  // Frame 0 is the whole picture; every later frame is zoomed in.
  const zoomLater = "zoompan=z='if(eq(on,0),1,1.5)':d=1:s=640x360:fps=8";
  expect(check("art.png", clip("art.png", zoomLater, "later.mp4")), "SAME", 0);
  expect(check("art.png", clip("art.png", "crop=720:720:280:0,scale=360:360", "crop.gif", [])), "CROPPED", 1);
});

test("an unreadable input exits 2", () => {
  const result = spawnSync("python3", [SCRIPT, file("art.png"), file("missing.mp4")], { encoding: "utf8" });
  assert.equal(result.status, 2, result.stdout + result.stderr);
  assert.match(result.stderr, /no such file/);
});

test("a very thin picture gives no verdict, not a crash that reads as cropped", () => {
  execFileSync(FFMPEG, ["-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=2000x20", "-frames:v", "1", file("thin.png")]);
  expect(check("thin.png", clip("art.png", "scale=640:360", "wide.mp4")), "CANNOT TELL", 3);
});

test("cases it does not handle give no verdict rather than a wrong one", () => {
  const cropThenBars = "crop=720:720:280:0,pad=1280:720:280:0:black";
  expect(check("art.png", clip("art.png", cropThenBars, "croppad.mp4")), "CANNOT TELL", 3);
  expect(check("art.png", clip("art.png", "hflip,scale=640:360", "mirror.mp4")), "CANNOT TELL", 3);
  expect(check("art.png", clip("art.png", "rotate=0.1:fillcolor=0xFBF8F1,scale=640:360", "turn.mp4")), "CANNOT TELL", 3);
  const blurredBars = "split[a][b];[a]scale=1280:720,boxblur=20[bg];[b]scale=720:720[fg];[bg][fg]overlay=280:0";
  expect(check("scene.png", clip("scene.png", blurredBars, "blur.mp4")), "CANNOT TELL", 3);
  // Heavier than the search goes: a small piece of the picture blown up.
  expect(check("scene.png", clip("scene.png", "crop=200:200:300:300,scale=800:800", "heavy.mp4")), "CANNOT TELL", 3);
});

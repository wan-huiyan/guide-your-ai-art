# guide-your-ai-art

A Claude Code skill for when AI-generated art comes out wrong — and for getting it onto a real app surface once it's right.

[![GitHub release](https://img.shields.io/github/v/release/wan-huiyan/guide-your-ai-art)](https://github.com/wan-huiyan/guide-your-ai-art/releases)
[![license](https://img.shields.io/github/license/wan-huiyan/guide-your-ai-art)](LICENSE)
[![last commit](https://img.shields.io/github/last-commit/wan-huiyan/guide-your-ai-art)](https://github.com/wan-huiyan/guide-your-ai-art/commits)
[![Tests](https://github.com/wan-huiyan/guide-your-ai-art/actions/workflows/test.yml/badge.svg)](https://github.com/wan-huiyan/guide-your-ai-art/actions/workflows/test.yml)
[![Claude Code](https://img.shields.io/badge/Claude_Code-skill-orange)](https://claude.com/claude-code)

![Two failed rounds looping beside the asset that shipped](docs/comparison.gif)

Two of the rounds that actually came back from a capable generator, given a careful prompt — and the asset that eventually shipped. Round one grew a second character. Round two opened cropped at the chest and turned sideways mid-bow. The one on the right is four seconds instead of ten, square instead of 16:9, trimmed to the motion, and backed in the host app's own token colour so it sits on the page without a seam.

All three panels run at 24fps from the 1280×720 originals — the comparison is like-for-like, and the failures are the generator's, not an artefact of how they were captured.

Not one of them was fixed by writing a better prompt. Each had a mechanical cause, sitting in the file the whole time:

![Three generation failures and their mechanical causes](docs/catches.png)

## The idea

When a generated video or image comes back wrong, the instinct is to rewrite the prompt. Usually that's the slow road, because **most of these failures are mechanical, not creative** — a reference sheet with four characters on it, a start frame whose aspect ratio doesn't match the output, a negative prompt the tool had nowhere to put.

None of that is guessable from the prompt. All of it is visible in the file.

This skill is the habit of opening the output and measuring it first, plus the specific measurements worth running.

Vague complaints become specific once you plot them. "It pauses halfway and then goes stiff" is a real hold at the bottom of the motion, a constant-velocity return, and six seconds of frozen clip:

![Head height over time, with the hold and the dead tail marked](docs/motion-plot.svg)

## Quick Start

```
You: This bowing animation is wrong again — she pauses halfway and then goes stiff.
     Here's the mp4.

Claude: [extracts frames, plots head height over time]

     Down in 0.6s, held at the bottom for 0.6s, up in 0.7s, then nothing
     for six seconds. The "pause" is a real hold at the lowest point.
     The stiffness is constant-velocity return with no follow-through,
     and two thirds of your clip is a frozen figure.
```

## Installation

**Claude Code**

```bash
/plugin marketplace add wan-huiyan/guide-your-ai-art
/plugin install guide-your-ai-art@wan-huiyan-guide-your-ai-art
```

Or clone it:

```bash
git clone https://github.com/wan-huiyan/guide-your-ai-art.git ~/.claude/skills/guide-your-ai-art
```

**Cursor** (2.4+)

```bash
npx skills add wan-huiyan/guide-your-ai-art --global
```

## What you get

- **Three measurements to run before touching the prompt** — contact-sheet the clip, compare frame 0 against the input you supplied, plot motion over time.
- **A symptom-to-cause table** that maps what you're seeing to the mechanical thing that caused it.
- **Copy-paste ffmpeg and Python** for each measurement, plus the correction work.
- **The surface half** — matching a design token exactly, recolouring without touching the artwork, and building a dark-mode cut that doesn't halo.

![The same animation cut for four app surfaces](docs/surfaces.png)

One asset per surface, each backed in that surface's own token colour. The alternative — shipping one cut and tinting it at the call site — is what produces seams, and is usually what a design handoff means when it says "never recolour".

## Typical loop vs. with the skill

| | Typical | With the skill |
|---|---|---|
| A second character appears | Add "one character only" to the prompt, regenerate, hope | Count subjects in the reference image; check whether the clip outlasts the action |
| Output is zoomed in | Add "wide shot", regenerate | Compare frame 0 to the start frame — if they differ, the tool cropped and no prompt will fix it |
| "The motion looks stiff" | Add "smooth", "fluid", "natural" | Plot position over time; point at the plateau or the constant-velocity ramp |
| Background clashes with the app | Eyedropper the screenshot, nudge until it looks close | Read the design token from source; verify every frame lands on it exactly |
| Dark mode | Ship the light asset and hope | Check no artwork pixel is darker than the dark background, then matte properly |

## How it works

| Step | What happens |
|---|---|
| 1 | Contact-sheet the whole clip into one image — spawned characters and drift are obvious here and invisible in a prompt diff |
| 2 | Compare frame 0 with the input you supplied — a difference means the tool transformed your input |
| 3 | Plot per-frame motion and a landmark's position — "rigid" and "it pauses" become a shape you can point at |
| 4 | Match the symptom to its mechanical cause, and change the input rather than the adjectives |
| 5 | For the app: read the target colour from source, recolour with a mask, verify the artwork didn't move |
| 6 | For dark mode: check it survives, then alpha-matte the rim, invert the contact shadow, strip the specks |

## Key design decisions

**Measurement before rewording.** The expensive failure mode is a plausible prompt change that doesn't address a mechanical cause. Each round costs a generation and teaches nothing.

**Positive phrasing over negative prompts.** Many tools have no negative-prompt field. Pasted into the main box, a list of things to avoid reads as a description of what to make. The skill's rule is to remove the unwanted words entirely rather than negate them.

**One cut per surface, never a tint at the call site.** Two surfaces times two modes is four assets. Tinting a single asset to fit a surface produces seams and is usually what a design handoff is forbidding when it says "never recolour".

**Verify every frame, not frame 0.** Backgrounds drift mid-clip. A check that reads one frame reports green over an asset that changes underneath it.

## Limitations

- **Not tested against fresh agents yet.** The skill was written from a documented baseline of an agent failing without it, but the second half of the loop — confirming it changes another agent's behaviour — has not been run. Treat it as a well-grounded draft.
- **Doesn't generate anything.** It has no image or video model. It diagnoses and corrects what a generator gave you.
- **The dark-mode recipe assumes a flat, known background.** The matte is computed off an exactly-flat backing. Textured or gradient backgrounds need a real matting tool.
- **Colour examples are for a light, hand-drawn, dark-outlined style.** The thresholds in the recipes (luminance 160 for linework, 560 for "below a light background") are starting points, not constants.
- **Not a substitute for prompt craft.** It tells you when the prompt isn't the problem. When it is, you still have to write a good one.

## Dependencies

| Tool | Required? | Without it |
|---|---|---|
| `ffmpeg` | Yes | No frame extraction, contact sheets or encoding |
| `python3` + `pillow`, `numpy` | Yes | No measurement or recolouring |
| `scipy` | For the dark-mode half only | Connectivity and matting recipes won't run; everything else does |

## Tools this was worked out on

The generators that produced the artwork and the animation:

- **[Nano Banana](https://deepmind.google/models/gemini-image/)** (Gemini image generation) — the character illustration and the start frames
- **[Veo 3.1](https://deepmind.google/models/veo/)** — the bowing animation, across the several rounds the demo above is drawn from

And the tools the skill actually uses to measure and correct their output:

- **[ffmpeg](https://ffmpeg.org)** — frame extraction, contact sheets, trimming, palette-based GIF encoding
- **[Pillow](https://python-pillow.github.io)** + **[NumPy](https://numpy.org)** — every measurement, and the masked recolour
- **[SciPy](https://scipy.org)** — connected components and the alpha matte for the dark-mode cut

**Nothing here is specific to those two generators.** Aspect-ratio crops, reference sheets read as multiple subjects, negative prompts with no field to live in, and holds at the extreme of a motion are all general. Kling, Sora, Runway, Midjourney and Luma produce the same failures, and the same measurements find them.

<details>
<summary><strong>Quality checklist — what this guarantees</strong></summary>

- Every recipe in `recipes.md` has been run against real assets, not written from memory
- The symptom-to-cause table lists only causes that were confirmed by measurement, not suspected
- No thresholds are presented as universal — the style-dependent ones are called out in Limitations
- The description fits the skill-listing cap with headroom, so no trigger is silently truncated

</details>

## Version history

- **0.1.0** — First release. Diagnosis half (contact sheets, frame-0 comparison, motion plots, symptom table) and surface half (design-token matching, masked recolour, dark-mode matting).

## License

MIT — for the skill, the recipes and the test suite.

**The demo artwork is not covered by it.** The character in `docs/comparison.gif`, `docs/catches.png` and `docs/surfaces.png` is © Huiyan Wan, reproduced here to illustrate what the skill catches. It is not licensed for reuse, redistribution or training. Everything else in this repository is yours under MIT.

---
name: guide-your-ai-art
description: Use when AI-generated art is wrong or has to go into a real app — an illustration, animated character, video or GIF where a second character appears, framing crops or zooms unexpectedly, motion looks stiff or seems to pause mid-action, a safety filter refuses a harmless cartoon subject, the background clashes with the app's colours, or dark mode has no version.
---

# Guide Your AI Art

## Overview

**The output file is evidence. Measure it before you touch the prompt.**

Most "the model won't follow my prompt" problems are mechanical — an aspect-ratio
mismatch, a reference sheet with four subjects on it, a negative prompt with
nowhere to go. They are visible in the file and not guessable from the prompt.
One round of frame extraction routinely settles what three rounds of re-prompting
will not.

## When to Use

- A generated video, image or GIF came out wrong and you are about to rewrite the prompt
- Generated art has to sit on a real app surface — background match, light/dark mode
- A safety filter refuses a subject that is plainly harmless

**Not for:** authoring a first prompt when nothing has been generated yet.

## Do these three measurements first

Before proposing any prompt change:

1. **Contact-sheet the whole clip** into one image. Spawned characters, style drift
   and framing changes are obvious here and invisible in a prompt diff.
2. **Compare frame 0 against the input you supplied:**
   `python3 scripts/check_first_frame.py your_image.png clip.mp4` (the script is in
   this skill's folder). CROPPED, PADDED or STRETCHED means the *tool* transformed
   your input. That is not a model decision and no prompt will fix it. CANNOT TELL
   is not a pass: look at both pictures.
3. **Plot motion over time** — per-frame difference plus a position track of one
   landmark. "Rigid" and "it pauses" become a plateau or a constant-velocity
   segment you can point at.

Commands: see [recipes.md](recipes.md)

## Symptom to mechanical cause

| Symptom | Usual cause | Check |
|---|---|---|
| Extra character appears partway through | Reference image contains several subjects; or clip is longer than the action; or wide empty canvas | Contact sheet; count subjects in the reference |
| Subject cropped or zoomed from the first frame | Start frame's aspect ratio ≠ output's; the tool centre-crops | Frame 0 vs your input |
| Model does the opposite of the negative prompt | Tool has no negative field, so the list was read as a description of what to make | Look for a real separate field |
| Subject turns sideways during a front-on action | You asked for geometry the view cannot express | Re-read the prompt for impossible framing |
| Face or style drifts | The prompt gave licence to redraw | Find the phrase that invites a change |
| Motion mechanical or "robotic" | Constant velocity, no follow-through, frozen tail | Motion plot |
| Motion seems to pause | A hold at the extreme of the action | Position track shows a plateau |
| Filter refuses a harmless subject | Cute or chibi humans read as depictions of a minor | Remove person-words; describe a drawn object |

## Prompt rules that follow

- **The start frame's aspect ratio must equal the output's.** Otherwise the tool
  crops, and the crop looks exactly like an unrequested zoom.
- **One subject per reference image.** A sheet of four poses reads as a scene
  containing four characters.
- **Duration should match the action.** Idle seconds are when models invent things.
- **Only use a negative prompt if there is a real field for it.** Otherwise write
  positively — and remove the unwanted words entirely, including from negations.
- **Never request geometry the view cannot express.** A front-facing flat character
  cannot bow "until horizontal"; the model will rotate it to a side view to comply.
- **Lock what must not change.** Naming a change ("the eyes open") is licence to
  redraw everything nearby.
- **Ask for follow-through explicitly.** Constant speed plus a dead stop is what
  "robotic" means. Name the easing, the small overshoot, the secondary motion that
  continues after the body stops, and an idle so the tail is not frozen.

## Getting it onto a real surface

- **Read the target colour from the source of truth** — the design token in code.
  A screenshot has been through a colour profile and will be off by several levels.
- **Recolour with a mask, then verify the artwork did not move.** Mean change across
  artwork pixels must be 0. A global shift also lightens the linework.
- **Supply one cut per surface. Never tint at the call site.** Two surfaces × two
  modes is four cuts. A handoff saying "pick by surface, never recolour" is asking
  for another supplied cut, not forbidding one.
- **Check the asset survives dark mode before building it.** If any artwork pixel is
  darker than the dark background, that part sinks into it.
- **Dark mode is not a background swap.** Three things break only on dark:
  - the anti-aliased rim is blended against the *old* background — alpha-matte it
    off the flat backing and re-blend against the new colour, or it wears a halo
  - a contact shadow that was darker-than-cream becomes lighter-than-dark — separate
    it from the body and darken the new background proportionally instead
  - compression specks invisible light-on-light show as dots — drop small components
- **Verify every frame, not frame 0.** Backgrounds drift mid-clip.

## Common mistakes

| Mistake | What happens |
|---|---|
| Rewriting the prompt before opening the output | Fixes nothing mechanical, costs a round |
| Treating a crop as a creative choice | It is arithmetic; frame 0 proves it |
| Sampling a colour from a screenshot | Profile-shifted, several levels off |
| Global colour shift to fix a background | Lightens the linework too |
| Checking only frame 0 | Misses drift, spawned subjects, moving backgrounds |
| Filing a filter refusal as unfixable | Person-words are usually the trigger |
| Reading "never recolour" as "no new version" | It forbids tinting at the call site, not supplying a cut |

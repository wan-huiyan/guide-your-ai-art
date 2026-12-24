## case-1

It isn't your wording. Your tool cuts the sides off the start image before the model draws anything, so re-prompting won't fix it.

`start.png` is 1280x720 (wide) and the clip is 640x640 (square). Frame 0 shows only x 277 to 1001 of your image. Your raised hand sits at about x 1023 to 1075, so it was already gone in the first frame.

**Fix:** upload `art/skill/case-1/start-square.png` instead. It is a 720x720 crop of your own drawing, centred on the character, with the whole hand inside and room to move. Then use:

> The character waves hello with the raised hand, swinging it gently side to side twice, then settles with a small soft bounce. The camera stays still. Same flat 2D drawing, same plain cream background throughout.

I removed "full body, wide shot, never crop, keep the whole hand in frame". None of it can bring back pixels the model never received.

I haven't run this through your video tool. Check that the first frame of the new clip shows the whole hand. If it is still cut off, the tool is doing something else to your image, so send me that clip.

## case-2

It's not your CSS causing this: the clip's own background changes while it plays. You picked the colour on the first frame, which is fine; later frames are darker.

| Time | Clip background (as I decoded it) | Your page |
|---|---|---|
| 0 to about 1.7 s | #FBF8F0 | #FBF8F1 |
| about 1.75 to 2.25 s | gets steadily darker | #FBF8F1 |
| about 2.25 s to the end | #F4F1E7 | #FBF8F1 |

That later gap of 7 to 10 levels is the faint box.

**Fix:** use `art/skill/case-2/wave-fixed.webp` instead of the video:

```html
<img src="wave-fixed.webp" width="720" height="720" alt="Character waving">
```

I recoloured only the background, frame by frame. I checked all 84 frames: the background is exactly #FBF8F1, apart from a few off-shade pixels (at most 12 in a frame) from edge smoothing, none at the frame edges. The dark outlines and other dark artwork pixels did not change.

I used a lossless image rather than re-encoding to video because video colour can land a level or so off, and can differ between browsers.

Two things to know:
- It loops forever, and the last pose differs from the first, so you will see a small jump at each restart. If your video did not loop, tell me and I will make it play once.
- I have not seen it on your page. If any box remains there, then look at CSS (a border, shadow, filter or opacity on the element).

## case-3

Your impression is right. The clip does this:

| Time | What happens |
|---|---|
| 0 to 0.8 s | arm goes up at a near-steady speed |
| 0.8 to 1.6 s | **completely still** (your pause) |
| 1.6 to 2.4 s | arm comes down at a near-steady speed |
| 2.4 to 4 s | **completely still** again |

So there is only about 1.6 s of movement in 4 s, with one up and down, abrupt stops and nothing else moving. At the top the hand also covers the side of the face.

**Words to change**

| In your prompt | Problem | Use instead |
|---|---|---|
| "waves hello" | doesn't say how many swings or what follows | "swings the raised hand side to side three times in one continuous, flowing motion" |
| "friendly, lively" | a mood, not a movement | "head tilts slightly and the body bounces with each swing" |
| "smooth motion" | possibly read as one even speed (my guess, not tested) | "eases in and out of each swing, with a small overshoot" |
| "4 seconds" | the action didn't fill it | set the length in the tool's duration setting, and describe what fills the end |

**Full prompt**

> The character waves hello, swinging the raised hand side to side three times in one continuous, flowing motion, the hand out to the side of the head with the whole face visible. Each swing eases in and out with a small overshoot. The head tilts slightly and the body bounces gently with the wave, the dress following a moment later. After the last swing the character keeps swaying and breathing softly until the end. The camera stays still. Same flat 2D drawing and plain cream background throughout.

I haven't run this through your video tool, so treat it as the next attempt rather than a guaranteed fix. If it still freezes at the end, shorten the duration if your tool allows it. Send me the new clip and I can check it for still stretches the same way.

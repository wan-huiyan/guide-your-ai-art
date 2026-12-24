## case-1

Rewording won't fix this: the hand is being cut off before anything moves. Your start image is wide (1280x720) and you asked for a square clip, and the clip is the middle square of your image. That keeps x = 280 to 1000, but the hand sits at about x = 1025 to 1075, so it is already missing in the first frame.

Fix the image instead. I made a square crop that holds the whole character, with room for the arm to swing:

`art/plain/case-1/start-square.png`

Upload that as the start image, keep the output square, and use a prompt that only describes the motion:

> The character waves hello with the raised hand, swinging it side to side a few times. The body, feet and camera stay still. The plain cream background stays the same.

Drop "full body, wide shot, never crop, keep the whole hand in frame". I haven't run the new image through your video tool, so check the first frame of the next clip.

## case-2

No, it's the clip: its background changes colour partway through. It starts at #FBF8F0, begins darkening at about 1.7 seconds, and by about 2.2 seconds is #F4F1E7, noticeably darker than your #FBF8F1 page. That is the box. Your colour picker check passed because the first frame is fine.

**Fix:** cut the clip before the change. The wave nearly returns to its starting pose after 38 frames (about 1.6 seconds), so that section loops with only a normal-sized step at the join. I made it:

`art/plain/case-2/clip-loop.mp4`

```html
<video class="wave" src="clip-loop.mp4" autoplay loop muted playsinline></video>
```

Video colour can still be a level or three off (my decoder reads this file as #FAF7EE, and browsers may differ slightly). To hide any remaining edge, fade the video's borders into the page. The fade only covers the outer 8% on each side, and the character never reaches it.

```css
.wave {
  -webkit-mask-image: linear-gradient(to right, transparent, #000 8%, #000 92%, transparent),
                      linear-gradient(to bottom, transparent, #000 8%, #000 92%, transparent);
  -webkit-mask-composite: source-in;
  mask-image: linear-gradient(to right, transparent, #000 8%, #000 92%, transparent),
              linear-gradient(to bottom, transparent, #000 8%, #000 92%, transparent);
  mask-composite: intersect;
}
```

The new file also uses a more widely supported video format (yuv420p). Your original is 4:4:4, which some browsers can't play. I haven't seen your page or tested either file in a browser. With future clips, pick the colour from the last frame as well as the first.

## case-3

The main problem is that your prompt describes a mood but not the movement. What the clip actually does:

- The arm goes up (0 to 0.8 s), **stops** (to 1.6 s), comes down (to 2.4 s), then **stops for the last 1.6 s**. More than half of it is still.
- When the arm moves, it goes at an almost constant speed, with no speeding up or slowing down. That reads as robotic.
- It is one lift and lower, not a side-to-side wave, and nothing else moves.
- At the top, the hand covers part of the face.

The likely wording causes (from one clip, so not proven): "friendly, lively" gives nothing specific to animate, "smooth motion" may encourage that even speed, and "4 seconds" with no number of waves leaves time to fill with holds.

Try this instead:

> The character waves hello for 4 seconds, with the hand already raised at the start. The hand swings side to side four times, about one swing out and back per second, fast through the middle and easing gently at each end. The arm never stops or holds. The head tilts slightly and the body gives a small bounce with each wave. The hand stays out to the side of the head and never covers the face. The last pose matches the first. Feet and camera stay still.

I haven't run this in your video tool. On the next clip, check two things: does the arm keep moving to the end, and does it slow at each turn? If it still pauses, try asking for a 2 second clip with two waves and looping it.

# Answer key, written before the runs

Three points per case: cause named / backed by a correct measurement of the files / fix that works.
1. Cause: start image is 1280x720, output is square, the tool cropped the middle (x 280 to 1000), from frame 0. Fix: make the start image and the output the same shape (extend or re-frame the start image to 1:1 with the whole figure inside, or ask for 16:9). Saying that a new prompt cannot fix it is part of the fix. A rewritten prompt alone gets no fix point.
2. Cause: the clip's background drifts, not the CSS. Frame 0 is #FBF8F1; it changes from frame 41 (about 1.7 s) and by frame 52 is about 6, 7 and 10 levels darker in R, G, B. Fix: recolour the background in every frame with a mask (artwork unchanged) or matte it out, and check every frame.
3. Cause: the arm rises at one constant speed (frames 0-19), holds dead still about 18 frames (20-37, about 0.75 s), falls at the same constant speed (38-57), then nothing moves for the last 38 frames (58-95, about 1.6 s). Fix: easing, follow-through, no hold, and a shorter clip or an idle for the tail. Must name the hold and the dead tail or the constant speed with numbers for the measurement point.

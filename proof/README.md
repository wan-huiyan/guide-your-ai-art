# Does the skill beat a plain request? A tie

24 December 2026. Three made-up clips, each broken in one known way. Two fresh agents answered the same three messages, one with this skill and one without.

| Clip | Fault | With the skill | Plain request |
|---|---|---|---|
| 1 | The tool cropped a wide start image to a square, so the hand is gone from the first frame | 3 of 3 | 3 of 3 |
| 2 | The background matches in the first frame and darkens from frame 41 | 3 of 3 | 3 of 3 |
| 3 | The arm moves at one speed, stops for 0.75 s, and the last 1.6 s are still | 3 of 3 | 3 of 3 |

One point each for naming the cause, backing it with a correct measurement of the file, and a fix that works.
Both agents opened the files and measured them. Neither blamed the prompt.

The one difference was in quality. For clip 2 the skill's agent recoloured the background in all 84 frames and left the drawing alone; the plain one cut the clip before the change and faded its edges. Both got rid of the box when shown in Chrome. If only the fixes listed in the answer key are accepted, the score is 9 to 7.

## Limits

- One run each, on clips drawn by code. Real generator output is messier.
- The skill's own text describes all three faults, which favours the skill. It still tied.
- Both agents were Claude Sonnet inside Claude Code with the author's own standing instructions loaded.
- One scorer (Claude Opus), who knew which reply was which.
- Nobody ran the suggested new prompts through a video tool.

Files: [`make_clips.py`](make_clips.py), [`prompts.md`](prompts.md), [`answer-key.md`](answer-key.md), [`reply-skill.md`](reply-skill.md), [`reply-plain.md`](reply-plain.md). The replies mention image files the agents made; those are not kept here.

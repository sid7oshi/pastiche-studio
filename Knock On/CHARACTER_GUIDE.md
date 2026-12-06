# Animating the Knock-On host: what to make in Gemini AI Studio

How it works now (v1): your portrait is split into **head + body** layers. The head tilts on a neck pivot, nods on beats and
breathes, and a vector **mouth** lip-flaps to the voice (shapes copied from your phoneme chart). The sweat drop comes from your
"Stressed" sheet. Everything runs on 12 fps "twos" with line boil, so it looks hand-animated, not AI-smooth.

Your two model sheets are great **design references**. But each is 768 px wide, so a pose is only about 200 px tall:
too small to cut out for a 1080×1920 frame. Cut-out animation needs **separate, high-res pieces**, not a sheet.

## What to export (one image per file)
Rules for every image:
- **2048 px or bigger** on the long side, PNG.
- **One flat background colour**, the same every time: `#9A9A9A` grey (like your portrait) or pure green `#00FF00`.
  No gradient, no floor shadow, no text, no labels, no grid lines.
- Same line weight, same stipple, same lighting as the portrait. **Attach the portrait as the reference image in every prompt.**

### Tier 1: unlocks real acting (do these first)
| file | what |
|---|---|
| `pose_wave.png` | upper body, right hand waving (your Pose 7). For the open and outro |
| `pose_point_left.png` / `pose_point_right.png` | upper body pointing at screen-left / screen-right (Pose 2). For "look at this" beats |
| `pose_think.png` | hand on chin, or adjusting glasses (Pose 6). For "So… true?" |
| `pose_shrug.png` | both palms up. For "Sounds fake?" |
| `pose_tablet.png` | holding a tablet with a **blank flat screen** (Pose 1). I put live graphics on the screen |

### Tier 2: a proper puppet rig (smooth arm motion instead of pose swaps)
Same front-facing upper body, each part on its own image: `torso.png` · `head_nomouth.png` (face with **no mouth drawn**) ·
`upperarm_L/R.png` · `forearm_L/R.png` · `hand_open / point / fist / wave` (L and R). Draw the joints with round overlap so they rotate cleanly.

### Tier 3: head turns
`head_3q_left.png`, `head_3q_right.png`, `head_profile.png`, all with no mouth drawn. I swap them on the twos.

## Prompt template (paste into AI Studio with the portrait attached)
> Same character as the reference image, identical design: bowl haircut, round black glasses, black turtleneck, stippled jacket
> texture, flat white face, bold graphic style, same line weight. **[POSE: waving with right hand, upper body, facing camera]**.
> Centered, full upper body visible with margin, on a perfectly flat solid #9A9A9A background. No text, no labels,
> no shadow on the ground, no gradient. High resolution.

For the mouthless heads, add: *"the face has no mouth drawn at all, blank skin where the mouth would be."*

## Where to put them
Drop the files in `Knock On/src_assets/host/`. I cut them out (the same flood-fill I used on the portrait), rig them, and
drive the lip-sync. With the final voice I can switch the mouths from volume-driven to proper phoneme timing
(**Rhubarb Lip Sync**: free, offline, MIT licence), so A/E, O and M-B-P land on the exact sounds.

## Important before monetising: the likeness
This host reads instantly as **John Lennon** (round black glasses, mop-top, black turtleneck). For a commercial series
that's a right-of-publicity risk: famous people's estates protect their likeness. Keep the vibe and lose the match.
Change **two** of these:
- glasses: hexagonal or thick square frames instead of perfect circles;
- hair: an asymmetric fringe or a single streak;
- a **signature brand accent**: a small yellow domino lapel pin (it ties him to the show's logo).

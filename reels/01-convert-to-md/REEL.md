# REEL.md: Convert to MD, reel 01

Start with `../basics.md`, the standing rules. Then read this with `SCRIPT.md` (the words) and `reel-notes.md` (the facts).
**Do not build anything until he says "start".**

## Status
- [x] Notes
- [x] Plan
- [x] Script edited and approved by him
- [x] Preview stills checked
- [x] Full render: video/out/convert-to-md-reel.mp4 (51.3s, built in video/, CSS 3D)

## Format
- 1080x1920, 30 fps
- Target 53s. Hard cap 55s
- Safe zones: 180px top, 340px bottom, 64px sides
- Built in Remotion with `@remotion/three`, driven by `timeline.json`

## Story shape (AIDA with open loops)
Every answer must open the next question. Never fully close a loop before the next one starts.

| Stage | Time | Job | Open loop left behind |
|---|---|---|---|
| Attention | 0 to 14s | Files into AI, slow, usage drained | Why so much? |
| Interest | 14 to 28s | The precious limit, MD appears | What is MD? |
| Desire | 28 to 50s | Markdown, the app, how it works | Who retypes it? How does the app do it? |
| Action | 50 to 53s | Comment MD | |

## Look: dark, modern, minimal
The colours come from the app itself, so the reel and product match.

| Token | Hex | Used for |
|---|---|---|
| ground | `#0B1120` | background |
| surface | `#111A2E` | cards |
| text | `#F4F6FB` | all type |
| required | `#8A94A8` | grey blocks, what the task needed |
| accent | `#6366F1` | his additions |
| accent-light | `#A5B4FC` | underlines, small accent text |
| warning | `#FBBF24` | problems only |
| done | `#34D399` | the single success tick |

One accent object in focus at a time. If everything is bright, nothing is.

## Fonts (all free, OFL)
- **Space Grotesk** bold: hooks and headings, 84 to 120px
- **Inter** medium: captions and labels, 44 to 56px
- **JetBrains Mono**: file names, "Skipped", code, 34 to 40px

Text rules: 7 words max per card, one underlined phrase, no em dashes.

## Layout
- Upper third: headline card
- Centre: the 3D stage or app capture
- Lower: word by word captions of the voiceover, then the legend (grey = needed, indigo = I added)

## Motion rules
- Something new every 1 to 1.5s, no frozen frames
- Entrances: slide or drop with small overshoot, 0.3s
- Problem: slow push in, amber flicker, crack line sweeps across
- Fix: crack heals from inside out into indigo, soft click, tiny camera nudge
- Turn to solution: lighting shifts cool to warm over 0.4s
- Finale: all blocks merge into one file, camera pulls back

## Scenes

| # | Time | Scene | What moves | Real capture |
|---|---|---|---|---|
| 1 | 0 to 7s | Hook | Files drop into a chat box, spinner turns, seconds tick up | none |
| 2 | 7 to 14s | Usage check | Usage bar fills, turns amber | his own usage screen, cropped (optional) |
| 3 | 14 to 23s | Precious limit | PDF and PPT cards soak up the bar | none |
| 4 | 23 to 28s | Enter MD | Light shifts cool to warm, `.md` mark lands | none |
| 5 | 28 to 38s | What MD is | `# Title` and `- item` type out; a lone cursor blinks on a huge page stack | none |
| 6 | 38 to 44s | The app | Grey blocks stack, files funnel in, one `.md` drops out | drag and drop, 3s |
| 7 | 44 to 50s | How | Design peels off, words stay; scan line turns a photo into text | OCR log line and full run, 5s |
| 8 | 50 to 53s | CTA | Big "Comment MD" | none |

Animated bars and counters are illustrations. Put no percentages or token numbers on screen unless measured.

## Captures to record (at build time)
All from a clean demo folder outside the user profile, using `test_inputs/`.
1. Drag files into the app (3s)
2. Log line "page(s) have no text layer" while running `scanned.pdf` (3s)
3. Start to Done with the output file appearing (5s)
4. Optional: his own AI usage screen, account details cropped out

## Sound cues
| Time | Event | Sound | Level |
|---|---|---|---|
| 0.5 | files drop | soft paper thuds | -16 dB |
| 8.0 | usage bar fills | rising tone | -16 dB |
| 23.5 | MD mark lands | click | -14 dB |
| 29.0 | Markdown types | light key ticks | -18 dB |
| 39.0 | file drops into app | click | -14 dB |
| 46.0 | scan line | shimmer | -18 dB |
| 50.5 | CTA lands | pop | -16 dB |

Quiet music bed, ducked under the voice. Royalty free only.

## Safety pass
Not run yet. It runs on the captures before the render. See "Do not show" in `reel-notes.md`.

## Call to action
- Comment word: **MD**
- Offer: the installer, sent by DM. The repo and its releases are private, so do not promise a link.

## Still needed from him
1. Edits to `SCRIPT.md`
2. Voiceover: record it himself (recommended) or use a generated voice
3. Handle and series name for the end card

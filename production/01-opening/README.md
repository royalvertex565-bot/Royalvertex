# Opening — Kerala backwaters (0:00–0:15)

Two generated clips, one hard cut (✂ at 7s), narration recorded in VoiceStudio,
assembled with `assemble.sh`. Total runtime 15s, 16:9, 24 fps.

| Time | Picture | Sound | Narration |
|---|---|---|---|
| 0:00–0:07 | **Shot 1** aerial glide, golden sunset, houseboat | drone fades in, soft chenda pulse, water, birds | 0:01.5 "Every year, thousands leave Kerala with a dream…" |
| ✂ 0:07 | hard cut | chenda hit on the cut | — |
| 0:07–0:15 | **Shot 2** sky darkens, rain, push into black | rain builds, drone swells | 0:09.5 "Some never come back." |
| 0:13–0:15 | near-black frame | rain + drone tail | title card space |

## Style block (paste at the start of both prompts)

The brief left `[Style + character block]` as a placeholder. This scene has no people, so
here is a style-only block. Swap in your own if the series already has one.

> Cinematic documentary realism, shot on ARRI Alexa with anamorphic lens, natural film
> grain, rich warm highlights and deep teal shadows, slow and deliberate camera
> movement, shallow haze in the air, 24 fps, 16:9. Kerala, India. Melancholic, quiet,
> reverent tone. No text, no subtitles, no logos, no people in close-up.

## Shot 1 — Golden backwaters (generate 8s, use 0–7s)

> [STYLE BLOCK] Slow, smooth aerial drone glide forward low over the Kerala backwaters at
> golden-hour sunset. Mirror-still water reflects an orange and amber sky. Rows of tall
> coconut palms stand in dark silhouette along both banks. In the centre of the frame a
> traditional kettuvallam houseboat — curved thatched bamboo roof, dark wooden hull —
> drifts slowly forward, its small windows glowing warm yellow from lamps inside. Thin
> low mist hangs just above the water surface. The sun sits low behind the palms with
> soft lens flare. Peaceful, nostalgic, beautiful but quietly sad.
> Audio: gentle water lapping, distant birds at dusk, faint wind in palm leaves. No music, no voices.

## Shot 2 — The rain (generate 8s, use all 8s)

> [STYLE BLOCK] Continuing over the same Kerala backwater at dusk: the sky darkens rapidly
> as heavy monsoon clouds roll in and swallow the last light. Heavy rain begins to
> fall, large drops hammering the water and creating thousands of ripples and splashes.
> The coconut palms bend and blur into grey. The camera pushes steadily forward and down
> into the rain toward the dark water, light draining away, until the frame is almost
> completely black with only faint rain streaks visible in the final two seconds.
> Ominous, heavy, cinematic.
> Audio: rain starting light and building to a heavy downpour, low rumble of distant thunder. No music, no voices.

**Negative prompt (both):** text, captions, subtitles, watermark, people talking, modern
buildings, cars, bright daylight, cartoon, CGI look, fast camera moves, camera shake.

Tips: generate 3–4 takes of each. For shot 2, if your tool supports first-frame /
image-to-video, feed it a frame from the end of shot 1 so the location matches.
The "no music, no voices" line keeps the clip audio usable as ambience under our own
score and narration.

## Narration (VoiceStudio)

Voice: calm, deep adult male, Indian-English accent (soft Malayali lilt), slow,
warm and slightly weary, close-mic documentary read, no reverb.

Example **voice design** prompt in VoiceStudio:
> A calm, deep male voice in his fifties with a gentle Kerala-Indian English accent.
> Speaks slowly and softly, like a documentary narrator telling a sad true story.

Record each line as its own file (start the UI with `./scripts/setup.sh`, open
http://localhost:3900):

| File | Text | Target length |
|---|---|---|
| `audio/narration1.wav` | Every year, thousands leave Kerala with a dream... | ~4.5s |
| `audio/narration2.wav` | Some never come back. | ~2.5s |

Leave a real pause in line 1 after "Kerala" if it reads too fast. Line 2 lands
best slower and lower than line 1.

## Music / sound design (optional `audio/score.wav`, 15s)

- 0–7s: deep cinematic drone (low C/D, sustained strings or synth pad) fades in from
  silence; soft chenda pulse — light rolls on the edge (*valanthala*), roughly 60 bpm,
  very low in the mix.
- 7s: a single heavy chenda stroke on the cut.
- 7–13s: drone rises in volume and darkness; the chenda drops out so rain takes over.
- 13–15s: drone holds, then a quick tail under the title card.

Without a score file, the script uses only the clip ambience plus narration.

## Assemble

Put files here:

```
clips/shot1.mp4  clips/shot2.mp4
audio/narration1.wav  audio/narration2.wav  [audio/score.wav]
```

```bash
./assemble.sh                                   # -> out/opening.mp4
TITLE="THE ONES WHO LEFT" ./assemble.sh         # with a title on the black end frame
```

Timing can be changed with env vars: `CUT=7 N1_AT=1.5 N2_AT=9.5 TITLE_AT=12.8`.

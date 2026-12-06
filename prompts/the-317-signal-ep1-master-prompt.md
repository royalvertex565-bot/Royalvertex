# THE 3:17 SIGNAL — Episode 1: Master Video-Generation Prompt

The production brief to give a video-generation editor (Runway, Kling, Veo, Luma or similar) **together with the original Episode 1 video**. The editor remakes the original shot by shot in photoreal cinematic style. The story itself comes from the original video, not from this brief.

**How to use it**
1. Upload the original Episode 1 video as the source or reference.
2. Paste **Block A (Master prompt)** into every generation.
3. Fill in **Block B (Continuity bible)** once from the original and paste it under Block A each time.
4. Add the shot prompt for that moment: **Block C** for the phone reveal, **Block D** for the ending, or the general template in **Block E** for every other shot.
5. Keep each generation to 5–8 seconds and cut them together following **Block F**.

Anything in `[SQUARE BRACKETS]` is copied from the original video. Never make it up.

---

## Block A — Master prompt (paste into every generation)

```
PROJECT: "The 3:17 Signal" — Episode 1. Photoreal cinematic remake of the supplied source video.

FIDELITY (highest priority): Keep the source video's storyline, each character's role, the dialogue
word for word, the order of events, every clue, the mystery and the ending exactly as they are.
Do not add, remove, reorder or reinterpret any story beat. Change only the visual and audio quality.

LOOK: Premium international sci-fi mystery thriller, photoreal live-action. Real human actors with
natural skin texture, pores, micro-expressions, believable eye-lines, breathing and weight in their
movement. Detailed near-future environments: practical screens, cables, worn materials, wet surfaces.
Anamorphic 2.39-style lens character inside a 16:9 frame: oval bokeh, subtle horizontal flares,
shallow depth of field, gentle focus pulls.

ATMOSPHERE: Realistic rain with visible droplets and splashes, puddle and glass reflections,
volumetric fog and haze in light beams, distant lightning lighting the clouds.

LIGHT AND GRADE: Low-key motivated lighting from screens, practical lamps, neon and lightning.
Cool teal-steel shadows, warm amber practicals, deep but readable blacks. Signal and screen glows
are a cold cyan-white. Fine 35mm grain, filmic highlight roll-off, no oversharpening.

CAMERA: Wide establishing shots, slow dolly and tracking moves, slow push-ins at moments of
discovery, dramatic close-ups on eyes, hands and screens, controlled handheld only for tension.
Composed frames (rule of thirds, leading lines, foreground layers). No whip-pans, no jitter,
no morphing.

CONSISTENCY: Every character keeps the same face, hair, age, build, clothing and props in every
shot. Every location keeps the same layout, set dressing and time of day/weather as established.

TECHNICAL: 16:9, 24 fps, high resolution, natural motion blur (180° shutter).
NEGATIVE: no cartoon, anime, 3D-game or plastic look, no warped hands or faces, no extra fingers,
no flicker, no text artefacts, no subtitles, no logos or watermarks, no slideshow pans over stills.
```

---

## Block B — Continuity bible (fill in once from the original)

```
CHARACTERS (repeat word for word in every prompt where they appear):
- [NAME 1] — role: [role in the original]. Age [~], [build], [skin tone], [face: shape, eyes,
  distinguishing marks], [hair]. Wardrobe: [garments, colours, materials]. Props: [watch / phone /
  bag]. Manner: [how they move and speak].
- [NAME 2] — ...
- [NAME 3] — ...

LOCATIONS:
- [LOCATION 1]: [layout, key set pieces, light sources, weather, time of day].
- [LOCATION 2]: ...

KEY PROPS:
- THE PHONE: [model look from the original: colour, case, cracks/stickers]. Lock-screen wallpaper:
  [from original]. Clock reads 3:17 where the original shows it.
- [Other clue objects]: [description].
```

---

## Block C — Phone reveal: the "tomorrow, 6:40 PM" message

Uses the exact message text, sender and timing from the original. Generate it as three short clips.

```
[Paste Block A + Block B]

C1 (≈4s) — The buzz. Dark room, rain streaking the window behind. The phone lies face-down on
[surface from original]. It vibrates once; the vibration rattles faintly against the surface and a
thin cyan edge-glow spills onto the wood. Slow push-in. [CHARACTER] freezes in soft focus behind it.

C2 (≈5s) — The reveal. Over-the-shoulder close-up as [CHARACTER]'s hand turns the phone over.
Photoreal handset: true screen brightness, fingerprint smudges, a faint reflection of the
character's face and of the rain-streaked window in the glass. The notification is crisp and fully
legible, in a realistic modern messaging UI:
  sender: "[SENDER FROM ORIGINAL]"
  message: "[EXACT MESSAGE TEXT FROM ORIGINAL — the 'tomorrow, 6:40 PM' message]"
  timestamp: [as in original, e.g. 3:17 AM]
Rack focus from the screen to the character's eyes. A brief electrical interference ripple crosses
the screen for a few frames, then clears.

C3 (≈4s) — The reaction. Tight close-up on [CHARACTER]'s face lit only by the screen: pupils
tighten, breath catches, [reaction exactly as in original]. Lightning flashes outside, the room
goes white for two frames, then back to cyan darkness.

SOUND: single phone buzz on a dead-quiet bed of rain, the computer hum drops out at the flip,
a soft digital crackle on the interference ripple, a low sub-bass swell under the reaction,
distant thunder rolling in a beat after the lightning.
```

> Tip: video models often garble on-screen text. If the message isn't legible, generate the shot with a blank screen and composite the exact message text in the edit as a screen insert.

---

## Block D — Ending: final reveal and Episode 2 teaser

The final reveal is exactly the one in the original. The teaser only re-cuts and hints at what the original already sets up; it adds no new plot.

```
[Paste Block A + Block B]

D1 (≈6s) — Build. [Final scene setting from original]. Slow tracking shot toward [CHARACTER] as
the rain thickens and the fog glows cyan. Music thins down to a single sustained low string note.

D2 (≈6s) — The reveal. [EXACT FINAL REVEAL FROM ORIGINAL: what is seen, said or discovered].
Slow push-in to an extreme close-up; the background falls away into a shallow-focus blur. Hold
on the face for a beat longer than feels comfortable.

D3 (≈2s) — Hard cut to black. Total silence for one second, then a single 3:17 signal pulse
(a faint electronic tone) in the darkness.

EPISODE 2 TEASER (≈10–15s): a fast, rhythmic montage of 4–6 one-second shots taken only from
threads left open at the end of the original: [unresolved clue 1], [unresolved clue 2], the phone
screen, the clock reading 3:17, the "tomorrow, 6:40 PM" message. Shots cut on percussive hits,
then everything stops on a black frame. Title card in clean thin type: "THE 3:17 SIGNAL" — then
"EPISODE 2". Last sound: the phone buzzing once in the dark.

SOUND: orchestra swells to a held chord at the reveal, cuts to silence at the black, rhythmic
low percussion and pulsing synth for the teaser, final thunder roll under the title.
```

---

## Block E — General shot template (every other shot)

```
[Paste Block A + Block B]

SHOT [##] (≈[5–8]s) — matches source [timecode in–out].
SHOT TYPE / LENS: [wide establishing / medium / close-up], [24 / 35 / 50 / 85mm].
CAMERA: [static / slow dolly-in / tracking left / controlled handheld].
ACTION: [exactly what happens in the source].
DIALOGUE: [CHARACTER]: "[exact line]" — lip-synced, natural delivery.
LIGHT / WEATHER: [as established for this location].
END FRAME: [the pose and framing to match into the next shot].
```

---

## Block F — Sound and edit plan

**Score (original orchestral):** low cello and contrabass drones, thin high-string harmonics, a sparse piano motif, and a soft pulsing synth tone that represents the signal. It stays restrained under dialogue, swells on discoveries and drops to near-silence before reveals.

**Sound layers in every scene:**
- room tone and computer hum
- steady rain bed, with close drips and splashes in exterior shots
- distant thunder timed one to three seconds after each lightning flash
- footsteps matched to the surface (wet concrete, metal grating, tile)
- electrical interference crackles whenever the signal appears
- sub-bass swells under moments of suspense

**Mix:** dialogue sits on top and stays clear. Music ducks under speech, and ambience fills the gaps between lines.

**Editing:**
- Cut on action and on eye-lines.
- Hold suspense shots one beat longer than is comfortable.
- Use J-cuts so the sound of the next scene starts before its picture.
- Lightning flashes and hard cuts to black are the only transitions: no wipes or dissolve effects.
- Match the original's scene order and keep each scene close to its original length.

**Final checks before delivery:**
- The story, dialogue, clues and ending all match the original.
- Every character has the same face and clothes in every shot.
- The phone message is legible.
- The video is 16:9 at 24 fps.

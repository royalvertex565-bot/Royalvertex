# THE 3:17 SIGNAL — Episode 1: Shot-by-Shot Prompts

**Draft story.** The original video wasn't available, so this Episode 1 was written new around the elements we know: the 3:17 signal, the "tomorrow, 6:40 PM" phone message, a dramatic final reveal and an Episode 2 teaser. Change names, lines or story beats to match your vision. The look, camera and sound are written to the standard in `the-317-signal-ep1-master-prompt.md`.

**Runtime:** about 3 min 20 s in 33 shots of 4–8 seconds each, in 16:9 at 24 fps.

---

## 1. Using your character photos

1. **One clear photo per character:** front-facing, even light, face filling about a third of the frame, wearing the outfit they'll have on screen.
2. **Upload the photo as a character reference** in your tool: Kling *Elements*, Runway *References*, Veo *Ingredients*, or Hailuo/Vidu *Subject reference*. Use the same photo for every shot that character is in.
3. **Fill in the character blocks below** from the photos: age, build, face, hair and clothing. Paste the filled-in blocks into every shot prompt. The reference photo and the text together keep faces consistent from shot to shot.
4. **For close-ups,** generate a still frame first with the photo reference (image model), check the face, then animate it with image-to-video. It's the most reliable way to get a photoreal likeness.
5. **Each shot prompt is built the same way:** Master prompt (Block A of the master file) + character blocks + the shot text below.

```
KAI (lead) — signal engineer, night shift at the Halden Relay Station. Man in his late 20s, lean
athletic build, light olive skin. Angular face with high cheekbones, a sharp jawline, a straight
nose, deep-set dark brown eyes under heavy dark brows, short dark stubble beard. Thick, messy,
wavy black hair, wet and falling across his forehead. Wardrobe: long black leather trench coat
reaching below the knee, with a subtly crackled glossy texture and wide lapels, worn open over a
black button-up shirt with the collar open, black trousers, black boots, a thin silver watch.
Phone: matte black, cracked lower-left corner. Manner: brooding, intense, watchful; moves with
purpose, rarely blinks when focused, often glances over his shoulder.
→ Reference photo: refs/kai.jpg (the rainy neon street portrait)

SAM (Kai's younger brother) — man in his early 20s, slimmer than Kai, the same light olive skin
and dark brown eyes (clearly family), clean-shaven, shorter, neater black hair. Wardrobe:
dark-green rain parka with hood, grey hoodie, rucksack, transit pass on a lanyard. Manner: easy
smile, restless, warm, protective of Kai.
→ Reference photo: refs/sam.jpg (to be supplied: same style as Kai's, a rainy neon street portrait)

THE VOICE — never shown. Heard only through the signal: Kai's own voice, slightly older,
distorted with static.
```

```
LOOK (matched to Kai's reference photo — add under Block A in every prompt)
Neon-noir night city: heavy rain falling in visible streaks, wet asphalt mirroring hot magenta,
pink and cyan-teal neon signs. Background soft and hazy with atmospheric mist, pedestrians with
black umbrellas, car headlights blooming into soft orbs. Subject sharp, background falling into
creamy anamorphic bokeh. Colour: teal-cyan shadows against magenta-pink highlights, warm sodium
street lamps as accents, deep blacks. Skin keeps natural tones under the coloured light.
Interiors (the relay station) use the same palette: cyan monitor light plus magenta warning lamps.
```

```
LOCATIONS
- HALDEN RELAY STATION: a concrete control room on a coastal cliff. A wall of monitors, waveform
  screens, cable trays, rain hammering the long slanted windows, a radar dish outside lit by red
  warning lamps. Desk with a cold coffee mug and a printed shift log.
- CITY STREETS: a near-future city at night in rain. Neon reflected in puddles, a maglev line
  overhead, steam rising from vents.
- CENTRAL MAGLEV STATION: a glass and steel concourse, a departures board, platform 4.
```

---

## 2. Shot list

> Every shot: **[Paste Block A + CHARACTERS]** first. Dialogue is lip-synced. "SFX" is the sound for that shot.

### SCENE 1 — Cold open: the signal (0:00–0:42)

**Shot 01 (8s) — Wide establishing shot**
```
Night, violent storm. Aerial wide shot drifting slowly toward the Halden Relay Station on a black
coastal cliff. Waves explode white against the rocks far below. The radar dish turns slowly, red
warning lamps blinking through sheets of rain. Lightning splits the clouds and for one frame lights
the whole cliff. A single warm window glows in the concrete building.
SFX: deep rain bed, ocean roar, distant thunder; a low cello drone begins.
```

**Shot 02 (6s) — Interior wide, slow dolly-in**
```
Control room interior. Slow dolly-in down the length of the room past glowing monitors. Kai sits
alone at the central console, lit by cyan screens, his back to us. Rain streaks the slanted windows.
A wall clock reads 3:16.
SFX: computer hum, rain on glass, faint clock ticking.
```

**Shot 03 (4s) — Insert close-up**
```
Extreme close-up of the wall clock's digital display as 3:16 flips to 3:17. Shallow focus. The
cyan digits flicker once with electrical interference.
SFX: a single soft electronic tick, then a faint crackle.
```

**Shot 04 (5s) — Close-up, monitor**
```
Close-up of a waveform monitor. A flat green line suddenly spikes into a sharp, rhythmic pattern:
three pulses, one gap, seven pulses. The glow throws moving light across the screen bezel.
SFX: the signal tone — a clean, eerie electronic pulse in the pattern 3–1–7.
```

**Shot 05 (5s) — Close-up, Kai**
```
Close-up of Kai's face lit cyan by the monitors. His eyes lift to the screen, pupils tightening;
he slowly sets down his coffee mug without looking at it. Anamorphic, shallow focus.
KAI (under his breath): "Again."
SFX: the signal tone continues, low sub-bass swell.
```

**Shot 06 (6s) — Over-the-shoulder**
```
Over Kai's shoulder: he types fast on a physical keyboard. On screen, a log scrolls — dozens of
entries, all timestamped 03:17:00, night after night. He highlights the newest line.
KAI: "Forty-one nights. Same second. Same pattern."
SFX: keyboard clatter, computer hum.
```

**Shot 07 (8s) — Medium, slow push-in**
```
Medium shot. Kai drags the signal into a decoder window; a progress bar fills. The pulses on the
waveform slow down and smear into a distorted voice spectrum. He pulls on a pair of headphones,
holding one earcup to his ear. Slow push-in.
SFX: static rising, then a garbled, unreadable voice buried in the noise.
```

### SCENE 2 — The voice (0:42–1:20)

**Shot 08 (6s) — Extreme close-up, Kai's ear and eye**
```
Extreme close-up, side profile: the headphone earcup, Kai's eye in sharp focus, monitor light
dancing on his skin. He turns a gain knob slowly with two fingers.
SFX: static clearing gradually.
```

**Shot 09 (7s) — Close-up, Kai**
```
Close-up on Kai. Through the static a voice becomes clear. His expression shifts from focus to
shock — it is his own voice. His lips part; he doesn't breathe.
THE VOICE (Kai's voice, older, crackling): "If you're hearing this, it's three-seventeen.
You have fifteen hours."
SFX: voice processed with radio static; music drops out entirely.
```

**Shot 10 (5s) — Wide, from the back of the room**
```
Wide shot from behind the server racks: Kai alone and small in the cyan control room, frozen,
headphones on, storm flashing through the windows. Controlled handheld, slight drift.
THE VOICE: "Don't let him take the train."
SFX: thunder rolls; low string tremolo.
```

**Shot 11 (5s) — Insert, monitor**
```
Close-up on the decoder screen. The signal metadata fills in line by line. The SOURCE field reads:
HALDEN RELAY STATION. The TIMESTAMP field glitches, then settles on tomorrow's date, 18:40.
Electrical interference ripples across the screen.
SFX: digital crackle; one deep sub-bass hit.
```

**Shot 12 (5s) — Close-up, Kai**
```
Close-up. Kai pulls the headphones off; the static still hisses from them on the desk. He stares
at the screen, then glances around the empty room as if someone could be there.
KAI (whisper): "That's us. That's here."
SFX: headphone static, rain, heartbeat-low pulse.
```

### SCENE 3 — The phone: "Tomorrow, 6:40 PM" (1:20–1:50)

**Shot 13 (4s) — Insert, phone face-down**
```
Close-up of Kai's matte black phone lying face-down on the console beside the coffee mug. It
vibrates once; it rattles against the steel and a thin cyan edge-glow spills onto the desk. Slow
push-in. Kai is out of focus behind it, frozen.
SFX: one phone buzz in near silence; computer hum cuts out.
```

**Shot 14 (6s) — Over-the-shoulder, the reveal**
```
Over Kai's shoulder, close: his hand turns the phone over. Photoreal handset, fingerprint smudges,
cracked lower-left corner, the reflection of his face and of rain-streaked windows in the glass.
A message notification, crisp and legible:
  From: KAI (his own contact entry)
  "Tomorrow, 6:40 PM. Platform 4. Stop Sam."
  Time: 3:17 AM
Rack focus from the screen to his eyes. A quick interference ripple crosses the display, then clears.
SFX: soft digital crackle; sustained high string.
```

**Shot 15 (5s) — Tight close-up, reaction**
```
Tight close-up of Kai's face lit only by the phone: his breath catches, jaw tightens. Lightning
whites out the room for two frames, then back to cyan darkness.
SFX: thunder arrives a beat after the flash; sub-bass swell.
```

**Shot 16 (6s) — Medium, the call**
```
Medium shot. Kai stands, chair rolling back, and dials. Phone to his ear, he paces toward the
window; the storm rages beyond his reflection.
KAI: "Sam. Pick up. Pick up..."
SAM (voicemail, warm, casual): "It's Sam — I'm off to the coast tomorrow, leave a message."
SFX: ringing tone, voicemail beep, rain.
```

### SCENE 4 — City, morning to evening (1:50–2:30)

**Shot 17 (6s) — Wide establishing shot, city at dawn**
```
Wide shot of the near-future city at grey dawn in steady rain. A sleek maglev glides silently along
an elevated line between towers; neon signs fade against the brightening sky.
SFX: city rain, distant maglev whoosh; a restrained piano motif begins.
```

**Shot 18 (7s) — Tracking shot, street**
```
Slow tracking shot alongside Kai as he walks fast through a crowded rain-soaked street, trench coat
collar up, phone in hand. Neon reflections in puddles, steam from vents, umbrellas passing in the
foreground.
SFX: footsteps on wet pavement, crowd murmur, rain.
```

**Shot 19 (7s) — Two-shot, café doorway**
```
Two-shot under a café awning. Sam, hood down, laughs, holding a paper coffee cup. Kai grips his arm.
KAI: "Don't take the train tonight. Please. Just trust me."
SAM (smiling, puzzled): "Since when do you believe in feelings?"
SFX: rain dripping off the awning, café clatter behind.
```

**Shot 20 (5s) — Close-up, Kai**
```
Close-up on Kai; he hesitates, unable to say it out loud.
KAI: "It's not a feeling. It's a signal."
SFX: a faint echo of the 3:17 tone under the café noise.
```

**Shot 21 (5s) — Close-up, Sam**
```
Close-up on Sam. His smile softens; he grips his brother's shoulder.
SAM: "I'll call you when I get there. Six-forty. I'll be fine."
SFX: piano motif returns, a single held note.
```

**Shot 22 (5s) — Insert, time cut**
```
Close-up of Kai's wristwatch as the second hand sweeps and the hours jump: 09:10 → 14:25 → 18:12.
Each jump flickers with electrical interference.
SFX: ticking speeds up, three interference crackles, the music begins to build.
```

### SCENE 5 — Central Maglev Station, 6:40 PM (2:30–3:05)

**Shot 23 (6s) — Wide establishing shot, concourse**
```
Wide shot of the glass-and-steel maglev concourse at dusk. Rain streams down the glass roof; crowds
move in blurred streams. The departures board shows: 18:40 — COASTAL EXPRESS — PLATFORM 4 —
BOARDING.
SFX: station announcements echoing, crowd, rain on the glass roof.
```

**Shot 24 (6s) — Controlled handheld, Kai running**
```
Controlled handheld shot following Kai as he runs through the crowd, weaving between commuters,
breathing hard, scanning faces.
SFX: footsteps echoing on tile, heavy breathing, percussion pulse rising.
```

**Shot 25 (5s) — Point of view, platform 4**
```
Kai's point of view, pushing through the crowd: down the platform, Sam with his rucksack stepping
toward the open maglev doors. The platform clock reads 18:39.
SFX: door chime, announcement: "Coastal Express now departing."
```

**Shot 26 (5s) — Medium, the grab**
```
Medium shot. Kai grabs Sam's rucksack strap and pulls him back from the doors just as they slide
shut. They stumble together onto the platform.
KAI: "Sam!"
SFX: doors sealing with a hiss; music hits a stinger.
```

**Shot 27 (6s) — Wide, maglev departs**
```
Wide shot along the platform. The maglev glides out of the station into the rain, its lights
streaking away into the dark. Kai and Sam stand breathing hard in the foreground.
SAM (angry, shaken): "What is wrong with you?"
SFX: maglev whoosh fading; the music falls away.
```

### SCENE 6 — The final reveal (3:05–3:20)

**Shot 28 (5s) — Insert, the phone again**
```
Close-up: Kai's phone buzzes in his hand. A new message, crisp and legible:
  From: KAI
  "You saved the wrong one."
  Time: 6:40 PM
Interference ripple across the screen.
SFX: single buzz, total silence otherwise.
```

**Shot 29 (6s) — Slow push-in, Kai**
```
Slow push-in to an extreme close-up of Kai's eyes as he reads. Behind him, out of focus, Sam turns
to look at something down the platform. Hold one beat longer than comfortable.
SFX: one sustained low string note.
```

**Shot 30 (6s) — Wide, the reveal**
```
Kai turns. Wide shot down the long platform: under a flickering light at the far end stands a
man in a long black leather trench coat, soaked, holding a matte black phone with a cracked lower-left
corner — Kai himself, older, grey at the temples, a scar along his jaw. He looks straight at Kai, lifts the phone,
and lowers his head. The light above him flickers off; when it comes back on, he is gone.
SFX: the 3:17 signal tone, loud and close; the orchestra swells to a held chord.
```

**Shot 31 (2s) — Hard cut to black**
```
Pure black. One second of total silence, then a faint 3:17 pulse in the darkness.
```

### EPISODE 2 TEASER (3:20–3:35)

**Shot 32 (10s) — Montage, six shots of about 1.5s each**
```
Fast rhythmic montage, a hard cut on every percussion hit:
1) The Halden radar dish turning toward the sky, red lamps pulsing.
2) The relay station's wall clock flipping to 3:17 — the date reads two days later.
3) Older Kai's hand writing "41" on a fogged window.
4) Sam alone in the rain, looking at his own phone, the screen lighting his face.
5) The waveform spiking in a NEW pattern: 6–4–0.
6) Kai at the console, headphones on, whispering: "Who are you trying to save?"
SFX: low percussion, pulsing synth, interference bursts on each cut.
```

**Shot 33 (5s) — Title card**
```
Black frame. Thin, clean white type fades in: "THE 3:17 SIGNAL". Beneath it, a beat later:
"EPISODE 2". A faint cyan scanline passes across the letters.
SFX: a final thunder roll, then a single phone buzz in the dark.
```

---

## 3. Assembly notes

- **Cuts:** cut on action and eye-lines. Lightning flashes and hard cuts to black are the only transitions.
- **J-cuts:** start the sound of the next scene before its picture: station announcements under Shot 22, the city rain under the end of Shot 16.
- **On-screen text** in Shots 03, 06, 11, 14, 23, 25, 28 and 33: if the model garbles it, generate the screen blank and composite the text in the edit.
- **Dialogue:** if your tool can't lip-sync, record or generate the voices separately and sync them in the edit. Process The Voice with band-limited radio static.
- **Same props in every shot:** Kai's cracked phone, the silver watch, Sam's green parka.
- **Music:** a cello and contrabass drone, a sparse piano motif for Kai and Sam, and a pulsing synth tone for the signal (3–1–7). The music drops to silence before Shots 09, 14 and 31.

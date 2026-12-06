# THE 3:17 SIGNAL — SEASON 2: "OBSERVATION"

**Draft.** This continues Episode 1 as shown in your reference images: the 3:17 AM signal, the investigator, the hat-wearing watcher, the hooded hacker, the android on the rooftop, the "Observation Counter 1/8" corridor, the armed squad, the "6:40 PM Tomorrow — Meet at the old station" message, the woman at the old station and the woman in the red scarf. The character names are working names; rename them to match your episode.

Reference images are in `refs/` and `refs/ep1/`. The Season 2 image edits (the counter at **2 / 8** and the new phone message) are in `refs/s2/`.

---

## Cast (working names)

| Character | Reference image | Description to paste into every prompt |
|---|---|---|
| **KAI**, the investigator | `refs/ep1/investigator-monitors.jpg`, `refs/kai.jpg` | Man, late 20s, lean, light olive skin, angular face, sharp jaw, deep-set dark brown eyes, heavy brows, short dark beard, thick messy wavy black hair. Indoors: black hoodie, chunky black wristwatch. Outdoors: long black glossy leather trench coat over a black shirt. Intense, sleepless, watchful. |
| **MEERA** | `refs/ep1/woman-red-scarf.jpg` | Woman, mid 20s, warm brown skin, large dark eyes, small red bindi, dark wavy hair loosely tied with loose strands, deep red wool scarf wrapped high, dark jacket. Frightened but defiant. |
| **VERA**, the woman at the old station | `refs/ep1/old-station-woman.jpg` | Woman, early 30s, olive skin, short dark wind-swept hair, small hoop earrings, long burgundy wool trench coat with a tied belt, black turtleneck, black wide trousers, dark leather holdall. Composed and secretive. |
| **THE WATCHER** | `refs/ep1/watcher-surveillance-room.jpg` | Tall man always seen from behind or in silhouette: black fedora, long dark trench coat, hands in pockets. Stands in a dark surveillance room full of facial-recognition and map screens, with a night city skyline lit gold behind the glass. |
| **GHOST**, the hacker | `refs/ep1/hacker-red-room.jpg` | Hooded figure in a red hoodie, face never shown, in a red neon room lined with screens under a huge pixelated portrait. Cyan floor light strips. |
| **ECHO**, the android | `refs/ep1/android-rooftop.jpg` | Humanoid android with a matte charcoal body, visible seams and joints, and one glowing red eye. Stands on a wet rooftop above a rain-soaked cyberpunk city crossed by faint blue data lines. |
| **THE CLEANERS** | `refs/ep1/red-corridor-squad.jpg` | A five-person tactical team in silhouette: helmets, body armour, rifles held low. Moves through a corridor lined with surveillance cameras, cold white spotlights, red emergency light and fog. |

**Recurring props and places:** Kai's phone (Episode 1 lock screen: "6:40 PM Tomorrow"), the Observation Counter sign (red LED digits), the 3:17 AM tower display, the old station (Victorian platform, gas-style lamps, a dark green passenger train with warm windows).

---

## Season arc: six episodes

1. **"2 / 8"**: Kai wakes at 3:17 AM to a message from an unknown sender: *"Observation 2 of 8."* At the observation facility, the counter has moved from 1/8 to 2/8. Meera has vanished from the city's camera network. Ending: footage of Meera in the red corridor, then the feed cuts to black.
2. **"The Watcher's Room"**: Vera takes Kai through the old station to a disused signal box that looks into the Watcher's surveillance room. On the facial-recognition wall, Kai finds his own face, tagged SUBJECT 1: CLOSED.
3. **"Ghost Protocol"**: Ghost is the one sending the 3:17 signal, to warn the subjects. Kai tracks the source to the red room, but Ghost is only ever there on a screen.
4. **"ECHO"**: The android on the rooftop has been observing every subject. Its red eye records everything. Ghost tries to take control of it at 3:17 exactly.
5. **"Cleaners"**: The squad sweeps the corridor. Kai and Vera have eight minutes to pull Meera out before the counter moves to 3/8.
6. **"8 / 8"**: The Watcher turns around at last. Every subject's phone lights up at once: *"6:40 PM. Tomorrow."* Cliffhanger.

---

## Season 2, Episode 1, "2 / 8": photoreal shot prompts

**How to get the most realistic result** (Kling 2.x, Veo 3, Runway Gen-4 or Hailuo):
- **Make each shot image-to-video.** Generate or choose a perfect start frame first, using the character's reference image. Use the matching reference image from the cast table in every shot that character appears in.
- **Name real camera gear in every prompt:** *"shot on ARRI Alexa 35, Cooke anamorphic 50mm, T2.0"*. Lens names push models toward photographic results.
- **Describe physical detail:** skin pores, peach fuzz, wet hair strands, breath vapour in cold air, raindrops on a coat, fingerprints on glass.
- **Keep motion small and believable:** a slow push-in, a blink, a turn of the head. Big actions are where AI video looks fake.
- **Finishing:** upscale to 4K (Topaz Video AI or the generator's own upscaler), add real 35mm grain in the grade, and lip-sync dialogue with the generator's lip-sync or a dedicated tool.
- **Negative prompt for every shot:** `cartoon, CGI, 3D render, plastic skin, waxy face, over-smoothed, morphing, extra fingers, warped hands, text artefacts, watermark, flicker`.

**Style block (paste first in every prompt):**
```
Photorealistic live-action film still in motion, international sci-fi mystery thriller. Shot on ARRI
Alexa 35 with Cooke anamorphic lenses, 2.39 look inside a 16:9 frame, shallow depth of field, oval
bokeh, subtle horizontal lens flares. Night, heavy rain, wet reflective surfaces, volumetric fog,
practical neon in red and cyan, deep natural blacks, teal shadows against warm and red highlights,
fine 35mm grain. Natural skin texture with visible pores, realistic eyes with moist highlights,
subtle micro-expressions, believable weight and breathing. 24 fps, 180° shutter motion blur.
```

### Cold open (0:00–0:50)
**S01 (6s), extreme wide shot, aerial:** Storm over the city at night. The tower's LED façade reads **3:17 AM** and, below it, **THE 3:17 SIGNAL** in red. A police helicopter's spotlight sweeps through the rain. A hooded figure stands at the edge of a rooftop in the foreground. Slow aerial push toward the tower; lightning lights up the clouds. *Ref: title-tower-317am.jpg*
**S02 (5s), close-up:** Kai asleep at his desk under monitor light; his black wristwatch shows 3:16. The phone beside him vibrates against the wood and the screen lights his face cyan. His eyes open. *Ref: investigator-monitors.jpg*
**S03 (5s), insert:** A hand turns the phone over. Lock screen: a notification from **UNKNOWN**: *"Observation 2 of 8."* Fingerprint smudges on the glass and a faint reflection of Kai's eyes. Slow push-in, focus pulled to the text. *Ref: s2/phone-observation-2of8.jpg*
**S04 (5s), medium close-up:** Kai sits up, breath held, his face lit only by the phone. Over his shoulder, every monitor in the room flickers at once with the 3-1-7 waveform. *Ref: investigator-monitors.jpg*

### The facility (0:50–1:50)
**S05 (7s), wide shot, slow tracking from behind:** Kai, now in his long black leather trench coat, walks down the steel observation corridor toward a cold white doorway. Figures in dark coats stand motionless along the walls. Over the doorway, the red LED sign **OBSERVATION COUNTER 1 / 8** flickers, glitches, and changes to **2 / 8**. *Ref: observation-counter-corridor.jpg → s2/observation-counter-2of8.jpg*
**S06 (4s), close-up:** Kai stops; red LED light flickers across his face. Rain from his coat drips onto the steel floor. *Ref: kai.jpg*
**S07 (6s), wide shot, slow push-in from behind:** The Watcher stands motionless before his surveillance wall. A facial-recognition wireframe rotates on one screen; a map with glowing connection lines fills another. On the face grid, a new photo is highlighted in red: Meera. Through the window, the night skyline glows gold. *Ref: watcher-surveillance-room.jpg*

### Meera (1:50–2:40)
**S08 (6s), medium close-up, handheld:** Meera pushes through a crowded street lit red, her scarf pulled up, eyes darting. Dark-coated figures turn their heads to follow her. *Ref: woman-red-scarf.jpg*
**S09 (5s), POV, security camera:** Grainy CCTV-style feed of Meera crossing the frame, with a timecode burned in at **03:17:42** and a red tracking box locked on her face. The feed glitches and freezes on her frightened look into the lens.
**S10 (7s), wide shot, slow dolly:** The red corridor. Surveillance cameras on both walls swivel in unison toward the end of the corridor, where five armed Cleaners stand silhouetted in red fog under cold white spotlights. *Ref: red-corridor-squad.jpg*

### The old station (2:40–3:30)
**S11 (7s), wide shot, tracking:** The old station at night in rain. Vera walks along the platform beside the dark green train, holdall in hand, lamplight shining on the wet stone. She stops and looks back toward the camera. *Ref: old-station-woman.jpg*
**S12 (5s), two-shot:** Kai meets her under a lamp; rain falls between them. VERA: *"You were number one. She's number two."* KAI: *"Who's counting?"* VERA (looks up at the station clock): *"Someone who never misses 3:17."*
**S13 (5s), rooftop wide shot:** ECHO the android stands at the rail high above the city, blue data lines pulsing through the streets below. Its head turns slowly toward the station and its red eye brightens. *Ref: android-rooftop.jpg*

### Ending (3:30–4:10)
**S14 (5s), slow push-in:** Ghost's red room. The hooded figure types; on the central screen the counter ticks **2 / 8 → 3 / 8 → 2 / 8**, as if someone is fighting over it. *Ref: hacker-red-room.jpg*
**S15 (4s), close-up:** Meera in the red corridor, turning toward a sound off-screen, terrified. Hard cut to black. *Ref: woman-red-scarf.jpg*
**S16 (6s), end card:** Black. One second of silence, then the 3-1-7 pulse. **THE 3:17 SIGNAL**, then **SEASON 2**, then **TO BE CONTINUED...**

**Sound for the episode:** braams and sub hits on the reveals, a ticking clock that speeds up through the facility scenes, rain and thunder outdoors, steel footsteps with echo in the corridor, a two-tone alarm in the red corridor, a distant train horn at the old station, and the 3-1-7 signal tone as the show's motif.

---

## New scene: "The Broadcast" (Episode 5, *Cleaners*)

Inspired by the masked-gang control-room image you sent. The people in that photo look like real actors from an existing drama, so this scene uses our own cast instead.

**B01 (6s), wide shot, slow push-in:** A TV broadcast control room at night. Walls of monitors show fires, test patterns and CCTV feeds, each labelled with a channel code. Kai stands at the mixing desk in the centre, hands half-raised, a fresh cut on his cheekbone. Behind him, a dozen figures in dark purple hooded robes wear ornate carved masks (demon, fox, bird) and hold rifles low. Cold blue monitor light from the front, magenta rim light behind. *Ref for Kai: kai-closeup.jpg*
**B02 (4s), close-up:** Kai's eyes flick to one monitor: the OBSERVATION COUNTER feed reads **5 / 8**.
**B03 (5s), medium shot:** Behind the masked line, Vera calmly lowers a horned mask from her face. She has been with them all along.
**B04 (4s), insert:** A masked figure presses a red key on the desk. Every monitor in the room flips to the same image, a glowing white triangle, and the clock reads **3:17**.

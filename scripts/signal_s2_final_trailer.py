#!/usr/bin/env python3
"""Render the ~107s final Season 2 trailer of THE 3:17 SIGNAL.

Reuses the picture engine of signal_s2_trailer.py (parallax, depth of field, layered
weather, lens effects) with a longer three-act cut that ends on the Season 2 poster:
  Act 1 (mystery)    : the observation log, 3:17 AM, Kai, the counter goes 1/8 -> 2/8, the watcher.
  Act 2 (expansion)  : "the truth awakens", the network goes global, android, hacker, Meera,
                       the hooded figure, the old station, the phone.
  Act 3 (escalation) : the squad, the portal and the drones, a flash montage, the masked figure,
                       "the final signal is coming...", silence, the poster reveal.
The score builds with the cut: drone -> pulsing ostinato -> percussion and braams -> silence -> hit.

    python3 scripts/signal_s2_final_trailer.py output/317-signal-s2-final-trailer.mp4
"""
import math
import os
import subprocess
import sys
import tempfile
import wave
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signal_s2_trailer as eng  # noqa: E402

W, H, FPS, SR, FD = eng.W, eng.H, eng.FPS, eng.SR, eng.FD

eng.BOXES.update({
    "s2/kai-closeup.jpg": (0, 0, 335, 322),
    "s2/meera-rain.jpg": (40, 0, 300, 322),
    "s2/hooded-red-clock.jpg": (0, 95, 185, 342),
    "s2/kai-globe-network.jpg": (0, 60, 310, 366),
    "s2/triangle-mask.jpg": (15, 0, 350, 280),
})

P = lambda img, d, a, b, **k: dict(kind="plate", img=img, d=d, a=a, b=b, **k)
C = lambda text, d, **k: dict(kind="card", text=text, d=d, **k)
F = lambda img, d, c=(.5, .45, 1.15): P(img, d, c, (c[0], c[1], c[2] * 1.12), shake=3.5, glitch_in=True, flicker=.2)

SHOTS = [
    # ---- ACT 1: mystery ----
    dict(kind="log", d=5.0),
    P("ep1/title-tower-317am.jpg", 6.5, (.5, .55, 1.0), (.5, .45, 1.2), par=(1.12, -30, 0), dof=(0, 2.5),
      rain=1.0, lightning=[2.4], fog=.15, flicker=.15),
    P("s2/kai-closeup.jpg", 5.0, (.4, .45, 1.0), (.36, .4, 1.15), par=(1.08, 12, 0), dof=(0.5, 3), rain=.6),
    P("s2/observation-counter-2of8.jpg", 6.0, (.5, .22, 1.0), (.5, .58, 1.18), par=(1.15, 0, 0), dof=(0, 2),
      shake=1.5, flicker=.3, fog=.2, before=("ep1/observation-counter-corridor.jpg", 2.0)),
    P("ep1/watcher-surveillance-room.jpg", 5.5, (.5, .5, 1.0), (.5, .45, 1.12), par=(1.1, 0, 8), dof=(1, 3),
      flicker=.25, fog=.06),
    P("s2/holo-truth-awakens-wide.jpg", 4.5, (.5, .5, 1.0), (.5, .5, 1.15), flicker=.35, glitch_in=True, glitch_at=3.0),
    C("EIGHT SUBJECTS.", 2.0),
    # ---- ACT 2: expansion ----
    P("s2/kai-globe-network.jpg", 5.5, (.45, .55, 1.0), (.5, .5, 1.15), par=(1.1, -25, 0), dof=(0, 2.5),
      pulse=.35, flicker=.2),
    P("ep1/android-rooftop.jpg", 4.5, (.45, .5, 1.1), (.6, .45, 1.2), par=(1.05, -60, 0), dof=(0, 2.5),
      rain=.8, fog=.25, pulse=.35),
    P("ep1/hacker-red-room.jpg", 4.0, (.5, .35, 1.0), (.5, .62, 1.35), flicker=.3, pulse=.2, glitch_in=True),
    C("ONE SIGNAL.", 2.0),
    P("s2/meera-rain.jpg", 4.5, (.5, .4, 1.0), (.5, .36, 1.15), par=(1.08, 0, 0), dof=(0.5, 3), rain=.7, pulse=.15),
    P("s2/hooded-red-clock.jpg", 4.5, (.5, .55, 1.0), (.55, .5, 1.15), par=(1.12, -15, 0), dof=(0, 2),
      rain=.8, pulse=.45, fog=.15),
    P("ep1/old-station-woman.jpg", 3.5, (.3, .42, 1.08), (.36, .4, 1.2), par=(1.1, 20, 0), dof=(1, 3), rain=.9),
    P("s2/phone-observation-2of8.jpg", 4.0, (.5, .48, 1.0), (.5, .52, 1.15), buzz=.4, glitch_at=2.2, glitch_in=True),
    C("NO ONE IS UNOBSERVED.", 2.2),
    # ---- ACT 3: escalation ----
    P("ep1/red-corridor-squad.jpg", 3.0, (.5, .6, 1.0), (.5, .64, 1.9), shake=3, pulse=.35, fog=.25, flicker=.2),
    P("s2/portal-crowd-drones.jpg", 4.0, (.5, .55, 1.0), (.5, .5, 1.3), shake=1.2, flicker=.35, rain=.7, fog=.15),
    F("kai.jpg", .7, (.47, .3, 1.4)),
    F("ep1/woman-red-scarf.jpg", .7, (.47, .4, 1.4)),
    F("ep1/investigator-monitors.jpg", .7, (.55, .4, 1.3)),
    F("s2/triangle-mask.jpg", .7, (.5, .45, 1.2)),
    F("ep1/android-rooftop.jpg", .6, (.6, .45, 1.3)),
    F("ep1/hacker-red-room.jpg", .6, (.5, .6, 1.3)),
    F("s2/meera-rain.jpg", .6, (.5, .4, 1.2)),
    F("ep1/watcher-surveillance-room.jpg", .6, (.5, .45, 1.2)),
    P("s2/triangle-mask.jpg", 5.0, (.45, .5, 1.0), (.45, .45, 1.25), par=(1.1, 0, 0), dof=(0, 3), flicker=.45, fog=.1),
    dict(kind="final", d=3.2),
    dict(kind="black", d=1.5),
    P("s2/poster-season2.jpg", 9.0, (.5, .5, 1.7), (.5, .5, 1.0), flicker=.2, rain=.4, fade_out=1.2),
    dict(kind="soon", d=3.5),
]
STARTS = np.cumsum([0] + [s["d"] for s in SHOTS])
DUR = float(STARTS[-1])
eng.SHOTS, eng.STARTS, eng.DUR = SHOTS, STARTS, DUR


class Renderer(eng.Renderer):
    def text_frame(self, t):
        kind = self.s["kind"]
        if kind not in ("final", "soon"):
            return super().text_frame(t)
        img = Image.new("RGB", (W, H), 0)
        d = ImageDraw.Draw(img)

        def put(text, font, y, col, a):
            w = d.textlength(text, font=font)
            d.text(((W - w) / 2, y), text, font=font, fill=tuple(int(c * max(0, a)) for c in col))

        out = min(1, (self.d - t) / .5)
        if kind == "final":
            fs = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 40)
            fb = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 76)
            put("THE", fs, H / 2 - 120, (235, 235, 240), min(1, t / .4) * out)
            if t > .5:
                put("FINAL SIGNAL", fb, H / 2 - 60, (235, 35, 45), min(1, (t - .5) / .3) * out)
            if t > 1.2:
                put("IS COMING...", fs, H / 2 + 40, (235, 235, 240), min(1, (t - 1.2) / .5) * out)
            glitch = .5 < t < .6
        else:
            fs = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 44)
            fm = ImageFont.truetype(FD + "DejaVuSansMono.ttf", 22)
            put("COMING SOON", fs, H / 2 - 40, (240, 240, 245), min(1, t / .8) * min(1, (self.d - t) / 1.0))
            put("3 : 1 7", fm, H / 2 + 30, (230, 40, 45), min(1, max(0, t - .8) / .8) * min(1, (self.d - t) / 1.0))
            glitch = False
        a = np.asarray(img).astype(np.float32)
        a = a + cv2.GaussianBlur(a, (0, 0), 12) * .8
        return a, glitch

    def frame(self, t):
        s = self.s
        if s["kind"] == "plate" and "fade_out" in s:
            a, g = self.plate_frame(t)
            a = a * max(0, min(1, t / .1, (self.d - t) / s["fade_out"]))
            return np.clip(self.lens(a, g), 0, 255).astype(np.uint8)
        return super().frame(t)


def render_shot(args):
    idx, path = args
    r = Renderer(idx)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", path],
        stdin=subprocess.PIPE)
    for k in range(int(round(r.d * FPS))):
        ff.stdin.write(r.frame(k / FPS).tobytes())
    ff.stdin.close()
    ff.wait()
    return idx


# ---------------- sound ----------------
def render_audio(path):
    rng = np.random.default_rng(3173)
    n = int(DUR * SR)
    t = np.arange(n) / SR
    L, R = np.zeros(n), np.zeros(n)
    st = lambda i: float(STARTS[i])
    idx = {id(s): i for i, s in enumerate(SHOTS)}
    find = lambda pred: [i for i, s in enumerate(SHOTS) if pred(s)]

    def lp(x, fc, hp=0):
        f = np.fft.rfftfreq(len(x), 1 / SR)
        g = 1 / (1 + (f / fc) ** 4)
        if hp:
            g = g / (1 + (hp / np.maximum(f, 1)) ** 4)
        return np.fft.irfft(np.fft.rfft(x) * g, len(x))

    def add(at, sig, vol=1.0, pan=0.0, echo=False):
        if echo:
            out = np.concatenate([sig, np.zeros(int(.6 * SR))])
            for dl, g in ((.11, .45), (.23, .3), (.41, .18)):
                k = int(dl * SR)
                out[k:k + len(sig)] += sig * g
            sig = out
        i = int(at * SR)
        j = min(n, i + len(sig))
        if j <= i:
            return
        L[i:j] += vol * sig[: j - i] * math.sqrt(1 - pan) / 1.2
        R[i:j] += vol * sig[: j - i] * math.sqrt(1 + pan) / 1.2

    def env(m, a=.005, rel=6.0):
        tt = np.arange(m) / SR
        return np.minimum(1, tt / a) * np.exp(-tt * rel)

    def tone(fr, dur, vol, rel=6):
        m = int(dur * SR)
        tt = np.arange(m) / SR
        return vol * (np.sin(2 * np.pi * fr * tt) + .25 * np.sin(4 * np.pi * fr * tt)) * env(m, .003, rel)

    def braam(at, vol=.9, root=36.71):
        m = int(4.5 * SR)
        tt = np.arange(m) / SR
        s = np.zeros(m)
        for fr in (root, root * 1.5, root * 2):
            for h in range(1, 14):
                s += np.sin(2 * np.pi * fr * h * tt * (1 + .002 * rng.normal())) / h
        s = np.tanh(lp(s, 900) * 1.8) * np.minimum(1, tt / .04) * np.exp(-tt * .9)
        add(at, vol * .35 * s)
        add(at, vol * .5 * np.sin(2 * np.pi * (45 - 12 * tt) * tt) * np.exp(-tt * 1.2))

    def taiko(at, vol=.6):
        m = int(1.2 * SR)
        tt = np.arange(m) / SR
        body = np.sin(2 * np.pi * (95 * tt - 25 * tt ** 2)) * np.exp(-tt * 5)
        skin = lp(rng.normal(0, 1, m), 1500, hp=150) * np.exp(-tt * 30)
        add(at, vol * (body + .35 * skin), echo=True)

    def thunder(at, vol=.7):
        m = int(5 * SR)
        th = lp(rng.normal(0, 1, m), 140) * np.exp(-np.arange(m) / SR * .9) * np.minimum(1, np.arange(m) / (.08 * SR))
        add(at, vol * th / np.abs(th).max())

    def crackle(at, dur=.35, vol=.35):
        m = int(dur * SR)
        add(at, vol * lp(rng.normal(0, 1, m) * (rng.random(m) > .96), 6000, hp=800), pan=rng.uniform(-.5, .5))

    def whoosh(at, dur=.5, vol=.25):
        m = int(dur * SR)
        tt = np.arange(m) / SR
        add(at - dur * .7, vol * lp(rng.normal(0, 1, m), 3500, hp=300) * np.sin(np.pi * tt / dur) ** 3)

    def buzz(at):
        m = int(.5 * SR)
        tt = np.arange(m) / SR
        s = np.tanh(4 * np.sin(2 * np.pi * 165 * tt)) * (.6 + .4 * np.sin(2 * np.pi * 28 * tt))
        add(at, .22 * lp(s, 2500) * np.minimum(1, (.5 - tt) * 30))

    def signal(at, vol=.22):
        k = 0.0
        for g in (3, 1, 7):
            for _ in range(g):
                add(at + k, tone(880, .17, vol) + tone(1320, .17, vol * .25))
                k += .19
            k += .33

    def step(at, vol=.3, pan=0.0, echo=False):
        m = int(.25 * SR)
        s = np.sin(2 * np.pi * 75 * np.arange(m) / SR) * env(m, .002, 30) * .8 + \
            lp(rng.normal(0, 1, m), 3000, hp=600) * env(m, .001, 40) * .6
        add(at, vol * s, pan=pan, echo=echo)

    act2, act3 = st(7), st(16)
    final_i = find(lambda s: s["kind"] == "final")[0]
    black_i = final_i + 1
    poster_i = black_i + 1

    # rain bed
    rain_lvl = np.zeros(n)
    for i, s in enumerate(SHOTS):
        if s.get("rain"):
            rain_lvl[int(st(i) * SR):int(st(i + 1) * SR)] = .22
    rain_lvl = np.convolve(rain_lvl, np.ones(SR // 4) / (SR // 4), "same")
    for ch in (L, R):
        r = lp(rng.normal(0, 1, n), 5000, hp=400)
        ch += r / np.abs(r).max() * rain_lvl

    # drone that thickens act by act
    drone = sum(np.sin(2 * np.pi * f * t + p) / (k + 1) for k, (f, p) in enumerate([(36.7, 0), (55, 1), (73.4, 2), (110, .5)]))
    dl = np.clip(t / 6, 0, 1) * np.interp(t, [0, act2, act3, st(final_i)], [.06, .08, .11, .13])
    dl[int(st(final_i) * SR):int(st(poster_i) * SR)] = 0
    dl = np.convolve(dl, np.ones(SR // 5) / (SR // 5), "same")
    L += drone * dl
    R += np.roll(drone, 300) * dl

    # sparse piano motif in act 1 (D minor)
    for k, (at, fr) in enumerate([(1.0, 587.3), (2.2, 440.0), (3.4, 466.2), (5.6, 349.2), (12.0, 587.3), (13.2, 523.3),
                                  (14.4, 440.0), (19.0, 587.3), (20.2, 440.0), (21.4, 349.2), (22.6, 293.7)]):
        add(at, tone(fr, 2.5, .1, rel=1.6) + tone(fr / 2, 2.5, .05, rel=1.6), pan=.2 * (-1) ** k)

    # act 2-3 ostinato: driving low strings, eighth notes, getting louder and faster
    bpm_t = act2
    notes = [73.4, 73.4, 87.3, 73.4, 65.4, 73.4, 82.4, 73.4]
    k = 0
    while bpm_t < st(final_i):
        prog = (bpm_t - act2) / (st(final_i) - act2)
        step_len = .3 - .1 * prog
        fr = notes[k % 8]
        m = int(.28 * SR)
        tt = np.arange(m) / SR
        saw = sum(np.sin(2 * np.pi * fr * h * tt) / h for h in range(1, 9))
        add(bpm_t, (.05 + .1 * prog) * lp(saw, 1200) * env(m, .01, 9), pan=.15 * (-1) ** k)
        bpm_t += step_len
        k += 1
    # rising string tension through act 3
    a, b = int(act3 * SR), int(st(final_i) * SR)
    tt = np.arange(b - a) / SR
    gl = 293.7 * (1 + .6 * tt / tt[-1])
    strings = sum(np.sin(2 * np.pi * np.cumsum(gl * mul) / SR + rng.random() * 6) for mul in (1, 1.003, 2, 1.498))
    strings *= (.5 + .5 * np.sin(2 * np.pi * 10 * tt)) * (tt / tt[-1]) ** 2 * .06
    L[a:b] += strings
    R[a:b] += strings

    # act 1 events
    crackle(st(0), .4, .4)
    for i in range(30):
        add(st(0) + .4 + i * .1, tone(2400, .01, .03, rel=300))
    signal(st(0) + 3.0, .15)
    braam(st(1), .8)
    thunder(st(1) + 2.8, .75)
    signal(st(1) + 3.8, .16)
    add(st(2) + .5, tone(110, 3.5, .1, rel=.8))
    for i in range(9):
        step(st(3) + .3 + i * .62, .3, pan=.1 * (-1) ** i, echo=True)
    crackle(st(3) + 2.0, .3, .6)
    braam(st(3) + 2.0, .7, 41.2)
    crackle(st(4), .3, .4)
    crackle(st(5), .3, .5)
    crackle(st(5) + 3.0, .25, .5)
    for i in range(12):
        add(st(5) + .5 + i * .08, tone(1800 + 200 * (i % 3), .03, .05, rel=80))
    braam(st(6), .9)
    # act 2 events
    braam(st(7), .7, 32.7)
    for i in range(6):
        add(st(7) + .6 + i * .7, tone(1046.5, .2, .06, rel=10), pan=.4)
    m = int(1.4 * SR)
    tt = np.arange(m) / SR
    add(st(8) + 1.2, .12 * np.sin(2 * np.pi * (300 * tt + 260 * tt ** 2)) * np.sin(np.pi * tt / 1.4) ** 2, pan=.5)
    for kk in np.cumsum(rng.uniform(.06, .16, 35)):
        if kk < 3.6:
            mm = int(.03 * SR)
            add(st(9) + .2 + kk, .22 * lp(rng.normal(0, 1, mm), 7000, hp=1500) * env(mm, .001, 120))
    braam(st(10), .9, 32.7)
    for b in range(4):
        for kk, g in ((0, 1), (.26, .7)):
            mm = int(.3 * SR)
            add(st(11) + b * .95 + kk, .5 * g * np.sin(2 * np.pi * 48 * np.arange(mm) / SR) * env(mm, .004, 14))
    braam(st(12) + .2, .6, 43.65)
    m = int(3 * SR)
    tt = np.arange(m) / SR
    horn = lp(sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (277.2, 349.2, 415.3)), 900)
    add(st(13) + .3, .05 * horn * np.minimum(1, tt / .4) * np.minimum(1, (3 - tt)), pan=.6, echo=True)
    buzz(st(14) + .4)
    buzz(st(14) + 1.2)
    crackle(st(14) + 2.2, .3, .5)
    braam(st(15), 1.0)
    # act 3 events: percussion on the beat, alarm, drones, flash montage hits
    beat = act3
    while beat < st(final_i):
        taiko(beat, .35 + .35 * (beat - act3) / (st(final_i) - act3))
        beat += .5
    m = int(2.8 * SR)
    tt = np.arange(m) / SR
    fr = np.where((tt // .35) % 2 == 0, 660, 880)
    add(st(16), .06 * lp(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(fr) / SR)), 3000), pan=-.3, echo=True)
    for i in range(6):
        step(st(16) + .2 + i * .42, .4, pan=.2, echo=True)
    m = int(4 * SR)
    tt = np.arange(m) / SR
    rotor = lp(rng.normal(0, 1, m), 2500, hp=200) * (.6 + .4 * np.sin(2 * np.pi * 70 * tt))
    add(st(17), .08 * rotor * np.sin(np.pi * tt / 4), pan=-.4)
    add(st(17), .06 * np.roll(rotor, 5000) * np.sin(np.pi * tt / 4), pan=.4)
    for i in find(lambda s: s["kind"] == "plate" and s["d"] < 1.0):
        whoosh(st(i), .45, .3)
        taiko(st(i), .55)
        crackle(st(i), .12, .4)
    tri = find(lambda s: s.get("img") == "s2/triangle-mask.jpg" and s["d"] > 1)[0]
    braam(st(tri), 1.0, 29.1)
    signal(st(tri) + 1.5, .14)
    # riser into the final card, then silence, then the poster hit
    a, b = int((st(final_i) - 3.0) * SR), int(st(final_i) * SR)
    tt = np.arange(b - a) / SR
    riser = lp(rng.normal(0, 1, b - a), 6000, hp=500) * (tt / tt[-1]) ** 2 * .25 + \
        np.sin(2 * np.pi * np.cumsum(200 + 1600 * (tt / tt[-1]) ** 2) / SR) * (tt / tt[-1]) ** 2 * .08
    L[a:b] += riser
    R[a:b] += riser
    braam(st(final_i) + .5, 1.1, 36.71)
    a, b = int(st(black_i) * SR), int(st(poster_i) * SR)
    L[a:b] *= .02
    R[a:b] *= .02
    braam(st(poster_i), 1.2, 36.71)
    taiko(st(poster_i), .8)
    signal(st(poster_i) + 2.5, .2)
    thunder(st(poster_i) + 5.0, .55)
    # resolve: a held D minor chord under the poster and the last card
    a, b = int(st(poster_i) * SR), n
    tt = np.arange(b - a) / SR
    chord = sum(np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt) for f in (146.8, 174.6, 220.0, 293.7))
    chord = lp(chord, 1500) * np.minimum(1, tt / 2.0) * .035
    L[a:b] += chord
    R[a:b] += np.roll(chord, 200)
    buzz(st(len(SHOTS) - 1) + 2.4)

    mix = np.stack([L, R], 1)
    mix *= np.clip(t / .8, 0, 1)[:, None] * np.clip((DUR - t) / .8, 0, 1)[:, None]
    mix = np.tanh(mix * 1.4)
    mix *= .89 / np.abs(mix).max()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/317-signal-s2-final-trailer.mp4"
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "mix.wav")
    render_audio(wav)
    print("audio done", flush=True)
    parts = [os.path.join(tmp, f"s{i:02d}.mp4") for i in range(len(SHOTS))]
    order = sorted(range(len(SHOTS)), key=lambda i: -SHOTS[i]["d"])
    with Pool(os.cpu_count()) as p:
        for i in p.imap_unordered(render_shot, [(i, parts[i]) for i in order]):
            print(f"shot {i + 1:02d} rendered", flush=True)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-vf", "hqdn3d=0:0:3:3", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "224k", "-shortest", "-movflags", "+faststart", dst], check=True)
    print(dst)


if __name__ == "__main__":
    main()

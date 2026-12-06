#!/usr/bin/env python3
"""Render a 30s vertical (1080x1920) Instagram Reel for Season 1 / Episode 1 of THE 3:17 SIGNAL.

Uses the vertical Reel engine of signal_s2_reel.py with Episode 1 pictures only, and ends
on the original "THE 3:17 SIGNAL / EPISODE 1 / TO BE CONTINUED..." frame.

    python3 scripts/signal_s1_reel.py output/317-signal-s1-reel.mp4
"""
import math
import os
import subprocess
import sys
import tempfile
import wave
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signal_s2_reel as reel  # noqa: E402

eng = reel.eng
W, H, FPS, SR = reel.W, reel.H, reel.FPS, reel.SR
P, C, FL = reel.P, reel.C, reel.FL

SHOTS = [
    P("ep1/title-tower-317am.jpg", 2.6, (.5, .5, 1.0), (.5, .45, 1.12), rain=1.0, lightning=[.15, 1.6], fog=.15, flicker=.15),
    P("ep1/android-rooftop.jpg", 1.8, (.66, .5, 1.0), (.69, .45, 1.1), rain=.8, fog=.25, pulse=.4),
    P("ep1/hacker-red-room.jpg", 1.6, (.5, .4, 1.0), (.5, .62, 1.15), flicker=.3, pulse=.2, glitch_in=True),
    C("EVERY NIGHT\nAT 3:17...", 1.4),
    P("ep1/investigator-monitors.jpg", 2.0, (.52, .5, 1.0), (.53, .42, 1.12), par=(1.06, 0, 0), dof=(.5, 3), flicker=.22),
    P("kai.jpg", 1.8, (.47, .45, 1.0), (.47, .35, 1.15), par=(1.06, 0, 0), dof=(0, 2.5), rain=.8, lightning=[1.2]),
    P("ep1/watcher-surveillance-room.jpg", 1.8, (.5, .5, 1.0), (.5, .45, 1.1), par=(1.08, 0, 0), dof=(1, 3), flicker=.25),
    C("...A SIGNAL\nARRIVES.", 1.4),
    P("ep1/observation-counter-corridor.jpg", 2.0, (.53, .3, 1.0), (.53, .45, 1.1), par=(1.1, 0, 0), shake=1.5,
      flicker=.3, fog=.2),
    P("ep1/red-corridor-squad.jpg", 1.6, (.5, .6, 1.0), (.5, .64, 1.6), shake=3, pulse=.35, fog=.25, flicker=.2),
    P("ep1/phone-640pm-message.jpg", 2.2, (.58, .45, 1.0), (.58, .5, 1.08), buzz=.3, glitch_in=True, glitch_at=1.5),
    P("ep1/old-station-woman.jpg", 2.0, (.33, .45, 1.0), (.35, .42, 1.1), par=(1.08, 10, 0), dof=(1, 3), rain=.9),
    FL("ep1/android-rooftop.jpg", .7, .42),
    FL("ep1/hacker-red-room.jpg", .5, .6),
    FL("kai.jpg", .47, .4),
    FL("ep1/watcher-surveillance-room.jpg", .5, .45),
    P("ep1/woman-red-scarf.jpg", 1.8, (.42, .28, 1.5), (.42, .26, 1.65), pulse=.3, shake=1.5),
    C("WHO IS\nSENDING IT?", 1.4),
    reel.FIT("ep1/woman-red-scarf.jpg", 2.84, flicker=.15, fade_out=.6, zoom=(1.0, 1.06),
             captions=(("SEASON 2", 92, (230, 40, 45)), ("COMING SOON", 46, (240, 240, 245)))),
]
STARTS = np.cumsum([0] + [s["d"] for s in SHOTS])
DUR = float(STARTS[-1])
reel.SHOTS[:] = SHOTS
eng.STARTS, eng.DUR = STARTS, DUR


def render_audio(path):
    rng = np.random.default_rng(3175)
    n = int(DUR * SR)
    t = np.arange(n) / SR
    L, R = np.zeros(n), np.zeros(n)
    st = lambda i: float(STARTS[i])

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
        if j > i:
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
        m = int(4.0 * SR)
        tt = np.arange(m) / SR
        s = sum(np.sin(2 * np.pi * fr * h * tt * (1 + .002 * rng.normal())) / h
                for fr in (root, root * 1.5, root * 2) for h in range(1, 14))
        s = np.tanh(lp(s, 900) * 1.8) * np.minimum(1, tt / .03) * np.exp(-tt * 1.0)
        add(at, vol * .35 * s)
        add(at, vol * .5 * np.sin(2 * np.pi * (45 - 12 * tt) * tt) * np.exp(-tt * 1.2))

    def taiko(at, vol=.6):
        m = int(1.0 * SR)
        tt = np.arange(m) / SR
        add(at, vol * (np.sin(2 * np.pi * (95 * tt - 25 * tt ** 2)) * np.exp(-tt * 5) +
                       .35 * lp(rng.normal(0, 1, m), 1500, hp=150) * np.exp(-tt * 30)), echo=True)

    def crackle(at, dur=.3, vol=.35):
        m = int(dur * SR)
        add(at, vol * lp(rng.normal(0, 1, m) * (rng.random(m) > .96), 6000, hp=800), pan=rng.uniform(-.5, .5))

    def whoosh(at, dur=.45, vol=.28):
        m = int(dur * SR)
        tt = np.arange(m) / SR
        add(at - dur * .7, vol * lp(rng.normal(0, 1, m), 3500, hp=300) * np.sin(np.pi * tt / dur) ** 3)

    def buzz(at):
        m = int(.5 * SR)
        tt = np.arange(m) / SR
        s = np.tanh(4 * np.sin(2 * np.pi * 165 * tt)) * (.6 + .4 * np.sin(2 * np.pi * 28 * tt))
        add(at, .24 * lp(s, 2500) * np.minimum(1, (.5 - tt) * 30))

    def signal(at, vol=.2):
        k = 0.0
        for g in (3, 1, 7):
            for _ in range(g):
                add(at + k, tone(880, .15, vol) + tone(1320, .15, vol * .25))
                k += .15
            k += .25

    def thunder(at, vol=.7):
        m = int(3.5 * SR)
        th = lp(rng.normal(0, 1, m), 140) * np.exp(-np.arange(m) / SR) * np.minimum(1, np.arange(m) / (.05 * SR))
        add(at, vol * th / np.abs(th).max())

    end_i = len(SHOTS) - 1
    cards = [i for i, s in enumerate(SHOTS) if s["kind"] == "card"]

    lvl = np.zeros(n)
    for i, s in enumerate(SHOTS):
        if s.get("rain"):
            lvl[int(st(i) * SR):int(st(i + 1) * SR)] = .2
    lvl = np.convolve(lvl, np.ones(SR // 5) / (SR // 5), "same")
    for ch in (L, R):
        r = lp(rng.normal(0, 1, n), 5000, hp=400)
        ch += r / np.abs(r).max() * lvl
    drone = sum(np.sin(2 * np.pi * f * t + p) / (k + 1) for k, (f, p) in enumerate([(36.7, 0), (55, 1), (73.4, 2), (110, .5)]))
    dl = np.interp(t, [0, st(end_i)], [.07, .12])
    L += drone * dl
    R += np.roll(drone, 300) * dl
    # piano motif over the first act, then the ostinato takes over
    for k, (at, fr) in enumerate([(.6, 587.3), (1.4, 440.0), (2.2, 466.2), (3.4, 349.2), (4.6, 587.3), (5.4, 523.3)]):
        add(at, tone(fr, 2.0, .1, rel=1.8) + tone(fr / 2, 2.0, .05, rel=1.8), pan=.2 * (-1) ** k)
    bt, k = st(cards[0]), 0
    notes = [73.4, 73.4, 87.3, 73.4, 65.4, 73.4, 82.4, 73.4]
    while bt < st(end_i) - .5:
        prog = (bt - st(cards[0])) / (st(end_i) - st(cards[0]))
        m = int(.24 * SR)
        tt = np.arange(m) / SR
        saw = sum(np.sin(2 * np.pi * notes[k % 8] * h * tt) / h for h in range(1, 9))
        add(bt, (.07 + .1 * prog) * lp(saw, 1200) * env(m, .01, 10), pan=.15 * (-1) ** k)
        bt += .26 - .08 * prog
        k += 1
    beat = st(cards[1])
    while beat < st(end_i) - .5:
        taiko(beat, .4 + .3 * (beat - st(cards[1])) / (st(end_i) - st(cards[1])))
        beat += .4
    # hook and events
    braam(0.0, 1.0)
    thunder(.2, .8)
    thunder(st(0) + 1.75, .6)
    signal(1.0, .16)
    m = int(1.2 * SR)
    tt = np.arange(m) / SR
    add(st(1) + .3, .12 * np.sin(2 * np.pi * (300 * tt + 300 * tt ** 2)) * np.sin(np.pi * tt / 1.2) ** 2, pan=.5)
    for kk in np.cumsum(rng.uniform(.05, .12, 18)):
        if kk < 1.4:
            mm = int(.03 * SR)
            add(st(2) + .1 + kk, .22 * lp(rng.normal(0, 1, mm), 7000, hp=1500) * env(mm, .001, 120))
    for i in cards:
        braam(st(i), .85)
    signal(st(cards[1]) + .2, .14)
    thunder(st(5) + 1.3, .7)
    crackle(st(6), .3, .4)
    for i in range(3):
        m = int(.25 * SR)
        s = np.sin(2 * np.pi * 75 * np.arange(m) / SR) * env(m, .002, 30)
        add(st(8) + .3 + i * .6, .35 * s, echo=True)
    m = int(1.5 * SR)
    tt = np.arange(m) / SR
    fr = np.where((tt // .35) % 2 == 0, 660, 880)
    add(st(9), .06 * lp(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(fr) / SR)), 3000), pan=-.3, echo=True)
    buzz(st(10) + .3)
    buzz(st(10) + 1.0)
    crackle(st(10) + 1.5, .2, .5)
    m = int(2 * SR)
    tt = np.arange(m) / SR
    horn = lp(sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (277.2, 349.2, 415.3)), 900)
    add(st(11) + .2, .05 * horn * np.minimum(1, tt / .3) * np.minimum(1, (2 - tt)), pan=.6, echo=True)
    for i, s in enumerate(SHOTS):
        if s["kind"] == "plate" and s["d"] < .5:
            whoosh(st(i))
            taiko(st(i), .55)
            crackle(st(i), .1, .4)
    for b in range(2):
        for kk, g in ((0, 1), (.26, .7)):
            mm = int(.3 * SR)
            add(st(16) + b * .9 + kk, .55 * g * np.sin(2 * np.pi * 48 * np.arange(mm) / SR) * env(mm, .004, 14))
    # riser into silence, then the end frame
    a, b = int((st(end_i) - 1.4) * SR), int((st(end_i) - .4) * SR)
    tt = np.arange(b - a) / SR
    riser = lp(rng.normal(0, 1, b - a), 6000, hp=500) * (tt / tt[-1]) ** 2 * .22 + \
        np.sin(2 * np.pi * np.cumsum(200 + 1600 * (tt / tt[-1]) ** 2) / SR) * (tt / tt[-1]) ** 2 * .07
    L[a:b] += riser
    R[a:b] += riser
    a = int((st(end_i) - .4) * SR)
    b = int(st(end_i) * SR)
    L[a:b] *= .03
    R[a:b] *= .03
    braam(st(end_i), 1.2)
    taiko(st(end_i), .8)
    signal(st(end_i) + .5, .18)

    mix = np.stack([L, R], 1)
    mix *= np.clip(t / .02, 0, 1)[:, None] * np.clip((DUR - t) / .5, 0, 1)[:, None]
    mix = np.tanh(mix * 1.5)
    mix *= .89 / np.abs(mix).max()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/317-signal-s1-reel.mp4"
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "mix.wav")
    render_audio(wav)
    print("audio done", flush=True)
    parts = [os.path.join(tmp, f"s{i:02d}.mp4") for i in range(len(SHOTS))]
    order = sorted(range(len(SHOTS)), key=lambda i: -SHOTS[i]["d"])
    with Pool(os.cpu_count()) as p:
        for i in p.imap_unordered(reel.render_shot, [(i, parts[i]) for i in order]):
            print(f"shot {i + 1:02d} rendered", flush=True)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-vf", "hqdn3d=0:0:3:3", "-pix_fmt", "yuv420p",
                    "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", dst],
                   check=True)
    print(dst)


if __name__ == "__main__":
    main()

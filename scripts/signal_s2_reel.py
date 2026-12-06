#!/usr/bin/env python3
"""Render a 30s vertical (1080x1920, 9:16) Instagram Reel of the Season 2 trailer.

Same picture engine as signal_s2_trailer.py, reframed for a tall screen: each shot's
camera window is centred on its subject, and wide pictures (the poster, the holo text)
sit full-width over a blurred copy of themselves. Text stays clear of the Reels UI
(top 12% and bottom 22%). The sound opens on a hit in the first second.

    python3 scripts/signal_s2_reel.py output/317-signal-s2-reel.mp4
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
import signal_s2_final_trailer as fin  # noqa: E402

W, H, FPS, SR = 1080, 1920, 24, 44100
for m in (eng, fin):
    m.W, m.H = W, H

P = lambda img, d, a, b, **k: dict(kind="plate", img=img, d=d, a=a, b=b, **k)
C = lambda text, d, **k: dict(kind="card", text=text, d=d, **k)
FIT = lambda img, d, **k: dict(kind="fit", img=img, d=d, **k)
FL = lambda img, cx, cy=.45, z=1.0: P(img, .44, (cx, cy, z), (cx, cy, z * 1.1), shake=4, glitch_in=True, flicker=.2)

SHOTS = [
    P("ep1/title-tower-317am.jpg", 2.6, (.5, .5, 1.0), (.5, .45, 1.12), rain=1.0, lightning=[.15, 1.6], fog=.15, flicker=.15),
    P("s2/observation-counter-2of8.jpg", 2.8, (.53, .3, 1.0), (.53, .42, 1.1), shake=1.5, flicker=.3, fog=.2,
      before=("ep1/observation-counter-corridor.jpg", 1.2)),
    C("EIGHT SUBJECTS.", 1.2),
    P("s2/kai-closeup.jpg", 2.2, (.68, .45, 1.0), (.66, .4, 1.12), par=(1.06, 0, 0), dof=(.5, 3), rain=.6),
    FIT("s2/holo-truth-awakens.jpg", 2.0, flicker=.35, glitch_in=True),
    P("ep1/watcher-surveillance-room.jpg", 1.8, (.5, .5, 1.0), (.5, .45, 1.1), par=(1.08, 0, 0), dof=(1, 3), flicker=.25),
    P("s2/kai-globe-network.jpg", 1.8, (.45, .55, 1.0), (.47, .5, 1.1), pulse=.35, flicker=.2),
    P("s2/meera-rain.jpg", 1.8, (.58, .4, 1.0), (.58, .36, 1.12), par=(1.06, 0, 0), dof=(.5, 3), rain=.7),
    P("s2/hooded-red-clock.jpg", 1.7, (.52, .55, 1.0), (.55, .5, 1.1), rain=.8, pulse=.45, fog=.15),
    C("NO ONE IS\nUNOBSERVED.", 1.3),
    P("ep1/red-corridor-squad.jpg", 1.6, (.5, .6, 1.0), (.5, .64, 1.6), shake=3, pulse=.35, fog=.25, flicker=.2),
    FL("s2/triangle-mask.jpg", .42),
    FL("ep1/android-rooftop.jpg", .7, .42),
    FL("ep1/hacker-red-room.jpg", .5, .6),
    FL("kai.jpg", .47, .4),
    FL("ep1/woman-red-scarf.jpg", .5, .32, 1.35),
    P("s2/triangle-mask.jpg", 2.0, (.42, .5, 1.0), (.42, .45, 1.15), par=(1.08, 0, 0), dof=(0, 3), flicker=.45, fog=.1),
    dict(kind="final", d=1.8),
    FIT("s2/poster-season2.jpg", 3.2, flicker=.2, rain=.4, title=True),
]
STARTS = np.cumsum([0] + [s["d"] for s in SHOTS])
DUR = float(STARTS[-1])
eng.SHOTS, eng.STARTS, eng.DUR = SHOTS, STARTS, DUR


class Renderer(fin.Renderer):
    def __init__(self, idx):
        s = SHOTS[idx]
        if s["kind"] != "fit":
            super().__init__(idx)
            return
        # build the shared layers without a plate, then the fit layers
        s2 = dict(s, kind="black")
        SHOTS[idx] = s2
        try:
            super().__init__(idx)
        finally:
            SHOTS[idx] = s
        self.s = s
        img = cv2.imread(eng.REF(s["img"]))[..., ::-1].astype(np.float32)
        ih, iw = img.shape[:2]
        sc = W / iw
        self.fit = cv2.resize(img, (W, int(ih * sc)), interpolation=cv2.INTER_LANCZOS4)
        csc = max(W / iw, H / ih) * 1.1
        cover = cv2.resize(img, (int(iw * csc), int(ih * csc)), interpolation=cv2.INTER_CUBIC)
        y0, x0 = (cover.shape[0] - H) // 2, (cover.shape[1] - W) // 2
        self.cover = cv2.GaussianBlur(cover[y0:y0 + H, x0:x0 + W], (0, 0), 30) * .35

    def text_frame(self, t):
        s = self.s
        if s["kind"] not in ("card", "final"):
            return super().text_frame(t)
        img = Image.new("RGB", (W, H), 0)
        d = ImageDraw.Draw(img)
        out = max(0, min(1, (self.d - t) / .3))

        def put(text, size, y, col, a, bold=True):
            f = ImageFont.truetype(eng.FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)
            w = d.textlength(text, font=f)
            d.text(((W - w) / 2, y), text, font=f, fill=tuple(int(c * max(0, min(1, a))) for c in col))

        if s["kind"] == "card":
            lines = s["text"].split("\n")
            y0 = H * .45 - len(lines) * 55
            for k, ln in enumerate(lines):
                put(ln, 92, y0 + k * 112, (238, 240, 244), min(1, t / .2) * out)
            glitch = t < .08
        else:
            put("THE", 70, H * .4, (235, 235, 240), min(1, t / .25) * out)
            if t > .3:
                put("FINAL SIGNAL", 118, H * .4 + 95, (235, 35, 45), min(1, (t - .3) / .2) * out)
            if t > .7:
                put("IS COMING...", 70, H * .4 + 250, (235, 235, 240), min(1, (t - .7) / .3) * out)
            glitch = .3 < t < .4
        a = np.asarray(img).astype(np.float32)
        a = a + cv2.GaussianBlur(a, (0, 0), 14) * .8
        return a, glitch

    def fit_frame(self, t):
        s = self.s
        k = eng.ease(t / self.d)
        z0, z1 = s.get("zoom", (1.5, 1.3) if s.get("title") else (1.0, 1.07))
        z = z0 + (z1 - z0) * k
        fh, fw = self.fit.shape[:2]
        M = cv2.getRotationMatrix2D((fw / 2, fh / 2), 0, z)
        M[0, 2] += (W - fw) / 2
        M[1, 2] += (H - fh) / 2 - H * .03
        fg = cv2.warpAffine(self.fit, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        al = cv2.warpAffine(np.ones((fh, fw), np.float32), M, (W, H))
        al = cv2.GaussianBlur(al, (0, 0), 2)[..., None]
        a = self.cover * (1 - al) + fg * al
        lum = a.mean(2)
        if s.get("flicker"):
            m = cv2.GaussianBlur(np.clip((lum - 150) / 100, 0, 1), (0, 0), 5)[..., None]
            f = .6 * math.sin(t * 31) * math.sin(t * 2.3) + .4 * math.sin(t * 57 + 1)
            a = a * (1 + s["flicker"] * f * m)
        if s.get("rain"):
            m = self.rain_mask(t, (1, 2), s["rain"])
            a = a * (1 - m) + np.float32([205, 225, 255]) * m
        caps = s.get("captions", (("COMING SOON", 84, (240, 240, 245)), ("THE 3:17 SIGNAL  ·  SEASON 2", 38, (230, 45, 50)))
                    if s.get("title") else None)
        if caps and t > .6:
            img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(img)
            al_t = min(1, (t - .6) / .5)
            y = H * .69
            for txt, size, col in caps:
                f = ImageFont.truetype(eng.FD + "DejaVuSans-Bold.ttf", size)
                w = d.textlength(txt, font=f)
                d.text(((W - w) / 2, y), txt, font=f, fill=tuple(int(c * al_t) for c in col))
                y += size * 1.3
            a = np.asarray(img).astype(np.float32)
        a = a * max(0, min(1, t / .1, (self.d - t) / s.get("fade_out", .6 if s.get("title") else .1)))
        g = s.get("glitch_in") and t < .22
        return a, g

    def frame(self, t):
        if self.s["kind"] == "fit":
            a, g = self.fit_frame(t)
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


# ---------------- sound: hit early, drive hard, drop out, final hit ----------------
def render_audio(path):
    rng = np.random.default_rng(3174)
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
        body = np.sin(2 * np.pi * (95 * tt - 25 * tt ** 2)) * np.exp(-tt * 5)
        skin = lp(rng.normal(0, 1, m), 1500, hp=150) * np.exp(-tt * 30)
        add(at, vol * (body + .35 * skin), echo=True)

    def crackle(at, dur=.3, vol=.35):
        m = int(dur * SR)
        add(at, vol * lp(rng.normal(0, 1, m) * (rng.random(m) > .96), 6000, hp=800), pan=rng.uniform(-.5, .5))

    def whoosh(at, dur=.45, vol=.28):
        m = int(dur * SR)
        tt = np.arange(m) / SR
        add(at - dur * .7, vol * lp(rng.normal(0, 1, m), 3500, hp=300) * np.sin(np.pi * tt / dur) ** 3)

    def signal(at, vol=.2):
        k = 0.0
        for g in (3, 1, 7):
            for _ in range(g):
                add(at + k, tone(880, .15, vol) + tone(1320, .15, vol * .25))
                k += .15
            k += .25

    final_i = [i for i, s in enumerate(SHOTS) if s["kind"] == "final"][0]
    poster_i = final_i + 1

    # rain bed
    lvl = np.zeros(n)
    for i, s in enumerate(SHOTS):
        if s.get("rain"):
            lvl[int(st(i) * SR):int(st(i + 1) * SR)] = .2
    lvl = np.convolve(lvl, np.ones(SR // 5) / (SR // 5), "same")
    for ch in (L, R):
        r = lp(rng.normal(0, 1, n), 5000, hp=400)
        ch += r / np.abs(r).max() * lvl
    # drone
    drone = sum(np.sin(2 * np.pi * f * t + p) / (k + 1) for k, (f, p) in enumerate([(36.7, 0), (55, 1), (73.4, 2), (110, .5)]))
    dl = np.interp(t, [0, st(final_i)], [.07, .12])
    dl[int((st(poster_i) - .45) * SR):int(st(poster_i) * SR)] = 0
    L += drone * dl
    R += np.roll(drone, 300) * dl
    # ostinato from the first second, speeding up
    bt, k = .3, 0
    notes = [73.4, 73.4, 87.3, 73.4, 65.4, 73.4, 82.4, 73.4]
    while bt < st(final_i):
        prog = bt / st(final_i)
        m = int(.24 * SR)
        tt = np.arange(m) / SR
        saw = sum(np.sin(2 * np.pi * notes[k % 8] * h * tt) / h for h in range(1, 9))
        add(bt, (.07 + .1 * prog) * lp(saw, 1200) * env(m, .01, 10), pan=.15 * (-1) ** k)
        bt += .25 - .08 * prog
        k += 1
    # percussion on the beat from the second card on
    beat = st(9)
    while beat < st(final_i):
        taiko(beat, .4 + .3 * (beat - st(9)) / (st(final_i) - st(9)))
        beat += .4
    # hook: hit + lightning in the first frames
    braam(0.0, 1.0)
    add(.15, lp(rng.normal(0, 1, int(3 * SR)), 140) * np.exp(-np.arange(int(3 * SR)) / SR) * 6)
    signal(1.0, .16)
    crackle(st(1) + 1.2, .3, .6)
    braam(st(1) + 1.2, .6, 41.2)
    braam(st(2), .85)
    crackle(st(4), .25, .5)
    for i in range(10):
        add(st(4) + .2 + i * .1, tone(1800 + 200 * (i % 3), .03, .05, rel=80))
    braam(st(5), .6, 32.7)
    braam(st(9), .9)
    for i, s in enumerate(SHOTS):
        if s["kind"] == "plate" and s["d"] < .5:
            whoosh(st(i))
            taiko(st(i), .55)
            crackle(st(i), .1, .4)
    braam(st(final_i - 1), .9, 29.1)
    # riser, silence, poster hit
    a, b = int((st(final_i) - 1.6) * SR), int((st(poster_i) - .45) * SR)
    tt = np.arange(b - a) / SR
    riser = lp(rng.normal(0, 1, b - a), 6000, hp=500) * (tt / tt[-1]) ** 2 * .22 + \
        np.sin(2 * np.pi * np.cumsum(200 + 1600 * (tt / tt[-1]) ** 2) / SR) * (tt / tt[-1]) ** 2 * .07
    L[a:b] += riser
    R[a:b] += riser
    braam(st(final_i) + .2, .9)
    a = int((st(poster_i) - .45) * SR)
    b = int(st(poster_i) * SR)
    L[a:b] *= .03
    R[a:b] *= .03
    braam(st(poster_i), 1.2)
    taiko(st(poster_i), .8)
    signal(st(poster_i) + .6, .18)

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
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/317-signal-s2-reel.mp4"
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
                    "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-vf", "hqdn3d=0:0:3:3", "-pix_fmt", "yuv420p",
                    "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", dst],
                   check=True)
    print(dst)


if __name__ == "__main__":
    main()

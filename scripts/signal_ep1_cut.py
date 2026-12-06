#!/usr/bin/env python3
"""Render the ~90s cinematic preview cut of THE 3:17 SIGNAL, Episode 1, from the
reference images in refs/ (refs/kai.jpg and refs/ep1/*.jpg).

Each shot is a reference image brought to life: camera moves (push-in, pan, tilt,
handheld), animated rain, drifting fog, flickering screens and lamps, pulsing red
light, lightning, bloom, film grain and glitch cuts, over a synthesised score and
sound design (rain, thunder, rotor, footsteps, alarm, heartbeat, signal tone).
It is a moving storyboard, not generated footage: the characters don't move or speak.

    python3 scripts/signal_ep1_cut.py output/317-signal-ep1-cut.mp4
"""
import math
import os
import subprocess
import sys
import tempfile
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1280, 720, 24, 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = lambda n: os.path.join(ROOT, "refs", n)
FD = "/usr/share/fonts/truetype/dejavu/"

# (image, seconds, start (cx, cy, zoom), end (cx, cy, zoom), effects, caption)
SHOTS = [
    ("ep1/title-tower-317am.jpg", 9, (.5, .55, 1.0), (.5, .42, 1.22),
     dict(rain=1.0, lightning=[2.2, 6.6], fog=.14, flicker=.18, fade_in=1.4), None),
    ("ep1/android-rooftop.jpg", 7, (.42, .5, 1.08), (.62, .45, 1.22),
     dict(rain=.8, fog=.22, pulse=.35, flicker=.1), None),
    ("ep1/hacker-red-room.jpg", 7, (.5, .3, 1.0), (.5, .62, 1.28),
     dict(flicker=.28, pulse=.18, glitch_in=True), None),
    ("ep1/investigator-monitors.jpg", 7, (.5, .5, 1.0), (.58, .38, 1.45),
     dict(flicker=.22, shake=1.4), "03:17 AM"),
    ("kai.jpg", 6, (.5, .45, 1.0), (.47, .33, 1.32),
     dict(rain=.8, lightning=[3.6], fog=.1), None),
    ("ep1/watcher-surveillance-room.jpg", 8, (.5, .55, 1.0), (.5, .5, 1.32),
     dict(flicker=.26, fog=.08, glitch_in=True), None),
    ("ep1/observation-counter-corridor.jpg", 7, (.5, .3, 1.0), (.5, .62, 1.22),
     dict(flicker=.3, fog=.2, shake=2.2), None),
    ("ep1/red-corridor-squad.jpg", 7, (.5, .55, 1.0), (.5, .62, 1.5),
     dict(pulse=.32, flicker=.22, fog=.25, shake=1.2), None),
    ("ep1/phone-640pm-message.jpg", 6, (.5, .45, 1.0), (.5, .42, 1.22),
     dict(buzz=.6, glitch_at=2.6, glitch_in=True), None),
    ("ep1/old-station-woman.jpg", 8, (.3, .42, 1.08), (.37, .4, 1.2),
     dict(rain=.9, flicker=.2, fog=.15), "18:40  ·  THE OLD STATION"),
    ("kai.jpg", 5, (.468, .22, 2.5), (.468, .2, 3.1),
     dict(rain=.5, lightning=[2.0]), None),
    ("ep1/woman-red-scarf.jpg", 6, (.45, .42, 1.22), (.47, .38, 1.48),
     dict(pulse=.28, shake=1.2, fade_out=0.05), None),
    (None, 7, None, None, dict(endcard=True), None),
]
STARTS = np.cumsum([0] + [s[1] for s in SHOTS])
DUR = float(STARTS[-1])


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------- picture ----------------
def load(name):
    img = Image.open(REF(name)).convert("RGB")
    k = max(1, math.ceil(2600 / img.width))
    img = img.resize((img.width * k, img.height * k), Image.LANCZOS)
    return img.filter(ImageFilter.UnsharpMask(2, 70, 2))


def window(img, cx, cy, zoom):
    iw, ih = img.size
    if iw / ih > W / H:
        bw, bh = ih * W / H, ih
    else:
        bw, bh = iw, iw * H / W
    w, h = bw / zoom, bh / zoom
    x0 = min(max(cx * iw - w / 2, 0), iw - w)
    y0 = min(max(cy * ih - h / 2, 0), ih - h)
    return x0, y0, w, h


class Shot:
    def __init__(self, idx):
        self.idx = idx
        name, self.d, self.a, self.b, self.fx, self.cap = SHOTS[idx]
        self.rng = np.random.default_rng(317 + idx)
        self.img = load(name) if name else None
        yy, xx = np.mgrid[0:H, 0:W]
        r = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        self.vig = np.clip(1 - 0.42 * r ** 1.3, 0.3, 1)[..., None].astype(np.float32)
        small = self.rng.random((14, 60)).astype(np.float32)
        fog = Image.fromarray((small * 255).astype(np.uint8)).resize((W * 2, H), Image.BICUBIC)
        self.fog = np.asarray(fog.filter(ImageFilter.GaussianBlur(40))).astype(np.float32) / 255
        self.drops = [self.rng.random((240, 4)) for _ in range(3)]

    # -- layers --
    def base(self, t):
        k = ease(t / self.d)
        cx, cy, z = [self.a[i] + (self.b[i] - self.a[i]) * k for i in range(3)]
        x0, y0, w, h = window(self.img, cx, cy, z)
        s = self.fx.get("shake", 0) * (w / W)
        if s:
            x0 += s * (math.sin(t * 1.7) + 0.6 * math.sin(t * 4.3 + 1) + 0.3 * math.sin(t * 9.1))
            y0 += s * (math.sin(t * 1.3 + 2) + 0.5 * math.sin(t * 5.1))
        bz = self.fx.get("buzz")
        if bz is not None and bz < t < bz + 0.5:
            x0 += (w / W) * 6 * math.sin(t * 110)
        x0 = min(max(x0, 0), self.img.width - w)
        y0 = min(max(y0, 0), self.img.height - h)
        fr = self.img.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
        return np.asarray(fr).astype(np.float32)

    def rain(self, a, t, amount):
        over = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(over)
        for i, drops in enumerate(self.drops):
            speed = 1000 + i * 550
            for x, y, ln, s in drops[: int(len(drops) * amount)]:
                ln = 16 + ln * 34
                yy = (y * (H + 80) + t * speed * (0.7 + s * 0.6)) % (H + 80) - 80
                xx = (x * W + yy * 0.1) % W
                d.line([(xx, yy), (xx + ln * 0.1, yy + ln * (0.6 + 0.3 * i))], fill=55 + 50 * i, width=1 + (i == 2))
        m = np.asarray(over.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)[..., None] / 255 * 0.5
        return a * (1 - m) + np.array([205, 225, 255], np.float32) * m

    def frame(self, t):
        fx = self.fx
        if fx.get("endcard"):
            return endcard(t, self.d, self.rng)
        a = self.base(t)
        lum = a.mean(2)
        if fx.get("flicker"):
            m = Image.fromarray(np.clip((lum - 150) * 2.5, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
            m = np.asarray(m).astype(np.float32)[..., None] / 255
            f = 0.6 * math.sin(t * 31) * math.sin(t * 2.3) + 0.4 * math.sin(t * 57 + 1)
            if int(t * 7 + self.idx) % 17 == 0:
                f = -1.5
            a = a * (1 + fx["flicker"] * f * m)
        if fx.get("pulse"):
            red = np.clip(a[..., 0] - np.maximum(a[..., 1], a[..., 2]) - 30, 0, 255)
            m = Image.fromarray(red.astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
            m = np.asarray(m).astype(np.float32)[..., None] / 255
            a = a * (1 + fx["pulse"] * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.9)) * m * 1.6)
        if fx.get("fog"):
            off = int(t * 40) % W
            fog = self.fog[:, off:off + W][..., None]
            tint = a.reshape(-1, 3).mean(0) * 1.4 + 20
            a = a + fx["fog"] * fog * (tint - a * 0.5)
        if fx.get("rain"):
            a = self.rain(a, t, fx["rain"])
        # bloom
        bright = np.clip(a - 175, 0, 255).astype(np.uint8)
        bl = np.asarray(Image.fromarray(bright).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)).astype(np.float32)
        a = a + bl * 0.9
        # lightning
        fl = 0.0
        for lt in fx.get("lightning", []):
            dt = t - lt
            if 0 <= dt < 0.6:
                fl = max(fl, math.exp(-dt * 12) + 0.6 * math.exp(-abs(dt - 0.18) * 30))
        if fl:
            a = a * (1 + 1.6 * fl) + np.array([60, 70, 95], np.float32) * fl
        a = a * self.vig + self.rng.normal(0, 5.5, (H, W, 1)).astype(np.float32)
        # glitch
        g = (fx.get("glitch_in") and t < 0.22) or (fx.get("glitch_at") and abs(t - fx["glitch_at"]) < 0.12)
        if g:
            a = np.stack([np.roll(a[..., 0], 14, 1), a[..., 1], np.roll(a[..., 2], -14, 1)], 2)
            for r0 in self.rng.integers(0, H - 30, 9):
                a[r0:r0 + 22] = np.roll(a[r0:r0 + 22], int(self.rng.normal(0, 60)), 1)
        # fades
        fi, fo = fx.get("fade_in", 0.2), fx.get("fade_out", 0.2)
        k = min(1.0, t / fi if fi else 1, (self.d - t) / fo if fo else 1)
        a = a * max(k, 0)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        if self.cap and t > 0.8:
            caption(img, self.cap, t - 0.8)
        return img


def caption(img, text, t):
    n = min(len(text), int(t * 18))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FD + "DejaVuSansMono.ttf", 22)
    d.text((62, H - 70), text[:n] + ("_" if int(t * 3) % 2 else " "), font=f, fill=(190, 220, 235))


def endcard(t, d, rng):
    img = Image.new("RGB", (W, H), 0)
    dr = ImageDraw.Draw(img)
    fb = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 92)
    fr = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 40)
    fs = ImageFont.truetype(FD + "DejaVuSans.ttf", 22)

    def put(s, f, y, col, a):
        w = dr.textlength(s, font=f)
        dr.text(((W - w) / 2, y), s, font=f, fill=tuple(int(c * a) for c in col))

    if t > 1.0:
        put("THE 3:17 SIGNAL", fb, H / 2 - 110, (245, 245, 250), ease((t - 1.0) / 1.2))
    if t > 2.4:
        put("EPISODE 1", fr, H / 2 + 10, (230, 30, 40), ease((t - 2.4) / 0.8))
    if t > 3.8:
        put("TO BE CONTINUED...", fs, H / 2 + 90, (200, 200, 205), ease((t - 3.8) / 1.0))
    a = np.asarray(img).astype(np.float32)
    glow = np.asarray(img.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)
    a = a + glow * 0.8 + rng.normal(0, 4, (H, W, 1))
    if 1.0 < t < 1.15:
        a = np.stack([np.roll(a[..., 0], 10, 1), a[..., 1], np.roll(a[..., 2], -10, 1)], 2)
    a *= min(1.0, (d - t) / 0.8)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def render_shot(args):
    idx, path = args
    s = Shot(idx)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", path],
        stdin=subprocess.PIPE)
    for k in range(int(round(s.d * FPS))):
        ff.stdin.write(s.frame(k / FPS).tobytes())
    ff.stdin.close()
    ff.wait()
    return idx


# ---------------- sound ----------------
def render_audio(path):
    rng = np.random.default_rng(3170)
    n = int(DUR * SR)
    t = np.arange(n) / SR
    L, R = np.zeros(n), np.zeros(n)

    def lp(x, fc, hp=0):
        f = np.fft.rfftfreq(len(x), 1 / SR)
        g = 1 / (1 + (f / fc) ** 4)
        if hp:
            g *= 1 / (1 + (hp / np.maximum(f, 1)) ** 4)
        return np.fft.irfft(np.fft.rfft(x) * g, len(x))

    def add(at, sig, vol=1.0, pan=0.0, echo=False):
        i = int(at * SR)
        if i >= n:
            return
        if sig.ndim == 1:
            sig = np.stack([sig * (1 - pan) ** .5, sig * (1 + pan) ** .5 * 0.999], 1) / 1.2
        if echo:
            out = sig.copy()
            for dl, g in ((0.11, .45), (0.23, .3), (0.41, .18)):
                k = int(dl * SR)
                pad = np.zeros_like(out)
                pad[k:] = out[:-k] * g
                out = out + pad
            sig = np.concatenate([out, np.zeros((int(0.5 * SR), 2))])
        j = min(n, i + len(sig))
        L[i:j] += vol * sig[: j - i, 0]
        R[i:j] += vol * sig[: j - i, 1]

    def env_ad(m, a=0.005, rel=6.0):
        tt = np.arange(m) / SR
        return np.minimum(1, tt / a) * np.exp(-tt * rel)

    def shot_t(i):
        return float(STARTS[i])

    def span(i):
        return int(STARTS[i] * SR), int(STARTS[i + 1] * SR)

    # rain bed (decorrelated L/R), level automated per shot
    rain_lvl = [0.30, 0.22, 0.03, 0.06, 0.30, 0.05, 0.04, 0.03, 0.02, 0.30, 0.22, 0.10, 0.0]
    lvl = np.zeros(n)
    for i, v in enumerate(rain_lvl):
        a, b = span(i)
        lvl[a:b] = v
    lvl = np.convolve(lvl, np.ones(SR // 3) / (SR // 3), "same")
    for ch in (L, R):
        r = lp(rng.normal(0, 1, n), 5000, hp=400)
        ch += r / np.abs(r).max() * lvl * 0.9

    # computer hum indoors
    hum_lvl = np.zeros(n)
    for i in (2, 3, 5, 6):
        a, b = span(i)
        hum_lvl[a:b] = 0.03
    hum_lvl = np.convolve(hum_lvl, np.ones(SR // 4) / (SR // 4), "same")
    hum = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t) + 0.2 * np.sin(2 * np.pi * 180 * t)) * hum_lvl
    L += hum
    R += hum

    # score: string pads, D minor
    chords = [(146.8, 174.6, 220.0), (116.5, 146.8, 174.6), (130.8, 164.8, 196.0), (110.0, 138.6, 164.8)]
    music = np.zeros(n)
    seg = 8.0
    for c in range(int(DUR / seg) + 1):
        notes = chords[c % 4]
        i0, i1 = int(c * seg * SR), min(n, int((c + 1) * seg * SR + 2 * SR))
        if i0 >= n:
            break
        tt = np.arange(i1 - i0) / SR
        e = np.minimum(1, tt / 2.5) * np.minimum(1, np.maximum(0, (i1 - i0) / SR - tt) / 2.0)
        s = np.zeros(i1 - i0)
        for fr in notes:
            for det in (-0.6, 0, 0.7):
                s += np.sin(2 * np.pi * (fr + det) * tt + rng.random() * 6) + 0.3 * np.sin(2 * np.pi * 2 * (fr + det) * tt)
            s += 0.6 * np.sin(2 * np.pi * fr / 2 * tt)
        music[i0:i1] += s * e
    music = lp(music, 1800) / 40
    mlvl = np.ones(n) * 0.55
    for i, v in {0: .45, 7: 1.0, 8: 0.2, 10: .8, 11: 1.15, 12: 0.0}.items():
        a, b = span(i)
        mlvl[a:b] = v
    mlvl = np.convolve(mlvl, np.ones(SR) / SR, "same")
    music *= mlvl * np.clip(t / 3, 0, 1)
    L += music
    R += np.roll(music, 220)

    # one-shots
    def thunder(at, vol=0.7):
        m = int(5 * SR)
        th = lp(rng.normal(0, 1, m), 140) * np.exp(-np.arange(m) / SR * 0.9) * np.minimum(1, np.arange(m) / (0.08 * SR))
        add(at, th / np.abs(th).max(), vol)

    def tone(fr, dur, vol, rel=6):
        m = int(dur * SR)
        tt = np.arange(m) / SR
        return vol * (np.sin(2 * np.pi * fr * tt) + 0.25 * np.sin(4 * np.pi * fr * tt)) * env_ad(m, 0.003, rel)

    def signal(at, vol=0.22):
        k = 0.0
        for g in (3, 1, 7):
            for _ in range(g):
                add(at + k, tone(880, 0.17, vol) + tone(1320, 0.17, vol * .25))
                k += 0.19
            k += 0.33

    def sub_hit(at, vol=0.6):
        m = int(3 * SR)
        tt = np.arange(m) / SR
        add(at, vol * np.sin(2 * np.pi * (52 - 14 * tt) * tt) * np.exp(-tt * 1.4) * np.minimum(1, tt * 200))

    def crackle(at, dur=0.35, vol=0.35):
        m = int(dur * SR)
        c = rng.normal(0, 1, m) * (rng.random(m) > 0.96)
        add(at, vol * lp(c, 6000, hp=800), 1, pan=rng.uniform(-.5, .5))

    def buzz(at):
        m = int(0.5 * SR)
        tt = np.arange(m) / SR
        s = np.tanh(4 * np.sin(2 * np.pi * 165 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * tt))
        add(at, 0.22 * lp(s, 2500) * np.minimum(1, (0.5 - tt) * 30))

    def step(at, vol=0.35, pan=0.0, echo=False, wet=True):
        m = int(0.25 * SR)
        thud = np.sin(2 * np.pi * 75 * np.arange(m) / SR) * env_ad(m, 0.002, 30)
        click = lp(rng.normal(0, 1, m), 4000 if wet else 2500, hp=600) * env_ad(m, 0.001, 45 if not wet else 25)
        add(at, vol * (thud * 0.8 + click * (0.7 if wet else 0.5)), pan=pan, echo=echo)

    def heartbeat(at, beats, vol=0.6):
        for b in range(beats):
            for k, g in ((0, 1.0), (0.26, 0.7)):
                m = int(0.3 * SR)
                tt = np.arange(m) / SR
                add(at + b * 0.95 + k, vol * g * np.sin(2 * np.pi * 48 * tt) * env_ad(m, 0.004, 14))

    # 1 — tower, helicopter, title
    s0 = shot_t(0)
    m = int(9 * SR)
    tt = np.arange(m) / SR
    rotor = lp(rng.normal(0, 1, m), 300) * (0.5 + 0.5 * np.sin(2 * np.pi * 12.5 * tt)) ** 4
    rotor *= np.minimum(1, tt / 2) * np.minimum(1, (9 - tt) / 2)
    add(s0, 0.6 * rotor / np.abs(rotor).max(), pan=0.4)
    for lt in SHOTS[0][4]["lightning"]:
        thunder(s0 + lt + 0.4, 0.75)
    sub_hit(s0 + 3.0, 0.55)
    signal(s0 + 4.2)
    # 2 — android: servo whir, red eye pulse
    s1 = shot_t(1)
    m = int(1.4 * SR)
    tt = np.arange(m) / SR
    whir = np.sin(2 * np.pi * (300 * tt + 260 * tt ** 2)) * np.sin(np.pi * tt / 1.4) ** 2
    add(s1 + 2.0, 0.12 * whir, pan=0.5)
    for k in range(5):
        add(s1 + 1 + k * 1.1, tone(220, 0.6, 0.12, rel=3))
    crackle(s1 + 4.5)
    # 3 — hacker: keys and data chirps
    s2 = shot_t(2)
    crackle(s2, 0.25, 0.5)
    for k in np.cumsum(rng.uniform(0.06, 0.18, 50)):
        if k < 6.6:
            m = int(0.03 * SR)
            add(s2 + 0.3 + k, 0.25 * lp(rng.normal(0, 1, m), 7000, hp=1500) * env_ad(m, 0.001, 120), pan=rng.uniform(-.2, .2))
    for k in range(8):
        add(s2 + 1 + k * 0.7, tone(rng.choice([1760, 2093, 2637]), 0.06, 0.05, rel=40))
    # 4 — investigator: clock tick, signal again
    s3 = shot_t(3)
    for k in range(7):
        add(s3 + k, tone(3000, 0.02, 0.05, rel=200))
    signal(s3 + 2.5, 0.12)
    sub_hit(s3 + 5.5, 0.4)
    # 5 — street
    s4 = shot_t(4)
    for k in range(9):
        step(s4 + 0.4 + k * 0.58, 0.25, pan=-0.1)
    thunder(s4 + SHOTS[4][4]["lightning"][0] + 0.5, 0.8)
    # 6 — watcher: interference and a deep hit
    s5 = shot_t(5)
    crackle(s5, 0.3, 0.5)
    for k in (1.5, 3.8, 6.0):
        crackle(s5 + k, 0.4, 0.2)
    sub_hit(s5 + 0.3, 0.5)
    # 7 — corridor footsteps with echo
    s6 = shot_t(6)
    for k in range(11):
        step(s6 + 0.3 + k * 0.62, 0.32, pan=0.1 * (-1) ** k, echo=True, wet=False)
    # 8 — red corridor: alarm, boots
    s7 = shot_t(7)
    m = int(6.8 * SR)
    tt = np.arange(m) / SR
    fr = np.where((tt // 0.45) % 2 == 0, 660, 880)
    alarm = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * 0.5
    add(s7 + 0.1, 0.07 * lp(alarm, 3000) * np.minimum(1, tt * 3), pan=-0.3, echo=True)
    for k in range(10):
        step(s7 + 0.5 + k * 0.5, 0.4, pan=0.2, echo=True, wet=False)
    sub_hit(s7 + 3.5, 0.6)
    # 9 — phone
    s8 = shot_t(8)
    crackle(s8, 0.2, 0.5)
    buzz(s8 + 0.6)
    buzz(s8 + 1.5)
    crackle(s8 + 2.6, 0.3, 0.45)
    sub_hit(s8 + 3.2, 0.5)
    # 10 — old station: heels, distant train horn
    s9 = shot_t(9)
    for k in range(12):
        step(s9 + 0.3 + k * 0.6, 0.18, pan=-0.3)
    m = int(3.5 * SR)
    tt = np.arange(m) / SR
    horn = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (277.2, 349.2, 415.3))
    horn = lp(horn, 900) * np.minimum(1, tt / 0.4) * np.minimum(1, (3.5 - tt) / 1.0)
    add(s9 + 2.0, 0.05 * horn, pan=0.6, echo=True)
    # 11 — Kai close: thunder, heartbeat begins
    s10 = shot_t(10)
    thunder(s10 + SHOTS[10][4]["lightning"][0] + 0.3, 0.9)
    heartbeat(s10 + 0.5, 5, 0.45)
    # 12 — woman in the red scarf: heartbeat, crowd, tremolo
    s11 = shot_t(11)
    heartbeat(s11, 6, 0.6)
    m = int(6 * SR)
    crowd = lp(rng.normal(0, 1, m), 700, hp=200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * np.arange(m) / SR))
    add(s11, 0.06 * crowd)
    tt = np.arange(m) / SR
    trem = (np.sin(2 * np.pi * 587.3 * tt) + np.sin(2 * np.pi * 880 * tt)) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * tt)) * (tt / 6) ** 2
    add(s11, 0.05 * trem)
    # 13 — end card: silence, hit, pulse, last buzz
    s12 = shot_t(12)
    a, b = span(12)
    L[a:a + SR] *= 0.05
    R[a:a + SR] *= 0.05
    sub_hit(s12 + 1.0, 0.8)
    add(s12 + 1.0, tone(880, 0.6, 0.2, rel=3))
    thunder(s12 + 2.4, 0.5)
    buzz(s12 + 5.6)

    mix = np.stack([L, R], 1)
    mix *= np.clip(t / 1.0, 0, 1)[:, None] * np.clip((DUR - t) / 0.6, 0, 1)[:, None]
    mix = np.tanh(mix * 1.3)
    mix *= 0.89 / np.abs(mix).max()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/317-signal-ep1-cut.mp4"
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    tmp = tempfile.mkdtemp()
    parts = [os.path.join(tmp, f"s{i:02d}.mp4") for i in range(len(SHOTS))]
    with Pool(os.cpu_count()) as p:
        for i in p.imap_unordered(render_shot, list(enumerate(parts))):
            print(f"shot {i + 1:02d} rendered", flush=True)
    wav = os.path.join(tmp, "mix.wav")
    render_audio(wav)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-vf", "hqdn3d=0:0:3:3", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "224k", "-shortest", "-movflags", "+faststart", dst], check=True)
    print(dst)


if __name__ == "__main__":
    main()

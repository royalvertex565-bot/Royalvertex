#!/usr/bin/env python3
"""Render the ~74s Season 2 trailer of THE 3:17 SIGNAL from the reference images in refs/.

Builds on the Episode 1 cut with a more photographic treatment:
- 2.5D parallax: each character is cut out of the background (GrabCut) and moved
  separately from an inpainted background plate, so the camera seems to move through space.
- Depth of field: the background drifts out of focus while the subject stays sharp.
- Depth-layered weather: haze and far rain sit behind the subject, near rain in front.
- Lens character: bloom, anamorphic streaks, chromatic fringing, soft film grain,
  vignette and breathing handheld motion.
Needs numpy, Pillow, opencv-python-headless and ffmpeg. Still a moving storyboard,
not generated footage: the characters don't move or speak.

    python3 scripts/signal_s2_trailer.py output/317-signal-s2-trailer.mp4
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

W, H, FPS, SR = 1280, 720, 24, 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = lambda n: os.path.join(ROOT, "refs", n)
FD = "/usr/share/fonts/truetype/dejavu/"

# subject boxes for GrabCut (source pixels); shots without one stay a single layer
BOXES = {
    "ep1/watcher-surveillance-room.jpg": (350, 95, 720, 648),
    "ep1/android-rooftop.jpg": (660, 150, 870, 597),
    "s2/observation-counter-2of8.jpg": (170, 160, 285, 381),
    "ep1/observation-counter-corridor.jpg": (170, 160, 285, 381),
    "kai.jpg": (260, 30, 615, 470),
    "ep1/old-station-woman.jpg": (170, 45, 520, 804),
    "ep1/investigator-monitors.jpg": (220, 0, 680, 383),
    "ep1/title-tower-317am.jpg": (115, 205, 235, 383),
}

C = lambda text, d, **k: dict(kind="card", text=text, d=d, **k)
P = lambda img, d, a, b, **k: dict(kind="plate", img=img, d=d, a=a, b=b, **k)
SHOTS = [
    dict(kind="log", d=5.0),
    P("ep1/title-tower-317am.jpg", 7.0, (.5, .55, 1.0), (.5, .45, 1.2), par=(1.12, -30, 0), dof=(0, 2.5),
      rain=1.0, lightning=[2.5], fog=.15, flicker=.15),
    P("s2/observation-counter-2of8.jpg", 7.0, (.5, .22, 1.0), (.5, .6, 1.2), par=(1.15, 0, 0), dof=(0, 2),
      shake=1.5, flicker=.3, fog=.2, before=("ep1/observation-counter-corridor.jpg", 2.2)),
    C("EIGHT SUBJECTS.", 2.2),
    P("ep1/watcher-surveillance-room.jpg", 6.0, (.5, .5, 1.0), (.5, .45, 1.12), par=(1.1, 0, 8), dof=(1, 3),
      flicker=.25, fog=.06),
    P("ep1/android-rooftop.jpg", 6.0, (.45, .5, 1.1), (.6, .45, 1.2), par=(1.05, -60, 0), dof=(0, 2.5),
      rain=.8, fog=.25, pulse=.35),
    C("ONE SIGNAL.", 2.2),
    P("ep1/hacker-red-room.jpg", 5.0, (.5, .35, 1.0), (.5, .62, 1.35), flicker=.3, pulse=.2, glitch_in=True),
    P("kai.jpg", 3.0, (.47, .3, 1.25), (.47, .28, 1.45), par=(1.08, 0, 0), dof=(2, 3), rain=.8, lightning=[1.2]),
    P("ep1/woman-red-scarf.jpg", 3.0, (.45, .42, 1.25), (.47, .38, 1.5), pulse=.3, shake=1.5),
    P("ep1/old-station-woman.jpg", 3.5, (.3, .42, 1.08), (.36, .4, 1.2), par=(1.1, 20, 0), dof=(1, 3), rain=.9),
    C("NO ONE IS UNOBSERVED.", 2.4),
    P("ep1/red-corridor-squad.jpg", 4.0, (.5, .6, 1.0), (.5, .64, 1.9), shake=3, pulse=.35, fog=.25, flicker=.2),
    P("s2/phone-observation-2of8.jpg", 5.0, (.5, .48, 1.0), (.5, .52, 1.15), buzz=.5, glitch_at=2.4, glitch_in=True),
    P("ep1/investigator-monitors.jpg", 3.0, (.5, .5, 1.0), (.56, .4, 1.3), par=(1.1, 0, 0), dof=(1, 4), flicker=.2),
    dict(kind="black", d=1.5),
    dict(kind="title", d=8.0),
]
STARTS = np.cumsum([0] + [s["d"] for s in SHOTS])
DUR = float(STARTS[-1])


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------- plates ----------------
def build_plate(name):
    src = cv2.imread(REF(name))
    h, w = src.shape[:2]
    k = max(1, math.ceil(2600 / w))
    up = cv2.resize(src, (w * k, h * k), interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(up, (0, 0), 1.5)
    up = cv2.addWeighted(up, 1.6, blur, -0.6, 0)
    plate = dict(img=up.astype(np.float32), mask=None, bg=None, cen=None)
    box = BOXES.get(name)
    if box:
        x0, y0, x1, y1 = box
        x1, y1 = min(x1, w - 1), min(y1, h - 1)
        m = np.zeros((h, w), np.uint8)
        cv2.grabCut(src, m, (x0, y0, x1 - x0, y1 - y0), np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
        mm = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(mm)
        if n > 1:
            mm = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
        mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        bgp = cv2.inpaint(src, cv2.dilate(mm, np.ones((15, 15), np.uint8)), 9, cv2.INPAINT_TELEA)
        bgp = cv2.resize(bgp, (w * k, h * k), interpolation=cv2.INTER_CUBIC)
        mup = cv2.resize(mm, (w * k, h * k), interpolation=cv2.INTER_LINEAR)
        mup = cv2.GaussianBlur(mup, (0, 0), 1.2 * k).astype(np.float32) / 255
        ys, xs = np.nonzero(mm)
        plate.update(mask=mup, bg=bgp.astype(np.float32), cen=(xs.mean() * k, ys.mean() * k))
    return plate


def window(iw, ih, cx, cy, zoom):
    if iw / ih > W / H:
        bw, bh = ih * W / H, ih
    else:
        bw, bh = iw, iw * H / W
    w, h = bw / zoom, bh / zoom
    x0 = min(max(cx * iw - w / 2, 0), iw - w)
    y0 = min(max(cy * ih - h / 2, 0), ih - h)
    return x0, y0, w, h


class Renderer:
    def __init__(self, idx):
        self.idx = idx
        self.s = SHOTS[idx]
        self.d = self.s["d"]
        self.rng = np.random.default_rng(3172 + idx)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        self.vig = np.clip(1 - 0.45 * r ** 1.25, 0.28, 1)[..., None]
        self.r2 = r
        fog = cv2.resize(self.rng.random((12, 52)).astype(np.float32), (W * 2, H), interpolation=cv2.INTER_CUBIC)
        self.fog = cv2.GaussianBlur(fog, (0, 0), 35)[..., None]
        self.drops = [self.rng.random((260, 4)) for _ in range(3)]
        if self.s["kind"] == "plate":
            self.plate = build_plate(self.s["img"])
            self.before = None
            if "before" in self.s:
                self.before = (build_plate(self.s["before"][0]), self.s["before"][1])

    # ---- layers ----
    def rain_mask(self, t, layers, amount):
        over = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(over)
        for i in layers:
            for x, y, ln, s in self.drops[i][: int(260 * amount)]:
                ln = 14 + ln * 30 + i * 14
                speed = 900 + i * 650
                yy = (y * (H + 90) + t * speed * (0.7 + 0.6 * s)) % (H + 90) - 90
                xx = (x * W + yy * 0.1) % W
                d.line([(xx, yy), (xx + ln * 0.1, yy + ln)], fill=50 + 55 * i, width=1 + (i == 2))
        m = np.asarray(over).astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), 0.8 + 0.6 * (2 in layers))[..., None] * 0.5

    def plate_frame(self, t):
        s = self.s
        k = ease(t / self.d)
        cx, cy, z = [s["a"][i] + (s["b"][i] - s["a"][i]) * k for i in range(3)]
        plate = self.plate
        if self.before and t < self.before[1]:
            plate = self.before[0]
        img = plate["img"]
        ih, iw = img.shape[:2]
        x0, y0, w, h = window(iw, ih, cx, cy, z)
        amp = s.get("shake", 0.6) * w / W
        x0 += amp * (math.sin(t * 1.7 + self.idx) + .6 * math.sin(t * 4.3 + 1) + .3 * math.sin(t * 9.1))
        y0 += amp * (math.sin(t * 1.3 + 2) + .5 * math.sin(t * 5.1))
        if "buzz" in s and s["buzz"] < t < s["buzz"] + .5:
            x0 += 6 * w / W * math.sin(t * 110)
        x0, y0 = min(max(x0, 0), iw - w), min(max(y0, 0), ih - h)
        sc = W / w
        M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
        warp = lambda a: cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if plate["mask"] is not None and "par" in s:
            ps, tx, ty = s["par"]
            f = 1 + (ps - 1) * k
            ax = plate["cen"][0] * sc - x0 * sc
            ay = plate["cen"][1] * sc - y0 * sc
            Mf = M * f
            Mf[0, 2] += (1 - f) * ax + tx * k
            Mf[1, 2] += (1 - f) * ay + ty * k
            bg = warp(plate["bg"])
            fg = cv2.warpAffine(img, Mf, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            al = cv2.warpAffine(plate["mask"], Mf, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        else:
            bg, fg, al = warp(img), None, None
        bg = bg[..., ::-1]  # BGR -> RGB
        if fg is not None:
            fg = fg[..., ::-1]
        # depth of field on the background
        if "dof" in s:
            sig = s["dof"][0] + (s["dof"][1] - s["dof"][0]) * k
            if sig > 0.3:
                bg = cv2.GaussianBlur(bg, (0, 0), sig)
        # haze and far rain live behind the subject
        if s.get("fog"):
            off = int(t * 38) % W
            fg_fog = self.fog[:, off:off + W]
            tint = bg.reshape(-1, 3).mean(0) * 1.5 + 18
            bg = bg + s["fog"] * fg_fog * (tint - bg * 0.5)
        if s.get("rain"):
            m = self.rain_mask(t, (0, 1), s["rain"])
            bg = bg * (1 - m) + np.float32([200, 222, 255]) * m
        a = bg if fg is None else bg * (1 - al) + fg * al
        # practical lights flicker, red light pulses
        lum = a.mean(2)
        if s.get("flicker"):
            m = cv2.GaussianBlur(np.clip((lum - 150) / 100, 0, 1), (0, 0), 5)[..., None]
            f = .6 * math.sin(t * 31) * math.sin(t * 2.3) + .4 * math.sin(t * 57 + 1)
            if int(t * 7 + self.idx) % 17 == 0:
                f = -1.5
            a = a * (1 + s["flicker"] * f * m)
        if s.get("pulse"):
            red = np.clip((a[..., 0] - np.maximum(a[..., 1], a[..., 2]) - 30) / 200, 0, 1)
            m = cv2.GaussianBlur(red, (0, 0), 8)[..., None]
            a = a * (1 + s["pulse"] * 1.6 * (.5 + .5 * math.sin(t * 2 * math.pi * .9)) * m)
        if s.get("rain"):
            m = self.rain_mask(t, (2,), s["rain"])
            a = a * (1 - m) + np.float32([210, 228, 255]) * m
        fl = 0.0
        for lt in s.get("lightning", []):
            dt = t - lt
            if 0 <= dt < .6:
                fl = max(fl, math.exp(-dt * 12) + .6 * math.exp(-abs(dt - .18) * 30))
        if fl:
            a = a * (1 + 1.6 * fl) + np.float32([60, 70, 95]) * fl
        g = (s.get("glitch_in") and t < .22) or ("glitch_at" in s and abs(t - s["glitch_at"]) < .12) \
            or (self.before and abs(t - self.before[1]) < .16)
        return a, g

    def lens(self, a, glitch):
        # bloom + anamorphic streak from the highlights
        hi = np.clip(a - 185, 0, 255)
        q = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bloom = cv2.GaussianBlur(q, (0, 0), 5)
        streak = cv2.blur(q, (91, 1)) * np.float32([.55, .8, 1.25])
        a = a + cv2.resize(bloom * .9 + streak * 1.1, (W, H), interpolation=cv2.INTER_LINEAR)
        # chromatic fringing toward the edges
        Mr = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1.0025)
        Mb = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 0.9975)
        a[..., 0] = cv2.warpAffine(a[..., 0], Mr, (W, H), borderMode=cv2.BORDER_REFLECT)
        a[..., 2] = cv2.warpAffine(a[..., 2], Mb, (W, H), borderMode=cv2.BORDER_REFLECT)
        a = a * self.vig
        # soft, organic film grain
        gr = cv2.resize(self.rng.normal(0, 7, (H // 2, W // 2)).astype(np.float32), (W, H))
        a = a + gr[..., None] * (0.6 + 0.4 * (1 - np.clip(a.mean(2, keepdims=True) / 255, 0, 1)))
        if glitch:
            a = np.stack([np.roll(a[..., 0], 14, 1), a[..., 1], np.roll(a[..., 2], -14, 1)], 2)
            for r0 in self.rng.integers(0, H - 30, 9):
                a[r0:r0 + 22] = np.roll(a[r0:r0 + 22], int(self.rng.normal(0, 60)), 1)
        return a

    def text_frame(self, t):
        s = self.s
        img = Image.new("RGB", (W, H), 0)
        d = ImageDraw.Draw(img)

        def put(text, font, y, col, a, x=None):
            w = d.textlength(text, font=font)
            d.text(((W - w) / 2 if x is None else x, y), text, font=font, fill=tuple(int(c * a) for c in col))

        kind = s["kind"]
        if kind == "card":
            f = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 54)
            a = min(1, t / .35, (self.d - t) / .35)
            put(s["text"], f, H / 2 - 34, (236, 238, 242), max(a, 0))
        elif kind == "log":
            f = ImageFont.truetype(FD + "DejaVuSansMono.ttf", 26)
            lines = [("OBSERVATION LOG  //  3:17", (120, 200, 220)),
                     ("SUBJECT 1 OF 8 ........ CLOSED", (150, 160, 170)),
                     ("SUBJECT 2 OF 8 ........ ACTIVE", (235, 50, 50))]
            ch = int(max(0, t - .4) * 26)
            for i, (ln, col) in enumerate(lines):
                shown = ln[:max(0, min(len(ln), ch))]
                ch -= len(ln) + 6
                if i == 2 and len(shown) == len(ln) and int(t * 4) % 2:
                    col = (120, 25, 25)
                put(shown, f, H / 2 - 70 + i * 48, col, min(1, (self.d - t) / .4), x=W / 2 - 260)
        elif kind == "title":
            fb = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 96)
            fr = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 46)
            fs = ImageFont.truetype(FD + "DejaVuSansMono.ttf", 22)
            if t > .2:
                put("THE 3:17 SIGNAL", fb, H / 2 - 120, (245, 245, 250), ease((t - .2) / 1.0))
            if t > 1.8:
                put("SEASON 2", fr, H / 2 + 5, (230, 30, 40), ease((t - 1.8) / .6))
            if t > 3.2:
                put("OBSERVATION  2 / 8", fs, H / 2 + 85, (170, 205, 215), ease((t - 3.2) / .8))
        a = np.asarray(img).astype(np.float32)
        a = a + cv2.GaussianBlur(a, (0, 0), 12) * .8
        if kind == "title":
            a *= min(1, (self.d - t) / 1.0)
            glitch = .2 < t < .32 or 1.8 < t < 1.9
        else:
            glitch = t < .08
        return a, glitch

    def frame(self, t):
        kind = self.s["kind"]
        if kind == "black":
            return np.zeros((H, W, 3), np.uint8)
        if kind == "plate":
            a, g = self.plate_frame(t)
            fi, fo = (.5 if self.idx == 1 else .12), .12
            a = a * max(0, min(1, t / fi, (self.d - t) / fo))
        else:
            a, g = self.text_frame(t)
        a = self.lens(a, g)
        return np.clip(a, 0, 255).astype(np.uint8)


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
    rng = np.random.default_rng(31702)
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

    def thunder(at, vol=.7):
        m = int(5 * SR)
        th = lp(rng.normal(0, 1, m), 140) * np.exp(-np.arange(m) / SR * .9) * np.minimum(1, np.arange(m) / (.08 * SR))
        add(at, vol * th / np.abs(th).max())

    def crackle(at, dur=.35, vol=.35):
        m = int(dur * SR)
        add(at, vol * lp(rng.normal(0, 1, m) * (rng.random(m) > .96), 6000, hp=800), pan=rng.uniform(-.5, .5))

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

    # beds: rain where it rains, room tone/drone throughout
    rain_lvl = np.zeros(n)
    for i, s in enumerate(SHOTS):
        if s.get("rain"):
            rain_lvl[int(st(i) * SR):int(st(i + 1) * SR)] = .28
    rain_lvl = np.convolve(rain_lvl, np.ones(SR // 4) / (SR // 4), "same")
    for ch in (L, R):
        r = lp(rng.normal(0, 1, n), 5000, hp=400)
        ch += r / np.abs(r).max() * rain_lvl
    drone = sum(np.sin(2 * np.pi * f * t + p) / (k + 1) for k, (f, p) in enumerate([(36.7, 0), (55, 1), (73.4, 2), (110, .5)]))
    dl = np.clip(t / 6, 0, 1) * (.06 + .05 * np.clip((t - st(7)) / (st(15) - st(7)), 0, 1))
    dl[int(st(15) * SR):] = 0
    L += drone * dl
    R += np.roll(drone, 300) * dl
    # rising string tension under the montage
    a, b = int(st(7) * SR), int(st(15) * SR)
    tt = np.arange(b - a) / SR
    gl = 293.7 * (1 + .5 * tt / tt[-1])
    strings = sum(np.sin(2 * np.pi * np.cumsum(gl * mul) / SR + rng.random() * 6) for mul in (1, 1.003, 2, 1.498))
    strings *= (.5 + .5 * np.sin(2 * np.pi * 9 * tt)) * (tt / tt[-1]) ** 2 * .05
    L[a:b] += strings
    R[a:b] += strings
    # accelerating clock through the montage
    k, rate = st(7), 1.2
    while k < st(15):
        add(k, tone(3000, .02, .07, rel=200), pan=.2)
        k += 1 / rate
        rate = min(rate * 1.07, 8.0)

    # per-shot events
    crackle(st(0), .4, .4)
    for i in range(30):
        add(st(0) + .4 + i * .1, tone(2400, .01, .03, rel=300))
    signal(st(0) + 3.2, .15)
    braam(st(1), .8)
    thunder(st(1) + 2.9, .75)
    signal(st(1) + 4.0, .18)
    for i in range(10):
        step(st(2) + .3 + i * .62, .3, pan=.1 * (-1) ** i, echo=True)
    crackle(st(2) + 2.2, .3, .6)
    braam(st(2) + 2.2, .7, 41.2)
    braam(st(3), .9)
    crackle(st(4), .3, .4)
    m = int(1.4 * SR)
    tt = np.arange(m) / SR
    add(st(5) + 1.5, .12 * np.sin(2 * np.pi * (300 * tt + 260 * tt ** 2)) * np.sin(np.pi * tt / 1.4) ** 2, pan=.5)
    braam(st(6), .9, 32.7)
    for k in np.cumsum(rng.uniform(.06, .16, 40)):
        if k < 4.6:
            mm = int(.03 * SR)
            add(st(7) + .2 + k, .22 * lp(rng.normal(0, 1, mm), 7000, hp=1500) * env(mm, .001, 120))
    thunder(st(8) + 1.5, .8)
    for b in range(3):
        for kk, g in ((0, 1), (.26, .7)):
            mm = int(.3 * SR)
            add(st(9) + b * .95 + kk, .55 * g * np.sin(2 * np.pi * 48 * np.arange(mm) / SR) * env(mm, .004, 14))
    m = int(3 * SR)
    tt = np.arange(m) / SR
    horn = lp(sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (277.2, 349.2, 415.3)), 900)
    add(st(10) + .3, .05 * horn * np.minimum(1, tt / .4) * np.minimum(1, (3 - tt)), pan=.6, echo=True)
    braam(st(11), 1.0)
    m = int(3.8 * SR)
    tt = np.arange(m) / SR
    fr = np.where((tt // .4) % 2 == 0, 660, 880)
    add(st(12), .07 * lp(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(fr) / SR)), 3000), pan=-.3, echo=True)
    for i in range(8):
        step(st(12) + .3 + i * .45, .4, pan=.2, echo=True)
    buzz(st(13) + .5)
    buzz(st(13) + 1.3)
    crackle(st(13) + 2.4, .3, .5)
    # riser into the silence, then the title
    a, b = int(st(14) * SR), int(st(15) * SR)
    tt = np.arange(b - a) / SR
    riser = lp(rng.normal(0, 1, b - a), 6000, hp=500) * (tt / tt[-1]) ** 2 * .25 + \
        np.sin(2 * np.pi * np.cumsum(200 + 1400 * (tt / tt[-1]) ** 2) / SR) * (tt / tt[-1]) ** 2 * .08
    L[a:b] += riser
    R[a:b] += riser
    a = int(st(15) * SR)
    b = int(st(16) * SR)
    L[a:b] *= .02
    R[a:b] *= .02
    braam(st(16) + .2, 1.1)
    signal(st(16) + 2.0, .2)
    thunder(st(16) + 4.5, .5)
    buzz(st(16) + 7.0)

    mix = np.stack([L, R], 1)
    mix *= np.clip(t / .8, 0, 1)[:, None] * np.clip((DUR - t) / .5, 0, 1)[:, None]
    mix = np.tanh(mix * 1.4)
    mix *= .89 / np.abs(mix).max()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/317-signal-s2-trailer.mp4"
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    tmp = tempfile.mkdtemp()
    parts = [os.path.join(tmp, f"s{i:02d}.mp4") for i in range(len(SHOTS))]
    order = sorted(range(len(SHOTS)), key=lambda i: -SHOTS[i]["d"])
    with Pool(os.cpu_count()) as p:
        for i in p.imap_unordered(render_shot, [(i, parts[i]) for i in order]):
            print(f"shot {i + 1:02d} rendered", flush=True)
    wav = os.path.join(tmp, "mix.wav")
    render_audio(wav)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-vf", "hqdn3d=0:0:3:3", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "224k", "-shortest", "-movflags", "+faststart", dst], check=True)
    print(dst)


if __name__ == "__main__":
    main()

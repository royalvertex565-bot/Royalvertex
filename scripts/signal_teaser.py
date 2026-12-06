#!/usr/bin/env python3
"""Render a ~60s preview teaser of THE 3:17 SIGNAL, Episode 1, from Kai's reference photo.

Camera moves over the real photo, animated rain, lightning, neon flicker, phone and
screen inserts, subtitles and a synthesised score. A preview, not final footage.
Needs Pillow, numpy and ffmpeg.

    python3 scripts/signal_teaser.py refs/kai.jpg output/317-signal-teaser.mp4
"""
import math
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H, FPS, SR = 1280, 720, 24, 44100
FD = "/usr/share/fonts/truetype/dejavu/"
F = lambda name, size: ImageFont.truetype(FD + name, size)
F_SUB, F_SMALL = F("DejaVuSans-Bold.ttf", 30), F("DejaVuSans.ttf", 20)
F_MONO = F("DejaVuSansMono-Bold.ttf", 150)
F_MONO_S = F("DejaVuSansMono.ttf", 26)
F_TITLE = F("DejaVuSans.ttf", 84)
CYAN, MAGENTA = (120, 235, 255), (255, 60, 170)
rng = np.random.default_rng(317)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def fade(t, d, a=0.6, b=0.6):
    return min(1.0, t / a if a else 1, (d - t) / b if b else 1)


# ---------- shared layers ----------
def load_photo(path):
    img = Image.open(path).convert("RGB")
    # upscale once with a gentle sharpen so crops hold up
    img = img.resize((img.width * 3, img.height * 3), Image.LANCZOS)
    return img.filter(ImageFilter.UnsharpMask(2, 60, 2))


RAIN = []
for _ in range(3):
    layer = []
    for _ in range(260):
        layer.append([rng.uniform(0, W), rng.uniform(0, H), rng.uniform(18, 46), rng.uniform(0.6, 1.4)])
    RAIN.append(layer)


def rain(img, t, amount=1.0):
    over = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(over)
    for i, layer in enumerate(RAIN):
        speed = 900 + i * 500
        for x, y, ln, s in layer[: int(len(layer) * amount)]:
            yy = (y + t * speed * s) % (H + 60) - 60
            xx = (x + yy * 0.12) % W
            d.line([(xx, yy), (xx + ln * 0.12, yy + ln * (0.6 + i * 0.3))], fill=60 + i * 45, width=1 + (i == 2))
    over = over.filter(ImageFilter.GaussianBlur(0.6))
    white = Image.new("RGB", (W, H), (200, 225, 255))
    return Image.composite(white, img, over.point(lambda v: v * 0.55))


def grade(img, t, flash=0.0, sat=1.0):
    img = ImageEnhance.Color(img).enhance(sat)
    a = np.asarray(img).astype(np.float32)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2
    a *= np.clip(v, 0.25, 1)[..., None]
    # film grain
    a += rng.normal(0, 6, (H, W, 1))
    if flash:
        a = a * (1 - flash) + np.array([230, 240, 255]) * flash
    a = np.clip(a, 0, 255).astype(np.uint8)
    out = Image.fromarray(a)
    # letterbox to 2.39 inside 16:9
    d = ImageDraw.Draw(out)
    bar = int((H - W / 2.39) / 2)
    d.rectangle([0, 0, W, bar], fill=0)
    d.rectangle([0, H - bar, W, H], fill=0)
    return out


def subtitle(img, text, alpha=1.0, color=(240, 240, 240)):
    if not text or alpha <= 0:
        return img
    d = ImageDraw.Draw(img)
    for i, line in enumerate(text.split("\n")):
        w = d.textlength(line, font=F_SUB)
        y = H - 128 + i * 38
        c = tuple(int(v * alpha) for v in color)
        d.text(((W - w) / 2 + 2, y + 2), line, font=F_SUB, fill=(0, 0, 0))
        d.text(((W - w) / 2, y), line, font=F_SUB, fill=c)
    return img


def photo_shot(photo, t, d, box0, box1, dark=1.0, sat=1.0):
    k = ease(t / d)
    box = [box0[i] + (box1[i] - box0[i]) * k for i in range(4)]
    frame = photo.crop(tuple(int(b) for b in box)).resize((W, H), Image.BICUBIC)
    if dark != 1.0:
        frame = ImageEnhance.Brightness(frame).enhance(dark)
    # neon flicker
    flick = 1 + 0.05 * math.sin(t * 23) * (math.sin(t * 3.1) > 0.6)
    return ImageEnhance.Brightness(frame).enhance(flick)


def box_for(cx, cy, zoom, pw, ph):
    w = pw / zoom
    h = w * H / W
    x0 = min(max(cx - w / 2, 0), pw - w)
    y0 = min(max(cy - h / 2, 0), ph - h)
    return (x0, y0, x0 + w, y0 + h)


# ---------- scenes: each returns (frame, subtitle) ----------
def sc_clock(t, d, _):
    img = Image.new("RGB", (W, H), (4, 8, 12))
    dr = ImageDraw.Draw(img)
    txt = "03:16" if t < d * 0.55 else "03:17"
    glitch = abs(t - d * 0.55) < 0.25
    w = dr.textlength(txt, font=F_MONO)
    x, y = (W - w) / 2, H / 2 - 95
    if glitch:
        dr.text((x - 8, y), txt, font=F_MONO, fill=(255, 40, 140))
        dr.text((x + 8, y), txt, font=F_MONO, fill=(40, 200, 255))
    dr.text((x, y), txt, font=F_MONO, fill=CYAN)
    img = img.filter(ImageFilter.GaussianBlur(0.5))
    glowl = img.filter(ImageFilter.GaussianBlur(18))
    img = Image.blend(img, glowl, 0.35)
    img = Image.eval(img, lambda v: min(255, int(v * 1.4)))
    s = "HALDEN RELAY STATION  ·  NIGHT SHIFT" if t < 3.5 else ""
    dd = ImageDraw.Draw(img)
    if s:
        w = dd.textlength(s, font=F_SMALL)
        dd.text(((W - w) / 2, H / 2 + 110), s, font=F_SMALL, fill=(90, 130, 150))
    return grade(img, t), None


def sc_wave(t, d, _):
    img = Image.new("RGB", (W, H), (3, 10, 8))
    dr = ImageDraw.Draw(img)
    for gx in range(0, W, 64):
        dr.line([(gx, 0), (gx, H)], fill=(10, 35, 28))
    for gy in range(0, H, 64):
        dr.line([(0, gy), (W, gy)], fill=(10, 35, 28))
    pattern = [1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1]  # 3 · 1 · 7
    pts = []
    scroll = t * 260
    for x in range(W):
        u = (x + scroll) / 70.0
        idx = int(u) % (len(pattern) + 4)
        on = idx < len(pattern) and pattern[idx] and t > 1.0
        frac = u - int(u)
        amp = 210 * math.sin(frac * math.pi) ** 6 if on else 0
        pts.append((x, H / 2 + 110 - amp + rng.normal(0, 2.5)))
    dr.line(pts, fill=(80, 255, 170), width=3)
    img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(10)), 0.4)
    img = Image.eval(img, lambda v: min(255, int(v * 1.5)))
    dd = ImageDraw.Draw(img)
    dd.text((120, 150), "SIGNAL DETECTED  03:17:00", font=F_MONO_S, fill=(80, 255, 170))
    dd.text((120, 185), f"NIGHT 41 OF 41   PATTERN 3-1-7", font=F_MONO_S, fill=(50, 160, 110))
    sub = 'KAI: "Again."' if t > 3.2 else None
    return grade(img, t), sub


def sc_kai_wide(t, d, photo):
    pw, ph = photo.size
    frame = photo_shot(photo, t, d, box_for(pw * 0.5, ph * 0.5, 1.0, pw, ph),
                       box_for(pw * 0.47, ph * 0.42, 1.35, pw, ph))
    frame = rain(frame, t, 0.8)
    flash = max(0.0, 1 - abs(t - 4.2) * 7) * 0.8
    sub = None
    if 1.0 < t < 4.4:
        sub = 'THE VOICE: "If you\'re hearing this,\nit\'s three-seventeen."'
    elif t > 4.6:
        sub = 'THE VOICE: "You have fifteen hours."'
    return grade(frame, t, flash), sub


def draw_phone(t, d, sender, msg, time_s, buzz_at=0.4):
    img = Image.new("RGB", (W, H), (6, 6, 10))
    # desk reflections
    dr = ImageDraw.Draw(img)
    for i in range(18):
        x = rng.uniform(0, W)
        dr.ellipse([x - 60, 520, x + 60, 560], fill=(30, 10, 25) if i % 2 else (8, 25, 35))
    img = img.filter(ImageFilter.GaussianBlur(30))
    shake = 4 * math.sin(t * 90) if buzz_at < t < buzz_at + 0.45 else 0
    pw, ph = 330, 600
    zoom = 1 + 0.08 * ease(t / d)
    phone = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    p = ImageDraw.Draw(phone)
    p.rounded_rectangle([0, 0, pw - 1, ph - 1], 46, fill=(18, 18, 20))
    lit = ease((t - buzz_at) / 0.4)
    scr = tuple(int(v * lit) for v in (14, 22, 34))
    p.rounded_rectangle([12, 12, pw - 13, ph - 13], 38, fill=scr)
    if lit > 0:
        a = int(255 * lit)
        f_clock = F("DejaVuSans.ttf", 76)
        tw = p.textlength(time_s, font=f_clock)
        p.text(((pw - tw) / 2, 70), time_s, font=f_clock, fill=(235, 240, 255, a))
        p.rounded_rectangle([26, 220, pw - 27, 390], 22, fill=(48, 56, 72, int(230 * lit)))
        p.text((44, 236), "MESSAGES  ·  now", font=F("DejaVuSans.ttf", 15), fill=(170, 180, 200, a))
        p.text((44, 262), sender, font=F("DejaVuSans-Bold.ttf", 20), fill=(255, 255, 255, a))
        y = 296
        for line in msg.split("\n"):
            p.text((44, y), line, font=F("DejaVuSans.ttf", 19), fill=(235, 238, 245, a))
            y += 26
    # crack, lower-left
    for seg in [[(14, ph - 60), (60, ph - 110), (95, ph - 118)], [(60, ph - 110), (52, ph - 170)], [(30, ph - 14), (60, ph - 110)]]:
        p.line(seg, fill=(160, 170, 185, 140), width=1)
    phone = phone.resize((int(pw * zoom), int(ph * zoom)), Image.LANCZOS)
    glow = Image.new("RGB", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle([W / 2 - 200, H / 2 - 320, W / 2 + 200, H / 2 + 320], 60, fill=tuple(int(v * lit) for v in (40, 110, 140)))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(60)), 0.6)
    img.paste(phone, (int((W - phone.width) / 2 + shake), int((H - phone.height) / 2)), phone)
    # interference ripple
    if abs(t - (buzz_at + 1.6)) < 0.18:
        a = np.asarray(img).copy()
        for r in range(0, H, 3):
            a[r] = np.roll(a[r], int(rng.normal(0, 14)), axis=0)
        img = Image.fromarray(a)
    return img


def sc_phone1(t, d, _):
    img = draw_phone(t, d, "KAI", "Tomorrow, 6:40 PM.\nPlatform 4.\nStop Sam.", "3:17")
    return grade(img, t), None


def sc_kai_close(t, d, photo):
    pw, ph = photo.size
    cx, cy = pw * 0.468, ph * 0.21
    frame = photo_shot(photo, t, d, box_for(cx, cy + 40, 2.6, pw, ph), box_for(cx, cy, 3.4, pw, ph))
    frame = rain(frame, t, 0.5)
    flash = max(0.0, 1 - abs(t - 2.6) * 8) * 0.9
    sub = 'KAI (whispering): "That\'s us. That\'s here."' if t > 3.0 else None
    return grade(frame, t, flash), sub


def sc_board(t, d, _):
    img = Image.new("RGB", (W, H), (8, 6, 4))
    dr = ImageDraw.Draw(img)
    dr.rectangle([140, 170, W - 140, H - 170], fill=(14, 12, 8))
    rows = [("18:25", "CITY LOOP", "2", "DEPARTED"), ("18:40", "COASTAL EXPRESS", "4", "BOARDING"),
            ("18:52", "NORTH LINE", "7", "ON TIME"), ("19:05", "AIRPORT LINK", "1", "ON TIME")]
    for i, r in enumerate(rows):
        y = 210 + i * 72
        col = (255, 176, 40) if i != 1 or int(t * 2) % 2 else (255, 230, 120)
        for x, s in zip([180, 330, 820, 900], r):
            dr.text((x, y), s, font=F("DejaVuSansMono-Bold.ttf", 36), fill=col)
    img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(8)), 0.3)
    return grade(img, t), None


def sc_phone2(t, d, _):
    img = draw_phone(t, d, "KAI", "You saved the wrong one.", "6:40")
    return grade(img, t), None


def sc_older(t, d, photo):
    pw, ph = photo.size
    frame = photo_shot(photo, t, d, box_for(pw * 0.5, ph * 0.45, 1.15, pw, ph),
                       box_for(pw * 0.48, ph * 0.42, 1.3, pw, ph), dark=0.85, sat=0.4)
    frame = ImageEnhance.Color(frame).enhance(0.35)
    frame = rain(frame, t, 1.0)
    # the light goes out, he is gone
    off = 3.2 < t < 4.0
    if off:
        frame = ImageEnhance.Brightness(frame).enhance(0.08)
    elif t >= 4.0:
        blur = frame.filter(ImageFilter.GaussianBlur(28))
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse([W * 0.25, -40, W * 0.72, H + 80], fill=255)
        frame = Image.composite(blur, frame, mask.filter(ImageFilter.GaussianBlur(60)))
    elif int(t * 9) % 7 == 0:
        frame = ImageEnhance.Brightness(frame).enhance(0.5)
    sub = "Kai — older, on the far platform." if t < 3.0 else None
    return grade(frame, t), sub


def sc_title(t, d, _):
    img = Image.new("RGB", (W, H), 0)
    dr = ImageDraw.Draw(img)
    if t > 1.2:
        a = ease((t - 1.2) / 1.5)
        s = "THE 3:17 SIGNAL"
        w = dr.textlength(s, font=F_TITLE)
        dr.text(((W - w) / 2, H / 2 - 70), s, font=F_TITLE, fill=tuple(int(v * a) for v in (235, 245, 255)))
    if t > 3.4:
        a = ease((t - 3.4) / 1.0)
        s = "EPISODE 2"
        f2 = F("DejaVuSans.ttf", 28)
        w = dr.textlength(s, font=f2)
        dr.text(((W - w) / 2, H / 2 + 40), s, font=f2, fill=tuple(int(v * a) for v in CYAN))
    y = int((t * 260) % H)
    a = np.asarray(img).astype(np.int16)
    a[max(0, y - 2): y + 2] += 30
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), None


SCENES = [  # (renderer, duration)
    (sc_clock, 7.0), (sc_wave, 6.0), (sc_kai_wide, 9.0), (sc_phone1, 7.0),
    (sc_kai_close, 6.0), (sc_board, 4.0), (sc_phone2, 5.0), (sc_older, 7.0), (sc_title, 7.0),
]
DUR = sum(d for _, d in SCENES)


# ---------- audio ----------
def lowpass(x, a):
    y = np.empty_like(x)
    acc = 0.0
    for i in range(0, len(x), 1):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def audio(path):
    n = int(DUR * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    noise = rng.normal(0, 1, n)
    # rain: filtered noise via FFT shaping
    spec = np.fft.rfft(noise)
    f = np.fft.rfftfreq(n, 1 / SR)
    rain_s = np.fft.irfft(spec * (1 / (1 + (f / 3500) ** 2)) * (f > 300), n)
    rain_s /= np.abs(rain_s).max()
    starts = np.cumsum([0] + [d for _, d in SCENES])
    env = np.ones(n) * 0.22
    for (fn, d), s in zip(SCENES, starts):
        if fn in (sc_clock, sc_wave, sc_board, sc_title):
            env[int(s * SR): int((s + d) * SR)] = 0.07
        if fn in (sc_phone1, sc_phone2):
            env[int(s * SR): int((s + d) * SR)] = 0.05
    env = np.convolve(env, np.ones(SR // 2) / (SR // 2), mode="same")
    out += rain_s * env
    # low drone (cello/contrabass feel)
    drone = sum(np.sin(2 * np.pi * fr * t + p) / (k + 1) for k, (fr, p) in enumerate([(55, 0), (82.4, 1), (110, 2), (164.8, .5)]))
    drone *= 0.08 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t))
    out += drone * np.clip(t / 4, 0, 1)
    # high string harmonic shimmer
    out += 0.018 * np.sin(2 * np.pi * 1318.5 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t))

    def add(at, sig):
        i = int(at * SR)
        j = min(n, i + len(sig))
        out[i:j] += sig[: j - i]

    def tone(fr, dur, vol):
        tt = np.arange(int(dur * SR)) / SR
        return vol * np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 6) * np.minimum(1, tt * 400)

    def thunder(at, vol=0.6):
        m = int(4 * SR)
        th = lowpass(rng.normal(0, 1, m), 0.004) * np.exp(-np.arange(m) / SR * 1.2)
        add(at, vol * th / np.abs(th).max())

    def buzz(at):
        tt = np.arange(int(0.45 * SR)) / SR
        add(at, 0.25 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * tt)) * np.minimum(1, (0.45 - tt) * 20))

    def crackle(at, dur=0.3):
        m = int(dur * SR)
        c = rng.normal(0, 1, m) * (rng.random(m) > 0.97)
        add(at, 0.3 * c)

    def signal(at, pattern=(3, 1, 7)):
        k = 0.0
        for g in pattern:
            for _ in range(g):
                add(at + k, tone(880, 0.18, 0.22) + tone(1760, 0.18, 0.06))
                k += 0.2
            k += 0.35

    def sub_hit(at):
        m = int(2.5 * SR)
        tt = np.arange(m) / SR
        add(at, 0.5 * np.sin(2 * np.pi * (48 - 10 * tt) * tt) * np.exp(-tt * 1.6))

    s = dict(zip([fn.__name__ for fn, _ in SCENES], starts))
    add(s["sc_clock"], np.concatenate([np.zeros(1), np.tile(tone(2000, 0.02, 0.08), 1)]))
    for k in range(7):
        add(s["sc_clock"] + k, tone(2400, 0.03, 0.05))
    crackle(s["sc_clock"] + 7.0 * 0.55)
    sub_hit(s["sc_clock"] + 7.0 * 0.55)
    signal(s["sc_wave"] + 1.0)
    thunder(s["sc_kai_wide"] + 4.6, 0.7)
    crackle(s["sc_kai_wide"] + 1.0, 0.5)
    buzz(s["sc_phone1"] + 0.4)
    crackle(s["sc_phone1"] + 2.0)
    sub_hit(s["sc_phone1"] + 3.0)
    thunder(s["sc_kai_close"] + 3.0, 0.8)
    buzz(s["sc_phone2"] + 0.4)
    crackle(s["sc_phone2"] + 2.0)
    signal(s["sc_older"] + 0.5)
    sub_hit(s["sc_older"] + 3.2)
    # orchestral swell into the reveal
    a, b = s["sc_older"], s["sc_older"] + 3.2
    i, j = int(a * SR), int(b * SR)
    tt = t[i:j]
    chord = sum(np.sin(2 * np.pi * fr * tt) for fr in (110, 130.8, 164.8, 220, 261.6, 329.6))
    out[i:j] += 0.05 * chord * np.linspace(0, 1, j - i) ** 2
    # title: silence then a pulse, thunder, last buzz
    ts = s["sc_title"]
    out[int(ts * SR): int((ts + 1.0) * SR)] *= 0.0
    add(ts + 1.0, tone(880, 0.3, 0.2))
    thunder(ts + 2.5, 0.5)
    buzz(ts + 6.2)
    # master fade
    out *= np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 0.5, 0, 1)
    out = np.tanh(out * 1.4) * 0.8
    pcm = (np.stack([out, np.roll(out, 300)], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    photo = load_photo(src)
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "a.wav")
    audio(wav)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "24",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", dst],
        stdin=subprocess.PIPE)
    for fn, d in SCENES:
        for k in range(int(d * FPS)):
            t = k / FPS
            img, sub = fn(t, d, photo)
            img = subtitle(img, sub, 1.0)
            a = fade(t, d, 0.35, 0.35)
            if a < 1:
                img = Image.eval(img, lambda v, a=a: int(v * a))
            ff.stdin.write(img.convert("RGB").tobytes())
        print(f"{fn.__name__} done", flush=True)
    ff.stdin.close()
    ff.wait()
    print(dst)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render a 45s animatic (moving storyboard) of the Kerala railway police opening.

Stylised silhouettes, camera moves, subtitles and a synthesised soundtrack
(rain, train horn, strings, phone buzz). Needs Pillow, numpy and ffmpeg.

    python3 scripts/animatic.py output/kerala-opening-animatic.mp4
"""
import math
import os
import random
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1280, 720, 24
DUR = 45.0
SR = 44100
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SUB = ImageFont.truetype(FONT_B, 30)
F_SUB2 = ImageFont.truetype(FONT, 22)
F_TAG = ImageFont.truetype(FONT, 16)
rng = random.Random(7)

ORANGE = (255, 150, 40)
SIL = (12, 14, 20)


# ---------- helpers ----------
def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def grad(top, bottom, w=W, h=H):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(top)[None, None, :] * (1 - a) + np.array(bottom)[None, None, :] * a
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8))


def glow(img, xy, r, color, strength=1.0):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * strength) for c in color))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.6))
    return Image.fromarray(np.clip(np.asarray(img, np.int16) + np.asarray(layer, np.int16), 0, 255).astype(np.uint8))


def camera(img, zoom, cx=0.5, cy=0.5):
    bw, bh = img.size
    cw, ch = bw / zoom, bh / zoom
    x0 = min(max(cx * bw - cw / 2, 0), bw - cw)
    y0 = min(max(cy * bh - ch / 2, 0), bh - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def person(d, x, feet, h, kind="man", rim=None, turn=0.0):
    """Simple silhouette. kind: man, mother, meera, meera_uc, agent."""
    head = h * 0.13
    hx, hy = x, feet - h + head
    body_top = hy + head * 0.9
    shoulder = h * 0.15
    hip = feet - h * 0.47
    col = SIL
    out = rim if rim else None
    if kind == "mother":
        d.polygon([(x - shoulder, body_top), (x + shoulder, body_top), (x + h * 0.2, feet), (x - h * 0.2, feet)], fill=col, outline=out)
        d.ellipse([hx - head, hy - head, hx + head, hy + head], fill=col, outline=out)
        d.polygon([(hx - head * 1.3, hy - head * 0.2), (hx, hy - head * 1.4), (hx + head * 1.3, hy - head * 0.2), (x + shoulder * 1.1, body_top + h * 0.15), (x - shoulder * 1.1, body_top + h * 0.15)], fill=(20, 16, 22), outline=out)
        return
    d.rounded_rectangle([x - shoulder, body_top, x + shoulder, hip], radius=int(h * 0.05), fill=col, outline=out)
    d.rectangle([x - shoulder * 0.8, hip, x - shoulder * 0.1, feet], fill=col, outline=out)
    d.rectangle([x + shoulder * 0.1, hip, x + shoulder * 0.8, feet], fill=col, outline=out)
    if kind in ("meera", "meera_uc"):  # bun / plait, drawn under the head
        bx = hx - head * (0.9 - 1.8 * turn)
        d.ellipse([bx - head * 0.45, hy - head * 0.1, bx + head * 0.45, hy + head * 0.7], fill=col, outline=out)
    d.ellipse([hx - head, hy - head, hx + head, hy + head], fill=col, outline=out)
    if kind == "man":  # backpack
        d.rounded_rectangle([x - shoulder * 1.45, body_top + h * 0.03, x - shoulder * 0.9, hip - h * 0.05], radius=6, fill=(25, 25, 30), outline=out)


def rain_layer(img, t, n=500, color=(170, 185, 210), length=26, alpha=0.55, speed=1400, slant=4):
    d = ImageDraw.Draw(img, "RGBA")
    r = random.Random(3)
    for _ in range(n):
        x0 = r.uniform(0, W + 100)
        y0 = r.uniform(0, H)
        sp = speed * r.uniform(0.8, 1.2)
        y = (y0 + t * sp) % (H + length) - length
        x = (x0 - t * sp * slant / length * 0.2) % (W + 100) - 50
        d.line([(x, y), (x - slant, y + length)], fill=color + (int(255 * alpha * r.uniform(0.4, 1)),), width=1)


PENDING = []


def subtitle(img, line1, line2=None, a=1.0):
    """Queue a subtitle; finish() draws it on top of the graded frame."""
    if a > 0:
        PENDING.append((line1, line2, a))


def _draw_sub(img, line1, line2, a):
    d = ImageDraw.Draw(img, "RGBA")
    y = H - 110 if line2 else H - 80
    for txt, f, yy, colr in ((line1, F_SUB, y, (255, 255, 255)), (line2, F_SUB2, y + 42, (225, 210, 160))):
        if not txt:
            continue
        tw = d.textlength(txt, font=f)
        x = (W - tw) / 2
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)):
            d.text((x + ox, yy + oy), txt, font=f, fill=(0, 0, 0, int(220 * a)))
        d.text((x, yy), txt, font=f, fill=colr + (int(255 * a),))


def finish(img, label, fade_in=1.0, fade_out=1.0):
    arr = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2
    arr *= np.clip(v, 0.25, 1)[..., None]
    arr += np.random.default_rng(int(label[1]) * 1000).normal(0, 5, arr.shape)  # grain
    arr *= min(fade_in, fade_out)
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    bar = 60
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, W, bar], fill=(0, 0, 0))
    d.rectangle([0, H - 20, W, H], fill=(0, 0, 0))
    d.text((20, 20), "ANIMATIC  |  " + label, font=F_TAG, fill=(150, 150, 150))
    if min(fade_in, fade_out) > 0.05:
        for sub in PENDING:
            _draw_sub(out, *sub)
    PENDING.clear()
    return out


# ---------- backgrounds (built once) ----------
def bg_platform(dawn=False):
    bw, bh = int(W * 1.4), int(H * 1.4)
    if dawn:
        img = grad((70, 95, 125), (150, 165, 175), bw, bh)
    else:
        img = grad((8, 18, 30), (25, 30, 38), bw, bh)
    d = ImageDraw.Draw(img)
    floor = int(bh * 0.72)
    d.rectangle([0, floor, bw, bh], fill=(60, 30, 25) if not dawn else (95, 85, 80))
    if dawn:  # palms
        for px in (60, 260, 1500, 1700):
            d.line([(px, floor), (px + 30, floor - 420)], fill=(40, 55, 65), width=14)
            for k in range(7):
                ang = k / 7 * math.pi * 2
                d.line([(px + 30, floor - 420), (px + 30 + 140 * math.cos(ang), floor - 420 + 70 * math.sin(ang) + 40)], fill=(40, 55, 65), width=9)
    # train (right)
    tx = int(bw * 0.58)
    d.rectangle([tx, int(bh * 0.30), bw, floor], fill=(25, 45, 90) if not dawn else (55, 75, 110))
    for i in range(9):
        wx = tx + 30 + i * 85
        d.rectangle([wx, int(bh * 0.38), wx + 55, int(bh * 0.47)], fill=(255, 210, 110) if not dawn else (200, 190, 150))
    d.rectangle([tx + 330, int(bh * 0.36), tx + 395, floor], fill=(10, 15, 25))  # door
    # roof & pillars
    d.polygon([(0, 0), (bw, 0), (bw, int(bh * 0.1)), (0, int(bh * 0.2))], fill=(30, 22, 20) if not dawn else (70, 70, 75))
    for px in (int(bw * 0.12), int(bw * 0.42)):
        d.rectangle([px, int(bh * 0.15), px + 26, floor], fill=(20, 22, 26))
    lamp = (int(bw * 0.3), int(bh * 0.22))
    d.rectangle([lamp[0] - 25, lamp[1] - 8, lamp[0] + 25, lamp[1] + 6], fill=(255, 190, 90))
    img = glow(img, lamp, 260, ORANGE, 0.9 if not dawn else 0.4)
    # wet reflection
    refl = img.crop((0, floor - 200, bw, floor)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(6))
    img.paste(Image.blend(img.crop((0, floor, bw, floor + 200)), refl, 0.35), (0, floor))
    if dawn:  # mist
        mist = Image.new("RGB", img.size, (190, 200, 210))
        img = Image.blend(img, mist, 0.35)
    return img, floor


def bg_office():
    bw, bh = int(W * 1.4), int(H * 1.4)
    img = grad((35, 60, 50), (20, 35, 30), bw, bh)
    d = ImageDraw.Draw(img)
    bx0, by0, bx1, by1 = int(bw * 0.28), int(bh * 0.12), int(bw * 0.88), int(bh * 0.72)
    d.rectangle([bx0, by0, bx1, by1], fill=(150, 110, 70), outline=(70, 45, 25), width=10)
    cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
    pw, ph = 70, 90
    spots = []
    for i in range(12):
        ang = i / 12 * math.pi * 2
        px = cx + int(330 * math.cos(ang)) - pw // 2
        py = cy + int(210 * math.sin(ang)) - ph // 2
        spots.append((px + pw // 2, py + ph // 2))
        d.rectangle([px, py, px + pw, py + ph], fill=(225, 220, 205), outline=(40, 40, 40), width=2)
        tone = 70 + (i * 17) % 60
        d.ellipse([px + 20, py + 15, px + 50, py + 50], fill=(tone, tone - 20, tone - 35))
        d.rectangle([px + 14, py + 50, px + 56, py + 85], fill=(60 + i * 8 % 70, 60, 70))
    for sx, sy in spots:
        d.line([(sx, sy), (cx, cy)], fill=(200, 20, 20), width=3)
    d.rectangle([cx - 55, cy - 70, cx + 55, cy + 70], fill=(240, 240, 235), outline=(40, 40, 40), width=2)
    d.text((cx - 28, cy - 62), "?", font=ImageFont.truetype(FONT_B, 110), fill=(210, 20, 20))
    for sx, sy in spots + [(cx, cy - 70)]:
        d.ellipse([sx - 6, sy - 50, sx + 6, sy - 38], fill=(220, 30, 30))
    # window with rain
    d.rectangle([40, int(bh * 0.15), 300, int(bh * 0.55)], fill=(15, 25, 40))
    for k in range(6):
        d.line([(40 + k * 52, int(bh * 0.15)), (40 + k * 52, int(bh * 0.55))], fill=(10, 10, 10), width=5)
    # desk + lamp
    d.rectangle([0, int(bh * 0.8), bw, bh], fill=(40, 25, 15))
    lamp = (int(bw * 0.18), int(bh * 0.74))
    d.polygon([(lamp[0] - 50, lamp[1]), (lamp[0] + 50, lamp[1]), (lamp[0] + 20, lamp[1] - 50), (lamp[0] - 20, lamp[1] - 50)], fill=(40, 70, 40))
    img = glow(img, (lamp[0], lamp[1] + 30), 280, (255, 160, 60), 0.7)
    return img, (cx / bw, cy / bh)


def bg_coach():
    img = grad((15, 25, 45), (10, 15, 25))
    d = ImageDraw.Draw(img)
    d.rectangle([0, int(H * 0.72), W, H], fill=(30, 50, 95))  # berth
    d.rectangle([0, int(H * 0.05), W, int(H * 0.12)], fill=(30, 50, 95))
    return img


# ---------- shots ----------
PLAT, PFLOOR = bg_platform(False)
DAWN, DFLOOR = bg_platform(True)
OFFICE, QM = bg_office()
COACH = bg_coach()


def shot1(t):  # 0-7 platform goodbye
    img = PLAT.copy()
    d = ImageDraw.Draw(img)
    s = PLAT.size[0] / W
    walk = ease((t - 4.2) / 2.8)
    ax = lerp(820, 1150, walk)
    person(d, 760, PFLOOR, 330, "mother", rim=(150, 80, 30))
    person(d, ax, PFLOOR, 370 - 40 * walk, "man", rim=(170, 90, 30))
    z = lerp(1.38, 1.0, ease(t / 7))
    frame = camera(img, z, 0.47, lerp(0.58, 0.52, ease(t / 7)))
    rain_layer(frame, t)
    a = min(1, (t - 1.2) * 3) * min(1, (4.6 - t) * 3)
    subtitle(frame, "AMMA:  \"Mone, ethiyal udane vilikkane...\"", "(Son, call me as soon as you reach...)", a)
    return finish(frame, "S1  0:00  Platform goodbye", fade_in=min(1, t / 0.8), fade_out=min(1, (7 - t) / 0.15))


def shot2(t):  # 7-15 evidence board
    lt = t - 7
    img = OFFICE.copy()
    d = ImageDraw.Draw(img)
    bw, bh = img.size
    side = ease((lt - 3.0) / 2.0)
    person(d, lerp(bw * 0.4, bw * 0.24, side), bh * 1.15, bh * 0.95, "meera", rim=(200, 120, 50), turn=side)
    z = lerp(1.0, 1.35, ease(lt / 8))
    frame = camera(img, z, lerp(0.5, QM[0], ease(lt / 8)), lerp(0.5, QM[1], ease(lt / 8)))
    rain_layer(frame, t, n=60, alpha=0.15)
    a = min(1, (lt - 3.6) * 3) * min(1, (7.4 - lt) * 3)
    subtitle(frame, "MEERA:  \"They all met the same agent... I'm going in.\"", None, a)
    return finish(frame, "S2  0:07  Evidence board", fade_out=min(1, (8 - lt) / 0.15))


def coach_window(img, t, speed=600):
    d = ImageDraw.Draw(img)
    wx0, wy0, wx1, wy1 = 420, 120, 860, 400
    d.rectangle([wx0, wy0, wx1, wy1], fill=(5, 8, 15))
    r = random.Random(11)
    for _ in range(14):
        y = r.uniform(wy0 + 20, wy1 - 20)
        x = wx1 - ((r.uniform(0, 1000) + t * speed * r.uniform(0.7, 1.3)) % (wx1 - wx0 + 200)) + 100
        d.line([(x, y), (x + 60, y)], fill=(255, 150, 50), width=3)
    for k in range(7):
        d.line([(wx0 + k * 70, wy0), (wx0 + k * 70, wy1)], fill=(40, 40, 45), width=4)
    d.rectangle([wx0, wy0, wx1, wy1], outline=(60, 70, 90), width=10)


def agent_torso(d, x, y, scale=1.0, ring_on=None):
    d.rounded_rectangle([x - 150 * scale, y, x + 150 * scale, y + 400 * scale], radius=40, fill=(200, 190, 160))  # cream shirt
    d.arc([x - 60 * scale, y - 20 * scale, x + 60 * scale, y + 110 * scale], 20, 160, fill=(240, 190, 40), width=int(9 * scale))  # chain


def ring_hand(d, x, y, scale=1.0):
    d.ellipse([x - 40 * scale, y - 25 * scale, x + 40 * scale, y + 25 * scale], fill=(120, 80, 55))
    d.ellipse([x - 8 * scale, y - 28 * scale, x + 16 * scale, y - 8 * scale], fill=(240, 190, 40))
    d.ellipse([x - 3 * scale, y - 24 * scale, x + 11 * scale, y - 12 * scale], fill=(220, 10, 20))


def shot3(t):  # 15-22 the offer
    lt = t - 15
    img = COACH.copy()
    coach_window(img, t)
    img = glow(img, (640, 60), 200, (255, 210, 120), 0.35 + 0.05 * math.sin(t * 3))
    d = ImageDraw.Draw(img)
    person(d, 300, 900, 760, "man", rim=(120, 100, 60))
    agent_torso(d, 1040, 330)
    slide = ease(lt / 2.0)
    bx = lerp(900, 640, slide)
    d.rectangle([bx - 70, 500, bx + 70, 590], fill=(230, 200, 90))
    d.rectangle([bx - 60, 510, bx + 60, 540], fill=(60, 140, 200))
    ring_hand(d, bx + 90, 545)
    # phone: lights "Amma" 3.6-5.0, then turned down
    if 3.6 < lt < 5.2:
        d.rounded_rectangle([480, 600, 560, 650], radius=8, fill=(120, 220, 140))
        d.text((492, 614), "Amma", font=F_TAG, fill=(10, 30, 10))
        if lt > 4.6:
            ring_hand(d, 560, 625, 0.8)
    elif lt >= 5.2:
        d.rounded_rectangle([480, 600, 560, 650], radius=8, fill=(20, 20, 25))
    shake = 2 * math.sin(t * 40)
    frame = camera(img.rotate(0, translate=(0, shake)), lerp(1.0, 1.12, ease(lt / 7)), 0.5, 0.55)
    a = min(1, (lt - 1.0) * 3) * min(1, (3.6 - lt) * 3)
    subtitle(frame, "AGENT:  \"Dubai-il nalla joli undu, mone... passport mathram mathi.\"", "(There's a good job in Dubai, son... just your passport.)", a)
    if lt > 5.2:
        subtitle(frame, "[Arjun unzips his backpack for the passport]", None, min(1, (lt - 5.2) * 3) * 0.8)
    return finish(frame, "S3  0:15  The offer", fade_out=min(1, (7 - lt) / 0.15))


def shot4(t):  # 22-30 Meera boards
    lt = t - 22
    if lt < 3.6:
        img = PLAT.copy()
        d = ImageDraw.Draw(img)
        mx = lerp(250, 1180, ease(lt / 3.6))
        person(d, mx, PFLOOR, 400, "meera_uc", rim=(150, 60, 70), turn=1.0)
        frame = camera(img, 1.25, 0.55, 0.6)
        rain_layer(frame, t)
        return finish(frame, "S4  0:22  Meera boards", fade_in=min(1, lt / 0.2))
    img = COACH.copy()
    coach_window(img, t, speed=150)
    d = ImageDraw.Draw(img)
    # Arjun with agent hand on shoulder, far side
    person(d, 760, 820, 520, "man", rim=(110, 90, 60))
    agent_torso(d, 980, 380, 0.7)
    ring_hand(d, 815, 445, 1.1)
    # reflection of agent's head in window turning
    turn = ease((lt - 6.6) / 1.0)
    d.ellipse([560 - 30 * turn, 170, 640 + 30 * turn, 260], fill=(25, 30, 40))
    # Meera foreground left, side profile
    person(d, 170, 1100, 900, "meera_uc", rim=(160, 70, 80), turn=0.7)
    frame = camera(img, lerp(1.0, 1.25, ease((lt - 3.6) / 4.4)), 0.55, 0.45)
    a = min(1, (lt - 4.2) * 3) * min(1, (6.8 - lt) * 3)
    subtitle(frame, "MEERA (whisper):  \"I see him. Coach S4... the new boy is with him.\"", None, a)
    return finish(frame, "S4  0:22  Meera boards", fade_out=1 if lt < 7.8 else 0)


def shot5(t):  # 30-37 dawn handover
    lt = t - 30
    img = DAWN.copy()
    d = ImageDraw.Draw(img)
    bw, bh = img.size
    # van beyond the fence (left side, behind)
    vx, vy = 260, DFLOOR - 40
    d.rounded_rectangle([vx, vy - 170, vx + 360, vy], radius=30, fill=(225, 228, 230))
    d.rectangle([vx + 30, vy - 150, vx + 330, vy - 95], fill=(20, 22, 28))
    d.rectangle([vx + 150, vy - 30, vx + 220, vy - 12], fill=(110, 90, 60))  # muddy plate
    door = ease((lt - 1.0) / 1.0)
    d.rectangle([vx + 120, vy - 150, vx + 120 + 110 * door, vy - 5], fill=(5, 5, 8))
    img = glow(img, (vx + 360, vy - 40), 60, (255, 240, 200), 0.8)
    d = ImageDraw.Draw(img)
    for i, off in enumerate((0, 110, 190, 260)):
        p = ease((lt - 0.3 - i * 0.25) / 5.0)
        x = lerp(1150 + off, vx + 200 + off * 0.3, p)
        h = lerp(300, 220, p)
        person(d, x, DFLOOR + 10, h, "agent" if i == 0 else "man", rim=(160, 170, 180))
    mist = Image.new("RGB", img.size, (185, 195, 205))
    img = Image.blend(img, mist, 0.25 + 0.05 * math.sin(t))
    if lt < 4.0:
        frame = camera(img, 1.1, 0.5, 0.55)
    else:  # Meera behind pillar filming
        frame = camera(img, 1.1, 0.5, 0.55)
        d2 = ImageDraw.Draw(frame)
        d2.rectangle([60, 0, 200, H], fill=(25, 28, 32))
        person(d2, 260, H + 380, 1000, "meera_uc", rim=(120, 130, 150), turn=0.9)
        d2.rounded_rectangle([300, 420, 360, 520], radius=8, fill=(20, 20, 25), outline=(230, 60, 60), width=3)
        d2.ellipse([322, 432, 336, 446], fill=(230, 30, 30) if int(t * 2) % 2 else (90, 20, 20))
    return finish(frame, "S5  0:30  The handover", fade_in=min(1, lt / 0.6), fade_out=min(1, (7 - lt) / 0.15))


def shot6(t):  # 37-45 the call
    lt = t - 37
    img = DAWN.copy()
    d = ImageDraw.Draw(img)
    p = ease(lt / 6.0)
    vx = lerp(400, 60, p)
    sz = lerp(1.0, 0.25, p)
    tl = (int(vx), int(DFLOOR - 80 * sz))
    d.rounded_rectangle([vx - 180 * sz, DFLOOR - 160 * sz, vx + 180 * sz, DFLOOR], radius=20, fill=(215, 218, 222))
    img = glow(img, (tl[0] - 150 * sz, tl[1]), 40 * sz + 10, (255, 30, 30), 0.9 * (1 - p))
    img = glow(img, (tl[0] + 150 * sz, tl[1]), 40 * sz + 10, (255, 30, 30), 0.9 * (1 - p))
    img = Image.blend(img, Image.new("RGB", img.size, (185, 195, 205)), 0.2 + 0.4 * p)
    frame = camera(img, 1.1, 0.4, 0.55)
    d = ImageDraw.Draw(frame)
    spin = ease((lt - 5.0) / 0.6)
    z = 1 + 0.15 * ease((lt - 5.6) / 2.0)
    person(d, 900 - 100 * spin, H + 460 * z, 1150 * z, "meera_uc", rim=(140, 150, 170), turn=lerp(0.2, 1.0, spin))
    if lt > 1.5:
        buzz = 3 * math.sin(t * 90) if lt < 2.6 else 0
        d.rounded_rectangle([960 + buzz, 300, 1010 + buzz, 380], radius=8, fill=(30, 30, 35), outline=(200, 200, 210), width=2)
    a = min(1, (lt - 2.6) * 3) * min(1, (5.0 - lt) * 3)
    subtitle(frame, "AGENT (on phone):  \"Meera madam... ithu ningalude case alla.\"", "(Meera madam... this is not your case.)", a)
    return finish(frame, "S6  0:37  The call", fade_out=min(1, max(0, (7.6 - lt) / 0.1)))


SHOTS = [(0, 7, shot1), (7, 15, shot2), (15, 22, shot3), (22, 30, shot4), (30, 37, shot5), (37, 45, shot6)]


# ---------- audio ----------
def audio():
    n = int(DUR * SR)
    t = np.arange(n) / SR
    g = np.random.default_rng(1)
    noise = g.normal(0, 1, n)
    k = np.ones(40) / 40
    rain = np.convolve(noise, k, "same") * 0.9 + noise * 0.04
    rain_env = np.interp(t, [0, 28, 30, 31, 45], [0.35, 0.35, 0.3, 0.05, 0.03])
    out = rain * rain_env * 0.6
    # train rhythm in coach (15-22, 26-30)
    clack = np.zeros(n)
    for s in np.arange(15, 30, 0.42):
        if 22 <= s < 25.6:
            continue
        i = int(s * SR)
        L = int(0.06 * SR)
        clack[i:i + L] += g.normal(0, 1, L) * np.exp(-np.arange(L) / (0.012 * SR))
    out += np.convolve(clack, np.ones(8) / 8, "same") * 0.25

    def horn(start, dur, vol):
        m = (t >= start) & (t < start + dur)
        tt = t[m] - start
        env = np.minimum(1, tt / 0.3) * np.minimum(1, (dur - tt) / 0.6)
        sig = sum(np.sign(np.sin(2 * np.pi * f * tt)) * 0.3 + np.sin(2 * np.pi * f * tt) for f in (277, 349, 415))
        out[m] += np.convolve(sig, np.ones(30) / 30, "same") * env * vol

    horn(2.0, 2.2, 0.05)
    horn(11.5, 1.8, 0.025)
    horn(28.2, 1.6, 0.04)
    horn(43.0, 2.0, 0.02)
    # strings drone with swells
    strings = np.zeros(n)
    for f, a in ((55, 1), (82.4, 0.7), (110, 0.6), (130.8, 0.4), (164.8, 0.25)):
        strings += a * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 5 * t))
    s_env = np.interp(t, [0, 3, 7, 14, 15, 21, 27, 29.9, 30, 36, 42, 44.9, 45], [0, .2, .3, .55, .4, .55, .8, .9, 0, .35, .6, .8, 0])
    out += strings * s_env * 0.05
    # pulse in shot 3
    pulse = (np.sin(2 * np.pi * 2.0 * t) > 0.6) * np.sin(2 * np.pi * 73.4 * t)
    out += pulse * ((t > 15) & (t < 22)) * 0.04

    def buzz(start, dur):
        m = (t >= start) & (t < start + dur)
        tt = t[m] - start
        out[m] += np.sin(2 * np.pi * 180 * tt) * (np.sin(2 * np.pi * 6 * tt) > 0) * 0.08

    buzz(18.6, 1.6)
    buzz(38.5, 1.1)
    # cut-to-black silence at the end
    out *= np.interp(t, [0, 44.6, 45], [1, 1, 0])
    out = out / max(1e-6, np.abs(out).max()) * 0.8
    st = np.stack([out, np.roll(out, 200)], 1)
    return (st * 32767).astype(np.int16)


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/kerala-opening-animatic.mp4"
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    wav = tempfile.mktemp(suffix=".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(audio().tobytes())
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
         "-shortest", "-movflags", "+faststart", dst],
        stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        t = f / FPS
        for a, b, fn in SHOTS:
            if a <= t < b:
                ff.stdin.write(fn(t).convert("RGB").tobytes())
                break
        if f % 120 == 0:
            print(f"frame {f}/{int(DUR * FPS)}", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(wav)
    print("wrote", dst)


if __name__ == "__main__":
    main()

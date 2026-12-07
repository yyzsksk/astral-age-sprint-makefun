#!/usr/bin/env python3
"""Astral Age Sprint — generator for a 60s vertical 80s New Age space-magic pilot.

Everything is original and generated in code: nebula skies (numpy noise),
chrome geometry, glowing sigils, a hooded traveller, and a synth-pad score
(sine chords + bell arpeggio, no samples). Run: python3 generate_video.py
Writes scenes/*.png, audio.wav, video.mp4 (1080x1920, H.264 + AAC, ~60s).
Requires: Pillow, numpy, ffmpeg/ffprobe on PATH.
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
OUT = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(OUT, "scenes")
os.makedirs(SCENES, exist_ok=True)
rng = random.Random(20261207)

# ---------------------------------------------------------------- helpers
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def vgrad(w, h, stops):
    """Vertical gradient; stops = [(pos0..1, (r,g,b)), ...]."""
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    ys = np.linspace(0, 1, h)
    for y in range(h):
        t = ys[y]
        for k in range(len(stops) - 1):
            p0, c0 = stops[k]; p1, c1 = stops[k + 1]
            if p0 <= t <= p1:
                f = 0 if p1 == p0 else (t - p0) / (p1 - p0)
                arr[y, :, :] = lerp(c0, c1, f)
                break
        else:
            arr[y, :, :] = stops[-1][1]
    return Image.fromarray(arr, "RGB")

def nebula(base, seed, palette, strength=1.0):
    """Paint soft multi-hue nebula clouds over `base` (RGB image)."""
    r = np.random.RandomState(seed)
    small = r.rand(48, 27).astype(np.float32)
    n = Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    n = n.filter(ImageFilter.GaussianBlur(90))
    na = np.asarray(n, dtype=np.float32) / 255.0
    # second octave, finer wisps
    small2 = r.rand(96, 54).astype(np.float32)
    n2 = Image.fromarray((small2 * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    n2 = n2.filter(ImageFilter.GaussianBlur(38))
    na2 = np.asarray(n2, dtype=np.float32) / 255.0
    mix = np.clip(na * 0.75 + na2 * 0.45, 0, 1) * strength
    pal = np.zeros((H, W, 3), dtype=np.float32)
    for i, c in enumerate(palette):
        wgt = np.clip(1.0 - abs(mix * len(palette) - i), 0, 1)
        for ch in range(3):
            pal[:, :, ch] += wgt * c[ch]
    img = np.asarray(base, dtype=np.float32)
    out = np.clip(img * (1 - mix[..., None] * 0.85) + pal * mix[..., None] * 0.85, 0, 255)
    out_img = Image.fromarray(out.astype(np.uint8), "RGB")
    from PIL import ImageEnhance
    return ImageEnhance.Color(out_img).enhance(1.35)

def stars(img, seed, count=420, ymax=1500):
    r = random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(count):
        x = r.randint(0, W - 1); y = r.randint(0, ymax)
        s = r.random()
        rad = 1 if s < 0.7 else (2 if s < 0.95 else 3)
        bright = int(140 + 115 * r.random())
        col = (bright, bright, min(255, bright + 20)) if r.random() < 0.7 else (255, 210, 170)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col + (255,))
        if rad == 3:  # cross sparkle on the brightest stars
            d.line([x - 7, y, x + 7, y], fill=col + (150,), width=1)
            d.line([x, y - 7, x, y + 7], fill=col + (150,), width=1)
    return img

def glow_circle(layer_draw, cx, cy, rad, color, width=4):
    layer_draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                       outline=color + (255,), width=width)

def screen_paste(base, layer):
    """Screen-blend an RGBA glow layer onto an RGB base."""
    b = np.asarray(base, dtype=np.float32) / 255.0
    l = np.asarray(layer.convert("RGB"), dtype=np.float32) / 255.0
    a = np.asarray(layer.split()[3], dtype=np.float32) / 255.0
    out = 1 - (1 - b) * (1 - l * a[..., None])
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGB")

def rune_ring(img, cx, cy, rad, color=(140, 240, 255), ticks=24, glyphs=True, seed=7):
    """Glowing sigil: concentric circles, radial ticks, rune dashes."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    glow_circle(d, cx, cy, rad, color, 5)
    glow_circle(d, cx, cy, int(rad * 0.82), color, 3)
    glow_circle(d, cx, cy, int(rad * 0.55), color, 2)
    r = random.Random(seed)
    for k in range(ticks):
        a = 2 * math.pi * k / ticks
        x0 = cx + int(math.cos(a) * rad * 0.86); y0 = cy + int(math.sin(a) * rad * 0.86)
        x1 = cx + int(math.cos(a) * rad * 0.97); y1 = cy + int(math.sin(a) * rad * 0.97)
        d.line([x0, y0, x1, y1], fill=color + (230,), width=3)
        if glyphs and k % 2 == 0:
            gx = cx + int(math.cos(a) * rad * 0.68); gy = cy + int(math.sin(a) * rad * 0.68)
            s = r.choice([8, 11, 14])
            d.line([gx - s, gy, gx, gy - s], fill=color + (255,), width=3)
            d.line([gx, gy - s, gx + s, gy], fill=color + (255,), width=3)
            d.line([gx, gy, gx, gy + s], fill=color + (200,), width=3)
    blurred = layer.filter(ImageFilter.GaussianBlur(6))
    img = screen_paste(img, blurred)
    return screen_paste(img, layer)

def planet(img, cx, cy, rad, c_light, c_dark, ring=True, ring_color=(255, 200, 140)):
    """Shaded sphere with optional tilted ring, drawn with numpy shading."""
    y, x = np.mgrid[0:rad * 2, 0:rad * 2]
    dist = np.sqrt((x - rad) ** 2 + (y - rad) ** 2) / rad
    shade = np.clip(1 - dist, 0, 1) ** 1.1
    lx, ly = -0.55, -0.65  # light direction
    light = np.clip(0.62 + 0.38 * ((x - rad) * lx + (y - rad) * ly) / (rad + 1e-6), 0.45, 1)
    col = np.zeros((rad * 2, rad * 2, 3), dtype=np.float32)
    for ch in range(3):
        col[:, :, ch] = c_dark[ch] + (c_light[ch] - c_dark[ch]) * light
    col *= (0.55 + 0.45 * shade)[..., None]
    mask = (dist <= 1).astype(np.float32)
    # soft edge
    edge = np.clip((1 - dist) * 8, 0, 1)
    disc = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB")
    disc_rgba = disc.convert("RGBA")
    disc_rgba.putalpha(Image.fromarray((mask * edge * 255).astype(np.uint8)))
    img.paste(disc_rgba, (cx - rad, cy - rad), disc_rgba)
    if ring:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        rw, rh = int(rad * 2.15), int(rad * 0.52)
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], outline=ring_color + (235,), width=10)
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], outline=(255, 255, 255, 160), width=3)
        img.paste(layer.rotate(-14, center=(cx, cy), resample=Image.BICUBIC), (0, 0), layer.rotate(-14, center=(cx, cy), resample=Image.BICUBIC))
    return img

def chrome_poly(img, pts, light=(235, 245, 255), mid=(150, 170, 205), dark=(52, 66, 110)):
    """Faceted chrome polygon: vertical gradient + diagonal sheen streaks."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
    grad = vgrad(W, H, [(0, light), (0.5, mid), (1, dark)]).crop((0, y0, W, y1 + 1))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    img.paste(grad, (0, y0), mask.crop((0, y0, W, y1 + 1)))
    # sheen streaks clipped to the polygon
    sheen = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    for k in range(3):
        x = pts[0][0] + k * 90
        sd.polygon([(x, y0), (x + 60, y0), (x - 40, y1), (x - 100, y1)], fill=(255, 255, 255, 70))
    img.paste(sheen, (0, 0), Image.composite(sheen.split()[3], Image.new("L", (W, H), 0), mask))
    d2 = ImageDraw.Draw(img)
    d2.line(pts + [pts[0]], fill=(240, 250, 255), width=3)
    return img

def traveller(img, x, y, s, rim=(120, 235, 255), cloak=(16, 14, 44), staff=True):
    """Hooded traveller silhouette, height ~ s px, feet at (x, y).
    Drawn as a dark cloak with a bright rim on the light side."""
    # cloak outline (curved, flared)
    def curve(cx, top, bottom, half_top, half_bot, n=24):
        left, right = [], []
        for k in range(n + 1):
            t = k / n
            yy = top + (bottom - top) * t
            wdt = half_top + (half_bot - half_top) * (t ** 1.6)
            sway = math.sin(t * math.pi) * s * 0.02
            left.append((cx - wdt + sway, yy)); right.append((cx + wdt + sway, yy))
        return left + right[::-1]
    top = y - s; bottom = y
    pts = curve(x, top, bottom, s * 0.10, s * 0.30)
    # rim copy shifted toward the light
    rim_pts = [(px + s * 0.022, py - s * 0.008) for px, py in pts]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(rim_pts, fill=rim + (255,))
    layer = layer.filter(ImageFilter.GaussianBlur(int(s * 0.012) + 1))
    img.paste(layer, (0, 0), layer)
    d2 = ImageDraw.Draw(img, "RGBA")
    d2.polygon(pts, fill=cloak + (255,))
    # hood: pointed cowl + shadowed face with two star glints
    hx, hy, hr = x, top + s * 0.10, s * 0.115
    d2.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=cloak + (255,))
    d2.polygon([(hx - hr * 0.95, hy - hr * 0.1), (hx, hy - hr * 2.0), (hx + hr * 0.95, hy - hr * 0.1)],
               fill=cloak + (255,))
    d2.ellipse([hx - hr * 0.62, hy - hr * 0.28, hx + hr * 0.62, hy + hr * 0.55],
               fill=(4, 3, 14, 255))
    for dx in (-hr * 0.26, hr * 0.26):
        d2.ellipse([hx + dx - 3, hy + hr * 0.08 - 3, hx + dx + 3, hy + hr * 0.08 + 3],
                   fill=(190, 240, 255, 255))
    # clasp glow + staff with orb
    d2.ellipse([x - 7, top + s * 0.30 - 7, x + 7, top + s * 0.30 + 7], fill=(150, 235, 255, 255))
    if staff:
        sx = x + s * 0.30
        d2.line([sx, top + s * 0.05, sx, bottom - s * 0.02], fill=(70, 60, 110, 255), width=7)
        d2.ellipse([sx - 16, top + s * 0.05 - 34, sx + 16, top + s * 0.05 - 2],
                   fill=(150, 230, 255, 255))
    return img

def ground(img, y, c_top, c_bot):
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(H - y):
        t = k / max(1, H - y)
        d.line([(0, y + k), (W, y + k)], fill=lerp(c_top, c_bot, t) + (255,))
    return img

def title_runes(img, cx, cy, color=(150, 235, 255)):
    """Small floating rune glyphs (abstract marks, not words)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r = random.Random(99)
    for k in range(9):
        gx = cx - 180 + k * 45 + r.randint(-6, 6); gy = cy + r.randint(-8, 8)
        s = r.choice([10, 13])
        d.line([gx - s, gy + s, gx, gy - s], fill=color + (220,), width=3)
        d.line([gx, gy - s, gx + s, gy + s], fill=color + (220,), width=3)
    img = screen_paste(img, layer.filter(ImageFilter.GaussianBlur(3)))
    return screen_paste(img, layer)

# ---------------------------------------------------------------- scenes
# Each scene is one 1080x1920 still; the video holds each for ~8s with a slow
# zoom and crossfades, so every sampled still is a frame of a shot that plays.

def scene_1():
    """Opening hook: traveller on a chrome cliff, ringed planet, rune circle."""
    img = vgrad(W, H, [(0, (10, 8, 42)), (0.45, (58, 22, 92)), (0.75, (150, 52, 110)), (1, (24, 10, 48))])
    img = nebula(img, 11, [(255, 90, 170), (140, 80, 255), (60, 220, 230), (255, 190, 110)], 0.9)
    img = stars(img, 11, 380)
    img = planet(img, 790, 420, 210, (255, 214, 170), (96, 44, 90))
    img = planet(img, 210, 260, 62, (190, 235, 255), (60, 70, 120), ring=False)
    img = ground(img, 1420, (38, 20, 70), (8, 5, 22))
    img = chrome_poly(img, [(180, 1420), (900, 1420), (1010, 1920), (70, 1920)])
    img = rune_ring(img, 540, 1560, 210, (140, 240, 255), seed=3)
    img = traveller(img, 540, 1560, 560, rim=(120, 235, 255))
    return img

def scene_2():
    """Close-up: the hood, star-glints for eyes, orbiting sigils."""
    img = vgrad(W, H, [(0, (8, 10, 44)), (0.5, (40, 26, 96)), (1, (120, 50, 110))])
    img = nebula(img, 23, [(255, 110, 190), (120, 90, 255), (70, 230, 220)], 0.85)
    img = stars(img, 23, 300)
    img = rune_ring(img, 540, 760, 330, (150, 235, 255), ticks=32, seed=5)
    img = rune_ring(img, 540, 760, 430, (255, 170, 220), ticks=16, seed=6)
    img = ground(img, 1560, (36, 22, 76), (8, 6, 24))
    img = rune_ring(img, 540, 1700, 200, (150, 235, 255), seed=23)
    img = traveller(img, 540, 1700, 1050, rim=(255, 190, 220))
    return img

def scene_3():
    """Chrome geometry: floating tetrahedron + rings over a crystal plain."""
    img = vgrad(W, H, [(0, (6, 14, 52)), (0.5, (30, 60, 130)), (1, (150, 80, 140))])
    img = nebula(img, 31, [(90, 180, 255), (200, 110, 255), (80, 230, 210)], 0.8)
    img = stars(img, 31, 360)
    img = planet(img, 180, 300, 90, (255, 220, 180), (80, 60, 100))
    # chrome tetrahedron
    img = chrome_poly(img, [(540, 420), (300, 980), (780, 980)])
    img = chrome_poly(img, [(540, 420), (300, 980), (540, 1180)], light=(200, 220, 255), mid=(110, 130, 180), dark=(40, 50, 95))
    img = chrome_poly(img, [(540, 420), (780, 980), (540, 1180)], light=(255, 250, 240), mid=(170, 150, 190), dark=(60, 50, 100))
    # orbit rings around it
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([180, 720, 900, 880], outline=(150, 240, 255, 230), width=5)
    d.ellipse([240, 900, 840, 1030], outline=(255, 180, 230, 200), width=4)
    img = screen_paste(img, layer.filter(ImageFilter.GaussianBlur(2)))
    img = rune_ring(img, 540, 800, 150, (140, 240, 255), ticks=12, seed=9)
    img = ground(img, 1500, (30, 26, 80), (6, 6, 26))
    for bx, bh in [(150, 260), (420, 180), (760, 300), (950, 200)]:
        img = chrome_poly(img, [(bx - 45, 1500), (bx + 45, 1500), (bx + 70, 1500 + bh), (bx - 70, 1500 + bh)])
    img = traveller(img, 540, 1620, 320, rim=(150, 235, 255))
    return img

def scene_4():
    """Crystal portal: traveller steps through a glowing arch of crystals."""
    img = vgrad(W, H, [(0, (12, 8, 50)), (0.45, (90, 30, 110)), (1, (200, 110, 120))])
    img = nebula(img, 47, [(255, 140, 120), (190, 90, 255), (90, 220, 220)], 0.85)
    img = stars(img, 47, 320)
    # portal glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([240, 420, 840, 1420], fill=(255, 200, 150, 120))
    img = screen_paste(img, glow.filter(ImageFilter.GaussianBlur(60)))
    # crystal arch: pillars + a glowing arc joining their tops
    for cx, hgt, wd in [(300, 900, 90), (390, 1050, 110), (540, 1150, 120), (690, 1050, 110), (780, 900, 90)]:
        img = chrome_poly(img, [(cx - wd // 2, 1480), (cx + wd // 2, 1480), (cx + wd // 4, 1480 - hgt), (cx - wd // 4, 1480 - hgt)],
                          light=(255, 220, 190), mid=(190, 130, 210), dark=(70, 50, 110))
    arc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc)
    ad.arc([210, 180, 870, 1180], start=180, end=360, fill=(255, 215, 160, 255), width=14)
    ad.arc([250, 240, 830, 1120], start=180, end=360, fill=(255, 215, 160, 160), width=5)
    img = screen_paste(img, arc.filter(ImageFilter.GaussianBlur(3)))
    img = screen_paste(img, arc)
    img = rune_ring(img, 540, 950, 260, (255, 210, 150), ticks=28, seed=11)
    img = ground(img, 1480, (44, 22, 72), (8, 5, 24))
    img = rune_ring(img, 540, 1690, 190, (255, 210, 150), seed=25)
    img = traveller(img, 540, 1520, 480, rim=(255, 210, 150))
    return img

def scene_5():
    """The orb: traveller holds a radiant sphere, sigils spiral upward."""
    img = vgrad(W, H, [(0, (8, 12, 48)), (0.5, (60, 30, 110)), (1, (170, 90, 90))])
    img = nebula(img, 53, [(255, 120, 160), (140, 100, 255), (255, 200, 120)], 0.9)
    img = stars(img, 53, 380)
    # radiant orb above the traveller's hands
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([340, 480, 740, 880], fill=(190, 240, 255, 150))
    img = screen_paste(img, glow.filter(ImageFilter.GaussianBlur(70)))
    img = planet(img, 540, 680, 130, (255, 252, 240), (215, 175, 120), ring=False)
    img = rune_ring(img, 540, 680, 210, (150, 235, 255), ticks=20, seed=13)
    img = rune_ring(img, 540, 680, 300, (255, 190, 220), ticks=12, seed=14)
    img = ground(img, 1500, (36, 22, 74), (8, 6, 24))
    img = rune_ring(img, 540, 1620, 190, (140, 240, 255), seed=15)
    img = traveller(img, 540, 1620, 600, rim=(160, 235, 255))
    return img

def scene_6():
    """Nebula storm: aurora ribbons, chrome shards, traveller amid the gale."""
    img = vgrad(W, H, [(0, (6, 16, 54)), (0.4, (40, 90, 140)), (0.75, (160, 70, 150)), (1, (20, 10, 44))])
    img = nebula(img, 67, [(80, 230, 200), (255, 110, 180), (150, 120, 255)], 1.0)
    img = stars(img, 67, 420)
    # aurora ribbons
    rib = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    for k, col in enumerate([(90, 255, 200), (255, 120, 200), (140, 180, 255)]):
        pts = []
        for xx in range(0, W + 40, 40):
            yy = 420 + k * 170 + int(90 * math.sin(xx / 260.0 + k * 1.7))
            pts.append((xx, yy))
        rd.line(pts, fill=col + (225,), width=42)
    img = screen_paste(img, rib.filter(ImageFilter.GaussianBlur(10)))
    img = screen_paste(img, rib)
    # chrome shards flying diagonally
    for sx, sy, sz in [(220, 700, 150), (760, 560, 190), (480, 980, 120), (880, 1080, 140), (160, 1180, 110)]:
        img = chrome_poly(img, [(sx, sy), (sx + sz, sy + sz // 3), (sx + sz // 2, sy + sz), (sx - sz // 3, sy + sz // 2)])
    img = ground(img, 1560, (28, 24, 70), (6, 6, 24))
    img = rune_ring(img, 540, 1700, 180, (110, 255, 210), seed=27)
    img = traveller(img, 540, 1620, 430, rim=(110, 255, 210))
    return img

def scene_7():
    """Chrome temple on a floating isle beneath a giant chrome moon."""
    img = vgrad(W, H, [(0, (10, 10, 46)), (0.5, (50, 40, 110)), (1, (140, 80, 130))])
    img = nebula(img, 71, [(200, 130, 255), (90, 210, 230), (255, 160, 130)], 0.85)
    img = stars(img, 71, 360)
    img = planet(img, 540, 330, 190, (250, 250, 255), (150, 160, 195), ring=False)
    # light stairs + temple (bigger, centred)
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(6):
        y0 = 1180 - k * 62; wdt = 260 - k * 22
        d.rectangle([540 - wdt, y0, 540 + wdt, y0 + 26], fill=(180, 230, 255, 200))
    img = chrome_poly(img, [(380, 1180), (700, 1180), (650, 860), (430, 860)])
    img = chrome_poly(img, [(450, 860), (630, 860), (600, 680), (480, 680)])
    img = rune_ring(img, 540, 790, 130, (255, 200, 140), ticks=16, seed=17)
    img = ground(img, 1560, (34, 24, 76), (8, 6, 26))
    img = rune_ring(img, 540, 1700, 190, (255, 200, 140), seed=29)
    img = traveller(img, 540, 1250, 300, rim=(255, 210, 150))
    return img

def scene_8():
    """Finale callback: the same cliff as scene 1, now dawn-gold, orb aloft."""
    img = vgrad(W, H, [(0, (16, 12, 52)), (0.45, (90, 40, 100)), (0.75, (230, 130, 90)), (1, (40, 16, 52))])
    img = nebula(img, 11, [(255, 190, 110), (255, 110, 170), (140, 90, 255)], 0.9)
    img = stars(img, 11, 380)
    img = planet(img, 790, 420, 210, (255, 224, 180), (120, 60, 80))
    img = planet(img, 210, 260, 62, (190, 235, 255), (60, 70, 120), ring=False)
    img = ground(img, 1420, (52, 28, 72), (10, 6, 24))
    img = chrome_poly(img, [(180, 1420), (900, 1420), (1010, 1920), (70, 1920)])
    img = rune_ring(img, 540, 1560, 210, (255, 210, 140), seed=19)
    img = rune_ring(img, 540, 1560, 300, (150, 235, 255), ticks=12, seed=21)
    # orb held aloft: bright glow over the traveller, floating clear above the hood
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([420, 660, 660, 900], fill=(255, 230, 170, 160))
    img = screen_paste(img, glow.filter(ImageFilter.GaussianBlur(50)))
    img = traveller(img, 540, 1560, 560, rim=(255, 215, 150))
    img = planet(img, 540, 780, 52, (255, 246, 220), (215, 165, 95), ring=False)
    return img

SCENE_FUNCS = [scene_1, scene_2, scene_3, scene_4, scene_5, scene_6, scene_7, scene_8]

# ---------------------------------------------------------------- audio
# Original synth pad: four 15s chords (Am9, Fmaj7, Cmaj7, G6), detuned sine
# stacks with slow tremolo, a pentatonic bell arpeggio, and airy noise wind.
SR = 44100
CHORDS = [
    [110.00, 164.81, 196.00, 246.94, 329.63],   # Am9
    [87.31, 130.81, 174.61, 220.00, 261.63],   # Fmaj7
    [130.81, 164.81, 196.00, 246.94, 329.63],  # Cmaj7
    [98.00, 146.83, 196.00, 246.94, 293.66],   # G6
]
BELLS = [440.00, 523.25, 587.33, 659.25, 783.99, 880.00]

def synth_audio(path, duration=59.8):
    n = int(SR * duration)
    t = np.arange(n, dtype=np.float32) / SR
    sig = np.zeros(n, dtype=np.float32)
    # pad: one chord per 15s, crossfaded
    for ci, freqs in enumerate(CHORDS):
        start = ci * 15.0
        seg = np.zeros(n, dtype=np.float32)
        for f in freqs:
            for det in (-1.5, 0.0, 1.5):
                ff = f * (2 ** (det / 1200.0))
                seg += np.sin(2 * np.pi * ff * t) * 0.10
                seg += np.sin(2 * np.pi * ff * 2 * t) * 0.03
        trem = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t + ci)
        seg *= trem
        env = np.clip(np.minimum(t - start, start + 15.0 - t) / 3.0, 0, 1)
        env = np.where((t >= start) & (t < start + 15.0), env, 0)
        sig += seg * env
    # bell arpeggio: a soft note every 1.5s, decaying
    for k in range(int(duration / 1.5)):
        f = BELLS[(k * 5 + 2) % len(BELLS)] * (2 if k % 8 == 7 else 1)
        t0 = k * 1.5 + 0.4
        idx = np.arange(n, dtype=np.float32) / SR - t0
        hit = np.where(idx >= 0, np.exp(-idx * 2.2) * np.sin(2 * np.pi * f * np.maximum(idx, 0)), 0)
        sig += hit * 0.16
    # wind: filtered noise swell
    r = np.random.RandomState(5)
    noise = r.randn(n).astype(np.float32)
    klen = 2048
    kern = np.ones(klen, dtype=np.float32) / klen
    wind = np.convolve(noise, kern, mode="same") * 0.5
    wind *= 0.5 + 0.5 * np.sin(2 * np.pi * t / duration)
    sig += wind * 0.10
    # master fade in/out + soft limit
    fade = np.minimum(np.clip(t / 2.0, 0, 1), np.clip((duration - t) / 3.0, 0, 1))
    sig *= fade
    sig = np.tanh(sig * 1.4) * 0.8
    stereo = np.stack([sig, sig * 0.96], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path

# ---------------------------------------------------------------- assembly
def run(cmd):
    print("+", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:]); print(r.stderr[-2000:]); sys.exit(1)

def build_video():
    frames = []
    for i, fn in enumerate(SCENE_FUNCS):
        p = os.path.join(SCENES, f"scene-{i + 1}.png")
        fn().save(p)
        print("scene", i + 1, p, flush=True)
        frames.append(p)
    audio = os.path.join(OUT, "audio.wav")
    synth_audio(audio)
    print("audio", audio, flush=True)
    # one zoompan clip per scene (8s, 24fps, slow zoom 1.00 -> 1.08)
    clips = []
    for i, p in enumerate(frames):
        c = os.path.join(OUT, f"clip-{i}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", p,
             "-vf", "zoompan=z='min(zoom+0.00042,1.08)':d=192:s=1080x1920:fps=24",
             "-t", "8", "-c:v", "libx264", "-pix_fmt", "yuv420p", c])
        clips.append(c)
    # chain xfade 0.6s between clips -> 8*8 - 7*0.6 = 59.8s
    inputs, filt = [], []
    for c in clips:
        inputs += ["-i", c]
    last = "[0:v]"
    total = 8.0
    for i in range(1, len(clips)):
        off = total - 0.6
        out = f"[x{i}]" if i < len(clips) - 1 else "[vout]"
        filt.append(f"{last}[{i}:v]xfade=transition=fade:duration=0.6:offset={off:.2f}{out}")
        last = out
        total = total + 8.0 - 0.6
    video = os.path.join(OUT, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y"] + inputs +
        ["-i", audio, "-filter_complex", ";".join(filt),
         "-map", "[vout]", "-map", f"{len(clips)}:a",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-t", "59.8", "-movflags", "+faststart", video])
    print("video", video, flush=True)
    return video

def keyframes(video):
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip()
    print("duration", d, flush=True)
    dur = float(d)
    for i in range(8):
        t = (i + 0.5) * dur / 8
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
             "-vf", "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
             os.path.join(OUT, f"still-{i}.png")])
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "still-%d.png"),
         "-vf", "tile=4x2:padding=4:color=black", "-frames:v", "1", "-q:v", "3",
         os.path.join(OUT, "keyframes.jpg")])
    for i in range(8):
        os.remove(os.path.join(OUT, f"still-{i}.png"))
    print("keyframes", os.path.join(OUT, "keyframes.jpg"), flush=True)

if __name__ == "__main__":
    v = build_video()
    keyframes(v)
    print(v)

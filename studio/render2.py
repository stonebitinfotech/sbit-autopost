import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os as _os
FR = _os.environ.get("SBIT_FONTS", "/usr/share/fonts")
HERE = _os.path.dirname(_os.path.abspath(__file__))
"""Sbit promo v2 — Loox/Selleasy-style motion graphics. PIL frames piped to ffmpeg, 1080p30."""
import json, math, os, subprocess, sys
from functools import lru_cache
import render as R
from render import (clamp, prog, ease_out, ease_in_out, back_out, lerp, text_img, rounded, card, place,
                    place_card, font, check_icon, checkbox, zip_icon, store_icon, cursor)
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1920, 1080, 30
OUT = "/tmp/sbit_v2/scenes"
os.makedirs(OUT, exist_ok=True)

ORANGE = (253, 132, 43)
ORANGE_D = (226, 104, 20)
CREAM = (255, 246, 238)
PEACH = (255, 226, 204)
MINT = (225, 245, 234)
NAVY = (20, 24, 43)
NAVY2 = (33, 39, 68)
INK = (17, 24, 39)
MUTED = (107, 114, 128)
WHITE = (255, 255, 255)
GREEN = (22, 163, 74)
RED = (239, 68, 68)
LINE = (229, 231, 235)


def T(base, text, x, y, weight="Bold", size=60, color=INK, alpha=1, display=True, anchor="lt", scale=1):
    place(base, text_img(text, weight, size, color, display), x, y, alpha, scale, anchor)


def tw(text, weight, size, display=True):
    return text_img(text, weight, size, (0, 0, 0), display).width


# ---------- real logo ----------
@lru_cache(None)
def logo_mark(size, color=WHITE):
    m = Image.open(HERE + "/assets/logo_mark_white.png").getchannel("A").resize((size, size), Image.LANCZOS)
    im = Image.new("RGBA", (size, size), color + (255,))
    im.putalpha(m)
    return im


@lru_cache(None)
def logo_tile(size):
    s = size
    im = rounded(s, s, int(s * 0.23), ORANGE + (255,))
    mk = logo_mark(int(s * 0.86))
    im.alpha_composite(mk, ((s - mk.width) // 2, (s - mk.height) // 2))
    return im


# ---------- perspective tilt ----------
def _coeffs(dst, src):
    import numpy as np
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); m.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    A = np.array(m, dtype=float); B = np.array([p for uv in src for p in uv], dtype=float)
    return np.linalg.solve(A, B).tolist()


def tilt(im, ang):
    """Rotate about vertical axis by ang degrees (positive = right edge away)."""
    if abs(ang) < 0.3:
        return im
    w, h = im.size
    a = math.radians(abs(ang))
    c, k = math.cos(a), 1 - 0.45 * math.sin(a)
    nw = int(w * c)
    if ang > 0:
        dst = [(0, 0), (nw, h * (1 - k) / 2), (nw, h * (1 + k) / 2), (0, h)]
    else:
        dst = [(0, h * (1 - k) / 2), (nw, 0), (nw, h), (0, h * (1 + k) / 2)]
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    return im.transform((nw, h), Image.PERSPECTIVE, _coeffs(dst, src), Image.BICUBIC)


def ui_panel(w, h, r=26):
    im, pad = card(w, h, r, WHITE, True)
    return im.copy(), pad


def show_panel(base, panel, cx, cy, t, start, dur=0.7, ang0=28, rise=60, alpha_out=1):
    p = ease_out(prog(t, start, dur))
    if p <= 0:
        return 0
    im = tilt(panel, ang0 * (1 - p))
    place(base, im, cx, cy + rise * (1 - p), min(1, p * 1.6) * alpha_out, lerp(0.9, 1, p), "mm")
    return p


# ---------- small icons ----------
@lru_cache(None)
def icon_circle(size, fill, glyph, gcol=WHITE):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=fill)
    f = font("ExtraBold", int(s * 0.5), True)
    d.text((s / 2, s / 2), glyph, font=f, fill=gcol, anchor="mm")
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def moon(size):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s, s), fill=(255, 224, 170, 255))
    d.ellipse((s * .28, -s * .08, s * 1.2, s * .85), fill=(0, 0, 0, 0))
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def big_shield(size):
    return R.shield(size)


# ---------- product / order mini-cards for the hook ----------
PCOLS = [(255, 214, 186), (199, 226, 255), (213, 245, 222), (255, 236, 179), (233, 213, 255), (254, 205, 211)]
PNAMES = ["Cotton Kurta", "Masala Chai", "Silver Ring", "Linen Shirt", "Leather Bag", "Rose Candle"]
PPRICE = ["Rs 899", "Rs 249", "Rs 1,499", "Rs 1,199", "Rs 2,499", "Rs 399"]


@lru_cache(None)
def mini_product(i, broken=False):
    w, h = 230, 290
    im, pad = card(w, h, 20, WHITE, True)
    im = im.copy(); d = ImageDraw.Draw(im)
    x0, y0 = pad + 16, pad + 16
    if broken:
        d.rounded_rectangle((x0, y0, x0 + 198, y0 + 170), 12, fill=(243, 244, 246))
        d.line((x0 + 70, y0 + 55, x0 + 128, y0 + 113), fill=RED, width=9); d.line((x0 + 128, y0 + 55, x0 + 70, y0 + 113), fill=RED, width=9)
        d.rounded_rectangle((x0, y0 + 192, x0 + 150, y0 + 212), 8, fill=LINE); d.rounded_rectangle((x0, y0 + 228, x0 + 80, y0 + 246), 8, fill=LINE)
    else:
        c = PCOLS[i % 6]
        d.rounded_rectangle((x0, y0, x0 + 198, y0 + 170), 12, fill=c)
        d.ellipse((x0 + 66, y0 + 52, x0 + 132, y0 + 118), fill=tuple(int(v * .8) for v in c))
        d.text((x0, y0 + 186), PNAMES[i % 6], font=font("SemiBold", 24), fill=INK)
        d.text((x0, y0 + 222), PPRICE[i % 6], font=font("Medium", 22), fill=MUTED)
    return im


@lru_cache(None)
def mini_order(i):
    w, h = 330, 96
    im, pad = card(w, h, 18, WHITE, True)
    im = im.copy(); d = ImageDraw.Draw(im)
    x0, y0 = pad + 18, pad + 18
    d.rounded_rectangle((x0, y0, x0 + 60, y0 + 60), 12, fill=(255, 237, 213))
    d.text((x0 + 30, y0 + 30), "#", font=font("Bold", 30), fill=ORANGE, anchor="mm")
    d.text((x0 + 78, y0 + 4), f"Order #{1042 + i * 7}", font=font("SemiBold", 24), fill=INK)
    d.text((x0 + 78, y0 + 36), ["Paid · Rs 1,148", "Fulfilled · Rs 899", "Paid · Rs 2,749"][i % 3], font=font("Medium", 20), fill=MUTED)
    return im


@lru_cache(None)
def mini_customer(i):
    w, h = 300, 96
    im, pad = card(w, h, 18, WHITE, True)
    im = im.copy(); d = ImageDraw.Draw(im)
    x0, y0 = pad + 18, pad + 18
    cols = [(253, 186, 116), (147, 197, 253), (134, 239, 172)]
    d.ellipse((x0, y0, x0 + 60, y0 + 60), fill=cols[i % 3])
    nm = ["Priya S.", "Aarav M.", "Neha K."][i % 3]
    d.text((x0 + 30, y0 + 30), nm[0], font=font("Bold", 28), fill=WHITE, anchor="mm")
    d.text((x0 + 78, y0 + 4), nm, font=font("SemiBold", 24), fill=INK)
    d.text((x0 + 78, y0 + 36), ["12 orders", "VIP · 8 orders", "New customer"][i % 3], font=font("Medium", 20), fill=MUTED)
    return im


HOOK_ITEMS = [  # (kind, idx, x, y)
    ("p", 0, 250, 300), ("o", 0, 560, 170), ("p", 1, 1520, 330), ("c", 0, 1340, 150), ("p", 2, 330, 760),
    ("o", 1, 1500, 820), ("c", 1, 640, 900), ("p", 3, 1700, 600), ("o", 2, 180, 560), ("c", 2, 1180, 930),
    ("p", 4, 1050, 210), ("p", 5, 780, 240)]


def hook_item(kind, i, broken=False):
    return mini_product(i, broken) if kind == "p" else mini_order(i) if kind == "o" else mini_customer(i)


def count(t, start, dur, target):
    return int(target * ease_out(prog(t, start, dur)))


# ================= SHOTS =================
def s_h1(t, D):
    f = Image.new("RGBA", (W, H))
    for k, (kind, i, x, y) in enumerate(HOOK_ITEMS):
        st = 0.1 + k * 0.12
        p = back_out(prog(t, st, 0.45)) if t > st else 0
        if p <= 0: continue
        bob = math.sin(t * 2 + k) * 6
        place(f, hook_item(kind, i), x, y + bob, clamp(p * 2), clamp(p, 0, 1.15) * 0.92, "mm")
    # centre counter panel
    p = ease_out(prog(t, 0.5, 0.6))
    if p > 0:
        place(f, rounded(820, 300, 40, NAVY + (245,)), W / 2, 540, p, lerp(0.85, 1, p), "mm")
        nums = [(count(t, 0.6, 2.2, 12480), "products"), (count(t, 0.8, 2.2, 3260), "orders"), (count(t, 1.0, 2.2, 8915), "customers")]
        for j, (n, lab) in enumerate(nums):
            cx = W / 2 - 260 + j * 260
            T(f, f"{n:,}", cx, 510, "ExtraBold", 66, ORANGE if j == 0 else WHITE, p, True, "mm")
            T(f, lab, cx, 580, "Medium", 28, (203, 213, 225), p, False, "mm")
    return f


def s_h2(t, D):
    f = Image.new("RGBA", (W, H))
    # cards fall and break
    for k, (kind, i, x, y) in enumerate(HOOK_ITEMS):
        st = 0.9 + (k % 6) * 0.06
        q = prog(t, st, 0.9)
        shake = math.sin(t * 50 + k) * 8 * (1 - q) if t > 0.7 else 0
        im = hook_item(kind, i, broken=(t > 0.75 and kind == "p"))
        place(f, im, x + shake, y + 900 * q ** 2, 1 - q, 0.92, "mm")
    p = back_out(prog(t, 0.15, 0.4)) if t > 0.15 else 0
    T(f, "Now picture losing it all.", W / 2, 470, "ExtraBold", 92, WHITE, clamp(p), True, "mm", clamp(p, 0, 1.1))
    p2 = back_out(prog(t, 1.4, 0.35)) if t > 1.4 else 0
    if p2 > 0:
        place(f, rounded(560, 104, 52, RED + (255,)), W / 2, 610, clamp(p2), clamp(p2, 0, 1.12), "mm")
        T(f, "In one click.", W / 2, 610, "ExtraBold", 56, WHITE, clamp(p2), True, "mm", clamp(p2, 0, 1.12))
    return f


@lru_cache(None)
def problem_card(kind):
    im, pad = card(470, 470, 36, WHITE, True)
    im = im.copy(); d = ImageDraw.Draw(im)
    cx, cy = pad + 235, pad + 200
    if kind == 0:  # CSV file with error
        d.rounded_rectangle((cx - 85, cy - 115, cx + 85, cy + 105), 18, fill=(236, 253, 245), outline=GREEN, width=6)
        d.text((cx, cy), "CSV", font=font("ExtraBold", 54, True), fill=GREEN, anchor="mm")
    elif kind == 1:  # buggy app: puzzle-ish block with bug
        d.rounded_rectangle((cx - 110, cy - 100, cx + 110, cy + 100), 30, fill=(237, 233, 254))
        d.ellipse((cx - 45, cy - 55, cx + 45, cy + 65), fill=(124, 58, 237))
        for s in (-1, 1):
            for yy in (-20, 15, 50):
                d.line((cx + s * 40, cy + yy, cx + s * 80, cy + yy - 15), fill=(124, 58, 237), width=8)
        d.ellipse((cx - 25, cy - 90, cx + 25, cy - 45), fill=(124, 58, 237))
    else:  # bulk edit table with wrong values
        for r in range(4):
            y = cy - 100 + r * 55
            d.rounded_rectangle((cx - 130, y, cx + 130, y + 40), 10, fill=(254, 243, 199) if r else (253, 230, 138))
            if r:
                d.text((cx + 100, y + 20), "Rs 0", font=font("Bold", 22), fill=RED, anchor="rm")
    d.ellipse((pad + 380, pad + 30, pad + 450, pad + 100), fill=RED)
    d.text((pad + 415, pad + 65), "!", font=font("ExtraBold", 46), fill=WHITE, anchor="mm")
    return im


PROB = ["Bad CSV import", "Buggy app", "Wrong bulk edit"]


def s_h3(t, D):
    f = Image.new("RGBA", (W, H))
    for i in range(3):
        st = 0.15 + i * 1.15
        p = back_out(prog(t, st, 0.5)) if t > st else 0
        if p <= 0: continue
        x = 400 + i * 560
        im = tilt(problem_card(i), 25 * (1 - clamp(p)))
        place(f, im, x, 470 + 50 * (1 - clamp(p)), clamp(p * 1.5), clamp(p, 0, 1.08), "mm")
        T(f, PROB[i], x, 790, "ExtraBold", 50, INK, clamp(p), True, "mm")
    return f


def s_h4(t, D):
    f = Image.new("RGBA", (W, H))
    p = back_out(prog(t, 0.1, 0.4)) if t > 0.1 else 0
    T(f, "There's no undo button", W / 2, 330, "ExtraBold", 96, WHITE, clamp(p), True, "mm", clamp(p, 0, 1.1))
    T(f, "for your store data.", W / 2, 450, "ExtraBold", 96, ORANGE, clamp(p), True, "mm", clamp(p, 0, 1.1))
    # disabled undo button getting clicked, shakes "no"
    pb = ease_out(prog(t, 0.6, 0.4))
    shake = math.sin(t * 60) * 14 * (1 - prog(t, 1.35, 0.5)) if t > 1.25 else 0
    bx, by = W / 2 + shake, 680
    place(f, rounded(380, 110, 55, (55, 65, 81, 255)), bx, by, pb, 1, "mm")
    T(f, "Undo", bx + 30, by, "Bold", 46, (156, 163, 175), pb, False, "mm")
    place(f, undo_icon(52), bx - 75, by, pb, 1, "mm")
    if t > 0.8:
        q = ease_in_out(prog(t, 0.8, 0.45))
        cursor(f, lerp(W / 2 + 330, bx + 40, q), lerp(880, by + 10, q), 1.2 < t < 1.5)
    return f


@lru_cache(None)
def undo_icon(size):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (156, 163, 175, 255)
    d.arc((s * .12, s * .18, s * .9, s * .92), 200, 470, fill=col, width=int(s * .12))
    d.polygon([(s * .02, s * .28), (s * .34, s * .2), (s * .2, s * .52)], fill=col)
    return im.resize((size, size), Image.LANCZOS)


def s_brand(t, D):
    f = Image.new("RGBA", (W, H))
    # burst rings
    for k in range(3):
        q = prog(t, 0.05 + k * 0.15, 1.0)
        if 0 < q < 1:
            r = int(lerp(120, 900, ease_out(q)))
            ring = Image.new("RGBA", (r * 2 + 10, r * 2 + 10), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((5, 5, r * 2 + 5, r * 2 + 5), outline=(255, 255, 255, int(160 * (1 - q))), width=10)
            place(f, ring, W / 2, 420, 1, 1, "mm")
    p = prog(t, 0.0, 0.6)
    s = back_out(p) if p > 0 else 0
    place(f, logo_mark(360), W / 2, 420, clamp(p * 2), max(0.01, s), "mm")
    p2, = (ease_out(prog(t, 0.7, 0.5)),)
    T(f, "Backup Everything.", W / 2 - 20, 720 + 30 * (1 - p2), "ExtraBold", 84, WHITE, p2, True, "rm" if False else "mm")
    p3 = ease_out(prog(t, 1.4, 0.5))
    T(f, "Restore Anytime.", W / 2, 830 + 30 * (1 - p3), "ExtraBold", 84, NAVY, p3, True, "mm")
    return f


ALL_WORDS = ["Products", "Collections", "Orders", "Customers", "Metafields", "Metaobjects", "Themes", "Files"]
ALL_T = [0.25, 0.75, 1.3, 2.4, 3.05, 3.7, 4.55, 5.15]   # synced roughly to the voice line
CHIP_POS = [(330, 230), (1560, 250), (260, 820), (1620, 820), (560, 120), (1330, 120), (500, 960), (1400, 960)]


@lru_cache(None)
def chip(name, big=False):
    fs = 34 if big else 26
    f = font("SemiBold", fs)
    w = int(f.getlength(name)) + (70 if big else 56)
    h = 76 if big else 62
    im = rounded(w, h, h // 2, WHITE + (255,), LINE + (255,), 2)
    d = ImageDraw.Draw(im)
    d.ellipse((20, h / 2 - 7, 34, h / 2 + 7), fill=ORANGE)
    d.text((44, h / 2), name, font=f, fill=INK, anchor="lm")
    sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, w + 20, h + 28), h // 2, fill=(0, 0, 0, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (20, 20))
    return sh


def s_all(t, D):
    f = Image.new("RGBA", (W, H))
    cur = max([i for i, st in enumerate(ALL_T) if t >= st] or [-1])
    if cur >= 0:
        st = ALL_T[cur]
        p = back_out(prog(t, st, 0.3))
        T(f, ALL_WORDS[cur], W / 2, 540, "ExtraBold", 150, INK, clamp(p * 2), True, "mm", clamp(p, 0, 1.08))
        # orange underline grows
        q = ease_out(prog(t, st, 0.35))
        wd = tw(ALL_WORDS[cur], "ExtraBold", 150) * q
        place(f, rounded(max(4, int(wd)), 14, 7, ORANGE + (255,)), W / 2 - wd / 2, 640, 1)
    for i in range(min(cur + 1, 8)):
        p = back_out(prog(t, ALL_T[i] + 0.1, 0.4))
        x, y = CHIP_POS[i]
        bob = math.sin(t * 2.2 + i) * 8
        place(f, chip(ALL_WORDS[i]), x, y + bob, clamp(p), clamp(p, 0, 1.1), "mm")
    # counter badge
    pc = ease_out(prog(t, 0.2, 0.4))
    n = min(25, int(25 * ease_out(prog(t, 0.3, 5.6))))
    place(f, rounded(380, 74, 37, NAVY + (255,)), W / 2, 360, pc, 1, "mm")
    T(f, f"{n} / 25 data types", W / 2, 360, "Bold", 28, WHITE, pc, False, "mm")
    return f


ZIP_CHIPS = ["Products", "Collections", "Orders", "Customers", "Metafields", "Metaobjects", "Themes", "Files",
             "Pages", "Blogs", "Menus", "URL redirects", "Discounts", "Markets", "+11 more"]


def s_zip(t, D):
    f = Image.new("RGBA", (W, H))
    zx, zy = 1340, 540
    for i, nm in enumerate(ZIP_CHIPS):
        ang = i / len(ZIP_CHIPS) * math.tau + t * 0.6
        rx, ry = 520, 330
        sx, sy = zx + math.cos(ang) * rx, zy + math.sin(ang) * ry
        a = ease_out(prog(t, 0.05 + i * 0.05, 0.35))
        fly = ease_in_out(prog(t, 1.2 + i * 0.06, 0.8))
        x, y = lerp(sx, zx, fly), lerp(sy, zy, fly)
        place(f, chip(nm), x, y, a * (1 - fly ** 4), lerp(1, 0.3, fly), "mm")
    pz = prog(t, 1.6, 0.5)
    if pz > 0:
        s = back_out(pz)
        panel, _ = ui_panel(460, 380)
        place(f, panel, zx, zy, clamp(pz * 2), s, "mm")
        if pz > 0.4:
            a = prog(t, 1.9, 0.3)
            place(f, zip_icon(130), zx, zy - 50, a, 1, "mm")
            T(f, "store-backup.zip", zx, zy + 85, "Bold", 34, INK, a, False, "mm")
            T(f, "25 data types · encrypted", zx, zy + 130, "Medium", 24, MUTED, a, False, "mm")
        pc = back_out(prog(t, 2.5, 0.4)) if t > 2.5 else 0
        if pc > 0:
            place(f, check_icon(78), zx + 200, zy - 165, clamp(pc), pc, "mm")
    p, = (ease_out(prog(t, 0.2, 0.5)),)
    T(f, "25 types of data.", 130, 400 + 30 * (1 - p), "ExtraBold", 86, INK, p, True)
    p2 = ease_out(prog(t, 0.6, 0.5))
    T(f, "One secure ZIP.", 130, 510 + 30 * (1 - p2), "ExtraBold", 86, ORANGE, p2, True)
    return f


EXP_ROWS = [("Products", "90 items"), ("Collections", "18 items"), ("Orders", "29 items"), ("Customers", "7 items"),
            ("Metaobjects", "3 items"), ("Files", "375 items")]


@lru_cache(None)
def export_base():
    panel, pad = ui_panel(980, 760)
    d = ImageDraw.Draw(panel)
    x, y = pad + 50, pad + 40
    d.text((x, y), "Export progress", font=font("Bold", 36), fill=INK)
    return panel, pad


def s_live(t, D):
    f = Image.new("RGBA", (W, H))
    p, = (ease_out(prog(t, 0.05, 0.45)),)
    T(f, "One click.", 140, 380 + 30 * (1 - p), "ExtraBold", 96, INK, p, True)
    p2 = ease_out(prog(t, 0.35, 0.45))
    T(f, "Live progress.", 140, 495 + 30 * (1 - p2), "ExtraBold", 96, ORANGE, p2, True)
    base, pad = export_base()
    panel = base.copy()
    d = ImageDraw.Draw(panel)
    x0, y0 = pad + 50, pad + 40
    tot = ease_in_out(prog(t, 0.6, D - 1.0))
    d.rounded_rectangle((x0, y0 + 75, x0 + 880, y0 + 91), 8, fill=(243, 244, 246))
    d.rounded_rectangle((x0, y0 + 75, x0 + max(16, int(880 * tot)), y0 + 91), 8, fill=ORANGE)
    d.text((x0, y0 + 108), f"{int(tot * 100)}%  ·  Exported {int(tot * 25)} of 25 resources", font=font("Medium", 24), fill=MUTED)
    for i, (nm, cnt) in enumerate(EXP_ROWS):
        ry = y0 + 170 + i * 92
        d.line((x0, ry - 10, x0 + 880, ry - 10), fill=LINE, width=2)
        d.text((x0 + 10, ry + 4), nm, font=font("SemiBold", 30), fill=INK)
        d.text((x0 + 10, ry + 42), cnt, font=font("Medium", 22), fill=MUTED)
        st = 0.7 + i * (D - 1.4) / len(EXP_ROWS)
        if t < st: lbl, bg, fg = "Pending", (243, 244, 246), MUTED
        elif t < st + 0.35: lbl, bg, fg = "Processing…", (255, 237, 213), ORANGE_D
        else: lbl, bg, fg = "Done", (220, 252, 231), GREEN
        fw = int(font("SemiBold", 24).getlength(lbl)) + 36
        d.rounded_rectangle((x0 + 880 - fw, ry + 10, x0 + 880, ry + 54), 22, fill=bg)
        d.text((x0 + 880 - fw / 2, ry + 32), lbl, font=font("SemiBold", 24), fill=fg, anchor="mm")
    show_panel(f, panel, 1340, 545, t, 0.0, 0.6, 30)
    return f


NOTIFS = ["Backup completed · Mon 2:00 AM", "Backup completed · Tue 2:00 AM", "Backup completed · Wed 2:00 AM", "Backup completed · Thu 2:00 AM"]


@lru_cache(None)
def notif(text):
    w, h = 560, 96
    im, pad = card(w, h, 22, WHITE, True)
    im = im.copy(); d = ImageDraw.Draw(im)
    im.alpha_composite(logo_tile(60), (pad + 18, pad + 18))
    d.text((pad + 96, pad + 22), "Sbit", font=font("Bold", 24), fill=INK)
    d.text((pad + 96, pad + 54), text, font=font("Medium", 22), fill=MUTED)
    im.alpha_composite(check_icon(34), (pad + w - 56, pad + 31))
    return im


def s_auto(t, D):
    f = Image.new("RGBA", (W, H))
    # stars
    d = ImageDraw.Draw(f)
    for k in range(60):
        x = (k * 397) % W; y = (k * 211) % 700
        a = int(120 + 120 * math.sin(t * 3 + k))
        d.ellipse((x, y, x + 4, y + 4), fill=(255, 255, 255, max(0, a)))
    pm = ease_out(prog(t, 0.0, 0.6))
    place(f, moon(150), 260, 200 - 40 * (1 - pm), pm, 1, "mm")
    p = ease_out(prog(t, 0.1, 0.5))
    T(f, "Set it & forget it.", 140, 420 + 30 * (1 - p), "ExtraBold", 92, WHITE, p, True)
    p2 = ease_out(prog(t, 0.5, 0.5))
    T(f, "Backups run while you sleep.", 140, 535 + 30 * (1 - p2), "Bold", 54, ORANGE, p2, True)
    # schedule pill
    p3 = ease_out(prog(t, 0.8, 0.5))
    place(f, rounded(520, 110, 28, NAVY2 + (255,)), 140, 680 + 20 * (1 - p3), p3)
    T(f, "Automatic backups", 175, 702 + 20 * (1 - p3), "SemiBold", 30, WHITE, p3, False)
    T(f, "Daily · 2:00 AM", 175, 744 + 20 * (1 - p3), "Medium", 24, (156, 163, 175), p3, False)
    on = prog(t, 1.2, 0.25)
    tx, ty = 560, 712 + 20 * (1 - p3)
    col = tuple(int(lerp(a, b, on)) for a, b in zip((75, 85, 99), ORANGE)) + (255,)
    place(f, rounded(76, 44, 22, col), tx, ty, p3)
    place(f, rounded(36, 36, 18, (255, 255, 255, 255)), tx + 4 + 32 * ease_out(on), ty + 4, p3)
    # stacking notifications (Loox-style)
    for i, txt in enumerate(NOTIFS):
        st = 1.0 + i * 0.55
        q = back_out(prog(t, st, 0.4)) if t > st else 0
        if q <= 0: continue
        n_after = sum(1 for j in range(i + 1, len(NOTIFS)) if t > 1.0 + j * 0.55)
        y = 300 + n_after * 120
        place(f, notif(txt), 1400, y, clamp(q) * (1 - 0.18 * n_after), lerp(0.8, 1, clamp(q)) * (1 - 0.04 * n_after), "mm")
    return f


RITEMS = [("Products (90)", True), ("Collections (18)", True), ("Pages (8)", True), ("Menus (28)", True), ("Metaobjects (3)", True), ("Orders (29)", False)]


def s_restore(t, D):
    f = Image.new("RGBA", (W, H))
    p = ease_out(prog(t, 0.05, 0.45))
    T(f, "Made a mistake?", 140, 360 + 30 * (1 - p), "ExtraBold", 92, INK, p, True)
    p2 = ease_out(prog(t, 0.4, 0.45))
    T(f, "Restore only", 140, 470 + 30 * (1 - p2), "ExtraBold", 92, ORANGE, p2, True)
    T(f, "what you need.", 140, 575 + 30 * (1 - p2), "ExtraBold", 92, ORANGE, p2, True)
    panel, pad = ui_panel(860, 720)
    d = ImageDraw.Draw(panel)
    x0, y0 = pad + 50, pad + 40
    d.text((x0, y0), "Restore this backup?", font=font("Bold", 36), fill=INK)
    d.text((x0, y0 + 56), "Choose what to bring back.", font=font("Medium", 24), fill=MUTED)
    for i, (nm, on) in enumerate(RITEMS):
        ry = y0 + 120 + i * 70
        ticked = on and t > 0.9 + i * 0.28
        panel.alpha_composite(checkbox(36, ticked), (x0 + 4, ry + 6))
        d.text((x0 + 60, ry + 4), nm, font=font("SemiBold", 30), fill=INK if on else MUTED)
    press = prog(t, 2.95, 0.12) * (1 - prog(t, 3.07, 0.12))
    bx, by = x0 + 520, y0 + 570
    d.rounded_rectangle((bx, by, bx + 270, by + 68), 34, fill=ORANGE if press < 0.5 else ORANGE_D)
    d.text((bx + 135, by + 34), "Restore now", font=font("Bold", 28), fill=WHITE, anchor="mm")
    cx, cy = 1360, 560
    show_panel(f, panel, cx, cy, t, 0.0, 0.6, -28)
    if t > 2.2:
        q = ease_in_out(prog(t, 2.2, 0.7))
        cursor(f, lerp(cx - 100, cx - 430 + 520 + 150 - 40 + 40, q), lerp(cy + 120, cy - 360 + 40 + 570 + 40 - 40 + 30, q), 2.95 < t < 3.3)
    pt = back_out(prog(t, 3.3, 0.4)) if t > 3.3 else 0
    if pt > 0:
        place(f, rounded(470, 84, 42, GREEN + (255,)), cx, cy + 430, clamp(pt), clamp(pt, 0, 1.12), "mm")
        place(f, check_icon(42, WHITE, GREEN), cx - 175, cy + 430, clamp(pt), 1, "mm")
        T(f, "Restore complete", cx + 20, cy + 430, "Bold", 32, WHITE, clamp(pt), False, "mm")
    return f


def store_card(f, x, y, label, sub, color, a, done=False):
    place_card(f, 440, 320, x, y, a, 1, 30, WHITE, True, "mm")
    place(f, store_icon(110, color), x, y - 55, a, 1, "mm")
    T(f, label, x, y + 50, "Bold", 34, INK, a, False, "mm")
    T(f, sub, x, y + 98, "Medium", 24, MUTED, a, False, "mm")
    if done:
        place(f, check_icon(64), x + 180, y - 125, a, 1, "mm")


def s_move(t, D):
    f = Image.new("RGBA", (W, H))
    p = back_out(prog(t, 0.05, 0.4)) if t > 0.05 else 0
    T(f, "New store? Take your data with you.", W / 2, 230, "ExtraBold", 78, INK, clamp(p), True, "mm", clamp(p, 0, 1.06))
    pa = ease_out(prog(t, 0.2, 0.5)); pb = ease_out(prog(t, 0.4, 0.5))
    store_card(f, 520, 620, "old-store", "your current shop", (100, 116, 139), pa)
    store_card(f, 1400, 620, "new-store", "your new shop", ORANGE, pb, t > 2.3)
    m = ease_in_out(prog(t, 0.8, 1.4))
    if 0.7 < t < 2.4:
        d = ImageDraw.Draw(f)
        for k in range(24):
            q = k / 24
            if q > m: break
            xx = lerp(760, 1160, q); yy = 620 - math.sin(q * math.pi) * 220
            d.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), fill=ORANGE + (200,))
        place(f, zip_icon(96), lerp(760, 1160, m), 620 - math.sin(m * math.pi) * 220, 1, 1, "mm")
    return f


TRUST = [("Full order history", "Every order, not just 60 days", "∞"), ("AES-256 encryption", "At rest and in transit", "🔒"), ("Only your store", "can open your backups", "✓")]


def s_trust(t, D):
    f = Image.new("RGBA", (W, H))
    ps = prog(t, 0.0, 0.6)
    if ps > 0:
        g = Image.new("RGBA", (700, 700), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((150, 150, 550, 550), fill=ORANGE + (80,))
        place(f, g.filter(ImageFilter.GaussianBlur(80)), W / 2, 300, clamp(ps), 1, "mm")
        place(f, big_shield(250), W / 2, 300, clamp(ps * 2), back_out(ps), "mm")
    sts = [0.6, 2.0, 3.3]
    for i, (a, b, _) in enumerate(TRUST):
        q = back_out(prog(t, sts[i], 0.45)) if t > sts[i] else 0
        if q <= 0: continue
        x = W / 2 - 560 + i * 560
        place(f, rounded(500, 210, 30, NAVY2 + (255,), (64, 74, 112, 255), 2), x, 720, clamp(q), clamp(q, 0, 1.06), "mm")
        place(f, check_icon(52, ORANGE), x - 190, 690, clamp(q), 1, "mm")
        T(f, a, x - 150, 668, "Bold", 36, WHITE, clamp(q), True)
        T(f, b, x - 215, 750, "Medium", 26, (203, 213, 225), clamp(q), False)
    return f


def price_card(f, x, y, a, title, price, per, lines, hi=False, ang=0):
    w, h = 560, 600
    im, pad = card(w, h, 32, WHITE, True, ORANGE if hi else None)
    im = im.copy(); d = ImageDraw.Draw(im)
    l, tp = pad + 50, pad + 44
    d.text((l, tp), title, font=font("SemiBold", 32), fill=MUTED)
    d.text((l, tp + 50), price, font=font("ExtraBold", 84, True), fill=INK)
    if per:
        pw_ = font("ExtraBold", 84, True).getlength(price)
        d.text((l + pw_ + 14, tp + 100), per, font=font("Medium", 28), fill=MUTED)
    if hi:
        d.rounded_rectangle((pad + w - 230, tp - 6, pad + w - 40, tp + 42), 24, fill=ORANGE)
        d.text((pad + w - 135, tp + 18), "Most value", font=font("Bold", 24), fill=WHITE, anchor="mm")
    for i, ln in enumerate(lines):
        yy = tp + 220 + i * 66
        im.alpha_composite(check_icon(34, ORANGE if hi else GREEN), (l, yy))
        d.text((l + 52, yy + 2), ln, font=font("Medium", 30), fill=INK)
    place(f, tilt(im, ang), x, y, a, 1, "mm")


def s_price(t, D):
    f = Image.new("RGBA", (W, H))
    p = ease_out(prog(t, 0.0, 0.5))
    T(f, "Start free. Grow with Pro.", W / 2, 150 + 20 * (1 - p), "ExtraBold", 78, INK, p, True, "mm")
    pa = ease_out(prog(t, 0.2, 0.6)); pb = ease_out(prog(t, 2.0, 0.6))
    price_card(f, W / 2 - 320, 610 + 60 * (1 - pa), pa, "Free", "$0", "", ["1 GB backup storage / month", "Monthly automatic backups", "All 25 data types", "Download & restore"], False, 25 * (1 - pa))
    price_card(f, W / 2 + 320, 610 + 60 * (1 - pb), pb, "Pro", "$14.99", "/ month", ["Unlimited backup storage", "Daily automatic backups", "Copy to another store", "Priority support"], True, -25 * (1 - pb))
    return f


QUERY = "backup app for my shopify store"


def s_cta(t, D):
    f = Image.new("RGBA", (W, H))
    # phase 1: search bar typing (Loox-style), 0 - 1.9s
    p1_out = ease_in_out(prog(t, 1.9, 0.4))
    if p1_out < 1:
        pa = ease_out(prog(t, 0.0, 0.4)) * (1 - p1_out)
        place(f, rounded(1100, 120, 60, WHITE + (255,)), W / 2, 450, pa, 1, "mm")
        n = int(len(QUERY) * clamp((t - 0.25) / 1.1))
        txt = QUERY[:n] + ("|" if int(t * 4) % 2 == 0 else "")
        T(f, txt or "|", W / 2 - 480, 450 - 24, "Medium", 44, INK, pa, False)
        pr = back_out(prog(t, 1.35, 0.35)) if t > 1.35 else 0
        if pr > 0:
            place(f, rounded(1100, 150, 30, WHITE + (255,)), W / 2, 620, clamp(pr) * (1 - p1_out), 1, "mm")
            place(f, logo_tile(96), W / 2 - 470, 620, clamp(pr) * (1 - p1_out), 1, "mm")
            T(f, "Sbit: Store Backup & Restore", W / 2 - 400, 585, "Bold", 38, INK, clamp(pr) * (1 - p1_out), False)
            T(f, "Backup everything. Restore anytime.", W / 2 - 400, 635, "Medium", 28, MUTED, clamp(pr) * (1 - p1_out), False)
    # phase 2: lockup
    pl = ease_out(prog(t, 2.1, 0.6))
    if pl > 0:
        place(f, logo_tile(300), W / 2, 300, pl, lerp(0.7, 1, back_out(prog(t, 2.1, 0.6))), "mm")
        T(f, "Sbit: Store Backup & Restore", W / 2, 520, "ExtraBold", 72, WHITE, pl, True, "mm")
        T(f, "Backup Everything. Restore Anytime.", W / 2, 600, "SemiBold", 40, NAVY, prog(t, 2.5, 0.5), True, "mm")
        pb = back_out(prog(t, 2.9, 0.45)) if t > 2.9 else 0
        if pb > 0:
            pulse = 1 + 0.03 * math.sin((t - 3.3) * 5) * (t > 3.3)
            place(f, rounded(840, 112, 56, NAVY + (255,)), W / 2, 760, clamp(pb), clamp(pb, 0, 1.1) * pulse, "mm")
            T(f, "Install free on the Shopify App Store", W / 2, 760, "Bold", 38, WHITE, clamp(pb), False, "mm", clamp(pb, 0, 1.1) * pulse)
        T(f, "by Stonebit Infotech", W / 2, 880, "Medium", 30, (255, 237, 213), prog(t, 3.4, 0.5), False, "mm")
    return f


SHOTS = [("h1", s_h1, CREAM), ("h2", s_h2, NAVY), ("h3", s_h3, PEACH), ("h4", s_h4, NAVY), ("brand", s_brand, ORANGE),
         ("all", s_all, CREAM), ("zip", s_zip, MINT), ("live", s_live, CREAM), ("auto", s_auto, NAVY),
         ("restore", s_restore, PEACH), ("move", s_move, CREAM), ("trust", s_trust, NAVY), ("price", s_price, MINT),
         ("cta", s_cta, ORANGE)]
PAD = {"h1": 0.5, "h2": 0.5, "h3": 0.45, "h4": 0.55, "brand": 1.1, "all": 0.45, "zip": 0.6, "live": 0.6, "auto": 0.6,
       "restore": 0.6, "move": 0.6, "trust": 0.6, "price": 0.6, "cta": 2.3}
LEAD = 0.25
WIPE = 0.38
ORIGINS = [(W / 2, H / 2), (W / 2, H), (0, 0), (W, H), (W / 2, 420), (0, H), (W, 0), (0, H / 2), (W, H / 2),
           (W / 2, 0), (0, 0), (W / 2, H), (W, 0), (W / 2, H / 2)]


def plan():
    meta = {m["name"]: m["dur"] for m in json.load(open("/tmp/sbit_v2/vo.json"))}
    return [(n, round(LEAD + meta[n] + PAD[n], 2)) for n, _, _ in SHOTS]


@lru_cache(None)
def solid(c):
    return Image.new("RGBA", (W, H), c + (255,))


def frame(idx, t, D):
    name, fn, col = SHOTS[idx]
    prev = SHOTS[idx - 1][2] if idx > 0 else col
    bg = solid(col)
    if t < WIPE and idx > 0 and prev != col:
        q = ease_in_out(t / WIPE)
        ox, oy = ORIGINS[idx]
        r = q * math.hypot(W, H)
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse((ox - r, oy - r, ox + r, oy + r), fill=255)
        bg = Image.composite(solid(col), solid(prev), mask)
    layer = fn(t, D)
    out = Image.alpha_composite(bg, layer)
    if idx == len(SHOTS) - 1 and t > D - 0.5:
        out = Image.blend(out, solid(ORANGE), clamp((t - (D - 0.5)) / 0.5) * 0)  # hold final frame
    return out.convert("RGB")


def render_shot(idx, D):
    name = SHOTS[idx][0]
    tmp, final = f"{OUT}/{idx:02d}_{name}.tmp.mp4", f"{OUT}/{idx:02d}_{name}.mp4"
    n = int(round(D * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(idx, i / FPS, D).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, final)
    print("rendered", name, D, flush=True)


if __name__ == "__main__":
    pl = plan()
    names = [n for n, _, _ in SHOTS]
    if sys.argv[1] == "stills":
        for spec in sys.argv[2:]:
            n, t = spec.split("@"); i = names.index(n)
            frame(i, float(t), pl[i][1]).save(f"/tmp/sbit_v2/st_{n}_{t}.jpg", quality=88)
    else:
        for n in sys.argv[2:]:
            i = names.index(n); render_shot(i, pl[i][1])

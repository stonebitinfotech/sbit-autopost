import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os as _os
FR = _os.environ.get("SBIT_FONTS", "/usr/share/fonts")
HERE = _os.path.dirname(_os.path.abspath(__file__))
"""Sbit intro video renderer: draws each scene with PIL and pipes frames to ffmpeg."""
import json, math, os, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
FD = FR + "/opentype/inter/"
OUT = "/tmp/sbit_video/scenes"
os.makedirs(OUT, exist_ok=True)

# ---------- palette ----------
BG1, BG2 = (10, 14, 30), (19, 27, 54)
ORANGE = (255, 106, 43)
ORANGE_SOFT = (255, 160, 110)
GREEN = (34, 197, 94)
RED = (239, 68, 68)
WHITE = (255, 255, 255)
INK = (15, 23, 42)
MUTED = (148, 163, 184)
CARD_LINE = (226, 232, 240)
PANEL = (30, 41, 74)


@lru_cache(None)
def font(weight, size, display=False):
    name = ("InterDisplay-" if display else "Inter-") + weight + ".otf"
    return ImageFont.truetype(FD + name, size)


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def prog(t, start, dur):
    return clamp((t - start) / dur)

def ease_out(x):
    return 1 - (1 - x) ** 3

def ease_in_out(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2

def back_out(x, s=1.70158):
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2

def lerp(a, b, x):
    return a + (b - a) * x


# ---------- cached element builders ----------
@lru_cache(None)
def background():
    img = Image.new("RGB", (W, H), BG1)
    px = img.load()
    for y in range(H):
        for x in range(0, W, 4):
            # diagonal gradient + soft orange glow top-right
            g = (x / W * 0.55 + y / H * 0.45)
            r = lerp(BG1[0], BG2[0], g); gg = lerp(BG1[1], BG2[1], g); b = lerp(BG1[2], BG2[2], g)
            d = math.hypot(x - 1600, y - 120) / 900
            glow = max(0, 1 - d) ** 2 * 0.18
            col = (int(r + (ORANGE[0] - r) * glow), int(gg + (ORANGE[1] - gg) * glow), int(b + (ORANGE[2] - b) * glow))
            for k in range(4):
                if x + k < W:
                    px[x + k, y] = col
    # faint grid dots
    d = ImageDraw.Draw(img)
    for y in range(60, H, 60):
        for x in range(60, W, 60):
            d.point((x, y), fill=(40, 52, 88))
    return img


@lru_cache(None)
def text_img(text, weight, size, color, display=False):
    f = font(weight, size, display)
    bbox = f.getbbox(text)
    w, h = bbox[2] + 4, f.getmetrics()[0] + f.getmetrics()[1] + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), text, font=f, fill=color)
    return im


def rounded(w, h, r, fill, outline=None, width=2):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=outline, width=width)
    return im


@lru_cache(None)
def card(w, h, r=24, fill=WHITE, shadow=True, outline=None):
    pad = 40 if shadow else 0
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), r, fill=(0, 0, 0, 120))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(22)))
    im.alpha_composite(rounded(w, h, r, fill + (255,) if len(fill) == 3 else fill, outline), (pad, pad))
    return im, pad


def place(base, im, x, y, alpha=1.0, scale=1.0, anchor="lt"):
    """Composite RGBA im onto RGBA base. anchor 'lt' top-left or 'mm' centre."""
    if alpha <= 0.002:
        return
    if abs(scale - 1) > 0.001:
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im = im.resize((nw, nh), Image.BICUBIC)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    if anchor == "mm":
        x, y = x - im.width / 2, y - im.height / 2
    base.alpha_composite(im, (int(round(x)), int(round(y))))


def place_card(base, w, h, x, y, alpha=1, scale=1, r=24, fill=WHITE, shadow=True, anchor="lt", outline=None):
    im, pad = card(w, h, r, fill, shadow, outline)
    if anchor == "lt":
        # keep visual top-left at x,y; scale about centre
        cx, cy = x + w / 2, y + h / 2
        place(base, im, cx, cy, alpha, scale, "mm")
    else:
        place(base, im, x, y, alpha, scale, "mm")


def T(base, text, x, y, weight="SemiBold", size=40, color=WHITE, alpha=1, display=False, anchor="lt", scale=1):
    place(base, text_img(text, weight, size, color, display), x, y, alpha, scale, anchor)


def slide_in(t, start, dur=0.6, dist=40):
    p = ease_out(prog(t, start, dur))
    return p, (1 - p) * dist


@lru_cache(None)
def logo(size):
    """Simple Sbit mark: orange rounded square with a white 'S' arc + dot."""
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, s - 1, s - 1), int(s * 0.24), fill=ORANGE)
    f = font("ExtraBold", int(s * 0.62), True)
    bb = f.getbbox("S")
    d.text(((s - (bb[2] - bb[0])) / 2 - bb[0], (s - (bb[3] - bb[1])) / 2 - bb[1]), "S", font=f, fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def check_icon(size, color=GREEN, tick=WHITE):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=color)
    d.line([(s * .28, s * .52), (s * .44, s * .68), (s * .73, s * .35)], fill=tick, width=int(s * .1), joint="curve")
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def checkbox(size, on):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if on:
        d.rounded_rectangle((0, 0, s - 1, s - 1), int(s * .22), fill=INK)
        d.line([(s * .24, s * .52), (s * .43, s * .7), (s * .78, s * .3)], fill=WHITE, width=int(s * .12), joint="curve")
    else:
        d.rounded_rectangle((0, 0, s - 1, s - 1), int(s * .22), fill=WHITE, outline=(148, 163, 184), width=int(s * .08))
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def zip_icon(size):
    s = size * 4
    im = Image.new("RGBA", (s, int(s * 1.25)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    h = int(s * 1.25)
    d.rounded_rectangle((0, 0, s - 1, h - 1), int(s * .14), fill=(255, 237, 226), outline=ORANGE, width=int(s * .05))
    for i in range(6):
        y = int(h * .1 + i * h * .07)
        x = int(s * .45) if i % 2 == 0 else int(s * .55)
        d.rectangle((x - s * .05, y, x + s * .05, y + h * .05), fill=ORANGE)
    d.rounded_rectangle((s * .38, h * .55, s * .62, h * .72), int(s * .03), fill=ORANGE)
    f = font("ExtraBold", int(s * .2))
    d.text((s * .5, h * .86), "ZIP", font=f, fill=ORANGE, anchor="mm")
    return im.resize((size, int(size * 1.25)), Image.LANCZOS)


@lru_cache(None)
def shield(size):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(s * .5, s * .03), (s * .9, s * .18), (s * .86, s * .58), (s * .5, s * .97), (s * .14, s * .58), (s * .1, s * .18)]
    d.polygon(pts, fill=ORANGE)
    # lock
    d.rounded_rectangle((s * .34, s * .44, s * .66, s * .7), int(s * .04), fill=WHITE)
    d.arc((s * .39, s * .28, s * .61, s * .56), 180, 360, fill=WHITE, width=int(s * .05))
    d.ellipse((s * .47, s * .52, s * .53, s * .58), fill=ORANGE)
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def store_icon(size, color):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * .12, s * .38, s * .88, s * .92), int(s * .06), fill=color)
    d.polygon([(s * .06, s * .4), (s * .2, s * .1), (s * .8, s * .1), (s * .94, s * .4)], fill=color)
    d.rounded_rectangle((s * .4, s * .6, s * .6, s * .92), int(s * .03), fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)


def cursor(base, x, y, pressed=False):
    s = 34
    im = Image.new("RGBA", (s * 4, s * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0, 0), (0, 120), (32, 92), (56, 136), (76, 126), (52, 84), (96, 84)]
    d.polygon(pts, fill=INK, outline=WHITE)
    d.line(pts + [pts[0]], fill=WHITE, width=8)
    im = im.resize((s, s), Image.LANCZOS)
    if pressed:
        ring = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((4, 4, 76, 76), outline=ORANGE + (200,), width=5)
        place(base, ring, x, y, 1, 1, "mm")
    place(base, im, x - 2, y - 2)


# ---------- product thumbnails (abstract, no real images) ----------
@lru_cache(None)
def product_card(i, broken=False):
    w, h = 300, 380
    im, pad = card(w, h, 22, WHITE)
    im = im.copy()
    d = ImageDraw.Draw(im)
    colors = [(255, 214, 186), (199, 226, 255), (213, 245, 222)]
    names = ["Cotton Kurta", "Masala Chai", "Silver Ring"]
    prices = ["Rs 899", "Rs 249", "Rs 1,499"]
    x0, y0 = pad + 20, pad + 20
    if broken:
        d.rounded_rectangle((x0, y0, x0 + 260, y0 + 220), 14, fill=(241, 245, 249), outline=(203, 213, 225), width=3)
        d.line((x0 + 90, y0 + 70, x0 + 170, y0 + 150), fill=RED, width=10)
        d.line((x0 + 170, y0 + 70, x0 + 90, y0 + 150), fill=RED, width=10)
        d.rounded_rectangle((x0, y0 + 245, x0 + 200, y0 + 270), 8, fill=(226, 232, 240))
        d.rounded_rectangle((x0, y0 + 290, x0 + 110, y0 + 315), 8, fill=(226, 232, 240))
    else:
        d.rounded_rectangle((x0, y0, x0 + 260, y0 + 220), 14, fill=colors[i])
        d.ellipse((x0 + 85, y0 + 65, x0 + 175, y0 + 155), fill=tuple(int(c * .82) for c in colors[i]))
        d.text((x0, y0 + 240), names[i], font=font("SemiBold", 30), fill=INK)
        d.text((x0, y0 + 285), prices[i], font=font("Medium", 28), fill=MUTED)
    return im, pad


# ================= SCENES =================
def s_hook(t, D):
    f = Image.new("RGBA", (W, H))
    # headline lines
    lines = [("One bad CSV import.", 0.2, WHITE), ("One broken app update.", 1.55, WHITE), ("Product data: gone.", 3.4, RED)]
    for k, (txt, st, col) in enumerate(lines):
        p, dy = slide_in(t, st, 0.55, 30)
        T(f, txt, 150, 300 + k * 110 + dy, "Bold", 78, col, p, True)
    # product cards on the right, break at ~3.3s
    broken_t = 3.3
    for i in range(3):
        p, dy = slide_in(t, 0.4 + i * 0.15, 0.7, 60)
        x = 1060 + i * 240
        y = 330 + (i % 2) * 40 + dy
        shake = 0
        if t > broken_t:
            q = prog(t, broken_t + i * 0.12, 0.5)
            shake = math.sin(q * 30) * 10 * (1 - q)
            im, pad = product_card(i, broken=q > 0.25)
        else:
            im, pad = product_card(i)
        place(f, im, x - pad + shake, y - pad, p)
    # import pill
    p, dy = slide_in(t, 1.0, 0.5, 20)
    pill = rounded(400, 64, 32, (255, 255, 255, 235))
    place(f, pill, 1170, 210 + dy, p * (1 - prog(t, 3.1, 0.3)))
    T(f, "products.csv  ·  importing…", 1200, 228 + dy, "SemiBold", 24, INK, p * (1 - prog(t, 3.1, 0.3)))
    # warning badge
    p = back_out(prog(t, 3.9, 0.5)) if t > 3.9 else 0
    if p > 0:
        badge = rounded(430, 70, 35, RED + (255,))
        place(f, badge, 1300, 815, clamp(p), clamp(p, 0, 1.2), "mm")
        T(f, "3 products failed to load", 1300, 815, "Bold", 26, WHITE, clamp(p), anchor="mm", scale=clamp(p, 0, 1.2))
    return f


def s_problem(t, D):
    f = Image.new("RGBA", (W, H))
    p, dy = slide_in(t, 0.2, 0.6, 30)
    T(f, "Shopify keeps your store running.", W / 2, 420 + dy, "Bold", 70, WHITE, p, True, "mm")
    p2, dy2 = slide_in(t, 1.9, 0.6, 30)
    T(f, "Backing up your data is up to you.", W / 2, 540 + dy2, "Bold", 70, ORANGE, p2, True, "mm")
    # underline sweep
    q = ease_in_out(prog(t, 2.6, 0.7))
    if q > 0:
        line = rounded(int(1120 * q) + 2, 10, 5, ORANGE + (255,))
        place(f, line, W / 2 - 560, 600)
    return f


def s_brand(t, D):
    f = Image.new("RGBA", (W, H))
    p = prog(t, 0.1, 0.7)
    s = back_out(p) if p > 0 else 0
    # glow
    if p > 0:
        g = Image.new("RGBA", (700, 700), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((150, 150, 550, 550), fill=ORANGE + (90,))
        place(f, g.filter(ImageFilter.GaussianBlur(80)), W / 2 - 330, 470, clamp(p), 1, "mm")
    place(f, logo(220), W / 2 - 330, 470, clamp(p), max(0.01, s), "mm")
    pw, dx = slide_in(t, 0.45, 0.6, 40)
    T(f, "Sbit", W / 2 - 170 + dx, 345, "ExtraBold", 150, WHITE, pw, True)
    pt, dx2 = slide_in(t, 0.8, 0.6, 40)
    T(f, "Store Backup & Restore", W / 2 - 165 + dx2, 535, "Medium", 52, ORANGE_SOFT, pt, True)
    pf, _ = slide_in(t, 1.3, 0.6, 0)
    T(f, "for Shopify", W / 2 - 165, 610, "Medium", 34, MUTED, pf)
    return f


CHIPS = ["Products", "Collections", "Customers", "Order history", "Metafields", "Metaobjects",
         "Files", "Pages", "Blog posts", "Menus", "URL redirects", "Discounts", "Themes", "Markets", "+ 11 more"]


def s_backup(t, D):
    f = Image.new("RGBA", (W, H))
    p, dy = slide_in(t, 0.1, 0.6, 30)
    T(f, "25 kinds of store data.", 140, 360 + dy, "Bold", 74, WHITE, p, True)
    p2, dy2 = slide_in(t, 0.5, 0.6, 30)
    T(f, "One secure ZIP.", 140, 455 + dy2, "Bold", 74, ORANGE, p2, True)
    p3, _ = slide_in(t, 1.0, 0.6, 0)
    T(f, "Products, orders with full history, customers,", 140, 580, "Medium", 32, MUTED, p3)
    T(f, "metafields, metaobjects, files and more.", 140, 625, "Medium", 32, MUTED, p3)

    zip_cx, zip_cy = 1420, 560
    fly_start = 7.2
    cols = 3
    for i, name in enumerate(CHIPS):
        r, c = divmod(i, cols)
        x0, y0 = 1010 + c * 300, 230 + r * 120
        appear = 1.2 + i * 0.33
        pa = ease_out(prog(t, appear, 0.45))
        fly = ease_in_out(prog(t, fly_start + i * 0.05, 0.9))
        im = chip_img(name)
        cx = lerp(x0 + im.width / 2, zip_cx, fly)
        cy = lerp(y0 + im.height / 2 + (1 - pa) * 20, zip_cy, fly)
        place(f, im, cx, cy, pa * (1 - fly ** 3), lerp(1, 0.25, fly), "mm")
    # zip card appears as chips land
    pz = prog(t, fly_start + 0.5, 0.6)
    if pz > 0:
        s = back_out(pz)
        place_card(f, 420, 300, zip_cx, zip_cy, clamp(pz), s, 28, WHITE, True, "mm")
        if pz > 0.5:
            a = prog(t, fly_start + 0.8, 0.4)
            place(f, zip_icon(110), zip_cx, zip_cy - 45, a, 1, "mm")
            T(f, "store-backup.zip", zip_cx, zip_cy + 60, "Bold", 32, INK, a, anchor="mm")
            T(f, "25 resources · ready", zip_cx, zip_cy + 102, "Medium", 24, MUTED, a, anchor="mm")
        pc = back_out(prog(t, fly_start + 1.6, 0.45)) if t > fly_start + 1.6 else 0
        if pc > 0:
            place(f, check_icon(64), zip_cx + 175, zip_cy - 125, clamp(pc), pc, "mm")
    return f


@lru_cache(None)
def chip_img(name):
    f = font("SemiBold", 26)
    w = int(f.getlength(name)) + 56
    im = rounded(w, 64, 32, (255, 255, 255, 240))
    d = ImageDraw.Draw(im)
    d.ellipse((18, 26, 30, 38), fill=ORANGE)
    d.text((40, 32), name, font=f, fill=INK, anchor="lm")
    return im


ROWS = [("Products", "90 items"), ("Collections", "18 items"), ("Orders", "29 items"), ("Customers", "7 items"), ("Files", "375 items")]


def s_schedule(t, D):
    f = Image.new("RGBA", (W, H))
    # panel
    pp = ease_out(prog(t, 0.0, 0.6))
    px, py, pw, ph = 760, 170 + (1 - pp) * 40, 1000, 720
    place_card(f, pw, ph, px, py, pp, 1, 28, WHITE)
    if pp > 0.2:
        a = pp
        T(f, "Export progress", px + 50, py + 45, "Bold", 36, INK, a)
        # progress bar
        total = ease_in_out(prog(t, 0.6, 4.2))
        place(f, rounded(900, 16, 8, (241, 245, 249, 255)), px + 50, py + 115, a)
        if total > 0:
            place(f, rounded(max(16, int(900 * total)), 16, 8, ORANGE + (255,)), px + 50, py + 115, a)
        T(f, f"{int(total * 100)}%  ·  Exported {int(total * 25)} of 25 resources", px + 50, py + 150, "Medium", 24, MUTED, a)
        for i, (name, cnt) in enumerate(ROWS):
            ry = py + 220 + i * 92
            place(f, rounded(900, 1, 0, CARD_LINE + (255,)), px + 50, ry - 12, a)
            T(f, name, px + 70, ry + 8, "SemiBold", 30, INK, a)
            T(f, cnt, px + 70, ry + 46, "Medium", 22, MUTED, a)
            start = 0.8 + i * 0.75
            if t < start:
                lbl, col, fg = "Pending", (241, 245, 249), MUTED
            elif t < start + 0.6:
                lbl, col, fg = "Processing…", (255, 237, 226), ORANGE
            else:
                lbl, col, fg = "Done", (220, 252, 231), (22, 163, 74)
            fw = int(font("SemiBold", 24).getlength(lbl)) + 36
            place(f, rounded(fw, 44, 22, col + (255,)), px + 950 - fw, ry + 12, a)
            T(f, lbl, px + 950 - fw / 2, ry + 34, "SemiBold", 24, fg, a, anchor="mm")
    # left: schedule toggle card
    p2, dy = slide_in(t, 0.5, 0.6, 30)
    T(f, "One click.", 150, 330 + dy, "Bold", 70, WHITE, p2, True)
    T(f, "Or fully automatic.", 150, 420 + dy, "Bold", 70, ORANGE, p2, True)
    p3, dy3 = slide_in(t, 1.4, 0.6, 30)
    place_card(f, 470, 120, 150, 560 + dy3, p3, 1, 22, (30, 41, 74), False)
    T(f, "Automatic backups", 185, 585 + dy3, "SemiBold", 28, WHITE, p3)
    T(f, "On a schedule you choose", 185, 627 + dy3, "Medium", 22, MUTED, p3)
    on = prog(t, 2.2, 0.3)
    tx, ty = 520, 600 + dy3
    place(f, rounded(76, 42, 21, (int(lerp(71, ORANGE[0], on)), int(lerp(85, ORANGE[1], on)), int(lerp(105, ORANGE[2], on)), 255)), tx, ty, p3)
    place(f, rounded(34, 34, 17, (255, 255, 255, 255)), tx + 4 + 34 * ease_out(on), ty + 4, p3)
    return f


RESTORE_ITEMS = [("Products (90)", True), ("Collections (18)", True), ("Pages (8)", True), ("Menus (28)", True),
                 ("Metaobjects (3)", True), ("Orders (29)", False)]


def s_restore(t, D):
    f = Image.new("RGBA", (W, H))
    p, dy = slide_in(t, 0.1, 0.6, 30)
    T(f, "Something broke?", 150, 360 + dy, "Bold", 70, WHITE, p, True)
    T(f, "Bring back only", 150, 450 + dy, "Bold", 70, ORANGE, p, True)
    T(f, "what you need.", 150, 540 + dy, "Bold", 70, ORANGE, p, True)
    pm = ease_out(prog(t, 0.3, 0.6))
    mx, my, mw, mh = 900, 170 + (1 - pm) * 40, 860, 740
    place_card(f, mw, mh, mx, my, pm, 1, 28, WHITE)
    a = pm
    T(f, "Restore this backup?", mx + 50, my + 45, "Bold", 36, INK, a)
    T(f, "Choose what to bring back. Unticked items stay as they are.", mx + 50, my + 100, "Medium", 22, MUTED, a)
    for i, (name, on_final) in enumerate(RESTORE_ITEMS):
        ry = my + 160 + i * 72
        tick_t = 1.0 + i * 0.35
        on = on_final and t > tick_t
        place(f, checkbox(34, on), mx + 55, ry + 8, a)
        T(f, name, mx + 110, ry + 6, "SemiBold", 28, INK if on_final else MUTED, a)
    # button
    bx, by = mx + mw - 300, my + mh - 110
    press = prog(t, 3.5, 0.15) * (1 - prog(t, 3.65, 0.15))
    place(f, rounded(250, 66, 33, INK + (255,)), bx + 125, by + 33, a, 1 - 0.05 * press, "mm")
    T(f, "Restore now", bx + 125, by + 33, "Bold", 26, WHITE, a, anchor="mm")
    # cursor path
    if t > 2.6:
        q = ease_in_out(prog(t, 2.6, 0.9))
        cx, cy = lerp(mx + 300, bx + 150, q), lerp(my + 520, by + 40, q)
        cursor(f, cx, cy, 3.45 < t < 3.9)
    # toast
    pt = back_out(prog(t, 3.9, 0.45)) if t > 3.9 else 0
    if pt > 0:
        tw = 470
        place(f, rounded(tw, 80, 40, (22, 163, 74, 255)), mx + mw / 2, my + mh + 70, clamp(pt), clamp(pt, 0, 1.15), "mm")
        place(f, check_icon(40, (255, 255, 255), (22, 163, 74)), mx + mw / 2 - 180, my + mh + 70, clamp(pt), 1, "mm")
        T(f, "Restore complete", mx + mw / 2 + 20, my + mh + 70, "Bold", 30, WHITE, clamp(pt), anchor="mm")
    return f


def store_card(f, x, y, label, sub, color, a, done=False):
    place_card(f, 420, 300, x, y, a, 1, 28, WHITE, True, "mm")
    place(f, store_icon(96, color), x, y - 55, a, 1, "mm")
    T(f, label, x, y + 40, "Bold", 30, INK, a, anchor="mm")
    T(f, sub, x, y + 85, "Medium", 22, MUTED, a, anchor="mm")
    if done:
        place(f, check_icon(56), x + 170, y - 115, a, 1, "mm")


def s_move(t, D):
    f = Image.new("RGBA", (W, H))
    p, dy = slide_in(t, 0.1, 0.6, 30)
    T(f, "New store? Move your data across.", W / 2, 230 + dy, "Bold", 66, WHITE, p, True, "mm")
    pa = ease_out(prog(t, 0.4, 0.6))
    pb = ease_out(prog(t, 0.7, 0.6))
    store_card(f, 560, 600, "old-store", "your current shop", (100, 116, 139), pa)
    done = t > 3.1
    store_card(f, 1360, 600, "new-store", "your new shop", ORANGE, pb, done)
    # dashed arrow
    q = prog(t, 1.0, 0.5)
    d = ImageDraw.Draw(f)
    for xx in range(790, int(lerp(790, 1120, q)), 26):
        d.line((xx, 600, xx + 14, 600), fill=(148, 163, 184, 255), width=5)
    if q >= 1:
        d.polygon([(1120, 586), (1142, 600), (1120, 614)], fill=(148, 163, 184, 255))
    # zip traveling
    m = ease_in_out(prog(t, 1.5, 1.4))
    if t > 1.4:
        place(f, zip_icon(70), lerp(800, 1130, m), 600 - math.sin(m * math.pi) * 90, clamp((t - 1.4) * 4) * (1 - prog(t, 2.9, 0.2)), 1, "mm")
    pc = prog(t, 3.2, 0.4)
    T(f, "Same backup file · works with any Shopify store you manage", W / 2, 860, "Medium", 28, MUTED, pc, anchor="mm")
    return f


def s_secure(t, D):
    f = Image.new("RGBA", (W, H))
    ps = prog(t, 0.1, 0.7)
    if ps > 0:
        g = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((120, 120, 480, 480), fill=ORANGE + (70,))
        place(f, g.filter(ImageFilter.GaussianBlur(70)), W / 2, 380, clamp(ps), 1, "mm")
        place(f, shield(260), W / 2, 380, clamp(ps), back_out(ps), "mm")
    p, dy = slide_in(t, 0.7, 0.6, 30)
    T(f, "Encrypted. Private. Yours.", W / 2, 600 + dy, "Bold", 70, WHITE, p, True, "mm")
    pills = ["AES-256 encryption at rest", "HTTPS transfers", "Only your store can open it"]
    widths = [int(font("SemiBold", 28).getlength(x)) + 100 for x in pills]
    total = sum(widths) + 40 * 2
    x = W / 2 - total / 2
    for i, (txt, w) in enumerate(zip(pills, widths)):
        pa, dy2 = slide_in(t, 1.6 + i * 0.4, 0.5, 20)
        place(f, rounded(w, 76, 38, PANEL + (255,), (60, 76, 120), 2), x, 730 + dy2, pa)
        place(f, check_icon(34), x + 42, 768 + dy2, pa, 1, "mm")
        ti = text_img(txt, "SemiBold", 28, WHITE)
        place(f, ti, x + 70, 768 + dy2 - ti.height / 2 + 2, pa)
        x += w + 40
    return f


def price_card(f, x, y, a, s, title, price, per, lines, highlight=False):
    w, h = 520, 520
    place_card(f, w, h, x, y, a, s, 30, WHITE, True, "mm", ORANGE if highlight else None)
    l, tp = x - w / 2 * s + 50, y - h / 2 * s
    T(f, title, l, tp + 45, "SemiBold", 30, MUTED, a)
    T(f, price, l, tp + 95, "ExtraBold", 72, INK, a, True)
    if per:
        pwid = text_img(price, "ExtraBold", 72, INK, True).width
        T(f, per, l + pwid + 10, tp + 135, "Medium", 26, MUTED, a)
    for i, ln in enumerate(lines):
        place(f, check_icon(30, ORANGE if highlight else GREEN), l + 15, tp + 262 + i * 62, a, 1, "mm")
        T(f, ln, l + 45, tp + 245 + i * 62, "Medium", 28, INK, a)
    if highlight:
        place(f, rounded(170, 44, 22, ORANGE + (255,)), x + w / 2 * s - 130, tp + 50, a, 1, "mm")
        T(f, "Most value", x + w / 2 * s - 130, tp + 50, "Bold", 22, WHITE, a, anchor="mm")


def s_cta(t, D):
    f = Image.new("RGBA", (W, H))
    end = 4.4
    out = ease_in_out(prog(t, end, 0.6))
    pa = ease_out(prog(t, 0.1, 0.6)) * (1 - out)
    pb = ease_out(prog(t, 1.4, 0.6)) * (1 - out)
    price_card(f, W / 2 - 300, 520 + (1 - pa) * 40, pa, 1, "Free", "$0", "", ["1 GB backup storage / month", "Monthly automatic backups", "Download and restore"])
    price_card(f, W / 2 + 300, 520 + (1 - pb) * 40, pb, 1, "Pro", "$14.99", "/ month", ["Unlimited backup storage", "Daily automatic backups", "Copy to another store"], True)
    # final lockup
    pl = ease_out(prog(t, end + 0.3, 0.7))
    if pl > 0:
        place(f, logo(150), W / 2 - 260, 400, pl, lerp(0.8, 1, pl), "mm")
        T(f, "Sbit", W / 2 - 150, 330, "ExtraBold", 110, WHITE, pl, True)
        T(f, "Store Backup & Restore", W / 2 - 145, 470, "Medium", 40, ORANGE_SOFT, pl, True)
        pb2 = back_out(prog(t, end + 0.9, 0.5)) if t > end + 0.9 else 0
        if pb2 > 0:
            place(f, rounded(760, 100, 50, ORANGE + (255,)), W / 2, 680, clamp(pb2), clamp(pb2, 0, 1.1), "mm")
            T(f, "Install free on the Shopify App Store", W / 2, 680, "Bold", 34, WHITE, clamp(pb2), anchor="mm", scale=clamp(pb2, 0, 1.1))
        T(f, "by Stonebit Infotech", W / 2, 800, "Medium", 28, MUTED, prog(t, end + 1.3, 0.5), anchor="mm")
    return f


SCENES = {"hook": s_hook, "problem": s_problem, "brand": s_brand, "backup": s_backup, "schedule": s_schedule,
          "restore": s_restore, "move": s_move, "secure": s_secure, "cta": s_cta}
PAD = {"hook": 1.0, "problem": 1.0, "brand": 1.4, "backup": 1.2, "schedule": 1.0, "restore": 1.2, "move": 1.0, "secure": 1.0, "cta": 2.2}
LEAD = 0.35


def scene_plan():
    meta = json.load(open("/tmp/sbit_video/vo.json"))
    return [(m["name"], round(LEAD + m["dur"] + PAD[m["name"]], 2)) for m in meta]


@lru_cache(None)
def bg_rgba():
    return background().convert("RGBA")


def frame(name, t, D):
    bg = bg_rgba()
    layer = SCENES[name](t, D)
    fade = min(clamp(t / 0.3), clamp((D - t) / 0.3))
    out = Image.alpha_composite(bg, layer) if fade >= 0.999 else Image.blend(bg, Image.alpha_composite(bg, layer), fade)
    return out.convert("RGB")


def render_scene(name, D):
    tmp, final = f"{OUT}/{name}.tmp.mp4", f"{OUT}/{name}.mp4"
    n = int(round(D * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(name, i / FPS, D).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, final)
    print("rendered", name, D, flush=True)


if __name__ == "__main__":
    plan = dict(scene_plan())
    if sys.argv[1] == "stills":
        for spec in sys.argv[2:]:
            name, t = spec.split("@")
            frame(name, float(t), plan[name]).save(f"/tmp/sbit_video/still_{name}_{t}.jpg", quality=88)
    else:
        for name in sys.argv[2:]:
            render_scene(name, plan[name])

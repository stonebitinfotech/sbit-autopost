import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os as _os
FR = _os.environ.get("SBIT_FONTS", "/usr/share/fonts")
HERE = _os.path.dirname(_os.path.abspath(__file__))
"""Five Sbit Instagram Reels, 1080x1920 @30fps. Each reel = one feature, own fonts/theme/animation."""
import math, os, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from render import clamp, prog, ease_out, ease_in_out, back_out, lerp, rounded, card, place, check_icon, checkbox, zip_icon, store_icon, cursor
import render2 as V

W, H, FPS = 1080, 1920, 30
OUT = "/tmp/sbit_reels/out"
ORANGE, ORANGE_D, NAVY, INK, MUTED, WHITE, GREEN, RED, LINE = V.ORANGE, V.ORANGE_D, V.NAVY, V.INK, V.MUTED, V.WHITE, V.GREEN, V.RED, V.LINE
GF = FR + "/truetype/google-fonts/"

FONTS = {
    "anton": GF + "ofl/anton/Anton-Regular.ttf",
    "archivo": GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf",
    "poppins": GF + "Poppins-Bold.ttf",
    "poppins_m": GF + "Poppins-Medium.ttf",
    "fira": GF + "ofl/firasans/FiraSans-Black.ttf",
    "fira_m": GF + "ofl/firasans/FiraSans-Medium.ttf",
    "mono": GF + "ofl/anonymouspro/AnonymousPro-Bold.ttf",
    "mont": GF + "ofl/montserrat/Montserrat[wght].ttf",
    "lora_i": GF + "Lora-Italic-Variable.ttf",
    "inter": FR + "/opentype/inter/Inter-SemiBold.otf",
    "inter_b": FR + "/opentype/inter/Inter-Bold.otf",
}


@lru_cache(None)
def F(name, size, wght=None):
    f = ImageFont.truetype(FONTS[name], size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


@lru_cache(None)
def timg(text, fname, size, color, wght=None, stroke=0, stroke_col=(0, 0, 0)):
    f = F(fname, size, wght)
    bb = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (bb[2] - bb[0] + 8 + stroke * 2, bb[3] - bb[1] + 8 + stroke * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0] + stroke, 4 - bb[1] + stroke), text, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_col)
    return im


def TX(base, text, x, y, fname, size, color, a=1, s=1, anchor="mm", wght=None, stroke=0, stroke_col=(0, 0, 0)):
    place(base, timg(text, fname, size, color, wght, stroke, stroke_col), x, y, a, s, anchor)


@lru_cache(None)
def emoji(ch, size):
    f = ImageFont.truetype(FR + "/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


@lru_cache(None)
def solid(c):
    return Image.new("RGBA", (W, H), c + (255,))


@lru_cache(None)
def vgrad(c1, c2):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        q = y / H
        d.line((0, y, W, y), fill=tuple(int(lerp(a, b, q)) for a, b in zip(c1, c2)) + (255,))
    return im


def pop(t, st, dur=0.4):
    return back_out(prog(t, st, dur)) if t > st else 0


def cta(f, t, st, fg=WHITE, sub=(255, 237, 213), btn_bg=NAVY, btn_fg=WHITE, fname="inter_b"):
    """Shared end card (logo + name + store line + 'link in bio')."""
    p = pop(t, st, 0.5)
    if p <= 0: return
    place(f, V.logo_tile(300), W / 2, 700, clamp(p), clamp(p, 0, 1.1), "mm")
    TX(f, "Sbit: Store Backup", W / 2, 960, fname, 70, fg, clamp(prog(t, st + 0.2, 0.4)))
    TX(f, "& Restore", W / 2, 1045, fname, 70, fg, clamp(prog(t, st + 0.2, 0.4)))
    pb = pop(t, st + 0.5, 0.4)
    if pb > 0:
        place(f, rounded(860, 120, 60, btn_bg + (255,)), W / 2, 1210, clamp(pb), clamp(pb, 0, 1.08), "mm")
        TX(f, "Free on the Shopify App Store", W / 2, 1210, "inter_b", 40, btn_fg, clamp(pb), clamp(pb, 0, 1.08))
    TX(f, "Link in bio", W / 2, 1335, "inter", 38, sub, clamp(prog(t, st + 0.9, 0.4)))


# =============== REEL 1 — Restore (Anton, glitch) ===============
def r1(t, D):
    if t < 3.6:
        bg = solid((24, 6, 8))
    elif t < 4.0:
        q = ease_in_out(prog(t, 3.6, 0.4)); m = Image.new("L", (W, H), 0)
        r = q * 2300; ImageDraw.Draw(m).ellipse((W / 2 - r, 900 - r, W / 2 + r, 900 + r), fill=255)
        bg = Image.composite(solid((255, 243, 233)), solid((24, 6, 8)), m)
    elif t < 11.6:
        bg = solid((255, 243, 233))
    else:
        bg = solid(ORANGE)
    f = Image.new("RGBA", (W, H))
    if t < 3.9:
        # hook: POV text with RGB-split glitch
        for k, (line, y, col) in enumerate([("POV:", 420, WHITE), ("YOUR CSV IMPORT", 560, WHITE), ("JUST DELETED", 700, WHITE), ("300 PRODUCTS", 860, RED)]):
            p = pop(t, 0.1 + k * 0.25, 0.3)
            if p <= 0: continue
            g = 10 * math.sin(t * 40 + k) if (t % 0.9) < 0.12 else 0
            if g:
                TX(f, line, W / 2 - g, y, "anton", 150, (0, 255, 255), clamp(p) * 0.7)
                TX(f, line, W / 2 + g, y, "anton", 150, (255, 0, 80), clamp(p) * 0.7)
            TX(f, line, W / 2, y, "anton", 150, col, clamp(p), clamp(p, 0, 1.08))
        pe = pop(t, 1.3, 0.4)
        if pe > 0: place(f, emoji("😱", 170), W / 2, 1080, clamp(pe), clamp(pe, 0, 1.15), "mm")
        # vanishing product grid
        for i in range(6):
            x, y = 230 + (i % 3) * 310, 1350 + (i // 3) * 330
            q = prog(t, 1.7 + i * 0.12, 0.5)
            sh = math.sin(t * 60 + i) * 10 * (1 - q) if t > 1.5 else 0
            place(f, V.mini_product(i, q > 0.3), x + sh, y + 260 * q ** 2, 1 - q * 0.9, 0.95, "mm")
    elif t < 11.6:
        p = pop(t, 3.9, 0.4)
        TX(f, "RESTORE THEM", W / 2, 380, "anton", 140, INK, clamp(p), clamp(p, 0, 1.06))
        TX(f, "IN 1 CLICK.", W / 2, 520, "anton", 140, ORANGE, clamp(p), clamp(p, 0, 1.06))
        # restore dialog (Inter UI) tilting in
        panel, pad = V.ui_panel(860, 700)
        d = ImageDraw.Draw(panel); x0, y0 = pad + 50, pad + 40
        d.text((x0, y0), "Restore this backup?", font=V.font("Bold", 42), fill=INK)
        items = [("Products (300)", 1), ("Collections (18)", 1), ("Metafields", 1), ("Orders", 0)]
        for i, (nm, on) in enumerate(items):
            ry = y0 + 100 + i * 90
            panel.alpha_composite(checkbox(44, bool(on) and t > 5.0 + i * 0.3), (x0 + 4, ry + 4))
            d.text((x0 + 76, ry + 2), nm, font=V.font("SemiBold", 38), fill=INK if on else MUTED)
        press = 1 if 7.0 < t < 7.2 else 0
        bx, by = x0 + 440, y0 + 520
        d.rounded_rectangle((bx, by, bx + 320, by + 86), 43, fill=ORANGE_D if press else ORANGE)
        d.text((bx + 160, by + 43), "Restore now", font=V.font("Bold", 36), fill=WHITE, anchor="mm")
        V.show_panel(f, panel, W / 2, 1050, t, 4.3, 0.6, 30)
        if t > 6.2:
            q = ease_in_out(prog(t, 6.2, 0.75))
            cursor(f, lerp(W / 2 - 100, W / 2 + 230, q), lerp(1400, 1360, q), 6.95 < t < 7.3)
        # products come back
        if t > 7.4:
            for i in range(6):
                pp = pop(t, 7.5 + i * 0.12, 0.4)
                x, y = 200 + (i % 3) * 340, 1560 + (i // 3) * 60
            pt = pop(t, 7.5, 0.4)
            place(f, rounded(820, 120, 60, GREEN + (255,)), W / 2, 1560, clamp(pt), clamp(pt, 0, 1.1), "mm")
            place(f, check_icon(64, WHITE, GREEN), W / 2 - 300, 1560, clamp(pt), 1, "mm")
            TX(f, "300 products restored", W / 2 + 40, 1560, "inter_b", 46, WHITE, clamp(pt), clamp(pt, 0, 1.1))
            pe = pop(t, 8.2, 0.4)
            if pe > 0: place(f, emoji("🙌", 140), W / 2, 1730, clamp(pe), clamp(pe, 0, 1.1), "mm")
    else:
        cta(f, t, 11.7, fname="anton")
    return Image.alpha_composite(bg, f)


# =============== REEL 2 — Auto backups (Montserrat + Lora italic, night) ===============
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def r2(t, D):
    night = vgrad((12, 14, 40), (44, 28, 78)) if t < 11.4 else solid(ORANGE)
    f = Image.new("RGBA", (W, H))
    if t < 11.4:
        d = ImageDraw.Draw(f)
        for k in range(90):
            x = (k * 397) % W; y = (k * 271) % 1500
            a = int(140 + 110 * math.sin(t * 2.5 + k))
            d.ellipse((x, y, x + 5, y + 5), fill=(255, 255, 255, max(0, a)))
        pm = ease_out(prog(t, 0, 0.8))
        place(f, V.moon(220), 820, 260 + 30 * math.sin(t), pm, 1, "mm")
        p = ease_out(prog(t, 0.2, 0.6))
        TX(f, "Your store", 540, 520 + 40 * (1 - p), "mont", 110, WHITE, p, wght=800)
        TX(f, "backs itself up", 540, 650 + 40 * (1 - p), "mont", 110, WHITE, p, wght=800)
        p2 = ease_out(prog(t, 0.8, 0.6))
        TX(f, "while you sleep", 540, 800 + 30 * (1 - p2), "lora_i", 116, ORANGE, p2, wght=600)
        pz = pop(t, 1.4, 0.5)
        if pz > 0: place(f, emoji("💤", 120), 200, 300 + 10 * math.sin(t * 3), clamp(pz), clamp(pz, 0, 1.1), "mm")
        # toggle card
        pc = ease_out(prog(t, 2.6, 0.6))
        place(f, rounded(820, 170, 40, (255, 255, 255, 30), (255, 255, 255, 60), 2), W / 2, 1060 + 30 * (1 - pc), pc, 1, "mm")
        TX(f, "Automatic backups", 380, 1035 + 30 * (1 - pc), "inter_b", 42, WHITE, pc)
        TX(f, "Daily · 2:00 AM", 330, 1090 + 30 * (1 - pc), "inter", 32, (200, 200, 230), pc)
        on = prog(t, 3.3, 0.3)
        tx, ty = 820, 1032 + 30 * (1 - pc)
        col = tuple(int(lerp(a, b, on)) for a, b in zip((90, 90, 120), ORANGE)) + (255,)
        place(f, rounded(120, 64, 32, col), tx, ty, pc)
        place(f, rounded(52, 52, 26, (255, 255, 255, 255)), tx + 6 + 56 * ease_out(on), ty + 6, pc)
        # week of notifications stacking
        for i, day in enumerate(DAYS):
            st = 4.0 + i * 0.75
            q = pop(t, st, 0.4)
            if q <= 0: continue
            after = sum(1 for j in range(i + 1, 7) if t > 4.0 + j * 0.75)
            if after > 3: continue
            y = 1300 + after * 130
            place(f, notif_big(f"Backup completed · {day} 2:00 AM"), W / 2, y, clamp(q) * (1 - 0.22 * after), lerp(0.85, 1, clamp(q)) * (1 - 0.05 * after), "mm")
    else:
        cta(f, t, 11.5, fname="inter_b")
        TX(f, "Sleep easy.", W / 2, 420, "lora_i", 110, NAVY, clamp(prog(t, 11.5, 0.5)), wght=600)
    return Image.alpha_composite(night, f)


@lru_cache(None)
def notif_big(text):
    w, h = 900, 120
    im, pad = card(w, h, 28, WHITE, True)
    im = im.copy(); d = ImageDraw.Draw(im)
    im.alpha_composite(V.logo_tile(80), (pad + 20, pad + 20))
    d.text((pad + 124, pad + 22), "Sbit", font=V.font("Bold", 32), fill=INK)
    d.text((pad + 124, pad + 64), text, font=V.font("Medium", 28), fill=MUTED)
    im.alpha_composite(check_icon(48), (pad + w - 76, pad + 36))
    return im


# =============== REEL 3 — 25 data types (Archivo Black word slams) ===============
WORDS = ["PRODUCTS", "COLLECTIONS", "ORDERS", "CUSTOMERS", "METAFIELDS", "METAOBJECTS", "THEMES", "FILES",
         "PAGES", "BLOGS", "MENUS", "REDIRECTS", "DISCOUNTS", "MARKETS"]


def r3(t, D):
    f = Image.new("RGBA", (W, H))
    if t < 2.3:
        bg = solid((10, 10, 10))
        p = pop(t, 0.1, 0.35)
        TX(f, "CAN YOUR", W / 2, 640, "archivo", 120, WHITE, clamp(p), clamp(p, 0, 1.08))
        TX(f, "BACKUP APP", W / 2, 790, "archivo", 120, WHITE, clamp(p), clamp(p, 0, 1.08))
        p2 = pop(t, 0.6, 0.35)
        TX(f, "DO THIS?", W / 2, 960, "archivo", 150, ORANGE, clamp(p2), clamp(p2, 0, 1.12))
        pe = pop(t, 1.0, 0.4)
        if pe > 0: place(f, emoji("👀", 170), W / 2, 1200, clamp(pe), clamp(pe, 0, 1.1), "mm")
    elif t < 11.0:
        # beat-synced slams (128 bpm -> 0.469s/beat)
        beat = 60 / 128
        k = int((t - 2.3) / beat)
        bg = solid(ORANGE if k % 2 == 0 else (10, 10, 10))
        fg = (10, 10, 10) if k % 2 == 0 else ORANGE
        if k < len(WORDS):
            q = prog(t, 2.3 + k * beat, 0.18)
            s = lerp(1.5, 1.0, ease_out(q))
            TX(f, WORDS[k], W / 2, 900, "archivo", 120 if len(WORDS[k]) < 10 else 96, fg, 1, s)
            TX(f, f"{k + 1:02d}", W / 2, 1120, "mono", 70, fg, 0.8)
        else:
            bg = solid((10, 10, 10))
            p = pop(t, 2.3 + len(WORDS) * beat, 0.4)
            TX(f, "+11 MORE", W / 2, 700, "archivo", 130, ORANGE, clamp(p), clamp(p, 0, 1.1))
            pz = pop(t, 2.3 + len(WORDS) * beat + 0.4, 0.5)
            if pz > 0:
                place(f, V.ui_panel(560, 480)[0], W / 2, 1150, clamp(pz), clamp(pz, 0, 1.06), "mm")
                place(f, zip_icon(170), W / 2, 1090, clamp(pz), 1, "mm")
                TX(f, "25 data types", W / 2, 1260, "inter_b", 46, INK, clamp(pz))
                TX(f, "ONE ZIP.", W / 2, 1520, "archivo", 130, WHITE, clamp(pop(t, 2.3 + len(WORDS) * beat + 0.9, 0.4)))
    else:
        bg = solid(ORANGE)
        cta(f, t, 11.1, fg=(10, 10, 10), sub=(10, 10, 10), fname="archivo")
    return Image.alpha_composite(bg, f)


# =============== REEL 4 — Move store (Poppins, bouncy pastel) ===============
def r4(t, D):
    bg = vgrad((214, 245, 232), (255, 226, 204)) if t < 11.0 else solid(ORANGE)
    f = Image.new("RGBA", (W, H))
    if t < 11.0:
        p = pop(t, 0.1, 0.5)
        TX(f, "Opening a 2nd", W / 2, 400, "poppins", 104, INK, clamp(p), clamp(p, 0, 1.06))
        TX(f, "Shopify store?", W / 2, 530, "poppins", 104, INK, clamp(p), clamp(p, 0, 1.06))
        pe = pop(t, 0.7, 0.4)
        if pe > 0: place(f, emoji("🏪", 130), W / 2, 700, clamp(pe), clamp(pe, 0, 1.1), "mm")
        p2 = pop(t, 2.0, 0.4)
        if p2 > 0:
            place(f, rounded(900, 120, 60, RED + (255,)), W / 2, 860, clamp(p2), clamp(p2, 0, 1.08), "mm")
            TX(f, "Don't rebuild it from scratch.", W / 2, 860, "poppins", 46, WHITE, clamp(p2), clamp(p2, 0, 1.08))
        # stores bounce in
        pa, pb = pop(t, 3.0, 0.6), pop(t, 3.3, 0.6)
        store_card(f, 300, 1250, "old-store", (100, 116, 139), clamp(pa), clamp(pa, 0, 1.1))
        store_card(f, 780, 1250, "new-store", ORANGE, clamp(pb), clamp(pb, 0, 1.1), t > 7.6)
        # three zips hop across
        for k in range(3):
            st = 4.4 + k * 0.9
            m = ease_in_out(prog(t, st, 1.0))
            if 0 < m < 1:
                place(f, zip_icon(90), lerp(380, 700, m), 1180 - math.sin(m * math.pi) * 280, 1, 1, "mm")
        labels = ["Products", "Collections", "Pages & menus"]
        for k, lb in enumerate(labels):
            q = pop(t, 5.4 + k * 0.9, 0.35)
            if q > 0:
                place(f, rounded(520, 84, 42, WHITE + (255,)), W / 2, 1520 + k * 100, clamp(q), clamp(q, 0, 1.06), "mm")
                TX(f, lb, W / 2 - 20, 1520 + k * 100, "poppins", 38, INK, clamp(q), clamp(q, 0, 1.06))
                place(f, check_icon(40), W / 2 + 200, 1520 + k * 100, clamp(q), 1, "mm")
        pd = pop(t, 8.4, 0.4)
        if pd > 0:
            TX(f, "Same backup. New store.", W / 2, 1010, "poppins_m", 52, ORANGE_D, clamp(pd), clamp(pd, 0, 1.05))
    else:
        cta(f, t, 11.1, fname="poppins")
    return Image.alpha_composite(bg, f)


def store_card(f, x, y, label, color, a, s, done=False):
    im, pad = card(380, 320, 34, WHITE, True)
    im = im.copy(); d = ImageDraw.Draw(im)
    im.alpha_composite(store_icon(130, color), (pad + 125, pad + 50))
    d.text((pad + 190, pad + 240), label, font=F("poppins", 40), fill=INK, anchor="mm")
    if done: im.alpha_composite(check_icon(70), (pad + 300, pad + 10))
    place(f, im, x, y, a, s, "mm")


# =============== REEL 5 — Security (Fira + mono terminal) ===============
TERM = [("$ sbit backup --full", 0), ("› Packing 25 data types…  done", 1), ("› Encrypting with AES-256…  done", 1),
        ("› Upload over HTTPS…  done", 1), ("› Access: your store only", 2), ("✓ Backup secured", 3)]


def r5(t, D):
    bg = vgrad((6, 20, 24), (10, 14, 34)) if t < 11.4 else solid(ORANGE)
    f = Image.new("RGBA", (W, H))
    if t < 11.4:
        p = pop(t, 0.1, 0.45)
        TX(f, "Where does your", W / 2, 380, "fira", 96, WHITE, clamp(p))
        TX(f, "store data", W / 2, 490, "fira", 96, WHITE, clamp(p))
        TX(f, "actually go?", W / 2, 600, "fira", 96, ORANGE, clamp(p))
        pe = pop(t, 0.7, 0.4)
        if pe > 0: place(f, emoji("🔒", 120), W / 2, 760, clamp(pe), clamp(pe, 0, 1.1), "mm")
        # terminal window
        pw = ease_out(prog(t, 1.8, 0.5))
        if pw > 0:
            place(f, rounded(960, 640, 28, (13, 17, 23, 245), (48, 54, 61, 255), 2), W / 2, 1230 + 40 * (1 - pw), pw, 1, "mm")
            for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
                place(f, rounded(26, 26, 13, c + (255,)), 100 + k * 40, 935 + 40 * (1 - pw), pw)
            # type lines
            ct = t - 2.4
            y = 1000
            for line, kind in TERM:
                n = int(clamp(ct / 0.04 / max(1, len(line)) * 1.0) * len(line)) if ct > 0 else 0
                shown = line[: int(min(len(line), max(0, ct) / 0.035))]
                col = {0: (200, 210, 220), 1: (139, 233, 253), 2: ORANGE, 3: (80, 250, 123)}[kind]
                if shown:
                    place(f, timg(shown, "mono", 40, col), 90, y, pw)
                ct -= len(line) * 0.035 + 0.25
                y += 76
                if ct < 0: break
        # badges after terminal
        q1, q2, q3 = pop(t, 8.6, 0.35), pop(t, 9.1, 0.35), pop(t, 9.6, 0.35)
        for q, lab, x, y in [(q1, "AES-256", 300, 1640), (q2, "Full history", 770, 1640), (q3, "Only your store", W / 2, 1760)]:
            if q > 0:
                w = int(F("fira_m", 42).getlength(lab)) + 110
                place(f, rounded(w, 92, 46, ORANGE + (255,)), x, y, clamp(q), clamp(q, 0, 1.08), "mm")
                place(f, check_icon(44, WHITE, ORANGE), x - w / 2 + 50, y, clamp(q), 1, "mm")
                TX(f, lab, x + 25, y, "fira_m", 42, WHITE, clamp(q), clamp(q, 0, 1.08))
    else:
        cta(f, t, 11.5, fname="fira")
    return Image.alpha_composite(bg, f)


REELS = {"r1": (r1, 15.0), "r2": (r2, 15.0), "r3": (r3, 15.0), "r4": (r4, 15.0), "r5": (r5, 15.0)}


def render(name):
    fn, D = REELS[name]
    tmp, final = f"{OUT}/{name}.tmp.mp4", f"{OUT}/{name}_video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(D * FPS)):
        p.stdin.write(fn(i / FPS, D).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, final)
    print("rendered", name, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for spec in sys.argv[2:]:
            n, tt = spec.split("@")
            fn, D = REELS[n]
            fn(float(tt), D).convert("RGB").save(f"/tmp/sbit_reels/st_{n}_{tt}.jpg", quality=85)
    else:
        for n in sys.argv[2:]: render(n)

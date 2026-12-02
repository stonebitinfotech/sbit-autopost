"""60s / 60fps Sbit reels: beat templates + karaoke captions + punch-in camera. 1080x1920."""
import json, math, os, subprocess, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from render import clamp, prog, ease_out, ease_in_out, back_out, lerp, rounded, card, place, check_icon, checkbox, zip_icon, store_icon, cursor
import render2 as V
import reels as RL

PAL = {
    "dark":  [(24, 6, 8), (20, 20, 20), (255, 243, 233), (255, 226, 204), (225, 245, 234), (240, 236, 255)],
    "night": ["NIGHT", (255, 236, 222), (240, 236, 255), (255, 243, 233), "NIGHT", (225, 245, 234), (255, 226, 204)],
    "bold":  [(10, 10, 10), (245, 245, 245), "ORANGE", (10, 10, 10), (225, 245, 234), (255, 243, 233), (255, 226, 204)],
    "fresh": ["MINTPEACH", (255, 226, 204), (240, 236, 255), (255, 243, 233), (225, 245, 234)],
    "tech":  ["TECH", (20, 24, 43), "TECH", (33, 39, 68)],
}


def load_spec(path):
    j = json.load(open(path))
    beats = [tuple(b) for b in j["beats"]]
    pal = PAL[j.get("palette", "dark")]
    bgs = [pal[i % len(pal)] for i in range(len(beats) - 1)] + ["ORANGE"]
    bgs = [tuple(b) if isinstance(b, list) else b for b in bgs]
    return {"beats": beats, "font": j["font"], "music": tuple(j["music"]), "bgs": bgs, "target": j.get("target", 60)}


REELS = {"x": load_spec(os.environ["SBIT_SPEC"])} if os.environ.get("SBIT_SPEC") else {}

W, H, FPS = 1080, 1920, 60
ORANGE, ORANGE_D, NAVY, INK, MUTED, WHITE, GREEN, RED, LINE = V.ORANGE, V.ORANGE_D, V.NAVY, V.INK, V.MUTED, V.WHITE, V.GREEN, V.RED, V.LINE
YEL = (255, 214, 10)
LEAD = 0.2
CAP_Y = 1500
VO = json.load(open(os.environ["SBIT_VO"])) if os.environ.get("SBIT_VO") else {}

FONTMAP = {"anton": ("anton", None, True), "archivo": ("archivo", None, True), "poppins": ("poppins", None, False),
           "mont": ("mont", 800, False), "fira": ("fira", None, False)}


def plan(rid):
    durs = VO[rid]; n = len(durs)
    speech = sum(durs)
    pad = clamp((REELS[rid].get("target", 60) - speech - LEAD * n - 1.5) / n, 0.45, 1.6)
    out = []
    for i, d in enumerate(durs):
        out.append(round(LEAD + d + pad + (1.5 if i == n - 1 else 0), 3))
    return out


# ---------- style ----------
class S:
    pass


def style_for(rid, bg):
    st = S()
    fn, wg, upper = FONTMAP[REELS[rid]["font"]]
    st.font, st.wght, st.upper = fn, wg, upper
    dark = bg_is_dark(bg)
    st.dark = dark
    st.fg = WHITE if dark else INK
    st.sub = (203, 213, 225) if dark else (75, 85, 99)
    st.acc = ORANGE if bg != "ORANGE" else (17, 24, 39)
    if bg == "ORANGE": st.fg, st.sub = WHITE, (255, 237, 213)
    return st


def bg_is_dark(bg):
    if bg in ("NIGHT", "TECH"): return True
    if bg in ("ORANGE", "MINTPEACH"): return False
    return sum(bg) / 3 < 110


def U(st, s):
    return s.upper() if st.upper else s


def DT(f, st, text, x, y, size, color, a=1, s=1, anchor="mm"):
    place(f, RL.timg(U(st, text), st.font, size, color, st.wght), x, y, a, s, anchor)


def fit(st, text, size, maxw=980):
    while size > 30:
        im = RL.timg(U(st, text), st.font, size, (0, 0, 0), st.wght)
        if im.width <= maxw: return size
        size -= 6
    return size


def pop(t, st_, dur=0.4):
    return back_out(prog(t, st_, dur)) if t > st_ else 0


# ---------- backgrounds ----------
@lru_cache(None)
def bg_img(bg):
    if bg == "ORANGE": return RL.solid(ORANGE)
    if bg == "NIGHT": return RL.vgrad((12, 14, 40), (44, 28, 78))
    if bg == "MINTPEACH": return RL.vgrad((214, 245, 232), (255, 226, 204))
    if bg == "TECH":
        im = RL.vgrad((6, 20, 24), (10, 14, 34)).copy(); d = ImageDraw.Draw(im)
        for x in range(0, W, 90): d.line((x, 0, x, H), fill=(22, 40, 48, 255))
        for y in range(0, H, 90): d.line((0, y, W, y), fill=(22, 40, 48, 255))
        return im
    return RL.solid(tuple(bg))


def stars(f, t):
    d = ImageDraw.Draw(f)
    for k in range(80):
        x = (k * 397) % W; y = (k * 271) % 1400
        a = int(140 + 110 * math.sin(t * 2.5 + k))
        d.ellipse((x, y, x + 5, y + 5), fill=(255, 255, 255, max(0, a)))


# ================= TEMPLATES =================
def t_hook(f, t, D, P, st, bg):
    if P.get("night"):
        stars(f, t); place(f, V.moon(200), 840, 280 + 20 * math.sin(t), ease_out(prog(t, 0, 0.6)), 1, "mm")
    lines = P["lines"]; size = min(fit(st, l, 150 if st.font in ("anton",) else 118) for l in lines)
    y0 = 520 if P.get("night") else 430
    for k, ln in enumerate(lines):
        p = pop(t, 0.05 + k * 0.18, 0.32)
        if p <= 0: continue
        col = RED if (P.get("accent") == k and P.get("glitch")) else (st.acc if P.get("accent") == k else st.fg)
        y = y0 + k * size * 1.12
        if P.get("glitch") and (t % 0.8) < 0.1:
            g = 12 * math.sin(t * 50 + k)
            DT(f, st, ln, W / 2 - g, y, size, (0, 255, 255), clamp(p) * 0.7)
            DT(f, st, ln, W / 2 + g, y, size, (255, 0, 80), clamp(p) * 0.7)
        DT(f, st, ln, W / 2, y, size, col, clamp(p), clamp(p, 0, 1.08))
    yl = y0 + len(lines) * size * 1.12
    if P.get("italic"):
        p = ease_out(prog(t, 0.5, 0.5))
        isz = 120
        while isz > 50 and RL.timg(P["italic"], "lora_i", isz, ORANGE, 600).width > 960: isz -= 6
        place(f, RL.timg(P["italic"], "lora_i", isz, ORANGE, 600), W / 2, yl + 20 + 30 * (1 - p), p, 1, "mm"); yl += 140
    pe = pop(t, 0.7, 0.45)
    if pe > 0 and P.get("emoji"):
        ex, ey = (W - 150, 330) if P.get("grid") else (W / 2, yl + 110)
        place(f, RL.emoji(P["emoji"], 170), ex, ey + 8 * math.sin(t * 4), clamp(pe), clamp(pe, 0, 1.12), "mm")
    if P.get("grid") == "break":
        for i in range(6):
            x, y = 230 + (i % 3) * 310, 1150 + (i // 3) * 210
            q = prog(t, 1.2 + i * 0.12, 0.5)
            sh = math.sin(t * 60 + i) * 10 * (1 - q) if t > 1.0 else 0
            place(f, V.mini_product(i, q > 0.3), x + sh, y + 200 * q ** 2, 1 - q * 0.85, 0.72, "mm")


def t_big(f, t, D, P, st, bg):
    lines = P["lines"]; size = min(fit(st, l, 140 if st.font == "anton" else 112) for l in lines)
    y0 = 560
    sh = math.sin(t * 70) * 10 * (1 - prog(t, 0.3, 0.6)) if P.get("shake") else 0
    for k, ln in enumerate(lines):
        p = pop(t, 0.05 + k * 0.35, 0.3)
        col = st.acc if P.get("accent") == k else st.fg
        DT(f, st, ln, W / 2 + sh, y0 + k * size * 1.15, size, col, clamp(p), clamp(p, 0, 1.1))
    pe = pop(t, 0.6, 0.45)
    if pe > 0 and P.get("emoji"):
        place(f, RL.emoji(P["emoji"], 200), W / 2, y0 + len(lines) * size * 1.15 + 170 + 10 * math.sin(t * 3), clamp(pe), clamp(pe, 0, 1.12), "mm")


def t_undo(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "No undo button.", W / 2, 520, fit(st, "No undo button.", 130), st.fg, clamp(p), clamp(p, 0, 1.08))
    pb = ease_out(prog(t, 0.4, 0.4))
    shake = math.sin(t * 60) * 16 * (1 - prog(t, 1.4, 0.5)) if t > 1.25 else 0
    bx, by = W / 2 + shake, 860
    place(f, rounded(560, 150, 75, (55, 65, 81, 255)), bx, by, pb, 1, "mm")
    place(f, V.undo_icon(70), bx - 120, by, pb, 1, "mm")
    place(f, RL.timg("Undo", "inter_b", 64, (156, 163, 175)), bx + 40, by, pb, 1, "mm")
    if t > 0.7:
        q = ease_in_out(prog(t, 0.7, 0.5)); cursor(f, lerp(W / 2 + 300, bx + 60, q), lerp(1150, by + 20, q), 1.2 < t < 1.5)
    pe = pop(t, 1.6, 0.4)
    if pe > 0: place(f, RL.emoji("🚫", 150), W / 2, 1140, clamp(pe), clamp(pe, 0, 1.1), "mm")


def t_brand(f, t, D, P, st, bg):
    for k in range(3):
        q = prog(t, 0.05 + k * 0.15, 1.0)
        if 0 < q < 1:
            r = int(lerp(120, 800, ease_out(q))); ring = Image.new("RGBA", (r * 2 + 10, r * 2 + 10), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((5, 5, r * 2 + 5, r * 2 + 5), outline=(255, 255, 255, int(150 * (1 - q))), width=10)
            place(f, ring, W / 2, 720, 1, 1, "mm")
    p = prog(t, 0, 0.6); s = back_out(p) if p > 0 else 0
    if bg == "ORANGE": place(f, V.logo_mark(420), W / 2, 720, clamp(p * 2), max(0.01, s), "mm")
    else: place(f, V.logo_tile(380), W / 2, 720, clamp(p * 2), max(0.01, s), "mm")
    p2 = ease_out(prog(t, 0.5, 0.4))
    DT(f, st, "Sbit", W / 2, 1040 + 30 * (1 - p2), 150, st.fg, p2)
    p3 = ease_out(prog(t, 0.8, 0.4))
    place(f, RL.timg(P.get("tag", ""), "inter_b", 48, NAVY if bg == "ORANGE" else ORANGE), W / 2, 1180 + 20 * (1 - p3), p3, 1, "mm")


@lru_cache(None)
def history_panel():
    pnl, pad = V.ui_panel(960, 760); d = ImageDraw.Draw(pnl); x0, y0 = pad + 40, pad + 36
    d.text((x0, y0), "Backup history", font=V.font("Bold", 44), fill=INK)
    rows = [("Today · 2:00 AM", "Full Store Backup", "133 MB"), ("Yesterday · 2:00 AM", "Full Store Backup", "131 MB"),
            ("Mon · 2:00 AM", "Full Store Backup", "130 MB"), ("Sun · 2:00 AM", "Full Store Backup", "129 MB"), ("Sat · 2:00 AM", "Full Store Backup", "129 MB")]
    for i, (dt, nm, sz) in enumerate(rows):
        ry = y0 + 100 + i * 122
        d.line((x0, ry - 12, x0 + 880, ry - 12), fill=LINE, width=2)
        d.text((x0, ry + 4), dt, font=V.font("SemiBold", 34), fill=INK)
        d.text((x0, ry + 50), f"{nm} · {sz}", font=V.font("Medium", 26), fill=MUTED)
        d.rounded_rectangle((x0 + 660, ry + 14, x0 + 880, ry + 70), 28, fill=(255, 237, 213))
        d.text((x0 + 770, ry + 42), "Restore", font=V.font("Bold", 28), fill=ORANGE_D, anchor="mm")
    return pnl


def t_history(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Pick any backup", W / 2, 330, fit(st, "Pick any backup", 104), st.fg, clamp(p), clamp(p, 0, 1.06))
    V.show_panel(f, history_panel(), W / 2, 880, t, 0.15, 0.6, 26)
    if t > 0.9:
        hl = 0.5 + 0.5 * math.sin(t * 6)
        place(f, rounded(900, 112, 20, (253, 132, 43, int(40 + 50 * hl)), ORANGE + (255,), 4), W / 2, 640, ease_out(prog(t, 0.9, 0.3)), 1, "mm")


RITEMS = [("Products (300)", 1), ("Collections (18)", 1), ("Metafields", 1), ("Pages (8)", 1), ("Orders", 0)]


def restore_panel(t, start, fast=False):
    pnl, pad = V.ui_panel(900, 820); d = ImageDraw.Draw(pnl); x0, y0 = pad + 50, pad + 44
    d.text((x0, y0), "Restore this backup?", font=V.font("Bold", 46), fill=INK)
    d.text((x0, y0 + 64), "Choose what to bring back.", font=V.font("Medium", 30), fill=MUTED)
    for i, (nm, on) in enumerate(RITEMS):
        ry = y0 + 140 + i * 96
        tick = on and (fast or t > start + 0.4 + i * 0.3)
        pnl.alpha_composite(checkbox(50, tick), (x0 + 4, ry + 6))
        d.text((x0 + 84, ry + 4), nm, font=V.font("SemiBold", 42), fill=INK if on else MUTED)
    return pnl, pad, x0, y0


def t_restore(f, t, D, P, st, bg):
    fast = P.get("fast")
    head = "Hit restore." if fast else "Choose what comes back"
    p = pop(t, 0.05, 0.35)
    DT(f, st, head, W / 2, 300, fit(st, head, 100), st.fg, clamp(p), clamp(p, 0, 1.06))
    pnl, pad, x0, y0 = restore_panel(t, 0.3, fast)
    d = ImageDraw.Draw(pnl)
    ct = 0.6 if fast else max(1.6, D - 1.8)
    press = P.get("click") and ct + 0.45 < t < ct + 0.65
    bx, by = x0 + 470, y0 + 640
    d.rounded_rectangle((bx, by, bx + 330, by + 96), 48, fill=ORANGE_D if press else ORANGE)
    d.text((bx + 165, by + 48), "Restore now", font=V.font("Bold", 40), fill=WHITE, anchor="mm")
    cx, cy = W / 2, 900
    V.show_panel(f, pnl, cx, cy, t, 0.0 if fast else 0.15, 0.5, -24)
    if P.get("click") and t > ct - 0.2:
        q = ease_in_out(prog(t, ct - 0.2, 0.6))
        cursor(f, lerp(cx - 150, cx + 160, q), lerp(cy + 300, cy + 300, q), press)
    if P.get("click"):
        pt = pop(t, ct + 0.75, 0.4)
        if pt > 0:
            place(f, rounded(760, 120, 60, GREEN + (255,)), W / 2, 1380, clamp(pt), clamp(pt, 0, 1.1), "mm")
            place(f, check_icon(62, WHITE, GREEN), W / 2 - 270, 1380, clamp(pt), 1, "mm")
            place(f, RL.timg("Restore complete", "inter_b", 50, WHITE), W / 2 + 40, 1380, clamp(pt), clamp(pt, 0, 1.1), "mm")


def t_restore_keep(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "New orders stay safe", W / 2, 300, fit(st, "New orders stay safe", 96), st.fg, clamp(p), clamp(p, 0, 1.06))
    pnl, pad, x0, y0 = restore_panel(t, -10, True)
    V.show_panel(f, pnl, W / 2, 860, t, 0, 0.01, 0)
    hl = ease_out(prog(t, 0.4, 0.3))
    place(f, rounded(860, 100, 20, (22, 163, 74, int(50 * hl)), GREEN + (255,), 4), W / 2, 860 - 410 + 44 + 140 + 4 * 96 + 30 + 40, hl, 1, "mm")
    pk = pop(t, 0.8, 0.4)
    if pk > 0:
        place(f, rounded(380, 84, 42, GREEN + (255,)), W / 2 + 230, 1060 + 40, clamp(pk), clamp(pk, 0, 1.1), "mm")
        place(f, RL.timg("Kept safe ✓".replace("✓", ""), "inter_b", 40, WHITE), W / 2 + 210, 1100, clamp(pk), 1, "mm")
        place(f, check_icon(40, WHITE, GREEN), W / 2 + 350, 1100, clamp(pk), 1, "mm")
    for i in range(3):
        q = pop(t, 1.2 + i * 0.3, 0.4)
        if q > 0: place(f, V.mini_order(i), 230 + i * 310, 1340, clamp(q), 0.85 * clamp(q, 0, 1.08), "mm")


def t_counter(f, t, D, P, st, bg):
    n = int(P["target"] * ease_out(prog(t, 0.3, max(1.0, D - 1.8))))
    p = pop(t, 0.05, 0.3)
    DT(f, st, f"{n}", W / 2, 470, 300, ORANGE if n >= P["target"] else st.fg, clamp(p), clamp(p, 0, 1.06))
    place(f, RL.timg(P["label"], "inter_b", 60, st.fg), W / 2, 680, clamp(p), 1, "mm")
    for i in range(6):
        q = pop(t, 0.5 + i * 0.25, 0.4)
        if q > 0: place(f, V.mini_product(i), 230 + (i % 3) * 310, 940 + (i // 3) * 300, clamp(q), 0.95 * clamp(q, 0, 1.1), "mm")
    if n >= P["target"]:
        pe = pop(t, 0.3 + max(1.0, D - 1.8), 0.4)
        if pe > 0: place(f, RL.emoji("🙌", 150), W / 2 + 330, 470, clamp(pe), clamp(pe, 0, 1.1), "mm")


def t_three(f, t, D, P, st, bg):
    items = P["items"]; size = min(fit(st, x, 130) for x in items)
    seg = (D - 0.6) / len(items)
    for k, it in enumerate(items):
        p = pop(t, 0.05 + k * seg, 0.3)
        col = st.acc if k == len(items) - 1 else st.fg
        DT(f, st, it, W / 2, 520 + k * size * 1.35, size, col, clamp(p), clamp(p, 0, 1.12))


ZCH = ["Products", "Collections", "Orders", "Customers", "Metafields", "Metaobjects", "Themes", "Files", "Pages", "Menus", "Redirects", "+14 more"]


def t_zip(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "25 data types", W / 2, 280, fit(st, "25 data types", 110), st.fg, clamp(p))
    DT(f, st, "One secure ZIP", W / 2, 400, fit(st, "One secure ZIP", 110), st.acc, clamp(pop(t, 0.3, 0.35)))
    zx, zy = W / 2, 930
    fly0 = max(1.2, D * 0.45)
    for i, nm in enumerate(ZCH):
        ang = i / len(ZCH) * math.tau + t * 0.7
        sx, sy = zx + math.cos(ang) * 400, zy + math.sin(ang) * 330
        a = ease_out(prog(t, 0.1 + i * 0.06, 0.3)); fly = ease_in_out(prog(t, fly0 + i * 0.05, 0.7))
        place(f, V.chip(nm, True), lerp(sx, zx, fly), lerp(sy, zy, fly), a * (1 - fly ** 4), lerp(1, 0.3, fly), "mm")
    pz = prog(t, fly0 + 0.3, 0.5)
    if pz > 0:
        place(f, V.ui_panel(440, 400)[0], zx, zy, clamp(pz * 2), back_out(pz), "mm")
        a = prog(t, fly0 + 0.5, 0.3)
        place(f, zip_icon(150), zx, zy - 50, a, 1, "mm")
        place(f, RL.timg("store-backup.zip", "inter_b", 40, INK), zx, zy + 105, a, 1, "mm")
        pc = pop(t, fly0 + 0.9, 0.4)
        if pc > 0: place(f, check_icon(84), zx + 190, zy - 180, clamp(pc), pc, "mm")


@lru_cache(None)
def notif_big(text):
    return RL.notif_big(text)


def t_notifs(f, t, D, P, st, bg):
    if bg == "NIGHT": stars(f, t)
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Fresh backup", W / 2, 300, fit(st, "Fresh backup", 110), st.fg, clamp(p))
    DT(f, st, "every night", W / 2, 420, fit(st, "every night", 110), st.acc, clamp(pop(t, 0.25, 0.35)))
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    gap = max(0.35, (D - 1.0) / 7)
    for i, dname in enumerate(days):
        s0 = 0.5 + i * gap; q = pop(t, s0, 0.35)
        if q <= 0: continue
        after = sum(1 for j in range(i + 1, 7) if t > 0.5 + j * gap)
        if after > 4: continue
        place(f, notif_big(f"Backup completed · {dname} 2:00 AM"), W / 2, 640 + after * 150, clamp(q) * (1 - 0.18 * after), lerp(0.85, 1, clamp(q)) * (1 - 0.04 * after), "mm")


def t_toggle(f, t, D, P, st, bg):
    if bg == "NIGHT": stars(f, t)
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Turn it on once", W / 2, 420, fit(st, "Turn it on once", 110), st.fg, clamp(p))
    pc = ease_out(prog(t, 0.3, 0.5))
    place(f, rounded(900, 260, 50, (255, 255, 255, 255)), W / 2, 820 + 30 * (1 - pc), pc, 1, "mm")
    place(f, V.logo_tile(130), 220, 820 + 30 * (1 - pc), pc, 1, "mm")
    place(f, RL.timg("Automatic backups", "inter_b", 50, INK), 300, 790 + 30 * (1 - pc), pc, 1, "lt" if False else "mm") if False else None
    place(f, RL.timg("Automatic backups", "inter_b", 48, INK), 310, 768 + 30 * (1 - pc), pc)
    on = prog(t, 1.0, 0.3)
    place(f, RL.timg("ON" if on > 0.5 else "OFF", "inter_b", 40, GREEN if on > 0.5 else MUTED), 310, 830 + 30 * (1 - pc), pc)
    col = tuple(int(lerp(a, b, on)) for a, b in zip((156, 163, 175), ORANGE)) + (255,)
    tx, ty = 770, 780 + 30 * (1 - pc)
    place(f, rounded(170, 90, 45, col), tx, ty, pc)
    place(f, rounded(74, 74, 37, (255, 255, 255, 255)), tx + 8 + 80 * ease_out(on), ty + 8, pc)
    if 0.95 < t < 1.3: cursor(f, tx + 120, ty + 50, True)
    pe = pop(t, 1.3, 0.4)
    if pe > 0: place(f, RL.emoji("✅", 140), W / 2, 1150, clamp(pe), clamp(pe, 0, 1.1), "mm")


def t_schedule(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Your schedule", W / 2, 330, fit(st, "Your schedule", 110), st.fg, clamp(p))
    pnl, pad = V.ui_panel(920, 640); d = ImageDraw.Draw(pnl); x0, y0 = pad + 50, pad + 44
    d.text((x0, y0), "Backup frequency", font=V.font("SemiBold", 36), fill=MUTED)
    opts = ["Daily", "Weekly", "Monthly"]
    sel = min(2, int(max(0, t - 0.8) / max(0.5, (D - 1.5) / 3)))
    for i, o in enumerate(opts):
        bx = x0 + i * 280
        on = i == sel
        d.rounded_rectangle((bx, y0 + 60, bx + 260, y0 + 150), 22, fill=ORANGE if on else (243, 244, 246))
        d.text((bx + 130, y0 + 105), o, font=V.font("Bold", 38), fill=WHITE if on else INK, anchor="mm")
    d.text((x0, y0 + 210), "Backup time", font=V.font("SemiBold", 36), fill=MUTED)
    d.rounded_rectangle((x0, y0 + 270, x0 + 820, y0 + 370), 22, outline=LINE, width=3)
    d.text((x0 + 30, y0 + 320), "2:00 AM", font=V.font("Bold", 44), fill=INK, anchor="lm")
    d.text((x0, y0 + 420), "Timezone · Asia/Kolkata", font=V.font("Medium", 32), fill=MUTED)
    V.show_panel(f, pnl, W / 2, 870, t, 0.15, 0.5, 24)


def t_chips(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    head = "Pick what to save"
    DT(f, st, head, W / 2, 300, fit(st, head, 104), st.fg, clamp(p))
    items = P["items"]
    gap = max(0.25, (D - 1.0) / len(items))
    for i, it in enumerate(items):
        r_, c_ = divmod(i, 2)
        x, y = 290 + c_ * 500, 520 + r_ * 160
        q = pop(t, 0.3 + i * gap * 0.5, 0.3)
        if q <= 0: continue
        ticked = t > 0.5 + i * gap
        place(f, rounded(460, 120, 30, WHITE + (255,), LINE + (255,), 3), x, y, clamp(q), clamp(q, 0, 1.06), "mm")
        place(f, checkbox(54, ticked), x - 170, y, clamp(q), 1, "mm")
        place(f, RL.timg(it, "inter_b", 42, INK), x + 30, y, clamp(q), 1, "mm")


def t_pricing(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Start free", W / 2, 300, fit(st, "Start free", 120), st.fg, clamp(p))
    for k, (title, price, per, lines, hi) in enumerate([
            ("Free", "$0", "", ["1 GB storage / month", "Monthly auto backups", "All 25 data types"], False),
            ("Pro", "$14.99", "/mo", ["Unlimited storage", "Daily auto backups", "Copy to another store"], True)]):
        q = ease_out(prog(t, 0.3 + k * 0.6, 0.5))
        if q <= 0: continue
        im, pad = card(900, 440, 36, WHITE, True, ORANGE if hi else None); im = im.copy(); d = ImageDraw.Draw(im)
        x0, y0 = pad + 50, pad + 36
        d.text((x0, y0), title, font=V.font("SemiBold", 36), fill=MUTED)
        d.text((x0, y0 + 46), price, font=V.font("ExtraBold", 96, True), fill=INK)
        if per: d.text((x0 + V.font("ExtraBold", 96, True).getlength(price) + 14, y0 + 110), per, font=V.font("Medium", 34), fill=MUTED)
        if hi:
            d.rounded_rectangle((pad + 640, y0, pad + 860, y0 + 54), 27, fill=ORANGE)
            d.text((pad + 750, y0 + 27), "Most value", font=V.font("Bold", 28), fill=WHITE, anchor="mm")
        for i, ln in enumerate(lines):
            yy = y0 + 200 + i * 62
            im.alpha_composite(check_icon(40, ORANGE if hi else GREEN), (x0, yy))
            d.text((x0 + 60, yy + 2), ln, font=V.font("Medium", 36), fill=INK)
        place(f, V.tilt(im, (1 - q) * (22 if k else -22)), W / 2, 680 + k * 480 + 50 * (1 - q), q, 1, "mm")


def t_checklist(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Most backup apps", W / 2, 300, fit(st, "Most backup apps", 100), st.fg, clamp(p))
    items = [("Products", 1), ("Orders", 1), ("Customers", 0), ("Metafields", 0), ("Metaobjects", 0), ("Themes", 0), ("Files", 0)]
    pnl, pad = V.ui_panel(760, 840); d = ImageDraw.Draw(pnl); x0, y0 = pad + 60, pad + 50
    gap = max(0.2, (D - 1.0) / len(items))
    for i, (nm, ok) in enumerate(items):
        if t < 0.4 + i * gap: continue
        ry = y0 + i * 110
        d.text((x0 + 90, ry + 10), nm, font=V.font("SemiBold", 46), fill=INK if ok else MUTED)
        c = GREEN if ok else RED
        d.ellipse((x0, ry, x0 + 64, ry + 64), fill=c)
        if ok: d.line((x0 + 16, ry + 34, x0 + 28, ry + 46, x0 + 48, ry + 20), fill=WHITE, width=8)
        else: d.line((x0 + 20, ry + 20, x0 + 44, ry + 44), fill=WHITE, width=8); d.line((x0 + 44, ry + 20, x0 + 20, ry + 44), fill=WHITE, width=8)
    V.show_panel(f, pnl, W / 2, 900, t, 0.1, 0.5, 20)


def t_count25(f, t, D, P, st, bg):
    n = int(25 * ease_out(prog(t, 0.2, max(0.8, D - 1.5))))
    p = pop(t, 0.05, 0.3)
    q = ease_out(prog(t, 0.2, max(0.8, D - 1.5)))
    ring = Image.new("RGBA", (720, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
    d.ellipse((20, 20, 700, 700), outline=(255, 255, 255, 80), width=26)
    d.arc((20, 20, 700, 700), -90, -90 + 360 * q, fill=(17, 24, 39, 255), width=26)
    place(f, ring, W / 2, 760, clamp(p), 1, "mm")
    DT(f, st, f"{n}", W / 2, 720, 300, st.fg, clamp(p), clamp(p, 0, 1.06))
    place(f, RL.timg("data types", "inter_b", 64, st.fg), W / 2, 900, clamp(p), 1, "mm")


def t_slam(f, t, D, P, st, bg):
    words = P["words"]; seg = (D - 0.3) / len(words)
    k = min(len(words) - 1, int(t / seg))
    q = prog(t, k * seg, 0.16)
    s = lerp(1.5, 1.0, ease_out(q))
    col = st.acc if k % 2 else st.fg
    size = fit(st, words[k], 140)
    DT(f, st, words[k], W / 2, 760, size, col, 1, s)
    place(f, RL.timg(f"{P.get('start', 1) + k:02d} / 25", "mono", 64, st.sub), W / 2, 960, 1, 1, "mm")


def t_timeline(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Full order history", W / 2, 330, fit(st, "Full order history", 100), st.fg, clamp(p))
    x0, x1, y = 120, 960, 800
    place(f, rounded(x1 - x0, 24, 12, (255, 255, 255, 60) if st.dark else (0, 0, 0, 30)), x0, y - 12)
    q = ease_in_out(prog(t, 0.4, max(1.0, D - 1.8)))
    place(f, rounded(max(24, int((x1 - x0) * q)), 24, 12, ORANGE + (255,)), x0, y - 12)
    d = ImageDraw.Draw(f)
    for i in range(18):
        xx = x0 + (x1 - x0) * (i / 17)
        if (i / 17) <= q: d.ellipse((xx - 10, y - 50, xx + 10, y - 30), fill=ORANGE + (255,))
    place(f, RL.timg("Jun 2025", "inter_b", 40, st.fg), x0 + 80, y + 70, 1, 1, "mm")
    place(f, RL.timg("Today", "inter_b", 40, st.fg), x1 - 60, y + 70, 1, 1, "mm")
    pg = pop(t, 0.8, 0.4)
    if pg > 0:
        place(f, rounded(360, 90, 45, (156, 163, 175, 255)), x1 - 180, 1000, clamp(pg), 1, "mm")
        place(f, RL.timg("Only 60 days", "inter_b", 38, WHITE), x1 - 180, 1000, clamp(pg), 1, "mm")
        if t > 1.4:
            ImageDraw.Draw(f).line((x1 - 360, 1000, x1, 1000), fill=RED + (255,), width=10)
        place(f, RL.timg("Other apps", "inter", 34, st.sub), x1 - 180, 1080, clamp(pg), 1, "mm")
    ps = pop(t, 1.6, 0.4)
    if ps > 0:
        place(f, rounded(420, 100, 50, GREEN + (255,)), x0 + 210, 1000, clamp(ps), clamp(ps, 0, 1.08), "mm")
        place(f, RL.timg("Every order", "inter_b", 42, WHITE), x0 + 210, 1000, clamp(ps), 1, "mm")
        place(f, RL.timg("Sbit", "inter_b", 34, st.acc), x0 + 210, 1080, clamp(ps), 1, "mm")


EXR = [("Products", "90"), ("Collections", "18"), ("Orders", "29"), ("Customers", "7"), ("Metaobjects", "3"), ("Files", "375")]


def t_export(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "One click export", W / 2, 300, fit(st, "One click export", 100), st.fg, clamp(p))
    pnl, pad = V.ui_panel(940, 900); d = ImageDraw.Draw(pnl); x0, y0 = pad + 44, pad + 40
    d.text((x0, y0), "Export progress", font=V.font("Bold", 44), fill=INK)
    tot = ease_in_out(prog(t, 0.4, max(1.0, D - 0.9)))
    d.rounded_rectangle((x0, y0 + 80, x0 + 850, y0 + 100), 10, fill=(243, 244, 246))
    d.rounded_rectangle((x0, y0 + 80, x0 + max(20, int(850 * tot)), y0 + 100), 10, fill=ORANGE)
    d.text((x0, y0 + 118), f"{int(tot * 100)}%  ·  {int(tot * 25)} of 25 resources", font=V.font("Medium", 30), fill=MUTED)
    for i, (nm, c) in enumerate(EXR):
        ry = y0 + 190 + i * 110
        d.line((x0, ry - 12, x0 + 850, ry - 12), fill=LINE, width=2)
        d.text((x0 + 6, ry + 4), nm, font=V.font("SemiBold", 38), fill=INK)
        d.text((x0 + 6, ry + 52), f"{c} items", font=V.font("Medium", 26), fill=MUTED)
        s0 = 0.5 + i * max(0.2, (D - 1.2) / len(EXR))
        lbl, b_, fg = ("Pending", (243, 244, 246), MUTED) if t < s0 else (("Processing…", (255, 237, 213), ORANGE_D) if t < s0 + 0.3 else ("Done", (220, 252, 231), GREEN))
        fw = int(V.font("SemiBold", 30).getlength(lbl)) + 44
        d.rounded_rectangle((x0 + 850 - fw, ry + 14, x0 + 850, ry + 70), 28, fill=b_)
        d.text((x0 + 850 - fw / 2, ry + 42), lbl, font=V.font("SemiBold", 30), fill=fg, anchor="mm")
    V.show_panel(f, pnl, W / 2, 900, t, 0.1, 0.5, 24)


def t_hours(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "By hand?", W / 2, 360, fit(st, "By hand?", 130), st.fg, clamp(p))
    n = int(48 * ease_out(prog(t, 0.3, max(1.0, D - 1.0))))
    DT(f, st, f"{n} hrs", W / 2, 700, 230, RED, clamp(p))
    pe = pop(t, 0.5, 0.4)
    if pe > 0: place(f, RL.emoji("😩", 180), W / 2, 1020 + 10 * math.sin(t * 4), clamp(pe), clamp(pe, 0, 1.1), "mm")
    for i in range(5):
        q = prog(t, 0.6 + i * 0.25, 1.4)
        if 0 < q < 1:
            place(f, V.mini_product(i), 180 + i * 180, 1250 - 40 * q, (1 - q), 0.5, "mm")


def t_upload(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Upload the ZIP", W / 2, 320, fit(st, "Upload the ZIP", 110), st.fg, clamp(p))
    pnl, pad = V.ui_panel(920, 640); d = ImageDraw.Draw(pnl); x0, y0 = pad + 44, pad + 40
    d.text((x0, y0), "Upload archive", font=V.font("Bold", 44), fill=INK)
    zx0, zy0 = x0, y0 + 90
    for k in range(0, 832, 28): d.line((zx0 + k, zy0, zx0 + k + 14, zy0), fill=ORANGE, width=4); d.line((zx0 + k, zy0 + 300, zx0 + k + 14, zy0 + 300), fill=ORANGE, width=4)
    for k in range(0, 300, 28): d.line((zx0, zy0 + k, zx0, zy0 + k + 14), fill=ORANGE, width=4); d.line((zx0 + 832, zy0 + k, zx0 + 832, zy0 + k + 14), fill=ORANGE, width=4)
    done = t > 1.4
    if done:
        pnl.alpha_composite(zip_icon(120), (x0 + 356, zy0 + 40))
        d.text((x0 + 416, zy0 + 230), "store-backup.zip · ready", font=V.font("SemiBold", 34), fill=GREEN, anchor="mm")
    d.rounded_rectangle((x0 + 330, y0 + 440, x0 + 832, y0 + 530), 45, fill=ORANGE if done else (243, 244, 246))
    d.text((x0 + 581, y0 + 485), "Start import", font=V.font("Bold", 38), fill=WHITE if done else MUTED, anchor="mm")
    cx, cy = W / 2, 880
    V.show_panel(f, pnl, cx, cy, t, 0.1, 0.5, -24)
    m = ease_in_out(prog(t, 0.6, 0.8))
    if t > 0.5:
        place(f, zip_icon(130), cx, lerp(1450, cy - 40, m), 1 - prog(t, 1.35, 0.15), 1, "mm")


def t_stores(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Ready in minutes", W / 2, 330, fit(st, "Ready in minutes", 104), st.fg, clamp(p))
    pa, pb = pop(t, 0.2, 0.5), pop(t, 0.4, 0.5)
    RL.store_card(f, 290, 820, "old-store", (100, 116, 139), clamp(pa), clamp(pa, 0, 1.1))
    RL.store_card(f, 790, 820, "new-store", ORANGE, clamp(pb), clamp(pb, 0, 1.1), t > D - 1.0)
    for k in range(3):
        m = ease_in_out(prog(t, 0.7 + k * 0.5, 0.9))
        if 0 < m < 1: place(f, zip_icon(100), lerp(400, 680, m), 760 - math.sin(m * math.pi) * 280, 1, 1, "mm")
    for k, lb in enumerate(["Catalog", "Content", "Setup"]):
        q = pop(t, 1.0 + k * 0.4, 0.35)
        if q > 0:
            place(f, rounded(300, 90, 45, WHITE + (255,), LINE + (255,), 2), 200 + k * 340, 1140, clamp(q), clamp(q, 0, 1.06), "mm")
            place(f, RL.timg(lb, "inter_b", 40, INK), 180 + k * 340, 1140, clamp(q), 1, "mm")
            place(f, check_icon(38), 300 + k * 340, 1140, clamp(q), 1, "mm")


def t_usecases(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Perfect for", W / 2, 320, fit(st, "Perfect for", 120), st.fg, clamp(p))
    for k, (em, lb) in enumerate([("🌍", "New markets"), ("📦", "Wholesale store"), ("✨", "A fresh rebrand")]):
        q = pop(t, 0.4 + k * 0.6, 0.45)
        if q <= 0: continue
        y = 600 + k * 250
        place(f, rounded(880, 200, 40, WHITE + (255,), LINE + (255,), 2), W / 2, y, clamp(q), clamp(q, 0, 1.05), "mm")
        place(f, RL.emoji(em, 110), 220, y, clamp(q), 1, "mm")
        place(f, RL.timg(lb, "inter_b", 56, INK), 600, y, clamp(q), 1, "mm")


TERM = [("$ sbit backup --full", 0), ("› Packing 25 data types… done", 1), ("› Encrypting (AES-256)… done", 1),
        ("› Uploading over HTTPS… done", 1), ("✓ Backup secured", 3)]


def t_terminal(f, t, D, P, st, bg):
    upto = P["upto"]
    hi = P.get("hi")
    if hi:
        ph = pop(t, 0.05, 0.4)
        place(f, rounded(560, 130, 65, ORANGE + (255,)), W / 2, 330, clamp(ph), clamp(ph, 0, 1.1), "mm")
        place(f, RL.timg(hi, "fira", 72, WHITE), W / 2, 330, clamp(ph), clamp(ph, 0, 1.1), "mm")
    else:
        DT(f, st, "Step by step", W / 2, 330, fit(st, "Step by step", 110), st.fg, clamp(pop(t, 0.05, 0.35)))
    place(f, rounded(980, 760, 30, (13, 17, 23, 250), (48, 54, 61, 255), 2), W / 2, 900, 1, 1, "mm")
    for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        place(f, rounded(28, 28, 14, c + (255,)), 90 + k * 44, 560)
    y = 640
    prev = upto - 1 if upto > 1 else 0
    ct = t - 0.3
    for i, (line, kind) in enumerate(TERM[: upto + (1 if upto == 4 else 0)]):
        col = {0: (200, 210, 220), 1: (139, 233, 253), 3: (80, 250, 123)}[kind]
        if i < prev: shown = line
        else:
            shown = line[: int(max(0, ct) / 0.03)]; ct -= len(line) * 0.03 + 0.2
        if shown: place(f, RL.timg(shown, "mono", 44, col), 80, y)
        y += 90


def t_badges(f, t, D, P, st, bg):
    items = P["items"]
    pe = pop(t, 0.05, 0.4)
    place(f, V.big_shield(300), W / 2, 520, clamp(pe), clamp(pe, 0, 1.08), "mm")
    for k, it in enumerate(items):
        q = pop(t, 0.5 + k * (D - 1.0) / max(1, len(items)), 0.4)
        if q <= 0: continue
        w = int(RL.F("fira_m", 54).getlength(it)) + 200
        y = 900 + k * 170
        place(f, rounded(w, 130, 65, ORANGE + (255,)), W / 2, y, clamp(q), clamp(q, 0, 1.08), "mm")
        place(f, check_icon(60, WHITE, ORANGE), W / 2 - w / 2 + 70, y, clamp(q), 1, "mm")
        place(f, RL.timg(it, "fira_m", 54, WHITE), W / 2 + 40, y, clamp(q), clamp(q, 0, 1.08), "mm")


def t_question(f, t, D, P, st, bg):
    p = pop(t, 0.05, 0.35)
    DT(f, st, "Most apps:", W / 2, 420, fit(st, "Most apps:", 120), st.fg, clamp(p))
    for k in range(3):
        q = pop(t, 0.3 + k * 0.25, 0.4)
        if q > 0:
            DT(f, st, "?", 300 + k * 240, 800 + 30 * math.sin(t * 5 + k), 300, ORANGE, clamp(q), clamp(q, 0, 1.15))
    pe = pop(t, 1.2, 0.4)
    if pe > 0: place(f, RL.emoji("🤔", 160), W / 2, 1130, clamp(pe), clamp(pe, 0, 1.1), "mm")


def t_cta(f, t, D, P, st, bg):
    ph = pop(t, 0.05, 0.4)
    head = P.get("head", "")
    DT(f, st, head, W / 2, 300, fit(st, head, 120), NAVY, clamp(ph), clamp(ph, 0, 1.08))
    p = pop(t, 0.3, 0.5)
    place(f, V.logo_tile(320), W / 2, 640, clamp(p), clamp(p, 0, 1.1), "mm")
    a = clamp(prog(t, 0.5, 0.4))
    place(f, RL.timg("Sbit: Store Backup", "inter_b", 70, WHITE), W / 2, 900, a, 1, "mm")
    place(f, RL.timg("& Restore", "inter_b", 70, WHITE), W / 2, 985, a, 1, "mm")
    pb = pop(t, 0.8, 0.4)
    if pb > 0:
        pulse = 1 + 0.035 * math.sin(max(0, t - 1.3) * 6)
        place(f, rounded(900, 130, 65, NAVY + (255,)), W / 2, 1160, clamp(pb), clamp(pb, 0, 1.08) * pulse, "mm")
        place(f, RL.timg("Free on the Shopify App Store", "inter_b", 44, WHITE), W / 2, 1160, clamp(pb), clamp(pb, 0, 1.08) * pulse, "mm")
    pl = pop(t, 1.2, 0.4)
    if pl > 0:
        place(f, RL.timg("Link in bio", "inter_b", 46, NAVY), W / 2 - 30, 1300, clamp(pl), 1, "mm")
        place(f, RL.emoji("👆", 60), W / 2 + 120, 1298 - 8 * abs(math.sin(t * 5)), clamp(pl), 1, "mm")


TPL = {k[2:]: v for k, v in globals().items() if k.startswith("t_")}


# ================= CAPTIONS =================
def chunks(line, dur):
    words = line.replace("—", " ").split()
    weights = [len(w) + 2 for w in words]; tot = sum(weights)
    tms, acc = [], LEAD
    for w, wt in zip(words, weights):
        d = dur * wt / tot; tms.append((w, acc, acc + d)); acc += d
    out, cur = [], []
    for w in tms:
        cur.append(w)
        if len(cur) == 3 or sum(len(x[0]) for x in cur) > 13 or w[0][-1] in ".?!,":
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


@lru_cache(4096)
def cap_chunk(words, active, upper):
    fn = "archivo" if upper else "inter_b"; f = RL.F(fn, 70); stroke = 7; gap = 20
    txts = [w.upper() if upper else w for w in words]
    ws = [f.getlength(x) for x in txts]
    tw = int(sum(ws) + gap * (len(ws) - 1)) + stroke * 2 + 16
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw, asc + desc + stroke * 2 + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = stroke + 8
    for k, (tx, w) in enumerate(zip(txts, ws)):
        d.text((x, stroke + 5), tx, font=f, fill=YEL if k == active else WHITE, stroke_width=stroke, stroke_fill=(0, 0, 0))
        x += w + gap
    if im.width > 980:
        im = im.resize((980, int(im.height * 980 / im.width)), Image.LANCZOS)
    return im


def draw_caption(f, t, line, dur, upper):
    for ch in chunks(line, dur):
        if ch[0][1] <= t < (ch[-1][2] + 0.05):
            act = next((k for k, (w, s, e) in enumerate(ch) if s <= t < e), -1)
            sc = lerp(0.85, 1.0, ease_out(prog(t, ch[0][1], 0.12)))
            place(f, cap_chunk(tuple(w for w, _, _ in ch), act, upper), W / 2, CAP_Y, 1, sc, "mm")
            return


# ================= FRAME / RENDER =================
@lru_cache(None)
def mask_circle(r10, ox, oy):
    m = Image.new("L", (W, H), 0); r = r10 * 10
    ImageDraw.Draw(m).ellipse((ox - r, oy - r, ox + r, oy + r), fill=255)
    return m


def frame(rid, i, t, D):
    spec = REELS[rid]; beats = spec["beats"]; bgs = spec["bgs"]
    tpl, line, P = beats[i]; bg = bgs[i]; st = style_for(rid, bg)
    base = bg_img(bg).copy()
    if i > 0 and t < 0.3 and bgs[i - 1] != bg:
        q = ease_in_out(t / 0.3); r10 = int(q * 230) + 1
        ox, oy = [(W / 2, H / 2), (0, 0), (W, H), (W, 0), (0, H)][i % 5]
        base = Image.composite(bg_img(bg), bg_img(bgs[i - 1]), mask_circle(r10, int(ox), int(oy)))
    layer = Image.new("RGBA", (W, H))
    TPL[tpl](layer, t, D, P, st, bg)
    comp = Image.alpha_composite(base, layer)
    # camera: punch-in at beat start, slow drift zoom
    z = 1.0 + 0.06 * (1 - ease_out(clamp(t / 0.3))) + 0.025 * (t / D)
    if z > 1.001:
        cw, ch_ = int(W / z), int(H / z)
        comp = comp.crop(((W - cw) // 2, (H - ch_) // 2, (W - cw) // 2 + cw, (H - ch_) // 2 + ch_)).resize((W, H), Image.BILINEAR)
    cap = Image.new("RGBA", (W, H))
    draw_caption(cap, t, line, VO[rid][i], spec["font"] in ("anton", "archivo"))
    # progress bar on top (retention cue)
    return Image.alpha_composite(comp, cap)


def render_beat(args):
    rid, i, D, outdir = args
    fin = f"{outdir}/{i:02d}.mp4"; tmp = fin.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(round(D * FPS))):
        p.stdin.write(frame(rid, i, k / FPS, D).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f"ffmpeg failed on beat {i}")
    os.replace(tmp, fin); return fin


def render_all(rid, outdir, procs=None):
    from multiprocessing import Pool
    os.makedirs(outdir, exist_ok=True)
    jobs = [(rid, i, D, outdir) for i, D in enumerate(plan(rid))]
    jobs.sort(key=lambda j: -j[2])
    with Pool(procs or os.cpu_count()) as pool:
        pool.map(render_beat, jobs, chunksize=1)
    return [f"{outdir}/{i:02d}.mp4" for i in range(len(jobs))]

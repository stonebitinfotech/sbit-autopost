"""Five original backing tracks for the reels — different tempo, key and style each. All synthesized."""
import numpy as np, soundfile as sf

SR = 44100
rng = np.random.default_rng(11)


def env(n, a, d):
    e = np.ones(n, np.float32); ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    e[ai:] = np.exp(-np.arange(n - ai) / (d * SR)); return e


def add(b, s, at):
    i = int(at * SR)
    if i >= len(b): return
    j = min(len(b), i + len(s)); b[i:j] += s[: j - i]


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for k in range(len(x)): acc = (1 - a) * x[k] + a * acc; y[k] = acc
    return y


def hpf(x): return np.diff(x, prepend=0).astype(np.float32)
def note(m): return 440 * 2 ** ((m - 69) / 12)


def kick(dec=9, low=48):
    n = int(0.4 * SR); tt = np.arange(n) / SR
    f = low + 100 * np.exp(-tt * 30)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * dec)).astype(np.float32)


def k808(m, dur=0.6):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = note(m) * (1 + 1.5 * np.exp(-tt * 40))
    return (np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-tt * 3) * 0.8).astype(np.float32)


def snare():
    n = int(0.25 * SR); x = hpf(rng.standard_normal(n).astype(np.float32)) * env(n, 0.001, 0.08) * 0.35
    tt = np.arange(n) / SR; x += (np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 30) * 0.4).astype(np.float32); return x


def hat(o=False):
    n = int((0.2 if o else 0.05) * SR); x = hpf(hpf(rng.standard_normal(n).astype(np.float32)))
    return x * env(n, 0.001, 0.06 if o else 0.014) * 0.09


def tone(m, dur, kind="saw", det=(0.0,)):
    n = int(dur * SR); tt = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for dt in det:
        f = note(m) * (1 + dt)
        if kind == "saw": out += (2 * ((tt * f + rng.random()) % 1) - 1).astype(np.float32)
        elif kind == "sq": out += np.sign(np.sin(2 * np.pi * f * tt)).astype(np.float32) * 0.6
        else: out += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)).astype(np.float32)
    return out / len(det)


def riser(L):
    n = int(L * SR); tt = np.arange(n) / SR
    return (hpf(rng.standard_normal(n).astype(np.float32)) * 0.08 + np.sin(2 * np.pi * np.cumsum(300 + 2000 * (tt / L) ** 2) / SR) * 0.05).astype(np.float32) * (tt / L) ** 2


def impact():
    n = int(1.2 * SR); return hpf(rng.standard_normal(n).astype(np.float32)) * env(n, 0.001, 0.35) * 0.25


def track(D, bpm, chords, roots, style, drop, out):
    N = int(D * SR) + SR; t = np.arange(N) / SR
    beat = 60 / bpm; bar = 4 * beat
    drums = np.zeros(N, np.float32); bass = np.zeros(N, np.float32); pad = np.zeros(N, np.float32); lead = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
    K, S_, HC, HO = kick(), snare(), hat(), hat(True)
    for b in range(int(D / bar) + 2):
        bs = b * bar; ch = chords[b % 4]; post = bs >= drop
        if style == "lofi":
            sig = sum(tone(m + 12, bar, "sine") for m in ch) / 3 * env(int(bar * SR), 0.05, 1.6)
            add(pad, sig * 0.35, bs)
        else:
            sig = sum(tone(m + 12, bar, "saw", (-0.007, 0, 0.008)) for m in ch) / 3
            sig = lp(sig, 1500 if post else 650) * env(len(sig), 0.2, 3.0)
            add(pad, sig * (0.22 if post else 0.13), bs)
        for q in range(16):
            st = bs + q * beat / 4
            if st > D: break
            if style == "trap":
                if q % 2 == 0 or (post and q % 4 == 3 and b % 2): add(drums, HC, st)
                if post and q in (0, 10): add(bass, k808(roots[b % 4]), st)
                if post and q in (4, 12): add(drums, S_, st)
                if not post and q == 0: add(drums, K * 0.5, st)
            elif style == "lofi":
                swing = 0.03 if q % 2 else 0
                if q in (0, 7, 10): add(drums, kick(12, 45) * 0.7, st + swing)
                if q in (4, 12): add(drums, S_ * 0.6, st)
                if q % 2 == 0: add(drums, HC * 0.8, st + swing)
                if q in (0, 8):
                    s_ = lp(tone(roots[b % 4], beat * 1.8, "sine"), 300) * env(int(beat * 1.8 * SR), 0.01, 0.6); add(bass, s_ * 0.5, st)
            elif style == "house":
                if post or q % 4 == 0:
                    if q % 4 == 0: add(drums, K, st)
                if q % 4 == 2: add(drums, HO, st)
                if q % 2 == 1 and post: add(drums, HC, st)
                if post and q in (4, 12): add(drums, S_ * 0.7, st)
                if post and q % 4 == 2:
                    s_ = lp(tone(roots[b % 4] + 12, beat / 2, "saw"), 600) * env(int(beat / 2 * SR), 0.003, 0.12); add(bass, s_ * 0.6, st)
            elif style == "pop":
                if q % 4 == 0 and (post or q == 0): add(drums, K, st)
                if q in (4, 12) and post: add(drums, S_, st)
                if q % 2 == 0: add(drums, HC, st)
                if post and q % 2 == 0:
                    m = roots[b % 4] + (12 if q % 8 == 6 else 0)
                    s_ = lp(tone(m, beat / 2 * 0.8, "saw"), 500) * env(int(beat / 2 * 0.8 * SR), 0.003, 0.15); add(bass, s_ * 0.55, st)
                if q in (2, 6, 11, 14):
                    s_ = tone(ch[q % 3] + 24, 0.12, "sq") * env(int(0.12 * SR), 0.002, 0.05); add(lead, s_ * 0.05, st)
            elif style == "synthwave":
                if q % 4 == 0 and post: add(drums, K, st)
                if q in (4, 12) and post: add(drums, S_ * 0.8, st)
                if q % 2 == 0: add(drums, HC * 0.8, st)
                s_ = lp(tone(roots[b % 4], beat / 4 * 0.9, "saw"), 700) * env(int(beat / 4 * 0.9 * SR), 0.002, 0.08); add(bass, s_ * (0.45 if post else 0.25), st)
                m = ch[[0, 1, 2, 1][q % 4]] + 24
                s_ = tone(m, 0.14, "saw", (-0.004, 0.004)) * env(int(0.14 * SR), 0.002, 0.06); add(lead, lp(s_, 2500) * 0.06, st)
    phase = ((t - drop) % beat) / beat
    pump = np.where((t >= drop) & (style in ("house", "synthwave", "pop")), 0.4 + 0.6 * np.clip(phase / 0.4, 0, 1), 1.0).astype(np.float32)
    mix = drums + (pad + bass + lead) * pump
    if style == "lofi":  # vinyl crackle + gentle lowpass warmth
        crackle = (rng.random(N) > 0.9993).astype(np.float32) * rng.uniform(-0.3, 0.3, N).astype(np.float32)
        mix = lp(mix, 4200) + crackle * 0.12 + rng.standard_normal(N).astype(np.float32) * 0.0008
    if 0 < drop < D:
        add(fx, riser(min(2.0, drop - 0.1)), drop - min(2.0, drop - 0.1)); add(fx, impact(), drop); add(fx, K * 1.2, drop)
    mix = mix + fx
    mix *= np.clip(t / 0.15, 0, 1) * np.clip((D - t) / 1.0, 0, 1)
    mix = np.tanh(mix / np.abs(mix).max() * 1.4)
    sf.write(out, (mix / np.abs(mix).max() * 0.95)[: int(D * SR)].astype(np.float32), SR)
    print("ok", out)


AM = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]; AMR = [33, 29, 36, 31]
DM = [[62, 65, 69], [58, 62, 65], [60, 64, 67], [57, 60, 64]]; DMR = [38, 34, 36, 33]
FMAJ = [[53, 57, 60, 64], [50, 53, 57, 60], [46, 50, 53, 57], [48, 52, 55, 58]]; FR = [41, 38, 34, 36]
CMAJ = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]; CR = [36, 31, 33, 29]
EM = [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]]; ER = [40, 36, 43, 38]


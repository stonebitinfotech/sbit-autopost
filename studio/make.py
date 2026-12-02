"""Make one finished Instagram video from a script in studio/scripts/.

python studio/make.py --script studio/scripts/s01.json --slot video --out gen/s01-video.mp4
  slot=video -> full ~60 s video from all beats
  slot=reel  -> short ~15-20 s reel: hook + the beats listed in "reel_pick" + short CTA
Needs: ffmpeg, numpy, pillow, soundfile, kokoro-onnx, and the Kokoro model files (KOKORO_DIR).
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("SBIT_FONTS", os.path.join(HERE, "fonts"))
REEL_CTA = ["cta", "Sbit. Free on the Shopify App Store. Link in bio.", {"head": "LINK IN BIO."}]


def build_spec(j, slot):
    spec = dict(j)
    if slot == "reel":
        b = j["beats"]
        spec["beats"] = [b[0]] + [b[i] for i in j["reel_pick"]] + [REEL_CTA]
        spec["target"] = 15
    else:
        spec["target"] = 60
    return spec


def voice(spec, work):
    from kokoro_onnx import Kokoro
    kd = os.environ.get("KOKORO_DIR", os.path.expanduser("~/kokoro"))
    k = Kokoro(f"{kd}/kokoro-v1.0.onnx", f"{kd}/voices-v1.0.bin")
    durs = []
    for i, (_, line, _) in enumerate(spec["beats"]):
        s, sr = k.create(line, voice=spec.get("voice", "af_heart"), speed=1.0, lang="en-us")
        sf.write(f"{work}/vo_{i:02d}.wav", s, sr); durs.append(len(s) / sr)
    json.dump({"x": durs}, open(f"{work}/vo.json", "w"))
    return durs


def mix(work, plan, lead, style_bpm, tpls, out):
    import music as M
    D = sum(plan); starts = np.cumsum([0] + plan[:-1]); SR = M.SR
    drop = starts[tpls.index("brand")] if "brand" in tpls else starts[min(3, len(starts) - 1)]
    ch = {"trap": (M.DM, [m + 12 for m in M.DMR]), "lofi": (M.FMAJ, M.FR), "house": (M.AM, M.AMR),
          "pop": (M.CMAJ, M.CR), "synthwave": (M.EM, M.ER)}[style_bpm[0]]
    M.track(D, style_bpm[1], ch[0], ch[1], style_bpm[0], drop, f"{work}/music.wav")
    mus, _ = sf.read(f"{work}/music.wav"); N = len(mus)
    n = int(0.35 * SR); x = M.rng.standard_normal(n).astype(np.float32); wh = np.zeros(n, np.float32); a = 0.0
    for i in range(n):
        a += (0.02 + 0.5 * (i / n) ** 2) * (x[i] - a); wh[i] = a
    wh *= np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.6
    vo = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); gate = np.zeros(N, np.float32)
    for i, s0 in enumerate(starts):
        v, sr = sf.read(f"{work}/vo_{i:02d}.wav", dtype="float32")
        if v.ndim > 1: v = v.mean(1)
        if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) * sr / SR, np.arange(len(v)), v).astype(np.float32)
        a0 = int((s0 + lead) * SR); b0 = min(N, a0 + len(v)); vo[a0:b0] += v[: b0 - a0]; gate[a0:b0] = 1
        w0 = max(0, int(s0 * SR) - n // 2); w1 = min(N, w0 + n); fx[w0:w1] += wh[: w1 - w0]
    k = int(0.15 * SR); g = np.convolve(gate, np.ones(k) / k, "same")
    vo /= np.abs(vo).max() + 1e-9; mus /= np.abs(mus).max() + 1e-9
    o = vo * 0.9 + mus * (0.30 - 0.14 * g) + fx * 0.25
    o[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
    sf.write(out, (o / np.abs(o).max() * 0.95).astype(np.float32), SR)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True); ap.add_argument("--slot", choices=["video", "reel"], required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--stills", action="store_true", help="only save check frames")
    a = ap.parse_args()
    t0 = time.time()
    work = tempfile.mkdtemp(prefix="sbit_")
    spec = build_spec(json.load(open(a.script)), a.slot)
    json.dump(spec, open(f"{work}/spec.json", "w"))
    voice(spec, work)
    os.environ["SBIT_SPEC"] = f"{work}/spec.json"; os.environ["SBIT_VO"] = f"{work}/vo.json"
    sys.path.insert(0, HERE)
    import engine as E
    plan = E.plan("x")
    print(f"{a.slot}: {len(plan)} beats, {sum(plan):.1f}s", flush=True)
    if a.stills:
        os.makedirs(a.out, exist_ok=True)
        for i, D in enumerate(plan):
            E.frame("x", i, min(2.2, D - 0.05), D).convert("RGB").save(f"{a.out}/{i:02d}.jpg", quality=80)
        return
    parts = E.render_all("x", f"{work}/scenes")
    with open(f"{work}/list.txt", "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt", "-c", "copy", f"{work}/v.mp4"], check=True)
    mix(work, plan, E.LEAD, spec["music"], [b[0] for b in spec["beats"]], f"{work}/mix.wav")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    tmp = a.out.replace(".mp4", ".tmp.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/v.mp4", "-i", f"{work}/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, a.out); shutil.rmtree(work, ignore_errors=True)
    print(f"done {a.out} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()

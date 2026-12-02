"""Make sure today's video and reel exist. Run before deploying Pages.

For each slot: take the first unposted queue item. If it's a generated file (gen/...) that
isn't on disk (each run starts clean), render it again from its script. If the slot has
nothing left, take the next unused script from studio/scripts/ and render a new one.
"""
import glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE, POSTED = f"{ROOT}/queue.json", f"{ROOT}/posted.json"


def render(sid, slot, out):
    subprocess.run([sys.executable, f"{ROOT}/studio/make.py", "--script", f"{ROOT}/studio/scripts/{sid}.json",
                    "--slot", slot, "--out", f"{ROOT}/{out}"], check=True)


def main():
    queue = json.load(open(QUEUE)); posted = {p["id"] for p in json.load(open(POSTED))}
    used = {q.get("script") for q in queue if q.get("script")}
    scripts = sorted(os.path.basename(p)[:-5] for p in glob.glob(f"{ROOT}/studio/scripts/s*.json"))
    changed = False
    for slot in ("video", "reel"):
        fresh = [q for q in queue if q["slot"] == slot and q["id"] not in posted]
        if fresh:
            it = fresh[0]
            if it["file"].startswith("gen/") and not os.path.exists(f"{ROOT}/{it['file']}"):
                print(f"re-rendering {it['id']}", flush=True); render(it["script"], slot, it["file"])
            continue
        slot_used = {q.get("script") for q in queue if q["slot"] == slot and q.get("script")}
        nxt = next((s for s in scripts if s not in slot_used), None)
        if not nxt:
            print(f"::warning::No unused scripts left for '{slot}'. Add more to studio/scripts/.")
            continue
        j = json.load(open(f"{ROOT}/studio/scripts/{nxt}.json"))
        out = f"gen/{nxt}-{slot}.mp4"
        print(f"rendering new {slot} from {nxt}", flush=True); render(nxt, slot, out)
        queue.append({"id": f"{nxt}-{slot}", "slot": slot, "file": out, "script": nxt,
                      "caption": j["caption_video" if slot == "video" else "caption_reel"]})
        changed = True
    if changed:
        json.dump(queue, open(QUEUE, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()

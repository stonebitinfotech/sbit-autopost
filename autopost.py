"""Post the next queued video to Instagram as a Reel via Meta's official Instagram API.

Usage:  python autopost.py --slot reel|video [--dry-run]
Env:    IG_USER_ID, IG_TOKEN, PAGES_BASE (e.g. https://yourname.github.io/sbit-autopost)
        REPEAT=1 to start the queue again once every item in a slot has been posted.
Stdlib only, no pip install needed.
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

# Instagram-login tokens (IG...) use graph.instagram.com; Facebook / Business
# System User tokens (EAA...) use graph.facebook.com. Same endpoints on both.
_DEFAULT_HOST = "graph.facebook.com" if os.environ.get("IG_TOKEN", "").strip().startswith("EAA") else "graph.instagram.com"
GRAPH = os.environ.get("IG_GRAPH") or f"https://{_DEFAULT_HOST}/v25.0"
HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE, POSTED = os.path.join(HERE, "queue.json"), os.path.join(HERE, "posted.json")


def api(method, path, **params):
    params["access_token"] = os.environ["IG_TOKEN"].strip()
    data = urllib.parse.urlencode(params).encode()
    url = f"{GRAPH}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Instagram API error on {path}: {e.code} {e.read().decode()[:600]}")


def url_ok(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            return r.status == 200, r.headers.get("Content-Type", "")
    except Exception as e:
        return False, str(e)


def pick(slot, queue, posted):
    items = [q for q in queue if q["slot"] == slot]
    done = {p["id"] for p in posted}
    fresh = [q for q in items if q["id"] not in done]
    if fresh:
        return fresh[0]
    if os.environ.get("REPEAT") == "1" and items:
        last = {p["id"]: p["at"] for p in posted}
        return min(items, key=lambda q: last.get(q["id"], ""))
    return None


def summary(msg):
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(msg + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True, choices=["reel", "video"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    queue = json.load(open(QUEUE))
    posted = json.load(open(POSTED)) if os.path.exists(POSTED) else []
    item = pick(a.slot, queue, posted)
    if not item:
        summary(f"⚠️ No '{a.slot}' videos left in queue.json. Add new ones (or set REPEAT=1).")
        sys.exit(1)

    tags = re.findall(r"#\w+", item["caption"])
    if len(tags) > 5:
        sys.exit(f"{item['id']}: {len(tags)} hashtags; Instagram allows max 5.")
    if len(item["caption"]) > 2200:
        sys.exit(f"{item['id']}: caption over 2,200 characters.")

    video_url = f"{os.environ['PAGES_BASE'].rstrip('/')}/{urllib.parse.quote(item['file'])}"
    for _ in range(20):  # Pages can take a few minutes after a deploy
        ok, info = url_ok(video_url)
        if ok or a.dry_run: break
        time.sleep(30)
    print(f"Next {a.slot}: {item['id']} -> {video_url} ({'reachable' if ok else 'NOT reachable'}: {info})")
    if not ok:
        sys.exit("Video URL is not public yet. Check GitHub Pages is on and has finished deploying.")
    if a.dry_run:
        summary(f"✅ Dry run OK: would post **{item['id']}** ({item['file']})")
        return

    uid = os.environ["IG_USER_ID"]
    c = api("POST", f"{uid}/media", media_type="REELS", video_url=video_url,
            caption=item["caption"], share_to_feed="true", thumb_offset=str(item.get("thumb_offset_ms", 2000)))
    cid = c["id"]; print("Container", cid)

    for _ in range(40):  # up to ~10 min
        time.sleep(15)
        st = api("GET", cid, fields="status_code,status")
        print("status:", st.get("status_code"))
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram could not process the video: {st}")
    else:
        sys.exit("Timed out waiting for Instagram to process the video.")

    pub = api("POST", f"{uid}/media_publish", creation_id=cid)
    mid = pub["id"]
    link = api("GET", mid, fields="permalink").get("permalink", "")
    posted.append({"id": item["id"], "slot": a.slot, "file": item["file"], "media_id": mid,
                   "permalink": link, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    json.dump(posted, open(POSTED, "w"), indent=2, ensure_ascii=False)
    left = sum(1 for q in queue if q["slot"] == a.slot and q["id"] not in {p["id"] for p in posted})
    summary(f"✅ Posted **{item['id']}** → {link}\n\n{left} '{a.slot}' item(s) left in queue.")


if __name__ == "__main__":
    main()

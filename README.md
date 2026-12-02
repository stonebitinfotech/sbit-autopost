# Sbit Instagram auto-poster: fully automatic

Every day, with nothing for you to do:
- **11:53 AM IST:** when the queue runs low, GitHub **makes a new 60s video and a 15s reel** (voiceover, captions, music, 60fps) from the script bank, publishes them, then **posts the video**.
- **7:23 PM IST:** **posts the reel**.

It posts the 12 ready-made videos in `videos/` first, then makes new ones from the 20 scripts in `studio/scripts/` (20 more days).
It runs free on GitHub Actions and uses Meta's official Instagram API.

```
videos/            ready-made videos (posted first)
studio/            video maker: scripts/, fonts/, engine, voice, music
queue.json         what gets posted, in order (new videos are added automatically)
posted.json        log of posts with links
autopost.py        posts to Instagram
.github/workflows/ daily schedule + weekly token refresh
```

---

## 1. Instagram account
Instagram → Settings → **Account type and tools** → switch to **Professional** (Business or Creator).

## 2. Meta developer app (one-time; no App Review needed for your own account)
1. Go to **developers.facebook.com** → My Apps → **Create app**.
2. Use case: **Manage messaging & content on Instagram** → finish creating.
3. Open **Use cases → Customize → API setup with Instagram login**.
4. Check that `instagram_business_basic` and `instagram_business_content_publish` are listed.
5. **App roles → Roles → Add people → Instagram Tester**, and enter your Instagram username.
   Then in the Instagram app go to **Settings → Website permissions → Apps and websites → Tester invites** and **Accept**.
6. Back in **API setup with Instagram login → Generate access tokens → Add account**, log in and allow.
   Copy the **access token** and the **Instagram user ID**.

> Your account has a role on your own app, so Standard Access is enough and the app can stay in Development mode.

## 3. GitHub repo
1. Create a **public** repo named `sbit-autopost` and push this folder (including the hidden `.github` folder):
   ```bash
   cd sbit-autopost
   git init && git add -A && git commit -m "Sbit autopost"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/sbit-autopost.git
   git push -u origin main
   ```
2. Repo **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## 4. Secrets and variables
Repo **Settings → Secrets and variables → Actions**

| Type | Name | Value |
|---|---|---|
| Secret | `IG_USER_ID` | Instagram user ID from step 2 |
| Secret | `IG_TOKEN` | Access token from step 2 |
| Secret | `GH_PAT` | GitHub fine-grained token, **this repo only**, permission **Secrets: Read and write** (the weekly job uses it to save the renewed Instagram token) |
| Variable | `PAGES_BASE` | `https://YOUR_USERNAME.github.io/sbit-autopost` |
| Variable | `REPEAT` *(optional)* | `1` = once everything has been posted, start the queue again instead of stopping |

## 5. Test, then let it run
1. **Actions** tab → enable workflows.
2. **Instagram auto-post → Run workflow**, choose slot `video`, keep **dry_run ticked**. It publishes the site and ends with ✅ "Dry run OK".
3. Run it again with **dry_run unticked** to post for real. The run summary shows the Instagram link.
4. Run **Refresh Instagram token** once to check that `GH_PAT` works.

That's it. It now runs every day by itself.

## Good to know
- Making a new 60s video + reel takes about 5–10 minutes on GitHub's free runners.
- When all 20 scripts have been used, you get a warning and a failed-run email. Add new scripts to `studio/bank.py` (copy an existing one and change the lines), run `python studio/bank.py`, and push. Or set `REPEAT=1` to post the same videos again.
- GitHub may start scheduled runs 5–30 minutes late.
- Change the post times in `autopost.yml` (UTC; IST = UTC + 5:30). If you change the first cron line, update the `SLOT:` line that mentions it.
- Captions can have max 5 hashtags (Instagram's limit); the script refuses more.
- Fonts are open-source (SIL OFL). Music is synthesized and the voice is AI-generated, so there are no copyright claims.

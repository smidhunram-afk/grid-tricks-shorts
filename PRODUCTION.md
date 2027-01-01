# Grid Tricks – how Shorts are made and posted

## UPLOAD PAUSE (23-26 Dec 2026, over: uploads resumed 26 Dec, kept for history)
- Zapier caps the YouTube upload action at 5 attempts in a rolling 24 hours on Free/Trial plans, and failed attempts count. The hourly retries kept the limit from ever clearing.
- Until 24 Dec 2026 11:45am Darwin, keep `queue/` empty so the workflow attempts nothing. Ready Shorts wait in `hold/` (23, 24, 25; 22 was uploaded by Midhun in Studio on 23 Dec). The daily run on 24 Dec puts any new Short in `hold/`, not `queue/`.
- 24 Dec test: Zapier's own throttle had cleared, but the 12pm upload of 23 failed with "429 (Too Many Requests)" (likely the shared YouTube upload quota Zapier support mentioned). Queue emptied again; waiting on Zapier support. Ready Shorts stay in `hold/` until Midhun says to resume.
- 25 Dec: a test upload of 23 at 12pm failed again (429), but the long video L02 uploaded fine through Zapier at 9pm. 26 Dec daily check: still paused, `hold/` has 3 Shorts (no new ones made), L02 added to the Formulas playlist.

## UPLOAD PAUSE AGAIN (from 28 Dec 2026)
- 27 Dec: every slot failed for 24. 7am slot: YouTube "429 (Too Many Requests)"; the hourly retries then hit Zapier's "throttled without retry" cap (12pm and 6pm slots). Nothing posted since 23 on 26 Dec 8pm.
- 28 Dec daily run: per the queue rules, moved 24, 25, 26 from `queue/` to `hold/` so the workflow stops burning upload attempts. No new Shorts made while paused. Waiting for Midhun to check youtube.com/verify, reconnect YouTube in Zapier and say when to resume; then move `hold/` back into `queue/` (lowest number first).
- 29 Dec daily run: still paused. `queue/` empty, so the hourly Zapier runs all finished without trying an upload; nothing posted on 28 Dec. `hold/` still has 24, 25, 26 (3 = queue target), so no new Shorts made. No new public videos, no viewer comments, playlists already complete.
- 30 Dec daily run: still paused. `queue/` empty, all hourly Zapier runs finished without an upload attempt; nothing posted on 29 Dec. `hold/` still has 24, 25, 26, so no new Shorts made. No new public videos or viewer comments.
- 31 Dec daily run: still paused. `queue/` empty, all hourly Zapier runs finished without an upload attempt; nothing posted on 30 Dec. `hold/` still has 24, 25, 26, so no new Shorts made. No new public videos or viewer comments; playlists and pinned comments already up to date.
- 1 Jan 2027 daily run: still paused. `queue/` empty, all hourly Zapier runs finished without an upload attempt; nothing posted on 31 Dec. `hold/` still has 24, 25, 26, so no new Shorts made. No new public videos or viewer comments; playlists and pinned comments already up to date.
- 2 Jan 2027 daily run: still paused. `queue/` empty, all hourly Zapier runs finished without an upload attempt; no Shorts posted on 1 Jan (long video L03 uploaded fine through Zapier that evening). `hold/` still has 24, 25, 26, so no new Shorts made. Added L03 to the Formulas playlist. No viewer comments.

## Posting (automatic, Zapier)
- Zapier workflow "Grid Tricks – Post Next Short" checks every hour and posts at 7am, 12pm, 6pm Darwin time until 13 Jan 2027, then 12pm daily from 14 Jan 2027.
- It takes the lowest-named `queue/NN-slug.mp4`, uses `queue/NN-slug.json` (`title`, `description`) for the YouTube title/description, posts it public, then deletes both files from `queue/`.

## Queue rules
- Uploads resumed on 26 Dec 2026 after YouTube's 429 block. If `hold/` has Shorts, move them into `queue/` first (lowest number first) before making new ones, and count them towards the queue target. If uploads start failing with 429 again, move queued Shorts back to `hold/` and tell Midhun.
- File names: `NN-short-slug.mp4` + `NN-short-slug.json`, NN = next number after the highest used (see `posted/README.md` and `queue/`). Lowercase letters, digits and hyphens only.
- JSON: `{"title": "...", "description": "...", "tags": [...]}`.
  - Title (<= 100 chars, no hashtags, no leading number): start with the search phrase people type, then the hook. E.g. "Excel Flash Fill: split 500 names in 1 second (Ctrl+E)". Always include "Excel" and the feature/shortcut name.
  - Problem-first titles (trial from 22 Dec 2026, Midhun approved): when a trick fixes a problem people actually search for, open the title with that problem as a short question, then the fix. E.g. "Excel VLOOKUP not working? Fix #N/A from hidden spaces with TRIM" or "Excel showing hashtags instead of numbers? Fix it with AutoFit". Aim for about half of new Shorts. Keep the plain "Excel FEATURE: result" style for tricks that don't fix a clear problem, and never invent a problem just to fit the style. The weekly check compares the two styles.
  - Description: line 1 = one plain sentence with the keywords ("Excel tip: use X to Y..."). Blank line. "One Excel trick a day. Follow Grid Tricks for more." + the "Works in ..." line. Blank line. "Which trick should I do next? Tell me in the comments." If STORE_URL below is set, add a final line "Free Excel cheat sheet + templates: <STORE_URL>".
  - Never use < or > anywhere in the title or description: YouTube rejects the upload ("invalid video description"). Write menu paths in words, e.g. "open the Data tab and click Data Validation".
  - Tags: 6-10 lowercase search terms (excel, excel tips, excel tricks, the feature name, its shortcut, excel for beginners, spreadsheet tips). Under 500 characters total.
- STORE_URL: (not set yet)
- Every Short ends with the comment prompt "Which trick should I do next? Tell me in the comments" (built into `outro()` in gt_engine.py).
- Pinned comment (since 22 Dec 2026, Midhun asked): for every new Short, add a ready-to-copy comment at the top of `pinned-comments.md` (heading "NN – title", then the comment in a code block so it copies easily on a phone). The daily promotion step posts it on YouTube (see Promotion); Midhun only pins it, because YouTube doesn't let apps pin comments. Don't put it in the queue JSON. Make it specific to that Short's trick and easy to answer in one or two words (yes/no, pick one, "have you ever...?"). Don't ask "which trick next": the video and description already ask that. One emoji at most, plain friendly wording, no links.
- Target queue size: 3 Shorts before 14 Jan 2027 (Darwin), 2 Shorts from 14 Jan 2027.

## Making a Short
- Engine: `tools/gt_engine.py` (1080x1920, 30fps, dark theme, Inter font, original music + synced SFX, loudness -14 LUFS).
- Music: every Short gets its own original track. `make_audio` picks style (lofi, house, synthwave, pluck, pop, tropical), a repeating melody hook,, key, tempo and chord progression from the Short's number, read from the output file name (render as `outNN`). Neighbouring Shorts always get a different style. Never hard-code `music_seed` to reuse a track. Needs `pip install cairocffi numpy --break-system-packages` and ffmpeg.
- Copy the pattern of `tools/short02_ctrl_t.py` / `tools/short03_flash_fill.py`: hook (0-3s) → old way (3-8s) → new way with keycaps/animated sheet (8-15s) → 3 benefit ticks (15-21s) → outro "Follow for 1 Excel trick a day" + "Save this for later".
- Run with stills first (`python3 tools/shortNN_x.py stills/x 1.5 6 10 14 18 22`), look at them, then render (`python3 tools/shortNN_x.py outNN` → `outNN.mp4`).
- Accuracy rules: every formula, shortcut, result and version claim must be correct. Compute sheet numbers in code. If unsure a shortcut/function exists in the stated versions, pick a different trick. General Excel tips only, never financial advice.
- Style: plain, natural wording. No hashtags in titles. No copyrighted music or images.

## Promotion (daily task, after queueing Shorts)
- Playlists (public, made 22 Dec 2026). Every Short goes in exactly one:
  - `PLZKRT_OrRWjU` "Excel Formulas in 60 Seconds": formula Shorts (XLOOKUP, SUMIFS, TRIM...)
  - `PLJ5F0VXDaoro` "Excel Shortcuts That Save Time": keyboard shortcut Shorts (Ctrl+T, F4, Alt+=...)
  - `PLTRmKzWZT6t0` "Everyday Excel Tips": tools and features (drop-downs, Freeze Panes, conditional formatting...)
  Each day, list the uploads playlist `UUJUv1CHMKY6nPxVwuUJbuDw` and the 3 playlists with the Zapier YouTube API request actions, and add any public Short that isn't in a playlist yet (POST playlistItems). Never add a video twice; check the item lists first. Long videos go in the matching playlist too.
- Pinned-comment posts (Midhun asked, 22 Dec 2026): for every public Short in the uploads playlist whose entry in `pinned-comments.md` isn't marked "Posted on YouTube" yet, post its comment from the channel with the Zapier YouTube API request action (POST commentThreads, part=snippet, body snippet.videoId + snippet.topLevelComment.snippet.textOriginal = the exact text in the code block). Check first that the channel hasn't already commented on that video, so nothing is posted twice. Then add "Posted on YouTube DATE, video ID. Pin it: open the Short in YouTube Studio, tap the three dots on the comment, choose Pin." under that entry. If any were posted, tell Midhun in the run's message which Shorts have a comment waiting to be pinned.
- Comment replies: list new top-level comments on the channel (GET commentThreads with allThreadsRelatedToChannelId=UCJUv1CHMKY6nPxVwuUJbuDw) and reply (POST comments, part=snippet, parentId) to any from the last few days that has no reply from the channel yet. Rules: short, friendly, plain English, actually answers the question; correct Excel facts only (check versions); no links unless STORE_URL is set; never argue; skip spam, abuse and bots (don't reply, don't delete). If someone asks for a trick, thank them, say it's on the list, and add it to the Trick list below (mark "requested in comments"). Requested tricks go to the front of the list if they pass the accuracy rules. At most 15 replies a day. Log replies in `analytics/comment-log.md` (date, video, comment gist, reply gist) so nothing is answered twice.
- Never comment on other channels, never use sub-for-sub, never buy views or engagement.

## Long videos (weekly, uploaded by the weekly task)
- Horizontal 1920x1080 problem-solving videos, about 2-3 minutes, one a week on top of the daily Shorts. Template: `tools/gt_long.py`; copy the pattern of `tools/long01_clean_export.py` (scenes: hook, the problem, 3-4 numbered steps, recap, outro; narration windows in `NARR`; captions with `cap`). Render stills first and check them, then render `outLNN`.
- Never put long videos in `queue/`: the Zapier workflow would post them as Shorts. Since 22 Dec 2026 Midhun wants Claude to upload them: the weekly task commits the .mp4 to `long/` for a moment, uploads it with the Zapier YouTube "Upload Video" action from its raw.githubusercontent.com link (public, category 27 Education, not made for kids), then deletes the .mp4 from the repo. Check the uploads playlist first so nothing is posted twice. Zapier's trial and free plans allow only 5 YouTube uploads a day, and the Shorts use up to 3 of those. So if the uploads playlist shows 3 or more uploads in the last 24 hours, don't upload through Zapier: send Midhun the file and paste-ready text to upload himself in YouTube Studio (uploads he makes in Studio don't count against Zapier's limit). Retry a failed upload only once; if YouTube still refuses (429 = upload limit), send Midhun the file and paste-ready text to upload himself. Metadata goes in `long/LNN-slug.json` (same JSON shape and title/description rules as the Shorts, but the description ends with "New Excel fix every week, plus a quick trick every day in Shorts."). About 2 Zapier tasks a week.
- Narrated with a natural voice (Kokoro-82M, Apache-2.0, run locally, voice af_heart: the female voice Midhun chose on 22 Dec 2026). Setup: `pip install kokoro-onnx soundfile scipy --break-system-packages`; `npm pack kokoro-q8-shards kokoro-js@1.2.1`; join `kokoro-q8.part0-5.bin` into `kokoro-q8.onnx` (sha256 fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478); save the `voices/*.bin` files (float32, 510x1x256 each) into `voices.npz`; point `GT_TTS_DIR` at that folder.
- Every long video uses the same theme tune (`theme_stems` in gt_long.py) so viewers recognise it; the music dips under the voice. Write narration for the ear ("A two", "sum ifs").

### Long video topics (status)
| # | Topic | Status |
|---|---|---|
| L01 | Clean a messy export: TRIM/PROPER, Paste Values, Remove Duplicates, UNIQUE + SUMIFS | posted 22 Dec 2026 (Midhun uploaded it himself; https://www.youtube.com/watch?v=XUbXiQaNEYk) |
| L02 | VLOOKUP or XLOOKUP showing #N/A? The 4 usual causes and fixes (exact match, extra spaces, numbers stored as text, value really missing) | posted 25 Dec 2026 (uploaded via Zapier; https://www.youtube.com/watch?v=Hj8verInRbI) |
| L03 | Build a simple monthly budget: categories, SUMIFS, over-budget in red | posted 1 Jan 2027 (uploaded via Zapier; https://www.youtube.com/watch?v=UCP5YkOiNIQ; in Formulas playlist) |
| L04 | Turn a long list into a summary with a PivotTable | todo |
| L05 | Overdue invoice tracker: days overdue with TODAY, COUNTIFS, conditional formatting | todo |
| L06 | Compare two lists and find what's missing (XLOOKUP or COUNTIF) | todo |
| L07 | Timesheet: add up hours past 24 with [h]:mm and work out overtime | todo |

## Trick list (status)
Order matters: work top to bottom. The weekly performance check may move tricks up the list when a topic clearly does better (e.g. more shortcuts if shortcut Shorts win).
Performance note (28 Dec 2026 check): keyboard-shortcut Shorts get the most views two weeks running (avg 249 vs 184 for formulas and 177 for tools, Shorts 06-22), so shortcuts are moved up; formula Shorts are watched for longer (66% vs 58%), so keep mixing them in.
| # | Trick | Status |
|---|---|---|
| 01 | XLOOKUP vs VLOOKUP | posted |
| 02 | Ctrl+T format as table | posted |
| 03 | Flash Fill (Ctrl+E) | posted |
| 04 | UNIQUE (remove duplicates with a formula) | posted |
| 05 | SUMIFS (total by supplier and month) | posted |
| 06 | Ctrl+; (insert today's date) | posted |
| 07 | FILTER (list that updates itself) | posted |
| 08 | Conditional formatting: overdue invoices in red | posted |
| 09 | TEXTSPLIT (Excel 365) | posted |
| 10 | F4 to lock cell references ($) | posted |
| 11 | Alt+= AutoSum | posted |
| 12 | Go To Special > Blanks (delete blank rows) | posted |
| 13 | IFERROR to hide #N/A | posted |
| 14 | COUNTIFS with two conditions | posted |
| 15 | Freeze Panes | posted |
| 16 | Ctrl+Shift+L filters | posted |
| 17 | Data validation drop-down list | posted |
| 18 | TRIM to fix lookups broken by spaces | posted |
| 19 | EOMONTH month-end dates | posted |
| 20 | Paste Special > Values (Ctrl+Alt+V) | posted |
| 21 | SORTBY | posted (Midhun uploaded in Studio 23 Dec 2026 while Zapier uploads were throttled; https://www.youtube.com/watch?v=MutoUaeuX8I) |
| 22 | AutoFit columns (fix ##### cells) | posted (Midhun uploaded in Studio 23 Dec 2026; https://www.youtube.com/watch?v=UwNfe2WNRvc) |
| 23 | Ctrl+D fill down (Ctrl+R fill right) | posted (26 Dec 2026 8pm via Zapier; https://www.youtube.com/watch?v=9nDBM7m_dxk) |
| 24 | Ctrl+Arrow keys: jump to the end of your data | queued (in hold/ during the 28 Dec upload pause) |
| 25 | Numbers stored as text? Convert to Number (green triangle) | queued (in hold/ during the 28 Dec upload pause) |
| 26 | Alt+Enter: new line inside a cell | queued (in hold/ during the 28 Dec upload pause) |
| 27 | Ctrl+1 Format Cells | todo |
| 28 | Excel showing formulas instead of results? Ctrl+` (show/hide formulas) | todo |
| 29 | Ctrl+Space / Shift+Space: select a whole column or row | todo |
| 30 | Ctrl+Shift+= / Ctrl+-: insert or delete rows in 1 second | todo |
| 31 | Remove Duplicates (Data tab) | todo |
| 32 | TEXTJOIN to combine a list with commas | todo |
| 33 | Ctrl+Shift+$ / Ctrl+Shift+%: currency and percent format in 1 second | todo |

---
name: "video-style"
description: "[your name]'s talking-head reel style: chest captions, top-of-frame image cards, smooth mini chart, logo tiles, agent-talk animation. Use for /video-style or editing his Instagram/short-form clips."
---

# Video Style — [your name]'s talking-head reels

Vertical 1080x1920, 30fps, selfie-cam talking head. Clean, minimal, no filler motion.

## Ground rules

- Do only what he asks. No extra animations, zooms, transitions, sound effects, emojis, B-roll or music unless told.
- Never cover or remove him. Overlays live in the empty top of the frame (y 140-850); his head starts around y 900.
- Follow his script order. Re-order clips to match; pick the cleanest take of duplicated lines (prefer the take that contains words he specifically referenced).
- Cut dead air: trim head/tail silence, remove false starts and long pauses inside clips (gaps > ~0.6s get tightened to ~0.2-0.3s). Hard cuts only, 20-30ms audio fades at each cut to avoid clicks.
- Captions follow what he actually says, not the script. Flag any words you're unsure about.
- Don't download ML models. Use what's installed (ffmpeg, PIL, numpy, pocketsphinx's bundled model for forced alignment).
- Always use real brand logos, never placeholder tiles. Look in `~/Videos/insta/logos/` first ([your company], Granola, Linux, Gmail, Slack, Obsidian, Anarlog, GitHub, Claude, Claude Code, Codex, ChatGPT, Kimi, Superwhisper, Vercel, Supabase, Mobbin, PostHog, OVHcloud), then search his machine (`find ~ -iname '*<name>*'` for png/svg/jpg). If a logo is still missing, download it from Wikimedia Commons (`upload.wikimedia.org/.../thumb/...svg/500px-<name>.svg.png`; other sizes return 400) and save it into that logos folder. Glyph logos go on a white rounded tile with ~20% padding.
- [your company] logo: always use `~/Videos/insta/logos/company_logo.png` (your high-res company logo). Not `company.png`, `company_wordmark.png` or the low-res `company_logo_small.png`. Show it as a card, scaled to ~500-600px wide, rounded (r 24) + shadow, top-center, fading in on the word "[your company]" (or where he points), not squeezed into a 150px logo tile.
- GitHub / project board: when he mentions GitHub, the project board, issues, tasks, the issue tree or "the board", show the real board UI, not just the GitHub logo. Use `~/Videos/insta/screens/github_project_board.png` (1080x898, dark GitHub Projects table: parent issue with sub-issues, Status pills like Done / In review). Show it as a screenshot card, ~650px wide, rounded + shadow, top-center, fading in on the word. For animated board graphics (agents moving card to card, issues splitting into a tree, comments stacking), build them in this same dark GitHub Projects look: near-black background, gray grid rows, green open-issue circles, purple/green PR icons, small colored status pills. Other screenshots he provides go in `~/Videos/insta/screens/`.
- Personal GitHub / commits / contributions: when he mentions his personal GitHub, his commits, contributions or how much he's shipped, show his real contribution graph from github.com/[your-github], taken fresh for each video (the number changes daily). Screenshot it with headless Chrome in dark mode, then crop to just the "N contributions in the last year" heading plus the green grid, matching `~/Videos/insta/screens/github_contributions/github_contributions_2026-12.png`:
  ```bash
  google-chrome --headless=new --disable-gpu --hide-scrollbars --force-dark-mode --blink-settings=preferredColorScheme=0 --force-device-scale-factor=2 --window-size=1280,1200 --virtual-time-budget=8000 --screenshot=gh.png https://github.com/[your-github]
  convert gh.png -crop 1520x404+690+1296 +repage github_contributions_<YYYY-MM-DD>.png
  ```
  Look at the crop before using it; if GitHub's layout moved, adjust the crop so it's the heading plus grid and nothing else. Save it in `~/Videos/insta/screens/github_contributions/`. Show it as a screenshot card, ~960px wide (it's small text, so go wide; that's why it's shot at 2x), rounded + shadow, top-center, fading in on the word about commits or GitHub.
- He wants it fast. Preview a few frames, then render; don't over-iterate.

## Use Sonnet subagents

Do the heavy work in Sonnet subagents (Agent tool, `model: "sonnet"`), run in parallel in the background:

- **Clip agent:** trims, tightens pauses, force-aligns and cuts the clips into `base.mp4`, and writes `words.json` (global word times) and `segments.json`. Give it the chosen clips in script order.
- **Graphics agent:** builds each on-screen graphic as a function `fn(t, dur, cues) -> RGBA 1080x1920 layer` in `gfx.py`, renders preview stills, looks at them and fixes them. Give it this skill's path, the logo files, and what each graphic should show.

You (the main agent) pick the clips and takes from the transcripts, write both briefs, then wire the graphics to the word times, add captions, check the previews and render.

## Pipeline

1. Stage clips from `~/Videos/insta/newest` (always look there first; no need to ask). If it's missing, empty, or it's unclear which files belong to this video, tell him and ask. `ffprobe` each (iPhone .MOV are 1920x1080 with -90 rotation; ffmpeg auto-rotates to 1080x1920).
2. Transcribe each clip with Superwhisper (see Transcription below) to map clips to script lines and find false starts. `silencedetect=n=-35dB:d=0.4` for speech bounds.
3. Write an edit list: (clip, in, out, alignment text, caption text). Numbers spelled out in alignment text ("four point seven"), digits in captions ("4.7").
4. Forced-align each segment with pocketsphinx (two passes: `set_align_text` → decode → `set_alignment()` → decode → `get_alignment()`). Add OOV words with `add_word(word, phones, True)` (e.g. agentic `AH JH EH N T IH K`, handoffs `HH AE N D AO F S`, codebases `K OW D B EY S IH Z`). If alignment fails, the text doesn't match the audio — fix the text.
5. Cut each segment: `-vf scale=1080:1920,fps=30,format=yuv420p`, `afade` in/out, libx264 crf 16, aac 192k 48k stereo. Concat with the concat demuxer → `base.mp4`. Track global start of each segment from real output durations.
6. Render overlays in Python (PIL, RGBA per frame), pipe raw frames into ffmpeg and `overlay` onto base.mp4. Preview stills first (`pv_*.jpg`), then full render.
7. Make the cover frame (see Cover frame below) and put it in as the video's first frame.
8. Deliver: final under 20MB for the folder (two-pass x264 ~1400k video, aac 128k). Write it back to his folder, with `cover.jpg` next to it.

## Transcription (Superwhisper)

Use his installed Superwhisper app for the words; it returns no timestamps, so pocketsphinx forced alignment (step 4) still does the timing. Extract audio first (`ffmpeg -i clip.MOV -vn -ac 1 -ar 16000 clip.wav`), then transcribe one clip at a time:

```python
import json, subprocess, time

def sw(*args):
    return json.loads(subprocess.check_output(["superwhisper", *args]))

def transcribe(wav):  # absolute path
    sid = sw("transcribe", wav)["session_id"]
    for _ in range(240):
        last = sw("status").get("last") or {}
        if last.get("session_id") == sid:
            return last["raw"]
        time.sleep(0.5)
    raise TimeoutError(f"superwhisper gave no result for {wav}")
```

- Use `raw`, never `text`: `text` is cleaned up and silently drops false starts and repeated takes.
- `raw` can still omit "um"s, and writes numbers as digits (spell them out for alignment text).
- If Superwhisper fails, fall back to pocketsphinx and tell him.

## Captions

- Font: Inter Bold, 66px, white, 5px black stroke, plus a soft drop shadow (black @150 alpha, 7px stroke, Gaussian blur 6, offset +4px y).
- Position: centered horizontally, center at y=1585 (upper chest).
- Chunks of 1-3 words, max ~18 chars. Break on punctuation, on gaps > 0.3s, and at segment boundaries.
- No animation — cut on. A chunk shows from its first word's start until the next chunk starts (or last word end + 0.15s if the gap is > 0.6s).
- Strip quotes and trailing periods/commas. Keep ? only if natural.

```python
def cap_img(txt):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = d.textbbox((0, 0), txt, font=cap_font, stroke_width=5)
    pad = 30
    im = Image.new("RGBA", (bb[2]-bb[0]+2*pad, bb[3]-bb[1]+2*pad), (0,0,0,0))
    sh = Image.new("RGBA", im.size, (0,0,0,0))
    ImageDraw.Draw(sh).text((pad-bb[0], pad-bb[1]+4), txt, font=cap_font, fill=(0,0,0,150), stroke_width=7, stroke_fill=(0,0,0,150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad-bb[0], pad-bb[1]), txt, font=cap_font, fill=(255,255,255,255), stroke_width=5, stroke_fill=(0,0,0,255))
    return im
```

## Overlay look

- Everything top-center, between y 150 and ~550.
- Cards: rounded corners (r 22-26), soft drop shadow (blur 16, 8px down, alpha 110). Dark UI cards: fill (18,18,20,225), 2px outline white @40 alpha.
- Only motion: 0.18s linear fade in/out. Timed to the exact word he says (from alignment), held until the line/thought ends.
- Screenshots he provides: scale to 600-700px wide, rounded + shadow, fade in at the word.

```python
def fade(t, s, e, d=0.18):
    if t < s or t > e: return 0.0
    return max(0.0, min(1.0, (t-s)/d, (e-t)/d))

def ease(x): x = max(0., min(1., x)); return 1 - (1-x)**3

def rounded(im, r, shadow=True):
    im = im.convert("RGBA")
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1), r, fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
    if not shadow: return im
    pad = 40
    out = Image.new("RGBA", (im.width+2*pad, im.height+2*pad), (0,0,0,0))
    sm = Image.new("L", out.size, 0); ImageDraw.Draw(sm).rounded_rectangle((pad,pad+8,pad+im.width,pad+im.height+8), r, fill=110)
    out = Image.merge("RGBA", (Image.new("L",out.size,0),)*3 + (sm.filter(ImageFilter.GaussianBlur(16)),))
    out.alpha_composite(im, (pad, pad))
    return out
```

## Mini chart ("usage going up")

Small dark card, 470x250, top-center. Label (Inter SemiBold 22, gray 170,170,178), value counting up (Inter Bold 40, white), exponential line drawing left→right with ease-out-cubic over the line's duration. Blue line (90,170,255) 5px, faint fill under it (80,160,255,55), white dot at the tip. Render at 3x and downscale with LANCZOS for smooth, non-jagged edges.

```python
CW, CH, SS = 470, 250, 3
def chart(p, label="Token usage", final=4.7, unit="B"):
    w, h = CW*SS, CH*SS
    im = Image.new("RGBA", (w, h), (0,0,0,0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1), 26*SS, fill=(18,18,20,225), outline=(255,255,255,40), width=2*SS)
    d.text((26*SS, 20*SS), label, font=cf_l, fill=(170,170,178))
    d.text((26*SS, 50*SS), f"{final*ease(p):.1f}{unit}", font=cf_v, fill=(255,255,255))
    x0, x1, y0, y1 = 26*SS, w-26*SS, h-26*SS, 110*SS
    n = 120; k = max(2, int(n*ease(p)))
    xs = np.linspace(0, 1, n)[:k]; ys = (np.exp(3.2*xs)-1)/(math.e**3.2-1)
    pts = [(x0+(x1-x0)*x, y0-(y0-y1)*y) for x, y in zip(xs, ys)]
    fill = Image.new("RGBA", (w, h), (0,0,0,0))
    ImageDraw.Draw(fill).polygon(pts + [(pts[-1][0], y0), (pts[0][0], y0)], fill=(80,160,255,55))
    im.alpha_composite(fill)
    d.line(pts, fill=(90,170,255), width=5*SS, joint="curve")
    ex, ey = pts[-1]; r = 7*SS; d.ellipse((ex-r, ey-r, ex+r, ey+r), fill=(255,255,255))
    return rounded(im.resize((CW, CH), Image.LANCZOS), 26)
```
`p` = (t - start) / (duration - 0.4) so it finishes just before the fade out.

## Logo tiles ("show the X logo when I say X")

- 150px tiles, rounded r 34 + shadow, in one row at y=300, 200px apart, centered.
- Row slots are fixed (no shifting); each tile fades in at the exact word, all fade out together when the list ends.
- Logo files from him (`logos/<name>.png`, thumbnail to 150px). Placeholder until provided: white tile (255,255,255,235), r 36, name in Inter SemiBold 28, dark gray text.

## Agents talking (two logos)

700x230 strip at y=300: two 130px tiles at x=160 and x=540, dotted line between (6px dots every 28px, white @90 alpha). Every 1.4s a trail of 3 orange dots (217,119,87; radius 11/9/7, fading alpha) travels across with ease-out over 75% of the period, alternating direction; the receiving tile pulses scale +6% (sine) at arrival. Draw at 2x and downscale.

## Smooth zooms on emphasis (every video)

Dramatic push-ins on the talking-head video to make intense moments hit harder. They must be clearly visible but smooth, never a jump.

**Where**
- Build-ups and payoffs: the hook, big numbers ("eleven fifty a month"), rules ("no fallbacks"), coined names ("agent message board"), the punchline of a section, and words he leans on or slows down for. If the script has `ZOOM:` cues, use those first.
- Pick the word from `words.json`. A push-in starts about 0.3-0.5s before the emphasised word and reaches full zoom on it.
- Roughly one zoom every 6-10 seconds. Never two back to back. Skip zooms during a jump cut and the 0.3s around it.

**How it moves**
- Push in from 1.00 to 1.14 (strong moments like big numbers up to 1.18-1.20) over 0.5-0.8s. He wants them dramatic, not subtle.
- The hook gets the biggest zoom: start a slow push-in right at frame 0 and build to ~1.22 on the hook's key word (the big number or claim), hold through the line, then ease back over ~1s, hold through the end of the phrase, then ease back to 1.00 over 0.6-1.0s. For a long build-up, a slow drift from 1.00 to 1.06 over the whole sentence, ending on the key word.
- Easing: ease-in-out (cubic or sine) both ways. No linear ramps, no snap zooms, no overshoot.
- Anchor the zoom on his face, roughly the centre of the head (find it once per clip from a frame), not the frame centre, so his face stays put while the edges move.

**Implementation**
- Zoom only the base video (`base.mp4`) before compositing. Captions, cards, logos and GitHub animations stay fixed on top, unzoomed.
- Do it per frame in the Python render: `frame.transform(size, Image.AFFINE, (1/z, 0, cx - cx/z, 0, 1/z, cy - cy/z), Image.BICUBIC)` with float values, where (cx, cy) is the face anchor. Sub-pixel affine stays smooth. Don't use ffmpeg `zoompan`: it rounds to whole pixels and makes the picture shake.
- Check smoothness by viewing 3-4 consecutive preview frames around one zoom, or a short clip. If you see stepping or wobble, fix it before the full render.

## Animation library (GitHub-style visuals for code and agent workflows)

Whenever he talks about agents, the project board, issues, PRs, reviews, code logic, errors or CI, the visual is an animated piece of **real GitHub UI (dark theme)**, never generic boxes or diagrams. He approved this look; the earlier generic-diagram look was rejected.

- **Kit:** `~/Videos/insta/animations/gh_ui.py` (Primer dark colours, Noto Sans / DejaVu Sans Mono, octicons, and components: `project_table`, `comment`, `diff_view`, `checks_box`, `issue_header`, `status_pill`, `state_badge`, `label_chip`, `button`, `avatar`, `octocat`, `Frame`/`Sprite`/`place`, motion helpers, `preview`). Rules for building new ones: `~/Videos/insta/animations/BRIEF.md`.
- **Reference look (match this):** `REFERENCE_sample_table_comment.jpg`, `REFERENCE_sample_diff_checks.jpg` in that folder, plus the real board `~/Videos/insta/screens/github_project_board.png`. Backup copies of the kit, brief and references are in this skill's `animation-kit/` folder.
- **Agents are GitHub users with real logo avatars:** Opus orchestrator = Claude logo (`logos/claude.png`, user `opus-orchestrator`), Sonnet subagents = Claude Code mascot (`logos/claudeCode.png`, `sonnet-1`, `sonnet-2`…), reviewers = Claude logo (`claude-review-bugs`, `claude-review-security`). They act through GitHub: comments with a `bot` tag, assignments, status pills changing, PRs, reviews, checks.
- **Ready-made animations** (each `<name>/<name>.py` has `render(t, dur, cues)`, default `DUR`, and `CUES` saying which spoken word to pin each cue to): `orchestrator_handoff`, `issue_tree_split`, `function_registry`, `no_fallbacks`, `agent_message_board`, `agent_drift`, `pr_review_diff`, `prod_triage`, `meetings_to_prd`, `open_issue_context`. Pin cues to his word times from alignment and pass `dur` = how long that line lasts. Old rejected versions are in `_v1/`; don't use them.
- **New visual needed?** Build it with the kit following BRIEF.md (transparent background, top safe area x 40-1040 / y 120-780, real GitHub layouts and wording), look at the preview stills, then save it as a new folder in the library and add its name to the list above so it can be reused.

## Cover frame (every video)

Every video gets a cover: one cherry-picked frame of him talking, with a short, catchy title on it.

**Pick the frame**
- Candidates: sample about 3 frames per second from the talking-head parts of `base.mp4` (skip moments with overlays or cut-ins).
- Drop blurry ones: score sharpness on the face area (variance of the Laplacian, or PIL `ImageFilter.FIND_EDGES` mean). Keep the sharpest ~15%.
- Look at the shortlist yourself (contact sheet) and pick one where he looks good: mouth closed or a natural smile, not half open mid-word; eyes open and looking at the camera; head straight, not mid-blink or mid-gesture blur. Prefer frames in a pause between words or right at the end of a sentence.
- If nothing is clean, say so and show him the best 3–4 to choose from.

**The title**
- 2–5 words that sell the idea of the video and make people want to watch, not a plain label. Examples: "My AI dev workflow", "Agents that run themselves", "I don't write code anymore", "Hack your TV". Write 3 options, pick the strongest, and mention the others in the final message.
- Same look as the captions (Inter Bold, white, black stroke, soft drop shadow) but bigger: about 110–130px, max 2 lines, centered, in the top third (center around y=420) so it doesn't cover his face or the chest-caption spot. Key word can go in a second line for punch.
- No other overlays on the cover (no regular captions, cards or logos).

**Output**
- Save `cover.jpg` (1080x1920, quality 92) next to the final video.
- Also put the cover in as the very first frame of the video (one frame, ~0.033s, before the first spoken word) so apps that use the first frame as the default cover (Buffer, Instagram) show it.
- Show him the cover with the final video.

## Render loop

```python
ff = subprocess.Popen(["ffmpeg","-v","error","-y","-i","base.mp4",
    "-f","rawvideo","-pix_fmt","rgba","-s","1080x1920","-r","30","-i","-",
    "-filter_complex","[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]","-map","[v]","-map","0:a",
    "-c:v","libx264","-crf","18","-preset","medium","-c:a","copy","-movflags","+faststart","final.mp4"], stdin=subprocess.PIPE)
for i in range(int(dur*30)):
    ff.stdin.write(frame_at(i/30).tobytes())
ff.stdin.close(); ff.wait()
```

Cache caption images by text. ~95s video renders in ~5 min on 2 CPUs.

## Final message

Short: what's in, where it's saved, any caption words you're unsure of, and anything still placeholder.
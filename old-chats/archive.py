#!/usr/bin/env python3
"""Back up every Claude transcript on this machine into ~/claude-archive.

raw/      exact copies (rsync, never deletes, so chats survive even if the app removes them)
chats/    one readable Markdown file per session, grouped by account
INDEX.md  every session, newest first
Run by the claude-archive.timer systemd user timer every 2 hours."""
import json, glob, os, re, subprocess, datetime

H = os.path.expanduser("~")
OUT = f"{H}/claude-archive"
ACCOUNTS = {"aaaaaaaa": "you@example.com", "bbbbbbbb": "work@example.com", "cccccccc": "personal"}
CLIP_IN, CLIP_OUT = 600, 1500

def sh(*a): subprocess.run(a, check=False)

# 1. Raw copies
os.makedirs(f"{OUT}/raw/desktop", exist_ok=True)
sh("rsync", "-a", f"{H}/.claude/projects/", f"{OUT}/raw/projects/")
for prof in glob.glob(f"{H}/.config/Claude*"):
    for sub in ("claude-code-sessions", "local-agent-mode-sessions"):
        if os.path.isdir(f"{prof}/{sub}"):
            sh("rsync", "-a", "--mkpath", "--exclude", "rpm", f"{prof}/{sub}/", f"{OUT}/raw/desktop/{os.path.basename(prof)}/{sub}/")

# 2. Desktop session titles/accounts, keyed by transcript id
meta = {}
for f in glob.glob(f"{H}/.config/Claude*/*-sessions/*/*/local_*.json"):
    try: d = json.load(open(f))
    except Exception: continue
    if d.get("cliSessionId"):
        acct = f.split("/")[-3]
        meta[d["cliSessionId"]] = dict(title=d.get("title"), acct=ACCOUNTS.get(acct[:8], acct[:8]), t=d.get("lastActivityAt"))

def clip(s, n): s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False); return s if len(s) <= n else s[:n] + f" …[{len(s)-n} more chars]"

def render(path):
    out, first_user = [], None
    for line in open(path, errors="ignore"):
        try: e = json.loads(line)
        except Exception: continue
        if e.get("type") not in ("user", "assistant"): continue
        c = (e.get("message") or {}).get("content")
        blocks = [{"type": "text", "text": c}] if isinstance(c, str) else (c or [])
        for b in blocks:
            if not isinstance(b, dict): continue
            k = b.get("type")
            txt = re.sub(r"<system-reminder>.*?</system-reminder>", "", b.get("text", ""), flags=re.S).strip() if k == "text" else ""
            if txt:
                if e["type"] == "user" and first_user is None and not txt.startswith("<"): first_user = txt
                out.append(f"### {'You' if e['type']=='user' else 'Claude'}\n{txt}\n")
            elif k == "tool_use":
                out.append(f"> 🔧 **{b.get('name')}** `{clip(b.get('input'), CLIP_IN)}`\n")
            elif k == "tool_result":
                r = b.get("content")
                if isinstance(r, list): r = "\n".join(x.get("text", "") for x in r if isinstance(x, dict))
                out.append(f"<details><summary>result</summary>\n\n```\n{clip(r or '', CLIP_OUT)}\n```\n</details>\n")
    return "\n".join(out), first_user

# 3. Readable Markdown, only for transcripts that changed
rows = []
for path in glob.glob(f"{H}/.claude/projects/*/*.jsonl"):
    sid = os.path.basename(path)[:-6]
    m = meta.get(sid, {})
    acct = m.get("acct") or "cli"
    mtime = os.path.getmtime(path)
    when = datetime.datetime.fromtimestamp(mtime)
    title = m.get("title") or ""
    folder = f"{OUT}/chats/{acct}"
    os.makedirs(folder, exist_ok=True)
    existing = glob.glob(f"{folder}/*{sid[:8]}.md")
    if existing and os.path.getmtime(existing[0]) >= mtime and title and title in existing[0]:
        rows.append((mtime, acct, title, existing[0])); continue
    body, first = render(path)
    if not body.strip(): continue
    title = title or (first or "untitled").splitlines()[0][:70]
    safe = re.sub(r"[^\w .,()&'-]+", "", title).strip()[:80] or "untitled"
    dest = f"{folder}/{when:%Y-%m-%d} - {safe} - {sid[:8]}.md"
    for old in existing:
        if old != dest: os.remove(old)
    with open(dest, "w") as fh:
        fh.write(f"# {title}\n\nAccount: {acct} · Last activity: {when:%Y-%m-%d %H:%M} · Session: {sid}\nRaw: {path}\n\n{body}")
    rows.append((mtime, acct, title, dest))

# 4. Index
rows.sort(reverse=True)
with open(f"{OUT}/INDEX.md", "w") as fh:
    fh.write(f"# Claude chat archive\n\nUpdated {datetime.datetime.now():%Y-%m-%d %H:%M}. {len(rows)} sessions.\n\n")
    for t, acct, title, p in rows:
        fh.write(f"- {datetime.datetime.fromtimestamp(t):%Y-%m-%d %H:%M} · {acct} · [{title}]({os.path.relpath(p, OUT).replace(' ', '%20')})\n")

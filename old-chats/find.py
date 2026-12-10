#!/usr/bin/env python3
"""List/search Claude Desktop Code sessions from every local profile.
Usage: find.py                 -> list all sessions (newest last)
       find.py <words...>      -> only sessions whose title or transcript text contains all words
       find.py --dump <id>     -> print the readable conversation for a session id prefix"""
import json, glob, os, sys, datetime
H = os.path.expanduser("~")
ACCOUNTS = {"aaaaaaaa": "you@example.com", "bbbbbbbb": "work@", "cccccccc": "personal"}

def sessions():
    seen = set()
    for f in glob.glob(f"{H}/.config/Claude*/claude-code-sessions/*/*/local_*.json"):
        try: d = json.load(open(f))
        except Exception: continue
        cid = d.get("cliSessionId")
        if not cid or cid in seen: continue
        seen.add(cid)
        hits = glob.glob(f"{H}/.claude/projects/*/{cid}.jsonl")
        yield dict(t=d.get("lastActivityAt") or d.get("createdAt") or 0, acct=ACCOUNTS.get(f.split("/")[-3][:8], f.split("/")[-3][:8]),
                   title=d.get("title") or "", id=cid, path=hits[0] if hits else None)

def text(path):
    out = []
    for line in open(path, errors="ignore"):
        try: e = json.loads(line)
        except Exception: continue
        m = e.get("message") or {}
        if e.get("type") not in ("user", "assistant"): continue
        c = m.get("content")
        parts = [c] if isinstance(c, str) else [b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text"]
        s = "\n".join(p for p in parts if p).strip()
        if s: out.append(f"### {e['type'].upper()}\n{s}\n")
    return "\n".join(out)

a = sys.argv[1:]
if a[:1] == ["--dump"]:
    for s in sessions():
        if s["id"].startswith(a[1]) and s["path"]: print(text(s["path"])); break
    else: print("not found")
    sys.exit()
words = [w.lower() for w in a]
for s in sorted(sessions(), key=lambda s: s["t"]):
    if words:
        hay = (s["title"] + (open(s["path"], errors="ignore").read() if s["path"] else "")).lower()
        if not all(w in hay for w in words): continue
    print(datetime.datetime.fromtimestamp(s["t"] / 1000).strftime("%Y-%m-%d %H:%M"), s["acct"], s["id"][:8], s["title"], sep=" | ")

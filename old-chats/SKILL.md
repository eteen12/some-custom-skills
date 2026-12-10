---
name: old-chats
description: Find and read [your name]'s past Claude sessions from any account (you@example.com, work@, personal, CLI). Everything is archived in ~/claude-archive every 2 hours. Use when [your name] mentions a chat from another account, "my old chat", "the chat where we...", or wants to continue earlier work.
---
Desktop Code-tab sessions from every profile are stored locally; their transcripts live in ~/.claude/projects/*/<id>.jsonl, readable from any account.

- List all: `python3 ~/.claude/skills/old-chats/find.py`
- Search (title + full text, all words must match): `python3 ~/.claude/skills/old-chats/find.py project gmail`
- Read one as plain conversation: `python3 ~/.claude/skills/old-chats/find.py --dump <id-prefix>` (pipe through `tail -n 300` or grep for long ones; read what's needed, don't dump huge sessions whole)

Then continue the work here, using the transcript as context. Only Code-tab sessions are local: claude.ai Chat-tab conversations live on Anthropic's servers and are not on disk. For those, [your name] can open them in the other account (viewing works even when usage is out) or use Settings → Privacy → Export data and put the zip somewhere I can read.

## Full archive (updated every 2 hours)
`~/claude-archive` holds every transcript on this machine (Desktop sessions from all accounts plus CLI sessions):
- `INDEX.md`: every session, newest first, with account and title
- `chats/<account>/<date> - <title> - <id>.md`: a readable copy of each session, including tool calls. Grep here first: `grep -ril "words" ~/claude-archive/chats`
- `raw/`: exact copies. Nothing is ever deleted from here, so a session survives even if the app removes it.
The `claude-archive.timer` systemd user timer runs `archive.py`. Run it by hand with `systemctl --user start claude-archive.service`.

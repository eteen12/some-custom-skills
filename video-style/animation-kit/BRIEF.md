# Brief v2: animation library for [your name]'s reels

[your name] makes Instagram reels (1080x1920, talking head) about how he ships software with AI agents.
When he says certain things, an animation plays at the top of the frame over his video.

The first version was rejected: it "looked nothing like the GitHub UI" and used generic letter circles for agents.
This version must look like **real cropped pieces of GitHub (dark theme)**, animated, with **real logos as the agents' avatars**.

## Look (mandatory)
- Build with `~/Videos/insta/animations/gh_ui.py` (read it fully). It has the Primer dark palette, Noto Sans + DejaVu Sans Mono,
  octicons, avatars, and components: `project_table`, `comment`, `diff_view`, `checks_box`, `issue_header`, `status_pill`,
  `state_badge`, `label_chip`, `button`, `avatar`, `octocat`, plus `Frame`, `Sprite`, `place`, `cached`, motion helpers and `preview`.
  Do NOT edit gh_ui.py; if you need another GitHub component, write it in your own file using the same tokens and helpers.
- Look at the two reference stills first: `REFERENCE_sample_table_comment.jpg` and `REFERENCE_sample_diff_checks.jpg` in the same folder.
  That is the quality bar and the look. Also look at the real GitHub screenshot `~/Videos/insta/screens/github_project_board.png`.
- Agents are GitHub users with logo avatars: Opus orchestrator = `avatar(..., who="claude")` named `opus-orchestrator`;
  Sonnet subagents = `who="cc"` (Claude Code mascot) named `sonnet-1`, `sonnet-2`...; reviewers = `who="claude"` named
  `claude-review-bugs` / `claude-review-security`; the client/[your name] = `who="client"`. Agents act through GitHub: they comment,
  get assigned, open PRs, push commits, post reviews. A flying task card should be a GitHub issue row/card (issue icon, title, #number).
- Use real GitHub vocabulary and layouts: Projects table rows (row number, chevron, issue/PR octicon, title, #num, assignee avatar,
  status pill), issue page (title #num, green Open badge, labels, timeline comments with 'bot' tag and "commented just now"),
  sub-issues list, PR "Files changed" diff with line numbers and green/red lines, review comments, checks box, merge box with green button.
  Realistic content (example app: jobs, shifts, clock in, receipts; your-org org). No made-up UI that GitHub doesn't have.
- Transparent background: only the GitHub UI pieces are drawn (with the soft shadow `place` adds). No full-frame backdrop.
- Safe area: everything inside x 40..1040, y 120..780 (top of frame, above his face). UI width usually 1000.
- Text sizes as in gh_ui defaults (body ~21px, never under 15px). Few words; readable in a 1-3 second glance.
- Motion vocabulary: whole thing fades in/out over 0.18s (`fade(t,0,dur)`); new rows/comments/cards pop in (fade + 10px rise,
  `pop`), `STAGGER` 0.12s; status pills change state (e.g. Todo -> In progress -> In review -> Done); rows highlight with `highlight=`;
  cards move along straight paths with `ease_in_out`; a comment "typing in" can reveal lines one by one. No bounce/spin/zoom.
- Performance: cache static sprites (`place(..., key=...)` or `cached`), rebuild only what changes. Target < 0.25s per frame.

## Deliver, per animation
Folder `~/Videos/insta/animations/<name>/`:
- `<name>.py` with `DUR` (3-7s), `CUES` (dict of default cue times in seconds from the animation's start; a comment says which spoken
  word each cue pins to) and `def render(t, dur=DUR, cues=CUES) -> PIL.Image` (RGBA 1080x1920; deterministic; holds the final state
  for any longer dur until fade-out). `if __name__ == "__main__":` calls `preview(render, "<folder>/preview", DUR, CUES)`.
- Run it, then LOOK at preview_0..3.jpg with the Read tool and fix anything that doesn't look like real GitHub or looks off:
  overlaps, clipped text, cramped spacing, things outside the safe area, too much text. Iterate until it looks finished.
- /usr/bin/python3, PIL only (no numpy, no pip installs). Other agents render in parallel; don't touch their folders.

## Report back (short)
Per animation: folder, trigger line, cue names + word to pin each to, one sentence on what it shows. Don't paste code.

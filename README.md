# some-custom-skills

Custom Claude Code skills. Copy a folder into `~/.claude/skills/` to use it.

| Skill | What it does |
|---|---|
| `create-project` | Turns a project idea, spec or transcript into a GitHub issue tree (Product → Feature → Component → Task). |
| `init` | Runs a GitHub issue tree as the task manager and hands issues to agents. |
| `open-issue` | Starts or resumes work on one issue by rebuilding context from its comments, parent and siblings. |
| `close-issue` | Wraps up an issue: opens or updates its PR and records decisions and remaining work. |
| `old-chats` | Finds and reads past Claude sessions from a local archive. |
| `video-style` | Editing style for talking-head reels: captions, image cards, charts, GitHub-style animations. |
| `video-style-scripts` | Writes short-form video scripts with hook, intro, timestamped steps and CTA. |
| `write-like-me` | Drafts casual messages in a personal voice. |
| `demo-page` | Builds a dev-only page that shows each component of a page in every state. |
| `drawio-skill` | Creates and edits draw.io diagrams. Third-party, MIT, from [Agents365-ai/drawio-skill](https://github.com/Agents365-ai/drawio-skill). |
| `open-diagram` | Draws architecture and systems diagrams as SVG/PNG. |

Some skills reference local paths (for example `~/Videos/insta/`) that you'll need to change for your own setup.

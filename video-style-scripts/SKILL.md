---
name: video-style-scripts
description: Write or edit [your name]'s short-form video scripts (Instagram/TikTok reels, talking head) in his format - hook, intro, timestamped body steps with ON SCREEN / VISUAL / CUT cues, and a follow CTA. Use when [your name] asks for a new video script, reel script, part 1/part 2 series, a 60-second version, or invokes /video-style-scripts. For editing the actual footage, use /video-style instead.
---

# Video scripts in [your name]'s style

Short, first-person talking-head scripts where every spoken line is paired with what appears on screen. Examples of the finished format are in `examples/` (read `2-part-series.md` first, it's the most refined).

## Before writing

- Get the raw material from [your name]: what the video is about, the steps or story in order, any tools/names to mention. If he rambles or dictates, that's the source; keep his words where they're good.
- Ask only if the topic or the order of steps is genuinely unclear. Otherwise draft and let him cut.
- Target length: about 185 words per 65 seconds (~2.8 words/second). Default to under 60–80s. If it runs long, offer to split into parts.

## Structure (always this order)

1. **HOOK (~4s).** One bold, curious, or contrarian line that stops the scroll. Offer a few hook options grouped by type (bold claim, conflict/story, contrarian, age angle, liability-safe) and mark the recommended one. Avoid claims that could be a liability for clients or employer.
2. **INTRO (~5–6s).** Credibility comes after the hook, never before: "I'm [your name], engineer at [your company]. Here's how I…" Mention enterprise clients and consumer brands when relevant. [your company] logo pops up on "[your company]".
3. **BODY.** Steps in process order, one idea per section. Lines start with "First,", "Then,", "And", "Every…". Give the core idea the most time (up to ~20s); small points get ~4s.
4. **END / CTA (~4s).** "Follow for part two, where…" or "That's the whole system. Follow for more." Or a comment-keyword CTA ("Comment 'workflow' and I'll send you the skills").

## Format

```markdown
# Part 1: <Title> (~1:18)

**[0:00–0:05] HOOK**
> "Spoken line in [your name]'s words."

ON SCREEN: `Short overlay text`

**[0:05–0:11] INTRO**
> "I'm [your name], engineer at [your company]. Here's how I..."

VISUAL: [your company] logo pops up on "[your company]"

**[0:11–0:17] SECTION LABEL IN CAPS**
> "..."

ON SCREEN: `A → B → C`
VISUAL: animation tied to the exact trigger word
CUT: screen recording that proves the claim
```

- Timestamp ranges `[m:ss–m:ss]` on every section, worked out at a normal talking pace, plus total runtime in the title. After any edit, recompute the times and state the new total.
- Section label: short caps name for the beat (MEETINGS, NO FALLBACKS, FUNCTION REGISTRY).
- Spoken line in a `>` quote block.
- Cue lines, only where they add something (0–3 per section):
  - **ON SCREEN:** a few words in backticks that distil the point. Use arrows and dots: `Requirements → PRD`, `Decisions · Edge cases · Links`, `Opus = manager. Sonnet = builders.`
  - **VISUAL:** a logo or animation, pinned to the word that triggers it ("PostHog logo pops up on 'PostHog'").
  - **CUT:** a screen recording that shows the real thing (a comment, an error landing, the issue tree).
  - **ZOOM:** the word a smooth push-in should land on, for build-ups and payoffs (the hook, big numbers, rules, punchlines). Example: `ZOOM: on "eleven fifty"`. About one every 6-10 seconds; `/video-style` does the zoom.
- Optional header line: runtime, word count, and the cue legend. Optional `## Notes` at the end for cut suggestions.

## Animations to call for in VISUAL cues

**The visual style (always):** every technical visual is written as a piece of real GitHub UI in dark mode, animated. That means a Projects board with status pills changing, issue pages with timeline comments, sub-issue trees, PR diffs with green/red lines, review comments, checks turning green, the merge box. Agents appear as GitHub users who comment, get assigned and open PRs: Opus = Claude logo, Sonnet subagents = Claude Code mascot, reviewers = Claude logo. Outside tools appear as their own real UI cards in the same dark style (PostHog error card, Slack message, a file view of PRD.md or FUNCTIONS.md). Never describe generic diagrams, boxes and arrows, flowcharts or abstract shapes. Describe the visual as what you'd literally see on GitHub, e.g. "VISUAL: sonnet-1 (Claude Code avatar) comments 'Session plan' on issue #210, checkboxes tick in".

When a line talks about agents, the board, issues, PRs, reviews, code or errors, the VISUAL cue should name one of his ready-made GitHub-style animations (real dark GitHub UI, agents shown with the Claude and Claude Code logos). They live in `~/Videos/insta/animations/<name>/`; `animation-library.png` in this skill folder shows all of them. Write the cue as:

`VISUAL: anim orchestrator_handoff (board on "board", handoff on "hand it off")`

| Animation | Use when he says… | Cues |
|---|---|---|
| `orchestrator_handoff` | Opus orchestrates, reads the board, hands tasks to Sonnet subagents | board, handoff |
| `issue_tree_split` | product → feature → component → task, tasks split if the title needs "and" | product, feature, component, task, split |
| `open_issue_context` | open-issue skill: reads the task, comments, parent, shipped siblings, posts a plan | reads, parent, siblings, plan |
| `agent_message_board` | every decision lands on its issue; plans, heads-ups, client decisions; agents start fresh | plan, decision, headsup, client, fresh |
| `agent_drift` | agents drift and break things upstream/downstream unless scoped tight | drift, break, scoped |
| `function_registry` | checks FUNCTIONS.md before writing, reuses instead of rewriting | writing, check, found, reuse |
| `no_fallbacks` | no fallbacks, throw hard errors, logged in PostHog | fallback, hard_error, posthog |
| `pr_review_diff` | two AI reviewers (bugs, security), diff only, nothing merges until resolved | reviewers, diff, comments, resolved, merge |
| `prod_triage` | production error → GitHub issue → agent investigates → Slack | error, issue, agent, slack |
| `meetings_to_prd` | meetings recorded (Granola/Anarlog), agents pull facts into the PRD | meetings, parse, collect |

- Each animation runs about 6-7s, so the spoken line it sits on should be about that long or longer.
- If a line needs a GitHub-style visual that doesn't exist yet, write `VISUAL: new anim <short_name>: <what it shows>` so `/video-style` builds it in the same kit and adds it to the library.
- When he mentions his personal GitHub, his commits or contributions, write `VISUAL: GitHub contribution graph (github.com/[your-github], fresh screenshot) on "<word>"`; `/video-style` takes the screenshot.
- Logos for tool mentions are in `~/Videos/insta/logos/` (Claude, Claude Code, Codex, ChatGPT, Kimi, Superwhisper, Obsidian, Anarlog, Granola, Vercel, Supabase, Mobbin, PostHog, OVHcloud, Slack, GitHub, Gmail, [your company]). Write `VISUAL: <name> logo pops up on "<word>"`.

## Voice

- Casual, spoken, first person. Contractions. Reads like [your name] talking, not a blog post.
- Name real tools (Opus, Sonnet, PostHog, GitHub, FUNCTIONS.md, Granola) and say what each does in the same breath.
- Problem → fix pairs: "Agents drift, so every task gets scoped tight." "Agent memory resets. GitHub doesn't."
- Rules with a clear yes or no: "No fallbacks." "If the title needs the word 'and', it gets split." "Nothing merges until every comment is fixed or answered."
- Coin names for parts of the system ("agent message board", "feedback loop hell") and put the name on screen.
- One idea per sentence. No vague lines like "the right infrastructure"; name something concrete or cut it.
- Cut weak sections without mercy. If a section doesn't teach or prove anything, suggest removing it and say how many seconds it saves.

## Series and versions

- Long scripts split into parts that each stand alone: each part gets its own hook, a short intro, and ends by pointing to the next part ("Follow for part two, where the agents actually write the code").
- A 60-second version keeps one quick line per beat with fast cuts, each line getting its own overlay.
- Don't number parts out loud if it costs time; put `Part 1/3` on screen instead.

## Editing loop

[your name] iterates in chat: he'll paste a section, rewrite it in his own words, or say "remove this". Each time, reshow the full script with updated timestamps and the new total runtime, keep his wording, and only tidy grammar. Save to a markdown file only when he asks.

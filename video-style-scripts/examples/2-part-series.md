# Reel series: how I ship with AI agents (2 parts)

Part 1 covers planning, everything before code. Part 2 covers the build. Each part stands on its own. **ON SCREEN** = text overlay. **VISUAL** = graphic or animation. **CUT** = screen recording.

---

# Part 1: Before any code (~1:18)

**[0:00–0:05] HOOK**
> "The code is the easy part. Here's what I do before an agent writes a single line."

ON SCREEN: `Before any code`

**[0:05–0:11] INTRO**
> "I'm [your name], engineer at [your company]. Here's how I plan projects for enterprise clients and consumer brands."

VISUAL: [your company] logo pops up on "[your company]"

**[0:11–0:17] MEETINGS**
> "Every client meeting gets recorded in Granola, or if you're on Linux like me, an open source alternative like Arnalog."

ON SCREEN: `Granola · Arnalog (Linux)`

**[0:17–0:24] AGENTS PULL THE DECISIONS**
> "Then I have agents parse through all the transcripts and pull out all the key facts and every request the client made."

**[0:24–0:32] WALK THROUGH EVERY PIECE**
> "Then I walk through each piece of the project with my agent until I'm happy with the entire flow and the technical requirements."

**[0:32–0:41] CREATE-PROJECT: COLLECT**
> "Then I run my create-project skill. It first rereads the whole conversation and collects every decision, every do and don't, every edge case and every link."

ON SCREEN: `Decisions · Do's & don'ts · Edge cases · Links`

**[0:41–0:54] CREATE-PROJECT: SPLIT**
> "Then it breaks it down into GitHub issues: product, feature, component, task. Every task is one tiny behaviour. If the title needs the word 'and', or if part of it could ship on its own, it gets split."

ON SCREEN: `Product → Feature → Component → Task`
VISUAL: one big box branching into smaller and smaller tasks

**[0:54–1:14] THE AGENT MESSAGE BOARD**
> "Every decision ends up on the issue it belongs to, and that becomes the agent message board. From then on, everything gets posted there: each agent's plan, what it decided, heads-ups to the issues upstream and downstream, new client decisions, and anything else that changes along the way. So any agent can get compacted or start fresh and know exactly what to do, and why."

ON SCREEN: `The agent message board`
VISUAL: comments stacking up on an issue (plan, decision, heads-up), then a chat window wiping clean while the issue stays put

**[1:14–1:18] END**
> "Follow for part two, where the agents actually write the code."

---

# Part 2: The build (~65s, about 185 words)

**[0:00] HOOK**
> "My AI agents check each other's work before I ever see it."

ON SCREEN: `Agents checking agents`

**[0:04] INTRO**
> "I'm [your name], engineer at [your company]. Here's how my agents build for enterprise clients."

VISUAL: [your company] logo pops up on "[your company]"

**[0:09] READ BEFORE CODING**
> "Every agent starts by reading its issue, the parent issues and what the sibling tasks already shipped. It posts its plan before it writes any code."

CUT: a "Session plan" comment on an issue

**[0:17] OPUS AND SONNET**
> "Opus runs as the orchestrator and never writes code. Sonnet agents build, test and screenshot every flow on mobile and desktop. If Opus doesn't like it, it goes back until it's right."

ON SCREEN: `Opus = manager. Sonnet = builders.`
VISUAL: an Opus orchestrator at the top, Sonnet subagents below it, each connected by a line
CUT: mobile and desktop screenshots side by side

**[0:29] FUNCTION REGISTRY**
> "A function registry stops agents writing the same function twice."

ON SCREEN: `FUNCTIONS.md`
VISUAL: an agent starts writing a function, checks FUNCTIONS.md, erases its function and pulls the existing one

**[0:33] THE PR**
> "Every PR gets two fresh AI reviewers, one for bugs and one for security, and they only review the diff, so there's no feedback loop hell. Nothing merges until every comment is fixed or answered."

ON SCREEN: `2 AI reviewers. Diff only.`

**[0:45] PRODUCTION**
> "Once it's live, any production error turns into a GitHub issue, an agent investigates it, and it lands in our engineering Slack. Then it goes back through the same loop."

ON SCREEN: `Prod error → GitHub issue → Slack`

**[0:55] CTA**
> "That's the whole system. Follow for more."

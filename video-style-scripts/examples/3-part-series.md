# Reel series: how I ship with AI agents (3 parts)

Built from the full script in reel-script.md. The body lines are the same; each part only gets its own hook, a short intro and an ending that points to the next part. Each part runs about 40–50 seconds.

---

# Part 1: Before any code (~1:18)

**[0:00–0:05] HOOK**
> "The code is the easy part. Here's what I do before an agent writes a single line."

ON SCREEN: nothing, just me talking

**[0:05–0:11] INTRO**
> "I'm [your name], engineer at [your company]. Here's how I plan projects for enterprise clients and consumer brands."

ON SCREEN: [your company] logo pops up on "[your company]"

**[0:11–0:17] MEETINGS**
> "Every client meeting gets recorded in Granola, or if you're on Linux like me, an open source alternative like Arnalog."

ON SCREEN:
- On "Granola": the Granola logo
- On "Linux like me": the Linux penguin
- On "open source alternative like Arnalog": the Arnalog image (the one I'm pasting in the other chat)

**[0:17–0:24] AGENTS PULL THE DECISIONS**
> "Then I have agents parse through all the transcripts and pull out all the key facts and every request the client made."

ON SCREEN: a bunch of agents all going into the Obsidian vault logo, the Arnalog logo, Gmail and Slack

**[0:24–0:32] WALK THROUGH EVERY PIECE**
> "Then I walk through each piece of the project with my agent until I'm happy with the entire flow and the technical requirements."

**[0:32–0:41] CREATE-PROJECT: COLLECT**
> "Then I run my create-project skill. It first rereads the whole conversation and collects every decision, every do and don't, every edge case and every link."

ON SCREEN: a PRD on the left. The Claude Code logo guy (the cute octo guy) crosses one of the decisions out, then takes the good PRD and throws it into a garbage can on the right

**[0:41–0:54] CREATE-PROJECT: SPLIT**
> "Then it breaks it down into GitHub issues: product, feature, component, task. Every task is one tiny behaviour. If the title needs the word 'and', or if part of it could ship on its own, it gets split."

ON SCREEN: the graphic of it getting split in GitHub, from product to feature to component to task

**[0:54–1:14] THE AGENT MESSAGE BOARD**
> "Every decision ends up on the issue it belongs to, and that becomes the agent message board. From then on, everything gets posted there: each agent's plan, what it decided, heads-ups to the issues upstream and downstream, new client decisions, and anything else that changes along the way. So any agent can get compacted or start fresh and know exactly what to do, and why."

ON SCREEN: a project board in the middle, with a bunch of agents writing stuff into different parts of the board, then talking through it

**[1:14–1:18] END**
> "Follow for part two, where the agents actually write the code."

---

# Part 2: The build (~1:05)

**[0:00–0:04] HOOK**
> "Here's how I get AI agents to build features without breaking everything else."

**[0:04–0:07] INTRO**
> "I'm [your name], and I was the first engineer at a startup."

**[0:07–0:16] INIT**
> "Opus is the orchestrator, and it never writes code. It reads the project board to check where we're at, then dispatches Sonnet agents to do the dirty work."

ON SCREEN: Opus orchestrator at the top, Sonnet agents below it, each connected by a line

**[0:16–0:28] OPEN-ISSUE**
> "Each Sonnet agent starts with the open-issue skill. It reads its task, every comment, the parent issues, and what the tasks next to it already shipped. Then, before it writes any code, it posts a plan."

**[0:28–0:36] FUNCTION MAP**
> "During the build, before it implements anything, it checks the shared function map to make sure it doesn't rewrite something that's already been built."

ON SCREEN: an agent starts writing a function, checks FUNCTIONS.md, erases its function and pulls the existing one

**[0:36–0:41] BUILD**
> "Then it builds, writes the tests, and screenshots every flow on mobile and desktop."

ON SCREEN: mobile and desktop screenshots side by side

**[0:41–0:47] OPUS REVIEWS**
> "Opus reviews it, and if it doesn't like it, it throws it all back, over and over until it's right."

**[0:47–0:57] CLOSE-ISSUE**
> "When it's done, the close-issue skill opens the PR, posts what it shipped, and gives a heads-up to the tasks it affects. Then it stops. One agent, one task."

**[0:57–1:02] POINTER TO PART 1**
> "If you want to know how the project board works, check out my last video."

**[1:02–1:05] END**
> "Follow for part three: the review and CI process."

---

# Part 3: Feedback loop hell (~51s)

**[0:00] HOOK**
> "My AI reviewers argue with my AI builders on every single PR. That's the point."

ON SCREEN: `AI vs AI on every PR`

**[0:04] INTRO**
> "I'm [your name], engineer at [your company]. Here's how I ship code for enterprise clients."

ON SCREEN: `Part 3/3`

VISUAL: [your company] logo pops up on "[your company]"

**[0:08] THE PR + FEEDBACK LOOP HELL**
> "When a task is done, it opens a PR on GitHub. Lint, build, tests, plus two fresh Fable reviewers, one for bugs and one for security. Nothing merges until every comment is fixed or answered.
>
> But here's the trap: feedback loop hell. The reviewer flags two lines, the agent fixes them, then the reviewer reads the whole PR again and finds something new, forever, until the code doesn't even do what it was supposed to. So I modeled this after Anthropic's Claude Code team: the reviewers only review the diff. Two lines get flagged, Sonnet fixes them, then the next round only looks at the code it hasn't reviewed yet."

ON SCREEN: `Feedback loop hell` → `Review the diff only`
CUT: a `[SECURITY]` comment, the fix commit, the thread resolved

**[0:33] PRODUCTION TRIAGE**
> "And once it's live in production, any error gets triaged automatically. The moment PostHog first sees it, it turns itself into a GitHub issue, a cloud agent investigates it, and it gets posted to our shared engineering Slack, so the whole engineering team has visibility into everything."

ON SCREEN: `Prod error → GitHub issue → Slack`
CUT: the Slack alert

**[0:45] CTA**
> "That's the whole system. Comment 'workflow' and I'll send you the skills."

ON SCREEN: `Comment "workflow"`

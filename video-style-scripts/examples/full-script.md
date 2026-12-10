# Reel: how I ship with AI agents (v3)

About 1:50 spoken, roughly 320 words. Talking head with cut-ins of the screen. **ON SCREEN** = text overlay. **CUT** = screen recording.

---

## Hook options

Curiosity / bold claim:
1. "AI writes all my code. Here's why none of it breaks."
2. "I haven't written a line of code in almost two years, and I ship to enterprise clients."
3. "I run a team of AI agents. One of them is the boss, and it's not allowed to code."

Conflict / story:
4. "Two AI agents argued over one pull request fifty times overnight. Here's how I stop that."
5. "My AI reviewers argue with my AI builders on every single PR. That's the point."

Contrarian:
6. "Your AI agent is hiding errors from you."
7. "Stop letting AI write fallbacks. It's quietly breaking your code."

Liability-safe (chosen):
9. "My job isn't writing code anymore. It's making sure the outputs are right."

Age angle:
8. "I ship production systems without writing the code. Here's the setup."

The source for #4 is the Claude Code team's code-review write-up, which Addy Osmani posted. Credit it on screen if you use it.

---

**[0:00] HOOK**
> "My job isn't writing code anymore. It's making sure the outputs are right."

ON SCREEN: `My job: making sure the outputs are right`

**[0:04] INTRO**
> "I'm [your name], an AI engineer at [your company], and this is how I ship systems worth tens of thousands of dollars for enterprise clients and consumer brands."

**[0:11] REQUIREMENTS → PRD**
> "First, I take the project requirements and turn them into a PRD. Then I break it down piece by piece until I understand every single piece of functionality we're going to build. Basically pseudocode. I talk through every function with the agent before any real code gets written."

ON SCREEN: `Requirements → PRD → every function, in plain English`
CUT: a spec conversation, scrolling

**[0:23] NO FALLBACKS**
> "And the big rule: no fallbacks. Agents love to quietly handle errors in ways you'll never see. I make them throw hard errors instead, and every one gets logged in PostHog."

ON SCREEN: `No fallbacks. Hard errors only.`
CUT: a hard error landing in PostHog

**[0:32] SCOPE IT TINY**
> "Then I break the project into a tree: product, feature, component, task. Every task is one tiny piece of functionality, under about 400 lines. Because when agents aren't scoped tightly, they drift and start doing other stuff. So every task gets scoped really tightly."

ON SCREEN: `Product → Feature → Component → Task`
CUT: the issue tree

**[0:44] CONTEXT LIVES ON GITHUB**
> "And all the context lives on GitHub, so when an agent's memory gets wiped, nothing's lost. Agents post their plans on the issues they're working on before they code, and when they finish, they comment on the issues upstream and downstream so the next agent knows exactly what happened, where, and why."

ON SCREEN: `Agent memory resets. GitHub doesn't.`
CUT: a "Session plan" comment, then a "Heads up from #N" comment

**[0:55] AGENTS BUILD**
> "Opus runs as the orchestrator. It never writes code. It hands each task to a Sonnet agent, which builds it, tests it, and screenshots every workflow on mobile and desktop. If Opus doesn't like it, it goes back. Over and over until it's right."

ON SCREEN: `Opus = manager. Sonnet = builders.`
CUT: mobile + desktop screenshots side by side

**[1:07] FUNCTION REGISTRY**
> "Every repo also has a function registry. Before an agent writes a new function, it has to check if one already exists, so it reuses code instead of writing the same thing five times."

ON SCREEN: `FUNCTIONS.md`
CUT: a FUNCTIONS.md entry

**[1:15] THE PR + FEEDBACK LOOP HELL**
> "Then it opens a PR on GitHub. Lint, build, tests, plus two fresh Fable reviewers, one for bugs and one for security. Nothing merges until every comment is fixed or answered.
>
> But here's the trap: feedback loop hell. The reviewer flags two lines, the agent fixes them, then the reviewer reads the whole PR again and finds something new, forever, until the code doesn't even do what it was supposed to. So I modeled this after Anthropic's Claude Code team: the reviewers only review the diff. Two lines get flagged, Sonnet fixes them, then the next round only looks at the code it hasn't reviewed yet."

ON SCREEN: `Feedback loop hell` → `Review the diff only`
CUT: a `[SECURITY]` comment, the fix commit, the thread resolved

**[1:40] PRODUCTION TRIAGE**
> "And once it's live in production, any error gets triaged automatically. The moment PostHog first sees it, it turns itself into a GitHub issue, a cloud agent investigates it, and it gets posted to our shared engineering Slack, so the whole engineering team has visibility into everything."

ON SCREEN: `Prod error → GitHub issue → Slack`
CUT: the Slack alert

**[1:48] CTA**
> "That's the whole system. Comment 'workflow' and I'll send you the skills."

ON SCREEN: `Comment "workflow"`

---

## Notes

- At about 1:50 this is long for a reel. If you need to cut, the feedback-loop-hell part can stand alone as its own reel.
- The reviewers also post previous comments back to themselves so they never repeat one, and from round 4 they only post blocking issues. You can add that if you want the full detail.

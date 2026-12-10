---
name: demo-page
description: Build a lean, development-only /dev/demo/<page> page that breaks one app page into a short numbered component tree (page, sections, key components) and renders each component directly on the page in every state it has or has been proposed for (loading, failed, empty, etc.), so the page can be redesigned piece by piece. Then prove it can't be reached in a production build. Use when asked for a demo page, component breakdown, show all states of a page, or invoked as /demo-page.
metadata:
  created: "2026-10-24"
---

# Demo page

Usage: `/demo-page <page>` (a route or area, e.g. `va-assistant`). If none is given, ask.

Goal: `/dev/demo/<page>` shows the page's components in every state, each addressable by outline number ("change 2.4"). Dev-only, proven unreachable in production. **Lean beats complete**: if it feels like too much, it is.

## 1. Learn the page

- Follow the repo's framework conventions and design docs for the demo chrome.
- Read the route file and the components it renders; note each one's props, data and the states it handles.
- Check the issue, specs, design docs and PR comments for states that have been proposed but may not be built yet.
- If `/dev/demo/<page>` exists, update it in place. Never create a second one.

## 2. Outline: break down only to what someone would redesign

- Page, then sections, then key components. **Max 3 levels** (e.g. 2, 2.4, 2.4.6). Aim for **10-20 nodes for the whole page**, not 50+.
- No nodes for atoms (pills, icons, single labels, chevrons) unless they have meaningful states of their own. Show atoms inside their parent.
- Don't split a component just because it has subcomponents. Split when a designer would work on the pieces separately.
- Numbers stay stable; append rather than renumber. Keep the tree in one data file that the page and index both read.

## 3. States: every state of every component

- Show each component in **every state it has or has been proposed for**: loading, empty, error/failed, success with each real data variant, disabled, open/closed, each role, and so on.
- A component's states sit together under **one** node, one after another, never a node per state.
- Skip near-duplicates (states that look the same).
- Render the **real components** with mock props or stubbed data. No lookalikes. Add the smallest harmless seam if needed (e.g. a prop to force loading).
- A proposed state the component can't render yet gets a plain box labelled "Proposed, not built" with one sentence on what it should show. Don't fake it with a mock component.
- Render every state inline, even if it appears elsewhere. Never cross-reference another node instead.
- Never call real services, databases or telemetry. Mock data is obviously fake (555 numbers, "Test Customer"), lives in files imported only by the demo, and never in shared code.

## 4. Labels and notes

- Node header: outline number (muted) and title, plus component name and file path once, small and muted. **No line numbers** (they go stale).
- Each state gets a short label above it (e.g. "Loading", "Failed", "Empty", "Proposed: offline").
- Notes: at most **one short sentence per state**, only when it isn't self-explanatory, as plain dark text below the component. No implementation detail, timings, file paths, line numbers, history or rationale.

## 5. Routes and layout

- `app/dev/demo/<page>/page.tsx`, plus `/dev/demo` listing the demo pages (reuse it; add an entry).
- Mark pages `noindex`.
- Anchors use outline numbers (`id="n-2-4"`).

### Layout: keep it basic

- One plain page. Components render **directly on the page**: no iframes, no phone or browser mockups, no device frames, no "Desktop / Mobile" boxes, no zoom or scaling, no view toggles. Don't make separate mobile renders; to check narrow layouts, resize the browser.
- Top of the page: title and an amber **"Development only"** badge, then a short list of outline numbers and titles linking to their anchors.
- Then each node in order: its header, then for each state its label, the real component, and the optional note.
- Page background neutral-50, content max width about 1500px. Keep the demo chrome minimal.

## 6. Development-only guard

1. Every demo page and the index start with `if (process.env.NODE_ENV === 'production') notFound();` (or the framework equivalent).
2. Mocks are imported only by demo pages.

No auth middleware exceptions. Hosted previews run as production, so they 404 too; that's intended.

## 7. Prove it

1. **Dev check:** use the existing dev server (this user's is `localhost:3000`; no other ports). Load `/dev/demo` and `/dev/demo/<page>`, click the outline links, fix demo-caused errors.
2. **Fake production check:** build in a throwaway location (separate `distDir` or temp `git worktree`), dummy env values, `NODE_ENV=production`, `next start` on a free port. Curl both URLs (follow redirects). Pass if 404 (or auth redirect that still 404s once signed in) and the body has no demo text. Grep the build output for a demo-only string and report presence. Clean up afterward.
3. Run lint, typecheck, tests. Add a small test that the demo pages call `notFound()` in production.

## 8. Updating after UI changes

- Update the affected states to match the real component, and add any newly built or proposed states.
- **Replace** notes; never append to them.
- Delete nodes for removed components. Keep the outline within the limits above.

## 9. Commit and report

Commit the demo on its own; don't push or open a PR unless asked. Report: URLs, the outline (numbers and names), each component's states (marking proposed ones not built yet), states that couldn't be rendered and why, dev and production check results, test/lint/typecheck results, commit hash.

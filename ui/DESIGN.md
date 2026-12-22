# Lemma UI: how every screen is built (D-216, 2026-12-22; replaces D-134's look)

Rassam: the app felt "like a 2006 trading terminal"; "text clutters, misaligned boxes, uneven UI"; it must be "advanced
enough for the advanced users, but simple enough for the casual normal user to understand everything, find out what is
this, find out what is that". References: trading and finance dashboards on Dribbble (Nixtio, Shakuro, Conceptzilla,
Anthony's Lab): solid rounded slabs on graphite, one large figure per panel, few lines, generous type.

**Test for every screen: a friend who has never traded sees it for the first time.** Within five seconds they can say
what the screen is for and what the main answer is. Rassam, who trades daily, loses no number and gains no extra click.

## The rules

1. **One centred column.** Root `<div className="page">`, at most `--page-max`. No sidebar: the sections are menus in the
   top bar (`GROUPS` in `components/AppMenu.tsx`). Full-bleed only for a map, the chart workspace and the Atlas.
2. **One title strip.** `<PageBar title stats>tabs and actions</PageBar>`. Tabs are a `role="tablist"` of pills.
3. **Panels are solid, not outlined.** `<Panel title note plain>`: ground `--bg`, radius `--radius-panel`, **no border**.
   Gaps between panels are `var(--s4)`. The heading is 15px 600. No dot, no divider under a heading.
4. **No box inside a box.** Inside a panel, separate with space, then a `--line` hairline between rows, and only for
   something you can press or type in use a fill (`--panel-2` or `--raised`). Never an outline.
5. **The answer leads.** Each panel has one thing that reads first: a figure at 26 to 40px, a sentence, or the chart. The
   rest is quieter. Panels on one screen differ in size by how much they matter; equal boxes in a row mean nothing leads.
6. **Explain mode** (the book button; `explain` in the store). Two tools, both free when it is off:
   - `plain="…"` on a Panel: one sentence, for someone who has never seen it: what this shows and how to use it. No
     jargon, no method. A screen without panels uses `<p className="plain">`.
   - `<Term k="rr">R:R</Term>`: the definition one click away. Mark a word the first time it shows on a screen, not every
     time. Words live in `lib/glossary.ts`; add one there if it is missing.
   Method, sources and caveats stay behind `<Info>` or `<More>`, as before.
7. **Never soften the truth.** "Watch only", "not validated", "paper only" and sample sizes stay visible and in plain
   words. Never word a finding as advice or as a promise. No figure is invented, rounded into a claim, or dropped.
8. **Words.** Sentence case, no all-caps, no tracked small caps, no kicker above a heading. Buttons say what they do.
   Name things by what the reader sees, not by file, config key or function (`config/risk.yaml` goes behind Info).
   No "·" chains of facts: at most two facts on a line.
9. **Colour** comes from `styles/tokens.css` only; no hex in a screen. White (`--accent`) is the action and the selection.
   `--brand` (periwinkle, with `--brand-wash` as a ground) is Lemma, Theo and the bots, nothing else. `--data` and
   `--data-2` are chart inks. `--up` and `--down` mean a rise and a fall. The chart pane's `--chart-*` never change.
10. **Type.** The system face. 12 / 13 / 14 / 15 / 17 / 22 / 26 to 40. Nothing under 12px except inside a dense chart.
    Weights 400, 500 to 550, 600. Monospace only for code and file paths. Text under 4.5:1 is a bug; text never sits on a
    picture or a moving background without a solid ground under it.
11. **Alignment.** Text left, numbers right with `className="num"`. A panel's content, heading and table cells share one
    left edge (`var(--s4)`). Panels in one grid row end on the same line. No orphan panel beside an empty column.
12. **Motion.** The kit only (`base.css`, `ui.tsx`, `lib/motion.ts`): menus and pop-ups grow from their trigger, folds
    open in place, the tab pill slides, things leave faster than they arrive. Durations from the tokens. Data never moves
    for effect, nothing opened from the keyboard waits, and reduced motion is respected.
13. **States.** Loading is a Skeleton in the shape of what comes. Empty says why it is empty and what to do. An error
    names the problem and offers the way back. Every control has hover, focus-visible, pressed and disabled.
14. **Nothing is removed.** Every number, control, tab and shortcut that exists stays reachable. Moving and folding is
    fine; deleting is not.

## Checking a screen

The preview runs on port 5291. Screenshots (only GET requests reach the server, so nothing is placed or saved):

```
WAIT=9000 node <scratchpad>/pw/shots.cjs http://127.0.0.1:5291 <out dir> 1600x950 heatmap "heatmap@risk~Risk"
```

`view@name~Text` clicks the element with that exact text first. Look at 1600x950 and at 1200x800.

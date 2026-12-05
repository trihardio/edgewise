# Lemma UI: how every screen is built (D-134, 2026-12-01)

Rassam asked for a total rework: the old UI was "way too complicated", not user friendly, left-aligned and scattered.
His fourteen reference screens (a hedge-fund data site: a hub with a world map and one tile per page, map pages with a
list on the left and a detail card on the right, and dashboard pages made of bordered panels) set the look. We take the
structure and the calm, not the content: every number on screen comes from Lemma's own data.

## The rules

1. **One centred column.** A screen's root is `<div className="page">`. It is centred, at most `--page-max` (1640px)
   wide, with `--page-pad` side margins. Nothing is pinned to the window's left edge. Full-bleed is only for a map, the
   chart workspace, the Desk scene and the Atlas.
2. **One title strip.** First child of `.page`: `<PageBar title="Screener" stats={…}>…tabs and actions…</PageBar>`
   (`components/ui.tsx`). `stats` is up to four `<Stat label="Symbols">559</Stat>`: live numbers that sum up the screen.
   The screen's tabs (`role="tablist"`) and its one or two main buttons go inside as children; they sit at the right.
   No second toolbar row under it unless the screen really has a second level of tabs.
3. **Then panels.** Second child: `<div className="page-body">` (it scrolls). Inside, a CSS grid of
   `<Panel title="Positioning heatmap, 52 weeks" note="net % of open interest">…</Panel>`. A panel has a 1px border, a
   heading with a cyan dot, and one short note at the right of the heading (a unit, a date or a legend). Gaps are
   `var(--s3)` (12px) or `var(--s2)` (8px). A screen that is one big table may put the table straight in the body.
4. **Headline numbers are tiles.** `<div className="tiles">` of `.tile` (`<span>` name, `<b>` the number, `<small>` one
   line). Use a `button.tile` when it selects something; mark the chosen one with `aria-pressed="true"`.
5. **Less on the first screenful.** At 1600x950 a screen shows its answer first: the tiles, then at most six panels.
   Explanations, methods, sources and caveats go behind `<Info>` (an (i) popover) or `<More label="…">` (a closed
   disclosure), both in `components/ui.tsx`. A fold that holds a table takes `wide`, which drops the 78-character
   reading measure. Controls that are used once a day collapse to one line with their state
   written on it. Nothing the app can do today is removed: it is moved or folded, never deleted.
6. **Words.** Sentence case everywhere; no all-caps labels. Name things by what the trader sees. One line under a
   heading at most. Numbers get `className="num"`; rises `up`, falls `dn`.
7. **Colour comes from `styles/tokens.css` only.** Ground `--chrome`, panel `--bg`, hairline `--line-strong`, text
   `--text-1` / `--text-2` / `--mute` / `--faint`. White (`--accent`) marks what is selected or primary. `--data`
   (cyan) and `--data-2` (violet) are the two data inks: a scale runs violet (low) through dark to cyan (high).
   `--up` and `--down` mean a rise and a fall, nothing else. `--glow` (amber) is light on a map. Do not write a hex
   colour in a screen's CSS or TSX; the chart pane's `--chart-*` are Rassam's TradingView colours and stay as they are.
8. **Type.** The system face. Big numbers are weight 400 with `letter-spacing: -0.02em` (`.figure`, `.tile > b`).
   Sizes from the tokens (`--text-xs` 11, `--text-sm` 12, `--text` 14, `--text-lg` 16); a panel heading is 13px 600.
9. **Motion** (widened 2026-12-05: Rassam asked for smooth open, close, choose and collapse motion everywhere).
   Use the kit in `styles/base.css` and `components/ui.tsx`; a screen adds no keyframes of its own for these jobs.
   Native `[popover]` and `<dialog>` grow in and leave faster on their own; `<details>` folds open and shut;
   a section React toggles goes in `<Collapse open>`; a menu or card React draws gets `.float-in` and, for its
   exit, `usePresence(open)` with `data-leaving`; the selected tab's underline slides over (`lib/motion.ts`).
   Durations come from the tokens: feedback under 150ms, menus 180ms, panes and folds 240ms, dialogs 260ms,
   leaving 110ms. Nothing opened from the keyboard all day animates (symbol search, hotkeys), lists opened often
   appear at once (no stagger), and data never moves for effect.
10. **Alignment.** Text left, numbers right, a panel's content padded `var(--s3)`. Within the centred column, grids
    fill the width: no ragged right edge and no orphan panel floating in the middle of an empty row.

## What a screen looks like

```
┌─ top bar (App.tsx): LEMMA   Markets Chart Screener Brief Quant World News Tester Plan Desk Atlas   ● ● ● 10:09 ─┐
│        ┌──────────────────────── .page (centred, ≤1640) ────────────────────────┐                              │
│        │ Screener │ Symbols 559 │ Updated 10:00 │            IDX  US  Crypto  [Scan setups] │   ← PageBar      │
│        │ ┌ tile ┐ ┌ tile ┐ ┌ tile ┐ ┌ tile ┐ ┌ tile ┐ ┌ tile ┐                              │   ← .tiles       │
│        │ ┌─ Panel ────────────────────────┐ ┌─ Panel ──────────────┐                        │                  │
│        │ │ • Heading              note    │ │ • Heading      note  │                        │   ← .page-body   │
│        │ └────────────────────────────────┘ └──────────────────────┘                        │                  │
└────────┴─────────────────────────────────────────────────────────────────────────────────────┴─── ticker tape ──┘
```

## Shared pieces (do not restyle them in a screen's CSS)

| Piece | Where | Use |
|---|---|---|
| `.page`, `.page-body`, `.pagebar`, `.panel`, `.panel-head`, `.tiles`, `.tile` | `styles/base.css` | the page kit above |
| `PageBar`, `Stat`, `Panel`, `Info`, `More`, `Notice`, `Skeleton`, `Segmented` | `components/ui.tsx` | |
| `[role='tablist']` / `[role='tab']`, `.btn`, `.seg`, `.input`, `.table`, `.label`, `.figure`, `.kv` | `styles/base.css` | |

## Checking a screen

The preview server runs on port 5291 while the rework is going on. To see a screen in a clean Chrome (only GET requests
reach the server, so nothing is placed or saved):

```
node "<scratchpad>/pw/shots.cjs" http://127.0.0.1:5291 <out dir> heatmap@Positioning 1600 950
```

Then read the PNG. Check it at 1600x950 and at 1280x800.

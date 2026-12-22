# Lemma UI: how every screen is built (D-219, 2026-12-22; replaces D-216's look)

Rassam: the rounded graphite version "doesn't feel like a trading terminal", felt like "slop put together", and he does not
like the "bright blue purple". He asked for the feel of a Bloomberg terminal and hedge-fund desks, in his own red, clean, and
unlike the usual dashboard. Studied: Bloomberg Launchpad walls and Dribbble's terminal shots, which are nearly all the same
neutral black with one thin chart. What makes a terminal is structure, so that is what we took: a command line, function
codes, panes that tile, and one ink that belongs to the machine.

**Test for every screen:** it looks like a tool someone works in all day, and a friend who has never traded can still say within
five seconds what the screen is for. Explain mode carries the second half. Rassam loses no number and gains no extra click.

## The rules

1. **Red means the machine; a signed number means the market.** A red block (`--brand`, `--accent`) is the open screen, the primary
   button, the chosen row in a list of commands. Red words are pane names and codes. `--down` is a harder red and only ever
   colours a loss, always with its minus sign or the word. `--up` is a rise. Nothing else is red.
2. **The command line** (`components/CommandLine.tsx`, grammar in `lib/command.ts`) takes a code (`BT`), a symbol (`BBRI`), both
   (`BBRI PLAN`) or a question for Theo. ⌘K goes there. A new screen needs a code in `CODES`.
3. **The function strip** shows every screen, always. No hover menus.
4. **Panes tile.** `<Panel>` draws a 1px seam (`--ground`) around itself and grids use `gap: var(--gap)`, so neighbours share one line.
   No gutters, no page margins, no centred column. Corners are square (`--radius` 2px on controls, 0 on panes). Only true circles are round.
5. **Pane heads** are 28px strips in the machine's ink, with one short note or link at the right.
6. **Dense, on one edge.** Text and figures start at `var(--s4)` (12px). Rows are 28 to 32px, one line each. Hairlines
   (`--line`) between rows. No box inside a box: an inset only for something you press or type in.
7. **Type.** System face at 11 / 12 / 13 / 15 / 28. `--font-num` is monospaced, for codes, tickers, prices and table figures,
   so columns line up. A sentence with a number in it stays in the system face.
8. **Colour** comes from `styles/tokens.css` only. `--data` (sand) and `--data-2` (teal) are chart inks. No blue-purple. The chart
   pane's `--chart-*` never change.
9. **Motion.** Data is never bent for effect. The hub's range (`components/Ridge.tsx`) is the one moving picture: each line is a
   watchlist symbol's real prices, and only its distance changes. The red block slides between screens (`lib/motion.ts`).
   Menus grow from their trigger, things leave faster than they arrive, reduced motion is respected.
10. **Text never sits on the moving picture** without solid ground under it.
11. **Explain mode** (`explain` in the store): `plain="…"` on a Panel is one jargon-free sentence; `<Term k="rr">` puts a definition one
    click away (`lib/glossary.ts`). Method, sources and caveats sit behind `<Info>` or `<More>`.
12. **Never soften the truth.** "Watch only", "not validated", "paper only" and sample sizes stay visible in plain words.
13. **Words.** Sentence case; capitals only for codes and tickers. Buttons say what they do.
14. **States.** Loading is a Skeleton in the shape of what comes. Empty says why and what to do. An error names the problem and
    the way back. Every control has hover, focus-visible, pressed and disabled.
15. **Nothing is removed.** Every number, control, tab and shortcut stays reachable.

## Checking a screen

The preview runs on port 5291. Screenshots (only GET requests reach the server, so nothing is placed or saved):

```
WAIT=9000 node <scratchpad>/pw/shots.cjs http://127.0.0.1:5291 <out dir> 1600x950 heatmap "heatmap@risk~Risk"
```

`view@name~Text` clicks the element with that exact text first. Look at 1600x950 and at 1200x800.

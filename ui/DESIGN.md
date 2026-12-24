# Lemma UI: how every screen is built (D-219, 2026-12-22, with less red and more air since D-222)

Rassam: the rounded graphite version "doesn't feel like a trading terminal", felt like "slop put together", and he does not
like the "bright blue purple". He asked for the feel of a Bloomberg terminal and hedge-fund desks, in his own red, clean, and
unlike the usual dashboard. Studied: Bloomberg Launchpad walls and Dribbble's terminal shots, which are nearly all the same
neutral black with one thin chart. What makes a terminal is structure, so that is what we took: a command line, function
codes, panes that tile, and one ink that belongs to the machine.

**Test for every screen:** it looks like a tool someone works in all day, and a friend who has never traded can still say within
five seconds what the screen is for. Explain mode carries the second half. Rassam loses no number and gains no extra click.

## The rules

1. **Red is rare. It means the machine; a signed number means the market.** A red block (`--brand`, `--accent`) is the open screen, the
   primary button, the chosen row in a list of commands, an alert count. Pane names, codes, chosen tabs and chips are white or grey on
   neutral grounds: Rassam loves the red and found a screen full of it "way too much". `--down` is a harder red and only ever
   colours a loss, always with its minus sign or the word. `--up` is a rise. Nothing else is red.
2. **The command line** (`components/CommandLine.tsx`, grammar in `lib/command.ts`) takes a code (`BT`), a symbol (`BBRI`), both
   (`BBRI PLAN`) or a question for Pip. ⌘K goes there. A new screen needs a code in `CODES`.
3. **The function strip** shows every screen, always. No hover menus.
4. **Panes tile.** `<Panel>` draws a 1px seam (`--ground`) around itself and grids use `gap: var(--gap)`, so neighbours share one line.
   No page margins, no centred column. **Inside** a pane, blocks side by side take `gap: var(--gutter)` (24px) and stacked ones `var(--s3)`:
   `--gap` between two tables makes their columns touch. A pane much taller than its content gets more data or another place, not a hole. Corners are square (`--radius` 2px on controls, 0 on panes). Only true circles are round.
5. **Pane heads** are 28px strips in white (`--text-1`), with one short note or link at the right.
6. **Dense, on one edge.** Text and figures start at `var(--s4)` (12px). Rows are 28 to 32px, one line each. Hairlines
   (`--line`) between rows. No box inside a box: an inset only for something you press or type in.
7. **Type.** System face at 11 / 12 / 13 / 15 / 28. `--font-num` is monospaced, for codes, tickers, prices and table figures,
   so columns line up. A sentence with a number in it stays in the system face.
8. **Colour** comes from `styles/tokens.css` only. `--data` (sand) and `--data-2` (teal) are chart inks. No blue-purple. The chart
   pane's `--chart-*` never change.
9. **Motion.** Data is never bent for effect. The hub's range (`components/Ridge.tsx`) moves on real data: each line is a
   watchlist symbol's real prices, and only its distance changes. The other moving pictures belong to waiting: `brief/Swarm.tsx` for an
   analysis, `desk/Theatre.tsx` for a bot at work (D-231; the page crawler is `desk/pageScene.ts`), where every name shown is a real site, note or helper of that run.
   **The people** (`src/cabin/`, D-237): the Desk's bots are low-polygon figures in a log cabin (`desk/Room.tsx`), drawn small at eight frames a second and
   never smoothed. What they do is what the run does (`cabin/moves.ts`, one move for each kind of step). The screen on the cabin wall shows real bars.
   The Insider's neural core breathes and sends sparks from desk to asset (D-249): its ends and its number of strings are the data and stay put.
   A wait over about two seconds shows one of them at work (`components/BotWait.tsx`); a shorter one stays a Skeleton. The red block slides between screens (`lib/motion.ts`).
   Menus grow from their trigger, things leave faster than they arrive, reduced motion is respected.
10. **Text never sits on the moving picture** without solid ground under it.
11. **Explain mode** (`explain` in the store): `plain="…"` on a Panel is one jargon-free sentence; `<Term k="rr">` puts a definition one
    click away (`lib/glossary.ts`). Method, sources and caveats sit behind `<Info>` or `<More>`.
12. **Never soften the truth.** "Watch only", "not validated", "paper only" and sample sizes stay visible in plain words.
13. **Words.** Sentence case; capitals only for codes and tickers. Buttons say what they do.
14. **States.** Loading is a Skeleton in the shape of what comes, or `<BotWait>` when it takes seconds. Empty says why and what to do. An error names the problem and
    the way back, with **Try again** next to it. "None yet" shows only after the answer came: until then it is loading, and after a failure it is an error (D-245).
    Every control has hover, focus-visible, pressed and disabled.
15. **Paper** (`research/file.css`): a stock's research file is white A4 pages with their own inks, in a reader inside the app. It is the one
    light surface; the reader, the thumbnails and the PDF draw the same pages.
16. **The walkthrough** (`tour/`): a new screen, tab or renamed heading needs its line in `tour/places.ts`, which feeds the tour and Pip's "where is ...?".
    A test checks that Pip's prompt lists the same places.
17. **Nothing is removed.** Every number, control, tab and shortcut stays reachable.

## Checking a screen
**Hover, press and open everything you added, at 1440x900 and at 1000x640, before you call it done.** A picture of the resting screen misses what only shows on
hover: the Desk's speech bubbles shipped cut off that way (D-237). `ui/tests/look/cut-off.js` checks the bubbles and the help tips in under a minute; its first lines
say how to run it. A new kind of bubble or tip gets a line there.


The preview runs on port 5291. Screenshots (only GET requests reach the server, so nothing is placed or saved):

```
WAIT=9000 node <scratchpad>/pw/shots.cjs http://127.0.0.1:5291 <out dir> 1600x950 heatmap "heatmap@risk~Risk"
```

`view@name~Text` clicks the element with that exact text first. Look at 1600x950 and at 1200x800.

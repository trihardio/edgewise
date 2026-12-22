# Deviations from PREREG.md (each written before the affected result was read)

1. **Regime pin (before any result).** Round 14 W1's `prime_regime` now fails its own probe: `data/regime.py` keeps the
   index CLOSES in `_MEMO` and labels them in `table()`. I use round 15 W5's pin (closes from `regimes_idx.csv`,
   checked equal to the CSV label on every session) for the shared label, and patch `regime.table` for Part B's
   variant labels. Same labels as preregistered.
2. **Hourly universe (before any hourly result).** "Traded that bar (volume > 0)" is not applied to hourly bars: the
   09:00 hourly bar's volume is 0 in the Yahoo cache (known trap), so it would drop the open bar for a data reason.
   Hourly universe = the stock had traded value in the 20 sessions before the bar's session (round 13 W1's point-in-time
   `value20` > 0). Hourly price limits: round 13 W1's `ara_arb` (ARB 7% in both windows) reused unchanged; trades that
   span a split-like jump are dropped as in round 15 W5.
3. **Daily random control (before any result).** Random entries use the market-order copy of the spec (no buy stop)
   for every rule, so they compare with NM trades directly; fired trades keep the rule's own buy stop.
4. **Degenerate stops (after the first run printed the class verdict lines, whose means were dominated by these rows, -10,710R and the like; no rule was chosen from them).** The first
   pooled table was meaningless: 46,491 of 1.27 M daily trade rows have a stop under 1% of the entry price (27,935 under
   0.1%), giving R of -500 and worse. They come from ATR(14) collapsing on runs of flat, untraded Yahoo bars in thin
   stocks (all 8 rules use ATR or structure stops; fired trades have 111 such rows, NM/LIVE/RND the rest). The live bot's
   52-week near-miss stops were 3.6-30% of the fill (paper.json). Rule: trades with a stop under 1% of the entry are
   dropped from every R table and counted per kind; mean % per trade (unaffected by the stop) is shown beside R.
5. **C3 gaps on copied opens (before any Part C result).** The panel's open equals the close on 55-98% of liquid bars
   in 2006-2014 (W1 `sanity.json`: 2010 95%, 2011-2012 98%), so an opening gap cannot be read there. C3's signal also
   requires `open != close` on the gap bar; its design sample therefore comes mostly from 2000-2005, 2013 and 2015-2017.
   For every E-mkt entry in those years the engine's "next open" is in fact the next close (a later fill, not lookahead).
6. **Part C degenerate stops (after the first design table, whose random and shifted columns read -5e11R).** C1 and
   C3 use the signal bar's range (`high - low`, `close - low`), which is 0 or near 0 on flat or copied-open bars; random
   and shifted entries hit such bars often. As in Part A, a trade whose stop is under 1% of the entry is dropped from
   REAL, RND and SHIFT alike, and every Part C rule gets the plan check "stop distance >= 1% of the price" (a live rule
   would place no order there). The REAL means of C1 and C2 changed little (C1-6 was the one REAL column affected);
   no version was chosen from the polluted table.

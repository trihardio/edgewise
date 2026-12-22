# S1 sources scout: hand-back (saved by the lead, 2026-12-22)

File: `SOURCES.md` in this folder (about 56 KB). Web research only, no code changed, no backtest.
Counts: section 1 (IDX) 19 entries, section 2 (index futures) 12, section 3 (crypto) 11. Every entry has verified-by,
rule, result, weaknesses and `already tested here?`, checked against the crypto ledger, the Decision Log, the vault
notes and `strategies/*.yaml`.

## Top picks

IDX (5):
1. Kullamagi breakout: 10-over-20 market filter, prior-run filter, skip when the stop is wider than 1 ATR, trail on a
   10/20-day close. A 25-27% win-rate, 4R-winner rule, which fits IDX where 15% of trades carry the book.
2. Minervini trend template plus a VCP tight-pivot entry before the new high. 52-Week High Hold v10 covers the base
   break and the regime gate, but not this entry.
3. Episodic pivot on daily bars: the tail of the earnings-return signal round 12 found real but small (+0.148R on 535
   trades).
4. O'Neil follow-through and distribution days as the IHSG gate: aims at the regime failure directly and replaces the
   lagging SMA200 label. No independent test exists, so it is a hypothesis.
5. Smooth-trend filter (Clenow R-squared, frog-in-the-pan ID) on picks 1 and 2.

Index futures (4):
1. Noise-area intraday momentum (Zarattini/Aziz/Barbon, SFI 24-97): 19.6% net, Sharpe 1.33, -25% drawdown on SPY
   2007-2024.
2. Last-half-hour momentum (Gao et al. JFE 2018; Baltussen et al. JFE 2021). Small effect (R-squared 1.2-1.6%):
   measure costs first.
3. 5-minute ORB with a random-direction control and a risk floor. An outside replication shows NQ gross +0.147R, net
   0.002R, rule minus random +0.124R.
4. Crabel stretch/NR7 plus Williams volatility breakout. The weakest-documented of the four.

Crypto (3; no fourth that is both documented and untested):
1. Portfolio-level volatility targeting of the daily trend book (25% target, 200% cap, monthly rebalance), from
   "Catching Crypto Trends". Sizing, not a new entry.
2. Delta-neutral perp-vs-spot basis (He/Manela/Ross/von Wachter; BIS carry paper). Needs no direction, but expect
   Treasury-bill-level yield.
3. Sunday-evening-to-Monday time gate on a BTC intraday trend rule. One practitioner blog: a hypothesis.

## Already dead or fading (flagged in the file)
- Connors RSI2, short-term reversal, MAX, IVOL, 52-week-high cross-section, MSCI, foreign flow, PEAD as a stand-alone
  rule and V36 VRP are already tested here.
- Pre-FOMC drift and overnight/European-open drift have faded (NY Fed, July 2026).

## Could not verify
- SSRN returned 403 and the Zarattini PDFs were unreadable: their exact noise-band and cost details, and Gao et al.'s
  own trading result, are unconfirmed.
- Minervini's RS 70 and VCP thresholds, Kell's rule thresholds, Clenow's exit rules and the book's own results, Frog in
  the Pan (the search missed the paper).
- Wen et al.'s results, Carver's records, Raschke's records, Michelle Williams' 1997 win.
- AAII's 19.2% CAN SLIM figure at the page level.
- No Indonesian-specific paper met the "documented" bar: the momentum studies are small-journal and pre-2008, the
  auto-rejection work is theses on volatility.
- USIC records are statement-checked by the organiser, not audited; the facts come from a compilation site.
- Kullamagi's equity figures come from the Schwager/Coyle 2026 book via a compilation site; the book was not opened.

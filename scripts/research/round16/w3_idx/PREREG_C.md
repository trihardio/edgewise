# Round 16, W3 (IDX): pre-registration, Part C (new swing rules by a different route)

Written 2026-12-22 after reading `vault/30-Research/IDX research ledger.md` (Table A I01-I82, List E, List F) and
`scripts/research/round16/s1_sources/SOURCES.md` (section 1, Top picks), before any Part C number was computed. Part A
and B are in `PREREG.md` (hashed earlier). Thresholds of Kullamagi, Minervini and Clenow are not verified in the
sources (SOURCES.md says so); the values below are fixed here from the source descriptions, not searched.

## Common to every version
- Data: round 14 W1 daily panel (838 stocks, Yahoo, adjusted, 2000-2026-12-11). Survivorship: stocks delisted before
  2026 are missing; this cannot be repaired from free data (ledger List E 4). Relative-strength ranks are computed among
  the stocks the panel has on each date, so they share that bias.
- Universe on the signal session: `sma(close * volume, 20) >= 5e9` (the tested book's floor, I52) and `close >= 200`
  (D-046: entries under Rp 200 lose once ticks are charged), plus `pumps.filter_rules("idx", 1)` as the live batches.
- Engine: `edgewise.backtest.engine.run` via the forced-signal patch (proved trade for trade against the plain engine on
  BBRI x 3 rules, `|dR| = 0`, Part A). IDX costs from `config/markets.yaml` (buy 0.15%, sell 0.25%), 1 tick a fill,
  lots of 100; 2x = `Costs.scaled(2)` (2 ticks a fill plus double fees: this is the stress for Yahoo's off-by-a-tick
  opens). Entry-day bars locked at the upper limit dropped; exits on a fully lower-locked bar moved to the next open.
- Entries: E-mkt = next session's open after the signal close; E-stop = a buy stop one tick above the signal bar's high,
  live N sessions (engine `entry.stop`), filled at max(open, level). Stop = fill minus the signal's stop distance.
- IHSG 10/20 filter (Kullamagi's market filter, a different label from SMA200): on session t, IHSG SMA10 > SMA20,
  SMA10 > its value at t-1 and SMA20 > its value at t-1 (closes of `regimes_idx.csv`).
- Splits: design = signal before 2018-01-01; validation = 2018-01-01..2026-12-11, read once for the finalists only.
  Regime-first: every cell reported inside bull / mixed / bear of the shared label.
- Controls: (a) random same-session entries in the same universe and liquidity band (Rp 5-12 bn, 12-50 bn, >= 50 bn),
  same entry type and exits, 5 draws per trade; (b) the version's own signal shifted by a random 1-7 sessions per trade.
- Pass rule (round 15's paper-route rule, IDX form, stricter where noted): design >= 30 trades, mean R > 0 with the
  day-clustered bootstrap (5,000) 5th percentile > 0, PF >= 1.2, > 0 at 2x, beats both controls by >= 0.05R.
  Validation >= 30 trades, mean R > 0, > 0 at 2x, PF >= 1.1, > 0 without the best 5% of stocks and without the best 10
  days, beats the in-regime random control, > 0 in at least 75% of the validation years with 10+ trades, and in at
  least half of the validation bear episodes it trades in. Grade-B gates (`config/risk.yaml -> backtest_gates`) and the
  official grade reported beside it, never claimed unless met.
- Selection: round 1 = all versions below on design; the design-best version of each family (highest design mean R at
  2x with >= 30 trades) gets the C4 filter; finalists (at most 3) = versions that pass the design rule, best design 2x
  mean R first; one validation read each, then years, Monte Carlo, demo account (Rp 100 m, 1% and 0.25%, risk.yaml,
  median of 200 same-day orders) at 1x and 2x.

## C1. Kullamagi breakout (SOURCES 1.2, Top pick 1): 8 versions
Nearest failed parents: 52-Week High Hold v10 / Squeeze Release (I12, I22: they need the bull SMA200 label, F1, so they
stand aside in every bear) and stop-width tests (I62: tighter stops alone lost). Cause avoided: the rule carries its own
faster market filter (10/20) and enters only leaders after a 30%+ run that pause in a tight base; the 1-ATR skip keeps
the risk small without moving the stop of a wide setup closer.
Setup at the signal close: close / lowest(low, 63) >= 1.30; (highest(high, 10) - lowest(low, 10)) / close <= 0.15;
close > sma(close, 10) and close > sma(close, 20); IHSG 10/20 filter on.
- E-stop: setup holds and close >= 0.97 * highest(high, 10); buy stop above the signal bar's high, live 1 session;
  stop distance = high - low of the signal bar; skipped if that is more than ATR(14).
- E-mkt: close > prev(highest(high, 10), 1) (the breakout close) with the setup measured on the previous 10 sessions
  and the filter on; stop distance = close - low; skipped if more than ATR(14).
- Exits: Xa close < sma(close, 10) (sell next open); Xb close < sma(close, 20); Xc one third off at +2R, break-even
  after it, rest on Xa. All: no target, the stop, 60-session time stop.
- Versions C1-1..6 = {E-stop, E-mkt} x {Xa, Xb, Xc}. C1-7 / C1-8 = E-stop Xa / E-mkt Xa with the shared SMA200 bull label
  in place of the 10/20 filter (the route check).

## C2. Minervini trend template + VCP pivot before the new high (SOURCES 1.1, Top pick 2): 8 versions
Nearest failed parent: 52-Week High Hold (enters AT the new high, needs the IHSG bull label, F1). Route: a per-stock
stage-2 template in place of the index label (so a leader can be bought while IHSG is bear or mixed) and entry on a
tight pivot below the 52-week high.
Template: close > sma150, close > sma200, sma150 > sma200, sma200 > prev(sma200, 22), sma50 > sma150, close > sma50,
close >= 1.30 * lowest(low, 252), close >= 0.75 * highest(high, 252), RS = 252-session return percentile among the
day's universe >= 70. VCP: ranges (max high - min low) / max high of sessions 1-10, 11-20, 21-30 back, each smaller
than the one before, the last <= 10%; sma(volume, 5) < sma(volume, 50). Pivot = highest(high, 10) < highest(high, 252)
measured on the previous session (before the headline new high).
- E-mkt: VCP and template held on the previous session and close > that session's pivot with rvol(20) >= 1.5; market
  next open. E-stop: VCP and template hold and close >= 0.97 * pivot; buy stop above the signal bar's high, live 2
  sessions. Stop distance = min(close - lowest(low, 10), 0.08 * close) (Minervini's 7-8% cap).
- Exits: Xa target +20% (percent), stop, 60-session time stop; Xb close < sma50, no target, 126 cap; Xc half at +2R,
  break-even after, rest on Xb.
- Versions C2-1..6 = {E-mkt, E-stop} x {Xa, Xb, Xc}; C2-7 = E-mkt Xb plus the IHSG 10/20 filter; C2-8 = E-mkt Xb plus
  the shared bull label.

## C3. Episodic pivot on daily bars (SOURCES 1.2 / 1.12, Top pick 3): 5 versions
Nearest failed parents: gorengan ignition day (I68, D-155: thin stocks, pumps reverse) and the gap-up-holds event (I08).
Route: liquid stocks only (Rp 5 bn floor measured on the session BEFORE the gap), an opening gap (news shock) held into
the close, not an intraday run; ARA-locked days skipped (cannot be bought).
Signal: open / prev(close, 1) - 1 >= 10%; volume >= 3 * sma(volume, 50) of the prior 50 sessions; close >= open;
close in the top half of the day's range; high > low (not locked). Stop distance = close - low.
- C3-1 E-mkt Xa, C3-2 E-mkt Xb, C3-3 E-stop (live 2) Xa, C3-4 E-stop Xb (exits as C1); C3-5 = C3-1 with a 7.5% gap.

## C4. Smooth-trend filter (SOURCES 1.6 / 1.17, Top pick 5): 2 versions
On the design-best version of C1 and of C2: add R-squared >= 0.65 of ln(close) regressed on time over the last 90
sessions (Clenow's window; the threshold is not in the source I can verify, fixed here).

## Count
C1 8 + C2 8 + C3 5 + C4 2 = 23; with Part B's 3, 26 of 40.

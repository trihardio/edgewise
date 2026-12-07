# Crypto round 11: protocol for every tester (written 2026-12-08, before any return was computed)

Rassam, 2026-12-08: round 10 "barely changed anything"; do another round, "strategize better and take different
steps than before", "find a workaround", deep research, use all the knowledge and find new ones.

## What is different from rounds 1 to 10
1. **Start from who is forced to trade, not from a chart rule.** Each family names the payer (listing sellers, Korean
   retail, crowded leverage, funding payers, holders of diluting tokens) and uses data that shows that payer.
2. **Few shots, not a search.** At most 12 pre-declared versions a family. Rounds 6 and 7 ran about 1.3 million
   versions and the best of them was chance.
3. **New data where it exists** (Binance `metrics` positioning files, Bybit open interest and account ratios, Upbit
   notice timestamps), so a holdout can be clean for that data.
4. **Replication looks.** Where a published source reports an out-of-sample result and this project's own window for
   that exact rule is unread, the published rule is frozen and gets its one look. This is declared here, up front, for
   the families marked "replication" below; it is not a mid-run override.
5. **Size is measured too.** One family measures position size and a combined book on the trades that already passed.
6. **An independent checker** re-derives every passing number before the lead reports it.

## Read before writing code
- `data/results/research/crypto_round11/scout/ledger.md`: 78 families already tested. Do not re-run a row. If your
  family touches one, say which row and how yours differs.
- `data/results/research/crypto_round11/scout/data_map.md`: cached data, exact loader signatures (section 1.5), cost
  conventions, the traps in section 1.6, and what can be downloaded.
- `data/results/research/crypto_round11/scout/web_academic.md` and `web_practitioner.md`: the published evidence.
- `vault/30-Research/2026-12-07 Crypto strategies round 10.md`: the last round, same protocol family.

## Windows
- **Design:** everything before 2024-07-01. Assert this on load, as the round 9 and 10 loaders do.
- **Holdout:** 2024-07-01 to 2026-10-31 (the cached perp bars end there). Other rules have read this window; it counts
  as unread only for a rule or a data set no earlier round looked at there (the ledger's Table C says which).
- **Fresh:** from 2026-11-28. Too short to test anything; forward test only.

## Order of work (no step is skipped)
1. Write `predeclared.md` in your results folder before computing any return: the hypothesis, who pays, every version
   (at most 12), the gate, the controls. Record its sha256 in `looks.json`.
2. Bar sanity on any source you have not used before: flat bars and zero opens by year; a zero field is not "did not
   trade".
3. Run the design. Write `design_results.json` and a table.
4. A version that passes design, or a version named as a replication look in your brief, may get **one** holdout look.
   Before it: write `frozen-<version>.json` with the rule, the pass rule and the reason, and append to `looks.json`.
   After it: no second look, no re-cut presented as the result. Cuts made after the look are labelled "after the look".
5. Write `report.md`: what was tested, every number with its sample size, what failed and why, what was not tested.

## Gates
Trade rules, design: at least 100 trades on at least 40 entry days (an event family with fewer says so and cannot
pass on design alone); average at least +0.15R at 1x costs and above 0 at 2x; profit factor at least 1.3;
day-clustered t at least 2.5; above 0 without its best 5 days and without its best 10 coins; beats its control at
t 2.0. Report the win rate with the break-even win rate and trades a year beside it.

Baskets, design: Sharpe at least 1.0 at 1x and 0.5 at 2x; maximum drawdown no deeper than 25%; Sharpe at least 0.5
with the ten best coins taken out of the universe; a positive year in at least 60% of years.

Holdout pass rule (default, freeze your own if stricter): the same numbers as design, with t at least 2.5. About
eight looks are planned for the whole round, so t 2.5 keeps the round-wide false-pass rate near 5%.

`config/risk.yaml → backtest_gates` still applies to anything proposed as a strategy (100 trades, PF 1.3, drawdown
25%, +0.15R, out-of-sample at least half of in-sample, 2x costs, Monte Carlo drawdown 35%).

## Costs and fills
- Fee 0.05% a side. Slippage 2 bps for BTC and ETH, 10 bps for other coins, 30 bps for an entry within an hour of a
  news notice. 2x costs: fees and slippage doubled, funding paid doubled, funding received unchanged.
- Real funding with its sign on every perp position. The cached `rate` is per settlement and the interval changed
  over time (8h, then 4h and 1h for many coins): sum actual settlements, never multiply by an assumed count.
- A signal uses only bars closed at decision time; fill at the next bar's open. A notice is tradable from the first
  bar that opens at least 5 minutes after its timestamp.
- Shorts: a stop fills at the worse of the stop and the bar's open. A version without a stop reports its worst trade
  against its margin, and a basket models liquidation: a short leg that rises 100% from its last rebalance price (1x
  isolated) is closed at that loss.
- A coin with no bar (halt, delisting) is closed at its last close with exit costs. Dead coins stay in the universe.

## Controls and checks
- Universe point in time (`perp_members_*`, `pit_top*`): never today's list.
- Random controls: the same day on a random other eligible coin, and a random day on the same coin. Not the same
  month (biased, see the memory note on control traps).
- Leak check: a version handed one future bar must score higher than the honest version, and say by how much.
- Count entry days and coins, not only trades. Report results by year.
- pandas 3: the bar index is `datetime64[s]`; convert with an explicit unit, never divide int64 by 10**9.
- A cached download can hold a refusal sent as HTTP 200 (Bybit "Too many visits"): check the payload's own status
  before saving it.

## Boundaries
- Code under `scripts/research/crypto_round11/<family>/`, results under
  `data/results/research/crypto_round11/<family>/`, downloads under `data/cache/round11_<family>/`.
- Do not edit `src/`, `strategies/`, `config/`, `vault/`, `tests/`, `agents/` or any file of another family. No git
  commands that change anything. The lead wires results into the app and the vault.
- Outside requests: public endpoints only, default client identity, at most 20 requests a second, no name, email or
  project name in any URL, header or payload. A site that refuses scripts is recorded and left; no fake browser.
- Tool results over about 4 KB are cut: print only the answer, write the rest to a file.
- Every new simulator gets an assert-based self-test (a hand-computed trade with fees, funding and a stop).
- Never state a number that was not measured. Say what could not be tested.

## Final message to the lead (under 500 words)
Results folder; one table of every version (sample, average or Sharpe at 1x and 2x, win % with break-even, t,
verdict); any holdout look with its frozen file; the strongest case against your best result; what was not tested.

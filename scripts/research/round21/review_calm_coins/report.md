# Review of calm_coins: Calm in Bulls (2026-12-24)

**Verdict: HOLDS, as a MOONSHOT.** My own simulator and daily bars built from raw hourly files give **+12.3% a year, Sharpe 1.06, worst fall 12.0%** for
2022 to 22 December 2026 (claim 10.7 / 0.87 / 14.2). The number is real. The proof is thin: t 1.96, and 2024-25 made nearly all of it.

| 2022-26, 1x, after costs | 2022 | 2023 | 2024 | 2025 | 2026 | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|---|---|
| Lab's claim | -2 | -1 | 41 | 21 | 0 | 10.7 | 0.87 | 14.2 |
| Mine, the lab's start day, its stop fill | -1 | -4 | 40 | 17 | -1 | 9.1 | 0.79 | 15.0 |
| Mine, average of all 7 start days | 0 | -3 | 38 | 24 | 2 | 11.3 | 1.00 | 12.1 |
| **Same, stops filled on hourly bars, 59 coins the lab's list lacked added** | 3 | -2 | 40 | 22 | 3 | **12.3** | **1.06** | **12.0** |
| Lab's start day, twice the costs, stops 2% worse | -2 | -7 | 35 | 9 | -3 | 5.4 | 0.51 | 18.0 |
| Orders one day late | -2 | 2 | 41 | 23 | 0 | 11.6 | 0.95 | 12.9 |

The seven start days alone gave 9.6% to 14.5% (middle 12.3%, Sharpe 1.01) with hourly stops. The lab's day is one of the weaker ones, so it was not a lucky pick.

## The gap to the lab (9.1 against 10.7, daily correlation 0.96)
It is the yearly choice, not the engine. The lab's picks on my returns give 10.5%; my picks on the lab's returns give 9.3%. My accounts start empty on 1 July 2020, the lab's
were already in position, so early Sharpes and some picks differ. The bull versions match at 0.97 or better. For 2027 I get the same five versions.

## What I tried to break
- **Future data:** signals use bars closed before the open that is traded. Trading a day later costs nothing.
- **Prices and dead coins:** two independent builds differ by more than 0.1% on 2 of 584,418 closes. 684 coins, dead ones included. The lab's list lacks 59 real coins; adding them moves the
  same start day from 9.1% to 9.2%.
- **Funding:** matches the raw files. Missing on 0.3% of held coin-days (mostly ICP and TLM 2021, ANT and MDT 2023-24). All funding together costs 1.4% a year.
- **Stops:** first hour that touches the stop, filled at the next hour's open plus fee and normal slippage (not the lab's extra 0.5%). The average fill was 0.5% better than the stop; 1 in 100 was 15% or more worse, the worst 227%.
- **Market exposure:** beta to bitcoin -0.03. After bitcoin and the average coin, 6.4% a year is left, t 0.94 (lab's start day).
- **Luck:** 24 books of random coins under the same gate: Sharpe -0.90 to 0.03 against 1.12. The gate moved to random dates, 24 times: at most 0.78 against 1.01.
- **Gate length** (12 bull versions with the stop): 50 to 300 days all earn, 8.9% to 12.2% a year. 200 is the best of the six, by a little.
- **A few coins:** without the ten best coins 40 of 75 points of profit remain.

## What stays weak
- **The gate is hindsight.** Without any gate on the menu the chain makes 1.8% a year, Sharpe 0.19. The lab says so.
- **Two years.** Without 2024: 6.1% a year. Without the ten best days: 4.8% (lab 4.1% and 3.0%).
- Long side alone -1.3% a year, short side alone +7.8% with a 40% fall: the pair is needed.
- Unlike every book on paper: highest correlation 0.37 daily, 0.49 weekly (Failed-bounce Short, Miner All).
- 1.5x gives 18.3% with a 17.5% fall, same Sharpe. That is leverage, not edge.
- Bitcoin last closed above its average on 11 November 2026, so the book would open nothing today.

**NOT_CHECKED:** the Bybit-only coins, the 2017-20 bitcoin pairs, the held-against-resized claim, the lab's section 3 on the existing books, and whether the size of each order fits the book of small coins.

Corrected daily returns: `returns_calm_in_bulls_corrected.csv`. Code: `panel.py` (bars), `sim.py` (engine), `main.py`, `tests.py`, `stops.py all`, `parts.py`, `fcheck.py`, `gap.py`, `gate_len.py`; logs in `data/`.

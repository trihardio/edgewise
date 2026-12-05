"""Write report.md (numbers come from the result files)."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L
O = L.OUT
E = pd.read_parquet(O / "events.parquet"); P = E[E.has_perp_at_event]
T = pd.read_csv(O / "cells_train.csv"); V = pd.read_csv(O / "cells_valid.csv")
TP = {x["id"]: x for x in json.loads((O / "train_panels.json").read_text())}
VP = {}
for x in (json.loads(l) for l in (O / "panels.jsonl").read_text().splitlines()):
    VP[x["id"]] = x
ES = pd.read_csv(O / "event_study.csv")
OV = pd.read_csv(O / "overlap_lds.csv")
ver = [json.loads(l) for l in (O / "versions.jsonl").read_text().splitlines()]
from collections import Counter
cnt = Counter(v["split"] for v in ver)
sha = ver[0]["prereg_sha"]

def row(cid):
    t, v = TP.get(cid), VP.get(cid)
    f = lambda d, k: "-" if d is None or d.get(k) is None else d[k]
    return (f"| {cid} | {f(t,'n')} / {f(v,'n')} | {f(t,'avg_r')} / {f(v,'avg_r')} | {f(t,'win')} ({f(t,'be_win')}) / {f(v,'win')} ({f(v,'be_win')}) | "
            f"{f(t,'per_year')} / {f(v,'per_year')} | {f(t,'demo_pct')} ({f(t,'demo_dd')}) / {f(v,'demo_pct')} ({f(v,'demo_dd')}) | "
            f"{f(t,'t_day')} ({f(t,'days')}d) / {f(v,'t_day')} ({f(v,'days')}d) | {f(t,'avg_net_pct')} / {f(v,'avg_net_pct')} |")

def rand(cid):
    v = VP[cid]; r = v["random"]
    return f"| {cid} | {r['any_pct']} ({r['any_rand_mean']}) | {r['same_pct']} ({r['same_rand_mean']}) | {v['neighbors_val_avg_r']} | {v['wo_best3_coins']} | {v['wo_best3_months']} | {v['per_year_val']} | {v['r_x2']} | {v['r_real']} |"

ids = ["N1_perp_s_d6_H72_S6_E2", "N1_perp_s_d0_H24_S12_E1", "N1_all_s_d6_H72_S6_E2", "N1_all_s_d6_H24_S6_E2",
       "N2_upbit_s_d6_H72_S6_E1", "N2_upbit_s_d6_H72_S6_E2"]
W = []
w = W.append
w("# Pump and dump round 1, news search (N1, N2): result\n")
w("**Finalists: none.** No cell reached t >= 2.5 on validation with its other checks; 218 cells were scored (168 on training, 50 on validation). "
  "Nothing here is an edge claim. Paper research only; the holdout (entries from 2024-07-01) was never read, scored or printed (loaders filter `time < 2024-07-01` in the parquet read and assert it; announcement lists are dates only).\n")
w("## What was built (all in scripts/research/pump_round1/news/)\n"
  "fetch_binance.py, fetch_upbit.py (announcement lists), build_events.py (parse + classify + perp match), evlib.py (guarded loaders), evrun.py (event harness on the app's real engine), "
  "prereg.py (pre-registration, sha256 " + sha + "), score.py (training / validation cells), valid.py, full.py (validation panel), train_panel.py, eventstudy.py, overlap.py, make_report.py. "
  "Results, trades, specs and logs: data/results/research/pump_round1/news/ (versions.jsonl has every version; events.parquet every parsed event).\n")
w("## Event data: sources, paging depth, parsing\n"
  "- Binance announcement list (plain client name `Edgewise-research`, no disguise): catalog **48** New Cryptocurrency Listing: 2312 items, back to 2017-07-21 (whole). Catalog **161** Delisting: 447 items, back to **only 2022-02-17**. "
  "Catalog **49** Latest Binance News: 4200 items back to 2019-09; it holds the older delistings (2020-2021), the futures delistings of 2021 and the monitoring-tag notices (the tag was introduced 2023-07-25). "
  "Catalogs 93, 157, 128 answered HTTP 429 after the first burst and were not used. Delistings before 2022 therefore come only from catalog 49 and may be incomplete.\n"
  "- The article-body endpoint answered 429 to a plain client; it was **not** retried with a disguise. 'Notice of Removal of Spot Trading Pairs' (title = a date, pairs only in the body) is therefore classified from the spot archive: "
  "a coin whose USDT spot pair has its last bar within 14 days after the notice and that has a perp (class REMOVE_SPOT). A pair that stopped for another reason in that window is also caught (known limit). BTC/ETH/BUSD pair removals are not coins leaving and are ignored by this rule.\n"
  "- Classes: DELIST_SPOT (title 'Binance Will Delist A, B, C on date'), DELIST_PERP (Binance Futures delists USDT-margined perps; coin- and BUSD-margined skipped; only counted when the perp ends within 45 days), REMOVE_SPOT, MONITOR (monitoring tag added/extended), "
  "LIST_SPOT ('Binance Will List X (X)', Seed Tag included; Earn/Margin/Convert/Futures-launch/Leveraged-token titles excluded), UPBIT_KRW. One row per announcement and coin; tickers from the parenthesised symbols or the comma list; a coin counts once per set (first notice).\n"
  "- Upbit: api-manager.upbit.com/api/v1/announcements (category=trade) answered a plain request: 833 notices, 2017-10-27 to 2026-12-04, exact `first_listed_at` (KST, converted to UTC) used as the release time. "
  "First KRW-market notice per ticker; postponement/change notices skipped. api.upbit.com/v1/market/all lists live markets only (delisted Upbit markets are missing), so it was not used for events. Upbit notice coverage of 2021-2022 looks thin (9 and 2 KRW notices of coins with a Binance perp).\n"
  "- 'Has a perp' = the coin's USDT-M perp has a candle before the release. Entry = first 1h bar that opens after the release (plus d bars). A delisted perp's file ends at its last real bar (zero-volume bars dropped); the engine closes there (`end_of_data`).\n")
w("## Event counts (coin x announcement, a Binance perp already trading at the release)\n")
w("By type and year (announcement dates only; 2024+ rows after the cut are counted from the list, never scored):\n```\n" + P.groupby(["kind", "year"]).size().unstack(fill_value=0).to_string() + "\n```")
w("By window:\n```\n" + P.groupby(["kind", "split"]).size().unstack(fill_value=0)[["train", "gap", "valid", "holdout"]].to_string() + "\n```")
w("Holdout counts only include perps whose first candle is before 2024-07-01 (later perps are invisible by design), so they are under-counts.\n")
w("Events that were really scored (one per coin per set, enough bars around the event): training N1_perp 11, N1_spot 3, N1_all 12-13, N2 Binance listing 0 (1 event, no tradeable bars), N2 Upbit 15; "
  "validation N1_perp 13 (**4 announcement days**: 2024-03-19, 03-25, 05-06, 05-08), N1_all 19 (8 days), N1_spot 6 (too few), N2 Binance listing 4 (too few: training had none), N2 Upbit 11 (10 days), monitoring tag 7 (3 announcement days). "
  "Events from one announcement are correlated (Binance delists perps in batches), so the effective sample is the number of days, not trades.\n")
w("## Pre-registration and version count\n"
  f"prereg.json (sha256 {sha}) was written before any event was scored. Cells: sets N1_perp, N1_spot, N1_all (short), N2_bin and N2_upbit (long and short) x delay d {{0,6}} bars x hold H {{24,72}} h x percent stop S {{6,12}} x exit "
  "E1 (stop, 2R target, time stop) / E2 (E1 + 50% off at +1R, break-even at +1R, SL+ 1R after +2R) / E3 (no target, ATR(14)x3 trail after +1R, time stop). 168 cells on training. "
  "Advance rule (fixed before): training n >= 8, mean R >= +0.10 at 1x and > 0 at 2x costs; fewer than 8 trades = 'too few to judge'. 39 cells advanced + 1 descriptive monitoring-tag cell (no training sample exists: the tag started 2023-07-25) = 40 validation looks, plus 10 neighbour cells run for the one-step check. "
  f"**Total versions: 218** (versions.jsonl: train {cnt['train']}, valid {cnt['valid']}, valid_neighbor {cnt['valid_neighbor']}). Costs: the app's engine crypto 'market' costs (alts slippage tier, fee, flat 0.01%/8h funding charged to both sides) at 1x and 2x; "
  "`r_real` replaces the flat funding by the coin's real settlements. Position size: engine default 1% risk, 20% cap.\n")
w("## Raw reaction (no stops, no costs): perp return from the first open after the release\n```\n"
  + ES.groupby(["set", "split"]).agg(n=("ticker", "size"), mean_6h=("r6", lambda x: round(100 * x.mean(), 1)), mean_24h=("r24", lambda x: round(100 * x.mean(), 1)),
                                       mean_72h=("r72", lambda x: round(100 * x.mean(), 1)), median_72h=("r72", lambda x: round(100 * x.median(), 1)),
                                       pct_down_72h=("r72", lambda x: round(100 * (x < 0).mean()))).to_string() + "\n```")
w("(percent; only events with 72 h of bars before the cut.) Direction is as the ideas say (coins fall after delisting and after an Upbit KRW listing in training), but the validation Upbit mean is -0.9% at 72 h with a +2.2% 6 h bounce, and the means are small against costs and stops.\n")
w("## Training by cell family (1x engine costs)\n```\n" + T.assign(setside=T["set"] + "_" + T["side"].str[0]).groupby("setside").agg(
    cells=("id", "size"), max_trades=("n", "max"), cells_positive=("avg_r", lambda x: int((x > 0).sum())), best_avg_r=("avg_r", "max"), worst_avg_r=("avg_r", "min")).round(3).to_string() + "\n```")
w("- **N2 Upbit long: all 24 cells negative on training** (best -0.163R, n 15): buying after a KRW listing loses; stopped there. **N2 Binance spot listing: 0 trades on training (1 event with no tradeable bars); 4 validation events exist but the cells were not advanced and not scored: too few to judge.** "
  "**N1_spot: 3 training trades: too few to judge.** N1_mon: no training sample.\n"
  "- Advanced to validation: 39 cells (N1_perp, N1_all, N2 Upbit short). The grid is a family: 168 cells on 3-15 events each, so the best-of is expected to look good (selection, not edge).\n")
w("## Best training and validation result per idea (1x costs; train / validation)\n")
w("Columns: trades, mean R, win % (break-even win %), trades a year, demo account return % (max drawdown %), t on mean R by entry day (entry days), average net move % a trade. Demo = the app's pooled evaluation (`crypto_round2.evaluate`), 1% risk a trade, "
  "validation span 1.17 years; training span = first to last training event of the set.\n")
w("| cell | trades | mean R | win % (break-even) | trades/yr | demo % (dd) | t (days) | avg net % |\n|---|---|---|---|---|---|---|---|")
for c in ids: w(row(c))
w("\nN1_perp_s_d6_H72_S6_E2 is the best training cell for N1 (10 trades, +0.79R, 100% wins because half is banked at +1R and the stop goes to break-even); it is -0.079R on validation (t -0.33). "
  "N1_all_s_d6_H24_S6_E2 is the best validation mean R for N1 (+0.423R, 19 trades, 8 days) and N1_perp_s_d0_H24_S12_E1 has the best t (2.49, 4 days). "
  "N2_upbit_s_d6_H72_S6_E1 is best for N2 on both (train +0.83R, validation +0.34R, t 0.40). Monitoring-tag descriptive cell (validation only, 7 trades, 3 days): +0.600R, t 1.29, 6 of 7 trades in 2024.\n")
w("## Validation checks for those cells\n")
w("Random draws: 200 draws, same side and exits, percent of draws with a lower mean R than the cell (mean of the draws in brackets): *any day* = same coin, random entry hour in the validation window; *same day* = a random other perp, same release hour. Bar: both >= 95%.\n")
w("| cell | any day % (rand mean R) | same day % (rand mean R) | one step (d, H, S) val mean R | w/o best 3 coins | w/o best 3 months | per val year [n, R] | 2x costs R | real-funding R |\n|---|---|---|---|---|---|---|---|---|")
for c in ids + ["N1_mon_s_d0_H72_S12_E1"]: w(rand(c))
w("\n**Why nothing is a finalist.**\n"
  "- t by entry day: max over the 39 advanced cells is 2.49 (N1_perp_s_d0_H24_S12_E1, 4 entry days = 3 degrees of freedom, so 2.49 is about p 0.09, not 2.5-significant); best of 218 versions is expected to look like this. Cells with 8-10 days sit at t 0.4-1.5.\n"
  "- N1_perp_s_d0_H24_S12_E1: random draws 98.0 / 97.5 pass, but all 13 trades are in 2024 (no 2023 year), without its best 3 coins +0.006R, the 72 h neighbour is -0.068R, without best 3 months is empty (2 months), demo +2.1% / -0.3%, avg net +1.93% a trade, app grade D.\n"
  "- N1_all_s_d6_H24_S6_E2 (closest on the random-draw and neighbour checks: 100 / 100, neighbours +0.23 to +0.27R, without best 3 coins +0.231R): t 1.54, 2023 has 2 trades at -0.015R (not positive each year), without best 3 months -0.141R, demo +6.5% / -1.1%, avg net +2.54% a trade (intraday target 3-5%). Fails the bar on t, year and months.\n"
  "- N2_upbit short: validation 2023 is negative (4 trades, -0.23R), t 0.4-0.5, d=0 neighbour negative, without best 3 coins -0.265R; same-day draws 99% but any-day 79-81%. The training +0.83R did not repeat.\n"
  "- E3 (trail) beat the better of E1/E2 in 0 of the 9 advanced (set, d, H, S) groups where all were run.\n")
w("## N2 overlap with Crypto Listing Decay Short\n```\n" + OV.groupby(["kind", "split"]).agg(events=("ticker", "size"), spot_found=("age_days", lambda x: int(x.notna().sum())),
    age_10_24=("age_days", lambda x: int(((x >= 10) & (x <= 24)).sum())), lds_could_fire=("lds_possible", lambda x: int((x == True).sum()))).to_string()
  + "\n```\nLDS shorts a coin 10-24 days after its first Binance spot daily bar on a down day. Upbit lists coins a median 409 days after their Binance listing; no N2 event has a coin of that age; 1 of 26 Upbit events (train) could have fired an LDS signal within 3 days: about 4%, far under 50%. "
  "Binance listings in this set were 0 of 5. N2 would get its own look on overlap grounds; it fails on the numbers instead.\n")
w("## New inputs and live reading (only if the main session wants to look anyway)\n"
  "No finalist, so no frozen YAML. The harness input is `ev_k()`: bars since the last bar that opened at or before the announcement time (0 on that bar, NaN before); rule `ev_k() == d` fires at that bar's close, the engine enters at the next open (d=0 is the first bar that opens after the release). "
  "A live version would be 'bars since the latest delisting-type notice for this coin' read from the Binance list endpoint (catalog 161 and 49) and, for N2, from the Upbit announcements endpoint; neither is built.\n")
w("## Caveats\n"
  "- Tiny samples: validation N1 events sit on 4-8 announcement days; with 218 versions the best t is selection. 'Too few to judge' for N2 Binance listing, N1_spot and the monitoring tag.\n"
  "- No monitoring-tag training sample exists (the tag started 2023-07-25); its validation cell is descriptive, not finalist-eligible. 2024-2026 hold most monitoring-tag and spot-delisting events (see counts), all inside the main session's holdout.\n"
  "- Binance delisting list before 2022-02 comes from catalog 49 only; Upbit notices thin in 2021-2022; Upbit delisted markets unknown; REMOVE_SPOT classified from the spot archive, not the notice body; the DELIST_PERP rule drops notices whose perp kept trading for 45+ days (uses the perp's last bar: a classification of the notice, not an entry signal).\n"
  "- Delisted perps: the last 1-2 bars can be a settlement spike; the engine fills a stop at its price or the next open (gap fills at the open), so a few ~1 bar trades (ANC, 2022-05-13) are stops.\n"
  "- Events whose hold would reach 2024-07-01 are dropped (no bar at or after the cut is read).\n"
  "- Funding: the engine charges a flat 0.01%/8h to shorts too; `r_real` with real settlements is within about 0.07R of it in the cells above.\n"
  "- Random-draw percentiles treat events as independent; with clustered announcement days they flatter the cell.\n")
(O / "report.md").write_text("\n".join(W))
print(len("\n".join(W)))

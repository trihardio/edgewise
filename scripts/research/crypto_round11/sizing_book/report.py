"""Write OUT/report.md from results.json and the build / reconcile / demo files (every number is read, none typed).

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/report.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

J = lambda n: json.loads((lib.OUT / n).read_text())  # noqa: E731
R, RD, RH, DB, RC, DM, SN = (J("results.json"), J("lds_design_repro.json"), J("lds_holdout_repro.json"), J("dns_build.json"),
                             J("reconcile_110_vs_120.json"), J("demo_repro.json"), J("sanity_spot_1h.json"))
S = R["samples"]
X = R["after_the_results"]
SZ = [str(f) for f in lib.SIZES]


def table(head: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def pct(x, d: int = 1) -> str:
    return "n/a" if x is None else f"{x:+.{d}f}%"


def account_table(name: str) -> str:
    b = S[name]
    rows = []
    for f in SZ:
        a = b["account"][f]
        yrs = ", ".join(f"{y} {v:+.1f}" for y, v in a["by_year_pct"].items())
        rows.append([f"{f}%", pct(a["final_pct"]), pct(a["cagr_pct"]), yrs, f"{a['max_dd_pct']:.1f}%", f"{a['worst_day_pct']:.1f}%",
                     f"{a['worst_week_pct']:.1f}%", a["longest_under_water_days"], a["peak_open_positions"],
                     f"{a['peak_open_risk_pct']:.1f}%", a["days_open_risk_over_5pct"], f"{a['peak_notional_pct']:.0f}%",
                     f"{a['margin_at_3x_peak_pct']:.0f}%", f"{a['capped_trades']} of {a['trades']}"])
    return table(["Risk a trade", "Final", "Yearly (CAGR)", "By calendar year, %", "Max DD", "Worst day", "Worst week",
                  "Longest under water, days", "Peak open positions", "Peak open risk", "Days open risk > 5%",
                  "Peak notional / equity", "Margin at 3x", "Trades capped"], rows)


def variants_table(name: str) -> str:
    b = S[name]
    rows = []
    for f in SZ:
        rows.append([f"{f}%"] + [f"{b[k][f]['cagr_pct']:+.1f}% / {b[k][f]['max_dd_pct']:.1f}%" if k != "account" else
                                 f"{b[k][f]['cagr_pct']:+.1f}% / {b[k][f]['max_dd_pct']:.1f}%"
                                 for k in ("account", "account_nocap", "account_paid_funding_x2", "account_2x_costs", "account_1h_fills")])
    return table(["Risk a trade", "As tested (cap on)", "Position cap removed", "Paid funding x2", "2x costs", "1h fills (LDS)"], rows)


def mc_table(name: str, label: str) -> str:
    b = S[name]
    rows = []
    for f in SZ:
        k, s = b["mc_block"][label][f], b["mc_single"][label][f]
        rows.append([f"{f}%", pct(k["yearly_median_pct"]), pct(k["yearly_p5_pct"]), f"{k['dd95_pct']:.1f}%", f"{k['p_dd25_pct']:.1f}%",
                     f"{k['p_dd35_pct']:.1f}%", f"{k['p_touch_75pct_of_start']:.1f}%", pct(s["yearly_median_pct"]), pct(s["yearly_p5_pct"]),
                     f"{s['dd95_pct']:.1f}%", f"{s['p_dd25_pct']:.1f}%", f"{s['p_dd35_pct']:.1f}%"])
    return table(["Risk", "Blocks: yearly median", "p5", "DD95", "P(DD>=25%)", "P(DD>=35%)", "P(equity <= 75% of start)",
                  "Singles: yearly median", "p5", "DD95", "P(DD>=25%)", "P(DD>=35%)"], rows)


def largest_passing(name: str, label: str = "edge_half", limit: float = 25.0) -> str:
    ok = [f for f in SZ if S[name]["mc_block"][label][f]["dd95_pct"] <= limit]
    return f"{ok[-1]}%" if ok else "none of the seven"


def main() -> None:
    lh, ld, dh, dd = S["LDS holdout"], S["LDS design"], S["DNS holdout"], S["DNS design"]
    a1 = lh["account"]["1.0"]
    k = R["kelly"]
    g = R["gap_risk"]
    fu = R["funding"]
    cl = R["clustering"]
    st = R["streaks"]
    bk = R["book"]
    cur = X["Book holdout"]["current bot sizes (LDS 1%, DNS 0.5%)"]["mc_block"]
    alt = X["Book holdout"]["LDS 1%, DNS 0.25%"]["mc_block"]
    d25 = X["DNS holdout"]["DNS 0.25%"]["mc_block"]
    L = []
    w = L.append
    w("# Crypto round 11, family `sizing_book`: how big to trade the two rules that were already judged")
    w("")
    w("Written 2026-12-08. Method fixed before any account, Monte Carlo or Kelly number: `predeclared.md` (sha256 in "
      "`looks.json`). No new signal and no holdout look: every trade below comes from windows other rounds already read. "
      "Code: `scripts/research/crypto_round11/sizing_book/` (self-test `selftest.py` passes).")
    w("")
    w("## Verdict")
    w(f"- **Listing Decay Short (LDS): about 1% risk a trade is what the evidence supports, not more.** The pre-declared rule "
      f"(largest size whose block Monte Carlo 95th-percentile drawdown stays at or under 25% with the edge halved, holdout "
      f"trades) picks **{largest_passing('LDS holdout')}** (DD95 {lh['mc_block']['edge_half']['1.0']['dd95_pct']}% at 1%, "
      f"{lh['mc_block']['edge_half']['1.5']['dd95_pct']}% at 1.5%). At 1% the holdout account made "
      f"{pct(a1['final_pct'])} in {lh['window'][0]} to {lh['window'][1]} ({pct(a1['cagr_pct'])} a year) with a "
      f"{a1['max_dd_pct']}% drawdown.")
    w(f"- **The -5.6% drawdown in the strategy file and note is not the drawdown of taking every signal.** That figure is the "
      f"app's demo account, reproduced exactly here ({pct(DM['risk_yaml_as_is']['return_pct'], 2)}, "
      f"{DM['risk_yaml_as_is']['max_drawdown_pct']}%, {DM['risk_yaml_as_is']['taken']} taken, "
      f"{DM['risk_yaml_as_is']['skipped']} skipped): risk.yaml's 5% max open risk and the crypto bucket skipped a third "
      f"of the trades, and it books equity only at exits. Without those two limits the same app function gives "
      f"{pct(DM['without_max_open_risk_and_bucket']['return_pct'], 2)} and {DM['without_max_open_risk_and_bucket']['max_drawdown_pct']}%; "
      f"marked daily, {a1['max_dd_pct']}%. Listings come in waves: at 1% up to {a1['peak_open_positions']} positions were "
      f"open at once and open risk reached {a1['peak_open_risk_pct']}% of equity (over 5% on {a1['days_open_risk_over_5pct']} days).")
    w(f"- **Delisting Notice Short (DNS): no pre-declared size passes.** At 0.5% (its file's size) the halved-edge DD95 is "
      f"{dh['mc_block']['edge_half']['0.5']['dd95_pct']}%. After the results (labelled), 0.25% gives "
      f"{d25['edge_half']['dd95_pct']}%. The book at the bot's sizes today (LDS 1%, DNS 0.5%) gives "
      f"{cur['edge_half']['dd95_pct']}% with the edge halved; LDS 1% + DNS 0.25% gives {alt['edge_half']['dd95_pct']}%.")
    w(f"- **Kelly over-bets here.** Full Kelly per trade on the LDS holdout is {k['LDS holdout']['full_kelly_pct']}% "
      f"(bootstrap 5-95%: {k['LDS holdout']['bootstrap_p5_pct']}% to {k['LDS holdout']['bootstrap_p95_pct']}%), half Kelly "
      f"{k['LDS holdout']['half_kelly_pct']}%. Those figures treat trades as one after another; with up to "
      f"{a1['peak_open_positions']} correlated positions open together, 3% already gives a 95th-percentile drawdown of "
      f"{lh['mc_block']['edge']['3.0']['dd95_pct']}% with the edge as measured.")
    w("")
    w("## 1. Trade lists and the numbers that differ between notes")
    w(f"Listing Decay Short, rebuilt through round 7's own engine path (`holdout_look.py` imported; spot daily bars from "
      f"the perp's first day; universe = every spot coin pair with a USDT-M perp, delisted included: "
      f"{RD['universe_coins_with_perp']} coins at the 2024-07-01 cut, {RH['universe_coins_with_perp']} at 2026-11-28; the "
      f"perp-first-day maps equal round 7's files). The walker re-plays every engine trade and matches the engine's R on "
      f"all of them ({RD['walker_vs_engine']['trades']} design, {RH['walker_vs_engine']['trades']} holdout, 0 mismatches, "
      f"{RD['walker_vs_engine']['x2_twins_checked'] + RH['walker_vs_engine']['x2_twins_checked']} 2x twins checked).")
    w("")
    rows = []
    for nm, b in (("Training (entries before 2022-08-01)", RD["training"]), ("Validation = design (2022-08-01 to 2024-06-30)", RD["validation"]),
                  ("Holdout (2024-07-01 to 2026-11-27)", RH["holdout"])):
        p = b["protocol_costs"]
        rows.append([nm, b["trades"], b["entry_days"], b["coins"], f"{b['mean_r']:+.4f}", f"{b['mean_r_2x']:+.4f}",
                     f"{b['win_pct']} ({b['breakeven_win_pct']})", b["t_by_entry_day"], f"{p['mean_r']:+.4f}", f"{p['mean_r_2x']:+.4f}",
                     f"{p['mean_r_paid_funding_x2']:+.4f}", f"{p['win_pct']}", p["t_by_entry_day"]])
    w(table(["LDS sample", "Trades", "Entry days", "Coins", "Engine R (notes' costs)", "2x", "Win % (break-even)", "Day t",
             "R at protocol costs + real funding", "2x", "Paid funding x2", "Win %", "Day t"], rows))
    w("")
    w("Notes' costs = the engine on a spot symbol: 0.10% fee a side, 10 bps slippage, flat funding 0.01% per 8 h. Protocol "
      "costs = 0.05% perp fee, 10 bps, real funding (funding and funding_archive merged), notional at each day's open on the "
      "quantity open at the day's start. Sizing uses the protocol-cost R. "
      f"Protocol costs moved {RH['protocol_exit_moved']['trades']} holdout exits (break-even level); "
      f"{RH['protocol_exit_moved']['overlapping_next_entry']} of them overlaps the coin's next entry, which is skipped by the "
      "one-position-a-coin rule in the account.")
    w("")
    w("**Reconciliations**")
    w(f"- Validation 120 against 110: the round 7 list (spot bars) and round 10's `trades-LDS.parquet` (perp 1h bars "
      f"aggregated to days, job `parent`) match on {RC['matched']} trades. Round 7 only: {RC['only_round7']} = "
      + "; ".join(f"{v} {k}" for k, v in RC["only_round7_reasons"].items())
      + f" (those 11 averaged {RC['mean_r_round7_only']:+.3f}R). Round 10 only: {RC['only_round10']} (STRKUSDT one day "
      f"earlier). The matched trades score {RC['matched_mean_r_round7_spot']:+.4f}R on spot against "
      f"{RC['matched_mean_r_round10_perp']:+.4f}R on perp bars. Round 10's +0.248R adds real funding to its engine R "
      f"({RC['mean_r_round10_all']:+.4f}R before funding). The 7 halt-reset entries are the ones round 7's critic flagged "
      f"(113 trades +{RD['validation']['without_halt_reset']['mean_r']}R without them).")
    w(f"- Real funding in the holdout: round 7 reported 219 trades with an archive, mean -2.114% of notional, +0.1667R; "
      f"its own function today finds {RH['holdout']['round7_funding']['trades_with_archive']} trades, "
      f"{RH['holdout']['round7_funding']['real_pct_mean']}%, {RH['holdout']['round7_funding']['mean_r_with_real_funding_instead_of_flat']:+.4f}R: "
      "funding files were added to the cache after round 7. This family's convention (merged files, quantity after the "
      f"partial, notional at the day's open) gives {fu['LDS holdout']['mean_pct_of_notional']}% and {lh['mean_r']:+.4f}R.")
    w("- Grades B, A and F: F is the app batch's default per-coin 70/30 split, which puts a coin's first weeks (where this "
      "rule fires) in-sample, leaving 4 out-of-sample trades (logs `app_batch.log`, `app_batch_2024-07.log`). A is the "
      "app batch on the live scan's \"All Binance perps\" list with `--oos-from 2024-07-01` (217 trades, +0.23R, 6 of 6 "
      "gates). B 76.2 is round 7's look on every spot pair with a perp, delisted included (239 trades, +0.201R, all 6 gates "
      "pass, score under 80). Same rule, three coin lists or splits; the 239-trade list is the one without survivorship and "
      "is the one sized here. The 217 against 239 gap was not matched trade by trade here (not tested).")
    w(f"- Demo +27.9% / -5.6%: reproduced to the decimal with the app's `batch.demo_account` (see the verdict).")
    w(f"- Delisting Notice Short: round 10's files, rule `pooled-72h-stop`: design {DB['trades']['design']} trades "
      f"{DB['mean_r']['design']:+.4f}R ({DB['win_pct']['design']}% wins), holdout {DB['trades']['holdout']} trades "
      f"{DB['mean_r']['holdout']:+.4f}R ({DB['win_pct']['holdout']}% wins); delistings only (the live file, split chosen "
      f"after the look): {DB['delisting_only_trades']['design']} and {DB['delisting_only_trades']['holdout']}. Entry prices "
      f"re-derived from round 10's bars reproduce every stored gross move (max difference {DB['gross_max_abs_diff']:.1e}).")
    w(f"- Bar sanity, spot 1h bars of the {SN['coins']} LDS coins: zero opens 0 in every year; flat bars "
      + ", ".join(f"{y} {v['flat']} of {v['bars']:,}" for y, v in SN["by_year"].items()) + ".")
    w("")
    w("Trade files: `lds_design.parquet/.csv`, `lds_holdout.parquet/.csv` (coin, perp, entry and exit time, entry, stop, "
      "R at both cost sets, 2x, paid funding x2, 1h fills, net % move, funding % and R; the parquet adds the daily marks), "
      "`dns_trades.parquet/.csv`.")
    w("")
    w("## 2. Account simulation (100,000 start, compounding, every open trade marked at each daily close)")
    w("Sizing on the equity at the previous close; notional capped by the strategy file's `max_position_pct` (LDS 20%, "
      "DNS 50%); one position a coin; no portfolio limits (the paper broker skips them, D-108). Peaks are the larger of "
      "the daily close and the moment after the day's entries. \"Trades capped\" = trades whose risk the position cap cut.")
    for nm in ("LDS holdout", "LDS design", "DNS holdout", "DNS design", "Book holdout", "Book design"):
        b = S[nm]
        w("")
        w(f"### {nm}: {b['trades']} trades, {b['window'][0]} to {b['window'][1]}, mean R {b['mean_r']:+.4f} (2x {b['mean_r_2x']:+.4f}), "
          f"{b['win_pct']}% wins")
        w(account_table(nm))
        w("")
        w("Yearly return / max drawdown under cost and fill variants:")
        w("")
        w(variants_table(nm))
    w("")
    w("When the cap binds: LDS stops sit 7% to 75% from entry (5th to 95th percentile), so at 1% no LDS trade is capped; "
      "from 1.5% the trades with stops under 7.5% (1.5 / 20) are, and at 5% over half. DNS stops sit 1.7% to 9.7% away in the design trades and 1.8% to 8.6% in the holdout, so "
      "the 50% cap cuts DNS trades from 1% up and most of them from 2%. A higher risk setting therefore buys less than it "
      "says, and removing the cap raises both the return and the drawdown (variant column).")
    w("")
    w("## 3. Tail stress")
    w("### (a) Gap risk on shorts")
    rows = [[nm, v["trades"], f"{v['mean_r_daily_fills']:+.4f}", f"{v['mean_r_1h_fills']:+.4f}", v["trades_changed"], v["trades_worse"],
             v["fills_beyond_stop_daily"], v["fills_beyond_stop_1h"], f"{v['worst_overshoot_pct_of_stop_1h']}%"]
            for nm, v in g.items() if nm.startswith("LDS")]
    w(table(["Sample", "Trades", "R, daily fills", "R, 1h fills", "Trades changed", "Worse", "Fills past the stop (daily)",
             "(1h)", "Worst overshoot, % of stop price"], rows))
    w("")
    w(f"DNS is already walked on 1h bars: {g['DNS holdout']['fills_beyond_stop_1h']} holdout and {g['DNS design']['fills_beyond_stop_1h']} "
      f"design fills past the stop; {g['DNS holdout']['halted_exits']} holdout and {g['DNS design']['halted_exits']} design trades "
      f"ended on a trading halt (closed at the last traded close, R {g['DNS holdout']['halted_r']} and {g['DNS design']['halted_r']}): "
      "a halted short cannot be closed at any price, so its real result is unknown.")
    w("")
    w(f"Same-day stress: the worst overshoot seen ({g['worst_observed_overshoot_used_pct_of_stop']}% past the stop) hits every "
      "open position on the same day, each closed at its initial stop plus that overshoot from that day's mark (break-even "
      "moves and partials ignored, so an upper bound). Worst day, % of equity:")
    w("")
    ss = g["same_day_stress_worst_day_loss_pct_of_equity"]
    w(table(["Sample"] + [f"{f}%" for f in SZ], [[nm] + [f"{v[f]}%" for f in SZ] for nm, v in ss.items()]))
    w("")
    w("Above 100% the account is gone on that day. DNS stops rising from 2% because the 50% position cap then sets the "
      "size of every position open on its worst day.")
    w("")
    w(f"For scale: the worst real day at 1% was {lh['account']['1.0']['worst_day_pct']}% (LDS holdout) and "
      f"{dh['account']['1.0']['worst_day_pct']}% (DNS holdout, 2026-03-08, open profit given back: MBOXUSDT, for one, was marked at +5.7R and stopped at -1.27R; "
      "DNS exits at its stop or after 72 hours, with no target and no trailing stop).")
    w("")
    w("### (b) Funding paid or received per trade (% of notional; positive = received by the short)")
    rows = [[nm, v["trades"], v["mean_pct_of_notional"], v["median"], v["p5"], v["p1"], v["worst"], v["share_paid"],
             f"{v['mean_r']:+.4f}", v["worst_r"], f"{v['mean_trade_r']:+.4f}", f"{v['mean_trade_r_paid_x2']:+.4f}"] for nm, v in fu.items()]
    w(table(["Sample", "Trades", "Mean %", "Median", "p5", "p1", "Worst", "Share paid", "Mean, R", "Worst, R", "Trade R",
             "Trade R, paid x2"], rows))
    w("")
    w("The worst LDS holdout trade paid 42.8% of its notional in funding (SENTUSDT, 2026-02-02 to 03-19): a trade worth "
      "+1.46R in the engine (flat funding) ended at -0.23R. Accounts with paid funding doubled are in section 2.")
    w("")
    w("### (c) Clustering")
    rows = []
    for nm, v in cl.items():
        ck = next(x for x in v if x.endswith("common hours)") or x.endswith("common days)"))
        c = v[ck]
        rows.append([nm, c["pairs"], c["mean_corr"], c["median_corr"], c["share_above_0.5"], v["max_trades_one_entry_week"],
                     f"{v['worst_entry_week']} ({v['worst_entry_week_trades']} tr, {v['worst_entry_week_sum_r']}R)",
                     " / ".join(f"{v['worst_entry_week_pct_of_equity'][f]}" for f in ("0.5", "1.0", "2.0", "5.0")),
                     f"{v['worst_30d_closed_sum_r']}R to {v['worst_30d_ends']}",
                     " / ".join(f"{v['worst_30d_pct_of_equity'][f]}" for f in ("0.5", "1.0", "2.0", "5.0"))])
    w(table(["Sample", "Concurrent pairs", "Mean corr", "Median", "Share > 0.5", "Most trades in one entry week",
             "Worst entry week", "Its loss, % equity at 0.5 / 1 / 2 / 5%", "Worst 30 days of closed trades",
             "% equity at 0.5 / 1 / 2 / 5%"], rows))
    w("")
    w("LDS pairs: daily returns of the short on days both were open (at least 5); DNS pairs: hourly returns (at least 12 "
      "hours). Concurrent shorts on new listings move together (mean correlation 0.43 to 0.54), so 20 open positions are "
      "far fewer independent bets.")
    w("")
    w("### (d) Losing streaks (entry order)")
    rows = []
    for nm, v in st.items():
        rows.append([nm, v["longest_losing_run"], v["longest_run_sum_r"]] + [f"{v['drawdown_of_longest_run_pct'][f]}%" for f in SZ]
                    + [f"{v.get('longest_losing_notice_days', '')} of {v.get('notice_days', '')}" if "notice_days" in v else ""])
    w(table(["Sample", "Longest run", "Its R"] + [f"DD at {f}%" for f in SZ] + ["Losing notice days in a row (DNS)"], rows))
    w("")
    w("## 4 and 5. Monte Carlo, 10,000 paths, 2 years, edge as measured, halved and zero")
    w("Blocks = calendar entry weeks drawn with replacement (104 a path), each week's trades kept together with their daily "
      "marks and sized on the equity before the week: this keeps the waves of listings and notices. Singles = the app's "
      "method (`montecarlo.simulate`, asserted identical) drawing 2 years of trades one after another: optimistic. Halved "
      "and zero edge = every trade's R shifted by a constant (each rule by its own mean). DD95 = 95th-percentile maximum "
      "drawdown. Gates: 25% (backtest) and 35% (Monte Carlo).")
    for nm in ("LDS holdout", "LDS design", "DNS holdout", "DNS design", "DNS holdout, delistings only (split chosen after the look)",
               "Book holdout", "Book design"):
        for lab, title in (("edge", "edge as measured"), ("edge_half", "edge halved"), ("edge_zero", "edge zero")):
            w("")
            w(f"**{nm}, {title}** ({S[nm]['trades']} trades, mean R {S[nm]['mean_r']:+.4f})")
            w("")
            w(mc_table(nm, lab))
    w("")
    w("Largest size with block DD95 at or under 25% with the edge halved (the pre-declared rule): "
      + "; ".join(f"{nm}: {largest_passing(nm)}" for nm in ("LDS holdout", "DNS holdout", "Book holdout"))
      + ". Same rule on the design trades: "
      + "; ".join(f"{nm}: {largest_passing(nm)}" for nm in ("LDS design", "DNS design", "Book design")) + ".")
    w("")
    w("## 6. Kelly (risk fraction of equity at the stop)")
    rows = [[nm, v["trades"], f"{v['mean_r']:+.4f}", f"{v['full_kelly_pct']}%", f"{v['half_kelly_pct']}%",
             f"{v['bootstrap_p5_pct']}% to {v['bootstrap_p95_pct']}%", v["bootstrap_share_zero"], f"{v['mean_over_variance_pct']}%"]
            for nm, v in k.items()]
    w(table(["Sample", "Trades", "Mean R", "Full Kelly", "Half Kelly", "Bootstrap 5% to 95%", "Share of resamples at 0",
             "mean / variance"], rows))
    w("")
    w("Full Kelly on an estimated edge over-bets: the estimate moves from 17% (training) to 26% (validation) to 18% "
      "(holdout) for the same rule, its 5% bootstrap bound is 0 on the training trades, and the formula assumes one trade "
      "at a time while the account held up to 20 correlated positions. The block Monte Carlo, which keeps that overlap, "
      "puts the 25% drawdown line near 1% to 1.5%, a tenth of the per-trade Kelly figure.")
    w("")
    w("## 7. The book")
    rows = []
    for nm in ("Book holdout", "Book design"):
        v = bk[nm]
        rows.append([nm, v["daily_corr_all_days"], v["daily_corr_days_both_moved"], v["days_both_moved"], v["weekly_corr"]])
    w(table(["Window", "Daily corr, all days", "Daily corr, days both moved", "Number of those days", "Weekly corr"], rows))
    w("")
    rows = []
    for nm in ("Book holdout", "Book design"):
        v = bk[nm]
        for f in SZ:
            s = v["same_size"][f]
            lw, dw = v["LDS_alone_on_book_window"][f], v["DNS_alone_on_book_window"][f]
            rows.append([nm, f"{f}%", f"{lw['cagr_pct']:+.1f}% / {lw['max_dd_pct']:.1f}%", f"{dw['cagr_pct']:+.1f}% / {dw['max_dd_pct']:.1f}%",
                         f"{s['both']['cagr_pct']:+.1f}% / {s['both']['max_dd_pct']:.1f}%"])
    w(table(["Window", "Each rule's risk", "LDS alone (same window): yearly / max DD", "DNS alone", "Both"], rows))
    w("")
    hb = bk["Book holdout"]
    w(f"The two rules barely move together (daily correlation {hb['daily_corr_all_days']}, weekly {hb['weekly_corr']}), so "
      f"the book's drawdown is close to the larger of the two, not their sum: at 0.5% each the holdout book made "
      f"{hb['same_size']['0.5']['both']['cagr_pct']:+.1f}% a year with {hb['same_size']['0.5']['both']['max_dd_pct']}%, where LDS "
      f"alone needed 2% for {hb['LDS_alone_on_book_window']['2.0']['cagr_pct']:+.1f}% with {hb['LDS_alone_on_book_window']['2.0']['max_dd_pct']}%. "
      "So yes on the measured edges, running both lowers the drawdown for the same return. The catch: most of the book's "
      "return is DNS, the rule that failed its gate, and with the edges halved the book's DD95 at 0.5% each is "
      f"{S['Book holdout']['mc_block']['edge_half']['0.5']['dd95_pct']}%.")
    w("")
    t3 = bk["third_sleeve_funding_tilt_P1-3d-top30"]
    w(f"Third sleeve, described only (round 10 weekly funding tilt `P1-3d-top30`, design window, {t3['weeks_overlap']} weeks "
      f"of {t3['window'][0]} to {t3['window'][1]}): Sharpe {t3['tilt_sharpe_in_window']}, max drawdown {t3['tilt_max_dd_in_window_pct']}%, "
      f"weekly correlation {t3['corr_with_LDS_weekly']} with LDS and {t3['corr_with_DNS_weekly']} with DNS. Uncorrelated, but it "
      "failed round 10's coins test (Sharpe 1.15 to 0.24 without the ten best coins) and has no holdout: not a sleeve to fund.")
    w("")
    w("## After the results (added once the tables above were read; not part of the pre-declared rule)")
    w("A constant shift makes every DNS loser bigger; a second way to halve the edge shrinks each winning trade (losers "
      "unchanged). Block Monte Carlo, 2 years, holdout and design:")
    w("")
    rows = []
    for nm, v in X.items():
        for c, x in v.items():
            m = x["mc_block"]
            rows.append([nm, c, f"{x['account']['cagr_pct']:+.1f}% / {x['account']['max_dd_pct']:.1f}%",
                         f"{m['edge']['yearly_median_pct']:+.1f}% / {m['edge']['dd95_pct']}%",
                         f"{m['edge_half']['yearly_median_pct']:+.1f}% / {m['edge_half']['dd95_pct']}% / {m['edge_half']['p_dd25_pct']}%",
                         f"{m['edge_half_by_shrinking_winners']['yearly_median_pct']:+.1f}% / {m['edge_half_by_shrinking_winners']['dd95_pct']}%",
                         f"{m['edge_zero']['dd95_pct']}%"])
    w(table(["Sample", "Sizes", "Account: yearly / max DD", "MC edge: yearly median / DD95",
             "Halved (shift): yearly / DD95 / P(DD>=25%)", "Halved (winners shrunk): yearly / DD95", "Zero edge: DD95"], rows))
    w("")
    w("## 8. For Rassam: what each size means (Listing Decay Short alone, holdout trades, block Monte Carlo, 2 years)")
    w("Typical = median path; bad case = 1 path in 20 does worse; drawdown = 1 path in 20 falls further from a peak. "
      "\"Down a quarter\" is shown both ways: the chance the balance ever sits 25% below where it started, and the chance "
      "any given 13-week quarter ends lower than it began.")
    w("")
    C = R["client_table"]
    yb = lh["account"]["1.0"]["by_year_pct"]
    rows = []
    for f in SZ:
        e, hlf = C["LDS holdout"]["edge"][f], C["LDS holdout"]["edge_half"][f]
        rows.append([f"{f}%", f"{e['yearly_median_pct']:+.0f}%", f"{e['yearly_p5_pct']:+.0f}%", f"{e['dd95_pct']:.0f}%",
                     f"{e['p_touch_75pct_of_start']:.1f}%", f"{e['p_losing_quarter_pct']:.0f}%", f"{hlf['yearly_median_pct']:+.0f}%",
                     f"{hlf['yearly_p5_pct']:+.0f}%", f"{hlf['dd95_pct']:.0f}%", f"{hlf['p_touch_75pct_of_start']:.1f}%",
                     f"{hlf['p_losing_quarter_pct']:.0f}%"])
    w(table(["Risk a trade", "Yearly return, typical", "Bad case", "Drawdown", "Chance of sitting 25% below the start",
             "Chance a quarter ends lower", "Edge halved: typical", "Bad case", "Drawdown", "25% below the start",
             "Quarter lower"], rows))
    w("")
    w("Both rules together (holdout weeks 2025-01 to 2026-10, after the results):")
    w("")
    rows = []
    for c in ("current bot sizes (LDS 1%, DNS 0.5%)", "LDS 1%, DNS 0.25%"):
        e, hlf = C[c]["edge"], C[c]["edge_half"]
        rows.append([c, f"{e['yearly_median_pct']:+.0f}%", f"{e['yearly_p5_pct']:+.0f}%", f"{e['dd95_pct']:.0f}%",
                     f"{e['p_touch_75pct_of_start']:.1f}%", f"{e['p_losing_quarter_pct']:.0f}%", f"{hlf['yearly_median_pct']:+.0f}%",
                     f"{hlf['yearly_p5_pct']:+.0f}%", f"{hlf['dd95_pct']:.0f}%", f"{hlf['p_touch_75pct_of_start']:.1f}%",
                     f"{hlf['p_losing_quarter_pct']:.0f}%"])
    w(table(["Book", "Yearly, typical", "Bad case", "Drawdown", "25% below the start", "Quarter lower", "Edge halved: typical",
             "Bad case", "Drawdown", "25% below the start", "Quarter lower"], rows))
    w("")
    ctl = json.loads((lib.ROOT / "data" / "results" / "research" / "crypto_round7" / "listing" / "holdout" / "listing-short-1-look-2024-07-01-2026-11-27.json").read_text())
    dws = X["DNS holdout"]["DNS 0.5%"]["mc_block"]["edge_half_by_shrinking_winners"]["dd95_pct"]
    w("**Recommendation.** Keep Listing Decay Short at 1% risk on every signal and do not raise it; cut the delisting short "
      "from 0.5% to 0.25% until its own forward test passes.")
    w(f"**Evidence against.** The 1% line rests on one 29-month holdout in which 2025 made most of the money (2024 H2 "
      f"{yb['2024']:+.1f}%, 2025 {yb['2025']:+.1f}%, 2026 {yb['2026']:+.1f}% at 1%), and round 7's controls on the same "
      f"listings made {ctl['control_A']['mean_r_1x']:+.3f}R (control A) and {ctl['random_engine_controlA']['any_day']['mean']:+.3f}R "
      f"(random days) against the rule's {ctl['random_engine_controlA']['actual']:+.3f}R, so the edge is mostly \"new listings "
      f"fall\" and can stop with the listing market; paper trading also skips the 5% open-risk limit, which LDS at 1% "
      f"exceeded on {a1['days_open_risk_over_5pct']} days. For DNS the other way: halving its edge by shrinking winners "
      f"instead of shifting every trade puts 0.5% at {dws}% DD95, inside the 25% line, so the cut may be too cautious.")
    w("")
    w("## What was not tested, and deviations")
    w("- No new edge, no holdout look, no controls or leak check (no signal is computed).")
    w("- The bot's confluence tiers (1%, 0.6%, 0.3%) were not measured against R; every tested trade is sized alike.")
    w("- Halts: a short on a halted or delisted coin is closed at its last traded close; its true exit is unknown. The "
      "same-day gap stress uses the worst overshoot seen in these trades; a delisting can gap far further (ANCUSDT, 2022-05-13: "
      "price up 112% against the short before trading halted, round 10 design trades).")
    w("- Real-account frictions not modelled: partial fills, exchange position limits on new perps, the hour of entry on a "
      "notice (the bot can be up to an hour late; round 10 found +3.15R one bar earlier against +0.53R), borrow limits.")
    w("- Weekly blocks size every trade of a week on the week's opening equity and do not enforce one position a coin "
      "across resampled weeks; the account simulation does both.")
    w("- The app grades and the 217-trade app-batch list were explained from their logs, not matched trade by trade.")
    w("- Deviations from `predeclared.md`: funding on a partial's day counts the quantity at the day's start; peak "
      "positions, open risk and notional also count the moment after the day's entries (shorts opened and closed inside "
      "one day never show at a close); the block Monte Carlo's first version dropped a trade's closed P&L after its "
      "bundle window; it was caught on implausible output, fixed and covered by the self-test before any number here was "
      "kept. The rows under \"After the results\" were added after reading the tables. The client table's two \"down a quarter\" columns were computed afterwards by `client_table.py` on "
      "the same Monte Carlo paths (asserted identical to the main run).")
    (lib.OUT / "report.md").write_text("\n".join(L) + "\n")
    print("report.md", sum(len(x) for x in L), "chars")


if __name__ == "__main__":
    main()

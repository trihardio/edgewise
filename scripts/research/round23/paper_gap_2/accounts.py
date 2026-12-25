"""The reviewed daily return file of every paper account: rule -> (ledger, file under scripts/research or R:column of the round 22 portfolio table, column of the plan in books.csv).
Files are in the account's own currency. `load()` gives one frame of daily returns; `python accounts.py` checks each file against the account's own TESTED figures."""
import env, re, sys
import numpy as np, pandas as pd
RS = env.HERE.parents[1]
A = {
 "crypto-flow-book-v2": ("flow_v2", "R:flow2", "flow2"),
 "crypto-flow-machine": ("flow_machine", "round20/check_flow_machine/data/returns_reviewer_base.csv", "flow1"),
 "crypto-listing-short-2": ("listing_short", "round19/review_shorts/returns_listing_short_review.csv", "listing2"),
 "crypto-winner-picker": ("ml_picker", "R:picker", "picker"),
 "crypto-ml-book": ("ml_book", "R:mlbook", "mlbook"),
 "crypto-hlp-vault": ("hlp_vault", "round19/frontier/returns_hlp_vault.csv", None),
 "crypto-vol-regime-options": ("vol_regime", "round19/review_options/returns_vol_regime_corrected.csv", "volopt"),
 "crypto-coin-rotation": ("coin_rotation", "round19/review_trend/returns_rotation_rebuilt.csv", "rotcore"),
 "crypto-coin-rotation-trend": ("coin_rotation_trend", "round19/review_trend/returns_rotation_plus_core_rebuilt.csv", "rotcore"),
 "crypto-failed-bounce-short": ("bounce_short", "round19/review_rescue_crypto/returns_failed_bounce_corrected.csv", "bounce"),
 "crypto-unlock-jump-short": ("unlock_short", "round19/review_shorts/returns_unlock_short_review.csv", "unlock"),
 "crypto-venue-fade": ("venue_fade", "round19/review_events/returns_venue_fade_corrected.csv", "venue_old"),
 "crypto-cascade-rebound": ("cascade_rebound", "round19/review_events/returns_cascade_rebuilt.csv", "cascade"),
 "us-leveraged-engine-a": ("us_engine_a", "R:engineA", "engineA"),
 "us-leveraged-engine-b": ("us_engine_b", "round19/us_leverage/returns_leveraged_engine_B.csv", "engineA"),
 "us-discount-snapback": ("us_discount", "round19/review_wildcard/returns_discount_snapback_corrected.csv", "cef"),
 "us-lockup-fade": ("lockup_fade", "R:lockup", "lockup"),
 "us-insider-scorecard": ("insider_score", "round22/review_us_dead/returns_insider_paper_dead_in.csv", "insider"),
 "idx-52w-leaders": ("idx_leaders", "round19/review_idx52w/returns_rebuilt_single_rule.csv", "leaders_r"),
 "idx-leaders-five": ("idx_leaders_five", "round19/review_idx52w/returns_rebuilt_five_pyramid.csv", "pyramid_r"),
 "idx-neural-rank": ("idx_neural_rank", "round19/review_ml_idx/returns_rebuilt_neural_rank_book.csv", "nrank_r"),
 "idx-neural-three": ("idx_neural_three", "round19/review_ml_idx/returns_rebuilt_neural_three.csv", "three_new"),
 "idx-trend-state": ("idx_trend_state", "round19/review_rescue_stocks/returns_trend_splice.csv", "state_r"),
 "idx-rescue-pool": ("idx_rescue", "round19/review_rescue_stocks/returns_rescue_splice.csv", "rescue_r"),
 "idx-event-book": ("idx_events", "round19/review_events/returns_idx_event_book_rebuilt.csv", "idxevent"),
 "crypto-crash-net": ("crash_net", "round20/review_statarb/returns_crash_net_rebuilt.csv", "crash_old"),
 "crypto-weekend-snapback": ("weekend_snapback", "round20/review_statarb/returns_weekend_snapback_corrected.csv", None),
 "crypto-small-coin-carry": ("small_coin_carry", "round20/review_carry/returns_small_coin_carry_corrected.csv", "carry"),
 "crypto-as-one-seller": ("as_one_seller", "round20/review_crypto_regime/returns_as_one_seller_corrected.csv", "asone"),
 "crypto-miner-all": ("miner_all", "round20/review_alpha_miner/returns_miner_all_corrected.csv", "miner"),
 "idx-vote-book": ("idx_vote", "round20/review_idx_improve/returns_rebuilt_idx_vote_book.csv", "vote_new"),
 "idx-quarter-opener": ("idx_quarter_opener", "round20/review_idx_ownership/returns_quarter_opener_rebuilt.csv", "qopen"),
 "us-winter-shield": ("us_winter_shield", "R:wshield", "wshield"),
 "us-snapback-shield": ("us_snapback_shield", "R:sshield", "sshield"),
 "crypto-team-fund-exit": ("team_fund_exit", "round20/review_insider_crypto/returns_team_fund_exit_simple_corrected.csv", "teamexit"),
 "crypto-kickoff-short": ("kickoff_short", "round20/review_wildcard/returns_kickoff_short_corrected.csv", "kick"),
 "tw-sales-main": ("tw_sales_main", "round20/review_asia_stocks/returns_tw_sales_main_corrected.csv", "twmain"),
 "tw-sales-tpex": ("tw_sales_tpex", "round20/review_asia_stocks/returns_tw_sales_tpex_corrected.csv", "twtpex"),
 "crypto-big-money-lean": ("big_money_lean", "round20/review_insider_crypto/returns_big_money_lean_rebuilt.csv", "lean_hist"),
 "crypto-upgrade-fade": ("upgrade_fade", "round20/review_wildcard/returns_upgrade_fade_corrected.csv", "upgrade"),
 "crypto-prize-fade": ("prize_fade", "round20/review_wildcard/returns_prize_fade_corrected.csv", "prize"),
 "us-filing-drift": ("us_filing_drift", "R:filing", "filing"),
 "watched-winners": ("watched_winners", "round20/review_attention/returns_watched_winners_rebuilt.csv", "wus"),
 "us-auction-clock": ("auction_clock", "R:auction", "auction"),
 "crowd-clock": ("crowd_clock", "R:crowd", "crowd"),
 "crypto-shared-coin-account": ("shared_coins", "round21/review_one_account/returns_shared_coin_account_corrected.csv", "shared"),
 "crypto-big-money-lean-ban": ("big_money_lean_ban", "round22/review_refill/returns_big_money_lean_with_list_one_account.csv", "leanc"),
 "crypto-flow-book-v2-ban": ("flow_v2_ban", "R:flowc", "flowc"),
 "crypto-winner-picker-ban": ("ml_picker_ban", "round21/vetoes/returns_winner_picker_with_do_not_hold_list.csv", "pickerv"),
 "us-pump-echo": ("pump_echo", "round21/wildcard/returns_pump_echo.csv", None),
 "crypto-lean-okx": ("lean_okx", "round21/review_more_venues/returns_lean_okx_listed_rebuilt.csv", "leanokx2"),
 "crypto-calm-bulls": ("calm_bulls", "round21/review_calm_coins/returns_calm_in_bulls_corrected.csv", "calmbull"),
 "us-filing-drift-fast": ("us_filing_drift_fast", "R:fast", "fast_x"),
 "us-filing-drift-fast-hedged": ("us_filing_drift_fast_hedged", "R:fasth", "fast_d"),
 "crypto-reopen-fade": ("reopen_fade", "R:reopen", "reopen"),
 "idx-nine-do-not-hold": ("idx_ban", "round21/vetoes/returns_idx_nine_books_with_do_not_hold_list.csv", "ninelist_r"),
 "idx-nine-books": ("idx_nine", "R:nine_r", "nine_r"),
 "tw-sales-publication": ("tw_publication", "round21/review_monthly_sales/returns_tw_sales_publication_corrected.csv", "twpub"),
 "crypto-weekend-snapback-exits": ("weekend_snapback_exits", "round22/review_wildcard/returns_weekend_snapback_new_exits_rebuilt.csv", "wsnap_new"),
 "crypto-weekend-snapback-late": ("weekend_snapback_late", "round22/review_wildcard/returns_weekend_snapback_2_rebuilt.csv", "wsnap2"),
 "us-nasdaq-day-book": ("nq_day_book", "R:nqday", "nqday"),
 "crypto-coin-pick-book": ("coin_pick_book", "round22/picks_coins/returns_coin_pick_book.csv", "pickbook"),
 "crypto-venue-fade-all": ("venue_fade_all", "round22/review_paper_gap/returns_venue_fade_all128_own.csv", "venue_new"),
 "crypto-crash-net-all": ("crash_net_all", "round22/review_refill/returns_crash_net_twelve_as_live_one_account.csv", "crash_new"),
 "idx-vote-early": ("idx_vote_early", "round22/review_idx_books_2/returns_rebuilt_vote_book_sooner.csv", "vote_new1"),
 "crypto-lean-all-exchanges": ("lean_all", "round22/review_coin_books_2/returns_lean_all_exchanges_all_coins.csv", "lean_all"),
 "crypto-gate-crowd-book": ("gate_crowd", "round22/review_crypto_new/returns_gate_crowd_strict_rebuilt_lab_rounding.csv", "gate"),
 "us-filing-drift-fresh-hedged": ("us_filing_drift_fresh_hedged", "R:fresh_d", "fresh_d"),
}
def load() -> dict[str, pd.Series]:
    R, out = pd.read_parquet(RS / "round22/portfolio/data/R.parquet"), {}
    for k, (_, f, _) in A.items():
        if f.startswith("R:"): r = R[f[2:]].dropna()
        else:
            d = pd.read_csv(RS / f); r = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True).dt.tz_localize(None).dt.normalize()).dropna()
            r = r.groupby(level=0).apply(lambda x: (1 + x).prod() - 1)
        out[k] = r[r.ne(0).cummax()].astype(float)      # from its first day with a position
    return out
def stats(r):
    e, y = (1 + r).cumprod(), max((r.index[-1] - r.index[0]).days / 365.25, .1)
    return 100 * (e.iloc[-1] ** (1 / y) - 1), r.mean() / r.std() * np.sqrt(len(r) / y), 100 * (1 - e / e.cummax()).max(), len(r) / y
if __name__ == "__main__":
    import json
    T = {t["rule"]: t for t in json.load(open(env.HERE / "data" / "tested.json"))}; assert set(T) == set(A)
    for k, r in load().items():
        s = stats(r); t = T[k]; led = env.ledger(A[k][0], k.startswith("idx"))
        flag = "" if abs(s[0] - t["year"]) < 4 and abs(s[1] - t["sharpe"]) < .25 else " <--"
        print(k[:26], f"{t['year']}/{t['sharpe']:.2f}/{t['dd']} file {s[0]:.1f}/{s[1]:.2f}/{s[2]:.1f} {r.index[0]:%y-%m}..{r.index[-1]:%y-%m-%d} {s[3]:.0f}d{flag}")

"""pass_drop.csv: the raw lines of pass_drop.py put in words, with the dates and the chance that a kept account is real."""
import env, json
import numpy as np, pandas as pd
import accounts as ac
D = env.HERE / "data"; t = pd.read_csv(D / "pass_drop_raw.csv")
NOTE = {"idx-quarter-opener": "Trades once a quarter: 30 December 2026 is its first decision; count quarters, not days", "tw-sales-main": "First decision 11 January 2027", "tw-sales-tpex": "First decision 11 January 2027", "tw-sales-publication": "First decision 11 January 2027; runs on Rassam's Mac only",
        "crypto-venue-fade": "Replaced by the average of 128: end it now, it can prove nothing the other does not", "crypto-crash-net": "Replaced by the average of 12: same", "us-pump-echo": "Tested on 176 days only: also needs 30 closed trades", "crypto-hlp-vault": "Compare with Treasury bills; planned 5% a year",
        "crypto-crash-net-all": "Waits for crashes: also needs one real crash day (net filled in 5+ coins) before any real money", "crypto-cascade-rebound": "Also needs 5 trades", "crypto-weekend-snapback": "0.7 years of history: also needs 26 weekends", "crypto-weekend-snapback-exits": "0.7 years of history: also needs 26 weekends", "crypto-weekend-snapback-late": "0.7 years of history: also needs 26 weekends",
        "us-lockup-fade": "Also needs 12 closed trades", "crypto-prize-fade": "Also needs 12 closed trades", "crypto-upgrade-fade": "Also needs 12 closed trades", "crypto-reopen-fade": "Also needs 12 closed trades", "crypto-kickoff-short": "Also needs 12 closed trades", "crypto-vol-regime-options": "Also needs 12 closed trades",
        "idx-neural-rank": "Models refit 31 March 2027: judge from 1 April on the new models too", "idx-neural-three": "Models refit 31 March 2027: judge from 1 April on the new models too", "crypto-big-money-lean": "Picks again 1 January and 1 July 2027", "crypto-lean-okx": "Venues picked again 1 July 2027", "crypto-lean-all-exchanges": "Band picked again 1 July 2027"}
import groups_of
T = {r["rule"]: r for r in json.load(open(D / "tested.json"))}; S = pd.read_csv(env.HERE / "stops.csv", index_col=0); L = ("31mar27", "30jun27", "31dec27"); rows = []
for r in t.itertuples():
    m = f" minus {r.beta:.2f} x {r.market}" + (" and bills on the rest" if T[r.account]["venue"] == "us" else "") if isinstance(r.market, str) and r.market and r.beta else (" minus bills" if T[r.account]["venue"] == "us" else "")
    e, k = [getattr(r, f"ends_{x}") for x in L], [getattr(r, f"keeps_{x}") for x in L]
    rows.append(dict(account=r.account, ledger=r.ledger, tier=r.tier, measure="account result" + m, planned_return_pct_a_year=round(r.planned_a_year, 1), tested_return_pct_a_year=round(r.tested_a_year, 1), swings_pct_a_year=round(r.swings_a_year, 1),
        ends_at_once_fall_pct=S.stop[r.account], that_fall_ends_a_sound_book_pct=S.planned_hit_pct[r.account],
        ends_31mar27=round(e[0], 1), ends_30jun27=round(e[1], 1), ends_31dec27=round(e[2], 1), keeps_31mar27=round(k[0], 1), keeps_30jun27=round(k[1], 1), keeps_31dec27=round(k[2], 1), date_of_check="2027-03-31, 2027-06-30, last 2027-12-31",
        no_edge_passes_pct=round(r.no_edge_keeps, 1), no_edge_ended_pct=round(r.no_edge_ends, 1), planned_passes_pct=round(r.planned_keeps, 1), planned_wrongly_ended_pct=round(r.planned_ends, 1), kept_and_real_pct=round(100 * r.planned_keeps / (r.planned_keeps + r.no_edge_keeps), 0),
        years_alone_to_know=round(min(r.years_to_know, 999), 1), judged_with=groups_of.of(r.account), note=NOTE.get(r.account, "")))
o = pd.DataFrame(rows); assert len(o) == 68 and o.account.is_unique; assert (o.ends_31dec27 <= o.keeps_31dec27 + .11).all() and (o.ends_31mar27 < o.keeps_31mar27).all()
o.to_csv(env.HERE / "pass_drop.csv", index=False)
print(len(o), "median years alone", o.years_alone_to_know.median(), "under 7 years:", (o.years_alone_to_know < 7).sum(), "over 40:", (o.years_alone_to_know > 40).sum())
print("mean pass by luck", o.no_edge_passes_pct.mean().round(1), "planned pass", o.planned_passes_pct.mean().round(1), "planned wrongly ended", o.planned_wrongly_ended_pct.mean().round(1))
print("fastest", o.nsmallest(12, "years_alone_to_know")[["account", "years_alone_to_know", "planned_passes_pct"]].to_csv(sep=" ", index=False)); print("slowest", " ".join(o[o.years_alone_to_know > 60].account))

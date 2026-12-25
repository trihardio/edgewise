"""7. The paper accounts as a menu: which are one bet, how many bets there are, which could go, which would be missed. Weekly returns in dollars, 2022 to 30 November 2026.
Rolling leave-one-out: each January a money split over the whole menu from earlier days only (equal risk over the clusters, inside a cluster by swings, books without a year of history or with a past loss get nothing); then the same without one cluster or one book."""
import re, sys, numpy as np, pandas as pd
from sim import *
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
RS = H.parents[1]; sys.path.insert(0, str(RS / "round22/portfolio"))
import mix22 as M
R = pd.read_parquet(DT / "R1.parquet")
COL = {"crypto-flow-book-v2": "flow2", "crypto-listing-short-2": "listing2", "crypto-winner-picker": "picker", "crypto-ml-book": "mlbook", "crypto-vol-regime-options": "volopt", "crypto-coin-rotation-trend": "rotcore", "crypto-failed-bounce-short": "bounce", "crypto-unlock-jump-short": "unlock", "crypto-venue-fade": "venue_old",
       "crypto-cascade-rebound": "cascade", "us-leveraged-engine-a": "engineA", "us-discount-snapback": "cef", "us-lockup-fade": "lockup", "us-insider-scorecard": "insider", "idx-52w-leaders": "leaders_r", "idx-leaders-five": "pyramid_r", "idx-neural-rank": "nrank_r", "idx-neural-three": "three_new", "idx-trend-state": "state_r", "idx-rescue-pool": "rescue_r",
       "idx-event-book": "idxevent", "crypto-crash-net": "crash_old", "crypto-small-coin-carry": "carry", "crypto-as-one-seller": "asone", "crypto-miner-all": "miner", "idx-vote-book": "vote_old", "idx-quarter-opener": "qopen", "us-winter-shield": "wshield", "us-snapback-shield": "sshield", "crypto-team-fund-exit": "teamexit", "crypto-kickoff-short": "kick",
       "tw-sales-main": "twmain", "tw-sales-tpex": "twtpex", "crypto-big-money-lean": "lean", "crypto-upgrade-fade": "upgrade", "crypto-prize-fade": "prize", "us-filing-drift": "filing", "us-auction-clock": "auction", "crowd-clock": "crowd", "crypto-shared-coin-account": "shared", "crypto-big-money-lean-ban": "leanc", "crypto-flow-book-v2-ban": "flowc", "crypto-winner-picker-ban": "pickerv",
       "crypto-lean-okx": "leanokx", "crypto-calm-bulls": "calmbull", "us-filing-drift-fast": "fast", "us-filing-drift-fast-hedged": "fast_d", "crypto-reopen-fade": "reopen", "idx-nine-do-not-hold": "ninelist_r", "idx-nine-books": "nine_r", "tw-sales-publication": "twpub", "crypto-weekend-snapback-exits": "wsnap_new", "us-nasdaq-day-book": "nqday", "crypto-coin-pick-book": "pickbook",
       "crypto-venue-fade-all": "venue_new", "crypto-crash-net-all": "crash_new", "idx-vote-early": "vote_new1", "crypto-lean-all-exchanges": "lean_all", "crypto-gate-crowd-book": "gate", "us-filing-drift-fresh-hedged": "fresh_d"}
CSV = {"crypto-flow-machine": "round19/review_flowbook/rebuilt_flow_machine.csv", "crypto-hlp-vault": "round19/frontier/returns_hlp_vault.csv", "crypto-coin-rotation": "round19/review_trend/returns_rotation_rebuilt.csv", "us-leveraged-engine-b": "round19/review_us_leverage/data/B_rolling.csv", "watched-winners": "round20/review_attention/returns_watched_winners_rebuilt.csv", "us-pump-echo": "round21/wildcard/returns_pump_echo_average.csv"}
CSV = {k: v for k, v in CSV.items() if (RS / v).exists()}
keys = re.findall(r"^([a-z][\w-]+):", (RS.parents[1] / "config/paper_books.yaml").read_text(encoding="utf-8"), re.M); X = pd.DataFrame({**{k: R[c] for k, c in COL.items() if c in R}, **{k: M.day(pd.read_csv(RS / v)) for k, v in CSV.items()}}); X = X[[k for k in keys if k in X]]
print(len(keys), "accounts,", X.shape[1], "with a daily series; without:", [k for k in keys if k not in X])
Y = X["2022":"2026-11-30"]; W5 = Y.resample("W").sum(min_count=4); C = W5.corr(min_periods=40); few = W5.notna().sum(); print("under 40 weeks since 2022:", few[few < 40].to_dict()); ks = [k for k in C if few[k] >= 40]; C = C.loc[ks, ks].fillna(0.)
ev = np.clip(np.linalg.eigvalsh(C), 0, None); print("bets in the menu (effective number of", len(ks), "):", round(ev.sum() ** 2 / (ev ** 2).sum(), 1)); Z = linkage(squareform(np.clip(1 - C.to_numpy(), 0, 2) * (1 - np.eye(len(ks))), checks=False), "average"); P = M.plan(R)
s6 = {"crypto-flow-book-v2-ban", "crypto-big-money-lean-ban", "idx-vote-early", "idx-neural-three", "us-leveraged-engine-a", "us-filing-drift-fresh-hedged"}
for cut in (.7, .5, .35): print("clusters with average weekly correlation over", cut, ":", len(set(fcluster(Z, 1 - cut, "distance"))))
cl = pd.Series(fcluster(Z, .5, "distance"), ks); plan = {k: P.plan.get(COL.get(k), np.nan) for k in ks}; H1 = {}
for c, g in cl.groupby(cl):
    g = list(g.index); H1[c] = g
    if len(g) > 1: print(" one bet:", "; ".join(f"{k}{'*' if k in s6 else ''} ({100 * plan[k]:.0f}%)" for k in sorted(g, key=lambda k: -np.nan_to_num(plan[k]))), "| lowest pair", round(C.loc[g, g].to_numpy()[np.triu_indices(len(g), 1)].min(), 2))
print(" alone:", "; ".join(g[0] + ("*" if g[0] in s6 else "") for g in H1.values() if len(g) == 1)); cl.to_csv(DT / "clusters.csv"); X.to_parquet(DT / "menu.parquet"); C.to_parquet(DT / "menu_corr.parquet")


def fund(out=(), only=None, years=range(2023, 2027)):
    """the whole menu as one account; money splits known on 1 January, evened out daily (no cost): used for differences only"""
    r = []
    for y in years:
        h = X.loc[:f"{y-1}-12-31", [k for k in ks if k not in out and (only is None or k in only)]]; h = h.loc[:, h.notna().sum() >= 364]; h = h.loc[:, h["2019":].mean() > 0]; v = h["2019":].std(); w = 1 / v
        if not len(w): r.append(pd.Series(0., X.loc[str(y)].index)); continue
        c = h.resample("W").sum(min_count=4).corr(min_periods=30).fillna(0).to_numpy(); d = squareform(np.clip(1 - c, 0, 2) * (1 - np.eye(len(c))), checks=False); g = pd.Series(fcluster(linkage(d, "average"), .5, "distance") if len(w) > 1 else [1], w.index); w = w * g.map(1 / g.value_counts() / g.groupby(g).count().map(lambda n: 1))
        w /= w.sum(); r.append((X.loc[str(y), w.index].fillna(0) * w).sum(axis=1))
    return pd.concat(r)[:"2026-11-30"]


if __name__ == "__main__":
    full = fund(); six = fund(only=s6); base = full.std(); t = []; print("whole menu, rolling:", M.summ(full), "swing", round(100 * base * 365 ** .5, 1)); print("the six only, rolling:", M.summ(six), "swing", round(100 * six.std() * 365 ** .5, 1)); eq = lambda a: a * base / a.std()
    for c, g in H1.items(): z = fund(out=g); d = eq(full) - eq(z); t.append((", ".join(g), 36500 * d.mean(), *M.boot(d), round(M.summ(z)["sr"], 2)))
    for k in ks:
        if len(H1[cl[k]]) > 1: z = fund(out=[k]); d = eq(full) - eq(z); t.append(("- only " + k, 36500 * d.mean(), *M.boot(d), round(M.summ(z)["sr"], 2)))
    t = pd.DataFrame(t, columns=["without", "missed", "lo", "hi", "sharpe_left"]).sort_values("missed"); t.to_csv(H / "missed.csv", index=False, float_format="%.2f"); pd.set_option("display.max_colwidth", 90); print(t.round(2).to_string(index=False))

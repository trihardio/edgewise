"""The fall rule's reading today for every paper account. Line = LINE yearly swings (planned) under the account's top, sums of daily returns. Two starts: 'chain' = tested days, then December on the live code; 'paper' = the paper account alone."""
from c import *; import json
LINE = 1.25; G2 = ME.parent / "paper_gap_2"; sys.path.insert(0, str(G2)); import accounts as ac
F = [ROOT / "data/portfolio/forward-bot", ROOT / "data/portfolio/forward-bot-idx"]; pdp = pd.read_csv(G2 / "pass_drop.csv").set_index("account"); dec = pd.read_csv(G2 / "december_daily.csv", index_col=0, parse_dates=True); TS = ac.load(); old = pd.read_csv(ME / "readings.csv").set_index("account"); rows = []
under = lambda x: float(max(0., x.cumsum().max()) - x.sum()) if len(x) else 0.
for a, v in pdp[pdp.index.isin(TS) & pdp.index.isin(old.index)].iterrows():          # new accounts of this round have no reviewed file yet
    r = TS[a].dropna(); src = "tested file"; last = r.index[-1]
    if v.ledger in dec: q = dec[v.ledger][:"2026-12-24"].dropna(); r = pd.concat([r[:"2026-11-30"], q]); src = "live code"; last = q.index[-1]
    f = next((q / f"{v.ledger}.json" for q in F if (q / f"{v.ledger}.json").exists()), None); p = json.load(open(f, encoding="utf-8")).get("days", []) if f else []; p = pd.Series([d["ret_pct"] / 100 for d in p], pd.DatetimeIndex([d["day"] for d in p]), dtype=float); r = pd.concat([r, p[p.index > last]]); r = r["2022":]
    s = v.swings_pct_a_year; cs = r.cumsum(); h = 100 * (np.maximum.accumulate(np.maximum(cs, 0)) - cs) / s; st, n, back = True, 0, None
    for d, x in h.items():
        if st and x > LINE: st, n = False, n + 1
        elif not st and x < LINE / 2: st = True
    rows.append([a, src, str(r.index[-1].date()), round(100 * r["2026-12"].sum(), 1), round(100 * under(r), 1), round(s * LINE, 1), round(100 * under(r) / s, 2), "held" if st else "STOPPED", n, round(float(h.max()), 2), len(p), round(100 * under(p), 2), old.loc[a, "chained"]])
t = pd.DataFrame(rows, columns=["account", "december", "to", "dec_pct", "under_top_pct", "line_pct", "swings", "state", "stops_2022", "worst_swings", "paper_days", "paper_under", "chance_dead"]); t.to_csv(ME / "readings_fall.csv", index=False)
k = t[t.account.isin(["crypto-flow-book-v2", "crypto-flow-machine", "crypto-winner-picker", "crypto-ml-book", "crypto-miner-all", "crypto-big-money-lean", "crypto-lean-okx", "crypto-lean-all-exchanges", "idx-vote-early", "idx-neural-three", "us-leveraged-engine-a", "us-filing-drift-fresh-hedged"])]; print(k.drop(columns=["paper_days"]).to_string(index=False)); print("\nstopped now", t[t.state != "held"][["account", "under_top_pct", "line_pct", "to"]].to_string(index=False)); print("nearest", t[t.state == "held"].sort_values("swings", ascending=False).head(8)[["account", "swings"]].to_string(index=False)); print(len(t), "accounts, ever stopped since 2022:", int((t.stops_2022 > 0).sum()))
R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet")["lean_two"].dropna(); print("both leans in one, to", R.index[-1].date(), "under its top", round(100 * under(R), 1), "Dec", round(100 * R["2026-12"].sum(), 1), "worst", round(100 * float((R.cumsum().cummax() - R.cumsum()).max()), 1))

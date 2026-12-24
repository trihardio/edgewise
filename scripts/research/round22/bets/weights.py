"""Round 21's two-step model learned on Bitcoin markets that closed before 2026-11-04 12:00, saved once."""
import json, glob
from lib import *
CUT = pd.Timestamp("2026-11-04 12:00"); KS = range(3, 10)
l = pd.concat([pd.read_csv(R21 / f"data/{f}/list.tsv", sep="\t", names=["t", "c", "r", "v", "k", "x"]) for f in ("b15", "b15live")]); l["c"] = pd.to_datetime(l.c, utc=True, format="ISO8601").dt.tz_localize(None).dt.floor("min").astype("datetime64[ns]")
l = l.drop_duplicates("t").set_index("t").sort_values("c"); l = l[l.c < CUT]; l["yes"] = (l.r == "yes") * 1.; l["o"] = l.c - pd.Timedelta(minutes=15)
p = pd.read_parquet(ROOT / "data/cache/round13_crypto/perp_1m/BTCUSDT.parquet", columns=["open", "high", "low", "close", "quote_volume", "tb_quote"]); print(p.index[:2], p.index.dtype)
p.index = pd.to_datetime(p.index, utc=True).tz_localize(None).astype("datetime64[ns]"); p = grid(p[p.index >= "2025-10-20"].rename(columns={"quote_volume": "qv", "tb_quote": "tb"}))
F = feats(p, l.o, KS).join(l[["yes", "c"]], on="t"); F["m"] = F.c.dt.to_period("M"); F["P"] = np.nan; W = {}
for k in KS:
    for m in sorted(F.m.unique())[2:]: tr = F[(F.k == k) & (F.m < m)]; te = (F.k == k) & (F.m == m); F.loc[te, "P"] = logit.prob(logit.fit(tr[FEAT], tr.yes, 5.), F.loc[te, FEAT])
    tr = F[F.k == k]; W[k] = logit.fit(tr[FEAT], tr.yes, 5.).tolist()
Q = []; e = lambda c, o, k: float(c[o].get(k) or c[o].get(k + "_dollars") or "nan")
for g in glob.glob(f"{R21}/data/b15/KXBTC15M-*.json"):
    for c in json.load(open(g)).get("candlesticks", []): Q.append((pathlib.Path(g).stem, c["end_period_ts"], e(c, "yes_bid", "close"), e(c, "yes_ask", "close")))
Q = pd.DataFrame(Q, columns=["t", "ts", "bid", "ask"]); Q = Q[Q.t.isin(l.index)]; Q["k"] = ((pd.to_datetime(Q.ts, unit="s").astype("datetime64[ns]") - Q.t.map(l.o)).dt.total_seconds() / 60).round().astype(int)
j = Q.merge(F.dropna(subset=["P"]), on=["t", "k"]); j = j[(j.ask < 1) & (j.bid > 0)]; j["lm"], j["lp"] = lg((j.bid + j.ask) / 2), lg(j.P); j["ls"] = j.lm * (j.k - 6)
W["stack"] = logit.fit(j[["lm", "lp", "ls"]], j.yes, 5.).tolist(); json.dump(W, open(D / "weights_A.json", "w")); print("markets", l.shape[0], "stack rows", len(j), j.t.nunique(), j.c.min(), j.c.max(), "weights", np.round(W["stack"], 3)); print(dict(zip(FEAT + ["c"], np.round(W[6], 3))))
j.to_parquet(D / "data/btc_design.parquet")

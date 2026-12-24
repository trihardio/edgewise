"""15-minute Bitcoin markets: quote + bars, one entry a market, minutes 3-9. The setting is picked on markets up to 2026-11-04; the later markets are read once."""
import json, glob, numpy as np, pandas as pd, pathlib
from scipy import stats
import logit
D = pathlib.Path(__file__).parent; ROOT = D.parents[3]; fee = lambda x: .07 * x * (1 - x); lg = lambda x: np.log(np.clip(x, .003, .997) / (1 - np.clip(x, .003, .997))); KS = range(3, 10)
l = pd.concat([pd.read_csv(D / f"data/{f}/list.tsv", sep="\t", names=["t", "c", "r", "v", "k", "x"]) for f in ("b15", "b15live")]); l["c"] = pd.to_datetime(l.c, utc=True, format="ISO8601").dt.tz_localize(None).dt.floor("min").astype("datetime64[ns]"); l = l.drop_duplicates("t").set_index("t").sort_values("c"); l["yes"] = (l.r == "yes") * 1.; l["o"] = l.c - pd.Timedelta(minutes=15)
p = pd.read_parquet(ROOT / "data/cache/round13_crypto/perp_1m/BTCUSDT.parquet", columns=["open", "high", "low", "close", "quote_volume", "tb_quote", "time"]).reset_index(); tc = "time" if "time" in p else p.columns[0]; p[tc] = pd.to_datetime(p[tc], utc=True).dt.tz_localize(None).astype("datetime64[ns]"); p = p[p[tc] >= "2025-10-20"].set_index(tc).sort_index(); p = p[~p.index.duplicated()].asfreq("min"); p.index = p.index + pd.Timedelta(minutes=1)
C = p.close; r = np.log(C).diff(); s = np.sqrt((r ** 2).rolling(60, min_periods=30).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5); ref = (p.open + p.high + p.low + p.close) / 4; imb = lambda a: (2 * p.tb_quote - p.quote_volume).rolling(a).sum() / p.quote_volume.rolling(a).sum(); I = {a: imb(a) for a in (1, 5, 15, 60)}; at = lambda x, t: x.reindex(t).to_numpy(float)
F = []
for k in KS:
    t = l.o + pd.Timedelta(minutes=k); S = at(s, t); f = pd.DataFrame(index=l.index); f["z0"] = np.log(at(C, t) / at(ref, l.o)) / (S * (15 - k - .6) ** .5)
    for a in (1, 3, 5, 15, 30, 60, 240): f[f"r{a}"] = np.clip(np.log(at(C, t) / at(C, t - pd.Timedelta(minutes=a))) / (S * a ** .5), -4, 4)
    for a in I: f[f"i{a}"] = at(I[a], t)
    f["k"] = k; F.append(f.join(l[["yes", "c", "o"]]).replace([np.inf, -np.inf], np.nan).dropna())
F = pd.concat(F); cols = [c for c in F if c[0] in "zri" and c != "yes"]; F["m"] = F.c.dt.to_period("M"); P = pd.Series(np.nan, range(len(F))); F = F.reset_index(names="t")
for k in KS:
    for m in sorted(F.m.unique())[2:]: tr = F[(F.k == k) & (F.m < m)]; te = (F.k == k) & (F.m == m); P[te.to_numpy()] = logit.prob(logit.fit(tr[cols], tr.yes, 5.), F.loc[te, cols])
F["P"] = P.to_numpy(); Q = []
for g in glob.glob(f"{D}/data/b15/KXBTC15M-*.json") + glob.glob(f"{D}/data/b15odd/KXBTC15M-*.json"):
    for c in json.load(open(g)).get("candlesticks", []): e = lambda o, k: float(c[o].get(k) or c[o].get(k + "_dollars") or "nan"); Q.append((pathlib.Path(g).stem, c["end_period_ts"], e("yes_bid", "close"), e("yes_ask", "close")))
Q = pd.DataFrame(Q, columns=["t", "ts", "bid", "ask"]).join(l.o, on="t"); Q["k"] = ((pd.to_datetime(Q.ts, unit="s").astype("datetime64[ns]") - Q.o).dt.total_seconds() / 60).round().astype(int)
j = Q.drop(columns="o").merge(F.dropna(subset=["P"]), on=["t", "k"]); j = j[(j.ask < 1) & (j.bid > 0)].copy(); j["mid"] = (j.bid + j.ask) / 2; j["lm"], j["lp"] = lg(j.mid), lg(j.P); j["ls"] = j.lm * (j.k - 6); j = j.sort_values(["t", "k"]); j["bid1"], j["ask1"] = [j.groupby("t")[c].shift(-1).where(j.groupby("t").k.shift(-1) == j.k + 1) for c in ("bid", "ask")]; print("minutes with quotes", len(j), "markets", j.t.nunique(), j.c.min(), j.c.max())
X = pd.Series(np.nan, j.index)
for m in sorted(j.m.unique())[1:]: tr = j[j.m < m]; te = j.m == m; w = logit.fit(tr[["lm", "lp", "ls"]], tr.yes, 5.); X[te] = logit.prob(w, j.loc[te, ["lm", "lp", "ls"]])
j["X"] = X; j = j.dropna(subset=["X"]).sort_values(["c", "k"]); print("last weights", w.round(3)); cut = pd.Timestamp("2026-11-04 12:00")
def bets(z, ed, slip=0.):
    a = z[z.X - z.ask - fee(z.ask) > ed].assign(side=1, c_=lambda q: q.ask + slip + fee(q.ask)); n = z[z.bid - z.X - fee(z.bid) > ed].assign(side=-1, c_=lambda q: 1 - q.bid + slip + fee(q.bid)); b = pd.concat([a, n]).sort_values(["c", "k"]).drop_duplicates("t"); b["pl"] = np.where(b.side > 0, b.yes, 1 - b.yes) - b.c_; return b
def line(n, b): g = b.pl.groupby(b.c.dt.date).sum(); print(f"{n:42s} bets {len(b)} days {len(g)} win {100 * (b.pl > 0).mean():.1f} cost {b.c_.mean():.2f} {100 * b.pl.mean():+.2f}c a bet, bet t {b.pl.mean() / b.pl.std() * len(b) ** .5:+.1f} day t {g.mean() / g.std() * len(g) ** .5:+.1f} by month {(100 * b.groupby('m').pl.mean()).round(1).rename(str).to_dict()}")
best = None
for lo, hi in ((3, 9), (4, 8), (5, 7), (3, 5), (6, 9)):
    for ed in (0., .01, .02, .03):
        b = bets(j[(j.c < cut) & j.k.between(lo, hi)], ed)
        if len(b) < 250: continue
        line(f"design minutes {lo}-{hi} edge {ed}", b); t = b.pl.mean() / b.pl.std() * len(b) ** .5
        if best is None or t > best[0]: best = (t, lo, hi, ed)
print("FROZEN", best); L = lambda u, v: -(v * np.log(u.clip(.002, .998)) + (1 - v) * np.log(1 - u.clip(.002, .998))).mean(); h = j[j.c >= cut]
print(f"held-back minutes {len(h)}: loss both {L(h.X, h.yes):.4f} quote {L(h.mid, h.yes):.4f}; design both {L(j[j.c < cut].X, j[j.c < cut].yes):.4f} quote {L(j[j.c < cut].mid, j[j.c < cut].yes):.4f}")
for sl in (0., .005, .01): line(f"UNREAD HALF frozen, slip {sl}", bets(h[h.k.between(best[1], best[2])], best[3], sl)) if len(h) else None

b = bets(h[h.k.between(best[1], best[2])], best[3]); x = np.where(b.side > 0, b.ask1, 1 - b.bid1); b["c_"] = x + fee(x); b["pl"] = np.where(b.side > 0, b.yes, 1 - b.yes) - b.c_; line("UNREAD HALF frozen, filled a minute later", b.dropna(subset=["pl"]))
b = bets(j[(j.c < cut) & j.k.between(best[1], best[2])], best[3]); x = np.where(b.side > 0, b.ask1, 1 - b.bid1); b["c_"] = x + fee(x); b["pl"] = np.where(b.side > 0, b.yes, 1 - b.yes) - b.c_; line("design, filled a minute later", b.dropna(subset=["pl"]))

"""Kick-off short as a book. Each January the rule is picked from earlier years only. Costs: fee, tick-based half spread, slippage, borrow. Only tokens and dates that could be shorted."""
import itertools, sys
from fan_lib import *
o, v = bars(); E = pd.read_parquet(D / "fan_E.parquet"); T = len(o); TOK = CL; MULT = 1.
FROM = dict(PSG="2024-01-19", CITY="2024-01-19", ACM="2024-02-22", ASR="2024-04-10", ATM="2024-04-10", JUV="2024-04-10", SANTOS="2024-10-28")   # Binance notices; BAR, LAZIO, PORTO: never or no longer
import runpy
src = (Path(__file__).parent / "fan2.py").read_text().split("print(\"cost a side")[0]; ns = {"__file__": __file__}; exec(src, ns); side = ns["side"][TOK].values
R = np.nan_to_num(o[TOK].pct_change(fill_method=None).shift(-1).values); RB = np.nan_to_num(o["BTC"].pct_change(fill_method=None).shift(-1).values); jx = {t: j for j, t in enumerate(TOK)}
E = E[E.kind != "friendly"].copy(); E["j"] = E.tok.map(jx); E["short"] = [t in FROM and h >= pd.Timestamp(FROM.get(t, "2100"), tz="UTC") for t, h in zip(E.tok, E.h0)]
K = {"ucl": ["ucl", "ucl_ko"], "europe": ["ucl", "ucl_ko", "uel", "big"], "all": list(E.kind.unique())}
du = pd.DatetimeIndex(sorted(set(o.index.floor("D")))); dc = np.searchsorted(du.values, o.index.floor("D").values)
def book(e, b, w=.25, hedge=False, mult=1., borrow=.0035, lag=0):
    p = np.zeros((T + 1, len(TOK))); i = e.i.values + lag; np.add.at(p, (i, e.j.values), 1); np.add.at(p, (np.minimum(i + b, T), e.j.values), -1); p = np.cumsum(p, 0)[:T] > 0
    n = p.sum(1); W = p * np.minimum(w, 1 / np.maximum(n, 1))[:, None]; to = np.abs(np.diff(W, axis=0, prepend=0)); g = W.sum(1)
    x = -(W * R).sum(1) - (to * np.nan_to_num(side, nan=.01)).sum(1) * mult - g * borrow / 24 * mult
    if hedge: x += g * RB - np.abs(np.diff(g, prepend=0)) * .0007 * mult
    return pd.Series(np.bincount(dc, x, len(du)), du)
def st(r):
    e = (1 + r).cumprod(); return f"{100*(e.iloc[-1]**(365/len(r))-1):6.1f}% sh {r.mean()/(r.std()+1e-12)*365**.5:5.2f} dd {100*(1-e/e.cummax()).max():4.1f}"
yrs = lambda r: {int(k): round(100 * ((1 + g).prod() - 1), 1) for k, g in r.groupby(r.index.year)}
def pick(e, k, ru, vr): return e[e.kind.isin(K[k]) & (e.ru72 > ru) & (e.vr > vr)]
if __name__ == "__main__":
    cfg = list(itertools.product(K, (-9, 0, .03, .06), (-9, 0), (3, 6, 12, 24, 48), (False, True))); X = np.array([book(pick(E, k, ru, vr), b, hedge=h).values for k, ru, vr, b, h in cfg]); y = du.year.values
    C = pd.DataFrame(cfg, columns=["kinds", "ru", "vr", "b", "hedge"]); C["sh21"] = X[:, y >= 2021].mean(1) / X[:, y >= 2021].std(1) * 365 ** .5; C["ann"] = 100 * X[:, y >= 2021].mean(1) * 365
    for k in range(2021, 2027): C[str(k)] = (100 * X[:, y == k].sum(1)).round(1)
    C.to_csv(D / "fan3_grid.csv", index=False); print(len(C), "versions, share positive", (C.ann > 0).mean().round(2)); print(C.sort_values("sh21", ascending=False).head(8).round(2).to_string()); print(C.groupby(["kinds", "b"]).ann.median().unstack().round(1).to_string())
    print("plain rule, all clubs, UCL, 24h:", st(book(pick(E, "ucl", -9, -9), 24)["2021":]), yrs(book(pick(E, "ucl", -9, -9), 24)))
    S = E[E.short]; print("shortable events", len(S), S.groupby(["y", S.kind.str[:3]]).size().unstack().fillna(0).astype(int).to_dict("index"))
    XS = np.array([book(pick(S, k, ru, vr), b, hedge=h).values for k, ru, vr, b, h in cfg]); ch, al = {}, {}
    for K_ in (1, 10):
        a, c = [], []
        for k in range(2022, 2027):
            tr = (y < k) & (y >= 2021); s = X[:, tr].mean(1) / (X[:, tr].std(1) + 1e-9); top = np.argsort(-s)[:K_]
            if K_ == 1: print(k, "chosen", cfg[top[0]])
            a.append(pd.Series(X[top][:, y == k].mean(0), du[y == k])); c.append(pd.Series(XS[top][:, y == k].mean(0), du[y == k]))
        a, c = pd.concat(a), pd.concat(c); print(f"rolling top {K_}: every club (paper)", st(a), yrs(a)); print(f"rolling top {K_}: only what could be shorted, 2024-26", st(c["2024-02":]), yrs(c["2024":])); c.to_csv(D / f"fan3_roll{K_}.csv")
    for nm, kw in (("base", {}), ("2x costs", dict(mult=2)), ("1 h late", dict(lag=1)), ("BTC hedge", dict(hedge=True)), ("borrow 1%/day", dict(borrow=.01)), ("half equity a trade", dict(w=.5))):
        r = book(pick(S, "ucl", -9, -9), 24, **kw)["2024-02":]; print(f"plain UCL 24h, shortable, {nm}:", st(r), yrs(r))
    # luck: same tokens and hours of day, random other days
    rng = np.random.default_rng(0); e = pick(S, "ucl", -9, -9); base = book(e, 24)["2024-02":].sum(); sim = []
    for _ in range(300): z = e.copy(); z["i"] = np.clip(z.i.values + 24 * rng.integers(-60, 60, len(z)), 800, T - 60); sim.append(book(z, 24)["2024-02":].sum())
    print("random days, same tokens:", "mean", round(100 * np.mean(sim), 1), "95th", round(100 * np.quantile(sim, .95), 1), "real", round(100 * base, 1), "beaten by", np.mean(np.array(sim) >= base))

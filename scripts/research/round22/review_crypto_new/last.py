"""168 versions of the three facts chosen each January, trade statistics, older books, funding against Binance's archive, same weights on other coins."""
from exact import *
import io, itertools, json, time, urllib.request, zipfile
t0 = idx >= "2024-01-01"; r = pd.read_csv(H / "returns_gate_crowd_strict_rebuilt_own_rounding.csv", index_col=0, parse_dates=True).ret; W = np.load(D / "W_strict.npy").astype(float); U = uni(); Fz = pool118()
nm = np.where(meme[None], np.nan, base); UN = {"100": U, "50": uni(1, 50), "200": uni(1, 200), "150nm": pd.DataFrame(nm).rank(axis=1, ascending=False).values <= 150}
fs = lambda n: -lag(roll(L - S, n, "sum", 1) / np.where(roll(OI, n, "mean", 1) > 1e4, roll(OI, n, "mean", 1), np.nan)); hd = np.where(LU + SU > 20, LU + SU, np.nan)
f2 = lag(roll(np.log(np.where(OI > 1e4, OI, np.nan) / hd), 5, "mean", 2)); f3 = -lag(roll(np.log(np.where((LU > 10) & (SU > 10), LU / SU, np.nan)), 5, "mean", 2))
def wt(x, U, how, n):
    if how == "fifth": return book(x, U, .2, n)
    m = np.where(U & np.isfinite(x), x, np.nan); q_ = pd.DataFrame(m).rank(axis=1).values; k = np.isfinite(m).sum(1, keepdims=True); w = np.nan_to_num((q_ - .5) / np.maximum(k, 1) - .5); w /= np.maximum(np.abs(w).sum(1, keepdims=True), 1e-9); return smooth(w, n)
R, K = {}, {}
for un, u in UN.items():
    rr = lambda x: rk(np.where(u, x, np.nan)); X = {"a": rr(np.nanmean([rr(fs(n)) for n in (7, 14, 30)], axis=0)), "b": rr(f2), "c": rr(f3)}
    for q_ in (1, 2, 3):
        for cb in itertools.combinations("abc", q_):
            s = sum(X[i] for i in cb)
            for how in ("fifth", "rank"):
                for n in (7, 14, 28): k = f"{''.join(cb)}|{un}|{how}|{n}"; K[k] = (s, un, how, n); R[k] = sim(wt(s, u, how, n), drift=True, a="2023-11-01")
R = pd.DataFrame(R); sh = R["2024":].mean() / R["2024":].std() * 365 ** .5; print("168 versions", R.shape[1], "positive", (R["2024":].mean() > 0).mean(), "median sharpe", sh.median().round(2)); p = choose(R, 30); W3 = np.zeros((T, N))
for y, v in p.items():
    for k in v: s, un, how, n = K[k]; W3[idx.year == y] += wt(s, UN[un], how, n)[idx.year == y] / 30
r3 = sim(W3, drift=True); lab3 = pd.read_csv(ROOT / "scripts/research/round22/crypto_new/returns_gate_crowd3.csv", index_col=0, parse_dates=True).ret; print("three facts, 30 of 168:", st(r3), "gross", np.abs(W3[t0]).sum(1).mean().round(2), "corr lab", round(r3.corr(lab3), 3)); print("  lab ", st(lab3)); print("  2x  ", st(sim(W3, 2, drift=True)))
r3[:"2026-12-22"].rename("ret").rename_axis("date").to_csv(H / "returns_three_facts_rebuilt.csv")
# trades of the strict chain
LRp = {}; lr = np.vstack([np.zeros((1, N)), np.log1p(np.clip(ret, -.999, None)).cumsum(0)]); fu = np.vstack([np.zeros((1, N)), f.cumsum(0)]); g = np.full((T, N), np.nan); g[:T - 14] = np.exp(lr[14:T] - lr[:T - 14]) - 1 - (fu[14:T] - fu[:T - 14]); rr_ = {}
for nm_, x in Fz.items(): w = smooth(daily(x, U)); rr_["+" + nm_] = sim(w, drift=True, a="2023-11-01"); rr_["-" + nm_] = sim(-w, drift=True, a="2023-11-01")
pk = choose(pd.DataFrame(rr_)); v = []
for y, q_ in pk.items():
    for b in q_: w = (1 if b[0] == "+" else -1) * daily(Fz[b[1:]], U); z_ = np.where((w != 0) & (idx.year == y)[:, None], np.sign(w) * g - 2 * side, np.nan); v.append(z_[np.isfinite(z_)])
v = np.concatenate(v); print("trades", len(v), "won", round(100 * (v > 0).mean(), 1), "mean", round(100 * v.mean(), 2), "win", round(100 * v[v > 0].mean(), 1), "loss", round(100 * v[v < 0].mean(), 1), "median", round(100 * np.median(v), 2))
rng = np.random.default_rng(3); sh = []
for _ in range(100):
    V = np.zeros_like(W)
    for y in (2024, 2025, 2026): tt = np.flatnonzero(idx.year == y); lv = np.flatnonzero(U[tt].any(0)); V[np.ix_(tt, lv)] = W[np.ix_(tt, rng.permutation(lv))]
    q_ = sim(V, 0); sh.append(q_.mean() / q_.std() * 365 ** .5)
q_ = sim(W, 0); print("weights on other coins, gross sharpe 5/50/95/max", np.percentile(sh, [5, 50, 95, 100]).round(2), "book", round(q_.mean() / q_.std() * 365 ** .5, 2))
RS = ROOT / "scripts/research"; B = {"flow_v2": "round19/flowbook/returns_flow_v2.csv", "lean": "round20/review_insider_crypto/returns_big_money_lean_rebuilt.csv", "miner_all": "round20/alpha_miner/returns_miner_all.csv", "picker": "round19/ml_crypto/returns_ml_picker_average_gross1.csv"}
def rd(p): x = pd.read_csv(RS / p); s = x.set_index(pd.to_datetime(x.iloc[:, 0], utc=True).dt.tz_localize(None).dt.normalize()).iloc[:, 1].astype(float); return s
wk = lambda s: (1 + s).resample("W").prod() - 1; O = pd.DataFrame({k: wk(rd(p)) for k, p in B.items()})
for nm_, y in (("strict", r), ("three", r3[:"2026-12-22"])):
    j = pd.concat([wk(y).rename("y"), O], axis=1).dropna(); A = np.column_stack([np.ones(len(j)), j.iloc[:, 1:]]); b, *_ = np.linalg.lstsq(A, j.y, rcond=None); e = j.y - A @ b; se = np.sqrt(np.diag(e @ e / (len(j) - 5) * np.linalg.inv(A.T @ A))); print(nm_, "over four older coin books", len(j), "weeks: alpha", round(b[0] * 5200, 1), "% a year, t", round(b[0] / se[0], 2), "corr", j.corr().y.round(2).to_dict())
for s, m in (("LABUSDT", "2026-05"), ("SIRENUSDT", "2026-03"), ("RIVERUSDT", "2026-01")):
    try:
        u = f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip"; z_ = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=30).read())); x = pd.read_csv(z_.open(z_.namelist()[0])); m_ = (idx >= pd.Timestamp(m)) & (idx < pd.Timestamp(m) + pd.offsets.MonthBegin(1)); print("funding", s, m, "archive sum", round(100 * x.last_funding_rate.sum(), 2), "mine", round(100 * f[m_, list(cols).index(s)].sum(), 2), "rows", len(x)); time.sleep(1)
    except Exception as e: print("funding", s, repr(e)[:80])

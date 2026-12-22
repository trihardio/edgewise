"""Reviewer's own flow machine: my own fact list from the claim's families (the claim does not list its 68)."""
import glob, os
from rv import *
V = R + "data/cache/binance_vision/"
if not os.path.exists(D + "prem.parquet"):
    a, q, b = {}, {}, {}
    for p in glob.glob(V + "premium_1h/*.parquet"):
        s = os.path.basename(p)[:-8]; x = pd.read_parquet(p, columns=["p_close"]).p_close
        if s in cols: a[s] = x.groupby(x.index.floor("D")).mean()
    raw = {}
    for p in glob.glob(R + "scripts/research/round18/sleeves/cache/spot_*/*.parquet"):   # raw archive klines
        s = os.path.basename(p)[:-8]
        if s not in cols: continue
        raw.setdefault(s, []).append(pd.read_parquet(p, columns=["qv", "tbq"]))
    for s, L_ in raw.items():
        x = pd.concat(L_).sort_index(); x = x[~x.index.duplicated()]; q[s] = x.qv; b[s] = x.tbq / x.qv.replace(0, np.nan)
    for k, d in (("prem", a), ("sqv", q), ("stk", b)): pd.DataFrame(d).reindex(index=idx, columns=cols).astype("float32").to_parquet(D + k + ".parquet")
X = {k: pd.read_parquet(D + k + ".parquet").astype(float) for k in ("prem", "sqv", "stk")}
c, h, l, q = C, P["high"], P["low"], P["qv"]; ret = c.pct_change(fill_method=None); fu = P["fsig"]; oi, ls, tta = P["oiv"], P["ls"], P["tta"]
F = {}
for n in (1, 3, 7, 14, 28, 60): F[f"tk{n}"] = roll(tk, n)
F["tk7-28"] = roll(tk, 7) - roll(tk, 28)
for n in (3, 7, 14, 28): F[f"net/qv{n}"] = roll(flowusd, n) / roll(q, n)
for n in (1, 3, 7, 14, 30): F[f"fund{n}"] = roll(fu, n)
F["fund3-30"] = roll(fu, 3) - roll(fu, 30); F["fundsd"] = fu.rolling(14, min_periods=10).std()
for n in (1, 7, 30): F[f"prem{n}"] = roll(X["prem"], n)
for n in (1, 3, 7, 14, 28, 60, 90, 180): F[f"ret{n}"] = c / c.shift(n) - 1
for n in (28, 90): F[f"hi{n}"] = c / h.rolling(n, min_periods=20).max() - 1; F[f"lo{n}"] = c / l.rolling(n, min_periods=20).min() - 1
F["max28"] = ret.rolling(28, min_periods=20).max(); F["skew"] = ret.rolling(60, min_periods=40).skew()
for n in (7, 30, 60): F[f"vol{n}"] = ret.rolling(n, min_periods=5).std()
for n in (7, 30): F[f"rng{n}"] = roll((h - l) / c, n)
F["size"] = med; F["qv7/30"] = roll(q, 7) / roll(q, 30); F["illiq"] = roll(ret.abs() / q.replace(0, np.nan), 30); F["age"] = age
F["oi/qv"] = roll(oi, 7) / roll(q, 7)
for n in (1, 3, 7, 14, 30): F[f"oig{n}"] = oig(n)
for n in (7, 28): F[f"net/oi{n}"] = roll(flowusd, n) / roll(oi, n)
for n in (1, 7, 30): F[f"ls{n}"] = roll(ls, n); F[f"tta{n}"] = roll(tta, n)
F["ls7/30"] = F["ls7"] / F["ls30"]; F["tta7/30"] = F["tta7"] / F["tta30"]; F["tta-ls"] = F["tta7"] - F["ls7"]
for n in (7, 28): F[f"stk{n}"] = roll(X["stk"], n)
F["spot/perp"] = roll(X["sqv"], 7) / roll(q, 7); F["spotqv"] = roll(X["sqv"], 30)
print(len(F), "facts")
u100 = uni(100); rk = {k: rank(v.where(u100)).astype("float32") for k, v in F.items()}; del F
cum = Oret.to_numpy() - np.nan_to_num(P["fpnl"].to_numpy())[:-1]
def gross(w):      # before costs: weights of day d earn day d+1
    W = w.to_numpy(); return pd.Series((W[:-2] * cum[1:]).sum(axis=1), idx[1:-1])
book = {}
for k, v in rk.items():
    w = sum(day(v.where(uni(t)), .2) for t in (40, 80)) / 2; b = gross(w.rolling(10, min_periods=1).mean()); book[k] = b.where(v.notna().any(axis=1).shift(1, fill_value=False).reindex(b.index))
bk = pd.DataFrame(book); bk.to_parquet("data/facts.parquet")
T = trend().to_numpy(); HW = {5: 1/6, 7: 1/4, 10: 1/6, 14: 1/4, 20: 1/6}
def mk(facts):
    sc = sum(s * rk[k].fillna(0) for k, s in facts.items()).where(u100 & c.notna()); w = 0
    for t in (40, 80, 100):
        z = sc.where(uni(t))
        for qq in QS:
            d = day(z, qq); w = w + sum(v * d.rolling(n, min_periods=1).mean() for n, v in HW.items()) / 9
    return w
sh = lambda r: float(r.mean() / r.std() * 365 ** .5)
ch = {k: np.zeros((len(idx), len(cols))) for k in ("none", "t", "v", "tv", "pick")}
for y in range(2022, 2027):
    cut = pd.Timestamp(f"{y}-01-01", tz="UTC"); past = bk.loc["2020-09":][lambda x: x.index < cut]
    t = past.mean() / past.std() * past.count() ** .5; keep = t[(past.count() > 180) & (t.abs() > 2)]
    w = mk(np.sign(keep).to_dict()); sel = (idx >= cut - pd.Timedelta(days=1)) & (idx < cut.replace(year=y + 1) - pd.Timedelta(days=1)); sc = {}
    for lay in ("none", "t", "v", "tv"):
        W = w + T if "t" in lay else w; W = (voltarget(W)[0] if "v" in lay else W).to_numpy()
        f = simulate(W, band=.002 if "v" in lay else 0); sc[lay] = sh(f.ret[f.index < cut]); ch[lay][sel] = W[sel]
    b = max(sc, key=sc.get); ch["pick"][sel] = ch[b][sel]; print(y, len(keep), b, {k: round(v, 2) for k, v in sc.items()}, "top", keep.abs().nlargest(6).index.tolist(), flush=True)
for k, W in ch.items():
    np.save(S + f"mach_{k}.npy", W.astype("float32"))
    for cm in (1, 2): f = simulate(W, "2022-01-01", band=.002 if k in ("v", "tv") else 0, cmult=cm); print(k, cm, stats(f.ret), "gross", round(f.gross.mean(), 2), "fund", round(36500 * f.fund.mean(), 1), flush=True); (f.to_parquet(f"data/mach_{k}.parquet") if cm == 1 else 0)

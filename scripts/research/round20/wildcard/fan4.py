"""Kick-off short on REAL prints. Rule picked each January from earlier years (hourly bars, modelled cost); traded 2024-26 at the prices other sellers and buyers really got.
Sell: average price of sell orders that hit the bid in the last 10 minutes before kick-off. Cover: average price of buy orders in the 10 minutes after +h hours."""
import itertools
from fan_lib import *
exec((Path(__file__).parent / "fan2.py").read_text().split("print(\"cost a side")[0].split('"""', 2)[2], ns := {"__file__": __file__}); o, v, side, m = ns["o"], ns["v"], ns["side"], ns["m"]
t2 = (Path(__file__).parent / "fan2.py").read_text(); exec("A, B = " + t2.split("A, B = ")[1].split("m[\"kind\"] =")[0], ns); kind, study = ns["kind"], ns["study"]
E = pd.read_parquet(D / "fan_E.parquet"); E = E[E.kind != "friendly"]
f1 = pd.concat([pd.read_csv(f, sep="\t", header=None) for f in sorted((D / "f1").glob("*.tsv"))]); h = pd.DataFrame(dict(tok="ALPINE", ko=pd.to_datetime(f1[0] + " " + f1[1], utc=True), kind="f1")); h["h0"] = h.ko.dt.floor("h")
F = study(o, v, h[h.h0 < o.index[-60]], o["BTC"]); F["y"] = F.h0.dt.year
mk = m.set_index(["club", "h0"]).ko; mk = mk[~mk.index.duplicated()]; E["ko"] = [mk.get((a, b)) for a, b in zip(E.tok, E.h0)]
Z = pd.concat([E, F]).reset_index(drop=True); EX = (3, 6, 24); BOR, FEE = .0035, .001
for b in EX: Z[f"n{b}"] = -Z[f"u{b}"] - [side[t].values[i] + side[t].values[i + b] for t, i in zip(Z.tok, Z.i)] - BOR * b / 24   # bar version, modelled cost
def prints(tok, ko):
    f = D / "ticks" / f"{tok}-{int(ko.timestamp())}.tsv"
    if not f.exists(): return None
    x = [l.split("\t") for l in f.read_text().split("\n") if l and l != "end"]
    if not x: return None
    x = pd.DataFrame(x, columns=["h", "s", "p", "q", "sd"]).astype(dict(h=int, s=int, p=float, q=float)); r = {}
    for hh, sd in ((0, "S"), (3, "B"), (6, "B"), (24, "B")):
        w = x[(x.h == hh) & (x.sd == sd)]; a = w[w.s < 600]
        if a.empty and hh: a = w
        r[f"p{hh}"] = (a.p * a.q).sum() / a.q.sum() if len(a) else np.nan; r[f"d{hh}"] = (a.p * a.q).sum()
    return r
FROM = dict(PSG="2024-01-19", CITY="2024-01-19", ACM="2024-02-22", ASR="2024-04-10", ATM="2024-04-10", JUV="2024-04-10", SANTOS="2024-10-28", ALPINE="2024-01-19")
Z["short"] = [t in FROM and k >= pd.Timestamp(FROM[t], tz="UTC") for t, k in zip(Z.tok, Z.h0)]
S = Z[Z.short].copy(); P = [prints(t, k) if k is not None else None for t, k in zip(S.tok, S.ko)]; S = pd.concat([S.reset_index(drop=True), pd.DataFrame([p or {} for p in P])], axis=1)
def net(S, b, mult=1.): return 1 - S[f"p{b}"] / S.p0 - mult * (FEE * (1 + S[f"p{b}"] / S.p0) + BOR * b / 24)
print("shortable events", len(S), "with prints both ways (6 h)", (S.p0.notna() & S.p6.notna()).sum(), "sold in the last 10 minutes, median $", S.d0.median().round(0), "by token", S.groupby("tok").d0.median().round(0).to_dict())
for b in EX: S[f"t{b}"] = net(S, b); print(f"{b} h: net per trade on prints {100*S[f't{b}'].mean():+.2f}% (bars and modelled cost {100*S.loc[S[f't{b}'].notna(), f'n{b}'].mean():+.2f}%), t by day {S.groupby(S.h0.dt.floor('D'))[f't{b}'].mean().pipe(lambda g: g.mean()/g.std()*len(g.dropna())**.5):.1f}")
print("6 h net on prints by kind", (100 * S.groupby("kind").t6.agg(["mean"])["mean"]).round(2).to_dict(), S.kind.value_counts().to_dict()); print("by token", (100 * S.groupby("tok").t6.mean()).round(2).to_dict()); print("by year", (100 * S.groupby("y").t6.mean()).round(2).to_dict())
K = {"ucl": ["ucl", "ucl_ko"], "europe": ["ucl", "ucl_ko", "uel", "big"], "all": ["ucl", "ucl_ko", "uel", "big", "cup", "league"]}
cfg = list(itertools.product(K, (-9, 0, .03, .06), (-9, 0), EX)); du = pd.date_range("2021-01-01", "2026-12-21", tz="UTC")
def sel(X, c): return X[X.kind.isin(K[c[0]]) & (X.ru72 > c[1]) & (X.vr > c[2])]
def book(X, col, w=.25):   # weight a trade w, all trades of a day at most 1 (0.5 for one-day holds, which overlap the next day)
    X = X[X[col].notna()]; d = X.h0.dt.tz_localize(None).dt.floor("D"); g = X.groupby(d).tok.transform("size"); cap = .5 if col.endswith("24") else 1.
    return (X[col] * np.minimum(w, cap / g)).groupby(d).sum().reindex(du.tz_localize(None)).fillna(0)
def st(r):
    e = (1 + r).cumprod(); return f"{100*(e.iloc[-1]**(365/len(r))-1):6.1f}% sh {r.mean()/(r.std()+1e-12)*365**.5:5.2f} dd {100*(1-e/e.cummax()).max():4.1f}"
yrs = lambda r: {int(k): round(float(100 * ((1 + g).prod() - 1)), 1) for k, g in r.groupby(r.index.year)}
clubs = Z[Z.kind != "f1"]; X = np.array([book(sel(clubs, c), f"n{c[3]}").values for c in cfg]); yy = du.year.values
f1c = list(itertools.product((-9, 0, .03), (-9, 0), EX)); XF = np.array([book(F_[(F_.ru72 > a) & (F_.vr > b)], f"n{c}").values for F_ in [Z[Z.kind == "f1"]] for a, b, c in f1c])
def chain(K_, mult=1., w=.25, f1_on=True):
    T_ = S.copy(); out, tr_ = [], []
    for b in EX: T_[f"t{b}"] = net(T_, b, mult)
    for k in (2024, 2025, 2026):
        t = yy < k; s = X[:, t].mean(1) / (X[:, t].std(1) + 1e-9); top = np.argsort(-s)[:K_]; r = sum(book(sel(T_, cfg[q]), f"t{cfg[q][3]}", w) for q in top) / K_
        if f1_on:
            t2 = t & (yy >= 2022); s = XF[:, t2].mean(1) / (XF[:, t2].std(1) + 1e-9); q2 = np.argsort(-s)[:max(1, K_ // 3)]; G = T_[T_.kind == "f1"]; r = r + sum(book(G[(G.ru72 > f1c[q][0]) & (G.vr > f1c[q][1])], f"t{f1c[q][2]}", w) for q in q2) / len(q2)
        out.append(r[r.index.year == k]); tr_.append((k, [cfg[q] for q in top[:3]]))
    return pd.concat(out)["2024-01-19":], tr_
for K_ in (1, 5, 10, 24):
    r, tr_ = chain(K_); print(f"ROLLING top {K_:2d}, real prints:", st(r), yrs(r)); 
    if K_ == 5: print("   picks", tr_)
r, _ = chain(10); r.index = r.index.strftime("%Y-%m-%d"); pd.DataFrame(dict(date=r.index, ret=r.values)).to_csv(Path(__file__).parent / "returns_kickoff_short.csv", index=False)
for nm, kw in (("without F1", dict(f1_on=False)), ("fees and borrow x2", dict(mult=2)), ("half equity a trade", dict(w=.5)), ("10% equity a trade", dict(w=.1))): r, _ = chain(10, **kw); print("top 10,", nm, st(r), yrs(r))
S.to_parquet(D / "fan_S.parquet")

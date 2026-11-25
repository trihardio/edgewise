# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys, yaml; sys.path.insert(0, sys.argv[1])
from research_common import *
from edgewise.data.market import ROOT
cfg = yaml.safe_load((ROOT/"config"/"markets.yaml").read_text())["idx"]; bands = cfg["tick_size_bands"]
FB, FS = cfg["fees"]["buy_pct"]/100, cfg["fees"]["sell_pct"]/100
p, f, lab = load()
liq = f["liquid"]; idx = liq.index; ism = is_mask(idx)
o, h, l, c, v = (p[k] for k in ("open","high","low","close","volume"))
O, H, L, C = (x.to_numpy() for x in (o, h, l, c))
cols = list(c.columns)
def tk1(x): return float(signals.tick(x, bands))
print("== E1 gap-down bounce, lock-aware exit (can't sell a close that sits at the day's low after a <= -6.5% day) ==")
gap1 = (o.shift(-1)/c - 1)
def run_gap(th, extra=None, label=""):
    m = (gap1 <= th) & liq
    if extra is not None: m &= extra
    m = m[ism]
    rows = []
    for d, s in zip(*np.where(m.to_numpy())):
        i = idx.get_loc(m.index[d]); j = cols.index(m.columns[s]) if False else s
        e = O[i+1, j] + tk1(O[i+1, j]); k = i + 1; locked = 0
        while True:
            if k >= len(idx) or not np.isfinite(C[k, j]): e = None; break
            lock = (C[k, j] <= L[k, j]) and (C[k, j] / C[k-1, j] - 1 <= -0.065)
            if not lock or k - i > 10: break
            k += 1; locked += 1
        if e is None: continue
        x = C[k, j] - (tk1(C[k, j]) if k > i + 1 else 0.0)   # close auction on day 1; later exits pay a tick
        rows.append((m.index[d], (x*(1-FS))/(e*(1+FB)) - 1, locked))
    r = pd.DataFrame(rows, columns=["d", "ret", "locked"]).set_index("d")
    if len(r) < 20: print(f"{label} th {th:.0%}: n {len(r)}"); return r
    daily = r.ret.groupby(level=0).mean(); yr = r.ret.groupby(r.index.year).agg(["mean", "count"])
    print(f"{label:28s} gap<={th:.0%}: n {len(r):4d} mean {r.ret.mean()*100:+.2f}% med {r.ret.median()*100:+.2f}% win {100*(r.ret>0).mean():.0f}% locked {100*(r.locked>0).mean():.0f}% worst {r.ret.min()*100:.0f}% t {daily.mean()/daily.std()*np.sqrt(len(daily)):+.1f} | " + " ".join(f"{y}:{a*100:+.1f}({int(b)})" for y, (a, b) in yr.iterrows()))
    return r
for th in (-0.03, -0.05):
    run_gap(th, label="all liquid")
    run_gap(th, f["value20"] >= 30e9, "value20>=30B")
    run_gap(th, (f["ret1"] > -0.03), "after a normal day (ret1>-3%)")
    run_gap(th, (f["ret1"] <= -0.05), "after a down day (ret1<=-5%)")
print("\n== E3 swing in the 50 largest (price x today's shares), buy next open, sell close N later, fees only ==")
shares = pd.Series({u["ticker"]: u["market_cap"] for u in data.universe()}) / c.ffill().iloc[-1]
top = ((c*shares).where(f["value20"] >= 2e9).rank(axis=1, ascending=False) <= 50)
def stat(name, ret, mask):
    x = ret.where(mask)[ism].stack().dropna()
    if len(x) < 30: print(f"{name:44s} n {len(x)}"); return
    d = ret.where(mask)[ism].mean(axis=1).dropna(); yr = x.groupby(x.index.get_level_values(0).year).mean()*100
    print(f"{name:44s} n {len(x):5d} mean {x.mean()*100:+.2f}% med {x.median()*100:+.2f}% win {100*(x>0).mean():4.1f}% t {d.mean()/d.std()*np.sqrt(len(d)):+5.1f} | " + " ".join(f"{y}:{v:+.2f}" for y, v in yr.items()))
o1 = o.shift(-1)
for N in (5, 10):
    r = (c.shift(-N)*(1-FS))/(o1*(1+FB)) - 1
    stat(f"N={N} base top50", r, top)
    stat(f"N={N} ret5<=-7%", r, top & (f["ret5"] <= -0.07))
    stat(f"N={N} ret5<=-10%", r, top & (f["ret5"] <= -0.10))
    stat(f"N={N} ret5<=-7% & d50>0", r, top & (f["ret5"] <= -0.07) & (f["d50"] > 0))
    stat(f"N={N} hi20>0 & rvol>=1.5", r, top & (f["hi20"] > 0) & (f["rvol"] >= 1.5))
    stat(f"N={N} d20>0&d50>0&flow20>0.1&atrp<3%", r, top & (f["d20"] > 0) & (f["d50"] > 0) & (f["flow20"] > 0.1) & (f["atrp"] < 0.03))
    hot = liq & (f["atrp"].where(liq).rank(axis=1, pct=True) > 0.9) & (f["d20"] > 0.15)
    stat(f"N={N} AVOID list: hot (atrp top10%, d20>15%)", r, hot)
print("\n== E4 IHSG next-day direction, walk-forward logistic (expanding, refit every 20 sessions) ==")
out = data.outside()
jk = out[out.symbol == "^JKSE"].set_index("date"); jk.index = pd.DatetimeIndex(jk.index); jk = jk[~jk.index.duplicated()]
D = jk.index
def at(symbol, when):
    k = data.known_at(out, symbol, when); return (k["close"]/k["prev"] - 1).to_numpy(), pd.DatetimeIndex(k["date"]).to_numpy()
T0 = data.decision_time(D); T1 = data.decision_time(D, "08:45", plus_days=1)   # brief time; next pre-open (calendar next day: a floor)
X = pd.DataFrame(index=D)
X["idx_ret1"] = jk["close"].pct_change(); X["idx_ret5"] = jk["close"].pct_change(5); X["idx_d20"] = jk["close"]/jk["close"].rolling(20).mean() - 1
X["idx_clv"] = ((jk["close"]-jk["low"])/(jk["high"]-jk["low"]).replace(0, np.nan)).fillna(0.5)
X["breadth"] = (f["ret1"].where(liq) > 0).sum(axis=1).reindex(D) / liq.sum(axis=1).reindex(D)
for s, nm in (("^HSI", "hsi"), ("^N225", "nikkei"), ("000001.SS", "shanghai"), ("^GSPC", "spx_prev"), ("^VIX", "vix_prev"), ("USDIDR=X", "usdidr_prev"), ("GC=F", "gold_prev"), ("CL=F", "oil_prev")):
    X[nm] = at(s, T0)[0]
pre = pd.DataFrame(index=D)
for s, nm in (("^GSPC", "spx_night"), ("EIDO", "eido_night"), ("^VIX", "vix_night"), ("CL=F", "oil_night"), ("USDIDR=X", "usdidr_night")):
    r, dd = at(s, T1); r0, dd0 = at(s, T0)
    pre[nm] = np.where(dd != dd0, r, 0.0)      # 0 when no new bar arrived between the close and the next pre-open
y = (jk["close"].shift(-1) > jk["close"]).astype(float); ret_next = jk["close"].shift(-1)/jk["close"] - 1
def wf(Xm, name):
    Z = Xm.copy(); ok = Z.notna().all(axis=1) & ret_next.notna()
    Z, yy = Z[ok], y[ok]; dates = Z.index; pred = pd.Series(np.nan, index=dates)
    w = None
    for i in range(250, len(Z)):
        if (i - 250) % 20 == 0:
            A = Z.iloc[:i].to_numpy(); mu, sd = A.mean(0), A.std(0) + 1e-12; A = np.c_[np.ones(len(A)), (A-mu)/sd]; b = yy.iloc[:i].to_numpy()
            w = np.zeros(A.shape[1])
            for _ in range(300):
                pz = 1/(1+np.exp(-A@w)); g = A.T@(pz-b)/len(b) + 0.01*np.r_[0, w[1:]]; w -= 0.5*g
        a = np.r_[1, (Z.iloc[i].to_numpy()-mu)/sd]; pred.iloc[i] = 1/(1+np.exp(-a@w))
    pr = pred.dropna(); pr = pr[(pr.index >= IS_START) & (pr.index <= IS_END)]; yt = yy.reindex(pr.index); rn = ret_next.reindex(pr.index)
    acc = ((pr > .5) == (yt > .5)).mean(); base = max(yt.mean(), 1-yt.mean())
    conf = (pr - .5).abs() >= 0.08
    print(f"{name:26s} n {len(pr)} acc {acc*100:.1f}% (always-up {yt.mean()*100:.1f}%, best constant {base*100:.1f}%) | confident days {conf.sum()} acc {(((pr>.5)==(yt>.5))[conf]).mean()*100:.1f}% | brier {((pr-yt)**2).mean():.4f} (coin .25) | long-when-p>.5 avg next ret {rn[pr>.5].mean()*100:+.3f}% vs p<=.5 {rn[pr<=.5].mean()*100:+.3f}%")
    return pr
wf(X, "at close (16:30 WIB)")
wf(X.join(pre), "at close + overnight (08:45)")
sn = pre["spx_night"]; m = (sn != 0) & ret_next.notna() & (D >= IS_START) & (D <= IS_END)
print(f"baseline: sign of overnight S&P -> IHSG next c2c: acc {((sn[m]>0)==(ret_next[m]>0)).mean()*100:.1f}%  corr {np.corrcoef(sn[m], ret_next[m])[0,1]:+.2f}  n {int(m.sum())}")
e = pre["eido_night"]; m2 = (e != 0) & ret_next.notna() & (D >= IS_START) & (D <= IS_END)
print(f"baseline: sign of overnight EIDO -> IHSG next c2c: acc {((e[m2]>0)==(ret_next[m2]>0)).mean()*100:.1f}%  corr {np.corrcoef(e[m2], ret_next[m2])[0,1]:+.2f}")
rng = (jk["high"]-jk["low"])/jk["close"]; print(f"IHSG daily range: median {rng[ism_ := (D>=IS_START)&(D<=IS_END)].median()*100:.2f}%  |next c2c| median {ret_next[ism_].abs().median()*100:.2f}%")

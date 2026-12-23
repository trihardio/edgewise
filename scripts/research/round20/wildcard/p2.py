"""Fixed-yield ladder of Pendle principal tokens. Signal: yesterday's yield, size and par value. Fill: today's close plus fee and impact. Held to maturity."""
import sys, itertools
from pen_lib import *
KIND = sys.argv[1] if len(sys.argv) > 1 else "usd"
x = pd.read_parquet(D.parent / "pendle_panel.parquet"); x = x[x.date >= "2023-01-01"].copy()
ref = {}
for s in ("ETHUSDT", "BTCUSDT"):
    r = pd.read_csv(D.parent / f"ref/{s}.tsv", sep="\t", header=None, names=["t", "o", "c"]); r.index = pd.to_datetime(r.t, unit="ms"); ref[s] = r.c
    f = pd.read_csv(D.parent / f"ref/{s}.fund", sep="\t", header=None, names=["t", "f"]); f.index = pd.to_datetime(f.t, unit="ms").dt.floor("D"); ref[s + "f"] = f.f.groupby(level=0).sum()
unit = dict(usd=None, eth="ETHUSDT", btc="BTCUSDT")[KIND]
if unit: q = x.date.map(ref[unit]).astype(float); x["A"] /= q; x["c"] /= q
x["u"] = x.c
days = pd.date_range("2023-06-01", x.date.max()); ids = x.id.unique(); L, HI = (.97, 1.03) if KIND == "usd" else (.95, 1.05)
P = x.pivot(index="date", columns="id", values="u").reindex(pd.date_range(x.date.min(), days[-1])).astype("f8"); piv = lambda k: x.pivot(index="date", columns="id", values=k).reindex(P.index).ffill(limit=2)
I, V, A, TT = piv("imp"), piv("tvl"), piv("A"), piv("ttm"); PF = P.ffill(limit=5); m = markets().reindex(P.columns); fee = m.fee.fillna(.002).clip(.0005, .02).values; und = (m.und.fillna("") + m.name.fillna("")).values; ex = m.exp.values
base = A.rolling(5, min_periods=3).median()
fund = ref[unit + "f"].reindex(P.index).fillna(0).values if unit else np.zeros(len(P))
def sim(tmin=2e6, lo=14, hi=180, N=5, cap=.4, floor=.05, stop=.97, step=7, rank="imp", mult=1., eq=False):
    n0 = P.index.get_loc(days[0]); cash, pos, out, log = 1., {}, [], []; p, pf, i, v, a, tt, b = (k.values for k in (P, PF, I, V, A, TT, base)); prev = 1.
    for d in range(n0, len(P)):
        for j in list(pos):   # maturity, then the depeg alarm (yesterday's par value)
            q = pos[j]; px = pf[d, j]
            if np.isfinite(px): q["px"] = px
            q["carry"] += q["sh"] * q["px"] * (fund[d])
            if P.index[d] >= ex[j]: cash += q["sh"] * q["px"] * (1 - .001 * mult) + q["carry"]; log.append((j, q["d"], d, q["px"] / q["p0"] - 1)); del pos[j]
            elif stop and b[d - 1, j] < stop and np.isfinite(px): cash += q["sh"] * q["px"] * (1 - .01 * mult) + q["carry"]; log.append((j, q["d"], d, q["px"] / q["p0"] - 1)); del pos[j]
        eqv = cash + sum(q["sh"] * q["px"] + q["carry"] for q in pos.values())
        if (d - n0) % step == 0 and len(pos) < N and cash > .02 * eqv:
            y = i[d - 1]; good = (v[d - 1] >= tmin) & (tt[d - 1] * 365.25 >= lo) & (tt[d - 1] * 365.25 <= hi) & (y >= floor) & (y <= cap) & (b[d - 1] > L) & (b[d - 1] < HI) & np.isfinite(p[d]) & (p[d] < 1.05)
            held = {und[j] for j in pos}
            for j in np.argsort(-np.where(good, y, -9)):
                if not good[j] or len(pos) >= N or cash < .02 * eqv: break
                if und[j] in held: continue
                w = min(cash, eqv / N); c = (fee[j] * max(tt[d - 1, j], .01) + .0015 + (.0007 if unit else 0)) * mult; pos[j] = dict(sh=w * (1 - c) / p[d, j], px=p[d, j], p0=p[d, j], d=d, carry=0.); cash -= w; held.add(und[j])
        eqv = cash + sum(q["sh"] * q["px"] + q["carry"] for q in pos.values()); out.append((eqv / prev - 1, 1 - cash / eqv)); prev = eqv
    o = np.array(out); return pd.Series(o[:, 0], P.index[n0:]), pd.Series(o[:, 1], P.index[n0:]), log
def st(r): e = (1 + r).cumprod(); return dict(cagr=round(100 * (e.iloc[-1] ** (365 / len(r)) - 1), 1), sh=round(r.mean() / (r.std() + 1e-12) * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))
if __name__ == "__main__":
    res = []
    for tmin, lo, hi, N, cap, stop in itertools.product((1e6, 3e6, 1e7), (14, 45), (120, 365), (3, 5, 10), (.15, .25, .5, 5), (0, .97)):
        r, inv, log = sim(tmin=tmin, lo=lo, hi=hi, N=N, cap=cap, stop=stop); res.append(dict(tmin=tmin, lo=lo, hi=hi, N=N, cap=cap, stop=stop, inv=round(inv.mean(), 2), n=len(log), **st(r), **{str(k): round(100 * ((1 + g).prod() - 1), 1) for k, g in r.groupby(r.index.year)}, r=r.values))
    R = pd.DataFrame(res); X = np.stack(R.r); R = R.drop(columns="r"); R.to_csv(D.parent / f"pendle_grid_{KIND}.csv", index=False); print(KIND, len(R), "versions, median:", R[["cagr", "sh", "dd"]].median().to_dict())
    print(R.sort_values("cagr").iloc[[0, 1, 2, -3, -2, -1]].to_string()); print(R.groupby("cap")[["cagr", "sh", "dd"]].median().to_string())
    y = days.year.values; ch = []
    for k in range(2024, 2027):
        tr = y < k; s = X[:, tr].mean(1) / (X[:, tr].std(1) + 1e-9); top = np.argsort(-X[:, tr].mean(1))[:1]; ch.append(pd.Series(X[top][:, y == k].mean(0), days[y == k])); print(k, "chosen", R.iloc[top[0]][["tmin", "lo", "hi", "N", "cap", "stop"]].to_dict())
    c = pd.concat(ch); print("rolling", st(c), {k: round(100 * ((1 + g).prod() - 1), 1) for k, g in c.groupby(c.index.year)}); c.to_csv(D.parent / f"pendle_roll_{KIND}.csv")
    a = pd.Series(X.mean(0), days); print("all versions averaged", st(a["2024":]), {k: round(100 * ((1 + g).prod() - 1), 1) for k, g in a.groupby(a.index.year)})

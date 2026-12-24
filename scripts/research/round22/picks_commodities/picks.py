"""Picks judged as picks. Each Friday the strongest five buys and five sells of a book; entry at the next day's close, 20 trading days, costs of a round trip. Then: how good is a plain range when there is no direction?"""
from cn_chain import *
def judge(nm, W, r, cost, n=5, hold=20, stop=None):
    """`stop`: in weekly swings against the entry, seen at a close, sold at the next close."""
    v = vol(r); con = (W * v.reindex(W.index)[W.columns]).fillna(0); cr = (1 + r.reindex(W.index)[W.columns].fillna(0)).cumprod(); ix = W.index; wk = pd.Series(range(len(ix)), ix).groupby(ix.to_period("W-FRI")).last().to_numpy(); T = []; P = cr.to_numpy(); K = con.to_numpy(); c = cost.reindex(W.index)[W.columns].to_numpy(); sg = (v.reindex(W.index)[W.columns] / ANN * np.sqrt(5)).to_numpy()
    for t in wk:
        if t + 1 + hold >= len(ix): continue
        a = K[t]; o = np.argsort(a)
        for side, js in ((1, [j for j in o[::-1][:n] if a[j] > 0]), (-1, [j for j in o[:n] if a[j] < 0])):
            for j in js:
                risk = sg[t, j]
                if not risk > 0: continue
                path = side * (P[t + 1:t + 2 + hold, j] / P[t + 1, j] - 1); e = hold
                if stop:
                    hit = np.flatnonzero(path <= -stop * risk)
                    if len(hit): e = min(hit[0] + 1, hold)
                T.append((ix[t], W.columns[j], side, path[e] - 2 * c[t, j], risk))
    x = pd.DataFrame(T, columns="d p side ret risk".split()); x["R"] = x.ret / ((stop or 2) * x.risk); w = x.groupby("d").ret.mean()
    print(f"{nm:44s} picks {len(x):5d} right {100 * (x.ret > 0).mean():.0f}% avg {100 * x.ret.mean():+.2f}% win {100 * x.ret[x.ret > 0].mean():+.1f}% loss {100 * x.ret[x.ret <= 0].mean():+.1f}% R {x.R.mean():+.2f} buys {100 * x[x.side > 0].ret.mean():+.2f}% sells {100 * x[x.side < 0].ret.mean():+.2f}% weeks right {100 * (w > 0).mean():.0f}% t(4-weekly) {w[::4].mean() / w[::4].std() * np.sqrt(len(w[::4])):.1f}", flush=True); return x
def bands(nm, r, start):
    """80% range for the next 5, 20 and 60 days from today's swing size, with the width learned from earlier years only."""
    v = vol(r) / ANN; cs = np.log1p(r.fillna(0)).cumsum().where(r.notna());
    for h in (5, 20, 60):
        q = ((cs.shift(-h - 1) - cs.shift(-1)) / (v * np.sqrt(h)))[start:]; out = []; per = []
        for yr in range(q.index[0].year + 3, 2027):
            p = q[:f"{yr - 1}-09-15"].stack(); lo, hi = p.quantile(.1), p.quantile(.9); z = q.loc[str(yr)]; i = ((z >= lo) & (z <= hi)).where(z.notna()); out.append((yr, float(i.stack().mean()))); per.append(i)
        i = pd.concat(per); a = i.mean(); print(f"{nm} next {h} days: inside {100 * i.stack().mean():.1f}% of the time (aim 80); worst year {min(out, key=lambda x: x[1])}, best {max(out, key=lambda x: x[1])}; by market {100 * a.min():.0f} to {100 * a.max():.0f}%")
if __name__ == "__main__":
    z = Z.cn_panel(); out = pd.read_pickle(D / "cn_chain.pkl"); q = out["all", "best third"][0]; q = q[q.abs().sum(axis=1) > 0]; print("== China")
    for n in (3, 5, 10): judge(f"strongest {n} a side, 20 days", q, z["r"], z["cost"], n)
    for h in (5, 10, 40, 60): judge(f"strongest 5 a side, {h} days", q, z["r"], z["cost"], 5, h)
    for s_ in (1, 2, 3): judge(f"strongest 5 a side, 20 days, stop {s_} weekly swings", q, z["r"], z["cost"], 5, 20, s_)
    x = judge("strongest 5 a side, 20 days", q, z["r"], z["cost"]); print("by year", (100 * x.groupby(x.d.dt.year).ret.mean()).round(2).to_dict()); print("best and worst products", (100 * x.groupby("p").ret.mean()).round(1).sort_values().iloc[[0, 1, 2, -3, -2, -1]].to_dict())
    last = q.iloc[-1] * vol(z["r"]).reindex(q.index).iloc[-1]; o = last.dropna().sort_values(); print("today", q.index[-1].date(), "buy", [Z.CNAME[c] for c in o.index[::-1][:5]], "sell", [Z.CNAME[c] for c in o.index[:5]])
    print("== West"); w, B, r, cost = pd.read_pickle(D / "west3.pkl"); w = w[w.abs().sum(axis=1) > 0]
    for nm, a in (("1995-2026", w), ("2010-2026", w["2010":]), ("since April 2024", w["2024-04":])):
        for h in (5, 20, 60): judge(f"West mix {nm}, 5 a side, {h} days", a, r, cost[0], 5, h)
    for s_ in (1, 2, 3): judge(f"West mix 2010 on, 20 days, stop {s_} weekly swings", w["2010":], r, cost[0], 5, 20, s_)
    last = w.iloc[-1] * vol(r).reindex(w.index).iloc[-1]; o = last.dropna().sort_values(); print("today", w.index[-1].date(), "buy", [(NAME[c], round(1e4 * o[c])) for c in o.index[::-1][:6]], "sell", [(NAME[c], round(1e4 * o[c])) for c in o.index[:6]])
    print("== ranges"); bands("West", r, "1990"); bands("China", z["r"].where(z["ok"]), "2019")

"""The rules on the Flow Book's real days, 2022 to 21 December 2026, set in advance (plan 16.7% a year, minus costs when dead, not the tested 36%).
Living: started on every 7th day, does it stop the real book? Deaths: on every 7th day from July 2022 to November 2025 the real signal is replaced by each of 24 shuffled ones, whole or half."""
from c import *; import rules as Q
z = np.load(D / "e1.npz", allow_pickle=True); di = pd.DatetimeIndex(z["days"]); m = di >= "2022"; dd = di[m]; r = z["real"][m][:, 0].astype(np.float32); DD = np.stack([z[f"dead{k}"][m][:, 0] for k in range(24)]).astype(np.float32); HH = np.stack([z[f"half{k}"][m][:, 0] for k in range(24)]).astype(np.float32); T = len(r); M1, M0 = .167 / 365, -.05 / 365
zic = z["real"][m][:, 7]; ZD = np.stack([z[f"dead{k}"][m][:, 7] for k in range(24)]); ZH = np.stack([z[f"half{k}"][m][:, 7] for k in range(24)]); h = .167 / .359; rho = np.corrcoef(r, zic)[0, 1]; sz = zic.std(); mz = h * zic.mean()
def two(x, y):
    """evidence for dead from the money and the rank measure together"""
    s = Q.swing(x, s0=.0077); a, b = np.clip(x / s, -4, 4), np.clip(y / sz, -4, 4); u1, v1 = M1 / s, mz / sz; u0, v0 = M0 / s, 0.; k = 1 / (1 - rho ** 2); q = lambda u, v: k * ((a - u) ** 2 - 2 * rho * (a - u) * (b - v) + (b - v) ** 2) / 2; return (q(u1, v1) - q(u0, v0)).astype(np.float32)
def bayes2(x, y, out, back, die=.2, revive=.1): S = np.ones(x.shape); return Q.latch((P := Q.chance(x, 0., 0., die=die, revive=revive, s=S, more=two(x, y))) > out, P < back)
def zonly(x, y, out, back, die=.2, revive=.1): S = np.ones(x.shape); u = mz / sz; return Q.latch((P := Q.chance(x, 0., 0., die=die, revive=revive, s=S, more=-(u * np.clip(y / sz, -4, 4) - u * u / 2))) > out, P < back)
b = dict(die=.2, revive=.1); RU = {"fall 1.0 swings": lambda x, y: Q.fall(x, M1, M0, 1.), "fall 1.25": lambda x, y: Q.fall(x, M1, M0, 1.25), "fall 1.5": lambda x, y: Q.fall(x, M1, M0, 1.5), "last 180 days Sharpe < -0.5": lambda x, y: Q.roll(x, M1, M0, 180, -.5, .25), "last 365 days < 0 (flow_backup)": lambda x, y: Q.roll(x, M1, M0, 365, 0., .5), "last 730 days < 0.25": lambda x, y: Q.roll(x, M1, M0, 730, .25, 1.), "costs > all of 365 days": lambda x, y: Q.ratio(x, M1, M0, 365, 1.), "cusum 2": lambda x, y: Q.cusum(x, M1, M0, 2., 1.5), "chance 0.45": lambda x, y: Q.bayes(x, M1, M0, .45, .3, **b), "chance 0.55": lambda x, y: Q.bayes(x, M1, M0, .55, .4, **b), "chance 0.65": lambda x, y: Q.bayes(x, M1, M0, .65, .5, **b), "three levels": lambda x, y: Q.level3(x, M1, M0, .2, .1, 2., .45), "chance 0.55, ranks alone": lambda x, y: zonly(x, y, .55, .4), "chance 0.55, money + ranks": lambda x, y: bayes2(x, y, .55, .4), "chance 0.65, money + ranks": lambda x, y: bayes2(x, y, .65, .5)}
starts = np.arange(0, T - 365, 7); deaths = np.arange(180, T - 385, 7); rows = []
al = np.zeros((len(starts), T), np.float32); al_z = np.zeros((len(starts), T))
for i, s in enumerate(starts): al[i, :T - s] = r[s:]; al_z[i, :T - s] = zic[s:]; al[i, T - s:] = .02 + 0 * al[i, T - s:]; al_z[i, T - s:] = sz * 2       # after the last real day: a filler that never stops, cut off below
def build(A, Az):
    x, y = np.repeat(r[None], len(deaths) * 24, 0), np.repeat(zic[None], len(deaths) * 24, 0)
    for j, d in enumerate(deaths): x[j * 24:j * 24 + 24, d:] = A[:, d:]; y[j * 24:j * 24 + 24, d:] = Az[:, d:]
    return x, y
def money(on, A):
    w, l = [], []
    for j, d in enumerate(deaths):
        for k in range(24): o = ~on[j * 24 + k, d:]; n = int(np.argmax(o)) if o.any() else T - d; w.append(n if o.any() else 9999); l.append(100 * A[k, d:d + min(n, 730)].sum())
    return np.array(w), np.array(l)
full, half = build(DD, ZD), build(HH, ZH)
for nm, f in RU.items():
    on = f(al, al_z); q = [~on[i, :T - s] for i, s in enumerate(starts)]; ever1 = np.mean([v[:365].any() for v in q]); share = np.concatenate(q).mean(); one = ~f(r[None], zic[None])[0]
    w, l = money(f(*full), DD); w2, l2 = money(f(*half), HH); rows.append([nm, round(100 * ever1), round(100 * share, 1), int(one.sum()), int(np.median(w)), int(np.percentile(w, 90)), round(np.median(l), 1), round(np.percentile(l, 5), 1), int(np.median(w2)), round(100 * np.mean(w2 <= 365))])
t = pd.DataFrame(rows, columns=["rule", "live_stopped_1y_pct", "live_days_out_pct", "days_out_from_2022", "dead_days", "dead_days_p90", "lost_pct", "lost_bad", "half_days", "half_seen_1y_pct"]).replace(9999, "never"); print(len(starts), "starts", len(deaths), "death days x 24"); print(t.to_string(index=False)); t.to_csv(D / "s2.csv", index=False); log([["s2 real days", a.rule, a.dead_days, f"live out {a.live_days_out_pct}%"] for a in t.itertuples()])
P = Q.chance(r[None], M1, M0, **b)[0]; q = pd.Series(P, dd); print("chance dead, real book, quarter ends", q.resample("QE").last().round(2).to_dict().values(), "highest", round(q.max(), 2), q.idxmax().date(), "30 Nov", round(q["2026-11-30"], 3), "21 Dec", round(q.iloc[-1], 3))

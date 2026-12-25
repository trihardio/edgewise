"""Flow Book on planned paths: which rule, at which setting. 5 years, blocks of 21 days of its own days (alive: real days; dead: the same days with a shuffled signal), mean set to plan (16.7%) or to minus its costs. A death on a random day, at a yearly rate; no return of the edge.
Value = points a year against always holding, from p0.py of flow_backup at 2x coins: 7.6 between a live and a dead book held, 5.0 between a dead book held and its money spread over the rest, so 2.6 for a live book not held; every switch costs .15% x 40% of the account."""
from c import *; import rules as Q
N, T, B = 3000, 1825, 21; R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet"); z = np.load(D / "e1.npz", allow_pickle=True); di = pd.DatetimeIndex(z["days"]); m = di >= "2022"; X = z["real"][m]; DD = np.stack([z[f"dead{k}"][m][:, 0] for k in range(24)]); HH = np.stack([z[f"half{k}"][m][:, 0] for k in range(24)])
x = X[:, 0] - X[:, 0].mean(); DD = DD - DD.mean(1, keepdims=True); HH = HH - HH.mean(1, keepdims=True); M1, M0 = .167 / 365, -.05 / 365; zic = X[:, 7]
def paths(rate, seed, half=False, m1=M1, m0=M0):
    g = np.random.default_rng(seed); s = g.integers(0, len(x), (N, T // B + 1)); i = (s[:, :, None] + np.arange(B)).reshape(N, -1)[:, :T] % len(x); k = g.integers(0, 24, N)[:, None]; die = g.exponential(365 / rate, N) if rate else np.full(N, 1e9); al = np.arange(T)[None] < die[:, None]; return np.where(al, x[i] + m1, (HH if half else DD)[k, i] + (m0 + (m1 - m0) / 2 if half else m0)).astype(np.float32), al, die
RATES = (0., .1, .2, .3); 
def value(on, al, half=False): sw = (on[:, 1:] != on[:, :-1]).mean() * 365 * .06; e = al + (0 if not half else .5 * ~al); return float((~on * (5. - 7.6 * e)).mean()) - sw
def acts(on, al, die):
    k = np.flatnonzero(die < T - 365); w = []
    for i in k: d = int(die[i]); a = ~on[i, d:]; w.append(int(np.argmax(a)) if a.any() else T - d)
    return np.median(w), np.mean(np.array(w) > 365)
if __name__ == "__main__":
    V = [("never", None, {})] + [("fall", Q.fall, dict(k=k, back=b)) for k in (.75, 1., 1.25, 1.5, 2.) for b in (.5, .9)] + [("roll", Q.roll, dict(L=L, out=o, back=o + b)) for L in (90, 180, 365, 730) for o in (-1.5, -1., -.5, 0., .25) for b in (.25, .75)] + [("cost ratio", Q.ratio, dict(L=L, x=v)) for L in (180, 365, 730) for v in (.5, 1., 2.)] \
      + [("cusum", Q.cusum, dict(h=h, hb=hb)) for h in (1., 1.5, 2., 2.5, 3., 4.) for hb in (.25, .75, 1.5)] + [("bayes", Q.bayes, dict(die=d, revive=rv, out=o, back=o - g)) for d in (.05, .1, .2) for rv in (.05, .2) for o in (.35, .45, .55, .65, .75, .85) for g in (.05, .15)] + [("level3", Q.level3, dict(die=d, out=o)) for d in (.1, .2) for o in (.3, .45, .6, .75)]
    PP = {r: paths(r, 5) for r in RATES}; S = {r: Q.swing(PP[r][0]) for r in RATES}; PH = paths(.2, 5, True); rows = []; days = {}
    for nm, f, k in V:
        o = {}
        for r in RATES:
            p, al, die = PP[r]; kk = dict(k, s=S[r]) if f in (Q.cusum, Q.bayes, Q.level3) else k; on = np.ones(p.shape, bool) if f is None else f(p, M1, M0, **kk); o[r] = value(on, al)
            if r == 0: out_time = 100 * (~on).mean(); y1 = 100 * (~on[:, :365]).any(1).mean(); y5 = 100 * (~on).any(1).mean()
            if r == .2: act, late = acts(on, al, die)
        p, al, die = PH; on = np.ones(p.shape, bool) if f is None else f(p, M1, M0, **k); rows.append([nm, str(k).replace(",", ";"), *[round(o[r], 2) for r in RATES], round(value(on, al, True), 2), round(y1), round(y5), round(out_time), act, round(100 * late)])
    C = ["rule", "setting", "v0", "v10", "v20", "v30", "half20", "false_1y", "false_5y", "live_time_out", "days_to_act", "over_a_year"]; t = pd.DataFrame(rows, columns=C); t["score"] = t[["v0", "v10", "v20", "v30"]].mean(axis=1); t.to_csv(D / "s1.csv", index=False); print(t.sort_values("score", ascending=False).groupby("rule", sort=False).head(3).to_string(index=False), "\n", len(t), "settings"); log([["s1 planned paths", a.rule + a.setting, a.score, f"v20 {a.v20}"] for a in t.itertuples()])

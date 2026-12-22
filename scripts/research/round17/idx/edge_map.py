"""Edge map: quintile mean excess over the equal-weight tier and rank IC, bought at the close AFTER the signal close.
t = across calendar-quarter means. Design only (2005-2019), odd and even quarters apart."""
from lib import *

m = load(); f = feats(m)
Cf, idx = m["Cf"], m["Cf"].index
step = 5
days = np.where(idx >= "2005-01-01")[0][::step]
rows, byyear = [], {}
q = idx.to_period("Q")
for tier in ("liq", "mid"):
    U = m[tier].to_numpy()
    for h in (1, 5, 20, 60):
        fw = (Cf.shift(-1 - h) / Cf.shift(-1) - 1).to_numpy()
        dd = days[days + 1 + h < len(idx)]
        for name, F in f.items():
            F = F.to_numpy(); rec = []
            for d in dd:
                ok = U[d] & np.isfinite(F[d]) & np.isfinite(fw[d])
                n = ok.sum()
                if n < 15: continue
                x, y = F[d][ok], fw[d][ok]
                rk = pd.Series(x).rank(method="average").to_numpy() / n
                yr = pd.Series(y).rank().to_numpy()
                ic = np.corrcoef(rk, yr)[0, 1] if rk.std() > 0 else np.nan
                k = max(3, n // 5); o = np.argsort(rk, kind="stable")
                rec.append((d, ic, y[o[-k:]].mean() - y.mean(), y[o[:k]].mean() - y.mean(), y.mean()))
            r = pd.DataFrame(rec, columns=["d", "ic", "hi", "lo", "u"]); r["q"] = q[r.d]; o = odd(idx[r.d])
            row = dict(tier=tier, h=h, f=name)
            for tag, s in (("o", o), ("e", ~o)):
                g = r[s].groupby("q")[["ic", "hi", "lo"]].mean()
                t = g.mean() / (g.std() / np.sqrt(len(g)))
                row |= {f"ic_{tag}": g.ic.mean(), f"hi_{tag}": 100 * r[s].hi.mean(), f"thi_{tag}": t.hi, f"lo_{tag}": 100 * r[s].lo.mean(), f"tlo_{tag}": t.lo}
            row["u"] = 100 * r.u.mean(); rows.append(row)
            byyear[(tier, h, name)] = 100 * r.groupby(idx[r.d].year)[["hi", "lo"]].mean()
T = pd.DataFrame(rows); T.to_csv("out/edge_map.csv", index=False)
pd.concat(byyear, names=["tier", "h", "f", "y"]).to_csv("out/edge_map_year.csv")

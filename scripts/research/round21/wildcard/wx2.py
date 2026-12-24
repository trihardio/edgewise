"""Weather: does the official forecast, the forecast's change, or yesterday's miss add anything to the quote? Walk-forward logit, 60 days to learn."""
from wxlib import *
import logit
q = pd.read_parquet(D / "data/wxq.parquet"); lg = lambda x: np.log(x.clip(.01, .99) / (1 - x.clip(.01, .99))); q["pm"] = lg(q.mid); q["lp"] = lg(q.P); print("city-days", len(q.groupby(["city", "d"]).size()))
a = actual(); q = q[(q.ask - q.bid < .3)]; imp = q.assign(c=lambda z: np.where(np.isinf(z.lo), z.hi - 1, np.where(np.isinf(z.hi), z.lo + 1, (z.lo + z.hi) / 2)), w=lambda z: z.mid); imp["cw"] = imp.c * imp.w; g = imp.groupby(["city", "d", "h"])[["cw", "w"]].sum(); imp = (g.cw / g.w).rename("imp").reset_index().merge(a, on=["city", "d"]).sort_values(["h", "d"]); imp["miss"] = imp.act - imp.imp; g = imp.groupby(["city", "h"]); imp["m1"] = g.miss.shift(1); imp["ch"] = imp.imp - g.act.shift(1)
print("quotes' miss against yesterday's miss, today's implied change: corr", imp[["miss", "m1", "ch"]].corr().miss.round(3).to_dict()); q = q.merge(imp[["city", "d", "h", "m1", "ch", "imp"]], on=["city", "d", "h"]); c = np.where(np.isinf(q.lo), q.hi - 1, np.where(np.isinf(q.hi), q.lo + 1, (q.lo + q.hi) / 2)); q["side"] = np.sign(c - q.imp); q["zm"] = q.m1.clip(-4, 4) * q.side * q.mid * (1 - q.mid); q["zc"] = q.ch.clip(-15, 15) / 5 * q.side * q.mid * (1 - q.mid); q["dist"] = (c - q.imp).abs().clip(0, 8) / 4
for h in (9, 12, 14, 16, 18, 20, 22):
    z = q[(q.h == h) & (q.ask < 1) & (q.bid > 0) & (q.ask - q.bid < .1)].dropna(subset=["zm", "zc"]); days = np.sort(z.d.unique())
    for nm, cols in (("quote", ["pm"]), ("+forecast", ["pm", "lp"]), ("+miss, change", ["pm", "lp", "zm", "zc", "dist"])):
        P = pd.Series(np.nan, z.index)
        for i in range(60, len(days), 10): tr = z[z.d < days[i]]; te = z[z.d.isin(days[i:i + 10])]; b = logit.fit(tr[cols], tr.yes); P[te.index] = logit.prob(b, te[cols])
        w = z[P.notna()]; p = P.dropna(); L = lambda x: -(w.yes * np.log(x) + (1 - w.yes) * np.log(1 - x)).mean(); o = [f"{h:2d}h {nm:14s} loss {L(p.clip(.003, .997)):.4f} quote {L(w.mid.clip(.003, .997)):.4f} w {b.round(2)}"]
        for ed in (.02, .05):
            y = w[p - w.ask - fee(w.ask) > ed]; k = w[w.bid - p - fee(w.bid) > ed]; pl = pd.concat([y.yes - y.ask - fee(y.ask), k.bid - k.yes - fee(k.bid)]); s = pl.groupby(pd.concat([y.d, k.d])).sum(); o.append(f"{ed}: {len(pl)} {100 * pl.mean():+.1f}c t{s.mean() / s.std() * len(s) ** .5:+.1f}" if len(s) > 5 else "-")
        print(" | ".join(o))

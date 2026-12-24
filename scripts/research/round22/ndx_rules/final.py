"""Notice Night, final form: rolling chain, luck checks, costs, returns file."""
from night import *
from wts import *
from picks import legsof
V = {(tr, k, dec): (tr, k, dec) for tr in TR for k in (1, 2, 3) for dec in (0, 1)}
def nights2(tr, k, dec, hedge=True, mult=1, exit_="open"):
    x = nights(tr, k, dec, hedge).copy(); x["r"] -= (mult - 1) * (C + (CH if hedge else 0)); return x
def chain(hedge=True, mult=1, y0=2015):
    W = {v: nights2(*v, hedge=True) for v in V}; S = {v: nights2(*v, hedge=hedge, mult=mult) for v in V}; o = []
    for w in (W, S):
        for v in w: w[v]["y"] = w[v].d.str[:4].astype(int)
    for y in range(y0, 2027):
        t = lambda v: (lambda q: q.r.mean() / q.r.std() * len(q) ** .5 if len(q) > 5 else -9)(W[v][W[v].y < y]); b = max(V, key=t); o.append(S[b][S[b].y == y].assign(v=f"{b[0]}, first {b[1]}{', December' if b[2] else ''}"))
    return pd.concat(o)
def s_(r): return f"{len(r)} nights {100*r.mean():+.2f}% t{r.mean()/r.std()*len(r)**.5:.1f} up {100*(r>0).mean():.0f}% avg loss {100*r[r<0].mean():.2f}% worst {100*r.min():.1f}% | a year {100*((1+r).prod()**(1/12)-1):+.2f}%"
c = chain(); print("\nFINAL rolling, hedged", s_(c.r)); by = c.groupby("y").r.apply(lambda r: (1 + r).prod() - 1); print("by year", (100 * by).round(1).to_dict()); print("without the best year", f"{100*by.drop(by.idxmax()).mean():+.2f}% a year;", "without the best 3 nights", s_(c.r.sort_values()[:-3])); print("costs doubled", s_(chain(mult=2).r)); print("costs tripled", s_(chain(mult=3).r)); print("not hedged", s_(chain(hedge=False).r))
print("choices", c.groupby("y").v.first().to_dict())
# daily file: bills every day, the night's result on the first session after the notice
a = ix("2015-01-01"); ret = np.nan_to_num(bil[a:]).astype("f8"); dd = [str(d)[:10] for d in days[a:]]; pos = {d: i for i, d in enumerate(dd)}
for d, r in zip(c.d, c.r): ret[pos[d]] += r
pd.DataFrame({"date": dd, "ret": ret}).to_csv(H / "returns_notice_night.csv", index=False); s = pd.Series(ret, index=pd.to_datetime(dd)); n = len(s) / 252; eq = (1 + s).cumprod(); ex_ = s - np.nan_to_num(bil[a:]); act = ex_[ex_ != 0]
print("BOOK with bills", f"{100*(eq.iloc[-1]**(1/n)-1):.2f}% a year, bills {100*((1+np.nan_to_num(bil[a:])).prod()**(1/n)-1):.2f}%, Sharpe over bills {ex_.mean()/ex_.std()*252**.5:.2f}, worst fall {100*(1-eq/eq.cummax()).max():.1f}%, months green {100*(s.resample('ME').apply(lambda x:(1+x).prod()-1)>0).mean():.0f}%, traded nights green {100*(act>0).mean():.0f}%, traded weeks {len(act)}, days in the file {len(s)} {dd[0]} {dd[-1]}")
# luck: the same stocks on other nights of the same month, same count, 5,000 times
f1 = f[(f["rank"] == 1) & (f.d >= "2014-12")]; bag = np.array([N[i][h] - on[s0 + 1 + h] - C - CH for i, s0, hh in zip(f1.index, f1.s, f1.h) for h in range(1, 20) if h != hh and s0 + 1 + h < T]); rng = np.random.default_rng(22); dr = np.array([rng.choice(bag, len(c)).mean() for _ in range(5000)]); print("LUCK other nights of the first in line, after costs", f"mean {100*bag.mean():+.2f}%, 99th {100*np.quantile(dr,.99):+.2f}%, share beating ours {(dr >= c.r.mean()).mean():.4f}")
# the line without any hand fix (first version, line.py): first by value among Nasdaq names outside
o = []
for s0 in [x for x in me if "2014-12" <= str(days[x]) < "2026-04-30"]:
    h = secfri(s0); i, m = line(s0, 3); d = str(days[s0 + 1 + h])[:10]
    if d[5:7] == "12": continue
    l = legsof(YS[i[0]] or last[i[0]], int(i[0]), s0 + 1, s0 + 2 + h); o.append((d, s0 in TR["under 10 bp twice"], l[0][h] - on[s0 + 1 + h] if l else np.nan))
o = pd.DataFrame(o, columns=["d", "flag", "r"]).dropna(); print("NO HAND FIXES before costs: every month", s_(o.r), "|| flagged", s_(o[o.flag].r)); x = f1[(f1.d < "2026-04-30") & (f1.d1.str[5:7] != "12")]; print("with fixes, same months, before costs", s_(x.night.dropna()), "|| flagged", s_(x[x.flag].night))

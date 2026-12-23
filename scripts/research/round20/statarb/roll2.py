from core import *
from grid import st, yrs
V = pd.read_parquet(D/"net_versions.parquet"); X = V.to_numpy(float); names = list(V); Lw = pd.read_parquet(D/"net_lows.parquet").to_numpy(); s0 = 60
sr = lambda x: x.mean(0)/np.maximum(x.std(0), 1e-9)*365**.5
print("all versions: Sharpe 2021-26 min/median/max", np.round(np.quantile(sr(X[DYR >= 2021]), [0, .5, 1]), 2), "yearly return min/median/max", np.round(np.quantile(((1+X[DYR >= 2021]).prod(0)**(365/(DYR >= 2021).sum())-1)*100, [0, .5, 1]), 1))
def chain(rule, a=2021):
    out = np.zeros(ND); pk = {}
    for y in range(a, 2027):
        tr = (DYR < y) & (np.arange(ND) >= s0); S = rule(X[tr]); j = np.argsort(-S)[:1] if rule.__name__ != "top20" else np.argsort(-S)[:20]; out[DYR == y] = X[DYR == y][:, j].mean(1); pk[y] = names[j[0]]
    return out, pk
def sharpe(x): return sr(x)
def growth(x): return np.log1p(x).sum(0)
def top20(x): return sr(x)
def calmar(x): eq = np.cumprod(1+x, 0); dd = (1-eq/np.maximum.accumulate(eq, 0)).max(0); return np.log(eq[-1])/np.maximum(dd, .02)
for r in (sharpe, growth, calmar, top20):
    for a in (2021, 2022):
        d, pk = chain(r, a); x = d[DYR >= a]; c, s, dd = st(x); by = {y: (np.prod(1+d[DYR == y])-1) for y in range(a, 2027)}; b = max(by, key=by.get); z = d[(DYR >= a) & (DYR != b)]; print(f"{r.__name__:7s} from {a}: {c:5.1f}% SR {s:.2f} dd {dd:.1f} | {yrs(d, a)} | without {b}: {st(z)[0]:.1f}%")
        if a == 2021: print("   ", {y: p for y, p in pk.items()})

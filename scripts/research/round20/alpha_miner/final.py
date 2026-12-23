"""The account: average of all bags, trade a coin only when it is more than 0.2% of equity off target, and then to the edge of that band. All checks in one place. final.py kind name"""
from ens import *
import band as B
kind, name = sys.argv[1:3]; P = Panel(end="2026-12-22", R=10, seed=99); fs, M = load(kind, P); a0 = P.idx.searchsorted(pd.Timestamp("2022-01-01")) - 1; f0 = P.idx.searchsorted(pd.Timestamp("2026-12-01")); M = M / np.abs(M).sum(1)[a0:f0].mean(); E = "2026-11-30"
B.P, B.R, B.Nt = P, np.array(np.load(P.D / "ret.npy", mmap_mode="r")[:, :P.T]).T, P.net.T; b = .002
x, tu = B.band(M, b, start=a0); y = x["2022":E]; log(f"final {kind}", f"{name} turn{tu:.2f}", y)
for nm, k, lag in (("free", 0, 0), ("2x cost", 2, 0), ("3x cost", 3, 0), ("one day late", 1, 1)): log(f"final {kind}", f"{name} {nm}", B.band(M, b, k=k, lag=lag, start=a0)[0][:E])
x.loc["2022":].rename("ret").rename_axis("date").to_csv(ME / f"returns_{name}.csv")
q = y.resample("YE").sum(); best = q.idxmax().year; s = stat(y[y.index.year != best]); wk = (1 + y).resample("W").prod() - 1; m = (1 + y).resample("ME").prod() - 1; print("without", best, {k: round(float(v), 2) for k, v in s.items()}, "| weekly t", round(wk.mean() / wk.std() * len(wk)**.5, 2), len(wk), "weeks | months up", (m > 0).mean().round(2), "worst", m.min().round(3), "| days up", (y > 0).mean().round(3))
rn = [stat(P.null_pnl(M, r)["2022":E]) for r in range(10)]; rb = []
for r in range(10):                                                    # same book and trading, names swapped: random coins, same gross, same turnover
    Q = np.zeros_like(M); bl = np.arange(P.T) // 91
    for t in range(P.T): pm = P.perm[r, bl[t]]; ok = (pm >= 0) & P.u[pm, t]; Q[t, pm[ok]] = M[t, ok]
    rb.append(stat(B.band(Q, b, start=a0)[0]["2022":E]))
print("random coins, same trading: sharpe mean", np.mean([a["sr"] for a in rb]).round(2), "max", np.max([a["sr"] for a in rb]).round(2), "cagr mean", np.mean([a["cagr"] for a in rb]).round(1))
D = x["2026-12-01":]; print("December 2026:", round(((1 + D).prod() - 1) * 100, 2), "%,", len(D), "days")
g = np.random.default_rng(3); v = y.to_numpy(); nb = len(v) // 20 + 1
for L_ in (1, 2, 3, 4): z = L_ * y - (L_ - 1) * 0; s = stat(z); half = np.mean([(np.cumprod(1 + L_ * v[(g.integers(0, len(v) - 20, nb)[:, None] + np.arange(20)).ravel()]).min() < .5) for _ in range(2000)]); print(f"{L_}x: cagr {s['cagr']:.0f} dd {s['dd']:.0f} vol {s['vol']:.0f} chance of ever being down half in five years {half:.3f} |", years(z))
R19 = ME.parents[1] / "round19"; A = {}
for k, f in {"flow_machine": "flowbook/returns_flow_machine.csv", "flow_v2": "flowbook/returns_flow_v2.csv", "ml_avg": "ml_crypto/returns_ml_average_gross1.csv", "picker": "ml_crypto/returns_ml_picker_average_gross1.csv"}.items(): d = pd.read_csv(R19 / f); A[k] = pd.Series(d.iloc[:, 1].to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True).dt.tz_localize(None))
A = pd.DataFrame(A)[y.index[0]:E].fillna(0); w = lambda s: (1 + s).resample("W").prod() - 1; Aw = A.apply(w); Yw = w(y); print("weekly correlation", Aw.corrwith(Yw).round(2).to_dict())
for ks in (["flow_machine", "ml_avg"], list(A)):
    X = np.column_stack([np.ones(len(Yw)), Aw[ks]]); c, *_ = np.linalg.lstsq(X, Yw, rcond=None); e = Yw - X[:, 1:] @ c[1:]; print("weekly alpha after", ks, round(e.mean() * 5200, 1), "% a year, t", round(e.mean() / e.std() * len(e)**.5, 2))
z = A / A.std(); mix = lambda d: d.mean(axis=1).pipe(lambda s: s.mean() / s.std() * 365**.5); print("equal-risk mix of the four books: sharpe", round(mix(z), 2), "with this one", round(mix(z.assign(n=y / y.std())), 2))

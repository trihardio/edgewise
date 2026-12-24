"""Crypto: what each way of trading the shared account saves, against every book paying its own way. Equal money in every book that exists that day (as on paper). c1_policies.py [perp|all]"""
from engine import *
import itertools, pickle
kind = sys.argv[1] if len(sys.argv) > 1 else "perp"; BK = PERP if kind == "perp" else ["flow_v2", "flow_machine", "ml_book", "picker", "miner"] + EB
RT = pd.DataFrame({b: ret(b) for b in BK}); live = RT.notna().astype(float); A = live.div(live.sum(axis=1), axis=0)                  # share of the account in each book, by day
SEP, QS, G, NETP = pd.DataFrame(0., DAYS, BK), np.zeros((T, N)), np.zeros(T), np.zeros((T, N), np.float32)
for b in BK:
    Q, _ = trades(b); a = np.repeat(A[b].to_numpy(), 6)[:, None]; SEP[b] = pd.Series((np.abs(Q) @ SIDE).reshape(ND, 6).sum(1), DAYS); QS += a * Q; H = positions(Q) * a; G += np.abs(H).sum(1); NETP += H.astype(np.float32); del H, Q
base = (RT.fillna(0) * A).sum(axis=1); sep = (SEP * A).sum(axis=1); np.savez(D / f"net_{kind}.npz", Q=QS.astype(np.float32)); Y = lambda s: 100 * s.sum() / len(s) * 365  # noqa: E731
print("books", len(BK), "| cost paid one by one", round(Y(sep), 2), "%/yr of the account | gross exposure added up", round(G.mean(), 2), "after netting", round(np.abs(NETP).sum(1).mean(), 2)); line("separate accounts (as now)", base)
OUT = {"separate": base}; log = []
def go(nm, **k):
    c, s, tu = shared(QS, **k); x = base + sep - c - s; OUT[nm] = x; st = line(nm, x); log.append(dict(name=f"{kind} {nm}", **{q: round(v, 3) for q, v in st.items()}, years=yrs(x)))
    print(f"      cost {Y(c):5.2f}, moves of the rest not held {Y(-s):+5.2f}, saved in all {Y(x - base):+5.2f}%/yr, turnover a day {tu.mean():.3f} | saved by year {' '.join(f'{y % 100}:{100 * v:+.2f}' for y, v in (x - base).groupby(DAYS.year).sum().items())}", flush=True)
go("netted, no other change")
for b, to in itertools.product((.0001, .0002, .0005, .001, .002), ("full", "edge")): go(f"band {b} {to}", band=b, to=to)
for f in (.5, .25, .1): go(f"a share {f} of the rest each day", frac=f, every=6)
for e in (3, 7): go(f"every {e} days", every=6 * e)
for h in range(1, 6): go(f"all trades at {4 * h:02d}:00", every=6, off=h)
if (D / "maker4.npz").exists():
    go("resting 4h, then market", how="rest"); go("band .0005 full + resting", band=.0005, how="rest"); go("band .0002 edge + resting", band=.0002, to="edge", how="rest")
    for p in (1, 2, 5, 11): go(f"resting up to {4 * (p + 1)}h", how="patient", patience=p)
    for b, p in itertools.product((.0001, .0002, .0005), (2, 5)): go(f"band {b} edge + resting up to {4 * (p + 1)}h", band=b, to="edge", how="patient", patience=p)
pd.DataFrame(OUT).to_parquet(D / f"pol_{kind}.parquet"); pd.DataFrame(log).to_csv(D / f"trials_{kind}.csv", index=False); SEP.to_parquet(D / f"sep_{kind}.parquet"); A.to_parquet(D / f"share_{kind}.parquet")

"""Look at the parts: files, days, and how much of each part lies outside round 22's ever-in-the-top-100 panel."""
from base import *
RD = D.parents[1]; J = set(C)
def show(nm, W, dd, cc):
    W = np.asarray(W); dd = pd.DatetimeIndex(np.asarray(dd).astype(str)); cc = [str(x).split(":")[-1] for x in cc]; inn = np.array([x in J for x in cc]); g = np.abs(W); y = dd.year
    print(nm, W.shape, dd[0].date(), dd[-1].date(), "last with a position", dd[np.flatnonzero(g.sum(1))[-1]].date(), "gross", round(float(g[g.sum(1) > 0].sum(1).mean()), 2), "| share outside the panel, longs/shorts by year", {int(q): (round(float(W.clip(0)[y == q][:, ~inn].sum() / max(W.clip(0)[y == q].sum(), 1e-9)), 2), round(float(W.clip(max=0)[y == q][:, ~inn].sum() / min(W.clip(max=0)[y == q].sum(), -1e-9)), 2)) for q in range(2022, 2027)}, flush=True)
z = np.load(D.parent / "flow_backup/data/gate.npz"); show("gate 100", z["W_J_100"], z["idx"], z["cols"]); show("gate 101", z["W_J_101"], z["idx"], z["cols"])
z = np.load(D.parent / "flow_backup/data/nonflow.npz"); show("facts", z["raw"], z["days"], z["cols"])
z = np.load(RD / "round22/coin_books_2/data/miner.npz", allow_pickle=True); show("miner", z["P"], z["days"].astype("datetime64[D]"), z["cols"])
z = np.load(RD / "round22/coin_books_2/data/picker.npz", allow_pickle=True); print({q: z[q].shape for q in z.files}); p = np.load(RD / "round22/coin_books_2/data/panel.npz", allow_pickle=True); print({q: p[q].shape for q in p.files}, str(p["days"][0]), str(p["days"][-1]), p["cols"][:3]); show("picker av", z["av"], p["days"].astype("datetime64[D]"), p["cols"])
R = RD / "round19/review_ml_crypto/data"
for f in ("P_AVERAGE", "F_average", "names"): q = np.load(R / f"{f}.npy", allow_pickle=True, mmap_mode=None); print(f, q.shape, q.dtype, str(q.ravel()[:3])[:80])
for f in ("W_my", "W_strict"): q = np.load(RD / f"round22/review_crypto_new/data/{f}.npy"); print(f, q.shape)
q = np.load(RD / "round22/review_crypto_new/data/panel.npz", allow_pickle=True); print({a: q[a].shape for a in q.files})

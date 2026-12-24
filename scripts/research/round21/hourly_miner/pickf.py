"""pickf.py kind seed null: the FAST score. Same picking as pick.py but only formulas held up to 24 hours and no cost penalty: too quick to pay for itself, meant to choose the hour of trades another book makes anyway. -> data/fast_<kind>_<seed>_<null>/<year>.npy"""
from pick import *
kind = sys.argv[1]; seed, null = map(int, sys.argv[2:4]); F, G, C = load(kind, seed, null, 0, 99999); q = np.array([f[3] <= 24 for f in F]); F = [f for f, a in zip(F, q) if a]; G, C = G.loc[:, q], C.loc[:, q]; G.columns = C.columns = range(q.sum()); out = D / f"fast_{kind}_{seed}_{null}"; out.mkdir(exist_ok=True)
for Y in range(2021, 2027):
    w, sel = choose(G, C, pd.Timestamp(f"{Y}-01-01"), 0.); A = Chunk(Y, null=null and null * 100 + Y, dec=True).books(F, w[None])[0]; A /= np.abs(A).sum(1).mean() + 1e-12; np.save(out / f"{Y}.npy", (A * 100).astype(np.float16)); g = (G[G.index.year == Y] @ w); cc = C[C.index.year == Y] @ np.abs(w)
    print(Y, "fast picks", len(sel), f"gross Sharpe next year {g.mean() / g.std() * 52 ** .5:.2f}, gross {g.sum() / cc.sum():.2f} per 1.00 of cost (not netted)", txt(F[sel[0]]), flush=True)

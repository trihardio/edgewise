"""score.py seed n kind null years...  daily gross and cost of n random formulas for each year chunk -> data/s_<kind>_<seed>_<null>/<year>.npz. kind: all | new (no flow, funding, premium; neutral to them) | neu (every fact, neutral to 7-day taker share, 3-day funding, 7-day premium) | wk (every fact, held 2 to 10 days)"""
from hm import *
FLOW = ("tk", "sf", "tkus", "tkas_", "tkfn", "tkup", "tkdn", "t7", "fu", "pr")
def formulas(kind, seed, n): return Grammar(seed, skip=FLOW, neutral=True).many(n) if kind == "new" else Grammar(seed, H=(48, 72, 120, 168, 240)).many(n) if kind == "wk" else Grammar(seed, neutral=kind == "neu").many(n)
if __name__ == "__main__":
    seed, n, kind, null = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]); F = formulas(kind, seed, n); out = D / f"s_{kind}_{seed}_{null}"; out.mkdir(exist_ok=True); pickle.dump(F, open(out / "F.pkl", "wb"))
    for Y in map(int, sys.argv[5:]):
        if (out / f"{Y}.npz").exists(): continue
        t = time.time(); c = Chunk(Y, null=null and null * 100 + Y); G, C = c.score(F); np.savez(out / f"tmp{Y}.npz", G=G, C=C, days=c.days.to_numpy()); os.replace(out / f"tmp{Y}.npz", out / f"{Y}.npz")
        print(kind, seed, null, Y, "seconds", round(time.time() - t), "median gross/yr", round(float(np.median(G.sum(1))), 3), "cost", round(float(np.median(C.sum(1))), 3), flush=True)

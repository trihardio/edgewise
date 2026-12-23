"""The last choice made honest: smoothing and band also picked each January on the years already traded (2022 starts on plain five-day smoothing, the first setting tried). Switching cost ignored: the targets are the same book. nest.py kind"""
from ens import *
import band as B
kind = sys.argv[1]; P = Panel(end="2026-12-22"); fs, M = load(kind, P); a0 = P.idx.searchsorted(pd.Timestamp("2022-01-01")) - 1; f0 = P.idx.searchsorted(pd.Timestamp("2026-12-01")); M = M / np.abs(M).sum(1)[a0:f0].mean(); B.P, B.R, B.Nt = P, np.array(np.load(P.D / "ret.npy", mmap_mode="r")[:, :P.T]).T, P.net.T
for k in (1, 2):
    V = {f"slow{sp} band0": B.band(slow(M, sp), 0, k=k, start=a0)[0] for sp in (5, 15)} | {f"slow{sp} band{b} {to}": B.band(slow(M, sp), b, to, k=k, start=a0)[0] for sp in (1, 5) for b in (.001, .002, .004) for to in ("edge", "full")}; V = pd.DataFrame(V)["2022":]; out, ch = [V["slow5 band0"]["2022"]], ["slow5 band0"]
    for y in range(2023, 2027): h = V[:f"{y - 1}"]; c = (h.mean() / h.std()).idxmax(); ch.append(c); out.append(V[c][f"{y}"])
    x = pd.concat(out); log(f"nest {kind}", f"{kind} rolling choice {k}x cost", x[:"2026-11-30"]); print(ch, "median setting", round(float((V[:"2026-11-30"].mean() / V[:"2026-11-30"].std() * 365**.5).median()), 2), "December", round(((1 + x["2026-12-01":]).prod() - 1) * 100, 2))
    if k == 1: x.rename("ret").rename_axis("date").to_csv(ME / f"returns_miner_{kind}.csv")

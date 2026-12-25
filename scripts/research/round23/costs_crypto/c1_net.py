"""Several books in one account, all traded at 04:00 UTC: apart as they trade now, apart with the gap, netted, netted with the gap on the sum. Shares are equal risk and fixed. Same prices, same simulator."""
from hours import *
def join(BS, sh):
    cols = sorted(set().union(*[B["cols"] for B in BS])); a, z = max(B["d"][0] for B in BS), min(B["d"][-1] for B in BS); d = pd.date_range(a, z); n, m = len(d), len(cols); O = dict(W=np.zeros((n, m)), ret=np.zeros((n, m)), net=np.zeros((n, m)), al=np.zeros((n, m), bool), side=np.zeros(m), d=d, cols=cols, start=max(B["start"] for B in BS))
    for B, w in zip(BS, sh):
        j = [cols.index(c) for c in B["cols"]]; i = B["d"].get_indexer(d); O["W"][:, j] += w * B["W"][i]
        for k in ("ret", "net", "al"): O[k][:, j] = B[k][i]
        O["side"][j] = B["side"]
    return O
if __name__ == "__main__":
    for names in (("flow_list", "lean_two"), ("flow_list", "lean_two", "gate"), ("flow_list", "machine", "ml", "picker", "miner", "lean_two", "gate")):
        BS = [at(load(b), 4) for b in names]; s0 = max(B["start"] for B in BS); v = [st(acct(B, LIVE.get(b, 0.))[0][s0:])["vol"] for b, B in zip(names, BS)]; sh = np.array([1 / x for x in v]); sh /= sh.sum(); O = join(BS, sh); print("\n", names, "shares", sh.round(2), "from", s0, "gross apart", round(sum(w * np.abs(B["W"][B["d"] >= s0]).sum(1).mean() for w, B in zip(sh, BS)), 2), "netted", round(np.abs(O["W"][O["d"] >= s0]).sum(1).mean(), 2)); rows = []; base = {}
        for k in (1., 2.):
            A = {"apart, as now": sum(w * acct(B, LIVE.get(b, 0.), k=k)[0][s0:] for w, b, B in zip(sh, names, BS))}
            for q in (.07, .1, .14): A[f"apart, gap {q}"] = sum(w * acct(B, gap(B, "own", q), "edge", k)[0][s0:] for w, B in zip(sh, BS))
            A["netted, no gap"] = acct(O, 0., k=k)[0]
            for q in (.05, .07, .1, .14, .2): A[f"netted, gap {q}"] = acct(O, gap(O, "own", q), "edge", k)[0]
            for q in (.0001, .0002, .0005): A[f"netted, {q:.2%} x cost"] = acct(O, gap(O, "cost", q), "edge", k)[0]
            for nm, x in A.items(): s = st(x); g = gain(x, A["apart, as now"]); rows.append(dict(form=nm, k=int(k), y=s["y"], sr=s["sr"], dd=s["dd"], gain=g[0], t=g[1]))
        q = pd.DataFrame(rows).pivot(index="form", columns="k").round(2); q = q.loc[list(A)]; q.columns = [f"{a}{b}x" for a, b in q.columns]; print(q.to_string())

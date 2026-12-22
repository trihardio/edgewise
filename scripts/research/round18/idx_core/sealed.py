"""The one read of 2020-01-01 to 2026-12-11. Runs only if FREEZE.md holds this code's hash. `dry`: the same code on 2012-2019."""
from layers import *
import hashlib, json
CODE = hashlib.sha256(b"".join((L18 / n).read_bytes() for n in ("lib18.py", "layers.py", "sealed.py"))).hexdigest()
F = {"base": "base", "F1": "size resmom ramp & cut shock .5", "F2": "size resmom ramp & cut shock .5 & pyr2x1"}


def curve(P, R, a, b, kw, k=1., n=15): return [acct(P, R, a, b, seed=s, k=k, **kw) for s in range(n)]


def line(X):
    S = pd.DataFrame([summ(e, T) for e, T in X]).median().round(2); r = [e.pct_change().fillna(0) for e, _ in X]; S["pf"] = np.median([T.r[T.r > 0].mul(T.rk).sum() / -T.r[T.r <= 0].mul(T.rk).sum() for _, T in X]).round(2)
    nb = []
    for q in r: z = q.copy(); z[z.nlargest(10).index] = 0; nb.append(stats((1 + z).cumprod())["cagr"])
    S["cagr_no_best10"] = round(float(np.median(nb)), 2); Y = pd.DataFrame([100 * ((1 + q).groupby(q.index.year).prod() - 1) for q in r]).median().round(1); return S.to_dict() | {"years": {int(y): v for y, v in Y.items()}}


def report(m, S, E, nshuf=200, extra=True, res=None, hist=None):
    f = feats(m); P = prep(m); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp(S)), idx.searchsorted(pd.Timestamp(E)); out = {}
    if res is not None: g = res.reindex(index=f["resmom"].index, columns=f["resmom"].columns); f["resmom"] = f["resmom"].where(f["resmom"].notna(), g)
    for tier, U in (("1bn", m["liq"] | m["mid"]), ("5bn", m["liq"])):
        RR = rules(m, P, U); c = context(m, f, P, RR); c["U"] = U.to_numpy()
        for r, R in RR.items():
            KW = {n: layer_kw(x, c, P, R, r, None) for n, x in F.items()}
            if hist is not None:                       # percentile against the long history's earlier signals
                h = hist[r]; q = np.array([[np.mean(h[h[:, 0] < idx[t].value, 1] < x) if np.isfinite(x) else .99 for x in c["st"]["resmom"][t]] if R["s"][t].any() else np.full(R["s"].shape[1], .99) for t in range(len(idx))])
                for n in ("F1", "F2"): KW[n]["rs"] = .25 + .75 * q
            for n, kw in KW.items():
                X = curve(P, R, a, b, kw); out[f"{tier} {r} {n}"] = line(X); out[f"{tier} {r} {n} 2x"] = {k: v for k, v in line(curve(P, R, a, b, kw, 2., 9)).items() if k in ("cagr", "sh", "dd", "mr", "pf")}
                if tier == "1bn" and extra:
                    pd.concat([e.rename(i) for i, (e, _) in enumerate(X)], axis=1).to_parquet(L18 / f"out/{TAG}_{r}_{n}.parquet"); X[0][1].assign(sym=[m["C"].columns[j] for j in X[0][1].j], d_in=idx[X[0][1]["in"]]).to_parquet(L18 / f"out/{TAG}_T_{r}_{n}.parquet")
            if tier == "1bn" and extra:
                rng = np.random.default_rng(18); tp = KW["F1"]["rs"]; w = R["s"] & np.isfinite(tp); w[:a - 5] = False; ev = np.asarray(KW["F1"]["cut"]); z1, z2 = [], []
                for q in range(nshuf):
                    x = tp.copy(); x[w] = rng.permutation(tp[w]); z1.append(summ(*acct(P, R, a, b, seed=q, **{**KW["F1"], "rs": x}))["sh"])
                    e2 = ev.copy(); e2[a:b] = np.roll(ev[a:b], rng.integers(120, b - a - 120)); z2.append(summ(*acct(P, R, a, b, seed=q, **{**KW["F1"], "cut": e2}))["sh"])
                out[f"1bn {r} controls"] = {"shuffled sizes p50": round(np.percentile(z1, 50), 2), "p95": round(np.percentile(z1, 95), 2), "placebo shock dates p50": round(np.percentile(z2, 50), 2), "p95 ": round(np.percentile(z2, 95), 2)}
                for n, x in (("size only", "size resmom ramp"), ("cut only", "cut shock .5"), ("pyramid only", "pyr2x1"), ("breadth cut br<.40 half", "cut br.40 .5"), ("heat 5%, first stop", "heat5 init"), ("heat 5%, trail", "heat5 trail")): out[f"1bn {r} {n}"] = {k: v for k, v in line(curve(P, R, a, b, layer_kw(x, c, P, R, r, None), n=9)).items() if k in ("cagr", "sh", "dd", "mr")}
    return out, f, P


TAG = "x"
if __name__ == "__main__":
    if sys.argv[1] == "hash": print(CODE); sys.exit()
    if sys.argv[1] == "dry": TAG = "dry"; out, *_ = report(load(), "2012-01-01", "2020-01-01", 5); (L18 / "out/dry.json").write_text(json.dumps(out, indent=1)); print(len(out), out["1bn v10 base"], out["1bn v10 F1"]); sys.exit()
    assert CODE in (L18 / "FREEZE.md").read_text(), "code changed after the freeze"; assert not (L18 / "out/sealed.json").exists(), "window already read"
    TAG = "sealed"; m = load(sealed=True); out, f, P = report(m, "2020-01-01", "2026-12-12"); (L18 / "out/sealed.json").write_text(json.dumps(out, indent=1))
    U = m["liq"] | m["mid"]; RR = rules(m, P, U); rm = f["resmom"]; hist = {}
    for r, R in RR.items(): t, j = np.where(R["s"]); x = rm.to_numpy(float)[t, j]; k = np.isfinite(x); hist[r] = np.column_stack([m["C"].index[t].to_numpy().astype("datetime64[ns]").astype("int64")[k], x[k]])
    import importlib.util; sp = importlib.util.spec_from_file_location("s17", HERE / "sealed.py"); s17 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s17)
    X = m["X"]; del m, P, RR, f; o, *_ = report(s17.official(False, X), "2022-12-01", "2026-12-12", extra=False, res=rm, hist=hist); (L18 / "out/official.json").write_text(json.dumps(o, indent=1))

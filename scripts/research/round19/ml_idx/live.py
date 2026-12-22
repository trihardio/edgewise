"""Freeze a year's nets and rank today. `live.py fit 2026` trains the 24 nets on labels that ended before 2026 and writes out/nets_2026.npz (needs
scikit-learn from ml_crypto/data/pylib). `live.py rank 2026` needs numpy only: it scores the last session of long.parquet and prints the ranking.
Score = 0.75 x mean day-percentile of the six net groups + 0.25 x day-percentile of 252-session return / 250-session volatility."""
import sys, pathlib
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; GROUPS = (("x20", "x20", 0), ("x60", "x60", 0), ("x120", "x120", 0), ("tr", "tr", 0), ("trm", "tr", 1), ("x60m", "x60", 1))


def forward(z, g, Q):
    """One group: mean of its four nets, relu hidden layers, blanks set to the training mean."""
    A = np.clip(np.nan_to_num((Q - z[f"{g}_mu"]) / z[f"{g}_sd"], nan=0.), -4, 4); out = 0.
    for k in range(4):
        h = A
        for l in range(3): h = h @ z[f"{g}_{k}_w{l}"] + z[f"{g}_{k}_b{l}"]; h = np.maximum(h, 0) if l < 2 else h
        out = out + h[:, 0] / 4
    return out


def score(z, day):
    """day: one session's rows of the facts table. Higher is better."""
    pc = lambda v: pd.Series(np.asarray(v)).rank(pct=True).to_numpy(); return .75 * np.mean([pc(forward(z, g, day[list(z[f"{g}_cols"])].to_numpy(float))) for g, _, _ in GROUPS], axis=0) + .25 * pc(day.smooth)


def fit(Y):
    from model import px, labels; from sklearn.neural_network import MLPRegressor
    p = px(); L = pd.read_parquet(D / "long.parquet"); base = [c for c in L if c not in "ij"]; rk = [c for c in base if not c.startswith("m_") and L[c].max() <= 1.0001]; mk = [c for c in base if c.startswith("m_")]; i = L.i.to_numpy(); a = np.searchsorted(p["idx"].year.to_numpy(), Y); n = pd.Series(1., L.index).groupby(i).transform("sum").to_numpy(); out = {}
    for g, sp, m in GROUPS:
        y, e, how = labels(p, L, sp); s = pd.Series(y); lo = np.clip(np.log1p(s.clip(lower=-.95)), -.5, 1.2); r = y if how == "abs" else (lo - lo.groupby(i).transform("mean")).to_numpy("float32"); k = (e < min(a, len(p["idx"]))) & np.isfinite(r) & (i % 5 == 0) & (n >= 20); cols = rk + (mk if m else []); X = L.loc[k, cols].to_numpy("float32"); mu, sd = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-6; Z = np.clip(np.nan_to_num((X - mu) / sd, nan=0.), -4, 4).astype("float32"); s = r[k].std(); own = 0.; out |= {f"{g}_mu": mu, f"{g}_sd": sd, f"{g}_cols": np.array(cols)}
        for q in range(4):
            net = MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1., batch_size=1024, learning_rate_init=1e-3, max_iter=8, random_state=q).fit(Z, r[k] / s); own = own + net.predict(Z[:500]) / 4; out |= {f"{g}_{q}_w{l}": w.astype("float32") for l, w in enumerate(net.coefs_)} | {f"{g}_{q}_b{l}": w.astype("float32") for l, w in enumerate(net.intercepts_)}
        assert np.allclose(own, forward(out, g, X[:500].astype(float)), atol=1e-3)      # the numpy copy equals scikit-learn's own answer
        print(g, int(k.sum()), "rows, last label ends", p["idx"][e[k].max()].date(), flush=True)
    np.savez_compressed(ME / f"out/nets_{Y}.npz", **out)


if __name__ == "__main__":
    what, Y = sys.argv[1], int(sys.argv[2])
    if what == "fit": sys.path.append(str(ME.parent / "ml_crypto/data/pylib")); fit(Y)
    else:
        z = np.load(ME / f"out/nets_{Y}.npz"); L = pd.read_parquet(D / "long.parquet"); q = np.load(D / "px.npz"); idx = pd.DatetimeIndex(q["idx"]); d = L[L.i == L.i.max()]; s = score(z, d)
        for g, _, _ in GROUPS:                                                  # a refit is not bit-identical (thread order), so near-equal is the test
            o = np.load(D / f"pred_n_{g}.npy")[d.index]
            if Y == idx[L.i.max()].year: c = np.corrcoef(forward(z, g, d[list(z[f"{g}_cols"])].to_numpy(float)), o)[0, 1]; print(g, 'today against the backtest\'s score, correlation', round(c, 4)); assert c > .98
        t = pd.DataFrame(dict(code=[c[4:] for c in q["cols"][d.j]], score=s.round(3), br=q["br"][L.i.max()].round(2))).sort_values("score", ascending=False); print(idx[L.i.max()].date(), len(t), "names, breadth", t.br.iloc[0]); print(" ".join(f"{c}:{v}" for c, v in t[["code", "score"]].head(40).to_numpy()))

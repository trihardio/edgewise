"""Rebuild, future data, dates, level of the list files against the books they replace."""
from panel import *
R = panel(); R.to_parquet(H / "R.parquet"); print(pd.DataFrame({n: [str(R[n].first_valid_index())[:10], str(R[n].last_valid_index())[:10]] for n in R}).T.to_string(header=False))
for a in ACC:
    w, m = weights(R, 2027, *ACC[a]); x = run(R, *ACC[a]); l = one(R21 / f"portfolio/returns_{a}.csv"); print(a, stats(x), "| old", stats(run(R, *OLD[a])), "| max gap to lab file", f"{(x-l).abs().max():.1e}"); print("  money", m.round(3).to_dict(), "units", w.round(3).to_dict())
    Z = R.copy(); rng = np.random.default_rng(1); ok = []
    for y in range(2022, 2027): Z = R.copy(); k = Z.index >= f"{y}-01-01"; Z.loc[k] = rng.normal(0, .05, (k.sum(), Z.shape[1])); ok.append(np.allclose(weights(R, y, *ACC[a])[0], weights(Z, y, *ACC[a])[0]))
    print("  random later data leaves weights:", ok)
    for k, (i, u, c) in dict(idx_early_us_late=(-1, 1, 0), reverse=(1, -1, 0), crypto_late=(0, 0, 1), crypto_early=(0, 0, -1)).items():
        S = R.copy()
        for n in S: S[n] = S[n].shift({"id": i, "us": u, "cr": c}[PLACE[n]])
        s = stats(run(S, *ACC[a])); print("  ", k, s["yr"], s["sr"], s["dd"])
print("\nlevel on the same days: book in the file with the list, the round 19/20 book it replaces")
for v, b in (("flowlist", "flow2"), ("leanlist", "lean"), ("fasth", "filing"), ("fast", "filing")):
    q = R[[v, b]].dropna()[:END]; print(v, b, str(q.index[0])[:10], stats(q[v]), stats(q[b]), "corr", round(q.corr().iloc[0, 1], 3))

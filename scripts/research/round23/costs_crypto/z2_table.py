from acc import *
R = []
for b in ("flow_list", "lean", "lean_list", "lean_okx", "lean_two", "lean_all", "machine", "ml", "picker", "miner", "gate", "both"):
    Z = np.load(ME / f"data/g0_{b}.npz"); N = list(Z["N"]); i = N.index(.05); f = lambda l, j, k: st(pd.Series(Z["G" + l][j] - k * Z["C" + l][j], pd.DatetimeIndex(Z["d"]))); r = dict(book=b)
    for l in ("1", "15"): r |= {f"cost{l}": f"{36500 * Z['C' + l][0].mean():.1f} to {36500 * Z['C' + l][i].mean():.1f}"} | {f"{l}@{k}x": f"{f(l, 0, k)['y']:.1f}/{f(l, 0, k)['sr']:.2f} to {f(l, i, k)['y']:.1f}/{f(l, i, k)['sr']:.2f}" for k in (1, 2)}
    R.append(r)
print(pd.DataFrame(R).to_string(index=False))
# trials
rows = []
for p, h in (("a2_*.pkl", "a2 families"), ("a3_*.pkl", "a3 parts of the formula")):
    X = pd.concat([pd.read_pickle(q) for q in sorted((ME / "data").glob(p))], axis=1)
    for c in X.columns: s = st(X[c]); rows.append(dict(step=h, book=c[0], form=" ".join(map(str, c[1:-1])), cost=c[-1], cagr=s["y"], sharpe=s["sr"], dd=s["dd"]))
for b in ALL:
    for f, h in ((f"a5_{b}.npz", "a5 low-noise"), (f"g0_{b}.npz", "g0 final family")):
        if (ME / "data" / f).exists():
            Z = np.load(ME / "data" / f, allow_pickle=True); G, C = (Z["G"], Z["C"]) if "G" in Z.files else (Z["G1"], Z["C1"])
            for n, g, c in zip(Z["N"], G, C): s = st(pd.Series(g - c)); rows.append(dict(step=h, book=b, form=str(n), cost=1, cagr=s["y"], sharpe=s["sr"], dd=s["dd"]))
for p in ("d1_*.csv", "e1_*.csv", "f1_*.csv", "b2_*.csv"):
    for q in sorted((ME / "data").glob(p)):
        for r in pd.read_csv(q).to_dict("records"): rows.append(dict(step=p[:2], book=r["book"], form=" ".join(str(r[k]) for k in ("what", "cost", "qa", "qr", "H", "meme", "deep") if k in r), cost=1, cagr=r.get("y1", r.get("y")), sharpe=r.get("sr1", r.get("sr")), note=str({k: round(v, 2) for k, v in r.items() if k in ("gain", "gain1", "gain2", "d_live")})))
T = pd.DataFrame(rows).round(3); T.to_csv(ME / "trials.csv", index=False); print("trials", len(T), "rows,", T[T.cost == 1][["step", "form"]].drop_duplicates().shape[0], "ways of trading")

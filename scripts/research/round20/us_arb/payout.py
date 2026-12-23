from cef import *
p = np.load(D / "cef_panel.npz"); ix = pd.DatetimeIndex(p["days"]); sy = list(p["syms"]); R, el = p["R"], p["elig"]; T = len(ix); avg = np.nan_to_num(np.nanmean(np.where(np.roll(el, 2, 0), R, np.nan), 1)); rows = []
for j, s in enumerate(sy):
    q = pd.read_parquet(R19 / f"wildcard/data/cef/{s}.parquet"); d = q["div"][q["div"] > 0]
    for k in range(6, len(d)):
        pr = d.iloc[k - 4:k]; a, b = d.iloc[k], pr.median(); same = (pr / b - 1).abs().max() < .02                          # four equal payouts, then a change
        if same and abs(a / b - 1) > .03 and abs(a / b - 1) < .7:
            i = ix.searchsorted(d.index[k]); 
            if 60 < i < T - 5 and el[i, j]: rows.append((j, i, a / b - 1))
x = pd.DataFrame(rows, columns=["j", "i", "ch"]); c = np.vstack([np.zeros((1, R.shape[1])), np.cumsum(np.log1p(R) - np.log1p(avg)[:, None], 0, dtype="f8")])
for n, g in (("cut", x[x.ch < 0]), ("cut 10%+", x[x.ch < -.1]), ("raise", x[x.ch > 0]), ("raise 10%+", x[x.ch > .1])): print(n, len(g), "before(20d) %.2f" % (100 * np.mean([c[i, j] - c[i - 20, j] for i, j in zip(g.i, g.j)])), " ".join(f"{h}d {100*np.mean(v):.2f}(t{np.mean(v)/np.std(v)*len(v)**.5:.1f})" for h in (5, 20, 60, 120) for v in [[c[min(T, i + 2 + h), j] - c[i + 2, j] for i, j in zip(g.i, g.j)]]))

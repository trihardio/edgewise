from us_feat import *
Z = setup(); F = feats(Z); y = Z["dt"].year.to_numpy(); eras = [(2008, 2011), (2012, 2015), (2016, 2019), (2020, 2022), (2023, 2024), (2025, 2026)]
for nm, U in (("BIG", Z["big"]), ("MIDSMALL", Z["U"] & ~Z["big"])):
    f = {h: np.where(U, fwd(Z, h), np.nan) for h in (5, 20)}; f = {h: np.clip(v, -1, 2) - np.nanmean(np.clip(v, -1, 2), 1, keepdims=True) for h, v in f.items()}
    print(nm, "abnormal %, top 5% then bottom 5% names, 5d | 20d")
    for k, x in F.items():
        x = np.where(U, x, np.nan); q = pd.DataFrame(x[::2]).rank(axis=1, pct=True).to_numpy(); s = f"{k:10s}"
        for h in (5, 20):
            for m in (q > .95, q < .05): s += " " + " ".join(f"{100 * np.nanmean(np.where(m, f[h][::2], np.nan)[(y[::2] >= a) & (y[::2] <= b)]):4.1f}" for a, b in eras) + " |"
        print(s)

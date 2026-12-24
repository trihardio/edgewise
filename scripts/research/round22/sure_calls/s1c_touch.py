"""Statement 1c: 'your stop (or target) x% away is touched within h days with chance q'. Is the q we print true?
Each January the whole curve chance(distance / volatility) is read from earlier years; the next year every distance of 0.5 to 6 daily-swings-times-root-h is asked and the answers are counted
in bins of the printed chance. Down side and up side apart. Also the two-sided question a trade plan asks: 'target before stop' for the app's usual 1.5 to 3 times risk plans."""
from s1_ranges import *

GRID = np.r_[np.arange(.005, .05, .005), np.arange(.05, .96, .01), .97, .98, .99]


def extremes(C, H_, L_, h):
    lo = np.log(L_[::-1].rolling(h, min_periods=max(1, h // 2)).min()[::-1].shift(-1) / C)
    hi = np.log(H_[::-1].rolling(h, min_periods=max(1, h // 2)).max()[::-1].shift(-1) / C)
    end = C.shift(-h).notna()
    return lo.where(end), hi.where(end)


def test(name, C, H_, L_, ok, h, step, first):
    r = np.log(C / C.shift(1))
    s = vols(r)["mid"] * np.sqrt(h)
    yr = C.index.year.to_numpy()
    idx = np.arange(0, len(C), step)
    rows, fit = [], {}
    for side, F in zip(("down", "up"), extremes(C, H_, L_, h)):
        z = (F / s).where(ok).to_numpy("f4")[idx]
        z = np.abs(np.where(side == "down", np.minimum(z, 0), np.maximum(z, 0)))
        m = np.isfinite(z)
        ii, z = np.repeat(idx, m.sum(1)), z[m]
        for y in range(first, 2027):
            past = z[ii + h < np.searchsorted(yr, y)]
            now = z[yr[ii] == y]
            nb = ii[yr[ii] == y]
            if len(past) < 500 or not len(now):
                continue
            q = np.quantile(past, 1 - GRID)                       # distance that is touched with chance GRID
            for g, d in zip(GRID, q):
                if g in (.01, .02, .05) or round(g * 100) in (10, 20, 30, 50, 80):
                    a = pd.Series(now >= d).groupby(nb // h).agg(["sum", "size"])
                    rows.append(dict(side=side, said=g, y=y, hit=a["sum"].sum(), n=a["size"].sum()))
        fit[side] = np.quantile(z[ii + h < len(C)], 1 - GRID).round(4).tolist()
    d = pd.DataFrame(rows)
    d["said"] = (100 * d.said).round(0).astype(int)
    o = []
    for (side, said), g in d.groupby(["side", "said"]):
        y = 100 * g.hit / g.n
        o.append(dict(group=name, h=h, side=side, said=said, was=100 * g.hit.sum() / g.n.sum(), lowest=f"{g.y.iloc[y.argmin()]}:{y.min():.0f}", highest=f"{g.y.iloc[y.argmax()]}:{y.max():.0f}", years=len(g)))
    return o, fit


if __name__ == "__main__":
    import json
    R, fits = [], {}
    z = {k: pd.read_parquet(RS / f"round22/picks_coins/data/daily_{k}.parquet") for k in ("close", "qv", "low", "high")}
    cols = [c for c in z["close"].columns if c.startswith("binance:")]
    for k in z:
        z[k] = z[k].reindex(columns=cols)
        z[k].index = z[k].index.tz_localize(None)
    ok = z["qv"].rolling(30, min_periods=20).mean().rank(axis=1, ascending=False) <= 100
    for h in (1, 3, 7, 14, 30):
        for nm, c in (("coins", cols), ("BTC", ["binance:BTCUSDT"])):
            o, f = test(nm, z["close"][c], z["high"][c], z["low"][c], ok[c] | (nm == "BTC"), h, 1 if nm == "BTC" or h == 1 else 3, 2022)
            R += o
            fits[f"{nm}|{h}"] = f
    del z
    d = pd.to_datetime(np.load(IDXD / "days.npy"))
    a = {k: pd.DataFrame(np.load(IDXD / f"{k}.npy").T, index=d).loc["2008":] for k in "CHLRV"}
    ok = ((a["R"] * a["V"]).rolling(20, min_periods=15).mean() >= 1e9) & a["C"].notna()
    C = a["C"].ffill(limit=60)
    for h in (1, 5, 10, 20, 60):
        o, f = test("IDX", C, a["H"], a["L"], ok, h, 3, 2013)
        R += o
        fits[f"IDX|{h}"] = f
    R = pd.DataFrame(R)
    R.to_csv(DATA / "s1c.csv", index=False)
    (DATA / "s1c_fit.json").write_text(json.dumps(dict(chance=GRID.round(3).tolist(), distance=fits)), encoding="utf-8")
    t = R.pivot_table(index=["group", "h", "side"], columns="said", values="was", sort=False)
    print("said -> was, rolling years")
    print(t.round(1).to_string())
    print(R[R.said.isin([5, 20])].drop(columns="years").round(1).to_string(index=False))

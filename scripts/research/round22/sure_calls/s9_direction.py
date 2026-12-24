"""Statement 9: plain direction, but the model may refuse. 'This market closes higher h sessions from now', for each of the app's world markets since 1990, one pooled model.
Closes from the app's own daily table. Result = the move itself, in and out at the next close, 0.10% round trip. Then the bets on patience: how long a book must run before it is up."""
from core import *

if __name__ == "__main__":
    px = pd.read_parquet(ROOT / "data/cache/brief/predict_daily.parquet")
    px.index = pd.to_datetime(px.index)
    px = px.loc["1985":]
    vix = px["^VIX"].ffill(limit=5) if "^VIX" in px else pd.Series(np.nan, px.index)
    skip = [c for c in px if ":" in c or c in ("^MOVE", "NICK.L", "ARLP") or c.startswith("^VIX") or c in ("^TNX", "^IRX", "^FVX", "^TYX", "DX-Y.NYB", "^VVIX") or "IDR" in c or px[c].min() <= 0]
    use = [c for c in px if c not in skip]
    print("markets", use, "| left out", skip)
    rows = []
    for c in use:
        s = px[c].dropna()
        if len(s) < 1500:
            continue
        r = np.log(s / s.shift(1))
        d = pd.DataFrame({f"r{k}": np.log(s / s.shift(k)) for k in (1, 5, 20, 60, 120, 250)})
        d["v20"], d["v250"] = r.rolling(20).std(), r.rolling(250).std()
        d["ma50"], d["ma200"] = s / s.rolling(50).mean() - 1, s / s.rolling(200).mean() - 1
        d["high"], d["low"] = s / s.rolling(250).max() - 1, s / s.rolling(250).min() - 1
        d["rsi"] = r.clip(lower=0).ewm(alpha=1 / 14).mean() / r.abs().ewm(alpha=1 / 14).mean()
        d["up250"] = (r > 0).rolling(250).mean()
        d["vix"], d["vix20"] = vix.reindex(d.index), (vix / vix.shift(20)).reindex(d.index)
        d["mon"], d["dom"] = d.index.month, d.index.day
        for h in (1, 5, 20, 60, 250):
            d[f"f{h}"] = s.shift(-1 - h) / s.shift(-1) - 1
            d[f"e{h}"] = pd.Series(s.index, s.index).shift(-1 - h)
        d["s"] = c
        rows.append(d.iloc[260:])
    D = pd.concat(rows).rename_axis("t").reset_index()
    F = ["r1", "r5", "r20", "r60", "r120", "r250", "v20", "v250", "ma50", "ma200", "high", "low", "rsi", "up250", "vix", "vix20", "mon", "dom"]
    R = []
    for h in (1, 5, 20, 60, 250):
        k = D[D[f"f{h}"].notna()]
        k = k[k.t.dt.dayofyear % (1 if h == 1 else 2) == 0] if h > 1 else k[::2]
        cat = pd.get_dummies(k.s).to_numpy("f4")
        X = np.column_stack([k[F].to_numpy("f4"), cat])
        y = (k[f"f{h}"] > 0).to_numpy(int)
        p, _ = walk(X, y, k.t, k[f"e{h}"], 1997, seeds=1, min_leaf=600)
        z = pd.DataFrame(dict(t=k.t.to_numpy(), end=k[f"e{h}"].to_numpy(), p=p, hit=y.astype(float), net=k[f"f{h}"].to_numpy() - .001, s=k.s.to_numpy())).dropna(subset=["p"])
        z["block"] = (z.t - pd.Timestamp("1990-01-01")).dt.days * 252 // 365 // h
        z.to_parquet(DATA / f"s9_{h}.parquet")
        R += curve(z, 2000, name=f"market higher in {h}")[0]
        g = z[z.s == "^GSPC"]
        R += curve(g, 2000, name=f"S&P higher in {h}")[0]
        print(h, len(z), flush=True)
    table(R)
    pd.DataFrame(R).to_csv(DATA / "s9.csv", index=False)

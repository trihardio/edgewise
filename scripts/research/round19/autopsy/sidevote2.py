"""Is the scoreboard more than alt-market momentum? Same plans, side chosen by scoreboard vs by the alt index's own k-day return."""
from plans import *
d = load("swing_k1"); d["day"] = (d.t_dec // 86400).astype(int)
P = H.parents[1] / "round17/data"
c = pd.read_parquet(P / "close.parquet"); q = pd.read_parquet(P / "qv.parquet"); c = c[[x for x in c if x.startswith("binance:")]]; q = q[c.columns]
r = c.pct_change(fill_method=None).clip(-.9, 3); liq = q.rolling(30, min_periods=10).median().shift(1).rank(axis=1, ascending=False) <= 100
idx = r.where(liq).mean(axis=1); idx.index = (idx.index.astype("int64") // (86400 * 10**6)).astype(int) if idx.index.unit == "us" else (idx.index.asi8 // (86400 * 10**9)).astype(int)
idx.to_frame("r").to_parquet(H / "data/altidx.parquet"); logi = np.log1p(idx).cumsum()
def score(k, col="L_hold"):
    f = d[d[col + "_r"].notna() & ((col != "L_hold") | d.L_hold_filled)]
    F = f.groupby([np.floor(f[col + "_exit_ts"] / 86400).astype(int), "side"])[col + "_r"].agg(["sum", "size"]).unstack().fillna(0)
    F = F.reindex(range(17500, 20800), fill_value=0).rolling(k).sum().shift(1)
    return np.sign(F["sum"]["long"] / F["size"]["long"] - F["sum"]["short"] / F["size"]["short"])
def ev(sig, col, mask=None):
    f = d[d.perp & d[col + "_r"].notna() & ((col != "L_hold") | d.L_hold_filled)]
    s = f.day.map(sig); f = f[s == np.where(f.side == "long", 1, -1)]
    g = f.groupby("day")[col + "_r"].agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); yr = pd.to_datetime(g.index * 86400, unit="s").year
    b = g.groupby(np.array(g.index) // 14).sum(); t = m / (((b["sum"] - m * b["size"]) ** 2).sum() ** .5 / b["size"].sum())
    y = g.groupby(yr).sum(); return f"n{len(f)} {m:+.3f} (14d-block t {t:.1f}) {(y['sum'] / y['size']).round(2).tolist()}"
if __name__ == "__main__":
    for col in ("L_hold", "M_hold"):
        for k in (1, 3, 7, 14, 30):
            s = score(k, col); m = np.sign(logi - logi.shift(k)).shift(1)   # day d plans know the index to d-1's close
            both = s.where(s == m.reindex(s.index)); print(col, k, "score", ev(s, col)); print("        index", ev(m, col)); print("        disagree->score", ev(s.where(s == -m.reindex(s.index)), col))

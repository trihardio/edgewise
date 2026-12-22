"""Paper hint: the week's winning side kept winning. Trade only the side whose virtual trades (already closed) won over the last k days."""
from plans import *
for kind in ("intraday_k24", "swing_k1"):
    d = load(kind); d["r"] = d.L_hold_r.where(d.L_hold_filled); d["day"] = (d.t_dec // 86400).astype(int)
    d["xd"] = np.floor(d.L_hold_exit_ts / 86400)
    f = d[d.r.notna()]
    F = f.groupby(["xd", "side"]).r.agg(["sum", "size"]).unstack().fillna(0); F = F.reindex(range(int(F.index.min()), int(F.index.max()) + 1), fill_value=0)
    N = f.groupby(["day", "side"]).r.agg(["sum", "size"]).unstack().fillna(0).reindex(F.index, fill_value=0)
    y = pd.to_datetime(F.index * 86400, unit="s").year
    for k in (1, 3, 7, 14, 30, 60):
        roll = F.rolling(k).sum().shift(1); mL, mS = roll["sum"]["long"] / roll["size"]["long"], roll["sum"]["short"] / roll["size"]["short"]
        sig = np.sign(mL - mS)
        out = []
        for nm, wl, ws in (("follow", sig > 0, sig < 0), ("fade", sig < 0, sig > 0)):
            S = N["sum"]["long"] * wl + N["sum"]["short"] * ws; n = N["size"]["long"] * wl + N["size"]["short"] * ws
            m = S.sum() / n.sum(); t = m / (((S - m * n) ** 2).sum() ** .5 / n.sum())
            yr = (S.groupby(y).sum() / n.groupby(y).sum()).round(2).to_dict(); out.append(f"{nm} {m:+.3f} t{t:.1f} {list(yr.values())}")
        print(kind[:5], k, " | ".join(out))

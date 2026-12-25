"""Claim 1 blind: lean two accounts in one, Binance half reading Bybit's small accounts beside Binance's."""
from base import *
m = M & CAN; a, b, c, y = (val(q) for q in ("B_ttp", "B_tta", "B_ls", "Y_ls"))
print("Bybit value on member days by quarter", (pd.Series((np.isfinite(y.to_numpy()) & m).sum(1) / m.sum(1).clip(1), days)["2023-10-01":].groupby(lambda d: str(d.to_period("Q"))).mean()).round(2).to_dict())
fg = facts("G"); s0 = days.get_loc(pd.Timestamp("2023-10-15"))
def binance(ys=None, miss="drop"):
    """ys None = live form. miss: a coin without Bybit's value leaves ('drop') or keeps Binance's rank ('fill')"""
    out = {}
    for w in (1, 3, 7):
        g = lambda x: rk(np.where(m, x.rolling(w, min_periods=1).mean(), np.nan)); l, s = g(a - c), g(a - b)
        if ys is not None: l2 = g(a - ys); l2 = np.where(np.isfinite(l2), l2, l) if miss == "fill" else l2; l = rk(l + l2)
        out |= {("lean", w): l, ("size", w): s, ("both", w): rk(l + s)}
    return out
def two(fb): return (all243({q: rk(fb[q] + fg[q]) for q in fb}, s0) + Gx) / 2
if __name__ == "__main__":
    z = np.load(D.parents[1] / "round22/review_coin_books_2/data/w.npz"); on, bad = z["on"], z["bad"]; Gx = all243(facts("G", on), s0)
    W = {"live": two(binance()), "drop": two(binance(y)), "fill": two(binance(y, "fill"))}
    np.savez_compressed(D / "data/l1_w.npz", Gx=Gx.astype("float32"), **{q: v.astype("float32") for q, v in W.items()}); R = {}
    for q, w in W.items():
        w = ban(w, bad); x, p, X = roll_band(w); R[q] = x; print("\n==", q, "bands", p, "\n rolling", stat(x), "\n 2x", stat(roll_band(w, cost=2.)[0]))
        for b in BANDS: R[q, b] = account(w, b, s0=s0); print("  band", b, stat(R[q, b]["2024-07-01":]), "| from Nov 2023", stat(R[q, b]["2023-11-01":])["cagr"], stat(R[q, b]["2023-11-01":])["sharpe"])
        save(x, f"data/mine_lean_{q}")
    pd.to_pickle(R, D / "data/l1.pkl"); lab = pd.read_csv(D.parent / "flow_backup/returns_lean_two_both_crowds.csv", index_col=0, parse_dates=True).iloc[:, 0]
    for q in ("drop", "fill"):
        j = pd.concat([lab, R[q]], axis=1).dropna(); print("\n", q, "daily corr with the lab's file", round(j.corr().iloc[0, 1], 4), "lab", stat(lab))
        print("  rolling band v rolling band", gain(R["live"], R[q]))
        for b in BANDS: print("  band", b, {s: gain(R["live", b][s:], R[q, b][s:]) for s in ("2023-11-01", "2024-07-01", "2025-07-01")}, "2023-11 to 2025-06", gain(R["live", b]["2023-11-01":"2025-06-30"], R[q, b]["2023-11-01":"2025-06-30"]))

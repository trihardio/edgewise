"""Few Auction Picks with a buy-back stop for the shorts, read from the daily high (every touch counts, filled 3% beyond the stop), five draws. Also what a cap on one name does."""
from auc5 import *
import pyarrow.parquet as pq
def highs():
    f = D / "auc_hl.parquet"
    if not f.exists():
        k = P[["d", "sym"]].drop_duplicates(); k["d"] = k.d.astype("datetime64[us]"); h = pq.read_table(H.parents[1] / "round22/review_ndx_stocks_in_play/data/p.parquet", columns=["sym", "d", "o", "h", "l", "c"], filters=[("d", ">=", pd.Timestamp("2013-01-01")), ("adv", ">=", 5e7)]).to_pandas(); h["d"] = h.d.astype("datetime64[us]"); k = k.merge(h, on=["sym", "d"], how="left"); k["up"], k["dn"] = np.maximum(k.h, np.maximum(k.o, k.c)) / k.o - 1, np.minimum(k.l, np.minimum(k.o, k.c)) / k.o - 1; k[["d", "sym", "up", "dn"]].to_parquet(f)
    return pd.read_parquet(f)
HL = highs()
def stopped(src, stop=None, slip=.03):
    """picks of one draw with the shorts' day move cut at the stop"""
    x = P[P.src == src].copy(); x["d2"] = x.d.astype("datetime64[us]"); x = x.merge(HL.rename(columns={"d": "d2"}), on=["d2", "sym"], how="left"); x["up"] = x.up.fillna(x.oc.clip(lower=0)); x["hit"] = False
    if stop: k = (x.side < 0) & (x.up >= stop); x["hit"] = k; x.loc[k, "e"] = stop + slip * (1 + stop) - np.where(x.sday[k].notna(), x.sday[k], 0)          # SPY leg kept to the close: its move is charged as if it ran on
    return x
if __name__ == "__main__":
    print("missing highs", HL.up.isna().mean())
    for stop in (None, .1, .15, .2, .3, .5):
        A, B_, W5 = [], [], []
        for i in range(5):
            x = stopped(f"own{i}", stop); w = wall(x) * 2; a, b = (account(x, w, ALL, 18_500., m) for m in (1., 2.)); A.append(a.ret["2015":]); B_.append(b.ret["2015":]); W5.append((x.hit & (w > 0)).sum() / ((w > 0) & (x.side < 0)).sum())
        A, B_ = pd.concat(A, axis=1), pd.concat(B_, axis=1); c = lambda m: 100 * ((1 + m).prod() ** (252 / len(m)) - 1).mean(); dd = lambda m: 100 * ((1 + m).cumprod() / (1 + m).cumprod().cummax() - 1).min().mean()
        print(f"stop {stop}: a year {c(A):.1f} SR {A.apply(sh).mean():.2f} dd {dd(A):.0f} | 2x {c(B_):.1f} {B_.apply(sh).mean():.2f} | since 2022 {c(A['2022':]):.1f} {A['2022':].apply(sh).mean():.2f} | 2015-21 {A[:'2021'].apply(sh).mean():.2f} | worst day {100 * A.min().min():.1f} | shorts stopped {100 * np.mean(W5):.1f}%")

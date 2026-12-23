"""IDX special notations (exchange's own coded remarks, every stock, every day since July 2021): what happens after a stock leaves or enters the monitoring board, or a letter is added or cleared?"""
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"; q = []
for f in sorted((D / "idx").glob("2*.tsv")):
    if f.stat().st_size < 1000: continue
    d = pd.read_csv(f, sep="\t", header=None, names=["s", "rm", "prev", "o", "h", "l", "c", "v", "val", "fr", "bid", "off", "sh", "nrv"], quoting=3, na_filter=False); d["d"] = pd.Timestamp(f.stem); q.append(d)
x = pd.concat(q); x["rm"] = x.rm.astype(str).str.pad(30, "right", "-"); x.to_parquet(D / "idx_rm.parquet"); print("days", x.d.nunique(), x.d.min(), x.d.max(), "len", x.rm.str.len().value_counts().head(3).to_dict(), "zero close", (x.c <= 0).mean().round(4))
x["board"] = x.rm.str[4]; x["let"] = x.rm.str[18:]; print("board by year", x.groupby([x.d.dt.year, "board"]).s.nunique().unstack().fillna(0).astype(int).to_dict("index"))
print("letters", {k: int(x.let.str.contains(k).sum()) for k in "ABCDEFGIKLMNPQSTVWXY"})
piv = lambda k: x.pivot_table(index="d", columns="s", values=k, aggfunc="first"); C, PR, V, VAL, OF, BI = (piv(k) for k in ("c", "prev", "v", "val", "off", "bid"))
R = (C / PR - 1).where((PR > 0) & (C > 0)).clip(-.5, .5); B = piv("board"); L = piv("let"); idx = C.index; mk = R.where(V > 0).mean(axis=1); G = np.log1p(R.fillna(0)).cumsum().values; GM = np.log1p(mk.fillna(0)).cumsum().values; n = len(idx)
H = (1, 3, 5, 10, 20, 60); off_ok = ((V > 0) & (OF > 0)).values; med = VAL.rolling(20, min_periods=5).median().values
def ev(mask, tag, minval=0, fill=1):
    i, j = np.nonzero(mask.values); k = i + fill; ok = (k < n - 1); i, j, k = i[ok], j[ok], k[ok]; ok = off_ok[k, j] & (np.nan_to_num(med[i, j]) >= minval); k, j = k[ok], j[ok]
    if len(k) < 12: return
    out = []
    for h in H:
        g = k + h < n; r = np.exp(G[k[g] + h, j[g]] - G[k[g], j[g]]) - 1; m = np.exp(GM[k[g] + h] - GM[k[g]]) - 1; z = pd.DataFrame(dict(a=r - m, d=k[g])).groupby("d").a.mean(); out.append(f"{h}:{100*z.mean():+.1f}({z.mean()/z.std()*len(z)**.5:+.1f})m{100*np.median(r-m):+.1f}")
    print(f"{tag:26s} n {len(k):4d} days {len(np.unique(k)):4d} " + " ".join(out))
if __name__ == "__main__":
    P = B.shift(1); same = B.notna() & P.notna()
    print("excess over the average traded stock, % (t by day), median; filled at the NEXT day's close, offer present")
    for mv, w in ((0, "any size"), (5e8, "Rp 0.5bn a day")):
        print(w); ev(same & (P == "4") & (B != "4"), "leaves monitoring board", mv); ev(same & (P != "4") & (B == "4"), "enters monitoring board", mv)
        for a in "ABDELMSX":
            has = L.map(lambda t: isinstance(t, str) and a in t); pr = has.shift(1).fillna(False).astype(bool); ev(same & pr & ~has, f"letter {a} cleared", mv); ev(same & ~pr & has, f"letter {a} added", mv)
    lv = same & (P == "4") & (B != "4")
    for y in range(2021, 2027): ev(lv.where(pd.Series(idx.year == y, idx), False).astype(bool) if False else lv & np.repeat((idx.year == y)[:, None], lv.shape[1], 1), f"leaves board {y}")

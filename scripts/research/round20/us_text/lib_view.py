"""Library read-out: every event type (fresh = no event of that type in the last 21 sessions), 63-session return against matched stocks and IWM, by period."""
from base import *
e = pd.read_parquet(W / "lib_e.parquet", columns=["o", "j", "k", "y", "x5", "x21", "x63", "x126", "a63", "fee"]).set_index("o"); t = pd.read_parquet(W / "lib_t.parquet"); t = t[t.since > 21]; R_ = []
for ty, q in t.groupby("ty"):
    z = e.loc[q.o.values]
    if len(z) < 200: continue
    a, b = tstat(z.a63, z.k)[:2]; R_.append((ty, len(z), z.fee.mean(), 100 * tstat(z.x21, z.k)[0], 100 * tstat(z.x63, z.k)[0], 100 * tstat(z.x126, z.k)[0], 100 * a, b, *[100 * z.a63[z.y.between(u, v)].mean() for u, v in ((2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026))]))
r = pd.DataFrame(R_, columns="ty n fee x21 x63 x126 a63 t p1 p2 p3 p4".split()).sort_values("t"); r.to_csv(W / "lib_view.csv", index=False); pd.set_option("display.width", 200)
print(len(r)); print(r.head(28).round(2).to_string(index=False)); print(r.tail(14).round(2).to_string(index=False, header=False))

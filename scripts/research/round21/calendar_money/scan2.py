import numpy as np, pandas as pd, cal, warnings; warnings.filterwarnings("ignore")
C, O = cal.load(); r = cal.rets(C); I = C.index; T = pd.read_parquet(cal.D / "scan1.parquet")
c0 = ["w", "s", "all_n", "all_ex", "all_t", "<13_ex", "<13_t", "13-19_ex", "13-19_t", "20-26_ex", "20-26_t", "20-26_win"]
print(T.query("fam=='bond' and s in ['TLT','IEF','LQD','HYG','ZN=F','TIP'] and w in ['end 5..1','end 3..1','end 7..1','end 10..1','end 1..1','start 1..5','start 1..7']")[c0].round(1).to_string(index=False, header=False))
def line(n, x, m, eras=(("2002", "2012"), ("2013", "2019"), ("2020", "2026"))):
    x = x.dropna(); m = m.reindex(x.index).fillna(False).astype(bool); a = cal.stat(x, m); o = f"{n:34s} n {a['n']:4d} ex {a['ex']:5.2f} t {a['t']:5.2f} |"
    for i, j in eras: k = cal.stat(x[i:j], m[i:j]) if len(x[i:j]) > 200 else {}; o += f" {k.get('ex', np.nan):5.2f} ({k.get('t', np.nan):4.1f})"
    print(o)
print("\n# mean bp/day of TLT, IEF by session from month end, since 2013")
f, b = cal.pos(I); 
for s in ("TLT", "IEF", "LQD"): x = r[s]["2013":] * 1e4; print(s, "first", x.groupby(f).mean().loc[1:10].round(0).astype(int).tolist(), "last", x.groupby(b).mean().loc[-10:-1].round(0).astype(int).tolist())
a = pd.read_parquet(cal.D / "auctions.parquet"); a["d"] = pd.to_datetime(a.auction_date); a = a[a.d >= "2002-07"]; print("last auctions", sorted(set(a.auction_date))[-3:])
lg = a[a.security_term.str.match(r"(10|9)-Year")].d.unique(); th = a[a.security_term.str.match(r"(30|29)-Year")].d.unique(); sh = a[a.security_term.str.match(r"(7|6)-Year")].d.unique(); tw = a[a.security_term.str.match(r"20-Year|19-Year")].d.unique()
print("\n# auctions (0 = auction day)")
for n, d in (("10y", lg), ("30y", th), ("7y", sh), ("20y", tw)):
    for u, v in ((-5, -1), (-3, 0), (0, 0), (1, 5), (1, 3)):
        for s in ("TLT",): line(f"{n} {u}..{v} {s}", r[s], cal.around(I, d, u, v))
print("\n# VIX settlement = Wednesday 30 days before the next month's third Friday"); ms = pd.date_range("2005-01-01", "2027-02-01", freq="MS"); tf = [m + pd.Timedelta(days=(4 - m.weekday()) % 7 + 14) for m in ms]; vs = [t - pd.Timedelta(days=30) for t in tf]; vs = [d for d in vs if d in I]
for s in ("SVXY", "VIXY", "SPY"):
    for u, v in ((-3, 0), (-1, 0), (1, 2), (1, 5), (3, 5), (-5, -1), (6, 10)): line(f"vixset {u}..{v} {s}", r[s], cal.around(I, vs, u, v))

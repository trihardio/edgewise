"""What fills are real? 2024-02 to 2026-12-21 on hourly bars: sell and buy at the daily open, 10:30, 12:30, or the close of the day after the signal."""
import cef_book as K_; from cef_book import *
hh = {}
for s in C.columns:
    f = yh.H / f"cef60/{s}.parquet"
    if f.exists(): d = pd.read_parquet(f); hh[s] = d.assign(day=d.index.tz_localize(None).normalize(), hm=d.index.hour * 100 + d.index.minute).pivot_table(index="day", columns="hm", values="open")
def at(hm): return pd.DataFrame({s: v[hm] for s, v in hh.items() if hm in v}).reindex(index=idx, columns=C.columns)
if __name__ == "__main__":
    s1 = idx.searchsorted(pd.Timestamp("2024-02-01")); K_.s0 = s1; win = slice("2024-02-05", None); O1 = at(930); print("hourly open vs daily open, median abs % gap", round(100 * float((O1 / O - 1).loc[win].abs().stack().median()), 3), "coverage", round(float(at(1030).loc[win].notna().sum().sum() / ok.loc[win].sum().sum()), 2))
    rk = PR["O10"].where(ok).rank(axis=1, pct=True) > .9; low_ = PR["O10"].where(ok).rank(axis=1, pct=True) < .1
    for nm, px in (("open", O), ("10:30", at(1030)), ("11:30", at(1130)), ("12:30", at(1230)), ("15:30", at(1530))):
        z = (px.where(px.notna(), C) / C.shift(1) * 1.0 - 1).shift(-1); z = z.sub(z.where(ok).mean(axis=1), axis=0).loc[win]; K_.ro = (C / px - 1).clip(-.2, .2).fillna(0).to_numpy(); K_.on = (1 + Rr) / (1 + K_.ro) - 1
        res = [stat(book("O10", k, .005, "O")[0].loc[win]) for k in (5, 10, 20)]
        print(f"{nm:6} already gone by then: top tenth {100*z.where(rk).stack().mean():+.3f}% bottom {100*z.where(low_).stack().mean():+.3f}% | book K5 {res[0][1]:.1f}%/y sr {res[0][0]:.2f}  K10 {res[1][1]:.1f} sr {res[1][0]:.2f}  K20 {res[2][1]:.1f} sr {res[2][0]:.2f}")
    res = [stat(book("C10", k, .005, "C")[0].loc[win]) for k in (5, 10, 20)]; print("close ", [(round(a[1], 1), round(a[0], 2)) for a in res]); print("avg fund", stat(AVG.loc[win]), "SPY", stat(SPY.loc[win]))

"""8-K filings as events (not monthly counts): change of control, private placements, late or Friday-evening filings, by company age and model borrow fee. $300m+, fill at the next open, returns v IWM and v own size group."""
from items import *
from pbook import feemat
from feefit import *
def agecol():
    """session of the first printed price of each column"""
    f = W / "first.npy"
    if not f.exists(): np.save(f, np.concatenate([np.isfinite(np.array(P[:, a:a + 500])).argmax(0) for a in range(0, N, 500)]))
    return np.load(f)
if __name__ == "__main__":
    k = pd.read_parquet(W / "k8.parquet"); k["items"] = k["items"].fillna(""); h = pd.to_datetime(k.et); k["hr"] = h.dt.hour + h.dt.minute / 60; k["wd"] = h.dt.weekday; I = k["items"]; am = k.am.fillna(False).astype(bool); FP = agecol(); FE = feemat()
    has = lambda *a: np.logical_and.reduce([I.str.contains(x, regex=False).values for x in a])
    S = {"5.01": has("5.01"), "5.01 no am": has("5.01") & ~am.values, "3.02+1.01": has("3.02", "1.01"), "3.02+1.01+2.01": has("3.02", "1.01", "2.01"), "3.01": has("3.01"), "4.02": has("4.02"), "4.01": has("4.01"), "3.03": has("3.03"), "2.04": has("2.04"), "2.06": has("2.06"), "5.02 Fri 17+": has("5.02") & (k.wd == 4).values & (k.hr >= 17).values, "any Fri 17+": (k.wd == 4).values & (k.hr >= 17).values & ~am.values, "any day 17+": (k.wd != 4).values & (k.hr >= 17).values & ~am.values, "1.05 cyber": has("1.05"), "5.07+8.01": has("5.07", "8.01"), "1.02": has("1.02"), "5.02 CFO alone": (I == "5.02").values}
    for nm, m in S.items():
        q = k[m][["j", "k"]].drop_duplicates(); q = q.sort_values(["j", "k"]); q = q[~(q.groupby("j").k.diff() < 63)]; e = features(q, hs=(5, 21, 63)); e = e[(e.p >= 3) & (e.mc >= 3e8) & ~(e.dv20 < 2e6)].reset_index(drop=True); e["age"] = e.k - FP[e.j]; e["fee"] = FE[e.k.values, e.j.values]
        def ln(lab, z): print(f"{nm + ' ' + lab:22s} n {len(z):6d} fee {100 * z.fee.mean():4.0f}%", " ".join("%d: %.2f(%.1f)" % (H_, 100 * (u := tstat(z[f"x{H_}"], z.k))[0], u[1]) for H_ in (5, 21, 63)), "g63 %.2f" % (100 * tstat(z.g63, z.k)[0]), "|", " ".join("%.1f" % (100 * z.x63[z.y.between(a, b)].clip(-1, 3).mean()) for a, b in ((2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026))), "| med %.1f" % (100 * z.x63.median()), flush=True)
        ln("", e)
        if nm in ("5.01", "3.02+1.01", "3.01", "3.03", "4.02", "2.04"): ln("age<500", e[e.age < 500]); ln("age>500", e[e.age >= 500]); ln("fee<10%", e[e.fee < .1])

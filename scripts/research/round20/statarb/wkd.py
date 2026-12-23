"""Weekend Snapback: stock, metal and oil perps trade while their market is shut. Anchor = the perp's price when the market has closed (Saturday 01:00 UTC).
How far does a price that wanders off over the weekend come back? Facts by size, clustered by weekend. Hourly bars, costs 0.15% a side."""
from core import *
import json, warnings; warnings.filterwarnings("ignore")
S = HERE.parents[1]/"round19/frontier/data/tradfi"; meta = {m["symbol"]: m["underlyingType"] for m in json.loads((S/"meta.json").read_text())}
def load():
    A = {}
    for f in sorted(S.glob("*.parquet")):
        x = pd.read_parquet(f)
        if "o" in x: A[f.stem] = x[~x.index.duplicated()]
    ix = pd.date_range("2025-12-27", "2026-12-22 05:00", freq="h", tz="UTC"); return ix, {k: pd.DataFrame({s: x[k] for s, x in A.items()}).reindex(ix) for k in ("o", "h", "l", "c", "qv", "fund")}
if __name__ == "__main__":
    ix, P = load(); o, c, q = P["o"], P["c"], P["qv"]; sat = [t for t in ix if t.dayofweek == 5 and t.hour == 1]; rows = []
    for t0 in sat:
        k = ix.get_loc(t0)
        if k+80 >= len(ix) or k < 100: continue
        a = o.iloc[k]; liq = q.iloc[k-97:k-1].mean()*24
        for h in (6, 12, 18, 24, 30, 36, 42):
            p = o.iloc[k+h]; dev = p/a-1; ok = dev.notna() & (liq > 5e5) & (q.iloc[k:k+h].sum() > 0); m = dev[ok].median()
            ex = {"sun23": o.iloc[k+46], "mon09": o.iloc[k+56], "mon15": o.iloc[k+62], "mon20": o.iloc[k+67]}
            for s in dev[ok].index: rows.append((t0, h, s, dev[s], dev[s]-m, m, *[v[s]/p[s]-1 for v in ex.values()], *[(v/p-1)[ok].median() for v in ex.values()], liq[s]))
    R = pd.DataFrame(rows, columns="w h s dev rel med sun23 mon09 mon15 mon20 m_sun23 m_mon09 m_mon15 m_mon20 liq".split()); R["type"] = R.s.map(meta); R = R[R.dev.abs() < .4]; R.to_parquet(D/"wkd.parquet"); print(len(R), R.w.nunique(), "weekends", R.groupby(R.w.dt.month).s.nunique().to_dict()); print("typical |dev| by hours after Saturday 01:00", R.groupby("h").rel.apply(lambda x: round(x.abs().median()*1e4)).to_dict())
    for nm, d, pre in (("own move", "dev", ""), ("move beyond the group", "rel", "m_")):
        for lo, hi in ((.005, .01), (.01, .02), (.02, .03), (.03, .05), (.05, .4)):
            z = R[(R[d].abs() >= lo) & (R[d].abs() < hi) & R.h.isin([24, 36, 42])]; s = -np.sign(z[d]); out = []
            for e in ("sun23", "mon09", "mon15", "mon20"): v = s*(z[e]-(z["m_"+e] if pre else 0)); g = v.groupby(z.w).mean(); out.append(f"{e} {v.mean()*1e4:4.0f}/{g.mean()*1e4:4.0f}(t{g.mean()/g.std()*len(g)**.5:.1f},{len(g)}w)")
            print(f"{nm:22s} {lo:.3f}-{hi} n{len(z):5d}", " ".join(out))

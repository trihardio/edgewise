"""Statement 8: 'this announced takeover will close'. US companies, 2010 to December 2026, dead names in (round 20's us_arb events: an 8%+ jump with a merger filing, then five quiet days).
Decision after the fifth quiet day, fill at the next session's close (panel return from there). Held to the last print or 250 sessions. Costs 0.05% a side plus half a spread of 0.10%."""
from core import *

sys.path.insert(0, str(RS / "round22/nasdaq_small"))
sys.path.insert(0, str(RS / "round20/us_text"))
import lib22 as L

if __name__ == "__main__":
    E = pd.read_parquet(RS / "round20/us_arb/data/deal_ev.parquet")
    j, e = E.j.to_numpy(int), E.e.to_numpy(int)
    last = L.LAST[j]
    a = np.minimum(e + 1 + 250, L.T)
    CS, CL = L.CS, L.CL
    ok = L.ENDOK[j]
    s = np.array([CS[y, q] - CS[x + 1, q] for x, y, q in zip(e, a, j)])
    l = np.array([CL[y, q] - CL[x + 1, q] for x, y, q in zip(e, a, j)])
    E["r"] = np.expm1(np.where(ok, s, l))
    E["ended"] = (last - e <= 250) & (last < L.T - 5)
    E["taken"] = E.ended & ((L.END[j] == 1) | ok)
    E["life"] = np.minimum(np.minimum(last, L.T - 1) - e, 250)
    E["mc"] = [L.MC[max(0, x - 1), q] for x, q in zip(e, j)]
    E["full"] = e + 252 <= L.T                         # a deal of the last year counts for the book, not for the hit rate
    print("END codes", pd.Series(L.END[j]).value_counts().to_dict(), "| events", len(E))
    E = E[(E.pe > 2) & (E.mc.isna() | (E.mc > 5e7))].copy()
    hard = E.forms.str.contains("14D9|TO-T|TO-C|DEFM|PREM")
    X = np.column_stack([E.pin, E.pinabs, E.pvol, E.pin / E.pvol.clip(lower=.002), E.jump, np.log10(E.pe), np.log10(E.dv.clip(lower=1)), np.log10(E.mc.clip(lower=1e6)), hard, E.forms.str.contains("TO-T|14D9"), E.forms.str.contains("8K101"), E.forms.str.contains("425"), E.forms.str.contains("DEFA"), E.forms.str.count(",")]).astype("f4")
    t = pd.DatetimeIndex(L.days)[E.e.to_numpy(int)]
    end = pd.DatetimeIndex(L.days)[np.minimum(E.e.to_numpy(int) + 251, L.T - 1)]
    p, imp = walk(X, E.taken.to_numpy(int), t, end, 2012, leaves=7, trees=150, min_leaf=60)
    bill = pd.Series(np.nan_to_num(L.B["IWM"]) * 0)
    d = pd.DataFrame(dict(t=t, end=end, p=p, full=E.full.to_numpy(), hit=E.taken.to_numpy(float), net=E.r.to_numpy() - .003, life=E.life.to_numpy(), block=E.e.to_numpy(int) // 21, pin=E.pin.to_numpy(), j=E.j.to_numpy(int), e=E.e.to_numpy(int), tick=L.YS[E.j.to_numpy(int)])).dropna(subset=["p"])
    d.to_parquet(DATA / "s8.parquet")
    R, keep = curve(d[d.full], 2013, name="announced takeover closes within a year")
    table(R)
    for k, x in keep.items():
        if len(x):
            print(k, len(x), "days held %.0f, a year of money tied up %.1f%%, made money %.0f%%, lost over 10%% %.1f%%" % (x.life.mean(), 100 * x.net.sum() / (x.life.sum() / 252), 100 * (x.net > 0).mean(), 100 * (x.net < -.1).mean()), "by year", (100 * x.groupby(x.t.dt.year).hit.mean()).round(0).astype(int).to_dict())
    pd.DataFrame(R).to_csv(DATA / "s8.csv", index=False)

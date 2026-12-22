"""One fixed rule for paper, its stress tests, account size, December 2026, and the mix with round 18's profit book F2."""
from chain import *
from grid4 import UP, r5
P, F, S = fast(); idx = P["idx"]; ix = lambda d: idx.searchsorted(pd.Timestamp(d)); a, b = ix("2006-01-01"), len(idx); Z = parks(idx); br = F["br"]; K = F["rsm"]; g = br > .4
s0 = UP & (K >= .9) & g[:, None]; s1 = s0 & (r5 < .2)


def book(s=s1, a=a, b=b, lag=0, P=P, **kw):
    kw = dict(key=np.roll(K, lag, 0), N=10, eq_w=True, wmax=.1, T=None, entry="open", gate=g, st=5., tm=3.) | kw; return sim(P, F, np.roll(s, lag, 0), a, b, **kw)


def line(n, e): r = e.pct_change().fillna(0); show(n, r["2011":]); return r


if __name__ == "__main__":
    print("fixed rule, 2011-2026 (its settings were seen on all of this: compare with the rolling chain)")
    e, T = book(); r0 = line("LEAD: 10 names, no chase, 3/5 ATR", e); print("   from 2020:", np.round(met(r0["2020":]), 2), "2006-10:", np.round(met(r0[:"2010"]), 2))
    for n, kw in (("rupiah bills on idle cash", dict(pk=Z["rp"][0])), ("third gold, third dollar, third rupiah", dict(pk=Z["third"][0])), ("rupiah bills, free to enter and leave", dict(pk=Z["rp"][0], pcost=0.)), ("costs x2", dict(k=2.)), ("costs x3", dict(k=3.)), ("one session late", dict(lag=1)), ("three sessions late", dict(lag=3)),
                  ("5 names", dict(N=5, wmax=.2)), ("5 names, half unit added at +1R", dict(N=5, wmax=.4, pyr=1., pmax=1, padd=.5)), ("20 names", dict(N=20, wmax=.05)), ("grown account, Rp 100m in 2006", dict(grow=True)), ("account Rp 1bn", dict(cap=1e9)), ("account Rp 5bn", dict(cap=5e9)), ("account Rp 20bn", dict(cap=2e10))): line(n, book(**kw)[0])
    hi = dict(P); hi["O"] = np.where(np.isfinite(P["O"]), .5 * P["O"] + .5 * P["H"], np.nan); lo = dict(P); lo["O"] = np.where(np.isfinite(P["O"]), .5 * P["O"] + .5 * P["L"], np.nan); line("every fill halfway open to low", book(P=lo)[0]); line("every fill halfway open to high", book(P=hi)[0])
    slip = dict(P); slip["tick"] = P["tick"] + .01; line("1% worse on every fill", book(P=slip)[0])
    T = T[T["in"] >= ix("2011-01-01")]; T["sym"] = F["cols"][T.j]; w = T.groupby("sym").pnl.sum().sort_values(ascending=False); print("trades", len(T), "mean % ", round(100 * (T.got / T.paid - 1).mean(), 1), "win", round((T.pnl > 0).mean(), 2), "R (stop 5 ATR)", round(T.r.mean(), 2), "mean without best 5% of trades", round(100 * (T.got / T.paid - 1).nsmallest(int(.95 * len(T))).mean(), 2), "best 10 names' share", round(w.head(10).sum() / w.sum(), 2), "days held", round((T.out - T["in"]).mean()))
    q = [c for c in w.index[:10]]; mask = ~np.isin(F["cols"], q); line("without its ten best names", book(s=s1 & mask[None])[0]); q20 = w.index[:20]; line("without its twenty best names", book(s=s1 & ~np.isin(F["cols"], q20)[None])[0])
    line("yearly best removed: none, 2021 and 2025 flat", (1 + r0.where(~r0.index.year.isin([2021, 2025]), 0)).cumprod()); d = r0["2026-12-01":]; print("December 2026 to", d.index[-1].date(), "book", round(100 * ((1 + d).prod() - 1), 2), "IHSG", round(100 * (P["X"][-1] / P["X"][ix("2026-12-01") - 1] - 1), 2))
    d = r0["2026-12-14":]; print("  of which never read before, 14 to 21 December:", round(100 * ((1 + d).prod() - 1), 2), "IHSG", round(100 * (P["X"][-1] / P["X"][ix("2026-12-14") - 1] - 1), 2)); O = T[T.out >= b - 1]; print("  held now:", O[["sym", "pnl"]].round(3).values.tolist())
    f2 = pd.concat([pd.read_parquet(ME.parents[1] / f"round18/idx_new/cache/{m}_F2.parquet")["eq"].pct_change() for m in ("design", "sealed")]).dropna(); f2 = f2[~f2.index.duplicated()]; v = sim(P, F, S["v10"], a, b, key=F["res"])[0].pct_change().fillna(0)
    D = pd.DataFrame({"LEAD": r0, "F2": f2, "v10": v}).loc[f2.index[0]:f2.index[-1]].fillna(0); print("correlation of days", D.corr().round(2).values.tolist(), "months", D.resample("ME").sum().corr().round(2).values.tolist())
    for c in D: show(f"{c} from 2021-04", D[c])
    for w1 in ((.5, .5, 0), (.7, .3, 0), (.4, .3, .3), (.5, 0, .5)): show(f"mix {w1}", (D * w1).sum(axis=1))

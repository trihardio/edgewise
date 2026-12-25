"""The Backup Book by family: crowds (four reads), Gate (ranks 1-100 and 101-200), Miner, Winner Picker, the 42-fact machine. A part is in for a half year when its past Sharpe is above 0; parts share their family equally, families get equal risk. Attack, plan input and returns files. This is the claim."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from b3 import *
from b2x import crash
FAM = {"crowds": ["lean", "leanB", "fade", "fadeB"], "gate": ["gate", "gate101"], "miner": ["miner"], "picker": ["picker"], "facts": ["nonflow"]}; ALLP = [k for v in FAM.values() for k in v]
def picks(pool=ALLP):
    pk = pd.DataFrame(0., d, pool)
    for a, b in zip(pd.date_range("2022-01-01", "2026-07-01", freq="6MS"), pd.date_range("2022-07-01", "2027-01-01", freq="6MS")): s = ret.loc[:a - pd.Timedelta(days=2), pool].apply(lambda v: sh(v.dropna()) if v.notna().sum() >= 120 else np.nan); pk.loc[(pk.index >= a) & (pk.index < b), s[s > 0].index] = 1.
    return pk
def fam(pk, skip=()):
    iv = IV.reindex(d); F_, r_ = {}, {}
    for f, ks in FAM.items():
        if f in skip: continue
        w = iv[ks].fillna(0) * pk[ks]; w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); F_[f] = sum(w[k].to_numpy()[:, None] * A_[k] for k in ks); r_[f] = V.account(F_[f], .0005)
    r_ = pd.DataFrame(r_); o_ = pd.DataFrame({f: pd.Series(np.abs(x).sum(1) > 0, d) for f, x in F_.items()}).reindex(r_.index); q = (1 / r_.where(o_).rolling(120, min_periods=60).std().shift(2)).where(o_); q = q.div(q.sum(axis=1).replace(0, np.nan), axis=0).reindex(d).fillna(0); return sum(q[f].to_numpy()[:, None] * F_[f] for f in F_)
if __name__ == "__main__":
    pk = picks(); M0 = fam(pk); W15, W20 = scale(M0, .15, 1.5), scale(M0, .20, 2.); a = rep("families, 15% swings (the claim)", W15); a20 = rep("families, 20% swings", W20); rep("  no choice: all nine parts", scale(fam(pk * 0 + 1), .15, 1.5)); rep("  plain gross, no swings target", M0)
    for f in FAM: rep("  without " + f, scale(fam(pk, (f,)), .15, 1.5), False)
    rep("  a day late", sh1(W15), False); rep("  two days late", sh1(sh1(W15)), False); pc = V.account(W15, .0005, detail=True)[3]; t = (d >= S0) & (d <= S1); o = np.argsort(-pc[t].sum(0)); print("best coins", " ".join(f"{V.C[i][:-4]}:{100*pc[t].sum(0)[i]:.0f}" for i in o[:8]), "of", round(100 * pc[t].sum()))
    for n in (5, 10, 20): W = W15.copy(); W[:, o[:n]] = 0; rep(f"  without its {n} best coins", W, False)
    rng = np.random.default_rng(1); nl = []; G0 = V.account(W15, .0005, 0.)[S0:S1]
    for _ in range(40):
        W = np.zeros(W15.shape)
        for y0 in range(2022, 2027):
            for hh in (1, 7): q = (d.year == y0) & ((d.month > 6) == (hh == 7)); c = np.flatnonzero(np.abs(W15[q]).sum(0) > 0); W[np.ix_(q, rng.permutation(c))] = W15[np.ix_(q, c)]
        nl.append(sh(V.account(W, .0005, 0.)[S0:S1]))
    print("same weights on other coins, before costs: median", round(np.median(nl), 2), "best of 40", round(max(nl), 2), "| the book", round(sh(G0), 2)); g = np.abs(W15[t]).sum(1); i = d.get_loc(pd.Timestamp("2025-10-10")); print("gross mean", round(g.mean(), 2), "95% day", round(np.percentile(g, 95), 2), "worst prices of 10 October 2025", round(100 * crash(W15[i], V.C)), "and at 20%:", round(100 * crash(W20[i], V.C)), "gross 95%", round(np.percentile(np.abs(W20[t]).sum(1), 95), 2), "that day", round(100 * a["2025-10-10"], 1)); fr = V.account(fw, .002)
    l2 = V.account(V.ban(y["live: B+G and G on OKX"].astype(float), bad), .001)["2023-11":S1]; e = a["2023-11":]; e = e * l2.std() / e.std() - l2; print("Flow Book daily", round(a.corr(fr), 2), "weekly", round(a.resample("W").sum().corr(fr.reindex(a.index).resample("W").sum()), 2), "| Lean two daily", round(a.corr(l2), 2), "gain over Lean two at equal swings since Nov 2023", round(e.mean() * 36500, 1), "t", round(tst(e), 1))
    print("green", *(round(100 * float((((1 + a).resample(f).prod() - 1) > 0).mean())) for f in ("D", "W", "ME")), "worst day", round(100 * a.min(), 1), a.idxmin().date(), "worst month", round(100 * ((1 + a).resample("ME").prod() - 1).min(), 1), "without 2025", round(st(a[a.index.year != 2025])["cagr"], 1), "without 2026", round(st(a[a.index.year != 2026])["cagr"], 1), "t", round(tst(a), 1), "days", len(a), "turnover", round(V.account(W15, .0005, detail=True)[1]["2022-06":].mean(), 3)); dec = V.account(W15, .0005)["2026-12-01":]; print("December to", dec.index[-1].date(), round(100 * ((1 + dec).prod() - 1), 1), "% without Picker and facts"); print({str(k)[:7]: " ".join(q for q in ALLP if pk.loc[k, q] > 0) for k in pd.to_datetime(["2022-07-01", "2023-01-01", "2023-07-01", "2024-01-01", "2024-07-01", "2026-07-01"])})
    a.rename("ret").rename_axis("date").to_csv(ME / "returns_backup_book.csv"); (ME / "returns_backup_book_15.csv").unlink(missing_ok=True); pd.DataFrame({"f15": a, "f15|2x": V.account(W15, .0005, 2.)[S0:S1], "f20": a20, "f20|2x": V.account(W20, .0005, 2.)[S0:S1]}).to_parquet(D / "b5.parquet"); np.savez_compressed(D / "b5_w.npz", W=W15.astype(np.float32)); pd.DataFrame(R0).to_parquet(D / "b5_all.parquet"); log(rows)

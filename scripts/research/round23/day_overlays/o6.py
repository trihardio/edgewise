"""The numbers that count: vanished names in, at most 4% of the US money in one name, a short is bought back when it is 50% up (filled at +87.5%, halts), 8% of the US money kept free. Also without the buy-back, and with half the edge."""
import final, o4, o2, auc6; from final import *
RD_ = pd.read_parquet(D / "roll_dead.parquet"); CAP, STOP, SLIP = .04, .5, .25; hl = None
def highs():
    import pyarrow.parquet as pq
    h = pq.read_table(H.parents[1] / "round22/review_ndx_stocks_in_play/data/p.parquet", columns=["sym", "d", "o", "h", "c"], filters=[("d", ">=", pd.Timestamp("2015-01-01")), ("adv", ">=", 5e7)]).to_pandas(); h["up"] = np.maximum(h.h, np.maximum(h.o, h.c)) / h.o - 1; h["d"] = h.d.astype("datetime64[us]"); return h[["d", "sym", "up"]]
def honest(src, stop=True, cap=CAP):
    x = RD_[(RD_.src == src) & (RD_.w >= FLOOR)].copy(); x["w"] = x.w.clip(upper=cap); x["d2"] = x.d.astype("datetime64[us]"); x = x.merge(hl.rename(columns={"d": "d2"}), on=["d2", "sym"], how="left"); q = (x.side < 0) & (x.up.fillna(0) >= STOP); x["hit"] = q
    if stop: x.loc[q, "e"] = STOP + SLIP * (1 + STOP) - x.sday[q]
    return x
if __name__ == "__main__":
    hl = highs(); W = world(0); final.W = o4.W = W; final.rows = rows = []; plain = o4.prep if hasattr(o4, "prep") else None
    def setp(**k): final.prep = lambda s: honest(s, **k)
    A = {0: [], 1: []}
    for i in range(5):
        x = honest(f"own{i}"); a, b = (account(x, x.w.to_numpy(), o2.days, 37_000., m) for m in (1., 2.)); A[0].append(a.ret); A[1].append(b.ret); print(f"own{i} alone {st(a.ret)} | 2x {st(b.ret)} | since 2022 {st(a.ret, '2022')}, 2x {st(b.ret, '2022')} | names {a.n.mean() / 2:.1f} days {(a.n > 0).mean():.2f} gross {(a.L + a.S).mean():.2f} most {(a.L + a.S).max():.2f} short {a.S.mean():.2f} | bought back {int(x.hit.sum())} of {len(x)} | {auc5.yrs(a.ret)}")
    f = lambda k, s: round(np.mean([auc5.sh(r[s:]) for r in A[k]]), 2); g = lambda k: round(np.mean([100 * ((1 + r).prod() ** (252 / len(r)) - 1) for r in A[k]]), 1); print("five draws: a year", g(0), "2x", g(1), "Sharpe", f(0, "2015"), f(1, "2015"), "since 2022", f(0, "2022"), f(1, "2022"))
    for a in ("steady", "aggressive", "moonshot"):
        b, _ = go(a, "finished account", (), cush=False); setp()
        for i in range(5 if a != "moonshot" else 2): _, o = go(a, f"honest draw {i}", ("day",), b, day=f"own{i}", night=None); (a == "steady") and [o["day"][k].rename("ret").rename_axis("date").to_csv(D / f"honest_{i}_{k + 1}x.csv") for k in (0, 1)]
        go(a, "honest draw 1 and Fix Clock 3x", ("day", "fix"), b, day="own1", night=None)
        if a != "moonshot": setp(stop=False); go(a, "draw 1, no buy-back", ("day",), b, day="own1", night=None); setp(stop=False, cap=9.); go(a, "draw 1, no cap, no buy-back", ("day",), b, day="own1", night=None)
    pd.DataFrame(rows).to_csv(D / "o6.csv", index=False)

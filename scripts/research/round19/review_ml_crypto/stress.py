from sim import *
L = "./scripts/research/round19/ml_crypto/"
y0 = days.get_loc(pd.Timestamp("2022-01-01", tz="UTC")); ix = days[y0:]
O1 = al(rd("open1")); r1 = (O1.shift(-1) / O1 - 1).where(O1.shift(-1).notna(), C / O1 - 1).to_numpy("float32")
btc = RET["BTCUSDT"].to_numpy()[y0:]; mk = RET.where((RANK.shift(1) <= 100)).mean(axis=1).to_numpy()[y0:]
def p(n, r): print(f"{n:34}", *stat(r, ix).values(), flush=True)
for nm in ("chooser", "average"):
    w = np.load(f"data/F_{nm}.npy"); r = run(w)[y0:]; p(nm, r)
    lab = pd.read_csv(L + f"returns_ml_{nm}_gross1.csv").ret.to_numpy(); p("  lab's series", lab); print("  corr with lab", np.corrcoef(r, lab)[0, 1].round(3))
    p("  2x cost", run(w, 2)[y0:]); p("  3x cost", run(w, 3)[y0:])
    alt = np.where(COST > .001, .003, COST); p("  alts 0.30% a side", run(w, 1, alt)[y0:])
    p("  fill 01:00 not 00:00", run(w, R=r1)[y0:])
    wl = np.vstack([np.zeros((1, w.shape[1])), w[:-1]]); p("  one day late", run(wl)[y0:])
    px = (w * np.nan_to_num(RET.to_numpy())).sum(1)[y0:]; print("  beta BTC %.3f mkt %.3f"%(np.cov(r, btc)[0,1]/btc.var(), np.cov(r, mk)[0,1]/mk.var()), "net exposure %.3f gross %.2f"%(w[y0:].sum(1).mean(), np.abs(w[y0:]).sum(1).mean()))
    c = (w * (np.nan_to_num(RET.to_numpy()) - FUND.to_numpy()))[y0:]
    long_, short_ = np.where(w[y0:] > 0, c, 0).sum(), np.where(w[y0:] < 0, c, 0).sum(); print("  sum of daily pnl: longs %.2f shorts %.2f"%(long_, short_))
    by = pd.Series(c.sum(0), coins).sort_values(); print("  top coins", by.tail(5).round(3).to_dict(), "worst", by.head(3).round(3).to_dict(), "total", by.sum().round(2))
    for n in (10, 30): w2 = w.copy(); w2[:, by.index[-n:].map(lambda s: coins.get_loc(s))] = 0; p(f"  without best {n} coins", run(w2)[y0:])
    w3 = w * (np.abs(w) > 0); d = pd.Series(r, ix); top = d.nlargest(20).sum(); print("  best 20 days sum %.2f of %.2f"%(top, d.sum()))
    e = d[d.index.year != 2026]; print("  without 2026", stat(e.to_numpy(), e.index)); e = d[d.index.year != 2022]; print("  without 2022", stat(e.to_numpy(), e.index))
    cap = np.clip(np.nan_to_num(RET.to_numpy()), -.5, .5); p("  daily moves capped at 50%", run(w, R=cap)[y0:])

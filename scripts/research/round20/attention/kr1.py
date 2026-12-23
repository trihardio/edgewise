"""Korea, fresh market: the IDX rule exactly as it stands (480 versions, rolling five), on Korean stocks with a Korean Wikipedia article, delisted ones included. Views to 19:59 UTC of session day t are out by
23:40 UTC, KRX opens at 00:00 UTC. Costs as on IDX (0.15% buy, 0.25% sell with tax, one tick a side), 30% price limits. kr1.py check | run | luck SEED N"""
import idx3 as M
from idx3 import np, pd, ME, st, show, yrs, log
import sys
m = pd.read_csv(ME / "data/map_kr2.csv", dtype=str); m["id"] = m.id.str.zfill(6)
def yr(f):
    x = pd.read_parquet(f); x["val"] = x.Amount if "Amount" in x else x.Volume * x.Close.astype("f8"); return x.loc[x.Code.isin(m.id), ["Date", "Code", "Open", "Close", "Changes", "val"]]


p = pd.concat([yr(f) for f in sorted((ME / "data/marcap").glob("20??.parquet"))]).drop_duplicates(["Date", "Code"])
g = lambda k: p.pivot(index="Date", columns="Code", values=k).astype("f8"); ro, rc, ch, val = (g(k) for k in ("Open", "Close", "Changes", "val")); idx, cols = pd.DatetimeIndex(rc.index), list(rc); T, N = rc.shape; val = val.fillna(0)
R = (rc / (rc - ch).where(rc > ch) - 1).fillna(0); raw_c = rc.ffill(); Cf = (1 + R).cumprod(); Cf = (Cf / Cf.iloc[-1] * raw_c.iloc[-1]).where(rc.notna().cumsum() > 0); adj = Cf / raw_c    # splits and rights taken out through the exchange's own daily change
alive = (rc > 0) & (val > 0); o, c = (ro * adj).where(alive & (ro > 0)), Cf.where(alive); C = c; pc = Cf.shift(1); valm = val.rolling(20).median(); lr = np.log(Cf).diff().fillna(0)
rq = raw_c.fillna(1).to_numpy(); old = (idx < "2023-01-25")[:, None]
tk = np.select([rq < 1000, rq < 2000, rq < 5000, rq < 10000, rq < 20000, rq < 50000, rq < 100000, rq < 200000, rq < 500000], [1 + 0 * old, np.where(old, 5, 1), 5 + 0 * old, 10 + 0 * old, np.where(old, 50, 10), 50 + 0 * old, 100 + 0 * old, np.where(old, 500, 100), 500 + 0 * old], 1000); tick = tk / rq
cal = pd.date_range("2015-05-02", idx[-1]); pos = cal.searchsorted(idx, side="right") - 1; ok = pos >= 0; V = pd.DataFrame(0., cal, cols)
for f in (ME / "data/wiki_kr").glob("*.parquet"): a = pd.read_parquet(f); a["id"] = a.id.astype(str).str.zfill(6); x = a.pivot_table(index="d", columns="id", values="h", aggfunc="sum"); x.index = pd.to_datetime(x.index); V = V.add(x.reindex(index=cal, columns=cols).fillna(0), fill_value=0)
V = V[cols]; m28 = V.rolling(28).mean(); v3 = V.rolling(3).sum(); live = m28 >= 3
F = {"a3": np.log((v3 + 6) / (sum(v3.shift(7 * i) for i in range(1, 9)) / 8 + 6)), "a28": np.log((m28 + 2) / (V.rolling(84).mean().shift(28) + 2)), "yoy28": np.log((m28 + 2) / (m28.shift(364) + 2))}
un = ((valm > 2e9) & (rc.notna().cumsum() > 60) & (raw_c >= 1000)).to_numpy()
M.OO, M.C, M.Cf, M.tick, M.valm, M.un, M.idx, M.cols, M.T, M.N = o.to_numpy(), c.to_numpy(), Cf.to_numpy(), tick, valm.to_numpy(), un, idx, cols, T, N; M.ratio = (1 / adj / 100).to_numpy()   # one share is a lot in Korea
M.ara = (o >= pc * 1.29).to_numpy(); M.nosell = ((o <= pc * .71) & (c <= pc * .71)).to_numpy(); M.ma = {k: Cf.rolling(k, min_periods=k).mean().to_numpy() for k in (20, 50)}; M.lo20 = Cf.rolling(20).min().shift(1).to_numpy()
br = (Cf > Cf.rolling(50).mean()).where(un).mean(axis=1).to_numpy(); hh = lambda k: (Cf > Cf.rolling(k, min_periods=k).max().shift(1)).to_numpy(); sd = np.sqrt((lr ** 2).rolling(60).mean()).shift(1); EV = {"new250": hh(250), "new50": hh(50), "bigup": (lr > 2.5 * sd).to_numpy()}; EV["any"] = EV["new50"] | EV["bigup"]
M.br, M.EV, M.F, M.live, M.pos, M.ok = br, EV, F, live, pos, ok
import idx8 as G                                                                              # noqa: E402  (binds the arrays above)
G.EV, G.bull, G.un, G.ok, G.N = EV, br > .5, un, ok, N; raw = {k: x.where(live).to_numpy()[np.maximum(pos, 0)] for k, x in F.items()}; A = G.pct(raw)
if __name__ == "__main__":
    r1 = Cf.pct_change(); mode = sys.argv[1]
    if mode == "check":
        print("stocks", N, idx[0].date(), idx[-1].date(), "tradable by year", pd.Series(un.sum(1), idx).groupby(idx.year).mean().round().astype(int).to_dict()); print("with attention", pd.Series((un & np.isfinite(A["a3"])).sum(1), idx).groupby(idx.year).mean().round().astype(int).to_dict())
        print("moves over 31%", (r1.abs() > .31).sum(axis=1).groupby(idx.year).sum().to_dict(), "flat share", (r1 == 0).where(un).stack().groupby(level=0).mean().groupby(lambda t: t.year).mean().round(3).to_dict())
    elif mode == "run":
        rr = np.nan_to_num((o.ffill().shift(-1) / o.ffill() - 1).clip(-.35, .35).to_numpy()); xs = rr - np.nan_to_num(np.nanmean(np.where(un, rr, np.nan), 1))[:, None]; cx = np.vstack([np.zeros((1, N)), np.cumsum(xs, 0)]); a0 = idx.searchsorted(pd.Timestamp("2016-07-01"))
        for ev, E in EV.items():
            i, k = np.nonzero(E & un); q = (i >= a0) & (i < T - 6) & np.isfinite(A["a3"][i, k]); i, k = i[q], k[q]
            for at in ("a3", "yoy28"):
                s = A[at][i, k]; out = []
                for lo, hi in ((0, .34), (.34, .67), (.67, 1.1)):
                    z = (s >= lo) & (s < hi); d = pd.DataFrame({"i": i[z], **{H: cx[np.minimum(i[z] + 1 + H, T), k[z]] - cx[i[z] + 1, k[z]] for H in (5, 21)}}).groupby("i").mean(); out.append(f"n{z.sum():5} " + " ".join(f"{H}d {100 * d[H].mean():+5.2f}%({d[H].mean() / d[H].std() * (len(d) / (1 if H == 5 else 4)) ** .5:+4.1f})" for H in (5, 21)))
                print(f"{ev:6} {at:5} low {out[0]} | mid {out[1]} | high {out[2]}", flush=True)
        D = G.grid(A); D.to_parquet(ME / "out/kr1.parquet"); [log("kr_break_att", k, D[k], 246) for k in D]; rng = np.random.default_rng(1); has = np.isfinite(A["a3"]); z = {k: np.where(has, rng.random((T, N)), np.nan) for k in A}; B = G.grid(z)
        for nm, Z in (("attention", D), ("random pick, same number", B)): show(f"rolling 5, {nm}", G.chain(Z), 246); show(f"  mean of 480, {nm}", Z.mean(axis=1)["2019":], 246)
        G.chain(D).rename("ret").rename_axis("date").to_csv(ME / "out/kr_roll5.csv"); show("all tradable, equal, no cost", pd.Series(np.nan_to_num(np.nanmean(np.where(un, rr, np.nan), 1)), idx)["2019":], 246)
    else:
        rng = np.random.default_rng(int(sys.argv[2])); art = np.flatnonzero(np.isfinite(raw["a3"]).any(0)); rows = []
        for i in range(int(sys.argv[3])):
            p = np.arange(N); p[art] = rng.permutation(art); D = G.grid(G.pct({k: x[:, p] for k, x in raw.items()})); a, b = st(G.chain(D), 246), st(D.mean(axis=1)["2019":], 246); rows.append(dict(roll_sr=a["sr"], roll_cagr=a["cagr"], mean_sr=b["sr"], mean_cagr=b["cagr"])); pd.DataFrame(rows).to_csv(ME / f"out/kr1_luck_{sys.argv[2]}.csv", index=False)

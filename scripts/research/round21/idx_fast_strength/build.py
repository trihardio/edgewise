"""Official daily summary (2020 on) lined up with round 20's IDX arrays: day average, closing bid and offer, number of trades, value. float32, sessions x stocks."""
from fs import *; import glob
R = ME.parents[1]; c = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value", "freq", "bid", "offer", "bid_vol", "offer_vol"]
x = pd.concat([pd.read_parquet(f, columns=c) for f in sorted(glob.glob(str(R / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ME.parents[3] / "data/cache/brief/idx_official.parquet", columns=c)], ignore_index=True)
x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x.drop_duplicates(["date", "code"], keep="last"); pos = {s[4:]: j for j, s in enumerate(COLS)}; x = x[x.code.isin(pos) & x.date.isin(IDX)]; ii, jj = IDX.get_indexer(x.date), x.code.map(pos).to_numpy()
def w(v): a = np.full((T, N), np.nan, "float32"); a[ii, jj] = v; return a
raw = w(x.close); C, Rq = m("C"), m("R"); ok = np.isfinite(raw) & np.isfinite(Rq) & (Rq > 0); print("quoted price R equals official close:", np.mean(np.abs(raw[ok] / Rq[ok] - 1) < .002).round(4))
vol, val = w(x.volume), w(x.value); vw = np.where(vol > 0, val / np.where(vol > 0, vol, 1), np.nan); hi, lo = w(x.high), w(x.low); bad = (vw > hi * 1.001) | (vw < lo * .999); print("day average outside the range", np.nanmean(bad[vol > 0]).round(5)); vw[bad] = np.nan
adj = C / raw; np.save(D / "VW.npy", (vw * adj).astype("float32"))
b, o = w(x.bid), w(x.offer); sp = np.where((b > 0) & (o > b), (o - b) / raw, np.nan); np.save(D / "sp.npy", sp.astype("float32")); np.save(D / "freq.npy", w(x.freq)); np.save(D / "val.npy", val); np.save(D / "nobid.npy", (~(b > 0)) & np.isfinite(raw)); np.save(D / "nooff.npy", (~(o > 0)) & np.isfinite(raw))
np.save(D / "bv.npy", w(x.bid_vol) * raw); np.save(D / "ov.npy", w(x.offer_vol) * raw)
y = pd.Series(IDX.year[ii]); of = x.open.to_numpy(); O = m("O")
for q in range(2020, 2027):
    k = YR == q; u = m("U")[k]; print(q, "rows", int((y == q).sum()), "open zero %", round(100 * np.mean(of[y.to_numpy() == q] <= 0), 1), "| in pool: names", round(u.sum(1).mean()), "VW missing %", round(100 * np.isnan(np.load(D / 'VW.npy', mmap_mode='r')[k][u]).mean(), 2), "spread median %", round(100 * np.nanmedian(sp[k][u]), 2), "tick median %", round(100 * np.nanmedian(m('tick')[k][u]), 2), "O missing %", round(100 * np.isnan(O[k][u]).mean(), 2), "O==prevC %", round(100 * np.nanmean(O[k][1:][u[1:]] == C[k][:-1][u[1:]]), 1))

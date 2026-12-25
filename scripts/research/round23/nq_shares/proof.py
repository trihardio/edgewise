"""Truncation proof of the share rule: everything after a random check is replaced by noise, on both funds; the wanted position up to that check must not move."""
from claim import *
if __name__ == "__main__":
    ps, R, r, ws = setup(); q, w1 = rule(ps, ws); a = (q["NQ"]["band"] + q["NQ"]["fade"]); n0 = q["NQ"]["night"]; days = q["NQ"]["days"]; g = np.random.default_rng(11); bad = badn = 0; K = 40; z = {t: dict(np.load(shares.D / f"grid_{s}.npz")) for t, s in shares.TAGS.items()}; TG = dict(shares.TAGS)
    for _ in range(K):
        i = int(g.choice(np.flatnonzero(days >= "2020-01-01")[:-2])); j = int(g.integers(6, 75)); d = days[i]
        for t in TG:
            y = {k: v.copy() for k, v in z[t].items()}; r0 = pd.DatetimeIndex(y["days"]).get_loc(d)
            for c in ("open", "high", "low", "close", "volume", "pv"): y[c] = y[c][:r0 + 1].copy(); y[c][r0, lib.B0 + j + 1:] *= 1 + g.normal(0, .05, y[c].shape[1] - lib.B0 - j - 1)
            y["days"] = y["days"][:r0 + 1]; y["open1"] = y["open1"][:r0 + 1]; np.savez(shares.D / f"grid_TMP{t}.npz", **y); shares.TAGS[t] = f"TMP{t}"
            for k in ("1d",):
                f = shares.D / f"yh/TMP{t}_{k}.parquet"
                if not f.exists(): pd.read_parquet(shares.D / f"yh/{TG[t]}_{k}.parquet").to_parquet(f)
        p2 = {t: shares.market(t) for t in TG}; b, _ = rule(p2, ws); shares.TAGS.update(TG); l = np.flatnonzero(b["NQ"]["days"] == d)
        x = (b["NQ"]["band"] + b["NQ"]["fade"])[l[0]] if len(l) else None; bad += x is None or not np.allclose(x[:j + 1], a[i][:j + 1]); badn += not np.allclose(b["NQ"]["night"][l[0]], n0[i]) if len(l) else 1
    print(f"truncation: {K - bad} of {K} day positions and {K - badn} of {K} night sizes unchanged")
    for f in list(shares.D.glob("grid_TMP*")) + list((shares.D / "yh").glob("TMP*")): f.unlink()

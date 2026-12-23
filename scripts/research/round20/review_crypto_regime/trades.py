"""Independent rebuild, step 3: every possible daily sale (coin x entry day x structure) with listed strikes, priced three ways.
pre  = smile of prints 08:00-12:00 (before the order); post = smile of prints 12:00-16:00 (after it); hit = the real print after 12:00 at the hour's worst price."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import ndtr
H = Path(__file__).resolve().parent; R19 = H.parents[1] / "round19"; D = R19 / "options/data"; RV = R19 / "review_options"
sys.dont_write_bytecode = True; sys.path.insert(0, str(RV))
from extract import black
from book import smile, vol
Y = 365.0; NOW = pd.Timestamp("2026-12-22 08:00", tz="UTC")
LEGS = {"PS": [(-1, .3, -1), (-1, .1, 1)], "IC": [(-1, .3, -1), (-1, .1, 1), (1, .3, -1), (1, .1, 1)], "IB": [(-1, .5, -1), (-1, .1, 1), (1, .5, -1), (1, .1, 1)]}
ERA = {2019: 2, 2020: 1.75, 2021: 1.5, 2022: 1.3, 2023: 1.1}  # early-year spread markup, same as the round 19 review
def half(ad, yr): return (5.0 if ad > .28 else 4.5 if ad > .15 else 2.0) * 1e-4 * ERA.get(yr, 1)

def run(coin):
    w = pd.read_parquet(H / f"data/bars_{coin}.parquet"); P = pd.read_parquet(D / f"perp_{coin}.parquet").perp; X = pd.read_parquet(D / f"delivery_{coin}.parquet").delivery
    w["t"] = w.day + pd.to_timedelta(w.h, unit="h"); a = P.reindex(w.t).values; b = P.reindex(w.t + pd.Timedelta(hours=1)).values; w["S"] = np.where(np.isfinite(b), (a + b) / 2, a)
    w["ty"] = ((w.exp + pd.Timedelta(hours=8)) - w.t).dt.total_seconds() / 86400 / Y - .5 / 24 / Y; w = w[w.S.notna()]
    I = pd.read_parquet(D / f"inst_{coin}.parquet"); o = pd.read_parquet(RV / f"data/inst_open_{coin}.parquet").rename(columns={"e": "exp"}); o["cre"] = pd.to_datetime(o.creation_timestamp, unit="ms", utc=True)
    I = pd.concat([I[I.exp < "2026-12-23"], o]); IG = dict(tuple(I.groupby(I.exp.dt.normalize()))); out = []
    for (exp, day), q in w.groupby(["exp", "day"]):
        t = day + pd.Timedelta(hours=12); S0 = P.get(t, np.nan); e8 = exp + pd.Timedelta(hours=8); tau = (e8 - t).total_seconds() / 86400 / Y
        if not np.isfinite(S0) or exp not in IG: continue
        ii = IG[exp]; Ks = np.sort(ii[ii.cre <= t].strike.unique())
        if len(Ks) < 4: continue
        live = e8 > NOW; xe = np.nan if live else X.get(e8, np.nan)
        if not live and not np.isfinite(xe): continue
        q = q.assign(h=q.h.astype(float)); pre = q[(q.h >= 8) & (q.h < 12)]; pre = pre if len(pre) >= 12 else q[q.h < 12]; post = q[(q.h >= 12) & (q.h < 16)]; post = post if len(post) >= 12 else q[(q.h >= 12) & (q.h < 20)]
        ms = smile(pre, tau) if len(pre) >= 6 else None
        if ms is None: continue
        mp = smile(post, tau) if len(post) >= 8 else None
        F = S0 * np.exp(ms[1]); sv = vol(ms, F, Ks, tau); Fp = F if mp is None else S0 * np.exp(mp[1]); svp = None if mp is None else vol(mp, Fp, Ks, tau)
        late = q[(q.h >= 12) & (q.h < 20)]
        for k, L in LEGS.items():
            rec = []; atm = None; hit = 0.; ok = True
            for cp, dl, sd in L:
                sq = sv * np.sqrt(tau); ad = ndtr(cp * (np.log(F / Ks) / sq + sq / 2)); j = int(np.argmin(np.abs(ad - dl)))
                if dl == .5: j = atm if atm is not None else j; atm = j
                K = Ks[j]; p = float(black(F, K, tau, sv[j], cp)); pp = np.nan if mp is None else float(black(Fp, K, tau, svp[j], cp)); pay = np.nan if live else max(cp * (xe - K), 0) / S0
                z = late[(late.K == K) & (late.cp == cp)]
                if len(z):   # exact strike, first hour it printed, worst price of that hour, repriced to nothing: real fill at real spot
                    z = z.sort_values("h").iloc[0]; px = z.high if sd > 0 else z.low; hit += sd * (max(cp * (xe - K), 0) / z.S - px) if not live else np.nan
                else: ok = False
                rec.append((cp, K, sd, float(sv[j]), p, pp, half(ad[j], day.year), pay, float(ad[j])))
            if len({(r[0], r[1]) for r in rec}) < len(rec): continue
            fee = lambda c: sum(min(3e-4, .125 * r[c]) for r in rec); dv = 0 if live else sum(min(1.5e-4 * xe / S0, .125 * r[7]) for r in rec)
            sp = lambda c: sum(min(r[6], .5 * max(r[c], 1e-4)) for r in rec); cr = lambda c: -sum(r[2] * r[c] for r in rec); py = sum(r[2] * r[7] for r in rec)
            wid = max(abs(a[1] - b[1]) for a in rec for b in rec if a[0] == b[0]) / S0
            out.append(dict(c=coin, day=day, exp=exp, n=(exp - day).days, k=k, S0=S0, live=live, cr_pre=cr(4), cr_post=cr(5), pay=py, sp=sp(4), fee=fee(4), dv=dv, wid=wid, hit=hit if ok else np.nan, npre=len(pre), npost=len(post), b=ms[1], legs=[list(map(float, r)) for r in rec]))
    d = pd.DataFrame(out); d.to_parquet(H / f"data/trades_{coin}.parquet"); g = d[~d.live]
    print(coin, len(d), "with post", d.cr_post.notna().mean().round(3), "with real prints", g.hit.notna().mean().round(3), "| credit bp pre/post", (g.groupby("k")[["cr_pre", "cr_post", "sp", "fee", "dv"]].mean() * 1e4).round(1).to_dict("index"))
if __name__ == "__main__": run(sys.argv[1])

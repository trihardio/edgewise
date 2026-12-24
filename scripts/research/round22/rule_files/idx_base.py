"""The 18 daily IDX files exactly as written: one Rp 100 million account each (1% risk a trade, 20% a stock, as config and the files say),
median of 9 random orders of same-day signals, 2010 to 21 December 2026. Also at double costs, and random entries with the file's own exits."""
import json

from base import *  # noqa: F403

m = panel(); T = Table(m)
liq = m["liq"].to_numpy()
x = m["X"].pct_change().fillna(0)["2010-01-01":]
print("IHSG price only", stats(x), years(x), flush=True)
out, R = {}, {}
rng = np.random.default_rng(22)
for stem in DAILY:
    z = np.load(DATA / f"sig_{stem}.npz"); sig = {k: z[k] for k in z.files}; man = manage_of(spec_of(stem))
    start = "2022-01-01" if "foreign" in stem else "2010-01-01"
    t = trades(T, sig, man); a1, a2 = trades(T, sig, man, every=True), trades(T, sig, man, cost=2., every=True)
    i0 = T.days.searchsorted(pd.Timestamp(start)); u = t[t.tin >= i0]
    s0, s = med(T, a1, 9, start=start); s2, _ = med(T, a2, 3, start=start)
    # luck: as many entries a day, any liquid stock that day, the file's own stop, exits and management; the stop distance is 3 ATR for all files
    per = (sig["ent"] & liq).sum(axis=1); ent = np.zeros_like(liq)
    for d in np.flatnonzero(per):
        c = np.flatnonzero(liq[d] & np.isfinite(sig["sd"][d])); ent[d, rng.choice(c, min(per[d], len(c)), replace=False)] = True
    r0, _ = med(T, trades(T, dict(ent=ent, xl=sig["xl"], sd=sig["sd"]), man, every=True), 5, start=start)
    late = s["2022-01-01":]; mid = s["2018-01-01":]
    out[stem] = dict(trades=len(u), days=int(u.sig.nunique()), win=round(100 * float((u.ret > 0).mean()), 1), avgR=round(float(u.R.mean()), 3), avg=round(100 * float(u.ret.mean()), 2),
                     held=round(float((u.tout - u.tin).mean()), 1), **s0, y18=stats(mid)["cagr"], y22=stats(late)["cagr"], sh22=stats(late)["sh"], c2=s2["cagr"], rnd=r0["cagr"], rnd_sh=r0["sh"], years=years(s))
    R[stem] = s
    print(stem, {k: v for k, v in out[stem].items() if k != "years"}, flush=True); print("   ", years(s), flush=True)
pd.DataFrame(R).to_parquet(DATA / "base_idx.parquet"); json.dump(out, open(DATA / "base_idx.json", "w"))

"""Rolling test of the stop rule every account carries (closed for good at 1.25 x its worst fall so far, 15% at least) against a stop set at the fall a sound book of that swing
shows in 1 year out of 10, and against no stop. Every returns file of rounds 19 to 22, good and dead ideas alike, near copies left out. The stop is set once, on the first two years, as when an account opens."""
import env, numpy as np, pandas as pd
RS, S = env.HERE.parents[1], []
for f in sorted(RS.glob("round*/*/returns_*.csv")):
    if not f.parts[-3] in ("round19", "round20", "round21", "round22") or "portfolio" in str(f): continue
    try: d = pd.read_csv(f); r = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True).dt.tz_localize(None).dt.normalize()).dropna()
    except Exception: continue
    r = r.groupby(level=0).sum()[r.ne(0).groupby(level=0).any().cummax()].asfreq("D").fillna(0).astype("float32")
    if len(r) > 1460 and r.std() > 0 and r.min() > -.9 and r.abs().max() < 1.5: S.append((str(f.relative_to(RS)), r))
W = pd.DataFrame({n: r.resample("W").sum() for n, r in S}); C = W.corr(min_periods=100).abs().to_numpy(); keep = []
for i in range(len(S)):
    if not any(C[i, j] > .9 for j in keep): keep.append(i)
S = [S[i] for i in keep]; print(len(S), "different series of four years and more", flush=True)
rng = np.random.default_rng(1); T, rows = 730, []
def fall(x): e = np.cumsum(np.log1p(x), axis=-1); return 1 - np.exp((e - np.maximum(np.maximum.accumulate(e, axis=-1), 0)).min(axis=-1))
for n, r in S:
    a, b = r.iloc[:T].to_numpy(np.float64), r.iloc[T:].to_numpy(np.float64); k = min(len(b), 1095); b = b[:k]
    plan = .5 * a.mean(); i = (rng.integers(0, T - 21, (1500, 18))[:, :, None] + np.arange(21)).reshape(1500, -1)[:, :365]
    old, new = max(.15, 1.25 * float(fall(a))), max(.10, float(np.quantile(fall(np.clip(a - a.mean() + plan, -.95, None)[i]), .9)))
    e = np.cumsum(np.log1p(b)); under = 1 - np.exp(e - np.maximum(np.maximum.accumulate(e), 0)); vol = a.std() * 365.25 ** .5
    row = dict(name=n, start=r.index[T], before=a.mean() * 365.25 / vol, vol=vol, old=old, new=new, none=e[-1] / k * 365.25 / vol)
    for w, h in (("old", old), ("new", new)):
        hit = np.argmax(under >= h) if (under >= h).any() else None; row |= {f"hit_{w}": hit is not None, f"r_{w}": (e[hit] if hit is not None else e[-1]) / k * 365.25 / vol, f"after_{w}": (e[-1] - e[hit]) / max(k - hit, 30) * 365.25 / vol if hit is not None else np.nan}
    rows.append(row)
t = pd.DataFrame(rows); t.to_csv(env.HERE / "data" / "stop_rule.csv", index=False)
def say(x, what): print(f"{what}: {len(x)} books | ended: old {100*x.hit_old.mean():.0f}%, new {100*x.hit_new.mean():.0f}% | return a year in units of the swing: old {x.r_old.mean():.3f}, new {x.r_new.mean():.3f}, no stop {x.none.mean():.3f} | after the old stop an ended book went on to make {x.after_old.mean():.2f} (in profit {100*(x.after_old.dropna()>0).mean():.0f}%), after the new {x.after_new.mean():.2f} ({100*(x.after_new.dropna()>0).mean():.0f}%) | stop, middle: old {100*x.old.median():.0f}%, new {100*x.new.median():.0f}%")
say(t, "all"); say(t[t.before > .5], "good first two years (Sharpe over 0.5)"); say(t[t.before <= .5], "poor first two years"); say(t[t.none < 0], "losers of the next three years"); d = (t.r_new - t.r_old)[t.before > .5]; print("new minus old, good ones: %.3f, t %.1f (books are alike, so the true t is lower)" % (d.mean(), d.mean() / d.std() * len(d) ** .5))

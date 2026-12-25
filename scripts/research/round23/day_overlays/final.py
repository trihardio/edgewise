"""Final numbers. 8% of the US money always free. Order in a day: the night's picks leave in the opening auction, the morning's picks enter there (both counted at once), the day half gets what is left from 10:00, the night's picks enter in the closing auction on the margin the US books leave. Fix Clock 3x beside it (0.5 bp a trading day dearer)."""
from o5 import *
import o4, o2, o3
CUSH, RATE = .08, .5; NP = pd.read_parquet(D / "roll_night.parquet"); NP = NP[NP.w >= FLOOR]; ST = {}
def size(x, fr, most): return (fr / (RATE * most)).clip(0, 1.).reindex(o2.days, method="ffill")
def mk(a, day="own1", night="own4", us=37_000.):
    c_, fc, fu = ACC[a]; R = W[0]; EX.clear(); f0 = (free(R, c_, fc, fu, night=True) - CUSH).clip(lower=0); out = {}; ex = pd.Series(CUSH, o2.days)
    if night: x = NP[NP.src == night]; x = x[x.d.isin(o2.days)]; s = size(x, f0, .75); q = [account(x, x.w.to_numpy() * s.reindex(x.d).to_numpy(), o2.days, us, m, loss=0.) for m in (1., 2.)]; gap = pd.Series(o2.days, o2.days).diff().dt.days.fillna(1); r = [z.ret - z.L * .05 / 360 * gap - z.L * .003 / 252 for z in q]; mn = RATE * (q[0].L + q[0].S) + .3 * (q[0].L - q[0].S).abs(); out["night"] = (*r, mn, q[0])
    else: mn = pd.Series(0., o2.days)
    if day: x = prep(day); s = size(x, (f0 - mn.reindex(f0.index).fillna(0)).clip(lower=0), .8); q = [account(x, x.w.to_numpy() * s.reindex(x.d).to_numpy(), o2.days, us, m) for m in (1., 2.)]; md = RATE * (q[0].L + q[0].S) + .3 * (q[0].L - q[0].S).abs(); out["day"] = (q[0].ret, q[1].ret, md, q[0]); ex = ex + md
    EX["m"] = ex; return out
def go(a, name, parts, base=None, cush=True, green=False, **k):
    c_, fc, fu = ACC[a]; EX.clear(); OVER.clear(); out = mk(a, **k) if cush else {}; V = put_day(*W, NEW, c_, fc, fu, moc=True); cut = STATE["cut"]; menu = NEW + ["dayh"]; ms = STATE["room"]["2022":].mean()
    for p in parts:
        if p == "fix": r1, r2, h = o3.bk(3., .5)(W[0], c_, fc, fu)
        else: r1, r2 = out[p][:2]; h = .5
        V = margin(V, "x" + p, r1, r2, h); menu = menu + ["x" + p]
    r = row(V, name, menu, c_, fc, fu, "net", KEEP[a], green=green); o = dict(account=a, book=name, day_half_size=round(float(ms), 2), cut=cut, plan=float(r["plan"]), lo5=float(r["lo"]), hi5=float(r["hi"]), bad=float(r["bad"]), wmbad=float(r["wmbad"]), half=float(r["half"]), plan2=float(r["plan2"]), bad2=float(r["bad2"]), tested=float(r["t_yr"]), tsr=float(r["t_sr"]), tdd=float(r["t_dd"]))
    if base is not None: ad = add(r, base); g, g2 = gain(r["x"], base["x"]), gain(r["x2"], base["x2"]); o |= dict(add=ad[0], a_lo=ad[1], a_hi=ad[2], add2=float(add(r, base, True)), gain=float(g["gain"]), glo=float(g["glo"]), ghi=float(g["ghi"]), t=float(g["t"]), gain2=float(g2["gain"]))
    if green: o |= {q: float(r[q]) for q in r if q.startswith("g_")}
    print({q: (round(v, 2) if isinstance(v, float) else v) for q, v in o.items()}, flush=True); rows.append(o); return r, out
if __name__ == "__main__":
    W = world(0); o4.W = W; rows = []
    for a in ("steady", "aggressive", "moonshot"):
        b, _ = go(a, "finished account", (), cush=False, green=True); go(a, "8% kept free, nothing else", (), b, day=None, night=None); _, od = go(a, "+ day picks", ("day",), b, night=None); _, on = go(a, "+ night picks", ("night",), b, day=None); go(a, "+ Fix Clock 3x", ("fix",), b, day=None, night=None); _, o = go(a, "+ day and night picks", ("day", "night"), b); go(a, "+ all three", ("day", "night", "fix"), b, green=True)
        if a == "steady":
            for n, z in (("few_auction_picks_day", od["day"]), ("few_auction_picks_night", on["night"])): print(n, st(z[0]), "2x", st(z[1]), "since 2022", st(z[0], "2022"), "2x", st(z[1], "2022"), "margin middle", round(float(z[2]["2022":].median()), 2), "most", round(float(z[2].max()), 2)); z[0].rename("ret").rename_axis("date").to_csv(H / f"returns_{n}_on_margin.csv"); z[1].rename("ret").rename_axis("date").to_csv(D / f"{n}_x2.csv")
            for i in range(5): go(a, f"night draw {i}", ("night",), b, day=None, night=f"own{i}")
            for i in range(5): go(a, f"day draw {i}", ("day",), b, day=f"own{i}", night=None)
    pd.DataFrame(rows).to_csv(D / "final.csv", index=False)

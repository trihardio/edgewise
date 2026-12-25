"""Step 1: every change alone against the same six books as they run, all measured in this round's engines, at both prices of memecoins; then all together, and all but one. Crash reading of round 22 unless said."""
import sys; from base23 import *
low = int(sys.argv[1]); W = world(low); OLD = ["f_old", "l_old", "v_old", "t_old", "engineA", "fd_old"]; sw = lambda m, **k: [k.get(n, n) for n in m]; NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]; rows = []
for a in ("steady", "aggressive"):
    cap, fc, fu = ACC[a]; K = KEEP[a]
    def go(name, menu, base, day=False, read="old", keep=1., show=True, **kw):
        w_ = put_day(*W, menu, cap, fc, fu, **kw) if day else W; r = row(w_, name, menu + (["dayh"] if day else []), cap, fc, fu, read, keep); OVER.clear()
        o = {k: v for k, v in r.items() if k not in ("x", "x2", "w", "m", "f", "q")} | dict(account=a, low=low)
        if base is not None: g = gain(r["x"], base["x"]); g2 = gain(r["x2"], base["x2"]); k = add(r, base); o |= dict(add=k[0], a_lo=k[1], a_hi=k[2], add2=add(r, base, True), **g, gain2=g2["gain"], t2=g2["t"])
        rows.append(o); print(a, name, {k: o.get(k) for k in ("plan", "bad", "half", "plan2", "bad2", "t_yr", "t_dd", "t_x2", "add", "a_lo", "a_hi", "add2", "gain", "glo", "ghi", "t", "gain2")}, flush=True); return r
    if not low: go("round 22 as published", M.N6, None)
    b = go("six as they run", OLD, None)
    for n, m in (("Flow and Lean netted, gap 0.05", sw(OLD, f_old="f_net", l_old="l_net")), ("gap 0.05, two accounts", sw(OLD, f_old="f_gap", l_old="l_gap")), ("netted, Lean with both crowds", sw(OLD, f_old="f_bnet", l_old="l_bnet")), ("Vote Book to the edge", sw(OLD, v_old="v_new")), ("Neural Three averaged", sw(OLD, t_old="t_new")),
                 ("Filing Drift, auction and TWM", sw(OLD, fd_old="fd_new")), ("US Desk plain", sw(OLD, fd_old="desk")), ("US Desk with auction and TWM", sw(OLD, fd_old="desk_new")), ("US Desk without Session Reports", sw(OLD, fd_old="desk_nosess"))): go(n, m, b)
    go("day half on top", OLD, b, True); n = go("same six, crash netted", OLD, b, read="net"); go("bills, crash netted, against netted", OLD, n, read="net", keep=K)
    z = go("ALL changes, round 22 reading", NEW, b, True); go("ALL changes, no bills, netted, against netted", NEW, n, True, "net"); go("ALL changes + bills, netted, against netted", NEW, n, True, "net", K); go("ALL changes + bills, against six as they run", NEW, b, True, "net", K)
    go("ALL, Filing Drift in place of the desk", sw(NEW, desk_new="fd_new"), b, True); go("ALL, without day half", NEW, b); go("ALL, coins as they run", sw(NEW, f_net="f_old", l_net="l_old"), b, True); go("ALL, IDX as it runs", sw(NEW, v_new="v_old", t_new="t_old"), b, True); go("ALL, both crowds", sw(NEW, f_net="f_bnet", l_net="l_bnet"), b, True)
pd.DataFrame(rows).to_csv(HERE / f"changes_{low}.csv", index=False)

from acct import *
def line(n, o): s = stat(o["ret"]); print(f"{n:34} {s['cagr']:5} Sh {s['sharpe']:.2f} DD {s['dd']:4} ex1 {s['ex1']} ex2 {s['ex2']} t/o {o['turn'][i0].mean()*243:.1f} cost {100*o['cost'][i0].mean()*243:.1f}", flush=True); return s
if __name__ == "__main__":
    for cx in (1., 2.):
        W = np.load(ME / f"data/Wv_refit_{cx:.0f}.npy"); old = acct(W, .01, 0, cx=cx); new = acct(W, .025, 1, cx=cx); line(f"live 1% to target x{cx:.0f}", old); s = line(f"edge 2.5% x{cx:.0f}", new); print("  ", diff(new["ret"], old["ret"])); print("  ", s["years"])
        for m in (0, 1): print("   mode", m, " ".join(f"{b*100:g}%:{stat(o['ret'])['cagr']}/{xs(o['ret']):.2f}/{o['turn'][i0].mean()*243:.1f}" for b in BANDS for o in [acct(W, b, m, cx=cx)]))
        for modes in ((1,), (0, 1), (0,)):
            R, ch = pick(W, modes, cx=cx); print("   Jan pick", modes, {Y: f"{'TE'[c[0]]}{c[1]*100:g}" for Y, c in ch.items()})
            r = np.zeros(T)
            for Y in range(2011, 2027): c = ch.get(Y, ch[2013] if modes == (1,) else (modes[0], .01)); r[yr == Y] = R[c][yr == Y]
            print("     chained", {k: v for k, v in stat(r).items() if k != "years"}, diff(r, old["ret"]))

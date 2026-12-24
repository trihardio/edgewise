"""Neural Three and Neural Ten on all five start days in one account: the mean of what the five versions will hold after the next open, netted, against the average single version (what one arbitrary weekday gives) and against
one-weekday versions with more names. Idle rupiah earn nothing on both sides. stagger.py <table>"""
from voters import *
from sooner2 import odds, green, episodes
def go(w):
    s = D(w); s.rate = np.zeros(s.T); pool = np.array(s.g("pool")); smp = np.array(s.a["smp"]); net = np.where(pool, s.g("net"), np.nan); sc = .75 * net + .25 * smp; rk = ranks(sc, np.isfinite(sc)); tp = order(sc, pool, 20); on = np.ones(s.T, "uint8"); i = s.at("2011-01-01"); n = 0
    def one(K, gate, cx, WI=False):
        r, W = [], []
        for p in range(5): I = np.zeros((s.T, s.N)) if WI else None; r.append(s.weekly(rk, tp[:, :K].copy(), K, 4 * K, gate=gate, off=p, cx=cx, WI=I, on=on)["ret"]); W.append(I)
        return r, sum(W) / 5 if WI else None
    for nm, K, gate in (("Three", 3, 0), ("Ten", 10, 2)):
        for cx in (1., 2.):
            r, W = one(K, gate, cx, True); Z = [st(x) for x in r]; print(f"===== {w} Neural {nm} cost {cx:.0f}: one weekday " + " | ".join(f"{z['cagr']:.0f}% {z['sh']:.2f} fall {z['dd']:.0f}" for z in Z) + f" | mean {np.mean([z['cagr'] for z in Z]):.1f}% Sh {np.mean([z['sh'] for z in Z]):.2f} fall {np.mean([z['dd'] for z in Z]):.1f}")
            for b in (.01, .02, .03):
                q = s.account(W, cx=cx, band=b, cmax=1 / K); g = [st(q["ret"], x) for x in r]; print(f"  all five in one account, band {b:.0%}: " + (lambda z: f"{z['cagr']:.1f}% Sh {z['sh']:.2f} fall {z['dd']:.1f}")(st(q["ret"])) + f" | Sharpe over the mean weekday {np.mean([x['dsh'] for x in g]):+.2f}, over the best {min(x['dsh'] for x in g):+.2f}; equal risk {np.mean([x['eq'] for x in g]):.1f}%; names {(W[i:] > 0).sum(1).mean():.1f}, turnover {q['turn'][i:].mean() * 243:.1f} | " + yrs(q["ret"])); n += 1
                if b == .02: p = [odds(q["ret"], x) for x in r]; print(f"     redrawn history no gain {np.mean([x[0] for x in p]):.1%}, t {np.mean([x[1] for x in p]):.1f}; by period " + " ".join(f"{a}-{z}: {np.mean([st(q['ret'][a:z], x[a:z], a)['dsh'] for x in r]):+.2f}" for a, z in (("2011", "2014"), ("2015", "2018"), ("2019", "2022"), ("2023", "2026"))) + " | " + green(q["ret"]["2011":])); q["ret"]["2011":].to_frame("ret").to_csv(ME / f"data/stagger_{nm}_{w}_cx{cx:.0f}.csv", index_label="date")
            line("  five accounts side by side", sum(r) / 5, None, years=False)
            if cx == 1 and nm == "Three":
                print("  one weekday with more names, mean of five weekdays: " + " | ".join(f"{k} names " + (lambda v: f"{np.mean([st(x)['cagr'] for x in v]):.1f}% {np.mean([st(x)['sh'] for x in v]):.2f} fall {np.mean([st(x)['dd'] for x in v]):.0f}")(one(k, 0, 1.)[0]) for k in (4, 5, 6, 8, 10))); n += 5
                for d_ in (1, 2, 5): line(f"  five in one, orders {d_} later", s.account(W, band=.02, cmax=1 / K, lag=d_)["ret"], None, years=False)
                for cap in (1e9, 5e9): line(f"  five in one, Rp {cap / 1e9:.0f} bn", s.account(W, band=.02, cmax=1 / K, cap=cap)["ret"], None, years=False)
    trials(f"stagger {w}", n, "neural books on five start days in one account")
if __name__ == "__main__": go(sys.argv[1])

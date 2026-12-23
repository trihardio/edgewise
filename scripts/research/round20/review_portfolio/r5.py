"""Exchange split, account sizes, and the forward simulator's self-check."""
from r4 import *
for a, (menu, cap, size) in ACC.items():
    w, m = weights(R, "2027-01-01", menu, cap, size); c = m["cr"]; loss = sum(w[b] * LOSS[b] for b in CR)
    print(a, f"| crash takes {100*loss/c:.0f}% of crypto money | one book per exchange, half the money each: Flow Book holds {w['flow2']*1.4/(c/2):.1f} dollars per dollar at peak and loses {100*w['flow2']*.27/(c/2):.0f}% there; Lean {w['lean']/(c/2):.1f} and {100*w['lean']*.28/(c/2):.0f}%", "| $ for Rp 100m in Vote / Neural Three:", [round(1e8 / 18380 / w[b]) for b in ("vote", "nthree")])
    X = R.loc["2022":END]; x = chain(R, menu, cap, size); con = {}
    for yr in range(2022, 2027):
        ww, _ = weights(R, f"{yr}-01-01", menu, cap, size)
        for b in ww.index: con["flow2" if b == "flow1" else b] = con.get("flow2" if b == "flow1" else b, 0) + float(R[b].loc[f"{yr}-01-01":min(pd.Timestamp(yr, 12, 31), END)].fillna(0).sum() * ww[b])
    t = sum(con.values()); print("   share of the tested profit, summed daily returns:", {b: f"{100*v/t:.0f}%" for b, v in con.items()})
    k = paths(w, m, PL["lab"], crash=0, fail=0, N=4000); mu = PL["lab"].copy(); g = 100 * (float((w * mu[w.index]).sum()) - .5 * (chain(R, menu, cap, size).var() * 365)); print(f"   self-check: no crash, no failure: simulated {k['yr']:.1f}%, by hand about {100*(np.exp(g/100)-1):.1f}%"); assert abs(k["yr"] - 100 * (np.exp(g / 100) - 1)) < 1.5

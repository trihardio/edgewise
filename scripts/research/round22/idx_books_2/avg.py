"""The two changes judged again with every order filled at the day's average price instead of the panel's open, 2020-26 (the open of Yahoo is partly a copy of the last close). avg.py <table> ..."""
from voters import *
from sooner2 import odds, BANDS
for w in " ".join(sys.argv[1:]).split():
    s = D(w); VW = np.load(ME / "data/q.npz")["VW"]; keep = s.a["O"]; y0 = "2020-01-02"; W = np.load(s.path / "W5i.npy").astype("float64"); H = np.load(s.path / ("W5h.npy" if (s.path / "W5h.npy").exists() else "W5.npy")).astype("float64"); smp = np.array(s.a["smp"]); pool = np.array(s.g("pool")); sc = .75 * np.where(pool, s.g("net"), np.nan) + .25 * smp; rk = ranks(sc, np.isfinite(sc)); tp = order(sc, pool, 3); rate = s.rate
    print(f"===== {w}: average price known on {np.isfinite(VW[s.at(y0):][pool[s.at(y0):]]).mean():.1%} of liquid stock-days")
    for nm in ("panel open", "day average"):
        if nm != "panel open": s.a["O"] = arr(np.where(np.isfinite(VW), VW, keep), "float32"); s.m.O = s.a["O"].ctypes.data
        s.rate = rate; live = s.account(H)["ret"]; R = pd.DataFrame({b: s.account(W, band=b)["ret"] for b in BANDS}); print(f"-- filled at the {nm}"); line("as it runs", live, None, "2020")
        c = pd.read_csv(ME / f"data/sooner_{w}_cx1.csv", index_col="date", parse_dates=True)
        for n_, r in (("sooner, band 1%", R[.01]), ("sooner, band 3%", R[.03]), ("sooner, band 4%", R[.04]), ("sooner, mean of nine bands", R.mean(axis=1))): line(n_, r, live, "2020"); p, t = odds(r, live, "2020"); print(f"      redrawn history no gain {p:.1%}, t {t:.1f}")
        for L_ in (1, 2): line(f"  sooner band 3%, {L_} later", s.account(W, band=.03, lag=L_)["ret"], live, "2020", False)
        s.rate = np.zeros(T := s.T); on = np.ones(s.T, "uint8"); r, I = [], []
        for p in range(5): X = np.zeros((s.T, s.N)); r.append(s.weekly(rk, tp, 3, 12, off=p, WI=X, on=on)["ret"]); I.append(X)
        five = s.account(sum(I) / 5, band=.02, cmax=1 / 3)["ret"]; Z = [st(x, None, "2020") for x in r]; line("Neural Three, five days in one", five, sum(r) / 5, "2020"); print(f"      one weekday, mean of five: {np.mean([z['cagr'] for z in Z]):.1f}% Sh {np.mean([z['sh'] for z in Z]):.2f} fall {np.mean([z['dd'] for z in Z]):.1f}, weekdays " + " ".join(f"{z['cagr']:.0f}" for z in Z))
        s.rate = rate
    trials(f"avg {w}", 12, "both changes with fills at the day's average")

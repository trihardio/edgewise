from rules import *
P = pd.read_pickle(D / "panel_bb_design.pkl"); P["elig"] = eligible(P, 40)
H = pd.read_pickle(D / "panel_bh_design.pkl"); H["elig"] = eligible(H, 40)
f = lambda r: {q: (round(float(v), 1) if not isinstance(v, str) else v) for q, v in r.items() if q in ("n_yr", "green", "weeks", "worst_d", "win", "net", "yr", "odd", "even", "dd", "used", "by_year")}
for tag, X, vb, A, B in (("bybit", P, "bybit", U("2021-01-01"), U("2024-01-01")), ("hl", H, "hl", U("2023-06-01"), U("2025-03-01"))):
    tr = trades(X, "binance", vb, 7, ("pay", 4), -4, 0, cn=1)
    for slots, lev in ((3, 1), (5, 1), (10, 1), (5, 1.5), (10, 1.5)):
        print(tag, slots, lev, list(f(stats(tr, A, B, slots, lev)).values()), stress(tr, X, A, B, slots, lev))
    print(tr.sort_values("up")[["t", "coin", "side", "up", "net"]].tail(3).to_string())

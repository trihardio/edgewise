from rules import *
P = pd.read_pickle(D / "panel_bb_design.pkl")
A, B = U("2021-01-01"), U("2024-01-01")
def line(tag, tr, **k):
    r = stats(tr, A, B, slots=5, **k); print(tag, {q: (round(v, 1) if not isinstance(v, str) else v) for q, v in r.items() if q not in ("n", "busy", "sharpe")})
for el in (None, 40, 60):
    if el: P["elig"] = eligible(P, el)
    for pay in (3, 4, 6):
        line((el, pay), trades(P, "binance", "bybit", 7, ("pay", pay), -4, 0, cn=1))

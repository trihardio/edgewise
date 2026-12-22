from rules import *
for v, end in (("binance", U("2025-06-15")), ("bybit", U("2024-01-01"))):
    P = usdc(v, end)
    print(v, "coins", P["o_a"].shape, "days", int((P["o_a"].notna() & P["o_b"].notna()).sum().sum()))
    m = emap(P, None, None, 3, (14,))
    m.to_csv(HERE / f"map3_{v}.csv", index=False)
    print(m.round(1).to_string(index=False))
    for pay in (4, 6, 9):
        fee = ("binance", "bnusdc") if v == "binance" else ("bybit", "byusdc")
        a = P["o_a"].index[0]
        tr = trades(P, *fee, 3, ("pay", pay), 0)
        print(pay, {q: (round(float(z), 1) if not isinstance(z, str) else z) for q, z in stats(tr, a, end, slots=5).items() if q in ("n", "green", "win", "need", "net", "yr", "odd", "even", "by_year")})

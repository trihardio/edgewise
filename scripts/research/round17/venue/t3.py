from rules import *
H = binance_hl(U("2025-03-01")); H["elig"] = eligible(H, 40); pd.to_pickle(H, D / "panel_bh_design.pkl")
P = pd.read_pickle(D / "panel_bb_design.pkl"); P["elig"] = eligible(P, 60)
print("hl coins", H["o_a"].shape[1])
rows = []
for tag, X, vb, A, B in (("A bybit", P, "bybit", U("2021-01-01"), U("2024-01-01")), ("B hl", H, "hl", U("2023-06-01"), U("2025-03-01"))):
    for pay in (4, 6):
        tr = trades(X, "binance", vb, 7, ("pay", pay), -4, 0, cn=1)
        for slots, lev in ((5, .8), (8, .8), (8, 1), (10, 1)):
            rows.append(dict(book=tag, pay=pay, slots=slots, lev=lev, **stats(tr, A, B, slots, lev), stress=str([v[0] for v in stress(tr, X, A, B, slots, lev).values()])))
t = pd.DataFrame(rows); t.to_csv(HERE / "slots_design.csv", index=False)
print(t.drop(columns=["busy", "n", "fund", "gap", "need"]).round(1).to_string(index=False))

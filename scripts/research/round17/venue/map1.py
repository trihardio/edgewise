import sys
import dl
from spread import *
end = U("2024-01-01")
f = D / "panel_bb_design.pkl"
if not f.exists() or "new" in sys.argv:
    P = binance_bybit(end, dl.coins(60, "2020-01", "2024-01"))
    pd.to_pickle(P, f)
P = pd.read_pickle(f)
print("coins", P["o_a"].shape, "days with both books", int(P["o_a"].notna().sum().sum()))
for N in (1, 3, 7):
    m = emap(P, None, None, N)
    m.to_csv(HERE / f"map1_N{N}.csv", index=False)
    print("N", N); print(m.round(1).to_string(index=False))

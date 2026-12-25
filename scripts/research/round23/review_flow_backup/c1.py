"""The three other crowd parts on round 22's panel: lean on Binance alone, fade Bybit (lab's table and repaired), fade Binance."""
from base import *
m = M & CAN
def crowd81(v):
    x = pd.DataFrame(np.asarray(v, float)); out = 0
    for w in (1, 3, 7): s = rk(np.where(m, -x.rolling(w, min_periods=1).mean(), np.nan)); out = out + sum(book(s, c, b, h) for c in (.1, .2, .3) for b in (0, .1, .2) for h in (1, 3, 7))
    return out / 81
Y = {q: np.log(pd.DataFrame(np.load(D / f"data/y_{q}.npy")).where(lambda v: v > 0)).shift(1) for q in ("full", "fixed")}
np.savez_compressed(D / "data/crowds.npz", leanB=all243(facts("B")).astype("float32"), fadeB=crowd81(val("B_ls")).astype("float32"), fade_lab=crowd81(Y["full"]).astype("float32"), fade_rep=crowd81(Y["fixed"]).astype("float32"))

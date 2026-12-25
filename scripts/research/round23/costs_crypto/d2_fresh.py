"""Books and dates that took no part in finding the rule: Crowd Fade, the round 17 Flow Book, the Trend Book, the plain live Lean, Lean on OKX's coins; and Flow Book v2 from October 2020 to December 2021."""
from d1_checks import *
sys.path.insert(0, str(ME.parents[1] / "round22/coin_books_2"))
def rep(nm, B, lv=0.):
    g = own(B); o = []
    for k in (1., 2.): a, _, ca = acct(B, lv, k=k); x, _, cx = acct(B, g, "edge", k); z = gain(x, a); s, q = st(a), st(x); yr = (x * a.std() / x.std() - a); o.append(f"{k:.0f}x {s['y']:.1f}/{s['sr']:.2f}/{s['dd']:.0f} to {q['y']:.1f}/{q['sr']:.2f}/{q['dd']:.0f}, gain {z[0]:+.1f} t {z[1]:.1f}" + (f", cost {36500 * ca.mean():.1f} to {36500 * cx.mean():.1f}, " + " ".join(f"{str(y)[2:]}:{36500 * v.mean():+.0f}" for y, v in yr.groupby(yr.index.year)) if k == 1 else ""))
    print(f"{nm:22}", " | ".join(o), flush=True)
import books as bk
p = bk.panel(); base = lambda W, s: dict(W=np.where(p["al"], p["sh"](np.nan_to_num(W)), 0), ret=p["ret"], net=p["net"], al=p["al"], side=p["side"], d=p["d"], cols=p["cols"], start=s)
R19 = ME.parents[1] / "round19/flowbook/data"
for nm, f, s in (("Flow Book, round 17", "base_T", "2021-01-01"), ("Trend Book", "T_trend", "2021-01-01")): W = pd.read_parquet(R19 / f"{f}.parquet").to_numpy(float); print(nm, W.shape) if W.shape != p["ret"].shape else rep(nm, base(W, s))
B = load("flow"); rep("Flow v2, Oct 20 to Dec 21", B | dict(start="2020-10-01", **{k: B[k][B["d"] < "2022"] for k in ("W", "ret", "net", "al", "d")}), .002)
del p, B
for b in ("lean", "lean_okx"): rep(b, load(b))
sys.path.insert(0, str(ME.parents[1] / "round22/review_coin_books_2")); sys.modules.pop("lib", None); import lib as V
W = V.ban(np.load(V.H / "data/w_crowd.npy").astype(float), np.load(V.H / "data/w.npz")["bad"]); e = len(V.days) - 1; W = np.where(V.CAN, W, 0)[:e]; B = dict(W=W, ret=V.R1[:e], net=(V.R1 - V.F)[:e], al=V.CAN[:e], side=V.COST, d=V.days[:e], start="2023-01-01"); rep("Crowd Fade, no band", B); rep("Crowd Fade, live band", B, V.COST / .0015 * .001)

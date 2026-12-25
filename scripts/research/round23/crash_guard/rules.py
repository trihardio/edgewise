"""Rules that change the weights of the two books. Net position = Flow + Lean per crypto dollar at 1x; a cut of a coin takes the same share from both books."""
from cas import *
X = np.load(D / "feat.npz"); ADV, VOL, AGE = (X[k].astype(float) for k in ("adv", "vol", "age")); RKA = pd.DataFrame(ADV).rank(axis=1, ascending=False).to_numpy()
Wf0, Wl0 = (np.load(D / f"W_{k}.npy").astype(float) for k in ("flow", "lean")); WB = np.load(D / "W_leanB.npy").astype(float); NOL = np.abs(Wl0).sum(1) < .2; Wl0[NOL] = WB[NOL]          # before November 2023 the lean book is a Binance-only stand-in: used for crash losses only, never for returns
EARLY = "2024-10-01"


def refill(W, V, most=2.):
    """bring each leg of V back to the size it had in W, at most `most` times"""
    o = np.zeros_like(V)
    for s in (1, -1): a, b = np.maximum(s * W, 0).sum(1), np.maximum(s * V, 0); k = b.sum(1); o += s * b * np.minimum(np.where(k > 0, a / np.maximum(k, 1e-9), 1), most)[:, None]
    return o


def legs(W, sl, ss): return np.where(W > 0, W * sl, W * ss)


def cap(c, side="both", fill=True):
    n = AF * Wf0 + AL * Wl0; s = np.minimum(1, c / np.maximum(np.abs(n), 1e-9)); one = np.ones_like(s); a, b = (legs(W, s if side != "short" else one, s if side != "long" else one) for W in (Wf0, Wl0)); return (refill(Wf0, a), refill(Wl0, b)) if fill else (a, b)


def tilt(R, k, side="both", which="both", fill=True):
    """weights times (middle risk / risk) to the power k, legs kept equal in size"""
    m = np.nanmedian(np.where(np.abs(AF * Wf0 + AL * Wl0) > 1e-6, R, np.nan), 1)[:, None]; s = np.nan_to_num(np.clip(m / R, .2, 5), nan=1.) ** k; one = np.ones_like(s); out = []
    for W, n in ((Wf0, "flow"), (Wl0, "lean")): V = legs(W, s if side != "short" else one, s if side != "long" else one) if which in ("both", n) else W; out.append(refill(W, V, 9.) if fill else V)
    return tuple(out)


def drop(bad, side="long", fill=True): a, b = (legs(W, ~bad if side != "short" else 1., ~bad if side != "long" else 1.) for W in (Wf0, Wl0)); return (refill(Wf0, a), refill(Wl0, b)) if fill else (a, b)


def scale(sl, ss=1.): return legs(Wf0, sl, ss), legs(Wl0, sl, ss)


def cube():
    """each cascade: my columns, the day's worst low and high of every coin, minute lows and closes from 2 hours before to 3 hours after the market's worst quarter-hour"""
    import pickle; f = D / "cube.pkl"
    if f.exists(): return pickle.loads(f.read_bytes())
    c = pd.read_csv(H / "cascades.csv", parse_dates=["bar"]); o = {}
    for q in sorted((D / "m1").glob("*_klines.npz")):
        d = q.name[:10]; j, lo, hi, cl = day(d); b = c[c.utc_day == d].bar; k = b.iloc[0].hour * 60 + b.iloc[0].minute if len(b) else 650; a = slice(max(0, k - 120), min(1440, k + 180)); r = 1 + cl[a.start]
        o[d] = dict(j=j, lo=lo.min(0).clip(max=0).astype(np.float32), hi=hi.max(0).clip(min=0).astype(np.float32), L=((1 + lo[a]) / r - 1).astype(np.float32), C=((1 + cl[a]) / r - 1).astype(np.float32))
    f.write_bytes(pickle.dumps(o)); return o


def losses(Wf, Wl, Q):
    n = AF * Wf + AL * Wl; r = []
    for d, q in Q.items():
        w = n[DAYS.get_loc(pd.Timestamp(d))][q["j"]]; p, s = np.maximum(w, 0), np.minimum(w, 0); Lo, Sc = q["L"] @ p, q["C"] @ s; r.append((-(q["lo"] @ p + q["hi"] @ s), max(0, -(np.minimum.accumulate(Lo[::-1])[::-1] + Sc).min()), max(0, -(q["C"] @ w).min())))
    return pd.DataFrame(r, pd.to_datetime(list(Q)), columns=["A", "D", "C"])

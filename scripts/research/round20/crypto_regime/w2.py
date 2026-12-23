"""Learned on/off and sizing per book, refit each January on earlier weeks only, against equal risk. Then the same with the facts slid
in time (no real information left): does the tilt know anything at all?"""
import numpy as np, pandas as pd
from lib import *
from w1 import R, F, DAYS, WK, V, BASE, Fl, norm, ev, T0
FN = ["disp7", "disp30", "breadth30", "btc30", "altbtc30", "btc90", "btcvol30", "altvol30", "fund7", "fund30", "funddisp", "liq", "liq_alt", "newlist", "corrz", "corr90", "topdisp", "stab30"]
VD = V.reindex(DAYS).ffill().bfill() / 365 ** .5
Y = (R.reindex(DAYS) / VD).rolling(7).sum().shift(-6).loc[WK] / 7 ** .5         # the week that starts on the decision day, in risk units
RD = R.reindex(DAYS).fillna(0).to_numpy(); GR = GROSS[NM].to_numpy(); wkpos = np.searchsorted(DAYS, WK); t0 = np.searchsorted(DAYS, pd.Timestamp(T0))
rep = np.searchsorted(wkpos, np.arange(len(DAYS)), side="right") - 1
def fast(w):                                                    # same as lib.run, on arrays; w is weeks x books
    W = np.where(rep[:, None] >= 0, w[np.maximum(rep, 0)], 0); dW = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, W.shape[1]))))
    return ((W * RD).sum(1) - MOVE * (dW * GR).sum(1))[t0:]
def sr(x): return x.mean() / x.std() * 365 ** .5
def pct(Fx): return Fx.rolling(730, min_periods=120).rank(pct=True).reindex(WK).fillna(.5) - .5
def tilt(X, kind, a, k, mode, y=None):
    y = Y if y is None else y; M = np.ones((len(WK), len(NM))); Xa, Ya = X.to_numpy(), y.to_numpy(); yr = WK.year.to_numpy()
    for q in range(2023, 2027):
        tr = np.where((WK < pd.Timestamp(q, 1, 1) - pd.Timedelta(days=8)))[0]; te = np.where(yr == q)[0]; A = Xa[tr]; B = np.nan_to_num(Ya[tr]); mu = B.mean(0); B = B - mu
        if kind == "ridge": pr = Xa[te] @ np.linalg.solve(A.T @ A + a * np.eye(A.shape[1]), A.T @ B); sd = (A @ np.linalg.solve(A.T @ A + a * np.eye(A.shape[1]), A.T @ B)).std(0)
        elif kind == "mixridge": b = B.mean(1); c = np.linalg.solve(A.T @ A + a * np.eye(A.shape[1]), A.T @ b); pr = np.repeat((Xa[te] @ c)[:, None], len(NM), 1); sd = np.full(len(NM), (A @ c).std())
        elif kind == "knn":
            d2 = ((Xa[te][:, None] - A[None]) ** 2).sum(2); nn = np.argsort(d2, axis=1)[:, :int(a)]; pr = B[nn].mean(1); sd = np.full(len(NM), a ** -.5)
        elif kind == "onoff":                                   # each book: its best past fact, off in that fact's bad third
            C = (A - A.mean(0)).T @ B / len(A) / (A.std(0)[:, None] * B.std(0)[None]); f = np.abs(C).argmax(0); j = np.arange(len(NM)); s = np.sign(C[f, j]); v = Xa[te][:, f] * s; pr = np.where(v < -.5 + a, -9., 0.); sd = np.ones(len(NM))
        M[te] = np.clip(1 + k * pr / np.maximum(sd, 1e-9), 0, 2)
    w = BASE.to_numpy() * M
    return w / np.maximum(w.sum(1, keepdims=True), 1e-9) if mode == "move" else w
MENU = [(kd, a, k, m) for kd, aa in dict(ridge=(3, 10, 40), mixridge=(3, 10, 40), knn=(10, 25), onoff=(1 / 3, .2)).items() for a in aa for k in ((.5, 1) if kd != "onoff" else (1,)) for m in ("move", "size") if not (kd == "mixridge" and m == "move")]
if __name__ == "__main__":
    b = ev(BASE, "base", quiet=True)["sr"]; X = pct(Fl[FN]); print("base", round(b, 2), "versions", len(MENU)); res = {}
    for c in MENU: w = tilt(X, *c); res[c] = ev(pd.DataFrame(w, WK, NM), "tilt " + " ".join(str(round(z, 2) if isinstance(z, float) else z) for z in c), "learned")["sr"]
    # the procedure picks its version (base included) each January by the chain so far
    P = {c: pd.Series(fast(tilt(X, *c)), DAYS[t0:]) for c in MENU}; P["base"] = pd.Series(fast(BASE.to_numpy()), DAYS[t0:]); out = [P["base"]["2023"]]; pick = []
    for q in range(2024, 2027): z = {c: sr(P[c][:f"{q - 1}-12-29"]) for c in P}; m = max(z, key=z.get); pick.append(m); out.append(P[m][str(q)])
    log("learned", "chain that picks tilt each year", pd.concat(out)); print(pick)
    rng = np.random.default_rng(1); real = np.array([res[c] for c in MENU]); sh = []
    for i in range(200):
        o = int(rng.integers(200, len(DAYS) - 200)); Fs = pd.DataFrame(np.roll(Fl[FN].bfill().ffill().to_numpy(), o, axis=0), DAYS, FN); Xs = pct(Fs); sh.append([sr(fast(tilt(Xs, *c))) for c in MENU])
    sh = np.array(sh); print("slid facts: mean Sharpe of all tilts", sh.mean().round(2), "| real mean", real.mean().round(2), "| share of slides whose mean beats the real mean", (sh.mean(1) >= real.mean()).mean(), "| best-of-menu: real", real.max().round(2), "slides median", np.median(sh.max(1)).round(2), "share above base", (sh.max(1) > b).mean())
    for kd in ("ridge", "mixridge", "knn", "onoff"): j = [i for i, c in enumerate(MENU) if c[0] == kd]; print(kd, "real", real[j].mean().round(2), "slides", sh[:, j].mean().round(2), "p", (sh[:, j].mean(1) >= real[j].mean()).mean())

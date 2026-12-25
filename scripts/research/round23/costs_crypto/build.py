"""Every live coin book as daily target weights with its own prices, saved once: data/bk_<name>.npz (W, ret, net, al, side, d, cols). Row t is traded at t's fill. build.py [names]
flow / flow_list = Flow Book v2 without and with the do-not-hold list; lean = Big Money Lean as it runs; lean_list, lean_okx, lean_two (Binance+Gate and Gate on OKX's coins, half each), lean_all; machine, miner, ml, picker, gate."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; (ME / "data").mkdir(exist_ok=True)

def save(nm, W, ret, net, al, side, d, cols, start):
    use = np.abs(W).sum(0) > 0; f = lambda x: np.nan_to_num(x[:, use]).astype(np.float32)
    np.savez(ME / f"data/bk_{nm}.npz", W=f(W), ret=f(ret), net=f(net), al=al[:, use], side=np.asarray(side)[use], d=pd.DatetimeIndex(d).to_numpy(), cols=np.array(cols)[use], start=start)
    s = d >= pd.Timestamp(start); g = np.abs(W).sum(1)[s]; print(f"{nm:10} {W.shape} coins {use.sum()} {d[0].date()} to {d[-1].date()} gross {g.mean():.2f} names a day {(W != 0).sum(1)[s].mean():.0f} memecoins {(np.asarray(side)[use] > .009).sum()}", flush=True)

def r22():
    sys.path.insert(0, str(RS / "round22/coin_books_2")); import books; return books

def flags(d, cols):
    """no long: dear to borrow or a 5% unlock within 30 days (round 21, vetoes/data/coin_flags.parquet: d0 = the last closed day that shows it), row t = trade day"""
    import re; bare = lambda s: re.sub(r"^(1000000|100000|10000|1000|1M)(?=[A-Z0-9])", "", s[:-4]); pos = {}; [pos.setdefault(bare(c), []).append(j) for j, c in enumerate(cols)]
    F = pd.read_parquet(RS / "round21/vetoes/data/coin_flags.parquet"); M = np.zeros((len(d), len(cols)), bool)
    for q in F[F.kind.isin(["borrow", "unlock30d5"])].itertuples():
        for j in pos.get(q.coin, ()):
            if q.d0 >= d[0]: s = d.searchsorted(q.d0) + 1; M[s:s + int(q.n), j] = True
    return M

def ban(W, M): L = W.clip(0); K = np.where(M, 0, L); s = K.sum(1, keepdims=True); return K * np.minimum(L.sum(1, keepdims=True) / np.where(s > 0, s, 1), 2) + W.clip(max=0)

want = sys.argv[1:] or ["flow", "machine", "ml", "picker", "miner", "lean", "gate"]
for w in want:
    if w in ("flow", "machine", "ml", "picker", "miner"):
        b = r22(); B = b.load({"machine": "flow_machine", "ml": "ml_book"}.get(w, w)); p = [B[k] for k in ("ret", "net", "al", "side", "d", "cols")]; save(w, B["W"], *p, "2022-01-01")
        if w == "flow":
            raw = b.resized([(B["raw"], K, q) for K, q in b.HOLDS.items()]) + B["tr"]; M = flags(B["d"], B["cols"]); print("flagged longs a day", ((raw > 0) & M).sum(1)[-900:].mean()); save("flow_list", b.vt(ban(raw, M), B["cl"]), *p, "2022-01-01")
    if w == "lean":
        sys.path.insert(0, str(RS / "round22/review_coin_books_2")); from lib import *
        z = np.load(RS / "round22/review_coin_books_2/data/w.npz"); bad = z["bad"]; X = {q: z[q].astype(float) for q in ("B", "G", "O", "BG", "Gx")}; e = len(days) - 1
        for nm, Y in dict(lean=X["BG"], lean_list=ban(X["BG"], bad), lean_okx=X["Gx"], lean_two=ban((X["BG"] + X["Gx"]) / 2, bad), lean_all=ban((X["B"] + X["G"] + X["O"]) / 3, bad)).items():
            save(nm, Y[:e], R1[:e], (R1 - F)[:e], CAN[:e], COST, days[:e], C, "2024-07-01" if nm not in ("lean", "lean_list") else "2023-11-01")
    if w == "gate":
        sys.path.insert(0, str(RS / "round22/review_crypto_new")); import eng as E
        W = np.nan_to_num(np.load(E.D / "W_strict.npy").astype(float)); e = E.idx.searchsorted(pd.Timestamp("2026-12-22")); save("gate", np.where(E.live, W, 0)[:e], E.ret[:e], (E.ret - E.f)[:e], E.live[:e], E.side, E.idx[:e], E.cols, "2024-01-01")

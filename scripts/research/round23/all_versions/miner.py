"""Miner All: smoothing and band picked each January among 14 settings (live) against the summed holdings of all settings, reviewer's account (round20/review_alpha_miner/c4_account.py)."""
import sys, os, glob
from common import *
RA = RES / "round20/review_alpha_miner"; os.chdir(RA)
src = (RA / "c4_account.py").read_text(encoding="utf-8").split('if __name__ ==')[0]; a0 = sys.argv; sys.argv = ["x", "lab_drop", "all"]
import re
src = re.sub(r'^E = .*$', f'E = {str(RES / "round19/review_ml_crypto/data/ext")!r} + "/"', src, flags=re.M)
G = {"__name__": "c4"}; keep_st = st; exec(src, G); sys.argv = a0
M, past, slow, acct, SET, idx, R0, fpay, side, N, T, f_a0 = (G[k] for k in "M past slow acct SET idx R0 fpay side N T a0".split())
P = (M / past[:, None]).astype(np.float32); print("bags", len(G["fs"]), "days", idx[0].date(), idx[-1].date(), "settings", len(SET), flush=True)
SM = {s: slow(P, s) for s in {s for s, _, _ in SET}}
def many(choice, k=1., stat=None):
    """choice(year) -> settings; each owns 1/V of the account and keeps its own holdings, the account trades the sum of the changes"""
    w = {}; out = np.zeros(T); tn = np.zeros(T); od = np.zeros(T); gr = np.zeros(T)
    for t in range(f_a0, T - 1):
        vs = choice(idx[t + 1].year); V = len(vs)
        if set(w) != set(vs): tot = sum(w.values()) if w else np.zeros(N); w = {v: tot / V if v not in w else w[v] * 1. for v in vs} if len(w) != V or V == 1 else {v: w.get(v, tot / V) for v in vs}
        n, dq = {}, np.zeros(N)
        for s, b, e in vs:
            W = SM[s][t]; h = w[s, b, e] * V; d = W - h; q = np.where(np.abs(d) > b, d - (np.sign(d) * b if e else 0), 0); q = np.where((W == 0) & (h != 0), -h, q); n[s, b, e] = (h + q) / V; dq += q / V
        S_ = sum(n.values()); r = R0[t + 1]; e_ = (S_ * (r - fpay[t + 1])).sum() - k * (np.abs(dq) * side).sum(); out[t + 1] = e_; tn[t + 1] = np.abs(dq).sum(); od[t + 1] = (np.abs(dq) > 1e-4).sum(); gr[t + 1] = np.abs(S_).sum()
        w = {v: x * (1 + r) / (1 + e_) for v, x in n.items()}
    s = pd.Series(out, idx)["2022":]; m = idx.year >= 2022; s.attrs = {"tn": tn[m].mean(), "od": od[m].mean(), "gr": gr[m].mean()}; return s
VV = pd.DataFrame({i: acct(SM[s], b, e)[0] for i, (s, b, e) in enumerate(SET)})["2022":]
v = SET[3]; print("check, one setting: largest gap a day", float((many(lambda y: [v]) - VV[3]).abs().max()), flush=True)
def top(k):
    Q = {}
    for y in range(2021, 2028): h = VV[:str(y - 1)] if y > 2022 else VV.iloc[:0]; Q[y] = [SET[0]] if (y <= 2022 and k == 1) else (SET if y <= 2022 else [SET[i] for i in (h.mean() / h.std()).nlargest(k).index])
    return Q
out = {}
def do(nm, ch, k):
    a, b = many(ch), many(ch, 2.); out[nm] = a; go("miner_all", nm + f" [{a.attrs['od']:.0f} orders a day, turn {a.attrs['tn']:.2f}, gross {a.attrs['gr']:.1f}]", k, a, b); return a
P1 = top(1); base = do("setting picked each January (live)", lambda y: P1[y], 1); print({y: p[0] for y, p in P1.items()})
def cmp(r): print("   minus live, t:", *map(float, diff_t(r, base)), flush=True)
for nm, vs in {"all 14": SET, "7: no edge": [s for s in SET if not s[2]], "3: smooth 5, bands, trade to the target": [s for s in SET if s[0] == 5 and not s[2] and s[1]], "2: (5, 0.2%), (1, 0.4%)": [(5, .002, 0), (1, .004, 0)], "4: 1 and 5 days x 0.2 and 0.4%": [(s, b, 0) for s in (1, 5) for b in (.002, .004)]}.items(): cmp(do(nm, lambda y: vs, len(vs)))
for i, s in enumerate(SET): show(f"   always {s}", VV[i])
pd.DataFrame(out).to_parquet(H / "data/miner.parquet")

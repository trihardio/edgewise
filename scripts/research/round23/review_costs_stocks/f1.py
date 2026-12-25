"""Filing Drift fresh, my own one-account book. Table, scores, prices and January choices: round 22 reviewers (not this lab). Account, sale charge and hedge: mine."""
import sys, pathlib
ME = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "round22/review_us_dead"))
from fdlib import *; ME = pathlib.Path(__file__).resolve().parent  # fdlib has an ME of its own
M_ = yr >= 2016; OPEN_IWM = iwo          # iwo: open of IWM over its last close
def one(R, E, rows, cost=1., sale=1., oc=.001, extra=None):
    """rows: list of (event, version, H, places, weight). A slot is refused when the version is full or holds the name. sale: share of the half-spread paid at the sale. extra: per event, overrides it."""
    by = {}
    for r in rows: by.setdefault(int(E["i"][r[0]]), []).append(r)
    cash, eq, pos, ret, inv, tu, tc = 1., 1., [], np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T); log = []
    for t in range(S0, T):
        cash *= 1 + TB[t]; new = []; full = {}
        for p in pos: full[p[3]] = full.get(p[3], 0) + 1
        have = {(p[3], p[0]) for p in pos}
        def buy(rows_, first):
            nonlocal cash
            for k, v, H, n, w in rows_:
                j = int(E["j"][k])
                if full.get(v, 0) >= n or (v, j) in have: continue
                e = cash + sum(p[1] for p in pos) + sum(p[1] for p in new); a = min(e * w, cash)
                if a < .2 * e * w: continue
                hb = E["hc"][k] * cost; g = 1 / (E["eo"][k] * (1 + oc * cost)) if first else 1.; hs = (E["hc"][k] - .0005); s_ = sale if extra is None else extra[k]
                new.append([j, a * (1 - hb) * g, t + H, v, cost * (.0005 + s_ * hs), a, k]); cash -= a; tu[t] += a / eq; tc[t] += a * hb / eq; full[v] = full.get(v, 0) + 1; have.add((v, j))
        td = by.get(t, []); buy([r for r in td if np.isfinite(E["eo"][r[0]])], True)
        for p in pos: p[1] *= 1 + R[t, p[0]]
        for p in [p for p in pos if t >= p[2]]: c = p[1] * p[4]; cash += p[1] - c; tu[t] += p[1] / eq; tc[t] += c / eq; full[p[3]] -= 1; have.discard((p[3], p[0])); log.append((p[6], t, p[1], p[5], c, p[0]))
        pos = [p for p in pos if t < p[2]] + new; new = []
        buy([r for r in td if not np.isfinite(E["eo"][r[0]])], False); pos += new
        e = cash + sum(p[1] for p in pos); ret[t] = e / eq - 1; inv[t] = 1 - cash / e; eq = e
    return ret, inv, tu, tc, log
def rows_of(E, C):
    o = []
    for Y in range(2014, 2027):
        l, vs = C[max(Y, 2015)]
        for q in vs:
            b_, c, H, n = VER[q]; k = np.flatnonzero(E["ok"] & (E["age"] < l) & (E["sc"] > c) & (E["mc"] >= BANDS[b_][0]) & (E["mc"] < BANDS[b_][1])); k = k[yr[E["i"][k]] == Y]; o += [(a, q, H, n, 1 / n / len(vs)) for a in k]
    return sorted(o, key=lambda r: (E["i"][r[0]], r[1], -E["sc"][r[0]]))
def simple_rows(E, limit=3):
    k = np.flatnonzero(E["ok"] & (E["age"] < limit) & (E["sc"] > .98) & (E["mc"] >= 5e7) & (E["mc"] < 3e8)); return sorted([(a, 0, 21, 20, .05) for a in k], key=lambda r: (E["i"][r[0]], -E["sc"][r[0]]))
def choice(R, E, cost=1.):
    """each January: the freshness limit whose five best versions so far did best, and those five"""
    Ms = {l: grid(R, E, E["age"] < l, cost)[0] for l in LIMS}; C = {}
    for Y in range(2015, 2027):
        p = (yr >= 2014) & (yr < Y); top = {l: np.argsort([-sh(m[p]) for m in Ms[l]])[:5] for l in LIMS}; l = max(LIMS, key=lambda l: sh(Ms[l][top[l]][:, p].mean(0))); C[Y] = (l, top[l])
    return C
cs = lambda x: np.cumsum(np.log1p(x)); gI = cs(iwm) - cs(spy); lvI = np.exp(cs(iwm))
SIG = [np.ones(T)] + [np.r_[np.zeros(w), (gI[w:] < gI[:-w]) * 1.] for w in (21, 63, 126)] + [(lvI < pd.Series(lvI).rolling(200).mean().values) * 1.]; FORMS = [(0, 0)] + [(h, s) for h in (.5, 1.) for s in range(5)]
def hedge(r, inv, h, s, twm=None, cost=1., band=0., borrow=.015):
    """Set at the close on that evening's figures (as the reviewer's hedge). twm: daily fund return, bought with idle cash; the rest stays an IWM short."""
    want = h * SIG[s] * inv if h else np.zeros(T); o = r.copy(); a = b = 0.
    for t in range(1, T):
        w = want[t - 1]; idle = max(1 - inv[t - 1], 0); fw = min(w / 2, idle) if twm is not None else 0.; sw = w - 2 * fw
        if not (abs(fw - a) > band / 2 or fw == 0): fw = a
        c = (abs(fw - a) + abs(sw - b)) * .0005 * cost
        g = fw * ((twm[t] if twm is not None else 0) - TB[t]) - sw * iwm[t] - sw * borrow * cost / 252 - c; o[t] += g
        a = fw * (1 + (twm[t] if twm is not None else 0)) / (1 + o[t]); b = sw * (1 + iwm[t]) / (1 + o[t])
    return o
def january(r, inv, **k):
    B = [hedge(r, inv, *f, **k) for f in FORMS]; C = {Y: int(np.argmax([sh(x[(yr >= 2015) & (yr < Y)]) for x in B])) for Y in range(2016, 2027)}; return chainB(B, C, r), C
def chainB(B, C, r):
    o = r.copy()
    for Y, c in C.items(): o[yr == Y] = B[c][yr == Y]
    return o
def with_choice(r, inv, C, **k): return chainB({c: hedge(r, inv, *FORMS[c], **k) for c in set(C.values())}, C, r)
def load():
    R = paths("new"); E = table("new", np.load(W / "grand9_new_drop.npy")); E["age"] = age(E["j"], E["i"]); return R, E

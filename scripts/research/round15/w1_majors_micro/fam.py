"""Families, versions, plans and the two controls (PREREG.md). Signals read only the cached causal feature frame."""
from __future__ import annotations

import numpy as np
import pandas as pd

import lib

_F: dict[str, pd.DataFrame] = {}
_B: dict[str, lib.Sym] = {}
_SPLIT = [None]
_A: dict[int, dict] = {}
VOL_GATE = 0.0042           # ATR1h % >= 3 x the 0.14% majors round trip (F4)
GAP = 60                    # minutes: a fire mutes the same rule on the same coin for 60 minutes
# rows kept in memory per split (8 GB machine shared with other workstreams); trades may run 1 day past the cut
RANGE = {"design": (None, lib.DESIGN_END + pd.Timedelta("3D")), "validation": (lib.DESIGN_END - pd.Timedelta("1D"), None),
         None: (None, None)}


def use(split: str | None) -> None:
    if _SPLIT[0] != split:
        _F.clear()
        _B.clear()
        _A.clear()
        _SPLIT[0] = split


def F(sym: str) -> pd.DataFrame:
    if sym not in _F:
        f = pd.read_parquet(lib.OUT / f"feat_slim_{sym}.parquet")
        lo, hi = RANGE[_SPLIT[0]]
        keep = np.ones(len(f), bool)
        if lo is not None:
            keep &= f.index >= lo
        if hi is not None:
            keep &= f.index < hi
        _F[sym] = f[keep]
    return _F[sym]


def B(sym: str) -> lib.Sym:
    if sym not in _B:
        _B[sym] = lib.Sym(sym, lo=RANGE[_SPLIT[0]][0], hi=RANGE[_SPLIT[0]][1])
    return _B[sym]


def mask(f: pd.DataFrame, v: dict) -> pd.Series:
    ok = f["oi_ok"].fillna(False).astype(bool)
    z, k, fam, side = v["z"], v.get("k", 0.0), v["fam"], v["side"]
    if fam == "F1":                      # OI flush: OI falls fast with a k x ATR price move in 30 minutes
        m = ok & (f.zoi30 <= -z) & ((f.ret30 <= -k * f.atr) if side == 1 else (f.ret30 >= k * f.atr))
    elif fam == "F2":                    # absorption: extreme taker share over 60 minutes, price not following
        m = ((f.zsh60 <= -z) & (f.ret60 >= 0)) if side == 1 else ((f.zsh60 >= z) & (f.ret60 <= 0))
    elif fam == "F3c":                   # 6h range break with rising OI and agreeing taker flow: continuation
        up, dn = (f.c > f.rng_hi) & (f.c_prev5 <= f.rng_hi), (f.c < f.rng_lo) & (f.c_prev5 >= f.rng_lo)
        m = ok & (f.zoi60 >= z) & ((up & (f.zsh30 >= 1)) if side == 1 else (dn & (f.zsh30 <= -1)))
    elif fam == "F3f":                   # the same break with falling OI (covering / liquidation): fade
        up, dn = (f.c > f.rng_hi) & (f.c_prev5 <= f.rng_hi), (f.c < f.rng_lo) & (f.c_prev5 >= f.rng_lo)
        m = ok & (f.zoi60 <= -z) & (dn if side == 1 else up)
    else:
        raise ValueError(fam)
    m = m & f.atr.notna()
    if v.get("vol"):
        m = m & (f.atr >= VOL_GATE)
    if v.get("regimes"):
        m = m & f.regime.isin(v["regimes"])
    if v.get("fast") is not None:
        m = m & (f.fast == v["fast"])
    return m.fillna(False)


def dedupe(D: np.ndarray, gap: int = GAP) -> np.ndarray:
    keep, last = [], -10**12
    for d in D:
        if d - last >= gap:
            keep.append(d)
            last = d
    return np.asarray(keep, dtype="int64")


def arrays(f: pd.DataFrame) -> dict:
    """Numpy views of the columns plan() and the controls read (positional access is far faster than .loc)."""
    key = id(f)
    if key not in _A:
        _A[key] = {c: f[c].to_numpy() for c in ("D", "c", "atr", "rng_hi", "rng_lo", "fast")}
        _A[key]["regime"] = f["regime"].astype(object).fillna("none").to_numpy()
    return _A[key]


def pos(f: pd.DataFrame, D: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Row positions of decision minutes D in f, and whether each D is present."""
    Da = arrays(f)["D"]
    i = np.clip(np.searchsorted(Da, D), 0, len(Da) - 1)
    return i, Da[i] == D


def plan(f: pd.DataFrame, v: dict, D: np.ndarray) -> pd.DataFrame:
    """Order parameters at decision minutes D (stop, entry price) from the features at D."""
    A = arrays(f)
    i, ok = pos(f, D)
    assert ok.all(), "plan() needs decision minutes present in the feature frame"
    side = v["side"]
    c, atr = A["c"][i].astype(float), A["atr"][i].astype(float)
    e = v["entry"]
    if e == "E1":
        et, px, valid = "mkt", np.full(len(D), np.nan), 0
    elif e == "E2":
        et, valid = "lim", v.get("valid", 30)
        if v["fam"] == "F3c":
            px = (A["rng_hi"] if side == 1 else A["rng_lo"])[i].astype(float)
        else:
            px = c * (1 - side * 0.25 * atr)
    elif e == "E3":
        et, valid = "stp", v.get("valid", 60)
        px = c * (1 + side * 0.25 * atr)
    else:
        raise ValueError(e)
    S = np.maximum(v.get("S_atr", 0.75) * atr, v.get("S_min", 0.003))
    return pd.DataFrame({"D": D, "side": side, "etype": et, "px": px, "valid": valid, "S": S,
                         "tR": v.get("tR", 2.0), "hold": v["hold"], "be": v.get("be", False)})


def signals(sym: str, v: dict, split: str | None = None) -> np.ndarray:
    f = F(sym)
    D = dedupe(f["D"].to_numpy()[mask(f, v).to_numpy()])
    cut = int(lib.tmin(pd.DatetimeIndex([lib.DESIGN_END]))[0])
    if split == "design":
        D = D[D < cut]
    elif split == "validation":
        D = D[D >= cut]
    return D


def run(v: dict, k: float = 1.0, syms=lib.SYMS, split: str | None = None) -> pd.DataFrame:
    """Trades of version v. split='design' simulates ONLY design signals (no validation number is computed)."""
    use(split)
    out = []
    for s in syms:
        D = signals(s, v, split)
        if len(D):
            t = lib.run(B(s), plan(F(s), v, D), k)
            if not t.empty:
                out.append(t)
    t = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    if not t.empty:
        t = t.sort_values("time").reset_index(drop=True)
        t["regime"], t["fast"] = "none", np.nan
        for s in t["sym"].unique():
            k = (t["sym"] == s).to_numpy()
            i, _ = pos(F(s), t.loc[k, "D"].to_numpy())
            t.loc[k, "regime"] = arrays(F(s))["regime"][i]
            t.loc[k, "fast"] = arrays(F(s))["fast"][i].astype(float)
    return t


# ── controls ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _pool(sym: str, split: str) -> pd.DataFrame:
    f = F(sym)
    p = f[f["atr"].notna() & f["c"].notna()]
    p = p[p.index < lib.DESIGN_END] if split == "design" else p[p.index >= lib.DESIGN_END]
    if p.empty:
        return pd.DataFrame(columns=["D", "hour", "regime"])
    return pd.DataFrame({"D": p["D"].to_numpy(), "hour": p.index.hour, "regime": p["regime"].fillna("none").to_numpy()})


def control_means(v: dict, t: pd.DataFrame, split: str, kind: str, n: int = 200, seed: int = 15) -> np.ndarray:
    """Mean R of n control sets, one substitute per real signal. kind 'a': random decision minute in the same coin,
    split, UTC hour and shared regime; kind 'b': the signal shifted by a random 1-7 days. Same side, entry type,
    stop formula and exits; each substitute is simulated on its own (no busy filter)."""
    rng = np.random.default_rng(seed)
    if t is None or t.empty:
        return np.array([])
    use(split)
    sums, cnt = np.zeros(n), np.zeros(n)
    for s in lib.SYMS:
        ts_ = t[t["sym"] == s]
        if ts_.empty:
            continue
        f, b = F(s), B(s)
        if kind == "a":
            pool = _pool(s, split)
            groups = {key: g["D"].to_numpy() for key, g in pool.groupby(["hour", "regime"])}
        draws = []
        D0s = ts_["D"].to_numpy()
        regs = arrays(f)["regime"][pos(f, D0s)[0]]
        for D0, reg in zip(D0s, regs):
            if kind == "a":
                cand = groups.get((lib.ts(D0).hour, reg))
                if cand is None or len(cand) == 0:
                    continue
                draws.append(cand[rng.integers(0, len(cand), size=n)])
            else:
                draws.append(D0 + rng.integers(1, 8, size=n) * 1440)
        if not draws:
            continue
        Dm = np.vstack(draws)                                  # signals x n
        uniq = np.unique(Dm)
        uniq = uniq[pos(f, uniq)[1]]
        p = plan(f, v, uniq)
        res = {}
        for r in p.itertuples(index=False):
            if not np.isfinite(r.S):
                continue
            w = lib.walk(b, int(r.D), int(r.side), r.etype, float(r.px), int(r.valid), float(r.S), float(r.tR),
                         int(r.hold), bool(r.be), 1.0)
            if w is not None:
                res[int(r.D)] = w["R"]
        keys = np.array(sorted(res), dtype="int64")
        if len(keys):
            vals = np.array([res[k_] for k_ in keys], float)
            j = np.clip(np.searchsorted(keys, Dm), 0, len(keys) - 1)
            R = np.where(keys[j] == Dm, vals[j], np.nan)
        else:
            R = np.full(Dm.shape, np.nan)
        sums += np.nansum(R, axis=0)
        cnt += np.isfinite(R).sum(axis=0)
    return sums / np.maximum(cnt, 1)

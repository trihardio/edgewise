"""Weights of the two coin books that run (Flow Book v2 with the list, both lean accounts in one), and their loss inside every day on 15-minute bars.
A window runs from 04:00 UTC of day t to 04:00 of t+1 (the lean book trades at 04:00; Flow trades at 00:00 of t). Weights are per dollar of the book."""
import os, sys, json, warnings; from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; RS = H.parents[1]; ROOT = RS.parents[1]; D = H / "data"; V = RS / "round21/vetoes"
NM = [str(x) for x in np.load(D / "names.npy")]; K = len(NM); IX = {n: i for i, n in enumerate(NM)}; DAYS = pd.date_range("2020-01-01", periods=2526); ND = len(DAYS)
P15 = {k: np.load(D / f"p15_{k}.npy", mmap_mode="r") for k in ("close", "low", "high", "qv")}
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
AF, AL = .553, .447          # share of Flow and Lean in the crypto money (round 22's accounts, 1x)


def onto(W, days, cols):
    """weights on my days x coins grid; days = fill day"""
    o = np.zeros((ND, K), np.float32); r = DAYS.get_indexer(pd.DatetimeIndex(days)); j = np.array([IX.get(c, -1) for c in cols]); a, b = r >= 0, j >= 0
    o[np.ix_(r[a], j[b])] = np.nan_to_num(np.asarray(W)[np.ix_(a, b)]); return o


def ban(W, M):
    L = np.maximum(W, 0); k = np.where(M, 0, L); a, b = L.sum(1), k.sum(1); m = np.where(b > .1 * a, a / np.maximum(b, 1e-12), 1); return np.where(W > 0, k * np.minimum(m, 2)[:, None], W)


def window(t):
    """prices of window t: reference at 04:00, close, low and high of its 96 bars relative to the reference (NaN without a price)"""
    a = t * 96 + 16; c = np.asarray(P15["close"][a - 96:a + 96]); c = pd.DataFrame(c).ffill().to_numpy(); ref = c[95]; q = c[96:] / ref - 1
    lo, hi = (np.asarray(P15[k][a:a + 96]) / ref - 1 for k in ("low", "high")); lo, hi = np.where(np.isfinite(lo), lo, q), np.where(np.isfinite(hi), hi, q); return q, lo, hi


def stress(Ws, ts):
    """for each weight matrix: A every coin at its worst price at once, B worst 15 minutes with longs at the low and shorts at the high of the same bar, C worst 15-minute close, E end of window. Positive = loss."""
    out = {n: np.zeros((len(ts), 4)) for n in Ws}
    for i, t in enumerate(ts):
        if t * 96 + 112 > len(P15["close"]): continue
        q, lo, hi = (np.nan_to_num(x) for x in window(t)); wl, wh, = lo.min(0), hi.max(0)
        for n, W in Ws.items():
            w = W[t]; p, s = np.maximum(w, 0), np.minimum(w, 0); z = q @ w
            out[n][i] = -(p @ np.minimum(wl, 0) + s @ np.maximum(wh, 0)), max(0, -(lo @ p + hi @ s).min()), max(0, -z.min()), -z[-1]
    return out

"""Forward-test stop-out study (Rassam, 2026-12-04): "most of the time, they get stopped out because of SL hunt, and liq,
and not following the 0.618 eql and 0.75 price". Bot level-limit trades from the paper ledger, replayed on 5m bars.

Plain replay (no managed exits) of each plan from its scan time: fill at the limit before it expires and before the target
prints (the broker's target-first rule), then stop or target. A bar that holds both the stop and the target counts as
the stop (conservative), the fill bar included. Unfilled = 0R. Costs: the plan's cost_r, scaled to each version's risk.
"""
from __future__ import annotations

import json
import math
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from edgewise.data.market import load_ohlcv  # noqa: E402
from edgewise.forwardtest import broker  # noqa: E402
from edgewise.ta import indicators as ind  # noqa: E402

H48, MAXHOLD = 48 * 3600, 7 * 86400
NOW = pd.Timestamp.utcnow().timestamp()


def bars(sym, tf, start):
    df = load_ohlcv(sym, tf, pd.Timestamp(start, unit="s", tz="UTC").strftime("%Y-%m-%dT%H:%M:%S"))
    return df[["open", "high", "low", "close"]].astype(float)


def pivots(df, up, k=2):
    """Swing lows (up) or highs, confirmed k bars later: (confirm_time, price)."""
    x = df["low"].to_numpy() if up else df["high"].to_numpy()
    out = []
    for i in range(k, len(x) - k):
        w = x[i - k:i + k + 1]
        if (up and x[i] == w.min()) or (not up and x[i] == w.max()):
            out.append((df.index[i + k].timestamp() + 3600, x[i]))  # known when bar i+k closes
    return out


def eql_pools(piv, atr, tol=0.1):
    """Equal lows/highs: 2+ pivots within tol*ATR. Pool price = the extreme of the cluster."""
    p = sorted(v for _, v in piv)
    pools, i = [], 0
    while i < len(p):
        j = i
        while j + 1 < len(p) and p[j + 1] - p[i] <= tol * atr:
            j += 1
        if j > i:
            pools.append((p[i], p[j]))
        i = j + 1
    return pools


def sim(path, side, seen, expires, limit, stop, target, cost):
    """R of one plain trade, or None when the limit never filled."""
    sg = 1 if side == "long" else -1
    risk = sg * (limit - stop)
    if risk <= 0 or sg * (target - limit) <= 0:
        return None
    filled = None
    for t, o, h, lo, c in path:
        if t < seen:
            continue
        if filled is None:
            if t > expires:
                return None
            if (h >= target if sg > 0 else lo <= target) and not (lo <= limit if sg > 0 else h >= limit):
                return None  # target first: the broker drops the order
            if (lo <= limit) if sg > 0 else (h >= limit):
                filled = t
            else:
                continue
        if (lo <= stop) if sg > 0 else (h >= stop):
            return -1 - cost * 1.0
        if (h >= target) if sg > 0 else (lo <= target):
            return sg * (target - limit) / risk - cost
        if t - filled > MAXHOLD:
            return sg * (c - limit) / risk - cost
    return (sg * (path[-1][4] - limit) / risk - cost) if filled else None


def main():
    s = broker.load()
    who = sys.argv[2] if len(sys.argv) > 2 else "Level limits"
    T = [t for t in s["trades"] if (t.get("setup") or {}).get("strategy", "").startswith(who)]
    rows, cache5, cache1 = [], {}, {}
    first = defaultdict(lambda: math.inf)
    for t in T:
        first[t["symbol"]] = min(first[t["symbol"]], t["setup"]["seen"])
    for sym, t0 in first.items():
        try:
            cache5[sym] = bars(sym, "5m", t0 - 3600)
            cache1[sym] = bars(sym, "1h", t0 - 200 * 3600)
        except Exception as e:  # noqa: BLE001
            print("no bars", sym, type(e).__name__, str(e)[:80])
    for t in T:
        sym, side, st = t["symbol"], t["side"], t["setup"]
        if sym not in cache5:
            continue
        p5 = cache5[sym]
        path = list(zip((i.timestamp() for i in p5.index), *(p5[c] for c in ("open", "high", "low", "close"))))
        h1 = cache1[sym]
        h1 = h1[np.asarray(h1.index.map(lambda i: i.timestamp() + 3600)) <= st["seen"]]  # closed 1h bars at scan time
        atr = float(ind.atr(h1, 14).iloc[-1])
        up, sg = side == "long", 1 if side == "long" else -1
        plan = st["plan"]
        entry, stop, target = float(plan["entry"]), float(plan["stop"]), float(plan["targets"][0])
        if t["type"] != "limit":  # a market order: its own fill, first stop and target; deeper limits wait 24h
            entry, stop, target = float(t["entry"]), float(broker.first_stop(t)), float(t["target"] or target)
            st = {**st, "seen": t["opened"] - 1, "expires": t["opened"] + 86400}
        risk = sg * (entry - stop)
        cost = float(st.get("cost_r") or 0)
        piv = [p for p in pivots(h1.tail(160), up) if p[0] <= st["seen"]]
        pools = eql_pools(piv[-40:], atr)
        beyond = [lo if up else hi for lo, hi in pools if sg * (stop - (lo if up else hi)) >= 0 and abs(stop - (lo if up else hi)) <= 2 * atr]
        between = [lo if up else hi for lo, hi in pools if sg * (entry - (lo if up else hi)) > 0 and sg * ((lo if up else hi) - stop) > 0]
        # after a full stop-out: did the target print within 48h, and how far past the stop did price go first?
        hunt = deep = None
        if t["reason"] == "stop" and t["r"] < -0.8:
            ext, hunt = stop, False
            for tt, o, h, lo, c in path:
                if tt < t["closed"]:
                    continue
                if tt > t["closed"] + H48:
                    break
                ext = min(ext, lo) if up else max(ext, h)
                if (h >= target) if up else (lo <= target):
                    hunt = True
                    break
            deep = sg * (stop - ext) / risk  # R past the stop before the target (or within 48h)
        # impulse leg for 0.5/0.618/0.75: last confirmed swing origin within 48 bars, extreme since then
        origin = next((p for p in reversed(piv) if p[0] >= st["seen"] - 48 * 3600), None)
        leg = None
        if origin:
            after = h1[np.asarray(h1.index.map(lambda i: i.timestamp())) >= origin[0] - 3 * 3600]
            far = float(after["high"].max()) if up else float(after["low"].min())
            if sg * (far - origin[1]) > 0:
                leg = (origin[1], far)
        v = {"plain": sim(path, side, st["seen"], st["expires"], entry, stop, target, cost)}
        for k in (0.5, 1.0):
            ns = stop - sg * k * risk
            v[f"stop+{k}R"] = sim(path, side, st["seen"], st["expires"], entry, ns, target, cost * risk / (risk * (1 + k)))
        if beyond:
            pool = min(beyond) if up else max(beyond)
            ns = pool - sg * 0.25 * atr
            v["stop past EQL"] = sim(path, side, st["seen"], st["expires"], entry, ns, target, cost * risk / abs(entry - ns))
        else:
            v["stop past EQL"] = v["plain"]
        z = sorted(st.get("zone") or plan.get("zone") or [entry, entry])
        near, farz = (z[1], z[0]) if up else (z[0], z[1])
        for f in (0.5, 0.618, 0.75):
            lim = near + f * (farz - near)
            if sg * (entry - lim) > 0 and sg * (lim - stop) > 0:
                v[f"zone {f}"] = sim(path, side, st["seen"], st["expires"], lim, stop, target, cost * risk / abs(lim - stop))
            else:
                v[f"zone {f}"] = v["plain"]
            if leg:
                o_, x_ = leg
                lim2 = x_ - f * (x_ - o_)
                ns2 = o_ - sg * 0.25 * atr
                lim2 = min(lim2, entry) if up else max(lim2, entry)  # never shallower than the plan
                v[f"fib {f}"] = (sim(path, side, st["seen"], st["expires"], lim2, ns2, target, cost * risk / abs(lim2 - ns2))
                                 if sg * (lim2 - ns2) > 0 else None)
            else:
                v[f"fib {f}"] = v["plain"]
        rows.append({"sym": sym, "side": side, "level": st.get("level"), "ledger_r": t["r"], "reason": t["reason"],
                     "hunt": hunt, "deep": deep, "eql_beyond": bool(beyond), "eql_between": bool(between),
                     "stop_atr": risk / atr, **{f"v:{k}": x for k, x in v.items()}})
    df = pd.DataFrame(rows)
    df.to_json(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", orient="records")
    full = df[(df.reason == "stop") & (df.ledger_r < -0.8)]
    print(f"trades {len(df)}; full stop-outs {len(full)}; stop distance median {df.stop_atr.median():.2f} ATR(1h)")
    print(f"target printed within 48h after a full stop: {int(full.hunt.sum())} of {len(full)} ({full.hunt.mean():.0%})")
    q = full[full.hunt == True].deep  # noqa: E712
    if len(q):
        print("  R past the stop before that target: median %.2f, p75 %.2f, p90 %.2f; within 0.5R: %d, within 1R: %d"
              % (q.median(), q.quantile(.75), q.quantile(.9), (q <= .5).sum(), (q <= 1).sum()))
    print(f"EQL pool within 2 ATR past the stop: {int(full.eql_beyond.sum())} of {len(full)} stopped, "
          f"{int(df[~df.index.isin(full.index)].eql_beyond.sum())} of {len(df) - len(full)} others; "
          f"EQL between entry and stop: {int(full.eql_between.sum())} stopped")
    print("version: filled / R total / R a filled trade / R a plan (unfilled 0R) / wins")
    for c in [c for c in df.columns if c.startswith("v:")]:
        x = df[c]
        f = x.dropna()
        print(f"  {c[2:]:14} {len(f):3d}/{len(x)}  {f.sum():+7.2f}  {f.mean():+.3f}  {x.fillna(0).mean():+.3f}  {(f > 0).sum()}")
    base = df["v:plain"].fillna(0)
    print("paired against plain, R a plan: mean difference ± its standard error")
    for c in [c for c in df.columns if c.startswith("v:") and c != "v:plain"] + ["ledger_r"]:
        d = df[c].fillna(0) - base
        print(f"  {c.removeprefix('v:'):14} {d.mean():+.3f} ± {d.std(ddof=1) / math.sqrt(len(d)):.3f}")
    agree = ((df["v:plain"] > 0) == (df.ledger_r > 0)).mean()
    print(f"replay check: plain replay and ledger agree on win/loss for {agree:.0%} (ledger has managed exits)")


if __name__ == "__main__":
    main()

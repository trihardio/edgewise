"""Average-down maths: what an add does to a losing long position, and whether the add is worth making.

Pure functions over numbers, plus `build()`, which reads daily bars. Nothing here places or sends an order: the paper
broker refuses a second order on a symbol (D-125) and live execution is off, so the output is advice.

Two facts carry the maths:
- The market does not know the cost basis. An add is a new trade, judged on its own fill, cancel level and target.
- For a price with no edge (expected return zero) the chance of touching `up` before `down` is
  (price - down) / (up - down): the gambler's-ruin result, gaps ignored. An add moves break-even closer, so that
  chance goes up, and it makes the loss at the cancel level bigger by the same expected amount. Before costs the
  expectation stays zero, so only an edge on the added shares makes averaging down pay.

Limits: `config/risk.yaml` (`average_down`, and the position limits every trade plan meets).
Vault: "Averaging Down" (method) and "2026-12-04 Averaging down on IDX" (what was measured: no add rule had an edge).
"""
from __future__ import annotations

import json
import time
import uuid
from typing import Any

from edgewise.portfolio import risk

JOURNAL = risk.ROOT / "data" / "portfolio" / "avgdown_plans.json"  # git-ignored: Rassam's positions
DEFAULTS = {"max_adds_to_initial": 1.0, "reserve_pct": 25.0, "weak_volume_ratio": 1.2, "weak_volume_stage_pct": 10.0}
Trigger = tuple[Any, ...]  # ("above", level) | ("reclaim", level, hold) | ("retest", lo, hi) | ("either", a, b)


# ── maths ────────────────────────────────────────────────────
def recovery_gain(loss_pct: float) -> float:
    """% gain that undoes a `loss_pct` % loss: 20 needs 25, 50 needs 100."""
    if not 0 <= loss_pct < 100:
        raise ValueError("Loss must be from 0 to under 100 percent.")
    return loss_pct / (100 - loss_pct) * 100


def breakeven(shares: float, avg: float, add_shares: float = 0.0, add_price: float = 0.0,
              buy_pct: float = 0.0, sell_pct: float = 0.0) -> float:
    """Sell price at which the whole position nets zero. `avg` is what the held shares cost each, as the broker shows
    it; the buy fee is added to the new shares only, the sell fee is taken from all of them."""
    cost = shares * avg + add_shares * add_price * (1 + buy_pct / 100)
    return cost / ((shares + add_shares) * (1 - sell_pct / 100))


def reach_odds(price: float, up: float, down: float) -> float | None:
    """Chance of touching `up` before `down` for a price with no edge. None unless `down < price < up`."""
    return (price - down) / (up - down) if down < price < up else None


def tranche(entry: float, cancel: float, target: float, buy_pct: float = 0.0, sell_pct: float = 0.0,
            hit_rate: float | None = None) -> dict[str, Any]:
    """One add as a trade of its own: bought at `entry`, sold at `target` or at `cancel`, net of costs, in % of the
    money put in. `needs_hit_rate` is the share of such adds that must reach the target for the add to break even; a
    price with no edge delivers `no_edge_hit_rate`, which is lower once costs are counted. With a measured `hit_rate`
    it also gives the expectancy and half the Kelly stake (% of equity; zero when the expectancy is not positive)."""
    paid = entry * (1 + buy_pct / 100)
    win = target * (1 - sell_pct / 100) / paid - 1
    loss = 1 - cancel * (1 - sell_pct / 100) / paid
    ok = win > 0 and loss > 0
    out: dict[str, Any] = {"entry": entry, "cancel": cancel, "target": target, "win_pct": win * 100, "loss_pct": loss * 100,
                           "reward_risk": win / loss if ok else None, "needs_hit_rate": loss / (win + loss) if ok else None,
                           "no_edge_hit_rate": reach_odds(entry, target, cancel)}
    if hit_rate is not None and ok:
        edge = hit_rate * win - (1 - hit_rate) * loss
        out |= {"hit_rate": hit_rate, "expectancy_pct": edge * 100, "half_kelly_pct": max(0.0, edge / (win * loss)) / 2 * 100}
    return out


# ── triggers ─────────────────────────────────────────────────
def parse_stage(text: str) -> tuple[Any, ...]:
    """`20@3000` = 20% of the add budget on a close above 3000 · `30@3200x2` = the next close must hold 3200 too ·
    `20@3500-3720` = a session that trades into the zone, closes at or above its low and not below its open.
    `/LEVEL` at the end (`30@3200x2/3050`) raises the cancel level to LEVEL once this stage is bought."""
    try:
        body, _, own = text.replace(",", "").partition("/")
        pct, _, level = body.partition("@")
        if "-" in level:
            lo, hi = (float(x) for x in level.split("-"))
            trig: Trigger = ("retest", lo, hi)
        elif level.endswith("x2"):
            trig = ("reclaim", float(level[:-2]), float(level[:-2]))
        else:
            trig = ("above", float(level))
        return (float(pct), trig, float(own)) if own else (float(pct), trig)
    except ValueError:
        raise ValueError(f"Stage '{text}' is not PCT@LEVEL, PCT@LEVELx2 or PCT@LOW-HIGH, with an optional /CANCEL.") from None


def cancel_after(cancel: float | None, stages: Any, k: int) -> float | None:
    """The cancel level once the first `k` stages are bought: the plan's level, raised by each bought stage's own
    `/LEVEL`. It only ever rises, so a later stage is never risked down to the first stage's level."""
    levels = [x for x in [cancel, *(s[2] for s in stages[:k] if len(s) > 2)] if x is not None]
    return max(levels) if levels else None


def fires(trig: Trigger, row: Any, prev: Any) -> bool:
    """True when `trig` fires on the closed bar `row`, reading only it and the bar before it (`prev`, or None)."""
    kind = trig[0]
    if kind == "above":
        return bool(row.close > trig[1])
    if kind == "reclaim":
        return prev is not None and bool(prev.close > trig[1] and row.close >= trig[2])
    if kind == "retest":
        return bool(row.low <= trig[2] and row.close >= trig[1] and row.close >= row.open)
    return fires(trig[1], row, prev) or fires(trig[2], row, prev)


def level_of(trig: Trigger) -> float:
    """The price a stage is expected to fill near, for sizing it before it fires."""
    if trig[0] == "either":
        return level_of(trig[1])
    return float(trig[2] if trig[0] == "retest" else trig[1])


def describe(trig: Trigger) -> str:
    kind = trig[0]
    if kind == "above":
        return f"close above {trig[1]:g}"
    if kind == "reclaim":
        return f"close above {trig[1]:g}, then the next close at or above {trig[2]:g}"
    if kind == "retest":
        return f"retest of {trig[1]:g}-{trig[2]:g} that closes at or above {trig[1]:g} and not below its open"
    return f"{describe(trig[1])}, or {describe(trig[2])}"


# ── the plan ─────────────────────────────────────────────────
def plan(symbol: str, avg: float, shares: float, price: float, *, cancel: float | None = None,
         stages: list[tuple[Any, ...]] | tuple[()] = (), targets: list[float] | tuple[()] = (), filled: int = 0,
         added: float = 0.0, budget: float | None = None, equity: float | None = None, hit_rate: float | None = None,
         fired: bool | None = None, volume_ratio: float | None = None, gate_ok: bool | None = None) -> dict[str, Any]:
    """The position, every stage of the add plan and the move for the last close `price`.

    `avg` and `shares` are the position as it stands; `added` is the money already added under this plan and `filled`
    the number of stages already bought (both inside `avg`). A stage is `(% of the add budget, trigger)`, plus an
    optional third item, the cancel level once it is bought (see `cancel_after`). The add
    budget is the first purchase value x `max_adds_to_initial`, or `budget` when that is lower. `fired`: did the next
    stage's trigger fire on the last closed bar (None = not read). `gate_ok`: did the index hold its gate (None = no
    gate). Raises ValueError (plain sentence) on bad input."""
    avg, shares, price = risk._positive("Average price", avg), risk._positive("Shares", shares), risk._positive("Price", price)
    if not 0 <= filled <= len(stages):
        raise ValueError("Filled stages must be between 0 and the number of stages.")
    targets = sorted(risk._positive("Each target", t) for t in targets)
    for i, s in enumerate(stages):
        if len(s) > 2 and s[2] >= level_of(s[1]):
            raise ValueError(f"Stage {i + 1}'s cancel level {s[2]:g} must be under its trigger {level_of(s[1]):g}.")
    plan_cancel, cancel = cancel, cancel_after(cancel, stages, filled)  # `cancel` from here on: the level in force now
    markets, limits = risk._config()
    market = risk.market_of(symbol)
    m = markets.get(market) or {}
    lot = float(m.get("lot_size", 0) or 0)
    step = lot if lot >= 1 else risk.CRYPTO_STEP
    buy, sell = risk._fees(market, m, symbol)
    ad = {**DEFAULTS, **(limits.get("average_down") or {})}
    acct, pos = limits["account"], limits["position"]

    cost, value = shares * avg, shares * price
    be = breakeven(shares, avg, sell_pct=sell)
    first_value = cost - added
    if first_value <= 0:
        raise ValueError("Money already added must be less than the position's cost.")
    cap = first_value * float(ad["max_adds_to_initial"])
    pool = min(budget, cap) if budget else cap

    def at_cancel(sh: float, spent: float, c: float | None = cancel) -> float | None:  # all of it sold at level c
        return None if c is None else spent - sh * c * (1 - sell / 100)

    def pct_of_equity(x: float | None) -> float | None:
        return None if x is None or not equity else 100 * x / equity

    position = {"shares": shares, "lots": shares / lot if lot >= 1 else None, "avg": avg, "cost": cost, "price": price,
                "value": value, "pnl": value - cost, "pnl_pct": 100 * (price / avg - 1),
                "recovery_gain_pct": recovery_gain(100 * (1 - price / avg)) if price < avg else 0.0,
                "breakeven": be, "rebound_to_breakeven_pct": 100 * (be / price - 1), "cancel": cancel,
                "loss_at_cancel": at_cancel(shares, cost), "loss_at_cancel_pct_equity": pct_of_equity(at_cancel(shares, cost)),
                "breakeven_odds_no_edge": None if cancel is None else reach_odds(price, be, cancel)}

    rows: list[dict[str, Any]] = []
    sh, spent, money = shares, cost, added  # running totals as the unfilled stages are bought
    for i, (pct, trig, *_) in enumerate(stages):
        row: dict[str, Any] = {"n": i + 1, "pct": pct, "trigger": describe(trig)}
        if i < filled:
            rows.append(row | {"state": "filled"})
            continue
        now = i == filled and bool(fired)
        px = price if now else level_of(trig)
        weak = now and volume_ratio is not None and volume_ratio < float(ad["weak_volume_ratio"])
        use = min(pct, float(ad["weak_volume_stage_pct"])) if weak else pct
        qty = risk._floor(pool * use / 100 / (px * (1 + buy / 100)), step)
        paid = qty * px * (1 + buy / 100)
        sh, spent, money = sh + qty, spent + paid, money + paid
        be_after = spent / (sh * (1 - sell / 100))
        target = next((t for t in targets if t > px), None)
        c = cancel_after(plan_cancel, stages, i + 1)  # the level in force once this stage is bought
        row |= {"state": "fired" if now else "waiting", "price": px, "cancel": c, "pct_used": use, "shares": qty,
                "lots": qty / lot if lot >= 1 else None, "value": qty * px, "added_total": money, "avg_after": spent / sh,
                "breakeven_after": be_after, "rebound_after_pct": 100 * (be_after / px - 1),
                "loss_at_cancel_after": at_cancel(sh, spent, c), "loss_at_cancel_after_pct_equity": pct_of_equity(at_cancel(sh, spent, c)),
                "position_pct_equity": pct_of_equity(sh * px),
                "odds_hold": None if cancel is None else reach_odds(px, be, cancel),
                "odds_after": None if c is None else reach_odds(px, be_after, c),
                "tranche": None if c is None or target is None else tranche(px, c, target, buy, sell, hit_rate)}
        if row["tranche"]:  # the add sold at its target: the profit comes off the cost of the shares still held
            gain = paid * row["tranche"]["win_pct"] / 100
            row["tranche"] |= {"profit_at_target": gain, "loss_at_cancel": paid * row["tranche"]["loss_pct"] / 100,
                               "avg_if_banked": (spent - paid - gain) / (sh - qty)}
        rows.append(row)

    nxt = rows[filled] if filled < len(rows) else None
    checks: list[dict[str, Any]] = []

    def check(id_: str, label: str, ok: bool | None, value: Any = None, limit: Any = None) -> None:
        checks.append({"id": id_, "label": label, "pass": ok, "value": value, "limit": limit})  # None = not checked

    ahead = nxt["cancel"] if nxt else cancel
    check("cancel_set", "A cancel level is set", ahead is not None, ahead)
    check("above_cancel", "Last close is at or above the cancel level", None if cancel is None else price >= cancel, price, cancel)
    if nxt:
        tr = nxt["tranche"] or {}
        rr, min_rr = tr.get("reward_risk"), float(pos["min_reward_risk"])
        risk_pct = pct_of_equity(tr.get("loss_at_cancel"))
        left = 100 - float(ad["reserve_pct"])
        check("trigger", f"Stage {nxt['n']} fired on the last closed bar", fired, nxt["trigger"])
        check("index_gate", "The index holds its gate", gate_ok)
        check("size_nonzero", "The stage buys at least one tradable unit", nxt["shares"] > 0, nxt["shares"], step)
        check("adds_cap", "All added money stays within the first purchase value", nxt["added_total"] <= cap + 1e-6, nxt["added_total"], cap)
        check("reserve", "The stages leave the reserve untouched", sum(s[0] for s in stages) <= left + 1e-9, sum(s[0] for s in stages), left)
        check("min_reward_risk", "The add alone meets the minimum reward:risk", rr is not None and rr >= min_rr - 1e-9, rr, min_rr)
        check("risk_per_trade", "The add's loss at the cancel level fits the risk per trade",
              None if risk_pct is None else risk_pct <= float(acct["risk_per_trade_pct"]) + 1e-9, risk_pct, float(acct["risk_per_trade_pct"]))
        check("max_position_pct", "The whole position fits the max position size",
              None if not equity else nxt["position_pct_equity"] <= float(pos["max_position_pct"]) + 1e-9,
              nxt["position_pct_equity"], float(pos["max_position_pct"]))
        if hit_rate is not None:
            check("edge", "The add has a positive expectancy at the measured hit rate", (tr.get("expectancy_pct") or 0) > 0,
                  tr.get("expectancy_pct"), 0)

    failed = [c["label"] for c in checks if c["pass"] is False]
    last_fill = level_of(stages[filled - 1][1]) if filled else None
    banked = next((t for t in targets if last_fill is not None and t > last_fill), None)
    if cancel is not None and price < cancel:
        move, why = "cut", [(f"The last close {price:g} is under the cancel level {cancel:g}: the plan is no longer valid. "
                             "Break-even is not a reason to stay.")]
    elif nxt and not failed and fired:
        move, why = "add", [f"Stage {nxt['n']} fired and every check that could be run passed: {nxt['shares']:g} shares near {price:g}.",
                            "Allowed by the plan and the limits, not backed by a measured edge (vault: 2026-12-04 Averaging down on IDX)."]
    elif banked is not None and price >= banked:
        move, why = "trim", [f"The last add's target {banked:g} is reached: sell the added shares into it."]
    elif nxt:
        move, why = "wait", [f"No add, check failed: {x}." for x in failed] or [
            f"Stage {nxt['n']} {'has not fired' if fired is False else 'was not read against the bars'}: {nxt['trigger']}."]
    else:
        move, why = "hold", ["No stage is left to buy."]
    return risk._round({
        "symbol": symbol, "market": market, "currency": m.get("currency") or m.get("quote_currency"), "lot_size": lot or None,
        "fees": {"buy_pct": buy, "sell_pct": sell}, "position": position,
        "budget": {"first_purchase_value": first_value, "cap": cap, "budget": pool, "added": added,
                   "reserve": pool * float(ad["reserve_pct"]) / 100, "volume_ratio": volume_ratio},
        "stages": rows, "targets": targets, "checks": checks, "move": move, "why": why,
        "not_checked": [c["id"] for c in checks if c["pass"] is None]
        + ["max_open_risk_pct", "buckets", "correlation", "news and fundamentals", "bid depth at the lower price limit"]})


def build(symbol: str, avg: float, shares: float, *, index_gate: float | None = None, now: float | None = None,
          **kw: Any) -> dict[str, Any]:
    """`plan()` on the last closed daily bar. The bars add: whether the next stage fired, the volume against its
    20-session average, where the price sits in its year, and for IDX the composite against `index_gate`, market
    breadth and the lowest price the next session can trade (a close under the cancel level can be that far under)."""
    import pandas as pd

    from edgewise.data import breadth, snapshot
    from edgewise.data.market import DataError, load_ohlcv
    from edgewise.screener.hunt import closed_only

    now = time.time() if now is None else now
    market = risk.market_of(symbol)
    start = time.strftime("%Y-%m-%d", time.gmtime(now - 420 * 86400))

    def bars(sym: str) -> pd.DataFrame:
        return closed_only(load_ohlcv(sym, "1d", start=start), "1d", market, now)

    df = bars(symbol)
    if len(df) < 21:
        raise DataError(f"{symbol} has {len(df)} closed daily bars; 21 are needed.")
    last, prev = df.iloc[-1], df.iloc[-2]
    mean_vol = float(df.volume.iloc[-20:].mean())
    stages, filled = kw.get("stages") or (), int(kw.get("filled") or 0)
    index: dict[str, Any] | None = None
    if market == "idx":
        ix = bars("IDX:COMPOSITE")
        index = {"date": str(ix.index[-1].date()), "close": float(ix.close.iloc[-1]), "gate": index_gate,
                 "ok": None if index_gate is None else bool(ix.close.iloc[-1] >= index_gate)}
        t = breadth.table("idx")
        if t is not None and len(t):
            index |= {"breadth_date": str(t.index[-1].date()), "above50": float(t.above50.iloc[-1])}
    out = plan(symbol, avg, shares, float(last.close), fired=fires(stages[filled][1], last, prev) if filled < len(stages) else None,
               volume_ratio=float(last.volume) / mean_vol if mean_vol > 0 else None, gate_ok=index["ok"] if index else None, **kw)
    year = df.close.iloc[-250:]
    out["bar"] = {"date": str(df.index[-1].date()), "close": float(last.close), "high_52w": float(year.max()),
                  "below_high_52w_pct": 100 * (1 - float(last.close) / float(year.max())),
                  "return_6m_pct": 100 * (float(last.close) / float(df.close.iloc[-126]) - 1) if len(df) > 126 else None,
                  "above_sma20": bool(last.close > df.close.iloc[-20:].mean()),
                  "above_sma200": bool(last.close > df.close.iloc[-200:].mean()) if len(df) >= 200 else None}
    if market == "idx":
        lim = snapshot.idx_limits(float(last.close), risk._config()[0]["idx"])
        out["bar"] |= {"next_session_floor": lim["arb"], "floor_rule_stale": lim["stale"]}
    out["index"] = index
    out["flow"] = flow(df, symbol, shares)
    return risk._round(out)



# ── flow: free readings beside the price (context, no measured edge) ──
def flow(df: Any, symbol: str, shares: float) -> dict[str, Any]:
    """The plans' third proof was flow (Bandar Volume, accumulation/distribution). Bandar Volume is a paid TradingView
    script and broker summaries per stock are not free, so this gives what free data can: the Chaikin
    accumulation/distribution line over 20 sessions (any market) and, for IDX, foreign net buying and the bid queued
    at the close from the exchange's daily summary (`data/cache/brief/idx_official.parquet`, kept by the Brief).
    None of it has a measured edge on adds; it is reported, never used to allow one."""
    import pandas as pd

    h, lo, c, v = (df[k].astype(float) for k in ("high", "low", "close", "volume"))
    rng = h - lo
    mfm = (((c - lo) - (h - c)) / rng).where(rng > 0, 0.0)  # a one-price bar moves nothing
    adl = (mfm * v).cumsum()
    vol20 = float(v.iloc[-20:].sum())
    out: dict[str, Any] = {"ad_20_pct_of_volume": 100 * float(adl.iloc[-1] - adl.iloc[-21]) / vol20 if vol20 > 0 and len(adl) > 20 else None,
                           "price_20_pct": 100 * (float(c.iloc[-1]) / float(c.iloc[-21]) - 1) if len(c) > 20 else None}
    if risk.market_of(symbol) != "idx":
        return out
    from edgewise.brief.data import CACHE

    path = CACHE / "idx_official.parquet"
    try:
        x = pd.read_parquet(path, filters=[("code", "==", symbol.partition(":")[2].upper())])
    except (OSError, ValueError):
        return out | {"official": None}
    x = x.assign(date=pd.to_datetime(x["date"])).sort_values("date").drop_duplicates("date", keep="last").tail(20)
    if x.empty:
        return out | {"official": None}
    avgp = (x["value"] / x["volume"]).where(x["volume"] > 0, x["close"])
    net = (x["fbuy"] - x["fsell"]) * avgp
    last = x.iloc[-1]
    return out | {"official": {
        "date": str(last["date"].date()), "same_bar": str(last["date"].date()) == str(df.index[-1].date()),
        "foreign_net_5": float(net.tail(5).sum()), "foreign_net_20": float(net.sum()),
        "foreign_net_20_pct_of_value": 100 * float(net.sum()) / float(x["value"].sum()) if x["value"].sum() else None,
        "closing_bid": float(last["bid"]), "closing_bid_lots": float(last["bid_vol"]) / 100,
        "closing_offer": float(last["offer"]), "closing_offer_lots": float(last["offer_vol"]) / 100,
        "bid_covers_position_pct": 100 * float(last["bid_vol"]) / shares}}


# ── journal: forward test of saved plans, outside the paper broker (it never stacks orders, D-125) ──
def walk(df: Any, stages: Any, cancel: float | None, targets: Any, after: str, filled: int = 0,
         buy_pct: float = 0.0, sell_pct: float = 0.0) -> dict[str, Any]:
    """Replay a plan on closed daily bars dated after `after`. A stage is bought at the close of the session its
    trigger fires (one stage a session, in order); each add is sold at the close of the first session that closes at
    or above the first target over its fill; a close under the cancel level in force sells the holding and every add
    still open at that close. Returns the fills, exits and the adds' net result in % of the money they used."""
    rows = list(df.itertuples())
    start = next((i for i, r in enumerate(rows) if str(r.Index.date()) > after), len(rows))
    tgts = sorted(targets)
    adds: list[dict[str, Any]] = []
    cut = None
    for i in range(start, len(rows)):
        r, prev = rows[i], rows[i - 1] if i else None
        day = str(r.Index.date())
        live = cancel_after(cancel, stages, filled + len(adds))
        if live is not None and r.close < live:
            cut = {"date": day, "price": float(r.close), "cancel": live}
            for a in adds:
                if a["exit"] is None:
                    a["exit"] = {"date": day, "price": float(r.close), "why": "cancel"}
            break
        for a in adds:
            if a["exit"] is None and a["target"] is not None and r.close >= a["target"]:
                a["exit"] = {"date": day, "price": float(r.close), "why": "target"}
        k = filled + len(adds)
        if k < len(stages) and (not adds or day > adds[-1]["date"]) and fires(stages[k][1], r, prev):
            adds.append({"stage": k + 1, "pct": stages[k][0], "date": day, "price": float(r.close),
                         "target": next((t for t in tgts if t > r.close), None), "exit": None})
    last = rows[-1] if rows else None
    for a in adds:
        px = a["exit"]["price"] if a["exit"] else float(last.close)
        a["net_pct"] = 100 * (px * (1 - sell_pct / 100) / (a["price"] * (1 + buy_pct / 100)) - 1)
    used = sum(a["pct"] for a in adds)
    return {"adds": adds, "cut": cut, "last": {"date": str(last.Index.date()), "close": float(last.close)} if last else None,
            "adds_net_pct": sum(a["pct"] * a["net_pct"] for a in adds) / used if used else None}


def save(entry: dict[str, Any], path: Any = None) -> str:
    """Append one plan (as `avgdown --save` received it) to the journal. Returns its id."""
    path = path or JOURNAL
    plans = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    entry = {"id": uuid.uuid4().hex[:8], "saved": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), **entry}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{uuid.uuid4().hex}.tmp")
    tmp.write_text(json.dumps(plans + [entry], indent=1), encoding="utf-8")
    tmp.replace(path)
    return entry["id"]


def review(path: Any = None, now: float | None = None) -> list[dict[str, Any]]:
    """Every saved plan replayed on the closed bars since the bar it was made on: what the desk said, what happened
    to the adds, and what the holding did. The record that tells whether the desk's adds earn their place."""
    from edgewise.data.market import load_ohlcv
    from edgewise.screener.hunt import closed_only

    path = path or JOURNAL
    now = time.time() if now is None else now
    out = []
    for e in json.loads(path.read_text(encoding="utf-8")) if path.exists() else []:
        market = risk.market_of(e["symbol"])
        m = risk._config()[0].get(market) or {}
        buy, sell = risk._fees(market, m, e["symbol"])
        start = (pd_date(e["bar_date"]) - 40 * 86400)
        df = closed_only(load_ohlcv(e["symbol"], "1d", start=time.strftime("%Y-%m-%d", time.gmtime(start))), "1d", market, now)
        stages = [parse_stage(x) for x in e.get("stages", [])]
        w = walk(df, stages, e.get("cancel"), e.get("targets", []), e["bar_date"], e.get("filled", 0), buy, sell)
        hold_px = w["cut"]["price"] if w["cut"] else (w["last"] or {}).get("close")
        out.append({**e, **w, "hold_pnl_pct": None if hold_px is None else 100 * (hold_px * (1 - sell / 100) / e["avg"] - 1)})
    return out


def pd_date(day: str) -> float:
    return time.mktime(time.strptime(day, "%Y-%m-%d"))

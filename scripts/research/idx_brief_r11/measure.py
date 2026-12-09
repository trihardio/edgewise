"""Round 11 measurements that choose nothing: the existing model refreshed, the saved briefs scored, the picks simulator.

    .venv/bin/python scripts/research/idx_brief_r11/measure.py refresh     # the D-072 model through the newest session
    .venv/bin/python scripts/research/idx_brief_r11/measure.py scorecard   # every saved brief against what happened next
    .venv/bin/python scripts/research/idx_brief_r11/measure.py picks       # brief/backtest.py as it stands (writes nothing to data/)

Each mode writes a JSON beside this file.
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import r11

from edgewise.brief import predict as P

HERE = Path(__file__).resolve().parent
FREEZE = "2026-11-25"  # the first session whose outcome the D-072 study had not seen


def refresh() -> None:
    src = r11.sources()
    f = P.features(src["px"], src["close"])
    out = {"sessions": len(f), "to": f.index[-1].date().isoformat(), "rows": {}}
    for when in ("evening", "morning"):
        for hz in P.HORIZONS:
            step = 5 if hz == "week" else 1
            wf = P.walk_forward(f, when, hz, cols=r11.base_cols(f, when))
            now = P.evaluate(wf, f["e_ihsg_r1"], since=P.TEST_FROM, step=step)
            then = P.evaluate(wf, f["e_ihsg_r1"], since=P.TEST_FROM, until=FREEZE, step=step)
            mc = P.monte_carlo(wf, since=P.TEST_FROM, step=step)
            d = wf.dropna()
            d = d[(d["y"] != 0) & (d.index >= FREEZE)]
            hit = (d["p"] > 0.5) == (d["y"] > 0)
            post = {"n": len(d), "hits": int(hit.sum()), "up_days": int((d["y"] > 0).sum()),
                    "rows": [{"date": i.date().isoformat(), "p_up": round(float(r.p), 3), "move_pct": round(100 * float(r.y), 2)} for i, r in d.iterrows()]}
            out["rows"][f"{when}.{hz}"] = {"test": now, "as_frozen": then, "monte_carlo": mc, "post_freeze": post}
            print(f"{when:7s} {hz:5s} test n {now['n']} hit {now['hit']:.4f} always_up {now['always_up']:.4f} MC {mc['interval'][0]:.3f}-{mc['interval'][1]:.3f} "
                  f"edge {mc['edge_over_base']:+.3f} [{mc['edge_interval'][0]:+.3f},{mc['edge_interval'][1]:+.3f}] p {mc['p_value']:.3f} | to {FREEZE}: n {then['n']} hit {then['hit']:.4f} "
                  f"| after: n {post['n']} hits {post['hits']} up days {post['up_days']}")
            if when == "morning" and hz == "next":
                print("   tiers", [(t["edge"], t["n"], None if t["hit"] is None else round(t["hit"], 3)) for t in now["tiers"]])
                print("   by year", [(y["year"], y["n"], round(y["hit"], 3), round(y["always_up"], 3)) for y in now["by_year"]])
                print("   big days", now["big_days"])
    (HERE / "refresh.json").write_text(json.dumps(out, indent=1, default=str))


def scorecard() -> None:
    from edgewise.brief import build as B

    ctx = B.Context.load()
    src = r11.sources()
    f = P.features(src["px"], src["close"])
    wf = {when: P.walk_forward(f, when, "next", cols=r11.base_cols(f, when)) for when in ("evening", "morning")}
    close, low, high = (ctx.index[k].to_numpy(float) for k in ("close", "low", "high"))
    days, picks = [], []
    for path in sorted(B.BRIEFS.glob("20*.json")):
        b = json.loads(path.read_text(encoding="utf-8"))
        day, built = pd.Timestamp(b["date"]), pd.Timestamp(b["built_at"])
        i = ctx.row(day)
        has_next = i + 1 < len(ctx.dates) and np.isfinite(close[i + 1])
        before_open = (not has_next) or built < (ctx.dates[i + 1] + pd.Timedelta("09:00:00")).tz_localize("Asia/Jakarta")
        rn = (b.get("index") or {}).get("range_next") or {}
        row = {"date": b["date"], "built_before_next_open": bool(before_open), "resolved": bool(has_next),
               "bias": (b.get("index") or {}).get("bias"), "stance": ((b.get("story") or {}).get("stance") or {}).get("label"),
               "p_evening": None if day not in wf["evening"].index else round(float(wf["evening"].at[day, "p"]), 3),
               "p_morning": None if day not in wf["morning"].index else round(float(wf["morning"].at[day, "p"]), 3)}
        if has_next:
            row |= {"next": ctx.dates[i + 1].date().isoformat(), "move_pct": round(100 * (close[i + 1] / close[i] - 1), 2),
                    "in80": bool(low[i + 1] >= rn["low80"] and high[i + 1] <= rn["high80"]) if rn else None,
                    "in50": bool(low[i + 1] >= rn["low50"] and high[i + 1] <= rn["high50"]) if rn else None,
                    "low80_held": bool(low[i + 1] >= rn["low80"]) if rn else None, "high80_held": bool(high[i + 1] <= rn["high80"]) if rn else None}
        days.append(row)
        if not before_open:
            continue
        for kind, saved in (b.get("picks") or {}).items():
            for pk in saved or []:
                one = {"date": b["date"], "kind": kind, "ticker": pk["ticker"], "fired": pk.get("fired"), "known": pk["ticker"] in ctx.p["close"].columns}
                if one["known"] and pk.get("fired") is not False:  # the brief's own rule (build.live_record): an unfired setup was never a buy
                    res = B.resolve(ctx, i, pk["ticker"], pk["plan"])
                    one |= {"resolved": res is not None, **(res or {})}
                picks.append(one)
    d = pd.DataFrame(days)
    done = d[d["resolved"]]
    print(d[["date", "built_before_next_open", "bias", "stance", "p_evening", "p_morning", "move_pct", "in80", "in50"]].to_string(index=False))
    for when in ("evening", "morning"):
        p, up = done[f"p_{when}"], done["move_pct"] > 0
        print(f"{when}: sessions {len(done)}, model right on {int(((p > 0.5) == up).sum())}; said up on {int((p > 0.5).sum())}; "
              f"calls at least 55% sure: {int(((p - 0.5).abs() >= 0.05).sum())}, right on {int((((p > 0.5) == up) & ((p - 0.5).abs() >= 0.05)).sum())}")
    print(f"up days {int((done['move_pct'] > 0).sum())} of {len(done)}; inside the 80% band {int(done['in80'].sum())} of {len(done)}; inside the 50% band {int(done['in50'].sum())} of {len(done)}; "
          f"low held {int(done['low80_held'].sum())}, high held {int(done['high80_held'].sum())}")
    pk = pd.DataFrame(picks)
    summary = {}
    for kind, g in pk.groupby("kind"):
        took = g[g["fired"].ne(False) & g["known"]]
        res = took[took["resolved"].eq(True)] if "resolved" in took else took.iloc[:0]
        fil = res[res["filled"].eq(True)] if len(res) else res
        summary[kind] = {"listed": len(g), "not_fired": int(g["fired"].eq(False).sum()), "taken": len(took), "resolved": len(res), "filled": len(fil),
                         "wins": int((fil["ret"] > 0).sum()) if len(fil) else 0, "sum_r": round(float(fil["r"].sum()), 2) if len(fil) else 0.0,
                         "avg_r": round(float(fil["r"].mean()), 3) if len(fil) else None,
                         "trades": [(r.date, r.ticker, r.why, round(float(r.r), 2), round(100 * float(r.ret), 2)) for r in fil.itertuples()]}
        print(kind, summary[kind])
    (HERE / "scorecard.json").write_text(json.dumps({"days": days, "picks": summary}, indent=1, default=str))


def picks() -> None:
    from edgewise.brief import backtest as BT
    from edgewise.brief import build as B

    out = BT.full(B.Context.load(), write=False)
    print("data", out["data"], "| rules", out["rules"]["in_sample"], out["rules"]["out_of_sample_from"], out["rules"]["costs"], "| picks cfg", out["rules"]["picks"])
    for tag in ("in_sample", "out_of_sample"):
        s = out[tag]
        print(tag, "sessions", s["sessions"], "direction", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s["direction"].items()})
        print("   range", {b: {k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()} for b, r in s["range"].items()})
        for kind in ("intraday", "swing"):
            for cost in BT.COSTS:
                t = s["picks"][kind][cost]
                print(f"   {kind:8s} {cost:9s} trades {t.get('trades')} win {t.get('win_rate', 0):.3f} avg {t.get('avg_ret_pct', 0):+.2f}% exp {t.get('expectancy_r', 0):+.3f}R "
                      f"PF {t.get('profit_factor')} maxDD {t.get('max_drawdown_pct')} by_year {({y: round(v['expectancy_r'], 2) for y, v in (t.get('by_year') or {}).items()})}")
    print("gates", {k: {g: (v["value"], v["pass"]) for g, v in gs.items()} for k, gs in out["gates"].items()})
    print("gates passed", out["gates_passed_by_kind"])
    (HERE / "picks.json").write_text(json.dumps({k: out[k] for k in ("data", "rules", "in_sample", "out_of_sample", "gates", "gates_passed_by_kind")}, indent=1, default=str))


def aslive() -> None:
    """The 08:45 call as the app could compute it on a morning when Yahoo has blanked yesterday's Asian closes (seen
    2026-12-09): the model is fitted on the true history, but each forecast row reads `e_asia_r1` as 0 and
    `e_ihsg_vs_asia` as the IHSG's own move, which is what features() gives when no Asian bar is dated D."""
    src = r11.sources()
    f, _ = r11.build(src)
    blank = f.copy()
    blank["e_asia_r1"], blank["e_ihsg_vs_asia"] = 0.0, blank["e_ihsg_r1"]
    y = f["y_next"].to_numpy(float)
    out = {}
    for name, cols in (("old", r11.base_cols(f, "morning")), ("new", r11.base_cols(f, "morning") + ["m_asia_open"])):
        x_fit, p = f[cols].to_numpy(float), {"true": np.full(len(f), np.nan), "blank": np.full(len(f), np.nan)}
        for start in range(P.MIN_TRAIN, len(f), P.REFIT):  # walk_forward's own loop, with a second set of forecast rows
            tx, ty = x_fit[:start - 1], y[:start - 1]
            mu, sd = np.nanmean(tx, axis=0), np.nanstd(tx, axis=0)
            sd[~(sd > 0)] = 1.0
            ok = np.isfinite(ty) & (ty != 0)
            w = P._fit(P._z(tx[ok], mu, sd), (ty[ok] > 0).astype(float), P.RIDGE["morning"])
            block = slice(start, min(start + P.REFIT, len(f)))
            for tag, frame in (("true", f), ("blank", blank)):
                xb = frame[cols].to_numpy(float)[block]
                p[tag][block] = 1 / (1 + np.exp(-(np.c_[P._z(xb, mu, sd), np.ones(len(xb))] @ w)))
        assert np.allclose(p["true"], P.walk_forward(f, "morning", "next", cols=cols)["p"], equal_nan=True)  # same loop as the app's
        d = pd.DataFrame({"pb": p["true"], "pn": p["blank"], "y": y}, index=f.index).dropna()
        d = d[(d["y"] != 0) & (d.index >= P.TEST_FROM)]
        d["up"] = (d["y"] > 0).astype(float)
        res = r11.mcnemar(d)  # "base" = true inputs, "new" = blanked inputs
        out[name] = {k: v for k, v in res.items() if k != "gate"}
        print(f"{name} model, test n {res['n']}: true inputs {res['hit_base']:.4f}, Asian closes blank {res['hit_new']:.4f}, always up {res['always_up']:.4f}; "
              f"days only the true inputs got right {res['base_right_new_wrong']}, only the blank ones {res['base_wrong_new_right']}, p {res['p']:.3f}; calls that differ {int(((d['pb'] > 0.5) != (d['pn'] > 0.5)).sum())}")
    (HERE / "aslive.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    {"refresh": refresh, "scorecard": scorecard, "picks": picks, "aslive": aslive}[sys.argv[1]]()

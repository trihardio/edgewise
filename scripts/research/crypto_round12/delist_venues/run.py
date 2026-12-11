"""F3: the frozen delisting-notice short, one look, on Bybit and OKX delisting notices (family F3 in ../PREREG.md).

Rule (not tuned, from strategies/crypto-delisting-notice-short.yaml, simulated by round 10's lib.short_trade): short the
USDT perp at the open of the first 1h bar starting >= 5 min after the notice; stop = entry open + 2 x ATR24; no target;
exit at the close of the last bar before entry + 72 h, or the stop, or the last traded close if the perp stops trading.
Fee 0.05% and slippage 30 bps per side (x2 for the 2x run); funding real where served, else 0.01% per 8 h against.

Leg (a): the Binance USDT perp of the same coin. Leg (b): the venue's own USDT perp, where its API still serves bars.
Usage: run.py            (needs parse.py output from the cached notices; fetches market data on demand)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse as P

import data as DT

lib = DT.lib
sys.path.append(str(DT.R10))
import design as D

ROOT = lib.ROOT
OUT = P.OUT
R10_OUT = lib.OUT
DEDUP = pd.Timedelta(days=7)
NOW = pd.Timestamp.now(tz="UTC")
HOLD = 72


# ── Binance's own notices (independence check) ──
def title_coins(title: str) -> list[str]:
    m = re.search(r"(?:Delist|Include|Monitoring Tag for|Delisting of)\s+(.*?)(?:\s+on\s+\d{4}-|\s+USD|\s+Perpetual|,\s*Remove|\s+Postponed|\s+\(\d{4}-|$)", title)
    toks = re.findall(r"\b[A-Z0-9]{2,15}\b", m.group(1)) if m else []
    return [P.norm_ticker(re.sub(r"USDT$", "", t)) for t in toks if t not in P.STABLES and t != "USDT"]


def binance_events() -> pd.DataFrame:
    ev = pd.read_csv(R10_OUT / "events.csv", parse_dates=["t"], usecols=["t", "type", "ticker"])
    tg = pd.read_csv(R10_OUT / "tag_changes.csv", parse_dates=["t"], usecols=["t", "type", "ticker"])
    rows = [ev, tg]
    last = ev.t.max()
    post = []
    seen = set()
    for c in (48, 49, 161):
        for x in json.loads((DT.CACHE / f"binance_cat{c}_r12.json").read_text()):
            t = pd.Timestamp(x["releaseDate"], unit="ms", tz="UTC")
            if t <= last or x["code"] in seen or not re.search(r"Delist|Monitoring Tag", x["title"]):
                continue
            seen.add(x["code"])
            for tk in title_coins(x["title"]):
                post.append({"t": t, "type": "post-" + ("tag" if "Monitoring" in x["title"] else "delist"), "ticker": tk, "title": x["title"]})
    rows.append(pd.DataFrame(post))
    b = pd.concat(rows, ignore_index=True)
    b["ticker"] = b.ticker.map(P.norm_ticker)
    b["t"] = pd.to_datetime(b.t, utc=True)
    return b.drop_duplicates(["t", "type", "ticker"])


def overlap(coin: str, t: pd.Timestamp, be: pd.DataFrame) -> str:
    x = be[(be.ticker == coin) & ((be.t - t).abs() <= DEDUP)]
    return ";".join(sorted(f"{r.type}@{r.t:%Y-%m-%d}" for r in x.itertuples()))


# ── trades ──
def trade(cn, t: pd.Timestamp, last_data_end: pd.Timestamp) -> dict:
    """Both cost runs; the status says why not when there is no trade."""
    e = lib.entry_hour(t)
    if not cn.live(t, e, min_days=0):
        return {"status": "perp_not_live"}
    r1, r2 = lib.short_trade(cn, t, e, HOLD, True, 1.0), lib.short_trade(cn, t, e, HOLD, True, 2.0)
    if r1 is None or r2 is None:
        return {"status": "no_atr_or_entry_bar"}
    reason = r1["reason"]
    if reason == "data_end":  # the cache label: the last bar is far before 'now' -> the perp stopped trading
        reason = "halted" if cn.ts[-1] < last_data_end - pd.Timedelta(hours=3) else "incomplete"
    if reason == "incomplete":
        return {"status": "incomplete_hold"}
    return {"status": "traded", "entry": r1["entry"], "exit": r1["exit"], "reason": reason, "ret": r1["ret"], "R": r1["R"], "ret2": r2["ret"], "R2": r2["R"],
                "held_h": r1["held_h"], "risk": r1["risk"], "gross": r1["gross"], "fund": r1["fund"], "o0": r1["o0"]}


def stream(nt: pd.DataFrame, loader, keys: list[str]) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    """Notices in time order, one coin in memory at a time. loader(row) -> (Coin | None, symbol, status_if_none).
    A live notice is deduplicated per `keys`: an earlier traded-or-live notice within 7 days wins."""
    status, symbol, rows, last = {}, {}, [], {}
    for r in nt.sort_values("t_notice").itertuples():
        cn, sym, why = loader(r)
        symbol[r.Index] = sym
        if cn is None:
            status[r.Index] = why
            continue
        k = tuple(getattr(r, c) for c in keys)
        if k in last and r.t_notice - last[k] < DEDUP:
            status[r.Index] = "dup_7d"
            continue
        last[k] = r.t_notice
        t = trade(cn, r.t_notice, NOW)
        status[r.Index] = t["status"]
        if t["status"] == "traded":
            rows.append(dict(i=r.Index, coin=r.coin, venue=r.venue, kind=r.kind, t_notice=r.t_notice, day=r.day, independent=r.independent,
                             binance_overlap=r.binance_overlap, title=r.title, symbol=sym, **t))
    tr = pd.DataFrame(rows).set_index("i") if rows else pd.DataFrame(columns=["coin", "venue", "kind", "t_notice", "day", "independent", "R", "R2"])
    return pd.Series(status), pd.Series(symbol), tr


def load_a(perps: set[str]):
    def f(r):
        cands = [p for p in (f"{r.coin}USDT", f"1000{r.coin}USDT", f"1000000{r.coin}USDT", f"1M{r.coin}USDT") if p in perps]
        if not cands:
            return None, "", "no_binance_perp"
        for sym in cands:
            cn, _ = DT.binance_coin(sym, r.t_notice)
            if cn is not None and cn.live(r.t_notice, lib.entry_hour(r.t_notice)):
                return cn, sym, ""
        return None, cands[0], "perp_not_live"
    return f


def load_b(r):
    if r.venue == "bybit":
        cands, load = ([r.symbol_usdt] if r.symbol_usdt else [f"{r.coin}USDT", f"1000{r.coin}USDT"]), DT.bybit_coin
    else:
        cands, load = [f"{r.coin}-USDT-SWAP"], DT.okx_coin
    why = "no_venue_perp"
    for s in cands:
        try:
            c, _w = load(s, r.t_notice)
        except Exception as e:  # noqa: BLE001  logged, the event counts as no data
            DT.STATS["refusals"].append((s, repr(e)[:80]))
            c = None
        if c is not None:
            return (c, s, "") if c.live(r.t_notice, lib.entry_hour(r.t_notice)) else (None, s, "perp_not_live")
        why = "venue_api_serves_no_bars" if r.kind == "perp" else "no_venue_perp"
    return None, cands[0], why


# ── statistics ──
def summ(tr: pd.DataFrame) -> dict:
    """Round 10's definitions (design.stats): day-clustered t = t of the mean of per-day mean R over distinct entry days."""
    if tr.empty:
        return {"trades": 0}
    out = {"trades": len(tr), "days": int(tr.day.nunique()), "coins": int(tr.coin.nunique()),
               "per_year": float(len(tr) / ((tr.t_notice.max() - tr.t_notice.min()).days / 365.25)) if (tr.t_notice.max() - tr.t_notice.min()).days > 30 else None}
    for tag, col in (("1x", "R"), ("2x", "R2")):
        x = tr[col]
        w, l = x[x > 0], x[x <= 0]
        aw, al = (w.mean() if len(w) else 0.0), (-l.mean() if len(l) else 0.0)
        t, _nd = D.day_t(x, tr.day)
        ds = x.groupby(tr.day).sum()
        ts = float(ds.mean() / (ds.std(ddof=1) / np.sqrt(len(ds)))) if len(ds) > 2 and ds.std(ddof=1) > 0 else None
        dm = x.groupby(tr.day).mean().sort_values(ascending=False)
        rest = x[~tr.day.isin(dm.index[:5])]
        out[tag] = {"avg_R": float(x.mean()), "median_R": float(x.median()), "win_pct": float(100 * (x > 0).mean()),
                        "breakeven_win_pct": float(100 * al / (aw + al)) if aw + al > 0 else None,
                        "avg_win_R": float(aw), "avg_loss_R": float(al),
                        "pf": float(w.sum() / -l.sum()) if len(l) and l.sum() < 0 else None,
                        "day_t": None if np.isnan(t) else float(t), "day_t_sumperday": ts,
                        "avg_R_without_best5_days": float(rest.mean()) if len(rest) else None, "best5_days": [str(d.date()) for d in dm.index[:5]]}
    out["reasons"] = tr.reason.value_counts().to_dict()
    out["median_held_h"] = float(tr.held_h.median())
    return out


def breakdown(tr: pd.DataFrame, col: str) -> dict:
    return {str(k): {"trades": len(g), "days": int(g.day.nunique()), "avg_R": float(g.R.mean()), "avg_R_2x": float(g.R2.mean()),
                         "win_pct": float(100 * (g.R > 0).mean())} for k, g in tr.groupby(col)}


def worst10(tr: pd.DataFrame) -> list[dict]:
    w = tr.sort_values("R").head(10)
    return [{"coin": r.coin, "venue": r.venue, "kind": r.kind, "notice": str(r.t_notice)[:19], "entry": str(r.entry)[:16], "R": round(r.R, 3), "R_2x": round(r.R2, 3),
                 "ret_pct": round(100 * r.ret, 2), "reason": r.reason, "held_h": r.held_h} for r in w.itertuples()]


def passrule(s: dict) -> dict:
    if not s.get("trades"):
        return {"passed": False}
    a, b = s["1x"], s["2x"]
    c = {"n>=30": s["trades"] >= 30, "days>=20": s["days"] >= 20, "avg_R_1x>=0.15": a["avg_R"] >= 0.15, "avg_R_2x>0": b["avg_R"] > 0,
         "PF_1x>=1.3": (a["pf"] or 0) >= 1.3, "day_t_1x>=2.5": (a["day_t"] or -9) >= 2.5, "no_best5_days_1x>0": (a["avg_R_without_best5_days"] or -9) > 0}
    return {"criteria": {k: bool(v) for k, v in c.items()}, "passed": bool(all(c.values()))}


def package(tr: pd.DataFrame) -> dict:
    tr = tr.copy()
    tr["year"] = tr.t_notice.dt.year
    return {"summary": summ(tr), "by_year": breakdown(tr, "year") if len(tr) else {}, "by_venue": breakdown(tr, "venue") if len(tr) else {},
                "by_notice_kind": breakdown(tr, "kind") if len(tr) else {}, "worst10": worst10(tr) if len(tr) else []}


def sens_conflicts(kept: pd.DataFrame, use: pd.DataFrame, be: pd.DataFrame, perps: set[str], delay_h: int) -> dict:
    """Sensitivity (not the frozen run): the rows whose two stamps differ by > 24 h, traded at the EARLIER stamp + delay."""
    c = kept[kept.time_flag == "conflict"].copy()
    c["t_notice"] = c[["t_a", "t_b"]].min(axis=1) + pd.Timedelta(hours=delay_h)
    c["day"] = c.t_notice.dt.floor("D")
    c["binance_overlap"] = [overlap(r.coin, r.t_notice, be) for r in c.itertuples()]
    c["independent"] = c.binance_overlap == ""
    _st, _, tr = stream(pd.concat([use, c]), load_a(perps), ["coin"])
    ia = tr[tr.independent.astype(bool)]
    sm = summ(ia)
    return {"delay_h": delay_h, "conflict_rows_added": len(c), "trades_all": len(tr), "independent_summary": sm, "pass_rule": passrule(sm)}


def cnt(df: pd.DataFrame, *cols: str) -> dict:
    return {"/".join(map(str, k)) if isinstance(k, tuple) else str(k): int(v) for k, v in df.groupby(list(cols)).size().items()}


def funnel(nt: pd.DataFrame, col: str) -> dict:
    return nt[col].replace("", "(no status)").value_counts().to_dict()


def _row(name: str, s: dict) -> str:
    if not s.get("trades"):
        return f"| {name} | 0 | | | | | | | | |"
    a, b = s["1x"], s["2x"]
    f = lambda v, d=2: "n/a" if v is None else f"{v:.{d}f}"
    return (f"| {name} | {s['trades']} | {s['days']} | {f(a['avg_R'])} / {f(b['avg_R'])} | {f(a['median_R'])} / {f(b['median_R'])} | "
            f"{a['win_pct']:.0f}% / {b['win_pct']:.0f}% (BE {f(a['breakeven_win_pct'], 0)}% / {f(b['breakeven_win_pct'], 0)}%) | "
            f"{f(a['pf'])} / {f(b['pf'])} | {f(a['day_t'])} / {f(b['day_t'])} | {f(a['avg_R_without_best5_days'])} / {f(b['avg_R_without_best5_days'])} | "
            f"{f(s['per_year'], 0)} |")


def _split(p: dict, sec: str) -> str:
    return "; ".join(f"{k}: n={v['trades']} d={v['days']} R {v['avg_R']:.2f} / {v['avg_R_2x']:.2f} win {v['win_pct']:.0f}%" for k, v in p[sec].items())


def write_md(rep: dict) -> None:
    n, L = rep["notices"], []
    hdr = "| set | trades | days | avg R 1x / 2x | median R 1x / 2x | win % (break-even) 1x / 2x | PF 1x / 2x | day-clustered t 1x / 2x | avg R w/o best 5 days 1x / 2x | trades/yr |\n|---|---|---|---|---|---|---|---|---|---|"
    L += ["# F3: frozen delisting-notice short on Bybit and OKX delisting notices (one look)", "",
          (f"Run {rep['generated_utc'][:16]} UTC. Rule frozen from strategies/crypto-delisting-notice-short.yaml (short at the first 1h open >= 5 min after the notice, stop 2 x ATR24, no target, 72 h, fee 0.05% + 30 bps slippage per side, x2 for the 2x run). "
          "Simulator: scripts/research/crypto_round10/event_shorts/lib.py short_trade, unedited. Numbers: report.json, trades_leg_a.csv, trades_leg_b.csv, notices.csv (same folder)."), "",
          "## Notices", "",
          f"- API date ranges (notice time): Bybit {n['notice_range']['bybit'][0][:10]} to {n['notice_range']['bybit'][1][:10]}; OKX {n['notice_range']['okx'][0][:10]} to {n['notice_range']['okx'][1][:10]} (pagination ran to an empty page on both).",
          f"- Raw notices: Bybit {n['raw']['bybit']}, OKX {n['raw']['okx']}. With at least one coin delisting kept: Bybit {n['notices_with_a_kept_coin']['bybit']}, OKX {n['notices_with_a_kept_coin']['okx']}.",
          f"- Coin rows kept (one per notice and coin): {n['coin_rows_kept_by_kind']}. Rows whose two time stamps differ by more than 24 h (left out of the trade sets): {n['coin_rows_time_conflict']}. Rows with a single stamp (kept): {n['coin_rows_single_stamp']}. Rows used: {n['coin_rows_used']}.",
          f"- Notices dropped by reason (a notice can appear under two reasons): {n['notices_dropped_by_reason']}", "",
          "## Leg (a): Binance USDT perp of the same coin", "",
          f"Outcome of every used-or-conflict coin row: {rep['leg_a_outcomes']['all']}", "",
          hdr, _row("independent (frozen pass set)", rep["leg_a"]["independent"]["summary"]),
          _row("non-independent", rep["leg_a"]["non_independent"]["summary"]), _row("all", rep["leg_a"]["all"]["summary"]), ""]
    pr = rep["leg_a"]["independent"]["pass_rule"]
    L += ["Pass rule (F3, leg (a) independent): " + ("PASS" if pr["passed"] else "FAIL"), ""] + [f"- {k}: {'pass' if v else 'FAIL'}" for k, v in pr["criteria"].items()]
    for key in ("independent", "non_independent"):
        p = rep["leg_a"][key]
        L += ["", f"### Leg (a) {key}: splits (1x R / 2x R)", f"- by year: {_split(p, 'by_year')}", f"- by venue: {_split(p, 'by_venue')}", f"- by notice kind: {_split(p, 'by_notice_kind')}",
              f"- exits: {p['summary'].get('reasons')}; median hold {p['summary'].get('median_held_h')} h", "- 10 worst trades (1x): " + "; ".join(f"{w['coin']} {w['venue']}/{w['kind']} {w['notice'][:10]} R {w['R']} ({w['reason']})" for w in p["worst10"])]
    L += ["", "## Leg (b): the venue's own USDT perp", "", f"Outcome of every used-or-conflict coin row: {rep['leg_b_outcomes']['all']}; by venue {rep['leg_b_outcomes']['by_venue']}", "", hdr,
          _row("all venue-perp trades", rep["leg_b"]["all"]["summary"]), _row("independent only", rep["leg_b"]["independent"]["summary"]), ""]
    p = rep["leg_b"]["all"]
    L += [f"- by year: {_split(p, 'by_year')}", f"- by venue: {_split(p, 'by_venue')}", f"- by notice kind: {_split(p, 'by_notice_kind')}",
          f"- exits: {p['summary'].get('reasons')}", "- 10 worst trades (1x): " + "; ".join(f"{w['coin']} {w['venue']}/{w['kind']} {w['notice'][:10]} R {w['R']} ({w['reason']})" for w in p["worst10"]), "",
          "## Sensitivity (not the frozen run): time-conflict rows traded at the earlier stamp", ""]
    for sv in rep["sensitivity_time_conflict_rows"]:
        i = sv["independent_summary"]
        L.append(f"- earlier stamp + {sv['delay_h']} h: +{sv['conflict_rows_added']} rows, independent trades {i['trades']} on {i['days']} days, avg R {i['1x']['avg_R']:.2f} / {i['2x']['avg_R']:.2f}, PF {i['1x']['pf']:.2f}, day t {i['1x']['day_t']:.2f}, pass {sv['pass_rule']['passed']}")
    L += ["", f"API calls this run: {rep['api']['calls']} (cached pages are not counted). Refusals logged: {len(rep['api']['refusals'])} (Bybit retCode 10001 'Symbol Is Invalid' for coins with no perp; one Binance fapi -1122 for GAIBUSDT, not trading)."]
    (OUT / "report.md").write_text("\n".join(L) + "\n")


def main() -> None:
    P.OUT.mkdir(parents=True, exist_ok=True)
    notices = P.build()
    be = binance_events()
    kept = notices[notices.keep].copy()
    kept["day"] = kept.t_notice.dt.floor("D")
    kept["binance_overlap"] = [overlap(r.coin, r.t_notice, be) for r in kept.itertuples()]
    kept["independent"] = kept.binance_overlap == ""
    use = kept[kept.time_flag != "conflict"].copy()
    st_a, sy_a, tr_a = stream(use, load_a(set(lib.all_perps()) | DT.fapi_symbols()), ["coin"])
    st_b, sy_b, tr_b = stream(use, load_b, ["venue", "coin"])
    perps = set(lib.all_perps()) | DT.fapi_symbols()
    sens = [sens_conflicts(kept, use, be, perps, d) for d in (0, 24)]
    for tr, col in ((tr_a, "a"), (tr_b, "b")):
        tr.to_csv(OUT / f"trades_leg_{col}.csv")
    notices = notices.join(kept[["binance_overlap", "independent"]])
    for col, st, sy in (("a", st_a, sy_a), ("b", st_b, sy_b)):
        notices[f"{col}_status"] = st.reindex(notices.index).fillna("")
        notices[f"{col}_symbol"] = sy.reindex(notices.index).fillna("")
        notices.loc[kept.index[kept.time_flag == "conflict"], f"{col}_status"] = "time_conflict"
    notices["filter_decision"] = np.where(notices.keep, np.where(notices.time_flag == "conflict", "kept coin; dropped: two stamps differ > 24 h", "kept"), "dropped: " + notices.reason)
    notices.to_csv(OUT / "notices.csv", index=False)
    nt_a = notices.loc[kept.index].assign(status=notices.a_status, indep=kept.independent.astype(bool))
    nt_b = notices.loc[kept.index].assign(status=notices.b_status, indep=kept.independent.astype(bool))

    ia, na = tr_a[tr_a.independent.astype(bool)], tr_a[~tr_a.independent.astype(bool)]
    rep = {
        "generated_utc": str(NOW), "data_end_utc": str(NOW.floor("h")), "hold_h": HOLD,
        "notices": {
            "raw": {v: int((notices[notices.venue == v].drop_duplicates("n")).shape[0]) for v in ("bybit", "okx")},
            "notice_range": {v: [str(notices[notices.venue == v].t_notice.min()), str(notices[notices.venue == v].t_notice.max())] for v in ("bybit", "okx")},
            "notices_with_a_kept_coin": {v: int(kept[kept.venue == v].n.nunique()) for v in ("bybit", "okx")},
            "coin_rows_kept": cnt(kept, "venue"), "coin_rows_kept_by_kind": cnt(kept, "venue", "kind"),
            "coin_rows_time_conflict": cnt(kept[kept.time_flag == "conflict"], "venue"),
            "coin_rows_single_stamp": cnt(kept[kept.time_flag == "single"], "venue"), "coin_rows_used": cnt(use, "venue"),
            "notices_dropped_by_reason": {f"{k[0]}: {k[1]}": int(v) for k, v in notices[~notices.keep].groupby(["venue", "reason"]).n.nunique().items()}},
        "binance_events_used": {"rows": len(be), "range": [str(be.t.min()), str(be.t.max())]},
        "leg_a_outcomes": {"all": funnel(nt_a, "status"), "independent_rows": funnel(nt_a[nt_a.indep], "status"),
                            "non_independent_rows": funnel(nt_a[~nt_a.indep], "status")},
        "leg_b_outcomes": {"all": funnel(nt_b, "status"), "by_venue": {v: funnel(nt_b[nt_b.venue == v], "status") for v in ("bybit", "okx")}},
        "leg_a": {"independent": package(ia), "non_independent": package(na), "all": package(tr_a)},
        "leg_b": {"all": package(tr_b), "independent": package(tr_b[tr_b.independent.astype(bool)])},
        "sensitivity_time_conflict_rows": sens,
        "api": {"calls": DT.STATS["calls"], "refusals": DT.STATS["refusals"][:10]},
    }
    rep["leg_a"]["independent"]["pass_rule"] = passrule(rep["leg_a"]["independent"]["summary"])
    (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=str))
    write_md(rep)
    print("leg a:", len(tr_a), "independent", len(ia), "| leg b:", len(tr_b))
    print("pass:", rep["leg_a"]["independent"]["pass_rule"])


if __name__ == "__main__":
    main()

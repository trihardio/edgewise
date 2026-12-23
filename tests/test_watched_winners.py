"""Watched Winners: the live rules give the reviewer's own holdings and returns on real days, and the account survives bad answers.

The fixture is a small rounded copy of the lab's data up to 31 October 2025 and what the reviewer's untouched code makes of it
(`scripts/research/round20/wire_watched_winners.py fixture`)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import watched_winners as ww

F = np.load(Path(__file__).parent / "fixtures/round20/watched_winners.npz")
END = pd.Timestamp("2025-10-31")
LAG = pd.Timedelta(days=1)


def views(name: str, columns: list[str]) -> pd.DataFrame:
    """Counts as the reviewer reads them: unknown before the first reader, zero on later days without one."""
    x = F[f"{name}_views"].astype(float)
    v = pd.DataFrame(np.where(x < 0, np.nan, x), pd.date_range(END - (len(x) - 1) * LAG, END), columns)
    return v.fillna(0).where(v.notna().cumsum() > 0)


def idx() -> tuple[dict, pd.DataFrame]:
    days, names = pd.DatetimeIndex(F["idx_days"]), [f"{n}.JK" for n in F["idx_names"]]
    frame = lambda x: pd.DataFrame(np.asarray(x, dtype=float), days, names).where(F["idx_traded"])
    m = {k: frame(F[f"idx_{k}"] * F["idx_adj"].astype(float)) for k in "OHLC"}
    m["O"] = m["O"].where(m["O"] > 0)
    R = frame(F["idx_C"])
    return m | {"R": R, "V": frame(F["idx_val"]) / R}, views("idx", names)


def us() -> tuple[dict, dict, pd.DataFrame]:
    days, names = pd.DatetimeIndex(F["us_days"]), [str(n) for n in F["us_names"]]
    close = np.cumprod(1 + F["us_r"] / 1e4, axis=0)
    close = pd.DataFrame(close / close[-1] * F["us_last"], days, names)
    x = {
        "close": close,
        "open": close * F["us_gap"] / 1e4,
        "volume": F["us_dv"] / close,
        "div": close * 0,
        "split": close * 0,
    }
    V = views("us", names)
    began = {
        n: (V[n].first_valid_index() or END) - LAG for n in names
    }  # the rule reads views a day late, the reviewer did not
    known = {
        n: {"articles": [f"en:{n}"], "shares": float(s), "from": f"{began[n]:%Y-%m-%d}"}
        for n, s in zip(names, F["us_shares"], strict=True)
    }
    return x, known, V


def coins() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    days, names = pd.DatetimeIndex(F["coin_days"]), [str(n) for n in F["coin_names"]]
    return (
        *(pd.DataFrame(F[f"coin_{k}"].astype(float), days, names) for k in ("close", "qv", "fund")),
        views("coin", names),
    )


# ── the reviewer's results ──
def test_idx_versions_earn_what_the_reviewers_program_earns_every_day():
    m, V = idx()
    D = ww.arrays(ww.idx_signals(m))
    R = ww.idx_ranks(D, V, 0)
    for key, his in zip(F["idx_keys"], F["idx_returns"], strict=True):
        b, mine = {"worth": 1e8, "cash": 1e8, "held": {}}, np.zeros(len(his))
        for t in range(245, len(his)):
            ww.step(b, key, D, t, ww.idx_wants(key, D, R, t - 1))
            mine[t] = b["ret"]
        assert (his != 0).sum() > 20
        np.testing.assert_allclose(mine, his, atol=2e-5, err_msg=key)


def test_us_picks_and_returns_equal_the_reviewers():
    x, known, V = us()
    D, M = ww.us_signals(x, known), ww.measures(V)
    n = len(F["us_keys"])
    his = np.unpackbits(F["us_sel"], count=n * 70 * len(known)).reshape(n, 70, len(known)).astype(bool)
    for key, sel, earned in zip(F["us_keys"], his, F["us_returns"], strict=True):
        got = ww.us_select(key, ww.us_winners(D, " ".join(key.split()[:2]), len(D["days"]) - 70), M)
        assert sel.any() and (got.to_numpy() == sel).all(), key
        rows = [" ".join(got.columns[r]) for r in got.to_numpy()]
        for back, r in zip(
            range(6, 1, -1), earned, strict=True
        ):  # a day's return belongs to the picks of the close before
            assert ww.us_return(
                rows[:-back], int(key.split()[-1][1:]), D["open"], len(D["days"]) - back
            ) == pytest.approx(r, abs=2e-6)


def test_coin_weights_and_returns_equal_the_reviewers():
    close, qv, fund, V = coins()
    W = ww.coin_weights(close, qv, ww.measures(V), [str(k) for k in F["coin_keys"]])
    for key, his, earned in zip(F["coin_keys"], F["coin_weights"], F["coin_returns"], strict=True):
        assert his.any()
        np.testing.assert_allclose(W[key].tail(40), his, atol=1e-6, err_msg=key)
        np.testing.assert_allclose(
            ww.coin_returns(W[key], close.pct_change(fill_method=None), fund).tail(20), earned, atol=1e-6, err_msg=key
        )


def test_money_between_markets_moves_as_in_the_reviewers_join():
    parts = pd.DataFrame(F["join_parts"], pd.DatetimeIndex(F["join_days"]), ["idx", "coin", "us"])
    L = {"model": {f"watched 2026 {m}": {f"{d:%Y-%m-%d}": r for d, r in parts[m].dropna().items()} for m in parts}}
    got = ww.joined(L, "watched", pd.Timestamp("2026-01-01"))
    his = pd.Series(F["join_out"], pd.DatetimeIndex(F["join_out_days"]))
    assert list(got.index) == list(his.index) and len(his) > 200
    np.testing.assert_allclose(got, his, atol=1e-7)


# ── the account on the same data, through the real tick ──
@pytest.fixture
def world(monkeypatch, tmp_path):
    """Real prices and views of late October 2025 behind every door to the network; the clock and the answers can be changed."""
    m, Vi = idx()
    x, known, Vu = us()
    close, qv, _, Vc = coins()
    pick = lambda k, how: [str(v) for v in F[f"{k}_keys"] if (" none " in str(v)) != how]
    five = {
        "watched": {"idx": [str(k) for k in F["idx_keys"]], "us": pick("us", True), "coin": pick("coin", True)},
        "plain": {
            "idx": ["h50|jump none 0.6 b0 h21 s10#0", "h50|jump none 0.6 b0 h21 s10#1"],
            "us": pick("us", False),
            "coin": pick("coin", False),
        },
    }
    lists = {
        "idx": {n: {"articles": [f"id:{n}"]} for n in Vi},
        "coin": {n: {"articles": [f"en:c{n}"]} for n in Vc},
        "us": known,
    }
    start, rng, past = "2025-10-28", np.random.default_rng(0), pd.date_range(end="2025-10-27", periods=200)
    seed = {
        "model": {
            f"{b} 2025 {k}": {f"{d:%Y-%m-%d}": float(rng.normal(0, 0.01)) for d in past}
            for b in five
            for k in ww.MARKETS
        },
        "voters": {
            "day": start,
            "books": {k: {"worth": 1e8, "cash": 1e8, "held": {}} for b in five.values() for k in b["idx"]},
        },
        "chosen": {"day": start, "rows": {k: [""] * 66 for b in five.values() for k in b["us"]}},
    }
    (tmp_path / "watched_winners.json").write_text(
        json.dumps({"made": "2025-10-31", "picks": {"2025": five}, "articles": lists}), encoding="utf-8"
    )
    (tmp_path / "watched_winners_seed.json").write_text(json.dumps(seed), encoding="utf-8")
    monkeypatch.setattr(ww, "CONFIG", tmp_path)
    monkeypatch.setattr(ww, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(ww, "A_MINUTE", 10_000)
    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    ww.config.cache_clear()
    ww._work.clear()
    w = {"asked": 0, "newest": pd.Timestamp("2025-10-29"), "views": lambda s: s, "coins": lambda s: s}
    seen = {**{f"id:{n}": Vi[n] for n in Vi}, **{f"en:c{n}": Vc[n] for n in Vc}, **{f"en:{n}": Vu[n] for n in Vu}}

    def ask(article, a, b):
        w["asked"] += 1
        v = w["views"](seen[article][a:b])
        return {f"{d:%Y-%m-%d}": int(n) for d, n in v[v > 0].items()}

    monkeypatch.setattr(ww, "_ask", ask)
    monkeypatch.setattr(ww, "newest", lambda: w["newest"])
    monkeypatch.setattr(ww.idx_panel, "load", lambda session, n: session)
    monkeypatch.setattr(ww.nn, "exchange", lambda p: None)
    monkeypatch.setattr(ww.iv, "frames", lambda session, _: {k: f[:session] for k, f in m.items()})
    monkeypatch.setattr(ww, "us_panel", lambda session, names: {k: f[:session] for k, f in x.items()})
    monkeypatch.setattr(ww.Binance, "perps", lambda self: list(close))
    aware = lambda f, today: f.tz_localize("UTC")[lambda g: g.index < today]
    monkeypatch.setattr(ww.fb, "bars", lambda s, today, n: tuple(w["coins"](aware(f, today)) for f in (close, qv, qv)))
    monkeypatch.setattr(ww.fb, "paid", lambda held, since, now: {s: [] for s in held})
    monkeypatch.setattr(ww.fb, "prices", lambda: close.iloc[-1].dropna().to_dict())

    def bars(syms, start):
        out = {}
        for s in syms:
            if s in ("^JKSE", "SPY"):
                days = m["C"].index if s == "^JKSE" else x["close"].index
                d = pd.DataFrame(1.0, days, ["open", "high", "low", "close", "volume"])
            elif s.endswith(".JK"):
                n = list(m["C"]).index(s)
                d = pd.DataFrame(
                    {
                        k: F[f"idx_{q}"][:, n].astype(float)
                        for k, q in zip(("open", "high", "low", "close"), "OHLC", strict=True)
                    },
                    m["C"].index,
                )
                d = d.assign(volume=m["V"][s].fillna(0))[F["idx_traded"][:, n]]
            else:
                d = pd.DataFrame(
                    {
                        "open": x["open"][s],
                        "high": x["close"][s],
                        "low": x["close"][s],
                        "close": x["close"][s],
                        "volume": 1e6,
                    }
                )
            out[s] = d.assign(div=0.0, split=0.0, prev=d["close"].shift(1))[
                lambda g: g.index >= start - pd.Timedelta(days=10)
            ]
        return out

    monkeypatch.setattr(ww.sb, "yahoo", bars)
    monkeypatch.setattr(ww.sb, "mend", lambda index, since, due: index)
    yield w
    ww.config.cache_clear()
    ww._work.clear()


at = lambda *a: datetime(2025, 10, *a, tzinfo=UTC).timestamp()
ledger = lambda: bot._read(ww.FILE, {})


def test_two_days_of_the_account(world):
    assert ww.status()["state"] == "waiting" and ww.status()["equity"] == ww.EQUITY0
    ww.tick(
        at(30, 12)
    )  # coins trade now; Jakarta's 30 October and New York's 29 October decide for their next openings
    L = ledger()
    assert not any(u["error"] for u in L["units"].values()), {m: u["error"] for m, u in L["units"].items()}
    assert L["units"]["coin"]["positions"] and L["units"]["idx"]["orders"] and L["units"]["us"]["orders"]
    assert sum(L["share"].values()) == pytest.approx(1, abs=1e-5) and all(s > 0 for s in L["share"].values())
    first = world["asked"]
    ww.tick(at(30, 13))
    assert world["asked"] == first and ledger() == L  # nothing is due twice
    ordered = {o["sym"]: o["to"] for o in L["units"]["idx"]["orders"]}
    world["newest"] = pd.Timestamp("2025-10-30")
    ww.tick(at(31, 12))
    L = ledger()
    assert not any(u["error"] for u in L["units"].values()) and len(L["days"]) == 2
    held = {s: p["weight"] for s, p in L["units"]["idx"]["positions"].items()}
    assert set(held) <= set(ordered) and len(held) >= len(ordered) - 2  # one or two may open at their upper limit
    assert all(held[s] == pytest.approx(ordered[s], abs=0.02) for s in held)
    assert (
        L["units"]["us"]["positions"] and L["voters"]["day"] == L["chosen"]["day"].replace("30", "31") == "2025-10-31"
    )
    line, s = L["days"][-1], ww.status()
    assert {"model_pct", "plain_pct", "plain_names"} <= set(line) and all(line["plain_names"].values())
    parts = sum(L["share"][m] * ww.unit_worth(L, m) / L["base"][m] for m in ww.MARKETS)
    assert s["equity"] == pytest.approx(L["start"] * (parts + 1 - sum(L["share"].values())), abs=0.01)
    assert {p["market"] for p in s["positions"]} == set(ww.MARKETS) and 0.05 < sum(
        p["weight"] for p in s["positions"]
    ) <= 1.001
    assert {
        "rule",
        "tier",
        "venue",
        "currency",
        "since",
        "state",
        "error",
        "late",
        "equity",
        "equity0",
        "return_pct",
        "halt_pct",
        "max_drawdown_pct",
        "closed",
        "tested",
        "positions",
        "orders",
        "trades",
        "days",
    } <= set(s)
    assert s["plain"]["holds"].keys() == set(ww.MARKETS)


def test_three_weeks_of_the_us_account_earn_what_the_versions_earn(world, tmp_path):
    """The clock, the orders and the account, day after day, against the tested arithmetic marked at the same close."""
    path, first = tmp_path / "watched_winners_seed.json", "2025-10-02"
    seed = json.loads(path.read_text(encoding="utf-8"))
    seed["voters"]["day"] = seed["chosen"]["day"] = first
    seed["model"] = {k: {d: r for d, r in v.items() if d < first} for k, v in seed["model"].items()}
    path.write_text(json.dumps(seed), encoding="utf-8")
    for d in pd.date_range("2025-10-03", "2025-10-23"):
        world["newest"] = d - ww.DAY
        ww._work.clear()
        ww.tick((d + pd.Timedelta(hours=12)).timestamp())
    L, x = ledger(), us()[0]
    last = pd.Timestamp(L["chosen"]["day"])
    keys = ww.five("watched", "us", last)
    held = pd.Series(ww.mean([ww.tranche(L["chosen"]["rows"][k][:-1], int(k.split()[-1][1:])) for k in keys]))
    today = float((held * (x["close"].loc[last] / x["open"].loc[last] - 1)[held.index]).sum())
    model = pd.Series(L["model"]["watched 2025 us"]).loc[first : f"{last - ww.DAY:%Y-%m-%d}"]
    unit = L["units"]["us"]
    assert last == pd.Timestamp("2025-10-22") == pd.Timestamp(unit["last"]) and not unit["error"]
    assert unit["equity"] / 1e6 == pytest.approx((1 + model).prod() * (1 + today), abs=2e-4)


def test_a_us_stock_that_was_taken_over_is_booked_out_and_never_ordered():
    days = pd.bdate_range(end="2026-12-21", periods=300)
    want = pd.DataFrame(True, index=days, columns=["LIVE", "GONE"])
    D = {
        "days": days,
        "since": len(days) - 1,
        "names": {},
        "win": {},
        "last": pd.Series({"LIVE": days[-1], "GONE": days[-1 - ww.GONE]}),
    }
    L = ww.blank()
    k = ww.versions("us", days[-1])
    L["chosen"] = {"day": "2026-12-21", "rows": {v: ["LIVE GONE"] * 66 for v in k}}
    L["units"]["us"]["cash"] = 5e5
    L["units"]["us"]["positions"] = {
        "GONE": {"qty": 100.0, "price": 50.0, "entry": 40.0, "paid": 4000.0, "got": 0.0, "day": "2026-10-01"}
    }
    with pytest.MonkeyPatch.context() as m:
        m.setattr(ww, "measures", lambda views: {})
        m.setattr(ww, "counts", lambda names, day: None)
        m.setattr(ww, "us_select", lambda key, won, M: want)
        D["win"] = {" ".join(v.split()[:2]): None for v in k}
        orders = ww.us_decide(L, D, days[-1], days[-1] - ww.DAY)
    assert [o["sym"] for o in orders] == ["LIVE"] and set(L["plain"]["us"]) == {"LIVE"}
    assert not L["units"]["us"]["positions"] and L["units"]["us"]["trades"][-1]["why"] == "no longer traded"


@pytest.mark.parametrize("fault", ["no views", "a day not fully counted", "no coin bars", "old views"])
def test_a_bad_answer_leaves_every_position_alone(world, fault):
    ww.tick(at(30, 12))
    before = ledger()
    world["newest"] = pd.Timestamp("2025-10-30") if fault != "old views" else pd.Timestamp("2025-10-22")
    if fault == "no views":
        world["views"] = lambda s: s * 0
    if fault == "a day not fully counted":
        world["views"] = lambda s: s.where(s.index < s.index[-1], s * 0.1)
    if fault == "no coin bars":
        world["coins"] = lambda f: f.iloc[:, :3]
    ww.tick(at(31, 12))
    L = ledger()
    failed = {"coin"} if fault == "no coin bars" else set(ww.MARKETS)
    for m in failed:
        assert L["units"][m]["error"] and L["units"][m]["next_try"] > at(31, 12)
        assert L["units"][m]["positions"] == before["units"][m]["positions"] and L["units"][m].get("orders") == before[
            "units"
        ][m].get("orders")
    assert ww.status()["error"]


def test_slow_reading_waits_without_touching_the_ledger(world, monkeypatch):
    monkeypatch.setattr(ww, "read", lambda articles, day: 5)
    ww.tick(at(30, 12))
    assert not ledger()


def test_the_stop_sells_everything_and_stays_shut(world, monkeypatch):
    ww.tick(at(30, 12))
    L = ledger()
    L["peak"] = L["equity"] / (1 - ww.HALT / 100) * 1.02
    bot._write(ww.FILE, L)
    world["newest"] = pd.Timestamp("2025-10-30")
    ww.tick(at(31, 12))
    L = ledger()
    assert (
        L["killed"]
        and not L["units"]["coin"]["positions"]
        and L["units"]["idx"]["killed"]
        and ww.status()["state"] == "killed"
    )
    assert all("sell" in o for o in L["units"]["idx"]["orders"])


def test_views_are_asked_politely_and_only_once(monkeypatch, tmp_path):
    sent = []

    class Answer:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps({"items": [{"timestamp": "2026122000", "views": 7}]}).encode()

    monkeypatch.setattr(ww, "CACHE", tmp_path)
    monkeypatch.setattr(ww.urllib.request, "urlopen", lambda r, timeout: sent.append(r) or Answer())
    ww._calls.clear()
    day, articles = pd.Timestamp("2026-12-20"), [f"en:A/{i} b" for i in range(12)]
    assert ww.read(articles, day) == 3 and len(sent) == ww.A_MINUTE  # the rest waits for the next minute
    assert (
        sent[0].full_url.split("/daily/")[0].endswith("en.wikipedia/all-access/user/A%2F0_b")
        and sent[0].get_header("User-agent") == "paper-research-reader"
    )
    ww._calls.clear()
    assert ww.read(articles, day) == 0 and len(sent) == 12
    assert ww.read(articles, day) == 0 and len(sent) == 12
    ww._calls.clear()


def test_us_bars_come_in_parts_and_a_holiday_asks_for_one_name(monkeypatch, tmp_path):
    days, asked = pd.bdate_range("2025-06-02", "2026-12-22"), []

    def fetch(names, start, session, must=None):
        asked.append(list(names))
        return {
            n: pd.DataFrame(
                {k: 0.0 if k in ("div", "split") else 10.0 for k in ww.idx_panel.FIELDS},
                days[(days >= start) & (days <= session)],
            )
            for n in names
        }

    monkeypatch.setattr(ww, "CACHE", tmp_path)
    monkeypatch.setattr(ww, "PART", 2)
    monkeypatch.setattr(ww.idx_panel, "_fetch", fetch)
    ww._work.clear()
    day = pd.Timestamp("2026-12-21")
    assert ww.us_panel(day, ["A", "B", "C"]) is None
    first = ww.us_panel(day, ["A", "B", "C"])
    assert (
        list(first["close"]) == ["A", "B", "C"]
        and first["close"].index[-1] == day
        and asked == [["SPY"], ["A", "B"], ["C"]]
    )
    assert ww.us_panel(day, ["A", "B", "C"])["close"].equals(first["close"]) and len(asked) == 3  # from disk
    with pytest.raises(RuntimeError, match="holiday"):
        ww.us_panel(pd.Timestamp("2026-12-25"), ["A", "B", "C"])
    assert asked[-1] == ["SPY"]
    assert (
        ww.us_panel(days[-1], ["A", "B", "C"]) is None
        and ww.us_panel(days[-1], ["A", "B", "C"])["close"].index[-1] == days[-1]
    )


def test_the_real_lists_and_choices_fit_together():
    c, seed = ww.config(), ww.blank()
    for year in ("2026", "2027"):
        for book in ("watched", "plain"):
            assert all(
                len(c["picks"][year][book][m]) == (60 if (book, m) == ("plain", "idx") else 5) for m in ww.MARKETS
            )
    day = pd.Timestamp("2026-12-24")
    assert (
        ww.running(day) == ["2026", "2027"]
        and ww.running(pd.Timestamp("2027-01-04")) == ["2027"]
        and ww.pick_year(2028) == "2027"
    )
    assert set(ww.versions("idx", day)) <= set(seed["voters"]["books"]) and set(ww.versions("us", day)) <= set(
        seed["chosen"]["rows"]
    )
    w = ww.split(seed, "watched", day)
    assert sum(w.values()) == pytest.approx(1) and min(w.values()) > 0.1
    assert len(c["articles"]["us"]) > 1000 and len(c["articles"]["idx"]) > 200 and "BTCUSDT" in c["articles"]["coin"]
    assert ww.TESTED["max_drawdown_pct"] * 1.25 == pytest.approx(ww.HALT, abs=0.5)

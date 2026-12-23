"""Quarter Opener on paper (forwardtest/quarter_opener.py) against the reviewer's rebuild in round20/review_idx_ownership."""
import io
import json
import urllib.error
import zipfile

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot, idx_panel
from lemma.forwardtest import quarter_opener as qo
from lemma.forwardtest import stock_book as sb

FIX = np.load(bot.ROOT / "tests/fixtures/round20/quarter_opener.npz")
META = json.loads(str(FIX["meta"]))
D = pd.Timestamp


def frames(m):
    """The exchange's summary and the dividends of the reviewer's panel: 240 sessions, the deciding one, and what followed."""
    days, get = pd.DatetimeIndex(m["days"]), lambda k: FIX[f"{m['day']}|{k}"].astype(float)
    close = get("close")
    out = {"close": close, "prev": get("gap") + np.vstack([0 * close[:1], close[:-1]])}
    for k in ("high", "low", "volume", "value"):
        x = get(k)
        out[k] = np.vstack([np.zeros((len(close) - len(x), close.shape[1])), x])
    out["listed"] = np.tile(get("listed"), (len(close), 1))
    cols = [f"{n}.JK" for n in m["names"]]
    return {k: pd.DataFrame(v, days, cols) for k, v in out.items()}, pd.DataFrame(get("div"), days, cols)


@pytest.mark.parametrize("m", META, ids=[m["day"] for m in META])
def test_the_reviewers_ranking(m):
    w, paid = frames(m)
    got = qo.ranking({k: f.loc[:m["day"]] for k, f in w.items()}, paid.loc[:m["day"]], pd.Series(m["banks"]).add_suffix(".JK"))
    assert len(got) == m["count"] > 100
    assert list(got.index[:15]) == [f"{n}.JK" for n, _ in m["best"][:15]]                # further down some stocks tie
    assert got["score"].iloc[:25].tolist() == pytest.approx([v for _, v in m["best"]], abs=1e-9)
    assert got["value"].iloc[:10].tolist() == pytest.approx([m["value"][n] for n, _ in m["best"][:10]], rel=1e-6)


@pytest.fixture
def exchange(monkeypatch, tmp_path):
    """The autumn of 2026, with the last known session in `seen`. Yahoo has no usable open."""
    m = META[0]
    w, paid = frames(m)
    seen = {"end": D(m["day"])}
    cut = lambda f: f.loc[:seen["end"]]
    index = pd.DataFrame({k: 8000.0 for k in ("open", "high", "low", "close", "volume", "prev")}, w["close"].index)

    def official(days):
        if days[-1] > seen["end"]:
            raise RuntimeError(f"the exchange's summary of {days[-1].date()} is not out yet")
        return {k: f.reindex(days) for k, f in w.items()}

    def yahoo(syms, start):
        out = {"^JKSE": cut(index).drop(D("2026-10-07"), errors="ignore")}               # Yahoo loses a day of the index now and then
        for s in set(syms) & set(w["close"]):
            f = pd.DataFrame({k: w[k][s] for k in ("high", "low", "close", "volume", "prev")}).assign(open=1, div=paid[s], split=0.0)
            out[s] = cut(f[f["volume"] > 0])
        return out

    monkeypatch.setattr(qo, "official", official)
    monkeypatch.setattr(sb, "was_session", lambda day: day in w["close"].index and day <= seen["end"])
    monkeypatch.setattr(sb, "yahoo", yahoo)
    monkeypatch.setattr(idx_panel, "load", lambda session, sessions=800: {"close": cut(w["close"]), "div": cut(paid), "index": cut(index)[["close"]]})
    monkeypatch.setattr(qo, "SEED", {m["month"]: m["banks"]})
    cfg = sb._idx_cfg()                                          # markets.yaml knows the rule of 20 October on; before it the lower limit was 15%
    cfg["auto_rejection"]["bands"] = [b | ({"arb_pct": 15} if "arb_pct" in b else {}) for b in cfg["auto_rejection"]["bands"]]
    monkeypatch.setattr(sb, "_idx_cfg", lambda: cfg)
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)

    def evening(day):
        seen["end"] = D(day)
        now = D(day).tz_localize(sb.VENUE["idx"]["tz"]).timestamp() + 18 * 3600
        monkeypatch.setattr(sb.time, "time", lambda: now)
        qo.tick(now)
        return json.loads((tmp_path / qo.BOOK.file).read_text(encoding="utf-8"))
    return m, evening


def test_a_whole_quarter_through_the_paper_account(exchange):
    """From the evening of 30 September to the sale 15 sessions after the purchase: the reviewer's ten trades and his account."""
    m, evening = exchange
    days = m["days"][m["days"].index(m["day"]):]
    L = evening(days[0])
    assert L["error"] is None and [o["sym"][:4] for o in L["orders"]] == [n for n, _ in m["best"][:10]]
    account = []
    for d in days[1:18]:
        L = evening(d)
        assert L["error"] is None, L["error"]
        assert len(L["positions"]) == (10 if d < days[16] else 0) and len(L["orders"]) == (10 if d == days[15] else 0)
        account.append(L["equity"] / 1e8)
    assert account == pytest.approx(m["equity"][:17], abs=2e-6)
    got = {t["sym"][:4]: t for t in L["trades"]}
    assert set(got) == {t[0] for t in m["trades"]}
    for name, bought, sold, ret, _ in m["trades"]:
        assert (got[name]["opened"], got[name]["closed"]) == (bought, sold) and got[name]["ret_pct"] == pytest.approx(100 * ret, abs=0.006)
    s = qo.status()
    assert s["rule"] == "idx-quarter-opener" and s["tier"] == "MOONSHOT" and s["venue"] == "idx" and s["halt_pct"] == 21


def test_an_evening_missed_at_the_turn_is_bought_one_session_late_and_not_later(exchange):
    m, evening = exchange
    days = m["days"][m["days"].index(m["day"]):]
    evening(days[-20 - len(days)] if len(days) > 40 else m["days"][m["days"].index(m["day"]) - 1])
    L = evening(days[1])
    assert L["error"] is None and L["positions"] == {} and len(L["orders"]) == 10 and "one session late" in L["orders"][0]["why"]
    assert [o["sym"][:4] for o in L["orders"]] == [n for n, _ in m["best"][:10]]    # still ranked at the close of the old quarter
    L = evening(days[2])
    assert len(L["positions"]) == 10 and L["orders"] == []


def test_two_sessions_late_leaves_the_quarter_out(exchange):
    m, evening = exchange
    L = evening(m["days"][m["days"].index(m["day"]) + 2])
    assert L["error"] is None and L["orders"] == [] and L["positions"] == {}


def test_the_turn_of_the_year():
    last = D("2026-12-30")                                       # the exchange's own calendar: closed on the 31st and the 1st
    assert qo.next_session(last) == D("2027-01-04") and qo.next_session(D("2027-03-31")) == D("2027-04-01")
    assert qo.next_session(D("2026-12-23")) == D("2026-12-24")
    assert len(qo.SEED["2026-11"]) > 900 and qo.foreign_banks(last)["BBCA.JK"] == qo.SEED["2026-11"]["BBCA"]


def test_ksei_files(monkeypatch, tmp_path):
    """A month is read once and kept; a name KSEI does not know means an older day, then the month before."""
    asked = []

    def urlopen(req, timeout):
        asked.append(req.full_url[-12:-4])
        if asked[-1] != "20270226":
            raise urllib.error.HTTPError(req.full_url, 500, "no such file", {}, None)
        rows = ["Date|Code|Type|Foreign IB |Total"] + [f"26-FEB-2027|A{i:03d}|{kind}| {i} |0" for i in range(600) for kind in ("EQUITY", "CORPORATE BOND")]
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            z.writestr(zipfile.ZipInfo("x.txt", (2027, 3, 1, 6, 0, 0)), "\n".join(rows))
        return io.BytesIO(b.getvalue())

    monkeypatch.setattr(qo, "CACHE", tmp_path)
    monkeypatch.setattr(qo, "SEED", {})
    monkeypatch.setattr(qo.urllib.request, "urlopen", urlopen)
    assert qo.foreign_banks(D("2027-03-31"))["A007.JK"] == 7 and asked == ["20270226"]
    assert qo.foreign_banks(D("2027-03-31"))["A599.JK"] == 599 and len(asked) == 1
    with pytest.raises(RuntimeError, match="KSEI has no"):
        qo.foreign_banks(D("2027-06-30"))

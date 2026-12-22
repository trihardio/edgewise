"""The Flow Machine on paper against this lab's own code: python wire_flow_machine.py parity | fixture | pick YEAR.

parity: src/edgewise/forwardtest/flow_machine.py, given only the days it has live, against the lab's saved weights.
fixture: the lab's code on 45 real coins, saved for tests/test_flow_machine.py.
pick: the lab's 1 January procedure for YEAR, saved in config/round19/flow_machine.json. It takes the lab's own past books to
2026-10-31 and rebuilds every later day from the live feeds (the lab's November had no positioning data, and no taker
data for HYPE, AERO and MARSCOIN). The 2027 pick saved on 2026-12-22 reads up to 21 December: run this again on 1 January after
00:05 UTC (about 4 minutes) for the full year; the book uses the new pick from its next rebalance.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
os.chdir(HERE / "flowbook")
sys.path[:0] = [str(HERE / "flowbook"), str(ROOT / "src")]
sys.dont_write_bytecode = True
import warnings

from core import *
from v2 import trend

from edgewise.forwardtest import flow_book as fb
from edgewise.forwardtest import flow_machine as mm
from edgewise.forwardtest import flow_v2 as f

warnings.filterwarnings("ignore")
FILES = {**{k: k for k in mm.HOURS}, "hqv": "qv", "oi": "oi_last", "oiv": "oiv_last", "ls": "ls_mean", "tta": "tta_mean", "ttp": "ttp_mean"}
short = lambda d: d.set_axis([k.split(":")[1] for k in d], axis=1)
utc = lambda d: pd.Timestamp(d, tz="UTC")


def inputs(P):
    """The lab's raw facts under the module's names."""
    sys.path.insert(0, str(R18))
    import facts as X
    S = X.spot("full", P.idx, pd.Index(P.cols))
    R = {"close": P.c, "high": P.h, "low": P.l, "qv": P.qv, "taker": P.taker, "fund": P.fund} | {k: P.fact(v) for k, v in FILES.items()}
    return {k: short(v) for k, v in (R | {"spot_close": S["close"], "spot_qv": S["qv"], "spot_buy": S["tbq"]}).items()}


def member(P):
    return short(P.uni(100) & P.taker.rolling(7, min_periods=5).mean().notna())


def keep(Z, end):
    """a10_blind.chain with the t above 2 rule: {fact: (t, sign)}, strongest first."""
    past = Z[str(START.date()):end]
    past = past.where(past != 0)
    n = past.notna().sum()
    t = (past.mean() / past.std() * np.sqrt(n)).where(n > 180).dropna()
    return t, t[t.abs() > 2].sort_values(key=abs, ascending=False)


def live(R, u, rank, day, signs, rows=50):
    """The module's weights for `day`, from windows as long as it has live."""
    end = u.index.get_loc(day) + 1
    now = {k: v.iloc[end - 198:end] for k, v in R.items()}
    return mm.book(mm.facts(now), signs, u.iloc[end - rows:end], rank.iloc[end - rows:end], now["close"]).iloc[-1]


def parity():
    P, Z = Panel(end=utc("2026-12-01")), pd.read_parquet("data/zoo_gross.parquet")
    T, Q = (short(pd.read_parquet(f"data/T_{k}.parquet").reindex(P.idx).astype(float)) for k in ("blind_t2", "trend"))
    R, u, rank = inputs(P), member(P), short(P.rank)
    for day in ("2022-06-15", "2023-03-10", "2024-08-05", "2025-10-10", "2026-02-10", "2026-05-20", "2026-08-14", "2026-10-30"):
        d = utc(day)
        signs = {k: int(np.sign(v)) for k, v in keep(Z, f"{d.year - 1}-12-31")[1].items() if k != "age"}
        gap = (live(R, u, rank, d, signs) - T.loc[d]).abs()
        print(f"{day} facts {len(signs)} max {gap.max():.1e} sum {gap.sum():.1e} worst {gap.idxmax()} gross {T.loc[d].abs().sum():.3f}",
              f"with trend {(T + Q).loc[d].abs().sum():.3f}", flush=True)
    saved = json.loads(mm.PICKS.read_text(encoding="utf-8")).get("2026") if mm.PICKS.exists() else None
    print("saved 2026 pick is the lab's:", saved and saved["facts"] == {k: int(np.sign(v)) for k, v in keep(Z, "2025-12-31")[1].items()})


def fixture():
    import feats
    P = Panel(end=utc("2026-10-21"))
    n = P.fact("ls_mean").iloc[-60:].notna().sum()
    few = [k for k in P.cols if n[k] and P.rank[k].iloc[-1] <= 100 and k not in ("binance:BTCUSDT", "binance:ETHUSDT")][:43]
    P.idx, P.cols = P.idx[-420:], sorted({*few, "binance:BTCUSDT", "binance:ETHUSDT"})
    for k in ("o", "h", "l", "c", "qv", "taker", "fund", "fp"):
        setattr(P, k, getattr(P, k).reindex(index=P.idx, columns=P.cols).astype(np.float32).astype(float))
    P.med = P.qv.rolling(30, min_periods=15).median()
    P.age, P.vol = P.c.notna().cumsum().where(P.c.notna()), P.c.pct_change(fill_method=None).rolling(30, min_periods=20).std()
    P.rank = P.med.rank(axis=1, ascending=False)
    signs = {k: int(np.sign(v)) for k, v in keep(pd.read_parquet("data/zoo_gross.parquet"), "2025-12-31")[1].items()}
    u, F = P.uni(100) & P.taker.rolling(7, min_periods=5).mean().notna(), feats.facts(P)
    X = np.stack([pct(F[k].replace([np.inf, -np.inf], np.nan), u).fillna(0).to_numpy(np.float32) for k in signs], axis=-1)
    S = pd.DataFrame((X @ np.sign(np.array(list(signs.values()), float))).astype(np.float32), P.idx, P.cols).where(u)
    T = sum(fifths(P, S.where(P.uni(top)), q) for q in (.1, .2, .3) for top in (40, 80, 100)) / 9
    T = sum(w * hold(T, H) for H, w in f.HOLDS.items())
    R, out = inputs(P), ROOT / "tests/fixtures/round19/flow_machine.npz"
    far = ("close", "high", "low", "qv", "taker")
    np.savez_compressed(out, coins=np.array(list(R["close"])), last=str(P.idx[-1].date()), signs=json.dumps(signs),
                        want=short(T).iloc[-3:].to_numpy(), u=u.iloc[-24:].to_numpy(), rank=P.rank.iloc[-24:].to_numpy(np.float32),
                        **{k: v.iloc[-(143 if k in far else 53):].to_numpy(np.float32) for k, v in R.items()})
    print(out, out.stat().st_size, "gross", T.iloc[-3:].abs().sum(axis=1).round(3).tolist())


def patient(read, tries=8):
    """Ask again a minute later: the app and the live books share Binance's limit with this script."""
    for _ in range(tries - 1):
        try:
            return read()
        except RuntimeError as e:
            print("waiting:", str(e)[:100], flush=True)
            time.sleep(60)
    return read()


def pick(year):
    """Everything after 2026-10-31 comes from the live feeds; the past books and the choice are the lab's formulas."""
    cut = utc("2026-11-01")
    for mod in (f, mm):                                                                           # copies: the live books' caches are only read
        mine = ROOT / "data/cache/flow_machine/pick" / mod.RULE
        if mod.CACHE.exists() and not mine.exists():
            shutil.copytree(mod.CACHE, mine, ignore=shutil.ignore_patterns("pick", "*.tmp"))
        mod.CACHE = mine
    end = min(utc(f"{year}-01-01"), pd.Timestamp(time.time(), unit="s", tz="UTC").floor("D"))    # the first day not read
    P = Panel(end=utc("2026-12-01"))
    lab = inputs(P)
    days = pd.date_range(P.idx[0], end - f.DAY, freq="D")
    syms = [s for s in fb.coins() if f"binance:{s}" in P.cols]
    parts = [patient(lambda a=a: mm.daily(syms[a:a + 100], end, 499)) for a in range(0, len(syms), 100)]
    new = {k: pd.concat([x[k] for x in parts], axis=1) for k in parts[0]}
    funds = {k: pd.DataFrame({d: f._funding_day(d + lag) for d in pd.date_range(cut, end - f.DAY)}).T for k, lag in
             (("fund", pd.Timedelta(0)), ("fp", pd.Timedelta(minutes=1)))}                       # a 00:00 stamp is paid by the day before
    for d in funds.values():
        d.index = pd.DatetimeIndex([x.floor("D") for x in d.index])
    names = {"o": "open", "h": "high", "l": "low", "c": "close", "qv": "qv", "taker": "taker"}
    for a, b in names.items():
        x = getattr(P, a)
        y = new[b].set_axis([f"binance:{s}" for s in new[b]], axis=1).reindex(columns=x.columns)
        setattr(P, a, pd.concat([x[x.index < cut], y[y.index >= cut].combine_first(x[x.index >= cut])]).reindex(days))
    for a, y in funds.items():
        x = getattr(P, "fund" if a == "fund" else "fp")
        y = y.set_axis([f"binance:{s}" for s in y], axis=1).reindex(columns=x.columns)
        setattr(P, a, pd.concat([x[x.index < cut], y.combine_first(x[x.index >= cut])]).reindex(days))
    P.idx, P.fp = days, P.fp.fillna(0)
    P.ret = (P.o.shift(-1) / P.o - 1).fillna(P.c / P.o - 1)
    P.net = P.ret.fillna(0) - P.fp
    P.med = P.qv.rolling(30, min_periods=15).median()
    P.age, P.vol = P.c.notna().cumsum().where(P.c.notna()), P.c.pct_change(fill_method=None).rolling(30, min_periods=20).std()
    P.rank = P.med.rank(axis=1, ascending=False)

    u = member(P)
    since = cut - 12 * f.DAY                                                                      # ten tranches of the first new book
    need = u.loc[since:].loc[:, lambda x: x.any()]
    need = need[[s for s in need if s in new["close"]]]
    span = pd.date_range(cut, end - f.DAY)                                                         # the lab's own files end where these begin
    back = lambda n: (need.reindex(span, fill_value=False).iloc[::-1].rolling(n, min_periods=1).max().iloc[::-1] > 0) & new["close"][list(need)].notna().reindex(span)
    got = {"hourly": patient(lambda: mm.hourly(back(31), 3000)), "ttp": patient(lambda: mm.top_positions(back(8), end, 3000))}
    more = {k: got["ttp" if k == "ttp" else "hourly"].pivot(index="day", columns="sym", values=k) for k in (*mm.HOURS, "ttp")}
    more |= patient(lambda: f.positioning(need.reindex(span, fill_value=False), end, 3000)) | mm.spot(list(need), end, 499)
    R = {"close": P.c, "high": P.h, "low": P.l, "qv": P.qv, "taker": P.taker, "fund": P.fund}
    R = {k: short(v) for k, v in R.items()}
    for k, y in more.items():
        x = lab[k]
        y = y.astype(float).reindex(columns=x.columns)
        R[k] = pd.concat([x[x.index < cut], y[y.index >= cut].combine_first(x[x.index >= cut])]).reindex(days)
    tail = {k: v.loc[since - 200 * f.DAY:] for k, v in R.items()}
    F = mm.facts(tail) | {"age": short(P.age)}

    Z = pd.read_parquet("data/zoo_gross.parquet")
    fresh = {}
    for k in Z:
        s = pct(F[k].replace([np.inf, -np.inf], np.nan).reindex(days).set_axis(P.cols, axis=1), u.set_axis(P.cols, axis=1)).loc[since:]
        s = s.reindex(days)
        fresh[k] = pnl(P, sum(hold(fifths(P, s.where(P.uni(t))), 10) for t in (40, 80)) / 2, 0)
    fresh = pd.DataFrame(fresh)
    same = pd.concat([Z.loc["2026-11-01":"2026-11-30"].stack(), fresh.loc["2026-11-01":"2026-11-30"].stack()], axis=1).dropna()
    print("November books, lab against live feeds: correlation", round(same[same[0] != 0].corr().iloc[0, 1], 4))
    Z = pd.concat([Z[Z.index < cut], fresh[(fresh.index >= cut) & (fresh.index < utc(f"{year}-01-01"))]])
    t, kept = keep(Z, f"{year - 1}-12-31")
    old = keep(pd.read_parquet("data/zoo_gross.parquet"), "2026-11-30")[1]
    book, Q = base(P), trend(P)
    vt = lambda x: band(P, vol_target(P, x), f.BAND)
    H = {"none": book, "trend": book + Q, "vt": vt(book), "trend+vt": vt(book + Q)}
    sharpe = {k: round(float(g(pnl(P, x)["2020-09":f"{year - 1}-12-31"])), 4) for k, x in H.items()}
    got = {"data_to": str((end - f.DAY).date()), "layer": max(sharpe, key=sharpe.get), "layer_sharpe": sharpe,
           "facts": {k: int(np.sign(v)) for k, v in kept.items()}, "t": {k: round(float(v), 2) for k, v in kept.items()}}
    print("near the bar:", {k: round(float(v), 2) for k, v in t.items() if 1.8 < abs(v) < 2.2})
    print("against the lab's own data to 30 November: added", sorted(set(kept.index) - set(old.index)), "dropped", sorted(set(old.index) - set(kept.index)))
    save(year, got)


def save(year, got):
    all_ = json.loads(mm.PICKS.read_text(encoding="utf-8")) if mm.PICKS.exists() else {}
    mm.PICKS.write_text(json.dumps(all_ | {str(year): got}, indent=1) + "\n", encoding="utf-8")
    print("saved", year, got["layer"], got.get("layer_sharpe"), len(got["facts"]), "facts, data to", got["data_to"])


if __name__ == "__main__":
    if sys.argv[1] == "pick" and sys.argv[2] == "2026":                                           # the lab's own, from its saved books
        kept = keep(pd.read_parquet("data/zoo_gross.parquet"), "2025-12-31")[1]
        save(2026, {"data_to": "2025-12-31", "layer": "trend", "facts": {k: int(np.sign(v)) for k, v in kept.items()},
                    "t": {k: round(float(v), 2) for k, v in kept.items()}})                      # layer: out/a17_chain.txt
    elif sys.argv[1] == "pick":
        pick(int(sys.argv[2]))
    else:
        {"parity": parity, "fixture": fixture}[sys.argv[1]]()

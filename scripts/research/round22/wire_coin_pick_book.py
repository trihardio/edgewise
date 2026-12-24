"""The yearly choice of the Coin Pick Book, made with the lab's own procedure (picks_coins/b5_blind.py and b6_family.py with `clean`), and the settings
both live modules read:

config/round22/coin_pick_book.json   the 16 ways of choosing facts for 2026 and 2027
config/round22/coin_rank.json        the lab's rules.json for those years: how far coins travel in a week, and the chance of each grade
config/round22/coin_moves.json       each coin's slow variance at the last research day, so the live "usual 7-day move" starts from its whole history

2026 is the choice the reviewed returns used (checked against the lab's log by tests/test_coin_pick_book.py). 2027 is the same choice on data to
21 December 2026. For 2028 the lab's panel (b1_panel.py, b4_facts.py, b10_clean.py, c1_fwd.py) must first be continued with 2027's days.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_coin_pick_book.py
"""
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent / "picks_coins"
OUT = Path(__file__).resolve().parents[3] / "config/round22"
sys.path.insert(0, str(LAB))
sys.dont_write_bytecode = True
from rank import TOP, H, close, days, isbin, keys, np, nw, pct, pd

YEARS = (2026, 2027)
FAM = {"taker": ["taker3", "taker7", "taker14", "taker28", "taker_chg"], "funding": ["fund1", "fund3", "fund7", "fund14", "fund_chg"], "buying on oi": ["buy_oi7", "buy_oi28"],
       "oi": ["oi_chg7", "oi_chg30", "oi_size"], "crowd": ["crowd7", "crowd_chg", "top7"], "returns": ["ret1", "ret3", "ret7", "ret14", "ret30", "ret90", "high20", "high90"],
       "swings": ["vol30", "vol7", "vol_ratio", "best30", "skew30", "range7"], "size": ["age", "size", "vol_up", "illiq"]}
U = TOP[200]
F = np.load(H / "data/fwd.npz")
net = np.clip(np.where(U, F["ret7"] - F["fund7"], np.nan).astype(float), -1, 3)
t0 = days.get_loc(pd.Timestamp("2020-07-01"))
cut = {y: (days.get_loc(pd.Timestamp(f"{y}-01-01")) if y < 2027 else len(days) + 10) - 9 for y in YEARS}  # 9 days before 1 January; 2027's falls after the data


def spread(p):
    """Daily (best fifth minus worst fifth of the next week's net return) / 2."""
    s = (np.nanmean(np.where(p > .8, net, np.nan), 1) - np.nanmean(np.where(p <= .2, net, np.nan), 1)) / 2
    s[np.isfinite(p).sum(1) < 20] = np.nan
    return s


Z = np.load(H / "data/facts_clean.npz")
RK, S = {}, {}
for k in Z.files:
    p = pct(Z[k], U)
    RK[k], S[k] = np.nan_to_num(p - .5).astype("float32"), spread(p)
picks = {}
for y in YEARS:
    e, out = cut[y], []
    T = pd.Series({k: nw(S[k][t0:e], 7)[1] for k in Z.files}).dropna()
    T = T[T.abs() > .3]
    o = T.reindex(T.abs().sort_values(ascending=False).index)
    for rule in ("t1.5", "t2", "best5", "best8", "best12"):
        q = o[o.abs() > float(rule[1:])] if rule[0] == "t" else o.head(int(rule[4:]))
        q = q if len(q) >= 3 else o.head(3)
        out += [{"name": rule, "votes": False, "groups": [{k: int(np.sign(v)) for k, v in q.items()}]}]
    for bar in (.5, 1., 1.5):
        groups = []
        for ks in FAM.values():
            on = {k: int(np.sign(T[k])) for k in ks if k in T.index and abs(T[k]) > bar}
            if on and nw(spread(pct(np.where(U, sum(v * RK[k] for k, v in on.items()), np.nan), U))[t0:e], 7)[1] > bar:
                groups.append(on)
        out += [{"name": f"family {bar:g}", "votes": True, "groups": groups}]
    picks[str(y)] = out
    print(y, "t by fact", o.round(1).to_dict())
    print(y, {v["name"]: [len(g) for g in v["groups"]] for v in out})
about = ("How the Coin Pick Book ranks coins each year: 8 ways of choosing facts, each with today's rank alone and with its 14-day mean (16 books, averaged). A group is a sum of centred "
         "ranks with these signs; with votes, each group is ranked again before the sum. Made by scripts/research/round22/wire_coin_pick_book.py from data before that January (2027: to 2026-12-21).")
(OUT / "coin_pick_book.json").write_text(json.dumps({"about": about, "picks": picks}, indent=1), encoding="utf-8")
rules = json.loads((H / "rules.json").read_text(encoding="utf-8"))
(OUT / "coin_rank.json").write_text(json.dumps({
    "about": "scripts/research/round22/picks_coins/rules.json. up/dn: the move (in usual 7-day moves) that 1 coin-week in 20 (95) or in 50 (98) of all earlier years went beyond. "
             "chances: percent, over 7 days with that plan, after costs; the lower of two measurements for each grade.",
    **{str(y): rules[str(y)] for y in YEARS}}, indent=1), encoding="utf-8")
r2 = np.log(close.clip(lower=1e-12)).diff() ** 2
lam = .5 ** (1 / 756)
num = den = np.zeros(r2.shape[1])
for row in r2.to_numpy():  # pandas' ewm(adjust=True): a missing day still ages the sums
    ok = np.isfinite(row)
    num, den = num * lam + np.where(ok, row, 0), den * lam + ok
assert np.allclose((num / np.where(den > 0, den, 1))[den > 20], r2.ewm(halflife=756, min_periods=20).mean().ffill().iloc[-1].to_numpy()[den > 20], rtol=1e-6)
live = isbin & (den > 0) & close.tail(30).notna().any().to_numpy()
(OUT / "coin_moves.json").write_text(json.dumps({"day": f"{days[-1]:%Y-%m-%d}", "coins": {keys[i].split(":")[1]: [float(f"{num[i]:.6g}"), float(f"{den[i]:.6g}")] for i in np.flatnonzero(live)}},
                                                separators=(",", ":")), encoding="utf-8")
print("coins with a slow variance", int(live.sum()))

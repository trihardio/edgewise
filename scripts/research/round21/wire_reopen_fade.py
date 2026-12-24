"""The yearly settings of Reopen Fade, and its test fixture, made with the reviewer's own code (review_coin_calendar/panel.py and sim.py).

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round21/wire_reopen_fade.py <scratch folder> [fixture]

Run from the repo root. Prints the five best settings on all days before each January, for config/round21/reopen_fade.json, and writes
returns and the trades of one setting to the scratch folder. The hourly panel (about 600 MB) goes to the scratch folder too: delete it afterwards.
"""
import json
import os
import sys

R = "scripts/research/round21/review_coin_calendar/"
OUT = sys.argv[1].rstrip("/") + "/"


def code(name: str) -> str:
    src = open(R + name, encoding="utf8").read()
    return src.replace("O='scripts/research/round21/review_coin_calendar/data/'", f"O={OUT!r}").replace("P=R+'data/'", f"P={OUT!r}")


if not os.path.exists(OUT + "f.npy") or not os.path.exists(OUT + "syms.txt"):
    exec(code("panel.py"), {"__name__": "panel"})
g = {"__name__": "sim"}


def fixture() -> None:
    """tests/fixtures/round21/reopen_fade.npz: every notice the review took and the perps that traded then, and three trades of 2026 hour by hour."""
    import re

    import numpy as np
    sys.path.insert(0, "src")
    from lemma.forwardtest import reopen_fade as rf
    pd, O, Q, F, syms, ix = (g[k] for k in ("pd", "O", "Q", "F", "syms", "ix"))
    # the words, on every title of the raw archives
    S = "scripts/research/round21/coin_calendar/data/"
    raw = [(t, x.split(" | ")[0][:300]) for t, x in pd.read_parquet(S + "binance_announcements.parquet")[["ts", "text"]].values if x]
    for f, i, j in (("kc/all.tsv", 0, 1), ("okx/all.tsv", 2, 3)):
        raw += [(int(p[i]), p[j]) for line in open(S + f, encoding="utf8") if len(p := line.rstrip("\n").split("\t")) > j]
    cand = pd.read_csv(R + "cand.csv")
    theirs = set(zip(cand.title, cand.kind))
    mine = {(x, k) for _, x in raw if (k := rf.kind(x))}
    others = theirs - mine
    print(len(raw), "titles;", len(mine), "taken;", len(mine - theirs), "not in the review;", len(others), "only there, from the Binance site")
    rows, base = [], {}
    for i, s in enumerate(syms):
        base.setdefault(re.sub(r"^(1000000|10000|1000|1M)(?=[A-Z])", "", s[:-4]), []).append(i)
        base.setdefault(s[:-4], []).append(i)
    E = pd.read_csv(R + "my_events_all.csv", parse_dates=["t"])
    for (t, h, src, kind, title), x in E.groupby(["t", "h", "src", "kind", "title"], sort=False):
        near = sorted({i for w in re.findall(r"[A-Z0-9]{1,12}", title) for i in base.get(w, []) if Q[i, h] > 0})
        rows.append([src, kind, title, [syms[i] for i in near], list(x.sym)])
    # three trades of 2026 through the five settings of 2026
    E = pd.read_csv(R + "my_events.csv", parse_dates=["t"])
    E = E[E.sym.isin(["MANTRAUSDT", "SOLVUSDT", "ZROUSDT"]) & (E.t.dt.year == 2026)]
    trades, arrays = [], {}
    for v in g["prep"](E):
        h, five = v["h"], [("any", 168, "be", "vol"), ("nd", 168, "be", "vol"), ("any", 168, "be", "eq"), ("nd", 168, "be", "eq"), ("any", 168, "alt", "vol")]
        want = {}
        for s in five:
            t = g["sim"]([v], *s)[1]
            if len(t):
                want[json.dumps(list(s))] = [float(t.w[0]), float(t.net[0])]
        use = [v["i"], g["BT"], g["ET"], *v["alts"]]
        all_ = [i for i in range(len(syms)) if np.isfinite(O[i, h]) and Q[i, h] > 0]
        k = v["sym"]
        arrays[k + "_open"] = np.stack([g["px"](i)[h - 720:h + 169] for i in use]).astype("float32")
        arrays[k + "_fund"] = np.stack([F[i, h:h + 169] for i in use]).astype("float32")
        arrays[k + "_volume"] = np.asarray(Q[v["i"], h - 720:h + 169], "float32")
        arrays[k + "_all"] = np.stack([O[all_, h - 24], O[all_, h], np.nansum(Q[all_, h - 168:h], 1)]).astype("float32")
        trades.append({"sym": k, "src": v["src"], "title": v["title"], "t": v["t"].timestamp(), "h": int(ix[h].timestamp()) // 3600, "use": [syms[i] for i in use],
                       "all": [syms[i] for i in all_], "x": float(v["x"]), "vol": None if np.isnan(v["vol"]) else float(v["vol"]), "want": want})
    os.makedirs("tests/fixtures/round21", exist_ok=True)
    np.savez_compressed("tests/fixtures/round21/reopen_fade.npz", meta=json.dumps({"titles": rows, "trades": trades}), **arrays)
    print(len(rows), "notices;", [(t["sym"], t["x"], t["vol"], t["want"]) for t in trades])


exec(code("sim.py"), g)
if sys.argv[2:] == ["fixture"]:
    fixture()
    sys.exit()
pd = g["pd"]
E = pd.read_csv(R + "my_events.csv", parse_dates=["t"])
E = E[~(E.sym.isin(["GALUSDT", "NEOUSDT"]) & (E.t.dt.year == 2022))]  # the two wrong mappings the review took out (last2.py)
events = g["prep"](E)
M = g["grid"](events)
M.columns = ["|".join(map(str, c)) for c in M.columns]
M.to_parquet(OUT + "grid.parquet")
r, ch = g["roll"](M, years=range(2022, 2028))
r = r[r.index.year < 2027]
print(len(events), g["stats"](r), g["yrs"](r))
print(json.dumps({y: ch[y] for y in (2026, 2027)}))
corrected = pd.read_csv(R + "returns_reopen_fade_corrected.csv", index_col=0, parse_dates=True).ret
print("largest daily difference from the review's file", float((r - corrected).abs().max()))

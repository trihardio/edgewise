"""trials.csv: one row a tested version, read from the result files (data/*.txt) and the rolling grid."""
import re, csv, pickle, sys
from pathlib import Path
import eng as E
D = E.D
ROW = re.compile(r"^(?P<tag>.*?)\s*\[(?P<s>-?[\d.]+(?:, -?[\d.]+){4})\] (?:years )?\[(?P<y>-?[\d.]+(?:, -?[\d.]+)*)\]")
WHAT = {"r2": "spot against perp by margin", "r3": "spot against perp, one to three short venues", "r4": "perp against perp", "r5": "ridge and boosting models of the pair gain", "r6": "signals and models, forced closes",
        "r7": "spot leg on Gate, KuCoin, Bybit", "r9": "staked ETH and SOL, coin-margined shorts", "r10": "swap, hurdle, gap in the score", "r11": "without the best coins", "r12": "leave on a discount, slots, hold",
        "r13": "leave when the perp comes loose above the spot", "okxp": "OKX as fourth short venue", "tf2": "stock and commodity perps, Hyperliquid against Binance", "rev": "reverse carry, OKX borrow",
        "rev2": "reverse carry, OKX borrow, all coins", "rev4": "reverse carry, loan market open", "rev5": "reverse carry, measured costs, minimum edge", "fut": "dated futures against spot", "combo": "main book plus reverse carry"}
out = []
for k, w in WHAT.items():
    f = D / f"{k}.txt"
    pre = ""
    for l in f.read_text().splitlines() if f.exists() else []:
        m = ROW.match(l)
        if not m:
            pre = l.split(" basis")[0][:20] if k == "fut" else ""
            continue
        s = m["s"].split(", ")
        out.append([k, w, (pre + " " + m["tag"]).strip(), *s, m["y"].replace(", ", " ")])
g = pickle.load(open(D / "grid.pkl", "rb")); tb = E.tbill()
for k, v in g.items():
    s = E.stats(v[0]["2021":], tb)
    out.append(["roll", "grid for the rolling chain", str(k), *s.values(), " ".join(str(x) for x in E.years(v[0]["2021":]).values())])
out.append(["tf2", WHAT["tf2"], "26 names, short HL long Binance", "", -4.4, -0.07, "", "", "2026 only"])
with open("trials.csv", "w", newline="") as f:
    c = csv.writer(f); c.writerow("script what version cagr_pct over_tbill_pct sharpe_over_tbill max_dd_pct worst_day_pct by_year".split()); c.writerows(out)
from collections import Counter
print(len(out), Counter(r[0] for r in out))

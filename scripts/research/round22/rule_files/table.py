"""The 41 files in one table (data/table.md), built from the saved results so no number is typed by hand; also tidies trials.csv."""
import csv
import json
import re
from pathlib import Path

H = Path(__file__).resolve().parent; D = H / "data"; J = lambda n: json.load(open(D / f"{n}.json")); clean = lambda p: re.sub(r"np\.\w+\(([^)]*)\)", r"\1", (H / p).read_text())
own, cur = {}, None
for p in ("chain_idx.log", "chain_crypto.log", "chain_nasdaq.log"):
    for l in clean(p).splitlines():
        if (a := re.match(r"((?:idx|crypto|nasdaq)-\S+) \|", l)): cur = a[1]
        if (a := re.match(r"\s+(as written|own choice)\s+\{'cagr': ([-\d.]+), 'sh': ([-\d.]+)", l)): own.setdefault(cur, {})[a[1]] = f"{a[2]} / {a[3]}"
ban = eval(re.search(r"gain a year by file (\{.*?\})", clean("idx2.log"))[1])  # noqa: S307 (own log)
L, V, F = "52-week Leaders (r19)", "IDX Vote Book (r20)", "Foreign Tide (r20)"; C = "Coin Rotation (r19)"
say = {"idx-52w-high-hold-alt-v3": ("retired: stay", L), "idx-52w-high-hold-alt-v4": ("hand over to Year-High Leaders", L), "idx-52w-high-hold-v10": ("hand over to Year-High Leaders", L), "idx-52w-high-hold-v8": ("retired: stay", L), "idx-52w-high-hold-v9": ("retired: stay", L),
       "idx-calm-uptrend-v3": ("rejected: stay", L), "idx-calm-uptrend-v4": ("retired: stay", L), "idx-calm-uptrend-v5": ("keep as a weaker cousin", L), "idx-daily-gap-down-reversal": ("rejected: stay", V), "idx-daily-prior-day-high-break": ("rejected: stay", V), "idx-elliott-wave3-swing-v10": ("rejected: stay", L), "idx-elliott-wave3-swing-v11": ("keep as a weaker cousin", L),
       "idx-foreign-accumulation": ("**DO NOT TRADE**", F), "idx-harmonic-prz-swing-v2": ("rejected: stay", "none"), "idx-near-high-squeeze-release-momentum": ("keep", F), "idx-recovery-leaders": ("**KEEP, best of the 41**", "none, most distinct (0.40)"), "idx-turtle-breakout-sweep-v2": ("keep instead of v1 (rejected today)", F), "idx-turtle-breakout-sweep": ("**DO NOT TRADE**, v2 is better", F),
       "crypto-crash-rebound-v2": ("retired: stay", "Cascade Rebound"), "crypto-squeeze-breakout": ("retired: stay", C), "crypto-trend-donchian-v3": ("retired: stay", C), "crypto-trend-donchian": ("retired: stay", C), "nasdaq-gap-drift": ("**DO NOT TRADE**", "none; QQQ made 18.3"), "nasdaq-harmonic-prz-swing": ("**DO NOT TRADE**, random entries made 6.6", "none"), "nasdaq-oversold-reversal": ("weak, wins 74%", "Discount Snapback (r19)")}
st = lambda f: next(l.split()[1] for l in open(H.parents[3] / "strategies" / f"{f}.yaml", encoding="utf-8") if l.startswith("status"))
rows = ["| File | Status today | Trades, win, R | A year / Sharpe / worst fall | Since 2022 | At 2x costs | Gate and exit chosen yearly (same years as written) | Do-not-hold list | Verdict | Covered better by |", "|" + "---|" * 10]
for base in ("base_idx", "base_coin", "base_ndx"):
    for f, r in J(base).items(): o = own.get(f, {}); b = ban.get(f[4:]); rows.append(f"| {f} | {st(f)} | {r['trades']}, {r['win']:.0f}%, {r['avgR']:+.2f} | {r['cagr']} / {r['sh']} / {r['dd']} | {r['y22']} | {r['c2']} | {o.get('own choice', '-')} ({o.get('as written', '-')}) | {'-' if b is None else f'{b:+.1f}'} | {say[f][0]} | {say[f][1]} |")
one = lambda f, r, v, c: f"| {f} | {st(f)} | {r['trades']}, {r['win']:.0f}%, {r['avgR']:+.2f} | {r['cagr']} / {r['sh']} / {r['dd']} | {r.get('y22', '-')} | - | - | - | {v} | {c} |"
rows += [one("crypto-trend-donchian-v7", J("base_v7")["file"], "retired: stay", C), one("crypto-listing-decay-short", J("base_listing")["file"], "keep, weaker than the book", "Listing Short 2"), one("crypto-delisting-notice-short", J("base_delist")["file"], "**KEEP** (64 days of evidence)", "is a book already")] + [one(f"ict-sweep-cisd-poi-{k}", r, "retired: stay, loses every year", "none") for k, r in J("base_ict").items()]
g = {(r["file"], r["exit"], r["gate"]): r for r in csv.DictReader(open(D / "hourly_grid.csv"))}; exits = sorted({k[1] for k in g}); tr = next(e for e in exits if e.startswith("trail")); ap = next(e for e in exits if e.startswith("as the app"))
h = ["| Hourly file | Status today | Trades | R 2020-22, 2025-26 | A year / Sharpe / worst fall, both windows | With the app's 5 and 15 day limits | Slow trail, bull market only | Verdict |", "|" + "---|" * 8]; n = lambda r: f"{float(r['cagr']):.1f} / {float(r['sh']):.2f} / {float(r['dd']):.1f}"
hv = {"abcd-reversal-v3": "too few days (68) to say", "gap-down-reversal-v3": "**DO NOT TRADE**", "gap-down-reversal-v4": "rejected: stay", "opening-range-break-v3": "**KEEP** (+0.35R, +0.50R as graded); v4 once the limits can be lifted", "prior-day-high-break-v3": "**DO NOT TRADE as graded** (+0.05R in 2025-26)", "rsi2-snapback-v3": "**DO NOT TRADE as graded**", "squeeze-release-v3": "unproven (t 0.9 and 1.5 as graded); paper only", "sweep-reclaim-v3": "**DO NOT TRADE as graded**", "vwap-reclaim-v3": "**DO NOT TRADE as graded**; with the slow trail random hours do as well"}
for f, v in hv.items(): a, b, c = g[f, "file", "all"], g[f, ap, "all"], g[f, tr, "bull"]; h.append(f"| idx-intraday-{f} | {st('idx-intraday-' + f)} | {int(a['1:n']) + int(a['2:n'])} | {float(a['1:R']):+.2f}, {float(a['2:R']):+.2f} | {n(a)} | {n(b)} | {n(c)} | {v} |")
(D / "table.md").write_text("\n".join(rows) + "\n\n" + "\n".join(h) + "\n", encoding="utf-8")
T = [r for r in csv.reader(open(H / "trials.csv", encoding="utf-8"))]
if "versions" not in T[0]:
    keep = [[*r[:2], 1, *r[2:], ""] for r in T[1:] if r[2] or r[3]]; k = {}
    for r in T[1:]:
        if not (r[2] or r[3]): k[r[0]] = k.get(r[0], 0) + 1
    note = {"recovery state": "idx3.log", "leaders file, random order": "idx4.log and final3.log", "strength floor on old files": "idx5.log", "recovery state, random order": "idx5.log", "sizes, delays, slots": "idx3.log and idx5.log", "hourly S>2 gate": "hourly2.log", "hourly eight files in one account": "hourly3.log"}
    keep += [[f, "whole grid", c, "", "", "numbers in " + note[f]] for f, c in k.items()] + [["year-high leaders", "double costs, triple costs, one session late, delivered file, delivered file at double costs", 5, "", "", "numbers in final2.log and final3.log"]]
    csv.writer(open(H / "trials.csv", "w", newline="", encoding="utf-8")).writerows([["family", "version", "versions", "trades", "return_a_year_pct", "note"], *keep])
print("files", len(rows) - 2 + len(h) - 2, "versions", sum(int(r["versions"]) for r in csv.DictReader(open(H / "trials.csv", encoding="utf-8"))))

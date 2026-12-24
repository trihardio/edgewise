from pathlib import Path
H = Path(__file__).resolve().parents[1]
n = sum(l.startswith("venues,") for l in open(H / "trials.csv", encoding="utf8"))
def fix(name, pairs):
    p = H / name; s = p.read_text(encoding="utf8")
    for a, b in pairs:
        assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
    p.write_text(s, encoding="utf8")
fix("report.md", [
    ("Longs in LAB, BTW, SIREN and shorts in others make the difference: a few big winners pay for everything.", "In the three-fact book they are mostly longs that ran: LAB, PIPPIN, SIREN and BTW gave 10 to 13 points each. A few big winners pay for everything."),
    ("Listings and drops on 37 exchanges, 96 versions: best 0.18.", f"Listings and drops on 37 exchanges, {n} versions: best 0.68, on the top 100 never above 0.2."),
    ("- **Holds** in separate bands of coins:", "- **Holds** in separate bands of coins (four-fact version):"),
    ("ranks 201-300 make -0.04. Gate perps", "ranks 201-300 make a net Sharpe of -0.04. Gate perps")])
fix("NOTES.md", [("96 versions on the top 100, 50 and 200 coins", f"{n} versions on the top 100, 50 and 200 coins"),
    ("All between -1 and +0.2 net Sharpe, no sign holds two years running. Best: short what another perp venue dropped in the last 14 days, 0.13. Dropped.", "On the top 100 never above 0.2 net Sharpe; best anywhere 0.68 (volume for each venue, top 200, last of many). Dropped.")])
print("venues versions", n, "all rows", sum(1 for _ in open(H / "trials.csv", encoding="utf8")) - 1)

"""Nasdaq-100 membership, rebuilt by walking Wikipedia's change table back from today's list. Writes data/spells.csv (tk,a,b): member from the open of a to the open of b."""
from pathlib import Path
import io, json, re
import pandas as pd
D = Path(__file__).resolve().parent; R = D.parents[1]
h = (D.parent / "ndx_rotation/data/wiki_hist.html").read_text(encoding="utf-8")
t = [x for x in pd.read_html(io.StringIO(h)) if x.shape[1] == 6][0]
t.columns = ["d", "add", "an", "rem", "rn", "why"]
t["d"] = pd.to_datetime(t.d.astype(str).str.replace(r"\[.*", "", regex=True).str.strip(), format="%B %d, %Y")
t = t[t.d >= "2007-01-01"]
now = {l.split(",")[0] for l in (R / "ndx_history/today.csv").read_text(encoding="utf-8").splitlines() if l and l[0] != "#"} - {"symbol"}
# the list is of 24 November 2026: walk forward to the change of 21 December first
for r in t[t.d > "2026-11-24"].itertuples():
    if isinstance(r.add, str): now.add(r.add)
    if isinstance(r.rem, str): now.discard(r.rem)
print("members after 21 December 2026:", len(now))
# one key per company line: old ticker -> last ticker
REN = json.loads((R / "ndx_history/ticker_changes.json").read_text(encoding="utf-8"))
cur = {k: k for k in now}; end = {k: pd.Timestamp("2100-01-01") for k in now}; live = set(now); out = []; odd = []
for d, g in t.sort_values("d", ascending=False).groupby("d", sort=False):
    A = [x for x in g["add"] if isinstance(x, str)]; Z = [x for x in g["rem"] if isinstance(x, str)]
    # rename rows: the same company leaves and enters
    for x in A:
        if x in live: out.append((x, d, end[x])); live.discard(x)
        else: odd.append((d.date(), "add not live", x))
    for x in Z:
        if x in live: odd.append((d.date(), "removed but live", x))
        else: live.add(x); end[x] = d
start = pd.Timestamp("2007-01-31")
out += [(x, start, end[x]) for x in live]
s = pd.DataFrame(out, columns=["tk", "a", "b"]).sort_values(["tk", "a"])
print(len(s), "spells; odd:"); print("\n".join(map(str, odd)))
for d in pd.date_range("2008-01-15", "2026-12-23", freq="YS-JAN").tolist() + [pd.Timestamp("2026-12-22")]:
    print(d.date(), int(((s.a <= d) & (s.b > d)).sum()), end=" | ")
print()
# check against the press-release history that starts on 19 December 2016
snap = json.loads((R / "ndx_history/snapshots.json").read_text(encoding="utf-8"))
for d, L in snap.items():
    m = set(s[(s.a <= d) & (s.b > d)].tk); print(d, len(L), "mine only", sorted(m - set(L)), "theirs only", sorted(set(L) - m))
s.to_csv(D / "data/spells.csv", index=False)

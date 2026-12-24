"""Which stored series has days that only a nearly empty pot can have? The largest days of every book of rounds 19 to 22, against its usual day. And TruEV as one account."""
from common import *

T = pd.read_csv(R22 / "review_green_days/books_table.csv")
rows = []
for n, f in zip(T.n, T.file):
    if not isinstance(f, str) or f.startswith(("R18", "SPLICE")):
        continue
    p = RS / "round19" / f
    try:
        r = read(p)
    except (OSError, ValueError, IndexError) as e:
        print("not read", n, type(e).__name__)
        continue
    r = r.dropna()
    q = r[r != 0]
    rows.append((n, f.split("/")[-2] + "/" + p.name, 100 * r.max(), str(r.idxmax().date()), 100 * q.std(), r.max() / q.std(), 100 * r.min()))
for s in json.loads((R22 / "survivors.json").read_text(encoding="utf-8")):
    f = (s.get("corrected_csv") or s["returns_csv"].split(" ")[0]).split("scripts/research/round22/")[-1]
    r = read(R22 / f).dropna()
    q = r[r != 0]
    rows.append((s["name"][:28], f.split("/")[0], 100 * r.max(), str(r.idxmax().date()), 100 * q.std(), r.max() / q.std(), 100 * r.min()))
d = pd.DataFrame(rows, columns="book file best day usual times worst".split()).sort_values("times", ascending=False)
print(d.head(26).round(1).to_string(index=False))

f = read(R22 / "review_bets/returns_truev_rolling_5min_review.csv")
E = 1 + f.cumsum()
one = f / E.shift(1).fillna(1.)
show("TruEV: result over the starting $1,000 (delivered)", f)
save("truev_rolling", show("TruEV: ONE ACCOUNT, the same 25 contracts", one))

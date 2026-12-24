"""Makes config/round21/idx_ban.json: which flags count in 2026 and 2027, and the flags known on the seed day.

The yearly choice is the reviewer's own (`review_vetoes/i2_picks.py`) on his repaired flags (`i8_fix.py`), run as he left it for the
Januaries 2022 to 2027. Run from the project root through scripts/heavy.py; it needs the round 20 and 21 research folders.
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.dont_write_bytecode = True
R21 = Path(__file__).resolve().parent
REVIEW, ROOT = R21 / "review_vetoes", R21.parents[2]
R20 = R21.parent / "round20"
sys.path.insert(0, str(REVIEW))
MEMBER = {"LQ45": (5, "6GHSUX", 45), "IDX30": (6, "48BDFHKMNQRS", 30)}   # place in the remark, letters that mean "member", names


def reviewers_choice() -> tuple[pd.DataFrame, dict, dict]:
    code = (REVIEW / "i2_picks.py").read_text(encoding="utf-8").replace("Path(__file__).resolve().parent", f"Path({str(REVIEW)!r})")
    fix = (REVIEW / "i8_fix.py").read_text(encoding="utf-8").split("\n")
    a, b = (next(i for i, x in enumerate(fix) if x.startswith(s)) for s in ("A = pd.read", "F = pd.concat"))
    mine = 'F = pd.read_parquet(H / "data/my_idx_flags.parquet")'
    assert mine in code and "range(2022, 2027)" in code
    code = code.replace(mine, 'R20 = H.parents[1] / "round20"\n' + "\n".join(fix[a:b + 1])).replace("range(2022, 2027)", "range(2022, 2028)")
    code = code.replace("set(lab[str(y)])", "set(lab.get(str(y), []))")
    ns: dict = {}
    exec(compile(code[:code.index("R = np.zeros((len(days)")], "i2_picks", "exec"), ns)  # noqa: S102 - our own file, to the letter
    end = len(ns["days"]) - 1    # the same choice for 2027 without the trades still open on the last day
    P27 = [w for w, q in ns["Q"].items() if len(g := q[q.z < end]) and (s := ns["tv"](g))[0] >= 8 and s[2] > 1]
    print("2027 without open trades", P27, "same:", P27 == ns["P"][2027])
    return ns["F"], ns["P"], ns["days"]


def main() -> None:
    F, P, days = reviewers_choice()
    kept = json.loads((REVIEW / "data/my_idx_picks.json").read_text(encoding="utf-8"))["picks"]
    assert [list(w) for w in P[2026]] == kept["2026"], "not the reviewer's 2026 choice"
    lists = {str(y): [[k, int(n)] for k, n in P[y] if k != "hasE"] for y in (2026, 2027)}
    kinds = sorted({k for v in lists.values() for k, _ in v})
    old = days[-1] - pd.Timedelta(days=400)
    rows = F[F.kind.isin(kinds) & (F.d0 >= old)].sort_values(["d0", "kind", "code"]).drop_duplicates(["kind", "code", "d0"])
    r = pd.read_parquet(R20 / "wildcard/data/idx_rm.parquet", columns=["s", "rm", "d"])
    last = r[r.d == r.d.max()].assign(code=lambda x: x.s.astype(str).str[-4:])
    index = {"day": str(r.d.max().date())}
    for k, (at, letters, n) in MEMBER.items():
        index[k] = sorted(last.code[last.rm.str[at].isin(list(letters))])
        assert len(index[k]) == n, (k, len(index[k]))
    x = pd.read_parquet(R20 / "idx_ownership/data/lk/parsed.parquet", columns=["t"])
    out = {"about": "Do-not-hold list of idx_ban.py. lists: [flag, sessions it lasts] by year, chosen each January by the reviewer's procedure "
                    "(8 or more finished cases, t above 1). rows: flags known on the seed day, [flag, code, day at whose close it counts]. "
                    "His lists also hold 'letter E while it shows': the exchange dropped that letter on 30 November 2026. "
                    "Made by scripts/research/round21/wire_idx_ban.py.",
           "lists": lists, "filings": x.t.max().isoformat(), "index": index,
           "rows": [[k, c, str(d.date())] for k, c, d in zip(rows.kind, rows.code, rows.d0)]}
    path = ROOT / "config/round21/idx_ban.json"
    path.write_text(json.dumps(out, indent=0), encoding="utf-8")
    print(path, lists, len(rows), rows.kind.value_counts().to_dict(), out["filings"], index["day"], path.stat().st_size)


if __name__ == "__main__":
    main()

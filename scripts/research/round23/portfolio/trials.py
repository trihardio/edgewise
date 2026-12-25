"""Every account version tried, in one list."""
import re; from pathlib import Path; import pandas as pd
P = Path(__file__).resolve().parent; r = [pd.read_csv(P / f"changes_{l}.csv").assign(step=f"p1 {l}") for l in (0, 1)] + [pd.read_csv(P / "accounts.csv").assign(step="p4")]; o = [q[["step", "account", "name", "plan", "bad", "plan2", "t_yr", "t_dd"]] for q in r]; x = []
for f, s in (("p3_moon", "p3 moon"), ("p3_extra", "p3 extra"), ("p6", "p6")):
    for l in (P / f"data/{f}.txt").read_text(encoding="utf-8").splitlines():
        m = re.search(r"^(coins|steady|aggressive)(.*?)\{(.*?)\}", l)
        if m and "'plan'" in m[3]: g = dict(re.findall(r"'(\w+)': (-?[\d.]+)", m[3])); x.append(dict(step=s, account=m[1], name=m[2].strip(), **{k: g.get(k) for k in ("plan", "bad", "plan2", "t_yr", "t_dd")}))
t = pd.concat(o + [pd.DataFrame(x)]); t.to_csv(P / "trials.csv", index=False); print(len(t))

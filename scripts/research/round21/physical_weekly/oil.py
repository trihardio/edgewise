"""First-print weekly oil numbers and rigs from the LSE calendar (Dec 2016 on): fill the close after the release."""
from others import *
e = pd.read_parquet(R20 / "macro_new/data/events.parquet"); e = e[(e["name"].astype(str).str.len() > 0) & e.a.notna()]; e["date"] = pd.to_datetime(e.date).dt.tz_localize(None) if getattr(pd.to_datetime(e.date).dt, "tz", None) else pd.to_datetime(e.date)
def s(n): x = e[e["name"].astype(str).str.strip() == n].groupby("date").a.last().astype(float); return x
def wk(x): x = x.copy(); x.index = x.index - pd.to_timedelta((x.index.dayofweek - 2) % 7, "D"); return weekly(x.groupby(level=0).last())      # Wednesday grid
SV = ["OIH", "HP", "PTEN", "NBR", "SLB", "HAL", "RIG", "NOV"]; RF = ["VLO", "MPC", "PSX", "DINO", "PBF", "DK", "CVI", "PARR"]; GP = ["EQT", "CTRA", "AR", "RRC", "EXE"]
r = np.log(wk(s("Baker Hughes Oil Rig Count")).ffill(limit=2)); t = np.log(wk(s("Baker Hughes Total Rig Count")).ffill(limit=2)); print("rigs", r.index[0], r.notna().sum(), t.index[0], t.notna().sum())
for n in (4, 13, 26):
    z = r.diff(n); fu("rigs", f"oil rigs fall {n}w, crude", -z, 7, {"CRUDE_W": 1}); st("rigs", f"oil rigs rise {n}w, service shares", z, 7, SV); st("rigs", f"oil rigs rise {n}w, service shares over energy", z, 7, SV) if 0 else None
    fu("rigs", f"oil rigs fall {n}w, gas", -z, 7, {"GAS_US": 1})
EV = {k: wk(s(f"EIA {v}")) for k, v in dict(crude="Crude Oil Stocks Change", gasoline="Gasoline Stocks Change", distillate="Distillate Stocks Change", runs="Refinery Crude Runs Change", cushing="Cushing Crude Oil Stocks Change", imports="Crude Oil Imports Change", gprod="Gasoline Production Change", dprod="Distillate Fuel Production Change").items()}
print({k: (str(v.index[0])[:10], int(v.notna().sum()), round(v.std(), 2)) for k, v in EV.items()})
for k, to in dict(crude={"CRUDE_W": -1}, gasoline={"GASOILINE": -1}, distillate={"HEATOIL": -1}, cushing={"CRUDE_W": -1}, runs={"CRUDE_W": 1}, imports={"CRUDE_W": -1}, gprod={"GASOILINE": -1}, dprod={"HEATOIL": -1}).items():
    for n in (4, 13):
        q = EV[k].fillna(0).rolling(n).sum(); q = q - pd.concat([q.shift(round(52.18 * y) + d) for y in (1, 2, 3) for d in (-2, -1, 0, 1, 2)], axis=1).mean(axis=1); fu("oil flows", f"{k} against season {n}w", q, 1, to)
q = lambda k, n: (lambda v: v - v.shift(52))(EV[k].fillna(0).rolling(n).sum())
for n in (4, 13): st("oil flows", f"products draw, refiners, {n}w", -(q("gasoline", n) + q("distillate", n)), 1, RF); st("oil flows", f"runs up, refiners, {n}w", q("runs", n), 1, RF); fu("oil flows", f"products draw, crack, {n}w", -(q("gasoline", n) + q("distillate", n)), 1, {"GASOILINE": 1, "HEATOIL": 1, "CRUDE_W": -1})

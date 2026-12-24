"""Gives the reviewers' simulators (the copies in data/mirror only) one switch, WD: None keeps their own treatment of a stock that stops trading while held; a number writes the holding down by that share
after 60 sessions without a trade, for good, and frees its place. Their own: Leaders sell at half when the exchange drops the name, Rescue and Trend at a tenth, Vote at half after 60 idle sessions,
Neural, Event and Opener keep the last price for as long as it takes."""
import pathlib, subprocess
R = pathlib.Path("scripts/research/round22/idx_dead/data/mirror")
def sub(f, pairs):
    s = f.read_text(encoding="utf-8")
    if "WD" in s: return print("done before", f.name)
    for a, b in pairs: assert s.count(a) >= 1, (f, a[:60]); s = s.replace(a, b)
    f.write_text(s, encoding="utf-8")
for v in ("old", "new"):
    S = R / v / "scripts/research"
    sub(S / "round19/review_idx52w/mysim.py", [("DI = (days.year", "WD = None\nDI = (days.year"),
        ("            elif not alive[t:, j].any():", "            elif WD is not None and t - x.setdefault('lt', x['t']) >= 60: DEAD.append((names[j], days[x['lt']], x['n'] * x['last'] / eq)); pos.pop(j); cash += x['n'] * x['last'] * (1 - WD)\n            elif WD is None and not alive[t:, j].any():"),
        ("            eq += x[\"n\"] * x[\"last\"]\n", "            if T[t, j]: x['lt'] = t\n            eq += x[\"n\"] * x[\"last\"]\n"), ("def run(slots=10", "DEAD = []\ndef run(slots=10")])
    sub(S / "round19/review_ml_idx/sim.py", [("if t - last(t, s) >= 60]: cash += (1 - dead)", "if t - last(t, s) >= 60]: DEAD.append((names[s], days[last(t, s)], pos[s][0] * Cf[t, s] / prev)); cash += (1 - dead)"), ("HELD = []", "DEAD = []; WD = None\nHELD = []")])
    sub(S / "round19/review_events/idx.py", [("            keep.append(p)\n        pos=keep\n", "            p['lt']=i if A['tr'][i,j] else p.get('lt',i)\n            if WD is not None and i-p['lt']>=60: DEAD.append((p['c'],m['close'].index[p['lt']],p['q']*A['c'][i,j]/prev)); cash+=p['q']*A['c'][i,j]*(1-WD); continue\n            keep.append(p)\n        pos=keep\n"), ("def book(m,sig", "WD=None; DEAD=[]\ndef book(m,sig")])
    sub(S / "round20/review_idx_ownership/core.py", [("not px.iat[e, j] > 0): e += 1\n", "not px.iat[e, j] > 0): e += 1\n            if WD is not None:\n                idle = 0\n                for t in range(b, min(e, len(DAYS) - 1) + 1):\n                    idle = 0 if TR.iat[t, j] else idle + 1\n                    if idle >= 60: e = t; GONE.add((c, b)); DEAD.append((c, DAYS[t - 60], 0)); break\n"),
        ("                if t == e: s = px.iat[t, j];", "                if t == e and (c, b) in GONE: v.append(sh * C.iat[t, j] * (1 - WD) + div)\n                elif t == e: s = px.iat[t, j];"), ("def run(entries", "WD = None; DEAD = []; GONE = set()\ndef run(entries")])
    c = S / "round20/review_idx_improve/core.c"; sub(c, [(".5*x", "(1-WD)*x"), ("static int LABQ=0;", "static double WD=.5; void set_wd(double x){WD=x;} static int LABQ=0;")])
    s = c.read_text(encoding="utf-8").replace("pnl[(long)t*N+j]-=(1-WD)*x/eq", "pnl[(long)t*N+j]-=WD*x/eq"); c.write_text(s, encoding="utf-8")
    subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(S / "round20/review_idx_improve/data/core.so"), str(c), "-lm"], check=True)
    f = S / "round19/review_ml_idx/rolling.py"; f.write_text(f.read_text(encoding="utf-8").replace("""load("a")[1]""", """load("p")[1]"""), encoding="utf-8")   # same gate, but the first net sets were not refitted
    print(v, "patched")

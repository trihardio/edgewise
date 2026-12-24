"""Which Kalshi series on published statistics have enough events, strikes and volume; repairs list files that hold two answers."""
import json, glob, os, collections, pathlib
os.chdir(pathlib.Path(__file__).parent / "data/mk")
for s in "KXAAAGASW KX30YMORTW KXJOBLESSCLAIMS KXJOBLESS KXCONTCLAIMS KXTSAW KXAMSAVO KXDDR5WS KXDDR5EWS KXAPRPOTUS KX538APPROVE KXLITHIUMW KXNICKELW KXMBAAPPS KXEIACRUDEW KXFLIGHTJFK KXFLIGHTORD KXUSFLYCAN KXTRUEV".split():
    m = {}; bad = 0
    for f in glob.glob(s + "_*.json"):
        L = [json.loads(l) for l in open(f) if l.strip()]
        if len(L) > 1: bad += 1; json.dump(max(L, key=lambda q: len(q["m"])), open(f + ".tmp", "w")); os.rename(f + ".tmp", f)
        for q in L:
            for x in q["m"]: m[x["t"]] = x
    if not m: print(s, "none", bad); continue
    e = collections.defaultdict(list)
    for x in m.values(): e[x["e"]].append(x)
    v = sum(float(x["v"] or 0) for x in m.values()) / len(e); c = sorted(x["c"][:10] for x in m.values()); x = max(m.values(), key=lambda q: q["c"])
    print(s, "bad", bad, "ev", len(e), "mk", len(m), "vol/ev", round(v), c[0], c[-1], "x%", round(sum(bool(y["x"]) for y in m.values()) / len(m), 2), x["t"], x["st"], x["f"], x["h"], x["x"], x["o"][5:16], x["c"][5:16])

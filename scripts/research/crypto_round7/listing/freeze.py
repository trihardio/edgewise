"""Write a frozen finalist's YAML (version from the validation log) and check it loads in the app's spec loader."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, dsl
vid, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
src = sys.argv[4] if len(sys.argv) > 4 else "valS_stage.jsonl"
rec = next(r for r in map(json.loads, open(lib.OUT / src)) if r["id"] == vid)
v = rec["v"]
summ = ("Binance perpetual coins on the daily chart, short only, in the first weeks after the coin's Binance spot listing. "
        "Sell a down day (close under the prior close) when the coin is 10 to 24 days old, with a 2R target, a stop above the "
        "5-day high (at least 5% away), half off at 1R with the stop to break-even, and a 60-day time stop. Round 7 listing finalist.")
hdr = f"Crypto round 7, listing search. Version id {vid}. Frozen before any holdout look.\nNeeds the new DSL input listing_age() (days since the coin's first Binance spot daily bar)."
spec = dsl.to_spec(v, name, summ, new_input=True)
Path(out).write_text(dsl.dump(spec, hdr))
print(Path(out).read_text())

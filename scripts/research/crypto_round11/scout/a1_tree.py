"""Scout 2a: folder tree of data.binance.vision (delimiter listings only, cheap)."""
import json

import probe_lib as P

tree = {}
for pre in ["", "data/", "data/futures/", "data/futures/um/", "data/futures/cm/", "data/futures/um/daily/", "data/futures/um/monthly/",
            "data/futures/cm/daily/", "data/futures/cm/monthly/", "data/option/", "data/option/daily/", "data/option/monthly/",
            "data/spot/", "data/spot/daily/", "data/spot/monthly/"]:
    k, pf, st = P.s3_list(pre, delimiter=True, max_pages=3)
    tree[pre] = {"status": st, "prefixes": [x[len(pre):] for x in pf], "n_keys": len(k)}
    print(pre or "(root)", st, [x[len(pre):] for x in pf][:40], "keys", len(k))
(P.OUT / "a1_tree.json").write_text(json.dumps(tree, indent=1))

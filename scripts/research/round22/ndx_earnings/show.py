import pandas as pd, sys
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
for y in sys.argv[2:]:
    o = pd.read_csv(D / f"f2_{y}.csv"); print(y); print(o.head(int(sys.argv[1])).round(2).to_string(index=False))

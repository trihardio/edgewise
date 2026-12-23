"""Loughran-McDonald 10-X summaries 1993-2025 (word counts, tone counts, size of every 10-K and 10-Q), University of Notre Dame. Free for research; commercial use needs their licence."""
import sys
from pathlib import Path
H = Path(__file__).parent; sys.path.insert(0, str(H.parent)); from net import get
get("https://drive.usercontent.google.com/download?id=1nNoON97aL_6e9jZYZ38lUs-EO4kuMiCj&export=download&confirm=t", H / "data/lm10x.csv")
print(open(H / "data/lm10x.csv").readline())

"""January weights with the corrected Flow Book, whose round 18 version stands in for January 2022."""
from panel import weights
def wt(R, y, menu, cap, fc, fu):
    w, m = weights(R.assign(flow2=R.flowc), y, ["flow2" if k == "flowc" else k for k in menu], cap, fc, fu); return w.rename({"flow2": "flowc"}), m

"""Step 4: paired plan points (same random draws), my own ranking, sizes, orders that grow, later purchase, the lab's uncorrected accounts."""
import r4; from r4 import *
from acct import load
case("a third, careful, paired"); case("a third, table costs", ("steady", "aggressive"), auc=None); case("small companies 100%", ("steady", "aggressive"), small=1.)
case("size a fifth", ("steady",), S=.2); case("size a half", ("steady",), S=.5); case("orders grow with the account", ("steady",), grow=True)
_, _, sm, cm = load("mine"); case("my own ranking", ("steady", "aggressive"), sc=sm, ch=cm)
r4.CNEW = Q.NEW; CNEW = Q.NEW

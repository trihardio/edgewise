"""The three accounts. The same books, hired from two lists (hedged books alone, and all books), 6 or 12 recipes averaged, a twelfth renewed each month; only the money rule and the recipes differ.
Money rule: (crypto positions per dollar of exchange money, US leverage), most money a place. No carry books: they paid nothing above Treasury bills at 2x costs, and lost 4% in a day in December 2026."""
from stag import *
SAFE = dict(cr=.25, id=.4, us=.6); A12 = ("erc", "minvar", "half", "money"); RP = RULE["rich"][1]
ACC = {"greenest": ("cr25_u10_nc", ("erc", "minvar"), (2., 1.), SAFE), "balanced": ("cr25_u15_nc", A12, (2., 1.5), SAFE), "richest": ("rich_35_nc", ("half", "money"), (3., 1.5), RP)}   # weight files: e17_lesscrypto.py, e15_caps.py


def raw(k): return pickle.load(open(H / f"data/monthly_{k if k[:2] == 'cr' or '_' in k else k + '_35_nc'}.pkl", "rb"))


def account(nm): k, h, g, _ = ACC[nm]; return units(None, ("hedged", "all"), h, raw=raw(k)), g

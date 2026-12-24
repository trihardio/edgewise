"""Phrase hits in 8-Ks (press releases included) from SEC full-text search, round 20's reader, one request at a time -> data/fts/. efts.sec.gov answers our plain reader name (200); it has no robots file (403 like any unknown path)."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
ME = Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "round20/us_text")); import fts
fts.D = ME / "data/fts"
L = [('gup3', '"raises full-year" OR "raises annual guidance" OR "raises revenue guidance" OR "raises earnings guidance" OR "raising its guidance" OR "raising our guidance" OR "raises its full year" OR "raises its full-year" OR "increases its guidance" OR "increasing our guidance" OR "increases full-year"'),
     ('gup4', '"raises fourth quarter" OR "raises third quarter" OR "raises second quarter" OR "raises first quarter" OR "raises 2nd quarter" OR "raised our guidance" OR "raised its guidance" OR "raised our full year" OR "raised our full-year" OR "increased our guidance" OR "increasing our full year" OR "raise our guidance" OR "raise our full year"'),
     ('prelimup', '"above the high end" OR "above its previously" OR "above previously issued guidance" OR "exceed previous guidance" OR "exceed its previous guidance" OR "higher than previously" OR "exceeds guidance" OR "exceeding guidance" OR "exceeded guidance"'),
     ('bidlow', '"minimum bid price requirement" OR "minimum bid price rule" OR "minimum closing bid price"'),
     ('regained', '"regained compliance" OR "regain compliance with the minimum" OR "now in compliance with" "Nasdaq"'),
     ('fakecut', '"lowers guidance" OR "lowers its guidance" OR "reduces guidance" OR "lowered our guidance" OR "lowering our guidance" OR "below previously issued guidance" OR "below its previously" OR "revises guidance"'),
     ('initguide', '"introduces guidance" OR "initiates guidance" OR "introduces full year" OR "introduces full-year" OR "issues guidance" OR "provides guidance for" OR "initiating guidance" OR "introducing guidance"'),
     ('firstprofit', '"first profitable quarter" OR "return to profitability" OR "returned to profitability" OR "first quarter of profitability" OR "achieved profitability" OR "first positive"'),
     ('beatexp', '"exceeded our expectations" OR "exceeding our expectations" OR "ahead of our expectations" OR "better than expected" OR "exceeded expectations"'),
     ('bigorder', '"largest order" OR "largest contract" OR "largest single order" OR "largest purchase order"'),
     ('contract', '"awarded a contract" OR "contract award" OR "awarded contract" OR "multi-year contract" OR "awarded a new contract" OR "receives order" OR "received an order" OR "purchase orders totaling"'),
     ('regdirect', '"registered direct offering"'),
     ('buyback', '"authorized the repurchase" OR "new share repurchase program" OR "authorized a share repurchase" OR "authorized a stock repurchase" OR "new stock repurchase program" OR "approved a share repurchase" OR "approved a stock repurchase"'),
     ('reaffirm', '"reaffirms guidance" OR "reiterates guidance" OR "reaffirms full year" OR "reaffirms full-year" OR "reiterates full year" OR "reiterates full-year" OR "maintains guidance"'),
     ('backlog', '"record backlog" OR "backlog increased"'),
     ('atmstop', '"terminated the sales agreement" OR "termination of the sales agreement" OR "terminate the sales agreement" OR "terminated the ATM"'),
     ('debtfree', '"debt free" OR "debt-free" OR "no outstanding debt" OR "repaid in full"'),
     ('uplist', '"approved for listing on the Nasdaq" OR "approved for listing on The NASDAQ" OR "uplisting" OR "uplist to" OR "begin trading on the Nasdaq" OR "commence trading on the Nasdaq"'),
     ('liquid', '"plan of liquidation" OR "plan of dissolution" OR "plan of complete liquidation"'),
     ('inducement', '"inducement" "warrants" "exercise price"'),
     ('panel', '"Hearings Panel"'),
     ('fdaok', '"FDA clearance" OR "FDA approval of" OR "510(k) clearance"'),
     ('lockup', '"release of the lock-up" OR "lock-up release" OR "early release of lock-up" OR "waiver of lock-up"'),
     ('raisediv', '"increases quarterly dividend" OR "increased its quarterly dividend" OR "increase in its quarterly dividend" OR "dividend increase"'),
     ('pill', '"rights agreement" "acquiring person"'),
     ('rsplit', '"reverse stock split" OR "reverse split"'),
     ('atm', '"at-the-market offering" OR "at the market offering" OR "at-the-market equity offering"')]
if __name__ == "__main__":
    for n, q in L: fts.pull(n, q, "8-K", 2010, 2026)

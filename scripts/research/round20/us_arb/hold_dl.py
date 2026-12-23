"""Foreign share classes, holding companies and what they hold (Yahoo daily). List of legs with tax per side; one request at a time."""
from yh import day
# leg A, leg B, buy tax A, sell tax A, buy tax B, sell tax B (bps); same exchange and currency unless a currency is named
FR, IT, CH, KR, BR, GB = (30, 0), (10, 0), (7.5, 7.5), (0, 23), (3, 3), (50, 0); NO = (0, 0)
PAIRS = [("CDI.PA", "MC.PA", FR), ("BOL.PA", "UMG.AS", FR), ("ODET.PA", "BOL.PA", FR), ("PEUG.PA", "STLAP.PA", FR), ("HEIO.AS", "HEIA.AS", NO), ("PAH3.DE", "VOW3.DE", NO), ("VOW.DE", "VOW3.DE", NO), ("BMW.DE", "BMW3.DE", NO), ("HEN.DE", "HEN3.DE", NO), ("SRT.DE", "SRT3.DE", NO), ("FPE.DE", "FPE3.DE", NO), ("SIX2.DE", "SIX3.DE", NO),
  ("EXO.AS", "RACE.MI", NO), ("INVE-A.ST", "INVE-B.ST", NO), ("INDU-A.ST", "INDU-C.ST", NO), ("SHB-A.ST", "SHB-B.ST", NO), ("VOLV-A.ST", "VOLV-B.ST", NO), ("ATCO-A.ST", "ATCO-B.ST", NO), ("ERIC-A.ST", "ERIC-B.ST", NO), ("SEB-A.ST", "SEB-C.ST", NO), ("SKF-A.ST", "SKF-B.ST", NO), ("SSAB-A.ST", "SSAB-B.ST", NO), ("EPI-A.ST", "EPI-B.ST", NO), ("INDU-C.ST", "VOLV-B.ST", NO), ("SCA-A.ST", "SCA-B.ST", NO), ("HOLM-A.ST", "HOLM-B.ST", NO), ("TEL2-A.ST", "TEL2-B.ST", NO), ("ESSITY-A.ST", "ESSITY-B.ST", NO), ("STE-A.ST", "STE-R.ST", NO),
  ("MAERSK-A.CO", "MAERSK-B.CO", NO), ("CARL-A.CO", "CARL-B.CO", NO), ("ROCK-A.CO", "ROCK-B.CO", NO), ("ROG.SW", "RO.SW", CH), ("SCHN.SW", "SCHP.SW", CH), ("LISN.SW", "LISP.SW", CH), ("SOLB.BR", "SOLV.BR", (12, 12)), ("KBCA.BR", "KBC.BR", (12, 12)), ("AKSO.OL", "AKER.OL", NO), ("AKER.OL", "AKRBP.OL", NO), ("STERV.HE", "STEAV.HE", NO), ("KESKOB.HE", "KESKOA.HE", NO), ("SMPNV.HE", "NDA-FI.HE", NO),
  ("ITSA4.SA", "ITUB4.SA", BR), ("ITUB3.SA", "ITUB4.SA", BR), ("BBDC3.SA", "BBDC4.SA", BR), ("PETR3.SA", "PETR4.SA", BR), ("GOAU4.SA", "GGBR4.SA", BR), ("BRAP4.SA", "VALE3.SA", BR), ("GGBR3.SA", "GGBR4.SA", BR), ("CMIG3.SA", "CMIG4.SA", BR), ("USIM3.SA", "USIM5.SA", BR), ("SAPR3.SA", "SAPR4.SA", BR), ("KLBN3.SA", "KLBN4.SA", BR), ("BBAS3.SA", "BBSE3.SA", BR),
  ("005935.KS", "005930.KS", KR), ("005385.KS", "005380.KS", KR), ("005387.KS", "005380.KS", KR), ("051915.KS", "051910.KS", KR), ("066575.KS", "066570.KS", KR), ("090435.KS", "090430.KS", KR), ("051905.KS", "051900.KS", KR), ("402340.KS", "000660.KS", KR), ("0019.HK", "0087.HK", (13, 13)), ("0683.HK", "0636.HK", (13, 13)), ("0004.HK", "1997.HK", (13, 13)), ("0001.HK", "1038.HK", (13, 13)), ("NPN.JO", "PRX.JO", (25, 0)), ("CSU.TO", "TOI.V", NO), ("BN.TO", "BAM.TO", NO), ("RCI-A.TO", "RCI-B.TO", NO), ("TECK-A.TO", "TECK-B.TO", NO), ("CTC.TO", "CTC-A.TO", NO), ("POW.TO", "GWO.TO", NO), ("SMT.L", "NAS.L", GB)]
if __name__ == "__main__":
    ok = 0
    for s in sorted({x for p in PAIRS for x in p[:2]}):
        d = day(s, pause=.3); ok += d is not None
        if d is None or len(d) < 1500: print(s, None if d is None else len(d), end="; ", flush=True)
    print("\nhave", ok)

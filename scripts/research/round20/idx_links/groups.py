"""Business groups, from public ownership facts. `CODE:from-to` limits a member to the years it belonged. Written before any group result was seen."""
G = dict(
 barito="BRPT TPIA BREN CUAN CDIA PTRO:2022-07-", bakrie="BNBR BUMI BRMS ENRG ELTY DEWA UNSP BTEL VIVA MDIA JGLE VKTR ALII", salim="INDF ICBP SIMP LSIP IMAS IMJS DNET META:2017-2024-06 ROTI FAST BINA:2017- AMMN DCII:2021-05- INDR:2099-",
 aguan="PANI:2022- CBDK ASRI:2099-", astra="ASII UNTR AALI AUTO ASGR ACST BNLI:-2020-05", sinarmas="SMMA BSDE DUTI SMAR INKP TKIM DSSA SMDM FREN:2009- GEMS BSIM MORA:2023- SMRU:2099-",
 saratoga="ADRO ADMR AADI SRTG MDKA MBMA EMAS TBIG:-2021 MPMX ESSA GOTO:2099- PALM", lippo="LPKR LPCK LPPF MPPA MLPL MLPT SILO LPGI LPLI KBLV LINK:-2022-06 NOBU GMTD LPPS", mnc="BHIT BMTR MNCN KPIG BCAP BABP MSKY MSIN IATA:2022- IPTV",
 ct="MEGA BBHI:2021-", emtek="EMTK SCMA BUKA SAME:2020- RSGK:2022- IDEA:2099-", djarum="BBCA TOWR BELI SUPR:2021-10- RANC:2021-10- DATA:2024-", triputra="TAPG ASSA KMTR DSNG DRMA:2021- ASLC", panin="PNBN PNLF PNIN PNBS PANS",
 gajah="GJTL MASA:-2019 ", ciputra="CTRA CTRP CTRS", rajawali="BWPT:2014- ARCI FORU:2099- META:2099-", kalbe="KLBF EPMT", medco="MEDC AMMN:2023-07-", indika="INDY MBSS:-2021 PTRO:-2022-02", hapsoro="RAJA RATU BUVA:2023- UANG:2023- MINA:2023- SINI:2023- PSKT:2023- CBRE:2024-",
 bank_bumn="BBRI BMRI BBNI BBTN BRIS AGRO", karya="WSKT WIKA PTPP ADHI WTON WSBP WEGE PPRE PPRO JSMR", farma="KAEF INAF PEHA", mind="ANTM PTBA TINS INCO:2020-10-", semen="SMGR SMBR SMCB:2019-", pgn="PGAS PGEO ELSA", telkom="TLKM MTEL",
 tanoko="CLEO AVIA DEPO RISE PEVE BLES", alfa="AMRT MIDI", map="MAPI MAPA MAPB", erajaya="ERAA ERAL", surya="SSIA NRCA", artha="INPC JIHD", tjokro="MYRX RIMO ARMY NUSA BTEK", heru="TRAM IIKP SMRU", harum="HRUM NICL:2099-",
 merdeka_bat="NCKL LTLS:2099-", japfa="JPFA CPIN:2099- SIPD:2099-", victoria="VICO BVIC VINS", pool="POOL POSA MGNA", kresna="KREN ASMI MCAS NFCX DIVA DMMX TFAS", mitra="IRRA HEAL:2099- ", charoen="CPIN CPRO:2099-", gudang="GGRM", wilmar="CEKA", agung="APLN BUVA:-2016", modern="MDLN MDRN", jababeka="KIJA", tiga="TPMA TCPI:2099-", bumi_tb="TBLA BUDI", ultra="ULTJ", tempo="TSPC", intiland="DILD", blue="BIRD", transpacific="TOBA", samudera="SMDR", energi_mega="ENRG", humpuss="HUMI HITS GTSI", sampoerna="SGRO BBHI:2099-", mayapada="MAYA SRAJ MPRO", summarecon="SMRA", rmk="RMKE RMKO", bayan="BYAN MYOH:2099-", lautan="LTLS", indospring="INDS", pan_brothers="PBRX", dian="DSSA:2099- DKFT:2099-", pp_london="LSIP:2099-", citra="CMNP", bosowa="BKSW:2099-", nusantara="META:-2012", kawasan="BEST DMAS:2099-", kencana="PGLI:2099- KBRI:2099-", wijaya="WIKA:2099-", hartadinata="HRTA", mahaka="ABBA MARI", trimegah="TRIM", bhakti="BHIT:2099-")
def table():
    import pandas as pd
    rows = []
    for g, s in G.items():
        for m in s.split():
            c, _, w = m.partition(":"); a, b = "2000", "2030"
            if w: q = w.split("-"); i = 2 if len(q) > 1 and len(q[1]) == 2 and w.endswith("-") else 1; a, b = (w[:-1], "2030") if w.endswith("-") else (("2000", w[1:]) if w.startswith("-") else (w[:4], w[5:]))
            if a[:4] == "2099": continue
            rows.append((g, c, pd.Timestamp(a), pd.Timestamp(b) if b == "2030" else pd.Period(b).end_time))
    d = pd.DataFrame(rows, columns=["g", "code", "a", "b"]); n = d.groupby("g").code.transform("count"); return d[n >= 2].reset_index(drop=True)
if __name__ == "__main__": t = table(); print(len(t), t.g.nunique()); print(t[t.a > "2001"].to_string()[:1500])

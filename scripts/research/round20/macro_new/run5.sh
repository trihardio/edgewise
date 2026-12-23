P=../../../../.venv/bin/python
$P f_yf.py TOU.TO ARX.TO BIR.TO PEY.TO AAV.TO POU.TO NVA.TO XIC.TO SWN COG KMI WMB OKE TRGP BTU ARCH AMR HCC ARLP LYB OLN WLK XLU > out/yf4.txt 2>&1
$P t_gasstk.py > out/t_gasstk.txt 2>&1; echo gasstk $? >> out/run5.log; $P t_carrycheck.py > out/t_carrycheck.txt 2>&1; echo cc $? >> out/run5.log

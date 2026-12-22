
## all crypto: n=282, days=17, sumR=-5.33
### missing class
```
                                       n  days    win    sumR  meanR
cls                                                                 
fired, all met                         4     2  0.250  -0.792 -0.198
fired, missing a gate                  1     1  0.000  -1.019 -1.019
fired, missing confluences only       43     3  0.209 -15.721 -0.366
not fired, missing confluences only    3     1  0.000  -3.048 -1.016
not fired, missing the trigger         3     2  0.000  -3.295 -1.098
plan (no strategy rule)              228    14  0.456  18.547  0.081
```
### strategy
```
                                   n  days    win    sumR  meanR
strat2                                                          
Crypto Capitulation Reversal       1     1  0.000  -1.009 -1.009
Crypto Crash Rebound v2            1     1  0.000  -1.019 -1.019
Crypto Cross-Sectional Momentum    1     1  0.000  -1.017 -1.017
Crypto Listing Decay Short         1     1  0.000  -1.021 -1.021
Crypto Trend Donchian              2     2  0.000  -1.658 -0.829
Crypto Trend Pullback              1     1  0.000  -1.022 -1.022
ICT Sweep CISD POI                47     3  0.213 -17.129 -0.364
Level limits, intraday           202     7  0.465  21.473  0.106
Level limits, swing               15     9  0.400  -2.416 -0.161
manual/none                       11     3  0.364  -0.510 -0.046
```
### kind x side
```
                  n  days    win    sumR  meanR
kind     side                                  
intraday long   136    10  0.368 -12.974 -0.095
         short  114     9  0.474  16.310  0.143
swing    long     9     8  0.222  -5.186 -0.576
         short   12     7  0.333  -2.967 -0.247
NaN      long     7     3  0.429  -0.478 -0.068
         short    4     2  0.250  -0.032 -0.008
```
### BTC regime (+1 bull)
```
          n  days    win   sumR  meanR
regime                                
-1       50    10  0.500 -2.424 -0.048
 0      232     7  0.384 -2.905 -0.013
```
### fast bear
```
        n  days    win   sumR  meanR
fast                                
1     282    17  0.404 -5.328 -0.019
```
### side vs regime (+1 with)
```
               n  days    win   sumR  meanR
with_regime                                
-1            16     6  0.500 -1.004 -0.063
 0           232     7  0.384 -2.905 -0.013
 1            34     8  0.500 -1.420 -0.042
```
### side vs BTC 7d (+1 with)
```
           n  days    win    sumR  meanR
with_7d                                 
-1.0     151    15  0.377 -12.261 -0.081
 1.0     131    13  0.435   6.933  0.053
```
### level type
```
                  n  days    win    sumR  meanR
level                                          
fair value gap  117     9  0.427  -5.431 -0.046
order block      77    10  0.506  18.545  0.241
resistance       11     7  0.455   3.156  0.287
support          12     6  0.500   2.787  0.232
NaN              65     7  0.215 -24.385 -0.375
```
### setup grade
```
         n  days    win    sumR  meanR
grade                                 
A        2     2  0.000  -1.650 -0.825
B        1     1  0.000  -1.022 -1.022
D       66    14  0.242 -23.618 -0.358
F      202     7  0.465  21.473  0.106
NaN     11     3  0.364  -0.510 -0.046
```
### strategy grade
```
          n  days    win    sumR  meanR
sgrade                                 
A         4     4  0.000  -3.701 -0.925
C         1     1  0.000  -1.019 -1.019
D        45     2  0.222 -14.502 -0.322
F         3     2  0.000  -3.636 -1.212
NaN     229    14  0.454  17.530  0.077
```
### share of conditions met
```
            n  days    win    sumR  meanR
share                                    
0.666667    4     3  0.500  -0.187 -0.047
0.700000    1     1  0.000  -1.022 -1.022
0.714286   36     3  0.222 -11.109 -0.309
0.750000    2     2  0.000  -2.028 -1.014
0.833333  110     9  0.445   3.031  0.028
0.857143   10     2  0.100  -7.894 -0.789
1.000000  108    12  0.463  14.393  0.133
NaN        11     3  0.364  -0.510 -0.046
```
### planned R:R
```
       n  days    win    sumR  meanR
rr                                  
2.0  209    11  0.450  14.727  0.070
2.5   47     3  0.213 -17.129 -0.364
3.0   15     9  0.400  -2.416 -0.161
NaN   11     3  0.364  -0.510 -0.046
```
### stop / ATR
```
               n  days    win   sumR  meanR
stop_atr                                   
(0.0, 0.5]     1     1  0.000 -1.229 -1.229
(0.5, 1.0]   110    14  0.427  1.588  0.014
(1.0, 1.5]    97    10  0.443  4.272  0.044
(1.5, 3.0]    52     7  0.346 -4.843 -0.093
(3.0, 99.0]    8     4  0.250 -1.559 -0.195
NaN           14     3  0.286 -3.558 -0.254
```
### hour UTC
```
            n  days    win    sumR  meanR
hour                                     
(-1, 6]    52    10  0.346  -7.776 -0.150
(6, 12]    84    12  0.429   4.548  0.054
(12, 18]  104    10  0.365 -16.220 -0.156
(18, 24]   42     8  0.524  14.121  0.336
```
### thin liquidity
```
         n  days    win    sumR  meanR
thin                                  
False  191    15  0.387 -11.177 -0.059
True    91    13  0.440   5.849  0.064
```
### hours since scan
```
                n  days    win    sumR  meanR
lag_h                                        
(-1.0, 0.25]   91    11  0.341 -10.389 -0.114
(0.25, 1.0]    63     8  0.413  -1.444 -0.023
(1.0, 4.0]     69     9  0.449   4.795  0.069
(4.0, 24.0]    42     9  0.476   5.021  0.120
(24.0, 999.0]   6     5  0.333  -2.802 -0.467
NaN            11     3  0.364  -0.510 -0.046
```
### order type
```
          n  days    win    sumR  meanR
type                                   
limit   222    13  0.455  16.801  0.076
market   60     7  0.217 -22.129 -0.369
```
### risk word
```
             n  days    win    sumR  meanR
riskword                                  
high       110    11  0.482  18.273  0.166
low          8     1  0.125  -6.051 -0.756
medium     134     9  0.373 -10.549 -0.079
very high   19    12  0.316  -6.491 -0.342
NaN         11     3  0.364  -0.510 -0.046
```

## intraday level limits: n=202, days=7, sumR=21.47
### missing class
```
                           n  days    win    sumR  meanR
cls                                                     
plan (no strategy rule)  202     7  0.465  21.473  0.106
```
### strategy
```
                          n  days    win    sumR  meanR
strat2                                                 
Level limits, intraday  202     7  0.465  21.473  0.106
```
### kind x side
```
                  n  days    win    sumR  meanR
kind     side                                  
intraday long   113     7  0.389  -8.187 -0.072
         short   89     7  0.562  29.661  0.333
```
### BTC regime (+1 bull)
```
          n  days    win    sumR  meanR
regime                                 
-1       32     2  0.625   7.037  0.220
 0      170     5  0.435  14.436  0.085
```
### fast bear
```
        n  days    win    sumR  meanR
fast                                 
1     202     7  0.465  21.473  0.106
```
### side vs regime (+1 with)
```
               n  days    win    sumR  meanR
with_regime                                 
-1            10     2  0.600   1.784  0.178
 0           170     5  0.435  14.436  0.085
 1            22     2  0.636   5.253  0.239
```
### side vs BTC 7d (+1 with)
```
           n  days    win    sumR  meanR
with_7d                                 
-1.0     113     7  0.389  -8.187 -0.072
 1.0      89     7  0.562  29.661  0.333
```
### level type
```
                  n  days    win    sumR  meanR
level                                          
fair value gap  111     7  0.432  -3.525 -0.032
order block      73     7  0.507  19.926  0.273
resistance        8     5  0.500   2.511  0.314
support          10     5  0.500   2.561  0.256
```
### setup grade
```
         n  days    win    sumR  meanR
grade                                 
F      202     7  0.465  21.473  0.106
```
### strategy grade
```
          n  days    win    sumR  meanR
sgrade                                 
NaN     202     7  0.465  21.473  0.106
```
### share of conditions met
```
            n  days    win    sumR  meanR
share                                    
0.666667    3     2  0.667   0.841  0.280
0.833333  105     7  0.448   3.167  0.030
1.000000   94     6  0.479  17.464  0.186
```
### planned R:R
```
       n  days    win    sumR  meanR
rr                                  
2.0  202     7  0.465  21.473  0.106
```
### stop / ATR
```
              n  days    win   sumR  meanR
stop_atr                                  
(0.5, 1.0]   91     7  0.451  7.000  0.077
(1.0, 1.5]   84     7  0.464  6.392  0.076
(1.5, 3.0]   25     5  0.520  7.490  0.300
(3.0, 99.0]   2     2  0.500  0.591  0.296
```
### hour UTC
```
           n  days    win    sumR  meanR
hour                                    
(-1, 6]   40     5  0.350  -6.670 -0.167
(6, 12]   54     6  0.519  10.930  0.202
(12, 18]  70     6  0.457   5.280  0.075
(18, 24]  38     5  0.526  11.934  0.314
```
### thin liquidity
```
         n  days    win    sumR  meanR
thin                                  
False  132     7  0.447   7.540  0.057
True    70     7  0.500  13.933  0.199
```
### hours since scan
```
               n  days    win   sumR  meanR
lag_h                                      
(-1.0, 0.25]  42     7  0.500  8.011  0.191
(0.25, 1.0]   60     7  0.433  1.982  0.033
(1.0, 4.0]    66     6  0.455  6.522  0.099
(4.0, 24.0]   34     6  0.500  4.958  0.146
```
### order type
```
         n  days    win    sumR  meanR
type                                  
limit  202     7  0.465  21.473  0.106
```
### risk word
```
            n  days    win    sumR  meanR
riskword                                 
high       98     7  0.500  17.194  0.175
medium    104     7  0.433   4.280  0.041
```

## strategy trades: n=54, days=6, sumR=-23.88
### missing class
```
                                      n  days    win    sumR  meanR
cls                                                                
fired, all met                        4     2  0.250  -0.792 -0.198
fired, missing a gate                 1     1  0.000  -1.019 -1.019
fired, missing confluences only      43     3  0.209 -15.721 -0.366
not fired, missing confluences only   3     1  0.000  -3.048 -1.016
not fired, missing the trigger        3     2  0.000  -3.295 -1.098
```
### strategy
```
                                  n  days    win    sumR  meanR
strat2                                                         
Crypto Capitulation Reversal      1     1  0.000  -1.009 -1.009
Crypto Crash Rebound v2           1     1  0.000  -1.019 -1.019
Crypto Cross-Sectional Momentum   1     1  0.000  -1.017 -1.017
Crypto Listing Decay Short        1     1  0.000  -1.021 -1.021
Crypto Trend Donchian             2     2  0.000  -1.658 -0.829
Crypto Trend Pullback             1     1  0.000  -1.022 -1.022
ICT Sweep CISD POI               47     3  0.213 -17.129 -0.364
```
### kind x side
```
                 n  days    win    sumR  meanR
kind     side                                 
intraday long   23     3  0.261  -4.787 -0.208
         short  25     2  0.160 -13.351 -0.534
swing    long    5     4  0.000  -4.717 -0.943
         short   1     1  0.000  -1.021 -1.021
```
### BTC regime (+1 bull)
```
         n  days    win    sumR  meanR
regime                                
-1       5     3  0.000  -5.686 -1.137
 0      49     3  0.204 -18.190 -0.371
```
### fast bear
```
       n  days    win    sumR  meanR
fast                                
1     54     6  0.185 -23.875 -0.442
```
### side vs regime (+1 with)
```
              n  days    win    sumR  meanR
with_regime                                
-1            2     2  0.000  -2.258 -1.129
 0           49     3  0.204 -18.190 -0.371
 1            3     2  0.000  -3.428 -1.143
```
### side vs BTC 7d (+1 with)
```
          n  days    win    sumR  meanR
with_7d                                
-1.0     26     5  0.231  -7.476 -0.288
 1.0     28     3  0.143 -16.399 -0.586
```
### level type
```
        n  days    win    sumR  meanR
level                                
NaN    54     6  0.185 -23.875 -0.442
```
### setup grade
```
        n  days    win    sumR  meanR
grade                                
A       2     2  0.000  -1.650 -0.825
B       1     1  0.000  -1.022 -1.022
D      51     5  0.196 -21.202 -0.416
```
### strategy grade
```
         n  days    win    sumR  meanR
sgrade                                
A        4     4  0.000  -3.701 -0.925
C        1     1  0.000  -1.019 -1.019
D       45     2  0.222 -14.502 -0.322
F        3     2  0.000  -3.636 -1.212
NaN      1     1  0.000  -1.017 -1.017
```
### share of conditions met
```
           n  days    win    sumR  meanR
share                                   
0.666667   1     1  0.000  -1.029 -1.029
0.700000   1     1  0.000  -1.022 -1.022
0.714286  36     3  0.222 -11.109 -0.309
0.750000   2     2  0.000  -2.028 -1.014
0.857143  10     2  0.100  -7.894 -0.789
1.000000   4     2  0.250  -0.792 -0.198
```
### planned R:R
```
      n  days    win    sumR  meanR
rr                                 
2.0   7     5  0.000  -6.746 -0.964
2.5  47     3  0.213 -17.129 -0.364
```
### stop / ATR
```
              n  days    win    sumR  meanR
stop_atr                                   
(0.0, 0.5]    1     1  0.000  -1.229 -1.229
(0.5, 1.0]   10     3  0.200  -5.486 -0.549
(1.0, 1.5]    8     2  0.250  -0.639 -0.080
(1.5, 3.0]   26     1  0.192 -11.323 -0.436
(3.0, 99.0]   6     2  0.167  -2.150 -0.358
NaN           3     1  0.000  -3.048 -1.016
```
### hour UTC
```
           n  days    win    sumR  meanR
hour                                    
(-1, 6]    8     3  0.375   1.620  0.202
(6, 12]   21     3  0.238  -5.116 -0.244
(12, 18]  24     3  0.083 -19.350 -0.806
(18, 24]   1     1  0.000  -1.029 -1.029
```
### thin liquidity
```
        n  days    win    sumR  meanR
thin                                 
False  38     5  0.184 -16.419 -0.432
True   16     3  0.188  -7.456 -0.466
```
### hours since scan
```
               n  days    win    sumR  meanR
lag_h                                       
(-1.0, 0.25]  49     5  0.204 -18.400 -0.376
(0.25, 1.0]    2     1  0.000  -2.407 -1.203
(1.0, 4.0]     2     2  0.000  -2.051 -1.025
(4.0, 24.0]    1     1  0.000  -1.017 -1.017
```
### order type
```
         n  days    win    sumR  meanR
type                                  
limit    1     1  0.000  -1.029 -1.029
market  53     6  0.189 -22.846 -0.431
```
### risk word
```
            n  days    win    sumR  meanR
riskword                                 
high       12     5  0.333   1.080  0.090
low         8     1  0.125  -6.051 -0.756
medium     30     2  0.167 -14.829 -0.494
very high   4     3  0.000  -4.075 -1.019
```

## intraday level limits: side x BTC regime
```
                n  days    win    sumR  meanR
side  regime                                 
long  -1       10     2  0.600   1.784  0.178
       0      103     5  0.369  -9.971 -0.097
short -1       22     2  0.636   5.253  0.239
       0       67     5  0.537  24.408  0.364
```

## intraday level limits: side x BTC 7d sign
```
                   n  days    win    sumR  meanR
side  btc7_sign                                 
long  -1.0       113     7  0.389  -8.187 -0.072
short -1.0        89     7  0.562  29.661  0.333
```

## intraday level limits: by week
```
                               n  days    win    sumR  meanR
week                  side                                  
2026-11-30/2026-12-06 long   113     7  0.389  -8.187 -0.072
                      short   89     7  0.562  29.661  0.333
```

## strategy trades: by week
```
                        n  days    win    sumR  meanR
week                                                 
2026-11-23/2026-11-29  48     2  0.208 -17.170 -0.358
2026-11-30/2026-12-06   1     1  0.000  -1.019 -1.019
2026-12-14/2026-12-20   5     3  0.000  -5.686 -1.137
```

## unfilled orders: n=279
```
strat                   side 
Level limits, intraday  long     103
                        short    155
Level limits, swing     long       1
                        short     20
```

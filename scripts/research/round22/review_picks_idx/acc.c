/* Same account as sim.py, in C. od: T x top candidate columns (-1 = none), fixed at the close. */
#include <math.h>
#include <stdlib.h>
typedef float f; typedef unsigned char u;
int run(int T,int N,int a,const int*od,int top,int hold,double gate,int K,double cap,double cx,int lag,const f*O,const f*Cl,const f*C,const f*R,const f*tk,const f*v20,const u*nb,const u*ns,const int*lt,const f*br,double*out,double*expo,double*log,int maxlog){
  double cash=cap,eq=cap,sh[64],co[64]; int nm[64],in[64],n=0,nl=0;
  for(int t=a;t<T;t++){ int q=t-1-lag; long b=(long)t*N,bq=(long)q*N;
    for(int k=0;k<n;){ int j=nm[k]; double v=-1; if(t-in[k]>=hold){ if(!ns[b+j]) v=sh[k]*(O[b+j]-cx*tk[b+j])*(1-.0025*cx); else if(t-lt[b+j]>=60) v=sh[k]*Cl[b+j]*.5; }
      if(v>=0){ cash+=v; if(log&&nl<maxlog){ double*l=log+6*nl++; l[0]=in[k]; l[1]=t; l[2]=j; l[3]=v/co[k]-1; l[4]=co[k]/eq; l[5]=(v-co[k])/eq; } n--; nm[k]=nm[n]; in[k]=in[n]; sh[k]=sh[n]; co[k]=co[n]; } else k++; }
    int want=br[q]>gate?K-n:0; double size=eq/K;
    for(int i=0;i<top&&want>0;i++){ int j=od[(long)q*top+i]; if(j<0) break; int held=0; for(int k=0;k<n;k++) held|=nm[k]==j; if(held) continue; want--; if(nb[b+j]) continue;
      double adj=C[bq+j]/R[bq+j],px=O[b+j]+cx*tk[b+j],m=size; if(.05*v20[bq+j]<m) m=.05*v20[bq+j]; if(cash/(1+.0015*cx)<m) m=cash/(1+.0015*cx); double L=floor(m/(px/adj*100)); if(!(L>=1)) continue;
      double s=L*100/adj,c=s*px*(1+.0015*cx); cash-=c; nm[n]=j; in[n]=t; sh[n]=s; co[n]=c; n++; }
    double v=cash; for(int k=0;k<n;k++) v+=sh[k]*Cl[b+nm[k]]; out[t]=v/eq-1; expo[t]=1-cash/v; eq=v; }
  return nl; }

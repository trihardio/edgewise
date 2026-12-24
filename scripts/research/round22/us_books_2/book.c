// Event book. Events sorted by fill day, best score first. Buys w/n of equity at the open (eo finite) or the close of day i, sells at the close of day x.
// R: T x M daily returns of the used stocks (0 where unmarked). A stock already held is not bought twice. gap = sessions before the same stock may be bought again.
#include <math.h>
#include <string.h>
#define MAXP 256
int book(int T,int M,int s0,int nE,const int*j,const int*i,const double*eo,const double*hc,const int*x,const double*w,int n,int gap,const float*R,const double*idle,double*out,double*inv,double*tr,int*last){
 double cash=1,eq=1,val[MAXP],v0[MAXP],e0[MAXP];int pj[MAXP],px[MAXP],pk[MAXP],np=0,k=0,nt=0;
 for(int m=0;m<M;m++)last[m]=-100000; for(int e=0;e<nE;e++)tr[e]=NAN;
 while(k<nE&&i[k]<s0)k++;
 for(int t=0;t<T;t++){out[t]=0;inv[t]=0;}
 for(int t=s0;t<T;t++){
  cash*=1+idle[t]; int a=k; while(k<nE&&i[k]==t)k++; const float*r=R+(long)t*M;
  for(int p=0;p<np;p++)val[p]*=1+r[pj[p]];
  for(int pass=0;pass<2;pass++){
   if(pass==1){ // sales at the close, before purchases at the close
    int q=0; for(int p=0;p<np;p++){ if(t>=px[p]){cash+=val[p]*(1-hc[pk[p]]);tr[pk[p]]=val[p]*(1-hc[pk[p]])/v0[p]-1;} else {val[q]=val[p];v0[q]=v0[p];e0[q]=e0[p];pj[q]=pj[p];px[q]=px[p];pk[q]=pk[p];q++;} } np=q; }
   for(int e=a;e<k;e++){ int op=isfinite(eo[e]); if(op==pass)continue; if(np>=n)continue; int h=0; for(int p=0;p<np;p++)if(pj[p]==j[e])h=1; if(h||t-last[j[e]]<gap)continue;
    double tot=cash; for(int p=0;p<np;p++)tot+=val[p]; double u=tot/n*w[e],v=u<cash?u:cash; if(v<=u*.2)continue;
    cash-=v; val[np]=v*(1-hc[e])*(op?1/eo[e]:1); v0[np]=v;e0[np]=tot;pj[np]=j[e];px[np]=x[e]>t?x[e]:t+1;pk[np]=e;np++;nt++; last[j[e]]=t; }
  }
  double s=cash; for(int p=0;p<np;p++)s+=val[p]; out[t]=s/eq-1; eq=s; inv[t]=1-cash/s;
 }
 return nt;}

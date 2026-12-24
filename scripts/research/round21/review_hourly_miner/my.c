#include <math.h>
#include <stdlib.h>
#include <string.h>
// formula: f[4] facts (-1 none), s[4] signs, st state (-1 none), mode 0 on-high 1 on-low 2 flip, k bars, wide 1 half / 0 fifth
static int cmpf(const void*a,const void*b){float x=*(float*)a,y=*(float*)b;return (x>y)-(x<y);}
static void weights(const float*Z,const float*M,int G,int NS,const short*S,const float*VOL,int t,const int*F,const float*s,float*w){
  float sc[100],tmp[100];int n=0;for(int j=0;j<100;j++){w[j]=0;if(S[t*100+j]<0||!(VOL[t*100+j]>1e-5f)){sc[j]=NAN;continue;}
    float a=0;for(int q=0;q<3;q++)if(F[q]>=0)a+=s[q]*Z[((long)F[q]*G+t)*100+j];
    if(F[3]>=0)a*=Z[((long)F[3]*G+t)*100+j]; sc[j]=a+1e-6f*((j*37)%100);tmp[n++]=sc[j];}
  if(n<20)return; float m=1; if(F[4]>=0){float v=M[t*NS+F[4]];int hi=v>.5f; if(F[5]==0)m=hi;else if(F[5]==1)m=!hi;else m=hi?1:-1;} if(m==0)return;
  qsort(tmp,n,4,cmpf);int c=F[7]?n/2:n/5;float lo=tmp[c-1],hi=tmp[n-c];float L=0,H=0;
  for(int j=0;j<100;j++){if(isnan(sc[j]))continue;float v=1/fmaxf(VOL[t*100+j],.002f);if(sc[j]>=hi){w[j]=v;H+=v;}else if(sc[j]<=lo){w[j]=-v;L+=v;}}
  for(int j=0;j<100;j++)w[j]=m*(w[j]>0?w[j]*.5f/H:w[j]*.5f/L);
}
// run formula; if out!=NULL add a*target into out[G*N]; weekly gross & cost
void run(const float*Z,const float*M,int G,int NS,int N,const short*S,const float*VOL,const float*R4,const float*cst,const int*F,const float*s,const float*a,float*out,float*wg,float*wc,int t0,int t1){
  int k=F[6];float*ring=calloc((size_t)k*100,4);short*rs=malloc((size_t)k*200);memset(rs,-1,(size_t)k*200);double*p=calloc(N,8),*o=calloc(N,8);char*in=calloc(N,1);float w[100];
  for(int t=t0;t<t1;t++){weights(Z,M,G,NS,S,VOL,t,F,s,w);int c=t%k;
    for(int j=0;j<100;j++){int i=rs[c*100+j];if(i>=0)p[i]-=ring[c*100+j];rs[c*100+j]=S[t*100+j];ring[c*100+j]=w[j]/k;if(S[t*100+j]>=0)p[S[t*100+j]]+=w[j]/k;}
    memset(in,0,N);for(int j=0;j<100;j++)if(S[t*100+j]>=0)in[S[t*100+j]]=1;
    double g=0,q=0;for(int i=0;i<N;i++){double v=in[i]?p[i]:0;if(v!=0||o[i]!=0){g+=v*R4[(long)t*N+i];q+=fabs(v-o[i])*cst[i];if(out&&a)out[(long)t*N+i]+=a[t]*v;}o[i]=v;}
    if(wg){wg[t/42]+=g;wc[t/42]+=q;}}
  free(ring);free(rs);free(p);free(o);free(in);
}
// hourly account. tg[G*N] targets, H hours; ret[T] net return per hour; trade at open of hour h
void acct(const float*tg,int G,int N,int T,const float*R,const float*Fd,const float*O,const float*cst,float band,int edge,int lag,int h0,float mult,double*ret,double*turn,double*gross,float*pnlc){
  double*w=calloc(N,8);
  for(int h=h0;h<T;h++){int t=(h-lag)/4;double c=0,g=0,pl=0,gr=0;const float*x=tg+(long)t*N;
    if(h-lag>=0)for(int i=0;i<N;i++){double y=x[i];if(w[i]==0&&y==0)continue;double fr=w[i]*Fd[(long)i*T+h];g-=fr;if(pnlc)pnlc[(long)(h/24)*N+i]-=fr;
      if(isnan(O[(long)i*T+h]))continue;double d=y-w[i],n=w[i];if(y==0)n=0;else if(fabs(d)>band)n=edge?y-(d>0?band:-band):y;
      double q=fabs(n-w[i]);if(q>0){c+=q*cst[i]*mult;turn[h]+=q;if(pnlc)pnlc[(long)(h/24)*N+i]-=q*cst[i]*mult;}w[i]=n;}
    for(int i=0;i<N;i++)if(w[i]!=0){double z=w[i]*R[(long)i*T+h];pl+=z;if(pnlc)pnlc[(long)(h/24)*N+i]+=z;gr+=fabs(w[i]);}
    double r=pl+g-c;ret[h]=r;gross[h]=gr;for(int i=0;i<N;i++)if(w[i]!=0)w[i]*=(1+R[(long)i*T+h])/(1+r);}
  free(w);
}

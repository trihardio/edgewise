// Reviewer's own array kernels (T days x N coins, float32, NaN = unknown). clang -O3 -ffast-math is NOT used: NaN must stay NaN.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct {float v; int i;} P;
static int cmp(const void*a,const void*b){float x=((P*)a)->v,y=((P*)b)->v;return (x>y)-(x<y);}
void rnk(const float*x,const unsigned char*u,float*o,int T,int N){           // rank inside the universe, -0.5..0.5, ties averaged
  P*p=malloc(N*sizeof(P));
  for(int t=0;t<T;t++){int n=0;const float*r=x+(long)t*N;float*q=o+(long)t*N;const unsigned char*m=u+(long)t*N;
    for(int j=0;j<N;j++){q[j]=NAN;if(m[j]&&isfinite(r[j])){p[n].v=r[j];p[n++].i=j;}}
    if(n<20)continue;qsort(p,n,sizeof(P),cmp);
    for(int a=0;a<n;){int b=a;while(b+1<n&&p[b+1].v==p[a].v)b++;float k=((a+b)*.5f)/(n-1)-.5f;for(int c=a;c<=b;c++)q[p[c].i]=k;a=b+1;}}
  free(p);}
void roll(const float*x,float*o,int T,int N,int w,int kind){                  // 0 mean, 1 z of the last value, 2 sd; needs 70% of the window
  for(int j=0;j<N;j++){double s=0,q=0;int n=0;for(int t=0;t<T;t++){
    float v=x[(long)t*N+j];if(isfinite(v)){s+=v;q+=(double)v*v;n++;}
    if(t>=w){float z=x[(long)(t-w)*N+j];if(isfinite(z)){s-=z;q-=(double)z*z;n--;}}
    float r=NAN;if(n>=.7*w&&n>1){double m=s/n,sd=sqrt(fmax(q/n-m*m,0));if(kind==0)r=m;else if(kind==2)r=sd;else if(isfinite(v)&&sd>1e-9*fabs(m)+1e-12)r=(v-m)/sd;}
    o[(long)t*N+j]=r;}}}
void corr(const float*a,const float*b,float*o,int T,int N,int w){
  for(int j=0;j<N;j++){double sa=0,sb=0,aa=0,bb=0,ab=0;int n=0;for(int t=0;t<T;t++){
    for(int k=0;k<2;k++){int d=k?t-w:t;if(d<0)continue;float x=a[(long)d*N+j],y=b[(long)d*N+j];if(isfinite(x)&&isfinite(y)){double g=k?-1:1;sa+=g*x;sb+=g*y;aa+=g*x*x;bb+=g*y*y;ab+=g*x*y;n+=g;}}
    float r=NAN;if(n>=.7*w){double c=ab/n-sa/n*sb/n,va=aa/n-sa/n*sa/n,vb=bb/n-sb/n*sb/n;if(va>1e-12&&vb>1e-12)r=c/sqrt(va*vb);}
    o[(long)t*N+j]=r;}}}
void ema(const float*x,float*o,int T,int N,float a){for(int j=0;j<N;j++){double e=NAN;for(int t=0;t<T;t++){float v=x[(long)t*N+j];if(isfinite(v))e=isnan(e)?v:e+a*(v-e);o[(long)t*N+j]=isfinite(v)?e:NAN;}}}
// signal rank -> held weights: average of the last H daily target books, each half sums to 0.5
void book(const float*r,const float*iv,float*w,int T,int N,int H){
  float*d=calloc((long)T*N,sizeof(float));
  for(int t=0;t<T;t++){double l=0,s=0;const float*q=r+(long)t*N,*v=iv+(long)t*N;float*o=d+(long)t*N;
    for(int j=0;j<N;j++)if(isfinite(q[j])&&isfinite(v[j])){o[j]=q[j]*v[j];if(o[j]>0)l+=o[j];else s-=o[j];}
    for(int j=0;j<N;j++)if(o[j]>0)o[j]*=.5/l;else if(o[j]<0)o[j]*=.5/s;}
  for(int j=0;j<N;j++){double a=0;for(int t=0;t<T;t++){a+=d[(long)t*N+j];if(t>=H)a-=d[(long)(t-H)*N+j];w[(long)t*N+j]=a/H;}}
  free(d);}
void pnl(const float*w,const float*net,const float*c,float*g,float*k,int T,int N){ // w[t] trades at open t+1; net[t] = open t+1 to t+2 less funding
  for(int t=0;t<T;t++){double a=0,b=0;for(int j=0;j<N;j++){long i=(long)t*N+j;a+=(double)w[i]*net[i];float p=t?w[i-N]:0;b+=fabsf(w[i]-p)*c[j];}g[t]=a;k[t]=b;}}

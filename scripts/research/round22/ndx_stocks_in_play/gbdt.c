/* Small histogram boosting for weak signals: squared loss, level-wise trees, row and column sampling. One call fits and scores.
   X: n x F bytes (bin numbers), row-major. Score matrix Z: m x F, K variants of it one after another. */
#include <stdlib.h>
#include <string.h>
static unsigned long long s=88172645463325252ULL; static inline unsigned r32(void){s^=s<<13;s^=s>>7;s^=s<<17;return (unsigned)(s>>32);}
int fit(const unsigned char*X,const float*y,long n,int F,int B,int T,int D,float lr,float lam,long minc,float rs,int cs,const unsigned char*Z,long m,float*out,unsigned seed){
  s=88172645463325252ULL^((unsigned long long)seed*2654435761ULL); float*f=calloc(n,4); int L=1<<D; long cap=(long)(n*rs)+10; int*idx=malloc(cap*4),*node=malloc(cap*4); double*H=malloc(sizeof(double)*L*F*B); long*C=malloc(sizeof(long)*L*F*B);
  int*sf=malloc(4*2*L),*sb=malloc(4*2*L); float*val=malloc(4*2*L); int*use=malloc(4*F); unsigned thr=(unsigned)(rs*4294967295.0); double mu=0; for(long i=0;i<n;i++)mu+=y[i]; mu/=n; for(long i=0;i<n;i++)f[i]=mu; for(long i=0;i<m;i++)out[i]=mu;
  for(int t=0;t<T;t++){ long k=0; for(long i=0;i<n&&k<cap;i++) if(r32()<thr) idx[k++]=i; memset(node,0,k*4); for(int j=0;j<2*L;j++)sf[j]=-1; memset(val,0,4*2*L);
    for(int j=0;j<F;j++)use[j]=1; for(int j=0;j<F-cs;){int q=r32()%F; if(use[q]){use[q]=0;j++;}}
    double G0=0; for(long i=0;i<k;i++)G0+=y[idx[i]]-f[idx[i]]; val[1]=G0/(k+lam);
    for(int d=0;d<D;d++){ int W=1<<d; memset(H,0,sizeof(double)*W*F*B); memset(C,0,sizeof(long)*W*F*B);
      for(long i=0;i<k;i++){ int nd=node[i]; if(nd<0)continue; long r=idx[i]; float g=y[r]-f[r]; const unsigned char*x=X+r*F; double*h=H+(long)nd*F*B; long*c=C+(long)nd*F*B; for(int j=0;j<F;j++){h[j*B+x[j]]+=g; c[j*B+x[j]]++;} }
      for(int w=0;w<W;w++){ int id=W+w; if(d&&sf[id>>1]<0)continue; double G=0; long N=0; for(int b=0;b<B;b++){G+=H[(long)w*F*B+b];N+=C[(long)w*F*B+b];} double best=1e-9,base=G*G/(N+lam); int bf=-1,bb=0; double gl=0; long nl=0;
        for(int j=0;j<F;j++){ if(!use[j])continue; double a=0; long c=0; for(int b=0;b<B-1;b++){ a+=H[((long)w*F+j)*B+b]; c+=C[((long)w*F+j)*B+b]; if(c<minc||N-c<minc)continue; double v=a*a/(c+lam)+(G-a)*(G-a)/(N-c+lam)-base; if(v>best){best=v;bf=j;bb=b;gl=a;nl=c;} } }
        if(bf>=0){ sf[id]=bf; sb[id]=bb; val[2*id]=gl/(nl+lam); val[2*id+1]=(G-gl)/(N-nl+lam);} }
      if(d<D-1) for(long i=0;i<k;i++){ int nd=node[i]; if(nd<0)continue; int id=W+nd; if(sf[id]<0){node[i]=-1;continue;} node[i]=2*nd+(X[(long)idx[i]*F+sf[id]]>sb[id]); } }
    for(long i=0;i<n;i++){ int id=1; const unsigned char*x=X+i*F; while(id<L&&sf[id]>=0) id=2*id+(x[sf[id]]>sb[id]); f[i]+=lr*val[id]; }
    for(long i=0;i<m;i++){ int id=1; const unsigned char*x=Z+i*F; while(id<L&&sf[id]>=0) id=2*id+(x[sf[id]]>sb[id]); out[i]+=lr*val[id]; } }
  free(f);free(idx);free(node);free(H);free(C);free(sf);free(sb);free(val);free(use); return 0; }

// tiny deferred renderer: meshes + ellipsoid dabs, soft shadows, SSAO, env reflections, stipple, glass, DOF
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <omp.h>
#define MAXT 256
#define MAXI 4096
typedef struct{float x,y,z;}V;
static inline V v3(float a,float b,float c){V r={a,b,c};return r;}
static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v3(a.x*s,a.y*s,a.z*s);}
static inline V had(V a,V b){return v3(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline V nrm(V a){float l=1.f/sqrtf(dot(a,a)+1e-20f);return mul(a,l);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sst(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
typedef struct{int w,h,nl;uint8_t*d[14];int lw[14],lh[14];}Tex;
static Tex T[MAXT];
typedef struct{int W,H,ortho;float R[9];V e;float f;float*z;int16_t*n;uint8_t*a;uint16_t*id;
  int ni;float inv[MAXI][12];float mat[MAXI][20];}C;
void tex_set(int i,int w,int h,const uint8_t*rgba){Tex*t=&T[i];for(int k=0;k<t->nl;k++)free(t->d[k]);
  t->w=w;t->h=h;t->nl=0;uint8_t*p=malloc((size_t)w*h*4);memcpy(p,rgba,(size_t)w*h*4);
  while(1){int k=t->nl;t->d[k]=p;t->lw[k]=w;t->lh[k]=h;t->nl++;if(t->nl>=13||w<4||h<4)break;int w2=w/2,h2=h/2;uint8_t*q=malloc((size_t)w2*h2*4);
    for(int y=0;y<h2;y++)for(int x=0;x<w2;x++)for(int c=0;c<4;c++)q[(y*w2+x)*4+c]=(p[(2*y*w+2*x)*4+c]+p[(2*y*w+2*x+1)*4+c]+p[((2*y+1)*w+2*x)*4+c]+p[((2*y+1)*w+2*x+1)*4+c]+2)/4;
    p=q;w=w2;h=h2;}}
static inline void samp(const Tex*t,float u,float v,float lod,float*o){int l=(int)cl(lod,0,t->nl-1);int w=t->lw[l],h=t->lh[l];
  u-=floorf(u);v-=floorf(v);float x=u*w-.5f,y=v*h-.5f;int x0=(int)floorf(x),y0=(int)floorf(y);float fx=x-x0,fy=y-y0;
  int x1=(x0+1)%w,y1=(y0+1)%h;if(x0<0)x0=w-1;if(y0<0)y0=h-1;const uint8_t*d=t->d[l];
  const uint8_t*a=d+(y0*(size_t)w+x0)*4,*b=d+(y0*(size_t)w+x1)*4,*c=d+(y1*(size_t)w+x0)*4,*e=d+(y1*(size_t)w+x1)*4;
  for(int k=0;k<4;k++)o[k]=((a[k]*(1-fx)+b[k]*fx)*(1-fy)+(c[k]*(1-fx)+e[k]*fx)*fy)/255.f;}
C*ctx_new(int W,int H){C*c=calloc(1,sizeof(C));c->W=W;c->H=H;size_t n=(size_t)W*H;c->z=malloc(n*4);c->n=malloc(n*4);c->a=malloc(n*4);c->id=malloc(n*2);return c;}
void ctx_free(C*c){free(c->z);free(c->n);free(c->a);free(c->id);free(c);}
void begin(C*c,const float*R,const float*e,float f,int ortho){memcpy(c->R,R,36);c->e=v3(e[0],e[1],e[2]);c->f=f;c->ortho=ortho;c->ni=1;
  #pragma omp parallel for
  for(int y=0;y<c->H;y++){for(int x=0;x<c->W;x++)c->z[(size_t)y*c->W+x]=1e9f;memset(c->id+(size_t)y*c->W,0,c->W*2);}}
static inline V toV(const C*c,V p){V d=sub(p,c->e);return v3(c->R[0]*d.x+c->R[1]*d.y+c->R[2]*d.z,c->R[3]*d.x+c->R[4]*d.y+c->R[5]*d.z,c->R[6]*d.x+c->R[7]*d.y+c->R[8]*d.z);}
static inline void encn(V n,int16_t*o){float s=1.f/(fabsf(n.x)+fabsf(n.y)+fabsf(n.z)+1e-12f);float x=n.x*s,y=n.y*s;if(n.z<0){float a=(1-fabsf(y))*(x>=0?1:-1),b=(1-fabsf(x))*(y>=0?1:-1);x=a;y=b;}o[0]=(int16_t)(x*32000);o[1]=(int16_t)(y*32000);}
static inline V decn(const int16_t*o){float x=o[0]/32000.f,y=o[1]/32000.f;float z=1-fabsf(x)-fabsf(y);if(z<0){float a=(1-fabsf(y))*(x>=0?1:-1),b=(1-fabsf(x))*(y>=0?1:-1);x=a;y=b;}return nrm(v3(x,y,z));}
static int inst(C*c,const float*M,const float*mat){int i=c->ni<MAXI-1?c->ni++:MAXI-1;float a=M[0],b=M[1],d=M[2],e=M[4],f=M[5],g=M[6],h=M[8],k=M[9],l=M[10];
  float A=f*l-g*k,B=-(e*l-g*h),D=e*k-f*h,det=a*A+b*B+d*D;det=1/det;float*I=c->inv[i];
  I[0]=A*det;I[1]=-(b*l-d*k)*det;I[2]=(b*g-d*f)*det;I[4]=B*det;I[5]=(a*l-d*h)*det;I[6]=-(a*g-d*e)*det;I[8]=D*det;I[9]=-(a*k-b*h)*det;I[10]=(a*f-b*e)*det;
  for(int r=0;r<3;r++)I[r*4+3]=-(I[r*4]*M[3]+I[r*4+1]*M[7]+I[r*4+2]*M[11]);memcpy(c->mat[i],mat,80);return i;}
// mat: 0-2 tint,3 tex,4 metal,5 rough,6 spec,7 emis,8 stip,9 stipscale,10 bump,11 bumpscale,12 sss,13 twosided,14 uvscale,15 glass ior off,16 lensmag,17 flat,18 noshadow,19 sat
void mesh(C*c,int nv,const float*P,const float*N,const float*UV,const uint8_t*Col,int nt,const int*I,const float*M,const float*mat,int depthonly){
  int id=inst(c,M,mat);const float*iv=c->inv[id];int W=c->W,H=c->H;float hw=W*.5f,hh=H*.5f;
  V*q=malloc(sizeof(V)*nv),*nn=malloc(sizeof(V)*nv);
  #pragma omp parallel for
  for(int i=0;i<nv;i++){const float*p=P+3*i,*n=N+3*i;V w=v3(M[0]*p[0]+M[1]*p[1]+M[2]*p[2]+M[3],M[4]*p[0]+M[5]*p[1]+M[6]*p[2]+M[7],M[8]*p[0]+M[9]*p[1]+M[10]*p[2]+M[11]);
    q[i]=toV(c,w);if(!depthonly)nn[i]=nrm(v3(iv[0]*n[0]+iv[4]*n[1]+iv[8]*n[2],iv[1]*n[0]+iv[5]*n[1]+iv[9]*n[2],iv[2]*n[0]+iv[6]*n[1]+iv[10]*n[2]));}
  {float hx=hw/c->f,hy=hh/c->f;int ol=1,or_=1,ot=1,ob=1,on=1;for(int i=0;i<nv;i++){V p=q[i];float z=c->ortho?1:p.z;if(p.x>=-hx*z)ol=0;if(p.x<=hx*z)or_=0;if(p.y>=-hy*z)ob=0;if(p.y<=hy*z)ot=0;if(c->ortho||p.z>.01f)on=0;if(!(ol|or_|ot|ob|on))break;}if(ol||or_||ot||ob||on){free(q);free(nn);return;}}
  float*syv=malloc(sizeof(float)*nv);for(int i=0;i<nv;i++)syv[i]=c->ortho?hh-c->f*q[i].y:(q[i].z>.01f?hh-c->f*q[i].y/q[i].z:NAN);
  int ti=(int)mat[3];const Tex*tx=ti>=0?&T[ti]:0;float us=mat[14];V TX=nrm(v3(M[0],M[4],M[8])),TY=nrm(v3(M[1],M[5],M[9]));const float zn=.01f;int flat=mat[17]>.5f;
  #pragma omp parallel
  {int nth=omp_get_num_threads(),th=omp_get_thread_num();int bands=nth>1?nth*8:1;
  for(int bd=th;bd<bands;bd+=nth){int by0=(long)H*bd/bands,by1=(long)H*(bd+1)/bands;
  for(int t=0;t<nt;t++){{float a=syv[I[3*t]],b=syv[I[3*t+1]],d=syv[I[3*t+2]];if((a<by0&&b<by0&&d<by0)||(a>=by1&&b>=by1&&d>=by1))continue;}int ix[3]={I[3*t],I[3*t+1],I[3*t+2]};V p[4];float bc[4][3];int m=0;
    V o[3]={q[ix[0]],q[ix[1]],q[ix[2]]};
    if(c->ortho||(o[0].z>zn&&o[1].z>zn&&o[2].z>zn)){for(int k=0;k<3;k++){p[k]=o[k];bc[k][0]=k==0;bc[k][1]=k==1;bc[k][2]=k==2;}m=3;}
    else{for(int k=0;k<3;k++){V a=o[k],b=o[(k+1)%3];int ia=a.z>zn,ib=b.z>zn;if(ia){p[m]=a;for(int j=0;j<3;j++)bc[m][j]=j==k;m++;}
      if(ia!=ib){float s=(zn-a.z)/(b.z-a.z);p[m]=add(a,mul(sub(b,a),s));for(int j=0;j<3;j++)bc[m][j]=(j==k)*(1-s)+(j==(k+1)%3)*s;m++;}}
      if(m<3)continue;}
    float sx[4],sy[4],iz[4];for(int k=0;k<m;k++){iz[k]=c->ortho?1.f:1.f/p[k].z;sx[k]=hw+c->f*p[k].x*iz[k];sy[k]=hh-c->f*p[k].y*iz[k];}
    V fn;if(flat&&!depthonly){V a=nn[ix[0]];fn=nrm(add(add(a,nn[ix[1]]),nn[ix[2]]));}
    for(int f=1;f<m-1;f++){int A=0,B=f,D=f+1;float x0=sx[A],y0=sy[A],x1=sx[B],y1=sy[B],x2=sx[D],y2=sy[D];
      float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(ar)<1e-7f)continue;float ia=1/ar;
      float ymn=fminf(y0,fminf(y1,y2)),ymx=fmaxf(y0,fmaxf(y1,y2)),xmn=fminf(x0,fminf(x1,x2)),xmx=fmaxf(x0,fmaxf(x1,x2));
      if(ymx<by0||ymn>=by1||xmx<0||xmn>=W)continue;int Y0=(int)cl(ceilf(ymn-.5f),by0,by1),Y1=(int)cl(floorf(ymx-.5f)+1,by0,by1),X0=(int)cl(ceilf(xmn-.5f),0,W),X1=(int)cl(floorf(xmx-.5f)+1,0,W);
      if(X0>=X1||Y0>=Y1)continue;
      float lod=0;if(tx&&!depthonly){float u[3],v[3];int vv[3]={A,B,D};for(int k=0;k<3;k++){u[k]=v[k]=0;for(int j=0;j<3;j++){u[k]+=bc[vv[k]][j]*UV[2*ix[j]];v[k]+=bc[vv[k]][j]*UV[2*ix[j]+1];}}
        float ua=fabsf((u[1]-u[0])*(v[2]-v[0])-(u[2]-u[0])*(v[1]-v[0]))*tx->w*tx->h*us*us;lod=.5f*log2f(ua/fabsf(ar)+1e-9f)-.15f;}
      for(int y=Y0;y<Y1;y++){float py=y+.5f;size_t row=(size_t)y*W;for(int x=X0;x<X1;x++){float px=x+.5f;
        float w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))*ia,w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))*ia,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;
        float z;float b0=w0*iz[A],b1=w1*iz[B],b2=w2*iz[D];if(c->ortho)z=w0*p[A].z+w1*p[B].z+w2*p[D].z;else z=1/(b0+b1+b2);
        size_t g=row+x;if(z>=c->z[g])continue;b0*=c->ortho?1:z;b1*=c->ortho?1:z;b2*=c->ortho?1:z;
        float r0=b0*bc[A][0]+b1*bc[B][0]+b2*bc[D][0],r1=b0*bc[A][1]+b1*bc[B][1]+b2*bc[D][1],r2=1-r0-r1;
        float al[4]={1,1,1,1};float gx=0,gy=0;int hb=0;
        if(tx&&(!depthonly||mat[13]>1.5f)){float u=r0*UV[2*ix[0]]+r1*UV[2*ix[1]]+r2*UV[2*ix[2]],v=r0*UV[2*ix[0]+1]+r1*UV[2*ix[1]+1]+r2*UV[2*ix[2]+1];samp(tx,u*us,v*us,lod,al);if(mat[19]>0){if(!depthonly){hb=1;float l=fmaxf(lod,0);float ex=1.f/tx->lw[(int)cl(l,0,tx->nl-1)],ey=1.f/tx->lh[(int)cl(l,0,tx->nl-1)];float a1[4],a2[4];samp(tx,u*us+ex,v*us,l,a1);samp(tx,u*us,v*us+ey,l,a2);float g=mat[19]/(1+l*.8f);gx=(a1[3]-al[3])*g;gy=-(a2[3]-al[3])*g;}}else if(al[3]<.5f)continue;}
        c->z[g]=z;if(depthonly)continue;
        V n;if(flat)n=fn;else n=nrm(add(add(mul(nn[ix[0]],r0),mul(nn[ix[1]],r1)),mul(nn[ix[2]],r2)));
        if(hb){n=nrm(sub(n,add(mul(TX,gx),mul(TY,gy))));}
        encn(n,c->n+2*g);uint8_t*ap=c->a+4*g;for(int k=0;k<3;k++){float cc=(r0*Col[3*ix[0]+k]+r1*Col[3*ix[1]+k]+r2*Col[3*ix[2]+k])*al[k]*mat[k];ap[k]=(uint8_t)cl(cc,0,255);}ap[3]=255;c->id[g]=id;
      }}}}}}
  free(q);free(nn);free(syv);}
// ellipsoids: 12 floats each: center3, ax3,ay3,az3 (axis*radius); col 3 bytes
void dabs_(C*c,int n,const float*E,const uint8_t*Col,const float*mat,int depthonly){
  static const float M1[12]={1,0,0,0,0,1,0,0,0,0,1,0};int id=inst(c,M1,mat);int W=c->W,H=c->H;float hw=W*.5f,hh=H*.5f,f=c->f;
  typedef struct{V c,a,b,d;int x0,x1,y0,y1;float ia,ib,id;}S;S*s=malloc(sizeof(S)*(n+1));
  #pragma omp parallel for
  for(int i=0;i<n;i++){const float*e=E+12*i;S*o=s+i;V p=toV(c,v3(e[0],e[1],e[2]));const float*R=c->R;
    #define RT(k) v3(R[0]*e[k]+R[1]*e[k+1]+R[2]*e[k+2],R[3]*e[k]+R[4]*e[k+1]+R[5]*e[k+2],R[6]*e[k]+R[7]*e[k+1]+R[8]*e[k+2])
    o->c=p;o->a=RT(3);o->b=RT(6);o->d=RT(9);float ez=sqrtf(o->a.z*o->a.z+o->b.z*o->b.z+o->d.z*o->d.z);
    float ex=sqrtf(o->a.x*o->a.x+o->b.x*o->b.x+o->d.x*o->d.x),ey=sqrtf(o->a.y*o->a.y+o->b.y*o->b.y+o->d.y*o->d.y);o->x1=o->x0=0;o->y1=o->y0=0;
    float zf=p.z-ez;if(!c->ortho&&zf<.01f){continue;}float iz=c->ortho?1:1/zf,izb=c->ortho?1:1/(p.z+ez);
    float xa=p.x-ex,xb=p.x+ex,ya=p.y-ey,yb=p.y+ey;float sx0=hw+f*fminf(xa*iz,xa*izb),sx1=hw+f*fmaxf(xb*iz,xb*izb),sy0=hh-f*fmaxf(yb*iz,yb*izb),sy1=hh-f*fminf(ya*iz,ya*izb);
    if(sx1<0||sy1<0||sx0>W||sy0>H)continue;o->x0=(int)cl(floorf(sx0),0,W);o->x1=(int)cl(ceilf(sx1),0,W);o->y0=(int)cl(floorf(sy0),0,H);o->y1=(int)cl(ceilf(sy1),0,H);
    o->ia=1/(dot(o->a,o->a)+1e-20f);o->ib=1/(dot(o->b,o->b)+1e-20f);o->id=1/(dot(o->d,o->d)+1e-20f);}
  const float*Rm=c->R;
  #pragma omp parallel
  {int nth=omp_get_num_threads(),th=omp_get_thread_num();int bands=nth*8;for(int bd=th;bd<bands;bd+=nth){int by0=(long)H*bd/bands,by1=(long)H*(bd+1)/bands;
  for(int i=0;i<n;i++){S*o=s+i;int Y0=o->y0>by0?o->y0:by0,Y1=o->y1<by1?o->y1:by1;if(Y0>=Y1||o->x0>=o->x1)continue;
    V a=mul(o->a,o->ia),b=mul(o->b,o->ib),d=mul(o->d,o->id);
    V oc=c->ortho?v3(0,0,0):v3(-dot(a,o->c),-dot(b,o->c),-dot(d,o->c));
    for(int y=Y0;y<Y1;y++)for(int x=o->x0;x<o->x1;x++){float dx=(x+.5f-hw)/f,dy=(hh-y-.5f)/f;V L,O;
      if(c->ortho){V q=sub(v3(dx,dy,0),o->c);O=v3(dot(a,q),dot(b,q),dot(d,q));L=v3(a.z,b.z,d.z);}
      else{O=oc;L=v3(a.x*dx+a.y*dy+a.z,b.x*dx+b.y*dy+b.z,d.x*dx+d.y*dy+d.z);}
      float A=dot(L,L),B=dot(O,L),Cc=dot(O,O)-1,D=B*B-A*Cc;if(D<0)continue;float z=(-B-sqrtf(D))/A;size_t g=(size_t)y*W+x;if(z<.01f&&!c->ortho)continue;if(z>=c->z[g])continue;c->z[g]=z;if(depthonly)continue;
      V l=add(O,mul(L,z));V nv=nrm(add(add(mul(a,l.x),mul(b,l.y)),mul(d,l.z)));
      V nw=v3(Rm[0]*nv.x+Rm[3]*nv.y+Rm[6]*nv.z,Rm[1]*nv.x+Rm[4]*nv.y+Rm[7]*nv.z,Rm[2]*nv.x+Rm[5]*nv.y+Rm[8]*nv.z);
      encn(nw,c->n+2*g);uint8_t*ap=c->a+4*g;for(int k=0;k<3;k++)ap[k]=(uint8_t)cl(Col[3*i+k]*mat[k],0,255);ap[3]=255;c->id[g]=id;}}}}
  free(s);}
static inline uint32_t hsh(int x,int y,int z){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)z*2147483647u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline float h01(uint32_t h){return (h&0xffffff)/16777216.f;}
static float vnoise(V p){int x=(int)floorf(p.x),y=(int)floorf(p.y),z=(int)floorf(p.z);float fx=p.x-x,fy=p.y-y,fz=p.z-z;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
  #define H(i,j,k) h01(hsh(x+i,y+j,z+k))
  float a=mixf(mixf(H(0,0,0),H(1,0,0),fx),mixf(H(0,1,0),H(1,1,0),fx),fy),b=mixf(mixf(H(0,0,1),H(1,0,1),fx),mixf(H(0,1,1),H(1,1,1),fx),fy);return mixf(a,b,fz);}
// S params
typedef struct{float kd[3],kc[3],sky[3],gnd[3],rd[3],rc[3],fog[3],fogd,fog0,ao,aor,expo,shsoft,shbias,envk;float box[4][8];int nb;int np;float pl[12][8];float bg0[3],bg1[3];int bgtex;float bgsc,bgu,bgv,bggain;float stipk;float gobo,gobos,time,caust;}P;
static V env(const P*p,V d,float rough){float t=sst(-.55f-rough*.3f,.75f+rough*.3f,d.y);V c=v3(mixf(p->gnd[0],p->sky[0],t),mixf(p->gnd[1],p->sky[1],t),mixf(p->gnd[2],p->sky[2],t));
  for(int i=0;i<p->nb;i++){const float*b=p->box[i];V bd=v3(b[0],b[1],b[2]);float s=b[6]+rough*.25f;float k=sst(b[3]-s,b[3]+s*.3f,dot(d,bd));float g=b[7]/(1+rough*3);c=add(c,mul(v3(b[4],b[4]*b[5],b[4]*(2*b[5]-1)),k*g));}
  return c;}
static inline V bgcol(const P*p,V d){if(p->bgtex>=0){float o[4];const Tex*t=&T[p->bgtex];float u=atan2f(d.x,-d.z)*p->bgsc+p->bgu,v=.5f-asinf(cl(d.y,-1,1))*p->bgsc*((float)t->w/t->h)+p->bgv;
    u=fabsf(u-2*floorf(u/2)-1);u=cl(u,.002f,.998f);v=cl(v,.004f,.996f);samp(t,u,v,0,o);return v3(o[0]*o[0]*p->bggain,o[1]*o[1]*p->bggain,o[2]*o[2]*p->bggain);}
  float t=sst(-.6f,.7f,d.y);return v3(mixf(p->bg0[0],p->bg1[0],t),mixf(p->bg0[1],p->bg1[1],t),mixf(p->bg0[2],p->bg1[2],t));}
static _Thread_local int PCF=14;
static float TOON=0,HAT=0;void style(float a,float b){TOON=a;HAT=b;}
static V shade(const C*c,const C*sh,const P*p,V wp,V n,V alb,int id,V vd,float ao,float*glassout){const float*m=c->mat[id];const float*I=c->inv[id];
  V op=v3(I[0]*wp.x+I[1]*wp.y+I[2]*wp.z+I[3],I[4]*wp.x+I[5]*wp.y+I[6]*wp.z+I[7],I[8]*wp.x+I[9]*wp.y+I[10]*wp.z+I[11]);
  if(m[13]>.5f&&dot(n,vd)>0)n=mul(n,-1);
  if(m[10]>0){V q=mul(op,m[11]);float e=.35f;float h0=vnoise(q)+.5f*vnoise(mul(q,2.3f)),hx=vnoise(add(q,v3(e,0,0)))+.5f*vnoise(mul(add(q,v3(e,0,0)),2.3f)),hy=vnoise(add(q,v3(0,e,0)))+.5f*vnoise(mul(add(q,v3(0,e,0)),2.3f)),hz=vnoise(add(q,v3(0,0,e)))+.5f*vnoise(mul(add(q,v3(0,0,e)),2.3f));
    V g=v3(hx-h0,hy-h0,hz-h0);g=sub(g,mul(n,dot(g,n)));n=nrm(sub(n,mul(g,m[10])));alb=mul(alb,1+(h0-.75f)*m[10]*.35f);}
  V kd=v3(p->kd[0],p->kd[1],p->kd[2]);float nl=dot(n,kd);float sss=m[12];float dif=cl((nl+sss)/(1+sss),0,1);float s=1;
  if(sh&&dif>0&&m[18]<.5f){V q=toV(sh,add(wp,mul(n,p->shbias*1.5f)));float sx=sh->W*.5f+sh->f*q.x,sy=sh->H*.5f-sh->f*q.y;
    float r0=h01(hsh((int)(wp.x*9173),(int)(wp.y*9311),(int)(wp.z*9437)))*6.283f;
    // blocker estimate -> contact hardening
    float bl=0;int nbk=0;for(int k=0;k<6;k++){float a=r0+k*2.4f,r=p->shsoft*sqrtf((k+.5f)/6);int ix=(int)(sx+cosf(a)*r),iy=(int)(sy+sinf(a)*r);if(ix<0||iy<0||ix>=sh->W||iy>=sh->H)continue;float z=sh->z[(size_t)iy*sh->W+ix];if(z<q.z-p->shbias){bl+=q.z-z;nbk++;}}
    if(nbk){bl/=nbk;float R=cl(p->shsoft*bl*p->envk,1.2f,p->shsoft);int nl2=PCF;float lit=0;for(int k=0;k<nl2;k++){float a=r0+k*2.39996f,r=R*sqrtf((k+.5f)/nl2);int ix=(int)(sx+cosf(a)*r),iy=(int)(sy+sinf(a)*r);if(ix<0||iy<0||ix>=sh->W||iy>=sh->H){lit++;continue;}lit+=sh->z[(size_t)iy*sh->W+ix]>=q.z-p->shbias;}s=lit/nl2;}}
  if(p->gobo>0){V q=v3(wp.x*p->gobos,wp.z*p->gobos,p->time*.35f);float g=vnoise(add(q,v3(0,wp.y*p->gobos*.6f,0)))*.7f+.3f*vnoise(mul(q,2.7f));s*=mixf(1,sst(.38f,.62f,g),p->gobo);}
  if(p->caust>0){V q=v3(wp.x*p->gobos+.3f*wp.y,wp.z*p->gobos+wp.y*.4f,p->time*.8f);float a=vnoise(q),b=vnoise(add(mul(q,1.7f),v3(5,3,1)));float w=1-fabsf(a+b-1)*4.f;w=cl(w,0,1);s*=1+p->caust*w*w*w*2.6f-.25f*p->caust;}
  if(TOON>0){float tt=dif*s;float q=sst(.08,.15,tt)*.52f+sst(.42,.50,tt)*.48f;dif=mixf(dif*s,q,TOON);s=1;if(HAT>0&&q<.5f){float h=sinf((op.x+op.y*1.1f+op.z)*HAT);dif-=.10f*sst(.55f,.8f,h);}}
  float hemi=n.y*.5f+.5f;V amb=v3(mixf(p->gnd[0],p->sky[0],hemi)*ao,mixf(p->gnd[1],p->sky[1],hemi)*ao,mixf(p->gnd[2],p->sky[2],hemi)*ao);
  V L=add(mul(v3(p->kc[0],p->kc[1],p->kc[2]),dif*s),amb);
  float rough=m[5],spk=m[6];V sp=v3(0,0,0);float a2=rough*rough;a2=a2*a2+1e-4f;V hv=nrm(sub(kd,vd));float nh=cl(dot(n,hv),0,1);float dd=nh*nh*(a2-1)+1;float D=a2/(3.14159f*dd*dd);sp=add(sp,mul(v3(p->kc[0],p->kc[1],p->kc[2]),D*.25f*cl(nl,0,1)*s));
  float rl=cl(dot(n,v3(p->rd[0],p->rd[1],p->rd[2])),0,1);float nv=cl(-dot(n,vd),0,1);float rim=rl*powf(1-nv,2.5f)*(.4f+.6f*ao);L=add(L,mul(v3(p->rc[0],p->rc[1],p->rc[2]),rim+.18f*rl*ao));
  for(int i=0;i<p->np;i++){const float*q=p->pl[i];V d=sub(v3(q[0],q[1],q[2]),wp);float r2=dot(d,d);d=mul(d,1/sqrtf(r2+1e-9f));float at=1/(1+r2/(q[6]*q[6]));at*=at;float w=cl((dot(n,d)+sss)/(1+sss),0,1)*at*(.3f+.7f*ao);V lc=v3(q[3],q[4],q[5]);L=add(L,mul(lc,w));
    V h2=nrm(sub(d,vd));float n2=cl(dot(n,h2),0,1);float e=n2*n2*(a2-1)+1;sp=add(sp,mul(lc,at*a2/(3.14159f*e*e)*.25f*cl(dot(n,d),0,1)));}
  if(m[8]>0){ // stipple anchored to object space
    float lum=.3f*L.x+.5f*L.y+.2f*L.z;for(int oct=0;oct<2;oct++){V q=mul(op,m[9]*(oct?2.1f:1.f));if(oct)q=add(q,v3(17.3f,4.1f,9.7f));int X=(int)floorf(q.x),Y=(int)floorf(q.y),Z=(int)floorf(q.z);float best=9;uint32_t bh=0;
      int ox=q.x-X>.5f?1:-1,oy=q.y-Y>.5f?1:-1,oz=q.z-Z>.5f?1:-1;
      for(int k=0;k<8;k++){int cx=X+((k&1)?ox:0),cy=Y+((k&2)?oy:0),cz=Z+((k&4)?oz:0);uint32_t h=hsh(cx,cy,cz);V o=v3(cx+.2f+.6f*h01(h),cy+.2f+.6f*h01(h*2654435761u),cz+.2f+.6f*h01(h*1597334677u));V dl=sub(q,o);float r=dot(dl,dl);if(r<best){best=r;bh=h;}}
      best=sqrtf(best);float u=h01(bh*3812015801u);float hi=sst(.35f,1.15f,lum),lo=1-sst(.12f,.6f,lum);float amt=m[8]*(oct?.7f:1.f);
      if(u<.30f+.4f*hi){float r=.14f+.30f*hi;if(best<r)alb=add(mul(alb,1+.42f*amt),v3(.055f*amt,.05f*amt,.02f*amt));}
      else if(u>1-.2f-.45f*lo){float r=.18f+.27f*lo;if(best<r)alb=had(mul(alb,1-.50f*amt),v3(.92f,.95f,1.12f));}
      else if(u<.62f&&best<.2f)alb=had(alb,v3(1+.12f*amt,1-.1f*amt,1+.2f*amt));}}
  V r=sub(vd,mul(n,2*dot(vd,n)));V ev=env(p,r,rough);float F=.07f*spk+.55f*powf(1-nv,5)*(1-rough*.85f)*cl(spk*2,0,1);float met=m[4];
  V out=mul(had(alb,L),1-met);V sc=add(mul(v3(1,1,1),1-met),mul(alb,met*1.15f));float sg=mixf(F,.95f,met);
  out=add(out,mul(had(sc,ev),sg*(.35f+.65f*ao)));out=add(out,mul(had(sc,sp),mixf(spk*1.2f,1.f,met)));
  out=add(out,mul(alb,m[7]));if(glassout)*glassout=F;return out;}
void ao_pass(const C*c,const P*p,int f,float*out){int w=c->W/f,h=c->H/f;float*t=malloc(sizeof(float)*w*h);
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){size_t g=(size_t)(y*f+f/2)*c->W+x*f+f/2;float z=c->z[g];if(z>1e8f){t[y*w+x]=1;continue;}
    V nw=decn(c->n+2*g);const float*R=c->R;V n=v3(R[0]*nw.x+R[1]*nw.y+R[2]*nw.z,R[3]*nw.x+R[4]*nw.y+R[5]*nw.z,R[6]*nw.x+R[7]*nw.y+R[8]*nw.z);
    V q=v3((x*f+f*.5f-c->W*.5f)/c->f*z,(c->H*.5f-y*f-f*.5f)/c->f*z,z);float rp=cl(p->aor*c->f/z,3*f,c->W*.12f);float a0=((x&3)*4+(y&3))*.3927f+.5f*((x*7+y*13)&7);float oc=0;const int N=14;
    for(int k=0;k<N;k++){float a=a0+k*2.39996f,r=rp*sqrtf((k+.5f)/N);int X=(int)(x*f+f/2+cosf(a)*r),Y=(int)(y*f+f/2+sinf(a)*r);if(X<0||Y<0||X>=c->W||Y>=c->H)continue;float zz=c->z[(size_t)Y*c->W+X];if(zz>1e8f)continue;
      V s=v3((X+.5f-c->W*.5f)/c->f*zz,(c->H*.5f-Y-.5f)/c->f*zz,zz);V d=sub(s,q);float l=sqrtf(dot(d,d))+1e-9f;float cs=dot(d,n)/l-.08f;if(cs>0)oc+=cs/(1+(l/p->aor)*(l/p->aor)*1.5f);}
    t[y*w+x]=cl(1-p->ao*oc*2.f/N,0,1);}
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){size_t g=(size_t)(y*f+f/2)*c->W+x*f+f/2;float z=c->z[g],s=0,ws=0;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int X=x+i,Y=y+j;if(X<0||Y<0||X>=w||Y>=h)continue;float zz=c->z[(size_t)(Y*f+f/2)*c->W+X*f+f/2];float k=1/(1+fabsf(zz-z)/(z*.004f+1e-6f));s+=k*t[Y*w+X];ws+=k;}out[y*w+x]=s/ws;}
  free(t);}
// resolve: gl may be NULL (glass layer ctx, same size)
void resolve(const C*c,const C*sh,const C*gl,const P*p,int ss,float*rgb,float*dep){int W=c->W,H=c->H,w=W/ss,h=H/ss;int af=ss*2;int aw=W/af,ah=H/af;float*A=malloc(sizeof(float)*aw*ah);ao_pass(c,p,af,A);
  float*F=malloc(sizeof(float)*3*(size_t)W*H);const float*R=c->R;
  #pragma omp parallel for schedule(dynamic,8)
  for(int yb=0;yb<H/2;yb++)for(int xb=0;xb<W/2;xb++){size_t g0=(size_t)yb*2*W+xb*2;size_t gg[4]={g0,g0+1,g0+W,g0+W+1};int grp=0;V ga=v3(0,0,0),gn=v3(0,0,0);float gz=0;
    if(ss==2){int id0=c->id[g0];grp=c->id[gg[1]]==id0&&c->id[gg[2]]==id0&&c->id[gg[3]]==id0;if(grp&&id0){if(c->mat[id0][8]>0)grp=0;else{V n0=decn(c->n+2*g0);float z0=c->z[g0];for(int k=0;k<4&&grp;k++){V n1=decn(c->n+2*gg[k]);if(dot(n0,n1)<.9985f||fabsf(c->z[gg[k]]-z0)>z0*.004f){grp=0;break;}gn=add(gn,n1);gz+=c->z[gg[k]]*.25f;const uint8_t*a=c->a+4*gg[k];ga=add(ga,v3(powf(a[0]/255.f,2.2f)*.25f,powf(a[1]/255.f,2.2f)*.25f,powf(a[2]/255.f,2.2f)*.25f));}}}}
    PCF=grp?32:14;
    for(int kk=0;kk<(grp?1:4);kk++){size_t g=gg[kk];float xf=grp?xb*2+.5f:xb*2+(kk&1),yf=grp?yb*2+.5f:yb*2+(kk>>1);int x=(int)xf,y=(int)yf;V dv=v3((xf+.5f-W*.5f)/c->f,(H*.5f-yf-.5f)/c->f,1);V dw=v3(R[0]*dv.x+R[3]*dv.y+R[6],R[1]*dv.x+R[4]*dv.y+R[7],R[2]*dv.x+R[5]*dv.y+R[8]);V vd=nrm(dw);float z=(grp&&c->id[g])?gz:c->z[g];V o;
    if(z>1e8f)o=bgcol(p,vd);else{V wp=add(c->e,mul(dw,z));float ax=cl((x+.5f)/af-.5f,0,aw-1.001f),ay=cl((y+.5f)/af-.5f,0,ah-1.001f);int i=(int)ax,j=(int)ay;float fx=ax-i,fy=ay-j;float ao=(A[j*aw+i]*(1-fx)+A[j*aw+i+1]*fx)*(1-fy)+(A[(j+1)*aw+i]*(1-fx)+A[(j+1)*aw+i+1]*fx)*fy;
      const uint8_t*a=c->a+4*g;V al=v3(a[0]/255.f,a[1]/255.f,a[2]/255.f);if(grp)al=ga;else al=v3(powf(al.x,2.2f),powf(al.y,2.2f),powf(al.z,2.2f));o=shade(c,sh,p,wp,grp?nrm(gn):decn(c->n+2*g),al,c->id[g],vd,ao,0);
      float fg=1-expf(-fmaxf(0,z-p->fog0)*p->fogd);o=add(mul(o,1-fg),mul(v3(p->fog[0],p->fog[1],p->fog[2]),fg));}
    if(grp)for(int k=0;k<4;k++){F[3*gg[k]]=o.x;F[3*gg[k]+1]=o.y;F[3*gg[k]+2]=o.z;}else{F[3*g]=o.x;F[3*g+1]=o.y;F[3*g+2]=o.z;}}}
  float*G=F;
  if(gl){G=malloc(sizeof(float)*3*(size_t)W*H);
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t g=(size_t)y*W+x;if(gl->z[g]>1e8f||gl->z[g]>c->z[g]){G[3*g]=F[3*g];G[3*g+1]=F[3*g+1];G[3*g+2]=F[3*g+2];continue;}
    float z=gl->z[g];const float*m=gl->mat[gl->id[g]];V n=decn(gl->n+2*g);V dv=v3((x+.5f-W*.5f)/c->f,(H*.5f-y-.5f)/c->f,1);V dw=v3(R[0]*dv.x+R[3]*dv.y+R[6],R[1]*dv.x+R[4]*dv.y+R[7],R[2]*dv.x+R[5]*dv.y+R[8]);V vd=nrm(dw);if(dot(n,vd)>0)n=mul(n,-1);
    float sx=x,sy=y;V nv=v3(R[0]*n.x+R[1]*n.y+R[2]*n.z,R[3]*n.x+R[4]*n.y+R[5]*n.z,0);
    if(m[16]>0){const float*I=gl->inv[gl->id[g]];/*lens centre in view*/float det=1;(void)det;V wp=add(c->e,mul(dw,z));V op=v3(I[0]*wp.x+I[1]*wp.y+I[2]*wp.z+I[3],I[4]*wp.x+I[5]*wp.y+I[6]*wp.z+I[7],I[8]*wp.x+I[9]*wp.y+I[10]*wp.z+I[11]);
      float r2=op.x*op.x+op.y*op.y+op.z*op.z;float k=1-1/(m[16]*(1+.10f*r2));V off=mul(op,-k); // move toward centre in object space -> world via inverse of I (assume rigid*uniform)
      float s=1/sqrtf(I[0]*I[0]+I[4]*I[4]+I[8]*I[8]);V wo=v3((I[0]*off.x+I[4]*off.y+I[8]*off.z)*s*s,(I[1]*off.x+I[5]*off.y+I[9]*off.z)*s*s,(I[2]*off.x+I[6]*off.y+I[10]*off.z)*s*s);V q=toV(c,add(wp,wo));sx=W*.5f+c->f*q.x/q.z;sy=H*.5f-c->f*q.y/q.z;}
    else{float s=m[15]*c->f/z;sx+=nv.x*s;sy-=nv.y*s;}
    sx=cl(sx,0,W-1.01f);sy=cl(sy,0,H-1.01f);int X=(int)sx,Y=(int)sy;float fx=sx-X,fy=sy-Y;const float*q=F+3*((size_t)Y*W+X);const uint8_t*a=gl->a+4*g;float ndv=cl(-dot(n,vd),0,1);float fr=.04f+.96f*powf(1-ndv,4.f);fr*=m[6];V r=sub(vd,mul(n,2*dot(vd,n)));V e=env(p,r,.02f);
    for(int k=0;k<3;k++){float b=(q[k]*(1-fx)+q[k+3]*fx)*(1-fy)+(q[3*W+k]*(1-fx)+q[3*W+k+3]*fx)*fy;float tt=a[k]/255.f;tt*=tt;float ev=k==0?e.x:k==1?e.y:e.z;G[3*g+k]=b*tt*(1-fr)+ev*fr+m[7]*tt;}}
  }
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){float s[3]={0,0,0},ws=0,zm=1e9f;for(int j=0;j<ss;j++)for(int i=0;i<ss;i++){size_t g=(size_t)(y*ss+j)*W+x*ss+i;const float*q=G+3*g;float l=fmaxf(q[0],fmaxf(q[1],q[2]));float k=1/(1+l*.6f);ws+=k;for(int b=0;b<3;b++)s[b]+=k*q[b];float z=c->z[g];zm=fminf(zm,z);}
    for(int b=0;b<3;b++)rgb[3*(y*w+x)+b]=s[b]/ws*p->expo;dep[y*w+x]=zm;}
  if(G!=F)free(G);free(F);free(A);}
// depth of field: rgb w*h*3, half-res gather, blend by coc. aper: coc px = aper*|z-foc|/z
void dof(int w,int h,float*rgb,const float*dep,float foc,float aper,float maxr){int w2=w/2,h2=h/2;float*q=malloc(sizeof(float)*4*w2*h2),*o=malloc(sizeof(float)*4*w2*h2);
  #define COC(z) cl(aper*((z)-foc)/fminf(fmaxf((z),1e-4f),1e6f),-maxr,maxr)
  #pragma omp parallel for
  for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){float s[3]={0,0,0},zc=1e9f;for(int j=0;j<2;j++)for(int i=0;i<2;i++){size_t g=(size_t)(2*y+j)*w+2*x+i;for(int k=0;k<3;k++)s[k]+=rgb[3*g+k]*.25f;zc=fminf(zc,dep[g]);}float*t=q+4*(y*w2+x);t[0]=s[0];t[1]=s[1];t[2]=s[2];t[3]=COC(zc)*.5f;}
  float mr=maxr*.5f;const int N=(int)cl(mr*mr*.8f,32,220);float*ox=malloc(4*N),*oy=malloc(4*N),*rr=malloc(4*N);for(int k=0;k<N;k++){float a=k*2.39996f,r=mr*sqrtf((k+.5f)/N);ox[k]=cosf(a)*r;oy[k]=sinf(a)*r;rr[k]=r;}
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){const float*c=q+4*(y*w2+x);float cc=c[3],ca=fabsf(cc);float s[3]={c[0],c[1],c[2]},ws=1,near=0;for(int k=0;k<N;k++){int X=(int)(x+ox[k]+.5f),Y=(int)(y+oy[k]+.5f);if(X<0||Y<0||X>=w2||Y>=h2)continue;const float*t=q+4*(Y*w2+X);float tc=t[3],ta=fabsf(tc);if(tc>cc)ta=fminf(ta,fmaxf(ca*1.6f,0));float m=cl(ta-rr[k]+.7f,0,1);if(m<=0)continue;float l=fmaxf(t[0],fmaxf(t[1],t[2]));m*=1+fminf(l*l*.18f,1.2f);s[0]+=t[0]*m;s[1]+=t[1]*m;s[2]+=t[2]*m;ws+=m;if(tc<-1)near+=m;}
    float*u=o+4*(y*w2+x);u[0]=s[0]/ws;u[1]=s[1]/ws;u[2]=s[2]/ws;u[3]=fmaxf(ca,mr*cl(near/N*3.0f,0,1));}
  {float*o2=malloc(sizeof(float)*4*w2*h2);
  #pragma omp parallel for
  for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){const float*c=o+4*(y*w2+x);float r=cl(c[3]*.5f-.6f,0,1);float s[3]={c[0],c[1],c[2]},ws=1;if(r>0)for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int X=x+i,Y=y+j;if((!i&&!j)||X<0||Y<0||X>=w2||Y>=h2)continue;const float*t=o+4*(Y*w2+X);float k=r*cl(t[3]-.6f,0,1);s[0]+=k*t[0];s[1]+=k*t[1];s[2]+=k*t[2];ws+=k;}float*u=o2+4*(y*w2+x);u[0]=s[0]/ws;u[1]=s[1]/ws;u[2]=s[2]/ws;u[3]=c[3];}free(o);o=o2;}
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){float fx=cl(x*.5f-.25f,0,w2-1.01f),fy=cl(y*.5f-.25f,0,h2-1.01f);int X=(int)fx,Y=(int)fy;fx-=X;fy-=Y;float v[4];for(int k=0;k<4;k++){const float*t=o+4*(Y*w2+X)+k;v[k]=(t[0]*(1-fx)+t[4]*fx)*(1-fy)+(t[4*w2]*(1-fx)+t[4*w2+4]*fx)*fy;}
    float m=sst(.35f,1.3f,v[3]);float*g=rgb+3*((size_t)y*w+x);for(int k=0;k<3;k++)g[k]=g[k]*(1-m)+v[k]*m;}
  free(q);free(o);free(ox);free(oy);free(rr);}
// additive soft discs: n x (sx,sy,z,r,cr,cg,cb,soft)
void discs(int w,int h,float*rgb,const float*dep,int n,const float*D){for(int i=0;i<n;i++){const float*d=D+8*i;float r=d[3];int x0=(int)cl(d[0]-r-1,0,w),x1=(int)cl(d[0]+r+2,0,w),y0=(int)cl(d[1]-r-1,0,h),y1=(int)cl(d[1]+r+2,0,h);
  for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){size_t g=(size_t)y*w+x;if(dep[g]<d[2])continue;float q=sqrtf((x-d[0])*(x-d[0])+(y-d[1])*(y-d[1]))/r;if(q>1)continue;float k=d[7]>0?powf(1-q,1+d[7]*2):cl((1-q)*r*.6f,0,1)*(.75f+.25f*q*q);for(int b=0;b<3;b++)rgb[3*g+b]+=d[4+b]*k;}}}
void tonemap(int n,const float*rgb,uint8_t*o,float sat){
  #pragma omp parallel for
  for(int i=0;i<n;i++){float r=rgb[3*i],g=rgb[3*i+1],b=rgb[3*i+2];float l=.25f*r+.6f*g+.15f*b;r=l+(r-l)*sat;g=l+(g-l)*sat;b=l+(b-l)*sat;float c[3]={r,g,b};for(int k=0;k<3;k++){float x=fmaxf(c[k],0);if(x>.55f)x=.55f+.45f*(1-expf(-(x-.55f)/.45f));x=x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f;o[3*i+k]=(uint8_t)cl(x*255+.5f,0,255);}}}

void ink(const C*c,int ss,float wpx,float far0,float*out){int W=c->W,H=c->H,w=W/ss,h=H/ss;
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){float acc=0;for(int j=0;j<ss;j++)for(int i=0;i<ss;i++){int X=x*ss+i,Y=y*ss+j;float nx=(vnoise(v3(X*.011f,Y*.011f,3))-.5f)*3.2f*ss,ny=(vnoise(v3(X*.011f,Y*.011f,9))-.5f)*3.2f*ss;int cx=(int)(X+nx),cy=(int)(Y+ny);float wv=.65f+.7f*vnoise(v3(X*.006f,Y*.006f,17));int r=(int)fmaxf(1,wpx*wv*.5f*ss+.5f);if(cx<r||cy<r||cx>=W-r||cy>=H-r)continue;size_t g=(size_t)cy*W+cx,l=g-r,rr=g+r,u=g-(size_t)r*W,d=g+(size_t)r*W;
    float z=c->z[g],mz=fminf(z,fminf(fminf(c->z[l],c->z[rr]),fminf(c->z[u],c->z[d])));if(mz>1e8f)continue;float iz=1/z,lx=fabsf(1/c->z[l]+1/c->z[rr]-2*iz)*mz,ly=fabsf(1/c->z[u]+1/c->z[d]-2*iz)*mz;float e=sst(.010f,.022f,fmaxf(lx,ly));
    if(z<1e8f&&e<1){V a=decn(c->n+2*l),b=decn(c->n+2*rr),q=decn(c->n+2*u),s=decn(c->n+2*d);float k=1-fminf(dot(a,b),dot(q,s));if(c->z[l]<1e8f&&c->z[rr]<1e8f&&c->z[u]<1e8f&&c->z[d]<1e8f)e=fmaxf(e,.85f*sst(.22f,.42f,k));}
    e*=cl(1.25f-mz/far0,.18f,1);acc+=e;}out[y*w+x]=acc/(ss*ss);}}

// volumetric in-scatter: march each view ray through the shadow map, broken into shafts by a gobo in the light's own plane
void vol(const C*c,const C*sh,int ss,int f,int N,float maxd,float bias,float gs,float gt,float g0,float*out){int W=c->W,H=c->H,s=ss*f,w=W/s,h=H/s;const float*R=c->R;
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){float zm=1e9f;for(int j=0;j<s;j+=2)for(int i=0;i<s;i+=2){float z=c->z[(size_t)(y*s+j)*W+x*s+i];zm=fminf(zm,z);}
    float zz=fminf(zm,maxd);float xf=x*s+s*.5f,yf=y*s+s*.5f;V dv=v3((xf-W*.5f)/c->f,(H*.5f-yf)/c->f,1);V dw=v3(R[0]*dv.x+R[3]*dv.y+R[6],R[1]*dv.x+R[4]*dv.y+R[7],R[2]*dv.x+R[5]*dv.y+R[8]);
    float jit=h01(hsh(x,y,7));float acc=0,st=zz/N;
    for(int k=0;k<N;k++){float d=(k+jit)*st;V wp=add(c->e,mul(dw,d));V q=toV(sh,wp);float sx=sh->W*.5f+sh->f*q.x,sy=sh->H*.5f-sh->f*q.y;int ix=(int)sx,iy=(int)sy;float lit=1;
      if(ix>=0&&iy>=0&&ix<sh->W&&iy<sh->H)lit=sh->z[(size_t)iy*sh->W+ix]>=q.z-bias?1.f:0.f;
      float g=vnoise(v3(q.x*gs,q.y*gs,gt))*.7f+.3f*vnoise(v3(q.x*gs*2.7f,q.y*gs*2.7f,gt+5));lit*=sst(g0,g0+.16f,g);acc+=lit*st;}
    out[y*w+x]=acc;}}

// ---------------- ray tracing: world-space triangles, binned SAH tree, shaded with the same materials
typedef struct{V a,e1,e2;}Tri;
typedef struct{V n[3];float uv[6];uint8_t col[12];int id;}TA;
typedef struct{float lo[3];int l;float hi[3];int n;}Nd;
static Tri*RTt;static TA*RTa;static int RTn,RTcap;static Nd*RTb;static int*RTi;static int RTnb;static V*RTc;
void rt_begin(void){RTn=0;}
void rt_mesh(const C*c,int id,int nv,const float*P,const float*N,const float*UV,const uint8_t*Col,int nt,const int*I,const float*M){
  if(RTn+nt>RTcap){RTcap=(RTn+nt)*3/2+1024;RTt=realloc(RTt,sizeof(Tri)*RTcap);RTa=realloc(RTa,sizeof(TA)*RTcap);RTi=realloc(RTi,4*(size_t)RTcap);RTc=realloc(RTc,sizeof(V)*RTcap);RTb=realloc(RTb,sizeof(Nd)*2*(size_t)RTcap);}
  const float*iv=c->inv[id];int b=RTn;
  #pragma omp parallel for if(nt>4000)
  for(int t=0;t<nt;t++){V q[3];TA*A=RTa+b+t;for(int k=0;k<3;k++){int j=I[3*t+k];const float*p=P+3*j,*n=N+3*j;
      q[k]=v3(M[0]*p[0]+M[1]*p[1]+M[2]*p[2]+M[3],M[4]*p[0]+M[5]*p[1]+M[6]*p[2]+M[7],M[8]*p[0]+M[9]*p[1]+M[10]*p[2]+M[11]);
      A->n[k]=nrm(v3(iv[0]*n[0]+iv[4]*n[1]+iv[8]*n[2],iv[1]*n[0]+iv[5]*n[1]+iv[9]*n[2],iv[2]*n[0]+iv[6]*n[1]+iv[10]*n[2]));
      A->uv[2*k]=UV[2*j];A->uv[2*k+1]=UV[2*j+1];for(int e=0;e<3;e++)A->col[3*k+e]=Col[3*j+e];}
    A->id=id;Tri*T_=RTt+b+t;T_->a=q[0];T_->e1=sub(q[1],q[0]);T_->e2=sub(q[2],q[0]);RTc[b+t]=mul(add(add(q[0],q[1]),q[2]),1/3.f);}
  RTn+=nt;}
static void tb(int t,float*lo,float*hi){Tri*q=RTt+t;V b=add(q->a,q->e1),d=add(q->a,q->e2);float A[3]={q->a.x,q->a.y,q->a.z},B[3]={b.x,b.y,b.z},D[3]={d.x,d.y,d.z};for(int k=0;k<3;k++){lo[k]=fminf(lo[k],fminf(A[k],fminf(B[k],D[k])));hi[k]=fmaxf(hi[k],fmaxf(A[k],fmaxf(B[k],D[k])));}}
static float area(const float*lo,const float*hi){float x=hi[0]-lo[0],y=hi[1]-lo[1],z=hi[2]-lo[2];return x<0?0:x*y+y*z+z*x;}
static void bld(int nd,int s,int e){Nd*o=RTb+nd;for(int k=0;k<3;k++){o->lo[k]=1e30f;o->hi[k]=-1e30f;}float cl0[3]={1e30f,1e30f,1e30f},ch[3]={-1e30f,-1e30f,-1e30f};
  for(int i=s;i<e;i++){tb(RTi[i],o->lo,o->hi);float*q=&RTc[RTi[i]].x;for(int k=0;k<3;k++){cl0[k]=fminf(cl0[k],q[k]);ch[k]=fmaxf(ch[k],q[k]);}}
  int n=e-s;if(n<=4){o->l=s;o->n=n;return;}
  int ax=0;for(int k=1;k<3;k++)if(ch[k]-cl0[k]>ch[ax]-cl0[ax])ax=k;float w=ch[ax]-cl0[ax];int mid=(s+e)/2;
  if(w>1e-7f){enum{B=12};int bn[B]={0};float bl[B][3],bh[B][3];for(int b=0;b<B;b++)for(int k=0;k<3;k++){bl[b][k]=1e30f;bh[b][k]=-1e30f;}float kk=B*.9999f/w;
    for(int i=s;i<e;i++){int b=(int)((( &RTc[RTi[i]].x)[ax]-cl0[ax])*kk);bn[b]++;tb(RTi[i],bl[b],bh[b]);}
    float best=1e30f;int bs=-1;float ra[B];int rn[B];{float l[3]={1e30f,1e30f,1e30f},h[3]={-1e30f,-1e30f,-1e30f};int m=0;for(int b=B-1;b>0;b--){for(int k=0;k<3;k++){l[k]=fminf(l[k],bl[b][k]);h[k]=fmaxf(h[k],bh[b][k]);}m+=bn[b];ra[b]=m?area(l,h):0;rn[b]=m;}}
    {float l[3]={1e30f,1e30f,1e30f},h[3]={-1e30f,-1e30f,-1e30f};int m=0;for(int b=0;b<B-1;b++){for(int k=0;k<3;k++){l[k]=fminf(l[k],bl[b][k]);h[k]=fmaxf(h[k],bh[b][k]);}m+=bn[b];if(!m||!rn[b+1])continue;float co=area(l,h)*m+ra[b+1]*rn[b+1];if(co<best){best=co;bs=b;}}}
    if(bs>=0){int i=s,j=e-1;while(i<=j){int b=(int)(((&RTc[RTi[i]].x)[ax]-cl0[ax])*kk);if(b<=bs)i++;else{int t=RTi[i];RTi[i]=RTi[j];RTi[j]=t;j--;}}if(i>s&&i<e)mid=i;}}
  int L;
  #pragma omp atomic capture
  {L=RTnb;RTnb+=2;}
  o->l=L;o->n=0;
  if(n>6000){
    #pragma omp task
    bld(L,s,mid);
    bld(L+1,mid,e);
    #pragma omp taskwait
  }else{bld(L,s,mid);bld(L+1,mid,e);}}
int rt_build(void){for(int i=0;i<RTn;i++)RTi[i]=i;RTnb=1;if(!RTn)return 0;
  #pragma omp parallel
  #pragma omp single
  bld(0,0,RTn);
  return RTn;}
static inline float bx_(const Nd*n,V o,V id,float tm){float a=(n->lo[0]-o.x)*id.x,b=(n->hi[0]-o.x)*id.x,t0=fminf(a,b),t1=fmaxf(a,b);a=(n->lo[1]-o.y)*id.y;b=(n->hi[1]-o.y)*id.y;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b));a=(n->lo[2]-o.z)*id.z;b=(n->hi[2]-o.z)*id.z;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b));return (t1>=fmaxf(t0,0)&&t0<tm)?t0:1e30f;}
static int hit(V o,V d,float tm,float*ot,float*ou,float*ov){if(RTn<1)return -1;V id=v3(1/(fabsf(d.x)<1e-9f?1e-9f:d.x),1/(fabsf(d.y)<1e-9f?1e-9f:d.y),1/(fabsf(d.z)<1e-9f?1e-9f:d.z));int st[64],sp=0,best=-1;st[sp++]=0;
  while(sp){const Nd*n=RTb+st[--sp];if(bx_(n,o,id,tm)>1e29f)continue;
    if(n->n){for(int i=n->l;i<n->l+n->n;i++){const Tri*t=RTt+RTi[i];V p=cross(d,t->e2);float dt=dot(t->e1,p);if(fabsf(dt)<1e-12f)continue;float iv=1/dt;V s=sub(o,t->a);float u=dot(s,p)*iv;if(u<0||u>1)continue;V q=cross(s,t->e1);float v=dot(d,q)*iv;if(v<0||u+v>1)continue;float z=dot(t->e2,q)*iv;if(z>1e-3f&&z<tm){tm=z;best=RTi[i];*ou=u;*ov=v;}}}
    else{float a=bx_(RTb+n->l,o,id,tm),b=bx_(RTb+n->l+1,o,id,tm);if(sp>60)continue;if(a<b){if(b<1e29f)st[sp++]=n->l+1;if(a<1e29f)st[sp++]=n->l;}else{if(a<1e29f)st[sp++]=n->l;if(b<1e29f)st[sp++]=n->l+1;}}}
  *ot=tm;return best;}
static V look(const C*c,const C*sh,const P*p,V o,V d,float tm,float z0,float lod,int bounce,float*tt){float t,u,v;int k=hit(o,d,tm,&t,&u,&v);*tt=k<0?1e9f:t;if(k<0){V b=bgcol(p,d);if(bounce>0){float s=sst(-.05f,.55f,d.y)*.55f+.9f*sst(.70f,.80f,d.y+.25f*d.x)*(1-sst(.90f,.95f,d.y+.25f*d.x))+.55f*sst(.80f,.86f,fabsf(d.x))*sst(-.3f,.2f,d.y);b=add(b,mul(v3(.35f+p->sky[0],.35f+p->sky[1],.38f+p->sky[2]),s));}return b;}
  const TA*a=RTa+k;const float*m=c->mat[a->id];float w=1-u-v;V n;
  if(m[17]>.5f)n=nrm(cross(RTt[k].e1,RTt[k].e2));else n=nrm(add(add(mul(a->n[0],w),mul(a->n[1],u)),mul(a->n[2],v)));
  if(dot(n,d)>0)n=mul(n,-1);
  float al[4]={1,1,1,1};int ti=(int)m[3];if(ti>=0)samp(&T[ti],(a->uv[0]*w+a->uv[2]*u+a->uv[4]*v)*m[14],(a->uv[1]*w+a->uv[3]*u+a->uv[5]*v)*m[14],lod,al);
  float q[3];for(int e=0;e<3;e++){float x=(a->col[e]*w+a->col[3+e]*u+a->col[6+e]*v)*al[e]*m[e]/255.f;q[e]=powf(cl(x,0,1),2.2f);}
  V wp=add(o,mul(d,t));int op=PCF;PCF=5;V r=shade(c,sh,p,wp,n,v3(q[0],q[1],q[2]),a->id,d,1,0);PCF=op;
  if(bounce>0&&m[4]>.3f){V rd=sub(d,mul(n,2*dot(d,n)));float t2;V r2=look(c,sh,p,add(wp,mul(n,.02f)),rd,tm,z0+t,lod+1,bounce-1,&t2);r=add(mul(r,.14f),mul(had(r2,v3(.3f+.7f*q[0],.3f+.7f*q[1],.3f+.7f*q[2])),.86f));}
  float fg=1-expf(-fmaxf(0,z0+t-p->fog0)*p->fogd);return add(mul(r,1-fg),mul(v3(p->fog[0],p->fog[1],p->fog[2]),fg));}
// mirror-like materials: one traced ray per covered sub-sample, one more bounce between metals
void rt_refl(const C*c,const C*sh,const P*p,int ss,float k,float y0,float*rgb){int W=c->W,H=c->H,w=W/ss,h=H/ss;const float*R=c->R;
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){V acc=v3(0,0,0);float ws=0,mu=1;int hf=0;if(ss==2){size_t g=(size_t)(y*2)*W+x*2;int q=c->id[g];hf=q&&c->id[g+1]==q&&c->id[g+W]==q&&c->id[g+W+1]==q;if(hf)mu=2;}for(int j=0;j<ss;j++)for(int i=0;i<ss;i++){if(hf&&i!=j)continue;size_t g=(size_t)(y*ss+j)*W+x*ss+i;int id=c->id[g];if(!id||c->z[g]>1e8f)continue;const float*m=c->mat[id];float met=m[4],sp=m[6],ro=m[5];if(!(met>.3f||(sp>.55f&&ro<.42f)))continue;
      float X=x*ss+i+.5f,Y=y*ss+j+.5f;V dv=v3((X-W*.5f)/c->f,(H*.5f-Y)/c->f,1);V dw=v3(R[0]*dv.x+R[3]*dv.y+R[6],R[1]*dv.x+R[4]*dv.y+R[7],R[2]*dv.x+R[5]*dv.y+R[8]);V vd=nrm(dw);V n=decn(c->n+2*g);if(dot(n,vd)>0)n=mul(n,-1);
      V wp=add(c->e,mul(dw,c->z[g]));if(y0>-1e8f&&n.y>.85f&&fabsf(wp.y-y0)<.03f+c->z[g]*.0025f)continue;V rd=sub(vd,mul(n,2*dot(vd,n)));
      if(ro>.24f){uint32_t hh=hsh(x*2+i,y*2+j,3);float a=h01(hh)*6.283f,r=ro*ro*.45f*sqrtf(h01(hh*2654435761u));V t1=nrm(cross(rd,fabsf(rd.y)<.9f?v3(0,1,0):v3(1,0,0))),t2=cross(rd,t1);rd=nrm(add(rd,add(mul(t1,cosf(a)*r),mul(t2,sinf(a)*r))));if(dot(rd,n)<.01f)rd=nrm(add(rd,mul(n,.05f-dot(rd,n))));}
      float t;V r=look(c,sh,p,add(wp,mul(n,.015f+c->z[g]*.0006f)),rd,400,c->z[g],1.5f+ro*4,3,&t);
      float nv=cl(-dot(n,vd),0,1),fr=powf(1-nv,5);float wg=met>.3f?k*(.90f+.08f*fr)*sst(.2f,.75f,met):k*(.10f+.75f*fr)*sp*(1-ro);
      const uint8_t*a=c->a+4*g;V al=v3(powf(a[0]/255.f,2.2f),powf(a[1]/255.f,2.2f),powf(a[2]/255.f,2.2f));V tn=met>.3f?v3(.25f+.85f*al.x,.25f+.85f*al.y,.25f+.85f*al.z):v3(1,1,1);
      r=had(r,tn);float l=fmaxf(r.x,fmaxf(r.y,r.z));if(l>1.6f)r=mul(r,1.6f/l);acc=add(acc,mul(r,wg*mu));ws+=wg*mu;}
    if(ws>0){float q=1.f/(ss*ss);float*o=rgb+3*((size_t)y*w+x);ws*=q;o[0]=o[0]*(1-ws)+acc.x*q*p->expo;o[1]=o[1]*(1-ws)+acc.y*q*p->expo;o[2]=o[2]*(1-ws)+acc.z*q*p->expo;}}}
// one bounce of colour from neighbouring surfaces plus traced occlusion, gathered at 1/f and joined back by depth and normal
void rt_gi(const C*c,const C*sh,const P*p,int ss,int f,int N,float maxd,float k,float ko,float*rgb){int W=c->W,H=c->H,s=ss*f,w=W/s,h=H/s;const float*R=c->R;float*g0=malloc(16*(size_t)w*h),*g1=malloc(16*(size_t)w*h);
  #define GP(x,y) ((size_t)((y)*s+s/2)*W+(x)*s+s/2)
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){float*o=g0+4*((size_t)y*w+x);o[0]=o[1]=o[2]=0;o[3]=0;size_t g=GP(x,y);if(!c->id[g]||c->z[g]>90)continue;float X=x*s+s/2+.5f,Y=y*s+s/2+.5f;V dv=v3((X-W*.5f)/c->f,(H*.5f-Y)/c->f,1);V dw=v3(R[0]*dv.x+R[3]*dv.y+R[6],R[1]*dv.x+R[4]*dv.y+R[7],R[2]*dv.x+R[5]*dv.y+R[8]);V n=decn(c->n+2*g);if(dot(n,dw)>0)n=mul(n,-1);V wp=add(add(c->e,mul(dw,c->z[g])),mul(n,.03f));
    V t1=nrm(cross(n,fabsf(n.y)<.9f?v3(0,1,0):v3(1,0,0))),t2=cross(n,t1);float a0=h01(hsh(x,y,11))*6.283f;float oc=0;V ac=v3(0,0,0);
    for(int i=0;i<N;i++){float r2=(i+.5f)/N,a=a0+i*2.39996f,r=sqrtf(r2),z=sqrtf(1-r2);V d=add(add(mul(t1,cosf(a)*r),mul(t2,sinf(a)*r)),mul(n,z));float t;V q=look(c,sh,p,wp,d,maxd,0,4,0,&t);if(t<maxd){float at=1-t/maxd;float l=fmaxf(q.x,fmaxf(q.y,q.z));if(l>1.5f)q=mul(q,1.5f/l);ac=add(ac,mul(q,at));oc+=at*at;}}
    o[0]=ac.x/N;o[1]=ac.y/N;o[2]=ac.z/N;o[3]=oc/N;}
  for(int pass=0;pass<2;pass++){int st=pass?2:1;
    #pragma omp parallel for
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){size_t g=GP(x,y);float z=c->z[g];V n=decn(c->n+2*g);float a[4]={0,0,0,0},ws=0;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int X=x+i*st,Y=y+j*st;if(X<0||Y<0||X>=w||Y>=h)continue;size_t q=GP(X,Y);float kk=1/(1+fabsf(c->z[q]-z)/(z*.02f+1e-5f))*powf(cl(dot(n,decn(c->n+2*q)),0,1),6)+1e-5f;const float*t=g0+4*((size_t)Y*w+X);for(int b=0;b<4;b++)a[b]+=kk*t[b];ws+=kk;}for(int b=0;b<4;b++)g1[4*((size_t)y*w+x)+b]=a[b]/ws;}
    float*t=g0;g0=g1;g1=t;}
  int ow=W/ss,oh=H/ss;
  #pragma omp parallel for
  for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){size_t g=(size_t)(y*ss)*W+x*ss;if(!c->id[g]||c->z[g]>1e8f)continue;const float*m=c->mat[c->id[g]];if(m[7]>1.f)continue;float z=c->z[g];V n=decn(c->n+2*g);float fx=(x+.5f)/f-.5f,fy=(y+.5f)/f-.5f;int X0=(int)floorf(fx),Y0=(int)floorf(fy);float a[4]={0,0,0,0},ws=0;
    for(int j=0;j<2;j++)for(int i=0;i<2;i++){int X=X0+i<0?0:X0+i>=w?w-1:X0+i,Y=Y0+j<0?0:Y0+j>=h?h-1:Y0+j;size_t q=GP(X,Y);float bw=(i?fx-X0:1-fx+X0)*(j?fy-Y0:1-fy+Y0)+.02f;float kk=bw*(1/(1+fabsf(c->z[q]-z)/(z*.02f+1e-5f))*powf(cl(dot(n,decn(c->n+2*q)),0,1),4)+1e-4f);const float*t=g0+4*((size_t)Y*w+X);for(int b=0;b<4;b++)a[b]+=kk*t[b];ws+=kk;}
    const uint8_t*al=c->a+4*g;float*o=rgb+3*((size_t)y*ow+x);float oc=1-ko*cl(a[3]/ws*1.6f,0,1);for(int b=0;b<3;b++)o[b]=o[b]*oc+a[b]/ws*k*(.06f+powf(al[b]/255.f,2.2f))*p->expo;}
  free(g0);free(g1);}

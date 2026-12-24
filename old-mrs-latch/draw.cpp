// The fast drawing program, made from rt.cpp on December 23, 2026. Same objects, same light, same 25 and 16 tries a dot. Why it is faster: SPEED.md
// It draws the scenes whose names start with "f" (episodes 2 to 6 as repaired, and everything new). Add new objects and scenes here, not in rt.cpp.
// Needs a processor with AVX-512. build.sh checks that and leaves rt.cpp in charge if it is missing.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <thread>
#include <atomic>
#include <cstring>
#include <algorithm>
#include <functional>
#include <memory>
#include <mutex>
#include <map>
#include <chrono>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#include <immintrin.h>
using namespace std;
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V norm(V a){return a*(1.f/len(a));}
static inline float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline V mixv(V a,V b,float t){return a+(b-a)*t;}
static inline float sstep(float a,float b,float x){x=clampf((x-a)/(b-a),0,1);return x*x*(3-2*x);}
struct Rng{uint64_t s;float f(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>40)*(1.f/16777216.f);}};
static float hash3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
// the same speckle as before, all eight corners of a cell at once
static float noise(V p){float X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float fx=p.x-X,fy=p.y-Y,fz=p.z-Z;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 const uint32_t A=374761393u,B=668265263u,C=2147483647u;static const __m256i of=_mm256_setr_epi32(0,A,B,A+B,C,A+C,B+C,A+B+C);
 __m256i h=_mm256_add_epi32(_mm256_set1_epi32((int)((uint32_t)(int)X*A+(uint32_t)(int)Y*B+(uint32_t)(int)Z*C)),of);h=_mm256_mullo_epi32(_mm256_xor_si256(h,_mm256_srli_epi32(h,13)),_mm256_set1_epi32(1274126177));h=_mm256_and_si256(_mm256_xor_si256(h,_mm256_srli_epi32(h,16)),_mm256_set1_epi32(0xffffff));
 __m256 f=_mm256_cvtepi32_ps(h);__m128 a=_mm256_castps256_ps128(f),b=_mm256_extractf128_ps(f,1);a=_mm_fmadd_ps(_mm_sub_ps(b,a),_mm_set1_ps(fz),a);__m128 c=_mm_movehl_ps(a,a);a=_mm_fmadd_ps(_mm_sub_ps(c,a),_mm_set1_ps(fy),a);float u=_mm_cvtss_f32(a),v=_mm_cvtss_f32(_mm_movehdup_ps(a));return (u+(v-u)*fx)*(1.f/16777216.f);}
static float fbm(V p,int o){float a=.5,s=0;for(int i=0;i<o;i++){s+=a*noise(p);p=p*2.03f+V{1.7,9.2,3.1};a*=.5;}return s;}
struct Tex{int w=0,h=0,c=0;const uint8_t*d=nullptr;string name;
 bool load(const char*f){struct K{int w,h,c;vector<uint8_t>d;};static map<string,K> kept;static mutex mu;lock_guard<mutex> g(mu);auto it=kept.find(f);if(it==kept.end()){FILE*fp=fopen(f,"rb");if(!fp){fprintf(stderr,"no %s\n",f);return false;}K k;int hd[3];if(fread(hd,4,3,fp)!=3){fclose(fp);return false;}k.w=hd[0];k.h=hd[1];k.c=hd[2];k.d.resize((size_t)k.w*k.h*k.c);size_t n=fread(k.d.data(),1,k.d.size(),fp);fclose(fp);if(n!=k.d.size())return false;it=kept.emplace(f,std::move(k)).first;}K&k=it->second;w=k.w;h=k.h;c=k.c;d=k.d.data();name=f;return true;}
 float s(float u,float v,int ch)const{if(!w)return 0;float x=u*w-.5f,y=v*h-.5f;if(x<-1||y<-1||x>w||y>h)return 0;int xi=floorf(x),yi=floorf(y);float fx=x-xi,fy=y-yi;
  auto g=[&](int a,int b){a=a<0?0:a>=w?w-1:a;b=b<0?0:b>=h?h-1:b;return d[((size_t)b*w+a)*c+ch]/255.f;};
  return mixf(mixf(g(xi,yi),g(xi+1,yi),fx),mixf(g(xi,yi+1),g(xi+1,yi+1),fx),fy);}};
struct Card{float z,x0,x1,y0,y1;Tex m;};
struct Look{V Lp_{-1.7f,2.35f,9.6f},Lc_{1,1,1},wallCol_{.8f,.1f,.1f},tabCol_{.8f,.1f,.1f},inkCol_{1,.93f,.82f},coneT_{0,2.4f,-1};float wallZ_=-2.6f;vector<Card> cards_;V cam{0,4.9f,17},tgt{0,2.03f,-1};float fov=29.5f,focZ=.1f,ap=.05f;};
static thread_local Look*lk;
#define cards (lk->cards_)
#define Lp (lk->Lp_)
#define Lc (lk->Lc_)
#define wallCol (lk->wallCol_)
#define tabCol (lk->tabCol_)
#define inkCol (lk->inkCol_)
#define coneT (lk->coneT_)
#define wallZ (lk->wallZ_)
static float Lr=.11f;static float cone0=.805f,cone1=.992f;
static bool HQ=false; // episode 6 on: painted surface maps, a tighter pool of lamplight, light that rakes over the plaster
static float coneF(V p){if(HQ){V a=norm(coneT+V{Lp.x*.32f,-.10f,0}-Lp),b=norm(p-Lp);float k=min(1.f,len(p-Lp)/9.7f);return (.135f+.865f*powf(clampf((dot(a,b)-.872f)/(.9945f-.872f),1e-4f,1.f),.92f))*k*k*k*1.06f;}V a=norm(coneT-Lp),b=norm(p-Lp);float D=len(p-Lp);float k=min(1.f,D/9.7f);return (.16f+.84f*powf(clampf((dot(a,b)-cone0)/(cone1-cone0),1e-4f,1.f),.80f))*k*k*k;}
static float cardVis(V p,V l){float v=1;for(auto&c:cards){if(p.z<c.z-1e-3f&&l.z>c.z){float t=(c.z-p.z)/(l.z-p.z);float x=p.x+(l.x-p.x)*t,y=p.y+(l.y-p.y)*t;float u=(x-c.x0)/(c.x1-c.x0),w=(c.y1-y)/(c.y1-c.y0);if(u>0&&u<1&&w>0&&w<1)v*=1-c.m.s(u,w,0);}}return v;}
// ---------- sdf helpers
static inline float box(V p,V b,float r){V q{fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r};V m{max(q.x,0.f),max(q.y,0.f),max(q.z,0.f)};return len(m)+min(max(q.x,max(q.y,q.z)),0.f)-r;}
static inline float smin(float a,float b,float k){float h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static float capsule(V p,V a,V b,float r){V pa=p-a,ba=b-a;float h=clampf(dot(pa,ba)/dot(ba,ba),0,1);return len(pa-ba*h)-r;}
static float d2(V a){return dot(a,a);}
static float udTri(V p,V a,V b,V c){V ba=b-a,pa=p-a,cb=c-b,pb=p-b,ac=a-c,pc=p-c;V n=cross(ba,ac);
 auto sg=[](float x){return x<0?-1.f:1.f;};
 if(sg(dot(cross(ba,n),pa))+sg(dot(cross(cb,n),pb))+sg(dot(cross(ac,n),pc))<2.f)
  return sqrtf(min(min(d2(ba*clampf(dot(ba,pa)/d2(ba),0,1)-pa),d2(cb*clampf(dot(cb,pb)/d2(cb),0,1)-pb)),d2(ac*clampf(dot(ac,pc)/d2(ac),0,1)-pc)));
 return fabsf(dot(n,pa))/sqrtf(d2(n));}
struct Mat{V alb{.8,.8,.8};float rough=1,metal=0,spec=0;};
struct Obj{int type;V pos;float ry=0,rz=0;V bmin,bmax;bool liar=false;float a=0,b=0,c=0,scale=1;V col{.5,.5,.5};Tex tex;float cy=1,sy=0,cz=1,sz=0;float step=1;int seed=0;float reach=1.1f;float rx=0,cx=1,sx=0,ox=0,th=.012f,leg=0;Tex tex2;const uint8_t*g=nullptr;const float*gc=nullptr;float is_=1;int gn[3]={0,0,0};float gi=0,gm=0; // rx: tipped forward (+) or back (-) on its lower edge. ox: moves the hinge
 V toL(V p)const{p=p-pos;return dirL(p)*(1/scale);}
 V dirL(V p)const{V q{cy*p.x-sy*p.z,p.y,sy*p.x+cy*p.z};V r{cz*q.x+sz*q.y,-sz*q.x+cz*q.y,q.z};return V{r.x,cx*r.y+sx*r.z,-sx*r.y+cx*r.z};}
 V dirW(V r)const{V q{r.x,cx*r.y-sx*r.z,sx*r.y+cx*r.z};V p{cz*q.x-sz*q.y,sz*q.x+cz*q.y,q.z};return V{cy*p.x+sy*p.z,p.y,-sy*p.x+cy*p.z};}
 void prep(){cy=cosf(ry);sy=sinf(ry);cz=cosf(rz);sz=sinf(rz);cx=cosf(rx);sx=sinf(rx);}
};
struct alignas(64) Box16{float a[3][16],b[3][16];};
struct Things{vector<Obj> objs_;vector<Box16> box16_;uint64_t real=0;vector<V> lo,hi;vector<uint64_t> sig;};
static thread_local Things*st_;
#define objs (st_->objs_)
#define box16 (st_->box16_)
static uint64_t sigOf(const Obj&o){uint64_t h=1469598103934665603ull;auto f=[&](const void*p,size_t n){const uint8_t*b=(const uint8_t*)p;for(size_t i=0;i<n;i++){h^=b[i];h*=1099511628211ull;}};auto v=[&](V a){f(&a.x,4);f(&a.y,4);f(&a.z,4);};int q[3]={o.type,o.seed,(int)o.liar};f(q,12);v(o.pos);v(o.bmin);v(o.bmax);v(o.col);const float r[14]={o.ry,o.rz,o.rx,o.a,o.b,o.c,o.scale,o.cy,o.step,o.reach,o.ox,o.th,o.leg,o.sy};f(r,sizeof r);f(o.tex.name.data(),o.tex.name.size());f("|",1);f(o.tex2.name.data(),o.tex2.name.size());return h;}
static uint64_t shapeOf(const Obj&o){Obj p=o;p.pos={0,0,0};p.liar=false;p.reach=0;p.scale=1;p.ry=p.rz=p.rx=p.cy=p.sy=0;return sigOf(p);} // the same thing standing somewhere else can share its air map
static vector<V> rockN;static vector<float> rockD;
static float bookPart(const Obj&o,V p,int&part){float w=o.a,h=o.b,t=o.c;p.y-=h/2;float tc=.032f,ov=.035f;{float bx=p.x/(w*.5f),by=p.y/(h*.5f);float side=p.z>0?1.f:-1.f;p.z-=side*.010f*(bx*bx-.35f);p.z-=side*.006f*(noise(V{p.x*2.4f,p.y*2.4f,o.pos.x*7})-.5f);float cx=fabsf(bx),cy=fabsf(by);float k=sstep(.86f,1.f,cx)*sstep(.90f,1.f,cy);p.z+=side*k*.016f;p.x*=1+k*.010f;p.y*=1+k*.007f;}
 float az=fabsf(p.z);
 float boards=box({p.x,p.y,az-(t/2-tc/2)},{w/2,h/2,tc/2},.0125f);
 float gx=p.x+w/2-.085f;float gr=sqrtf(gx*gx+(az-t/2-.012f)*(az-t/2-.012f))-.03f;boards=smax(boards,-gr,.012f);
 float ex=(p.x+w/2-.01f)/.085f,ez=p.z/(t/2-.002f);float el=(sqrtf(ex*ex+ez*ez)-1)*.085f;float sp=max(max(el,p.x+w/2-.03f),fabsf(p.y)-h/2+.004f);
 float cover=smin(boards,sp,.012f);
 float fx=p.x-(w/2-ov);float pg=box({p.x-.0f,p.y,p.z},{w/2-ov,h/2-ov,t/2-tc+.002f},.003f);
 float cr=t*.95f;float cc=sqrtf((fx-cr*.86f)*(fx-cr*.86f)+p.z*p.z)-cr;pg=max(pg,-cc);
 if(cover<pg){part=1;return cover;}part=2;return pg;}
static float keyD(V p){ // axis x, lies flat in xz
 auto ring=[&](float cx,float cz,float R,float t){float l=sqrtf((p.x-cx)*(p.x-cx)+(p.z-cz)*(p.z-cz))-R;return sqrtf(l*l+p.y*p.y)-t;};
 float d=ring(-.085f,0,.066f,.0215f);d=smin(d,ring(.045f,.078f,.060f,.0205f),.018f);d=smin(d,ring(.045f,-.078f,.060f,.0205f),.018f);
 d=smin(d,capsule(p,{.02f,0,0},{.70f,0,0},.0255f),.024f);
 for(float x:{.150f,.192f,.625f}){float r=sqrtf(p.y*p.y+p.z*p.z)-.026f;float q=p.x-x;d=smin(d,sqrtf(r*r+q*q)-.0150f,.008f);}
 float bit=box({p.x-.545f,p.y,p.z-.095f},{.064f,.0145f,.080f},.004f);
 bit=max(bit,-box({p.x-.545f,p.y,p.z-.180f},{.013f,.05f,.055f},.002f));
 bit=max(bit,-box({p.x-.592f,p.y,p.z-.085f},{.030f,.05f,.010f},.002f));
 bit=max(bit,-box({p.x-.498f,p.y,p.z-.110f},{.030f,.05f,.010f},.002f));
 return min(d,bit);}
static float rockSdf(V p){float d=-1e9;for(size_t i=0;i<rockN.size();i++)d=smax(d,dot(p,rockN[i])-rockD[i],.035f);
 if(d>.17f)return d-.115f;
 float n=fbm(p*3.1f+V{4,1,7},4)-.47f;float r=fabsf(noise(p*7.f)-.5f);V col{p.x*9.f,p.y*1.3f,p.z*9.f};float cl=noise(col)-.5f;float k=atan2f(p.z,p.x)*3.6f+1.4f*noise(p*1.6f);float fl=fabsf(k-floorf(k)-.5f);float f2=fbm(p*17.f,3)-.45f;
 return d-n*.15f+r*.030f-cl*.05f+sstep(.5f,.30f,fl)*-.021f-f2*.030f;}
static V boatV[12];
static float boatD(V p){float d=1e9;auto T=[&](V a,V b,V c){d=min(d,udTri(p,a,b,c));};
 for(int s=-1;s<=1;s+=2){float z=s;V tl{-.78f,.46f,0},tr{.78f,.46f,0},kl{-.36f,0,.05f*z},kr{.36f,0,.05f*z},m{0,.30f,.21f*z};
  T(tl,kl,m);T(kl,kr,m);T(kr,tr,m);
  V a{-.31f,.12f,.03f*z},b{.31f,.12f,.03f*z},c{0,.74f,.012f*z};T(a,b,c);}
 return d-.0065f;}
static float jarD(V p,int&part){float r=sqrtf(p.x*p.x+p.z*p.z);float R=.30f+.035f*sinf(p.y*2.6f+.4f);float o=max(r-R,fabsf(p.y-.36f)-.36f);float in=max(r-R+.035f,-(p.y-.05f));float d=smax(o,-in,.02f);part=1;
 float lip=sqrtf((r-R+.012f)*(r-R+.012f)+(p.y-.71f)*(p.y-.71f))-.026f;d=min(d,lip);
 struct B{V a,b;float r;};static const B bs[3]={{{.05f,.08f,0},{.30f,1.42f,-.06f},.020f},{{-.06f,.08f,.03f},{-.24f,1.22f,.02f},.024f},{{0,.08f,-.05f},{.02f,1.62f,.05f},.017f}};
 for(auto&b:bs){V ax=norm(b.b-b.a);float L=len(b.b-b.a);float t=dot(p-b.a,ax);float rr=len(p-b.a-ax*clampf(t,0,L));float hd=max(rr-b.r*(1.15f-.45f*fabsf(t/L-.45f)),max(-t,t-L));if(hd<d){d=hd;part=2;}
  float fe=max(rr-b.r*.98f,max(L-t-.02f,t-L-.16f));V pp=p-b.a-ax*t;float r2=len(pp);fe=max(r2-b.r*1.02f,max(L-.01f-t,t-L-.15f));if(fe<d){d=fe;part=3;}
  float u=(t-L-.15f)/.2f;float br=max(r2-b.r*1.25f*sqrtf(max(0.f,1-u*u*u)),max(-u*.2f,(u-1)*.2f))*.7f;if(br<d){d=br;part=4;}}
 return d;}
static float pbox(V p,int&part){float d=box({p.x,p.y-.155f,p.z},{.88f,.155f,.50f},.018f);part=1;
 float seam=max(fabsf(p.y-.31f)-.007f,box({p.x,p.y-.3f,p.z},{.9f,.05f,.52f},.0f));if(fabsf(p.y-.312f)<.02f)d=max(d,.006f-fabsf(p.y-.312f));
 float lid=box({p.x,p.y-.378f,p.z},{.90f,.062f,.52f},.018f);if(lid<d){d=lid;part=1;}(void)seam;
 float cl=box({p.x,p.y-.315f,p.z-.525f},{.085f,.060f,.012f},.006f);float kn=len(V{p.x,p.y-.300f,p.z-.545f})-.024f;cl=min(cl,kn);
 {float ax=fabsf(p.x),az=fabsf(p.z);float sh1=box({p.x,p.y-.155f,p.z},{.886f,.161f,.506f},.020f),sh2=box({p.x,p.y-.378f,p.z},{.906f,.068f,.526f},.020f);
  auto cap=[&](float cx,float cy,float cz){V q{ax-cx,fabsf(p.y-cy),az-cz};float a=box(q,{.115f,.095f,.115f},.012f);return a;};
  float c1=max(sh1,cap(.90f,.0f,.52f)),c2=max(sh2,cap(.92f,.45f,.54f));cl=min(cl,min(c1,c2));
  for(float x:{-.835f,.835f}){float rv=len(V{p.x-x,p.y-.055f,p.z-.508f})-.0115f,rw=len(V{p.x-x*1.02f,p.y-.395f,p.z-.528f})-.0115f;cl=min(cl,min(rv,rw));}}
 if(cl<d){d=cl;part=2;}
 {V A{-.52f,.462f,.10f},B{.50f,.462f,-.12f};V ax=norm(B-A);float Lh=len(B-A);V q=p-A;float t=dot(q,ax);float rr=len(q-ax*clampf(t,0,Lh));float h=rr-.021f*(1.15f-.5f*fabsf(t/Lh-.6f));if(h<d){d=h;part=3;}
  float r2=len(q-ax*t);float fe=max(r2-.0225f,max(-t-.15f,t-.01f));if(fe<d){d=fe;part=2;}float u=(-t-.14f)/.20f;float br=max(r2-.029f*sqrtf(max(0.f,1-u*u*u)),max(-u*.2f,(u-1)*.2f))*.7f;if(br<d){d=br;part=4;}}
 return d;}
static inline V lean(V p,float a){float c=cosf(a),s=sinf(a);return V{p.x,p.y*c-p.z*s,p.y*s+p.z*c};}
static float letterD(const Obj&o,V q,int&part){V p=lean(q,.17f);float w=o.a,h=o.b;p.y-=h/2;float bx=p.x/(w/2),by=p.y/(h/2);
 p.z+=.020f*bx*bx+.010f*(noise(V{p.x*1.6f,p.y*1.6f,3})-.5f)-.012f*(1-bx*bx)*(1-by*by);float top=h/2;part=1;
 float d=box({p.x,p.y,p.z},{w/2,h/2,.016f},.010f);
 if(o.c>.5f){float cut=top-.035f-.050f*noise(V{p.x*7.f,1,1})-.016f*noise(V{p.x*41.f,2,2});d=max(d,p.y-cut);
  float s=box({p.x-.05f,p.y-.36f-.05f*bx,p.z+.006f+.05f*max(0.f,p.y-top)*max(0.f,p.y-top)*2.f},{w/2-.13f,h/2-.02f,.0045f},.003f);if(s<d){d=s;part=2;}}
 return d*.85f;}
static float inkD(V p,int&part){float r=sqrtf(p.x*p.x+p.z*p.z);part=1;
 auto cyl=[&](float R,float y0,float y1,float rd){float dx=r-R+rd,dy=max(y0-p.y,p.y-y1)+rd;return min(max(dx,dy),0.f)+sqrtf(max(dx,0.f)*max(dx,0.f)+max(dy,0.f)*max(dy,0.f))-rd;};
 float d=smin(cyl(.36f+.010f*sinf(p.y*9.f),0,.40f,.075f),cyl(.150f,.30f,.560f,.02f),.075f);float lp=sqrtf((r-.152f)*(r-.152f)+(p.y-.565f)*(p.y-.565f))-.034f;d=smin(d,lp,.02f);
 d=max(d,-max(r-.112f,.40f-p.y));float ik=max(r-.114f,fabsf(p.y-.47f)-.02f);if(ik<d){d=ik;part=2;}
 V A{-.07f,.42f,.0f},B{.66f,2.10f,-.10f};V ax=norm(B-A);float L=len(B-A);V n=norm(V{ax.y,-ax.x,0});V q=p-A;float t=clampf(dot(q,ax)/L,0,1);float bend=-.17f*4*t*(1-t)*(.55f+.45f*t);V c=A+ax*(t*L)+n*bend;V e=p-c;float u=dot(e,n);float along=dot(q,ax);
 float sh=len(e)-.0165f*(1.15f-.80f*t);sh=max(sh,max(-along,along-L));if(sh<d){d=sh;part=3;}
 float k=(t-.27f)/.73f;if(k>0){float pr=powf(sinf(3.14159f*powf(k,.62f)),.75f);float nt=noise(V{t*34.f-fabsf(u)*9.f,u>0?1.f:7.f,2});float gap=sstep(.80f,.90f,nt)*.45f;float wr=.150f*pr*(1-gap),wl=.092f*pr*(1-gap*.8f);float z=e.z-.55f*u*u;
  float v=max(max(u-wr,-u-wl),fabsf(z)-.0042f);v=max(v,along-L);v*=.45f;if(v<d){d=v;part=4;}}
 return d;}

// ---------- props for episodes 2 to 5
static inline float cyl2(float r,float y,float R,float y0,float y1,float rd){float dx=r-R+rd,dy=max(y0-y,y-y1)+rd;return min(max(dx,dy),0.f)+sqrtf(max(dx,0.f)*max(dx,0.f)+max(dy,0.f)*max(dy,0.f))-rd;}
static float bowlD(const Obj&o,V p,int&part){float r=sqrtf(p.x*p.x+p.z*p.z);part=1;float wob=.010f*(noise(V{p.x*2.f,p.y*2.f,p.z*2.f})-.5f);
 float ou=sqrtf(r*r+(p.y-.56f)*(p.y-.56f)*1.10f)-.70f+wob;float in=sqrtf(r*r+(p.y-.58f)*(p.y-.58f)*1.08f)-.622f+wob;
 float d=smax(smax(ou,-in,.028f),p.y-.545f,.030f);d=min(d,cyl2(r,p.y,.33f,0,.09f,.02f));d=max(d,-p.y);
 int st=(int)o.a;float mush;float lv0=o.b>0?o.b:st==1?.300f:st==2?.150f:.455f;float bd0=max(p.y-lv0-.14f,in);if(bd0>.05f)mush=bd0;else{float n=fbm(V{p.x*5.f,1,p.z*5.f},3)-.47f;float lv=o.b>0?o.b:st==0?.455f:st==1?.300f:st==2?.150f:.445f;float su=lv+(st==0||st==3?.075f:.02f)*(1-r*r*2.8f)+n*.065f;if(o.b>0){float dx=p.x-.16f,dz=p.z-.20f;su-=.085f*sstep(.44f,.10f,sqrtf(dx*dx+dz*dz))*sstep(.16f,.24f,o.b);}      // where the spoon has been
  if(st==1){float q=len(V{p.x-.10f,(p.y-.40f)*1.2f,p.z-.12f});su=min(su,.40f-sqrtf(max(0.f,.115f-(p.x-.10f)*(p.x-.10f)-(p.z-.12f)*(p.z-.12f)))*.75f+n*.03f);(void)q;}
  mush=max((p.y-su)*.80f,in+.004f);}
 if(mush<d){d=mush;part=2;}
 if(st>=2&&(bd0<.30f||d>.30f||o.leg>0)){float by=(st==2?.215f:.548f)+o.leg;V q{p.x-(st==2?-.05f:.03f),p.y-by,p.z-(st==2?.03f:.02f)};float c=cosf(.5f),s=sinf(.5f);V u{c*q.x-s*q.z,q.y,s*q.x+c*q.z};float b=box(u,{.175f,.072f,.130f},.046f);
  float an=atan2f(q.z,q.x);float R=.285f+.05f*sinf(an*3.f+1.f)+.03f*sinf(an*5.f);float pool=max(sqrtf(q.x*q.x+q.z*q.z)-R,fabsf(q.y+.045f+(st==2?0.f:.06f*(q.x*q.x+q.z*q.z)))-.020f);if(o.leg<=0)b=smin(b,pool,.05f);if(b<d){d=b;part=3;}}
 return d*.86f;}
static float capd(V p,V a,V b,float r0,float r1){V ab=b-a,ap=p-a;float t=clampf(dot(ap,ab)/dot(ab,ab),0,1);return len(ap-ab*t)-(r0+(r1-r0)*t);}
static float twigD(const Obj&o,V p,int&part){part=1;float L=1.0f;auto st=[&](V q,float l,float w){float x=clampf(q.x,0,l);V c{x,.045f+.05f*(x/l)*(x/l)+.012f*sinf(x*7),.05f*sinf(x*2.4f)};float d=len(q-c)-(.0155f*w*(1.15f-.7f*x/l));int pt=1;
  float pit=.034f;int k0=(int)floorf(q.x/pit);for(int k=k0-3;k<=k0+1;k++){float u=(k+.5f)*pit;if(u<.05f*l||u>l)continue;V b{u,.045f+.05f*(u/l)*(u/l)+.012f*sinf(u*7),.05f*sinf(u*2.4f)};uint32_t h=(uint32_t)(k*7919+o.seed*131);for(int s=0;s<5;s++){h=h*1664525u+1013904223u;float j=((h>>12)&255)/255.f-.5f;float a=-.35f+s*.92f+j*.5f;float nl=(.125f+.03f*j)*w*(1-.45f*u/l);V e=b+V{nl*.72f,nl*.70f*sinf(a)*(sinf(a)>0?1.f:.30f),nl*.86f*cosf(a)};if(e.y<.006f)e.y=.006f;float n=capd(q,b,e,.0058f,.0016f);if(n<d){d=n;pt=2;}}}
  if(pt==2)part=2;return d;};
 float d=st(p,L,1);{float c=cosf(.62f),s=sinf(.62f);V q{c*(p.x-.26f)+s*p.z,p.y,-s*(p.x-.26f)+c*p.z};int k=part;part=1;float e=st(q,.46f,.86f);if(e<d)d=e;else part=k;}{float c=cosf(-.55f),s=sinf(-.55f);V q{c*(p.x-.44f)+s*p.z,p.y,-s*(p.x-.44f)+c*p.z};int k=part;part=1;float e=st(q,.38f,.80f);if(e<d)d=e;else part=k;}
 return d*.80f;}
// a milk pail made of staves, one of them tall with a hole to hold it by. a: how much milk is in it, c: how far it has tipped (the milk stays level)
static float pailD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z),an=atan2f(p.z,p.x);float R=.440f+.075f*p.y/.70f;const float n=17;float a=an/6.2831853f*n;int id=(int)floorf(a);float fa=a-id-.5f;float sv=fabsf(fa);uint32_t h=(uint32_t)((id+40)*2654435761u);float j=((h>>20)&255)/255.f-.5f;
 float gap=.012f*sstep(.40f,.50f,sv);float top=.70f+.014f*j;float ou=r-R+gap,in=R-.052f-r;float d=smax(max(max(ou,p.y-top),-p.y),min(in>0?1e9f:1e9f,min(R-.052f-r,p.y-.075f)),.006f);
 if(p.x<0){float rz=p.z/.150f;float e=box({r-R+.026f,p.y-.80f+.03f*rz*rz,p.z},{.022f,.235f,.140f},.012f);float hx=p.z/.075f,hy=(p.y-.900f)/.042f;e=smax(e,-(sqrtf(hx*hx+hy*hy)-1)*.040f,.010f);d=min(d,e);}
 for(float y0:{.155f,.535f}){float Rh=.440f+.075f*y0/.70f+.010f;float hq=max(fabsf(p.y-y0)-.030f,fabsf(r-Rh)-.010f);hq-=.003f;if(hq<d){d=hq;part=2;}}
 if(o.a>0){float lv=max(p.y-o.a,r-(R-.050f));lv=max(lv,.06f-p.y);if(lv<d){d=lv;part=3;}}
 return d*.80f;}
// spilled milk: a thin puddle with a rounded edge. a: how far it has run, b: how much has soaked in
static float puddleD(const Obj&o,V p){float an=atan2f(p.z,p.x);float r=sqrtf(p.x*p.x*.62f+p.z*p.z*1.5f);float R=o.a*(.78f+.13f*sinf(an*2+.6f)+.09f*sinf(an*3+2)+.07f*sinf(an*5+1)+.03f*sinf(an*9));float e=r-R;float h=.020f*sstep(0,-.09f,e);return max((p.y-h)*.7f,e*.6f);}
static float strawD(const Obj&o,V p,int&part){part=1;float d=1e9f;for(int i=0;i<7;i++){uint32_t h=(uint32_t)(i*2654435761u+o.seed*97);auto R=[&](){h=h*1664525u+1013904223u;return ((h>>10)&1023)/1023.f-.5f;};float a=R()*1.5f+(i%3==0?1.2f:0),x=R()*.55f,z=R()*.36f,l=.24f+.22f*(R()+.5f);V A{x-cosf(a)*l,.012f+.020f*(i%3),z-sinf(a)*l},B{x+cosf(a)*l,.012f+.020f*((i+1)%3),z+sinf(a)*l};float e=capd(p,A,B,.0095f,.0080f);if(e<d){d=e;part=1+i%3;}}return d*.85f;}
static float spoonD(V p){float d=1e9;{V q{p.x/.21f,(p.y-.055f)/.085f,p.z/.150f};float k=len(q);float ou=(k-1)*.085f*(k>1?1.f:1.f);V w{p.x/.185f,(p.y-.115f)/.095f,p.z/.128f};float in=(len(w)-1)*.095f;d=smax(max(ou,p.y-.098f),-in,.014f);}
 V A{.15f,.075f,0},B{1.18f,.085f,0};V ax=norm(B-A);float L=len(B-A);float t=clampf(dot(p-A,ax),0,L);float h=len(p-A-ax*t)-(.030f+.014f*sstep(.5f,1.f,t/L));return smin(d,h,.04f)*.7f;}
static float bellD(const Obj&o,V p,int&part){part=1;int hb=(int)o.a;
 if(!hb){float y=p.y;float t=clampf(y/.72f,0,1);float w=.40f-.13f*t-.03f*sinf(3.14f*t),z=.27f-.08f*t;float d=box({p.x,p.y-.36f,p.z},{w,.36f,z},.085f);float lip=box({p.x,p.y-.045f,p.z},{.425f,.045f,.292f},.03f);d=smin(d,lip,.03f);
  float seam=box({fabsf(p.x)-w+.01f,p.y-.36f,p.z},{.022f,.33f,.030f},.01f);d=smin(d,seam,.012f);for(float yy:{.14f,.30f,.46f,.60f}){float ww=.40f-.13f*yy/.72f-.03f*sinf(3.14f*yy/.72f);d=min(d,len(V{fabsf(p.x)-ww-.004f,p.y-yy,p.z})-.022f);}
  float rx=p.x/.16f,ry=(p.y-.72f)/.17f;float h=sqrtf(rx*rx+ry*ry);float ring=max(sqrtf((h-1)*(h-1)*.024f+p.z*p.z)-.030f,-(p.y-.68f));d=min(d,ring);
  float sx=p.x/.30f,sy=(p.y-.92f)/.40f;float sh=sqrtf(sx*sx+sy*sy);float st=max(fabsf(sh-1)*.32f-.024f,fabsf(p.z+.02f+.10f*(p.y-.9f))-.085f);st=smax(st,-(p.y-.62f),.01f);if(st<d){d=st;part=2;}
  if(part==2||p.y>1.1f){float bk=max(box({p.x-.0f,p.y-1.315f,p.z+.06f},{.080f,.055f,.115f},.012f),-box({p.x,p.y-1.315f,p.z+.06f},{.052f,.2f,.085f},.01f));if(bk<d){d=bk;part=1;}}
  return d*.72f;}
 float r=sqrtf(p.x*p.x+p.z*p.z);float t=clampf(p.y/.50f,0,1);float R=.17f+.23f*powf(1-t,2.2f)+.05f*sstep(1.f,.6f,t);float d=max(max(r-R,p.y-.52f),-p.y)*.62f;d=smin(d,(sqrtf((r-.395f)*(r-.395f)+(p.y-.03f)*(p.y-.03f))-.028f),.02f);
 float hh=cyl2(r,p.y,.055f+.030f*sinf((p.y-.56f)*4.6f),.50f,1.16f,.025f);if(hh<d){d=hh;part=3;}float fe=cyl2(r,p.y,.075f,.50f,.58f,.02f);if(fe<d){d=fe;part=1;}return d*.8f;}
static float pieceD(V p,int kind){float r=sqrtf(p.x*p.x+p.z*p.z);float H=kind==0?.27f:kind==1?.34f:kind==2?.46f:.52f;float d=cyl2(r,p.y,.128f,0,.050f,.018f);d=smin(d,cyl2(r,p.y,.100f,.04f,.085f,.018f),.012f);
 float t=clampf((p.y-.06f)/(H-.10f),0,1);float R=.042f+.052f*(1-t)*(1-t);d=smin(d,max(r-R,max(.05f-p.y,p.y-H+.03f)),.02f);
 if(kind==0){d=smin(d,cyl2(r,p.y,.066f,H-.095f,H-.070f,.010f),.01f);d=min(d,len(V{p.x,p.y-H,p.z})-.070f);}
 else if(kind==1){d=smin(d,cyl2(r,p.y,.080f,H-.090f,H+.02f,.014f),.02f);d=max(d,-max(r-.050f,H-.03f-p.y));float a=atan2f(p.z,p.x);float n=fabsf(sinf(a*2.f))*r;d=max(d,-max(max(n-.020f,H-.02f-p.y),.02f-r));}
 else{d=smin(d,cyl2(r,p.y,.078f,H-.150f,H-.125f,.010f),.01f);float k=clampf((p.y-H+.12f)/.12f,0,1);d=smin(d,max(r-(.044f+.040f*k),fabsf(p.y-H+.06f)-.06f),.015f);d=min(d,len(V{p.x,p.y-H-.012f,p.z})-(kind==2?.034f:.044f));
  if(kind==3){d=min(d,box({p.x,p.y-H-.085f,p.z},{.016f,.060f,.016f},.005f));d=min(d,box({p.x,p.y-H-.090f,p.z},{.045f,.015f,.016f},.005f));}}
 return d*.75f;}
struct Pc{float x,z;int k,c;};
static const Pc cabP[9]={{-.30f,.10f,0,0},{-.10f,.16f,0,0},{.14f,.06f,2,0},{-.34f,-.12f,1,0},{.02f,-.04f,0,1},{.30f,.12f,0,1},{.32f,-.14f,3,1},{.10f,-.20f,1,1},{-.12f,-.18f,3,0}};
static float cabD(V p,int&part){part=1;V q{p.x,p.y-.52f,p.z};float d=box(q,{.98f,.40f,.44f},.014f);float top=box({p.x,p.y-.945f,p.z},{1.05f,.035f,.50f},.016f),bs=box({p.x,p.y-.115f,p.z},{1.03f,.045f,.48f},.018f);d=min(d,min(top,bs));
 float ft=1e9;for(float x:{-.92f,.92f})for(float z:{-.38f,.38f})ft=min(ft,len(V{p.x-x,(p.y-.05f)*1.1f,p.z-z})-.065f);d=min(d,ft);
 float zf=p.z-.44f;auto pan=[&](float cx,float w,float cy,float h){float q=max(fabsf(p.x-cx)-w,fabsf(p.y-cy)-h);float g=max(fabsf(q)-.0085f,-(zf+.026f));d=max(d,-g);if(h>.1f){float rc=max(q+.055f,-(zf+.016f));d=smax(d,-rc,.010f);float in=max(q+.105f,max(zf+.002f,-(zf+.05f)));d=smin(d,in,.012f);}};
 pan(-.66f,.27f,.60f,.29f);pan(.0f,.31f,.60f,.29f);pan(.66f,.27f,.60f,.29f);pan(0,.93f,.22f,.048f);
 float kn=1e9;for(float x:{-.445f,-.05f,.05f,.445f})kn=min(kn,len(V{p.x-x,p.y-.60f,p.z-.470f})-.028f);for(float x:{-.45f,.45f})kn=min(kn,len(V{p.x-x,p.y-.22f,p.z-.470f})-.024f);kn=min(kn,max(len(V{p.x-.66f,p.y-.60f,p.z-.452f})-.055f,-(len(V{p.x-.66f,p.y-.60f,p.z-.462f})-.022f)));if(kn<d){d=kn;part=2;}
 float bd=box({p.x,p.y-1.000f,p.z},{.52f,.022f,.36f},.006f);if(bd<d){d=bd;part=3;}
 if(p.y>.95f)for(auto&c:cabP){V u{(p.x-c.x)*1.28f,(p.y-1.02f)*1.28f,(p.z-c.z)*1.28f};float rr=sqrtf(u.x*u.x+u.z*u.z)-.14f;if(rr/1.28f>d)continue;float e=pieceD(u,c.k)/1.28f;if(e<d){d=e;part=c.c?5:4;}}
 else d=min(d,max(.95f-p.y,0.f)+.02f+0*d>d?d:d);
 return d*.85f;}
// ---------- props for episode 3
static float gear2(float x,float y,float R,int n,float an,float hub){float r=sqrtf(x*x+y*y),t=atan2f(y,x)-an;float th=clampf(sinf(t*n)*1.9f,-1,1);float d=(r-R-.016f*th)*.8f;float sp=1e9f;int k=R>.15f?5:4;float q=6.2831853f/k,a=t-q*floorf(t/q+.5f);sp=max(fabsf(r*sinf(a))-.020f*(1.3f-.5f*r/R),r-R+.03f);if(r*cosf(a)<0)sp=1e9f;float ring=max(d,(R-.052f)-r);return min(ring,min(sp,r-hub));}
// the player's cabinet: three doors, the left one is a separate piece so that it can open. Behind it, brass wheels. a: how much the pieces of the lid, c: how far the wheels have turned
static const float GE[4][5]={{-.700f,.640f,.185f,22,1.f},{-.500f,.460f,.095f,12,-1.833f},{-.815f,.420f,.080f,10,-2.2f},{-.520f,.790f,.070f,9,-2.444f}};
static float cab3D(const Obj&o,V p,int&part){part=1;V q{p.x,p.y-.52f,p.z};float d=box(q,{.98f,.40f,.44f},.014f);float top=box({p.x,p.y-.945f,p.z},{1.05f,.035f,.50f},.016f),bs=box({p.x,p.y-.115f,p.z},{1.03f,.045f,.48f},.018f);float mo=box({p.x,p.y-.893f,p.z},{1.008f,.016f,.466f},.012f);d=min(d,min(min(top,bs),mo));
 float ft=1e9;for(float x:{-.92f,.92f})for(float z:{-.38f,.38f}){float r=sqrtf((p.x-x)*(p.x-x)+(p.z-z)*(p.z-z));ft=min(ft,cyl2(r,p.y,.058f+.018f*sinf(p.y*60.f),0,.085f,.012f));}d=min(d,ft);
 float zf=p.z-.44f;auto pan=[&](float cx,float w,float cy,float h){float q=max(fabsf(p.x-cx)-w,fabsf(p.y-cy)-h);float g=max(fabsf(q)-.0075f,-(zf+.026f));d=max(d,-g);if(h>.1f){float rc=max(q+.052f,-(zf+.012f));d=smax(d,-rc,.008f);}};
 pan(.0f,.31f,.60f,.29f);pan(.66f,.27f,.60f,.29f);pan(0,.93f,.22f,.048f);
 float cv=box({p.x+.66f,p.y-.60f,p.z-.16f},{.262f,.282f,.34f},.010f);if(-cv>d){d=-cv;part=6;}
 if(p.x<-.36f&&p.z>-.25f&&p.y>.28f){float g=1e9f;for(int i=0;i<4;i++){const float*G=GE[i];float z=p.z-(.24f+.055f*(i&1)+(i==3?.05f:0));float e=max(gear2(p.x-G[0],p.y-G[1],G[2],(int)G[3],o.c*G[4]+i*.21f,G[2]*.26f),fabsf(z)-.016f)*.85f;g=min(g,e);g=min(g,cyl2(sqrtf((p.x-G[0])*(p.x-G[0])+(p.y-G[1])*(p.y-G[1])),p.z,.018f,-.16f,.33f,.006f));}
  float dr=cyl2(sqrtf((p.y-.40f)*(p.y-.40f)+(p.z-.02f)*(p.z-.02f)),p.x+.66f,.075f,-.24f,.24f,.010f);g=min(g,dr);if(g<d){d=g;part=2;}}
 float kn=1e9;for(float x:{-.255f,.435f})kn=min(kn,len(V{p.x-x,p.y-.60f,p.z-.470f})-.026f);for(float x:{-.45f,.45f})kn=min(kn,len(V{p.x-x,p.y-.22f,p.z-.470f})-.024f);for(float x:{-.255f,.435f})kn=min(kn,cyl2(sqrtf((p.x-x)*(p.x-x)+(p.y-.60f)*(p.y-.60f)),p.z,.036f,.43f,.450f,.004f));
 kn=min(kn,max(max(fabsf(p.x)-.034f,fabsf(p.y-.22f)-.036f),fabsf(p.z-.446f)-.006f));for(float x:{-1.f,1.f})for(float y:{.17f,.86f})kn=min(kn,box({p.x-x*.965f,p.y-y,p.z-.425f},{.026f,.045f,.024f},.006f));if(kn<d){d=kn;part=2;}
 float bd=box({p.x-.26f,p.y-1.000f,p.z},{.54f,.024f,.40f},.006f);if(bd<d){d=bd;part=3;}
 float cu=box({p.x+.60f,p.y-.995f,p.z-.27f},{.20f,.018f,.12f},.026f);if(cu<d){d=cu;part=7;}
 return d*.82f;}
// its left door, hinge along x=0
static float door3D(V p,int&part){part=1;float d=box({p.x-.27f,p.y-.60f,p.z+.013f},{.262f,.282f,.013f},.006f);float q=max(fabsf(p.x-.27f)-.27f,fabsf(p.y-.60f)-.29f);d=smax(d,-max(q+.052f,-(p.z+.012f)),.008f);float kn=min(len(V{p.x-.495f,p.y-.60f,p.z-.030f})-.026f,cyl2(sqrtf((p.x-.495f)*(p.x-.495f)+(p.y-.60f)*(p.y-.60f)),p.z,.036f,-.01f,.010f,.004f));for(float y:{.42f,.78f})kn=min(kn,cyl2(sqrtf(p.x*p.x+(p.z-.006f)*(p.z-.006f)),p.y-y,.013f,-.040f,.040f,.004f));if(kn<d){d=kn;part=2;}return d*.85f;}
static float roseD(V p,int&part){part=2;float d=capsule(p,{0,.035f,0},{.42f,.05f,.02f},.013f);d=min(d,capsule(p,{.42f,.05f,.02f},{.80f,.115f,0},.013f));for(float s:{-1.f,1.f}){V c{.36f+.07f*s,.05f,.10f*s};V q=p-c;float u=.80f*q.x+.60f*s*q.z,v=-.60f*s*q.x+.80f*q.z;d=min(d,(sqrtf(u*u*.36f+v*v*2.6f+(q.y-.02f*sinf(u*20))*(q.y-.02f*sinf(u*20))*60.f)-.062f)*.13f*6*.2f);}
 V q=p-V{.885f,.135f,0};float R=.135f;float rr=len(q);if(rr<R*1.5f){float th=acosf(clampf((q.x*.93f+q.y*.36f)/max(rr,1e-4f),-1,1)),ph=atan2f(q.z,q.y*.93f-q.x*.36f);float t=ph/6.2831853f+th*1.25f;t-=floorf(t);float e=rr-R*(.80f+.20f*sstep(0,.85f,t)-.10f*sstep(.9f,1.f,t))+.018f*sstep(.5f,0.f,th);e*=.45f;if(e<d){d=e;part=1;}}else d=min(d,rr-R*1.2f);return d;}
static float boardD(V p,int&part){part=1;float d=box({p.x,p.y-.045f,p.z},{.98f,.045f,.98f},.014f);float in=box({p.x,p.y-.093f,p.z},{.86f,.006f,.86f},.002f);if(in<d){d=in;part=2;}return d;}
static float stickD(V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=cyl2(r,p.y,.40f,0,.030f,.012f);d=smin(d,sqrtf((r-.40f)*(r-.40f)+(p.y-.050f)*(p.y-.050f))-.026f,.02f);d=smin(d,cyl2(r,p.y,.115f,.02f,.20f,.012f),.04f);d=min(d,cyl2(r,p.y,.145f,.185f,.212f,.010f));
 {float a=sqrtf((p.x-.50f)*(p.x-.50f)+(p.y-.085f)*(p.y-.085f))-.085f;d=min(d,sqrtf(a*a+p.z*p.z)-.022f);}
 float an=atan2f(p.z,p.x);float top=.60f+.030f*sinf(an*2.f+.6f)-.030f*sstep(.06f,.0f,r);float w=max(r-.088f-.006f*sinf(p.y*13.f)-.012f*sstep(.55f,.9f,noise(V{an*2.2f,p.y*1.1f,3}))*sstep(.15f,.5f,p.y),max(p.y-top,.18f-p.y));if(w<d){d=w;part=2;}
 for(float a0:{.4f,2.3f,4.4f}){float dx=cosf(a0)*.095f,dz=sinf(a0)*.095f;float dr=capsule(p,{dx,.56f,dz},{dx*1.03f,.36f-.05f*a0*.5f,dz*1.03f},.018f);if(dr<d){d=smin(d,dr,.01f);part=2;}}
 float wk=capsule(p,{0,.55f,0},{.012f,.69f,.004f},.011f);if(wk<d){d=wk;part=3;}return d*.8f;}
static float pencilD(V p,int&part){part=1;float a=atan2f(p.z,p.y);float r=sqrtf(p.y*p.y+p.z*p.z);float k=3.14159f/3;float b=a-k*floorf(a/k+.5f);float hx=r*cosf(b)-.050f;float x=p.x;float d=max(hx,max(-x,x-1.18f));float u=(x-1.18f)/.20f;float cn=max(r-.054f*(1-u),max(1.18f-x,x-1.38f))*.95f;if(u>=0&&cn<d){d=cn;part=u>.72f?3:2;}
 float fe=max(r-.054f,max(-.11f-x,x-.0f));if(fe<d){d=fe;part=4;}float er=max(r-.050f,max(-.21f-x,x+.11f));if(er<d){d=er;part=5;}return d*.9f;}
// ---------- props for episode 6
// a drawing cut out of paper: the texture's fourth channel is the distance to the scissors line. a width, b height, c curl
static float cutD(const Obj&o,V p){float w=o.a,h=o.b;float u=p.x/w+.5f,v=1-p.y/h;float cl=o.c;float z=p.z-cl*p.x*p.x*.42f-cl*.10f*(p.y/h-.5f)*(p.y/h-.5f)-.012f*(noise(V{p.x*3.f,p.y*3.f,7})-.5f);
 float cu=clampf(u,.004f,.996f),cv=clampf(v,.004f,.996f);float e=(.5f-o.tex.s(cu,cv,3))*2.f*60.f/936.f*h;float ox=max(fabsf(p.x)-w*.5f,0.f),oy=max(max(-p.y,p.y-h),0.f);e=max(e,sqrtf(ox*ox+oy*oy));
 float q=fabsf(z)-.0042f;float d=min(max(e,q),0.f)+sqrtf(max(e,0.f)*max(e,0.f)+max(q,0.f)*max(q,0.f));return d*.72f;}
static float pinD(const Obj&o,V p,int&part){part=1;float L=o.b;float d=capsule(p,{0,-.10f,0},{0,L,0},.0085f);float hd=len(V{p.x,p.y-L-.030f,p.z})-.034f;if(hd<d){d=hd;part=2;}float c=cyl2(sqrtf(p.x*p.x+p.z*p.z),p.y,.016f,L-.022f,L+.002f,.003f);if(c<d){d=c;part=1;}return d*.9f;}
static float potD(V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float an=atan2f(p.z,p.x);float wob=.006f*(noise(V{p.x*2.2f,p.y*2.2f,p.z*2.2f})-.5f);
 float body=max((r-(.300f+.130f*p.y/.62f)+wob)*.96f,max(-p.y,p.y-.50f));body=body-.0f;float rim=cyl2(r,p.y,.452f+.012f*(p.y-.5f),.455f,.640f,.018f)+wob;float d=smin(body,rim,.012f);
 float chip=len(V{p.x-.30f,(p.y-.655f)*1.2f,p.z-.345f})-.066f+.030f*noise(p*26.f);float chip2=len(V{p.x+.405f,(p.y-.655f)*1.3f,p.z-.20f})-.040f+.022f*noise(p*30.f);d=smax(d,-chip,.006f);d=smax(d,-chip2,.006f);
 if(HQ){d-=.0022f*sinf(p.y*118.f+3*noise(V{p.y*9.f,an,2}))*sstep(.0f,.06f,p.y);float q=an-1.22f+.10f*sinf(p.y*13.f)+.12f*(noise(V{p.y*14.f,3,1})-.5f);d+=.012f*sstep(.018f,.0f,fabsf(q)*r)*sstep(.24f,.34f,p.y);}
 float in=max(r-.392f,.50f-p.y);d=smax(d,-in,.012f);
 float gd=.585f+.060f*(1-r*r*5.f)+.085f*(fbm(V{p.x*7.f,2,p.z*7.f},4)-.46f)+.022f*noise(V{p.x*34.f,5,p.z*34.f});float so=max(r-.398f,max((p.y-gd)*.70f,.40f-p.y));if(so<d){d=so;part=2;}
 if(!HQ)for(int i=0;i<9;i++){float a=i*2.399f+.4f,q=.10f+.245f*sqrtf((i+.5f)/9.f);V b{q*cosf(a),.60f+.03f*hash3(i,2,1),q*sinf(a)};float h=.10f+.13f*hash3(i,1,7);V t{b.x+.10f*(hash3(i,3,3)-.5f)+.05f*cosf(a),b.y+h,b.z+.08f*(hash3(i,4,4)-.5f)};V m=(b+t)*.5f+V{-.012f,.02f,0};float g=min(capsule(p,b,m,.0075f),capsule(p,m,t,.0050f));if(g<d){d=g;part=3;}}
 (void)an;return d*.82f;}
static inline float tcap(V p,V a,V b,float ra,float rb){V pa=p-a,ba=b-a;float h=clampf(dot(pa,ba)/dot(ba,ba),0,1);return len(pa-ba*h)-(ra+(rb-ra)*h);}
// what grows in the pot. The same numbers draw the shadow, see PLANT in sh6.py. kind, foot x z, lean x z, height, width
static const int NP=17;static const float PL[NP][7]={{0,-.29f,.12f,-.17f,.05f,.36f,.0105f},{0,-.22f,.20f,-.04f,.08f,.26f,.009f},{0,-.12f,.26f,-.10f,.06f,.19f,.009f},{0,.06f,.28f,.05f,.07f,.17f,.0085f},{0,.17f,.24f,.09f,.05f,.24f,.010f},{0,.27f,.14f,.10f,.02f,.27f,.0105f},{0,.33f,-.02f,.06f,-.02f,.36f,.010f},{0,-.33f,-.04f,-.12f,-.03f,.46f,.010f},{0,-.16f,-.26f,-.10f,-.04f,.30f,.009f},{0,.16f,-.27f,.09f,-.05f,.32f,.009f},
 {1,-.25f,.02f,-.13f,.10f,.30f,.0f},{1,.23f,.06f,.05f,.08f,.33f,.0f},{1,-.31f,.14f,-.12f,.10f,.13f,.0f},{2,-.20f,.12f,-.26f,.10f,.17f,.050f},{2,.20f,.18f,.20f,.10f,.11f,.048f},{2,-.02f,.30f,-.10f,.17f,.05f,.040f},{2,.30f,.04f,.14f,.02f,.17f,.042f}};
static float plantD(const Obj&o,V p,int&part){part=1;float d=1e9f;const float y6=max(p.y-.60f,0.f),x6=p.x;
 for(int i=0;i<NP;i++){const float*q=PL[i];p.x=x6-o.c*(.62f+.11f*((i*5)%8))*y6*(.55f+y6);int k=(int)q[0];V b{q[1],.575f,q[2]},t{q[1]+q[3],.60f+q[5],q[2]+q[4]};V m{b.x+q[3]*.30f,.60f+q[5]*.62f,b.z+q[4]*.30f};float bx=fabsf(p.x-(b.x+t.x)*.5f)-fabsf(q[3])*.5f-.10f;if(bx>d)continue;
  if(k==0){float g=min(tcap(p,b,m,q[6],q[6]*.80f),tcap(p,m,t,q[6]*.80f,.0018f));if(g<d){d=g;part=1;}}
  else if(k==1){float g=min(tcap(p,b,m,.0085f,.0075f),tcap(p,m,t,.0075f,.0065f));if(g<d){d=g;part=2;}V f=norm(V{q[3]*.9f,.42f,1.f}),r=norm(cross(V{0,1,0},f)),u=cross(f,r),e=p-t;float x=dot(e,r),y=dot(e,u),z=dot(e,f)-.012f;float rr=sqrtf(x*x+y*y);if(rr>.16f||fabsf(z)>.10f)continue;
   float S=6.2831853f/14,an=atan2f(y,x);int id=(int)floorf(an/S+.5f);float a=an-id*S;float L=.050f+.010f*(hash3(id,i,3)-.5f);float px=rr*cosf(a)-L*.95f,py=rr*sinf(a);float zz=z-.010f+.95f*(rr-.03f)*(rr-.03f)*(1.f+1.5f*hash3(id,i,9))+.012f*(hash3(id,i,5)-.5f);
   float el=(sqrtf(px*px/(L*L*.36f)+py*py/(.0120f*.0120f))-1)*.0135f;float pd=sqrtf(max(el,0.f)*max(el,0.f)+zz*zz)-.0030f;if(el<0)pd=fabsf(zz)-.0030f;pd*=.6f;if(pd<d){d=pd;part=3;}
   float dm=(sqrtf(rr*rr+z*z*2.6f)-.0215f)*.62f;if(dm<d){d=dm;part=4;}}
  else{V ax=t-b;float L2=dot(ax,ax);float h=clampf(dot(p-b,ax)/L2,0,1);V c=b+ax*h;c.y+=.34f*sqrtf(L2)*4*h*(1-h)*.55f;V s=norm(cross(ax,V{0,1,0})),nn=norm(cross(s,ax));V e=p-c;float w=q[6]*powf(max(sinf(3.14159f*powf(h,.72f)),0.f),.8f);float l=dot(e,s),z=dot(e,nn)-.9f*l*l*3.f,al=dot(e,norm(ax));float ex=max(fabsf(l)-w,0.f);float g=(sqrtf(ex*ex+z*z+(h<=0||h>=1?al*al:0.f))-.0034f)*.62f;if(g<d){d=g;part=5;}}}
 return d;}
// a sheet lying flat, with a hole cut where the fairy was. a width, b depth
// a card, a photograph or a page standing on its lower edge. a width, b height, c curl, th thickness, leg: a cardboard strut behind it
static float panelD(const Obj&o,V p,int&part){part=1;float x=p.x-o.ox,w=o.a,h=o.b;float bx=x/(w*.5f),by=(p.y-h*.5f)/(h*.5f);float z=p.z-o.c*(bx*bx*.16f+max(by*bx,0.f)*.05f)-o.c*.05f*max(by,0.f)*max(by,0.f)-.004f*(noise(V{x*2.4f,p.y*2.4f,o.pos.x*3+7})-.5f);
 float d=box({x,p.y-h*.5f,z},{w*.5f,h*.5f,o.th*.5f},min(o.th*.45f,.010f));
 if(o.leg>0){float L=h*.52f,a=atan2f(o.leg,L);float c=cosf(a),s=sinf(a);V q{x,p.y-L,p.z+o.th*.5f};V k{q.x,c*q.y+s*q.z,-s*q.y+c*q.z};float e=box({k.x,k.y+L*.5f/c,k.z},{w*.085f*(1.f-.4f*k.y/L),L*.5f/c,.007f},.004f);if(e<d){d=e;part=2;}}
 return d*(o.c>0?.80f:.92f);}
// a quarter-plate box camera in black leather. Its lens looks at us
static float camD(V p,int&part){part=1;V q{p.x,p.y-.47f,p.z};float d=box(q,{.62f,.46f,.44f},.045f);
 {float s=box({p.x,p.y-.47f,p.z-.445f},{.53f,.375f,.028f},.018f);if(s<d){d=s;part=6;}}
 float r=sqrtf(p.x*p.x+(p.y-.50f)*(p.y-.50f));float l=cyl2(r,p.z,.232f,.40f,.545f,.012f);l=smin(l,sqrtf((r-.212f)*(r-.212f)+(p.z-.560f)*(p.z-.560f))-.030f,.014f);l=min(l,sqrtf((r-.262f)*(r-.262f)+(p.z-.478f)*(p.z-.478f))-.016f);l=max(l,-cyl2(r,p.z,.176f,.485f,.80f,.006f));if(l<d){d=l;part=3;}
 {float g=max(len(V{p.x,p.y-.50f,p.z-.20f})-.325f,r-.180f);if(g<d){d=g;part=4;}}
 for(int i=0;i<2;i++){float s=i?1.f:-1.f;V v{p.x-s*.395f,p.y-.775f,p.z-.470f};float f=box(v,{.098f,.070f,.018f},.008f);f=max(f,-box({v.x,v.y,v.z-.016f},{.074f,.047f,.012f},.004f));if(f<d){d=f;part=3;}float g=box({v.x,v.y,v.z+.004f},{.078f,.050f,.006f},.004f);if(g<d){d=g;part=4;}}
 {V v{p.x,p.y-.160f,p.z-.476f};float f=box(v,{.205f,.073f,.008f},.005f);if(f<d){d=f;part=5;}}
 for(int i=0;i<4;i++){V v{p.x-(i&1?1:-1)*.485f,p.y-(i&2?.150f:.640f),p.z-.468f};float f=len(V{v.x,v.y,v.z*2.f})-.017f;if(f<d){d=f*.6f;part=3;}}
 {static const float A[7][2]={{-.36f,.930f},{-.34f,1.012f},{-.20f,1.072f},{0,1.090f},{.20f,1.072f},{.34f,1.012f},{.36f,.930f}};float f=1e9f;for(int i=0;i<6;i++){V a{A[i][0],A[i][1],0},b{A[i+1][0],A[i+1][1],0};V pa=p-a,ba=b-a;float h=clampf((pa.x*ba.x+pa.y*ba.y)/(ba.x*ba.x+ba.y*ba.y),0,1);float dx=pa.x-ba.x*h,dy=pa.y-ba.y*h;float rr=sqrtf(dx*dx+dy*dy)-.016f,zz=fabsf(p.z)-.066f;f=min(f,min(max(rr,zz),0.f)+sqrtf(max(rr,0.f)*max(rr,0.f)+max(zz,0.f)*max(zz,0.f))-.006f);}if(f<d){d=f;part=2;}
  for(int i=0;i<2;i++){float g=len(V{p.x-(i?.36f:-.36f),(p.y-.962f)*1.0f,fabsf(p.z)-.030f})-.026f;if(g<d){d=g;part=3;}}}
 {float rr=sqrtf((p.y-.62f)*(p.y-.62f)+(p.z-.06f)*(p.z-.06f));float f=cyl2(rr,p.x,.036f,.60f,.70f,.006f);f=min(f,box({p.x-.735f,p.y-.62f,p.z-.06f},{.022f,.105f,.034f},.016f));if(f<d){d=f;part=3;}}
 return d*.86f;}
// a reading glass. Middle of the lens at 0, handle down
static float magD(const Obj&o,V p,int&part){float R=o.a;part=1;float r=sqrtf(p.x*p.x+p.y*p.y);float qx=fabsf(r-R)-.020f,qz=fabsf(p.z)-.040f;float d=min(max(qx,qz),0.f)+sqrtf(max(qx,0.f)*max(qx,0.f)+max(qz,0.f)*max(qz,0.f))-.010f;
 float h=-p.y,ra=sqrtf(p.x*p.x+p.z*p.z);d=smin(d,cyl2(ra,h,.040f,R,R+.16f,.008f),.012f);d=min(d,sqrtf((ra-.046f)*(ra-.046f)+(h-R-.17f)*(h-R-.17f))-.014f);float y0=R+.17f,y1=R+.17f+o.b;float u=clampf((h-y0)/(y1-y0),0,1);
 float w=cyl2(ra,h,.052f+.030f*sinf(3.0f*powf(u,.80f)),y0,y1,.022f)*.85f;if(w<d){d=w;part=2;}float cp=len(V{p.x,(h-y1)*1.3f,p.z})-.036f;if(cp<d){d=cp;part=1;}
 {float zz=fabsf(p.z)-.024f*(1-.8f*(r/R)*(r/R));float g=max(r-R+.012f,zz);if(g<d){d=g*.9f;part=3;}}return d*.88f;}
// the body of a book standing up, seen from its first page. Hinge at x 0, pages to +x. a width, b height, c thickness
static float blockD(const Obj&o,V p,int&part){float w=o.a,h=o.b,t=o.c,tb=.030f;part=1;V q{p.x-w*.5f,p.y-h*.5f,p.z};float d=box({q.x,q.y,q.z+t*.5f-tb*.5f},{w*.5f,h*.5f,tb*.5f},.011f);
 {float ex=(p.x+.004f)/.070f,ez=p.z/(t*.5f);float el=(sqrtf(ex*ex+ez*ez)-1)*.070f;float sp=max(max(el,p.x-.016f),fabsf(q.y)-h*.5f+.003f);d=smin(d,sp,.012f);}
 float pw=w-.045f;float gut=.014f*expf(-p.x/.10f);float pg=box({p.x-pw*.5f,q.y,p.z+gut},{pw*.5f,h*.5f-.032f,t*.5f-tb-.002f},.004f);float cr=t*1.1f;float fx=p.x-pw,cc=sqrtf((fx-cr*.86f)*(fx-cr*.86f)+p.z*p.z)-cr;pg=max(pg,-cc);if(pg<d){d=pg;part=2;}return d*.88f;}
static float sheetD(const Obj&o,V p){if(o.c>0){float u=p.x/o.a+.5f,v=p.z/o.b+.5f;float bx=2*u-1,bz=2*v-1;float y=p.y-.006f-o.c*(.050f*bx*bx+.020f*bz*bz)-(o.seed==9?.0008f:.008f)*noise(V{p.x*2.f+o.pos.x*5,p.z*2.f,4});float d=box({p.x,y,p.z},{o.a*.5f,.0042f,o.b*.5f},.004f);return d*.8f;}
 float u=p.x/o.a+.5f,v=p.z/o.b+.5f;float s=clampf(u,0,1)+clampf(1-v,0,1),q=max(s-1.46f,0.f),q2=max(.40f-s,0.f);float y=p.y-.012f-.018f*noise(V{p.x*1.9f+3,p.z*1.9f,4})-q*q*.62f-q2*q2*.35f;
 float e=(.5f-o.tex.s(clampf(u,.004f,.996f),clampf(v,.004f,.996f),3))*2.f*60.f/936.f*o.b;float ox=max(fabsf(p.x)-o.a*.5f,0.f),oz=max(fabsf(p.z)-o.b*.5f,0.f);e=max(e,sqrtf(ox*ox+oz*oz));float k=fabsf(y)-.0040f;float d=min(max(e,k),0.f)+sqrtf(max(e,0.f)*max(e,0.f)+max(k,0.f)*max(k,0.f));return d*.66f;}
// old steel scissors lying open. c = half the opening angle
static float scisD(const Obj&o,V p,int&part){part=1;float d=1e9f;for(int i=0;i<2;i++){float s=i?1.f:-1.f,a=o.c*s;float c=cosf(a),k=sinf(a);float x=c*p.x+k*p.z,z=(-k*p.x+c*p.z)*s,y=p.y-.024f-.010f*s;
   float h=clampf(x/.66f,0,1);float up=.078f*(1-h*.92f)+.004f;float bl=max(max(-z-.010f,z-up*(1-.25f*h*h)),max(x-.66f,-x-.10f));bl=max(bl,fabsf(y+.10f*max(z,0.f)*.4f)-.0125f)-.0015f;
   float sh=tcap(V{x,y,z},V{-.05f,0,.012f},V{-.30f,0,-.055f},.026f,.017f);float lx=x+.445f,lz=z+.110f;float rr=sqrtf(lx*lx*.52f+lz*lz*1.25f);float g=rr-.092f;float lp=sqrtf(g*g+y*y)-.0165f;float hd=smin(sh,lp*.80f,.022f);
   float q=smin(bl,hd,.012f);if(q<d){d=q;part=hd<bl?2:1;}}
 float pv=len(V{p.x,(p.y-.052f)*1.7f,p.z})-.024f;if(pv<d){d=pv*.6f;part=3;}return d*.62f;}
// a child's watercolor tin, lid open. pans 5 by 2
static float tinD(V p,int&part){part=1;float d=box(p-V{0,.045f,0},{.46f,.045f,.21f},.020f);d=max(d,-box(p-V{0,.075f,0},{.443f,.055f,.193f},.014f));
 for(int j=0;j<2;j++)for(int i=0;i<5;i++){V q=p-V{-.350f+.175f*i,.034f,-.092f+.184f*j};if(fabsf(q.x)>.15f||fabsf(q.z)>.15f)continue;float b=box(q,{.079f,.030f,.082f},.010f);b=max(b,-box(q-V{0,.024f,0},{.069f,.020f,.072f},.008f));if(b<d){d=b;part=2;}
   float use=hash3(i,j,4);float r2=(q.x*q.x+q.z*q.z);float pt=max(max(fabsf(q.x)-.070f,fabsf(q.z)-.073f),q.y-(.020f-.022f*use*exp(-r2*420.f)))*.7f;if(pt<d){d=pt;part=10+i+5*j;}}
 {V q=p-V{0,.088f,-.212f};float a=1.92f,c=cosf(a),s=sinf(a);V l{q.x,c*q.y+s*(-q.z)*-1.f,0};float u=-(q.z*cosf(3.14159f-a))+q.y*sinf(3.14159f-a),n=q.y*cosf(3.14159f-a)+q.z*sinf(3.14159f-a);(void)l;V m{q.x,u-.205f,n};float b=box(m,{.46f,.205f,.022f},.016f);b=max(b,-box(m-V{0,0,.020f},{.443f,.188f,.022f},.012f));if(b<d){d=b;part=3;}
  for(int i=0;i<3;i++){V w=m-V{-.29f+.29f*i,0,-.004f};float r=box(w,{.128f,.165f,.012f},.012f);r=max(r,-(len(V{w.x,w.y*.78f,w.z-.215f})-.238f));if(r<d){d=r;part=4;}}}
 return d*.80f;}
static float brushD(V p,int&part){part=1;float r=sqrtf(p.y*p.y+p.z*p.z),x=p.x;float rd=.010f+.016f*sstep(0,.16f,x)*(1-sstep(.20f,.95f,x)*.85f);float d=max(r-rd,max(-x,x-.98f));float f=max(r-(.0125f+.0045f*sstep(-.02f,-.14f,x))-.0016f*sstep(.5f,1.f,cosf((x+.03f)*260.f))*(x>-.06f?1.f:0.f),max(-.155f-x,x-.012f));if(f<d){d=f;part=2;}
 float u=clampf((-.150f-x)/.150f,0,1);float b=max(r-(.0165f+.006f*sinf(3.1416f*min(u*1.6f,1.f)))*powf(1-u,.55f),max(-.305f-x,x+.150f))*.6f;if(b<d){d=b;part=3;}return d*.82f;}
// a curl of paper the scissors dropped. a length, b width, c how tightly it rolled
static float curlD(const Obj&o,V p){float R0=o.c;V q{p.x,p.y-R0,p.z};float an=atan2f(q.x,-q.y);float lim=o.a/(2*R0);float ca=clampf(an,-lim,lim);V c{R0*sinf(ca),-R0*cosf(ca),0};float r=sqrtf((q.x-c.x)*(q.x-c.x)+(q.y-c.y)*(q.y-c.y));float w=max(fabsf(p.z+.02f*sinf(an*3))-o.b*(.6f+.4f*cosf(ca/lim*1.3f)),0.f);return (sqrtf(r*r+w*w)-.0036f)*.8f;}
// ---- episode 4: basalt, a ship, a rope. The same numbers draw the shadows in rock4.py
static const float HX=.094f;
static inline float spire(float x,float z,float cx,float cz,float R,float h){float d=sqrtf((x-cx)*(x-cx)+(z-cz)*(z-cz)*1.3f)/R;return d<1?h*(1-.34f*d*d):0.f;}
static float colH(int v,int i,int j,float&x,float&z){ // middle and height of one six-sided column, 0: none here. v: 0 his rock, 1 hers, 2 the ship after sunrise
 x=HX*1.7320508f*(i+.5f*(j&1));z=HX*1.5f*j;float h=hash3(i+40*v,j,7+v),h2=hash3(i,j+9,31+v),H=0;
 if(v==0){float r=sqrtf(x*x/.36f+z*z/.20f)+.16f*(h2-.5f);if(r>1)return 0;H=.10f+.34f*(1-r);H=max(H,spire(x,z,-.10f,0,.33f,1.50f));H=max(H,spire(x,z,.25f,.03f,.24f,.98f));H=max(H,spire(x,z,-.40f,.02f,.16f,.72f));}
 else if(v==1){float r=sqrtf(x*x/.24f+z*z/.15f)+.16f*(h2-.5f);if(r>1)return 0;H=.10f+.30f*(1-r);H=max(H,spire(x,z,.03f,0,.25f,1.74f));H=max(H,spire(x,z,-.22f,.02f,.19f,1.12f));H=max(H,spire(x,z,.29f,-.02f,.15f,.66f));}
 else{float t=x/.86f,w=.27f*sqrtf(max(0.f,1-t*t*t*t));if(fabsf(t)>1||fabsf(z)>w+.05f*(h2-.5f))return 0;H=.33f+.13f*t*t;static const float M[3][2]={{-.47f,.96f},{.04f,1.22f},{.48f,.88f}};for(auto&m:M){float d=fabsf(x-m[0]);if(fabsf(z)<.10f){if(d<.20f)H=max(H,.58f);if(d<.075f)H=max(H,m[1]);}}}
 if(v<2&&H>.5f&&h2<.20f)H*=.60f+.9f*h2;return H*(v<2?.86f+.24f*h:.93f+.14f*h);}
// every column of the three rocks, worked out once: middle, height, tilt, and where its joints are
struct Col{float x,z,H,a,b,h,k;};static const int CN=24;struct Cols{Col c[3][2*CN+1][2*CN+1];Cols(){for(int v=0;v<3;v++)for(int j=-CN;j<=CN;j++)for(int i=-CN;i<=CN;i++){Col&q=c[v][j+CN][i+CN];q.H=colH(v,i,j,q.x,q.z);q.a=hash3(i,j,3)-.5f;q.b=hash3(i,j,5)-.5f;q.h=hash3(i,j,11);q.k=1/(.15f+.07f*hash3(i,j,13));}}};static const Cols colT;
static inline V warpR(V p,int v){float q=v<2?1.f:.55f;p.x+=q*((fbm(V{p.x*1.7f+v*5.f,p.y*2.3f,p.z*1.7f},3)-.44f)*.20f-(v==0?-.030f:.045f)*p.y*p.y);p.z+=q*(fbm(V{p.z*1.9f,p.y*2.1f+v*3.f,p.x*1.9f},3)-.44f)*.16f;return p;} // the sea has been at it
static float stackD(const Obj&o,V p,int&part){part=1;int v=(int)o.a;p=warpR(p,v);int j0=(int)floorf(p.z/(HX*1.5f)+.5f);float d=.070f;
 for(int j=j0-1;j<=j0+1;j++){int i0=(int)floorf(p.x/(HX*1.7320508f)-.5f*(j&1)+.5f);for(int i=i0-1;i<=i0+1;i++){if(abs(i)>CN||abs(j)>CN)continue;const Col&q=colT.c[v][j+CN][i+CN];const float x=q.x,z=q.z,H=q.H;if(H<=0)continue;float dx=p.x-x,dz=p.z-z,qx=fabsf(dx),qz=fabsf(dz);const float a=q.a,b=q.b,h=q.h;
   float jy=(p.y+h*.37f)*q.k;int jk=(int)floorf(jy);float br=.020f*hash3(i*7+j,jk,17)*sstep(.10f,.5f,p.y/H);                                    // every drum of a column sits a little differently
   float hx=max(qx,qx*.5f+qz*.8660254f)-(HX*.8660254f-.002f-br);float tp=p.y-(H+dx*a*1.9f+dz*b*1.5f);d=smin(d,smax(hx,tp,.022f),.010f);}}
 if(d<.045f){float n=fbm(p*11.f,4)-.46f,c=fabsf(noise(p*V{23.f,9.f,23.f})-.5f);d+=n*.050f+(c-.25f)*.014f;}return d;}
static float hullW(float X,float y,float&Lb,float&Ls){Lb=.60f+.24f*clampf(y/.42f,0,1.3f);Ls=.72f+.06f*clampf(y/.40f,0,1.4f);float t=X>0?X/Lb:-X/Ls;t=clampf(t,0,1);float B=.215f*(X>0?powf(max(0.f,1-powf(t,2.6f)),.62f):1-.30f*t*t);float v=clampf(y/.30f,0,1);return B*(.22f+.78f*sqrtf(v))*(1-.22f*max(0.f,y-.30f));}
static float sheerY(float X){return .37f+.11f*X*X+.100f*sstep(-.40f,-.45f,X)+.05f*sstep(.40f,.80f,X);}
static const float MS[3][2]={{-.47f,1.16f},{.04f,1.40f},{.46f,1.08f}};   // where each mast stands, and how tall it is
static float shipD(const Obj&o,V p,int&part){part=1;float d=1e9f;auto put=[&](float e,int k){if(e<d){d=e;part=k;}};
 {float Lb,Ls,w=hullW(p.x,p.y,Lb,Ls),sh=sheerY(p.x),az=fabsf(p.z);float ends=p.x>0?(p.x-Lb)*.8f:-p.x-Ls;float e=smax(smax((az-w)*.72f,ends,.016f),max(p.y-sh,-p.y),.008f);float in=max(max((az-w)*.72f+.020f,ends+.03f),sh-.055f-p.y);e=smax(e,-in,.004f);
  float wl=fabsf(p.y-(sh-.085f))-.013f;float ws=max(max((az-w)*.72f-.010f,ends-.006f),wl);put(e,1);put(ws,2);
  if(in<.05f&&p.y<sh)put(max(max((az-w)*.72f+.012f,ends+.02f),fabsf(p.y-(sh-.058f))-.004f),5);
  put(box({p.x+.60f,p.y-.555f,p.z},{.085f,.040f,.085f},.010f),5);put(box({p.x-.24f,p.y-.375f,p.z},{.055f,.022f,.05f},.006f),5);
  put(tcap(p,{.70f,.46f,0},{1.05f,.66f,0},.017f,.008f),3);}
 const float sa=.80f,ca=.60f;
 for(int m=0;m<3;m++){float mx=MS[m][0],mh=MS[m][1];put(tcap(p,{mx,.20f,0},{mx-.02f,mh,0},.021f,.0085f),3);float qx=p.x-mx,u=qx*sa+p.z*ca,n=qx*ca-p.z*sa;if(fabsf(u)<.36f&&fabsf(n)<.20f){
   static const float S[3][4]={{.50f,.74f,.255f,.225f},{.755f,.935f,.215f,.170f},{.945f,1.060f,.160f,.120f}};float k=(mh-.06f)/1.10f;
   for(int s=0;s<3;s++){float y0=S[s][0]*k,y1=S[s][1]*k;float v=clampf((p.y-y0)/(y1-y0),0,1),hw=mixf(S[s][2],S[s][3],v)*(m==1?1.06f:.94f);float uu=clampf(u/hw,-1,1);float bl=.060f*(1-uu*uu)*(.35f+.65f*sinf(3.14159f*(.15f+.80f*(1-v))));float lo=y0+.030f*(1-uu*uu);float e=max(fabsf(n-bl-.010f)-.0045f,max(fabsf(u)-hw,max(lo-p.y,p.y-y1)))*.72f;put(e,4);
    float yd=p.y-y1-.004f,nn=n;float c=clampf(u,-hw*1.13f,hw*1.13f);put(sqrtf((u-c)*(u-c)+yd*yd+nn*nn)-.0095f*(1-.35f*fabsf(c)/hw),3);}}else if(p.y>mh*.38f&&p.y<mh+.1f)put(max(fabsf(u)-.30f,fabsf(n)-.085f),4);}
 if(d>.004f){float e=1e9f;auto L=[&](V a,V b){e=min(e,capsule(p,a,b,.0031f));};L({.44f,1.04f,0},{1.03f,.65f,0});L({.45f,.80f,0},{.84f,.545f,0});L({.02f,1.385f,0},{.440f,1.055f,0});L({-.49f,1.145f,0},{-.12f,1.02f,0});L({-.12f,1.02f,0},{.02f,1.0f,0});L({-.49f,1.12f,0},{-.77f,.56f,0});
  for(int m=0;m<3;m++){float mx=MS[m][0],mh=MS[m][1];float sg=p.z>0?1.f:-1.f;for(int k=0;k<3;k++){float X=mx-.085f+.055f*k,q,r;float w=hullW(X,sheerY(X),q,r);L({mx-.006f,mh*.44f,0},{X,sheerY(X)-.01f,sg*(w-.004f)});}}
  put(e,6);}
 {float x=p.x-.02f+.0f,yy=p.y-1.385f;float u=-x/.20f;if(u>-.05f&&u<1.05f){float z=p.z-.020f*sinf(u*7.f)*u;put(max(max(fabsf(z)-.0035f,fabsf(yy)-.034f*(1-.55f*u)),max(-u,u-1)*.2f)*.7f,7);}}
 return d;}
static float ropeD(const Obj&o,V p,int&part){part=1;float L=o.a,q=o.b,y0=o.c,x=clampf(p.x,0,L);float s=max(0.f,1-x/.42f);float yt=y0+o.leg*x/L,ys=.028f+(y0-.028f)*s*s,yc=mixf(ys,yt,q)+.0f,zc=(1-q)*(.17f*sinf(x*4.2f+.6f)-.096f)*sstep(0,.35f,x)*(1+.25f*x);float dy=p.y-yc,dz=p.z-zc,r=sqrtf(dy*dy+dz*dz);float a=atan2f(dy,dz);float R=.0235f+.0045f*cosf(3*a+x*62.f);float d=max(r-R,max(-p.x,p.x-L))*.55f;
 {V k{p.x-.03f,p.y-y0,p.z};float t=sqrtf(k.x*k.x*1.4f+k.y*k.y)-.040f;d=min(d,(sqrtf(t*t+k.z*k.z)-.021f)*.7f);}return d;}
// ---------- props for episode 5
// a wooden stand with two square glass inkwells
static float inkstD(V p,int&part){part=1;float d=box({p.x,p.y-.055f,p.z},{.86f,.055f,.36f},.022f);d=smin(d,box({p.x,p.y-.122f,p.z},{.79f,.022f,.305f},.012f),.014f);{float g=sqrtf((p.y-.166f)*(p.y-.166f)+(p.z-.225f)*(p.z-.225f))-.042f;d=smax(d,-max(g,fabsf(p.x)-.62f),.008f);}
 {float b=len(V{p.x,(p.y-.205f),p.z+.03f})-.050f;b=smin(b,cyl2(sqrtf(p.x*p.x+(p.z+.03f)*(p.z+.03f)),p.y,.085f,.13f,.165f,.012f),.03f);if(b<d){d=b;part=3;}}
 for(float s:{-.44f,.44f}){V q{p.x-s,p.y,p.z+.03f};float r=sqrtf(q.x*q.x+q.z*q.z);float g=box({q.x,q.y-.272f,q.z},{.158f,.130f,.158f},.040f);float b=max(fabsf(q.x),fabsf(q.z));g=max(g,(b*.80f+(q.y-.272f)*.60f)-.200f);if(g<d){d=g;part=2;}
  float n=max(cyl2(r,q.y,.092f,.385f,.450f,.012f),-(r-.066f));n=min(n,sqrtf((r-.086f)*(r-.086f)+(q.y-.392f)*(q.y-.392f))-.016f);if(n<d){d=n;part=3;}float k=max(r-.07f,fabsf(q.y-.405f)-.012f);if(k<d){d=k;part=4;}}
 return d*.9f;}
// a dip pen, standing on its nib. a 0: black lacquer, 1: red wood, 2: a burnt match
static float penD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);if(o.a>1.5f){float d=max(max(fabsf(p.x),fabsf(p.z))-.011f,max(-p.y,p.y-.46f));float h=len(V{p.x,(p.y-.46f)*.7f,p.z})-.018f;if(h<d){d=h;part=4;}return d*.9f;}
 const float L=1.46f;float t=clampf((p.y-.20f)/(L-.20f),0,1);float R=.040f*(1-.62f*t)+.008f*expf(-(t-.10f)*(t-.10f)*90.f);float d=smax(r-R,max(.20f-p.y,p.y-L),.008f);float f=cyl2(r,p.y,.043f,.155f,.262f,.006f);f=min(f,sqrtf((r-.042f)*(r-.042f)+(p.y-.245f)*(p.y-.245f))-.006f);if(f<d){d=f;part=3;}
 float u=clampf(p.y/.17f,0,1);float n=max(sqrtf(p.x*p.x+(p.z+.012f)*(p.z+.012f))-.030f*powf(u,.75f)-.002f,max(-p.y,p.y-.17f))*.8f;if(n<d){d=n;part=2;}return d*.8f;}
// a tin mug with enamel on it
static float mugD(V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=max(cyl2(r,p.y,.330f,0,.660f,.034f),-max(r-.306f,.045f-p.y));float rim=sqrtf((r-.324f)*(r-.324f)+(p.y-.662f)*(p.y-.662f))-.018f;if(rim<d){d=rim;part=2;}
 float hx=p.x-.330f,hy=p.y-.355f;float h=sqrtf(hx*hx*.86f+hy*hy);float e=max(sqrtf((h-.185f)*(h-.185f)+p.z*p.z*.45f)-.022f,-(r-.318f));if(e<d){d=e;part=3;}return d*.85f;}
// a mantel clock with shoulders like a hat. b: hour hand, c: minute hand, in turns
static float clkD(const Obj&o,V p,int&part){part=1;float x=fabsf(p.x),rr=sqrtf(p.x*p.x+(p.y-.480f)*(p.y-.480f));float s=max((p.y-(.135f+.40f*expf(-x*x/.155f)))*.62f,x-.90f);float d2=smin(rr-.365f,s,.11f);float d=smax(max(d2,.10f-p.y),fabsf(p.z)-.170f,.040f);
 d=min(d,box({p.x,p.y-.082f,p.z},{.985f,.036f,.232f},.014f));for(float a:{-.86f,.86f})for(float b:{-.15f,.15f}){float f=len(V{p.x-a,(p.y-.026f)*1.1f,p.z-b})-.030f;if(f<d){d=f;part=3;}}
 float bz=sqrtf((rr-.306f)*(rr-.306f)+(p.z-.176f)*(p.z-.176f))-.024f;if(bz<d){d=bz;part=3;}float di=max(rr-.302f,fabsf(p.z-.172f)-.010f);if(di<d){d=di;part=2;}
 for(int i=0;i<2;i++){float a=(i?o.c:o.b)*6.2831853f,L=i?.245f:.165f,w=i?.0085f:.0135f;float u=p.x*sinf(a)+(p.y-.480f)*cosf(a),v=p.x*cosf(a)-(p.y-.480f)*sinf(a);float k=clampf(u/L,0,1);float h=max(fabsf(v)-w*(1.15f-.85f*k),max(-.05f-u,u-L));h=max(h,fabsf(p.z-(i?.204f:.194f))-.0040f);if(h<d){d=h;part=4;}}
 {float h=max(rr-.018f,fabsf(p.z-.198f)-.014f);if(h<d){d=h;part=3;}}return d*.86f;}
// a shallow enamel plate; a: how much ash lies on it
static float dishD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=cyl2(r,p.y,.63f,0,.020f,.009f);{float ex=.18f,ey=.082f,qx=r-.60f,qy=p.y-.014f;float t=clampf((qx*ex+qy*ey)/(ex*ex+ey*ey),0,1);float e=sqrtf((qx-ex*t)*(qx-ex*t)+(qy-ey*t)*(qy-ey*t))-.011f;if(e<d)d=e;float k=sqrtf((r-.785f)*(r-.785f)+(p.y-.098f)*(p.y-.098f))-.015f;if(k<d){d=k;part=2;}}
 if(o.a>.02f&&r<.62f){float n=fbm(V{p.x*9.f,2,p.z*9.f},4),n2=noise(V{p.x*31.f,5,p.z*31.f});float h=.018f+o.a*(.150f*max(0.f,n-.30f)+.030f*n2)*sstep(.56f,.15f,sqrtf(p.x*p.x*.55f+p.z*p.z*2.4f));float a=(p.y-h)*.42f;if(a<d&&h>.024f){d=a;part=3;}}return d;}
static float burnY(const Obj&o,float x){return o.b*(1.06f-1.02f*o.leg)+.16f*(noise(V{x*3.1f,o.leg*2.f,1})-.5f)+.07f*(noise(V{x*11.f,o.leg*5.f,4})-.5f)+.028f*(noise(V{x*37.f,2,2})-.5f)-.10f*x*x;}
// ---- episode 7: an enamel colander, a painted chair, a roast, clay roosters, a candle that burns down, oranges and walnuts
static float colD(V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z),R=.70f,l=len(p);float d=fabsf(l-R)-.013f;d=max(d,p.y+.004f);
 float pol=atan2f(r,-p.y),dp=.168f;int k=(int)floorf(pol/dp+.5f);if(k>=0&&k<=7){float pk=k*dp,sp=sinf(pk),cp=-cosf(pk);int n=k==0?1:(int)floorf(6.2831853f*sp/.185f+.5f);float an=atan2f(p.z,p.x),st=6.2831853f/n,of=(k&1)*.5f;float j=floorf(an/st-of+.5f)+of;float a=j*st;V c{sp*cosf(a),cp,sp*sinf(a)};float hd=len(p*(1/max(l,1e-4f))-c)*R;d=max(d,(.030f-hd)*.9f);}
 float rm=sqrtf((r-R-.008f)*(r-R-.008f)+p.y*p.y)-.026f;if(rm<d){d=rm;part=2;}float f=max(fabsf(r-.30f-.04f*(-p.y-.62f))-.014f,max(-p.y-.755f,p.y+.62f));if(f<d){d=f;part=2;}
 float hx=fabsf(p.x)-R-.030f,hz=p.z;float t=sqrtf(hx*hx*1.9f+hz*hz);float h=sqrtf((t-.17f)*(t-.17f)+(p.y+.02f)*(p.y+.02f))-.024f;h=max(h,-hx-.02f);if(h<d){d=h;part=2;}return d*.85f;}
// o.a: 0 whole, 1 one leg gone, 2 only that leg, lying along x
static float chairD(const Obj&o,V p,int&part){part=1;if(o.a>1.5f){float w=.030f+.008f*sinf(p.x*24.f)*sstep(.05f,.2f,p.x)*sstep(.42f,.3f,p.x);float d=capsule(p,{0,.034f,0},{.47f,.034f,0},w);float sp=len(V{(p.x-.50f)*.45f,p.y-.036f,p.z})-.020f-.010f*noise(p*40.f);if(sp<d){d=sp;part=3;}return d*.7f;}
 float ax=fabsf(p.x),d=1e9f;auto leg=[&](float x,float z,float x1,float z1){float t=clampf(p.y/.50f,0,1);V c{mixf(x,x1,t),0,mixf(z,z1,t)};float r=.030f+.007f*sinf(p.y*24.f)*sstep(.05f,.16f,p.y)*sstep(.44f,.34f,p.y);float e=max(sqrtf((p.x-c.x)*(p.x-c.x)+(p.z-c.z)*(p.z-c.z))-r,max(-p.y,p.y-.52f));d=min(d,e*.9f);};
 leg(-.30f,.27f,-.265f,.235f);if(o.a<.5f)leg(.30f,.27f,.265f,.235f);else{float e=len(V{p.x-.265f,(p.y-.47f)*.6f,p.z-.235f})-.026f-.012f*noise(p*40.f);if(e<d){d=e;part=3;}}leg(-.29f,-.27f,-.25f,-.23f);leg(.29f,-.27f,.25f,-.23f);
 d=min(d,capsule({ax,p.y,p.z},{0,.20f,.255f},{o.a>.5f&&p.x>0?-.05f:.285f,.20f,.255f},.017f));d=min(d,capsule({ax,p.y,p.z},{.283f,.26f,-.25f},{o.a>.5f&&p.x>0?.28f:.283f,.26f,o.a>.5f&&p.x>0?.02f:.25f},.016f));d=min(d,capsule({ax,p.y,p.z},{0,.17f,-.255f},{.28f,.17f,-.255f},.016f));
 float sx=p.x/(1+.10f*(p.z/.28f));float s=box({sx,p.y-.515f+.012f*(1-(p.x*p.x+p.z*p.z)*9.f),p.z},{.292f,.030f,.272f},.026f);{float u=fabsf(sx),v=fabsf(p.z)*1.07f;float g=u>v?p.x:p.z;(void)g;float q=u>v?u:v;s-=.006f*sinf(q*150.f);}s*=.8f;if(s<d){d=s;part=2;}
 V a{.258f,.50f,-.235f},b{.285f,1.20f,-.375f};float bk=tcap({ax,p.y,p.z},a,b,.031f,.026f);{float k=len(V{ax-.286f,(p.y-1.235f)*.8f,p.z+.380f})-.036f;bk=min(bk,k);}
 for(int i=0;i<3;i++){float y=.72f+.19f*i,z=-.235f-.20f*(y-.50f);float cz=z-.045f*(1-(p.x/.28f)*(p.x/.28f));float arc=y+.030f*cosf(p.x*5.2f);float e=box({p.x,p.y-arc,p.z-cz},{.268f,.052f+(i==2?.018f:0.f),.013f},.012f);bk=min(bk,e*.85f);}if(bk<d){d=bk;part=1;}return d*.85f;}
// o.a: 0 the leg of pork, 1 only its bone
static float roastD(const Obj&o,V p,int&part){float bo;if(o.a>.5f){V q=p;bo=tcap(q,{-.38f,.070f,.03f},{.46f,.085f,-.03f},.050f,.036f);bo=smin(bo,len(q-V{-.45f,.085f,.07f})-.070f,.05f);bo=smin(bo,len(q-V{-.46f,.080f,-.03f})-.062f,.05f);bo=smin(bo,len(q-V{.52f,.090f,.0f})-.058f,.05f);bo=smin(bo,len(q-V{.53f,.085f,-.09f})-.045f,.05f);part=2;float m=len(V{(p.x+.10f)*.55f,(p.y-.085f)*1.1f,p.z})-.072f-.035f*noise(p*14.f);if(m<bo){part=1;return min(m,bo)*.6f;}return bo*.8f;}
 part=1;V q=p-V{-.06f,.265f,0};float k=len(V{q.x/.50f,q.y/.265f,q.z/.31f});float d=(k-1)*.265f;d=smin(d,tcap(p,{.26f,.24f,0},{.60f,.30f,0},.16f,.075f),.14f);
 float u=p.x*.80f+p.z*.62f,v=p.x*.80f-p.z*.62f;float g=min(fabsf(u*7.2f-floorf(u*7.2f)-.5f),fabsf(v*7.2f-floorf(v*7.2f)-.5f));d+=.020f*sstep(.13f,.0f,g)*sstep(.10f,.26f,p.y)*sstep(.55f,.36f,p.x);d-=.008f*fbm(p*16.f,3);
 bo=tcap(p,{.54f,.30f,0},{.84f,.345f,0},.042f,.036f);bo=smin(bo,len(p-V{.88f,.370f,.035f})-.058f,.04f);bo=smin(bo,len(p-V{.89f,.345f,-.045f})-.050f,.04f);if(bo<d){d=bo;part=2;}return d*.62f;}
// o.a: 0 white, 1 red, 2 black
static float roosD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=cyl2(r,p.y,.235f,0,.055f,.022f);d=smin(d,tcap(p,{0,.05f,0},{.0f,.36f,0},.155f,.085f),.05f);
 V q=p-V{-.02f,.60f,0};float b=(len(V{q.x/.37f,q.y/.265f,q.z/.215f})-1)*.215f;d=smin(d,b,.07f);d=smin(d,tcap(p,{.16f,.68f,0},{.31f,1.06f,0},.175f,.098f),.09f);d=smin(d,len(p-V{.335f,1.115f,0})-.118f,.04f);
 {float wg=(len(V{(p.x+.05f)/.23f,(p.y-.60f)/.135f,(fabsf(p.z)-.175f)/.065f})-1)*.065f;d=smin(d,wg,.02f);}
 float e=tcap(p,{.42f,1.12f,0},{.565f,1.085f,0},.044f,.010f);if(e<d){d=e;part=3;}
 float c=1e9f;static const float K[4][3]={{.235f,1.245f,.050f},{.310f,1.290f,.060f},{.390f,1.275f,.055f},{.450f,1.225f,.040f}};for(auto&k:K)c=smin(c,len(V{p.x-k[0],p.y-k[1],p.z*1.9f})-k[2],.03f);c=smin(c,len(V{(p.x-.425f)*1.3f,(p.y-.990f)*.75f,p.z*1.7f})-.056f,.01f);if(c<d){d=smin(d,c,.012f);part=2;}
 float t=1e9f;static const float T[5][4]={{-.40f,1.16f,-.60f,1.06f},{-.56f,1.06f,-.74f,.90f},{-.64f,.92f,-.80f,.74f},{-.62f,.78f,-.76f,.58f},{-.54f,.66f,-.66f,.48f}};for(auto&k:T){V a{-.22f,.66f,0},m{k[0],k[1],0},g{k[2],k[3],0};V w{p.x,p.y,p.z*1.55f};t=min(t,min(tcap(w,a,m,.085f,.066f),tcap(w,m,g,.066f,.030f)));}if(t<d-.004f)part=4;d=smin(d,t,.03f);return d*.72f;}
// o.a: how high the candle still is. o.b: 1 lit
static float candD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=cyl2(r,p.y,.40f,0,.030f,.012f);d=smin(d,sqrtf((r-.40f)*(r-.40f)+(p.y-.050f)*(p.y-.050f))-.026f,.02f);d=smin(d,cyl2(r,p.y,.120f,.02f,.17f,.012f),.04f);d=min(d,cyl2(r,p.y,.150f,.155f,.182f,.010f));{float a=sqrtf((p.x-.50f)*(p.x-.50f)+(p.y-.085f)*(p.y-.085f))-.085f;d=min(d,sqrtf(a*a+p.z*p.z)-.022f);}
 float an=atan2f(p.z,p.x),T=.17f+o.a,done=1-clampf(o.a/1.15f,0,1);float top=T+.022f*sinf(an*2.f+.6f)-.040f*sstep(.07f,.0f,r);float w=max(r-.092f-.006f*sinf(p.y*13.f)-.016f*sstep(.55f,.9f,noise(V{an*2.2f,p.y*1.1f,3}))*sstep(.10f,.5f,p.y),max(p.y-top,.12f-p.y));
 for(int i=0;i<7;i++){float a0=i*.93f+.4f,L=.10f+.32f*hash3(i,3,1)+.25f*done;float dx=cosf(a0)*.098f,dz=sinf(a0)*.098f;float y1=max(.16f,T-.03f-L);w=smin(w,tcap(p,{dx,T-.03f,dz},{dx*1.05f,y1,dz*1.05f},.013f,.022f),.02f);}
 if(done>.02f){float R=.13f+.17f*done+.035f*sinf(an*3.f+1.f)+.022f*sinf(an*5.f);float pl=cyl2(r,p.y,R,.05f,.075f+.035f*done,.030f);w=smin(w,pl,.09f);w=smin(w,tcap(p,{0,.08f,0},{0,.17f+.05f*done,0},.12f+.05f*done,.098f),.08f);}if(w<d){d=w;part=2;}
 float wk=capsule(p,{0,T-.05f,0},{.012f,T+.065f,.004f},.010f);if(wk<d){d=wk;part=3;}if(o.b>.5f){V q=p-V{.012f+.02f*o.c*max(0.f,p.y-T-.05f)*4.f,T+.055f,.004f};float h=clampf(q.y/.200f,0,1);float fr=.040f*powf(sinf(3.14159f*powf(h,.62f)),.8f);float f=max(sqrtf(q.x*q.x+q.z*q.z)-fr,max(-q.y,q.y-.200f))*.6f;if(f<d){d=f;part=4;}}return d*.8f;}
// o.a: 0 bare, 1 with its leaf
static float orangD(const Obj&o,V p,int&part){part=1;p.y-=.245f;float r=len(p);float d=r-.25f+.010f*sstep(.10f,.0f,sqrtf(p.x*p.x+p.z*p.z))*(p.y>0?1.f:0.f);if(r<.27f)d+=.0025f*noise(p*62.f);{float s=len(V{p.x,(p.y-.243f)*1.6f,p.z})-.024f;if(s<d){d=s;part=2;}}
 if(o.a>.5f){V q{p.x-.03f,p.y-.262f,p.z};float u=clampf(q.x/.34f,0,1);float w=.082f*powf(sinf(3.14159f*powf(u,.8f)),.8f)+.004f;float y=.075f*u-.18f*u*u;float l=max(max(fabsf(q.z)-w,fabsf(q.y-y-.25f*fabsf(q.z))-.005f),max(-q.x,q.x-.34f))*.6f;if(l<d){d=l;part=3;}}return d*.9f;}
// o.a: 0 whole, 1 an empty half
static float walnD(const Obj&o,V p,int&part){part=1;V q=p-V{0,.115f,0};auto sh=[&](V q,float k){float a=atan2f(q.y,q.z),n=noise(V{q.x*13.f,sinf(a)*7.f,cosf(a)*7.f})-.5f+.45f*(noise(V{q.x*30.f,sinf(a)*15.f,cosf(a)*15.f})-.5f);return (len(V{q.x/.150f,q.y/.122f,q.z/.118f})-k)*.118f-.013f*n;};if(o.a<.5f){float d=sh(q,1);d=min(d,max(fabsf(q.y)-.012f,sqrtf(q.x*q.x*.62f+q.z*q.z)-.126f));return d*.7f;}
 float d=max(max(sh(q,1),q.y),-sh(q,.86f));if(sh(q,.88f)<.004f)part=2;float m=max(max(fabsf(q.x+.02f)-.008f,q.y+.02f),sh(q,.9f));if(m<d){d=m;part=2;}return d*.7f;}
static float forkD(V p,int&part){part=1;float d=box({p.x-.24f,p.y-.040f,p.z},{.24f,.028f,.034f},.020f);part=2;float n=tcap(p,{.46f,.042f,0},{.74f,.050f,0},.020f,.022f);n=smin(n,box({p.x-.80f,p.y-.048f,p.z},{.045f,.012f,.070f},.012f),.03f);for(float z:{-.062f,.062f})n=min(n,tcap(p,{.82f,.048f,z},{1.16f,.070f,z*.90f},.013f,.005f));if(n<d){d=n;part=1;}return d*.85f;}
// ---- episode 8: a house that is only a front, a glove, a plane tree leaf, a railway lamp, coal, a shovel, bricks, coins
// o.a: how far the painted windows have run in the rain. o.b: 0 the front with wooden props behind it, 1 the front alone, 2 a whole house
static float houseD(const Obj&o,V p,int&part){part=1;float D=o.b>1.5f?.86f:.17f;float back=o.b<.5f?1.02f:D+.02f;float tp=o.b>1.5f?2.30f:1.97f;float ou=box({p.x,p.y-tp*.5f,p.z-(.31f-back)*.5f},{.70f,tp*.5f+.01f,(.31f+back)*.5f},.0f);if(ou>.05f)return ou*.95f;
 float h=o.tex.s(clampf(.5f+p.x/1.36f,.004f,.996f),clampf(1-p.y/1.96f,.004f,.996f),0);float z=p.z-(.02f+.26f*h);float fr=max(max(fabsf(p.x)-.68f,p.y-1.955f),max(z*.24f,-p.z-.02f));fr=max(fr,-p.y);float d=fr;
 float bd=box({p.x,p.y-.955f,p.z+D*.5f},{.672f,.955f,D*.5f},.010f);if(bd<d){d=bd;part=2;}
 if(p.y<.76f&&p.x<.10f){auto slab=[&](float x0,float x1,float y0,float y1,float z1){return box({p.x-(x0+x1)*.5f,p.y-(y0+y1)*.5f,p.z-(z1-.02f)*.5f},{(x1-x0)*.5f,(y1-y0)*.5f,(z1+.02f)*.5f},.004f);};
  float pr=min(min(slab(-.64f,0,0,.035f,.262f),slab(-.60f,-.04f,.035f,.070f,.232f)),min(slab(-.64f,0,.585f,.660f,.240f),slab(-.66f,.02f,.655f,.688f,.268f)));
  for(float cx:{-.56f,-.08f}){float qx=p.x-cx,qz=p.z-.176f,r=sqrtf(qx*qx+qz*qz);if(r<.12f){float R=.043f-.005f*(p.y-.07f);float fl=r<.07f?.0042f*powf(fabsf(cosf(atan2f(qz,qx)*8.f)),6.f):0.f;float c=max((r-R+fl)*.8f,max(p.y-.565f,.07f-p.y));c=min(c,box({qx,p.y-.084f,qz},{.053f,.014f,.053f},.004f));c=min(c,sqrtf((r-.043f)*(r-.043f)+(p.y-.108f)*(p.y-.108f))-.010f);c=min(c,sqrtf((r-.041f)*(r-.041f)+(p.y-.545f)*(p.y-.545f))-.007f);c=min(c,box({qx,p.y-.573f,qz},{.053f,.013f,.053f},.004f));pr=min(pr,c);}else pr=min(pr,r-.085f);}
  if(pr<d){d=pr;part=6;}}
 if(o.b>1.5f){float rf=max(max((p.y-1.90f)-.36f*(1-fabsf(p.x)/.66f),1.88f-p.y)*.85f,max(fabsf(p.x)-.66f,max(p.z+.10f,-p.z-D)));if(rf<d){d=rf;part=4;}float ch=box({fabsf(p.x)-.52f,p.y-2.06f,p.z+.48f},{.085f,.20f,.13f},.012f);if(ch<d){d=ch;part=5;}}
 if(o.b<.5f){float x=fabsf(p.x)-.40f;V q{x,p.y,p.z};auto beam=[&](V a,V b,float w){V ba=b-a;float L=len(ba);V e=ba*(1/L);V r=q-a;float u=dot(r,e);V n{0,-e.z,e.y};float dd=max(max(fabsf(r.x)-w,fabsf(dot(r,n))-w),max(-u,u-L));if(dd<d){d=dd;part=3;}};beam({0,1.42f,-.15f},{0,.03f,-.98f},.034f);beam({0,.80f,-.15f},{0,.03f,-.62f},.030f);beam({0,.035f,-.15f},{0,.035f,-1.0f},.034f);}
 return d*.92f;}
// lies on its back, fingers along +x. o.a: 1 a long white evening glove
static float gloveD(const Obj&o,V p,int&part){part=1;p.y-=.012f*sinf(p.x*9.f+1.f)*sinf(p.z*7.f);float sq=o.a>.5f?2.3f:1.55f;V q{p.x,p.y*sq,p.z};float d=len(V{max(fabsf(q.x+.01f)-.125f,0.f),max(q.y-.07f,0.f)+min(q.y-.07f,0.f),max(fabsf(q.z)-.075f,0.f)})-.068f;
 static const float F4[4][4]={{-.105f,.36f,-.155f,.036f},{-.036f,.43f,-.045f,.038f},{.034f,.405f,.062f,.037f},{.100f,.325f,.170f,.033f}};for(auto&f:F4){d=smin(d,min(capsule(q,{.10f,.070f,f[0]},{.24f,.092f,f[0]*1.18f},f[3]),capsule(q,{.24f,.092f,f[0]*1.18f},{f[1],.058f,f[2]},f[3]*.96f)),.032f);}
 d=smin(d,min(capsule(q,{-.06f,.075f,-.10f},{.06f,.090f,-.205f},.044f),capsule(q,{.06f,.090f,-.205f},{.155f,.062f,-.245f},.037f)),.040f);
 float L=o.a>.5f?.62f:.30f;float u=clampf((-p.x-.08f)/L,0,1);float w=.112f+.030f*u+(o.a>.5f?.0f:.030f*u*u);float t=.060f-.014f*u;V c{max(-p.x-.08f-L,p.x+.08f),q.y-.066f,q.z};float r=sqrtf(c.y*c.y*2.6f+c.z*c.z);float cf=max(r-w,c.x);cf=max(cf,-max(r-w+.016f,-(-p.x-.08f-L*.72f)));(void)t;d=smin(d,cf,.030f);
 d+=(o.a>.5f?.010f:.0045f)*sinf(p.x*(o.a>.5f?30.f:26.f)+5.f*noise(V{p.x*4.f,1,p.z*7.f}))*sstep(.02f,-.20f,p.x);return max(d*(o.a>.5f?.38f:.52f),-p.y-.002f);}
static float leafR(float a){float b=0;static const float L[5][3]={{0,1.f,.52f},{.92f,.88f,.46f},{-.92f,.88f,.46f},{1.88f,.62f,.40f},{-1.88f,.62f,.40f}};for(auto&l:L){float e=(a-l[0])/l[2];b=max(b,l[1]*(1.f-.50f*powf(min(fabsf(e),1.6f),.85f)));}return max(b,.44f)+.050f*fabsf(sinf(a*9.f))-.02f;}
static float leafY(const Obj&o,V p){float r2=p.x*p.x+p.z*p.z;return .018f+.16f*r2+.09f*r2*sinf(atan2f(p.z,p.x)*3.f+o.seed)+.022f*fabsf(sinf(atan2f(p.z,p.x)*2.6f));}
static float leafD(const Obj&o,V p,int&part){part=1;float a=atan2f(p.z,p.x),r=sqrtf(p.x*p.x+p.z*p.z);float R=.42f*leafR(a);float d=max((fabsf(p.y-leafY(o,p))-.0045f)*.55f,(r-R)*.42f);float s=capsule(p,{-.10f,.022f,0},{-.52f,.05f,.06f},.0085f);if(s<d){d=s;part=2;}return d;}
// a railway hand lamp. o.a: how far its handle has swung
static float lampD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=cyl2(r,p.y,.285f,.03f,.60f,.016f);d=min(d,cyl2(r,p.y,.325f,0,.060f,.014f));for(float y:{.11f,.55f})d=smin(d,sqrtf((r-.287f)*(r-.287f)+(p.y-y)*(p.y-y))-.010f,.016f);
 {float cn=max((p.y-.60f)*.80f+(r-.285f)*.62f-.0f,max(.59f-p.y,p.y-.80f));d=min(d,cn);d=min(d,cyl2(r,p.y,.120f,.74f,.90f,.012f));float lid=len(V{p.x,(p.y-.90f)*1.7f,p.z})-.155f;lid=max(lid,.895f-p.y);d=min(d,lid);if(p.y>.76f&&p.y<.87f){float a=atan2f(p.z,p.x),k=floorf(a/.7854f+.5f)*.7854f;V c{.120f*cosf(k),.815f,.120f*sinf(k)};d=max(d,.024f-len(p-c));}}
 V l{p.x,p.y-.315f,p.z};float lr=sqrtf(l.x*l.x+l.y*l.y);float tb=max(lr-.190f,max(l.z-.335f,-l.z));if(tb<d){d=tb;part=3;}float rg=sqrtf((lr-.176f)*(lr-.176f)+(l.z-.338f)*(l.z-.338f))-.024f;if(rg<d){d=rg;part=3;}float ln=max(len(V{l.x,l.y,l.z-.19f})-.225f,.30f-l.z);if(ln<d){d=ln;part=2;}
 {float a=atan2f(p.x,p.z);float pl=max(max(fabsf(a)*.285f-.150f,fabsf(p.y-.545f)-.0f),fabsf(r-.285f)-.0f);(void)pl;V q{a*.29f,p.y-.548f,r-.287f};float pb=box(q,{.158f,.040f,.010f},.004f);if(p.z>0&&pb<d){d=pb;part=4;}}
 {float c=cosf(o.a),s=sinf(o.a);V q{p.x,c*(p.y-.62f)+s*p.z,-s*(p.y-.62f)+c*p.z};float t=sqrtf(q.x*q.x*.80f+max(q.y,0.f)*max(q.y,0.f)*.62f);float w=sqrtf((t-.292f)*(t-.292f)+q.z*q.z)-.0125f;w=max(w,-q.y-.02f);if(w*.8f<d){d=w*.8f;part=5;}for(float x:{-.32f,.32f}){float e=len(V{p.x-x,p.y-.62f,p.z})-.026f;if(e<d){d=e;part=3;}}}
 for(float x:{-1.f,1.f}){float a=x*1.5708f;(void)a;V q{p.x*x-.30f,p.y-.36f,p.z};float t=sqrtf(max(q.x,0.f)*max(q.x,0.f)*1.6f+q.y*q.y);float w=(sqrtf((t-.120f)*(t-.120f)+q.z*q.z)-.011f)*.8f;w=max(w,-q.x-.02f);if(w<d){d=w;part=5;}}
 return d*.86f;}
static float coalD(const Obj&o,V p,int&part){part=1;float d=-1e9f;for(int i=0;i<13;i++){float u=2*hash3(i,o.seed,1)-1,a=6.2831853f*hash3(i,o.seed,2),s=sqrtf(max(0.f,1-u*u));V n{s*cosf(a),u,s*sinf(a)};d=smax(d,dot(p,n)-(.56f+.34f*hash3(i,o.seed,3)),.035f);}d+=.030f*(noise(p*5.f+V{(float)o.seed,0,0})-.5f);return max(d*.86f,len(p)-1.15f);}
// a stoker's shovel, handle along +x
static float shovD(const Obj&o,V p,int&part){part=1;float y0=.035f+.10f*sstep(.0f,1.25f,p.x)*1.f;float d=len(V{max(-p.x,max(p.x-1.18f,0.f)),p.y-y0,p.z})-(.030f+.006f*sstep(.9f,1.15f,p.x));{V q{p.x-1.30f,p.y-.135f,p.z};float t=sqrtf(q.x*q.x+q.z*q.z*.62f);float g=sqrtf((t-.108f)*(t-.108f)+q.y*q.y)-.024f;d=smin(d,g*.85f,.03f);}
 V b{p.x+.33f,p.y,p.z};float w=.255f-.03f*sstep(.1f,-.3f,b.x);float fl=.012f+.13f*powf(clampf(fabsf(b.z)/w,0,1),4.f)*sstep(-.36f,-.16f,b.x)+.11f*sstep(.20f,.32f,b.x);float pan=max(fabsf(b.y-fl)-.008f,max(fabsf(b.x)-.335f,fabsf(b.z)-w));pan*=.62f;if(pan<d){d=pan;part=2;}float sk=capsule(p,{-.10f,.045f,0},{.30f,.062f,0},.044f);if(sk<d){d=sk;part=2;}return d;}
static float brickD(const Obj&o,V p,int&part){part=1;float hl=o.a>.5f?.12f:.225f;V q=p;if(o.a>.5f)q.x+=.075f*(noise(V{o.seed*3.f,p.y*9.f,p.z*9.f})-.5f);float d=box(q,{hl,.072f,.108f},.012f);d+=.020f*max(0.f,noise(p*13.f+V{(float)o.seed*2.f,0,0})-.60f)*3.f;return d*(o.a>.5f?.55f:.8f);}
// o.a coins on one pile
static float coinsD(const Obj&o,V p,int&part){part=1;int n=(int)o.a;float H=.0285f;int j=(int)floorf(p.y/H);float d=1e9f;for(int i=max(0,j-1);i<=min(n-1,j+1);i++){float dx=.022f*(hash3(i,o.seed,4)-.5f)*2.f,dz=.022f*(hash3(i,o.seed,5)-.5f)*2.f;float r=sqrtf((p.x-dx)*(p.x-dx)+(p.z-dz)*(p.z-dz));d=min(d,cyl2(r,p.y-i*H,.150f,.0012f,H-.0008f,.0045f));}if(j>n)d=min(d,max(p.y-n*H,sqrtf(p.x*p.x+p.z*p.z)-.175f));if(j<-1)d=min(d,-p.y);return d*.85f;}
// ---- episode 9: a stump, an axe, pine cones, a knitted cap, a coffee pot, a storm lantern, a compass, logs, black hair
static float stumpD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z),an=atan2f(p.z,p.x),cx=r>1e-4f?p.x/r:1,cz=r>1e-4f?p.z/r:0;float H=.60f+.05f*p.x+.010f*noise(V{p.x*5.f,1,p.z*5.f});float y=max(p.y,0.f);
 float root=.20f*expf(-y*6.5f)*(.35f+.65f*sstep(-.2f,1.f,sinf(an*5.f+.9f+.8f*sinf(an*2.f))));float q=an*17.f+3.4f*noise(V{cx*2.6f+5,y*2.2f,cz*2.6f+5});float bark=.046f*powf(fabsf(sinf(q)),.7f)*(.6f+.6f*noise(V{cx*7.f+9,y*5.f,cz*7.f+9}))+.020f*fbm(V{cx*12.f+9,y*12.f,cz*12.f+9},3);
 float d=smax((r-(.545f+root+bark-.03f*y))*.62f,p.y-H,.012f);return max(d,-p.y);}
static float axeD(V p,int&part){part=1;float x=p.x;float cy=.045f*sinf(x*3.2f)-.05f*x*x;float w=mixf(.052f,.042f,sstep(.0f,.9f,x))+.030f*sstep(1.30f,1.50f,x);V h{x-clampf(x,-.12f,1.50f),(p.y-.30f-cy)/1.f,p.z*1.55f};float d=(len(h)-w)*.62f;
 float y=p.y-.30f;float u=clampf((.12f-y)/.44f,0,1);float hw=mixf(.082f,.185f,u*u)-.0f;float ed=-.32f+.55f*x*x*1.6f;float th=mixf(.064f,.004f,sstep(.18f,1.f,u));float e=max(max(fabsf(x)-hw,fabsf(p.z)-th),max(y-.125f,ed-y));e*=.7f;if(e<d){d=e;part=2;}return d;}
// lies on its side, the tip to the right
static float coneD(const Obj&o,V p,int&part){part=1;float y=p.y-.135f;float u=clampf((p.x+.27f)/.54f,0,1);float R=.150f*powf(max(0.f,sinf(3.14159f*powf(u*.93f+.05f,.70f))),.72f)+.012f;float r=sqrtf(p.z*p.z+y*y),a=atan2f(y,p.z);float b=u*9.f,j=floorf(b),fb=b-j;float q=a*8.f/6.2831853f+.5f*(((int)j)&1);float fa=fabsf(q-floorf(q)-.5f)*2.f;
 float s=sqrtf(max(0.f,1.f-fa*fa))*(.25f+.75f*fb);if(s<.34f)part=2;float d=max(r-R*(.66f+.46f*s),fabsf(p.x)-.275f);float st=capsule(p,{-.25f,.135f,0},{-.33f,.13f,.01f},.022f)*2.f;if(st<d){d=st;part=2;}return d*.42f;}
// a knitted cap somebody lost. Its brim is rolled, its top has fallen over a little
static float wcapD(const Obj&o,V p,int&part){part=1;float sl=.16f*sstep(.18f,.60f,p.y);V q=p-V{sl,0,sl*.35f};float an=atan2f(q.z,q.x),r=sqrtf(q.x*q.x+q.z*q.z);float fo=.020f*sinf(an*3.f+1.f)+.016f*sinf(an*5.f+p.y*8.f);V e{q.x/(.43f+fo),(p.y-.08f)/.46f,q.z/(.41f+fo)};float l=len(e);float d=(l-1)*.38f+.0050f*sinf(an*44.f)*sstep(.25f,.55f,r/.43f);d=max(d,.04f-p.y);
 float a=r-.430f-fo*.4f,b=(p.y-.098f)*.70f;float br=sqrtf(a*a+b*b)-.066f-.0075f*fabsf(sinf(an*24.f));if(br<d){d=br;part=2;}V c=p-V{.19f,.575f,.055f};float pm=len(c)-.110f+.034f*noise(c*22.f+V{9,9,9});if(pm<d){d=pm;part=3;}return d*.52f;}
// an enamel coffee pot, the spout to the right
static float potcD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float R=mixf(.365f,.235f,clampf(p.y/.74f,0,1));float d=smax(smax((r-R)*.985f,p.y-.74f,.02f),-p.y,.03f);float sp=tcap(p,{.24f,.26f,0},{.53f,.66f,0},.090f,.040f);sp=max(sp,(p.x*.35f+p.y)-.835f);d=smin(d,sp,.035f);
 float hx=p.x+.33f,hy=p.y-.42f;float a=sqrtf(hx*hx*1.1f+hy*hy)-.215f;float h=sqrtf(a*a+p.z*p.z*.55f)-.024f;h=max(h,p.x+.27f);if(h<d){d=h;part=2;}float rm=sqrtf((r-.240f)*(r-.240f)+(p.y-.742f)*(p.y-.742f))-.017f;if(rm<d){d=rm;part=2;}
 float ld=(len(V{p.x/.232f,(p.y-.745f)/.085f,p.z/.232f})-1)*.080f;ld=max(ld,.745f-p.y);if(ld<d){d=ld;part=1;}float kn=len(V{p.x,(p.y-.862f)*1.2f,p.z})-.040f;if(kn<d){d=kn;part=3;}return d*.82f;}
// a storm lantern. o.a: how far its handle has swung. o.b: 1 lit
static float lantD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=cyl2(r,p.y,.300f,.0f,.190f,.045f);d=min(d,cyl2(r,p.y,.318f,0,.036f,.014f));d=smin(d,cyl2(r,p.y,.165f,.18f,.262f,.016f),.03f);{V q{p.x-.19f,p.y-.200f,p.z-.14f};float f=cyl2(sqrtf(q.x*q.x+q.z*q.z),q.y,.046f,-.02f,.045f,.010f);d=min(d,f);}
 float ax=fabsf(p.x);V s{ax,p.y,p.z};d=min(d,min(min(tcap(s,{.27f,.11f,0},{.385f,.24f,0},.030f,.026f),tcap(s,{.385f,.24f,0},{.385f,.66f,0},.026f,.026f)),tcap(s,{.385f,.66f,0},{.17f,.835f,0},.026f,.030f)));
 d=min(d,cyl2(r,p.y,.150f,.700f,.750f,.012f));{float R=mixf(.185f,.110f,clampf((p.y-.75f)/.17f,0,1));float c=max((r-R)*.9f,max(.748f-p.y,p.y-.920f));float an=atan2f(p.z,p.x);c=max(c,-max(fabsf(p.y-.875f)-.014f,.055f-r*fabsf(sinf(an*3.f))-.0f)*.5f+.0f);d=min(d,c);}d=min(d,cyl2(r,p.y,.155f,.920f,.950f,.012f));
 for(float y:{.40f,.56f})d=min(d,sqrtf((r-.238f)*(r-.238f)+(p.y-y)*(p.y-y))-.0085f);for(int i=0;i<2;i++){float a=i?.80f:-.80f;V a0{sinf(a)*.16f,.262f,cosf(a)*.16f},m{sinf(a)*.240f,.48f,cosf(a)*.240f},b0{sinf(a)*.15f,.705f,cosf(a)*.15f};d=min(d,min(tcap(p,a0,m,.0085f,.0085f),tcap(p,m,b0,.0085f,.0085f)));}
 {float c=cosf(o.a),n=sinf(o.a);V q{p.x,p.y-.700f,p.z};V w{q.x,c*q.y+n*q.z,-n*q.y+c*q.z};float a=sqrtf(w.x*w.x+w.y*w.y*.80f)-.405f;float b=sqrtf(a*a+w.z*w.z)-.012f;b=max(b,-w.y);if(b<d){d=b;part=3;}}
 float gR=.150f+.066f*sinf(3.14159f*clampf((p.y-.25f)/.46f,0,1));float gl=max((r-gR)*.92f,max(.258f-p.y,p.y-.705f));if(gl<d){d=gl;part=2;}return d*.85f;}
// a brass compass lying open. o.a: where its needle points
static float compD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z);float d=max(cyl2(r,p.y,.360f,0,.110f,.028f),-max(r-.318f,.080f-p.y));d=min(d,sqrtf((r-.340f)*(r-.340f)+(p.y-.110f)*(p.y-.110f))-.014f);{float a=sqrtf(p.x*p.x+(p.z+.45f)*(p.z+.45f))-.085f;d=min(d,sqrtf(a*a+(p.y-.05f)*(p.y-.05f))-.018f);d=min(d,cyl2(sqrtf(p.x*p.x+(p.y-.05f)*(p.y-.05f)),p.z+.375f,.032f,-.03f,.03f,.008f));}
 float dl=max(r-.318f,p.y-.082f);if(dl<d){d=dl;part=2;}float c=cosf(o.a),s=sinf(o.a);V q{c*p.x-s*p.z,p.y-.106f,s*p.x+c*p.z};float n=max((fabsf(q.z)/.285f+fabsf(q.x)/.040f-1.f)*.034f,fabsf(q.y)-.0055f);if(n<d){d=n;part=q.z<0?3:4;}float pn=len(V{p.x,p.y-.110f,p.z})-.022f;if(pn<d){d=pn;part=1;}return d*.88f;}
// a log on its side. o.a: how many claw cuts (0 to 4). o.b: how long
static float logD(const Obj&o,V p,int&part){part=1;float y=p.y-.27f;float r=sqrtf(y*y+p.z*p.z),an=atan2f(p.z,y);float cy=r>1e-4f?y/r:1,cz=r>1e-4f?p.z/r:0;float q=an*9.f+3.0f*noise(V{cy*2.4f+5,p.x*1.5f+9,cz*2.4f+5});float bk=.030f*powf(fabsf(sinf(q)),.7f)*(.6f+.6f*noise(V{cy*6.f+9,p.x*5.f+9,cz*6.f+9}));float R=.262f-bk+.012f*sinf(p.x*3.f+1.f);float L=o.b*.5f;
 float d=smax((r-R)*.66f,fabsf(p.x+.02f*cy)-L,.010f);if(fabsf(p.x)>L-.012f&&r<R-.03f)part=2;for(int i=0;i<4;i++){float g=clampf(o.a-i,0,1);if(g<=.02f)continue;float a0=-.75f,a1=a0+1.9f*g;float u=clampf((an-a0)/(a1-a0),0,1);float xc=-.27f+.150f*i+.085f*an;float w=.027f*sqrtf(max(0.f,sinf(3.14159f*clampf(u*.94f+.03f,0,1))));float c=max(max(fabsf(p.x-xc)-w-.35f*max(0.f,r-R+.04f),max(a0-an,an-a1)*.24f),R-.052f-r);if(-c>d-.004f&&c<.006f){part=3;}d=max(d,-c*.7f);}
 return d*.86f;}
// a tuft of long black hair
static float hairD(const Obj&o,V p,int&part){part=1;float d=1e9f;for(int i=0;i<13;i++){float a=-.75f+1.5f*hash3(i,o.seed,1),l=.30f+.34f*hash3(i,o.seed,2),b=a+1.3f*(hash3(i,o.seed,3)-.5f);V A{-.24f+.05f*hash3(i,1,4),.020f+.010f*(i%3),.06f*(hash3(i,2,4)-.5f)},B{A.x+cosf(a)*l*.5f,.035f+.055f*hash3(i,3,4),A.z+sinf(a)*l*.5f},C{B.x+cosf(b)*l*.5f,.008f,B.z+sinf(b)*l*.5f};d=min(d,min(tcap(p,A,B,.0125f,.0090f),tcap(p,B,C,.0090f,.0030f)));}return d*.85f;}
static float sdf(const Obj&o,V p,int&part){part=1;switch(o.type){case 61:return stumpD(o,p,part);case 62:return axeD(p,part);case 63:return coneD(o,p,part);case 64:return wcapD(o,p,part);case 65:return potcD(o,p,part);case 67:return lantD(o,p,part);case 68:return compD(o,p,part);case 69:return logD(o,p,part);case 70:return hairD(o,p,part);case 53:return houseD(o,p,part);case 54:return gloveD(o,p,part);case 55:return leafD(o,p,part);case 56:return lampD(o,p,part);case 57:return coalD(o,p,part);case 58:return shovD(o,p,part);case 59:return brickD(o,p,part);case 60:return coinsD(o,p,part);case 45:return colD(p,part);case 46:return chairD(o,p,part);case 47:return roastD(o,p,part);case 48:return roosD(o,p,part);case 49:return candD(o,p,part);case 50:return orangD(o,p,part);case 51:return walnD(o,p,part);case 52:return forkD(p,part);case 40:return inkstD(p,part);case 41:return mugD(p,part);case 42:return clkD(o,p,part);case 43:return penD(o,p,part);case 44:return dishD(o,p,part);case 37:return stackD(o,p,part);case 38:return shipD(o,p,part);case 39:return ropeD(o,p,part);case 34:return cab3D(o,p,part);case 35:return door3D(p,part);case 36:return roseD(p,part);case 26:return panelD(o,p,part);case 27:return camD(p,part);case 28:return magD(o,p,part);case 30:return twigD(o,p,part);case 31:return strawD(o,p,part);case 32:return pailD(o,p,part);case 33:return puddleD(o,p);case 29:return blockD(o,p,part);case 20:return sheetD(o,p);case 21:return scisD(o,p,part);case 22:return tinD(p,part);case 23:return brushD(p,part);case 24:return plantD(o,p,part);case 25:return curlD(o,p);case 17:return cutD(o,p);case 18:return pinD(o,p,part);case 19:return potD(p,part);case 9:return bowlD(o,p,part);case 10:return spoonD(p);case 11:return bellD(o,p,part);case 12:return cabD(p,part);case 13:return boardD(p,part);case 14:return pieceD(p,(int)o.a);case 15:return stickD(p,part);case 16:{if(o.a>0&&p.x>.12f){p.x=p.x<.12f+.02f?p.x:max(p.x+o.a,.14f);}float d=pencilD(p,part);if(o.a>0&&p.x<.42f&&part!=5)d+=.010f*sstep(.50f,.75f,noise(p*V{15.f,30.f,30.f}));return d;}case 7:return letterD(o,p,part);case 8:return inkD(p,part);case 0:{float d=bookPart(o,p,part);if(o.leg>0)d=smax(d,(p.y-burnY(o,p.x))*.55f,.006f);return d;}case 1:return keyD(p);case 2:return rockSdf(p);case 3:return boatD(p);case 4:return jarD(p,part);case 6:return pbox(p,part);
 case 5:{float r=len(V{p.x,p.y*1.7f,p.z*1.15f})-1;return (r+ (noise(p*2.f+V{(float)o.seed,0,0})-.5f)*.35f)*.55f;}
 }return 1e9;}
static bool bbox(const Obj&o,V ro,V rd,float&t0,float&t1){t0=0;t1=1e9;const float*r=&ro.x,*d=&rd.x,*a=&o.bmin.x,*b=&o.bmax.x;for(int i=0;i<3;i++){float iv=1/(fabsf(d[i])<1e-9f?1e-9f:d[i]);float x=(a[i]-r[i])*iv,y=(b[i]-r[i])*iv;if(x>y)swap(x,y);t0=max(t0,x);t1=min(t1,y);}return t0<t1;}
struct Hit{float t;int id;V p,n,g;Mat m;bool set;};
static inline V ok(V a){float s=a.x+a.y+a.z;return (s>=0&&s<1e5f)?a:V{0,0,0};}
static Tex wallTex;static float wx0,wx1,wy0,wy1;
// the boxes of all objects side by side, so one ray asks sixteen of them at once
#define real_ (st_->real)
static void boxes(){size_t n=objs.size();st_->lo.clear();st_->hi.clear();if(n>64){fprintf(stderr,"more than 64 objects\n");exit(3);}real_=n==64?~0ull:(1ull<<n)-1;box16.assign((n+15)/16,Box16());for(size_t k=0;k<box16.size()*16;k++){float*A[3]={box16[k/16].a[0],box16[k/16].a[1],box16[k/16].a[2]},*B[3]={box16[k/16].b[0],box16[k/16].b[1],box16[k/16].b[2]};int q=k%16;V lo{1e9f,1e9f,1e9f},hi{-1e9f,-1e9f,-1e9f};
  if(k<n){auto&o=objs[k];for(int c=0;c<8;c++){V w=o.pos+o.dirW(V{c&1?o.bmax.x:o.bmin.x,c&2?o.bmax.y:o.bmin.y,c&4?o.bmax.z:o.bmin.z}*o.scale);lo={min(lo.x,w.x),min(lo.y,w.y),min(lo.z,w.z)};hi={max(hi.x,w.x),max(hi.y,w.y),max(hi.z,w.z)};}float e=2e-4f;lo=lo-V{e,e,e};hi=hi+V{e,e,e};st_->lo.push_back(lo);st_->hi.push_back(hi);}
  A[0][q]=lo.x;A[1][q]=lo.y;A[2][q]=lo.z;B[0][q]=hi.x;B[1][q]=hi.y;B[2][q]=hi.z;}}
static inline uint64_t meets(V ro,V rd,float tmax){auto iv=[](float d){return 1/(fabsf(d)<1e-9f?1e-9f:d);};const float r[3]={ro.x,ro.y,ro.z},v[3]={iv(rd.x),iv(rd.y),iv(rd.z)};uint64_t m=0;for(size_t k=0;k<box16.size();k++){__m512 t0=_mm512_setzero_ps(),t1=_mm512_set1_ps(tmax);for(int i=0;i<3;i++){__m512 R=_mm512_set1_ps(r[i]),I=_mm512_set1_ps(v[i]);__m512 x=_mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(box16[k].a[i]),R),I),y=_mm512_mul_ps(_mm512_sub_ps(_mm512_load_ps(box16[k].b[i]),R),I);t0=_mm512_max_ps(t0,_mm512_min_ps(x,y));t1=_mm512_min_ps(t1,_mm512_max_ps(x,y));}m|=(uint64_t)_mm512_cmp_ps_mask(t0,t1,_CMP_LE_OQ)<<(16*k);}return m&real_;}
static inline uint64_t around(V p,float r){const float q[3]={p.x,p.y,p.z};uint64_t m=0;for(size_t k=0;k<box16.size();k++){__m512 d=_mm512_setzero_ps();for(int i=0;i<3;i++){__m512 P=_mm512_set1_ps(q[i]);__m512 e=_mm512_max_ps(_mm512_setzero_ps(),_mm512_max_ps(_mm512_sub_ps(_mm512_load_ps(box16[k].a[i]),P),_mm512_sub_ps(P,_mm512_load_ps(box16[k].b[i]))));d=_mm512_fmadd_ps(e,e,d);}m|=(uint64_t)_mm512_cmp_ps_mask(d,_mm512_set1_ps(r*r),_CMP_LE_OQ)<<(16*k);}return m&real_;}
#define EACH(m) for(uint64_t m_=(m);m_;m_&=m_-1)
#define ONE() objs[(size_t)__builtin_ctzll(m_)]
// air map: for every little cube of an object's box, how far a ray may jump from anywhere inside it without touching the object. The exact shape is only asked near its surface.
static int airN=96;struct Air{vector<uint8_t>g;vector<float>c;int n[3];float gi,gu;};static map<uint64_t,Air> airs;
// How far a ray can fly from anywhere in a little cube without meeting this shape. First: which cubes may hold a piece of the surface. Then: the true distance to the nearest of those
static void airmake(const Obj&o,Air&A){V e=o.bmax-o.bmin;float m=max(e.x,max(e.y,e.z)),h=m/airN;A.gi=1/h;A.gu=h/6;const float*q=&e.x;for(int i=0;i<3;i++)A.n[i]=max(1,(int)ceilf(q[i]*A.gi));const int X=A.n[0],Y=A.n[1],Z=A.n[2];vector<float> f((size_t)X*Y*Z),D(f.size());float hd=h*.8661f;size_t k=0;int part;
 for(int z=0;z<Z;z++)for(int y=0;y<Y;y++)for(int x=0;x<X;x++){float d=sdf(o,o.bmin+V{(x+.5f)*h,(y+.5f)*h,(z+.5f)*h},part)*o.step-hd;f[k]=d;D[k++]=d>0?1e6f:0;}
 auto pass=[&](int n,size_t st,int na,size_t sa,int nb,size_t sb){vector<float> L((size_t)n*16),R((size_t)n*16);for(int b=0;b<nb;b++)for(int a=0;a<na;a+=16){int w=min(16,na-a);float*p=&D[b*sb+a*sa];for(int i=0;i<n;i++)for(int j=0;j<w;j++)L[i*16+j]=p[i*st+j*sa];for(int i=0;i<n;i++){__m512 r=_mm512_set1_ps(1e6f);for(int c=0;c<n;c++){float u=max(abs(i-c)-1,0);r=_mm512_min_ps(r,_mm512_add_ps(_mm512_loadu_ps(&L[c*16]),_mm512_set1_ps(u*u)));}_mm512_storeu_ps(&R[i*16],r);}for(int i=0;i<n;i++)for(int j=0;j<w;j++)p[i*st+j*sa]=R[i*16+j];}};
 pass(Z,(size_t)X*Y,X,1,Y,X);pass(Y,X,X,1,Z,(size_t)X*Y);pass(X,1,Y,X,Z,(size_t)X*Y);A.g.resize(f.size()+4);for(size_t i=0;i<f.size();i++){float d=max(f[i],sqrtf(D[i])*h);A.g[i]=d<.35f*h?0:(uint8_t)min(253.f,d/A.gu);}
 // near the surface: the shape's own numbers at the corners of the cubes. 255 marks a cube where mixing the corners gives the shape to within .0008, tried at nine places. 254: to within .0025, good enough to stride by but not to decide a hit
 const size_t cx=X+1,cy=Y+1;A.c.assign(cx*cy*(Z+1),NAN);auto at=[&](int x,int y,int z)->float{float&v=A.c[(z*cy+y)*cx+x];if(v!=v)v=sdf(o,o.bmin+V{x*h,y*h,z*h},part);return v;};static const float T[9][3]={{.5f,.5f,.5f},{.2f,.3f,.8f},{.8f,.7f,.2f},{.3f,.8f,.3f},{.7f,.2f,.7f},{.15f,.5f,.4f},{.85f,.5f,.6f},{.5f,.12f,.45f},{.5f,.88f,.55f}};
 for(int z=0;z<Z;z++)for(int y=0;y<Y;y++)for(int x=0;x<X;x++){uint8_t&b=A.g[((size_t)z*Y+y)*X+x];if(b)continue;float v[8];for(int i=0;i<8;i++)v[i]=at(x+(i&1),y+(i>>1&1),z+(i>>2));float w=0;for(int k=0;k<9&&w<.0025f;k++){const float*t=T[k];float e=0;for(int i=0;i<8;i++)e+=v[i]*(i&1?t[0]:1-t[0])*(i&2?t[1]:1-t[1])*(i&4?t[2]:1-t[2]);w=max(w,fabsf(e-sdf(o,o.bmin+V{(x+t[0])*h,(y+t[1])*h,(z+t[2])*h},part))*o.scale);}if(w<.0008f)b=255;else if(w<.0025f)b=254;}}
// flies from cube to cube through empty air, then feels its way to the surface. quick: near the surface trust the stored numbers where they are good enough (every ray but the ones from the camera)
static bool march(const Obj&o,V ro,V rd,float tmax,float&th,bool quick=true){V lo=o.toL(ro),ld=o.dirL(rd)*(1/o.scale);float t0,t1;if(!bbox(o,lo,ld,t0,t1)||t0>tmax)return false;t1=min(t1,tmax);float t=t0;int part;const float sc=len(ld),is=1/sc;const uint8_t*g=o.g;const V a=(lo-o.bmin)*o.gi,b=ld*o.gi;const int nx=o.gn[0],ny=o.gn[1],nz=o.gn[2];
 for(int i=0;i<(quick?400:160)&&t<t1;){float d;{const float fx=a.x+b.x*t,fy=a.y+b.y*t,fz=a.z+b.z*t;int x=(int)fx,y=(int)fy,z=(int)fz;x=x<0?0:x>=nx?nx-1:x;y=y<0?0:y>=ny?ny-1:y;z=z<0?0:z>=nz?nz-1:z;const int q=g[((size_t)z*ny+y)*nx+x];if(q&&q<254){t+=q*o.gm*is;continue;}
   if(q&&quick){const float*c=o.gc+((size_t)z*(ny+1)+y)*(nx+1)+x,*e=c+(size_t)(nx+1)*(ny+1);const float u=clampf(fx-x,0,1),v=clampf(fy-y,0,1),w=clampf(fz-z,0,1);const __m128 lo_=_mm_loadl_pi(_mm_castpd_ps(_mm_load_sd((const double*)c)),(const __m64*)(c)),l1=_mm_castpd_ps(_mm_load_sd((const double*)(c+nx+1))),h0=_mm_castpd_ps(_mm_load_sd((const double*)e)),h1=_mm_castpd_ps(_mm_load_sd((const double*)(e+nx+1)));const __m128 A=_mm_movelh_ps(lo_,l1),B=_mm_movelh_ps(h0,h1),M=_mm_fmadd_ps(_mm_sub_ps(B,A),_mm_set1_ps(w),A),N=_mm_fmadd_ps(_mm_sub_ps(_mm_movehl_ps(M,M),M),_mm_set1_ps(v),M);const float p=_mm_cvtss_f32(N),r=_mm_cvtss_f32(_mm_movehdup_ps(N));d=p+(r-p)*u;if(q==254){if(d>.0065f*o.is_){d-=.0045f*o.is_;}else d=sdf(o,lo+ld*t,part);}}else d=sdf(o,lo+ld*t,part);}
  i++;if(d<.0006f+t*sc*.00003f){th=t;return true;}t+=max(d*o.step,.0008f)*is;}return false;}
static bool occl(V p,V l,bool forSet,float u){V d=l-p;float L=len(d);d=d*(1/L);EACH(meets(p,d,L)){auto&o=ONE();if(o.type==28){V a=o.toL(p),b=o.toL(l);float t=-a.z/(b.z-a.z);V c=a+(b-a)*t;if(t>.002f&&t<1&&c.x*c.x+c.y*c.y<(o.a-.022f)*(o.a-.022f))continue;}float lim=L;if(forSet&&o.liar)lim=.10f+o.reach*u;float th;if(march(o,p,d,lim,th))return true;}return false;}
static float ridge(float x){return 1-fabsf(2*x-1);}
static float hWall(float x,float y){ // plaster laid on in overlapping trowel passes, then two coats of paint
 float gx=x*.82f+.35f*noise(V{x*.7f,y*.7f,11}),gy=y*.82f+.35f*noise(V{x*.7f,y*.7f,37});int ix=floorf(gx),iy=floorf(gy);float fx=sstep(0,1,gx-ix),fy=sstep(0,1,gy-iy);float tr=0;
 for(int k=0;k<4;k++){int cx=ix+(k&1),cy=iy+(k>>1);float w=((k&1)?fx:1-fx)*((k>>1)?fy:1-fy);if(w<.004f)continue;float A=(hash3(cx,cy,5)-.5f)*2.4f+(hash3(cx,cy,9)>.5f?1.2f:-.2f);float c=cosf(A),s=sinf(A);float dx=x-cx*1.22f,dy=y-cy*1.22f;float u=dx*c+dy*s,v=-dx*s+dy*c;v+=u*u*.10f*(hash3(cx,cy,2)-.5f);
  float q=noise(V{u*.9f+cx*7,v*6.5f,(float)cy})*.55f+noise(V{u*1.7f+cx*3,v*17.f,cy+.5f})*.30f+noise(V{u*2.6f,v*41.f,(float)(cx+cy)})*.15f;tr+=w*q;}
 float big=fbm(V{x*1.3f,y*1.3f,2},3);float mk=.35f+.65f*sstep(.34f,.66f,noise(V{x*.9f,y*.9f,21}));float st=noise(V{x*31.f,y*31.f,3})*.55f+noise(V{x*67.f,y*67.f,6})*.45f;
 return big*.055f+tr*.030f*mk+st*.0034f;}
static float crack(float x,float y){ // two or three hairline cracks, never everywhere
 float m=sstep(.60f,.74f,noise(V{x*.42f+3.3f,y*.42f+1.7f,51}));if(m<=0)return 0;float q=x+.35f*fbm(V{x*2.2f,y*2.2f,9},3),z=y+.35f*fbm(V{x*2.2f+5,y*2.2f,19},3);
 float r=fabsf(noise(V{q*1.15f,z*1.15f,71})-.5f);return m*sstep(.0075f,.0015f,r);}
static float hTab(float x,float z){ // brushed paint over long wood grain
 float wr=noise(V{x*.35f,z*1.1f,4});float g=noise(V{x*.7f+wr*2,z*13.f+wr*9,2})*.62f+noise(V{x*1.6f,z*34.f+wr*12,7})*.38f;float br=noise(V{x*3.4f,z*95.f,12});float big=fbm(V{x*.9f,z*.9f,31},3);
 float gm=.25f+.75f*sstep(.42f,.70f,noise(V{x*.5f,z*1.6f,77}));return big*.030f+g*.0062f*gm+br*.0011f+noise(V{x*42.f,z*42.f,14})*.0013f;}
static float scuff(float x,float z){float s=0;static const float L[9][5]={{-2.1f,1.7f,.35f,.55f,.010f},{1.7f,2.3f,-.5f,.42f,.008f},{.3f,2.9f,.12f,.7f,.007f},{-.8f,3.6f,-.22f,.5f,.011f},{2.2f,.9f,.9f,.3f,.008f},{-2.4f,.2f,-.7f,.28f,.008f},{.9f,1.6f,.2f,.22f,.006f},{-1.4f,2.7f,1.1f,.2f,.006f},{1.3f,3.9f,.3f,.6f,.010f}};
 for(auto&l:L){float c=cosf(l[2]),k=sinf(l[2]);float dx=x-l[0],dz=z-l[1];float u=dx*c+dz*k,v=-dx*k+dz*c+.02f*sinf(u*9);if(fabsf(u)<l[3])s=max(s,sstep(l[4],l[4]*.2f,fabsf(v))*(1-fabsf(u)/l[3])*sstep(.35f,.6f,noise(V{u*22.f,l[0],3})));}return s;}
static Tex wall6,tab6;
static void setMat6(V p,bool wall,Hit&h){h.m=Mat();const Tex&T=wall?wall6:tab6;float u=clampf((p.x+3.4f)/6.8f,.002f,.998f),v=clampf(wall?(7.f-p.y)/7.f:(p.z+2.6f)/8.6f,.002f,.998f);float c[6];
 {float x=u*T.w-.5f,y=v*T.h-.5f;int xi=(int)x,yi=(int)y;float fx=x-xi,fy=y-yi;xi=min(xi,T.w-2);yi=min(yi,T.h-2);const uint8_t*a=&T.d[((size_t)yi*T.w+xi)*6],*b=a+(size_t)T.w*6;for(int k=0;k<6;k++)c[k]=((a[k]*(1-fx)+a[k+6]*fx)*(1-fy)+(b[k]*(1-fx)+b[k+6]*fx)*fy);}
 V t{c[0]/128.f,c[1]/128.f,c[2]/128.f};V al=(wall?wallCol:tabCol)*t;if(wallCol.z>wallCol.x){float l=t.x,w=clampf((t.y/max(l,.1f)-1.30f)*.30f,0,1);al=mixv((wall?wallCol:tabCol)*l,V{.40f,.42f,.46f}*l,w*.55f);}   // night scenes: the same wear, without the red paint's orange
  h.m.alb={clampf(al.x,.002f,.95f),clampf(al.y,.002f,.95f),clampf(al.z,.002f,.95f)};float gx=(c[3]-128.f)/127.f,gy=(c[4]-128.f)/127.f;
 if(wall){h.m.spec=0;h.m.rough=1;h.n=norm(V{-gx*2.2f,gy*2.2f,1});}else{h.m.spec=.036f;h.m.rough=c[5]/255.f;h.n=norm(V{-gx*.55f,1,-gy*.55f});}}
static void setMat(V p,bool wall,Hit&h){if(HQ){setMat6(p,wall,h);return;}h.m=Mat();float f=noise(p*46.f)-.5f;
 if(wall){float e=.0045f;float h0=hWall(p.x,p.y),hx=hWall(p.x+e,p.y),hy=hWall(p.x,p.y+e);
  float t=(h0-.045f)*9.f;float mot=fbm(V{p.x*.75f,p.y*.75f,44},4)-.47f;float fine=noise(V{p.x*88.f,p.y*88.f,60})-.5f;
  V c=wallCol*(1+t*.36f+mot*.30f+fine*.06f);float thin=sstep(.60f,.80f,fbm(V{p.x*2.6f,p.y*2.6f,81},4)+t*.10f);c=mixv(c,wallCol*V{1.07f,1.10f,1.08f},thin*.30f);
  h.m.alb={max(c.x,.002f),max(c.y,.002f),max(c.z,.002f)};h.m.spec=0;h.m.rough=1;
  h.n=norm(V{-(hx-h0)/e*1.7f,-(hy-h0)/e*1.7f,1});}
 else{float e=.0040f;float h0=hTab(p.x,p.z),hx=hTab(p.x+e,p.z),hz=hTab(p.x,p.z+e);float sc=scuff(p.x,p.z);float t=(h0-.024f)*11.f;float mot=fbm(V{p.x*.8f,p.z*.8f,64},4)-.47f;
  V c=tabCol*(1+t*.15f+mot*.32f+f*.04f);c=mixv(c,tabCol*V{1.25f,1.7f,1.7f}+V{.025f,.02f,.018f},sc*.55f);
  float dust=sstep(.80f,.86f,noise(V{p.x*52.f,p.z*52.f,90}))*sstep(.45f,.7f,noise(V{p.x*4.f,p.z*4.f,91}));c=mixv(c,V{.55f,.50f,.46f},dust*.10f);
  h.m.alb={max(c.x,.002f),max(c.y,.002f),max(c.z,.002f)};h.m.spec=.030f;h.m.rough=clampf(.34f+.22f*mot+.25f*sc+.35f*dust+.10f*f,.16f,.8f);h.n=norm(V{-(hx-h0)/e*.62f,1,-(hz-h0)/e*.62f});}}
static float edgeW(const Obj&o,V lp,V ln,float e){int q;return clampf((sdf(o,lp-ln*e,q)+e*.86f)/e,0,1);}
static void objMat(const Obj&o,V lp,V ln,Hit&h,V&nl){int part;sdf(o,lp,part);Mat&m=h.m;m=Mat();nl=ln;
 if(o.type==61){float r=sqrtf(lp.x*lp.x+lp.z*lp.z),an=atan2f(lp.z,lp.x);float n=fbm(lp*6.f,4),n2=noise(lp*55.f);bool top=ln.y>.72f&&lp.y>.50f;if(top){float rr=r+.05f*noise(V{lp.x*3.f,2,lp.z*3.f});float g=.5f+.5f*sinf(rr*92.f+2.f*n);float cr=sstep(.022f,.004f,fabsf(sinf(an*2.5f+.6f)*r*.35f))*sstep(.05f,.2f,r);m.alb=mixv(V{.52f,.355f,.19f},V{.30f,.175f,.080f},g*.75f)*(.80f+.35f*n2);m.alb=m.alb*(1-.75f*cr)*(1-.55f*sstep(.50f,.60f,r));m.rough=.85f;m.spec=.02f;return;}
  float cav=sstep(.30f,.62f,noise(lp*V{16.f,4.f,16.f}));m.alb=mixv(V{.075f,.052f,.036f},V{.245f,.180f,.125f},cav*.8f+.2f*n)*(.7f+.6f*n2);float ms=sstep(.50f,.62f,fbm(lp*4.f+V{3,0,1},4)+.16f*sstep(.40f,.05f,lp.y)-.03f);m.alb=mixv(m.alb,V{.105f,.165f,.045f}*(.6f+.8f*n2),ms*.85f);m.rough=.95f;m.spec=.01f;return;}
 if(o.type==62){float n=fbm(lp*9.f,4),n2=noise(lp*60.f);if(part==1){float g=noise(V{lp.x*5.f,lp.y*70.f,lp.z*70.f});m.alb=mixv(V{.60f,.41f,.215f},V{.36f,.215f,.100f},g*.8f)*(.82f+.3f*n2);float gr=sstep(1.0f,1.3f,lp.x)+sstep(.35f,.12f,lp.x)*.6f;m.alb=m.alb*(1-.38f*gr*(.5f+n));m.spec=.05f;m.rough=.42f;return;}
  float y=lp.y-.30f;float ed=sstep(-.16f,-.21f,y);float ru=sstep(.46f,.62f,n+.05f)*(1-ed);m.metal=1;m.spec=1;m.alb=mixv(V{.30f,.29f,.29f},V{.80f,.79f,.78f},ed)*(.75f+.35f*n2);m.rough=mixf(.42f,.20f,ed);if(ru>.4f){m.metal=0;m.spec=.02f;m.rough=.9f;m.alb=V{.26f,.105f,.045f}*(.6f+.7f*n2);}return;}
 if(o.type==63){float n=noise(lp*60.f),n2=fbm(lp*9.f,3);float u=clampf((lp.x+.27f)/.54f,0,1);float R=.150f*powf(max(0.f,sinf(3.14159f*powf(u*.93f+.05f,.70f))),.72f)+.012f;float q=sqrtf(lp.z*lp.z+(lp.y-.135f)*(lp.y-.135f))/R;V c=mixv(V{.045f,.024f,.013f},V{.255f,.142f,.070f},sstep(.78f,1.00f,q));c=mixv(c,V{.46f,.33f,.20f},sstep(1.02f,1.10f,q)*.8f);m.alb=(part==2?c*.55f:c)*(.70f+.45f*n)*(.8f+.3f*n2);m.rough=.7f;m.spec=.025f;return;}
 if(o.type==64){float n=noise(lp*80.f),n2=fbm(lp*7.f,4);float an=atan2f(lp.z-.03f,lp.x-.05f);if(part==1){float v=lp.y*46.f,u=an*22.f/3.14159f;float st=fabsf(u-floorf(u)-.5f)*2.f;float w=v+st*.9f;float k=fabsf(w-floorf(w)-.5f)*2.f;bool band=lp.y>.27f&&lp.y<.35f;V c=band?V{.72f,.64f,.48f}:V{.52f,.285f,.050f};m.alb=c*(.50f+.42f*k+.16f*st)*(.78f+.32f*n)*(.85f+.3f*n2);}else if(part==2){float r=fabsf(sinf(an*24.f));m.alb=V{.030f,.048f,.125f}*(.55f+.75f*r)*(.75f+.6f*n);}else m.alb=V{.72f,.64f,.48f}*(.62f+.5f*n);m.rough=.95f;m.spec=.008f;nl=norm(ln+V{(n-.5f)*.30f,(noise(lp*80.f+V{3,3,3})-.5f)*.3f,0});return;}
 if(o.type==65){float n=fbm(lp*7.f,4),n2=noise(lp*34.f);if(part==3){m.alb=V{.020f,.017f,.016f};m.spec=.045f;m.rough=.35f;return;}float sp=sstep(.60f,.66f,noise(lp*30.f)*.62f+noise(lp*58.f+V{7,1,3})*.38f);float chip=sstep(.61f,.64f,fbm(lp*9.f+V{4,1,7},4)*.86f+(part==2?.10f:0.f)+(lp.y<.05f?.10f:0.f));V c=mixv(V{.040f,.095f,.200f},V{.62f,.66f,.68f},sp*(part==1?1.f:.0f));float so=sstep(.34f,.02f,lp.y)*(.45f+.6f*n);c=c*(1-.80f*so);m.alb=mixv(c,V{.045f,.032f,.030f}*(.7f+.9f*n2),chip);m.spec=mixf(.06f,.02f,max(chip,so));m.rough=mixf(.14f+.08f*n,.7f,max(chip,so));return;}
 if(o.type==67){float n=fbm(lp*8.f,4),n2=noise(lp*50.f);if(part==2){float r=sqrtf(lp.x*lp.x+lp.z*lp.z);(void)r;float h=clampf((lp.y-.300f)/.27f,0,1);if(o.b>.5f){float fw=.058f*powf(max(0.f,sinf(3.14159f*powf(h,.60f))),.85f)+.004f;float x=fabsf(lp.x+.012f*sinf(lp.y*20.f+o.c*6.f));bool f=x<fw&&lp.y>.300f&&lp.y<.57f;V gl=mixv(V{1.30f,.72f,.24f},V{.62f,.27f,.075f},sstep(.02f,.24f,sqrtf(lp.x*lp.x+(lp.y-.42f)*(lp.y-.42f)*.6f)));m.alb=f?mixv(V{2.7f,2.2f,1.25f},V{2.3f,1.40f,.45f},sstep(.4f,1.f,x/fw)):gl;m.alb=m.alb*(.92f+.12f*n);}else{m.alb=mixv(V{.060f,.066f,.075f},V{.017f,.017f,.018f},sstep(.42f,.70f,lp.y+.10f*n));if(fabsf(lp.x)<.014f&&lp.y<.36f)m.alb=V{.30f,.27f,.22f};}m.spec=.075f;m.rough=.05f;return;}
  if(part==3){m.metal=1;m.spec=1;m.alb=V{.44f,.42f,.40f}*(.6f+.5f*n);m.rough=.38f;return;}float chip=sstep(.52f,.60f,n*.80f+.30f*noise(lp*17.f)-.06f+(lp.y<.04f?.10f:0.f));V c=mixv(V{.235f,.040f,.024f},V{.120f,.022f,.016f},n)*(.8f+.35f*n2);m.alb=mixv(c,mixv(V{.20f,.085f,.036f},V{.10f,.080f,.070f},n2),chip);m.spec=mixf(.050f,.02f,chip);m.rough=mixf(.24f,.75f,chip);if(lp.y>.70f){float s=sstep(.72f,.95f,lp.y);m.alb=m.alb*(1-.55f*s*n);}return;}
 if(o.type==68){float n=fbm(lp*12.f,4),n2=noise(lp*60.f);if(part==1){m.metal=1;m.spec=1;m.alb=mixv(V{1.0f,.78f,.42f},V{.40f,.25f,.11f},sstep(.44f,.68f,n)*.85f);m.rough=.22f+.28f*n;nl=norm(ln+V{(n2-.5f)*.07f,0,(noise(lp*60.f+V{3,3,3})-.5f)*.07f});return;}if(part==2){float u=.5f+lp.x/.640f,v=.5f+lp.z/.640f;m.alb=V{powf(o.tex.s(u,v,0),2.2f),powf(o.tex.s(u,v,1),2.2f),powf(o.tex.s(u,v,2),2.2f)}*(.92f+.10f*n2)*(1-.35f*sstep(.22f,.32f,sqrtf(lp.x*lp.x+lp.z*lp.z)));m.rough=.45f;m.spec=.03f;return;}m.alb=part==3?V{.48f,.045f,.025f}:V{.050f,.058f,.085f};m.spec=.07f;m.rough=.18f;return;}
 if(o.type==69){float n=fbm(lp*7.f,4),n2=noise(lp*60.f);float y=lp.y-.27f,r=sqrtf(y*y+lp.z*lp.z);if(part==2){float rr=r+.022f*noise(V{y*6.f+9,3,lp.z*6.f+9});float g=.5f+.5f*sinf(rr*165.f+1.5f*n);float an=atan2f(lp.z,y);float cr=sstep(.012f,.002f,fabsf(sinf(an*1.5f+.4f+o.seed))*r*.6f)*sstep(.02f,.10f,r);m.alb=mixv(V{.66f,.47f,.27f},V{.42f,.265f,.130f},g*.7f)*(.82f+.32f*n2)*(1-.7f*cr)*(1-.45f*sstep(.215f,.25f,r));m.rough=.85f;m.spec=.02f;return;}
  if(part==3){float g=noise(V{lp.x*70.f,y*6.f,lp.z*6.f});m.alb=mixv(V{.70f,.48f,.26f},V{.42f,.24f,.11f},g)*(.85f+.3f*n2);m.rough=.8f;m.spec=.02f;return;}
  float cav=sstep(.30f,.62f,noise(V{lp.x*4.f,y*16.f,lp.z*16.f}));m.alb=mixv(V{.080f,.054f,.037f},V{.265f,.190f,.130f},cav*.8f+.2f*n)*(.7f+.6f*n2);float ms=sstep(.52f,.64f,fbm(lp*4.f+V{3.f+o.seed,0,1},4)+.10f*sstep(.30f,.52f,lp.y)-.05f);m.alb=mixv(m.alb,V{.105f,.165f,.045f}*(.6f+.8f*n2),ms*.8f);m.rough=.95f;m.spec=.01f;return;}
 if(o.type==70){m.alb=V{.016f,.014f,.017f}*(.7f+.7f*noise(lp*40.f));m.spec=.09f;m.rough=.30f;return;}

 if(o.type==45){float n=fbm(lp*7.f,4),n2=noise(lp*34.f);float chip=sstep(.60f,.63f,fbm(lp*9.f+V{2,5,1},4)*.90f+(part==2?.12f:0.f));V c=part==2?V{.045f,.085f,.23f}:V{.86f,.81f,.70f}*(.93f+.10f*n);if(part!=2){float st=sstep(.50f,.78f,fbm(lp*4.f,4));c=c*V{1-.10f*st,1-.18f*st,1-.24f*st};}m.alb=mixv(c,V{.045f,.032f,.030f}*(.7f+.9f*n2),chip);m.spec=mixf(.055f,.03f,chip);m.rough=mixf(.15f+.10f*n,.65f,chip);return;}
 if(o.type==46){float n=fbm(lp*9.f,4),n2=noise(lp*60.f);if(part==3){float g=noise(lp*V{12.f,60.f,60.f});m.alb=mixv(V{.62f,.44f,.25f},V{.40f,.25f,.12f},g)*(.8f+.3f*n2);m.rough=.9f;m.spec=.02f;return;}
  if(part==2){float u=fabsf(lp.x/(1+.10f*(lp.z/.28f))),v=fabsf(lp.z)*1.07f;float q=u>v?u:v,al=u>v?lp.z:lp.x;float st=.5f+.5f*sinf(q*150.f),tw=noise(V{al*60.f,q*26.f,3});V c=mixv(V{.50f,.36f,.155f},V{.74f,.60f,.34f},tw*.7f+.3f*n)*(.45f+.62f*st);float dg=sstep(.022f,.0f,fabsf(u-v));m.alb=c*(1-.55f*dg);m.rough=.8f;m.spec=.03f;return;}
  float w=sstep(.52f,.60f,fbm(lp*V{16.f,7.f,16.f}+V{1,4,2},4)*.86f+.16f*edgeW(o,lp,ln,.020f));V c=V{.56f,.095f,.050f}*(.84f+.26f*n)*(.90f+.16f*n2);float bd=max(sstep(.010f,.004f,fabsf(lp.y-1.10f-.030f*cosf(lp.x*5.2f)-.040f)),0.f);if(fabsf(lp.x)<.235f&&lp.y>1.f&&o.a<1.5f){float rx=fabsf(lp.x),ry=lp.y-1.100f-.030f*cosf(lp.x*5.2f)+.03f;float f=1e9f;for(int i=0;i<5;i++){float a=i*1.2566f+.3f;f=min(f,sqrtf((rx-.0f-cosf(a)*.022f)*(rx-cosf(a)*.022f)+(ry-sinf(a)*.022f)*(ry-sinf(a)*.022f))-.014f);}float lf=sqrtf((rx-.105f)*(rx-.105f)*.16f+(ry-.010f)*(ry-.010f))-.012f;if(f<0)c=V{.80f,.72f,.50f};else if(lf<0)c=V{.16f,.26f,.10f};if(rx*rx+ry*ry<.00012f)c=V{.70f,.38f,.05f};}(void)bd;
  m.alb=mixv(c,V{.50f,.345f,.19f}*(.72f+.4f*n2),w);m.spec=mixf(.05f,.02f,w);m.rough=mixf(.34f,.85f,w);return;}
 if(o.type==47){float n=fbm(lp*8.f,4),n2=noise(lp*46.f);if(part==2){m.alb=V{.80f,.72f,.57f}*(.84f+.18f*n)*(.92f+.12f*n2);if(o.a>.5f||lp.x<.62f)m.alb=mixv(m.alb,V{.42f,.20f,.10f},sstep(.46f,.70f,fbm(lp*11.f+V{4,1,0},4)+(o.a>.5f?-.02f:.10f)));m.spec=.045f;m.rough=.42f;return;}
  if(o.a>.5f){m.alb=mixv(V{.40f,.17f,.080f},V{.20f,.065f,.030f},n2*.6f+n*.5f);m.spec=.05f;m.rough=.35f;return;}
  float u=lp.x*.80f+lp.z*.62f,v=lp.x*.80f-lp.z*.62f;float g=min(fabsf(u*7.2f-floorf(u*7.2f)-.5f),fabsf(v*7.2f-floorf(v*7.2f)-.5f));float up=sstep(.10f,.24f,lp.y)*sstep(.55f,.36f,lp.x);V c=mixv(V{.52f,.205f,.055f},V{.30f,.085f,.022f},sstep(.35f,.72f,n+.20f*n2));c=mixv(c,V{.72f,.47f,.24f},sstep(.15f,.03f,g)*up*.80f);c=c*(1-.55f*sstep(.40f,.62f,lp.x)*0.f);c=mixv(c,V{.14f,.040f,.016f},sstep(.56f,.72f,fbm(lp*6.f+V{8,2,1},4))*.7f);m.alb=c;m.spec=.07f;m.rough=.20f+.20f*n;return;}
 if(o.type==48){int v=(int)o.a;float n=fbm(lp*9.f,4),n2=noise(lp*48.f);static const V B[3]={{.86f,.82f,.72f},{.55f,.060f,.035f},{.035f,.033f,.040f}};static const V S[3]={{.10f,.17f,.42f},{.88f,.74f,.46f},{.86f,.80f,.68f}};static const V S2[3]={{.62f,.10f,.05f},{.05f,.06f,.12f},{.62f,.10f,.05f}};V c=B[v]*(.88f+.20f*n);
  if(part==3)c=V{.74f,.44f,.07f};else if(part==2)c=(v==1?V{.40f,.030f,.020f}:V{.62f,.050f,.030f})*(.9f+.15f*n);else{
   float wx=(lp.x+.05f)/.23f,wy=(lp.y-.60f)/.135f,wr=sqrtf(wx*wx+wy*wy);if(part==1&&fabsf(lp.z)>.10f&&wr<1.25f){float a=atan2f(wy,wx);if(fabsf(wr-1.08f)<.075f||(wr<.86f&&fabsf(sinf(wx*8.5f+wy*2.2f))<.24f))c=S[v];else if(wr<.30f+.05f*sinf(a*6))c=S2[v];}
   else if(part==4){float a=len(V{lp.x+.22f,lp.y-.66f,0});if(fabsf(a-.30f)<.022f||fabsf(a-.42f)<.022f||fabsf(a-.54f)<.022f)c=S[v];}
   else if(lp.y>.72f&&lp.y<1.03f&&lp.x>.0f){float a=lp.y*24.f,b=atan2f(lp.z,lp.x-.2f)*5.f+(((int)floorf(a/3.14159f))&1)*1.57f;if(sinf(a)*sinf(a)*cosf(b)*cosf(b)>.72f)c=S[v];}
   else if(lp.y<.30f){float a=atan2f(lp.z,lp.x);if(fabsf(lp.y-.22f)<.018f||(lp.y>.05f&&lp.y<.17f&&fabsf(sinf(a*9.f))<.28f))c=S[v];}
   float ey=len(V{lp.x-.365f,lp.y-1.145f,(fabsf(lp.z)-.100f)*.5f});if(ey<.034f&&part==1)c=ey<.017f?V{.02f,.02f,.025f}:(v==0?V{.62f,.10f,.05f}:V{.88f,.80f,.62f});}
  float ch=sstep(.60f,.645f,fbm(lp*8.f+V{v*3.f,5,1},4)*.88f+.12f*edgeW(o,lp,ln,.02f)+(lp.y<.06f?.07f:0.f));m.alb=mixv(c,V{.46f,.205f,.105f}*(.75f+.4f*n2),ch);float cr=sstep(.030f,.006f,fabsf(noise(lp*11.f)-.5f))*sstep(.48f,.66f,n);m.alb=m.alb*(1-.30f*cr);m.spec=mixf(.05f,.01f,ch);m.rough=mixf(.22f+.12f*n,.92f,ch);return;}
 if(o.type==49){if(part==1){float n=fbm(lp*15.f,4);m.metal=1;m.spec=1;m.alb=mixv(V{1.0f,.80f,.44f},V{.42f,.26f,.11f},sstep(.42f,.68f,n)*.85f);m.rough=.24f+.30f*n;nl=norm(ln+V{(noise(lp*60.f)-.5f)*.08f,0,(noise(lp*60.f+V{3,3,3})-.5f)*.08f});return;}if(part==2){float n=fbm(lp*8.f,3);m.alb=V{.90f,.82f,.64f}*(.90f+.16f*n);if(lp.y>.17f+o.a-.06f&&o.b>.5f)m.alb=V{1.0f,.80f,.46f};m.spec=.045f;m.rough=.34f;return;}if(part==4){float h=clampf((lp.y-.17f-o.a-.055f)/.200f,0,1);m.alb=mixv(V{.55f,.62f,.95f},mixv(V{2.6f,2.1f,1.15f},V{2.3f,1.35f,.40f},sstep(.45f,1.f,h)),sstep(.0f,.22f,h));m.rough=1;return;}m.alb=V{.02f,.016f,.014f};m.rough=.9f;return;}
 if(o.type==50){float n=fbm(lp*6.f,4),n2=noise(lp*62.f);if(part==2){m.alb=V{.16f,.15f,.05f};m.rough=.9f;return;}if(part==3){float mid=sstep(.010f,.003f,fabsf(lp.z)),vn=sstep(.12f,.03f,fabsf(sinf((lp.x-fabsf(lp.z)*.8f)*70.f)));m.alb=mixv(V{.070f,.150f,.038f},V{.20f,.28f,.085f},max(mid,vn*.35f))*(.8f+.35f*n);m.spec=.05f;m.rough=.30f;return;}
  V c=mixv(V{.86f,.34f,.030f},V{.70f,.20f,.015f},n)*(.90f+.14f*n2);c=mixv(c,V{.62f,.44f,.12f},sstep(.62f,.74f,fbm(lp*5.f+V{4,2,9},3))*.45f);m.alb=c;m.spec=.05f;m.rough=.34f;return;}
 if(o.type==51){float n=fbm(lp*14.f,4),n2=noise(lp*70.f);V q=lp-V{0,.115f,0};float a=atan2f(q.y,q.z),g=.62f*noise(V{q.x*13.f,sinf(a)*7.f,cosf(a)*7.f})+.38f*noise(V{q.x*30.f,sinf(a)*15.f,cosf(a)*15.f});m.alb=part==2?mixv(V{.40f,.255f,.135f},V{.60f,.43f,.25f},n):mixv(V{.17f,.092f,.040f},V{.58f,.40f,.215f},sstep(.28f,.62f,g))*(.82f+.3f*n2);m.rough=.78f;m.spec=.03f;return;}
 if(o.type==53){float n=fbm(lp*6.f,4),n2=noise(lp*70.f);auto brick=[&](float u,float v){float r=floorf(v/.050f);float f=u/.118f+.5f*(((int)r)&1);float a=fabsf(f-floorf(f)-.5f),b=fabsf(v/.050f-r-.5f);float mo=max(sstep(.44f,.475f,a),sstep(.36f,.43f,b));float k=hash3((int)floorf(f),(int)r,7);return mixv(mixv(V{.40f,.255f,.150f},V{.27f,.150f,.085f},k),V{.40f,.36f,.30f},mo)*(.72f+.34f*n)*(.86f+.24f*n2);};
  if(part==1){float u=clampf(.5f+lp.x/1.36f,.004f,.996f),v=clampf(1-lp.y/1.96f,.004f,.996f);auto T=[&](float a,float b){return V{powf(o.tex2.s(a,b,0),2.2f),powf(o.tex2.s(a,b,1),2.2f),powf(o.tex2.s(a,b,2),2.2f)};};V c=T(u,v);m.rough=.80f;m.spec=.025f;
   if(o.a>.001f){static const float Wn[7][4]={{-.42f,.86f,.19f,.32f},{0,.86f,.19f,.32f},{.42f,.86f,.19f,.32f},{-.42f,1.38f,.17f,.24f},{0,1.38f,.17f,.24f},{.42f,1.38f,.17f,.24f},{.36f,.20f,.20f,.34f}};for(int i=0;i<7;i++){const float*w=Wn[i];float dx=(lp.x-w[0])/(w[2]*.5f);if(fabsf(dx)>1.f||lp.y>w[1]+w[3]||lp.y<w[1]-.42f)continue;float col=floorf(lp.x*104.f+.35f*sinf(lp.y*20.f)),k=hash3((int)col,i,3),k2=hash3((int)col,i,8);float late=clampf(o.a*1.5f-.5f*hash3(i,2,2),0.f,1.f);float L=late*(.05f+.36f*k*k*k+.10f*k2);float cx=fabsf(lp.x*104.f+.35f*sinf(lp.y*20.f)-col-.5f);float wd=.50f-.20f*k2;float in=lp.y-w[1];if(in>=0){float s=late*(.03f+.13f*k);V cc=T(u,(1-(min(lp.y+s,w[1]+w[3]-.01f))/1.96f));c=mixv(c,cc,late*.9f);c=c*(1-.22f*late*k2);}else if(-in<L&&cx<wd*(1.f-.35f*sstep(.6f,1.f,-in/max(L,.01f)))){c=mixv(c,mixv(V{.085f,.10f,.145f},V{.28f,.29f,.31f},k2),.88f);m.rough=.34f;m.spec=.045f;}}}
   m.alb=c*(.90f+.18f*n2);return;}
  if(part==6){float st=fbm(V{lp.x*9.f,lp.y*1.6f,lp.z*9.f},3);V c{.690f,.620f,.495f};c=c*(1.04f-.42f*sstep(.45f,.85f,st))*(.92f+.14f*n2);if(ln.y>.6f)c=c*(.80f-.25f*n);c=c*(1-.38f*sstep(.10f,.0f,lp.y)*(.5f+n));float ch=noise(lp*13.f+V{5,2,9});if(ch>.87f)c=mixv(c,V{.40f,.27f,.17f},.60f*sstep(.87f,.92f,ch));m.alb=c;m.rough=.82f;m.spec=.02f;return;}
  if(part==2){float ax=fabsf(ln.x),ay=fabsf(ln.y);if(ay>.6f){m.alb=V{.34f,.32f,.29f}*(.7f+.5f*n);m.rough=.95f;return;}m.alb=ax>.5f?brick(lp.z,lp.y):brick(lp.x,lp.y);if(o.b>1.5f&&ax>.5f){for(int i=0;i<2;i++)for(int j=0;j<3;j++){float a=fabsf(lp.z+.26f+.34f*i),b=fabsf(lp.y-.45f-.50f*j);if(a<.075f&&b<.13f){bool bar=a<.008f||fabsf(b)<.008f;m.alb=(bar||a>.064f||b>.118f)?V{.62f,.58f,.50f}*(.8f+.3f*n2):V{.045f,.050f,.065f};m.rough=.25f;m.spec=.045f;return;}}}m.rough=.95f;m.spec=.015f;return;}
  if(part==3){float g=noise(V{lp.x*40.f,(lp.y+lp.z)*4.f,lp.z*30.f});m.alb=mixv(V{.50f,.33f,.17f},V{.28f,.165f,.080f},g*.8f)*(.75f+.4f*n2);m.rough=.85f;m.spec=.02f;return;}
  if(part==4){float a=lp.z*13.f,r=floorf(fabsf(lp.x)*15.f);float f=a+.5f*(((int)r)&1);float e=max(sstep(.42f,.48f,fabsf(f-floorf(f)-.5f)),sstep(.40f,.49f,fabsf(fabsf(lp.x)*15.f-r-.5f)));m.alb=V{.105f,.110f,.130f}*(.7f+.6f*hash3((int)floorf(f),(int)r,5))*(1-.7f*e)*(.8f+.4f*n);m.rough=.55f;m.spec=.04f;return;}
  m.alb=brick(lp.x+lp.z,lp.y);m.rough=.95f;return;}
 if(o.type==54){float n=fbm(lp*10.f,4),n2=noise(lp*90.f);if(o.b>.5f){m.alb=V{.80f,.77f,.70f}*(.80f+.22f*n)*(.94f+.08f*n2);for(int i=-1;i<2;i++)if(lp.x<.10f&&lp.x>-.09f&&fabsf(lp.z-.055f*i)<.005f&&ln.y>.3f)m.alb=m.alb*.72f;m.rough=.62f;m.spec=.03f;return;}if(o.a>.5f){m.alb=V{.84f,.81f,.75f}*(.86f+.16f*n)*(.94f+.08f*n2);m.rough=.62f;m.spec=.03f;for(int i=0;i<4;i++){float x=-.16f-.055f*i;if((lp.x-x)*(lp.x-x)+(lp.z-.02f)*(lp.z-.02f)<.00016f&&ln.y>.3f){m.alb=V{.92f,.90f,.86f};m.spec=.06f;m.rough=.12f;}}return;}
  m.alb=mixv(V{.200f,.090f,.042f},V{.085f,.036f,.020f},sstep(.35f,.70f,n))*(.78f+.36f*n2);for(int i=-1;i<2;i++)if(lp.x<.10f&&lp.x>-.09f&&fabsf(lp.z-.055f*i)<.005f&&ln.y>.3f)m.alb=m.alb*.42f;float hem=sstep(-.355f,-.365f,lp.x);m.alb=mixv(m.alb,V{.30f,.17f,.09f},hem*.7f);m.spec=.045f;m.rough=.38f+.20f*n;return;}
 if(o.type==55){float n=fbm(lp*11.f,4),n2=noise(lp*70.f);if(part==2){m.alb=V{.30f,.17f,.07f}*(.7f+.5f*n2);m.rough=.7f;return;}float a=atan2f(lp.z,lp.x),r=sqrtf(lp.x*lp.x+lp.z*lp.z);float ve=1;for(float c:{0.f,.92f,-.92f,1.88f,-1.88f}){float e=fabsf(sinf(a-c))*r;if(cosf(a-c)>0)ve=min(ve,e);float al=cosf(a-c)*r,sd=fabsf(sinf(a-c))*r;if(cosf(a-c)>.6f)ve=min(ve,.012f+fabsf(sinf((al-sd*.9f)*42.f))*.040f);}
  m.alb=mixv(V{.46f,.235f,.060f},V{.235f,.095f,.032f},sstep(.35f,.72f,n+.25f*sstep(.25f,.42f,r)))*(.80f+.35f*n2);m.alb=mixv(m.alb,V{.62f,.42f,.18f},sstep(.012f,.004f,ve)*.75f);if(ln.y<0)m.alb=m.alb*1.15f;m.rough=.62f;m.spec=.03f;return;}
 if(o.type==56){float n=fbm(lp*9.f,4),n2=noise(lp*60.f);if(part==2){V l{lp.x,lp.y-.315f,lp.z};float rr=sqrtf(l.x*l.x+l.y*l.y)/.176f;m.alb=mixv(V{.62f,.34f,.10f},V{.88f,.66f,.30f},sstep(.75f,.05f,rr))*(.92f+.12f*n);float ring=sstep(.03f,.012f,fabsf(rr-.55f))+sstep(.03f,.012f,fabsf(rr-.80f));m.alb=m.alb*(1-.35f*ring);m.spec=.075f;m.rough=.06f;return;}
  if(part==4){float a=atan2f(lp.x,lp.z);float u=.5f+a*.29f/.316f,v=.5f-(lp.y-.548f)/.080f;V c=o.tex.w?V{powf(o.tex.s(u,v,0),2.2f),powf(o.tex.s(u,v,1),2.2f),powf(o.tex.s(u,v,2),2.2f)}:V{.6f,.4f,.1f};m.alb=c*(.8f+.4f*n);m.spec=.08f;m.rough=.30f;return;}
  if(part==3||part==5){m.metal=1;m.spec=1;V b=part==3?V{1.0f,.78f,.40f}:V{.52f,.50f,.48f};m.alb=mixv(b,V{.30f,.20f,.11f},sstep(.42f,.70f,n)*.85f);m.rough=.24f+.32f*n;nl=norm(ln+V{(noise(lp*60.f)-.5f)*.08f,(noise(lp*60.f+V{4,4,4})-.5f)*.08f,0});return;}
  float ch=sstep(.60f,.66f,fbm(lp*8.f+V{4,2,7},4)+.10f*sstep(.05f,.0f,lp.y)+.05f*sstep(.56f,.62f,lp.y));m.alb=mixv(V{.030f,.075f,.055f}*(.8f+.5f*n),V{.24f,.125f,.065f}*(.6f+.7f*n2),ch);m.spec=mixf(.055f,.03f,ch);m.rough=mixf(.22f+.12f*n,.75f,ch);return;}
 if(o.type==57){float n=fbm(lp*3.f+V{(float)o.seed,0,0},4),n2=noise(lp*22.f);float ly=sstep(.44f,.58f,noise(V{lp.x*1.6f,lp.y*13.f+lp.x*2.f,lp.z*1.6f}+V{0,(float)o.seed,0}));m.alb=mixv(V{.013f,.013f,.016f},V{.036f,.035f,.038f},ly*.7f+.3f*n2);m.spec=mixf(.075f,.035f,ly);m.rough=mixf(.17f,.55f,clampf(ly*.8f+.4f*(n-.4f),0,1));nl=norm(ln+V{noise(lp*9.f)-.5f,noise(lp*9.f+V{5,1,2})-.5f,noise(lp*9.f+V{1,7,4})-.5f}*.42f);return;}
 if(o.type==58){float n=fbm(lp*10.f,4),n2=noise(lp*60.f);if(part==2){m.metal=1;m.spec=1;m.alb=mixv(V{.56f,.55f,.55f},V{.17f,.13f,.11f},sstep(.36f,.62f,n));m.rough=.26f+.34f*n;return;}float g=noise(V{lp.x*5.f,lp.y*60.f,lp.z*60.f});m.alb=mixv(V{.56f,.37f,.19f},V{.30f,.175f,.085f},g*.8f)*(.78f+.35f*n2);m.alb=m.alb*(1-.45f*sstep(.45f,.70f,n));m.spec=.045f;m.rough=.40f;return;}
 if(o.type==59){float n=fbm(lp*10.f+V{(float)o.seed,0,0},4),n2=noise(lp*60.f);m.alb=mixv(V{.50f,.225f,.115f},V{.34f,.130f,.070f},hash3(o.seed,2,2))*(.70f+.45f*n)*(.80f+.35f*n2);float mo=sstep(.52f,.62f,fbm(lp*7.f+V{3,(float)o.seed,1},4)+.10f*(fabsf(ln.y)>.6f?1.f:0.f));m.alb=mixv(m.alb,V{.58f,.53f,.46f}*(.7f+.4f*n2),mo*.8f);m.rough=.95f;m.spec=.015f;return;}
 if(o.type==60){float H=.0285f;int j=(int)floorf(lp.y/H-.02f);float n=fbm(lp*V{12.f,30.f,12.f}+V{(float)j,0,0},3);m.metal=1;m.spec=1;m.alb=mixv(V{.86f,.84f,.80f},V{.36f,.31f,.26f},sstep(.44f,.72f,n)*.8f);m.rough=.22f+.26f*n;if(fabsf(ln.y)<.5f){float a=atan2f(lp.z,lp.x);nl=norm(ln+V{-sinf(a),0,cosf(a)}*(.16f*sinf(a*90.f)));}else{float r=sqrtf(lp.x*lp.x+lp.z*lp.z);float rim=sstep(.006f,.0f,fabsf(r-.128f));float sh=fbm(V{lp.x*16.f+5,1,lp.z*16.f},3)-.5f;nl=norm(ln+V{sh*1.1f*(r<.10f?1.f:0.f)+rim*.4f*lp.x/.13f,0,sh*.9f*(r<.10f?1.f:0.f)+rim*.4f*lp.z/.13f});}return;}
 if(o.type==52){float n=fbm(lp*12.f,4),n2=noise(lp*60.f);if(part==2){m.alb=mixv(V{.66f,.52f,.33f},V{.40f,.26f,.13f},noise(lp*V{7.f,60.f,60.f})*.7f+.2f*n)*(.9f+.15f*n2);for(float x:{.10f,.24f,.38f})if((lp.x-x)*(lp.x-x)+lp.z*lp.z<.00018f)m.alb=V{.30f,.26f,.20f};m.spec=.04f;m.rough=.45f;return;}m.metal=1;m.spec=1;m.alb=mixv(V{.72f,.71f,.70f},V{.28f,.24f,.21f},sstep(.42f,.70f,n));m.rough=.24f+.30f*n;return;}
 if(o.type==37){int v=(int)o.a;lp=warpR(lp,v);int bi=0,bj=0;float bd=1e9f,bh=1;int j0=(int)floorf(lp.z/(HX*1.5f)+.5f);for(int j=j0-1;j<=j0+1;j++){int i0=(int)floorf(lp.x/(HX*1.7320508f)-.5f*(j&1)+.5f);for(int i=i0-1;i<=i0+1;i++){float x,z,H=colH(v,i,j,x,z);if(H<=0||lp.y>H+.06f)continue;float d=(lp.x-x)*(lp.x-x)+(lp.z-z)*(lp.z-z);if(d<bd){bd=d;bi=i;bj=j;bh=H;}}}
  float h=hash3(bi,bj,11),n=fbm(lp*7.f,4),f=noise(lp*62.f),n2=fbm(lp*19.f+V{3,1,2},3);V c=mixv(V{.050f,.055f,.068f},V{.155f,.160f,.172f},clampf(.15f+.55f*h+.9f*(n-.45f),0,1))*(.72f+.55f*f);
  float jy=(lp.y+h*.37f)/(.15f+.07f*hash3(bi,bj,13));float jf=fabsf(jy-floorf(jy)-.5f-.0f+.10f*(noise(V{lp.x*30.f,(float)bi,lp.z*30.f})-.5f));if(ln.y<.55f)c=c*(1-.62f*sstep(.045f,.0f,jf));                              // the cracks across each column
  float top=sstep(.45f,.85f,ln.y),ht=clampf(lp.y/1.5f,0,1);float li=sstep(.50f,.62f,n2+.10f*top);c=mixv(c,mixv(V{.52f,.30f,.055f},V{.40f,.43f,.33f},sstep(.45f,.6f,noise(lp*5.f+V{9,0,0}))),li*(.18f+.62f*top)*sstep(.18f,.45f,lp.y));   // lichen
  float ms=top*sstep(.48f,.60f,fbm(lp*5.f+V{0,7,2},3))*(1-sstep(.75f,1.05f,ht));c=mixv(c,V{.075f,.125f,.035f}*(.6f+.8f*f),ms*.85f);                                                  // moss on the ledges
  float gu=sstep(.50f,.66f,noise(V{lp.x*17.f,lp.y*1.9f,lp.z*17.f})*.75f+.25f*f+.22f*(bh>.0f?sstep(bh-.42f,bh,lp.y):0.f)-.10f)*sstep(.62f,1.10f,lp.y);c=mixv(c,V{.70f,.69f,.64f}*(.8f+.3f*f),gu*(.35f+.55f*top)*(v==2?.45f:1.f));          // what gulls leave
  float wet=sstep(.20f+.05f*n,.06f,lp.y);c=c*(1-.45f*wet);m.alb=c;m.rough=mixf(.82f,.34f,wet);m.spec=mixf(.03f,.06f,wet);return;}
 if(o.type==38){float f=noise(lp*70.f),n=fbm(lp*8.f,4);if(part==4){float s=noise(V{lp.x*150.f,lp.y*18.f,lp.z*150.f})*.5f+noise(V{lp.x*18.f,lp.y*150.f,lp.z*18.f})*.5f;float u=(lp.x*.80f+lp.z*.60f)/.062f;float sm=sstep(.07f,.02f,fabsf(u-floorf(u)-.5f));m.alb=mixv(V{.80f,.73f,.58f},V{.60f,.50f,.35f},sstep(.42f,.68f,n))*(.86f+.24f*s)*(1-.24f*sm);m.rough=.95f;m.spec=.015f;return;}
  if(part==3||part==5){float g=noise(V{lp.x*5.f,lp.y*(part==3?5.f:60.f),lp.z*70.f});m.alb=mixv(V{.30f,.175f,.080f},V{.50f,.33f,.17f},g)*(.8f+.35f*f);m.rough=.55f;m.spec=.035f;return;}
  if(part==6){m.alb=V{.10f,.075f,.050f};m.rough=.9f;return;}if(part==7){m.alb=V{.52f,.055f,.040f}*(.8f+.4f*f);m.rough=.9f;return;}
  float sh=sheerY(lp.x),q=(lp.y-sh)/.032f,pf=fabsf(q-floorf(q)-.5f);int row=(int)floorf(q);float bx=lp.x/.34f+.37f*(row&3),bf=fabsf(bx-floorf(bx)-.5f);float g=noise(V{lp.x*7.f+row*9.f,lp.y*90.f,row*3.f});V c=mixv(V{.115f,.062f,.030f},V{.235f,.135f,.065f},g)*(.75f+.45f*f);
  float band=lp.y>sh-.072f&&lp.y<sh-.018f?1.f:0.f;if(part==1&&band>0){c=V{.62f,.44f,.13f}*(.7f+.4f*n+.2f*f);if(noise(lp*24.f)>.66f)c=V{.17f,.10f,.05f};}if(part==2)c=V{.055f,.040f,.034f}*(.8f+.6f*f);
  if(lp.y<.155f+.02f*n)c=mixv(c,V{.22f,.24f,.20f}*(.7f+.5f*f),.55f);                                                              // below the water: tallow and weed
  c=c*(1-.55f*sstep(.43f,.49f,pf))*(1-.40f*sstep(.480f,.497f,bf));m.alb=c;m.rough=.52f;m.spec=.036f;return;}
 if(o.type==39){float g=noise(V{lp.x*160.f,lp.y*60.f,lp.z*60.f});float a=lp.x*62.f;m.alb=mixv(V{.36f,.25f,.13f},V{.62f,.48f,.29f},g)*(.80f+.20f*cosf(a*1.f));m.rough=.95f;m.spec=.01f;return;}
 if(o.type==40){if(part==2){float g=noise(lp*8.f);float e=edgeW(o,lp,ln,.020f);m.alb=mixv(V{.020f,.034f,.046f},V{.12f,.17f,.19f},clampf(e*.9f+.12f*g,0,1));m.spec=.085f;m.rough=.06f+.05f*g;return;}
  if(part==3){float n=fbm(lp*17.f+V{3,0,1},4);m.metal=1;m.spec=1;m.alb=mixv(V{.93f,.68f,.30f},V{.38f,.24f,.11f},sstep(.40f,.70f,n)*.8f);m.rough=.22f+.30f*n;return;}if(part==4){m.alb=V{.010f,.010f,.022f};m.spec=.08f;m.rough=.05f;return;}
  float gr=noise(V{lp.x*2.6f,lp.y*30.f,lp.z*30.f+1.5f*noise(V{lp.x*2.f,1,2})}),f=noise(V{lp.x*6.f,lp.y*70.f,lp.z*70.f});float e=edgeW(o,lp,ln,.022f),w=sstep(.16f,.62f,e*(.5f+fbm(lp*9.f,3)));m.alb=mixv(V{.235f,.085f,.034f},V{.085f,.030f,.014f},sstep(.28f,.76f,gr))*(.80f+.36f*f);m.alb=mixv(m.alb,V{.46f,.27f,.13f},w*.6f);float ink=sstep(.66f,.72f,fbm(lp*V{6.f,2.f,6.f}+V{4,2,9},4));m.alb=m.alb*(1-.75f*ink);m.spec=.05f;m.rough=.20f+.14f*f;return;}
 if(o.type==41||o.type==44){float n=fbm(lp*7.f,4),n2=noise(lp*34.f);float e=edgeW(o,lp,ln,.016f);float chip=o.type==41?sstep(.60f,.63f,fbm(lp*10.f+V{2,5,1},4)*.86f+(part==2?.10f:0.f)+(lp.y<.05f?.10f:0.f)+.08f*e):sstep(.64f,.67f,fbm(lp*8.f+V{2,5,3},4)+(part==2?.08f:0.f));
  if(part==3&&o.type==44){float g=noise(lp*70.f);m.alb=mixv(V{.020f,.018f,.018f},V{.30f,.28f,.27f},sstep(.45f,.85f,g*.6f+n*.5f));m.spec=.01f;m.rough=.95f;return;}
  if(o.type==41&&o.tex.w&&part==1&&lp.y>.10f&&lp.y<.58f){float a=atan2f(lp.x,lp.z)+o.c;a-=6.2831853f*floorf(a/6.2831853f+.5f);float t=o.tex.s(.5f+a*.33f/.62f,.5f-(lp.y-.34f)/.248f,0);chip=max(chip,sstep(.25f,.6f,t));}
  V c=part==2?V{.045f,.085f,.23f}:V{.82f,.77f,.66f}*(.93f+.10f*n);if(part!=2){float st=sstep(.52f,.78f,fbm(V{lp.x*5.f,lp.y*1.6f,lp.z*5.f},4));c=c*V{1-.10f*st,1-.16f*st,1-.20f*st};}
  float cr=sstep(.028f,.006f,fabsf(noise(lp*V{9.f,9.f,9.f})-.5f))*sstep(.5f,.7f,n);c=c*(1-.35f*cr);if(o.type==44){float so=sstep(.60f,.10f,sqrtf(lp.x*lp.x*.6f+lp.z*lp.z*2.f))*clampf(o.a*1.5f,0,1);c=c*(1-.80f*so*(.6f+.6f*n));}
  m.alb=mixv(c,V{.045f,.032f,.030f}*(.7f+.9f*n2),chip);m.spec=mixf(.055f,.03f,chip);m.rough=mixf(.13f+.10f*n,.65f,chip);nl=norm(ln+V{(n2-.5f)*.05f,(noise(lp*34.f+V{3,3,3})-.5f)*.05f,0});return;}
 if(o.type==43){float n=noise(lp*V{40.f,4.f,40.f}),n2=noise(lp*60.f);if(part==2){m.metal=1;m.spec=1;m.alb=mixv(V{.62f,.60f,.58f},V{.03f,.03f,.06f},sstep(.11f,.03f,lp.y+.03f*n2));m.rough=.25f+.2f*n2;return;}if(part==3){m.metal=1;m.spec=1;m.alb=V{.90f,.66f,.30f}*(.6f+.5f*n2);m.rough=.28f;return;}if(part==4){m.alb=V{.030f,.026f,.026f}*(.6f+n2);m.rough=.9f;m.spec=.01f;return;}
  if(o.a>1.5f){float b=sstep(.12f,.34f,lp.y+.05f*n2);m.alb=mixv(V{.72f,.53f,.32f},V{.035f,.028f,.026f},b)*(.8f+.3f*n);m.rough=.8f;m.spec=.015f;return;}
  float ch=sstep(.62f,.74f,fbm(lp*V{16.f,6.f,16.f}+V{o.a*9,0,0},3));m.alb=mixv(o.a<.5f?V{.020f,.017f,.020f}:V{.33f,.070f,.034f}*(.7f+.5f*n),V{.52f,.33f,.17f},ch*.8f);m.spec=.06f;m.rough=.16f+.3f*ch;return;}
 if(o.type==42){if(part==2){float u=.5f+lp.x/.604f,v=.5f-(lp.y-.480f)/.604f;V c=o.tex.w?V{powf(o.tex.s(u,v,0),2.2f),powf(o.tex.s(u,v,1),2.2f),powf(o.tex.s(u,v,2),2.2f)}:V{.8f,.74f,.6f};m.alb=c*(.95f+.10f*noise(lp*50.f));m.spec=.045f;m.rough=.22f;return;}
  if(part==3){float n=fbm(lp*17.f,4);m.metal=1;m.spec=1;m.alb=mixv(V{.95f,.70f,.32f},V{.42f,.27f,.12f},sstep(.42f,.70f,n)*.7f);m.rough=.20f+.28f*n;return;}if(part==4){m.alb=V{.016f,.016f,.030f};m.spec=.10f;m.rough=.18f;return;}
  float w1=noise(V{lp.x*1.6f,lp.y*3.f,2});float gr=fabsf(ln.y)>.75f&&fabsf(ln.z)<.5f?noise(V{lp.x*3.f,lp.z*34.f+w1*4.f,3}):noise(V{lp.x*3.2f+w1*2.f,lp.y*34.f+w1*7.f+3.f*lp.x*lp.x,3});float f=noise(V{lp.x*9.f,lp.y*80.f,lp.z*80.f});m.alb=mixv(V{.40f,.135f,.046f},V{.135f,.042f,.017f},sstep(.25f,.75f,gr))*(.82f+.32f*f);
  float x=fabsf(lp.x),rr=sqrtf(lp.x*lp.x+(lp.y-.480f)*(lp.y-.480f));float s=(lp.y-(.135f+.40f*expf(-x*x/.155f)))*.62f;float in=min(rr-.365f,s);if(ln.z>.8f&&lp.y>.13f){float l=min(fabsf(in+.040f),fabsf(lp.y-.150f)+(rr<.35f?1.f:0.f)+(in>-.040f?1.f:0.f));m.alb=mixv(m.alb,V{.66f,.48f,.26f},sstep(.0085f,.0045f,l)*.85f);}
  float e=edgeW(o,lp,ln,.022f),w=sstep(.18f,.66f,e*(.5f+fbm(lp*9.f,3)));m.alb=mixv(m.alb,V{.50f,.29f,.14f},w*.5f);float sc=sstep(.030f,.008f,fabsf(noise(lp*V{3.f,17.f,5.f})-.5f))*sstep(.52f,.66f,fbm(lp*3.f,3));m.alb=mixv(m.alb,V{.44f,.25f,.13f},sc*.35f);m.spec=.055f;m.rough=.13f+.16f*f;return;}
 if(o.type==0&&o.leg>0){float q=burnY(o,lp.x)-lp.y+.05f*(noise(lp*23.f)-.5f);if(q<.30f){Obj k;k.type=0;k.pos=o.pos;k.a=o.a;k.b=o.b;k.c=o.c;k.col=o.col;k.seed=o.seed;float g=noise(lp*60.f);if(q<.115f){float em=sstep(.024f,.006f,q)*sstep(.35f,.60f,noise(lp*V{19.f,9.f,30.f}+V{0,o.leg*9,0}));m.alb=mixv(V{.022f,.019f,.019f}*(.6f+1.1f*g),V{1.f,.30f,.045f},em);m.rough=.92f;m.spec=.012f;nl=norm(ln+V{(g-.5f)*.6f,(noise(lp*60.f+V{4,4,4})-.5f)*.6f,0});return;}
   objMat(k,lp,ln,h,nl);float b=sstep(.30f,.115f,q);h.m.alb=h.m.alb*(1-b*.90f)+V{.050f,.026f,.012f}*b;h.m.rough=mixf(h.m.rough,.85f,b);return;}}
 if(o.type==0){float w=o.a,hh=o.b,t=o.c;if(part==2){float s=noise(V{lp.z*260.f,lp.y*.8f,lp.x*.8f});if(fabsf(ln.y)>.6f)s=noise(V{lp.z*260.f,lp.x*.8f,3});m.alb=V{.90f,.80f,.61f}*(.52f+.56f*s)*(.86f+.28f*noise(lp*3.f));return;}
  V c=o.col;float n=fbm(lp*4.2f+V{o.pos.x*3,0,0},4),n3=fbm(lp*15.f+V{o.pos.x*5,2,0},3);
  // linen: two sets of uneven threads, one over the other
  float ax=fabsf(ln.x)>.7f?lp.z:lp.x;float tx=ax*76.f+.55f*noise(V{ax*4.f,lp.y*6.f,1}),ty=lp.y*76.f+.55f*noise(V{ax*6.f,lp.y*4.f,2});
  float wx=.5f+.5f*cosf(6.2832f*tx),wy=.5f+.5f*cosf(6.2832f*ty);float sx=noise(V{floorf(tx)*1.7f,lp.y*7.f,3}),sy=noise(V{ax*7.f,floorf(ty)*1.7f,5});float slub=sstep(.72f,.9f,sy)*.5f+sstep(.76f,.92f,sx)*.4f;
  float th=(wx*(.5f+.7f*sx)+wy*(.5f+.7f*sy))*.5f;
  c=c*(.70f+.44f*n+.22f*(n3-.45f))*(.90f+.17f*th+.13f*slub);
  nl=norm(ln+V{(fabsf(ln.x)<.7f?1.f:0.f)*sinf(6.2832f*tx)*.085f*(.3f+sx),sinf(6.2832f*ty)*.085f*(.3f+sy),(fabsf(ln.x)<.7f?0.f:1.f)*sinf(6.2832f*tx)*.17f});
  float ex=min(w/2-fabsf(lp.x),min(lp.y,hh-lp.y));float cd=min(sqrtf((w/2-fabsf(lp.x))*(w/2-fabsf(lp.x))+lp.y*lp.y),sqrtf((w/2-fabsf(lp.x))*(w/2-fabsf(lp.x))+(hh-lp.y)*(hh-lp.y)));
  float gn=noise(lp*74.f)*.45f+noise(lp*31.f)*.35f+noise(lp*11.f)*.20f;
  float wear=sstep(.0f,.055f,.019f-ex*1.5f+(gn-.60f)*.10f)+sstep(.0f,.06f,.062f-cd*1.05f+(gn-.58f)*.13f);
  float jn=sstep(.020f,.004f,fabsf(lp.x+w/2-.052f))*(fabsf(ln.z)>.4f?1.f:0.f);wear+=jn*.40f*sstep(.54f,.72f,gn);
  if(lp.x<-w/2+.03f){float se=min(lp.y,hh-lp.y);wear=sstep(0.f,.06f,.040f-se*.9f+(gn-.60f)*.13f);c=mixv(c,V{c.x*.8f+c.y*.1f+.018f,c.y*.95f+.014f,c.z*.75f+.012f},.65f);} // sunned spine, frayed at the ends
  wear=clampf(wear,0,1);c=mixv(c,mixv(V{.42f,.35f,.25f},V{.60f,.53f,.41f},gn)*(.8f+.4f*th),wear*.85f);
  float spot=sstep(.70f,.78f,fbm(lp*7.f+V{o.pos.x*11,4,4},4));c=c*(1-.22f*spot);
  m.alb=c;m.rough=.60f-.12f*n;m.spec=.030f;
  if(ln.z>.5f&&o.tex.w){float u=(lp.x+w/2)/w,v=1-lp.y/hh;float gold=o.tex.s(u,v,0);float du=1.2f/o.tex.w,dv=1.2f/o.tex.h;float gx=o.tex.s(u+du,v,1)-o.tex.s(u-du,v,1),gy=o.tex.s(u,v+dv,1)-o.tex.s(u,v-dv,1);float hp=o.tex.s(u,v,1);float press=sstep(.47f,.20f,hp);m.alb=m.alb*(1-.36f*press*(1-wear));nl=norm(nl*(1-.55f*press)+ln*(.55f*press)+V{gx*3.2f,-gy*3.2f,0});
   float br=noise(lp*70.f)*.7f+noise(lp*23.f)*.3f;gold*=sstep(.10f,.24f,br-.04f);if(gold>.5f&&o.seed==1){m.alb=V{.035f,.025f,.03f};m.rough=.45f;m.spec=.04f;}else if(gold>.5f){m.alb=V{.80f,.52f,.16f}*(.72f+.5f*br);m.metal=0;m.rough=.30f+.16f*br;m.spec=.42f;nl=norm(ln+V{(noise(lp*38.f)-.5f)*.16f,(noise(lp*38.f+V{5,5,5})-.5f)*.16f,0});}}
  return;}
 if(o.type==1){float n=fbm(lp*21.f+V{(float)o.seed,0,0},4),n2=noise(lp*90.f+V{(float)o.seed,3,0});float cav;{float e=.020f;int q;cav=clampf((sdf(o,lp+ln*e,q)-e)/e*-3.5f+.05f,0,1);}
  float tar=clampf(sstep(.50f,.70f,n)*.42f+cav*.85f,0,1);m.metal=1;m.spec=1;m.alb=mixv(V{1.0f,.83f,.46f},V{.42f,.26f,.11f},tar);m.rough=clampf(.22f+.34f*tar+.12f*n2,.18f,.7f);
  float sa=noise(V{lp.x*18.f+lp.z*140.f,lp.z*30.f,(float)o.seed}),sb=noise(V{lp.x*150.f,lp.z*22.f+lp.y*40.f,5});nl=norm(ln+V{(sb-.5f)*.16f,(n2-.5f)*.08f,(sa-.5f)*.16f});return;}
 if(o.type==2){float n=fbm(lp*6.f,4),n2=noise(lp*34.f);V c=mixv(V{.055f,.06f,.075f},V{.21f,.215f,.23f},sstep(.3f,.7f,n));c=c*(.75f+.5f*n2);
  float vein=fabsf(fbm(lp*V{2.2f,1.1f,2.2f}+V{8,0,0},3)-.46f);(void)vein;c=c*(.7f+.6f*sstep(.35f,.6f,fbm(lp*15.f,3)));
  float up=sstep(.15f,.75f,ln.y+(n-.5f)*.9f);float ms=up*sstep(.42f,.55f,fbm(lp*4.f+V{2,3,4},4));c=mixv(c,V{.30f,.34f,.07f}*(.6f+.8f*n2),ms);m.alb=c;m.spec=.04f;m.rough=.5f+.3f*ms;return;}
 if(o.type==7){V p=lean(lp,.17f);float w=o.a,h=o.b;V l2=lean(ln,.17f);float fi=noise(V{p.x*60.f,p.y*9.f,1})*.5f+noise(V{p.x*8.f,p.y*70.f,2})*.5f,bl=fbm(V{p.x*2.6f,p.y*2.6f,5},4);V c=V{.80f,.735f,.585f}*(.93f+.08f*fi+.16f*(bl-.45f));
  if(part==2){c=V{.86f,.82f,.71f}*(.95f+.07f*fi);if(l2.z>.4f){float yy=p.y-h;for(int k=0;k<5;k++){float y0=.33f-k*.105f+.006f*sinf(p.x*3.f+k);float wv=.016f*(noise(V{p.x*30.f,(float)k,3})-.5f)*2;float on=noise(V{p.x*5.5f,(float)k*3,8})>.26f?1.f:0.f;if(fabsf(p.x-.05f)<w/2-.26f&&fabsf(yy-y0-wv)<.0068f+.006f*noise(V{p.x*24.f,(float)k,4}))c=mixv(c,V{.07f,.045f,.035f},on*.85f);}}m.alb=c;m.spec=.02f;m.rough=.75f;return;}
  if(l2.z>.4f&&o.tex.w){float u=(p.x+w/2)/w,v=1-p.y/h;V t{powf(o.tex.s(u,v,0),2.2f),powf(o.tex.s(u,v,1),2.2f),powf(o.tex.s(u,v,2),2.2f)};c=t*(.94f+.07f*fi+.13f*(bl-.45f));}
  float ex=min(w/2-fabsf(p.x),min(p.y,h-p.y));float gn=noise(p*40.f);c=mixv(c,V{.44f,.34f,.21f},sstep(.035f,0.f,ex+(gn-.5f)*.03f)*.40f);m.alb=c;m.spec=.022f;m.rough=.62f;nl=norm(ln+V{(noise(p*14.f)-.5f)*.10f+(noise(p*70.f)-.5f)*.05f,(noise(p*14.f+V{3,3,3})-.5f)*.10f+(noise(p*70.f+V{4,1,2})-.5f)*.05f,0});return;}
 if(o.type==8){float n=noise(lp*9.f),n2=noise(lp*44.f);if(part==1){float an=atan2f(lp.z,lp.x);float dip=sstep(.250f,.285f,lp.y+.018f*sinf(an*3.f)+.016f*(n-.5f));V lo=V{.62f,.50f,.33f}*(.86f+.22f*n+.10f*n2),hi=V{.225f,.085f,.028f}*(.75f+.5f*n);m.alb=mixv(lo,hi,dip);float drip=sstep(.62f,.80f,fbm(lp*7.f,4));m.alb=m.alb*(1-.35f*drip);if(lp.y>.52f){float ink=sstep(.45f,.62f,noise(lp*13.f+V{7,1,1}));m.alb=mixv(m.alb,V{.018f,.016f,.028f},ink*.85f);}m.spec=.048f;m.rough=.17f+.12f*n2;nl=norm(ln+V{(n2-.5f)*.05f,(noise(lp*30.f)-.5f)*.05f,(noise(lp*30.f+V{5,5,5})-.5f)*.05f});return;}
  if(part==2){m.alb=V{.010f,.010f,.020f};m.spec=.05f;m.rough=.08f;return;}
  if(part==3){m.alb=V{.80f,.70f,.50f}*(.8f+.3f*n2);if(lp.y<.95f)m.alb=mixv(V{.03f,.025f,.035f},m.alb,sstep(.58f,.80f,lp.y+.06f*n));m.spec=.045f;m.rough=.3f;return;}
  float b=noise(V{(lp.x*.40f+lp.y*.92f)*62.f+fabsf(lp.x*.92f-lp.y*.40f+.24f)*40.f,2,2});m.alb=V{.83f,.80f,.72f}*(.62f+.42f*b)*(.88f+.2f*n);m.spec=.02f;m.rough=.7f;return;}

 {auto T3=[&](const Tex&t,float u,float v){return V{powf(t.s(u,v,0),2.2f),powf(t.s(u,v,1),2.2f),powf(t.s(u,v,2),2.2f)};};auto brass=[&](float k){float n=fbm(lp*17.f+V{3,0,(float)o.seed},4);m.metal=1;m.spec=1;m.alb=mixv(V{.93f,.68f,.30f},V{.40f,.25f,.11f},sstep(.42f,.70f,n)*k);m.rough=.24f+.30f*sstep(.40f,.70f,n);};
  auto edge=[&](float e){int q;return clampf((sdf(o,lp-ln*e,q)+e*.86f)/e,0,1);};
  if(o.type==36){float g=noise(lp*40.f);m.alb=part==1?V{.86f,.70f,.60f}*(.80f+.30f*g):V{.10f,.17f,.06f}*(.7f+.6f*g);m.spec=.03f;m.rough=.5f;return;}
  if(o.type==34||o.type==35){float dx=o.type==35?-.93f:0;if(part==2){brass(.75f);return;}
   if(part==3){int a=(int)floorf((lp.x-.26f+.48f)/.12f),b=(int)floorf((lp.z+.34f)/.085f);bool ed=fabsf(lp.x-.26f)>.48f||fabsf(lp.z)>.34f;float g=noise(V{lp.x*4.f,lp.z*50.f,2});m.alb=ed?V{.13f,.055f,.026f}:((a+b)&1)?V{.085f,.040f,.024f}:V{.74f,.57f,.36f};m.alb=m.alb*(.80f+.36f*g);m.spec=.045f;m.rough=.26f;return;}
   if(part==6){float g=noise(lp*30.f);m.alb=V{.030f,.050f,.045f}*(.7f+.6f*g);m.spec=.02f;m.rough=.7f;return;}
   if(part==7){float g=noise(lp*46.f);m.alb=V{.42f,.045f,.040f}*(.7f+.6f*g);m.spec=.015f;m.rough=.85f;nl=norm(ln+V{(g-.5f)*.3f,0,(noise(lp*46.f+V{4,4,4})-.5f)*.3f});return;}
   float n=fbm(lp*7.f,3),n2=noise(lp*60.f);V c;float gold=0;bool fr=ln.z>.35f&&lp.y>.13f&&lp.y<.935f;
   if(fr){float u=(lp.x+dx+.98f)/1.96f,v=(.94f-lp.y)/.82f;c=T3(o.tex,clampf(u,.002f,.998f),clampf(v,.002f,.998f));gold=o.tex.s(u,v,3);}
   else{float g=fabsf(ln.x)>.6f?noise(V{lp.z*24.f,lp.y*2.2f,4}):fabsf(ln.y)>.6f?noise(V{lp.x*2.f,lp.z*34.f+3*n,4}):noise(V{lp.x*24.f,lp.y*2.2f,4});float f=.5f+.5f*sinf((lp.x+lp.z)*70.f+9.f*fbm(lp*3.f,2));c=mixv(V{.20f,.066f,.018f},V{.66f,.30f,.095f},clampf(.30f+.42f*g+.26f*f,0,1));}
   m.alb=c*(.86f+.24f*n2);float e=o.type==35?0.f:edge(.020f);float wr=sstep(.18f,.72f,e*(.5f+1.0f*fbm(lp*11.f,3)));m.alb=mixv(m.alb,V{.74f,.48f,.25f},wr*.62f);int q;float cav=o.type==35?0.f:clampf((sdf(o,lp+ln*.020f,q)-.015f)/.020f*-2.6f,0,1);m.alb=m.alb*(1-.66f*cav);
   float dust=sstep(.85f,1.f,ln.y)*(.25f+.75f*fbm(lp*6.f,3));m.alb=mixv(m.alb,V{.52f,.38f,.27f},dust*.20f);m.spec=.050f;m.rough=mixf(.24f,.55f,wr)+.10f*n;if(gold>.35f){m.alb=V{.98f,.68f,.20f}*(.80f+.35f*n2);m.spec=.12f;m.rough=.30f;}
   nl=norm(ln+V{(noise(lp*V{40.f,6.f,40.f})-.5f)*.05f,0,(noise(lp*V{40.f,6.f,40.f}+V{5,5,5})-.5f)*.05f});return;}
  if(o.type==26){float x=lp.x-o.ox,u=x/o.a+.5f,v=1-lp.y/o.b;float fi=noise(V{x*90.f,lp.y*14.f,1})*.5f+noise(V{x*12.f,lp.y*95.f,2})*.5f;m.rough=.62f;m.spec=.022f;m.alb=V{.80f,.70f,.52f}*(.86f+.20f*fi);if(part==2){m.alb=V{.42f,.33f,.22f}*(.8f+.3f*fi);return;}
   if(ln.z>.45f&&o.tex.w){m.alb=T3(o.tex,clampf(u,.004f,.996f),clampf(v,.004f,.996f));if(o.seed==7){float g=o.tex.c>3?o.tex.s(u,v,3):0;float w=noise(V{x*150.f,lp.y*150.f,3});m.alb=m.alb*(.84f+.30f*w);m.rough=.72f;if(g>.4f){m.metal=1;m.spec=1;m.alb=V{.95f,.72f,.34f}*(.75f+.4f*w);m.rough=.34f;}nl=norm(ln+V{(w-.5f)*.12f,(noise(V{x*150.f,lp.y*150.f,8})-.5f)*.12f,0});}else{m.alb=m.alb*(.96f+.07f*fi);m.spec=.034f;m.rough=.46f;nl=norm(ln+V{(noise(V{x*7.f,lp.y*7.f,1})-.5f)*.05f,(noise(V{x*7.f,lp.y*7.f,5})-.5f)*.05f,0});}}
   else if(ln.z<-.45f&&o.tex2.w){m.alb=T3(o.tex2,clampf(1-u,.004f,.996f),clampf(v,.004f,.996f))*(.92f+.12f*fi);m.rough=.7f;m.spec=.018f;}
   else if(o.seed==7)m.alb=V{.030f,.082f,.10f}*(.8f+.4f*fi);return;}
  if(o.type==27){if(part==1||part==6){float g=noise(lp*(part==6?120.f:64.f)),g2=noise(lp*150.f);float e=edge(.030f),wr=sstep(.10f,.62f,e*(.55f+.9f*fbm(lp*9.f,3)));float sc=sstep(.70f,.76f,noise(V{lp.x*2.6f+lp.y*1.7f,lp.y*34.f-lp.x*20.f,lp.z*5.f+3}))*sstep(.50f,.66f,noise(lp*4.2f+V{5,1,2}));m.alb=mixv(V{.030f,.026f,.024f}*(.6f+.8f*g),V{.30f,.165f,.080f},max(wr,sc*.40f));m.spec=.05f;m.rough=mixf(.42f,.72f,wr);float dust=sstep(.80f,1.f,ln.y)*(.3f+.7f*fbm(lp*7.f,3));m.alb=mixv(m.alb,V{.30f,.20f,.15f},dust*.28f);nl=norm(ln+V{(g-.5f)*.34f,(noise(lp*64.f+V{5,5,5})-.5f)*.34f,(g2-.5f)*.20f}*(part==6?.35f:1.f));
     if(part==1){float s=min(fabsf(fabsf(lp.x)-.575f),fabsf(fabsf(lp.y-.47f)-.415f));if(fabsf(ln.z)>.7f&&s<.0075f){float k=sinf((fabsf(fabsf(lp.x)-.575f)<fabsf(fabsf(lp.y-.47f)-.415f)?lp.y:lp.x)*150.f);if(k>-.1f){m.alb=V{.165f,.120f,.078f};m.rough=.8f;}else m.alb=m.alb*.4f;}}return;}
   if(part==2){float g=noise(lp*70.f);float ez=sstep(.050f,.066f,fabsf(lp.z));m.alb=mixv(V{.13f,.055f,.026f},V{.33f,.18f,.09f},sstep(.35f,.8f,fbm(lp*11.f,3)))*(.7f+.5f*g)*(1-.45f*ez);m.spec=.045f;m.rough=.45f;return;}
   if(part==4){m.alb=V{.012f,.016f,.022f};m.spec=.10f;m.rough=.04f;return;}
   brass(part==5?.25f:.60f);if(part==5){float g=o.tex.s((lp.x+.205f)/.41f,1-(lp.y-.087f)/.146f,0);if(g>.35f&&ln.z>.5f){m.metal=0;m.spec=.03f;m.rough=.5f;m.alb=V{.030f,.022f,.018f};}}return;}
  if(o.type==28){if(part==1){brass(.70f);return;}if(part==2){float g=noise(V{lp.x*46.f,lp.y*3.2f,lp.z*46.f}),g2=fbm(V{lp.x*20.f,lp.y*2.f,lp.z*20.f},3);m.alb=mixv(V{.105f,.032f,.016f},V{.30f,.110f,.045f},g*.6f+g2*.4f);m.spec=.06f;m.rough=.20f+.15f*g;return;}
   float R=o.a,u=.5f+lp.x/(2*R)*.92f,v=.5f-lp.y/(2*R)*.92f;float rr=sqrtf(lp.x*lp.x+lp.y*lp.y)/R;float c=cosf(o.rz),s=sinf(o.rz);float a=u-.5f,b=v-.5f;float k=1.f-.16f*rr*rr;u=.5f+(c*a+s*b)*k;v=.5f+(-s*a+c*b)*k;m.alb=T3(o.tex,u,v)*(1.08f-.55f*sstep(.80f,1.f,rr));m.spec=.075f;m.rough=.05f;nl=norm(ln+V{lp.x,lp.y,0}*.22f);return;}
  if(o.type==29){if(part==1){float w=noise(lp*150.f);float e=edge(.026f),wr=sstep(.14f,.60f,e*(.5f+fbm(lp*11.f,3)));m.alb=mixv(V{.018f,.075f,.095f}*(.75f+.45f*w),V{.44f,.34f,.22f},wr);m.rough=.72f;m.spec=.02f;return;}
   if(ln.z>.6f&&o.tex.w){float pw=o.a-.045f;m.alb=T3(o.tex,clampf(lp.x/pw,.004f,.996f),clampf(1-(lp.y-.032f)/(o.b-.064f),.004f,.996f));float fi=noise(V{lp.x*80.f,lp.y*16.f,1});m.alb=m.alb*(.95f+.08f*fi)*(1-.42f*expf(-lp.x/.055f));m.rough=.6f;m.spec=.03f;return;}
   float s=noise(V{lp.z*250.f,lp.y*.8f,lp.x*.8f});if(fabsf(ln.y)>.6f)s=noise(V{lp.z*250.f,lp.x*.8f,3});m.alb=V{.86f,.75f,.55f}*(.50f+.58f*s)*(.86f+.28f*noise(lp*3.f));m.rough=.8f;return;}}
 if(o.type==17){float u=lp.x/o.a+.5f,v=1-lp.y/o.b;float fi=noise(V{lp.x*90.f,lp.y*14.f,1})*.5f+noise(V{lp.x*12.f,lp.y*95.f,2})*.5f;V paper=V{.87f,.80f,.66f}*(.92f+.12f*fi);m.rough=.62f;m.spec=.022f;m.alb=paper;
  if(fabsf(ln.z)>.45f){if(ln.z>0){m.alb=V{powf(o.tex.s(u,v,0),2.2f),powf(o.tex.s(u,v,1),2.2f),powf(o.tex.s(u,v,2),2.2f)}*(.95f+.09f*fi);}else m.alb=paper*(.90f+.12f*fbm(lp*5.f,3));nl=norm(ln+V{(noise(lp*16.f)-.5f)*.12f,(noise(lp*16.f+V{3,3,3})-.5f)*.12f,0});}return;}
 if(o.type==18){m.metal=1;m.spec=1;if(part==2){m.metal=0;m.alb=V{.86f,.80f,.70f};m.spec=.06f;m.rough=.12f;return;}m.alb=V{.86f,.84f,.80f}*(.8f+.25f*noise(lp*30.f));m.rough=.20f;return;}
 if(o.type==24){float n=noise(lp*9.f),n2=noise(lp*60.f);if(part==1){m.alb=mixv(V{.13f,.21f,.040f},V{.34f,.36f,.085f},sstep(.62f,.98f,lp.y+.2f*(n-.5f)))*(.75f+.5f*n2);m.rough=.45f;m.spec=.035f;return;}if(part==2){m.alb=V{.21f,.27f,.075f}*(.8f+.4f*n2);m.rough=.5f;m.spec=.03f;return;}
  if(part==3){m.alb=V{.90f,.85f,.77f}*(.90f+.16f*n2);m.alb=mixv(m.alb,V{.86f,.42f,.40f},sstep(.60f,.85f,noise(lp*34.f+V{3,1,2}))*.35f);m.rough=.6f;m.spec=.02f;return;}if(part==4){m.alb=mixv(V{.86f,.47f,.035f},V{.50f,.23f,.02f},n2);m.rough=.8f;m.spec=.02f;nl=norm(ln+V{(noise(lp*190.f)-.5f)*.8f,(noise(lp*190.f+V{3,3,3})-.5f)*.8f,0});return;}
  float v=noise(V{lp.x*70.f+lp.y*30.f,lp.z*70.f,1});m.alb=mixv(V{.085f,.165f,.045f},V{.20f,.27f,.070f},n)*(.75f+.45f*v);m.rough=.36f;m.spec=.04f;nl=norm(ln+V{(v-.5f)*.25f,0,(v-.5f)*.25f});return;}
 if(o.type==20){float u=lp.x/o.a+.5f,v=lp.z/o.b+.5f;float fi=noise(V{lp.x*80.f,lp.z*16.f,1})*.5f+noise(V{lp.x*14.f,lp.z*84.f,2})*.5f;m.rough=.7f;m.spec=.018f;m.alb=V{.80f,.72f,.57f}*(.92f+.12f*fi);if(ln.y>.4f){m.alb=V{powf(o.tex.s(u,v,0),2.2f),powf(o.tex.s(u,v,1),2.2f),powf(o.tex.s(u,v,2),2.2f)}*(.94f+.11f*fi);nl=norm(ln+V{(noise(lp*13.f)-.5f)*.16f,0,(noise(lp*13.f+V{3,3,3})-.5f)*.16f});}return;}
 if(o.type==21){float n=fbm(lp*12.f+V{3,1,2},4),n2=noise(lp*70.f);m.metal=1;m.spec=1;if(part==3){m.alb=V{.95f,.70f,.36f}*(.7f+.4f*n);m.rough=.30f;return;}float ta=sstep(part==2?.36f:.50f,.70f,n);m.alb=mixv(V{.80f,.78f,.75f},V{.23f,.145f,.10f},ta*.85f)*(.85f+.2f*n2);m.rough=.36f+.26f*ta;float g=noise(V{lp.x*8.f,1,lp.z*90.f});m.alb=m.alb*(.82f+.3f*g);return;}
 if(o.type==22){float n=fbm(lp*9.f,4),n2=noise(lp*60.f);m.spec=.05f;m.rough=.20f;if(part>=10){static const V P[10]={{.62f,.34f,.045f},{.50f,.045f,.030f},{.055f,.20f,.17f},{.10f,.17f,.030f},{.17f,.070f,.030f},{.70f,.50f,.10f},{.46f,.11f,.13f},{.030f,.085f,.17f},{.26f,.10f,.030f},{.55f,.22f,.05f}};m.alb=P[part-10]*(.55f+.75f*n);m.rough=.42f;m.spec=.03f;return;}
  if(part==2||part==4){m.alb=V{.84f,.81f,.73f}*(.90f+.12f*n);static const V W[4]={{.62f,.36f,.06f},{.08f,.24f,.20f},{.52f,.10f,.09f},{.20f,.10f,.05f}};for(int k=0;k<4;k++){float s=sstep(.56f,.66f,fbm(lp*V{6.f,9.f,6.f}+V{k*7.f,k*3.f,1},4));m.alb=mixv(m.alb,W[k],s*(part==4?.75f:.40f));}m.rough=.16f;return;}
  float wr=sstep(.56f,.66f,fbm(lp*13.f+V{1,4,2},3));bool inn=part==3&&ln.z>.3f;m.alb=inn?V{.80f,.76f,.67f}*(.9f+.15f*n):V{.045f,.040f,.045f};if(!inn&&wr>.02f){m.alb=mixv(m.alb,V{.42f,.36f,.30f},wr*.8f);m.rough=.4f;}(void)n2;return;}
 if(o.type==23){float g=noise(V{lp.x*5.f,lp.y*70.f,lp.z*70.f});if(part==1){float ch=sstep(.55f,.68f,fbm(lp*V{7.f,26.f,26.f}+V{2,1,1},3));m.alb=mixv(V{.30f,.045f,.030f},V{.56f,.37f,.20f},ch*.8f)*(.8f+.3f*g);m.spec=.05f;m.rough=.20f;}else if(part==2){m.metal=1;m.spec=1;m.alb=V{.90f,.74f,.46f}*(.8f+.3f*g);m.rough=.24f;}else{m.alb=mixv(V{.20f,.105f,.050f},V{.06f,.22f,.18f},sstep(-.21f,-.29f,lp.x))*(.6f+.7f*noise(V{lp.x*9.f,lp.y*220.f,lp.z*220.f}));m.rough=.5f;m.spec=.03f;}return;}
 if(o.type==25){m.alb=V{.84f,.77f,.62f}*(.92f+.12f*noise(lp*60.f));m.rough=.7f;m.spec=.018f;return;}
 if(o.type==19){float n=fbm(lp*5.f,4),n2=noise(lp*52.f),n3=fbm(lp*17.f+V{2,7,1},3);if(part==2){m.alb=mixv(V{.070f,.038f,.022f},V{.17f,.105f,.062f},n3)*(.55f+.8f*n2);m.rough=.95f;m.spec=.008f;float ms=sstep(.52f,.62f,fbm(lp*6.f+V{4,0,9},3));m.alb=mixv(m.alb,V{.15f,.19f,.045f}*(.6f+.8f*n2),ms*.8f);return;}
  if(part==3){m.alb=V{.20f,.27f,.065f}*(.7f+.6f*n2);m.rough=.55f;m.spec=.03f;return;}
  V c=mixv(V{.60f,.245f,.115f},V{.44f,.155f,.070f},sstep(.35f,.65f,n));c=c*(.86f+.22f*n2);float rg=noise(V{3,lp.y*62.f+n*1.5f,1});c=c*(.93f+.13f*rg);
  float lime=sstep(.50f,.68f,fbm(V{lp.x*3.2f,lp.y*2.0f,lp.z*3.2f}+V{9,3,5},4)+.10f*(n2-.5f)+(lp.y<.14f?.09f*(1-lp.y/.14f):0.f)+(fabsf(lp.y-.45f)<.03f?.10f:0.f));c=mixv(c,V{.80f,.70f,.58f}*(.85f+.2f*n2),lime*.62f);
  float dk=sstep(.60f,.76f,fbm(lp*4.1f+V{1,8,2},4));c=mixv(c,V{.13f,.11f,.05f},dk*.45f);float ch=min(len(V{lp.x-.30f,(lp.y-.655f)*1.2f,lp.z-.345f})-.075f,len(V{lp.x+.405f,(lp.y-.655f)*1.3f,lp.z-.20f})-.048f);if(ch<.018f)c=mixv(c,V{.70f,.32f,.165f}*(.8f+.4f*n2),sstep(.018f,.0f,ch));
  m.alb=c;m.rough=.80f;m.spec=.016f;nl=norm(ln+V{(n2-.5f)*.16f,(rg-.5f)*.22f,(noise(lp*52.f+V{4,4,4})-.5f)*.16f});
  if(HQ){float g1=noise(lp*118.f),g2=noise(V{lp.x*70.f,lp.y*210.f,lp.z*70.f}),pt=sstep(.80f,.88f,noise(lp*78.f+V{9,2,4}));m.alb=m.alb*(.76f+.30f*g1+.18f*g2)*(1-.45f*pt)*(.86f+.28f*sstep(.30f,.62f,lp.y));nl=norm(nl+V{(g1-.5f)*.22f,(g2-.5f)*.30f-.25f*pt,(noise(lp*118.f+V{5,5,5})-.5f)*.22f});}
  if(HQ){float an=atan2f(lp.z,lp.x);float cr=fabsf(an-1.22f+.10f*sinf(lp.y*13.f)+.12f*(noise(V{lp.y*14.f,3,1})-.5f))*.42f;m.alb=m.alb*(1-.72f*sstep(.010f,.0f,cr)*sstep(.24f,.34f,lp.y));                       // the crack
   float mo=sstep(.50f,.64f,fbm(lp*8.f+V{6,2,1},4)+.16f*sstep(.10f,.0f,lp.y)+.12f*sstep(.03f,.0f,fabsf(lp.y-.47f))-.05f);m.alb=mixv(m.alb,V{.105f,.150f,.040f}*(.5f+1.f*n2),mo*.70f);                                 // moss
   float u=((o.c-an)*.42f)/.44f+.5f,v=.5f-(lp.y-.275f)/.22f;if(o.tex.w&&u>0&&u<1&&v>0&&v<1&&lp.y<.47f){float e=.02f,s0=o.tex.s(u,v,0);m.alb=m.alb*(1-.52f*s0);nl=norm(nl+V{0,(o.tex.s(u,v+e,0)-o.tex.s(u,v-e,0))*.55f,0});}}  // the stamp
  return;}
 if(o.type==30){float n=noise(lp*70.f),g=noise(lp*9.f);if(part==2){m.alb=mixv(V{.050f,.135f,.062f},V{.115f,.205f,.075f},sstep(.3f,.75f,g))*(.75f+.5f*n);m.spec=.045f;m.rough=.42f;}else{m.alb=V{.20f,.105f,.050f}*(.7f+.6f*n);m.spec=.02f;m.rough=.7f;}return;}
 if(o.type==33||(o.type==32&&part==3)){m.alb=V{1.f,.95f,.84f};m.spec=.045f;m.rough=.16f;return;}
 if(o.type==32){if(part==2){float g=noise(lp*40.f)*.6f+noise(lp*13.f)*.4f;m.alb=mixv(V{.085f,.075f,.072f},V{.22f,.095f,.045f},sstep(.42f,.70f,g));m.spec=.10f;m.rough=.42f;return;}
  float an=atan2f(lp.z,lp.x),a=an/6.2831853f*17;int id=(int)floorf(a);uint32_t h=(uint32_t)((id+40)*2654435761u);float j=((h>>20)&255)/255.f;float gr=noise(V{an*26.f,lp.y*2.6f,j*9}),g2=fbm(V{an*9.f,lp.y*3.5f,j*7},4);m.alb=mixv(V{.52f,.33f,.165f},V{.30f,.165f,.075f},sstep(.30f,.75f,gr*.55f+g2*.45f))*(.74f+.40f*j);
  float seam=sstep(.42f,.50f,fabsf(a-id-.5f));m.alb=m.alb*(1-.55f*seam);float wet=sstep(.20f,.0f,lp.y)*(.6f+.4f*g2);m.alb=m.alb*(1-.35f*wet);
  if(o.tex.w&&lp.z>0&&ln.z*lp.z>0){float w=lp.x/.62f+.5f,v=(.455f-lp.y)/.21f;if(w>.002f&&w<.998f&&v>.002f&&v<.998f){float k=o.tex.s(w,v,0)*(.80f+.35f*noise(lp*60.f));m.alb=mixv(m.alb,V{.050f,.026f,.016f},clampf(k,0,1)*.90f);}}   // her name, burned in with a hot iron
  m.spec=.035f;m.rough=.46f;nl=norm(ln+V{(gr-.5f)*.10f,0,(gr-.5f)*.06f});return;}
 if(o.type==31){float n=noise(V{lp.x*24.f,lp.y*90.f,lp.z*24.f});m.alb=(part==1?V{.80f,.58f,.24f}:part==2?V{.68f,.47f,.18f}:V{.86f,.68f,.34f})*(.74f+.4f*n);m.spec=.04f;m.rough=.35f;return;}
 if(o.type==9){float n=fbm(lp*6.f,4),n2=noise(lp*60.f);if(part==1){float an=atan2f(lp.z,lp.x);float r=sqrtf(lp.x*lp.x+lp.z*lp.z);float gr=noise(V{lp.x*3.f+n*1.2f,lp.y*34.f+n*4.f,lp.z*3.f});float g2=noise(V{an*3.f,r*20.f,lp.y*30.f});m.alb=mixv(V{.40f,.205f,.085f},V{.20f,.092f,.038f},sstep(.35f,.72f,gr*.7f+g2*.3f))*(.82f+.3f*n2);float rim=sstep(.50f,.545f,lp.y);m.alb=mixv(m.alb,V{.50f,.30f,.15f},rim*.45f*sstep(.4f,.7f,noise(lp*22.f)));m.spec=.045f;m.rough=.34f;nl=norm(ln+V{0,(gr-.5f)*.10f,0});
   if(o.tex.w&&ln.x*lp.x+ln.z*lp.z>0&&lp.y>.045f&&lp.y<.505f){float u=.5f-(an-1.5707963f-o.c)/6.2831853f;u-=floorf(u);float v=(.505f-lp.y)/.46f,k=o.tex.s(u,v,3);V c{powf(o.tex.s(u,v,0),2.2f),powf(o.tex.s(u,v,1),2.2f),powf(o.tex.s(u,v,2),2.2f)};float du=1.6f/o.tex.w,dv=1.6f/o.tex.h;float gx=o.tex.s(u+du,v,3)-k,gy=o.tex.s(u,v+dv,3)-k;m.alb=mixv(m.alb,c*(.90f+.16f*n2),k);m.rough=mixf(m.rough,.30f,k);m.spec=mixf(m.spec,.05f,k);nl=norm(nl+V{-gx*lp.z*.5f,gy*.35f,gx*lp.x*.5f});}   // old paint around the outside: glossier than the wood, with an edge where it has flaked
   return;}
  if(part==2){float lump=fbm(lp*15.f,3);m.alb=V{1.0f,.86f,.58f}*(.90f+.18f*lump);float cin=sstep(.60f,.72f,noise(lp*41.f))*sstep(.45f,.6f,fbm(V{lp.x*4.f,2,lp.z*4.f},3))*sstep(.1f,.5f,ln.y);if((int)o.a!=2)m.alb=mixv(m.alb,V{.33f,.14f,.045f},cin*.75f);m.spec=.045f;m.rough=.26f+.2f*n;float e=.02f;float a=noise(lp*17.f),b=noise(lp*17.f+V{e*17,0,0}),c=noise(lp*17.f+V{0,0,e*17});nl=norm(ln+V{-(b-a)*.42f,0,-(c-a)*.42f});return;}
  m.alb=V{.96f,.66f,.115f}*(.90f+.16f*n);m.spec=.05f;m.rough=.14f;return;}
 if(o.type==10||(o.type==11&&part==3)){float gr=o.type==10?noise(V{lp.x*2.2f,lp.y*60.f,lp.z*60.f}):noise(V{lp.x*50.f,lp.y*3.f,lp.z*50.f});m.alb=mixv(V{.56f,.335f,.155f},V{.34f,.18f,.075f},sstep(.35f,.75f,gr))*(.85f+.25f*noise(lp*9.f));m.spec=.04f;m.rough=.38f;return;}
 if(o.type==11&&part==1&&o.tex.w&&lp.y>.10f&&lp.y<.40f){float n=fbm(lp*7.f+V{3,1,2},4),n2=noise(lp*46.f);float an=atan2f(lp.z,lp.x),u=.5f-(an-1.5707963f)/2.75f,v=(.385f-lp.y)/.225f;float k=u>0&&u<1&&v>0&&v<1?o.tex.s(u,v,0):0.f;float tar=clampf(sstep(.40f,.66f,n)*.7f+k*.95f,0,1);m.metal=1;m.spec=1;m.alb=mixv(V{.95f,.70f,.36f},V{.16f,.09f,.045f},tar);m.rough=.24f+.34f*tar+.1f*n2;nl=norm(ln+V{(noise(lp*13.f)-.5f)*.14f+(n2-.5f)*.06f,(noise(lp*13.f+V{5,5,5})-.5f)*.14f,(n2-.5f)*.06f});return;}
 if(o.type==11){if(part==2){float g=noise(lp*60.f)*.6f+noise(lp*17.f)*.4f;m.alb=V{.20f,.085f,.036f}*(.6f+.8f*g);m.spec=.045f;m.rough=.42f;nl=norm(ln+V{(noise(lp*70.f)-.5f)*.10f,(noise(lp*70.f+V{3,3,3})-.5f)*.10f,0});return;}
  float n=fbm(lp*7.f+V{3,1,2},4),n2=noise(lp*46.f);float tar=clampf(sstep(.40f,.66f,n)*.9f,0,1);m.metal=1;m.spec=1;m.alb=mixv(V{.95f,.70f,.36f},V{.30f,.19f,.10f},tar);m.rough=.26f+.32f*tar+.1f*n2;nl=norm(ln+V{(noise(lp*13.f)-.5f)*.16f+(n2-.5f)*.07f,(noise(lp*13.f+V{5,5,5})-.5f)*.16f,(n2-.5f)*.07f});return;}
 if(o.type==12){if(part==2){float bn=fbm(lp*17.f,3);m.metal=1;m.spec=1;m.alb=mixv(V{1.0f,.80f,.42f},V{.45f,.28f,.12f},sstep(.42f,.66f,bn)*.7f);m.rough=.26f+.25f*bn;return;}
  if(part==3){int a=(int)floorf((lp.x+.48f)/.12f),b=(int)floorf((lp.z+.32f)/.08f);bool ed=fabsf(lp.x)>.48f||fabsf(lp.z)>.32f;float g=noise(V{lp.x*4.f,lp.z*50.f,2});m.alb=ed?V{.16f,.070f,.030f}:((a+b)&1)?V{.11f,.050f,.026f}:V{.70f,.52f,.31f};m.alb=m.alb*(.82f+.34f*g);m.spec=.045f;m.rough=.24f;return;}
  if(part>=4){float g=noise(lp*30.f);m.alb=part==4?V{.82f,.71f,.52f}*(.86f+.2f*g):V{.062f,.036f,.028f}*(.8f+.5f*g);m.spec=.05f;m.rough=.20f;return;}
  float w1=noise(V{lp.x*1.1f,lp.y*3.f+lp.z*3.f,2});float gr=fabsf(ln.x)>.6f?noise(V{lp.z*2.f,lp.y*26.f+w1*5.f,4}):noise(V{lp.x*26.f+w1*4.f,lp.y*2.2f+w1*1.5f,4});float f=noise(V{lp.x*50.f,lp.y*3.f,lp.z*50.f});if(ln.y>.6f||fabsf(lp.y-.945f)<.04f||fabsf(lp.y-.115f)<.05f||fabsf(lp.y-.22f)<.055f)gr=noise(V{lp.x*2.f+w1,lp.y*30.f+lp.z*26.f+w1*4.f,4});
  m.alb=mixv(V{.330f,.120f,.044f},V{.130f,.044f,.018f},sstep(.28f,.76f,gr))*(.80f+.36f*f);float e=.018f;int q;float cav=clampf((sdf(o,lp+ln*e,q)-e*.85f)/e*-3.f,0,1);m.alb=m.alb*(1-.72f*cav);float gn=noise(lp*34.f);float wr=sstep(.0f,.03f,.012f-(.98f-fabsf(lp.x))+(gn-.5f)*.03f);m.alb=mixv(m.alb,V{.42f,.24f,.12f},clampf(wr,0,1)*.5f);m.spec=.050f;m.rough=.22f+.12f*f;return;}
 if(o.type==13){if(part==2){int a=(int)floorf((lp.x+.86f)/.215f),b=(int)floorf((lp.z+.86f)/.215f);float ux=(lp.x+.86f)/.215f-a,uz=(lp.z+.86f)/.215f-b;float g=((a+b)&1)?noise(V{lp.x*5.f,lp.z*46.f,(float)a}):noise(V{lp.x*46.f,lp.z*5.f,(float)b});m.alb=((a+b)&1)?V{.125f,.052f,.026f}:V{.74f,.55f,.33f};m.alb=m.alb*(.78f+.42f*g);float ed=min(min(ux,1-ux),min(uz,1-uz));m.alb=m.alb*(.6f+.4f*sstep(0.f,.03f,ed));m.spec=.045f;m.rough=.22f+.1f*noise(lp*20.f);return;}
  float g=noise(V{lp.x*3.f,lp.z*30.f,1})*.6f+noise(V{lp.x*30.f,lp.z*3.f,1})*.4f;m.alb=mixv(V{.26f,.105f,.040f},V{.11f,.042f,.018f},g);m.spec=.045f;m.rough=.26f;return;}
 if(o.type==14){float g=noise(lp*22.f),g2=noise(V{lp.x*60.f,lp.y*5.f,lp.z*60.f});m.alb=o.b<.5f?V{.84f,.73f,.54f}*(.82f+.16f*g+.10f*g2):V{.060f,.034f,.027f}*(.75f+.5f*g);m.spec=.05f;m.rough=.19f+.08f*g;if(lp.y<.006f){m.alb=V{.030f,.060f,.036f}*(.7f+.6f*g2);m.spec=0;m.rough=.9f;}return;}
 if(o.type==15){if(part==1){float n=fbm(lp*15.f,4);m.metal=1;m.spec=1;m.alb=mixv(V{1.0f,.80f,.44f},V{.42f,.26f,.11f},sstep(.42f,.68f,n)*.85f);m.rough=.24f+.30f*n;nl=norm(ln+V{(noise(lp*60.f)-.5f)*.08f,0,(noise(lp*60.f+V{3,3,3})-.5f)*.08f});return;}if(part==2){float n=fbm(lp*8.f,3);m.alb=V{.90f,.82f,.64f}*(.90f+.16f*n);m.spec=.045f;m.rough=.34f;return;}m.alb=V{.02f,.016f,.014f};m.rough=.9f;return;}
 if(o.type==16&&part==1&&o.b>.5f){static const V C[6]={{},{.44f,.055f,.038f},{.055f,.115f,.33f},{.72f,.43f,.10f},{.10f,.24f,.10f},{.050f,.045f,.050f}};float ch=sstep(.62f,.74f,fbm(lp*V{6.f,20.f,20.f}+V{o.b*7,0,0},3));float bt=o.a>0?sstep(.50f,.34f,lp.x+.06f*noise(lp*30.f))*sstep(.38f,.55f,noise(lp*V{13.f,40.f,40.f})):0.f;m.alb=mixv(C[(int)o.b]*(.86f+.28f*noise(lp*40.f)),V{.56f,.38f,.21f},clampf(ch*.7f+bt,0,1));m.spec=.05f;m.rough=.22f+.4f*bt;return;}
 if(o.type==16){if(part==1){float ch=sstep(.60f,.72f,fbm(lp*V{6.f,20.f,20.f},3));m.alb=mixv(V{.035f,.120f,.090f},V{.45f,.30f,.16f},ch*.7f);m.spec=.05f;m.rough=.22f;}else if(part==2){m.alb=V{.70f,.48f,.27f}*(.8f+.4f*noise(V{lp.x*8.f,lp.y*90.f,lp.z*90.f}));m.rough=.6f;m.spec=.02f;}else if(part==3){m.alb=V{.04f,.04f,.045f};m.spec=.06f;m.rough=.3f;}else if(part==4){m.metal=1;m.spec=1;m.alb=V{.92f,.72f,.38f};m.rough=.3f+.2f*sstep(.4f,.6f,.5f+.5f*sinf(lp.x*190.f));}else{m.alb=V{.62f,.22f,.18f}*(.8f+.3f*noise(lp*40.f));m.rough=.8f;m.spec=.01f;}return;}
 if(o.type==3){float ln2=fabsf(fmodf(lp.y*1.f+fabsf(lp.x)*.0f+10.f,.085f)-.0425f);V c{.90f,.885f,.84f};float cr=noise(lp*9.f);c=c*(.93f+.09f*cr);c=mixv(c,V{.42f,.58f,.78f},sstep(.0052f,.0022f,ln2)*.75f);m.alb=c;m.alb=m.alb*(.95f+.08f*noise(lp*120.f));nl=norm(ln+V{(noise(lp*7.f)-.5f)*.34f+(noise(lp*19.f)-.5f)*.12f,(noise(lp*7.f+V{3,3,3})-.5f)*.34f+(noise(lp*19.f+V{3,3,3})-.5f)*.12f,(noise(lp*7.f+V{8,3,1})-.5f)*.2f});return;}
 if(o.type==4){float n=noise(lp*8.f);if(part==1){m.alb=o.col*(.9f+.2f*n);m.spec=.045f;m.rough=.16f;float dr=sstep(.30f,.34f,lp.y+.05f*sinf(atan2f(lp.z,lp.x)*5)+.03f*n);m.alb=mixv(V{.60f,.48f,.34f}*(.85f+.3f*n),m.alb,dr);if(dr<.5f){m.spec=.02f;m.rough=.7f;}}
  else if(part==2){float s=noise(V{lp.x*40,lp.y*3,lp.z*40});m.alb=V{.42f,.20f,.09f}*(.7f+.6f*s);m.spec=.04f;m.rough=.25f;}else if(part==3){m.alb=V{.80f,.79f,.76f};m.metal=1;m.spec=1;m.rough=.25f;}else{m.alb=V{.10f,.06f,.04f}*(.6f+.9f*noise(lp*90.f));}return;}
 if(o.type==6){if(part==2){m.metal=1;m.spec=1;float bn=fbm(lp*17.f,3);m.alb=mixv(V{1.0f,.78f,.40f},V{.42f,.26f,.11f},sstep(.40f,.66f,bn)*.8f);m.rough=.28f+.32f*bn;nl=norm(ln+V{(noise(lp*70.f)-.5f)*.12f,(noise(lp*70.f+V{4,4,4})-.5f)*.12f,0});return;}if(part==3){m.alb=V{.62f,.36f,.14f}*(.75f+.5f*noise(V{lp.x*6,lp.y*90,lp.z*90}));m.spec=.045f;m.rough=.3f;return;}if(part==4){m.alb=V{.55f,.42f,.24f}*(.6f+.7f*noise(lp*120.f));return;}
  float w1=noise(V{lp.x*.9f,lp.y*7.f+lp.z*5.f,2}),gr=noise(V{lp.x*2.2f+w1*1.5f,(lp.y+lp.z*.8f)*26.f+w1*5.f,4}),f=noise(V{lp.x*2.4f,lp.y*50.f,lp.z*50.f});m.alb=mixv(V{.235f,.105f,.042f},V{.110f,.046f,.020f},sstep(.3f,.75f,gr))*(.80f+.38f*f);
  static const float ds[7][4]={{.55f,.30f,.075f,0},{.66f,.20f,.045f,1},{-.62f,-.28f,.055f,2},{.42f,.36f,.030f,1},{.70f,-.30f,.050f,0},{-.70f,.05f,.028f,0},{.10f,.40f,.034f,2}};if(ln.y>.7f)for(auto&q:ds){float dx=lp.x-q[0],dz=lp.z-q[1];float rr=sqrtf(dx*dx*.6f+dz*dz*1.5f)+(noise(lp*16.f)-.5f)*.045f;if(rr<q[2]){m.alb=q[3]<.5f?V{.80f,.74f,.60f}:q[3]<1.5f?V{.07f,.17f,.26f}:V{.70f,.36f,.05f};}}
  float ex=.90f-fabsf(lp.x),ey=min(lp.y,.44f-lp.y),ez=.52f-fabsf(lp.z);float ed=fabsf(ln.y)>.6f?min(ex,ez):fabsf(ln.z)>.6f?min(ex,ey):min(ez,ey);
  float gn=noise(lp*38.f)*.6f+noise(lp*15.f)*.4f;float wr=sstep(0.f,.05f,.016f-ed*1.1f+(gn-.52f)*.07f);m.alb=mixv(m.alb,V{.36f,.215f,.11f},wr*.65f);float dk=sstep(.55f,.75f,fbm(lp*V{2.f,5.f,5.f}+V{3,1,9},4));m.alb=m.alb*(1-.25f*dk);m.spec=.045f;m.rough=.30f;nl=norm(ln+V{0,(f-.5f)*.035f*(fabsf(ln.z)>.6f?1.f:0.f),(f-.5f)*.035f*(ln.y>.6f?1.f:0.f)});return;}
 {float n=noise(lp*3.f+V{(float)o.seed,2,3});m.alb=o.col*(.6f+.8f*n);m.spec=.04f;m.rough=.4f;}
}
static bool trace(V ro,V rd,Hit&h){h.t=1e9;h.id=-1;
 if(rd.y<-1e-6f){float t=-ro.y/rd.y;if(t>1e-4f&&t<h.t){V p=ro+rd*t;if(p.z>wallZ&&fabsf(p.x)<16&&p.z<9.4f){h.t=t;h.id=0;}}}
 if(rd.z<-1e-6f){float t=(wallZ-ro.z)/rd.z;if(t>1e-4f&&t<h.t){V p=ro+rd*t;if(p.y>=0&&p.y<15&&fabsf(p.x)<16){h.t=t;h.id=1;}}}
 int bi=-1;EACH(meets(ro,rd,h.t)){int i=__builtin_ctzll(m_);float th;if(march(objs[i],ro,rd,h.t,th)&&th<h.t){h.t=th;bi=i;}}
 if(bi<0&&h.id<0)return false;h.p=ro+rd*h.t;
 if(bi>=0){auto&o=objs[bi];V lp=o.toL(h.p);float e=o.type==2?.0025f:.0009f;int q;V n{sdf(o,lp+V{e,0,0},q)-sdf(o,lp-V{e,0,0},q),sdf(o,lp+V{0,e,0},q)-sdf(o,lp-V{0,e,0},q),sdf(o,lp+V{0,0,e},q)-sdf(o,lp-V{0,0,e},q)};float nl=len(n);n=nl>1e-9f?n*(1/nl):V{0,1,0};V ns;objMat(o,lp,n,h,ns);h.n=norm(o.dirW(ns));if(dot(h.n,rd)>0){V g=norm(o.dirW(n));h.n=dot(g,rd)>0?g*-1:g;}h.set=false;h.g=norm(o.dirW(n));}
 else{h.set=true;setMat(h.p,h.id==1,h);h.g=h.id==1?V{0,0,1}:V{0,1,0};}
 return true;}
static V env0{.115f,.117f,.135f};static V envBox{1.75f,1.70f,1.62f};static V envBoxD;
static float boxW(V d){return sstep(.84f,.91f,dot(d,envBoxD));}
static V stripD{0,.9925f,.122f};static V stripC{3.7f,3.2f,2.55f};
static float stripW(V d){return sstep(.968f,.985f,dot(d,stripD))*(d.z>0?1.f:0.f);}
static V envBase(V d){float b=.55f+.45f*clampf(d.y,0,1);return env0*b;}
static V env(V d){return envBase(d)+V{.62f,.55f,.45f}*(sstep(-.05f,.9f,d.y)*(.35f+.65f*sstep(-.6f,.8f,dot(d,V{-.45f,.55f,.70f}))))+envBox*boxW(d)+stripC*stripW(d);}
static V cosDir(V n,Rng&r){float a=6.2831853f*r.f(),z=2*r.f()-1,q=sqrtf(max(0.f,1-z*z));V v=n+V{q*cosf(a),q*sinf(a),z};float l=len(v);return l<1e-4f?n:v*(1/l);}
static float D_ggx(float nh,float a){float a2=a*a;float d=nh*nh*(a2-1)+1;return a2/(3.14159265f*d*d);}
static float Vis(float nl,float nv,float a){float k=a*.5f;return .25f/((nl*(1-k)+k)*(nv*(1-k)+k));}
static V fres(V f0,float c){float k=powf(1-clampf(c,0,1),5);return f0+(V{1,1,1}-f0)*k;}
static V brdf(const Mat&m,V n,V v,V l){float nl=dot(n,l),nv=max(dot(n,v),1e-3f);if(nl<=0)return{0,0,0};V hv=norm(v+l);float a=max(m.rough*m.rough,.004f);V f0=m.metal>.5f?m.alb:V{m.spec,m.spec,m.spec};V F=fres(f0,dot(hv,v));float sp=m.spec>0?D_ggx(max(dot(n,hv),0.f),a)*Vis(nl,nv,a):0;V d=m.metal>.5f?V{0,0,0}:m.alb*(1/3.14159265f);if(m.spec<=0)F={0,0,0};return (d+F*sp)*nl;}
static V keyL(const Hit&h,V v,Rng&r,bool withCards){float a=6.2831853f*r.f(),q=Lr*sqrtf(r.f());V l=Lp+V{q*cosf(a),q*sinf(a),0};V d=l-h.p;float D2=dot(d,d);d=d*(1/sqrtf(D2));V b=brdf(h.m,h.n,v,d);if(b.x+b.y+b.z<=0)return{0,0,0};V p=h.p+h.n*.003f;if(occl(p,l,h.set,r.f()))return{0,0,0};float vv=withCards?cardVis(h.p,l):1;if(HQ&&h.set&&h.id==1){V s=norm(V{Lp.x*.80f,-.55f,.95f});vv*=clampf(.30f+.70f*dot(h.n,s)/s.z,.35f,1.75f);}return b*Lc*(vv*coneF(h.p)*100.f/D2);}
static V radiance(V ro,V rd,Rng&r,int depth,bool sp);
static V inCone(V ax,float cm,Rng&r){float ct=1-r.f()*(1-cm),st=sqrtf(max(0.f,1-ct*ct)),w=6.2831853f*r.f();V t=norm(cross(fabsf(ax.y)<.9f?V{0,1,0}:V{1,0,0},ax)),bt=cross(ax,t);return norm(t*(st*cosf(w))+bt*(st*sinf(w))+ax*ct);}
// how open the air is just above a point of the table or wall: 1 far from everything, near 0 under an edge
static float contact(V p,V n){float a=1;const uint64_t nb=around(p,.45f);if(!nb)return 1;static const float R[3]={.030f,.085f,.22f},G[3]={.42f,.34f,.26f};for(int i=0;i<3;i++){V q=p+n*R[i];float d=R[i];EACH(nb){auto&o=ONE();V l=o.toL(q);float bx=max(max(o.bmin.x-l.x,l.x-o.bmax.x),max(max(o.bmin.y-l.y,l.y-o.bmax.y),max(o.bmin.z-l.z,l.z-o.bmax.z)))*o.scale;if(bx>d)continue;int part;d=min(d,max(sdf(o,l,part)*o.scale,0.f));}a*=1-G[i]*(1-d/R[i]);}return a;}
static bool open_(V p,V d){if(d.z<-1e-5f){float t=(wallZ-p.z)/d.z;if(p.y+d.y*t<15)return false;}if(d.y<0)return false;EACH(meets(p,d,30.f)){auto&o=ONE();float th;if(march(o,p,d,30.f,th))return false;}return true;}
// the soft window and the overhead strip, aimed at directly so they leave no specks
static V softL(const Hit&h,Rng&r){if(h.m.metal>.5f)return{0,0,0};V L{0,0,0};V p=h.p+h.g*.004f;
 {V d=inCone(envBoxD,.84f,r);float nl=dot(h.n,d);if(nl>0&&dot(h.g,d)>0){float w=boxW(d);if(w>0&&open_(p,d))L=L+envBox*(w*nl*1.00531f);}}
 {V d=inCone(stripD,.968f,r);float nl=dot(h.n,d);if(nl>0&&dot(h.g,d)>0){float w=stripW(d);if(w>0&&open_(p,d))L=L+stripC*(w*nl*.201062f);}}
 return h.m.alb*L*(1/3.14159265f);}
static V bounce(const Hit&h,V rd,Rng&r,int depth){V v=rd*-1;float a=max(h.m.rough*h.m.rough,.004f);V f0=h.m.metal>.5f?h.m.alb:V{h.m.spec,h.m.spec,h.m.spec};float ps=h.m.metal>.5f?1:(h.m.spec>0?.25f:0);V p=h.p+h.n*.003f;
 if(r.f()<ps){float u=r.f(),w=6.2831853f*r.f();float ct=sqrtf((1-u)/(1+(a*a-1)*u)),st=sqrtf(max(0.f,1-ct*ct));V t=norm(cross(fabsf(h.n.y)<.9f?V{0,1,0}:V{1,0,0},h.n)),bt=cross(h.n,t);V hv=norm(t*(st*cosf(w))+bt*(st*sinf(w))+h.n*ct);V l=hv*(2*dot(v,hv))-v;float nl=dot(h.n,l);if(nl<=0)return{0,0,0};{float q=dot(h.g,l);if(q<.02f)l=norm(l+h.g*(.04f-q));}float nv=max(dot(h.n,v),1e-3f),vh=max(dot(v,hv),1e-3f),nh=max(dot(h.n,hv),1e-3f);V F=fres(f0,vh);V c=F*(4*Vis(nl,nv,a)*nl*vh/nh/ps);c={min(c.x,4.f),min(c.y,4.f),min(c.z,4.f)};return c*radiance(p,l,r,depth+1,true);}
 V l=cosDir(h.n,r);{float q=dot(h.g,l);if(q<.01f)l=norm(l-h.g*(q*1.98f-.01f));}return h.m.alb*(1/(1-ps))*radiance(p,l,r,depth+1,false);}
static V radiance(V ro,V rd,Rng&r,int depth,bool sp){Hit h;if(!trace(ro,rd,h))return sp?env(rd):envBase(rd);V L=keyL(h,rd*-1,r,true)+softL(h,r);if(depth<3)L=L+bounce(h,rd,r,depth);L=ok(L);L={min(L.x,6.f),min(L.y,6.f),min(L.z,6.f)};return L;}
static Obj mk(int type,V pos,float ry,float scale,V mn,V mx){Obj o;o.type=type;o.pos=pos;o.ry=ry;o.scale=scale;o.bmin=mn;o.bmax=mx;return o;}
static void book(float x,float z,float ry,float w,float h,float t,V col,const char*tex){Obj o=mk(0,{x,0,z},ry,1,{-w/2-.1f,-.01f,-t/2-.03f},{w/2+.02f,h+.01f,t/2+.03f});o.a=w;o.b=h;o.c=t;o.col=col;o.liar=true;o.step=.9f;if(tex)o.tex.load(tex);o.prep();objs.push_back(std::move(o));}
static void key(float x,float z,float ry,int seed){Obj o=mk(1,{x,.036f,z},ry,1.22f,{-.19f,-.06f,-.18f},{.76f,.06f,.20f});o.seed=seed;o.step=.8f;o.prep();objs.push_back(std::move(o));}
static int scene(int c,char**a){string sc=a[1];
 rockN.clear();rockD.clear();Lp={c>7?(float)atof(a[7]):-1.7f,2.35f,9.6f};envBoxD=norm(V{-.55f,.75f,.62f});V cam{0,4.9f,17},tgt{0,2.03f,-1};float fov=29.5f;float focZ=.1f,ap=.05f;wx0=-3;wx1=3;wy0=0;wy1=10;
 const char*cf=getenv("CARDS");FILE*f=fopen(cf?cf:("cards_"+sc+".txt").c_str(),"r");if(f){float z,x0,x1,y0,y1;char fn[256];while(fscanf(f,"%f %f %f %f %f %255s",&z,&x0,&x1,&y0,&y1,fn)==6){Card k{z,x0,x1,y0,y1,{}};k.m.load(fn);cards.push_back(std::move(k));}fclose(f);}
 HQ=sc[0]=='f'||getenv("HQ");if(HQ&&!(wall6.load("tex/wall6.tex")&&tab6.load("tex/table6.tex")&&wall6.c==6&&tab6.c==6)){fprintf(stderr,"run: python3 surf6.py\n");return 2;}
 if(sc[0]!='t'){wallCol={.87f,.090f,.050f};tabCol={.76f,.070f,.042f};Lc={1.0f,.93f,.82f};}
 if(sc=="knew"||sc=="knew0"){book(-1.42f,.10f,.26f,1.06f,1.60f,.34f,{.040f,.085f,.135f},"tex/currer.tex");book(-.02f,-.02f,-.08f,1.12f,1.83f,.40f,{.92f,.775f,.54f},"tex/ellis.tex");objs.back().seed=1;book(1.38f,.12f,-.30f,.98f,1.50f,.28f,{.055f,.12f,.075f},"tex/acton.tex");}
 if(sc=="knew"){key(-1.76f,.92f,.16f,1);key(-.40f,1.02f,-.10f,2);key(1.00f,.90f,.12f,3);}
 if(sc=="letter"){book(-.99f,-.02f,.20f,1.06f,1.60f,.34f,{.040f,.085f,.135f},"tex/currer.tex");
  Obj e=mk(7,{.47f,.004f,.40f},-.07f,1.f,{-1.06f,-.02f,-.36f},{1.06f,1.26f,.10f});e.a=2.02f;e.b=1.20f;e.c=0;e.tex.load("tex/letter.tex");e.liar=true;e.reach=.55f;e.step=.9f;e.prep();objs.push_back(std::move(e));
  if(c<=9)key(.92f,1.22f,.14f,4);}
 if(sc=="office"){Obj e=mk(7,{-.50f,.004f,.20f},.10f,1.f,{-1.0f,-.02f,-.62f},{1.0f,1.80f,.12f});e.a=1.86f;e.b=1.10f;e.c=1;e.tex.load("tex/letter.tex");e.liar=true;e.reach=.55f;e.step=.8f;e.prep();objs.push_back(std::move(e));
  Obj k=mk(8,{1.30f,0,.34f},.0f,.86f,{-.42f,-.02f,-.42f},{.92f,2.16f,.42f});k.liar=true;k.reach=.6f;k.step=.8f;k.prep();objs.push_back(std::move(k));
  if(c<=9){key(-.98f,1.20f,.12f,5);key(.42f,1.32f,-.10f,6);}}
 if(sc=="ship"){cam={0,8.6f,14.0f};tgt={0,1.60f,-.35f};fov=28.5f;focZ=-.2f;wallZ=-2.6f;
  Obj b=mk(3,{.05f,.02f,-1.05f},.22f,1.18f,{-.82f,-.02f,-.26f},{.82f,.78f,.26f});b.liar=true;b.reach=.5f;b.step=.95f;b.prep();objs.push_back(std::move(b));
  if(c<=9){static const float jx[7]={0,.012f,-.010f,.008f,-.006f,.012f,-.004f},ja[7]={.05f,-.04f,.03f,-.05f,.04f,-.02f,.05f};for(int i=0;i<7;i++)key(-1.545f+i*.515f+jx[i],1.62f+.05f*((i*3)%4-1.5f)*.6f,1.5708f+ja[i],1+i);}}
 if(sc=="end"){cam={0,8.6f,14.0f};tgt={0,1.60f,-.35f};fov=28.5f;focZ=-.9f;wallZ=-2.6f;
  Obj b=mk(6,{.02f,0,-1.0f},.10f,1.f,{-.94f,-.01f,-.56f},{.94f,.52f,.62f});b.liar=true;b.reach=.8f;b.step=.9f;b.prep();objs.push_back(std::move(b));
  if(c<=9)key(1.12f,.55f,.50f,6);}

 auto put=[&](int type,V pos,float ry,float rz,float scale,V mn,V mx,float a,float b,float reach,float step,bool liar=true){Obj o=mk(type,pos,ry,scale,mn,mx);o.rz=rz;o.a=a;o.b=b;o.liar=liar;o.reach=reach;o.step=step;o.seed=(int)objs.size();o.prep();objs.push_back(std::move(o));};
 auto high=[&](){cam={0,8.6f,14.0f};tgt={0,1.60f,-.35f};fov=28.5f;focZ=-.9f;wallZ=-2.6f;};
 auto mid=[&](){cam={0,7.4f,15.4f};tgt={0,1.98f,-.70f};fov=27.f;focZ=.3f;wallZ=-2.6f;};      // between the two: you see into a bowl and up to a hat. MID in reel6.py
 auto blue=[&](){wallCol={.27f,.40f,.70f};tabCol={.22f,.33f,.60f};inkCol={.98f,.90f,.78f};Lc={.88f,.94f,1.0f};};
 auto keyRow=[&](int n,float x0,float dx,float z){static const float ja[10]={.05f,-.04f,.03f,-.05f,.04f,-.02f,.05f,-.03f,.04f,-.05f};for(int i=0;i<n;i++)key(x0+i*dx+.006f*((i*7)%3-1),z+.03f*((i*3)%4-1.5f)*.6f,1.5708f+ja[i],1+i);};
 bool wk=c<=9;string ks=c>9?a[9]:"";
 if(sc.rfind("tbowl",0)==0){blue();high();int st=sc[5]-'0';if(st==2)put(9,{-.10f,.150f,-.80f},-1.5708f,-.42f,1.12f,{-.72f,-.01f,-.72f},{.72f,.66f,.72f},st,0,.6f,.8f);else put(9,{-.10f,0,-.80f},.4f,0,1.12f,{-.72f,-.01f,-.72f},{.72f,.66f,.72f},st,0,.6f,.8f);
  if(st!=1)put(10,{.86f,.0f,.12f},.34f,0,1.12f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);else put(10,{.02f,.36f,-.62f},-.32f,.42f,1.12f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);}
 if(sc=="tbell"){blue();high();put(11,{.05f,0,-.75f},.38f,0,1.05f,{-.50f,-.01f,-.36f},{.50f,1.42f,.36f},0,0,.7f,.7f);}
 if(sc=="tship"){blue();high();focZ=-.2f;put(3,{.05f,.02f,-1.05f},.22f,0,1.18f,{-.82f,-.02f,-.26f},{.82f,.78f,.26f},0,0,.5f,.95f);}
 if(sc=="trocks"){vector<V> n={{-.9f,.25f,.3f},{.85f,.30f,.35f},{.1f,.35f,.95f},{-.2f,.3f,-.95f},{-.6f,.85f,.2f},{.75f,.62f,-.2f},{.2f,.9f,.5f},{0,-1,0},{-.75f,-.12f,.7f},{.8f,-.15f,.6f},{.55f,.1f,-.8f},{-.7f,.1f,-.7f},{-.25f,.62f,.8f}};float d[]={.50f,.44f,.50f,.44f,1.10f,.92f,1.36f,.03f,.50f,.47f,.45f,.50f,.98f};for(size_t i=0;i<n.size();i++){float l=len(n[i]);rockN.push_back(n[i]*(1/l));rockD.push_back(d[i]);}
  blue();put(2,{-1.30f,0,.05f},.35f,.06f,1.14f,{-.85f,-.02f,-.75f},{.85f,1.75f,.75f},0,0,.55f,.46f);put(2,{1.36f,0,-.02f},2.65f,-.05f,.98f,{-.85f,-.02f,-.75f},{.85f,1.75f,.75f},0,0,.55f,.46f);put(3,{.06f,.02f,.42f},.18f,0,.78f,{-.82f,-.02f,-.26f},{.82f,.78f,.26f},0,0,.5f,.95f);
  Rng q{88172645463325252ull};for(int i=0;i<16;i++){float an=q.f()*6.28f,rr=.75f+q.f()*q.f()*1.4f;float s=.030f+.070f*q.f()*q.f();V p{(i&1?-1.35f:1.40f)+cosf(an)*rr*1.0f,s*.5f,.40f+fabsf(sinf(an))*rr*1.0f};Obj k=mk(5,p,q.f()*6,s,{-1.3f,-.9f,-1.3f},{1.3f,.9f,1.3f});k.seed=i;float g=.05f+.12f*q.f();k.col={g,g*1.03f,g*1.1f};k.step=.9f;k.prep();objs.push_back(std::move(k));}}
 if(sc=="chess"){put(12,{.02f,0,.02f},.10f,0,1.18f,{-1.09f,-.02f,-.54f},{1.09f,1.52f,.54f},0,0,.7f,.8f);if(wk)keyRow(10,-1.86f,.412f,1.62f);}
 if(sc=="board0"||sc=="board1"){high();put(13,{.02f,0,-.72f},.16f,0,1.02f,{-1.0f,-.01f,-1.0f},{1.0f,.11f,1.0f},0,0,.5f,.9f);auto pc=[&](float x,float z,int k,int col,float ry=0,float rz=0,float y=.100f){float c1=cosf(.16f),s1=sinf(.16f);V w{.02f+1.02f*(c1*x+s1*z),y,-.72f+1.02f*(-s1*x+c1*z)};put(14,w,ry,rz,1.18f,{-.15f,-.01f,-.15f},{.15f,.66f,.15f},k,col,.45f,.8f);};float u=.215f;
  if(sc=="board0"){pc(-3.5f*u,2.5f*u,0,0);pc(-2.5f*u,2.5f*u,0,0);pc(-.5f*u,1.5f*u,0,0);pc(.5f*u,2.5f*u,3,0);pc(2.5f*u,2.5f*u,0,0);pc(-1.5f*u,3.5f*u,1,0);pc(1.5f*u,.5f*u,2,0);pc(-2.5f*u,-2.5f*u,0,1);pc(-1.5f*u,-.5f*u,0,1);pc(.5f*u,-1.5f*u,0,1);pc(.5f*u,-3.5f*u,3,1);pc(2.5f*u,-2.5f*u,0,1);pc(3.5f*u,-3.5f*u,1,1);pc(-.5f*u,-2.5f*u,2,1);}
  else{pc(-3.2f*u,4.9f*u,0,0,.6f,1.45f,.13f);pc(-1.2f*u,5.9f*u,3,0,2.1f,1.47f,.13f);pc(1.8f*u,5.2f*u,0,0,3.9f,1.45f,.13f);pc(4.9f*u,3.4f*u,1,0,5.2f,1.46f,.13f);pc(4.6f*u,6.2f*u,2,0,2.8f,1.47f,.13f);pc(-5.6f*u,3.2f*u,0,1,1.2f,1.45f,.13f);pc(-5.4f*u,6.4f*u,2,1,.3f,1.47f,.13f);pc(.6f*u,7.6f*u,0,1,4.6f,1.45f,.13f);pc(2.9f*u,8.0f*u,3,1,.9f,1.47f,.13f);pc(-1.1f*u,1.1f*u,0,0,1.0f,1.42f,.225f);pc(1.6f*u,-2.2f*u,1,1,3.3f,1.45f,.235f);pc(-2.9f*u,8.4f*u,0,0,3.0f,1.45f,.13f);}}
 if(sc=="stub"){high();put(15,{-.62f,0,-.70f},.6f,0,1.32f,{-.46f,-.01f,-.46f},{.62f,.72f,.46f},0,0,.6f,.75f);put(13,{.66f,0,-.70f},-.22f,0,.56f,{-1.0f,-.01f,-1.0f},{1.0f,.11f,1.0f},0,0,.4f,.9f);
  struct T{float x,z;int k,c;};static const T tp[7]={{-.32f,.32f,0,0},{.11f,.54f,3,0},{.54f,.11f,0,0},{-.54f,-.32f,0,1},{.11f,-.54f,3,1},{.32f,-.11f,1,1},{-.11f,.11f,2,0}};for(auto&t:tp){float c1=cosf(-.22f),s1=sinf(-.22f);put(14,{.66f+.56f*(c1*t.x+s1*t.z),.054f,-.70f+.56f*(-s1*t.x+c1*t.z)},0,0,.80f,{-.15f,-.01f,-.15f},{.15f,.66f,.15f},t.k,t.c,.3f,.8f);}
  if(wk&&ks.empty())keyRow(8,-1.52f,.434f,1.55f);if(ks=="end")key(1.12f,.55f,.50f,6);}
 if(sc=="paper"||sc=="paperh"){if(sc=="paperh")high();float z0=sc=="paperh"?-1.0f:.05f;Obj e=mk(7,{-.18f,.004f,z0},.10f,1.f,{-1.0f,-.02f,-.62f},{1.0f,1.74f,.12f});float k=sc=="paperh"?.92f:1.10f;e.scale=k;e.a=1.72f;e.b=1.62f;e.c=0;e.tex.load("tex/crossword.tex");e.liar=true;e.reach=.7f;e.step=.8f;e.prep();objs.push_back(std::move(e));
  put(16,{sc=="paperh"?.42f:.40f,.050f*(sc=="paperh"?.9f:1.f),sc=="paperh"?-.12f:.95f},-.30f,0,sc=="paperh"?.9f:1.0f,{-.24f,-.07f,-.07f},{1.42f,.07f,.07f},0,0,.4f,.85f);if(ks=="end")key(1.12f,.55f,.50f,6);}
 if(sc=="desk"){book(-.72f,.05f,.16f,1.02f,1.34f,.11f,{.30f,.36f,.30f},"tex/notebook.tex");objs.back().seed=1;put(11,{.86f,0,.18f},.5f,0,1.08f,{-.46f,-.01f,-.46f},{.46f,1.22f,.46f},1,0,.6f,.75f);put(16,{-.80f,.050f,.70f},.10f,0,.92f,{-.24f,-.07f,-.07f},{1.42f,.07f,.07f},0,0,.4f,.85f);if(wk){key(-1.30f,1.52f,.14f,5);key(.55f,1.60f,-.10f,6);}}
 // ---------------- episode 6. ks: how far the paper fairy has turned on her pin (0 faces us, 1.5 edge on)
 auto cut=[&](V pos,float ry,float h,float curl,const char*tex,float reach){Obj o;o.tex.load(tex);float w=h*(float)o.tex.w/o.tex.h;Obj q=mk(17,pos,ry,1,{-w/2-.02f,-.02f,-.16f},{w/2+.02f,h+.02f,.24f});q.tex=std::move(o.tex);q.a=w;q.b=h;q.c=curl;q.liar=true;q.reach=reach;q.step=.8f;q.prep();objs.push_back(std::move(q));};
 if(sc=="fpot"){float t=0,sw=0;if(!ks.empty())sscanf(ks.c_str(),"%f,%f",&t,&sw);V P{-1.55f,0,.10f};float k=1.62f;put(19,P,.0f,0,k,{-.49f,-.01f,-.49f},{.49f,.72f,.49f},0,0,.5f,.85f);objs.back().c=1.76f;objs.back().tex.load("tex/stamp.tex");
  put(24,P,.0f,0,k,{-.68f,.54f,-.40f},{.70f,1.18f,.52f},0,0,.45f,.85f);objs.back().c=sw;float ry=.08f+t;V pc{P.x,.600f*k,P.z+.02f};put(18,{pc.x-.020f*sinf(ry),pc.y,pc.z-.020f*cosf(ry)},ry,0,1.25f,{-.05f,-.12f,-.05f},{.05f,.92f,.05f},0,.80f,.3f,.85f);cut(pc,ry,1.72f,.12f,"tex/fairy.tex",.45f);
  Obj s=mk(20,{.80f,0,1.90f},1.30f,1,{-.80f,-.01f,-.98f},{.80f,.24f,.98f});s.a=1.50f;s.b=1.846f;s.tex.load("tex/sheet.tex");s.step=.8f;s.prep();objs.push_back(std::move(s));
  put(21,{-1.10f,.0f,2.62f},.30f,0,1.42f,{-.62f,-.03f,-.34f},{.70f,.12f,.34f},0,0,.5f,.8f,false);objs.back().c=.27f;put(22,{1.60f,0,.50f},-.22f,0,1.02f,{-.48f,-.01f,-.40f},{.48f,.52f,.24f},0,0,.5f,.85f,false);put(23,{.22f,.027f,.74f},.16f,0,1.12f,{-.32f,-.04f,-.04f},{1.0f,.05f,.04f},0,0,.5f,.85f,false);
  static const float Z[5][6]={{-.42f,1.42f,.7f,.20f,.028f,.075f},{-.16f,3.02f,2.2f,.26f,.022f,.105f},{1.92f,1.50f,.3f,.17f,.030f,.060f},{-1.72f,2.30f,1.3f,.15f,.024f,.085f},{.06f,1.18f,2.8f,.12f,.026f,.050f}};for(auto&z:Z){Obj o=mk(25,{z[0],.004f,z[1]},z[2],1,{-.16f,-.01f,-.05f},{.16f,.22f,.05f});o.a=z[3];o.b=z[4];o.c=z[5];o.step=.85f;o.prep();objs.push_back(std::move(o));}}
 // the rest of episode 6. ks holds the pose: numbers with commas between them
 vector<float> q;{const char*s=ks.c_str();char*e;while(*s){float v=strtof(s,&e);if(e==s)break;q.push_back(v);s=*e==','?e+1:e;}}auto Q=[&](size_t i,float d=0){return i<q.size()?q[i]:d;};
 if(sc=="fpail"){ // pose: how far the first pail has tipped, how much milk it has left, how far the milk has run, then the second pail: height above the table (below 0: not here)
  blue();mid();float k=1.62f,a=Q(0),c=.44f*k;put(32,{-.55f+c-c*cosf(a),c*sinf(a)*.98f,.30f},0,-a,k,{-.56f,-.02f,-.56f},{.56f,1.06f,.56f},a>.9f?0.f:Q(1),0,.6f,.78f);Obj&p=objs.back();p.c=a;p.tex.load("tex/cow1.tex");
  if(Q(2)>0.02f)put(33,{1.42f+.15f*Q(2),.001f,.62f},.10f,0,1.f,{-1.9f,-.01f,-1.2f},{1.9f,.05f,1.2f},Q(2),0,.25f,.8f);
  if(Q(3,-1)>=0){put(32,{-1.24f,Q(3),1.00f},.10f,0,1.50f,{-.56f,-.02f,-.56f},{.56f,1.06f,.56f},.60f,0,.6f,.78f);objs.back().tex.load("tex/cow2.tex");}
  put(31,{-1.75f,0,2.15f},.2f,0,1.f,{-.90f,-.01f,-.80f},{.90f,.09f,.80f},0,0,.25f,.85f);put(31,{1.62f,0,2.45f},1.4f,0,.85f,{-.90f,-.01f,-.80f},{.90f,.09f,.80f},0,0,.25f,.85f);}
 if(sc=="fbowl"){ // pose: what is in it, how high, tipped forward, spoon (0 on the table, 1 standing in it), butter still this far up, lifted, turned
  blue();mid();float k=1.72f;put(9,{-.02f,Q(5),.42f},Q(6),0,k,{-.80f,-.03f,-.80f},{.80f,.70f+max(Q(4),0.f),.80f},Q(0),Q(1),.6f,.8f);Obj&b=objs.back();b.rx=Q(2);b.leg=Q(4);b.tex.load("tex/rose.tex");b.prep();
  if(Q(3)>0)put(10,{.30f,.66f+Q(5),.36f},-.35f,1.02f,1.50f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);else if(Q(3)>=0)put(10,{.62f,0,1.72f},.30f,0,1.36f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);
  put(30,{-1.95f,0,1.62f},.42f,0,1.0f,{-.10f,-.01f,-.42f},{1.16f,.26f,.42f},0,0,.35f,.8f);put(31,{-1.35f,0,2.20f},.2f,0,.9f,{-.90f,-.01f,-.80f},{.90f,.09f,.80f},0,0,.25f,.85f);}
 auto panel=[&](V pos,float ry,float rz,float rx,float w,float h,float th,float curl,float leg,const char*front,const char*back,float reach,float ox=0){Obj o=mk(26,pos,ry,1,{ox-w/2-.03f,-.03f,-max(leg,.0f)-.09f},{ox+w/2+.03f,h+.03f,.09f+curl*.30f});o.rz=rz;o.rx=rx;o.a=w;o.b=h;o.c=curl;o.th=th;o.leg=leg;o.ox=ox;o.seed=(int)objs.size()%5;o.reach=reach;o.liar=true;o.step=.85f;if(front)o.tex.load(front);if(back)o.tex2.load(back);o.prep();objs.push_back(std::move(o));};
 auto flat=[&](V pos,float ry,float w,float h,float curl,const char*tx,float rx=0,float rz=0){Obj o=mk(20,pos,ry,1,{-w/2-.03f,-.03f,-h/2-.03f},{w/2+.03f,.10f+(curl>0?0:.22f),h/2+.03f});o.rx=rx;o.rz=rz;o.a=w;o.b=h;o.c=curl;o.tex.load(tx);o.step=.8f;o.prep();objs.push_back(std::move(o));};
 auto keyAt=[&](V pos,float ry,float rx,float rz,int seed){key(pos.x,pos.z,ry,seed);Obj&o=objs.back();o.pos=pos;o.rx=rx;o.rz=rz;o.prep();};
 if(sc=="fcam"){ // pose: per falling thing 4 numbers: height, tip, roll, spin. 0..1 keys, 2..6 prints. height below 0: not here yet
  Obj o=mk(27,{-1.52f,0,.10f},.30f,1.10f,{-.66f,-.01f,-.48f},{.80f,1.13f,.62f});o.tex.load("tex/plate.tex");o.liar=true;o.reach=.5f;o.step=.86f;o.prep();objs.push_back(std::move(o));
  static const float K[2][3]={{-.80f,2.92f,.16f},{.30f,2.80f,-.12f}};for(int i=0;i<2;i++)if(Q(i*4,-1)>=0)keyAt({K[i][0],.036f+Q(i*4),K[i][1]},K[i][2]+Q(i*4+3),Q(i*4+1),Q(i*4+2),i+1);
  static const float P[5][3]={{-1.66f,1.62f,.13f},{-.77f,1.70f,.05f},{.01f,1.58f,-.02f},{.79f,1.70f,-.07f},{1.57f,1.60f,-.14f}};
  for(int i=0;i<5;i++){int k=8+i*4;if(Q(k,-1)<0)continue;char f[40];snprintf(f,40,"tex/print%d.tex",i+1);panel({P[i][0],.010f+Q(k),P[i][1]},P[i][2]+Q(k+3),Q(k+2),-.13f+Q(k+1),i?.66f:.88f,i?.824f:.655f,.016f,.16f,.18f,f,"tex/plain.tex",.30f);}}
 if(sc=="fbig"){panel({-1.46f,.012f,.02f},.20f,0,-.15f,1.62f,1.329f,.030f,0,.34f,"tex/bigprint.tex",nullptr,.42f);
  Obj o=mk(28,{-.80f,.690f,.50f},.14f,1,{-.56f,-1.72f,-.12f},{.56f,.56f,.12f});o.a=.44f;o.b=.62f;o.rz=.98f;o.rx=-.10f;o.tex.load("tex/lens.tex");o.liar=true;o.reach=.40f;o.step=.86f;o.prep();objs.push_back(std::move(o));
  flat({1.12f,0,1.70f},-.16f,1.62f,.96f,.5f,"tex/envelope.tex");put(16,{-1.05f,.048f,2.10f},.22f,0,.80f,{-.24f,-.07f,-.07f},{1.42f,.07f,.07f},0,0,.4f,.85f,false);
  static const float Z[4][6]={{.30f,1.22f,.7f,.16f,.024f,.070f},{-.52f,2.66f,2.2f,.20f,.022f,.095f},{2.06f,1.10f,.3f,.15f,.026f,.060f},{-1.90f,1.42f,1.3f,.14f,.024f,.080f}};for(auto&z:Z){Obj k=mk(25,{z[0],.004f,z[1]},z[2],1,{-.16f,-.01f,-.05f},{.16f,.22f,.05f});k.a=z[3];k.b=z[4];k.c=z[5];k.step=.85f;k.prep();objs.push_back(std::move(k));}}
 if(sc=="fbook"){ // pose: how far the cover is open, how far the first page is turned
  float w=1.06f,h=1.40f,t=.26f;V P{-1.60f,0,.06f};float ry=.12f;Obj o=mk(29,P,ry,1,{-.10f,-.01f,-t/2-.03f},{w+.03f,h+.02f,t/2+.03f});o.a=w;o.b=h;o.c=t;o.tex.load("tex/page2.tex");o.liar=true;o.reach=.5f;o.step=.86f;o.prep();V hz=o.dirW({.012f,0,t/2-.028f}),hc=o.dirW({0,0,t/2-.012f});objs.push_back(std::move(o));
  panel({P.x+hz.x,.034f,P.z+hz.z},ry-Q(1),0,0,w-.050f,h-.068f,.006f,.16f*(Q(1)>.02f),0,"tex/page1.tex","tex/verso.tex",.4f,(w-.050f)/2);
  panel({P.x+hc.x,0,P.z+hc.z},ry-Q(0),0,0,w,h,.030f,0,0,"tex/gift.tex","tex/endpaper.tex",.5f,w/2);objs.back().seed=7;
  flat({.98f,0,1.86f},.20f,1.30f,1.56f,.0f,"tex/trace.tex");put(16,{-.92f,.048f,1.86f},.62f,0,.86f,{-.24f,-.07f,-.07f},{1.42f,.07f,.07f},0,0,.4f,.85f,false);
  put(21,{-1.12f,.0f,2.72f},.30f,0,1.30f,{-.62f,-.03f,-.34f},{.70f,.12f,.34f},0,0,.5f,.8f,false);objs.back().c=.20f;}
 if(sc=="ffive"){ // pose: old or new prints, then how far each of the five has fallen
  static const float P[5][3]={{-1.80f,.16f,.13f},{-.84f,.20f,.05f},{-.03f,.12f,-.02f},{.80f,.20f,-.07f},{1.62f,.14f,-.14f}};bool old=Q(0)>.5f;for(int i=0;i<5;i++){char f[40],b[40];snprintf(f,40,old?"tex/print%do.tex":"tex/print%d.tex",i+1);snprintf(b,40,"tex/back%d.tex",i+1);float up=sinf(clampf(Q(1+i),0,1.5708f));panel({P[i][0],.012f+.058f*up*up,P[i][1]},P[i][2],0,-.13f+Q(1+i),i?.76f:1.00f,i?.949f:.744f,.016f,old?.26f:.14f,Q(1+i)>.6f?0.f:.19f*(1-clampf((Q(1+i)-.25f)*1.2f,0,.86f)),f,b,.45f);}
  key(-.86f,2.02f,.16f,1);key(.30f,1.90f,-.12f,2);}
 // ---------------- episode 3
 // the machine. pose: left-right, turned, size, his arm, door open, wheels, tipped (bow), what lies around it (0 ticket and candle, 1 roses, 2 playbill), then one height per brass key (below 0: not here)
 if(sc=="fturk"){mid();float k=Q(2,.9f),y0=Q(1);int v=(int)Q(7);V P{Q(0),0,v==1?.30f:1.02f};float c1=cosf(y0),s1=sinf(y0);auto W=[&](float x,float y,float z){return V{P.x+k*(c1*x+s1*z),k*y,P.z+k*(-s1*x+c1*z)};};
  put(34,P,y0,0,k,{-1.08f,-.02f,-.53f},{1.08f,1.06f,.53f},0,0,.7f,.8f);objs.back().c=Q(5);objs.back().tex.load("tex/cab3.tex");
  put(35,W(-.93f,0,.44f),y0-Q(4),0,k,{-.03f,.28f,-.05f},{.56f,.92f,.07f},0,0,.5f,.85f);objs.back().tex.load("tex/cab3.tex");
  float h=1.36f*k,g=h/872.f,bow=-Q(6);V B=W(-.50f,.982f,-.10f);cut(B,y0,h,.10f,"tex/turk.tex",.5f);objs.back().rz=bow;objs.back().prep();{int part=0;(void)part;}
  {float a=-Q(3)+bow;float px=6*g,py=(286+10)*g;float bx=B.x+(px*cosf(bow)-py*sinf(bow))*c1,by=B.y+px*sinf(bow)+py*cosf(bow),bz=B.z-(px*cosf(bow)-py*sinf(bow))*s1;float ah=260*g,ax=(6-135)*g,ay=(-104+286)*g;V A{bx-(ax*cosf(a)-ay*sinf(a))*c1+.035f*s1,by-(ax*sinf(a)+ay*cosf(a)),bz+(ax*cosf(a)-ay*sinf(a))*s1+.035f*c1};cut(A,y0,ah,.0f,"tex/turkarm.tex",.4f);objs.back().rz=a;objs.back().prep();}
  static const float M[9][4]={{-.06f,.16f,0,0},{.06f,-.13f,1,0},{.18f,.24f,0,0},{.30f,.07f,3,0},{.42f,-.20f,2,0},{.54f,.20f,0,1},{.66f,-.05f,3,1},{.42f,.03f,0,1},{.66f,.24f,1,1}};if(Q(7)<8)for(auto&m:M){V w=W(m[0]+.02f,1.024f,m[1]);put(14,w,0,0,.74f*k,{-.15f,-.01f,-.15f},{.15f,.66f,.15f},m[2],m[3],.35f,.8f);}
  if(v!=0)put(15,{1.52f,0,v==1?.22f:1.02f},.6f,0,.80f,{-.46f,-.01f,-.46f},{.62f,.72f,.46f},0,0,.5f,.75f);
  if(v==1){static const float Rz[4][4]={{-1.50f,.40f,.35f,1.05f},{-1.24f,.96f,-.06f,1.0f},{.50f,1.00f,.08f,1.0f},{.90f,.78f,-.9f,.95f}};for(auto&z:Rz)put(36,{z[0],0,z[1]},z[2],0,z[3],{-.03f,-.01f,-.20f},{1.06f,.30f,.20f},0,0,.35f,.6f,false);}
  if(v==0){flat({1.02f,0,2.40f},-.20f,1.02f,.595f,.6f,"tex/ticket.tex");put(15,{1.52f,0,1.02f},.6f,0,.80f,{-.46f,-.01f,-.46f},{.62f,.72f,.46f},0,0,.5f,.75f);put(14,{-1.30f,.10f,2.50f},.7f,1.45f,.92f,{-.15f,-.01f,-.15f},{.15f,.66f,.15f},0,1,.35f,.8f);}
  static const float K[11][3]={{-1.22f,2.10f,.10f},{-.61f,2.04f,-.06f},{.01f,2.12f,.05f},{.62f,2.04f,-.09f},{1.22f,2.11f,.06f},{-.92f,2.74f,-.05f},{-.31f,2.80f,.09f},{.31f,2.72f,-.04f},{.92f,2.80f,.08f},{-1.50f,2.76f,.03f},{1.50f,2.74f,-.10f}};
  static const float K1[11][3]={{-1.52f,1.32f,.12f},{-1.00f,1.52f,-.08f},{-1.44f,1.86f,-.10f},{-.94f,2.06f,.09f},{-1.38f,2.40f,.05f},{1.52f,1.30f,-.09f},{1.02f,1.50f,.10f},{1.46f,1.84f,.06f},{.98f,2.04f,-.07f},{1.40f,2.38f,.11f},{.56f,1.80f,.04f}};
  for(int i=0;i<11;i++){float hh=Q(8+i,-1);if(hh<0)continue;const float*J=v==1?K1[i]:K[i];keyAt({J[0],.030f+hh,J[1]},1.5708f+J[2]+hh*1.1f,hh*.9f,hh*1.6f,1+i);objs.back().scale=.98f;}}
 // the big board. pose: how far he has pushed the pawn, seconds since the arm swept (below 0: not yet)
 if(sc=="fchess"){mid();float k=1.20f,ra=.10f,u=.215f,T0=Q(1,-1);V P{.0f,0,.42f};put(13,P,ra,0,k,{-1.0f,-.01f,-1.0f},{1.0f,.11f,1.0f},0,0,.5f,.9f);
  struct T{float x,z;int k,c;float fx,fz,ry,d,fl;};static const T A[14]={{-3.5f,-.5f,3,0,-1.02f,2.76f,.35f,.02f,.60f},{-3.5f,1.5f,2,0,-1.66f,2.02f,2.5f,.0f,.50f},{-3.5f,-3.5f,1,0,-1.72f,1.02f,1.1f,.0f,.44f},{-2.5f,-2.5f,0,0,-1.70f,.35f,4.0f,.03f,.42f},{-2.5f,.5f,0,0,-.96f,2.12f,5.2f,.04f,.50f},{-1.5f,2.5f,0,0,-.44f,2.44f,.9f,.06f,.42f},{-1.5f,-1.5f,0,0,-.30f,3.02f,3.6f,.07f,.62f},
   {3.5f,.5f,3,1,1.12f,2.84f,2.75f,.15f,.52f},{3.5f,3.5f,1,1,1.60f,2.10f,.6f,.16f,.40f},{3.5f,-1.5f,2,1,1.62f,1.24f,1.9f,.16f,.46f},{2.5f,1.5f,0,1,1.06f,2.14f,5.6f,.14f,.44f},{2.5f,-.5f,0,1,.52f,2.52f,2.2f,.13f,.54f},{1.5f,-2.5f,0,1,1.74f,.42f,4.6f,.12f,.46f},{1.5f,.5f,0,1,.20f,2.10f,.2f,.11f,.46f}};
  for(int i=0;i<14;i++){const T&t=A[i];float X=t.x*u-(i==13?Q(0)*2*u:0),Z=t.z*u;float c1=cosf(ra),s1=sinf(ra);V w{P.x+k*(c1*X+s1*Z),.099f*k,P.z+k*(-s1*X+c1*Z)};float sc2=1.24f,q=T0-t.d,a=0,ry=0;
   if(q>0){float s=clampf(q/t.fl,0,1),y1=.112f*sc2,H=.34f+.5f*t.fl;w.y=mixf(w.y,y1,s)+4*H*s*(1-s);float roll=.10f*(q>t.fl?1-expf(-(q-t.fl)*7):0)-.10f;w.x=mixf(w.x,t.fx,s)+(s>=1?roll*(i&1?1:-1):-.10f*s*(i&1?1:-1));w.z=mixf(w.z,t.fz,s);if(q>t.fl&&q<t.fl+.20f)w.y+=.07f*sinf(3.14159f*(q-t.fl)/.20f);a=(1.455f-6.2831853f*(i%3==0?1:0))*s;ry=t.ry*s;}
   put(14,w,ry,a,sc2,{-.15f,-.01f,-.15f},{.15f,.66f,.15f},t.k,t.c,.45f,.8f);}}
 // the front page. pose: how far it has fallen on its face
 if(sc=="fnews"){mid();float up=sinf(clampf(Q(0),0,1.5708f));panel({-.42f,.012f+.05f*up*up,.10f},.13f,0,-.13f+Q(0),1.56f,2.08f,.014f,.20f,Q(0)>.5f?0.f:.40f,"tex/news3.tex","tex/newsb.tex",.42f);
  put(15,{1.42f,0,.95f},.6f,0,.95f,{-.46f,-.01f,-.46f},{.62f,.72f,.46f},0,0,.5f,.75f);put(14,{1.38f,.12f,2.30f},.5f,1.455f,1.10f,{-.15f,-.01f,-.15f},{.15f,.66f,.15f},3,1,.35f,.8f);put(14,{-1.62f,.105f,2.62f},2.4f,1.455f,1.0f,{-.15f,-.01f,-.15f},{.15f,.66f,.15f},0,0,.35f,.8f);}
 auto pebbles=[&](const float(*P)[3],int n){for(int i=0;i<n;i++){float s=P[i][2];Obj k=mk(5,{P[i][0],s*.50f,P[i][1]},i*1.7f,s,{-1.3f,-.9f,-1.3f},{1.3f,.9f,1.3f});k.seed=i*3+1;float g=.030f+.055f*hash3(i,2,9);k.col={g,g*1.04f,g*1.14f};k.step=.9f;k.prep();objs.push_back(std::move(k));}};
 auto stack=[&](int v,V p,float ry,float k){put(37,p,ry,0,k,{-.95f,-.01f,-.58f},{.95f,1.95f,.58f},v,0,.6f,.62f);};
 if(sc=="frock"){ // two rocks on the sea map. pose: 1: the ship stands between them, turned to stone. then a paper boat: how far it has come (below -5: not here), its roll
  blue();mid();flat({.05f,.004f,1.30f},.035f,3.36f,2.25f,.35f,"tex/map4.tex");stack(1,{-1.04f,0,.74f},-.22f,1.02f);stack(0,{1.03f,0,.78f},.28f,1.08f);if(Q(0)>.5f)stack(2,{.02f,0,1.10f},-.10f,.74f);
  static const float P[9][3]={{-1.52f,2.28f,.105f},{1.60f,2.22f,.120f},{-1.36f,2.44f,.060f},{1.42f,2.40f,.052f},{-.44f,1.62f,.045f},{.52f,1.42f,.050f},{-1.75f,1.20f,.080f},{1.78f,1.05f,.070f},{1.72f,2.52f,.045f}};pebbles(P,9);
  if(Q(1,-9)>-5){float a=Q(2);put(3,{Q(1),.012f,2.05f},.30f,a,.34f,{-.82f,-.02f,-.26f},{.82f,.78f,.26f},0,0,.35f,.95f);}}
 if(sc=="fship"){ // pose: x, z, yaw, roll, how tight the rope is, tipped by somebody, rope here
  blue();mid();flat({.05f,.004f,1.30f},.035f,3.36f,2.25f,.35f,"tex/map4.tex");float k=Q(7,1.10f),y=Q(2);V P{Q(0),.006f+Q(5)*.10f,Q(1)};put(38,P,y,Q(3),k,{-.84f,-.01f,-.30f},{1.10f,1.46f,.30f},0,0,.6f,.85f);
  if(Q(6)>.5f){V b{P.x+k*cosf(y)*.80f,0,P.z-k*sinf(y)*.80f};put(39,b,cosf(y)<0?3.06f:.10f,0,1.f,{-.10f,-.02f,-.45f},{2.6f,1.6f,.45f},2.5f,Q(4),.30f,1.f);Obj&o=objs.back();o.c=.50f*k+Q(5)*.1f;o.leg=.62f;}
  static const float P2[6][3]={{-1.52f,2.28f,.105f},{1.60f,2.22f,.120f},{-1.36f,2.44f,.060f},{1.42f,2.40f,.052f},{-1.78f,1.30f,.080f},{1.80f,1.15f,.070f}};pebbles(P2,6);}
 // ---------------- episode 5
 auto stand=[&](V p,float ry,float rz,float k,float a){put(43,p,ry,rz,k,{-.06f,-.02f,-.06f},{.06f,1.50f,.06f},a,0,.35f,.8f);};
 if(sc=="fcross"){ // the crossword. pose: how many of the five names are in it
  mid();char f[40];snprintf(f,40,"tex/cross%d.tex",(int)Q(0));panel({-.45f,.012f,.10f},.13f,0,-.15f,1.86f,1.751f,.012f,.22f,.36f,f,"tex/plain.tex",.42f);
  put(16,{.52f,.050f,1.42f},-.34f,0,.98f,{-.24f,-.07f,-.07f},{1.42f,.07f,.07f},0,3,.4f,.85f);
  Obj o=mk(28,{-.98f,.046f,1.62f},.80f,1,{-.56f,-1.72f,-.12f},{.56f,.56f,.12f});o.a=.40f;o.b=.62f;o.rx=-1.5708f;o.tex.load("tex/plain.tex");o.liar=true;o.reach=.40f;o.step=.86f;o.prep();objs.push_back(std::move(o));
  static const float Z[5][6]={{.10f,1.30f,.7f,.12f,.016f,.050f},{.34f,2.50f,2.2f,.10f,.015f,.045f},{1.92f,1.22f,.3f,.09f,.016f,.040f},{1.30f,2.60f,1.3f,.11f,.014f,.055f},{.86f,2.12f,2.8f,.08f,.016f,.040f}};for(auto&z:Z){Obj k=mk(25,{z[0],.004f,z[1]},z[2],1,{-.16f,-.01f,-.05f},{.16f,.22f,.05f});k.a=z[3];k.b=z[4];k.c=z[5];k.step=.85f;k.prep();objs.push_back(std::move(k));}}
 if(sc=="fbell"){ // the headmaster's desk. pose: how far the bell leans, how far each pen has lain down (0 stands in its ink, 1 on the table)
  mid();put(11,{1.12f,.022f*fabsf(Q(0)),.62f},.0f,Q(0),1.55f,{-.46f,-.01f,-.46f},{.46f,1.22f,.46f},1,0,.6f,.75f);objs.back().tex.load("tex/bell5.tex");
  const float ry=.12f,k=1.0f;V P{-.90f,0,.42f};put(40,P,ry,0,k,{-.92f,-.02f,-.42f},{.92f,.48f,.42f},0,0,.5f,.85f);
  for(int i=0;i<2;i++){float s=i?.44f:-.44f,d=Q(1+i),l=i?-.13f:.15f;V a{P.x+k*(cosf(ry)*s-sinf(ry)*.03f),.335f*k,P.z+k*(-sinf(ry)*s-cosf(ry)*.03f)},b=i?V{-.72f,.046f,1.90f}:V{-1.86f,.046f,1.52f};V w=a+(b-a)*d;w.y+=1.1f*d*(1-d);stand(w,(i?-.12f:.10f)*d,l*(1-d)-1.5708f*d,1.04f,(float)i);}
  flat({.74f,.004f,2.12f},-.13f,1.12f,1.446f,.35f,"tex/head5.tex");}
 if(sc=="fmug"){ // the pupils. pose: how far the short pencil has come up, how far they lean
  mid();float k=1.52f,w=Q(1);V M{-1.00f,0,.44f};put(41,M,-.35f,0,k,{-.36f,-.01f,-.36f},{.60f,.70f,.36f},0,0,.5f,.85f);
  static const float S5[4][5]={{-.24f,-.10f,.21f,1.20f,1},{-.07f,-.20f,.06f,1.30f,4},{.12f,-.16f,-.08f,1.22f,2},{.26f,-.02f,-.24f,1.12f,5}};for(int i=0;i<4;i++){const float*q5=S5[i];float a=q5[2]+w*(i&1?-1:1)*.5f;put(16,{M.x+q5[0]*.55f,.09f+.24f*q5[3],M.z+q5[1]*1.1f},0,1.5708f+a,q5[3],{-.24f,-.07f,-.07f},{1.42f,.07f,.07f},0,q5[4],.4f,.85f);}
  put(16,{M.x+.03f,.30f+.50f*Q(0),M.z+.24f},0,1.5708f+.05f-w*.4f,1.24f,{-.24f,-.07f,-.07f},{.92f,.07f,.07f},.50f,3,.4f,.8f);
  float ry=.98f,a=.40f,h=1.32f,sn=h*sinf(a)*.98f;V T{1.06f,.012f,.62f};panel({T.x+sinf(ry)*sn,T.y,T.z+cosf(ry)*sn},ry,0,-a,1.02f,h,.020f,.05f,0,"tex/exbook5.tex","tex/plain.tex",.45f);panel({T.x-sinf(ry)*sn,T.y,T.z-cosf(ry)*sn},ry,0,a,1.02f,h,.020f,.05f,0,"tex/plain.tex","tex/exbook5.tex",.45f);
  flat({-.28f,.004f,2.06f},.13f,1.44f,1.356f,.35f,"tex/cross5.tex");}
 if(sc=="fnote"){ // the notebook. pose: how much of it has burned, then the height of each brass key (below 0: not here)
  mid();put(44,{-.74f,0,.52f},.3f,0,1.22f,{-.82f,-.01f,-.82f},{.82f,.26f,.82f},Q(0),0,.45f,.8f);
  if(Q(0)<.93f){book(-.74f,.46f,.14f,1.02f,1.36f,.085f,{.050f,.070f,.125f},"tex/note5.tex");Obj&b=objs.back();b.pos.y=.026f;b.leg=Q(0)>.01f?Q(0):0.f;b.step=.75f;}
  book(1.10f,1.62f,-.17f,.96f,1.28f,.30f,{.020f,.016f,.018f},"tex/bible5.tex");{Obj&b=objs.back();b.pos.y=.150f;b.rx=-1.5708f;b.prep();}
  panel({.44f,.060f,2.64f},.20f,0,-1.5708f,.60f,.387f,.110f,0,0,"tex/match5.tex",nullptr,.3f);if(Q(0)>.01f)put(43,{.02f,.014f,2.02f},.25f,-1.5708f,1.f,{-.03f,-.02f,-.03f},{.03f,.50f,.03f},2,0,.2f,.8f);
  static const float K[2][3]={{-1.60f,1.84f,.12f},{-1.12f,2.26f,-.08f}};for(int i=0;i<2;i++)if(Q(1+i,-1)>=0)keyAt({K[i][0],.036f+Q(1+i),K[i][1]},K[i][2],Q(1+i)*.9f,Q(1+i)*1.6f,i+2);}
 if(sc=="fclock"){ // forty years. pose: hour hand, minute hand, which year (0..4), height of the viewer's key
  mid();put(42,{-.58f,0,.40f},.10f,0,1.40f,{-1.01f,-.02f,-.26f},{1.01f,.90f,.26f},0,Q(0),.55f,.8f);objs.back().c=Q(1);objs.back().tex.load("tex/dial5.tex");
  int y=(int)Q(2);char f[40];snprintf(f,40,"tex/year%d.tex",1944+10*y);panel({1.46f,.012f,.86f},-.24f,0,-.16f,.98f,.843f,.060f,0,.32f,f,nullptr,.42f);
  static const float L5[4][3]={{1.62f,1.96f,.30f},{1.20f,2.30f,-.34f},{2.02f,2.52f,-.62f},{1.50f,2.80f,.14f}};for(int i=0;i<y;i++){snprintf(f,40,"tex/year%d.tex",1944+10*i);flat({L5[i][0],.004f+.007f*i,L5[i][1]},L5[i][2],.92f,.791f,.55f,f);}
  key(-1.34f,1.46f,.12f,2);if(Q(3,-1)>=0)keyAt({-1.06f,.036f+Q(3),2.08f},-.06f,Q(3)*.9f,Q(3)*1.6f,6);if(Q(4,-1)>=0)keyAt({-1.16f,.036f+Q(4),1.88f},-.06f,Q(4)*.9f,Q(4)*1.3f,3);}
 if(sc=="fmask"){ // one rock from straight ahead, so its shadow can be traced: python3 rock4.py
  blue();cam={0,.9f,40};tgt={0,.9f,0};fov=3.6f;focZ=0;stack((int)Q(0),{0,0,0},Q(1),1.f);}
 // ---- episode 7. what lies around the colander before and after the night
 auto nuts=[&](int late){static const float W[7][5]={{-1.74f,1.46f,.6f,0,1},{-1.60f,2.40f,1.9f,0,1},{1.58f,2.44f,.2f,0,1},{-1.26f,2.62f,2.7f,1,1},{1.20f,2.78f,1.1f,1,1},{1.72f,2.02f,2.2f,1,0},{-1.12f,2.62f,.4f,1,0}};for(auto&w:W)if(w[4]>0||late){bool h=w[3]>0||(late&&w[4]>0&&w[0]<-1.4f);put(51,{w[0],0,w[1]},w[2],0,1.05f,{-.17f,-.01f,-.15f},{.17f,.25f,.15f},h,0,.2f,.8f,false);}};
 auto colander=[&](float x,float z,float k,float rx,float ry,float lift){float s=fabsf(sinf(rx));float y=rx>-1.5708f?.70f*k:k*(.735f*s+.030f*(1-s));put(45,{x,y+lift,z},ry,0,k,{-.98f,-.80f,-.80f},{.98f,.04f,.80f},0,0,.6f,.7f);objs.back().rx=rx;objs.back().prep();};
 if(sc=="fcol"){ // pose: how far it leans back (-1.13 as she put it down, -3.14 upside down), x, turned, lifted, scale, 1 after the night, how far an orange has rolled
  blue();mid();colander(Q(1,-.04f),.46f,Q(4,1.32f),Q(0,-1.13f),Q(2,.10f),Q(3));int late=(int)Q(5);
  put(10,{late?-1.02f:-1.30f,0,late?2.30f:1.95f},late?-.22f:.34f,0,1.30f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);
  float g=Q(6);put(50,{1.62f-.10f*g,0,1.28f+.12f*g},.5f+g*.5f,0,1.0f,{-.27f,-.02f,-.27f},{.40f,.62f,.27f},1,0,.4f,.8f);if(!late)put(50,{1.18f,0,1.66f},2.4f,0,.92f,{-.27f,-.02f,-.27f},{.40f,.62f,.27f},0,0,.4f,.8f);nuts(late);}
 if(sc=="fpork"){ // pose: how far the chair has fallen, its leg: how far it has jumped, 1 the meat is gone, how far the plate has turned
  blue();mid();float f=Q(0),j=Q(1);bool br=f>.001f||j>.001f;float k=1.42f;
  put(46,{-1.02f+.10f*f,.0f,.42f+.30f*f},.42f,-1.42f*f,k,{-.38f,-.03f,-.46f},{.38f,1.30f,.34f},br,0,.5f,.8f);{Obj&o=objs.back();float s=sinf(1.42f*f);o.pos.y=.29f*k*s*(1-.0f*f);o.prep();}
  if(br){float a=j;put(46,{-.50f+.52f*a,.55f*4*a*(1-a)*.8f,1.10f+.62f*a},-.5f+2.6f*a,.6f*sinf(a*9.f)*(1-a),k*.98f,{-.04f,-.01f,-.05f},{.54f,.08f,.05f},2,0,.3f,.8f);}
  float px=.98f,pz=.62f;put(44,{px,0,pz},.3f+Q(3),0,1.02f,{-.82f,-.01f,-.82f},{.82f,.26f,.82f},0,0,.45f,.8f);
  if(Q(2)<.5f)put(47,{px-.02f,.045f,pz},.22f+Q(3),0,.98f,{-.60f,-.01f,-.36f},{.98f,.60f,.36f},0,0,.5f,.7f);else put(47,{px-.02f,.035f,pz+.04f},-.5f+Q(3),0,1.02f,{-.56f,-.01f,-.18f},{.62f,.20f,.18f},1,0,.4f,.7f);
  put(52,{-.52f,.0f,2.36f},.16f,0,1.12f,{-.03f,-.01f,-.10f},{1.20f,.12f,.10f},0,0,.3f,.85f);put(50,{1.86f,0,1.70f},1.2f,0,.90f,{-.27f,-.02f,-.27f},{.40f,.62f,.27f},1,0,.4f,.8f);
  static const float W[4][4]={{-1.56f,1.96f,.6f,0},{-1.22f,2.40f,1.9f,1},{1.36f,2.36f,.2f,0},{-1.76f,2.52f,2.4f,1}};for(auto&w:W)put(51,{w[0],0,w[1]},w[2],0,1.05f,{-.17f,-.01f,-.15f},{.17f,.25f,.15f},w[3],0,.2f,.8f,false);}
 if(sc=="fcan"){ // pose: how much candle is left, how far the flame leans, colander lifted, colander turned
  blue();mid();colander(-.62f,.50f,1.16f,-3.1416f,.25f+Q(3),Q(2));put(49,{1.22f,0,.92f},.7f,0,1.30f,{-.46f,-.01f,-.46f},{.62f,1.60f,.46f},Q(0,1.1f),1,.4f,.75f);objs.back().c=Q(1);
  put(50,{-1.70f,0,1.70f},.5f,0,.96f,{-.27f,-.02f,-.27f},{.40f,.62f,.27f},1,0,.4f,.8f);put(10,{-.62f,0,2.30f},-.12f,0,1.22f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);nuts(Q(0,1.1f)<.7f);}
 if(sc=="froos"){ // three clay roosters. pose: how far each one has hopped, how far the black one has turned round
  blue();mid();static const float R3[3][4]={{-1.16f,.40f,.20f,1.00f},{.08f,.62f,-.14f,1.06f},{1.32f,.42f,.10f,1.14f}};for(int i=0;i<3;i++)put(48,{R3[i][0],Q(i),R3[i][1]},R3[i][2]+(i==2?3.0f*Q(3):0.f),.35f*Q(i),R3[i][3],{-.86f,-.01f,-.27f},{.60f,1.38f,.27f},(float)i,0,.5f,.75f);
  put(49,{-1.62f,0,1.86f},2.2f,0,.92f,{-.46f,-.01f,-.46f},{.62f,1.60f,.46f},.035f,0,.4f,.75f);put(50,{1.72f,0,1.76f},.5f,0,.92f,{-.27f,-.02f,-.27f},{.40f,.62f,.27f},1,0,.4f,.8f);
  static const float W[5][4]={{.52f,1.84f,.6f,1},{.96f,2.20f,1.9f,0},{-.66f,2.36f,.2f,1},{-.24f,2.08f,2.4f,1},{1.36f,2.62f,1.4f,1}};for(auto&w:W)put(51,{w[0],0,w[1]},w[2],0,1.05f,{-.17f,-.01f,-.15f},{.17f,.25f,.15f},w[3],0,.2f,.8f,false);}
 // ---- episode 8
 auto house=[&](V p,float ry,float rx,float k,float run,int kind,float rz=0){Obj o=mk(53,p,ry,k,{-.71f,-.01f,kind==2?-.90f:kind==1?-.20f:-1.05f},{.71f,kind==2?2.32f:1.98f,.30f});o.rx=rx;o.rz=rz;o.a=run;o.b=(float)kind;o.tex.load("tex/house8.tex");o.tex2.load("tex/housec8.tex");o.liar=true;o.reach=.6f;o.step=.9f;o.prep();objs.push_back(std::move(o));};
 auto leaf8=[&](float x,float z,float ry,float k,int sd){put(55,{x,0,z},ry,0,k,{-.56f,-.01f,-.48f},{.48f,.16f,.48f},0,0,.3f,.8f);objs.back().seed=sd;};
 auto pizzaAt=[&](V p,float ry){panel(p,ry,0,-1.5708f,1.02f,1.02f,.125f,0,0,"tex/pizza8.tex",nullptr,.42f);};
 if(sc=="fdoor"){ // the house and what callers left there. pose: how far the painted windows have run
  mid();house({-.34f,0,.98f},.13f,-.02f,1.02f,Q(0),0);put(54,{1.14f,0,1.62f},.62f,0,1.22f,{-.44f,-.01f,-.32f},{.50f,.24f,.26f},0,0,.4f,.8f);flat({.86f,.004f,2.34f},-.16f,.98f,.612f,.35f,"tex/card8.tex");
  put(36,{-1.06f,0,2.06f},.16f,0,1.0f,{-.03f,-.01f,-.20f},{1.06f,.30f,.20f},0,0,.35f,.6f);leaf8(-1.62f,1.36f,2.2f,.92f,1);leaf8(1.62f,.74f,.7f,.86f,2);leaf8(-1.52f,2.62f,-.6f,.74f,3);}
 if(sc=="fside"){ // pose: how far the house has turned, letter: 0..1 comes to the door, 1..2 pushes and bends, 2..3 falls on the table
  mid();house({-.34f,0,.92f},Q(0,.13f),-.02f*(1.4f-Q(0,.13f)),1.02f,0,0);float q=Q(1),a=clampf(q,0,1),b=clampf(q-1,0,1),c=clampf(q-2,0,1);V P0{-.10f,.52f,2.90f},P1{-.52f,.34f,1.56f},P2{.02f,.012f,2.76f};V P=P0+(P1-P0)*a;P=P+(P2-P)*c;P.y+=.55f*c*(1-c)*2.f;float rx=-.55f+.42f*a+.10f*b;rx=rx+(-1.5708f-rx)*c;panel(P,.10f+.14f*c,0,rx,1.04f,.693f,.016f,.45f*b*(1-c)*1.6f+.10f,0,"tex/env8.tex","tex/plain.tex",.40f);
  flat({1.18f,.004f,1.66f},.42f,.98f,.653f,.45f,"tex/env8.tex");flat({1.40f,.014f,2.20f},-.24f,.98f,.653f,.30f,"tex/env8.tex");leaf8(-1.64f,1.56f,2.2f,.92f,1);leaf8(-1.42f,2.62f,-.6f,.78f,3);}
 if(sc=="fcoal"){ // the engine crew's things. pose: how far the shovel has been pushed in, how far the lamp's handle has swung, how many lumps lie on the shovel
  mid();put(56,{-1.04f,0,.62f},.24f,0,1.62f,{-.46f,-.01f,-.40f},{.46f,1.24f,.48f},Q(1),0,.6f,.8f);objs.back().tex.load("tex/lamp8.tex");float s=Q(0);V S{-.02f+.30f*s,0,2.10f-.32f*s};float ry=-.30f;put(58,S,ry,0,1.05f,{-.70f,-.01f,-.30f},{1.48f,.24f,.30f},0,0,.4f,.8f);
  auto lump=[&](V p,float k,int sd){put(57,p,sd*1.3f,0,k,{-1.f,-1.f,-1.f},{1.f,1.f,1.f},0,0,.3f,.9f);objs.back().seed=sd;};
  static const float H[17][4]={{.62f,.17f,.40f,.27f},{1.10f,.18f,.34f,.28f},{1.55f,.16f,.44f,.25f},{.86f,.15f,.78f,.23f},{1.34f,.16f,.80f,.25f},{1.80f,.13f,.82f,.21f},{.86f,.43f,.46f,.23f},{1.30f,.44f,.44f,.24f},{1.08f,.40f,.70f,.19f},{1.08f,.66f,.46f,.19f},{.40f,.10f,.86f,.15f},{1.62f,.11f,1.18f,.17f},{.70f,.09f,1.16f,.14f},{1.14f,.08f,1.18f,.12f},{-1.72f,.09f,1.82f,.14f},{-1.42f,.06f,2.34f,.09f},{1.86f,.07f,1.62f,.10f}};for(int i=0;i<17;i++)lump({H[i][0],H[i][1],H[i][2]},H[i][3],i+3);
  float c1=cosf(ry),s1=sinf(ry);static const float B[5][4]={{-.30f,.12f,.02f,.13f},{-.46f,.10f,-.10f,.11f},{-.18f,.10f,-.09f,.095f},{-.42f,.10f,.13f,.10f},{-.31f,.27f,.00f,.10f}};for(int i=0;i<(int)Q(2,5);i++){float x=B[i][0]*1.05f,z=B[i][2]*1.05f;lump({S.x+c1*x+s1*z,B[i][1],S.z-s1*x+c1*z},B[i][3],i+31);}}
 if(sc=="ffall"){ // two houses. pose: 0 whole houses 1 a heap of bricks 2 only the fronts, how far they lean, how far the fronts have been pulled up
  mid();int st=(int)Q(0);float w=Q(1),up=Q(2);if(st==0){house({-.80f,0,.94f},.05f,0,.84f,0,2,-.10f*w);house({.62f,0,.92f},-.03f,0,.84f,0,2,-.14f*w);objs[0].pos.y=.67f*.84f*sinf(.10f*w);objs[1].pos.y=.67f*.84f*sinf(.14f*w);objs[0].prep();objs[1].prep();}
  if(st==2){house({-.74f,.02f,.96f},.05f,-1.45f*(1-up)-.02f,.98f,0,1);house({.70f,.02f,.94f},-.03f,-1.45f*(1-up)-.02f,.98f,0,1);}
  auto br=[&](V p,float ry,float rz,float rx,int half,int sd){put(59,p,ry,rz,1.10f,{-.26f,-.10f,-.13f},{.26f,.10f,.13f},half,0,.3f,.9f);Obj&o=objs.back();o.seed=sd;o.rx=rx;o.prep();};
  static const float A[8][6]={{-1.62f,.08f,1.86f,.5f,0,0},{-1.12f,.08f,2.30f,-.4f,0,0},{1.36f,.08f,1.82f,.9f,0,0},{1.62f,.08f,2.42f,-.2f,0,1},{-.18f,.08f,2.56f,.2f,0,0},{.52f,.08f,2.20f,1.3f,0,1},{-1.52f,.22f,1.90f,1.2f,.12f,1},{1.42f,.23f,1.90f,.1f,-.10f,0}};for(int i=0;i<(st?8:3);i++)br({A[i][0],A[i][1],A[i][2]},A[i][3],A[i][4],0,(int)A[i][5],i+1);
  if(st==1){Rng q{88172645463325252ull};for(int L=0;L<4;L++){int n=12-L*3;for(int i=0;i<n;i++){float x=-.12f+(i-(n-1)*.5f)*(.270f)+.10f*(q.f()-.5f),z=.90f+.62f*(q.f()-.5f)*(1-L*.2f);br({x,.09f+L*.155f+.03f*q.f(),z},(q.f()-.5f)*2.2f,(q.f()-.5f)*.7f,(q.f()-.5f)*.8f,q.f()<.35f,20+L*13+i);}}}}
 if(sc=="fball"){ // the ball. pose: how many tickets, coins on the first and second pile, hour hand, minute hand
  mid();put(42,{-.82f,0,.40f},.12f,0,1.24f,{-1.01f,-.02f,-.26f},{1.01f,.90f,.26f},0,Q(3,.66f),.55f,.8f);objs.back().c=Q(4,0);objs.back().tex.load("tex/dial8.tex");
  int n=(int)Q(0,1);for(int i=0;i<n;i++){float f=(i-(n-1)*.5f);Obj o=mk(20,{-.62f+.115f*f,.003f+.0125f*i,2.06f+.012f*f*f},-.095f*f,1,{-.52f,-.03f,-.33f},{.52f,.10f,.33f});o.a=.98f;o.b=.60f;o.c=.05f;o.seed=9;o.tex.load("tex/ball8.tex");o.step=.8f;o.prep();objs.push_back(std::move(o));}
  static const float C[3][2]={{.98f,1.10f},{1.42f,1.02f},{1.24f,1.44f}};int k[3]={(int)Q(1),(int)Q(2),(int)Q(5)};for(int i=0;i<3;i++)if(k[i]>0){put(60,{C[i][0],0,C[i][1]},i*1.1f,0,1.28f,{-.19f,-.01f,-.19f},{.19f,.0285f*k[i]+.012f,.19f},(float)k[i],0,.35f,.85f);}
  put(54,{1.26f,0,2.30f},.40f,0,1.16f,{-.44f,-.01f,-.32f},{.50f,.24f,.26f},0,1,.4f,.8f);put(36,{.62f,.0f,.40f},.10f,0,1.0f,{-.03f,-.01f,-.20f},{1.06f,.30f,.20f},0,0,.35f,.6f);}
 if(sc=="fstep"){ // the door today. pose: height of three pizza boxes (below 0: not here), how hard the table shakes
  mid();float j=Q(3);house({.42f,0,.90f},-.10f,-.02f,1.00f,0,0);static const float B[3][3]={{-1.02f,2.36f,.16f},{-.98f,2.33f,.02f},{-1.05f,2.37f,.24f}};for(int i=0;i<3;i++)if(Q(i,-1)>=0)pizzaAt({B[i][0]+j*(i&1?-1:1)*.4f,.0635f+.1275f*i+Q(i)+fabsf(j)*(i+1)*.5f,B[i][1]},B[i][2]+j);
  flat({1.26f,.004f,2.04f},-.30f,.52f,.79f,.55f,"tex/slip8.tex");leaf8(1.72f,1.30f,.7f,.90f,2);leaf8(-1.74f,1.02f,2.0f,.84f,1);leaf8(.52f,2.62f,-1.2f,.70f,3);}
 // ---- episode 9
 auto stump9=[&](V p,float ry,float k){put(61,p,ry,0,k,{-.95f,-.02f,-.95f},{.95f,.72f,.95f},0,0,.6f,.55f);};
 auto axe9=[&](V p,float ry,float rz,float k){put(62,p,ry,rz,k,{-.24f,-.10f,-.10f},{1.62f,.52f,.10f},0,0,.5f,.7f);};
 auto cone9=[&](float x,float z,float ry,float k){put(63,{x,0,z},ry,0,k,{-.36f,-.02f,-.20f},{.29f,.31f,.20f},0,0,.3f,.9f);};
 auto cap9=[&](V p,float ry,float rx,float k){Obj o=mk(64,p,ry,k,{-.54f,.0f,-.54f},{.54f,.72f,.54f});o.rx=rx;o.liar=true;o.reach=.4f;o.step=.9f;o.prep();objs.push_back(std::move(o));};
 auto log9=[&](V p,float ry,float k,float cuts,float L,int sd){Obj o=mk(69,p,ry,k,{-L*.5f-.03f,-.02f,-.30f},{L*.5f+.03f,.56f,.30f});o.a=cuts;o.b=L;o.seed=sd;o.liar=true;o.reach=.5f;o.step=.9f;o.prep();objs.push_back(std::move(o));};
 auto lant9=[&](V p,float ry,float rz,float k,float swing,bool lit,float fl){Obj o=mk(67,p,ry,k,{-.44f,-.01f,-.44f},{.44f,1.18f,.44f});o.rz=rz;o.a=swing;o.b=lit;o.c=fl;o.liar=true;o.reach=.5f;o.step=.85f;o.prep();objs.push_back(std::move(o));};
 auto bits9=[&](int n,V c,float r0,float r1,uint64_t sd){Rng q{sd};for(int i=0;i<n;i++){float an=q.f()*3.14f,rr=r0+q.f()*(r1-r0);put(31,{c.x+cosf(an)*rr,.0f,c.z+sinf(an)*rr*.9f},q.f()*6,0,.30f+.18f*q.f(),{-.90f,-.01f,-.80f},{.90f,.09f,.80f},0,0,.15f,.85f);}};
 if(sc=="fstump"){ // pose: how far the axe still shakes, how far it is lifted (below 0: gone), 1 the lost cap lies there
  blue();mid();float k=1.12f;V P{-.14f,0,.80f};stump9(P,.5f,k);if(Q(1)>=0)axe9({P.x-.10f,.60f*k-.10f+Q(1),P.z+.08f},.42f,.72f+Q(0),1.12f);bits9(9,P,.98f,1.9f,88172645463325252ull);put(30,{-1.84f,0,1.90f},.42f,0,.96f,{-.10f,-.01f,-.42f},{1.16f,.26f,.42f},0,0,.35f,.8f);cone9(1.30f,1.62f,.5f,1.02f);cone9(1.62f,2.02f,-.6f,.86f);if(Q(2)>.5f)cap9({.84f,0,2.12f},.4f,0,.92f);}
 if(sc=="fmug9"){ // breakfast in camp. pose: how far the last mug has tipped, how far it has rolled, how hard they all rattle
  blue();mid();static const char*T9[4]={"tex/mug9_ole.tex","tex/mug9_pete.tex","tex/mug9_sam.tex","tex/mug9_jim.tex"};static const float M9[4][3]={{-1.50f,1.02f,.75f},{-.72f,1.34f,2.3f},{.12f,1.04f,.9f},{.98f,1.36f,2.45f}};
  for(int i=0;i<4;i++){float k=.98f,ry=M9[i][2],th=i==3?Q(0)*1.5708f:0,j=Q(2)*(i&1?-1.f:1.f);V p{M9[i][0],0,M9[i][1]};Obj o=mk(41,p,ry,k,{-.36f,-.01f,-.36f},{.60f,.70f,.36f});if(th>0){V d{-cosf(ry),0,sinf(ry)};float R=.33f*k;o.pos=p+d*(R*(1-cosf(th))+Q(1));o.pos.y=R*sinf(th);o.rz=th;}else o.rz=j;o.c=ry;o.tex.load(T9[i]);o.liar=true;o.reach=.4f;o.step=.85f;o.prep();objs.push_back(std::move(o));}
  put(65,{.62f,0,.34f},.35f,0,1.10f,{-.60f,-.01f,-.40f},{.62f,.93f,.40f},0,0,.5f,.9f);put(10,{-.86f,0,2.30f},-.16f,0,1.16f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);}
 if(sc=="fclaw"){ // pose: how many cuts, how far the log has jumped, how the cap lies
  blue();mid();log9({-.44f,fabsf(Q(1)),.82f},.17f+Q(1)*.6f,1.50f,Q(0),1.44f,2);cap9({1.20f,0,1.50f},.5f,0,1.0f);{Obj o=mk(70,{-.10f,0,1.98f},-.30f,1.30f,{-.30f,-.01f,-.50f},{.62f,.12f,.50f});o.seed=5;o.liar=true;o.reach=.2f;o.prep();objs.push_back(std::move(o));}cone9(-1.44f,1.86f,.9f,1.0f);cone9(1.60f,2.30f,-.4f,.80f);bits9(5,{.2f,0,.9f},1.05f,1.9f,5489217341ull);}
 if(sc=="flant"){ // the night watch. pose: how far the lantern leans, its handle, where the needle points, the flame
  blue();mid();flat({.62f,.004f,1.66f},.16f,1.92f,1.44f,.30f,"tex/map9.tex");lant9({-.86f,0,.86f},.25f,Q(0),1.18f,Q(1),true,Q(3));Obj o=mk(68,{1.02f,.030f,1.76f},.16f,1.16f,{-.38f,-.01f,-.56f},{.38f,.14f,.38f});o.a=Q(2);o.tex.load("tex/dial9.tex");o.liar=true;o.reach=.3f;o.prep();objs.push_back(std::move(o));cone9(-1.66f,2.02f,.6f,.92f);}
 if(sc=="flogs"){ // every tree. pose: the axe lifted (below 0: gone), its shake, the lantern lit, its flame, then the height of each of six logs (below 0: not there yet)
  blue();mid();float k=.98f;V P{-1.04f,0,.66f};stump9(P,.9f,k);if(Q(0)>=0)axe9({P.x-.10f,.60f*k-.10f+Q(0),P.z+.08f},.42f,.72f+Q(1),1.02f);lant9({-.36f,0,1.92f},.3f,0,.74f,.0f,Q(2)>.5f,Q(3));
  static const float G9[6][3]={{-1,0,0},{0,0,1},{1,0,2},{-.5f,1,3},{.5f,1,4},{0,2,5}};float ry=1.24f,kk=.90f;V ax{sinf(ry),0,cosf(ry)};for(int i=0;i<6;i++){float h=Q(4+i,-1);if(h<0)continue;V p=V{.98f,0,.96f}+ax*0.f+V{.50f*G9[i][0]*sinf(ry),.425f*G9[i][1]+h,.50f*G9[i][0]*cosf(ry)};log9(p,ry+.03f*(i%3-1),kk*(.97f+.05f*(i%2)),0,1.34f,i);}
  bits9(5,{-.9f,0,1.f},.9f,1.5f,77123ull);}
 if(sc=="fend"){}
 if(sc=="logo"){cam={0,2.35f,12};tgt={0,2.35f,-1};fov=14.04f;focZ=-1;}
 if(sc=="banner"){cam={0,4.35f,17};tgt={0,2.02f,-1};fov=17.6f;focZ=.6f;
  book(-3.72f,.55f,.24f,.583f,.88f,.187f,{.040f,.085f,.135f},"tex/currer.tex");book(-2.98f,.45f,-.06f,.616f,1.007f,.22f,{.92f,.775f,.54f},"tex/ellis.tex");objs.back().seed=1;book(-2.26f,.58f,-.26f,.539f,.825f,.154f,{.055f,.12f,.075f},"tex/acton.tex");
  key(-1.25f,1.25f,.16f,1);key(-.28f,1.55f,-.12f,2);key(.72f,1.22f,.20f,3);
  Obj o=mk(2,{2.72f,0,.45f},.35f,.62f,{-.85f,-.02f,-.75f},{.85f,1.75f,.75f});o.liar=true;o.reach=.30f;o.step=.46f;o.rz=.06f;o.prep();objs.push_back(std::move(o));
  Obj q=mk(3,{3.86f,.012f,.62f},.30f,.62f,{-.82f,-.02f,-.26f},{.82f,.78f,.26f});q.liar=true;q.reach=.30f;q.step=.95f;q.prep();objs.push_back(std::move(q));}
 if(sc=="troll"||sc=="banner"){vector<V> n={{-.9f,.25f,.3f},{.85f,.30f,.35f},{.1f,.35f,.95f},{-.2f,.3f,-.95f},{-.6f,.85f,.2f},{.75f,.62f,-.2f},{.2f,.9f,.5f},{0,-1,0},{-.75f,-.12f,.7f},{.8f,-.15f,.6f},{.55f,.1f,-.8f},{-.7f,.1f,-.7f},{-.25f,.62f,.8f}};float d[]={.50f,.44f,.50f,.44f,1.10f,.92f,1.36f,.03f,.50f,.47f,.45f,.50f,.98f};for(size_t i=0;i<n.size();i++){float l=len(n[i]);rockN.push_back(n[i]*(1/l));rockD.push_back(d[i]);}}
 if(sc=="troll"){wallCol={.27f,.40f,.70f};tabCol={.22f,.33f,.60f};inkCol={.98f,.90f,.78f};Lc={.88f,.94f,1.0f};
  Obj r=mk(2,{-1.05f,0,0},.35f,1.22f,{-.85f,-.02f,-.75f},{.85f,1.75f,.75f});r.liar=true;r.reach=.55f;r.step=.46f;r.rz=.06f;r.prep();objs.push_back(std::move(r));
  Obj b=mk(3,{1.18f,.02f,.15f},.30f,1.0f,{-.82f,-.02f,-.26f},{.82f,.78f,.26f});b.liar=true;b.reach=.5f;b.step=.95f;b.prep();objs.push_back(std::move(b));
  Rng q{88172645463325252ull};for(int i=0;i<13;i++){float an=q.f()*6.28f,rr=.75f+q.f()*q.f()*1.5f;float s=.035f+.075f*q.f()*q.f();V p{-1.1f+cosf(an)*rr*1.1f,s*.5f,.35f+fabsf(sinf(an))*rr*1.1f};Obj k=mk(5,p,q.f()*6,s,{-1.3f,-.9f,-1.3f},{1.3f,.9f,1.3f});k.seed=i;float g=.05f+.12f*q.f();k.col={g,g*1.03f,g*1.1f};k.step=.9f;k.prep();objs.push_back(std::move(k));}}
 if(c>6)ap=atof(a[6]);
 coneT={0,2.4f,-1};lk->cam=cam;lk->tgt=tgt;lk->fov=fov;lk->focZ=focZ;lk->ap=ap;for(auto&o:objs)st_->sig.push_back(sigOf(o));boxes();return 0;}
// ================= the drawing itself: all tries of one dot side by side, and many pictures of the same scene together =================
typedef __m512 F;typedef __mmask16 M;struct F3{F x,y,z;};
static inline F S(float a){return _mm512_set1_ps(a);}
static inline F3 S3(V a){return{S(a.x),S(a.y),S(a.z)};}
static inline F3 operator+(F3 a,F3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline F3 operator-(F3 a,F3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline F3 operator*(F3 a,F s){return{a.x*s,a.y*s,a.z*s};}
static inline F dot(F3 a,F3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline F sq(F a){return _mm512_sqrt_ps(a);}
static inline F mx(F a,F b){return _mm512_max_ps(a,b);}
static inline F mn(F a,F b){return _mm512_min_ps(a,b);}
static inline F cla(F x,float a,float b){return mn(mx(x,S(a)),S(b));}
static inline F3 nrm(F3 a){return a*(S(1)/sq(dot(a,a)));}
static inline F sel(M m,F a,F b){return _mm512_mask_blend_ps(m,b,a);}
static inline M lt(F a,F b){return _mm512_cmp_ps_mask(a,b,_CMP_LT_OQ);}
static inline F ab(F a){return _mm512_abs_ps(a);}
extern "C"{F _ZGVeN16v_sinf(F);F _ZGVeN16v_cosf(F);F _ZGVeN16vv_powf(F,F);}
static inline F ld(const float*p){return _mm512_loadu_ps(p);}
static inline F3 ld3(const float*x,const float*y,const float*z){return{ld(x),ld(y),ld(z)};}
static inline uint32_t mix(uint32_t h){h^=h>>16;h*=0x85ebca6bu;h^=h>>13;h*=0xc2b2ae35u;return h^(h>>16);}
static inline F uni(uint32_t key,int dim,int v){__m512i h=_mm512_add_epi32(_mm512_set1_epi32((int)(key+dim*0x9E3779B9u)),_mm512_mullo_epi32(_mm512_add_epi32(_mm512_setr_epi32(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15),_mm512_set1_epi32(v*16)),_mm512_set1_epi32((int)0xcb1ab31fu)));
 h=_mm512_xor_si512(h,_mm512_srli_epi32(h,16));h=_mm512_mullo_epi32(h,_mm512_set1_epi32((int)0x85ebca6bu));h=_mm512_xor_si512(h,_mm512_srli_epi32(h,13));h=_mm512_mullo_epi32(h,_mm512_set1_epi32((int)0xc2b2ae35u));h=_mm512_xor_si512(h,_mm512_srli_epi32(h,16));return _mm512_cvtepi32_ps(_mm512_and_si512(h,_mm512_set1_epi32(0xffffff)))*S(1.f/16777216.f);}
// every try gets its own part of the dot, of the lens and of the lamp, in shuffled order: 128 ready-made shuffles
static float SX[32],SY[32],TA[128][32],TB[128][32];static int GG=0;
static void strata(int g){GG=g;int n=g*g;for(int s=0;s<n;s++){SX[s]=s%g;SY[s]=s/g;}Rng r{0x9E3779B97F4A7C15ull};for(int k=0;k<128;k++){int p[32];for(int s=0;s<n;s++)p[s]=s;for(int s=n-1;s>0;s--)swap(p[s],p[(int)(r.f()*(s+1))]);for(int s=0;s<n;s++){TA[k][s]=p[s]%g;TB[k][s]=p[s]/g;}}}
static inline M inbox(V lo,V hi,F3 o,F3 iv,F tm){F t0=S(0),t1=tm;{F x=(S(lo.x)-o.x)*iv.x,y=(S(hi.x)-o.x)*iv.x;t0=mx(t0,mn(x,y));t1=mn(t1,mx(x,y));}{F x=(S(lo.y)-o.y)*iv.y,y=(S(hi.y)-o.y)*iv.y;t0=mx(t0,mn(x,y));t1=mn(t1,mx(x,y));}{F x=(S(lo.z)-o.z)*iv.z,y=(S(hi.z)-o.z)*iv.z;t0=mx(t0,mn(x,y));t1=mn(t1,mx(x,y));}return _mm512_cmp_ps_mask(t0,t1,_CMP_LE_OQ);}
static inline F3 inv(F3 d){auto f=[](F a){return S(1)/sel(lt(ab(a),S(1e-9f)),S(1e-9f),a);};return{f(d.x),f(d.y),f(d.z)};}
static inline M nearbox(V lo,V hi,F3 p,float r){F x=mx(S(0),mx(S(lo.x)-p.x,p.x-S(hi.x))),y=mx(S(0),mx(S(lo.y)-p.y,p.y-S(hi.y))),z=mx(S(0),mx(S(lo.z)-p.z,p.z-S(hi.z)));return lt(x*x+y*y+z*z,S(r*r));}
static bool blocks(const Obj&o,V p,V l,V d,float L,bool forSet,float u){if(o.type==28){V a=o.toL(p),b=o.toL(l);float t=-a.z/(b.z-a.z);V c=a+(b-a)*t;if(t>.002f&&t<1&&c.x*c.x+c.y*c.y<(o.a-.022f)*(o.a-.022f))return false;}float th;return march(o,p,d,forSet&&o.liar?.10f+o.reach*u:L,th);}
// ---- the light that leaves the wall and the table, worked out once per finished picture and then looked up by every bounced ray. 1: with two more bounces, 2: with one more, 3: lamp and window only
struct LMap{float u0=0,v0=0,su=1,sv=1;int w=0,h=0;vector<float> L[4],K;};      // K, table only: how much lamplight gets here, and how rough the paint is
struct Lights{LMap m[4];};static thread_local const Lights*lm_=nullptr; // wall near, wall far, table near, table far
static inline V lookup(bool wall,V p,int k,V rd){float u=p.x,v=wall?p.y:p.z-wallZ;const LMap*m=&lm_->m[wall?0:2];float x=(u-m->u0)*m->su-.5f,y=(v-m->v0)*m->sv-.5f;if(x<0||x>m->w-1||y>m->h-1){m++;x=(u-m->u0)*m->su-.5f;y=(v-m->v0)*m->sv-.5f;}x=min(max(x,0.f),m->w-1.001f);y=min(max(y,0.f),m->h-1.001f);int i=x,j=y;float fx=x-i,fy=y-j;const float*a=&m->L[k][((size_t)j*m->w+i)*3],*b=a+m->w*3;auto c=[&](int q){return (a[q]*(1-fx)+a[q+3]*fx)*(1-fy)+(b[q]*(1-fx)+b[q+3]*fx)*fy;};V o{c(0),c(1),c(2)};
 if(!wall){const float*a=&m->K[((size_t)j*m->w+i)*2],*b=a+m->w*2;auto c=[&](int q){return (a[q]*(1-fx)+a[q+2]*fx)*(1-fy)+(b[q]*(1-fx)+b[q+2]*fx)*fy;};float kk=c(0);if(kk>0){V l=norm(Lp-p),v=rd*-1,hv=norm(v+l);float ro=c(1),a=max(ro*ro,.004f),nl=l.y,nv=max(v.y,1e-3f),w=1-clampf(dot(hv,v),0,1),w2=w*w;w=w2*w2*w;if(nl>0){float e=kk*(.036f+.964f*w)*D_ggx(max(hv.y,0.f),a)*Vis(nl,nv,a)*nl;o=o+Lc*e;}}}
 return{min(o.x,6.f),min(o.y,6.f),min(o.z,6.f)};}
static V bounceM(const Hit&h,V rd,Rng&r,int depth,int only=0); // only: 1 leaves the mirrored part out, 2 is the mirrored part alone
// the light that leaves one point of a thing (bi) or of the bare wall or table
static V met(int bi,int id,V p,float t,V rd,Rng&r,int depth){Hit h;h.t=t;h.p=p;if(bi<0){h.id=id;h.set=true;setMat6(p,id==1,h);h.g=id==1?V{0,0,1}:V{0,1,0};}else{const Obj&o=objs[bi];h.set=false;V lp=o.toL(p);float e=o.type==2?.0025f:.0009f;int q;V n{sdf(o,lp+V{e,0,0},q)-sdf(o,lp-V{e,0,0},q),sdf(o,lp+V{0,e,0},q)-sdf(o,lp-V{0,e,0},q),sdf(o,lp+V{0,0,e},q)-sdf(o,lp-V{0,0,e},q)};float nl=len(n);n=nl>1e-9f?n*(1/nl):V{0,1,0};V ns;h.id=0;objMat(o,lp,n,h,ns);h.n=norm(o.dirW(ns));h.g=norm(o.dirW(n));if(dot(h.n,rd)>0)h.n=dot(h.g,rd)>0?h.g*-1:h.g;}
 V L=keyL(h,rd*-1,r,true)+softL(h,r);if(depth<3)L=L+bounceM(h,rd,r,depth);L=ok(L);return{min(L.x,6.f),min(L.y,6.f),min(L.z,6.f)};}
// sp: 0 a soft bounce, 1 a dull shine, 2 a clear mirror that shows the wall in full detail
static V radM(V ro,V rd,Rng&r,int depth,int sp){Hit h;float t=1e9f;int id=-1;if(rd.y<-1e-6f){float q=-ro.y/rd.y;if(q>1e-4f){V p=ro+rd*q;if(p.z>wallZ&&fabsf(p.x)<16&&p.z<9.4f){t=q;id=0;}}}if(rd.z<-1e-6f){float q=(wallZ-ro.z)/rd.z;if(q>1e-4f&&q<t){V p=ro+rd*q;if(p.y>=0&&p.y<15&&fabsf(p.x)<16){t=q;id=1;}}}
 int bi=-1;EACH(meets(ro,rd,t)){int i=__builtin_ctzll(m_);float th;if(march(objs[i],ro,rd,t,th)&&th<t){t=th;bi=i;}}if(bi<0&&id<0)return sp?env(rd):envBase(rd);V p=ro+rd*t;if(bi<0&&sp<2)return lookup(id==1,p,depth,rd);
 return met(bi,id,p,t,rd,r,depth);}
static V bounceM(const Hit&h,V rd,Rng&r,int depth,int only){V v=rd*-1;float a=max(h.m.rough*h.m.rough,.004f);V f0=h.m.metal>.5f?h.m.alb:V{h.m.spec,h.m.spec,h.m.spec};float ps=h.m.metal>.5f?1:(h.m.spec>0?.25f:0);V p=h.p+h.n*.003f;
 if(only==2||r.f()<ps){if(only==1)return{0,0,0};float u=r.f(),w=6.2831853f*r.f();float ct=sqrtf((1-u)/(1+(a*a-1)*u)),st=sqrtf(max(0.f,1-ct*ct));V t=norm(cross(fabsf(h.n.y)<.9f?V{0,1,0}:V{1,0,0},h.n)),bt=cross(h.n,t);V hv=norm(t*(st*cosf(w))+bt*(st*sinf(w))+h.n*ct);V l=hv*(2*dot(v,hv))-v;float nl=dot(h.n,l);if(nl<=0)return{0,0,0};{float q=dot(h.g,l);if(q<.02f)l=norm(l+h.g*(.04f-q));}float nv=max(dot(h.n,v),1e-3f),vh=max(dot(v,hv),1e-3f),nh=max(dot(h.n,hv),1e-3f);V F=fres(f0,vh);V c=F*(4*Vis(nl,nv,a)*nl*vh/nh/ps);c={min(c.x,4.f),min(c.y,4.f),min(c.z,4.f)};return c*radM(p,l,r,depth+1,h.m.rough<.35f?2:1);}
 V l=cosDir(h.n,r);{float q=dot(h.g,l);if(q<.01f)l=norm(l-h.g*(q*1.98f-.01f));}return h.m.alb*(1/(1-ps))*radM(p,l,r,depth+1,0);}
// where a first bounce lands on the bare wall or table. The mirrored part of the table's light depends on where it is seen from, so one ray in four follows it
static V land(bool wall,V p,V rd,Rng&r){V L=lookup(wall,p,1,rd);if(!wall&&r.f()<.25f){Hit h;h.p=p;h.g={0,1,0};h.id=0;h.set=true;setMat6(p,false,h);if(dot(h.n,rd)<0)L=L+ok(bounceM(h,rd,r,1,2));L={min(L.x,6.f),min(L.y,6.f),min(L.z,6.f)};}return L;}
static int LN=256,LS=16;
template<class Fn>static void crew(int TH,int n,Fn f){atomic<int> i{0};auto w=[&]{int k;while((k=i++)<n)f(k);};vector<thread> t;for(int j=0;j<TH;j++)t.emplace_back(w);for(auto&q:t)q.join();}
static void lights(Lights&G,Look*LK,Things*TG,int TH){lk=LK;const float D=9.4f-wallZ;auto set=[&](LMap&m,float u0,float u1,float v1,int w,int h){m.u0=u0;m.v0=0;m.w=w;m.h=h;m.su=w/(u1-u0);m.sv=h/v1;for(int k=1;k<4;k++)m.L[k].assign((size_t)w*h*3,0);m.K.assign((size_t)w*h*2,0);};set(G.m[0],-3.6f,3.6f,7.2f,LN,LN);set(G.m[1],-16,16,15,LN/2,LN/4);set(G.m[2],-3.6f,3.6f,8.4f,LN,LN);set(G.m[3],-16,16,D,LN/2,LN/4);
 struct Rw{int m,y;};vector<Rw> rows;for(int m=0;m<4;m++)for(int y=0;y<G.m[m].h;y++)rows.push_back({m,y});vector<uint8_t> hole[4];for(int m=0;m<4;m++)hole[m].assign((size_t)G.m[m].w*G.m[m].h,0);
 for(int k=3;k>0;k--){crew(TH,rows.size(),[&](int q){lk=LK;st_=TG;lm_=&G;const int mi=rows[q].m,y=rows[q].y;LMap&m=G.m[mi];const bool wall=mi<2;for(int x=0;x<m.w;x++){const size_t i=(size_t)y*m.w+x;Rng r{((uint64_t)mix((uint32_t)(i*4+mi)*2654435761u+k)<<32|mix((uint32_t)i+977u*k+mi))|1};r.f();r.f();if(hole[mi][i])continue;V s{0,0,0};float sk=0,sr=0;int n=0;
   for(int a=0;a<LS*2&&n<LS;a++){float u=m.u0+(x+r.f())/m.su,v=(y+r.f())/m.sv;Hit h;h.p=wall?V{u,v,wallZ}:V{u,0,wallZ+v};h.g=wall?V{0,0,1}:V{0,1,0};h.id=wall;h.set=true;bool in=false;V up=h.p+h.g*.003f;EACH(around(up,.001f)){auto&o=ONE();int pt;if(sdf(o,o.toL(up),pt)<0){in=true;break;}}if(in)continue;setMat6(h.p,wall,h);V rd=cosDir(h.g,r)*-1;V c;if(k<3)c=bounceM(h,rd,r,k,k==1&&!wall?1:0);else{Hit d=h;if(!wall)d.m.spec=0;c=keyL(d,rd*-1,r,true)+softL(h,r);if(!wall){sr+=h.m.rough;V w=Lp-h.p;float D2=dot(w,w);V q=h.p+h.n*.003f,l=Lp+V{Lr*.7f*(r.f()-.5f),Lr*.7f*(r.f()-.5f),0};if(!occl(q,l,true,r.f()))sk+=cardVis(h.p,l)*coneF(h.p)*100.f/D2;}}c=ok(c);s=s+V{min(c.x,6.f),min(c.y,6.f),min(c.z,6.f)};n++;}
   if(!n){hole[mi][i]=1;continue;}float qn=1.f/n;float*o=&m.L[k][i*3];o[0]=s.x*qn;o[1]=s.y*qn;o[2]=s.z*qn;if(k==3){m.K[i*2]=sk*qn;m.K[i*2+1]=sr*qn;}if(k<3)for(int c=0;c<3;c++)o[c]+=m.L[3][i*3+c];}});
  for(int mi=0;mi<4;mi++){LMap&m=G.m[mi];vector<uint8_t> H_=hole[mi];for(int it=0;it<m.w;it++){bool any=false;vector<uint8_t> H2=H_;for(int y=0;y<m.h;y++)for(int x=0;x<m.w;x++){size_t i=(size_t)y*m.w+x;if(!H_[i])continue;float c[3]={0,0,0};int n=0;for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int X=x+a,Y=y+b;if(X<0||Y<0||X>=m.w||Y>=m.h||H_[(size_t)Y*m.w+X])continue;for(int q=0;q<3;q++)c[q]+=m.L[k][((size_t)Y*m.w+X)*3+q];n++;}any=true;if(n){for(int q=0;q<3;q++)m.L[k][i*3+q]=c[q]/n;H2[i]=0;if(k==3)m.K[i*2+1]=.45f;}}H_.swap(H2);if(!any)break;}}}}
struct Job{Look look;Things th;bool direct=false;int W=0,H=0,spp=0;string out;float*buf=nullptr;size_t len=0;bool lampSame=false;vector<V> clo,chi;uint8_t map_[256];bool remap=false;};
enum{OX,OY,OZ,DX,DY,DZ,TT,NX,NY,NZ,AR,AG,AB_,RO,ME,SP,GX,GY,GZ,KR,KG,KB,CA,NF};
struct Row{int L=0,W=0;vector<float> a[NF];vector<uint8_t> id;void fit(int w,int l){if(W==w&&L==l)return;W=w;L=l;for(auto&v:a)v.assign((size_t)w*l,0);id.assign((size_t)w*l,0);}};
static void surface(int k,V ro,V rd,float t,Row&R,size_t i){const Obj&o=objs[k];V p=ro+rd*t;Hit h;V lp=o.toL(p);float e=o.type==2?.0025f:.0009f;int q;V n{sdf(o,lp+V{e,0,0},q)-sdf(o,lp-V{e,0,0},q),sdf(o,lp+V{0,e,0},q)-sdf(o,lp-V{0,e,0},q),sdf(o,lp+V{0,0,e},q)-sdf(o,lp-V{0,0,e},q)};float nl=len(n);n=nl>1e-9f?n*(1/nl):V{0,1,0};V ns;h.p=p;objMat(o,lp,n,h,ns);h.n=norm(o.dirW(ns));h.g=norm(o.dirW(n));if(dot(h.n,rd)>0)h.n=dot(h.g,rd)>0?h.g*-1:h.g;
 R.a[NX][i]=h.n.x;R.a[NY][i]=h.n.y;R.a[NZ][i]=h.n.z;R.a[GX][i]=h.g.x;R.a[GY][i]=h.g.y;R.a[GZ][i]=h.g.z;R.a[AR][i]=h.m.alb.x;R.a[AG][i]=h.m.alb.y;R.a[AB_][i]=h.m.alb.z;R.a[RO][i]=h.m.rough;R.a[ME][i]=h.m.metal;R.a[SP][i]=h.m.spec;}
static void bare(V p,bool wall,Row&R,size_t i){Hit h;setMat6(p,wall,h);R.a[NX][i]=h.n.x;R.a[NY][i]=h.n.y;R.a[NZ][i]=h.n.z;R.a[GX][i]=0;R.a[GY][i]=wall?0:1;R.a[GZ][i]=wall?1:0;R.a[AR][i]=h.m.alb.x;R.a[AG][i]=h.m.alb.y;R.a[AB_][i]=h.m.alb.z;R.a[RO][i]=h.m.rough;R.a[ME][i]=0;R.a[SP][i]=h.m.spec;}
static inline F coneF16(F3 p){V A=norm(coneT+V{Lp.x*.32f,-.10f,0}-Lp);F3 q=p-S3(Lp);F l=sq(dot(q,q));F c=dot(S3(A),q)/l;F k=mn(S(1),l*S(1/9.7f));return (S(.135f)+S(.865f)*_ZGVeN16vv_powf(cla((c-S(.872f))*S(1/(.9945f-.872f)),1e-4f,1.f),S(.92f)))*k*k*k*S(1.06f);}
// the light that reaches 16 tries from the window, the strip and the rest of the room
static thread_local Rng rng_{88172645463325252ull};
static inline F3 cone16(V ax,float cm,F u,F w){V t=norm(cross(fabsf(ax.y)<.9f?V{0,1,0}:V{1,0,0},ax)),bt=cross(ax,t);F ct=S(1)-u*S(1-cm),st=sq(mx(S(0),S(1)-ct*ct));w=w*S(6.2831853f);return S3(t)*(st*_ZGVeN16v_cosf(w))+S3(bt)*(st*_ZGVeN16v_sinf(w))+S3(ax)*ct;}
static inline F step16(float a,float b,F x){x=cla((x-S(a))*S(1/(b-a)),0,1);return x*x*(S(3)-S(2)*x);}
static inline F3 pick3(M m,F3 a,F3 b){return{sel(m,a.x,b.x),sel(m,a.y,b.y),sel(m,a.z,b.z)};}
static void round_(Row&R,size_t i,int v,uint32_t key,M hi,__m128i ids,F3 p,F3 d,F3 n,F3 g,F3 al,F*out){const int no=objs.size();const F ro=ld(&R.a[RO][i]),spc=ld(&R.a[SP][i]);const M met_=lt(S(.5f),ld(&R.a[ME][i])),hs=lt(S(0),spc),tb=_mm_cmpeq_epi8_mask(ids,_mm_setzero_si128());alignas(64) float A[3][16],B[3][16],T[16],Q[3][16];auto put=[](float(*a)[16],F3 q){_mm512_store_ps(a[0],q.x);_mm512_store_ps(a[1],q.y);_mm512_store_ps(a[2],q.z);};
 const uint32_t k2=mix(key+0x51ed27u);auto two=[&](int dim,int sh,F&a,F&b){int z=(k2>>sh)&127;a=(ld(TA[z]+v*16)+uni(key,dim,v))*S(1.f/GG);b=(ld(TB[z]+v*16)+uni(key,dim+1,v))*S(1.f/GG);};
 F3 so{S(0),S(0),S(0)};const F3 ps_=p+g*S(.004f);put(A,ps_);
 for(int w=0;w<2;w++){F u1,u2;two(7+2*w,w*7,u1,u2);F3 l=cone16(w?stripD:envBoxD,w?.968f:.84f,u1,u2);F nl=dot(n,l);F f=w?step16(.968f,.985f,dot(l,S3(stripD))):step16(.84f,.91f,dot(l,S3(envBoxD)));M m=hi&~met_&lt(S(0),nl)&lt(S(0),dot(g,l))&lt(S(0),f)&(M)~lt(l.y,S(0));if(w)m&=lt(S(0),l.z);m&=(M)~(lt(l.z,S(-1e-5f))&lt(ps_.y+l.y*((S(wallZ)-ps_.z)/l.z),S(15)));if(!m)continue;F3 iv=inv(l);put(B,l);for(int q=0;q<no&&m;q++){M c=inbox(st_->lo[q],st_->hi[q],ps_,iv,S(30))&m;for(uint32_t b=c;b;b&=b-1){int s=__builtin_ctz(b);float th;if(march(objs[q],{A[0][s],A[1][s],A[2][s]},{B[0][s],B[1][s],B[2][s]},30.f,th))m&=~(M)(1<<s);}}
  F e=_mm512_maskz_mov_ps(m,f*nl*S(w?.201062f:1.00531f));V C=w?stripC:envBox;so=so+S3(C)*e;}
 so=F3{so.x*al.x,so.y*al.y,so.z*al.z}*S(1/3.14159265f);
 // one ray onward from every try: soft, or mirrored by the shine
 F u1,u2;two(11,14,u1,u2);const F ps=sel(met_,S(1),sel(hs,S(.25f),S(0))),pick=(ld(TA[(k2>>21)&127]+v*16)*S(1.f)+ld(TB[(k2>>21)&127]+v*16)*S((float)GG)+uni(key,13,v))*S(1.f/(GG*GG));const M sh=lt(pick,ps)&hi;const F an=u1*S(6.2831853f),ca=_ZGVeN16v_cosf(an),sa=_ZGVeN16v_sinf(an);
 F z=S(2)*u2-S(1),q=sq(mx(S(0),S(1)-z*z));F3 l{n.x+q*ca,n.y+q*sa,n.z+z};{F len2=dot(l,l);l=pick3(lt(len2,S(1e-8f)),n,l*(S(1)/sq(mx(len2,S(1e-12f)))));F e=dot(g,l);l=pick3(lt(e,S(.01f)),nrm(l-g*(e*S(1.98f)-S(.01f))),l);}F iq=S(1)/(S(1)-sel(met_,S(0),ps));F3 c=al*iq;M bad=0,mir=0;
 if(sh){F a=mx(ro*ro,S(.004f));F ct=sq((S(1)-u2)/(S(1)+(a*a-S(1))*u2)),st=sq(mx(S(0),S(1)-ct*ct));M ny=lt(ab(n.y),S(.9f));F3 e{sel(ny,S(0),S(1)),sel(ny,S(1),S(0)),S(0)};auto crs=[](F3 a,F3 b){return F3{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};};F3 t=nrm(crs(e,n)),bt=crs(n,t),hv=nrm(t*(st*ca)+bt*(st*sa)+n*ct),vv{S(0)-d.x,S(0)-d.y,S(0)-d.z};F3 r=hv*(S(2)*dot(vv,hv))-vv;F nl=dot(n,r);bad=sh&(M)~lt(S(0),nl);F e2=dot(g,r);r=pick3(lt(e2,S(.02f)),nrm(r+g*(S(.04f)-e2)),r);F nv=mx(dot(n,vv),S(1e-3f)),vh=mx(dot(vv,hv),S(1e-3f)),nh=mx(dot(n,hv),S(1e-3f));F w=S(1)-cla(vh,0,1),w2=w*w;w=w2*w2*w;F kk=a*S(.5f),G=S(.25f)/((nl*(S(1)-kk)+kk)*(nv*(S(1)-kk)+kk))*S(4)*nl*vh/nh/ps;auto f=[&](F a){F f0=sel(met_,a,spc);return mn((f0+(S(1)-f0)*w)*G,S(4));};F3 cs{f(al.x),f(al.y),f(al.z)};l=pick3(sh,r,l);c=pick3(sh,cs,c);mir=sh&lt(ro,S(.35f));}
 const F3 o=p+n*S(.003f);F3 iv=inv(l);M go=hi&~bad;F tf=S(1e9f);M flo,wl;{F t=(S(0)-o.y)*iv.y;F3 h=o+l*t;flo=go&lt(l.y,S(-1e-6f))&lt(S(1e-4f),t)&lt(S(wallZ),h.z)&lt(ab(h.x),S(16))&lt(h.z,S(9.4f));tf=sel(flo,t,tf);}{F t=(S(wallZ)-o.z)*iv.z;F3 h=o+l*t;wl=go&lt(l.z,S(-1e-6f))&lt(S(1e-4f),t)&lt(t,tf)&lt(S(0),h.y)&lt(h.y,S(15))&lt(ab(h.x),S(16));tf=sel(wl,t,tf);}
 _mm512_store_ps(T,tf);put(A,o);put(B,l);int8_t bi[16];memset(bi,-1,16);for(int q=0;q<no;q++){M m=inbox(st_->lo[q],st_->hi[q],o,iv,tf)&go;bool ch=false;for(uint32_t b=m;b;b&=b-1){int s=__builtin_ctz(b);float th;if(march(objs[q],{A[0][s],A[1][s],A[2][s]},{B[0][s],B[1][s],B[2][s]},T[s],th)&&th<T[s]){T[s]=th;bi[s]=q;ch=true;}}if(ch)tf=_mm512_load_ps(T);}
 rng_.s=((uint64_t)key<<32|mix(key+77+v))|1;rng_.f();rng_.f();memset(Q,0,sizeof Q);for(uint32_t b=go;b;b&=b-1){int s=__builtin_ctz(b);V ld_{B[0][s],B[1][s],B[2][s]},x;const bool set=(flo|wl)>>s&1;if(bi[s]<0&&!set)x=(sh>>s&1)?env(ld_):envBase(ld_);else{V h=V{A[0][s],A[1][s],A[2][s]}+ld_*T[s];const bool w=wl>>s&1;x=bi[s]<0&&!(mir>>s&1)?land(w,h,ld_,rng_):met(bi[s],w,h,T[s],ld_,rng_,1);}Q[0][s]=x.x;Q[1][s]=x.y;Q[2][s]=x.z;}
 const F ct=sel(tb,S(.22f)+S(.78f)*ld(&R.a[CA][i]),S(1));const F s_[3]={so.x,so.y,so.z},c_[3]={c.x,c.y,c.z};for(int k=0;k<3;k++){F e=(s_[k]+c_[k]*_mm512_load_ps(Q[k]))*ct;out[k]=_mm512_maskz_mov_ps(hi&_mm512_cmp_ps_mask(e,S(0),_CMP_GE_OQ),mn(e,S(5)));}}
// one line of dots, in every picture of the chain. The first picture is drawn whole; after that only the tries that meet something that changed
static void line(vector<Job*>&ch,int y,Row&R){Job&J0=*ch[0];const int W=J0.W,H=J0.H,g=GG,n=g*g,L=n>16?32:16,VN=L/16;const M ok_[2]={(M)(n>=16?0xffff:(1<<n)-1),(M)(n>16?(1<<(n-16))-1:0)};R.fit(W,L);
 const V cam=J0.look.cam,fw=norm(J0.look.tgt-cam),rt=norm(cross(fw,{0,1,0})),up=cross(rt,fw);const float th=tanf(J0.look.fov*.5f*3.14159265f/180),foc=dot(V{0,.8f,J0.look.focZ}-cam,fw),ap=J0.look.ap;const size_t N=(size_t)W*H;
 for(size_t j=0;j<ch.size();j++){Job&J=*ch[j];lk=&J.look;st_=&J.th;const bool first=j==0;const int no=objs.size(),nc=J.clo.size();
  if(!first&&J.remap)for(auto&q:R.id)q=J.map_[q];
  const V Lq=Lp;const V ws=norm(V{Lp.x*.80f,-.55f,.95f});float*fl=J.buf+10,*pf=first?nullptr:ch[j-1]->buf+10;
  static const int CH[7]={3,3,3,4,4,3,3};size_t off[7];{size_t o=0;for(int b=0;b<7;b++){off[b]=o;o+=N*CH[b];}}
  for(int x=0;x<W;x++){const size_t k=(size_t)y*W+x,i0=(size_t)x*L;const uint32_t key=mix((uint32_t)x*0x8da6b343u^(uint32_t)y*0xd8163841u^0x5bd1e995u);const int sh1=key&127,sh2=(key>>8)&127;
   M re[2]={0,0},li[2]={0,0};
   for(int v=0;v<VN;v++){const size_t i=i0+v*16;
    if(first){F jx=(ld(SX+v*16)+uni(key,0,v))*S(1.f/g),jy=(ld(SY+v*16)+uni(key,1,v))*S(1.f/g);F px=((S(x)+jx)*S(2.f/W)-S(1))*S(th*W/H),py=(S(1)-(S(y)+jy)*S(2.f/H))*S(th);F3 d=nrm(S3(fw)+S3(rt)*px+S3(up)*py);F3 ro=S3(cam);
     if(ap>0){F ft=S(foc)/dot(d,S3(fw));F3 fp=ro+d*ft;F an=(ld(TA[sh1]+v*16)+uni(key,2,v))*S(6.2831853f/g),q=S(ap)*sq((ld(TB[sh1]+v*16)+uni(key,3,v))*S(1.f/g));ro=ro+S3(rt)*(q*_ZGVeN16v_cosf(an))+S3(up)*(q*_ZGVeN16v_sinf(an));d=nrm(fp-ro);}
     const F q6[6]={ro.x,ro.y,ro.z,d.x,d.y,d.z};for(int c=0;c<6;c++)_mm512_storeu_ps(&R.a[OX+c][i],q6[c]);re[v]=li[v]=ok_[v];}
    else{F3 o=ld3(&R.a[OX][i],&R.a[OY][i],&R.a[OZ][i]),d=ld3(&R.a[DX][i],&R.a[DY][i],&R.a[DZ][i]),iv=inv(d);F t=ld(&R.a[TT][i]);M m=0;for(int c=0;c<nc;c++)m|=inbox(J.clo[c],J.chi[c],o,iv,t);re[v]=m&ok_[v];li[v]=J.lampSame?re[v]:ok_[v];}}
   // what does each try meet?
   for(int v=0;v<VN;v++)if(re[v]){const size_t i=i0+v*16;F3 o=ld3(&R.a[OX][i],&R.a[OY][i],&R.a[OZ][i]),d=ld3(&R.a[DX][i],&R.a[DY][i],&R.a[DZ][i]),iv=inv(d);alignas(64) float tt[16];uint8_t id[16];
     F tf=S(1e9f);M hit;{F t=(S(0)-o.y)*iv.y;F3 p=o+d*t;M m=lt(d.y,S(-1e-6f))&lt(S(1e-4f),t)&lt(S(wallZ),p.z)&lt(ab(p.x),S(16))&lt(p.z,S(9.4f));tf=sel(m,t,tf);hit=m;}M wl;{F t=(S(wallZ)-o.z)*iv.z;F3 p=o+d*t;M m=lt(d.z,S(-1e-6f))&lt(S(1e-4f),t)&lt(t,tf)&lt(S(0),p.y)&lt(p.y,S(15))&lt(ab(p.x),S(16));tf=sel(m,t,tf);wl=m;hit|=m;}
     _mm512_store_ps(tt,tf);for(int s=0;s<16;s++)id[s]=(hit>>s&1)?(wl>>s&1?1:0):255;
     for(int q=0;q<no;q++){M m=inbox(st_->lo[q],st_->hi[q],o,iv,tf)&re[v];bool ch_=false;for(uint32_t b=m;b;b&=b-1){int s=__builtin_ctz(b);float h;if(march(objs[q],{R.a[OX][i+s],R.a[OY][i+s],R.a[OZ][i+s]},{R.a[DX][i+s],R.a[DY][i+s],R.a[DZ][i+s]},tt[s],h,false)&&h<tt[s]){tt[s]=h;id[s]=q+2;ch_=true;}}if(ch_)tf=_mm512_load_ps(tt);}
     for(uint32_t b=re[v];b;b&=b-1){int s=__builtin_ctz(b);R.a[TT][i+s]=tt[s];R.id[i+s]=id[s];if(id[s]==255)continue;V ro{R.a[OX][i+s],R.a[OY][i+s],R.a[OZ][i+s]},rd{R.a[DX][i+s],R.a[DY][i+s],R.a[DZ][i+s]};if(id[s]<2)bare(ro+rd*tt[s],id[s]==1,R,i+s);else surface(id[s]-2,ro,rd,tt[s],R,i+s);}}
   // the lamp, seen from every try
   bool any=false;for(int v=0;v<VN;v++){const size_t i=i0+v*16;F3 o=ld3(&R.a[OX][i],&R.a[OY][i],&R.a[OZ][i]),d=ld3(&R.a[DX][i],&R.a[DY][i],&R.a[DZ][i]);F t=ld(&R.a[TT][i]);F3 p=o+d*t;F an=(ld(TA[sh2]+v*16)+uni(key,4,v))*S(6.2831853f/g),q=S(Lr)*sq((ld(TB[sh2]+v*16)+uni(key,5,v))*S(1.f/g));F3 l{S(Lq.x)+q*_ZGVeN16v_cosf(an),S(Lq.y)+q*_ZGVeN16v_sinf(an),S(Lq.z)};
    F3 nn=ld3(&R.a[NX][i],&R.a[NY][i],&R.a[NZ][i]);F3 pp=p+nn*S(.003f);F3 ds=l-pp;F Ls=sq(dot(ds,ds));ds=ds*(S(1)/Ls);F3 iv=inv(ds);__m128i ids=_mm_loadu_si128((const __m128i*)&R.id[i]);M tb=_mm_cmpeq_epi8_mask(ids,_mm_setzero_si128()),wa=_mm_cmpeq_epi8_mask(ids,_mm_set1_epi8(1)),none=_mm_cmpeq_epi8_mask(ids,_mm_set1_epi8(-1));
    if(!first&&li[v]!=ok_[v]){M m=0;for(int c=0;c<nc;c++)m|=inbox(J.clo[c],J.chi[c],pp,iv,Ls)|(nearbox(J.clo[c],J.chi[c],p,.45f)&tb);li[v]|=m&ok_[v];}
    if(!li[v])continue;any=true;
    F3 dl=l-p;F D2=dot(dl,dl);dl=dl*(S(1)/sq(D2));F3 vv{S(0)-d.x,S(0)-d.y,S(0)-d.z};F nl=dot(nn,dl),nv=mx(dot(nn,vv),S(1e-3f));F3 hv=nrm(vv+dl);F ro=ld(&R.a[RO][i]),a=mx(ro*ro,S(.004f)),spc=ld(&R.a[SP][i]);F3 al=ld3(&R.a[AR][i],&R.a[AG][i],&R.a[AB_][i]);M met=lt(S(.5f),ld(&R.a[ME][i])),hs=lt(S(0),spc);F3 f0{sel(met,al.x,spc),sel(met,al.y,spc),sel(met,al.z,spc)};
    F w=S(1)-cla(dot(hv,vv),0,1),w2=w*w;w=w2*w2*w;F nh=mx(dot(nn,hv),S(0)),a2=a*a,dd=nh*nh*(a2-S(1))+S(1),kk=a*S(.5f);F sp=sel(hs,a2/(S(3.14159265f)*dd*dd)*S(.25f)/((nl*(S(1)-kk)+kk)*(nv*(S(1)-kk)+kk)),S(0));auto one=[&](F f,F c){return (sel(met,S(0),c*S(1/3.14159265f))+sel(hs,(f+(S(1)-f)*w)*sp,S(0)))*nl;};
    F G=coneF16(p)*S(100)/D2;{F e=cla(S(.30f)+S(.70f)*dot(nn,S3(ws))*S(1/ws.z),.35f,1.75f);G=sel(wa,G*e,G);}M lit=lt(S(0),nl)&(M)~none&li[v];
    // which things stand between here and the lamp?
    if(lit){alignas(64) float P[3][16],D_[3][16],LL[16],X[3][16],U[16];_mm512_store_ps(P[0],pp.x);_mm512_store_ps(P[1],pp.y);_mm512_store_ps(P[2],pp.z);_mm512_store_ps(D_[0],ds.x);_mm512_store_ps(D_[1],ds.y);_mm512_store_ps(D_[2],ds.z);_mm512_store_ps(LL,Ls);_mm512_store_ps(X[0],l.x);_mm512_store_ps(X[1],l.y);_mm512_store_ps(X[2],l.z);F u=uni(key,6,v);_mm512_store_ps(U,u);const M set=tb|wa;
     for(int q=0;q<no&&lit;q++){const Obj&ob=objs[q];F lim=ob.liar?sel(set,S(.10f)+S(ob.reach)*u,Ls):Ls;M m=inbox(st_->lo[q],st_->hi[q],pp,iv,lim)&lit;for(uint32_t b=m;b;b&=b-1){int s=__builtin_ctz(b);if(blocks(ob,{P[0][s],P[1][s],P[2][s]},{X[0][s],X[1][s],X[2][s]},{D_[0][s],D_[1][s],D_[2][s]},LL[s],set>>s&1,U[s]))lit&=~(M)(1<<s);}}}
    F ca=S(1);if(tb&li[v]){M m=0;for(int q=0;q<no;q++)m|=nearbox(st_->lo[q],st_->hi[q],p,.45f);m&=tb&li[v];if(m){alignas(64) float A[16],Pz[3][16];_mm512_store_ps(A,ca);_mm512_store_ps(Pz[0],p.x);_mm512_store_ps(Pz[1],p.y);_mm512_store_ps(Pz[2],p.z);for(uint32_t b=m;b;b&=b-1){int s=__builtin_ctz(b);A[s]=contact({Pz[0][s],Pz[1][s],Pz[2][s]},{0,1,0});}ca=_mm512_load_ps(A);}}
    _mm512_mask_storeu_ps(&R.a[CA][i],li[v],ca);F dk=sel(tb,S(.30f)+S(.70f)*ca,S(1));F r[3]={one(f0.x,al.x)*S(Lc.x),one(f0.y,al.y)*S(Lc.y),one(f0.z,al.z)*S(Lc.z)};for(int c=0;c<3;c++){F e=r[c]*G*dk;e=_mm512_maskz_mov_ps(lit&_mm512_cmp_ps_mask(e,S(0),_CMP_GE_OQ),mn(e,S(2.6f)));_mm512_mask_storeu_ps(&R.a[KR+c][i],li[v],e);}}
   if(!any){for(int b=0;b<7;b++)memcpy(fl+off[b]+k*CH[b],pf+off[b]+k*CH[b],4*CH[b]);continue;}
   // add up the tries of this dot
   float o_[23]={0};float*Fv=o_,*KOv=o_+3,*KSv=o_+6,*PSv=o_+9,*POv=o_+13,*ALv=o_+17,*NRv=o_+20;
   for(int v=0;v<VN;v++){const size_t i=i0+v*16;__m128i ids=_mm_loadu_si128((const __m128i*)&R.id[i]);const M sk=_mm_cmpeq_epi8_mask(ids,_mm_set1_epi8(-1))&ok_[v],set=_mm_cmplt_epu8_mask(ids,_mm_set1_epi8(2))&ok_[v],ob=ok_[v]&~(sk|set),hi=set|ob;auto L_=[&](int c){return ld(&R.a[c][i]);};auto sum=[&](M m,F f){return m?_mm512_mask_reduce_add_ps(m,f):0.f;};
    for(uint32_t b=sk;b;b&=b-1){int s=__builtin_ctz(b);V e=env({R.a[DX][i+s],R.a[DY][i+s],R.a[DZ][i+s]});Fv[0]+=e.x;Fv[1]+=e.y;Fv[2]+=e.z;}
    if(!hi)continue;const F t=L_(TT);const F3 d{L_(DX),L_(DY),L_(DZ)},pt=F3{L_(OX),L_(OY),L_(OZ)}+d*t,nn{L_(NX),L_(NY),L_(NZ)},al{L_(AR),L_(AG),L_(AB_)},gg{L_(GX),L_(GY),L_(GZ)};
    const F kk[3]={L_(KR),L_(KG),L_(KB)},pq[3]={pt.x,pt.y,pt.z},aq[3]={al.x,al.y,al.z},nq[3]={nn.x,nn.y,nn.z},gq[3]={gg.x,gg.y,gg.z};for(int c=0;c<3;c++){KSv[c]+=sum(set,kk[c]);KOv[c]+=sum(ob,kk[c]);PSv[c]+=sum(set,pq[c]);POv[c]+=sum(ob,pq[c]);ALv[c]+=sum(hi,aq[c]);NRv[c]+=sum(hi,sel(set,gq[c]*S(.8f)+nq[c]*S(.2f),nq[c]));}PSv[3]+=__builtin_popcount(set);POv[3]+=__builtin_popcount(ob);
    if(!J.direct){F b[3];round_(R,i,v,key,hi,ids,pt,d,nn,gg,al,b);for(int c=0;c<3;c++)Fv[c]+=sum(hi,b[c]);}}
   const float qn=1.f/n;for(int c=0;c<3;c++){Fv[c]*=qn;KOv[c]*=qn;KSv[c]*=qn;ALv[c]*=qn;NRv[c]*=qn;}for(float*P:{PSv,POv}){float w=P[3];if(w>0)for(int c=0;c<3;c++)P[c]/=w;P[3]=w*qn;}
   int o2=0;for(int b=0;b<7;b++){memcpy(fl+off[b]+k*CH[b],o_+o2,4*CH[b]);o2+=CH[b];}}}}
// jobs: "scene width height tries out lens lamp direct pose cards" one per line, or the same on the command line as before. Pictures of one scene that follow each other share their work
int main(int c,char**a){vector<vector<string>> A;if(c>2&&!strcmp(a[1],"-f")){FILE*f=fopen(a[2],"r");char b[4096];while(f&&fgets(b,4096,f)){vector<string> v;char*p=strtok(b," \n");while(p){v.push_back(p);p=strtok(nullptr," \n");}if(v.size()>=10)A.push_back(v);}if(f)fclose(f);}else{vector<string> v(a+1,a+c);while(v.size()<9)v.push_back(v.size()==5?".05":v.size()==6?"-1.7":v.size()==7?"0":"-");const char*q=getenv("CARDS");v.push_back(q?q:"none");A.push_back(v);}
 auto now=[]{return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();};double t0=now();const int TH=getenv("THREADS")?atoi(getenv("THREADS")):max(1,(int)thread::hardware_concurrency()),STEP=getenv("STEP")?atoi(getenv("STEP")):1;
 vector<unique_ptr<Job>> J;for(auto&v:A){J.emplace_back(new Job);Job&j=*J.back();lk=&j.look;st_=&j.th;vector<char*> p{a[0]};for(size_t i=0;i<9;i++)if(i<8||v[8]!="-")p.push_back(&v[i][0]);setenv("CARDS",v[9].c_str(),1);if(int e=scene(p.size(),p.data()))return e;if(!HQ){fprintf(stderr,"this program draws the scenes whose names start with f\n");return 4;}j.W=atoi(v[1].c_str());j.H=atoi(v[2].c_str());j.spp=atoi(v[3].c_str());j.out=v[4];j.direct=atoi(v[7].c_str());}
 if(J.empty())return 5;if(J[0]->W<700){airN=24;LN=J[0]->W<300?96:128;}if(getenv("LMAP"))LN=atoi(getenv("LMAP"));if(getenv("AIRN"))airN=atoi(getenv("AIRN"));
 // empty space around every different shape, once
 vector<pair<const Obj*,Air*>> todo;for(auto&j:J)for(auto&o:j->th.objs_){uint64_t h=shapeOf(o);auto r=airs.emplace(h,Air());if(r.second)todo.push_back({&o,&r.first->second});}
 {atomic<size_t> n{0};auto w=[&]{size_t i;while((i=n++)<todo.size())airmake(*todo[i].first,*todo[i].second);};vector<thread> t;for(int i=0;i<TH;i++)t.emplace_back(w);for(auto&q:t)q.join();}
 for(auto&j:J)for(auto&o:j->th.objs_){Air&A=airs[shapeOf(o)];o.g=A.g.data();o.gi=A.gi;o.gm=A.gu;o.gc=A.c.data();o.is_=1/o.scale;for(int i=0;i<3;i++)o.gn[i]=A.n[i];}double t1=now();
 for(size_t b=0;b<J.size();){size_t e=b+1;auto same=[](V p,V q){return p.x==q.x&&p.y==q.y&&p.z==q.z;};while(e<J.size()&&J[e]->direct&&J[b]->direct&&J[e]->W==J[b]->W&&J[e]->H==J[b]->H&&J[e]->spp==J[b]->spp&&J[e]->look.fov==J[b]->look.fov&&J[e]->look.focZ==J[b]->look.focZ&&J[e]->look.ap==J[b]->look.ap&&J[e]->look.wallZ_==J[b]->look.wallZ_&&same(J[e]->look.cam,J[b]->look.cam)&&same(J[e]->look.tgt,J[b]->look.tgt)&&same(J[e]->look.wallCol_,J[b]->look.wallCol_)&&same(J[e]->look.tabCol_,J[b]->look.tabCol_)&&same(J[e]->look.Lc_,J[b]->look.Lc_))e++;
  vector<Job*> ch;for(size_t i=b;i<e;i++)ch.push_back(J[i].get());
  for(size_t i=1;i<ch.size();i++){Job&p=*ch[i-1],&q=*ch[i];q.lampSame=same(p.look.Lp_,q.look.Lp_);for(int k=0;k<256;k++)q.map_[k]=k;vector<char> used(q.th.objs_.size(),0);auto&so=p.th.sig,&sn=q.th.sig;for(size_t k=0;k<so.size();k++){size_t m=0;if(k<sn.size()&&sn[k]==so[k]&&!used[k])m=k;else for(m=0;m<sn.size();m++)if(!used[m]&&sn[m]==so[k])break;if(m<sn.size()){used[m]=1;q.map_[k+2]=m+2;q.remap|=m!=k;}else{q.clo.push_back(p.th.lo[k]);q.chi.push_back(p.th.hi[k]);q.map_[k+2]=254;}}for(size_t m=0;m<sn.size();m++)if(!used[m]){q.clo.push_back(q.th.lo[m]);q.chi.push_back(q.th.hi[m]);}}
  const int W=ch[0]->W,H=ch[0]->H;double t2=now();Lights LG;if(!ch[0]->direct)lights(LG,&ch[0]->look,&ch[0]->th,TH);if(getenv("TIMES")&&!ch[0]->direct)fprintf(stderr,"light map %.2f\n",now()-t2);strata(max(1,min(5,(int)sqrtf(ch[0]->spp))));
  for(Job*j:ch){j->len=40+(size_t)W*H*23*4;int fd=open((j->out+".part").c_str(),O_RDWR|O_CREAT|O_TRUNC,0644);if(fd<0||ftruncate(fd,j->len)){fprintf(stderr,"cannot write %s\n",j->out.c_str());return 6;}j->buf=(float*)mmap(nullptr,j->len,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);close(fd);if(j->buf==MAP_FAILED)return 7;int hd[2]={W,H};memcpy(j->buf,hd,8);lk=&j->look;float lp[8]={Lp.x,Lp.y,Lp.z,Lr,wallZ,0,0,0};memcpy(j->buf+2,lp,32);}
  atomic<int> row{0};auto work=[&]{lm_=&LG;Row R;int y;while((y=row++)<H)if(y%STEP==STEP/2)line(ch,y,R);};vector<thread> ts;for(int i=0;i<TH;i++)ts.emplace_back(work);for(auto&t:ts)t.join();for(Job*j:ch){munmap(j->buf,j->len);if(rename((j->out+".part").c_str(),j->out.c_str()))return 8;}b=e;}   // a drawing has its real name only once it is whole
 if(getenv("CELLS"))for(auto&j:J)for(auto&o:j->th.objs_){Air&A=airs[shapeOf(o)];size_t e=0,g=0;for(size_t i=0;i+4<A.g.size();i++){e+=A.g[i]==0||A.g[i]==254;g+=A.g[i]==255;}fprintf(stderr,"type %d size %.2f cube %.4f: cells good %zu, only exact %zu of %zu\n",o.type,o.bmax.x-o.bmin.x,1/A.gi,g,e,A.g.size());}
 if(getenv("TIMES"))fprintf(stderr,"setup %.2f drawing %.2f processor %.1f\n",t1-t0,now()-t1,clock()/1e6);return 0;}

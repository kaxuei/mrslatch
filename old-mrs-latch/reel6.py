"""Films a story file: which pictures of the room it needs, light, shadows, words, camera. Taken from ep6.py so every repair and new episode can share it.
A story file sets CUT, SC, lx, page, snap, VER and ends with: Reel(globals(),'b2',light=...).main()
Each scene has id, soft, cam, pose(t), state(t), draw(state). A state that starts with 'end' is ('end', ..., how far the viewer has come in, their keyhole).
A scene may also have dawn(t): None, or how far the sunlight has come in from the right (3 is out of sight, -9 is everywhere), and lit(t): the state its light turns everything into.
after: the room as the sunlight leaves it, when the things on the table change too."""
import re,hashlib,studio
from eng6 import *
MID=((0,7.4,15.4),(0,1.98,-.70),27.)
def look(cam,tgt,fov):
    """the same camera as in rt.cpp, so the camera move bends nothing"""
    import eng6;eng6.CAM=np.array(cam,float);eng6.FW=(np.array(tgt,float)-eng6.CAM)/np.linalg.norm(np.array(tgt,float)-eng6.CAM);eng6.RT=np.cross(eng6.FW,[0,1,0]);eng6.RT/=np.linalg.norm(eng6.RT);eng6.UP=np.cross(eng6.RT,eng6.FW);eng6.FOV=fov
DAWN=(.05,4.6,.80,.20)                                                          # how sharp the edge of the sunlight is, and its color
class Reel:
    def __init__(s,G,tag,light=None,stain=0.,you=None,rt='./rt',cam=None):
        if cam:look(*cam)
        s.G=G;s.tag=tag;s.light=light or {};s.stain=stain;s.you=you;s.rt='./draw' if os.path.exists('draw') and not os.environ.get('OLDRT') else rt;s.file=G['__file__'];s.n=len(G['SC'])
    def which(s,t):return min(s.n-1,int(np.searchsorted(s.G['CUT'],t+1e-6,'right'))-1)
    def spec(s,i,t):
        """what is on the table and where the lamp is, for one drawing"""
        S=s.G['SC'][i];p=S.pose(t);d=S.id
        if isinstance(p,tuple):d,p=p
        p=re.sub(r'-(0(?:\.0*)?)(?=,|$)',r'\1',p);l=s.G['lx'](t);n=min(s.G['snap'],key=lambda v:abs(v-l));l=n if abs(l-n)<.011 else l;return (d,'%.3f'%l,p)          # -0.00 and 0.00 are the same picture
    def span(s,i):C=s.G['CUT'];return int(math.ceil(C[i]*12-1e-6)),int(math.ceil(C[i+1]*12-1e-6))
    def plan(s,i):
        """every drawing of a scene, and for the quick ones the two finished pictures they borrow the room's light from"""
        a,b=s.span(i);R=[]
        for k in range(a,b):
            p=s.spec(i,k/12)
            if R and R[-1][0]==p:R[-1][2]=k+1
            else:R.append([p,k,k+1])
        kind=lambda p:tuple(x for x in p[2].split(',') if '.' not in x)                       # whole numbers in a pose mean another object, such as a bone where the roast was. Never borrow light across that, or its ghost stays on the plate
        full=[r for r in R if r[2]-r[1]>=6] or [R[0]];full+=[max((r for r in R if kind(r[0])==k),key=lambda r:r[2]-r[1]) for k in dict.fromkeys(kind(r[0]) for r in R) if not any(kind(f[0])==k for f in full)];full.sort(key=lambda r:r[1]);full+=[R[-1]]*(getattr(s.G['SC'][i],'rest',False) and R[-1] not in full);keep={r[0] for r in full};D={}
        for p,x,y in R:
            if p in keep:D[p]=None;continue
            U=[r for r in full if kind(r[0])==kind(p)];A=[r for r in U if r[2]<=x][-1:] or U[:1];B=[r for r in U if r[1]>=y][:1] or U[-1:];la,lb,l=float(A[0][0][1]),float(B[0][0][1]),float(p[1]);q=(l-la)/(lb-la) if abs(lb-la)>.1 else (x-A[0][2]+1)/max(1,B[0][1]-A[0][2]+1);D[p]=(A[0][0],B[0][0],round(float(np.clip(q,0,1)),3))
        return D
    def buf(s,w,p):
        """a drawing kept in buf/, or in the folder BUFDIR (such as /dev/shm/b) when the disk is full"""
        n=f"{s.tag}_{w}_{hashlib.md5(repr((p,s.G['VER'].get(p[0],0))).encode()).hexdigest()[:12]}.buf";D=os.environ.get('BUFDIR');return 'buf/'+n if not D or os.path.exists('buf/'+n) else os.path.join(D,n)
    def proxy(s,i,p,fn):
        """tell the room where the big shadow is, so the light that bounces back is right"""
        import struct
        a,b=s.span(i);K=[k/12 for k in range(a,b) if s.spec(i,k/12)==p] or [s.G['CUT'][i]+.5];S=s.G['SC'][i];st=S.state(K[len(K)//2]);m=np.max([c.a for c in S.draw(st)[0]],0);m=(cv2.resize(m.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)*255).clip(0,255).astype(np.uint8)
        open(fn+'.tex','wb').write(struct.pack('<3i',W,H,1)+m.tobytes());open(fn+'.cards','w').write(f'{Z} {X0} {X1} 0 {TOP} {fn}.tex\n');return fn+'.cards'
    def render(s,w,todo,spp=(25,16),jobs=4):
        """todo: {spec: (scene, None for finished, else quick)}. The fast program takes them as one list: finished ones first, then the quick ones in film order, because neighbors share most of their work"""
        if s.rt=='./draw' and all(p[0][0]=='f' for p in todo):
            J=sorted([(p,i,m) for p,(i,m) in todo.items() if not os.path.exists(s.buf(w,p))],key=lambda j:j[2] is not None);t0=time.time()
            if J:
                fn=s.buf(w,J[0][0])+'.list';open(fn,'w').write(''.join(' '.join([p[0],str(w),str(w*16//9),str(spp[m is not None]),s.buf(w,p),'.05',p[1],str(int(m is not None)),p[2],s.proxy(i,p,s.buf(w,p)) if m is None else 'none'])+'\n' for p,i,m in J));r=subprocess.run([s.rt,'-f',fn],stderr=subprocess.DEVNULL).returncode;assert r==0,(r,fn);os.remove(fn)
            print('plates',len(J),round(time.time()-t0,1),flush=True);return
        # the slow program: big ones first, one core each
        J=sorted([(p,i,m) for p,(i,m) in todo.items() if not os.path.exists(s.buf(w,p))],key=lambda j:j[2] is not None);n=len(J);R=[];t0=time.time();env=dict(os.environ,THREADS=str(max(1,(os.cpu_count() or 4)//min(jobs,max(1,n)))))
        while J or R:
            for r in R[:]:
                if r[0].poll() is not None:
                    assert r[0].returncode==0,r[1];os.replace(r[1]+'.part',r[1]);R.remove(r)
            while J and len(R)<jobs:
                p,i,m=J.pop(0);f=s.buf(w,p);env=dict(env,CARDS=s.proxy(i,p,f) if m is None else 'none');R.append((subprocess.Popen([s.rt,p[0],str(w),str(w*16//9),str(spp[m is not None]),f+'.part','.05',p[1],str(int(m is not None)),p[2]],env=env,stderr=subprocess.DEVNULL),f))
            time.sleep(.03)
        print('plates',n,round(time.time()-t0,1),flush=True)
    def also(s,i,ks):
        """the second room of a scene the sun changes, for these drawings"""
        S=s.G['SC'][i];return {S.after:(i,None)} if hasattr(S,'after') and any(S.dawn(k/12) is not None for k in ks) else {}
    def need(s,w,ns):
        T={}
        for n in ns:
            t=n/FPS;i=s.which(t);D=s.plan(i);p=s.spec(i,max(on2(t),s.span(i)[0]/12));m=D.get(p);T.setdefault(p,(i,m))
            if m:T[m[0]]=T[m[1]]=(i,None)
            T.update(s.also(i,[max(n//2,s.span(i)[0])]))
        return T
    def shots(s,w,ns,spp=(9,4),fn=None):
        fn=fn or f'out/_{s.tag}_%04d.png';s.render(w,s.need(w,ns),spp);k=min(4,len(ns));env=dict(os.environ,THREADS='1',OMP_NUM_THREADS='1');ps=[subprocess.Popen([sys.executable,s.file,'_still',str(w),fn]+[str(n) for n in ns[j::k]],env=env) for j in range(k)];assert not any([p.wait() for p in ps])
    def frames(s,i):C=s.G['CUT'];return int(math.ceil(C[i]*FPS-1e-6)),int(math.ceil(C[i+1]*FPS-1e-6))
    def film(s,w,a,b,fn,k=4,crf=11):
        e=[a+(b-a)*i//k//2*2 for i in range(k)]+[b];env=dict(os.environ,THREADS='1',OMP_NUM_THREADS='1');tag=os.path.basename(fn)[:-4];ps=[subprocess.Popen([sys.executable,s.file,'_part',str(w),str(e[i]),str(e[i+1]),f'out/_{tag}_{i}.mp4',str(crf)],env=env) for i in range(k)];assert not any([p.wait() for p in ps])
        open(f'out/_{tag}.txt','w').write(''.join(f"file '_{tag}_{i}.mp4'\n" for i in range(k)));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'out/_{tag}.txt','-c','copy',fn],check=True)
    def scene(s,w,i,spp=(25,16)):t0=time.time();s.render(w,{**{p:(i,m) for p,m in s.plan(i).items()},**s.also(i,range(*s.span(i)))},spp);a,b=s.frames(i);s.film(w,a,b,f'out/{s.tag}s{i+1}_{w}.mp4');print('scene',i+1,round(time.time()-t0,1),flush=True)
    def main(s):
        c=sys.argv[1];w=int(sys.argv[2]) if len(sys.argv)>2 else 540
        if c=='stills':s.shots(w,[int(t*FPS) for t in ([float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else s.G['LOOK'])])
        if c=='_still':
            o=One(s,w)
            for n in sorted(int(x) for x in sys.argv[4:]):cv2.imwrite(sys.argv[3]%n,o.frame(n))
        if c=='_part':
            o=One(s,w);f=None
            for n in range(int(sys.argv[3]),int(sys.argv[4])):im=o.frame(n);f=f or Film(sys.argv[5],im.shape[1],im.shape[0],int(sys.argv[6]));f.add(im)
            f.close()
        if c=='scene':s.scene(w,int(sys.argv[3])-1)
        if c=='all':[s.scene(w,i) for i in range(s.n)]
        if c=='clock':
            C=s.G['CUT']
            for i in range(s.n):D=s.plan(i);print('scene',i+1,round(C[i],2),round(C[i+1],2),'finished',sum(m is None for m in D.values()),'quick',sum(m is not None for m in D.values()))
            print('swings',[round(x,2) for x in s.G['SW']])
class One:
    def __init__(s,R,w):s.R=R;s.w=w;s.P=Plates();s.key=None;s.C={};s.i=None
    def cards(s,S,st,wd):
        """the shadows of one state, the light cut out of them, and the light things let through"""
        k=repr(st)
        if k not in s.C:
            lay,kh=S.draw(st);cd=[c.card() for c in lay];am=np.zeros((H,W),np.uint8)
            for c in lay:
                if c.amb is not None:am=np.maximum(am,(cv2.resize(c.amb,(W,H),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
            K=np.zeros((H*2,W*2),np.uint8);fill(K,kh) if kh else None
            if len(s.C)>1:s.C.pop(next(iter(s.C)))
            s.C[k]=(cd,am,cv2.resize(K,(W,H),interpolation=cv2.INTER_AREA))
        return s.C[k]
    def lay(s,S,st,wd,L_,n,edge):
        R=s.R;w,h=s.P.wh;cd,am,kh=s.cards(S,st,wd);dk=list(cd);li=[(Z,X0,X1,0,TOP,np.maximum(wd,kh))]
        on=st[0]=='end' and st[-2]<.999;extras(soft=S.soft,stain=R.stain,wall=1.,over=float(on))
        if on:vw=R.you((L_,2.35,9.6),st[-1],5.2*st[-2]);dk.append(vw[0]);li+=[vw[1]] if vw[1] is not None else []
        return shade((dk,li+[(Z,X0,X1,0,TOP,am)]),prm(L_,None if edge is None else (edge,*DAWN),seed=n//2+1,**R.light),w,h).astype(np.float32)
    def frame(s,n):
        R=s.R;G=R.G;t=n/FPS;i=R.which(t);t2=max(on2(t),R.span(i)[0]/12);S=G['SC'][i]
        if s.i!=i:s.i=i;s.pl=R.plan(i);s.C={};s.key=None;extras(soft=S.soft,stain=R.stain,wall=1.)
        p=R.spec(i,t2);m=s.pl.get(p);b=lambda q:R.buf(s.w,q);on=lambda:s.P.use(b(p),mix=(b(m[0]),b(m[1]),m[2]) if m else None);w,h=on();st=S.state(t2);wd=G['page'](t);e=S.dawn(t2) if hasattr(S,'dawn') else None;key=(p,repr(st),int(wd.astype(np.int64).sum()),n//2,e)
        if key!=s.key:
            lx=G['lx'];v=abs(lx(t2+1/FPS)-lx(t2-1/FPS)) if m else 0;q=5 if v>.30 else 3 if v>.10 else 1;acc=0
            for j in range(q):acc=acc+s.lay(S,st,wd,lx(t2+(j/(q-1)-.5)*1.1/FPS if q>1 else t2),n,e)     # the lamp keeps moving while the shutter is open
            if e is not None and hasattr(S,'lit') and e<2.9:                       # behind the edge of the light, everything is what the sun made of it
                D0=s.P.D
                if hasattr(S,'after'):s.P.use(b(S.after))
                A=np.ctypeslib.as_array(L.ptr(3),shape=(w*h*4,)).reshape(h,w,4);O=np.ctypeslib.as_array(L.ptr(4),shape=(w*h*4,)).reshape(h,w,4);P=np.where(A[...,3:]>O[...,3:],A,O);x=np.clip((P[...,0]+P[...,1]*.10+P[...,2]*.16-e)/DAWN[0]+.5,0,1);x=(x*x*(3-2*x))[...,None]
                acc=acc/q*(1-x)+s.lay(S,S.lit(t2),wd,lx(t2),n,-9.)*x;q=1
                if hasattr(S,'after'):s.P.D=np.where(x[...,0]>.5,s.P.D,D0);s.D=s.P.D;on();s.P.D=s.D
            s.img=(acc/q+.5).clip(0,255).astype(np.uint8);s.key=key;s.D=s.P.D
        a,b_=G['CUT'][i],G['CUT'][i+1];q=(t-a)/(b_-a);q=.35*ss(0,1,q)+.65*q;return travel(s.img,s.D,*[x[0]+(x[1]-x[0])*q for x in S.cam])

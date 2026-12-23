"""Films a story file: which pictures of the room it needs, light, shadows, words, camera. Taken from ep6.py so every repair and new episode can share it.
A story file sets CUT, SC, lx, page, snap, VER and ends with: Reel(globals(),'b2',light=...).main()
Each scene has id, soft, cam, pose(t), state(t), draw(state). A state that starts with 'end' is ('end', ..., how far the viewer has come in, their keyhole)."""
import hashlib,studio
from eng6 import *
MID=((0,7.4,15.4),(0,1.98,-.70),27.)
def look(cam,tgt,fov):
    """the same camera as in rt.cpp, so the camera move bends nothing"""
    import eng6;eng6.CAM=np.array(cam,float);eng6.FW=(np.array(tgt,float)-eng6.CAM)/np.linalg.norm(np.array(tgt,float)-eng6.CAM);eng6.RT=np.cross(eng6.FW,[0,1,0]);eng6.RT/=np.linalg.norm(eng6.RT);eng6.UP=np.cross(eng6.RT,eng6.FW);eng6.FOV=fov
class Reel:
    def __init__(s,G,tag,light=None,stain=0.,you=None,rt='./rt',cam=None):
        if cam:look(*cam)
        s.G=G;s.tag=tag;s.light=light or {};s.stain=stain;s.you=you;s.rt=rt;s.file=G['__file__'];s.n=len(G['SC'])
    def which(s,t):return min(s.n-1,int(np.searchsorted(s.G['CUT'],t+1e-6,'right'))-1)
    def spec(s,i,t):
        """what is on the table and where the lamp is, for one drawing"""
        S=s.G['SC'][i];p=S.pose(t);d=S.id
        if isinstance(p,tuple):d,p=p
        l=s.G['lx'](t);n=min(s.G['snap'],key=lambda v:abs(v-l));l=n if abs(l-n)<.011 else l;return (d,'%.3f'%l,p)
    def span(s,i):C=s.G['CUT'];return int(math.ceil(C[i]*12-1e-6)),int(math.ceil(C[i+1]*12-1e-6))
    def plan(s,i):
        """every drawing of a scene, and for the quick ones the two finished pictures they borrow the room's light from"""
        a,b=s.span(i);R=[]
        for k in range(a,b):
            p=s.spec(i,k/12)
            if R and R[-1][0]==p:R[-1][2]=k+1
            else:R.append([p,k,k+1])
        full=[r for r in R if r[2]-r[1]>=6] or [R[0]];keep={r[0] for r in full};D={}
        for p,x,y in R:
            if p in keep:D[p]=None;continue
            A=[r for r in full if r[2]<=x][-1:] or full[:1];B=[r for r in full if r[1]>=y][:1] or full[-1:];la,lb,l=float(A[0][0][1]),float(B[0][0][1]),float(p[1]);q=(l-la)/(lb-la) if abs(lb-la)>.1 else (x-A[0][2]+1)/max(1,B[0][1]-A[0][2]+1);D[p]=(A[0][0],B[0][0],round(float(np.clip(q,0,1)),3))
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
        """todo: {spec: (scene, None for finished, else quick)}. Big ones first, one core each"""
        J=sorted([(p,i,m) for p,(i,m) in todo.items() if not os.path.exists(s.buf(w,p))],key=lambda j:j[2] is not None);n=len(J);R=[];t0=time.time();env=dict(os.environ,THREADS=str(max(1,(os.cpu_count() or 4)//min(jobs,max(1,n)))))
        while J or R:
            for r in R[:]:
                if r[0].poll() is not None:
                    assert r[0].returncode==0,r[1];os.replace(r[1]+'.part',r[1]);R.remove(r)
            while J and len(R)<jobs:
                p,i,m=J.pop(0);f=s.buf(w,p);env=dict(env,CARDS=s.proxy(i,p,f) if m is None else 'none');R.append((subprocess.Popen([s.rt,p[0],str(w),str(w*16//9),str(spp[m is not None]),f+'.part','.05',p[1],str(int(m is not None)),p[2]],env=env,stderr=subprocess.DEVNULL),f))
            time.sleep(.03)
        print('plates',n,round(time.time()-t0,1),flush=True)
    def need(s,w,ns):
        T={}
        for n in ns:
            t=n/FPS;i=s.which(t);D=s.plan(i);p=s.spec(i,max(on2(t),s.span(i)[0]/12));m=D.get(p);T.setdefault(p,(i,m))
            if m:T[m[0]]=T[m[1]]=(i,None)
        return T
    def shots(s,w,ns,spp=(9,4),fn=None):
        fn=fn or f'out/_{s.tag}_%04d.png';s.render(w,s.need(w,ns),spp);k=min(4,len(ns));env=dict(os.environ,THREADS='1',OMP_NUM_THREADS='1');ps=[subprocess.Popen([sys.executable,s.file,'_still',str(w),fn]+[str(n) for n in ns[j::k]],env=env) for j in range(k)];assert not any([p.wait() for p in ps])
    def frames(s,i):C=s.G['CUT'];return int(math.ceil(C[i]*FPS-1e-6)),int(math.ceil(C[i+1]*FPS-1e-6))
    def film(s,w,a,b,fn,k=4,crf=15):
        e=[a+(b-a)*i//k//2*2 for i in range(k)]+[b];env=dict(os.environ,THREADS='1',OMP_NUM_THREADS='1');tag=os.path.basename(fn)[:-4];ps=[subprocess.Popen([sys.executable,s.file,'_part',str(w),str(e[i]),str(e[i+1]),f'out/_{tag}_{i}.mp4',str(crf)],env=env) for i in range(k)];assert not any([p.wait() for p in ps])
        open(f'out/_{tag}.txt','w').write(''.join(f"file '_{tag}_{i}.mp4'\n" for i in range(k)));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'out/_{tag}.txt','-c','copy',fn],check=True)
    def scene(s,w,i,spp=(25,16)):t0=time.time();s.render(w,{p:(i,m) for p,m in s.plan(i).items()},spp);a,b=s.frames(i);s.film(w,a,b,f'out/{s.tag}s{i+1}_{w}.mp4');print('scene',i+1,round(time.time()-t0,1),flush=True)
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
    def __init__(s,R,w):s.R=R;s.w=w;s.P=Plates();s.key=None;s.st=None;s.i=None
    def frame(s,n):
        R=s.R;G=R.G;t=n/FPS;i=R.which(t);t2=max(on2(t),R.span(i)[0]/12);S=G['SC'][i]
        if s.i!=i:s.i=i;s.D=R.plan(i);s.st=None;s.key=None;extras(soft=S.soft,stain=R.stain,wall=1.)
        p=R.spec(i,t2);m=s.D.get(p);b=lambda q:R.buf(s.w,q);s.P.use(b(p),mix=(b(m[0]),b(m[1]),m[2]) if m else None);w,h=s.P.wh;st=S.state(t2);wd=G['page'](t);key=(p,repr(st),int(wd.astype(np.int64).sum()),n//2)
        if key!=s.key:
            if repr(st)!=s.st:
                lay,kh=S.draw(st);s.cd=[c.card() for c in lay];am=np.zeros((H,W),np.uint8)
                for c in lay:
                    if c.amb is not None:am=np.maximum(am,(cv2.resize(c.amb,(W,H),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
                s.am=am;s.kh=np.zeros((H*2,W*2),np.uint8);fill(s.kh,kh) if kh else None;s.kh=cv2.resize(s.kh,(W,H),interpolation=cv2.INTER_AREA);s.st=repr(st)
            lx=G['lx'];v=abs(lx(t2+1/FPS)-lx(t2-1/FPS)) if m else 0;q=5 if v>.30 else 3 if v>.10 else 1;acc=0;lt=np.maximum(wd,s.kh)
            for j in range(q):                                                     # the lamp keeps moving while the shutter is open
                u=t2+(j/(q-1)-.5)*1.1/FPS if q>1 else t2;L_=lx(u);dk,li=list(s.cd),[(Z,X0,X1,0,TOP,lt)]
                if st[0]=='end' and st[-2]<.999:vw=R.you((L_,2.35,9.6),st[-1],5.2*st[-2]);dk.append(vw[0]);li+=[vw[1]] if vw[1] is not None else []
                acc=acc+shade((dk,li+[(Z,X0,X1,0,TOP,s.am)]),prm(L_,seed=n//2+1,**R.light),w,h).astype(np.float32)
            s.img=(acc/q+.5).clip(0,255).astype(np.uint8);s.key=key
        a,b=G['CUT'][i],G['CUT'][i+1];q=(t-a)/(b-a);q=.35*ss(0,1,q)+.65*q;return travel(s.img,s.P.D,*[x[0]+(x[1]-x[0])*q for x in S.cam])

"""film a whole story at full size in short pieces, so the drawings fit in memory. It picks up where it stopped.
python3 film_full.py rock6 b4 /dev/shm/b4 [go] [most drawings at once]. Without go it only counts. Then: python3 fin.py b4 "Name" and the pieces it prints"""
import sys,os,time,subprocess,importlib,shutil
mod,tag,buf=sys.argv[1:4];go='go' in sys.argv;LIM=int(sys.argv[5]) if len(sys.argv)>5 else 24;os.environ['BUFDIR']=buf;sys.argv=['x'];sys.path.insert(0,'.')
c=importlib.import_module(mod);R=c.Reel(vars(c),tag,light=c.LIGHT,cam=c.MID,you=c.you);T0=time.time();DISK=f'buf/_{tag}';tm=[0,0];P=[];W=int(os.environ.get('W',1080))   # W=180 films the whole story tiny in a few minutes, to test this program
for i in range(R.n):
    a,b=R.frames(i);s=a;T={}
    for n in range(a,b,2):
        N=R.need(W,[n,min(n+1,b-1)])
        if len({**T,**N})>LIM and n-s>=8:P.append((s,n,T));s=n;T={}
        T={**T,**N}
    P.append((s,b,T))
F=lambda T:{R.buf(W,p) for p in T};out=lambda j:f'out/{tag}c{j:02d}_{W}.mp4';all_=set().union(*[F(T) for _,_,T in P])
print('pieces',len(P),'drawings',len(all_),'finished',len(set().union(*[{p for p,(i,m) in T.items() if m is None} for _,_,T in P])),'here already',sum(os.path.exists(f) or os.path.exists(f+'.gz') for f in all_),flush=True)
def helpers(n):                                                 # one helper takes up to 1.1 GB of its own, so ask how much is free first
    m=dict(l.split(':',1) for l in open('/proc/meminfo'));g=int(m['MemAvailable'].split()[0])/2**20;return max(1,min(4,n//4,int((g-.7)/1.1)))
def away(f):                                                    # needed later, but not next: wait on the disk, and leave a sign where it was
    if os.path.exists(f) and not os.path.islink(f) and f.startswith('/dev/shm/'):os.makedirs(DISK,exist_ok=True);g=os.path.abspath(f'{DISK}/{os.path.basename(f)}');shutil.copyfile(f,g);os.symlink(g,f+'.sign');os.replace(f+'.sign',f)
def gone(f):
    if os.path.islink(f):os.remove(os.path.realpath(f))
    os.remove(f)
for j,(a,b,T) in enumerate(P):
    if not go:continue
    if not os.path.exists(out(j)):
        Z=[subprocess.Popen(f'gunzip -c "{f}.gz" > "{f}.part2" && mv "{f}.part2" "{f}" && rm "{f}.gz"',shell=True) for f in F(T) if not os.path.exists(f) and os.path.exists(f+'.gz')];assert not any([z.wait() for z in Z])
        t=time.time();R.render(W,T,(25,16),4);tm[0]+=time.time()-t;t=time.time();k=helpers(b-a)
        while 1:
            try:R.film(W,a,b,out(j)+'.part.mp4',k=k);break
            except AssertionError:                                  # a helper stopped, most often because memory ran out: try again with fewer
                if k==1:raise
                k=max(1,k//2);print('again with',k,'helpers',flush=True)
        os.replace(out(j)+'.part.mp4',out(j));tm[1]+=time.time()-t
    later=set().union(*[F(t) for _,_,t in P[j+1:]],set())
    for f in F(T)-later:                                    # only this story's own temporary drawings, and only once nothing needs them any more
        for e in('','.gz','.tex','.cards'):
            if f.startswith('/dev/shm/') and os.path.lexists(f+e):gone(f+e)
    soon=F(P[j+1][2]) if j+1<len(P) else set()
    for f in (F(T)&later)-soon:away(f)
    print('piece',j+1,'of',len(P),'seconds',round(a/24,2),'to',round(b/24,2),'minutes',round((time.time()-T0)/60,1),'drawing',round(tm[0]/60,1),'filming',round(tm[1]/60,1),flush=True)
print('pieces:',' '.join(f'c{j:02d}_{W}' for j in range(len(P))))

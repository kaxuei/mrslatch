"""film a whole story at full size in short pieces, so the drawings fit in memory. It picks up where it stopped.
python3 film_full.py rock6 b4 ./rt_r4 /dev/shm/b4 [go] [most drawings at once]. Without go it only counts. Then: python3 fin.py b4 "Name" and the pieces it prints"""
import sys,os,time,subprocess,importlib
mod,tag,rt,buf=sys.argv[1:5];go='go' in sys.argv;LIM=int(sys.argv[6]) if len(sys.argv)>6 else 20;os.environ['BUFDIR']=buf;sys.argv=['x'];sys.path.insert(0,'.')
c=importlib.import_module(mod);R=c.Reel(vars(c),tag,light=c.LIGHT,cam=c.MID,you=c.you,rt=rt);T0=time.time();P=[]
for i in range(R.n):
    a,b=R.frames(i);s=a;T={}
    for n in range(a,b,2):
        N=R.need(1080,[n,min(n+1,b-1)])
        if len({**T,**N})>LIM and n-s>=8:P.append((s,n,T));s=n;T={}
        T={**T,**N}
    P.append((s,b,T))
F=lambda T:{R.buf(1080,p) for p in T};out=lambda j:f'out/{tag}c{j:02d}_1080.mp4';all_=set().union(*[F(T) for _,_,T in P])
print('pieces',len(P),'drawings',len(all_),'finished',len(set().union(*[{p for p,(i,m) in T.items() if m is None} for _,_,T in P])),'here already',sum(os.path.exists(f) or os.path.exists(f+'.gz') for f in all_),flush=True)
for j,(a,b,T) in enumerate(P):
    if not go:continue
    if not os.path.exists(out(j)):
        for f in F(T):
            if not os.path.exists(f) and os.path.exists(f+'.gz'):subprocess.run(f'gunzip -c "{f}.gz" > "{f}.part2" && mv "{f}.part2" "{f}"',shell=True,check=True)
        R.render(1080,T,(25,16),4);R.film(1080,a,b,out(j)+'.part.mp4',k=min(4,max(1,(b-a)//4)));os.replace(out(j)+'.part.mp4',out(j))
    later=set().union(*[F(t) for _,_,t in P[j+1:]],set())
    for f in F(T)-later:                                    # only this story's own temporary drawings, and only once nothing needs them any more
        for e in('','.gz','.tex','.cards'):
            if f.startswith('/dev/shm/') and os.path.exists(f+e):os.remove(f+e)
    print('piece',j+1,'of',len(P),'seconds',round(a/24,2),'to',round(b/24,2),'minutes',round((time.time()-T0)/60,1),flush=True)
print('pieces:',' '.join(f'c{j:02d}_1080' for j in range(len(P))))

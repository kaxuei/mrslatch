"""does the fast drawing program show the same things as the slow one? python3 check_draw.py chess6 b3 [./rt] [width]
Draws every finished picture of a story and some of the quick ones with both, small, and compares them in little squares so the grain does not count"""
import sys,os,subprocess,importlib,shutil,time,numpy as np
mod,tag=sys.argv[1:3];rt=sys.argv[3] if len(sys.argv)>3 else './rt';W=int(sys.argv[4]) if len(sys.argv)>4 else 144;H=W*16//9;D=f'/dev/shm/check_{mod}';os.environ['BUFDIR']=D;os.makedirs(D,exist_ok=True);sys.argv=['x'];sys.path.insert(0,'.')
c=importlib.import_module(mod);R=c.Reel(vars(c),tag,light=c.LIGHT,cam=c.MID,you=c.you);T={}
for i in range(R.n):a,b=R.frames(i);T.update(R.need(W,range(a,b,2)))
fin=[(p,i,m) for p,(i,m) in T.items() if m is None];q=[(p,i,m) for p,(i,m) in T.items() if m is not None];J=fin+q[::max(1,len(q)//len(fin))]
def rows(js,ext):return '\n'.join(' '.join([p[0],str(W),str(H),str(16 if m else 25),R.buf(W,p)+ext,'.05',p[1],str(int(m is not None)),p[2],'none' if m else R.proxy(i,p,R.buf(W,p))]) for p,i,m in js)+'\n'
open(D+'/list','w').write(rows(J,'.new'));t=time.time();subprocess.run(['./draw','-f',D+'/list'],check=True,env=dict(os.environ,THREADS='1'),stderr=subprocess.DEVNULL);tn=time.time()-t;t=time.time();bad=0;worst={}
def planes(f):
    x=np.fromfile(f,np.float32)[10:];n=W*H;o=0;r={}
    for k,c_ in(('bounce',3),('ko',3),('ks',3),('ps',4),('po',4),('color',3),('normal',3)):r[k]=x[o:o+n*c_].reshape(H,W,c_);o+=n*c_
    r['lamp']=r['ko']+r['ks'];return r
def sq(a,k=8):h,w=a.shape[0]//k*k,a.shape[1]//k*k;return a[:h,:w].reshape(h//k,k,w//k,k,-1).mean((1,3))
for p,i,m in J:
    f=R.buf(W,p);l=rows([(p,i,m)],'.old').split();subprocess.run([rt,*l[:9]],check=True,env=dict(os.environ,THREADS='1',CARDS=l[9]),stderr=subprocess.DEVNULL);a,b=planes(f+'.old'),planes(f+'.new');s=[]
    for k in(('color','normal','lamp') if m else ('color','normal','lamp','bounce')):
        x,y=sq(a[k]),sq(b[k]);e=np.abs(x-y).max(2)/(np.abs(x).mean()+(0 if k!='normal' else .5));s.append((k,round(float((y.mean()/x.mean()-1)*100),2),round(float(np.percentile(e,99)),3),round(float(e.max()),3)))
        worst[k]=max(worst.get(k,(0,0,0)),(s[-1][3],i+1,p[2][:40]),key=lambda v:v[0])
        if s[-1][2]>(.22 if k=='bounce' else .12) or abs(s[-1][1])>1:        # up to there it is grain: against a clean picture the old program is just as far offbad+=1;print('LOOK',mod,'scene',i+1,p,s[-1],flush=True)
    os.remove(f+'.old');os.remove(f+'.new')
print(mod,'drawings',len(J),'to look at',bad,'worst square (share of the average)',worst,'seconds new',round(tn),'old',round(time.time()-t));shutil.rmtree(D)

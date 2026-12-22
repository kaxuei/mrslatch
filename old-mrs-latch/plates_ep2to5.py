"""Draws every background for episodes 2 to 5. Finished ones are skipped, so it can be stopped and started again.
python3 plates_ep2to5.py          full size, into buf/ (about 3 hours on the small cloud computer)
python3 plates_ep2to5.py small    small ones for quick previews, into t/ (a few minutes)"""
import subprocess,os,sys,numpy as np
from studio import *
from figs import ell
from eng import PMAP
os.makedirs('buf',exist_ok=True);os.makedirs('t',exist_ok=True);os.makedirs('out',exist_ok=True)
low=[np.array([[-1.7,-.1],[-1.7,2.5],[1.7,2.5],[1.7,-.1]],float),ell(-1.1,3.3,.8,1.0),ell(1.1,3.3,.8,1.0)];big=[np.array([[-1.3,-.1],[-1.3,2.3],[1.3,2.3],[1.3,-.1]],float),ell(0,3.4,1.0,1.3)]
def proxy(sc,z,P):M,_=two(P,[]);save_cards(sc,[(z,X0,X1,0,TOP,M)])
for s in('chess','paper','desk'):proxy(s,-.36,low)
proxy('trocks',-.36,[ell(-1.1,2.6,1.1,2.2),ell(1.4,2.2,.9,1.9)])
for s in('tbowl0','tbowl1','tbowl2','tbowl3','tbell','tship','board0','board1','stub','paperh'):proxy(s,-1.62,big)
c=lambda i:1.2*np.cos(np.pi*i/12);nk=['nokey']
SC=dict(b0L=('tbowl0',[]),b1=('tbowl1',[]),b2=('tbowl2',[]),b3=('tbowl3',[]),bell=('tbell',[]),rkL=('trocks',[]),tsh=('tship',[]),chL=('chess',nk),bd0=('board0',[]),bd1=('board1',[]),st=('stub',nk),ppL=('paper',nk),dk=('desk',nk),ph=('paperh',nk),b0R=('tbowl0',[]),rkR=('trocks',[]),chR=('chess',nk),ppR=('paper',nk))
def go(sc,w_,spp,out,x,direct,extra,rows=None):
    if os.path.exists(out):return
    env=dict(os.environ)
    if rows:env.update(R0=str(rows[0]),R1=str(rows[1]))
    subprocess.run(['./rt',sc,str(w_),str(w_*16//9),str(spp),out+'.tmp','.05',f'{x:.6f}',str(direct),*extra],check=True,env=env,stderr=subprocess.DEVNULL);os.replace(out+'.tmp',out);print(out,flush=True)
for n,(sc,e) in SC.items():
    x=1.2 if n.endswith('R') else -1.2
    if 'small' in sys.argv:go(sc,432,16,f't/{PMAP[n]}.buf',x,0,e)
    else:go(sc,1080,49,f'buf/{n}.buf',x,0,e)
if 'small' not in sys.argv:
    for p,sc,e in(('B','tbowl0',nk),('C','chess',nk),('R','trocks',nk),('W','paper',nk)):
        for i in range(1,12):go(sc,1080,25,f'buf/{p}M{i:02d}.buf',c(i),1,e)
    for n,sc,e,r_ in(('chK','chess',[],(1420,1600)),('stK','stub',[],(1320,1680)),('stE','stub',['end'],(1240,1540)),('dkK','desk',[],(1420,1620)),('phE','paperh',['end'],(1240,1540))):go(sc,1080,49,f'buf/{n}.buf',-1.2,0,e,r_)

"""Draws the extra backgrounds episode 1 needs, on top of the ones from plates.py. About 50 minutes on 2 cores."""
import subprocess,time,os,numpy as np
from sets import *
t=time.time();c=lambda P,z=Z:[(z,X0,X1,0,TOP,cards(P[0])[0])]
save_cards('letter',c(letter('charlotte')));save_cards('office',c(office(ns=-.05,nw=-.04)));save_cards('ship',c(ship(0,0),-1.62));save_cards('end',c((man(),),-1.62))
def r(sc,spp,out,x,d,*e,rows=None):
    env=dict(os.environ)
    if rows:env.update(R0=str(rows[0]),R1=str(rows[1]))                    # only the strip of table where the keys lie
    subprocess.run(['./rt',sc,'1080','1920',str(spp),'buf/'+out+'.buf','.05',f'{x:.6f}',str(d),*e],check=True,stderr=subprocess.DEVNULL,env=env);print(out,round(time.time()-t),flush=True)
r('letter',49,'L1',-1.2,0,'nokey');r('office',49,'O0',-1.2,0,'nokey');r('ship',49,'N0',-1.2,0,'nokey')
r('letter',49,'LK',-1.2,0,rows=(1360,1600));r('office',49,'OK',-1.2,0,rows=(1360,1600));r('ship',49,'NK',-1.2,0,rows=(1320,1680))
r('letter',49,'L0',1.2,0,'nokey');r('end',49,'P1',1.2,0,'nokey')
for sc,p in (('letter','L'),('end','P')):
    for i in range(1,12):r(sc,25,f'{p}M{i:02d}',1.2*np.cos(np.pi*i/12),1,'nokey')

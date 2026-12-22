import numpy as np,time
from studio import *
S=49;t=time.time()
def go(sc,lx,cards,out,spp=S,direct=0,extra=()):
    save_cards(sc,cards);trace(sc,1080,spp,out,lx,direct=direct,extra=extra);print(out,round(time.time()-t),flush=True)
go('knew0',1.2,sisters((1,1,1),(0,0,0))[0],'buf/A.buf')
go('knew0',-1.2,sisters((0,0,0),(0,0,0))[0],'buf/B.buf')
go('knew',-1.2,sisters((0,0,0),(1,1,1))[0],'buf/C.buf')
go('troll',-1.2,trollcards()[0],'buf/T.buf')
go('end',-1.2,endcards((-1.2,2.35,9.6),dz=9)[0],'buf/D.buf',extra=('nokey',))
go('end',-1.2,endcards((-1.2,2.35,9.6))[0],'buf/E.buf')
for i in range(1,12):
    x=1.2*np.cos(np.pi*i/12);go('knew0',x,sisters((1,1,1),(0,0,0))[0],f'buf/M{i:02d}.buf',25,1)
print('done')

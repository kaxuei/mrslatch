"""Three continuous streets, shot with the original Night banner lighting and rain.
python stage.py brand/rows.py out/street.png 3240 1920 32 0 1 2
python brand/split_rows.py
"""
import os, sys, math
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[root,root+'/episodes',root+'/tests/looks',root+'/brand']
import numpy as np
import bpy
import banners as original
from stage import Stage, P, Actor, planks, stones, wet, N, Bits
from pixel import pal, slab, Skin
import cutouts, town, cars, street, props
import pilot_break as plane, late_funeral as funeral, open_wide as teeth
import ran_past as chase, dont_swipe as swipe, five_minutes as market
import floor_is_lava as floor, on_a_hook as fishing, driving_test as driving
from robbing_the_bank import Robber
from pilot_break import stand,F

titles=[("PILOT'S|ON HIS|BREAK","LATE FOR|MY OWN|FUNERAL","GETAWAY|DRIVING|TEST"),
        ("POLICE|RAN|PAST ME","SUITCASE|ON A|HOOK","OPEN|WIDE"),
        ("DON'T|SWIPE","PAY WITH|YOUR|MINUTES","THE FLOOR|IS|LAVA")]
blue=pal('071321','0c2034','173148','244460','3b5672')
gold=pal('48250d','986030','db973d','ffdd90')
red=pal('300e18','741a19','ac3325','eb7645')
green=pal('051c20','0d302f','133e3f','315955','729988')
def put(s,x,y,z,w,depth=.04,name='set',angle=0):
    o=slab(name,s,(x,y,z),depth,pixel=w/s.w)
    o.rotation_euler.y=math.radians(angle)
    return o
def bar(x,y,z,w,h,col=blue,angle=0):
    return put(planks(max(2,round(w*100)),round(h*100),col,36,3,wear=.12),x,y,z,w,angle=angle)
def light(x,y,z,power,color=(1,.60,.28),size=.13):
    from stage import lamp
    return lamp((x,y,z),None,size,power,color)
def ball(x,y,z,w,color='ffe7aa',glow=3):
    s=Skin(16,16,4)
    s.a=np.hypot(s.x-7.5,s.y-7.5)<7.8
    s.c[:]=pal(color)[0]
    s.glow[:]=glow
    put(s,x,y,z,w)
def eaves(x,w,seed):
    put(street.shingles(N(w),126,seed),x,.68,2.88,w).rotation_euler.x=-.62
    bar(x,.60,2.87,w,.11,original.GREY)
def window(x,y,z,w=.44):
    s=teeth.pane(48,84,seed=4)
    s.glow*=.32
    put(s,x,y,z,w)
    bar(x,y-.06,z-.06,w+.09,.07,original.GREY)
def house(x,w,c,seed=4):
    put(town.bricks(N(w),265,c,seed,22,10),x,1.36,0,w,.14)
    eaves(x,w+.09,seed)
    for d in [-.34,0,.34]:
        window(x+w*d,1.24,.73,w*.22)
    bar(x,1.18,.09,w,.13)
    for d in [-.47,.47]:bar(x+d*w,1.1,.02,.09,2.93,original.GREY)
def spark(self,at,tint,n=38,seed=3):
    self.scraps('sparks',n,pal(tint)[0].tolist(),at,(.09,.05,.05),((1.5,.45,1.4),(0,0,1.2)),glow=2,big=5,g=4,seed=seed)(.23)

class Row(Stage):
    pitch=P*.62  # same pitch for the close-up cast and the actors on the street
    colors,mood=street.NIGHT,(1.35,1.2,.43)
    air=(.036,.067,.14)
    def more(self):
        self.cast={}
        for tag,m,k,p in self.roles:
            make,poses=m.CASTING[k]
            prefix='drive' if m is driving else m.FILM
            self.cast[tag]=cutouts.sprites(prefix+'_cover_'+k,make,{p:poses[p]},self.pitch,far=False)
    def person(self,k,x,z=0,y=0,size=1,left=False,roll=0):
        return Actor(self,k,self.cast[k],size,pixel=self.pitch).show(next(iter(self.cast[k])),x,z,y,left=left,roll=roll)
    def build(self):
        self.s.cycles.transparent_max_bounces=24
        g=wet(slab('ground',original.turf(N(12.4),N(6.2)),(0,-4.1,-.02),.02,pixel=P,tile=.004))
        g.rotation_euler.x=-math.pi/2
        sky=Skin(700,340,6)
        sky.tone(np.clip(.15+sky.y/500+(sky.blotch(30,5)-.5)*.39,0,1),pal('070d26','132349','234573','5475a4'),.52)
        sky.glow[:]=.60
        put(sky,0,6,-.3,18)
        moon=Skin(110,110,2)
        moon.a=np.hypot(moon.x-54.5,moon.y-54.5)<54
        moon.tone(.64+.35*moon.blotch(15,7),pal('af997d','ecddb4','fff6df'),.35)
        moon.glow[:]=.94
        put(moon,(-3.1,.98,-2.9)[self.row],4.3,4.01,1.25)
        self.rain([-2.0,-.93,.1,1.5],(-5.4,10.1),n=470)
        for i in range(4):
            L=2.42
            a=-4.84+i*L
            put(props.cable(N(L),N(.5),26,i),a+L/2,-.19,3.22,L,.006)
            for k in range(6):
                u=(k+.5)/6
                z=3.57-26*P*(1-(2*u-1)**2)
                bar(a+L*u,-.19,z+.04,.025,.055)
                ball(a+L*u,-.22,z-.02,.085,['ffce85','ffe1b0','ffb34c'][k%3],8)
        self.lamp('moon',(-4,-5,6),(0,0,.7),1.9,250,(.48,.65,1))
        for i,x in enumerate((-2.93,0,2.93)):
            rows=titles[self.row][i].split('|')
            size=30 if len(rows)==3 else 38
            s=town.board(rows,pal('ffecbe')[0],(green[:3],blue[:3],original.WOOD[:3])[(i+self.row)%3],gold[-1],w=190,size=size)
            s.c[(s.glow>.1)&(s.y>s.h-5-size)]=pal('ffb941')[0]
            put(s,x,-.19,1.99,2.27,.08)
            top=1.99+s.h*2.27/s.w
            for d in [-.68,.68]:
                q=Skin(20,10,2)
                q.tone(np.clip(.8-abs(q.x-9.5)/15,0,1),original.STEEL,.3)
                q.a=abs(q.x-9.5)<3+q.y
                q.c[q.y>7],q.glow[q.y>7]=pal('ffe2a8')[0],6
                put(q,x+d,-.34,top+.02,.24,.08)
                bar(x+d,.02,top-.18,.034,.28)
            self.lamp(('sign',i),(x,-.79,top+.11),(x,-.19,2.45),.30,3,(1,.84,.60))
            light(x,-.75,3.35,7)
            self.lamp(('key',i),(x-.62,-2.35,2.32),(x,0,.89),.63,41,(1,.91,.80),True)
            self.lamp(('rim',i),(x+.86,.51,1.78),(x,0,1),.36,39,(.47,.76,1),True)
        self.display()
        for x in (-1.51,1.51):
            put(market.ivy(.9,96,232),x,.57,.02,.67)
    def still(self,t):
        self.look((0,-10.5,1.64),(0,0,1.64),36*10.5/(2.9*16/9),11,focus=10.22)
        self.weather(1.3+self.row)
        p=self.sky['at']
        z=1.64+(p[:,2]-1.64)*10.5/(10.5+p[:,1])
        p[(z>1.94)&(z<3.18),2]=-9

class Test(Row):
    row=0
    roles=[('pilot',plane,'pilot','break_press'),('panicked',plane,'you','glass_ah'),('you',funeral,'you','flee2'),('vicar',funeral,'vicar','late_ah'),('gran',funeral,'gran','turn'),('driver',driving,'learner','f_look'),('exam',driving,'examiner','watch')]
    def more(self):
        super().more()
        self.photo=cutouts.sprites('late_funeral_photo',lambda:Robber(name='photo',lower=False),{'p':(stand(1,yaw=8,tilt=7,nod=-4),F('happy','grin'))},.0072,far=False)['p']
    def display(self):
        put(original.tail(),-4.6,2.4,2.6,1.47)
        panic=self.cast['panicked']['glass_ah']
        panic.a[panic.y>panic.h*.38]=False
        panic.glow[:]=.31
        put(panic,-2.60,.91,.29,1.67)
        put(plane.hull(),-4.67,.72,.27,6.2,.18)
        put(plane.foil(200,26),-3.41,-.35,.46,3.37,.42)
        bar(-3.53,-.34,.53,2.91,.12,original.GREY)
        self.person('pilot',-2.92,.11,-.5,1.23)
        bar(-3.53,-.59,.12,.046,.54,gold)
        put(plane.card_break(),-3.48,-.66,.14,.69,angle=-7)
        light(-3.57,-1.12,.57,6)
        light(-2.68,-1.35,1.42,2,(1,.81,.61))
        light(-3.9,-.6,1.7,10,(.53,.78,1))
        light(-2.11,-.62,.50,2)
        put(funeral.front(410,525),0,1.65,0,3.94,.32)
        put(funeral.clock(5),0,.74,3.25,.71)
        door=teeth.front_door('723121','',w=76,h=132)
        put(door,0,1.94,-.02,1.46)
        light(-.58,-.87,1.20,2)
        for x in [-1.32,1.32]:
            put(town.column(182),x,.76,.01,.36,.34)
        light(-.34,.61,1.21,20)
        self.person('vicar',-.86,0,.26,1.01)
        self.person('gran',.21,0,.37,.94)
        portrait=funeral.portrait(self.photo)
        portrait.glow[:]=.21
        put(portrait,-.39,-.12,.46,.84)
        put(funeral.wreath(),-.83,-.52,.03,.74)
        self.person('you',.74,.06,-.58,1.06)
        grave=funeral.grave(['YOU'])
        grave.glow[:]=.12
        put(grave,.06,-.63,.0,.5)
        house(3.44,3.64,red)
        put(town.pediment(280,83),3.32,.55,2.94,3.45)
        put(driving.swag(),1.94,-.64,.08,.47,angle=-14)
        light(2.91,-1.28,1.34,7,(1,.89,.70))
        light(2.06,-1.26,.51,8)
        light(3.86,-.96,.75,9,(.56,.79,1))
        for tag,x in [('driver',3.11),('exam',2.56)]:
            s=self.cast[tag][next(iter(self.cast[tag]))]
            s.a[s.y>s.h*.60]=False
            s.glow[:]=.28
            put(s,x,.0,.015,1.80)
        put(driving.failed(4),2.01,-.69,1.22,.60,angle=-15)
        put(cars.body(),2.89,-.23,.12,2.67)
        for d in (-.81,.81):
            put(cars.wheel(),2.89+d,-.29,.10,.47)
        put(cars.learner(),2.81,-.26,1.31,.49,angle=7)
        for x,c in [(1.74,(.95,.06,.02)),(3.96,(.06,.24,1))]:
            light(x,.28,1.66,44,c)
        spark(self,(3.68,-.46,.08),'acd8fb')
        self.scraps('money',26,[.58,.77,.55],(1.65,-.60,.85),(.26,.15,.44),((.62,.35,.55),(-.46,0,.25)),.16,12)(.31)
class Catch(Row):
    row=1
    roles=[('cop',chase,'cop','run2'),('second',chase,'cop2','fear6'),('you',fishing,'you','hang0'),('man',fishing,'man','touch_ah'),('me',teeth,'me','thrust'),('runner',teeth,'me','runb3')]
    def display(self):
        house(-3.54,3.73,blue)
        tower=chase.Tower(self)
        tower.at(0,0,6.35,lean=11,feet=((-3.1,0),(3.4,1.1)),hands=((-3,8),(3.4,10)),eyes=2,say=.5)
        anchor=tower._empty('running',None)
        for obj in [tower.root,*tower.all()]:
            if obj.parent is None:obj.parent=anchor
        anchor.scale=(.120,)*3
        anchor.location=(-2.45,.03,.02)
        light(-2.33,-.87,1.63,6,(1,.71,.36))
        self.person('second',-4.05,.1,.12,.8)
        self.person('cop',-3.37,.05,-.38,1.04)
        spark(self,(-2.85,-.21,.1),'b5deff')
        put(original.pane(N(3.27),N(3),81,original.STEEL,22),0,.8,0,3.27)
        put(original.apron(300,176,8),0,2.4,-.42,6.7)
        bar(0,.66,2.93,3.4,.19,original.STEEL)
        put(original.tail(),-.84,2.8,2.49,1.35)
        self.person('man',-.79,0,.03,1.03)
        light(-.76,-.85,1.32,2,(.75,.85,1))
        self.person('you',.32,.18,-.43,.66)
        case=fishing.red_case()
        case.size=.61
        case.at(.32-.072*case.size,.18+fishing.UPZ*.66+case.size*fishing.FOOT-.045,0,3.,.18,y=-.05)
        case.line.o.location.y=.13
        light(.7,-1.04,1.44,4,(1,.82,.61))
        self.scraps('money',18,[.53,.78,.61],(.79,-.56,1.06),(.2,.02,.38),((.41,.2,.22),(.51,0,-.23)),.2,10)(.24)
        put(town.bricks(350,338,red),3.45,1.69,0,4.04)
        for j,x in enumerate([1.99,3.18,4.34]):
            put(teeth.tooth(110,200,seed=j+6),x,1,0,1.17,.32)
            put(teeth.front_door('ae351c',str(8+j)),x,.87,.02,.40)
            for d in (-.22,.22):
                put(teeth.pane(),x+d,.85,1,.31)
            put(teeth.tooth(96,110,seed=j+13,up=True),x,.74,3.02,1.38)
        self.person('me',2.75,.19,-.40,.66)
        left,right=[teeth.hand(teeth.ME['thrust'][0],side) for side in ('L','R')]
        lx,lz=2.75+left[0]*.66,.19+left[1]*.66
        rx,rz=2.75+right[0]*.66,.19+right[1]*.66
        put(teeth.floss(1.9),lx,-.01,lz-.06,.165,angle=-27)
        light(2.6,-1.18,.90,3,(1,.82,.55))
        self.person('runner',2.01,0,-.22,.43)
        put(teeth.brolly(True),rx,-.49,rz,.74,angle=49)
        tx,tz=rx+.55,rz+.48
        drill=teeth.bit()
        drill.a[drill.y<128]=False
        put(drill,tx,-.01,tz,.26,angle=23)
        spark(self,(tx,-.09,tz),'ffb33b',29)
        light(tx,-.78,tz,2)
        light(2.22,.48,.61,10)
        put(teeth.mug(),3.86,-.14,0,.44)
        for d in [-.13,.02,.11]:bar(3.86+d,-.07,.21,.024,.38,original.GREY,angle=d*120)
        light(3.73,-1.21,.55,6)
        light(-3.57,-1.29,1.2,4,(.75,.86,1))
class Rule(Row):
    row=2
    roles=[('you',swipe,'you','shout_ah'),('cop',chase,'cop','run3'),('kid',floor,'kid','grin'),('jump',floor,'you','leap'),('buyer',market,'you','take'),('baker',market,'baker','till')]
    def display(self):
        house(-3.48,3.61,green,3)
        put(swipe.void(155,269),-4.10,.61,0,1.68)
        self.person('cop',-4.04,0,.43,.77)
        self.person('you',-3.19,.02,-.48,1.07)
        finger=swipe.thumb()
        finger.c*=.82
        put(finger,-1.03,-4.82,.04,.64,angle=-19)
        light(-3.6,-1.47,1.26,7,(.60,.86,1))
        self.scraps('dust',46,[.54,.82,.88],(-3.94,-.55,.42),(.22,.26,.47),((.52,.25,.45),(-.2,0,1.3)),.45,7)(.35)
        put(town.bricks(285,300,red,2),0,1.55,0,3.43)
        eaves(0,3.37,7)
        for z in [.72,1.28]:
            bar(0,1.1,z,3.21,.08,gold)
            for j in range(9):
                put(market.jar(j,'',.35+.06*j),.34*(j-4),1.06,z+.08,.21)
        for x,k in [(-1.27,0),(1.25,2)]:
            bar(x,.40,1.63,.025,1.29)
            put(market.lampion(k),x,.32,1.42,.28)
            light(x,.08,1.43,2)
        self.person('buyer',-.65,.01,.02,1.05)
        self.person('baker',.64,.01,.28,1.02)
        put(funeral.price(['1 MIN']),.90,-.65,.36,.47,angle=6)
        put(market.booth('bread'),.43,-.31,.02,1.92,.24)
        glass=market.jar(0,'YOU',.56)
        glass.glow*=.23
        put(glass,.03,-.52,.63,.37)
        ball(-.02,-.58,1.18,.075,'ffcc37',6)
        ball(-.02,-.58,1.25,.038,'ffcf37',3)
        light(-.67,-1.45,1.6,2,(1,.88,.69))
        light(-.02,-.78,1.14,3,(1,.64,.20))
        put(funeral.clock(5),0,.74,3.03,.81)
        bus=floor.bus()
        bus.c[(bus.y>N(1.52))&(bus.y<N(1.86))]=pal('395761')[0]
        bus.c*=.81
        put(bus,3.82,1.15,.03,4.35)
        eaves(3.57,3.97,9)
        put(floor.lava(250,512),3.26,-4.5,.005,3.50).rotation_euler.x=-math.pi/2
        for x,z in [(2.03,.48),(3.19,.13),(3.96,.30)]:
            put(town.bricks(72,round(z*100),blue),x,-.05,.01,.72,.47)
            bar(x,-.27,z,.74,.07,original.GREY)
        self.person('kid',2.10,.54,-.18,1.00,True)
        self.person('jump',3.13,.34,-.30,.99)
        for x in [2.43,3.61]:
            light(x,-.81,.25,10,(1,.22,.032))
            spark(self,(x,-.38,.13),'ff8925',32)
        put(floor.mug(),3.62,-.53,.88,.33,angle=32)
        self.scraps('coffee',19,[.53,.20,.05],(3.72,-.47,1.15),(.045,.024,.04),((.42,.05,.58),(.56,.08,.85)),.2,5)(.21)
        light(3.71,-1.4,1.6,6,(1,.76,.49))

SHOTS=[(0,1,Test,"still"),(1,2,Catch,"still"),(2,3,Rule,"still")]

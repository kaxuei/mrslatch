"""Bad Coat Day profile rows. Run with stage.py, width:height 27:16, times 0 1 2."""
import os, sys, math
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[root,root+'/episodes']
from stage import Stage, P, Actor, planks, stones
from pixel import pal, slab, Skin
import cutouts, town, cars
import pilot_break as plane, late_funeral as funeral, open_wide as teeth
import ran_past as chase, dont_swipe as swipe, five_minutes as market
import floor_is_lava as floor, on_a_hook as fishing, wrong_suitcase as bag
from robbing_the_bank import Robber
from pilot_break import stand,F

titles=[("PILOT ON|BREAK","LATE FOR|MY FUNERAL","GETAWAY|DRIVING TEST"),
        ("POLICE RAN|PAST ME","SUITCASE|ON A HOOK","OPEN|WIDE"),
        ("DON'T|SWIPE","PAY WITH|MINUTES","FLOOR IS|LAVA")]
blue=pal('071321','0c2034','173148','244460','3b5672')
gold=pal('48250d','986030','db973d','ffdd90')
def put(s,x,y,z,w,depth=.04,name='set'):
    return slab(name,s,(x,y,z),depth,pixel=w/s.w)
def bar(x,y,z,w,h,col=blue):
    return put(planks(round(w*100),round(h*100),col,36,3),x,y,z,w)

class Row(Stage):
    def more(self):
        self.cast={}
        for m,k,p in self.roles:
            make,poses=m.CASTING[k]
            self.cast[k]=cutouts.sprites(m.FILM+'_'+k,make,{p:poses[p]},P)
    def person(self,k,x,z=0,y=0,size=1,left=False):
        return Actor(self,k,self.cast[k],size,pixel=P).show(next(iter(self.cast[k])),x,z,y,left=left)
    def build(self):
        ground=stones(900,550,blue,16,21,.12)
        ground.rough[:]=.19
        put(ground,0,-5,-.04,12).rotation_euler.x=-math.pi/2
        put(town.bricks(920,450,blue,15,20,9),0,1.65,-.1,12)
        for j in range(-6,7):
            x=j*.90
            window=teeth.pane(52,108,lit=j%3!=0,seed=j+7)
            window.glow*=.10
            window.c*=.48
            if self.row==1 and j==-4: window.glow*=2.5
            put(window,x,1.54,.54,.61)
            bar(x,1.45,.48,.72,.07)
        for z in (.12,1.99,3.52,3.64):
            bar(0,1.36,z,11,.08)
        for j in (-1,1):
            x=j*1.50
            bar(x,.65,0,.085,4.6)
            for z in (.04,.19,1.91,2.36,3.54):
                bar(x,.59,z,.16,.08,gold)
            lamp=market.lampion(1)
            lamp.glow*=.13
            put(lamp,x,.48,1.98,.32)
            self.lamp(('bulb',j),(x,.17,2.14),None,.12,4,(1,.55,.2))
        for i,x in enumerate((-2.9,0,2.9)):
            for dx in (-.82,.82):
                bar(x+dx,-.06,2.23,.045,2.3,gold)
            a,b=titles[self.row][i].split('|')
            board=town.board([a,b],pal('fff2dc')[0],(pal('051c20','0d302f','133e3f'),blue[:3],pal('240f10','351714','48231d'))[i],gold[-1],w=202,size=27)
            q=(board.y>board.h//2)&(board.glow>.1)
            board.c[q]=pal('ff9010')[0]
            board.glow[board.glow>.1]=.34
            put(board,x,-.22,2.14,2.46,.09)
            self.lamp(('sign',i),(x,-.95,3.2),(x,-.22,2.48),.52,2,(1,.88,.72))
            self.lamp(('shop',i),(x-.6,-2.3,2.2),(x,0,.92),1.2,43,(1,.85,.69))
            self.lamp(('rim',i),(x+.65,.94,1.7),(x,0,1),.64,35,(.48,.71,1))
        self.lamp('faces',(0,-4,2.4),(0,0,.94),4,145,(.88,.92,1))
        self.display()
    def still(self,t):
        self.look((0,-13,1.58),(0,0,1.58),36*13/(2.9*16/9),12,focus=13)

class Test(Row):
    row=0
    roles=[(plane,'pilot','break_press'),(chase,'you','oh')]
    def more(self):
        super().more()
        self.photo=cutouts.sprites('late_funeral_photo',lambda:Robber(name='photo',lower=False),{'p':(stand(1,yaw=8,tilt=7,nod=-4),F('happy','grin'))},.0072,far=False)['p']
    def display(self):
        put(plane.hull(),-4.14,.58,.43,4.96)
        put(plane.foil(192,18),-3.18,-.19,.49,2.65,.22)
        self.person('pilot',-2.85,.09,-.28,1.12)
        put(funeral.portrait(self.photo),.24,0,.37,1.21)
        put(funeral.wreath(),-.68,-.25,.08,1.02)
        put(funeral.grave(['YOU'],w=66,h=70),.84,-.37,0,.72)
        driver=self.cast['you']['oh']
        driver.a[driver.y > driver.h*.55]=False
        put(driver,2.84,.18,-.23,driver.w*P*.84)
        put(cars.body(),2.9,-.08,0,2.61)
        for d in (-.795,.795):
            put(cars.wheel(),2.9+d,-.18,0,.43)
        put(cars.learner(),2.66,-.12,1.14,.60)
class Catch(Row):
    row=1
    roles=[(chase,'cop','run2'),(chase,'you','high'),(swipe,'doc','offer')]
    def display(self):
        put(chase.torso(),-2.52,.50,.07,1.24)
        put(funeral.clock(5),-2.52,.30,1.0,1.02)
        self.person('cop',-3.28,0,-.32,1.02)
        bar(.39,.05,1.82,.03,1.1,gold)
        put(fishing.hook(),.45,-.24,1.35,.32)
        put(bag.case(1),.50,-.1,.38,.74)
        self.person('you',-.50,0,-.27,.90)
        self.person('doc',3.32,0,.02,1.06,True)
        for x,w in ((2.03,.75),(2.69,.57),(3.87,.55)):
            put(teeth.tooth(80,115),x,-.38,.02,w)
            put(teeth.front_door('ae351c','9'),x,-.47,.04,w*.33)
            put(teeth.pane(),x,-.49,.78*w,w*.33)
class Rule(Row):
    row=2
    roles=[(swipe,'you','shout_ah'),(swipe,'baker','show'),(swipe,'kid','tada')]
    def display(self):
        self.person('you',-3.35,0,-.1,1.04)
        finger=swipe.thumb()
        finger.c*=.58
        put(finger,-2.42,.17,.47,.86).rotation_euler.y=.11
        self.person('baker',-.54,0,.15,.97)
        bar(.51,-.25,0,1.47,.58)
        bar(.51,-.33,.56,1.56,.09,gold)
        glass=market.jar(0,'YOU',.66)
        glass.glow*=.28
        put(glass,.54,-.38,.65,.64)
        put(floor.lava(246,480),3.15,-5.1,.02,3.1).rotation_euler.x=-math.pi/2
        self.lamp('hot',(3,-.65,.26),None,.35,12,(1,.22,.03))
        for x,z in ((2.17,.28),(2.96,.55),(3.77,.22)):
            bar(x,0,.02,.6,z,gold)
            bar(x,-.1,z,.69,.085)
        self.person('kid',2.96,.60,-.18,1.02)
SHOTS=[(0,1,Test,'still'),(1,2,Catch,'still'),(2,3,Rule,'still')]

"""Fabric arena, shielded umbilical, flexible PCB tails and moving assemblies."""
import numpy as np
from math import pi,cos,sin
import trimesh as tm
from scipy.interpolate import CubicSpline
import daylight as g
from daylight import T, draw, solid, transform, ease, mix, rod, circle, arrow
import relay_motion as m
from relay_motion import Z,lights,hits
from lead import BraidedLead
def gyro_section(t,F):
    paper=(.99,.98,.93)
    yellow=(1.,.655,.007)
    red=(.95,.205,.045)
    # Generic vibrating-mass gyro schematic, raised from the chip package.
    q=ease(t,7.9,8.96)*(1-ease(t,10.39,11.1))
    if q>.001:
        core=F@T([0,0,.0018+.0035*q])@np.diag([q,q,q,1])
        def pad(pos,size,color):
            draw('box',core@T(np.array(pos)*.001)@np.diag([*np.multiply(size,.001),1]),2,color)
        def point(x,y):
            return transform(core,np.array([x,y,.31])*.001)
        pad([0,0,0],[6.8,4.2,.27],(.22,.25,.22))
        for sign in [-1,1]:
            x=sign*(1.41+.24*sin(14*t))
            y=sign*.16*cos(14*t)
            pad([x,y,.26],[1.53,1.74,.19],(.97,.68,.28))
            for j in range(6):
                pad([x+(j-2.5)*.21,y,.37],[.09,1.22,.045],(.69,.37,.085))
            for side in [-1,1]:
                coords=[point(x,y+.84*side)]
                for j in range(8):
                    coords.append(point(x+.35*(-1)**j,y+(1+j*.095)*side))
                coords.append(point(x,1.99*side))
                for a,b in zip(coords,coords[1:]):rod(a,b,.000036,(.99,.82,.42),True)
            for j in range(9):
                pad([2.81*sign,(j-4)*.25,.24],[.76,.11,.12],paper)
                pad([x+sign*.81,y+(j-4)*.25+.12,.26],[.47,.08,.13],yellow)
            arrow(point(x-.47*sign,.08)+Z*.00023,point(x+.47*sign,.08)+Z*.00023,.00006,red)



g.load_model('KiteRelay')
g.load_model('SwiftGuide')
g.main['studio'].value=1.
red=(.99,.27,.042)
green=(.10,.99,.74)
gold=(1.,.79,.18)
white=(1.,.986,.91)
graphite=(.172,.156,.145)
violet=(.85,.65,1.)
palette=[gold,green,violet]
loom=BraidedLead()

def lit(t,i):
    if i>=len(hits):return 0.
    start=[.38,.38,75.71,82.31,84.38][i]
    return ease(t,start,start+.15)*(1-ease(t,hits[i]-.025,hits[i]+.045))

# A shallow white diffuser and narrow taped flange, as seen from trackside.
def molded():
    entries=[]
    for r,z,h,col in [(.138,.002,.003,(.155,.192,.246)),(.132,.004,.0026,(.91,.91,.87)),
                      (.127,.0058,.002,(.95,.95,.94)),(.119,.007,.002,(.80,.796,.73))]:
        entries.append((tm.creation.cylinder(r,h,sections=96).apply_translation([0,0,z]),col))
    for i in range(6):
        a=i*pi/3
        entries.append((tm.creation.cylinder(.0025,.002,sections=8).apply_translation([.124*cos(a),.124*sin(a),.007]),(.36,.39,.38)))
    for i in range(3):
        a=i*2*pi/3
        for radius,z,c in [(.0073,.016,(.921,.9,.84)),(.0043,.0169,(.25,.24,.2))]:
            entries.append((tm.creation.cylinder(radius,.001,sections=18).apply_translation([.031*cos(a),.031*sin(a),z]),c))
    g.mesh('flange',entries)
molded()

def arena(t):
    for j in range(2):
        i=j if t<=hits[1]+.08 else (int(np.searchsorted(hits+.05,t)) if j==0 else 5)
        g.main['beacon'+str(j)].value=(*lights[i,:2],lit(t,i))
    draw('box',T([0,0,-.05])@np.diag([45,45,.1,1]),6)
    for i in [-1,1]:
        for j in range(-3,3):
            for rot in range(2):
                f=T(r=(0,0,rot*pi/2))@T([3.13*i,j+.5,0])
                draw('box',f@T([0,0,.21])@np.diag([.047,.994,.42,1]),8,(.125,.195,.344))
                draw('box',f@T([0,0,.424])@np.diag([.048,.994,.011,1]),2,(.36,.46,.60))
                draw('box',f@T([0,.489,.19])@np.diag([.06,.014,.38,1]),2,(.243,.33,.441))
                draw('box',f@T([0,.49,.012])@np.diag([.21,.067,.022,1]),2,(.2,.27,.326))
        for j in range(-5,6):
            solid('box',[j*1.07,i*5.25,1.77],[.1,.2,3.57],(.95,.85,.68))
            solid('box',[i*5.25,j*1.07,1.77],[.2,.1,3.57],(.95,.85,.68))
        for rot in range(2):
            f=T(r=(0,0,rot*pi/2))@T([5.41*i,0,1.67])
            draw('box',f@np.diag([.19,12.0,3.91,1]),2,(.92,.88,.78))
            for j in range(-3,4):
                draw('box',f@T([-.22*i,1.39*j,-.29])@np.diag([.03,1.32,.89,1]),8,
                     [(.75,.205,.115),(.94,.73,.33),(.208,.465,.39)][j%3])
    for i,p in enumerate(lights):
        draw('flange',T(p))
        x=lit(t,i)
        draw('disk',T(p+.0117*Z)@np.diag([.116,.116,.0078,1]),7,(x,0,0))
        if x>0:
            circle(p+.009*Z,.138, mix((.81,.83,.84),gold,x))
            if t<3.0 or 60.5<t<88:
                h=(.5+.5*sin(t*5.1+i))**2*x
                circle(p+.004*Z,.152+.022*h,mix((.28,.43,.68),gold,x*(.58+.42*h)))
        if i<len(hits) and 0<t-hits[i]<.48:
            age=ease(t,hits[i],hits[i]+.48)
            circle(p+.006*Z,.14+.158*age,mix(white,(.24,.39,.64),age))

def lead(t,C,D):
    loom.line=m.cables(C,D,loom.u)
    loom.sleeve(t)
    # Motion along the actual tether is reserved for power and UART transfers.
    if 4.31<t<6.87 or 58.37<t<61.44:
        power=t<8
        q=ease(t,4.34,4.72)*(1-ease(t,6.22,6.84)) if power else ease(t,58.38,58.8)*(1-ease(t,61.05,61.44))
        for i in range(2 if power else 1):
            a=(t*.87+.5*i)%1 if power else ease(t,58.52,60.85)
            u=a if power else 1-a
            for k in range(5):
                b=np.clip(u+(-1 if power else 1)*k*.017,0,1)
                e=np.clip(b+(-1 if power else 1)*.017,0,1)
                rod(loom.point(e),loom.point(b),(.010-.0013*k)*q,gold if power else red)
            if not power:
                a=ease(t,59.43,61.18)
                rod(loom.point(max(0,a-.048)),loom.point(a),.0065*q,green)
    tug=ease(t,5.74,6.14)*(1-ease(t,6.59,7.35))
    if tug:
        p=loom.point(1)
        arrow(p,mix(p,loom.point(.83),tug),.004*tug,gold)
    if 70.88<t<74.26:
        f=ease(t,70.88,71.25)*(1-ease(t,73.92,74.26))
        for j in (0.,.5):
            u=((t-70.88)*.96+j)%1.
            length=.066*min(1.,u*10.,(1-u)*10.)
            rod(loom.point(u),loom.point(u-length),.007*f,green)

class Ribbon:
    """Deform a striped flat flex along its centre line, with copper traces."""
    def __init__(self,name,width):
        self.name=name
        self.width=width
        self.u=np.linspace(0,1,29)
        self.cols=np.array([-.50,-.46,-.36,-.33,-.23,-.20,-.10,-.07,.07,.10,.20,.23,.33,.36,.46,.50])
        w=len(self.cols)
        self.indices=np.array([[j+i*w+k for k in (0,1,w,1,w+1,w)]
            for i in range(len(self.u)-1) for j in range(w-1)]).ravel()
        self.buffer=g.ctx.buffer(reserve=len(self.indices)*36,dynamic=True)
        g.geo[name]=(g.ctx.vertex_array(g.shadow,[(self.buffer,'3f 24x','p')]),
                     g.ctx.simple_vertex_array(g.main,self.buffer,'p','n','c'))
        self.color=np.array([(.86,.36,.047) if j in [0,w-1] else
                              (1.,.686,.141) if j%2 else (.993,.576,.085) for j in range(w)])
    def render(self,D,points,side):
        points=np.array(points)*.001
        k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        self.path=CubicSpline(k/k[-1],points)(self.u)
        n=np.cross(np.gradient(self.path,axis=0),side)
        n/=np.maximum(1e-10,np.linalg.norm(n,axis=1))[:,None]
        v=self.path[:,None,:]+self.cols[None,:,None]*np.array(side)*self.width*.001
        a=np.concatenate([v,np.broadcast_to(n[:,None],v.shape),np.broadcast_to(self.color,v.shape)],axis=2)
        self.buffer.write(a.reshape(-1,9)[self.indices].astype('f').tobytes())
        draw(self.name,D)
        return self.path

ribbons=[Ribbon('flexwire'+str(i),w) for i,w in enumerate([4.7,11.7,11.7,11.4,6.22])]

def assembly(t,D,spin_time=None):
    # First reveal the IMU between the decks, then open the underside.
    up=ease(t,7.22,8.74)*(1-ease(t,14.34,16.22))
    low=ease(t,28.43,30.77)*(1-ease(t,33.6,35.36))
    cover=52*up+12*low
    ctrl=79*up+31*low
    lift=12.0*ease(t,8.34,9.38)*(1-ease(t,14.23,15.61))
    drop=39*low
    move=lambda x,y,z:D@T(np.array([x,y,z])*.001)
    draw('KiteRelay',D)
    draw('prop',D,spin=49*(t if spin_time is None else spin_time)+.83)
    draw('roof',move(0,0,cover))
    draw('fc',move(0,0,ctrl))
    F=move(0,0,lift)
    draw('imu',F)
    I=move(0,0,lift+3.7)
    gyro_section(np.interp(t,[0,9.20,10.34,11.26,12.04,89.4],[0,7.9,8.96,10.39,11.1,60]),I)
    ribbons[0].render(D,[(0,-4,3.92+lift),(0,-15,5.2+lift),(0,-27,9+.66*lift),
                  (0,-30,22+ctrl*.33),(0,-29,40+ctrl),(0,-21,41.4+ctrl)],(1,0,0))
    dual=move(-11*low,0,-drop)
    draw('dual',dual)
    locs=[]
    for j,(s,tag) in enumerate([(1,'front'),(0,'center'),(-1,'rear')]):
        x,y,z=(18*low,0,-68*low) if s==0 else (0,34*s*low,-47*low)
        M=move(x,y,z)
        draw(tag,M)
        angle=s*.764
        a=np.array([0,58*s+17.25*sin(angle),(-12 if s else -20)-17.25*cos(angle)])
        locs.append(transform(M,a*.001))
        if s:
            ribbons[1 if s==1 else 2].render(D,
                [(-3-11*low,22*s,-10.8-drop),(-4-9*low,s*(30+5*low),-12-drop),
                 (-2-2*low,s*(40+14*low),-22-49*low),(0,s*(47+30*low),-17+z),
                 (0,53*s+y,-13+z)],(1,0,0))
    # Centre FPC bypasses the dual-processor board. SPI has a single trunk.
    ribbons[3].render(D,[(18*low,4,-18-68*low),(11+18*low,8,-16-61*low),
            (24+16*low,14,-13-38*low),(29+9*low,19,7),(26+8*low,24,35+ctrl),
            (10,21,41.5+ctrl)],(0,1,0))
    ribbons[4].render(D,[(-19-11*low,0,-11-drop),(-27-11*low,0,-11-drop),
                 (-30-10*low,0,7-.5*drop),(-31-6*low,0,30+ctrl),
                 (-25,0,42+ctrl),(-18,0,43+ctrl)],(0,1,0))
    return dict(imu=I,fc=transform(move(0,0,ctrl),[-.002,.002,.042]),
                sensors=np.array([transform(dual,[-.004,.009*s,-.0114]) for s in (1,-1)]),
                board=transform(dual,[-.006,0,-.010]),
                lenses=np.array(locs),spi=transform(D,ribbons[4].path[14]),
                main=transform(D,ribbons[3].path[13]))

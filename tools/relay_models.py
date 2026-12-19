"""Competition assembly. All mesh dimensions are mm, in installed coordinates."""
from studio_models import (part, add, box, cyl, ring, save, rod, rounded, panel, propeller, fastener, graphite,
                           cream, oxide, brass, titanium, rubber, jade, silver, copper, pi, cos, sin, tm)

carbon='353637'
gold='e7a952'
mask='186251'
pad='ede7d4'
mica='262923'
fpc='f29c23'
crimson='d74230'
def post(a,b,w,color,tag='body'):
    add(tm.creation.cylinder(radius=w,segment=[a,b],sections=16),(0,0,0),color,tag=tag)
def qfp(x,y,z,w,n,sign,tag):
    box((x,y,z+sign*.61),(w,w,1.25),mica,tag=tag)
    box((x,y,z+sign*1.25),(w*.84,w*.84,.04),'3d413f',tag=tag)
    cyl((x-w*.31,y+w*.31,z+sign*1.29),w*.039,.05,cream,tag=tag)
    for side in (-1,1):
        for i in range(n):
            u=w*.88*((i+.5)/n-.5)
            a=side*(w*.5+.43)
            box((x+u,y+a,z+sign*.28),(w*.47/n,1.08,.45),titanium,tag=tag)
            box((x+a,y+u,z+sign*.28),(1.08,w*.47/n,.45),titanium,tag=tag)
    for i in range(3):
        box((x,y+(i-1)*w*.1,z+sign*1.30),(w*(.37-.04*i),.16,.022),'888a7e',tag=tag)

def connector(x,y,z,w,tag,angle=0):
    for u,v,h,s,c in [(0,0,0,(w,3.65,1.65),pad),(0,1.4,.38,(w*.96,1,1.15),carbon)]:
        box((x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z+h),s,c,(0,0,angle),tag)
    for i in range(15):
        u=w*.86*(i-7)/15
        v=-1.95
        box((x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z),(.32,1,.8),brass,(0,0,angle),tag)

def fuselage():
    add(part('国赛飞机底板'),(0,0,0),carbon)
    add(part('国赛飞机顶板'),(0,0,34),graphite,tag='roof')
    for s in [-1,1]:
        for t in [-1,1]:
            x,y=s*60,t*60
            for z,c,tag in [(1.5,cream,'body'),(33.5,cream,'roof')]:
                ring((x,y,z),50.7,2.8,2.4,c,tag=tag)
                ring((x,y,z-.9),50.8,.84,.8,oxide,tag=tag)
            for i in range(6):
                b=pi*i/3+.3
                u,v=x+49*cos(b),y+49*sin(b)
                cyl((u,v,17),1.54,32,titanium)
                for z in (3.1,31):
                    cyl((u,v,z),2.1,3,graphite)
                fastener(u,v,35.45,1.8,'roof')
            for i in range(3):
                b=i*2*pi/3
                rod((x,y,1),(x+49*cos(b),y+49*sin(b),1),2.4,graphite)
            cyl((x,y,8.75),11.8,15,rubber)
            for z in [7,11,15]:
                ring((x,y,z),12.2,1,1.65,copper)
            for i in range(7):
                a=2*pi*i/7
                box((x+11.55*sin(a),y+11.55*cos(a),12),(3.,2.,8.1),graphite,(0,0,-a))
            propeller(x,y,20,46.3,'prop','adcf36' if t==1 else 'e65e29',3)
            cyl((x,y,20),7.8,6,graphite)
            cyl((x,y,24),4,3,brass,n=6)
            # Each corner has ONE carbon landing strut and a separate optical head.
            u,v=x+s*13,y+t*12
            cyl((u,v,-2.5),3.55,7,graphite)
            post((u,v,-3),(u+s*8,v+t*7,-59),1.85,'959691')
            post((u+s*7,v+t*6.1,-51),(u+s*8,v+t*7,-61),2.65,crimson)
            cyl((u+s*8,v+t*7,-61),3.12,2.5,crimson)
            box((x,y,-3),(15,14,4),jade)
            box((x,y,-6),(9,6,3),rubber)
            for off in [-2,2]:
                cyl((x+off,y,-8),1.52,1,oxide if off<0 else '56685e')
            for a,b in [(24,23),(86,39)]:
                cyl((s*a,t*b,17),1.55,32,graphite)
                fastener(s*a,t*b,36,2,'roof')
    # The inertial module is bonded to the top surface of the bottom plate.
    panel(rounded(0,0,22,14,2),1.6,1.6,'8b8171')
    panel(rounded(0,0,19,12,1.7),3.18,.5,mica)
    # Keep the centre free of fictitious boards above the airframe.
    for s in [-1,1]:
        panel(rounded(0,s*54,21,49,3),34,2.2,oxide if s>0 else cream,'roof')
        for j in range(5):
            box((0,(45+j*4)*s,36.6),(14,1.8,.47),graphite,tag='roof')
    for x in [-20,20]:
        for y in [-20,20]:
            cyl((x,y,37),2.85,4.75,oxide,tag='roof')
    # Power input and strain relief.
    box((34,-20,-3),(10,8,7),graphite)
    cyl((34,-20,-7),4.2,3,rubber)
    for s in [-1,1]:
        post((34+s*1.2,-20,1),(26+s*1.8,-18,27),1.1,oxide if s>0 else rubber)

def controller():
    tag='fc'
    panel(rounded(0,0,48,49,3.75),39,1.5,mask,tag)
    qfp(-2,2,40.5,20.5,26,1,tag)
    for x in [-20,20]:
        for y in [-20,20]:
            ring((x,y,40.57),3,1.4,.21,gold,tag=tag)
            fastener(x,y,41.2,1.94,tag)
    for s in [-1,1]:
        box((16*s,1,43.4),(4,27,5.7),mica,tag=tag)
        for j in range(10):
            box((16*s,2.52*(j-4.5),46.4),(1.7,1.56,.38),brass,tag=tag)
            box((16*s,2.52*(j-4.5),46.65),(1.1,1.1,.18),carbon,tag=tag)
        for j in range(7):
            box((21*s,-9+j*3.1,41.4),(2.27,1.53,1.56),graphite,tag=tag)
    connector(0,-21,41.4,13,tag,pi)
    connector(-6,21,41.4,14,tag)
    connector(10,21,41.4,10,tag)
    for j in range(11):
        box(((j-5)*2.25,-15,41.27),(1.42,2.76,1.22),'d6cbb3' if j%3 else graphite,tag=tag)
    for i in [-1,1]:
        box((20,16*i,41.3),(1.4,2.75,.95),'bcf468',tag=tag)

def gyro():
    tag='imu'
    panel(rounded(0,0,17,10.5,1),3.7,.29,fpc,tag)
    box((0,0,4.67),(3.05,2.55,1.36),mica,tag=tag)
    cyl((-.97,.75,5.37),.145,.045,cream,tag=tag)
    for j in [-1,1]:
        for k in range(4):
            x,y=j*(3.2+1.29*k),(-1)**k*1.45
            box((x,y,4.28),(.84,1.54,.56),rubber,tag=tag)
            for s in [-1,1]:
                box((x,y+s*.58,4.35),(.88,.33,.54),silver,tag=tag)
            box((x,3.46,4.04),(.65,1.26,.11),brass,tag=tag)
            for u in (-1,1):
                box((x+u*.22,-3,4.04),(.14,3.67,.05),'bb5d13',tag=tag)
    for i in range(10):
        box(((i-4.5)*.39,-3.31,4.035),(.18,3.89,.04),'a14919',tag=tag)

def dual_board():
    # National 4.2, one PCB with two QFPs. 40 mm pitch along the long axis.
    tag='dual'
    panel(rounded(-6,0,31,50,2.45),-10,1.7,mask,tag)
    for s in [-1,1]:
        qfp(-4,s*9,-10,10.6,16,-1,tag)
        connector(-3,s*21.8,-10.78,15,tag,0 if s>0 else pi)
        for x in [-16,4]:
            cyl((x,20*s,-4.15),2.15,8.4,titanium)
            ring((x,20*s,-10),2.6,1.32,.5,gold,tag=tag)
            cyl((x,20*s,-10.6),1.43,.9,graphite,tag=tag,n=6)
        for j in range(7):
            x,y=5.5,3+1.91*j
            box((x,y*s,-10.5),(3,1.1,.8),graphite,tag=tag)
            box((x+1.3,y*s,-10.6),(.7,1.15,.86),silver,tag=tag)
        for i in range(2):
            for j in range(5):
                x=-15.4+i*2.4
                y=s*(4+2.65*j)
                ring((x,y,-10.16),1.06,.44,.34,gold,tag=tag)
                cyl((x,y,-10.24),.61,.49,carbon,tag=tag)
    connector(-19,0,-10.74,9,tag,pi/2)
    for i in range(12):
        y=(i-5.5)*3
        box((-11.5,y,-10.12),(.52,1.8,.34),brass,tag=tag)

def optics():
    for s,tag in [(1,'front'),(0,'center'),(-1,'rear')]:
        a=s*.764
        z0=-12 if s else -20
        def pos(u):
            return (0,58*s+u*sin(a),z0-u*cos(a))
        rot=(a,0,0)
        box(pos(0),(24,20,2.4),mask,rot,tag)
        box(pos(2.35),(19,17,4.3),graphite,rot,tag)
        for k in [-1,1]:
            cyl((10*k,s*58,z0-1.2),1.32,2.1,brass,rot,tag,n=6)
            if s:
                box((k*12.3,58*s,-5.45),(2.45,13,12),graphite,tag=tag)
            else:
                cyl((k*10,0,-14.68),1.4,7.75,titanium,tag=tag)
        cyl(pos(9),9.2,12.7,rubber,rot,tag)
        for j in range(4):
            ring(pos(6.2+1.8*j),9.52,.97,.86,titanium,rot,tag)
        ring(pos(14.4),9.77,1.56,2.12,oxide,rot,tag)
        cyl(pos(15.65),8.54,1.05,'273937',rot,tag)
        ring(pos(16.25),7.35,.64,.43,'dab476',rot,tag)
        for j,(r,c) in enumerate([(6.4,'406562'),(5.1,'182b29'),(3.2,'245752')]):
            cyl(pos(16.54+.23*j),r,.37,c,rot,tag)
        cyl((2.6,58*s+17.23*sin(a),z0-17.23*cos(a)),.78,.11,'b6f4df',rot,tag)

if __name__=='__main__':
    fuselage()
    controller()
    gyro()
    dual_board()
    optics()
    save('KiteRelay')

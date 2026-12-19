"""Competition chassis and aircraft, detailed for close-up animation. Dimensions in mm."""
import assets as a
from assets import add,box,cyl,rod,ring,part,save,np,tm,sin,cos,pi,board
from shapely.geometry import box as rect,Point
from shapely import affinity

cream='f5f0df'
oxide='e34722'
rubber='302e2a'
graphite='484840'
titanium='938b7c'
brass='dfa24d'
jade='177f67'
silver='e4ded0'
copper='cb6629'
a.navy=rubber
a.pcb=jade
a.metal=titanium
a.cyan='96eeaa'
a.carbon=graphite
a.gold=brass

def panel(profile,z,h,col,tag='body'):
    # Thin bevels on both edges keep the shell readable at grazing angles.
    add(tm.creation.extrude_polygon(profile,h,engine='earcut'),(0,0,z),col,tag=tag)
    if h>1.5:
        inset=profile.buffer(-.48)
        if not inset.is_empty:
            add(tm.creation.extrude_polygon(inset,.32,engine='earcut'),(0,0,z+h),col,tag=tag)

def rounded(x,y,w,h,r):
    return rect(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r)

def fastener(x,y,z,r=2,tag='body'):
    cyl((x,y,z),r,1.2,titanium,tag=tag,n=16)
    cyl((x,y,z+.65),r*.55,.15,rubber,tag=tag,n=6)

def propeller(x,y,z,r,tag,color,count):
    for i in range(count):
        angle=i*2*pi/count
        shape=Point(0,0).buffer(1,quad_segs=10)
        shape=affinity.scale(shape,r*.425,r*.121)
        m=tm.creation.extrude_polygon(shape,1.15,engine='earcut')
        v=m.vertices
        v[:,1] += .24*v[:,0]+.003*v[:,0]**2
        v[:,2] += v[:,1]*(.32-.006*v[:,0])
        add(m,(x+r*.56*cos(angle),y+r*.56*sin(angle),z),color,(0,0,angle),tag)

def racer():
    # Retain the national wheel guard, intake spokes and twin fan protectors.
    deck=rounded(0,48,294,202,21).difference(rounded(0,113,37,55,6))
    for s in [-1,1]:
        deck=deck.difference(rounded(119*s,25,28,102,8))
    panel(deck,14,6,cream)
    panel(rounded(0,-46,195,152,16),20,9,graphite)
    panel(rounded(0,-78,198,77,9),30,9,rubber)
    for s in [-1,1]:
        x=75*s
        for end in ['前','后']:
            add(part('桨叶下辐条'+('左' if s<0 else '右')+end),(54.65,-102.5,29),graphite)
        ring((x,-59.7,67),74,3.8,38,graphite)
        for z,c in [(48,oxide),(85,cream),(91,oxide),(111,rubber)]:
            ring((x,-59.7,z),75,3.1,4,c)
        cyl((x,-59.7,83),14,24,rubber)
        propeller(x,-59.7,95,69,'fan',oxide,5)
        cyl((x,-59.7,100),11,7,copper)
        fastener(x,-59.7,104,5)
        for j in range(10):
            b=j*pi/5
            u,v=x+72*cos(b),-59.7+72*sin(b)
            cyl((u,v,94),2.25,37,titanium)
            fastener(u,v,114)
        # Perforated intake cover with radial ribs and an exposed impeller.
        for radius in [21,44,62,73]:
            ring((x,-59.7,111),radius,1.7,2,graphite)
        for j in range(12):
            b=j*pi/6
            rod((x+19*cos(b),-59.7+19*sin(b),112),(x+72*cos(b+.19),-59.7+72*sin(b+.19),112),1.25,graphite)
        x=126*s
        r=(0,pi/2,0)
        cyl((x,-86,32),32,36,'262421',r)
        for j in range(7):
            ring((x+j*5-15,-86,32),32.4,1.5,1.9,'3a3833',r)
        for offset,rad,c in [(18,25,cream),(19,20,graphite),(21,12,oxide),(23,6,brass)]:
            cyl((x+s*offset,-86,32),rad,2,c,r)
        for j in range(6):
            b=j*pi/3
            cyl((x+s*21,-86+16*cos(b),32+16*sin(b)),2,2,silver,r)
        for k in range(3):
            box((s*(80+k*8),107,20.55),(4,61,.55),oxide,(0,0,-.28*s))
        for y in [25,75,137]:
            fastener(91*s,y,21,2.8)
    cyl((0,118,18),13,16,rubber,(0,pi/2,0))
    for i in range(10):
        b=i*pi/5
        add(tm.creation.icosphere(subdivisions=2).apply_scale((6,7,4)),(0,118+14*cos(b),18+14*sin(b)),titanium,(b,0,0))
    m=part('万向轮');m.apply_translation(-m.bounds.mean(0))
    add(m,(0,99,40),rubber,(pi/2,0,0))
    board(0,2,37,153,56)
    for s in [-1,1]:
        box((s*94,50,34),(15,39,24),graphite)
        for z in [32,40]:
            rod((s*96,27,z),(s*110,-2,69),1.7,oxide if z==32 else rubber)
    panel(rounded(0,50,224,45,5),47,5,graphite)
    panel(rounded(0,50,218,39,4),52,2,'2861ba')
    for s in [-1,1]:
        box((0,50+17*s,54.5),(204,1,.45),'91ccff')
    for k in range(21):
        box(((k-10)*9.8,50,54.6),(5,3,.5),'b3e9ff')

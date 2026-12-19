"""One continuous lens from the competition mat to the MEMS and back."""
from math import sin,cos,pi
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation,Slerp
import daylight as g
from daylight import draw, transform, ease, unit, mix, rod, orb, circle, arrow
from relay_motion import (Z, vehicle, aircraft, travel, origin,
                          ground, near, far, start, heads, to_scene)
from relay_rig import arena, loom, lead, assembly, green, gold, white, red, palette
import relay_data as d

# The light ray is fixed in the arena. Rotate the coordinate triad in which
# it is measured, camera -> body -> horizontal flight frame (FRD).
bases=Slerp([0.,1.,2.],Rotation.from_matrix([d.R@d.mount[1],d.R,np.eye(3)]))

def gate(t,a,b,w=.35):
    return ease(t,a,a+w)*(1-ease(t,b-w,b))

def bank_closeup(t):
    return gate(t,77.28,81.18,1.50)
def broken(x,y,c,r=.0025,count=11):
    for j in range(count):
        rod(mix(x,y,j/count),mix(x,y,(j+.60)/count),r,c)

def sensors(t,D,tags):
    p=D[:3,3]
    q=gate(t,15.98,18.74)
    if q:
        arrow(p,p-Z*.161*q,.0027*q,white)
        for j,col in enumerate([red,green,gold]):
            arrow(p,p+D[:3,j]*.155*q,.0025*q,col)
        circle(p-Z*.07,.143*q,green)
    m=gate(t,18.36,20.68)
    q=gate(t,20.14,28.99,.62)
    beams=[]
    for j,h in enumerate(heads):
        a=transform(D,h)
        if m:
            b=a+D[:3,2]*.045
            longer=h[0]<0
            scale=.088-(h[0]/.06)*.031*(1+.32*cos(t*5.7))
            arrow(b,b+D[:3,2]*m*scale,.0035*m,gold if longer else green)
        if q:
            foot=a-Z*(a[2]-.009)
            full=a-D[:3,2]*(a[2]-.009)/D[2,2]
            stray=gate(t,23.72,25.79,.29) if j==0 else 0
            end=mix(a,mix(full,a-D[:3,2]*(.23057/D[2,2]),stray),q)
            beams.append((a,foot,end))
            col=mix(green,red,stray)
            if j==1:col=gold
            rod(a,end,q*(.00267 if j==1 else .0017),col)
            if stray>.05:orb(end,.011*stray,red)
            else:circle(end,.028*q,col)
            if j==1:
                x=gate(t,20.8,23.64,.42)
                if x:
                    broken(a,foot,white,.0025*x,16)
                    broken(foot,full,white,.0023*x,10)
                    v=unit(full-foot)
                    marker=[foot+Z*.046,foot+(v+Z)*.046,foot+v*.046]
                    for i in range(2):rod(marker[i],marker[i+1],.003*x,white)
                    rot=np.arccos(np.clip(D[2,2],-1,1))
                    pts=[a+.208*(v*sin(s)-Z*cos(s)) for s in np.linspace(0,rot,15)]
                    for aa,bb in zip(pts,pts[1:]):rod(aa,bb,.00275*x,gold)
    tags['beams']=beams

def vision(t,D,tags):
    if not 34.05<t<53.52:return
    lenses=tags['lenses']
    # From the physical barrels to both real ground positions. Each camera has
    # its own measured observation, with a second observation in the centre.
    if t<38.:
        for i,(cam,xy,uv) in enumerate(d.observations):
            p=lenses[cam]
            starttime=34.15+.24*cam
            q=ease(t,starttime,starttime+.86)
            strength=q*(1-ease(t,36.28,37.84))
            if strength>.001:
                tip=mix(p,origin+ground(xy,.025),q)
                rod(p,tip,.0033*strength,palette[cam])
                circle(tip,.048*strength,palette[cam])
    strength=gate(t,44.52,52.04,.72)
    if not strength:return
    # Body and horizontal bases are shown together. Use a common origin for
    # the illustrative axes and the real centre ray.
    p=lenses[1]
    q=gate(t,44.95,48.63,.55)
    if q:
        step=ease(t,45.42,46.12)+ease(t,46.62,47.51)
        basis=bases(step).as_matrix()
        axes=to_scene@basis
        for axis,c in zip(axes.T,[red,green,white]):
            arrow(p,p+.178*q*axis,.0026*q,c)
        tags['triad']=axes
        tags['components']=basis.T@d.world
        tags['step']=step
        # The fine arc lies in the rotating transverse plane.
        rim=[p+.117*q*(axes[:,0]*cos(b)+axes[:,1]*sin(b)) for b in np.linspace(0,2*pi,49)]
        for j in range(0,48,2):
            rod(rim[j],rim[j+1],.00116*q,green)
    target=origin+ground(d.land,.027)
    growth=.228*ease(t,44.73,45.64)+.772*ease(t,47.82,49.44)
    tip=mix(p,target,growth)
    tags['raytip']=tip
    rod(p,tip,.00395*strength,gold)
    circle(tip,.038*strength,gold)
    length=gate(t,47.58,50.64,.5)
    if length:
        foot=p.copy()
        foot[2]=target[2]
        broken(p,foot,white,.00245*length,14)
        broken(foot,target,white,.00237*length,13)
    if t>49.73:
        for i,(cam,xy,uv) in enumerate(d.observations):
            if i==2:continue
            alpha=ease(t,49.72+i*.067,50.66+i*.067)
            end=mix(lenses[cam],origin+ground(xy,.024),alpha)
            rad=alpha*strength
            if rad:
                rod(lenses[cam],end,.0026*rad,palette[cam])
                circle(end,.037*rad,palette[cam])

def chase(t,C,D,tags):
    if t<60.62:return
    p=D[:3,3]
    c=transform(C,[0,.05,.103])
    q=gate(t,60.69,63.42)
    if q:
        vec=vehicle(62.58)[:3,1]
        arrow(c,c+vec*.222*q,.0043*q,red)
        if t<62.79:arrow(c,c+C[:3,1]*.19*q,.0025*q*min(1,(62.79-t)*3),green)
    q=gate(t,63.5,71.15,.58)
    if q:
        foot=p.copy();foot[2]=.024
        broken(p,foot,green,.00225*q,17)
        circle(foot,.092*q,green)
    # One continuous curve on the floor shows the path the chassis has taken.
    k=gate(t,62.9,87.77,.61)
    if k:
        times=t-np.linspace(0,.95 if t<80 else .6,17)
        trail=[travel(a)+Z*.019 for a in times]
        for j in range(len(trail)-1):
            rod(trail[j],trail[j+1],.006*(1-j/18)*k,mix(white,(.33,.57,.79),j/18))
    if 70.34<t<81.22:
        # Thrust is the mesh's local +Z. The gold horizontal component and the
        # physical tilt share one transform, even when the film camera orbits.
        axis=D[:3,2]
        horizontal=axis-Z*axis[2]
        bank=gate(t,71.84,74.31,.42)+gate(t,76.25,80.22,.55)
        source=p+axis*.044
        close=bank_closeup(t)
        tip=source+axis*(.224-.111*close)*bank
        if bank:arrow(source,tip,.00435*bank,white)
        if bank and np.linalg.norm(horizontal)>.026:
            arrow(source,source+horizontal*(.88-.51*close)*bank,.0058*bank,gold)
        tags['thrust']=tip
        r=d.tick(t)
        forward=gate(t,70.54,74.9,.61)
        if forward:
            v=C[:3,1]*np.clip(r[35]*.084,-.48,.48)
            if np.linalg.norm(v)>.03:arrow(c,c+v*forward,.0065*forward,gold)
        lateral=gate(t,75.04,80.12,.58)
        if lateral:
            # Positive yaw is a clockwise turn; the normal points to car right.
            into=C[:3,0]*np.sign(r[38])
            length=np.clip(abs(r[36])*.066,.11,.54)
            b=c+into*length*lateral
            arrow(c,b,.0072*lateral,green)
            tags['inward']=b

# distance, orbit azimuth and elevation, and optical centre in 540x960 points.
keys=[
 (0,'wide',6.12,14,71,464),(.75,'two',4.65,30,59,445),
 (1.91,'two',3.72,41,38,441),(2.94,'car',1.09,77,22,438),
 (3.87,'car',.748,126,25,443),(4.98,'pair',2.46,179,13,445),
 (5.9,'pair',2.32,214,9,449),(6.82,'air',.57,256,14,434),
 (7.86,'stack',.44,317,21,454),(8.59,'stack',.355,368,8,431),
 (9.36,'imu',.084,411,22,416),(10.08,'imu',.024,438,48,420),
 (10.96,'chip',.0178,475,48,408),(11.68,'chip',.0208,505,50,354),
 (12.4,'imu',.046,526,43,283),(14.21,'imu',.057,547,46,243),
 (15.25,'imu',.114,558,34,224),(16.29,'air',.61,582,22,354),
 (18.20,'air',.62,624,13,360),(19.49,'air',.532,667,39,371),
 (20.43,'air',.78,697,21,359),(21.37,'triangle',2.37,718,7,405),
 (22.95,'triangle',2.45,728,5,399),(24.06,'pair',2.46,753,10,397),
 (25.6,'pair',2.42,787,19,395),(27.40,'pair',2.32,824,5,386),
 (28.51,'pair',2.34,855,1.5,389),(29.63,'belly',.524,870,-43,405),
 (30.59,'belly',.485,851,-75,431),(31.72,'belly',.446,827,-71,421),
 (32.78,'board',.234,812,-67,419),(33.36,'board',.255,804,-56,421),(34.41,'belly',.514,785,-30,380),
 (35.51,'rays',3.45,769,9,417),(36.41,'rays',3.49,752,19,446),
 (37.03,'rays',3.48,747,22,446),(38.10,'air',1.14,735,9,214),
 (39.64,'air',.94,710,4,216),(40.34,'air',.99,701,7,219),
 (41.7,'air',.84,686,8,233),(43.4,'air',.60,663,-6,260),
 (44.65,'air',.66,627,-19,249),(45.99,'cone',.98,603,-9,362),
 (47.55,'cone',1.43,574,9,359),(48.89,'project',2.88,551,14,382),
 (50.28,'project',3.21,535,26,397),(51.31,'map',3.86,512,53,460),
 (52.52,'map',3.78,479,73,459),(54.17,'map',3.62,452,80,446),
 (56.4,'pair',2.23,427,36,385),(58.61,'air',.94,398,14,337),
 (59.62,'highwire',1.94,370,10,401),(60.86,'wire',2.10,343,8,401),
 (61.73,'car',.883,322,32,387),(62.81,'car',.842,296,48,389),
 (64.04,'follow',2.66,267,18,376),(66.31,'follow',2.57,202,22,378),
 (68.23,'follow',2.66,151,25,377),(69.86,'follow',2.72,103,22,372),
 (72.29,'follow',2.95,24,18,374),(73.85,'follow',3.01,-45,25,374),
 (75.23,'follow',3.06,-125,48,375),(76.41,'follow',3.09,-182,29,372),
 (77.47,'follow',3.16,-201,21,366),(79.7,'follow',3.16,-204,15,363),
 (81.13,'follow',2.96,-209,26,381),(81.97,'pair',2.86,-213,31,431),
 (82.89,'pair',3.99,-225,42,416),(84.05,'pair',3.69,-261,38,425),
 (85.06,'pair',3.76,-302,33,449),(86.05,'pair',2.53,-345,16,447),
 (87.12,'pair',2.69,-361,21,451),(88.23,'finish',3.08,-372,22,462),
 (89.4,'finish',3.18,-375,23,466)]
times=np.array([x[0] for x in keys])
track=PchipInterpolator(times,[[np.log(dist),np.deg2rad(a),np.deg2rad(e),y] for t,k,dist,a,e,y in keys])

def camera(t,C,D,tags):
    a=D[:3,3]
    c=travel(t)
    I=tags['imu']
    pair=mix(a,c,.485)
    if 81.91<t<86.12:
        # Keep the next live beacon in view before the chassis reaches it.
        pair+=.46*(travel(t+.91)-c)*gate(t,81.91,86.12,.78)
    positions={'wide':np.array([-.35,.24,.05]),'two':(near+far+start)/3+.14*Z,
        'car':transform(C,[0,.018,.084]),'pair':pair,'air':a+.01*Z,
        'stack':a+.051*Z,'imu':transform(I,[0,0,.0019]),'chip':transform(I,[0,0,.0057]),
        'triangle':a+[.185,0,-.53],'belly':(tags['board']+tags['lenses'][1])*.5,'board':tags['board'],
        'rays':.34*a+.25*near+.32*far+.09*c,'cone':a-.133*Z,
        'project':.51*a+.49*near,'map':(near+far+start)/3+Z*.05,
        'highwire':loom.point(.62),'wire':loom.point(.28),'follow':mix(a,c,.46),
        'finish':pair+.042*Z}
    i=np.clip(np.searchsorted(times,t)-1,0,len(times)-2)
    aim=mix(positions[keys[i][1]],positions[keys[i+1][1]],ease(t,times[i],times[i+1]))
    l,az,el,cy=track(t)
    close=bank_closeup(t)
    if close:
        aim=mix(aim,a+.016*Z,1-(1-close)**2)
        l=mix(l,np.log(.76),close)
        el=mix(el,np.radians(7.),close)
        cy=mix(cy,374,close)
    g.camera(aim,np.exp(l),az,el,cy)

def layout(t,spin_time=None):
    C,D=vehicle(t),aircraft(t)
    arena(t)
    draw('SwiftGuide',C)
    draw('fan',C,spin=-(t if spin_time is None else spin_time)*30-.52)
    tags=assembly(t,D,spin_time)
    lead(t,C,D)
    sensors(t,D,tags)
    vision(t,D,tags)
    chase(t,C,D,tags)
    camera(t,C,D,tags)
    return C,D,tags

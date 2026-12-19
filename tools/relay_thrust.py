"""Constant-height bank and braking manoeuvre leading into the flight controller."""
from math import pi,sin,cos,tan
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import PchipInterpolator
from daylight import T,transform,mix,ease,screen,rod,arrow,draw
import daylight as g
from race_art import RUST,PINE,INK,CREAM,DIM,MUTE,SAND,PAPER,envelope
import relay_motion as m
from relay_rig import arena,lead,assembly,gold,red,white,green

G=9.81
# Deliberately play the manoeuvre in slow motion. Integrate the horizontal
# component, with the same vertical thrust at all bank angles. Positive is +Y.
theta=PchipInterpolator([6.10,6.80,7.38,8.14,8.56,9.04,9.52,9.94,10.70,11.28,11.98],
                        [0.,10.,10.,30.,30.,0.,-30.,-30.,-10.,-10.,0.])
clock=np.linspace(6.10,11.98,5881)
acc=G*np.tan(np.radians(theta(clock)))
speed=cumulative_trapezoid(acc,clock,initial=0)
path=cumulative_trapezoid(speed,clock,initial=0)
distance=2.27
dilation=np.sqrt(distance/path[-1])
travel=PchipInterpolator(clock,(path-path[-1])*dilation**2)
assert abs(speed[-1])<1e-6
Y=np.array([0.,1.,0.])
Z=m.Z

def physics(t):
    t=np.clip(t,clock[0],clock[-1])
    return np.radians(theta(t)),travel(t),np.interp(t,clock,speed)*dilation

def rigs(t,s):
    angle,pos,v=physics(t)
    C=m.vehicle(s)
    C[:3,3]+=pos*Y
    D=m.aircraft(s)
    D[:3,3]+=pos*Y
    q=envelope(t,5.34,12.22,.70)
    # Keep the aircraft in the same column as the moving chassis. The vehicle
    # leads slightly during acceleration; rendered tilt is computed, not a warp.
    level=m.start+Y*(pos-.035*v)+np.array([-.071,.031,1.073])
    p=mix(D[:3,3],level,q)
    from trimesh.transformations import euler_from_matrix
    pitch,roll,yaw=euler_from_matrix(D)
    D=T(p,(-angle,0,0))@T(r=(pitch*(1-q),roll*(1-q),mix(yaw,-.55,q)))
    return C,D

# Time, distance, azimuth, elevation, optical centre.
early=np.array([
 [0,6.32,-15,68,444],[.91,5.53,-7,57,430],[1.64,4.84,5,45,421],
 [2.72,1.10,77,24,442],[3.65,.735,129,27,435],[4.64,2.55,179,11,438],
 [5.70,2.38,225,9,438],[6.43,2.43,252,7,397],[6.99,1.01,267,4,383],
 [7.94,.845,273,3,398],[8.61,.865,275,3,397],[9.62,.925,277,5,396],
 [10.28,2.49,285,9,414],[10.89,2.45,296,12,409],
 [11.64,.67,306,22,428],[12.32,.44,317,21,454]])
angles=PchipInterpolator(early[:,0],np.c_[np.log(early[:,1]),np.deg2rad(early[:,2:4]),early[:,4]])
def camera(t,C,D,k):
    c=transform(C,[0,.05,0])
    p=D[:3,3]
    two=(m.near+m.far+c)/3+.16*Z
    pair=mix(p,c,.478)
    car=transform(C,[0,.021,.09])
    aim=mix(np.array([-.36,-.11,.07]),two,ease(t,0,1.48))
    aim=mix(aim,car,ease(t,1.29,2.46))
    aim=mix(aim,pair,ease(t,3.65,4.64))
    zoom=envelope(t,6.13,10.38,.91)
    # The tip always stays in the top third. The fixed-height reference
    # travels with the camera rather than rotating with the airframe.
    aim=mix(aim,p+Z*.047,zoom)
    aim=mix(aim,p+Z*.051,ease(t,10.81,11.95))
    l,az,el,cy=angles(t)
    g.camera(aim,np.exp(l),az,el,cy)

def layout(t,s):
    C,D=rigs(t,s)
    arena(s)
    draw('SwiftGuide',C)
    draw('fan',C,spin=-t*30-.52)
    tags=assembly(s,D,spin_time=t)
    lead(s if t<6.06 else 7.2,C,D)
    camera(t,C,D,tags)
    a,_,v=physics(t)
    w=envelope(t,6.35,10.26,.40)
    if w>0:
        start=D[:3,3]+D[:3,2]*.043
        rise=.186*w
        up=start+rise*Z
        end=up+Y*rise*tan(a)
        along=start+end-up
        # T = mg / cos(theta). Arrow direction is exactly the disc normal.
        arrow(start,end,.00345*w,gold)
        if abs(a)>.024:
            arrow(start,up,.00227*w,green)
            arrow(up,end,.00254*w,red)
            for j in range(0,10,2):
                rod(mix(start,along,j/10),mix(start,along,(j+1)/10),.00088*w,white)
                rod(mix(end,along,j/10),mix(end,along,(j+1)/10),.00088*w,white)
        tags['force']=start,up,end
    # A short rolling reference along the ground makes acceleration visible.
    q=envelope(t,6.1,11.61,.4)
    if q and v>.04:
        center=transform(C,[0,.05,.097])
        arrow(center,center+Y*.165*v*q,.0051*q,gold)
    return C,D,tags

def explain(a,t,C,D,tags):
    if not 6.05<t<11.62:return
    angle,pos,v=physics(t)
    n=abs(np.rad2deg(angle))
    magnitude=abs(G*tan(angle))
    def thrust(b):
        if 'force' not in tags:return
        p,top,tip=(screen(x) for x in tags['force'])
        if abs(angle)>.045:
            side=1 if tip[0]<top[0] else -1
            b.call(mix(p,top,.42),'托住重量',PINE,side,
                   y=338,x=410 if side==1 else 130,n=17,r=3.7)
            b.call(tip,'向前加速' if angle>0 else '反向减速',RUST,-side,
                   y=207,x=146 if side==1 else 394,n=17,r=3.8)
        if 6.8<t<10.24:
            mid=screen(D[:3,3])
            b.dash((38,mid[1]),(502,mid[1]),CREAM,1.35,24)
            b.label(270,566,'高度保持  1.07 m',17,PINE,'mm',stroke=2.8)
    a.fade(envelope(t,6.56,10.16,.36),thrust)
    def figure(b):
        b.card(625,176,PINE)
        b.label(46,654,'定高时的推力分解',18)
        b.formula(490,654,r'T\cos\theta=mg',23,PINE,'right')
        b.formula(270,705,r'a_{\rm horizontal}=g\tan\theta',23,INK)
        b.line([(47,728),(492,728)],DIM)
        b.label(46,763,'倾角  %4.1f°'%n,19,RUST)
        b.number(281,763,'%.2f m/s²'%magnitude,23,RUST,'mm')
        b.label(492,763,'加速' if angle>0 else '减速',17,PINE,'rm')
    a.fade(envelope(t,6.1,11.48,.27),figure)

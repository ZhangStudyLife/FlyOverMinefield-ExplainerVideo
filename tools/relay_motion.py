"""Kinematics for the arena. Mesh axes are right, forward, up. Flight axes are FRD."""
from math import sin,cos,pi,atan2
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import root
from scipy.ndimage import gaussian_filter1d
import relay_data as d
from daylight import mix,ease,T,transform,unit

Z=np.array([0.,0.,1.])
to_scene=np.diag([1.,-1.,-1.])
to_frd=np.array([[0,1,0],[1,0,0],[0,0,-1]])
def ground(x,z=0.):
    return np.array([x[0],-x[1],z])
near=np.array([-1.32,1.72,0.])
origin=near-ground(d.centers[1])
far=origin+ground(d.centers[0])
start=origin+ground(d.bridge)
station=origin+Z*d.height
hits=np.array([68.23,75.23,81.97,84.05,86.03])
# Rotate and resize the historical corner so that the same two physical
# beacons remain fixed in this set. Speed readouts always use telemetry.
leg=far-near
path=d.test.xy
phi=atan2(leg[1],leg[0])-atan2(path[125,1],path[125,0])
along=T(r=(0,0,phi))[:2,:2]*np.linalg.norm(leg)/np.linalg.norm(path[125])
corner_xy=np.column_stack((path@along.T,np.zeros(len(path))))+near
corner=CubicSpline(np.arange(len(path)),corner_xy)
lights=np.array([near,far,corner_xy[244],[1.17,-1.86,0],[1.81,.48,0],
                 [-1.78,-.45,0],[.01,-.21,0]])
finish=lights[4]+np.array([-.07,.35,0])
tail=CubicSpline([81.97,82.23,82.56,83.21,84.05,85.13,86.03,86.93],
                 [lights[2],[-1.027,-2.584,0],[-.783,-2.679,0],[.08,-2.53,0],lights[3],[1.87,-.59,0],lights[4],finish],
                 bc_type=((1,corner(244,1)*d.clock(81.97,1)),(1,np.zeros(3))))
def travel(t):
    if t<68.23:
        return mix(start,near,ease(t,61.94,68.23))
    elif t<81.97:
        return mix(near,corner(d.sample(t)),ease(t,68.23,69.7))
    elif t<86.93:return tail(t)
    return finish.copy()

def vehicle(t):
    yaw0=atan2(-d.forward[0],-d.forward[1])
    target=yaw0-np.deg2rad(d.angle)
    if t<68.23:
        yaw=mix(yaw0,target,ease(t,61.04,62.58))
    elif t<81.97:
        yaw=mix(target,phi-np.deg2rad(d.tick(t)[37]+90),ease(t,68.3,69.71))
    else:
        # Follow the tangent of the final sweep.
        dx,dy,_=tail(min(86.56,t),1)
        yaw=atan2(-dx,dy)
    xyz=travel(t)
    xyz[2]=.014*(1-ease(np.min(np.linalg.norm(xyz-lights,axis=1)),.04,.22))
    return T(xyz,(0,0,float(yaw)))@T([0,-.05,0])

def catenary(a,b,u,length=.982):
    """Arc-length form of the gravity catenary in the vertical endpoint plane."""
    diff=b-a
    flat=diff.copy()
    flat[2]=0
    span=np.linalg.norm(flat)
    rise=diff[2]
    if np.linalg.norm(diff)>=length-1.e-7:
        return a+u*diff
    ratio=np.sqrt(length**2-rise**2)/max(span,1.e-8)
    lo,hi=.000001,28.0
    for _ in range(34):
        m=(lo+hi)*.5
        if np.sinh(m)<ratio*m:lo=m
        else:hi=m
    scale=max(span,1.e-8)/(2*m)
    q=np.arctanh(rise/length)-m
    s0=scale*np.sinh(q)
    s=s0+u*length
    x=scale*(np.arcsinh(s/scale)-q)
    z=np.hypot(scale,s)-np.hypot(scale,s0)
    return a+x*unit(flat)+z*Z

plug=[.034,-.02,-.009]
guide=[0,.017,.294]
heads=np.array([[.06,-.06,-.008],[.06,.06,-.008],[-.06,-.06,-.008],[-.06,.06,-.008]])

def span_from_guide(a,b,u):
    # Short return over the guide lip prevents the free lead from passing
    # through the mast. Subtract that bend from the same overall length.
    r=.011
    horizontal=b-a
    horizontal[2]=0
    outward=unit(horizontal)
    offset=pi*r
    s=u*.982
    angle=np.minimum(s/r,pi)
    bend=a+r*(1-np.cos(angle))*outward+r*np.sin(angle)*Z
    free=catenary(a+2*r*outward,b,np.maximum(0,s-offset)/(.982-offset),.982-offset)
    return np.where(s<offset,bend,free)

# For the obstruction example, solve the aircraft's orientation so that a
# real beam crosses the cable at the short reading. The cable remains free.
def obstruction(angles):
    D=T(start+np.array([.109,.113,1.036]),(*angles,-1.0))
    a=transform(vehicle(24),guide)
    b=transform(D,plug)
    p=transform(D,heads[0])
    where=p-D[:3,2]*(.23057/D[2,2])
    span=span_from_guide(a,b,np.linspace(.4,1,200)[:,None])
    return [np.interp(where[2],span[:,2],span[:,i])-where[i] for i in (0,1)]
oblique=root(obstruction,[-.15,.1]).x
assert np.linalg.norm(obstruction(oblique))<.00001

flight=CubicSpline(np.arange(len(d.turn)),gaussian_filter1d(d.turn[:,[6,7,8,12]],1.56,axis=0))

def vision_bank(t):
    # Let the view settle at each end of the pure-rotation demonstration.
    return 1-ease(t,37.19,37.76)+ease(t,38.47,39.63)

def aircraft(t):
    lock=ease(t,32.8,35.85)
    pull=ease(t,4.77,5.74)*(1-ease(t,5.75,7.61))
    gust=ease(t,15.56,16.6)*(1-ease(t,19.2,20.59))
    triangle=ease(t,19.72,21.94)*(1-ease(t,23.09,23.98))
    blocked=ease(t,23.09,23.98)*(1-ease(t,25.55,26.52))
    base=start+np.array([-.125+.027*sin(1.96*t)-.133*pull,.081+.032*cos(2.18*t),1.074+.011*cos(t*2.6)-.04*pull])
    base=mix(base,start+[.179,.031,1.072],triangle)
    base=mix(base,start+[.109,.113,1.036],blocked)
    pos=mix(base,station,lock)
    roll=.059*sin(t*1.74)+.138*pull+.135*sin(3.05*t)*gust
    pitch=.029*cos(t*2.18)+.049*gust
    # Rz Rx(pitch) Ry(roll) maps roll to the local RIGHT component of thrust.
    lean=np.array([pitch,roll,-.92+.095*sin(t*.75)])
    lean=mix(lean,[0,-np.pi/6,0],triangle)
    lean=mix(lean,[*oblique,-1],blocked)
    r,p,y=np.radians(d.row[58:61])
    alpha=vision_bank(t)
    # For camera geometry use the exact same attitude as the calibrated model.
    lean=mix(lean,[p*alpha,r*alpha,-pi/2-y-d.flight.bias],lock)
    catch=ease(t,60.55,64.8)
    if catch>0:
        s=d.sample(t)
        roll,pitch,yaw,mm=flight(s)
        heading=phi-np.deg2rad(yaw+90)
        # The airframe and the chassis share the same rotation of the recorded course.
        recorded=np.array([np.radians(pitch),np.radians(roll),heading])
        depart=ease(t,67.84,69.96)
        approach=np.array([-.067*cos(t*1.55),.056*sin(t*1.33),-2.65])
        follow=travel(t-.40)+[-.095,.05,0]
        offset=corner(s)-corner(max(0.,s-6.0))
        follow=mix(follow,travel(t)-offset+[-.049,.056,0],depart)
        pos=mix(pos,follow+Z*mm*.001,catch)
        lean=mix(lean,mix(approach,recorded,depart),catch)
        if t>81.36:
            q=ease(t,81.36,82.52)
            late=travel(t-.14)+np.array([-.055,-.045,1.035+.013*cos(3.8*t)])
            acc=tail(np.clip(t,82.01,86.83),2)
            acc*=.078*(1-ease(t,86.43,87.46))
            # Map the world acceleration back to the body before tilting.
            hd=phi-np.deg2rad(flight(244)[2]+90)+.58*sin((t-81.9)*.74)
            right,fwd=(T(r=(0,0,hd))[:3,:3].T@acc)[:2]
            post=np.array([-.31*np.tanh(fwd/.31),.31*np.tanh(right/.31),hd])
            lean=mix(lean,post,q)
            pos=mix(pos,late,q)
    pitch,roll,yaw=lean
    return T(pos,(0,0,yaw))@T(r=(pitch,0,0))@T(r=(0,roll,0))

def cables(C,D,u):
    return span_from_guide(transform(C,guide),transform(D,plug),u)

if __name__=='__main__':
    print('blocked roll/pitch',np.rad2deg(oblique))
    print('targets',lights)
    print('matrix error',abs(aircraft(45)[:3,:3]-to_scene@d.R@to_frd).max())
    checks=[]
    for t in np.arange(0,89.4,1/60):
        C,D=vehicle(t),aircraft(t)
        a,b=transform(C,guide),transform(D,plug)
        span=cables(C,D,np.linspace(0,1,88)[:,None])
        checks.append((np.linalg.norm(b-a),np.linalg.norm((b-a)[:2]),span[:,2].min(),np.linalg.norm(np.diff(span,axis=0),axis=1).sum()))
    out=np.array(checks)
    print('min/max',out.min(0),out.max(0),'times',out.argmin(0)/60,out.argmax(0)/60)
    print('car speed t',[(t,travel(t),np.linalg.norm(travel(t)-p)) for t,p in zip(hits,lights)])

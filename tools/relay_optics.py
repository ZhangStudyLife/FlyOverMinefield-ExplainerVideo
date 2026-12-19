"""Render the actual 3D set through each calibrated Double Sphere lens."""
import numpy as np
import cv2
from PIL import Image
from functools import lru_cache
import daylight as g
from daylight import unit
import relay_data as d
import relay_motion as m
from relay_rig import arena

# Use the fitted camera centres, including side-camera translation. Cache six
# square views per centre. A changed attitude resamples new directions in 3D.
directions=np.vstack([np.eye(3),-np.eye(3)])
def frame(axis):
    z=-axis
    x=unit(np.cross([0,0,1] if abs(z[2])<.9 else [0,1,0],z))
    return np.array([x,np.cross(z,x),z])
frames=np.array([frame(q) for q in directions])
@lru_cache(3)
def cube(camera):
    assert not g.queue
    images=[]
    pos=m.station+m.to_scene@d.R@d.models[camera,15:]
    car=m.vehicle(40.)
    for basis in frames:
        arena(40.)
        g.draw('SwiftGuide',car)
        g.draw('fan',car,spin=-2.5)
        g.eye=pos
        g.scale=2.5
        g.sun=np.diag([1/2.5,1/2.5,-.08,1])@g.view(m.origin+np.array([-.55,-.38,1.])*2.5,m.origin)
        g.sun[2,3]-=.24
        view=np.eye(4)
        view[:3,:3]=basis
        view[:3,3]=-basis@pos
        g.vp=np.array([[.986,0,0,0],[0,.986*g.W/g.H,0,0],
                     [0,0,-1.0001,-.012],[0,0,-1,0]])@view
        g.focus['nearplane'].value=.006
        g.focus['dist'].value=3.
        y=(g.H-g.W)//2
        images.append(g.render(car[:3,3],pos,True)[y:y+g.W])
    return np.vstack(images)

@lru_cache(3)
def rays(camera):
    fx,fy,cx,cy,xi,alpha=d.models[camera,:6]
    scale=2*g.S if camera==1 else g.S+1
    y,x=np.mgrid[0:120*scale,0:188*scale].astype('f')
    mx=((x+.5)/scale-94-cx)/fx
    my=((y+.5)/scale-60-cy)/fy
    r2=mx*mx+my*my
    inside=1-(2*alpha-1)*r2
    mz=(1-alpha*alpha*r2)/(alpha*np.sqrt(np.maximum(inside,0))+1-alpha)
    k=(xi*mz+np.sqrt(mz*mz+(1-xi*xi)*r2))/(mz*mz+r2)
    local=np.stack([mx*k,my*k,mz*k-xi],axis=-1)
    return local.astype('f'),inside<0

def attitude(D):
    return m.to_scene@D[:3,:3]@m.to_frd.T
def project(i,xy,D):
    R=attitude(D)
    f=d.models[i]
    v=d.mount[i].T@(R.T@np.r_[xy,d.height]-f[15:])
    v[2]+=f[4]*np.linalg.norm(v)
    return f[2:4]+f[:2]*v[:2]/(f[5]*np.linalg.norm(v)+(1-f[5])*v[2])

def recover(uv,D):
    # Track a changing pixel through the same Double Sphere inverse and
    # attitude compensation used by Three_Camera_ProjectPoint.
    ray=d.test.camera_ray(1,uv)[-1]
    level=attitude(D)@d.mount[1]@ray
    return level[:2]*d.height/level[2]

def steering(D):
    """Reproject B and both ends of the lamp bridge, then measure their angle."""
    car,axis=d.bridges[1]
    uv=project(1,d.anchors[1],D)
    start=project(1,car-.090*axis,D)
    end=project(1,car+.090*axis,D)
    right=unit(recover(end,D)-recover(start,D))
    if right@[-np.sin(np.radians(d.row[52])),np.cos(np.radians(d.row[52]))]<0:
        right=-right
    forward=np.array([right[1],-right[0]])
    delta=recover(uv,D)-recover(project(1,car,D),D)
    local=np.array([right,forward])@delta
    return uv,local,np.degrees(np.arctan2(*local))

def capture(camera,D):
    rays_cam,invalid=rays(camera)
    R=m.to_scene@attitude(D)@d.mount[camera]
    rays_world=rays_cam@R.T.astype('f')
    pi=np.argmax(np.abs(rays_world),axis=2)
    val=np.take_along_axis(rays_world,pi[:,:,None],axis=2)[:,:,0]
    face=pi+3*(val<0)
    x,y,z=np.moveaxis(rays_world,2,0)
    # Basis vectors are shared by opposite faces up to a sign.
    u=np.choose(face,[-y,x,-x,y,-x,x])
    v=np.choose(face,[z,z,y,z,z,y])
    f=(.986*g.W*.5)/np.abs(val)
    xx=g.W*.5-.5+u*f
    yy=g.W*(face+.5)-.5-v*f
    rgb=cv2.remap(cube(camera),xx.astype('f'),yy.astype('f'),cv2.INTER_LINEAR)
    rgb[invalid]=[229,221,205]
    return Image.fromarray(rgb)

@lru_cache(3)
def fixed(i):
    return capture(i,m.aircraft(40.))

def prepare():
    for i in range(3):fixed(i)

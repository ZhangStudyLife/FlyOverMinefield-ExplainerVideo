"""Replay the three detection streams and the matching flight-controller outputs."""
import numpy as np
from trimesh.transformations import euler_matrix

bias = 0.4068566800
models = np.loadtxt('assets/flight89/calibration.csv',delimiter=',',skiprows=1)

def rotation(row):
    r,p,y = np.radians(row[58:61])
    return euler_matrix(r,p,y+bias)[:3,:3]

def project(row,camera,uv):
    m = models[camera]
    fx,fy,cx,cy,xi,a = m[:6]
    x,y = ((np.asarray(uv)-[cx,cy])/[fx,fy]).T
    rr = x*x+y*y
    inside = 1-(2*a-1)*rr
    z = (1-a*a*rr)/(a*np.sqrt(np.maximum(0,inside))+1-a)
    k = (z*xi+np.sqrt(z*z+(1-xi*xi)*rr))/(z*z+rr)
    rot = rotation(row)
    origin = rot@m[15:]
    ray = np.stack((x*k,y*k,z*k-xi),axis=-1)@(rot@m[6:15].reshape(3,3)).T
    length = (row[57]*.001-origin[2])/np.maximum(ray[...,2],.0001)
    xy = origin[:2]+ray[...,:2]*length[...,None]
    return xy,(inside>=0)&(length<15)

def features(row,camera):
    offset = 1+camera*10
    for i in [offset,offset+3,offset+6]:
        lamp = i==offset+6
        if row[i]!=-999 and row[i+2+lamp]>0:
            yield lamp,row[i:i+2],row[i+2:i+4]

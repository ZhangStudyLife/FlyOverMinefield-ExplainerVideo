"""Two simultaneous beacons, camera model, and the four follow corrections."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
import flight
import race_data as test

row=test.table('cameras')
cameras=row[1:31].reshape(3,10)
models=flight.models
mount=test.mount
height=row[57]/1000
R=flight.rotation(row)
# A = Front + Centre. B = Centre + Rear. I61 selects B.
def detections():
    observations=[]
    bridges={}
    for i in range(3):
        for lamp,uv,extra in flight.features(row,i):
            xy,valid=flight.project(row,i,uv)
            assert valid
            if lamp:
                direction=np.deg2rad(extra[0])
                axis=extra[1]*.5*np.array([np.cos(direction),np.sin(direction)])
                ends,ok=flight.project(row,i,np.array([uv-axis,uv+axis]))
                assert ok.all()
                right=ends[1]-ends[0]
                right/=np.linalg.norm(right)
                yaw=np.deg2rad(row[52])
                if right@[-np.sin(yaw),np.cos(yaw)]<0:
                    right=-right
                bridges[i]=(xy,right)
            else:
                observations.append((i,xy,uv))
    return observations,bridges

observations,bridges=detections()
anchors=np.array([xy for i,xy,_ in observations if i==1])
groups=[[],[]]
for i,xy,uv in observations:
    distance=np.linalg.norm(anchors-xy,axis=1)
    assert distance.min()<.35
    groups[np.argmin(distance)].append((i,xy,uv))
centers=np.array([np.mean([xy for i,xy,uv in group],axis=0) for group in groups])
bridge=np.mean([xy for xy,right in bridges.values()],axis=0)

def pair(group):
    # Three_Camera_UpdateBeaconPair prefers a common camera, then distance.
    valid=[]
    for i,xy,_ in group:
        for j,(car,xaxis) in bridges.items():
            d=xy-car
            length=np.linalg.norm(d)
            if .2<=length<=6:
                valid.append((i!=j,length,i,j,d,xaxis))
    return min(valid,key=lambda x:x[:2])

pairs=[pair(group) for group in groups]
dist=np.array([x[1] for x in pairs])
selected=int(row[61])
_,distance,ci,cj,delta,right=pairs[selected]
forward=np.array([right[1],-right[0]])
local=np.array([right,forward])@delta
command=row[55:57]
speed=np.linalg.norm(command)
angle=np.degrees(np.arctan2(*command))
pixel=cameras[1,3:5]
focal=models[1,:2]
principal=models[1,2:4]
norm,mz,k,ray=test.camera_ray(1,pixel)
body=mount[1]@ray
world=R@body
length=height/world[2]
land=length*world[:2]
def projection_center(roll,pitch):
    # ProjectionCenter_Update100Hz uses the attitude aligned to the image.
    return np.array([-.20+1.325*roll,-4.63+1.334*pitch])

turn=test.turn
def terms(r):
    a=np.deg2rad(r[39])
    return np.array([.24*r[24],.09*r[26],
                     4.5*(r[34]*np.cos(a)+r[35]*np.sin(a)),
                     3.5*r[36]*np.cos(a)])

# Interpolate the independent 100 Hz data in the time domain, never duplicate
# a low-rate rendered frame. Freeze the example in the last panel at row 142.
clock=PchipInterpolator([63.5,65.55,67.28,68.23,69.8,70.88,72.18,73.22,74.36,75.23,76.0,77.1,78.23,79.38,80.57,81.48,81.97],
                        [0,13,29,41,47,59,77,99,116,125,135,142,146,158,185,231,244])
def sample(t):
    return float(clock(np.clip(t,63.5,81.97)))
telemetry=CubicSpline(np.arange(len(turn)),turn)
def tick(t):
    return telemetry(sample(t))

def check():
    assert [sum(1<<i for i,p,uv in group) for group in groups]==[3,6]
    assert np.allclose(centers,row[[31,32,35,36]].reshape(2,2),atol=.003)
    assert np.linalg.norm(bridge-row[47:49])<.003
    assert ci==cj==1 and selected==np.argmin(dist)==1
    assert np.linalg.norm(land-anchors[1])<1.e-7
    assert np.linalg.norm(local/distance*2-command)<.001
    assert max(abs(terms(x).sum()-x[40]) for x in turn)<.00001
    print('centers',centers,'car',bridge,'dist',dist)
    print('center points',anchors,'pair delta',delta,'carxy',local,'vel',command,'deg',angle)
    print('pixel',pixel,'track ref',projection_center(*row[58:60]),'ds',norm,mz,k,ray)
    print('body',body,'world',world,'lambda',length,'ground',land)
    print('bank',terms(turn[142]),terms(turn[142]).sum())

if __name__=='__main__':
    check()

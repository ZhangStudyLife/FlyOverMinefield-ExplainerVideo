"""Data for the long take. The four logs are separate experiments."""
from pathlib import Path
from math import atan2, degrees, sin, cos, pi
import numpy as np
from scipy.signal import lfilter, freqz
from scipy.integrate import cumulative_trapezoid
import flight

ROOT=Path('assets/flight89')
def table(name):
    return np.loadtxt(ROOT/(name+'.csv'),delimiter=',',skiprows=1)
peaks=table('spectrum')
turn=table('turn')
height=table('height')
gyro=table('gyro_z')

# Match IMUBiquad_InitNotch and IMUBiquad_InitLPF, including sin(w)/(2Q).
def coefficients(hz,q,notch=False):
    w=2*pi*hz/1000
    k=sin(w)/(2*q)
    b=[1,-2*cos(w),1] if notch else np.array([.5,1,.5])*(1-cos(w))
    return np.asarray(b)/(1+k),np.array([1+k,-2*cos(w),1-k])/(1+k)
notch=coefficients(300,300/180,True)
low=coefficients(80,.70710678)
ms=np.arange(gyro[0,0],gyro[-1,0]+1)
original=np.interp(ms,*gyro.T)
filtered=lfilter(*low,lfilter(*notch,original))
window=(ms>=337233)&(ms<337483)
before,after=original[window],filtered[window]
freq=np.arange(501)
response=[abs(freqz(*coef,worN=freq,fs=1000)[1]) for coef in (notch,low)]

# A recorded set of corrected ToF readings. The current estimator uses a
# 120 mm consensus gate. Apply the normal update to an illustrative prior.
heights=height[height[:,0]==62704][0,7:11]
consensus=heights[abs(heights-np.median(heights))<=120]
tof=consensus.mean()
prior=1007.
corrected=prior+.8*np.clip(tof-prior,-180,180)

models=flight.models
mount=models[:,6:15].reshape(3,3,3)

def camera_ray(i,uv):
    fx,fy,cx,cy,xi,alpha=models[i,:6]
    m=(np.asarray(uv)-[cx,cy])/[fx,fy]
    r2=np.dot(m,m)
    mz=(1-alpha**2*r2)/(alpha*np.sqrt(1-(2*alpha-1)*r2)+1-alpha)
    k=(mz*xi+np.sqrt(mz*mz+(1-xi*xi)*r2))/(mz*mz+r2)
    ray=np.r_[m*k,k*mz-xi]
    return m,mz,k,ray

# A continuous 100 Hz turn from another flight. Integrate the *measured*
# forward speed along the car heading, rotating the entire run into the set.
heading=np.unwrap(np.deg2rad(turn[:,37]+90))
planar=np.column_stack((np.sin(heading),np.cos(heading)))*turn[:,29,None]
xy=cumulative_trapezoid(planar,turn[:,0]/1000,initial=0,axis=0)
xy-=xy[41]

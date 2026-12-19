"""Render 188 x 120 teaching exposures and run the image board's scalar detector.

The log contains feature centres, areas and lamp axes, not synchronized images.
These frames reconstruct the light sources on the 3D backdrop. The movie shows
the two foreground masks together before distinguishing the tracked car strip.
"""
from functools import lru_cache
from pathlib import Path
import ctypes as ct
import subprocess
import numpy as np
import cv2
from PIL import Image
import relay_data as data
import relay_optics as eyes

@lru_cache(1)
def detector():
    dll=Path('cache/relay_image.dll')
    subprocess.run(['gcc','-O2','-std=c11','tools/detector.c','-shared','-lm','-o',str(dll)],
                   check=True)
    function=ct.CDLL(str(dll.resolve())).segment
    function.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_void_p]
    function.restype=None
    return function

@lru_cache(3)
def plates(i):
    color=np.array(eyes.fixed(i).resize((188,120),Image.Resampling.LANCZOS))
    luma=cv2.cvtColor(color,cv2.COLOR_RGB2GRAY).astype(float)
    y,x=np.mgrid[-60:60,-94:94]
    candidates=data.cameras[i]
    # A short exposure leaves the emitters visible, even on a white diffuser.
    irradiance=np.zeros_like(luma)
    for start in (0,3):
        u,v,area=candidates[start:start+3]
        if area<=0:continue
        r2=(x-u)**2+(y-v)**2
        width=area/np.pi
        irradiance+=287*np.exp(-1.29*r2/width)
    if candidates[9]>0:
        u,v,angle,length=candidates[6:]
        a=np.deg2rad(angle)
        across=abs((x-u)*np.sin(a)-(y-v)*np.cos(a))
        along=abs((x-u)*np.cos(a)+(y-v)*np.sin(a))
        atten=np.maximum(0,along-length*.5+.72)**2+np.maximum(0,across-.98)**2
        irradiance+=265*np.exp(-atten/.74)
    mono=np.clip(luma*.052+irradiance,0,255).astype('uint8')
    mask=np.empty_like(mono)
    result=np.zeros(15,dtype='f')
    detector()(mono.ctypes.data,mask.ctypes.data,result.ctypes.data)
    # The greyscale view has an expanded display range; the detector always
    # receives the linear short exposure above, with no display tone curve.
    grey=np.uint8(np.clip(255*(mono/255.)**.375,0,255))
    return Image.fromarray(grey).convert('RGB'),Image.fromarray(mask).convert('RGB'),result

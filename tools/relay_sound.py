import subprocess
import numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io.wavfile import write
RATE=44100
DURATION=89.4
def score():
    data=subprocess.check_output(['ffmpeg','-loglevel','error','-i','assets/music.mp3',
                                  '-ar',str(RATE),'-ac','2','-f','f32le','-'])
    x=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    # Identical vocals and beat at 21 and 52 seconds. Overlap both stereo channels.
    a,b=21*RATE,52*RATE
    n=RATE//2
    fade=(.5-.5*np.cos(np.linspace(0,np.pi,n)))[:,None]
    blend=x[b:b+n]*(1-fade)+x[a:a+n]*fade
    full=np.vstack([x[:b],blend,x[a+n:]]).astype('<f4')
    assert abs(len(full)/RATE-DURATION)<.05
    return full

def soundtrack():
    music=score()
    x=np.zeros((round(RATE*DURATION),2),dtype=np.float32)
    x[:len(music)]=music
    n=round(83*RATE)
    t=np.arange(n,len(x))/RATE
    def ramp(lo,hi):
        u=np.clip((t-lo)/(hi-lo),0.,1.)
        return .5-.5*np.cos(u*np.pi)
    # Let the syllable ring over the final chord. Drop the start of the next
    # vocal pickup. Reflections contain only the existing music.
    tail=x[n:].copy()
    tail*=((1-.16*ramp(83.34,85.48))*(1-.56*ramp(85.45,87.98))*(1-ramp(87.67,88.18)))[:,None]
    send=tail*(ramp(85.2,87.34)*.56)[:,None]
    for c in range(2):
        rng=np.random.default_rng(300+c)
        offset=np.arange(round(1.95*RATE))/RATE
        ir=rng.standard_normal(len(offset))*np.exp(-offset*3.65)
        ir[:round(.027*RATE)]=0
        ir/=np.linalg.norm(ir)
        for time,gain in [(.085,.38),(.172,.28),(.343,.36),(.689,.18)]:
            ir[round((time+.002*c)*RATE)]+=gain
        wet=fftconvolve(send[:,c],ir)[:len(t)]
        wet=sosfilt(butter(2,[156,5770],fs=RATE,btype='bandpass',output='sos'),wet)
        tail[:,c]+=wet*.71
    x[n:]=tail*(1-ramp(87.98,89.36))[:,None]
    x[:882]*=(.5-.5*np.cos(np.linspace(0,np.pi,882)))[:,None]
    x*=.926/np.max(abs(x))
    write('cache/relay.wav',RATE,x)

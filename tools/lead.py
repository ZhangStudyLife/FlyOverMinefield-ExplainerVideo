from math import pi,sin
import numpy as np
import daylight as g
from daylight import draw,rod,T,mix
dark=(.185,.17,.14)

class BraidedLead:
    """Two leads and a twisted signal pair, following a fixed-length free span."""
    def __init__(self):
        self.u=np.linspace(0,1,88)[:,None]
        th=np.linspace(0,2*pi,9)
        self.cos=np.cos(th)[None,:,None]
        self.sin=np.sin(th)[None,:,None]
        self.indices=np.array([[i*9+k+j for j in [0,1,9,1,10,9]]
                              for i in range(len(self.u)-1) for k in range(8)]).ravel()
        self.buffer=g.ctx.buffer(reserve=len(self.indices)*4*9*4,dynamic=True)
        g.geo['loom']=(g.ctx.vertex_array(g.shadow,[(self.buffer,'3f 24x','p')]),
                       g.ctx.simple_vertex_array(g.main,self.buffer,'p','n','c'))

    def sleeve(self,t):
        tangent=np.gradient(self.line,axis=0)
        tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
        e=np.cross(tangent,[0,1,.21])
        e/=np.linalg.norm(e,axis=1,keepdims=True)
        f=np.cross(tangent,e)
        normal=e[:,None,:]*self.cos+f[:,None,:]*self.sin
        twist=2*pi*self.u*(12+.075*sin(t))
        tw=np.sin(twist)*e+np.cos(twist)*f
        pieces=[]
        for offset,radius,color in [(e*.0018,.0015,(.92,.206,.054)),(-e*.00137,.00163,(.17,.155,.132)),
                     (f*.00255+tw*.00086,.00086,(.96,.78,.45)),(f*.00255-tw*.00086,.00086,(.25,.23,.196))]:
            path=self.line+offset
            positions=path[:,None]+radius*normal
            data=np.concatenate([positions,normal,np.broadcast_to(color,normal.shape)],axis=2)
            pieces.append(data.reshape(-1,9)[self.indices])
        self.buffer.write(np.vstack(pieces).astype('f').tobytes())
        draw('loom',T())
        for u in (.018,.16,.34,.51,.69,.84,.984):
            rod(self.point(u-.0045),self.point(u+.0045),.00425,dark,True)
    def point(self,u):
        x=np.clip(u,0,1)*(len(self.line)-1)
        i=min(len(self.line)-2,int(x))
        return mix(self.line[i],self.line[i+1],x-i)

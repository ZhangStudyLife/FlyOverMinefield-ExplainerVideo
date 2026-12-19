from studio_models import (racer,panel,rounded,part,add,box,ring,rod,cyl,fastener,save,
                           graphite,rubber,titanium,brass,jade,cream,oxide,silver,copper,pi,sin,cos)
import numpy as np

def guide():
    racer()
    # The national part is upside down in the exported SolidWorks datum.
    arm=part('引线装置v3.1.glb')
    add(arm,(-66.4447,112.45,67.0),cream,(pi,0,0))
    for s in [-1,1]:
        box((s*50,16,47),(24,20,10),graphite)
        fastener(50*s,16,68,3.6)
        for z in [84,168,239]:
            cyl((s*10.6,17,z),.91,12,titanium)
    for z,r in [(76,13.4),(171,11.7),(235,11.6),(272,7.9)]:
        ring((0,17,z),r,1.65,3.0,oxide)
        ring((0,17,z+2.4),r-.05,1.55,1.1,titanium)
    for i in range(6):
        cyl((0,17,285+i*1.65),6.55-.51*i,1.32,rubber)
    # Both leads run up the guide; the flexible section starts at the grommet.
    for side,col in [(1,oxide),(-1,rubber)]:
        pts=[(side*31,13,46),(side*16,12,51),(side*3.4,5,65),
             (side*2.2,6,76),(side*2.2,6,230),(side*1.6,11,280),(side*1.2,17,294)]
        for a,b in zip(pts,pts[1:]):
            rod(a,b,1.38,col)
    save('SwiftGuide')


if __name__=='__main__':
    guide()

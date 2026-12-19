"""Generate the film meshes. Construction dimensions in mm, GLB output in metres (Z up)."""
from pathlib import Path
import numpy as np
import trimesh as tm
from math import pi,cos,sin
from trimesh.transformations import euler_matrix as rot
root=Path('models/national')
navy='182942';carbon='304763';edge='8cabbf';metal='adcada';ice='dcecf0'
copper='de7845';lime='abd84f';pcb='106363';cyan='38ecff';gold='ffc462';red='ff4936'
scene=tm.Scene()
def add(m,p,c,r=(0,0,0),tag='body'):
    m=m.copy().apply_transform(rot(*r)).apply_translation(p)
    m.visual.face_colors=list(bytes.fromhex(c))+[255]
    scene.add_geometry(m,geom_name=tag+'_'+c+'_'+str(len(scene.geometry)))
def box(p,size,c,r=(0,0,0),tag='body'): add(tm.creation.box(size),p,c,r,tag)
def cyl(p,rad,h,c,r=(0,0,0),tag='body',n=40):
    add(tm.creation.cylinder(rad,h,sections=n),p,c,r,tag)
def ring(p,rad,w,h,c,r=(0,0,0),tag='body'):
    add(tm.creation.annulus(rad-w,rad,h,sections=80),p,c,r,tag)
def rod(a,b,w,c):
    add(tm.creation.cylinder(radius=w,segment=[a,b],sections=8),(0,0,0),c)
def part(name): return tm.load_scene((root/name if name.endswith('.glb') else next(root.glob(name+'*.glb')))).to_geometry().apply_scale(1000)
def save(name):
    global scene
    scene.apply_scale(.001)
    scene.export('models/'+name+'.glb')
    print(name,len(scene.geometry))
    scene=tm.Scene()
def board(x,y,z,w,h):
    box((x,y,z),(w,h,1.6),pcb)
    box((x,y,z+1.6),(w*.37,h*.4,1.8),navy)
    for i in range(8):
        for side in [-1,1]:
            box((x+(i-3.5)*w/10,y+side*h*.37,z+1.4),(w*.055,2,1.4),gold if i==0 else metal)
    for s in [-1,1]:
        box((x+s*w*.39,y,z+2),(3,h*.5,2.5),carbon)
    cyl((x+w*.29,y,z+1),1,1,cyan)

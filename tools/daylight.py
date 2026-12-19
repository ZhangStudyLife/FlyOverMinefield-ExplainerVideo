"""Warm daylight miniature stage. Coordinates are metres, Z up."""
import sys
from math import pi,cos,sin
from functools import lru_cache
import numpy as np
import trimesh as tm
import moderngl as gl
from trimesh.transformations import euler_matrix
from PIL import Image,ImageDraw,ImageFont
import cv2
test = '--test' in sys.argv
S = 1 if test else 2
W,H = 540*S,960*S
ctx = gl.create_standalone_context()
frame = ctx.framebuffer(ctx.renderbuffer((W,H),components=3,samples=4),ctx.depth_renderbuffer((W,H),samples=4))
rgb=ctx.texture((W,H),3)
zmap=ctx.depth_texture((W,H))
zmap.compare_func=''
resolved = ctx.framebuffer(rgb,zmap)
final = ctx.simple_framebuffer((W,H),components=3)
focus = ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(2.*uv-1.,0.,1.);
}
""",fragment_shader="""#version 330
uniform sampler2D pic,zbuf;
uniform float nearplane,dist;
in vec2 uv;
out vec4 frag;
void main(){
 float z=texture(zbuf,uv).r;
 float delta=abs(1.-dist*(1.00005-z)/nearplane);
 float radius=clamp((delta-.062)*.023,0.,.012)*(1.-smoothstep(.06,2.75,dist));
 vec3 col=texture(pic,uv).rgb;
 if(radius>.0008){
  vec2 v=vec2(.32,0.);
  for(int i=0;i<24;i++){
    v=mat2(-.73737,.67549,-.67549,-.73737)*v;
    vec2 p=uv+v*radius*sqrt(float(i+1))*.63*vec2(1.,.5625);
    col+=texture(pic,clamp(p,0.,1.)).rgb;
  }
  col/=25.;
 }
 col=col*1.055-.024;
 frag=vec4(col,1.);
}
""")
quad=ctx.vertex_array(focus,[])
focus['pic'].value=1
focus['zbuf'].value=2
depth = ctx.depth_texture((2048,2048))
depth.compare_func = ''
depth.repeat_x=depth.repeat_y=False
shadows = ctx.framebuffer(depth_attachment=depth)
ctx.enable(gl.DEPTH_TEST)
vert = """#version 330
in vec3 p,n,c;
uniform mat4 vp,M;
uniform float spin;
uniform bool counterrotating;
out vec3 P,N,C;
out vec3 objectP;
void main(){
 vec3 a=p,b=n;
 objectP=p;
 if(spin!=0.){
   vec2 hub=spin<0.?vec2(sign(p.x)*.075,-.0597):sign(p.xy)*.06;
   float phase=counterrotating && spin>0.?spin*sign(p.x*p.y):spin;
   mat2 r=mat2(cos(phase),sin(phase),-sin(phase),cos(phase));
   a.xy=hub+r*(a.xy-hub); b.xy=r*b.xy;
 }
 P=(M*vec4(a,1)).xyz;
 N=mat3(M)*b; C=c;
 gl_Position=vp*vec4(P,1);
}
"""
shadow = ctx.program(vertex_shader=vert,fragment_shader="""#version 330
void main(){}
""")
main = ctx.program(vertex_shader=vert,fragment_shader="""#version 330
in vec3 P,N,C;
in vec3 objectP;
uniform vec3 eye,tint,car,air;
uniform vec3 beacon0,beacon1;
uniform int mode;
uniform mat4 sun;
uniform sampler2D tex;
uniform float scale,opacity,studio;
out vec4 color;
float hash(vec2 p){return fract(sin(dot(p,vec2(12.94,73.35)))*43758.5453);}
float clothNoise(vec2 p){
 vec2 i=floor(p),f=fract(p);
 f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
            mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float crease(float x,float w){
 return 1.-smoothstep(.0,w,abs(x));
}
float amber(vec3 src){
 vec3 d=P-vec3(src.xy,.008);
 return src.z*exp(-29.*dot(d,d));
}
float lines(vec2 p,float w);
vec3 fabric(vec2 p,vec3 v){
 float footprint=max(length(dFdx(p)),length(dFdy(p)));
 float n=clothNoise(p*2.8);
 float longfold=clothNoise(p*vec2(2.8,12.) + n*2.);
 vec2 seam=fract((p+vec2(.16,.55))/vec2(1.69,2.2))-.5;
 float wrinkle=seam.x+.019*(longfold-.5);
 float gather=seam.y+.009*sin(16.*p.x+4.*n);
 float k= .063*crease(wrinkle-.010,.014)-.084*crease(wrinkle,.012)
         +.046*crease(gather-.007,.013)-.056*crease(gather,.009);
 k+=.025*sin(76.*wrinkle+2.*longfold)*crease(wrinkle,.089);
 k+=.021*sin(137.*gather+8.*n)*crease(gather,.074);
 float cut=abs(p.y-.42*p.x+.29+1.7*(n-.5)*.07);
 k+=.062*(crease(cut-.016,.012)-crease(cut,.019))*crease(p.x-1.,1.15);
 k+=.03*(n-.5)+.032*(longfold-.5)+.025*(clothNoise(p*157.)-.5);
 float grain=(sin(1478.*p.x)*cos(1630.*p.y)+sin(1894.*p.y))*(1.-smoothstep(.00045,.0026,footprint));
 k+=.01*grain;
 vec3 base=mix(vec3(.202,.335,.579),vec3(.285,.436,.675),.35+.42*n);
 base+=(k+.046*pow(1.-v.z,2.))*vec3(.94,1.,1.06);
 float edge=max(abs(p.x),abs(p.y));
 float tape=crease(edge-2.93,.014)+crease(abs(p.y+2.40),.011)*smoothstep(-2.82,-2.49,p.x);
 base=mix(base,vec3(.09,.135,.242),tape*.85);
 if(edge>3.05){
   vec2 q=p*vec2(1.,6.);
   q.x+=fract(floor(q.y)*.618);
   base=vec3(.82,.64,.439)+.057*hash(floor(q))-.12*lines(q,1.2);
 }
 base*=1.-.54*exp(-dot(p-car.xy,p-car.xy)*77.)-.066*exp(-dot(p-air.xy,p-air.xy)*9.);
 return base;
}
float lines(vec2 p,float w){
 vec2 g=abs(fract(p-.5)-.5)/max(fwidth(p),vec2(.000001));
 return 1.-smoothstep(.0,w,min(g.x,g.y));
}
float shade(vec3 n){
 vec3 u=(sun*vec4(P+n*scale*.00022,1)).xyz*.5+.5;
 if(max(abs(u.x-.5),abs(u.y-.5))>.49)return 0.;
 float k=0.;
 for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){
   float z=texture(tex,u.xy+vec2(i,j)*.00057).r;
   k+=smoothstep(.00005,.00020,u.z-z);
 }
 return k/9.;
}
void main(){
 vec3 n=normalize(N),v=normalize(eye-P),l=normalize(vec3(-.55,-.38,1));
 if(dot(v,n)<0.)n=-n;
 vec3 albedo=C;
 if(mode==1){
    vec2 p=P.xy;
    albedo=vec3(.876,.852,.791);
    float k=max(abs(p.x),abs(p.y));
    albedo-=.047*lines(p,1.25);
    albedo-=.027*lines(p*10.,.74);
    albedo-=.14*(1.-smoothstep(.0,.0018,abs(length(p-round(p))-.018)));
    albedo+=.008*(hash(floor(p*750.))-.5);
    if(k>2.91 && k<2.945)albedo=vec3(.84,.28,.12);
    if(k>3.0){
       vec2 uv=p*vec2(1.,5.);
       uv.x+=fract(floor(uv.y)*.382);
       albedo=vec3(.8,.64,.45)+.048*hash(floor(uv))-.13*lines(uv,2.)+.011*sin(uv.y*89.+sin(uv.x*13.));
    }
    albedo*=1.-.43*exp(-dot(p-car.xy,p-car.xy)*78.)-.12*exp(-dot(p-air.xy,p-air.xy)*10.);
 }else if(mode==2){albedo=tint;}
 else if(mode==3){color=vec4(tint,1);return;}
 else if(mode==4){albedo=vec3(.865,.831,.753);}
 else if(mode==5){albedo=tint;}
 else if(mode==6){albedo=fabric(P.xy,v);}
 else if(mode==7){
    float r=length(objectP.xy);
    vec3 led=mix(vec3(1.,.96,.66),vec3(1.,.39,.045),smoothstep(.08,.74,r));
    vec3 shell=vec3(.96,.947,.898)-.038*pow(r,3.);
    color=vec4(mix(shell,led,tint.r*(1.-smoothstep(.56,.97,r))),1.);
    return;
 }
 else if(mode==8){
    albedo=tint+.022*sin(P.x*77.+P.y*72.+sin(P.z*7.))+.019*clothNoise(P.xy*28.);
 }
 float occlusion=1.-shade(n)*.49;
 float d=max(dot(l,n),0.);
 float spec=pow(max(0.,dot(n,normalize(v+l))),48.);
 float rim=pow(1.-max(0.,dot(n,v)),3.);
 vec3 col=albedo*(vec3(.60,.59,.57)+.13*n.z+vec3(.38,.365,.342)*d)*occlusion;
 if(mode==0 && n.z<0.)col+=vec3(.092,.088,.074)*(-n.z);
 if(studio>0. && mode==0){
    float under=smoothstep(.0,.9,-n.z);
    float bounce=pow(max(dot(n,v),0.),.65);
    col+=studio*(.056*bounce+.022+under*(albedo*.58+.04*bounce));
 }
 if(mode!=1 && mode!=6)col+=vec3(1,.98,.89)*(.24*spec*occlusion+.105*rim);
 if(mode==6)col+=vec3(.086,.086,.11)*pow(max(0.,dot(n,normalize(v+l))),12.);
 if(studio>0. && (mode==6 || mode==0)){
    float lamp=amber(beacon0)+amber(beacon1);
    col+=vec3(1.,.46,.063)*lamp*(mode==6?.76:.25);
 }
 float fog=smoothstep(2.25,8.5,distance(eye,P))*(1.-.72*studio);
 color=vec4(mix(col,vec3(.974,.952,.891),fog*.72),opacity);
}
""")

def unit(x):
    return x/max(np.linalg.norm(x),1e-10)
def mix(a,b,q):
    return np.asarray(a)*(1-q)+np.asarray(b)*q
def ease(t,a,b):
    q=max(0,min(1,(t-a)/(b-a)))
    return q*q*(3-2*q)
def T(p=(0,0,0),r=(0,0,0)):
    m=euler_matrix(*r)
    m[:3,3]=p
    return m
def transform(m,p):
    return m[:3,:3]@p+m[:3,3]
def matrix(prog,name,m):
    prog[name].write(np.asarray(m.T,'f').tobytes())

geo={}
def mesh(name,entries):
    rows=[]
    for m,col in entries:
        rows.append(np.column_stack((m.triangles.reshape(-1,3),np.repeat(m.face_normals,3,axis=0),np.tile(col,(len(m.faces)*3,1)))))
    buf=ctx.buffer(np.vstack(rows).astype('f').tobytes())
    geo[name]=(ctx.vertex_array(shadow,[(buf,'3f 24x','p')]),ctx.simple_vertex_array(main,buf,'p','n','c'))
def load_model(name):
    scene=tm.load_scene('models/'+name+'.glb')
    groups={}
    for node in scene.graph.nodes_geometry:
        m,k=scene.graph[node]
        tag,col,_=k.split('_')
        groups.setdefault(name if tag=='body' else tag,[]).append((scene.geometry[k].copy().apply_transform(m),np.array(list(bytes.fromhex(col)))/255))
    for k,entries in groups.items():
        mesh(k,entries)
for k,m in [('box',tm.creation.box()),('dot',tm.creation.icosphere(subdivisions=1)),('tube',tm.creation.cylinder(1,1,sections=12)),('ring',tm.creation.annulus(.978,1,.006,sections=96)),('disk',tm.creation.cylinder(1,1,sections=80))]:
    mesh(k,[(m,[1,1,1])])

queue=[]
def draw(name,m,mode=0,color=(1,1,1),spin=0):
    queue.append((geo[name],np.asarray(m.T,'f').tobytes(),mode,tuple(color),float(spin)))
def solid(name,p,size,col,lit=True):
    m=np.diag([*size,1.])
    m[:3,3]=p
    draw(name,m,2 if lit else 3,col)
def orb(p,r,col):
    solid('dot',p,(r,r,r),col,False)
def circle(p,r,col):
    solid('ring',p,(r,r,r),col,False)
def rod(a,b,r,col,lit=False):
    z=b-a
    if z@z<1e-14:return
    x=unit(np.cross(z,[.03,1,.055]))
    y=unit(np.cross(z,x))
    m=np.eye(4)
    m[:3,:3]=np.array([r*x,r*y,z]).T
    m[:3,3]=(a+b)*.5
    draw('tube',m,2 if lit else 3,col)
def arrow(a,b,r,col):
    u=unit(b-a)
    v=unit(np.cross(u,[.07,0,1]))
    rod(a,b,r,col)
    for j in [-1,1]:
        rod(b,b+(-u*7+v*j*3.4)*r,r,col)

def view(eye,aim):
    z=unit(eye-aim)
    x=unit(np.cross([0,0,1],z))
    m=np.eye(4)
    m[:3,:3]=[x,np.cross(z,x),z]
    m[:3,3]=-m[:3,:3]@eye
    return m
def camera(aim,dist,az,el,center_y=480):
    global vp,eye,sun,scale
    eye=aim+dist*np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
    near=min(.014,.04*dist)
    focus["nearplane"].value=near
    focus["dist"].value=dist
    vp=np.array([[1.72*H/W,0,0,0],[0,1.72,center_y/480-1,0],[0,0,-1.0001,-2*near],[0,0,-1,0]])@view(eye,aim)
    scale=max(.16,dist*.87)
    sun=np.diag([1/scale,1/scale,-.2/max(1,scale),1])@view(aim+np.array([-.55,-.38,1])*2.5,aim)
    sun[2,3]-=.60/max(1,scale)
def screen(p):
    a=vp@np.r_[p,1]
    return a[:2]/max(.000001,a[3])*[270,-480]+[270,480]
def render(car,air,shutter=False):
    shadow['counterrotating'].value=shutter
    main['counterrotating'].value=shutter
    shadows.use()
    shadows.clear()
    matrix(shadow,'vp',sun)
    for pair,m,mode,col,spin in queue:
        if mode in (1,3,6,7):continue
        shadow['M'].write(m)
        shadow['spin'].value=spin
        pair[0].render()
    frame.use()
    frame.clear(.967,.95,.904)
    matrix(main,'vp',vp)
    matrix(main,'sun',sun)
    main['eye'].value=tuple(eye)
    main['car'].value=tuple(car)
    main['air'].value=tuple(air)
    main['scale'].value=scale
    depth.use(0)
    main['opacity'].value=1.
    for pair,m,mode,col,spin in queue:
        if shutter and spin:continue
        main['M'].write(m)
        main['spin'].value=spin
        main['mode'].value=mode
        main['tint'].value=col
        pair[1].render()
    if shutter:
        # Integrate the rotor silhouettes over a short exposure. Depth against
        # the airframe stays active while the blades sweep through the arc.
        ctx.enable(gl.BLEND)
        ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        frame.depth_mask=False
        main['mode'].value=0
        for pair,m,mode,col,spin in queue:
            if not spin:continue
            main['M'].write(m)
            for offset in (-.32,.32,-.24,.24,-.16,.16,-.08,.08,0.):
                main['opacity'].value=.38 if offset==0 else .095
                main['spin'].value=spin+offset
                pair[1].render()
        frame.depth_mask=True
        ctx.disable(gl.BLEND)
    queue.clear()
    ctx.copy_framebuffer(resolved,frame)
    rgb.use(1)
    zmap.use(2)
    final.use()
    ctx.disable(gl.DEPTH_TEST)
    quad.render(vertices=3)
    ctx.enable(gl.DEPTH_TEST)
    return np.frombuffer(final.read(components=3,alignment=1),np.uint8).reshape(H,W,3)[::-1].copy()

@lru_cache(None)
def font(name,size):
    try:
        return ImageFont.truetype(name,round(S*size))
    except OSError:
        fallback = 'msyhbd.ttc' if 'Bold' in name else 'msyh.ttc'
        return ImageFont.truetype(fallback,round(S*size))

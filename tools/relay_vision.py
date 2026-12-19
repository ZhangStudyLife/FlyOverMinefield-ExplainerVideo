"""From the three physical lenses to the two-dimensional velocity command."""
from math import pi,cos,sin,atan2
import numpy as np
import cv2
from PIL import Image
from race_art import INK, RUST, PURPLE, PINE, PAPER, CREAM, MUTE, DIM, ACCENTS, S, tint, envelope, pt
from daylight import screen, ease, mix, unit
import relay_data as d
import relay_motion as m
import relay_optics as eyes
from relay_binary import plates
from relay_rig import loom
from relay_intro import badge

def ring(a,pos,r,color):
    a.ring(pos,r,PAPER,4)
    a.ring(pos,r,color,1.8)

def reveal(first,second,progress):
    if progress<=0:return first
    if progress>=1:return second
    # One sweep across all three views. Detections stay in the same positions.
    w,h=first.size
    x=round(progress*(w+12))-6
    mask=np.broadcast_to(np.uint8(255*np.clip((x+6-np.arange(w))/12,0,1)),(h,w)).copy()
    return Image.composite(second,first,Image.fromarray(mask))

def bridge(a,point,angle,length,scale):
    co=np.deg2rad(angle)
    axis=np.array([cos(co),sin(co)])
    across=np.array([-axis[1],axis[0]])
    radius=length*scale*.5+6
    ends=[point+axis*u*radius+across*v*6.7 for u,v in [(1,1),(-1,1),(-1,-1),(1,-1),(1,1)]]
    a.line(ends,CREAM,3.7)
    a.line(ends,'#0c9969',2.15)

def view_strip(a,t,D,tags):
    film=tags['film']
    zoom=ease(t,37.19,38.18)
    back=1-ease(t,42.39,43.03)
    gray=ease(film,35.68,36.21)
    binary=ease(film,36.93,37.39)
    mark=ease(film,37.56,37.94)
    live=ease(t,37.29,38.08)
    for i in [0,2,1]:
        q=ease(t,35.61+i*.157,36.56+i*.157)
        if q<=.012:continue
        start=screen(tags['lenses'][i])
        stop=np.array([270.,448+(i-1)*182])
        mid=i==1
        p=mix(start,stop,q)
        p=mix(p,[270,466] if mid else [270,38 if not i else 924],zoom)
        if mid:p=mix([270,466],p,back)
        scale=1.37*q*(1+(.74 if mid else -.93)*zoom)
        if not mid and zoom>.775:continue
        x,y=p-scale*np.array([94,60])
        w,h=188*scale,120*scale
        if w<3:return
        def paint(b):
            c=ACCENTS[i]
            b.box(x-4,y-4,w+8,h+8,PAPER,5,c,1.8)
            image=eyes.capture(i,D) if mid and 37.19<t<39.63 else eyes.fixed(i)
            size=round(w*S),round(h*S)
            rgb=image.resize(size,Image.Resampling.LANCZOS)
            mono,mask,det=plates(i)
            if gray>0 and live<1:
                gray_image=mono.resize(size,Image.Resampling.BILINEAR)
                rgb_mono=reveal(rgb,gray_image,gray)
                short=reveal(rgb_mono,mask.resize(size,Image.Resampling.NEAREST),binary)
                rgb=Image.blend(short,rgb,live)
            b.im.paste(rgb,pt(x,y))
            if q>.67 and zoom<.19:
                b.label(x-16,p[1],['前摄','中摄','后摄'][i],18,c,'rm',stroke=2.3)
                if film<35.68:
                    b.number(x+w+17,p[1],['A','A + B','B'][i],20,c,stroke=2.7)
                elif mark>0:
                    b.fade(mark,lambda f:f.label(x+w+16,p[1]-12 if i else p[1],
                              ['A','A、B','B'][i],17,RUST,stroke=2))
                    if det[1]:
                        b.fade(mark,lambda f:f.label(x+w+16,p[1]+17,'灯桥',16,PINE,stroke=2))
            # The rectangle follows the actual strip axis in the sensor plane.
            if q>.8 and det[1] and mark>0:
                xy=eyes.project(1,d.bridges[1][0],D) if mid else det[10:12]
                ang=det[12]
                length=det[13]
                if mid and live>0:
                    origin,right=d.bridges[1]
                    dx=eyes.project(1,origin+.09*right,D)-eyes.project(1,origin-.09*right,D)
                    ang=np.degrees(np.arctan2(dx[1],dx[0]))
                    length=mix(det[13],np.linalg.norm(dx),live)
                def highlight(z):
                    bridge(z,p+scale*xy,ang,length,scale)
                    if mid and live>.80 and t<40.44:
                        z.call(p+scale*xy-[0,6],'一字灯桥',PINE,-1,x=149,y=410,n=15,r=2.5)
                b.fade(mark*(1-ease(t,40.22,40.49)),highlight)
            if q>.78:
                for j,(cam,xy,uv) in enumerate(d.observations):
                    if cam!=i:continue
                    if mid:uv=eyes.project(1,xy,D)
                    u=p+scale*uv
                    if not y+10<u[1]<y+h-10 or t>40.42 and j==1:continue
                    def identify(z):
                        ring(z,u,7.7*scale,RUST)
                        z.number(*(u+[12.5*scale,-3*scale]),'A' if j<2 else 'B',16,RUST,stroke=1.8)
                    b.fade(max(1-gray,mark)*(1-ease(t,42.26,42.45)),identify)
            if not mid or zoom<.88:return
            b.label(270,y-25,'中摄    188 × 120',17,PINE,'mm',stroke=2.5)
            center=p+scale*d.principal
            z=m.vision_bank(t)
            ref=p+scale*d.projection_center(*(z*d.row[58:60]))
            b.line([center-[9,0],center+[9,0]],PAPER,3)
            b.line([center-[0,9],center+[0,9]],PAPER,3)
            b.call(center,'标定主点',INK,1,x=374,y=382,n=16,r=3.5)
            if t<40.44:
                b.ring(ref,8,PAPER,3.7)
                b.ring(ref,8,PINE,2)
                b.call(ref,'跟车投影中心',PINE,1,x=370,y=564,n=16,r=3)
            else:
                lamp=p+d.pixel*scale
                b.dash(lamp,center,PAPER,2,12)
                b.call(lamp+[0,9],'B 灯像素',RUST,1,x=144,y=587,n=16,r=3)
        fade=back*(1 if mid else 1-ease(zoom,.04,.72))
        a.fade(fade,paint)
    if 35.07<film<38.93:
        def legend(b):
            for j,(name,c) in enumerate([('彩色',RUST),('灰度',INK),('二值化',PINE)]):
                selected=int(gray>.45)+int(binary>.45)
                x=154+j*116
                col=c if selected==j else MUTE
                b.box(x-47,733,94,35,c if selected==j else PAPER,8)
                b.label(x,750,name,17,PAPER if selected==j else col,'mm')
                if j<2:b.arrow((x+50,750),(x+66,750),PAPER,2.25,7.5)
        a.fade(envelope(film,35.07,38.93,.28),legend)
    if 39.15<film<41.57:
        def tracking(b):
            uv,local,turn=eyes.steering(D)
            z=m.vision_bank(t)
            b.card(635,168,PINE)
            b.label(45,666,'机身俯仰',16,MUTE)
            b.number(258,666,'%+.1f°'%(z*d.row[59]),22,RUST,'rm')
            b.label(45,711,'B 灯像素',16,MUTE)
            b.number(47,760,'(%+.1f, %+.1f)'%tuple(uv),22,RUST)
            b.line([(277,653),(277,783)],DIM)
            # Same fixed lamp and car at every tilt. Reconstruct the bearing
            # from varying pixels and the measured attitude, not a held gauge.
            base=np.array([389.,773.])
            direction=np.radians(turn)
            b.dash(base,base-[0,78],MUTE,1.35,8)
            b.line([base-[23,0],base+[23,0]],PINE,6)
            b.arrow(base,base+88*np.array([sin(direction),-cos(direction)]),PINE,3.7,14)
            b.label(398,666,'左转 %.1f°'%-turn,21,PINE,'mm')
            b.label(405,707,'车前',14,MUTE)
        a.fade(envelope(film,39.15,41.57,.22),tracking)

    if 40.25<t<42.86:
        def normalize(b):
            b.card(623,180,RUST)
            b.label(46,654,'B 灯',17,RUST)
            b.number(100,654,'(−76.24, +33.37)',17)
            b.label(267,654,'主点',17,INK)
            b.number(324,654,'(−0.92, −8.55)',17)
            b.formula(270,714,r'm=(\frac{u-c_x}{f_x},\,\frac{v-c_y}{f_y})=(-0.850,\;0.472)',25,PINE)
            b.label(270,770,'焦距    88.63 px    /    88.89 px',17,MUTE,'mm')
        a.fade(envelope(t,40.25,42.86,.17),normalize)

def sphere(a,t):
    # Cross-section through the two sphere centres and measured ray.
    a.card(245,397,PURPLE)
    a.label(48,276,'双球反投影',19)
    a.formula(490,276,r'\alpha=0.843 \qquad \xi=0.082',22,PURPLE,'right')
    O=np.array([301.,395.])
    rad=158
    xi=d.models[1,4]
    O2=O-[0,rad*xi]
    def cross(v):
        return np.array([-np.linalg.norm(v[:2]),v[2]])
    v=np.r_[d.norm,d.mz]
    q=O2+rad*cross(unit(v))
    r=O+rad*cross(d.ray)
    pixel=O2+rad*np.array([-np.linalg.norm(d.norm),1])
    a.dash((301,318),(301,583),DIM,1.3)
    for center,color in [(O2,PURPLE),(O,PINE)]:
        angles=np.linspace(.22,pi-.165,141)
        for u in (.4,.7,1.):
            vertices=center+rad*np.column_stack((np.cos(angles)*u,np.sin(angles)))
            a.line(vertices,color if u==1 else tint(color,.19),1.9 if u==1 else 1)
        a.dot(center,4,color)
    a.line([(81,pixel[1]),(462,pixel[1])],MUTE,1.6)
    a.line([(189,337),O2],PURPLE,1.45)
    a.label(185,335,'第二球心',17,PURPLE,'rm')
    a.line([(371,360),O],PINE,1.6)
    a.label(380,357,'光心',17,PINE)
    a.label(461,575,'成像面',16,MUTE,'rm')
    a.dot(pixel,5,RUST,PAPER)
    a.label(95,566,'B',18,RUST)
    a.line([pixel,mix(pixel,q,ease(t,42.71,43.57))],PURPLE,2.2)
    a.dot(mix(pixel,q,ease(t,42.71,43.57)),5,PURPLE,PAPER)
    a.dash(O2,q,PURPLE,1.55,11)
    if t<44.98:a.arrow(O,mix(O,r,ease(t,43.32,44.32)),RUST,3.35,13)
    if t>44.14:a.dot(r,6,RUST,PAPER)
    a.formula(270,604,r'm_z=0.500\quad\longrightarrow\quad k=0.947',21)
    a.card(661,142,PINE)
    a.formula(270,698,r'\mathbf{d}_c=k(m_x,m_y,m_z)-(0,0,\xi)',23)
    a.formula(270,760,r'\mathbf{d}_c=(-0.804,\;0.446,\;0.392)',24,PINE)

def orientation(a,t,D,k):
    # Components are recomputed at every display frame in the rotating basis.
    first=k['step']<=1 and t<46.59
    a.card(610,193,PINE)
    a.label(47,642,'镜头 → 机身' if first else '机身 → 水平',18,RUST if first else PINE)
    expr=r'd_b=R_{\rm mount}\,d_c' if first else r'd_w=R_{\rm attitude}\,d_b'
    a.formula(492,642,expr,23,INK,'right')
    a.line([(47,675),(490,675)],DIM)
    for i,(val,c) in enumerate(zip(k['components'],[RUST,PINE,INK])):
        x=112+158*i
        a.label(x,702,'XYZ'[i],17,c,'mm')
        a.number(x,737,'%+.3f'%val,22,c,'mm')
    a.label(270,777,'同一条视线在三个轴上的分量',16,MUTE,'mm')
    source=screen(k['lenses'][1])
    a.call(source,'中摄',PINE,1,x=409,y=198,n=16,r=3)
    tip=screen(k['raytip'])
    a.number(*(tip+[14,14]),'B',19,RUST,stroke=2)
    a.fade(ease(t,46.36,46.77),lambda b:badge(b,(270,563),'横滚 −3.6°     俯仰 +28.7°     航向 −1.7°',INK,16))

def distance(a,t,k):
    a.card(673,130,PINE)
    a.formula(270,706,r'\lambda=h/d_z=1.144/0.713\approx1.60\;\mathrm{m}',23)
    a.formula(270,765,r'(X,Y)=\lambda(d_x,d_y)=(-0.22,-1.10)\;\mathrm{m}',22,PINE)
    if 48.49<t<50.56:
        def labels(b):
            p=screen(m.station*.57+m.origin*.43)
            b.call(p,'高度 1.144 m',INK,1,x=393,y=359,n=16,r=3)
            if t>49.31:
                b.call(screen(m.origin+m.ground(d.land,.02)),'B 灯落点',RUST,1,x=397,y=580,n=16,r=4)
        a.fade(envelope(t,48.49,50.56),labels)


def annotate(a,t,C,D,k):
    if 35.01<t<36.48:
        def labels(b):
            for p,name in [(m.far,'A'),(m.near,'B')]:
                xy=screen(p)
                if 29<xy[0]<510 and 156<xy[1]<700:badge(b,xy+[0,44],name)
        a.fade(envelope(t,35.01,36.48,.34),labels)
    if 35.57<t<43.06:view_strip(a,t,D,k)
    if 42.56<t<45.44:a.fade(envelope(t,42.56,45.44,.31),lambda b:sphere(b,t))
    if 42.4<=t<43.08:
        pixel=np.array([270,466])+1.37*1.74*d.pixel
        goal=np.array([301.-158*np.linalg.norm(d.norm),395.+158*(1-d.models[1,4])])
        s=ease(t,42.4,42.94)
        a.fade(1-ease(t,42.94,43.08),lambda b:ring(b,mix(pixel,goal,s),19-10*s,RUST))
    if 44.85<t<45.65:
        # Carry the meridian's final direction directly into the world ray.
        q=ease(t,44.98,45.49)
        tip=np.array([301.,395.])+158*np.array([-np.linalg.norm(d.ray[:2]),d.ray[2]])
        def lift(b):
            root=mix([301.,395.],screen(k['lenses'][1]),q)
            end=mix(tip,screen(k['raytip']),q)
            b.arrow(root,end,RUST,3,10)
        a.fade(envelope(t,44.85,45.65,.13),lift)
    if 45.19<t<48.08:a.fade(envelope(t,45.19,48.08),lambda b:orientation(b,t,D,k))
    if 47.86<t<50.74:a.fade(envelope(t,47.86,50.74),lambda b:distance(b,t,k))
    if t>50.51:planning(a,t,C,D,k)


def map_view(a,t):
    """Pull four ground marks off the floor, then rotate the same metric map with the vehicle."""
    release=ease(t,51.18,52.23)
    frame=ease(t,51.47,52.11)
    fuse=ease(t,52.57,53.53)
    measure=ease(t,53.40,54.32)
    axes=ease(t,55.85,57.27)
    side=mix(d.bridge,d.bridges[1][0],measure)
    zero=mix([204,392],[244,538],axes)
    heading=-atan2(d.right[0],-d.right[1])*axes
    matrix=np.array([[cos(heading),-sin(heading)],[sin(heading),cos(heading)]])@np.array([[0,-1],[1,0]])
    scale=149+21*axes
    def place(xy):
        real=screen(m.origin+m.ground(xy,.026))
        return mix(real,zero+scale*(matrix@(xy-side)),release)
    def panel(b):
        b.box(30,213,480,427,tint(PAPER,.98),13,PINE,1.6)
        b.label(49,242,'飞控内计算',17,PINE)
        b.label(490,242,'水平全局坐标  /  米' if axes<.45 else '车身坐标  /  米',16,MUTE,'rm')
        b.line([(49,265),(491,265)],DIM)
        # Rotating 25 cm lattice, clipped to the planning surface.
        centre=zero-scale*(matrix@side)
        for j in range(-9,10):
            for k in (0,1):
                p=centre+matrix[:,k]*j*.25*scale
                v=matrix[:,1-k]*600
                ok,c,e=cv2.clipLine((42,274,456,351),tuple(np.rint(p-v).astype(int)),tuple(np.rint(p+v).astype(int)))
                if ok:b.line([c,e],'#ddd8c7' if j==0 else '#eee8db',1.12 if not j else .75)
        if t<53.76:
            for j,(s,c) in enumerate(zip(['前摄','中摄','后摄'],ACCENTS)):
                x=68
                b.ring((x,510+35*j),5,c,2.4)
                b.label(x+11,511+35*j,s,15,c)
        if t<55.76:
            z=place(np.array([0,0]))
            b.dot(z,3,MUTE)
            for axis,sign,name in ((0,1,'X'),(1,1,'Y')):
                p=z+matrix[:,axis]*sign*56
                b.arrow(z,p,MUTE,1.5)
                b.number(*(p+matrix[:,axis]*15),name,15,MUTE,'mm')
    if frame>0:a.fade(frame,panel)
    # Each gate has its own Centre observation. The same-camera pair is used
    # only for relative geometry after merging establishes both identities.
    targets=[]
    for j,group in enumerate(d.groups):
        merged=place(d.centers[j])
        anchor=place(d.anchors[j])
        marks=mix(merged,anchor,measure)
        targets.append(marks)
        if fuse<.97:
            def mark(b):
                if frame>.3:
                    b.dot(anchor,.35*scale*frame,tint('#b9d7b2',.21),PINE,1.17)
                for i,p,uv in group:
                    pos=mix(place(p),merged,fuse)
                    ring(b,pos,8.3,ACCENTS[i])
            a.fade(1-ease(fuse,.44,.97),mark)
        if fuse>.11:
            a.fade(ease(fuse,.12,.81),lambda b:b.dot(marks,8,RUST if j else '#bc782c',PAPER,2))
        text='AB'[j]
        offset=mix([50,9] if j==0 else [38,-1],
                   [23,0] if j==0 else [-7,-32],measure)
        pos=marks+offset
        if release<.86:
            pos=mix(marks+[0,-44],pos,release)
        a.number(*pos,text,20,RUST,'mm',stroke=2.5)
        if frame>.95 and t<53.64:
            info=('前 + 中' if j==0 else '中 + 后')
            tx,ty=(372,558) if j==0 else (364,414)
            a.label(tx,ty,info,16,INK,'mm')
    if frame<.45:return
    car=place(side)
    y=matrix@d.forward
    x=matrix@d.right
    a.line([car-x*20,car+x*20],PINE,6.8)
    a.dot(car,4.2,PINE,PAPER)
    if axes<.25:a.label(*(car+[21,18]),'车',17,PINE,'lm',stroke=1.8)
    if measure>.015:
        for i,tip in enumerate(targets):
            vec=tip-car
            color=MUTE if i==0 else RUST
            if i==0:
                if axes<.86:a.dash(car,car+vec*measure,color,1.6,12)
            else:a.arrow(car,car+vec*measure,color,2.65,12)
            if axes<.43 and measure>.5:
                v=(car+tip)*.5+([-52,2] if not i else [0,-24])
                a.number(*v,'%.2f m'%d.dist[i],19,color,'mm',stroke=2.5)
        if t>54.48:
            a.ring(targets[1],16,RUST,2)
    if axes>.02:
        for axis,label,span,off in ((x,'车右',175,[13,0]),(y,'车前',197,[0,-18])):
            a.arrow(car,car+axis*span*axes,PINE,2.4,10)
            if axes>.62:a.label(*(car+axis*span*axes+off),label,16,PINE,'lm' if label=='车右' else 'mm',stroke=2)
        tip=targets[1]
        if axes>.64:
            L=car+x*d.local[0]*scale
            F=car+y*d.local[1]*scale
            a.dash(L,tip,RUST,1.5,9)
            a.dash(F,tip,RUST,1.5,6)
            a.line([car,L],RUST,2)
            if axes>.92:
                a.label(*(L+[-3,28]),'左 0.38 m',16,RUST,'mm',stroke=2)
                a.label(*(F+[15,58]),'前 0.88 m',16,PINE,stroke=2)

def planning(a,t,C,D,tags):
    if 50.55<t<58.93:
        a.fade(envelope(t,50.55,58.93,.39),lambda b:map_view(b,t))
    if 50.55<t<53.6:
        def groups(b):
            b.card(667,134,PINE)
            b.label(46,699,'A    前、中相距 22 cm',17,RUST)
            b.label(490,699,'B    中、后相距 9 cm',17,PINE,'rm')
            b.formula(270,737,r'P_A=(P_f+P_c)/2\qquad P_B=(P_c^\prime+P_b)/2',20)
            b.number(270,774,'A  (+1.22, −0.54) m        B  (−0.25, −1.14) m',17,PINE,'mm')
        a.fade(envelope(t,50.55,53.60,.2),groups)
    if 53.39<t<56.12:
        def choice(b):
            b.card(665,137,RUST)
            b.label(45,697,'同摄配对',17,INK)
            b.formula(491,695,r'd=\sqrt{(\Delta X)^2+(\Delta Y)^2}',23,INK,'right')
            b.label(270,739,'B  0.96 m     <     A  1.22 m',20,RUST,'mm')
            b.label(270,777,'先压灭 B，下一帧继续判断 A 的位置。',16,PINE,'mm')
        a.fade(envelope(t,53.39,56.12),choice)
    if 55.91<t<58.89:
        def axes(b):
            b.card(663,139,PINE)
            b.label(270,694,'中摄相对位移    (−0.39, −0.88) m',17,INK,'mm')
            b.formula(270,739,r'v=2.0\,(\Delta P\cdot\hat{r},\,\Delta P\cdot\hat{f})/\|\Delta P\|',22,PINE)
            b.label(270,777,'左向 0.79 m/s      前向 1.84 m/s',18,PINE,'mm')
        a.fade(envelope(t,55.91,58.89),axes)
    if 58.87<t<61.25:
        def cable(b):
            b.card(666,134,RUST)
            b.label(44,698,'双向 UART',17)
            b.label(493,698,'1 152 000 波特',16,MUTE,'rm')
            b.label(44,741,'飞机 → 车',17,RUST)
            b.label(495,741,'左向 0.79      前向 1.84  m/s',17,RUST,'rm')
            b.label(44,779,'车 → 飞机',17,PINE)
            b.label(495,779,'车速、航向、转弯角速度',17,PINE,'rm')
            p=screen(loom.point(1-ease(t,58.52,60.85)))
            b.call(p,'速度指令',RUST,-1,x=146,y=389,n=17,r=4)
        a.fade(envelope(t,58.87,61.25),cable)
    if 61.08<t<63.47:
        def turn(b):
            b.card(660,140,PINE)
            b.formula(270,695,r'\Delta\psi=\mathrm{atan2}(-0.79,1.84)\approx-23.2^\circ',23)
            b.formula(270,761,r'v=\sqrt{(-0.79)^2+1.84^2}\approx2.00\;\mathrm{m/s}',22,PINE)
        a.fade(envelope(t,61.08,63.47),turn)

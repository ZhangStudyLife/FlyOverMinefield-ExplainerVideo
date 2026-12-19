"""Keep one four-term roll equation in view while its inputs are explained."""
import numpy as np
from race_art import PINE, RUST, INK, MUTE, DIM, SAND, PAPER, tint, envelope
import relay_data as d
from relay_motion import hits, lights
from relay_intro import badge
from relay_stage import bank_closeup
from relay_rig import loom
from daylight import ease, screen, transform

from relay_story import cues as timeline

cues=[c for c in timeline if c[0]>=63.40]

def optical(a,t):
    a.card(568,237,PINE)
    a.label(46,597,'带光流速度内环',17,MUTE)
    a.label(491,597,'LC302 积分 20.8 ms',16,RUST,'rm')
    def step(x,y,s,c):
        a.label(x,y,s,17,c,'mm')
    for x,name in zip((100,220,339,455),('图像 PID','目标速度','速度环','倾角')):
        step(x,643,name,INK if x!=339 else RUST)
    for x in (158,278,394):
        a.arrow((x-11,643),(x+11,643),MUTE,1.65,7)
    a.arrow((339,698),(339,662),RUST,1.9,8)
    a.label(322,686,'光流测速',16,RUST,'rm')
    a.line([(48,714),(489,714)],DIM)
    a.label(46,742,'我们的跟车单环',17,PINE)
    a.label(490,742,'每 10 ms 更新',16,PINE,'rm')
    for x,name in zip((100,270,443),('车灯偏移','图像 PD','倾角修正')):
        step(x,778,name,PINE)
    for x in (183,355):
        a.arrow((x-24,778),(x+24,778),PINE,2,9)

def equation(a,t,focus):
    # The four component names stay at exactly the same screen coordinates.
    xs=[79,177,293,434]
    names=['P','D','加减速','向心加速度']
    for j,(x,label) in enumerate(zip(xs,names)):
        col=PINE if j<2 else RUST
        hot=j==focus or focus==4 or (focus==5 and j>1)
        if hot:
            w=[56,56,94,126][j]
            a.box(x-w*.5,604,w,34,'#dceee3' if j<2 else '#ffebd1',7)
        a.label(x,620,label,18,col if hot else MUTE,'mm')
    for x in [127,225,356]:
        a.number(x,621,'+',20,MUTE,'mm')

def feedback(a,t,r,focus):
    p,derivative=d.terms(r)[:2]
    if focus==0:
        x0=330
        x=x0+np.clip(r[24]*5.7,-218,120)
        a.line([(59,699),(483,699)],DIM,1.8)
        for i in range(-4,3):
            z=x0+i*57
            a.line([(z,695),(z,703)],MUTE)
        a.line([(x0,676),(x0,718)],PINE,2.4)
        a.label(x0,665,'投影中心',16,PINE,'mm')
        a.label(x,665,'灯桥',16,RUST,'mm')
        a.line([(x-18,699),(x+18,699)],RUST,6)
        a.arrow((x0,699),(x,699),RUST,2.5,10)
        a.number((x0+x)/2,722,'%+.1f px'%r[24],17,RUST,'mm')
        a.formula(270,771,r'P=K_p\,e=0.24\times (%.1f)=%+.1f^\circ'%(r[24],p),23,PINE)
    else:
        for i,(title,v,col) in enumerate([('P  偏移',p,RUST),('D  趋势',derivative,PINE)]):
            y=679+i*42
            a.label(44,y,title,16,col)
            a.box(138,y-4,248,8,SAND,4)
            a.line([(262,y-12),(262,y+12)],INK,1.3)
            a.arrow((262,y),(262+v*14.2,y),col,5.6,10)
            a.number(491,y,'%+.1f°'%v,19,col,'rm')
        a.number(47,774,'%+.1f px/s'%r[26],19,INK)
        a.formula(491,774,r'D=0.09\,\mathrm{LPF}\left(\frac{\Delta e}{\Delta t}\right)',22,PINE,'right')

def tracking(a,r):
    # I22/23 give the lamp; subtract I24/25 to recover the matching reference.
    a.box(26,196,183,181,tint(PAPER,.96),10,DIM)
    a.label(44,219,'跟车画面',16,PINE)
    a.number(195,219,'px',15,MUTE,'rm')
    base=np.array([118.,293.])
    spot=base+.9*r[22:24]
    ref=spot-.9*r[24:26]
    for i in range(-2,3):
        a.line([(43,293+i*21),(192,293+i*21)],SAND)
        a.line([(118+i*29,242),(118+i*29,345)],SAND)
    a.ring(ref,8.7,PINE,1.9)
    for u in ([12,0],[0,12]):
        a.line([ref-u,ref+u],PINE,1.35)
    a.line([ref,spot],RUST,1.7)
    a.dot(spot,5.4,RUST,PAPER)
    a.dot((46,356),4,PINE)
    a.label(56,355,'投影中心',13,PINE)
    a.dot((133,356),4,RUST)
    a.label(143,355,'灯桥',13,RUST)

def acceleration(a,t,r):
    # Speed slope describes the physics. Do not equate a finite-difference
    # slope with the estimator's recorded, filtered acceleration channel.
    x=np.arange(23,121)
    speed=d.turn[x,29]
    h=np.column_stack((60+4.15*(x-23),747-23*speed))
    a.line([(59,687),(59,747),(467,747)],DIM,1.2)
    target=np.column_stack((h[:,0],747-23*d.turn[x,31]))
    a.line(target,'#e4bc8b',1.5)
    a.line(h,'#bbbaac',1.7)
    u=d.sample(t)
    active=h[x<=u]
    spot=(60+4.15*(u-23),747-23*r[29])
    a.line([*target[x<=u],(spot[0],747-23*r[31])],RUST,2.1)
    a.line([*active,spot],PINE,2.8)
    a.dot((spot[0],747-23*r[31]),4.9,RUST,PAPER)
    a.dot(spot,5,PINE,PAPER)
    a.label(46,669,'目标车速',16,RUST)
    a.number(239,669,'%.2f m/s'%r[31],17,RUST,'rm')
    a.label(283,669,'实测车速',16,PINE)
    a.number(489,669,'%.2f m/s'%r[29],17,PINE,'rm')
    a.formula(113,776,r'a_{\parallel}=dv/dt',21,INK)
    a.label(487,778,'飞控估计   %+.1f m/s²'%r[35],17,PINE,'rm')

def centripetal(a,t,r):
    omega=np.deg2rad(r[38])
    a.label(44,670,'前进速度',16)
    a.number(246,670,'%.2f m/s'%r[29],19,PINE,'rm')
    a.label(277,670,'角速度',16)
    a.number(494,670,'%+.2f rad/s'%omega,19,PINE,'rm')
    a.formula(270,718,r'a_n=v\,\omega=%.2f\times%.2f\approx%.1f\,\mathrm{m/s^2}'%
        (r[29],omega,r[29]*omega),23)
    a.label(270,771,'滤波后    %+.1f m/s²'%r[36],20,RUST,'mm')

def prediction(a,t,r):
    a.label(45,672,'车头航向',16)
    a.number(242,672,'%+.1f°'%r[37],19,PINE,'rm')
    a.label(266,672,'转弯角速度',16)
    a.number(491,672,'%+.0f°/s'%r[38],19,RUST,'rm')
    a.formula(270,719,r'\Delta\psi=\psi_{\rm car}-\psi_{\rm air}+0.12\,\omega',24)
    a.formula(270,769,r'%+.0f^\circ/\mathrm{s}\times0.12\;\mathrm{s}\approx%+.1f^\circ'%(r[38],.12*r[38]),23,PINE)
def total(a,t):
    # Freeze the numerical example; the physical camera keeps following the car.
    terms=d.terms(d.turn[142])
    for i,(x,val) in enumerate(zip([79,177,293,434],terms)):
        c=PINE if i<2 else RUST
        a.number(x,668,'%+.1f°'%val,21,c,'mm')
        a.line([(x,691),(x,705),(270,705)],c,1.6)
    a.arrow((270,705),(270,726),INK,2.1,8)
    a.label(57,754,'入弯时的横滚修正指令',18)
    a.number(486,751,'%+.1f°'%sum(terms),33,PINE,'rm')

def count(a,t):
    done=int(np.searchsorted(hits,t,side='right'))
    a.box(353,26,160,37,tint(PAPER,.98),18,'#d6cbb8')
    a.label(370,44,'已灭',15,MUTE)
    for j in range(5):
        x=419+j*19
        if j<done:
            a.dot((x,44),6.25,PINE)
            a.line([(x-3.2,44),(x-1,46.6),(x+3.1,41.5)],PAPER,1.3)
        else:a.ring((x,44),5.8,DIM,1.5)

def annotate(a,t,C,D,k):
    if 63.4<=t<66.37:a.fade(envelope(t,63.4,66.37,.23),lambda b:optical(b,t))
    if 66.24<t<81.86:
        active=np.searchsorted([68.33,70.93,74.28,77.12,79.16],t,side='right')
        r=d.tick(t)
        def control(b):
            b.card(588,217,PINE if active<2 or active==5 else RUST)
            equation(b,t,[0,1,2,3,5,4][active])
            b.line([(47,649),(493,649)],DIM)
            start=cues[active+1][0]
            end=cues[active+2][0]
            def detail(c):
                if active<2:feedback(c,t,r,active)
                elif active==2:acceleration(c,t,r)
                elif active==3:centripetal(c,t,r)
                elif active==4:prediction(c,t,r)
                else:total(c,t)
            b.fade(envelope(t,start,end,.143),detail)
        a.fade(envelope(t,66.24,81.86,.26),control)
    if 65.63<t<86.69:a.fade(envelope(t,65.63,86.69,.37),lambda b:count(b,t))
    if 66.24<t<71.28:
        a.fade(envelope(t,66.24,71.28,.36),lambda b:tracking(b,d.tick(t)))
    if 71.10<t<73.88:
        def return_data(b):
            b.call(screen(loom.point(.43)),'车速回传',PINE,-1,x=156,y=383,n=16,r=3)
        a.fade(envelope(t,71.10,73.88,.26),return_data)
    if 65.77<t<68.12:
        a.fade(envelope(t,65.77,68.12,.28),lambda b:b.call(screen(transform(C,[0,.05,.055])),'车灯',PINE,1,x=422,y=478,n=16))
    if 76.5<t<79.91 and 'inward' in k:
        def force(b):
            p=screen(k['inward'])
            if p[1]<560 and bank_closeup(t)<.58:
                b.fade(1-ease(p[1],493,560),lambda v:v.call(p,'弯内',PINE,1,x=451,y=500,n=16,r=3))
            b.call(screen(k['thrust']), '推力',INK,-1,x=140,y=207,n=16,r=3)
        a.fade(envelope(t,76.5,79.91,.32),force)
    if 78.15<t<80.48:
        angle=np.degrees(np.arccos(np.clip(D[2,2],-1,1)))
        a.fade(envelope(t,78.15,80.48,.30),
               lambda b:badge(b,(268,539),'当前机身倾角    %.1f°'%angle,PINE,18))
    if 64.1<t<67.26 or 73.2<t<74.91:
        j=int(t>70)
        p=screen(lights[j])
        if 48<p[0]<492 and p[1]<592:
            window=envelope(t,64.1,67.26,.32) if not j else envelope(t,73.2,74.91,.35)
            fade=window*ease(p[0],48,85)*(1-ease(p[0],450,492))*(1-ease(p[1],562,592))
            a.fade(fade,lambda b:badge(b,p+([-55,-30] if not j else [42,-39]),['B','A'][j],RUST))
    if 82.45<t<85.98:
        j=3 if t<84.18 else 4
        p=screen(lights[j])
        if 40<p[0]<500 and 190<p[1]<717:
            gate=envelope(t,82.45,84.01,.26) if j==3 else envelope(t,84.48,85.94,.26)
            x=min(1.,(p[0]-40)/50,(500-p[0])/50,(p[1]-190)/40,(717-p[1])/40)
            a.fade(gate*x,lambda b:badge(b,p+[0,49 if j==3 else -54],'下一盏',RUST))

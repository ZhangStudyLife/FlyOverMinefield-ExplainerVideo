"""The task, stabilization and the onboard electronics."""
import numpy as np
import race_data as data
import race_sensors as ui
from race_art import (S, CN, INK, PINE, RUST, MUTE, DIM,
                      PAPER, CREAM, SAND, PURPLE, tint, font, envelope)
from daylight import screen,ease,mix,transform
from relay_rig import loom
from relay_motion import near,far

def header(a,t,cues):
    index=max(i for i,c in enumerate(cues) if c[0]<=t)
    start,section,title,first,second=cues[index]
    stop=cues[index+1][0] if index+1<len(cues) else 91.
    f=(ease(t,start,start+.17) if index else 1)*(1-ease(t,stop-.133,stop))
    if 28.51<=t<81.79:
        light=t<63.4
        c=RUST if light else PINE
        a.box(27,27,137,35,c,6)
        a.label(95,44,'01   车找灯' if light else '02   飞机跟车',17,PAPER,'mm')
    def copy(b):
        if 28.51<=t<81.79:
            b.label(179,44,section,17,c)
        else:
            b.line([(28,46),(50,46)],RUST,5)
            b.label(61,45,section,17,RUST)
        n=44 if start>86 else 35
        size=min(n,int(n*484/(font(CN,n).getlength(title)/S)))
        b.label(26,100+7*(1-f),title,size)
        for j,line in enumerate((first,second)):
            if not line:continue
            n=min(22.5,22.5*491/(font(CN,22.5).getlength(line)/S))
            y=844+37*j if second else 860
            b.label(270,y,line,n,PINE if j else INK,'mm')
    a.fade(f,copy)
    if t<86.6:
        p=t/86.38
        a.line([(28,920),(512,920)],'#d8cfbe',1.7)
        a.line([(28,920),(28+484*min(p,1),920)],RUST,2.8)
    else:
        a.line([(28,920),(512,920)],RUST,2.8)

def badge(a,p,text,c=RUST,n=16):
    w=font(CN,n).getlength(text)/S+19
    x,y=p
    x=np.clip(x,16+w*.5,524-w*.5)
    a.box(x-w*.5,y-16,w,32,tint(PAPER,.96),7)
    a.label(x,y,text,n,c,'mm')

def filters(a,t):
    # Frequency ridges and transfer curves share a frequency axis.
    a.card(307,482,PINE)
    a.label(45,340,'36 段飞行采样的高频峰',18)
    for j,(s,c) in enumerate([('陀螺仪',RUST),('加速度计',PINE)]):
        x=311+94*j
        a.dot((x,341),4,c)
        a.label(x+10,340,s,14,c)
    xx=lambda f:77+409*f/500
    a.box(xx(230),373,xx(370)-xx(230),304,'#fae4c8')
    for f in [0,80,230,300,370,500]:
        a.line([(xx(f),373),(xx(f),677)],DIM if f!=300 else '#c78045',1)
        a.number(xx(f),701,str(f),15,MUTE,'mm')
    a.number(490,723,'Hz',14,MUTE,'rm')
    a.label(52,395,'峰',16,MUTE,'mm')
    a.label(52,418,'值',16,MUTE,'mm')
    for i,(stamp,v,w) in enumerate(data.peaks):
        q=ease(t,11.98+.012*i,12.27+.012*i)
        for j,(x,c) in enumerate([(v,RUST),(w,PINE)]):
            if q:a.dot((xx(x),387+90*i/35+4*j),4.1*q,c,PAPER,.74)
    a.line([(46,501),(490,501)],DIM)
    a.label(47,529,'通过率',16)
    for i,(name,c) in enumerate([('陷波',RUST),('低通',PINE)]):
        x=309+93*i
        a.line([(x,529),(x+23,529)],c,3)
        a.label(x+32,528,name,15,c)
        n=round(500*ease(t,12.22+.24*i,12.94+.24*i))+1
        if n>1:a.line(list(zip(xx(data.freq[:n]),677-113*data.response[i][:n])),c,2.6)
    a.number(70,565,'100%',13,MUTE,'rm')
    a.number(70,677,'0%',13,MUTE,'rm')
    a.line([(77,677),(488,677)],DIM)
    a.label(270,752,'陷波中心 300 Hz    ·    带宽 180 Hz',19,RUST,'mm')

def timing(a):
    a.card(663,137,RUST)
    a.label(46,694,'读取六轴',17,MUTE)
    a.number(489,694,'13 B   /   10 MHz    ≈    10.4 µs',18,INK,'rm')
    a.label(46,739,'采集、滤波和姿态解算合计',17)
    a.label(490,739,'约 55 微秒',21,RUST,'rm')
    a.box(48,768,442,9,SAND,4)
    a.box(48,768,442*.055,9,RUST,4)

def triangle(a,t,beams):
    p,f,x=beams[1]
    pa,pf,px=[screen(v) for v in (p,f,x)]
    v=(px-pf)/np.linalg.norm(px-pf)
    z=(pa-pf)/np.linalg.norm(pa-pf)
    if v[0]<0:v=-v
    # Give the vertical leg and the right angle enough contrast against the car.
    a.dash(pa,pf,INK,1.8,14)
    a.dash(pf,px,CREAM,2.3,11)
    a.line([pf+z*23,pf+(v+z)*23,pf+v*23],INK,4)
    a.line([pf+z*23,pf+(v+z)*23,pf+v*23],CREAM,2)
    degrees=np.rad2deg(np.arccos(np.clip((p[2]-x[2])/np.linalg.norm(p-x),-1,1)))
    badge(a,mix(pa,pf,.54)+[-71,0],'垂高  h',PINE,18)
    badge(a,mix(pa,px,.57)+[76,-1],'斜距  L',RUST,18)
    badge(a,pa+[91,78],f'{degrees:.0f}°',RUST,19)
    a.card(668,133,PINE)
    a.formula(270,701,r'h=L\,\cos\phi\,\cos\theta',25)
    a.formula(270,763,r'%.3f\,\mathrm{m}\times\cos %.0f^\circ\approx%.3f\,\mathrm{m}'%
        (np.linalg.norm(p-x),degrees,p[2]-f[2]),23,PINE)

def correction(a,t):
    a.card(591,212,PINE)
    a.label(44,620,'加速度预测',17,INK)
    a.number(494,620,'Δt = 1 ms',17,PINE,'rm')
    a.formula(270,657,r'v^-=0.999(v+0.10\,a_z\Delta t),\quad h^-=h+v^-\Delta t',20)
    a.line([(45,686),(495,686)],DIM)
    a.label(44,711,'测距校正',17,PINE)
    a.label(493,711,'预测 1 007 mm    激光 1 028 mm',15,MUTE,'rm')
    a.formula(270,747,r'h=h^-+0.8\,(h_{\rm ToF}-h^-)',23,PINE)
    v=data.prior+(data.corrected-data.prior)*ease(t,26.48,27.59)
    a.label(270,780,'高度估计    %.0f mm'%v,18,PINE,'mm')

def underside(a,t,tags):
    q=ease(t,29.01,29.69)*(1-ease(t,31.62,31.99))
    def optics(b):
        for i,(loc,name) in enumerate(zip(tags['lenses'],('前摄','中摄','后摄'))):
            x=screen(loc)
            c=[RUST,PINE,PURPLE][i]
            b.ring(x,22,CREAM,4)
            b.ring(x,22,c,2)
            b.call(x+([16,-12] if i==0 else [-16,11]),name,c,1 if i==0 else -1,
                   y=[213,457,625][i],x=435 if i==0 else 106,n=18,r=3)
        for die in tags['sensors']:
            b.ring(screen(die),12,CREAM,3.4)
            b.ring(screen(die),12,RUST,1.65)
        b.call(screen(tags['board'])+[13,0],'双芯片图像板',RUST,1,x=388,y=372,n=16,r=3)
        b.card(709,85,PINE)
        b.label(270,751,'2 × CYT2BL3     +     1 × CYT4BB7',22,PINE,'mm')
    a.fade(q,optics)
    def links(b):
        for j,die in enumerate(tags['sensors']):
            p=screen(die)
            r=12+9*envelope(t,31.93,33.97,.72)
            b.ring(p,r,CREAM,3.6)
            b.ring(p,r,RUST,2)
            b.call(p+([9,-9] if j==0 else [8,10]),'处理前摄' if not j else '处理后摄',
                   RUST,1,y=328 if not j else 494,x=412,n=17,r=3)
        b.call(screen(tags['main']),'中摄直连',PINE,-1,x=121,y=258,n=16,r=4)
        b.call(screen(tags['spi']),'SPI',RUST,1,x=450,y=400,n=17,r=4)
        b.card(676,124,RUST)
        b.label(270,706,'每帧只传识别结果',17,INK,'mm')
        for j,(name,timing) in enumerate([('单路','0.3 毫秒多'),('两路','0.7 毫秒多')]):
            x=150+239*j
            b.label(x-14,757,name,17,MUTE,'rm')
            b.label(x-3,757,timing,21,RUST)
    a.fade(envelope(t,31.85,34.32,.26),links)

def annotate(a,t,C,D,k):
    def intro(b):
        for p,name in [(far,'A'),(near,'B')]:
            x=screen(p)
            badge(b,x+[0,55],name,RUST,18)
    if .54<t<2.27:a.fade(envelope(t,.54,2.27,.33),intro)
    if 2.9<t<4.55:
        a.fade(envelope(t,2.9,4.55,.28),lambda b:b.call(screen(transform(C,[0,.051,.057])),
            '车顶灯桥',PINE,-1,x=145,y=259,n=17))
    if 4.94<t<6.26:
        a.fade(envelope(t,4.94,6.26),lambda b:b.call(screen(loom.point(.64)),'供电线缆',RUST,1,x=376,y=396,n=17))
    if 7.56<t<9.75:
        def boards(b):
            b.call(screen(k['fc']),'自研飞控',RUST,1,x=397,y=224)
            b.call(screen(transform(k['imu'],[0,0,.0015])),'FPC 陀螺仪',PINE,-1,x=171,y=627)
        a.fade(envelope(t,7.56,9.75,.24),boards)
    if 9.72<t<12.02:
        def sensor(b):
            b.call(screen(transform(k['imu'],[0,0,.00157])),'ICM42688P',RUST,-1,x=166,y=230)
            timing(b)
        a.fade(envelope(t,9.72,12.02),sensor)
    if 11.88<t<14.05:a.fade(envelope(t,11.88,14.05,.15),lambda b:filters(b,t))
    if 13.85<t<16.11:a.fade(envelope(t,13.85,16.11,.16),lambda b:ui.waveform(b,12.73+1.25*(t-13.96)))
    if 15.96<t<18.58:a.fade(envelope(t,15.96,18.58,.17),lambda b:ui.attitude(b,15.47+(t-16.02),D))
    if 18.43<t<20.62:a.fade(envelope(t,18.43,20.62,.18),lambda b:ui.motors(b,20.15+t-18.55))
    if 20.97<t<23.50:a.fade(envelope(t,20.97,23.50,.29),lambda b:triangle(b,t,k['beams']))
    if 23.38<t<26.04:
        def short(b):
            ui.measure(b,0,D,None)
            if 23.98<t<25.52:
                b.fade(envelope(t,23.98,25.52,.18),lambda x:x.call(screen(k['beams'][0][2]),'这束被挡住了',RUST,1,x=364,y=313,n=16,r=5))
        a.fade(envelope(t,23.38,26.04,.22),short)
    if 25.88<t<28.83:a.fade(envelope(t,25.88,28.83),lambda b:correction(b,t))
    if 29<t<34.32:underside(a,t,k)

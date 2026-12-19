"""IMU, rate control, height observer and the three processors."""
import numpy as np
from race_art import *
import race_data as data
from daylight import screen,transform
Z=np.array([0.,0.,1.])

def waveform(a,t):
    a.card(288,501,PINE)
    a.label(45,319,'同一段 250 毫秒',19)
    a.label(492,319,'Z 轴角速度  /  °/s',16,MUTE,'rm')
    x=np.linspace(81,490,len(data.before))
    q=ease(t,12.73,14.85)
    i=min(int(q*len(x)),len(x)-1)
    for j,(wave,c,name) in enumerate([(data.before,RUST,'采样'),(data.after,PINE,'滤波后')]):
        y=447+j*197
        for k in [-25,0,25]:
            a.line([(81,y-2.85*k),(490,y-2.85*k)],'#ddd4c3' if k else '#b9ad99',1.1)
            a.number(72,y-2.85*k,str(k),13,MUTE,'rm')
        a.label(45,y-97,name,18,c)
        a.label(490,y-97,'标准差   %.1f °/s'%np.std(wave),16,c,'rm')
        a.line(list(zip(x,y-2.85*wave)),c,1.55 if not j else 2.5)
        a.line([(x[i],y-73),(x[i],y+73)],GOLD,1.7)
        a.dot((x[i],y-2.85*wave[i]),5,c,PAPER)
    for x0,stamp in [(81,'0'),(285,'125'),(490,'250 ms')]:
        a.number(x0,743,stamp,15,MUTE,'rm' if x0>400 else 'mm')

def attitude(a,t,D):
    a.call(screen(D[:3,3]-Z*.15),'重力方向',INK,-1,y=605,x=170,n=16)
    a.card(636,166,PINE)
    q=ease(t,15.65,17.8)
    weight_omega=np.clip((22-22*q)/18,0,1)
    weight_a=1-.5*q
    a.label(44,663,'加速度计权重',18)
    a.formula(478,663,r'w=w_a\cdot w_\omega=%.0f\%%'%(100*weight_omega*weight_a),22,PINE,'right')
    a.label(45,708,'角速度',16,MUTE)
    a.label(45,754,'比力',16,MUTE)
    for j,(v,unit,weight) in enumerate([(8+22*q,'°/s',weight_omega),(1+.35*q,'g',weight_a)]):
        y=709+j*45
        a.number(170,y,('%.0f '%v if j==0 else '%.2f '%v)+unit,17,INK,'rm')
        a.box(189,y-5,214,10,SAND,5)
        if weight>.01:a.box(189,y-5,214*weight,10,[PINE,RUST][j],4)
        a.number(487,y,'%.0f%%'%(100*weight),19,[PINE,RUST][j],'rm')

def motors(a,t):
    a.card(639,162,RUST)
    for i,(name,dt,color) in enumerate([('角度环',2,RUST),('角速度环',1,PINE)]):
        y=673+i*43
        a.label(45,y,name,17,color)
        a.label(212,y,'每 %d ms'%dt,16,INK,'rm')
        for k in range(0,10,dt):
            x=238+k*25
            a.box(x,y-8,13,16,color if k<((t-20.15)*8)%10 else SAND,2)
    a.label(270,766,'横滚示例    左侧加推力，右侧减推力',18,INK,'mm')

def measure(a,t,D,beams):
    a.card(664,137,PINE)
    a.label(44,689,'四路校正高度  /  毫米',17)
    a.label(490,689,'取其中三路',17,PINE,'rm')
    for i,v in enumerate(data.heights):
        x=87+i*102
        a.number(x,733,'%.0f'%v,25,RUST if i==0 else INK,'mm')
        if i==0:a.line([(x-27,733),(x+27,733)],RUST,2.3)
    a.line([(156,752),(156,759),(422,759),(422,752)],PINE,1.5)
    a.label(288,780,'平均  %.0f mm'%data.tof,17,PINE,'mm')
    if beams and t>22.85:a.call(screen(beams[0]),'偏短',RUST,-1,y=340,x=146)

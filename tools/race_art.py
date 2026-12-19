"""Printed annotations on top of the dimensional scene. Layout is in 540 x 960 points."""
import numpy as np
from PIL import Image,ImageDraw
from functools import lru_cache
from matplotlib.mathtext import MathTextParser
from matplotlib.font_manager import FontProperties
from daylight import S,font,ease

INK='#28251f'
RUST='#bb3814'
RED='#e84a1b'
PINE='#00674f'
MINT='#149773'
GOLD='#f4ad38'
PURPLE='#6741a1'
MUTE='#6b6456'
DIM='#b9ad99'
SAND='#efe6d5'
CREAM='#faf6ec'
PAPER='#fffcf3'
ACCENTS=[RUST,PINE,PURPLE]
CN='HarmonyOS_Sans_SC_Bold.ttf'
REG='HarmonyOS_Sans_SC_Regular.ttf'
NUM='seguisb.ttf'
PITCH='consolab.ttf'

parser=MathTextParser('agg')
@lru_cache(128)
def math_mask(expr,size):
    raster=parser.parse('$'+expr+'$',dpi=72,prop=FontProperties(size=size*S,math_fontfamily='stix'))
    return Image.fromarray(np.asarray(raster.image).copy())

def pt(x,y):
    return round(x*S),round(y*S)

def bounds(x,y,w,h):
    return [pt(x,y),pt(x+w,y+h)]

def tint(c,a):
    return tuple(bytes.fromhex(c[1:]))+(int(np.clip(a,0,1)*255),)

def envelope(t,a,b,dt=.23):
    return ease(t,a,a+dt)*(1-ease(t,b-dt,b))

class Art:
    def __init__(self,image):
        self.im=image
        self.d=ImageDraw.Draw(image,'RGBA')

    def label(self,x,y,s,n=18,c=INK,align='lm',face=CN,stroke=0):
        self.d.text(pt(x,y),str(s),font=font(face,n),anchor=align,fill=c,
                    stroke_width=round(stroke*S),stroke_fill=CREAM)

    def number(self,x,y,s,n=18,c=INK,align='lm',stroke=0):
        self.label(x,y,s,n,c,align,NUM,stroke)

    def formula(self,x,y,expr,n=24,c=INK,align='center',maxw=490):
        mask=math_mask(expr,n)
        if mask.width>maxw*S:
            mask=mask.resize((int(maxw*S),int(mask.height*maxw*S/mask.width)),Image.Resampling.LANCZOS)
        left=round(x*S)-({'left':0,'center':mask.width//2,'right':mask.width}[align])
        top=round(y*S)-mask.height//2
        self.im.paste(c,(left,top,left+mask.width,top+mask.height),mask)

    def box(self,x,y,w,h,c=PAPER,r=0,edge=None,sw=1):
        self.d.rounded_rectangle(bounds(x,y,w,h),round(r*S),fill=c,outline=edge,width=max(1,round(sw*S)))

    def line(self,points,c=INK,w=1):
        self.d.line([pt(*p) for p in points],fill=c,width=max(1,round(w*S)),joint='curve')

    def dash(self,a,b,c=DIM,w=1,n=14):
        pts=np.linspace(a,b,n*2)
        for i in range(n):
            self.line(pts[2*i:2*i+2],c,w)

    def dot(self,p,r=4,c=RED,stroke=None,w=1.5):
        x,y=p
        self.d.ellipse(bounds(x-r,y-r,2*r,2*r),fill=c,outline=stroke,width=max(1,round(w*S)))

    def ring(self,p,r=8,c=RUST,w=1.6):
        self.dot(p,r,None,c,w)

    def arrow(self,a,b,c=RUST,w=2,head=9):
        a,b=np.array(a),np.array(b)
        d=b-a
        length=np.linalg.norm(d)
        if length<1:return
        h=d/length*min(head,length*.5)
        v=np.array([-h[1],h[0]])*.47
        self.line([a,b-h*.5],c,w)
        self.d.polygon([pt(*p) for p in [b,b-h+v,b-h-v]],fill=c)

    def call(self,pos,s,c=INK,side=1,y=None,x=None,n=18,r=6):
        a,b=pos
        if not -10<a<550 or not 127<b<826:return
        y=np.clip(b-41,160,757) if y is None else y
        length=font(CN,n).getlength(s)/S
        if x is None:
            x=a+side*66
        x=np.clip(x,20+(length if side<0 else 0),520-(length if side>0 else 0))
        h=x-side*9
        pts=[pos,(h-side*15,y),(h,y)]
        self.line(pts,CREAM,4)
        self.line(pts,c,1.45)
        self.dot(pos,r,c,CREAM,1.7)
        self.label(x,y,s,n,c,'lm' if side>0 else 'rm',stroke=2.5)

    def fade(self,q,fn):
        if q<=0:return
        if q>=.9999:
            fn(self)
        else:
            other=Art(self.im.copy())
            fn(other)
            self.im.paste(Image.blend(self.im,other.im,q))

    def card(self,y,h,accent=PINE,x=24,w=492):
        self.box(x+2,y+4,w,h,tint('#675234',.12),10)
        self.box(x,y,w,h,tint(PAPER,.97),10,tint(DIM,.7))
        self.box(x,y+13,4,h-26,accent,2)

    def equations(self,one,two=None,c=INK,d=PINE,n=24):
        if two is None:
            self.card(730,74,d)
            self.formula(270,766,one,n,c,maxw=451)
        else:
            self.card(684,120,d)
            self.formula(270,715,one,n,c,maxw=456)
            self.formula(270,769,two,n,d,maxw=456)

def base(pic):
    for zone,coverage in [(pic[:round(181*S)],.39),(pic[::-1][:round(184*S)],.68)]:
        a=np.minimum(1,np.linspace(1,0,len(zone),dtype='f')/(1-coverage))
        a=(a*a*(3-2*a))[:,None,None]
        zone[:]=zone*(1-a)+np.array([249,246,237],dtype='f')*a
    return Art(Image.fromarray(pic))

def header(art,t,cues):
    index=max(i for i,c in enumerate(cues) if c[0]<=t)
    start,section,title,first,second=cues[index]
    stop=cues[index+1][0] if index+1<len(cues) else 90
    f=ease(t,start,start+.143)*(1-ease(t,stop-.116,stop))
    art.line([(28,47),(50,47)],RUST,5)
    art.label(61,46,section,17,RUST)
    art.number(511,47,'HDU   /   21',17,INK,'rm')
    def write(a):
        n=45 if section=='飞跃雷区' else 35
        n=min(n,int(n*482/(font(CN,n).getlength(title)/S)))
        a.label(26,102+6*(1-f),title,n)
        for i,line in enumerate([first,second]):
            if not line:continue
            n=min(23,int(23*494/(font(CN,23).getlength(line)/S)))
            y=843+36*i if second else 858
            a.label(270,y,line,n,INK if not i else PINE,'mm')
    art.fade(f if index else 1,write)
    art.line([(28,919),(512,919)],'#d7cebd',2)
    art.line([(28,919),(28+484*t/89.4,919)],RUST,3)
    art.dot((28+484*t/89.4,919),3.1,RUST)

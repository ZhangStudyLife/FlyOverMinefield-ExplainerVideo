"""Render the continuous 60 fps '车追灯，飞机追车' cut from ExplainerVideo."""
import argparse
import subprocess
from pathlib import Path
from PIL import Image
from daylight import render, ease
import race_art as art
import relay_data as data
import relay_stage as scene
import relay_intro as intro
import relay_vision as vision
import relay_follow as follow
import relay_thrust as thrust
from relay_story import cues,sequence
from relay_sound import soundtrack,DURATION

FPS=60
COUNT=round(DURATION*FPS)

def ending(a,t):
    # The camera settles under the last title. The same team name remains
    # on screen through the final decay, with no abrupt switch to black.
    q=ease(t,86.37,86.97)
    lift=ease(t,87.06,89.02)
    shade=ease(t,87.04,88.93)
    if shade>0:
        sheet=Image.new('RGB',a.im.size,art.CREAM)
        a.im.paste(Image.blend(a.im,sheet,shade))
    def credits(b):
        y=100+329*lift
        _,team,title,byline,event=cues[-1]
        b.label(270,y-52,team,18,art.RUST,'mm')
        b.label(270,y+6,title,40,'#1b1a18','mm')
        b.label(270,y+57,byline,18,art.INK,'mm',stroke=1.15*(1-lift))
        b.label(270,864-269*lift,event,19,art.INK,'mm')
        for i in range(5):
            f=ease(t,86.39+i*.077,86.79+i*.077)
            if f:
                x=270+(i-2)*27
                b.dot((x,814-274*lift),5.5*f,art.PINE)
                if f>.65:
                    b.line([(x-3,814-274*lift),(x-1,816-274*lift),(x+3,812-274*lift)],art.PAPER,1.15)
    a.fade(q,credits)

def compose(t):
    s=float(sequence(t)) if t<53.51 else t
    C,D,tags=thrust.layout(t,s) if t<12.32 else scene.layout(s,spin_time=t)
    tags['film']=t
    rgb=render(C[:3,3],D[:3,3],shutter=True)
    a=art.base(rgb)
    if s<34.32:
        if t<6.06 or s>=7.52:intro.annotate(a,s,C,D,tags)
        thrust.explain(a,t,C,D,tags)
    elif t<63.4:vision.annotate(a,s,C,D,tags)
    else:follow.annotate(a,t,C,D,tags)
    if t<86.37:intro.header(a,t,cues)
    else:ending(a,t)
    return a.im

def contact():
    times=[(a[0]+b[0])*.5 for a,b in zip(cues,cues[1:]+[(DURATION,)])]
    for group in range(0,len(times),12):
        sheet=Image.new('RGB',(4*270,3*480),art.CREAM)
        for i,t in enumerate(times[group:group+12]):
            pic=compose(t)
            sheet.paste(pic.resize((270,480),Image.Resampling.LANCZOS),((i%4)*270,(i//4)*480))
        sheet.save('cache/chase-review%d.jpg'%(group//12),quality=95)

def export():
    soundtrack()
    out=Path('previews/Chase60fps.mp4')
    out.parent.mkdir(exist_ok=True)
    tmp=Path('cache/chase.tmp.mp4')
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920',
         '-r',str(FPS),'-i','-','-i','cache/relay.wav','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709',
         '-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709',
         '-color_trc','bt709','-color_primaries','bt709','-af','volume=-4.5dB','-c:a','aac','-b:a','256k',
         '-metadata','title=飞跃雷区全国冠军开源','-metadata','artist=普朗克头号粉丝','-movflags','+faststart',str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(COUNT):
            proc.stdin.write(compose(i/FPS).tobytes())
            if i%300==0:print(f'{i} / {COUNT} frames',flush=True)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('FFmpeg failed')
    tmp.replace(out)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--test',action='store_true',help='render review sheets at half size')
    args=parser.parse_args()
    Path('cache').mkdir(exist_ok=True)
    data.check()
    vision.eyes.prepare()
    contact() if args.test else export()

from PIL import Image,ImageDraw,ImageFont
import math, subprocess,sys,random,json
from pathlib import Path
from audio import build
from functools import lru_cache
sin=math.sin
cos=math.cos
@lru_cache(None)
def font(size):
    return ImageFont.truetype('DejaVuSans-Bold.ttf',size)
def frame(t,i,shot,words,part,style):
    a,b,scene,_=shot
    u=(t-a)/(b-a)
    dawn=part==3 and i>=9
    block=style=='block'
    img=Image.new('RGB',(540,960),'#ffb576' if dawn else '#101931')
    d=ImageDraw.Draw(img)
    def label(x,y,s,size,c='white'):
        d.text((x,y),s,font=font(size),anchor='mm',fill=c,stroke_width=2,stroke_fill='#10172b')
    d.ellipse((310,130,454,274),fill='#ffe3ac')
    rng=random.Random(29)
    for j in range(13):
        x=int(j*60-100-30*u); h=rng.randrange(185,360)
        d.rectangle((x,h,x+58,650),'#25334a')
        for k in range(h+15,550,34):
            if rng.random()<.55 and not(part==1 and i>=9):
                d.rectangle((x+12,k,x+24,k+14),'#efab66')
    d.rectangle((0,550,540,960),'#192338')
    for x in range(-900,1500,160):
        d.line((270,550,x+int(90*u),960),'#31425a',3)
    for y in [570,606,668,780,935]:d.line((0,y,540,y),'#34445a',3)
    def actor(x,y,z,walk=False,girl=False):
        def box(cx,cy,w,h,c):
            l=x+cx*z;v=y+cy*z
            poly=[(l-w*z/2,v-h*z/2),(l+w*z/2,v+h*z/2)]
            if block:
                d.polygon([(l+w*z/2,v-h*z/2),(l+(w/2+6)*z,v-(h/2+5)*z),(l+(w/2+6)*z,v+(h/2-5)*z),(l+w*z/2,v+h*z/2)],'#10172b')
            d.rounded_rectangle(poly,0 if block else int(min(w,h)*z*.27),fill=c)
        step=sin(t*8)*13 if walk else 0
        for s in [-1,1]:
            box(s*14,-24+s*step,21,55,'#222841')
            box(s*16,-3+s*step,26,12,'#ebdece')
            box(s*36,-74-s*step,16,60,'#e09a5a')
        box(0,-78,60,66,'#de5273' if girl else '#f39c36')
        box(0,-104,68,16,'#ba433c')
        box(0,-138,75,65,'#edb48c')
        box(0,-165,82,26,'#20192e')
        box(-31,-148,17,34,'#20192e')
        for s in [-1,1]:box(s*16,-137,8,2 if t%3<.12 else 12,'#211934')
        box(0,-118,12,4,'#64383c')
    if scene in ('door','station'):
        x=int((1-u)**3*570) if i==3 and part==1 else int(-u**3*740) if part==3 and i==10 else 0
        d.rounded_rectangle((x-95,254,x+680,609),38,'#429498')
        for j in [-1,0,1]:
            v=x+270+j*242
            d.rounded_rectangle((v-105,282,v+105,530),19,'#132637',outline='#89d2bf',width=6)
        if scene=='door':
            actor(267+25*sin(t*2),526,1.27+.04*sin(t*4))
            if i>=10 or (part==2 and i==3):
                d.rectangle((154,433,386,508),'#f8dfab')
                label(270,470,"DON'T OPEN" if part==1 else "ONE MINUTE",23)
        d.rectangle((x-95,562,x+670,577),'#ffb450')
        for j in range(5):d.ellipse((x+j*150,594,x+j*150+48,642),'#0d1121')
    if scene=='clock':
        r=156+u*23
        d.ellipse((270-r,404-r,270+r,404+r),'#f5daa6',outline='#815341',width=12)
        for k in range(12):
            v=k*math.pi/6
            d.line((270+120*sin(v),404-120*cos(v),270+136*sin(v),404-136*cos(v)),'#292331',6)
        for v,l in [(t*(1 if part==3 else -1),117),(.9,80)]:
            d.line((270,404,270+l*sin(v),404-l*cos(v)),'#352733',10)
    else:
        walk=scene=='street'
        x=100+300*u if walk else 107+18*sin(t)
        actor(x,685,1.9 if walk else 1.36,walk)
        if part>=2 and walk:actor(x+90,674,1.15,True,True)
    for _ in range(125):
        x=rng.randrange(540);y=(rng.randrange(960)+t*550)%960
        d.line((x,y,x-4,y+13),'#7392aa')
    label(270,93,f'LAST TRAIN    /    0{part}',19,'#ffcb73')
    for j,(word,start,end) in enumerate(words):
        if start<=t<end:
            group=words[j//3*3:j//3*3+3]
            size=37
            while sum(font(size).getlength(w.upper())+10 for w,_,_ in group)>460:size-=1
            widths=[font(size).getlength(w.upper())+10 for w,_,_ in group]
            left=260-sum(widths)/2
            d.rounded_rectangle((left-9,721,529-left,789),14,'#0e1426')
            for (w,s,e),width in zip(group,widths):
                label(left+width/2,755,w.upper(),size,'#ffc657' if s<=t<e else 'white')
                left+=width
            break
    return img

def render(part,style,test=False):
    Path('out').mkdir(exist_ok=True)
    shots,words=build(part,test)
    fps=24
    mix=('[1:a]highpass=f=75,asplit=2[v][key];[2:a][key]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=300[m];'
         '[v][m][3:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92:level=0[a]')
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r',str(fps),'-i','-']
    for stem in ['voice','music','effects']:cmd+=['-i','out/'+stem+'.wav']
    dest='out/preview.mp4' if test else 'out/reel.mp4'
    cmd+=['-filter_complex',mix,'-map','0:v','-map','[a]','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k','-movflags','+faststart',dest]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        i=0
        for k in range(math.ceil(shots[-1][1]*fps)):
            t=k/fps
            while t>=shots[i][1]:i+=1
            p.stdin.write(frame(t,i,shots[i],words[i],part,style).tobytes())
        p.stdin.close()
        if p.wait(): raise RuntimeError('encoder failed')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',dest,'-f','null','-'],check=True)
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',dest]))
    v,a=result['streams']
    assert (v['width'],v['height'],a['codec_name'])==(540,960,'aac')
    assert 60<=float(v['duration'])<=70 and abs(float(a['duration'])-float(v['duration']))<.1
    print(dest,v['duration'],a['duration'])
if __name__=='__main__':
    render(int(sys.argv[1]),sys.argv[2],'--test' in sys.argv)

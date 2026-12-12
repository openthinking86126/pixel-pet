"""Run at the repository root after the AppKit screenshot check and Blender pass."""
import sys,os,json,math,subprocess,ctypes as ct
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np
from functools import lru_cache
def ease(x):
    t=max(0,min(x,1))
    return t*t*(3-2*t)
@lru_cache(None)
def font(n,b=True):
    return ImageFont.truetype('assets/fonts/lato/Lato-'+('Bold' if b else 'Regular')+'.ttf',n)
def label(d,xy,v,n,c='#f7fafc',anc='lm',bold=True):
    d.text(xy,v,font=font(n,bold),fill=c,anchor=anc)
def rounded(im,r):
    m=Image.new('L',im.size);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,255);im.putalpha(m)
def fit(out,im,pts):
    if min(v[2] for v in pts)<=0:return
    W,H=im.size
    coords=[(0,H),(W,H),(W,0),(0,0)]
    l,t=[max(0,math.floor(min(p[i] for p in pts))) for i in [0,1]]
    r,b=[min(wh,math.ceil(max(p[i] for p in pts))) for i,wh in enumerate(out.size)]
    if r<=l or b<=t:return
    m=[]
    for (x,y,z),(u,v) in zip(pts,coords):
        x-=l;y-=t
        m.extend([[x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*v,-y*v]])
    co=np.linalg.solve(m,np.array(coords).ravel())
    tmp=im.convert('RGBA').transform((r-l,b-t),Image.Transform.PERSPECTIVE,co,Image.Resampling.BILINEAR)
    out.paste(tmp,(l,t),tmp)
def glow(out,x,y,r,c,amount):
    r=int(r);x=round(x);y=round(y)
    if x+r<0 or y+r<0 or x-r>=1920 or y-r>=1080:return
    yy,xx=np.ogrid[-r:r,-r:r];halo=Image.fromarray(np.uint8(255*amount*np.maximum(0,1-np.sqrt(xx*xx+yy*yy)/r)**2))
    tmp=Image.new('RGB',(r*2,r*2));tmp.paste(c,(0,0,r*2,r*2),halo)
    out.paste(ImageChops.add(out.crop((x-r,y-r,x+r,y+r)),tmp),(x-r,y-r))
base=Path('build')
screens=json.loads((base/'tracks.json').read_text())
lib=ct.CDLL('build/bridge.dylib')
buf=(ct.c_uint8*(240*240*4))()
def panel(f):
    ms=round((f-213)*1000/24)
    # Seekable preview using the exact C renderer compiled into the board.
    state,start=(0,0) if f<213 else (1,213) if f<242 else (3,242) if f<282 else (4,282) if f<310 else (2,310)
    lib.pp_preview(0,(state+1)%5,buf);lib.pp_preview(0,state,buf)
    lib.pp_preview(round((f-start)*1000/24),state,buf)
    return Image.frombytes('RGBA',(240,240),bytes(buf))
mac=Image.open('build/mac-STATUS.png').convert('RGB').resize((1448,888))
mac.paste('#091325',(92,160,598,720))
rounded(mac,36)
pals=[Image.open('assets/'+z+'.png').convert('RGBA') for z in ('idle','blink','flick')]
Y,X=np.ogrid[:1964,:3024];v=np.exp(-((X-1000)/1430)**2-((Y-1020)/810)**2)
desk=Image.fromarray(np.uint8(np.stack([12+19*v,23+75*v,48+89*v],2)))
d=ImageDraw.Draw(desk)
for j in range(7):
    d.arc((-630+j*74,580+j*75,3670-j*30,3050),194,352,fill='#39788b',width=3)
d.rectangle((0,0,3024,85),'#0e1928')
label(d,(70,42),'Pixel Pet      File      Edit      Window      Help',36)
d.rounded_rectangle((1340,-30,1684,82),28,'#05090e')
desk.paste(mac,(788,538),mac)
for i,c in enumerate(['#ff6357','#ffbe4c','#26cd66']):d.ellipse((822+42*i,579,849+42*i,606),c)
def desktop(f):
    out=desk.copy();d=ImageDraw.Draw(out)
    if f>=74:
        d.rectangle((1496,813,2210,948),'#0d1623')
        label(d,(1517,877),'On her way…',68)
        d.rounded_rectangle((1513,1056,2150,1162),26,'#79f3c9')
        label(d,(1831,1108),'Sending Dot…',32,'#081d23','mm')
    u=ease((f-74)/34)
    x=890+int(u*2140);y=729+int(490*u-190*abs(math.sin(math.pi*u*3))+7*math.sin(f*.16))
    cat=pals[1 if 12<f<17 or 64<f<68 else 2 if f%44<9 else 0].resize((495,495),Image.Resampling.LANCZOS)
    if f>=78:
        for j in range(16):
            z=ease((f-75-j*.87)/34)
            xx=round(1110+z*2140); yy=round(935+490*z-190*abs(math.sin(math.pi*z*3))+39*math.sin(j*2.8))
            rad=max(1,13-j//2)
            d.ellipse((xx-rad,yy-rad,xx+rad,yy+rad),fill=['#82ffd3','#ffbd65','#fff0af'][j%3])
    out.paste(cat,(x,y),cat)
    if f>41:
        c=ease((f-42)/21);x=round(2500-650*c);y=round(1510-402*c)
        if 64<=f<76:
            r=12+(f-64)*12;d.ellipse((x-r,y-r,x+r,y+r),outline='white',width=7)
        if f<78:d.polygon([(x+i,y+j) for i,j in [(0,0),(0,78),(18,60),(35,92),(51,84),(34,53),(60,53)]],fill='#091722',outline='white',width=4)
    return out
logo=os.getenv('PET_LOGO')
if logo:
    logo=Image.open(logo).convert('RGBA');logo=logo.crop(logo.getbbox()).resize((42,42))
shade=Image.fromarray(np.uint8(np.broadcast_to(np.maximum(.88*np.clip((158-np.arange(1080)[:,None])/148,0,1),.94*np.clip((np.arange(1080)[:,None]-825)/202,0,1))*255,(1080,1920))))
def frame(f):
    macPts,lcdPts,wire=screens[f-1]
    out=Image.open('build/frames/%04d.png'%f).convert('RGB')
    if f<=110:fit(out,desktop(f),macPts)
    if f>=181:fit(out,panel(f),lcdPts)
    if 111<=f<=202:
        t=(f-111)/91
        path=np.interp(f,[111,132,158,170,181,194,202],[0,1.4,3.3,4.1,6.0,7.6,8.96])
        for j in range(24):
            a=max(0,path-(23-j)*.035);i=int(a);u=a-i
            x,y,z=[a*(1-u)+b*u for a,b in zip(wire[i],wire[i+1])]
            if j==23:glow(out,x,y,143,'#46ffce',.88)
            ImageDraw.Draw(out).ellipse((x-j*.45,y-j*.45,x+j*.45,y+j*.45),fill=(40+8*j,90+j*7,82+j*7))
    if 203<=f<=228:
        x=sum(p[0] for p in lcdPts)/4;y=sum(p[1] for p in lcdPts)/4
        glow(out,x,y,550,'#90ffce',.58*(1-ease((f-203)/23)))
    out.paste('#060c17',(0,0,1920,1080),shade)
    d=ImageDraw.Draw(out)
    if logo:
        out.paste(logo,(59,45),logo);label(d,(114,66),'ChatGPT   |   GPT-6.3 Astra',30)
    else:label(d,(58,66),'PIXEL PET',31)
    label(d,(1854,66),'EP. 01    /    3D DEMO',27,'#94f4da','rm')
    label(d,(1855,1013),'@rollerdill',34,'white','rm')
    if f<50:label(d,(960,930),'Dot lives on my Mac.',68,anc='mm')
    if 118<=f<=176:label(d,(960,935),'One USB cable.',61,anc='mm')
    if 212<=f<=278:label(d,(960,964),'Now she has a tiny home.',58,anc='mm')
    if 282<=f<309:label(d,(960,955),'Nap time.',56,anc='mm')
    if f>=327:
        label(d,(84,253),'Pixel Pet',110)
        label(d,(91,366),'ESP32-S3   +   1.3″ LCD',44,'#8bffdc')
    return out
if __name__=='__main__':
    if sys.argv[1:]:
        for a in sys.argv[1:]:
            im=frame(int(a));im.thumbnail((720,405));im.save('build/view'+a+'.jpg',quality=94)
    else:
        p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -framerate 24 -i - -i build/score.wav -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 15 -preset fast -threads 6 -c:a aac -b:a 192k -movflags +faststart build/Pixel-Pet.mp4'.split(),stdin=subprocess.PIPE)
        for f in range(1,385):
            im=frame(f);p.stdin.write(im.tobytes())
            if f in (9,139,242,260,321,371):im.save('build/still%d.jpg'%f,quality=96)
        p.stdin.close();assert not p.wait()

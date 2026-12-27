from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, numpy as np, json, sys
C=json.load(open('cfg.json')); th=C['thumb']; tm=C['theme']; OUT=sys.argv[1]
S=2; W,H=1280*S,720*S
F=lambda n,s: ImageFont.truetype(f'../../quiz/assets/Poppins-{n}.ttf',int(s*S))
EM='../../quiz/npm/package/assets/'
g=np.linspace(0,1,H)[:,None,None]
arr=(np.array(tm['top'])*(1-g)+np.array(tm['bot'])*g).repeat(W,1)
im=Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
cx,cy=W*0.76,H*0.45
ray=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ray)
for k in range(20):
    a0=k*2*math.pi/20; a1=a0+math.pi/20
    d.polygon([(cx,cy),(cx+3000*math.cos(a0),cy+3000*math.sin(a0)),(cx+3000*math.cos(a1),cy+3000*math.sin(a1))],fill=(255,255,255,20))
im=Image.alpha_composite(im,ray)
glow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([cx-250*S,cy-250*S,cx+250*S,cy+250*S],fill=tuple(th['glow'])+(150,))
im=Image.alpha_composite(im,glow.filter(ImageFilter.GaussianBlur(70*S)))
def em(code,size,x,y,rot=0):
    e=Image.open(EM+code+'.webp').convert('RGBA').resize((size*S,size*S),Image.LANCZOS)
    if rot: e=e.rotate(rot,expand=True,resample=Image.BICUBIC)
    sh=Image.new('RGBA',e.size,(0,0,0,0)); sh.putalpha(e.getchannel('A').point(lambda v:int(v*0.45)))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*S)),(int(x-e.width/2+10*S),int(y-e.height/2+16*S)))
    im.alpha_composite(e,(int(x-e.width/2),int(y-e.height/2)))
em(th['emoji'],300,cx,cy)
em('2728',80,cx-175*S,cy-215*S,-15); em('2728',75,cx+215*S,cy-195*S,15)
d=ImageDraw.Draw(im)
d.text((cx,cy+250*S),'?',font=F('Black',150),fill=(255,214,0),anchor='mm',stroke_width=8*S,stroke_fill=(30,10,60))
# título ajustado al ancho
cols=[(255,255,255),(255,214,0),(255,255,255)]
y=105
for k,t in enumerate(th['lines']):
    s=104
    while F('Black',s).getlength(t)>660*S and s>40: s-=2
    d.text((45*S,y*S),t,font=F('Black',s),fill=cols[k%3],anchor='lm',stroke_width=10*S,stroke_fill=(30,10,60)); y+=108
OC=[(231,76,60),(52,152,219),(241,196,15),(155,89,182)]
import sys as _s; _s.path.insert(0,'.'); import data
AB={'Estados Unidos':'EE. UU.','Nueva Zelanda':'N. Zelanda'}
opts=[AB.get(o,o.replace(' años','')) for o in data.Q[th['q']][3]]; short=all(len(o)<=4 for o in opts)
for k,o in enumerate(opts):
    if short: x,yy,w,h=45+k*158,430,145,95
    else: x,yy,w,h=45+(k%2)*345,410+(k//2)*88,330,76
    d.rounded_rectangle([x*S,yy*S,(x+w)*S,(yy+h)*S],radius=22*S,fill=(255,255,255),outline=OC[k],width=6*S)
    r=h*0.27; d.ellipse([(x+12)*S,(yy+h/2-r)*S,(x+12+2*r)*S,(yy+h/2+r)*S],fill=OC[k])
    d.text(((x+12+r)*S,(yy+h/2)*S),'ABCD'[k],font=F('ExtraBold',r*1.25),fill=(255,255,255),anchor='mm')
    fs=46 if short else 34
    while F('Black',fs).getlength(o)>(w-2*r-36)*S: fs-=2
    d.text(((x+12+2*r+(w-12-2*r)/2)*S,(yy+h/2+2)*S),o,font=F('Black',fs),fill=(30,30,70),anchor='mm')
f=F('ExtraBold',34); t=th['label']; w=f.getlength(t); h=60*S
while w>760*S: f=F('ExtraBold',f.size/S-2); w=f.getlength(t)
d.rounded_rectangle([45*S,612*S-h/2,45*S+w+50*S,612*S+h/2],radius=h/2,fill=(231,76,60),outline=(255,255,255),width=5*S)
d.text((70*S,612*S),t,font=f,fill=(255,255,255),anchor='lm')
im.convert('RGB').resize((1280,720),Image.LANCZOS).save(OUT,quality=93)

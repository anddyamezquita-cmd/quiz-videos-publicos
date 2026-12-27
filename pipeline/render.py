import numpy as np, math, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from data import Q, LEVELS, THEME
W,H=1920,1080; FPS=30
FD='../../quiz/assets/'; EM='../../quiz/npm/package/assets/'
def F(name,size): return ImageFont.truetype(FD+f'Poppins-{name}.ttf',size)
# ---------- timeline ----------
import json as _j
DUR=_j.load(open('nar/durs.json'))
T_TIMER=7.0
INTRO=max(4.5,0.5+DUR['intro']+0.8)
QT=[]
for i in range(len(Q)):
    tin=max(1.6,0.4+DUR[f'q{i}']+0.4); trev=tin+T_TIMER; tf=trev+0.15+DUR[f'a{i}']+0.3
    QT.append(dict(tin=tin,trev=trev,tfact=tf,qd=tf+DUR[f'f{i}']+1.0))
segs=[('intro',0,INTRO,None)]; t=INTRO
for i,q in enumerate(Q):
    if i==0 or Q[i-1][0]!=q[0]:
        L=max(2.5,0.3+DUR[f'lvl{q[0]}']+0.6); segs.append(('level',t,L,q[0])); t+=L
    segs.append(('q',t,QT[i]['qd'],i)); t+=QT[i]['qd']
END=max(7.0,1.0+DUR['end']+1.5)
segs.append(('end',t,END,None)); TOTAL=t+END
# ---------- helpers ----------
def ease_back(x):
    x=min(max(x,0),1); c1=1.70158; c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
def ease_out(x): x=min(max(x,0),1); return 1-(1-x)**3
cache={}
def sprite(key,fn):
    if key not in cache: cache[key]=fn()
    return cache[key]
def rr(w,h,r,fill,outline=None,ow=0,shadow=True):
    S=2; im=Image.new('RGBA',(w*S+40*S,h*S+40*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    if shadow:
        sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([20*S,26*S,20*S+w*S,26*S+h*S],r*S,fill=(0,0,0,90))
        im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(10*S))); d=ImageDraw.Draw(im)
    d.rounded_rectangle([20*S,20*S,20*S+w*S,20*S+h*S],r*S,fill=fill,outline=outline,width=ow*S)
    return im.resize((w+40,h+40),Image.LANCZOS)
def circle(rad,fill):
    S=3; im=Image.new('RGBA',(rad*2*S,rad*2*S),(0,0,0,0)); ImageDraw.Draw(im).ellipse([0,0,rad*2*S-1,rad*2*S-1],fill=fill)
    return im.resize((rad*2,rad*2),Image.LANCZOS)
def text_img(txt,font,fill,maxw=None,spacing=8,align='center',stroke=0,sc=None):
    lines=[txt]
    if maxw:
        words=txt.split(); lines=[]; cur=''
        for w_ in words:
            tst=(cur+' '+w_).strip()
            if font.getlength(tst)<=maxw: cur=tst
            else: lines.append(cur); cur=w_
        lines.append(cur)
    asc,desc=font.getmetrics(); lh=asc+desc
    wid=int(max(font.getlength(l) for l in lines))+stroke*2+4
    im=Image.new('RGBA',(wid,lh*len(lines)+spacing*(len(lines)-1)+stroke*2),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k,l in enumerate(lines):
        x=(wid-font.getlength(l))/2 if align=='center' else 0
        d.text((x+stroke,k*(lh+spacing)+stroke),l,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc)
    return im
def emoji(code,size): return sprite(('em',code,size),lambda: Image.open(EM+code+'.webp').convert('RGBA').resize((size,size),Image.LANCZOS))
def paste(base,im,cx,cy,scale=1.0,alpha=1.0):
    if scale<=0.01 or alpha<=0.01: return
    if abs(scale-1)>0.005: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.BILINEAR)
    if alpha<0.999:
        im=im.copy(); a=im.getchannel('A').point(lambda v:int(v*alpha)); im.putalpha(a)
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
# ---------- fondo ----------
def make_bg():
    g=np.linspace(0,1,H)[:,None]
    top=np.array(THEME['top']); bot=np.array(THEME['bot'])
    arr=(top*(1-g)+bot*g)[:,None,:].repeat(W,1) if False else (top[None,None,:]*(1-g[:,:,None])+bot[None,None,:]*g[:,:,None]).repeat(W,1)
    bg=Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    # rayos suaves desde el centro
    ray=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ray)
    for k in range(16):
        a0=k*2*math.pi/16; a1=a0+math.pi/32
        d.polygon([(W/2,H*0.42),(W/2+2400*math.cos(a0),H*0.42+2400*math.sin(a0)),(W/2+2400*math.cos(a1),H*0.42+2400*math.sin(a1))],fill=(255,255,255,10))
    bg=Image.alpha_composite(bg,ray)
    return bg
BG=make_bg()
rng=np.random.default_rng(3)
def make_float():
    L=Image.new('RGBA',(W,H*2),(0,0,0,0)); d=ImageDraw.Draw(L)
    for _ in range(22):
        x,y,s=rng.uniform(0,W),rng.uniform(0,H),int(rng.uniform(60,150))
        for yy in (y,y+H):
            if rng.random()<0.65: d.text((x,yy),'?',font=F('Black',s),fill=(255,255,255,28),anchor='mm')
            else: r=s*0.25; d.ellipse([x-r,yy-r,x+r,yy+r],fill=(255,255,255,20))
    return L
FL=make_float()
def float_layer(t):
    im=BG.copy(); off=int(t*25)%H
    im.alpha_composite(FL.crop((0,off,W,off+H)))
    return im
# ---------- elementos ----------
OPT_COL=[(231,76,60),(52,152,219),(241,196,15),(155,89,182)]
GREEN=(46,204,113)
OPOS=[(560,690),(1360,690),(560,860),(1360,860)]
OW,OH=760,130
def opt_sprite(i,txt,state):
    def mk():
        fill={'n':(255,255,255,245),'ok':GREEN+(255,),'bad':(255,255,255,245)}[state]
        im=rr(OW,OH,34,fill,outline=(255,255,255,255) if state=='ok' else None,ow=5)
        c=circle(44,OPT_COL[i]+(255,)); im.alpha_composite(c,(20+22,20+OH//2-44))
        L=text_img('ABCD'[i],F('ExtraBold',50),(255,255,255)); im.alpha_composite(L,(20+22+44-L.width//2,20+OH//2-L.height//2-3))
        fnt=F('Bold',46 if len(txt)<20 else 38); col=(255,255,255) if state=='ok' else (35,35,60)
        T=text_img(txt,fnt,col); im.alpha_composite(T,(20+130,20+OH//2-T.height//2-3))
        if state=='ok':
            e=emoji('2705',84); im.alpha_composite(e,(20+OW-110,20+OH//2-42))
        return im
    return sprite(('opt',i,txt,state),mk)
def q_card(txt):
    def mk():
        im=rr(1600,170,40,(255,255,255,250))
        T=text_img(txt,F('Bold',54 if len(txt)<52 else 46),(30,30,70),maxw=1480,spacing=0)
        im.alpha_composite(T,(20+800-T.width//2,20+85-T.height//2-2)); return im
    return sprite(('qc',txt),mk)
def pill(txt,col,size=40):
    def mk():
        T=text_img(txt,F('ExtraBold',size),(255,255,255))
        im=rr(T.width+70,T.height+26,(T.height+26)//2,col+(255,),shadow=True); im.alpha_composite(T,(20+35,20+13-2)); return im
    return sprite(('pill',txt,col,size),mk)
def timer(base,cx,cy,rem,frac,t):
    R=78; S=2
    col=GREEN if rem>4 else ((243,156,18) if rem>2 else (231,76,60))
    im=Image.new('RGBA',(R*2*S+20,R*2*S+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    bb=[10,10,10+R*2*S,10+R*2*S]
    d.ellipse(bb,fill=(255,255,255,240)); d.arc(bb,0,360,fill=(220,220,235),width=16*S)
    if frac>0: d.arc(bb,-90,-90+360*frac,fill=col,width=16*S)
    im=im.resize((R*2+10,R*2+10),Image.LANCZOS)
    num=text_img(str(int(math.ceil(rem))) if rem>0 else '0',F('Black',72),col)
    im.alpha_composite(num,(im.width//2-num.width//2,im.height//2-num.height//2-4))
    sc=1.0
    if rem<=3 and rem>0: sc=1+0.10*max(0,math.cos((rem%1)*2*math.pi))
    paste(base,im,cx,cy,sc)
def progress(base,i,cx,cy):
    n=len(Q); gap=34; x0=cx-gap*(n-1)/2
    for k in range(n):
        c=(255,255,255,255) if k<i else ((255,214,0,255) if k==i else (255,255,255,70))
        r=12 if k==i else 9
        paste(base,sprite(('dot',r,c),lambda: circle(r,c)),x0+k*gap,cy)
# ---------- escenas ----------
def scene_intro(lt,t):
    im=float_layer(t)
    b=ease_back(lt/0.7); paste(im,emoji('1f9e0',300),W/2,300+math.sin(t*3)*12,b)
    T=sprite('t1',lambda: text_img(THEME['title'],F('Black',110),(255,255,255),stroke=6,sc=(30,10,80)))
    paste(im,T,W/2,560,ease_back((lt-0.3)/0.6))
    S=sprite('t2',lambda: text_img(THEME['sub'],F('Bold',52),(255,230,120)))
    paste(im,S,W/2,690,1,ease_out((lt-0.9)/0.5))
    P=pill('⏱  7 segundos por pregunta',(231,76,60),42) if False else pill('7 SEGUNDOS POR PREGUNTA',(231,76,60),42)
    paste(im,P,W/2,820,ease_back((lt-1.4)/0.5))
    H2=sprite('t3',lambda: text_img('Pon pausa si necesitas más tiempo',F('SemiBold',36),(220,230,255)))
    paste(im,H2,W/2,930,1,ease_out((lt-2.0)/0.5))
    return im
def scene_level(lt,t,lv):
    im=float_layer(t); name,col=LEVELS[lv]
    P=pill(name,col,96); paste(im,P,W/2,470,ease_back(lt/0.5))
    for k in range(lv+1):
        paste(im,emoji('2b50',130),W/2+(k-lv/2)*150,680,ease_back((lt-0.4-k*0.15)/0.4))
    return im
def scene_q(lt,t,i):
    lv,code,qt,opts,ok,fact=Q[i]
    T_IN=QT[i]['tin']; T_REV=QT[i]['trev']; T_F=QT[i]['tfact']
    im=float_layer(t)
    name,col=LEVELS[lv]
    paste(im,pill(name,col,34),200,75)
    progress(im,i,W/2,75)
    cnt=sprite(('cnt',i),lambda: text_img(f'PREGUNTA {i+1} DE {len(Q)}',F('Bold',30),(255,255,255)))
    paste(im,cnt,W/2,125)
    # emoji
    e=emoji(code,256); paste(im,e,W/2,285+math.sin(t*2.5)*8,ease_back(lt/0.6))
    # pregunta
    k=ease_out(lt/0.5); paste(im,q_card(qt),W/2+(1-k)*-1400,505)
    rev=lt>=T_REV
    for j in range(4):
        st='n'
        if rev: st='ok' if j==ok else 'bad'
        sp=opt_sprite(j,opts[j],st)
        sc=ease_back((lt-0.5-j*0.2)/0.35)
        if rev and j==ok: sc*=1+0.06*math.sin(min(1,(lt-T_REV)/0.3)*math.pi)
        al=0.35 if (rev and j!=ok) else 1
        paste(im,sp,*OPOS[j],sc,al)
    # temporizador
    if lt>=T_IN-0.3:
        rem=max(0,T_TIMER-(lt-T_IN)) if lt>=T_IN else T_TIMER
        tsc=ease_back((lt-(T_IN-0.3))/0.3)
        if tsc>0.99: timer(im,W-170,110,rem,rem/T_TIMER,t)
        else: 
            tmp=Image.new('RGBA',(W,H),(0,0,0,0)); timer(tmp,W-170,110,rem,1,t); im.alpha_composite(tmp)
    # dato curioso
    if lt>=T_F:
        a=ease_out((lt-T_F)/0.4)
        def mk():
            T=text_img(fact,F('SemiBold',34),(255,255,255),maxw=1540,spacing=0)
            L=text_img('DATO CURIOSO',F('Black',30),(255,214,0))
            box=rr(1640,T.height+L.height+40,30,(20,20,50,215))
            box.alpha_composite(L,(20+40,20+16)); box.alpha_composite(T,(20+40,20+16+L.height+4)); return box
        bx=sprite(('fact',i),mk); paste(im,bx,W/2,1010-(1-a)*60,1,a)
    return im
def scene_end(lt,t):
    im=float_layer(t)
    paste(im,emoji('1f3c6',260),W/2,220+math.sin(t*3)*10,ease_back(lt/0.6))
    T=sprite('e1',lambda: text_img('¿CUÁNTAS ACERTASTE?',F('Black',100),(255,255,255),stroke=6,sc=(30,10,80)))
    paste(im,T,W/2,440,ease_back((lt-0.3)/0.6))
    rows=[('0 – 5','¡Sigue practicando!',(231,76,60)),('6 – 10','¡Muy bien!',(243,156,18)),('11 – 15','¡Eres un genio!',GREEN)]
    for k,(a,b_,c) in enumerate(rows):
        def mk(a=a,b_=b_,c=c):
            box=rr(900,96,48,(255,255,255,240))
            P=pill(a,c,40); box.alpha_composite(P,(20+10-20+6,20+48-P.height//2))
            Tt=text_img(b_,F('Bold',44),(30,30,70)); box.alpha_composite(Tt,(20+330,20+48-Tt.height//2-3)); return box
        paste(im,sprite(('row',k),mk),W/2,590+k*120,ease_back((lt-0.8-k*0.25)/0.4))
    C=sprite('e2',lambda: text_img('Escríbelo en los comentarios y suscríbete para más quizzes',F('SemiBold',40),(255,230,120)))
    paste(im,C,W/2,985,1,ease_out((lt-1.8)/0.5))
    if lt>END-0.6:
        o=Image.new('RGBA',(W,H),(0,0,0,int(255*min(1,(lt-(END-0.6))/0.6)))); im.alpha_composite(o)
    return im
def frame(t):
    for kind,st,du,arg in segs:
        if st<=t<st+du:
            lt=t-st
            if kind=='intro': return scene_intro(lt,t)
            if kind=='level': return scene_level(lt,t,arg)
            if kind=='q': return scene_q(lt,t,arg)
            if kind=='end': return scene_end(lt,t)
    return scene_end(END-0.001,t)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='still':
        for tt in map(float,sys.argv[2:]): frame(tt).convert('RGB').save(f'still_{tt:.1f}.jpg',quality=90)
    elif mode=='chunk':
        k,nk=int(sys.argv[2]),int(sys.argv[3]); nf=int(TOTAL*FPS); a=nf*k//nk; z=nf*(k+1)//nk
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',f'chunk_{k}.mp4'],stdin=subprocess.PIPE)
        for f in range(a,z): p.stdin.write(frame(f/FPS).convert('RGB').tobytes())
        p.stdin.close(); p.wait()
    elif mode=='info':
        print(TOTAL); import json; json.dump({'segs':[(s[0],s[1],s[2],s[3]) for s in segs],'qt':QT,'total':TOTAL},open('segs.json','w'))

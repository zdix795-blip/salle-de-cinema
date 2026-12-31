"""Matieres de la salle : une image 4096, tout est calcule ici"""
import sys; sys.path.insert(0,'.'); from base3d import *; from PIL import Image,ImageDraw,ImageFont
A=4096
REG=dict(moquette=(0,0,1024,1024,2.,2.),noyer=(1024,0,1024,1024,1.6,1.6),velours=(2048,0,1024,1024,1.2,1.2),tissu=(3072,0,1024,1024,1.,1.),
 ciel=(0,1024,1024,1024,4.,4.),platre=(1024,1024,1024,1024,3.,3.),porte=(2048,1024,512,1024,1,1),laiton=(2560,1024,512,512,1.,1.),metal=(2560,1536,512,512,.5,.5),granit=(3072,1024,1024,1024,2.,2.),
 ecran=(0,2048,2048,870,1,1),enseigne=(2048,2048,2048,512,1,1),sortie=(2048,2560,256,128,1,1),grille=(2048,2688,256,256,.12,.12),cuirm=(2304,2560,384,384,.5,.5),plaque=(2688,2560,1024,128,1,1),damier=(2688,2688,256,256,1,1),
 message=(2944,2688,1152,256,1,1),pierre=(0,2944,896,896,2.4,2.4),marbre=(896,2944,896,896,2.4,2.4),aff1=(1792,2944,600,896,1,1),aff2=(2392,2944,600,896,1,1),aff3=(2992,2944,600,896,1,1),mais=(3592,2944,504,504,.6,.6),confis=(3592,3448,504,392,1,1))
DOS='sortie/'
COUL=[(255,250,240),(255,196,120),(90,170,255),(255,40,40),(14,14,16),(70,70,74),(3,3,4),(120,14,20)]
def police(t,g=1):
    for f in (('GILC____.TTF','BROADW.TTF') if g==2 else ())+('segoeuib.ttf' if g else 'segoeui.ttf','arialbd.ttf'):
        try: return ImageFont.truetype('C:/Windows/Fonts/'+f,t)
        except OSError: pass
def faire(k):
    x,y,W,H,mu,mv=REG[k]; b=fbm2(H,W,8,5,1); g=fbm2(H,W,3,4,2); v,u=np.meshgrid((np.arange(H)+.5)/H,(np.arange(W)+.5)/W,indexing='ij'); z=np.zeros((H,W)); me=z+0; o=lambda *c:np.ones((H,W,3))*np.array(c); rng=np.random.default_rng(4)
    if k=='moquette': # art deco : eventails dores sur bleu nuit
        n=4; q=v*n*2; i=np.floor(q); best=z+0; co=o(.018,.022,.052)
        for r_ in range(3):
            j=i+1+r_ if 0 else i+r_; uu=u*n+.5*((j)%2); cx=np.floor(uu)+.5; dx=(uu-cx); dy=(q-j-1)*.5; d=np.hypot(dx,dy)*2; m=(d<1.)&(dy<=0)&(best==0)
            an=np.minimum(np.abs(d-.93),np.minimum(np.abs(d-.70),np.abs(d-.42))); a_=np.arctan2(-dy,dx); ray=(d>.42)&(d<.70)&(np.abs(((a_/np.pi*9)%1)-.5)>.40); or_=(an<.035)|ray|(d<.12); fond=np.where(d<.42,1,np.where(d<.70,2,0)); 
            c=np.where((fond==1)[...,None],np.array([.115,.010,.018]),np.where((fond==2)[...,None],np.array([.030,.036,.085]),np.array([.018,.022,.052]))); c=np.where(or_[...,None],np.array([.40,.245,.085]),c); co=np.where(m[...,None],c,co); best=np.where(m,1,best)
        f=rng.random((H,W)); f=(f+np.roll(f,1,0)+np.roll(f,1,1))/3; d=co*(.55+.9*f)[...,None]*(1+.25*g)[...,None]; h=.0022*f; ru=z+.93
    elif k=='noyer':
        q=u*9+.55*fbm2(H,W,2,3,7)+.12*np.sin(v*2*np.pi)*0; ve=np.abs(((q*2.3)%1)-.5)*2; fi=np.stack([np.interp(np.arange(W),np.arange(W),rng.random(W))]*H); fi=fi*.5+.5*np.roll(fi,3,1); st=fbm2(H,W,4,3,8); fib=.5*fi+.5*(np.sin((u*160+6*g)*2*np.pi)*.5+.5)
        t=.45*ve+.40*fib+.5*st; d=np.array([.085,.040,.019])+t[...,None]*np.array([.155,.082,.040]); h=.00012*fib; ru=.34+.14*fib+.1*b
    elif k=='velours':
        f=rng.random((H,W)); f=(f+np.roll(f,1,0)+np.roll(f,2,0))/3; d=np.array([.235,.006,.014])*(.72+.5*f+.45*g)[...,None]; h=.0005*f; ru=.80+.1*b
    elif k=='tissu':
        p,q=(u*128)%1,(v*128)%1; ch=(np.floor(u*128)+np.floor(v*128))%2; tr=np.where(ch==0,np.sin(p*np.pi),np.sin(q*np.pi)); d=np.array([.036,.034,.042])*(.45+.8*tr*(1+.6*b))[...,None]; h=.0010*tr; ru=z+.92
    elif k=='ciel': # etoiles en fibre optique
        d=o(.006,.007,.013)*(1+.5*b)[...,None]; ru=z+.85; h=.0005*b
        for i in range(260):
            cx,cy=rng.integers(4,W-4),rng.integers(4,H-4); r_=rng.choice([1.1,1.6,2.3],p=[.55,.33,.12]); yy,xx=np.mgrid[cy-4:cy+4,cx-4:cx+4]; e=np.exp(-((xx-cx)**2+(yy-cy)**2)/(r_*r_)); d[yy,xx]=np.maximum(d[yy,xx],e[...,None]*np.array([.85,.93,1.] if rng.random()<.75 else [1.,.82,.6]))
    elif k=='platre': j=pas(np.minimum(np.abs(((u*2)%1)-.5),np.abs(((v*4)%1)-.5)),.5,.488) if 0 else 1; d=o(.055,.055,.062)*(1+.35*b+.2*g)[...,None]; h=.0012*b; ru=.75+.1*b
    elif k=='granit':
        s=rng.random((H,W)); s=np.asarray(Image.fromarray((s*255).astype('u1')).resize((W//2,H//2)).resize((W,H),Image.BICUBIC))/255.; d=o(.016,.016,.020)+(pas(s,.62,.9)*.075)[...,None]+pas(fbm2(H,W,20,3,3),.28,.5)[...,None]*np.array([.20,.14,.06]); h=z; ru=.16+.08*s
    elif k=='laiton': r_=rng.random((1,W)); r_=(r_+np.roll(r_,1,1))/2; d=o(.76,.52,.215)*(.86+.18*r_+.12*g)[...,None]; h=z+.000015*r_; ru=.26+.12*r_+.08*g; me=z+1
    elif k=='metal': d=o(.020,.020,.023)*(1+.5*b)[...,None]; h=.0003*fbm2(H,W,60,2,3); ru=.48+.12*b
    elif k=='grille': p=np.hypot(((u*16)%1)-.5,((v*16)%1)-.5); t=pas(p,.30,.38); d=o(.035,.035,.038)*t[...,None]; h=.0007*t; ru=z+.55
    elif k=='cuirm': c=cellules(H,W,44,2); d=o(.215,.020,.028)*(.8+.35*pas(c,0,.3)+.3*b)[...,None]; h=.0002*pas(c,0,.3); ru=z+.42
    elif k=='pierre': # travertin en grandes plaques
        j=np.minimum(np.abs(((u*2+.5*np.floor(v*4))%1)-.5)*W/2,0*u+99); jy=np.abs(((v*4)%1)-.5)*H/4; jt=np.minimum(W/4-np.abs(((u*2+.5*(np.floor(v*4)%2))%1)-.5)*W/2,H/8-jy); lit=fbm2(H,W,3,4,9); st=np.sin((v*22+2.2*lit)*2*np.pi)*.5+.5; tr=pas(fbm2(H,W,26,3,5),.30,.48)*pas(st,.4,.9); ton=np.random.default_rng(3).random((4,3))[(np.floor(v*4)%4).astype(int),(np.floor(u*2+.5*(np.floor(v*4)%2))%2).astype(int)]
        d=np.array([.52,.44,.34])*(.80+.20*st+.18*b+.12*(ton-.5))[...,None]*(1-.55*tr)[...,None]; fj=pas(jt,3.5,1.); d*=(1-.72*fj)[...,None]; h=-.0025*fj-.0012*tr; ru=.52+.12*b+.3*fj
    elif k=='marbre':
        n=4; ca=(np.floor(u*n)+np.floor(v*n))%2; w1=np.abs(np.sin((u*3+v*2+1.3*fbm2(H,W,3,5,4))*2*np.pi/1)); ve=pas(w1,.10,.0); w2=pas(np.abs(np.sin((u*2-v*3+1.5*fbm2(H,W,2,5,6))*2*np.pi)),.05,.0)
        cl=np.array([.62,.58,.52])*(1-.35*ve-.0*w2)[...,None]*(1+.12*g)[...,None]; so=np.array([.022,.022,.028])+np.array([.36,.25,.11])*(.8*ve+.5*w2)[...,None]; d=np.where((ca==0)[...,None],cl,so); jt=np.minimum(.5-np.abs((u*n)%1-.5),.5-np.abs((v*n)%1-.5))*W/n; fj=jt<2.2; d=np.where(fj[...,None],np.array([.72,.49,.20]),d); me=fj*1.; h=z; ru=np.where(fj,.3,.13+.05*b)
    elif k=='mais': # popcorn
        best=np.zeros((H,W)); d=o(.10,.05,.015); 
        for i in range(620):
            cx,cy,r_=rng.random()*W,rng.random()*H,rng.uniform(13,21); q=np.hypot((np.arange(W)[None]-cx+W/2)%W-W/2,(np.arange(H)[:,None]-cy+H/2)%H-H/2); an=rng.random()*6; bo=np.maximum(0,1-(q/r_)**2)**.5*rng.uniform(.6,1); m=bo>best; c=np.array([.90,.80,.55])if rng.random()<.8 else np.array([.88,.60,.18]); d=np.where(m[...,None],c*(.35+.65*bo)[...,None],d); best=np.where(m,bo,best)
        h=.008*best; ru=z+.75
    elif k=='confis': # rayons de bonbons eclaires
        d=o(.30,.20,.10); h=z; ru=z+.4
        for r_ in range(4):
            y0=r_*H//4; x_=6
            while x_<W-30:
                l=int(rng.integers(22,46)); c=np.array([[.75,.05,.06],[.08,.25,.70],[.80,.55,.05],[.05,.45,.22],[.65,.10,.45],[.85,.82,.75]][rng.integers(6)]); t=int(rng.integers(48,76)); y1=y0+H//4-12; d[y1-t:y1,x_:x_+l]=c; d[y1-t+10:y1-t+26,x_+4:x_+l-4]=.8*(1-c)+.1; d[y1-t:y1,x_+l-3:x_+l]=c*.4; x_+=l+3
            d[y0+H//4-12:y0+H//4]=(.55,.36,.14)
    elif k=='damier': d=o(.5,.5,.5); h=z; ru=z+.5
    elif k=='porte':
        d=o(.150,.012,.018)*(1+.3*b)[...,None]; h=z+0; ru=z+.42; c=cellules(H,W,64,3); h+=.00012*pas(c,0,.3)
        gx,gy=u*4,v*8; a_=np.minimum(np.abs((gx+gy)%1-.5),np.abs((gx-gy)%1-.5)); zone=(v>.06)&(v<.72)&(u>.10)&(u<.90); mat=pas(np.abs(((gx+gy)%1)-.5)*np.abs(((gx-gy)%1)-.5)*4,1,.0); q1=np.abs(((gx+gy)%1)-.5)*2; q2=np.abs(((gx-gy)%1)-.5)*2; bos=(1-q1**6)*(1-q2**6); h+=np.where(zone,.012*bos,0); d*=np.where(zone,.35+.75*bos,1)[...,None]; cl=zone&((q1>.93)&(q2>.93)); 
        hub=np.hypot((u-.5)*1.,(v-.23)*2.); lai=((hub>.20)&(hub<.245))|cl|(v>.86)|((np.abs(u-.10)<.008)|(np.abs(u-.90)<.008))&(v>.06)&(v<.72)|((np.abs(v-.06)<.004)|(np.abs(v-.72)<.004))&(u>.10)&(u<.90); d=np.where(lai[...,None],np.array([.72,.49,.20]),d); me=lai*1.; ru=np.where(lai,.27,ru); vit=hub<=.20; d=np.where(vit[...,None],np.array([.30,.20,.10])*(1.2-hub[...,None]*3),d); ru=np.where(vit,.08,ru); h=np.where(vit,0,h)
    elif k in('ecran','enseigne','sortie','plaque','message','aff1','aff2','aff3'):
        im=Image.new('RGB',(W,H),(4,4,6)); D=ImageDraw.Draw(im); h=z; ru=z+(.85 if k=='ecran' else .35)
        if k=='ecran': # ecran d'accueil
            yy,xx=np.mgrid[0:H,0:W]; q=np.hypot((xx-W/2)/W*1.5,(yy-H*.46)/H); an=np.arctan2(yy-H*1.02,xx-W/2); ra=.5+.5*np.sign(np.sin(an*34)); f_=np.clip(1-q*1.15,0,1)[...,None]; im=Image.fromarray(((np.array([64,6,12])*(1-.30*ra[...,None])*f_+np.array([5,3,6]))).clip(0,255).astype('u1')); D=ImageDraw.Draw(im); or_=(255,208,122)
            for m_,l_ in((22,5),(36,2)): D.rectangle((m_,m_,W-m_,H-m_),outline=or_,width=l_)
            for r_ in(250,205,160,115): D.arc((W/2-r_,250-r_,W/2+r_,250+r_),180,360,fill=or_ if r_ in(250,160) else (190,30,34),width=16)
            D.text((W/2,390),'KIKI CINÉMA',font=police(230,2),anchor='mm',fill=or_,stroke_width=7,stroke_fill=(70,6,10)); D.line((W/2-520,530,W/2+520,530),fill=or_,width=4); D.text((W/2,606),'VOS FILMS SUR GRAND ÉCRAN',font=police(78),anchor='mm',fill=(255,246,226)); D.text((W/2,730),'YOUR MOVIES ON THE BIG SCREEN',font=police(50),anchor='mm',fill=(222,176,120))
        if k=='enseigne':
            D.rectangle((0,0,W,H),fill=(26,5,8)); f=police(330,2); t='KIKI CINÉMA'; w=D.textlength(t,font=f); s=min(1,1720/w); f=police(int(330*s),2); w=D.textlength(t,font=f); D.text(((W-w)/2,H/2),t,font=f,anchor='lm',fill=(255,214,130),stroke_width=9,stroke_fill=(150,20,16))
            for i in range(64):
                for yy in(26,H-26): D.ellipse((i*32+4,yy-11,i*32+26,yy+11),fill=(255,226,160))
        if k=='sortie': D.rectangle((0,0,W,H),fill=(8,120,52)); D.text((W/2,H/2),'SORTIE',font=police(62),anchor='mm',fill=(240,255,244))
        if k=='plaque': D.rectangle((0,0,W,H),fill=(9,9,11)); D.text((W/2,H/2),'SALLE 1  ·  KIKI CINÉMA',font=police(70),anchor='mm',fill=(236,190,104))
        if k=='message': D.rectangle((0,0,W,H),fill=(250,240,214)); [D.line((0,y_,W,y_),fill=(120,110,96),width=3) for y_ in(4,H//2,H-4)]; D.text((W/2,H*.26),'VOS FILMS',font=police(104),anchor='mm',fill=(24,16,18)); D.text((W/2,H*.75),'SUR GRAND ÉCRAN',font=police(104),anchor='mm',fill=(170,14,18))
        if k[:3]=='aff':
            f_,x0,t1,t2,bas,co_=dict(aff1=('5 - Invasion chapitre 2 (nouvelle page)/Photos/02-la-creature.jpg',.545,'INVASION','CHAPITRE 2',(255,70,50),1),aff2=("17 - Feux d'artifice V1/Image de la page.jpg",.66,"FEUX",'D’ARTIFICE',(255,120,210),.60),aff3=('5 - Invasion chapitre 2 (nouvelle page)/Photos/08-le-vaisseau-mere.jpg',.48,'LE VAISSEAU','MÈRE',(130,200,255),1))[k]
            q=Image.open(DOS+f_).convert('RGB'); w_,h_=q.size; hh=int(h_*co_); ww=int(hh*W/(H*.80)); xx=int(w_*x0-ww/2); q=q.crop((xx,0,xx+ww,hh)).resize((W,int(H*.80)),Image.LANCZOS); im.paste(q,(0,0)); m_=Image.new('L',(1,H),0); [m_.putpixel((0,y_),int(255*min(1,max(0,(y_/H-.56)/.22)))) for y_ in range(H)]; im.paste(Image.new('RGB',(W,H),(6,6,9)),(0,0),m_.resize((W,H))); D=ImageDraw.Draw(im)
            for t_,y_,c_ in((t1,.80,(255,255,255)),(t2,.89,bas)):
                s_=108
                while D.textlength(t_,font=police(s_))>W*.86: s_-=2
                D.text((W/2,H*y_),t_,font=police(s_),anchor='mm',fill=c_)
            D.text((W/2,H*.965),'KIKI  ·  ZDIX',font=police(26),anchor='mm',fill=(200,190,170))
        d=(np.asarray(im)/255.)**2.2
    n=nrm(h,mu/W,mv/H) if k not in('porte',) else nrm(h,1.0/W,2.2/H); n[...,:2]=n[...,:2].clip(-1.2,1.2); n=nor(n)
    d=d.clip(0,1); sr=np.where(d<.0031308,d*12.92,1.055*np.maximum(d,1e-6)**(1/2.4)-.055); np.savez(f'tex/t_{k}.npz',d=(sr*255).astype('u1'),n=((n*.5+.5)*255).astype('u1'),s=(np.stack([.30*me,ru.clip(.05,1),z],-1)*255).astype('u1'))
def planche():
    D=np.zeros((A,A,3),'u1'); N=D+np.array([128,128,255],'u1'); S=D+np.array([0,150,0],'u1')
    for k,r in REG.items():
        x,y,w,h=r[:4]; q=np.load(f'tex/t_{k}.npz'); D[y:y+h,x:x+w]=q['d']; N[y:y+h,x:x+w]=q['n']; S[y:y+h,x:x+w]=q['s']
    for i,c in enumerate(COUL): D[3840:,i*512:i*512+512]=c; S[3840:,i*512:i*512+512]=(0,(60 if i in(4,5) else 110),0)
    Image.fromarray(D).save('tex/r_d.png',compress_level=1); Image.fromarray(N).resize((4096,2048),Image.BOX).save('tex/r_n.png',compress_level=1); Image.fromarray(S).resize((2048,2048),Image.BOX).save('tex/r_s.png',compress_level=1); Image.fromarray(D).resize((1100,1100),Image.BOX).save('vu_tex.jpg',quality=88)
if __name__=='__main__': planche() if sys.argv[1]=='planche' else [faire(k) for k in sys.argv[1:]]

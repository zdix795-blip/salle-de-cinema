"""Hall d'entree et facade (execute depuis salle.py)"""
YA,YB,YF,HL,BASE=25.5,YF_-.4,YF_,7.0,-.75
MUR=lambda s,r,x0,y0,x1,y1,a,b:s.pan(r,(x0,y0,a),(x1-x0,y1-y0,0),(0,0,b-a)) # normale a droite du sens de marche
def cadre(s,r,x,y,z,w,h,ny): # affiche dans un cadre lumineux, ny = cote regarde
    g=V(x-ny*-1*w/2 if ny<0 else x+w/2,y+ny*.055,z-h/2); U=V(-w if ny>0 else w,0,0); g=V(x+w/2 if ny>0 else x-w/2,y+ny*.055,z-h/2)
    s.nappe(r,np.array([[g,g+V(0,0,h)],[g+U,g+U+V(0,0,h)]]),1,1,N=V(0,ny,0))
    for sx in(-1,1): s.bo('laiton',(x+sx*(w/2+.05),y+ny*.04,z),(.05,.05,h/2+.10))
    for sz in(-1,1): s.bo('laiton',(x,y+ny*.04,z+sz*(h/2+.05)),(w/2,.05,.05))
    s.bo(1,(x,y+ny*.10,z+h/2+.14),(w/2,.05,.015)); s.bo('metal',(x,y+ny*.05,z+h/2+.17),(w/2+.1,.06,.015))
def cadrex(s,r,x,y,z,w,h,nx):
    g=V(x+nx*.055,y-w/2 if nx>0 else y+w/2,z-h/2); U=V(0,w*nx,0); s.nappe(r,np.array([[g,g+V(0,0,h)],[g+U,g+U+V(0,0,h)]]),1,1,N=V(nx,0,0))
    for q in(-1,1): s.bo('laiton',(x+nx*.04,y+q*(w/2+.05),z),(.05,.05,h/2+.10)); s.bo('laiton',(x+nx*.04,y,z+q*(h/2+.05)),(.05,w/2,.05))
    s.bo(1,(x+nx*.10,y,z+h/2+.14),(.05,w/2,.015))
PD=1.25 # portes de la rue : deux doubles portes en x=+-1.25
# ---------- le hall : sol, murs, plafond
s=S(); s.pan('marbre',(-X0,YA,0),(2*X0,0,0),(0,YF-YA,0)); s.solide((0,(YA+YF)/2+.2,-.25),(X0+.4,(YF-YA)/2+.3,.25))
MUR(s,'noyer',X0,YA,-X0,YA,0,HL); [s.pan('noyer',(sg*PX+1.02,YA+.004,ZA),(-2.04,0,0),(0,0,.001)) for sg in()]
s.t.clear(); s.pan('marbre',(-X0,YA,0),(2*X0,0,0),(0,YF-YA,0))
def bandeau(r,y,n,a,b): # mur du fond perce des deux portes de la salle
    for x0,x1,z0,z1 in((-X0,-PX-1.02,a,b),(-PX+1.02,PX-1.02,a,b),(PX+1.02,X0,a,b),(-PX-1.02,-PX+1.02,ZA+2.25,b),(PX-1.02,PX+1.02,ZA+2.25,b)):
        s.pan(r,(x1,y,z0),(x0-x1,0,0),(0,0,z1-z0))
bandeau('velours',YA,1,ZA,HL); MUR(s,'noyer',X0,YA,-X0,YA,0,ZA)
MUR(s,'velours',X0,YB,X0,YA,1.1,HL) if 0 else None
for sg in(-1,1):
    a,b=(YB,YA) if sg<0 else (YA,YB); MUR(s,'velours',sg*X0,b,sg*X0,a,1.1,HL); MUR(s,'noyer',sg*X0,b,sg*X0,a,0,1.1); s.bo('laiton',(sg*(X0-.02),(YA+YB)/2,1.12),(.03,(YB-YA)/2,.03)); s.bo('laiton',(sg*(X0-.02),(YA+YB)/2,.10),(.03,(YB-YA)/2,.10),sauf='z')
    for y in np.arange(YA+.35,YB,1.4): s.bo('laiton',(sg*(X0-.05),y,HL/2+.5),(.05,.05,HL/2-.6),sauf='zZ')
    s.solide((sg*(X0+.25),(YA+YF)/2,4.4),(.25,(YF-YA)/2+.1,5.2)); s.bo('laiton',(sg*(X0-.12),(YA+YB)/2,HL-.35),(.12,(YB-YA)/2,.05)); s.bo(1,(sg*(X0-.12),(YA+YB)/2,HL-.28),(.08,(YB-YA)/2,.012),sauf='z')
s.pan('ciel',(-X0,YB,HL),(2*X0,0,0),(0,YA-YB,0)); s.solide((0,(YA+YF)/2,HL+.2),(X0+.4,(YF-YA)/2,.2))
for r_,z_ in((2.5,.10),(1.75,.26),(1.0,.42)): # lustre : trois anneaux d'or
    t=np.linspace(0,2*np.pi,49); c=np.stack([np.cos(t)*r_,(YB+YA)/2+1.0+np.sin(t)*r_,0*t+HL-1.0-z_],1); q=np.linspace(0,2*np.pi,9); n=np.stack([np.cos(t),np.sin(t),0*t],1); G=np.stack([c+.045*(n*np.cos(p)+V(0,0,1)*np.sin(p)) for p in q],1); s.nappe('laiton',G,12,8); G=np.stack([c+n*(-.05)+V(0,0,w) for w in(-.05,.05)],1); s.nappe(1,G,12,1,inv=True)
    for k in range(4): p=c[k*12]; s.tube('laiton',p,V(p[0]*.4,(YB+YA)/2+1.0+(p[1]-(YB+YA)/2-1.0)*.4,HL),.008,5)
fin('ci_hall',s)
# ---------- palier, deux escaliers, garde-corps
s=S(); ES,LE,Y1,NM=5.0,1.45,28.1,16; LG=4.3; Y2=Y1+LG; gi=LG/NM; mo=ZA/NM
s.pan('moquette',(-X0,YA-.5,ZA),(2*X0,0,0),(0,Y1-YA+.5,0)); s.bo({'':'noyer','z':'platre'},(0,(YA+Y1)/2,ZA-.13),(X0,(Y1-YA)/2,.125),sauf='Z'); s.bo('laiton',(0,Y1+.01,ZA-.02),(X0,.02,.02)); s.solide((0,(YA-.5+Y1)/2,ZA-.13),(X0,(Y1-YA+.5)/2,.13))
for sg in(-1,1):
    x=sg*ES
    for i in range(NM):
        z=ZA-mo*(i+1); y=Y1+gi*i
        if i<NM-0: s.pan('moquette',(x-LE,y,z),(2*LE,0,0),(0,gi,0)) if z>.01 else None; s.pan('moquette',(x+LE,y,z),(-2*LE,0,0),(0,0,mo-.02)); s.bo('laiton',(x,y-.012,z+mo-.010),(LE,.016,.012)); s.bo(1,(x,y+.004,z+mo-.028),(LE,.004,.005),sauf='xXyZ')
    d=V(0,LG,-ZA); an=np.arctan2(d[2],d[1]); R=rx(an); L_=np.linalg.norm(d)/2; s.solide(V(x,(Y1+Y2)/2,ZA/2+.02)-R@V(0,0,.12),(LE,L_+.05,.12),R)
    for q in(-1,1): # limons et main courante
        xx=x+q*(LE+.05); s.bo('noyer',V(xx,(Y1+Y2)/2,ZA/2-.02),(.05,L_+.02,.22),R); s.solide(V(xx,(Y1+Y2)/2,ZA/2+.5),(.05,L_,.55),R)
        for k in range(6): y=Y1+.12+k*(LG-.24)/5; z=ZA*(1-(y-Y1)/LG); s.tube('laiton',(xx,y,z+.05),(xx,y,z+.98),.018,8)
        s.tube('laiton',(xx,Y1-.02,ZA+.98),(xx,Y2,.98),.034,10); s.boule('laiton',(xx,Y2,.98),.06,10); s.tube('laiton',(xx,Y2,0),(xx,Y2,.96),.035,10)
        w=np.array([[V(xx-.004*q*-1,Y1+.1,ZA+.15),V(xx,Y1+.1,ZA+.80)],[V(xx,Y2-.1,.15),V(xx,Y2-.1,.80)]])
for a,b in((-X0,-ES-LE-.1),(-ES+LE+.1,ES-LE-.1),(ES+LE+.1,X0)): # garde-corps du palier
    m,h=(a+b)/2,(b-a)/2; s.tube('laiton',(a,Y1-.05,ZA+.98),(b,Y1-.05,ZA+.98),.034,10); s.solide((m,Y1-.05,ZA+.5),(h,.05,.5))
    for x in np.linspace(a+.06,b-.06,max(2,int((b-a)/.16))): s.tube('laiton' if 0 else 'metal',(x,Y1-.05,ZA),(x,Y1-.05,ZA+.96),.010,6)
fin('ci_escalier',s)
# ---------- comptoir a popcorn sous le palier
s=S(); CY=Y1+1.6; w=2.75; q=np.linspace(-1,1,25); fy=lambda u:CY+.35*(1-u*u)
P0=np.stack([np.stack([-q*w,fy(q),0*q+z],1) for z in(.12,.98)],1); s.nappe('cuirm',P0,6,2,inv=False); s.nappe('laiton',P0*[1,1,0]+np.stack([np.stack([0*q,.01+0*q,0*q+z],1) for z in(0,.12)],1),6,1)
s.nappe('laiton',P0*[1,1,0]+np.stack([np.stack([0*q,.03+0*q,0*q+z],1) for z in(.94,1.0)],1),6,1); s.nappe('granit',np.stack([np.stack([q*w,fy(q)+.08,0*q+1.03],1),np.stack([q*w,0*q+CY-.62,0*q+1.03],1)],1)[::-1],6,1); s.nappe('granit',P0*[1,1,0]+np.stack([np.stack([0*q,.08+0*q,0*q+z],1) for z in(1.0,1.03)],1),6,1)
s.nappe(1,P0*[1,1,0]+np.stack([np.stack([0*q,.035+0*q,0*q+z],1) for z in(.90,.925)],1),6,1); s.bo('noyer',(0,CY-.60,.5),(w,.02,.5)); s.solide((0,CY-.1,.52),(w,.5,.52))
for sg in(-1,1): s.bo('laiton',(sg*w,CY-.28,.5),(.03,.34,.53))
s.solide((0,Y1-.25,1.3),(3.3,.2,1.3)); yb=Y1-.05 # meuble du fond
s.pan('noyer',(3.4,yb,0),(-6.8,0,0),(0,0,2.45)); 
for x in(-2.2,-.75,.75,2.2): g=V(x+.68,yb+.02,1.15); s.nappe('confis',np.array([[g,g+V(0,0,1.05)],[g+V(-1.36,0,0),g+V(-1.36,0,1.05)]]),1,1,N=V(0,1,0)); s.bo('laiton',(x,yb+.03,1.13),(.70,.04,.02)); s.bo(1,(x,yb+.05,2.24),(.68,.03,.012)); s.bo('laiton',(x,yb+.03,2.28),(.70,.05,.02))
s.bo({'':'noyer','Z':'granit'},(0,yb+.22,.5),(3.3,.22,.5),sauf='yz')
mx,my=-1.55,CY-.20 # machine a popcorn
s.bo('cuirm',(mx,my,1.20),(.36,.26,.17)); s.bo('mais',(mx,my,1.47),(.31,.21,.12)); s.bo('cuirm',(mx,my,2.02),(.38,.28,.10)); s.bo(1,(mx,my,1.915),(.30,.20,.008))
for a in(-1,1):
    for b in(-1,1): s.bo('laiton',(mx+a*.34,my+b*.24,1.64),(.014,.014,.28))
s.boule('laiton',(mx,my,1.78),.10,12)
for k,(x,y) in enumerate(((-.85,.05),(-.62,.12),(-.40,.04),(.30,.10),(.55,.02))): # seaux de popcorn
    s.tube('cuirm' if k%2==0 else 0,(x,CY+y,1.03),(x,CY+y,1.27),.075,12,rb=.10); s.boule('mais',(x,CY+y,1.27),.095,10)
s.bo('metal',(1.55,CY-.1,1.22),(.24,.20,.19)); s.bo(2,(1.55,CY+.105,1.27),(.18,.004,.10),sauf='y'); s.bo('metal',(1.55,CY+.02,1.045),(.28,.18,.015))
fin('ci_comptoir',s)
# ---------- facade : mur perce, tour centrale, auvent lumineux
s=S(); TX,HF,HT=3.3,10.4,12.6; OU=(-PD-1.02,-PD+1.02,PD-1.02,PD+1.02); HP=2.25
def perce(r,y,sens,za,zb,x0,x1,hp=HP):
    for a,b,c,d in((x0,OU[0],za,zb),(OU[1],OU[2],za,zb),(OU[3],x1,za,zb),(OU[0],OU[1],hp,zb),(OU[2],OU[3],hp,zb)):
        s.pan(r,(b if sens>0 else a,y,c),((a-b) if sens>0 else (b-a),0,0),(0,0,d-c))
perce('velours',YB,-1,0,HL,-X0,X0); XE=X0+.5
for a,b in((-XE,-TX),(TX,XE)): s.pan('pierre',(b,YF,BASE),(a-b,0,0),(0,0,HF-BASE))
perce('granit',YF+.18,1,0,3.2,-TX,TX); s.pan('granit',(TX,YF+.18,BASE),(-2*TX,0,0),(0,0,-BASE)); s.pan('pierre',(TX,YF+.18,3.2),(-2*TX,0,0),(0,0,HT-3.2))
for sg in(-1,1): MUR(s,'pierre',sg*TX,YF+.18 if sg>0 else YF-1,sg*TX,YF-1 if sg>0 else YF+.18,BASE,HT) if 0 else [s.bo('pierre',(sg*(TX-.02),y_,(z0+z1)/2),(.02,h_,(z1-z0)/2),sauf='yz') for y_,h_,z0,z1 in((YF+.09,.09,BASE,HF),(YF-.4,.58,HF,HT))]
s.pan('pierre',(-TX,YF-.98,HT),(2*TX,0,0),(0,1.16,0)); s.pan('pierre',(-TX,YF-.98,HF),(2*TX,0,0),(0,0,HT-HF)); s.pan('pierre',(-XE,YF-.45,HF),(2*XE,0,0),(0,.45,0)); s.bo('laiton',(0,YF+.02,HF),(XE+.03,.05,.06)); s.bo('laiton',(0,YF+.20,HT),(TX+.05,.06,.07))
for x in OU: s.bo('laiton',(x+(.07 if x in(OU[1],OU[3]) else -.07)*0+(.05 if x in(OU[1],OU[3]) else -.05),(YB+YF+.18)/2,HP/2),(.05,.34,HP/2+.05))
for a in(-PD,PD): s.bo('laiton',(a,(YB+YF+.18)/2,HP+.05),(1.12,.34,.05))
for sg in(-1,1): s.solide((sg*(XE+OU[3])/2,(YB+YF+.1)/2,5),((XE-OU[3])/2,.26,5.75))
s.solide((0,(YB+YF+.1)/2,5),(OU[2],.26,5.75)); s.solide((0,(YB+YF+.1)/2,HP+1.5),(2.3,.26,1.5))
for sg in(-1,1):
    for k in range(5): x=sg*(TX+.62+.85*k+.0); s.bo('laiton' if k in(0,4) else 'granit',(x,YF+.07,(4.7+HF-.4)/2),(.10,.09,(HF-.4-4.7)/2),sauf='y') # cannelures
    for k in range(4): x=sg*(TX+1.045+.85*k); s.pan(1 if k%2==0 else 7,(x+.24,YF+.02,5.2),(-.48,0,0),(0,0,4.2)); [s.bo('metal',(x,YF+.035,z),(.24,.02,.02),sauf='y') for z in(5.2,6.6,8.0,9.4)]
    cadre(s,'aff1' if sg>0 else 'aff2',sg*5.6,YF,1.55,1.35,2.0,1); s.bo('laiton',(sg*(TX+.06),YF+.12,(HF+3)/2+1.2),(.05,.12,(HF-3)/2+1),sauf='y')
    for k,c in((0,3),(1,1),(2,3)): s.bo(c,(sg*(TX-.25-.16*k),YF+.21,8.0),(.025,.03,3.6),sauf='y') # neons
g=V(2.62,YF+.24,8.6); s.nappe('enseigne',np.array([[g,g+V(0,0,1.31)],[g+V(-5.24,0,0),g+V(-5.24,0,1.31)]]),1,1,N=V(0,1,0)); s.bo('laiton',(0,YF+.20,9.255),(2.70,.03,.74))
for k in range(4): r_=1.9-.42*k; t=np.linspace(0,np.pi,25); c=lambda r,y:np.stack([np.cos(t)*r,0*t+y,10.35+np.sin(t)*r],1); s.nappe('laiton' if k%2==0 else 3,np.stack([c(r_,YF+.22+.02*k),c(max(r_-.20,.05),YF+.22+.02*k)],1),12,1,N=V(0,1,0))
fin('ci_facade',s)
s=S(); AX,AY,Z0_,Z1_=5.3,YF+2.5,3.25,4.55 # auvent
s.bo({'':'velours','Z':'metal'},(0,(YF+AY)/2,(Z0_+Z1_)/2),(AX,(AY-YF)/2,(Z1_-Z0_)/2),sauf='yz'); s.pan('metal',(-AX,AY,Z0_),(2*AX,0,0),(0,YF-AY,0))
for z in(Z0_,Z1_): s.bo('laiton',(0,(YF+AY)/2+.03,z),(AX+.06,(AY-YF)/2+.05,.05))
def pano(r,w,h,c,ax): # panneau sur l'auvent
    if ax=='y': g=V(c+w/2,AY+.03,(Z0_+Z1_)/2-h/2); U=V(-w,0,0); N=V(0,1,0)
    else: g=V(ax*(AX+.03),(YF+AY)/2+(-w/2 if ax>0 else w/2)+.1,(Z0_+Z1_)/2-h/2); U=V(0,w*ax,0); N=V(ax,0,0)
    s.nappe(r,np.array([[g,g+V(0,0,h)],[g+U,g+U+V(0,0,h)]]),1,1,N=N)
pano('enseigne',4.24,1.06,0,'y'); [pano('message',2.9,.64,sg*3.72,'y') for sg in(-1,1)]; [pano('message',2.2,.49,0,sg) for sg in(-1,1)]
for x in np.arange(-4.9,5,.70):
    for y in np.arange(YF+.35,AY-.1,.55): s.boule(0,(x,y,Z0_-.02),.055,6)
for x in np.arange(-5.2,5.21,.26): s.boule(1,(x,AY+.08,Z1_+.0),.035,6); s.boule(1,(x,AY+.08,Z0_),.035,6)
for sg in(-1,1): s.tube('laiton',(sg*4.6,AY-.4,Z1_),(sg*4.6,YF,7.2),.03,8)
for i in range(3): z=-.15*(i+1); s.bo({'':'granit','Z':'granit'},(0,YF+.18+.35*i+.175,z+.075),(TX+.6,.175+.0,.075),sauf='yz') if 0 else None
s.solide((0,(YF+AY)/2,(Z0_+Z1_)/2),(AX,(AY-YF)/2,.6)); fin('ci_auvent',s)
s=S(); W_=4.2; LP=1.5 # perron : trois marches larges et tapis rouge
for i in range(4): z=-.12*i; y1=YF+LP+.32*i; s.pan('granit',(-W_,YF+.0,z) if i==0 else (-W_,y1-.32,z),(2*W_,0,0),(0,(LP if i==0 else .32),0)); s.pan('granit',(W_,y1,z-.13),(-2*W_,0,0),(0,0,.13)); s.bo('laiton',(0,y1-.02,z+.002),(W_,.02,.004),sauf='z'); s.pan('velours',(-1.9,YF+.18 if i==0 else y1-.32,z+.012),(3.8,0,0),(0,(LP-.18 if i==0 else .32),0)); s.pan('velours',(1.9,y1+.006,z-.12),(-3.8,0,0),(0,0,.13))
for sg in(-1,1): s.bo('granit',(sg*(W_+.12),YF+LP/2+.5,-.30),(.12,LP/2+.55,.42)); s.solide((sg*(W_+.12),YF+LP/2+.5,-.30),(.12,LP/2+.55,.42))
s.solide((0,YF+LP/2,-.25),(W_,LP/2,.25)); d=V(0,1.75,-.62); R=rx(np.arctan2(d[2],d[1])); L_=np.linalg.norm(d)/2; s.solide(V(0,YF+LP+.875,-.31)-R@V(0,0,.2),(W_,L_,.2),R)
for sg in(-1,1): # cordons de velours
    X=[(sg*2.3,YF+.7),(sg*2.3,YF+1.4+.9)]; zz=[0,-.36]
    for (x,y),z in zip(X,zz): s.tube('laiton',(x,y,z),(x,y,z+.95),.022,10); s.tube('laiton',(x,y,z),(x,y,z+.03),.15,14,rb=.12); s.boule('laiton',(x,y,z+.98),.045,10)
    t=np.linspace(0,1,17); c=np.stack([0*t+sg*2.3,X[0][1]+(X[1][1]-X[0][1])*t,.88-.36*t-.28*np.sin(np.pi*t)],1); q=np.linspace(0,2*np.pi,9); s.nappe('velours',np.stack([c+.028*(V(1,0,0)*np.cos(p)+V(0,0,1)*np.sin(p)) for p in q],1),8,8)
fin('ci_perron',s)
# ---------- affiches du hall
s=S()
for sg in(-1,1):
    cadrex(s,'aff3' if sg>0 else 'aff2',sg*X0,30.6 if 0 else YB-1.6,2.35,1.2,1.79,-sg)
cadre(s,'aff1',-5.0,YB,2.4,1.5,2.24,-1); cadre(s,'aff3',5.0,YB,2.4,1.5,2.24,-1); g=V(3.0,YA+.03,5.45); s.nappe('enseigne',np.array([[g,g+V(0,0,1.2)],[g+V(-4.8-1.2,0,0),g+V(-6.0,0,1.2)]]),1,1,N=V(0,1,0))
for sg in(-1,1):
    s.nappe('plaque',np.array([[V(sg*PX+1.0,YA+.03,ZA+2.45),V(sg*PX+1.0,YA+.03,ZA+2.70)],[V(sg*PX-1.0,YA+.03,ZA+2.45),V(sg*PX-1.0,YA+.03,ZA+2.70)]]),1,1,N=V(0,1,0))
fin('ci_deco',s)
# ---------- vantail (charniere en x=0)
s=S()
for ny in(-1,1): g=V(1.0 if ny>0 else 0,ny*.025,.01); U=V(-1.0*ny,0,0); s.nappe('porte',np.array([[g,g+V(0,0,2.22)],[g+U,g+U+V(0,0,2.22)]]),1,1,N=V(0,ny,0)); s.tube('laiton',(.90,ny*.085,.85),(.90,ny*.085,1.45),.018,10); [s.tube('laiton',(.90,ny*.02,z),(.90,ny*.085,z),.012,6) for z in(.90,1.40)]
for x in(0,1.0): s.pan('laiton',(x,.025 if x==0 else -.025,.01),(0,-.05 if x==0 else .05,0),(0,0,2.22))
s.pan('laiton',(0,-.025,2.23),(1,0,0),(0,.05,0)); fin('ci_porte',s)
for x,y,z in((-5,30.2,2.6),(5,30.2,2.6),(0,31.4,5.4),(0,29.0,2.1),(-5,26.8,4.9),(5,26.8,4.9),(-3.4,34.6,4.4),(3.4,34.6,4.4)): LAMP.append([x,y,z,'hall'])
for x in(-3.4,0,3.4): LAMP.append([x,YF+1.3,2.9,'auvent']); LAMP.append([x,AY+1.6,4.4,'auvent'])
for x,z in((-5.6,3.6),(5.6,3.6),(0,9.4),(-1.8,6.4),(1.8,6.4),(-5.4,7.4),(5.4,7.4)): LAMP.append([x,YF+1.5,z,'neon'])

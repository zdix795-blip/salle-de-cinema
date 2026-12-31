"""La salle : 15,2 m x 25 m x 9 m, 9 rangs de 14 fauteuils. Ecran en y=0, public vers +y. Le public regarde vers -y"""
import sys,json; sys.path.insert(0,'.'); from base3d import *; from salle_tex import REG,A
YF_=37.0 # la facade ; doit suivre dans cine.luau (RUE)
X0,LONG,HAUT=7.6,25.,9.; Y0,PAS,MONT,NR=5.4,1.72,.34,9
SOL=lambda i:MONT*i; YR=lambda i:Y0+PAS*i; ARR=YR(NR); ZA=SOL(NR-1)
Z=V(0,0,1)
def uvr(r,a,b): x,y,w,h=REG[r][:4]; m=2.; return np.stack([(x+m+np.clip(a,0,1)*(w-2*m))/A,(y+m+np.clip(1-b,0,1)*(h-2*m))/A],-1)
def sw(i): return np.array([(i*512+256)/A,(3840+128)/A])
class S(M):
    def nappe(s,r,P,cu,cv,N=None,du=0,dv=0,inv=False):
        """surface courbe ; cu,cv = cases par motif (entiers) ; r = matiere ou numero de couleur"""
        P=np.asarray(P,float); N=normales(P) if N is None else np.asarray(N,float)*np.ones_like(P)
        if inv: P,N=P[:,::-1],-N[:,::-1]
        n,m=P.shape[0]-1,P.shape[1]-1; i,j=np.meshgrid(np.arange(n),np.arange(m),indexing='ij'); 
        if inv: j=m-1-j
        if isinstance(r,int): U=np.broadcast_to(sw(r),(n,m,4,2))
        else:
            a0=((i+du)%cu)/cu; b0=((j+dv)%cv)/cv; a1,b1=a0+1/cu,b0+1/cv
            if inv: b0,b1=b1,b0
            U=np.stack([uvr(r,a0,b0),uvr(r,a1,b0),uvr(r,a1,b1),uvr(r,a0,b1)],2)
        s.cellules(P,N,U)
    def pan(s,r,o,U,W,dec=(0,0),t=None): # normale U x W, carrele
        o,U,W=V(*o),V(*U),V(*W); lu,lw=np.linalg.norm(U),np.linalg.norm(W); n=nor(np.cross(U,W))
        if min(lu,lw)<1e-4: return
        if isinstance(r,int): tu,tw=lu,lw; dec=(0,0)
        else: tu,tw=t or REG[r][4:]
        def cou(l,t,d):
            c=[0.]; x=(np.floor(d/t+1e-6)+1)*t-d
            while x<l-1e-4: c.append(x); x+=t
            return np.r_[c,l]
        for a in zip(*(lambda c:(c[:-1],c[1:]))(cou(lu,tu,dec[0]))):
            for b in zip(*(lambda c:(c[:-1],c[1:]))(cou(lw,tw,dec[1]))):
                k,j=np.floor((dec[0]+sum(a)/2)/tu),np.floor((dec[1]+sum(b)/2)/tw); P=np.array([[o+U*x/lu+W*y/lw for y in b] for x in a]); f=lambda x,y:sw(r) if isinstance(r,int) else uvr(r,np.array((dec[0]+x)/tu-k),np.array((dec[1]+y)/tw-j))
                s.cellules(P,np.broadcast_to(n,P.shape),np.array([[[f(a[0],b[0]),f(a[1],b[0]),f(a[1],b[1]),f(a[0],b[1])]]]))
    def bo(s,r,c,h,R=None,sauf='',col=False,t=None): # boite ; sauf : faces enlevees parmi xXyYzZ (majuscule = cote +)
        c=V(*c); R=np.eye(3) if R is None else R; ex,ey,ez=[R[:,i]*h[i] for i in range(3)]; r=r if isinstance(r,dict) else {'':r}; g=lambda f:r.get(f,r.get(''))
        for f,n,a,b in(('X',ex,ey,ez),('x',-ex,-ey,ez),('Y',ey,-ex,ez),('y',-ey,ex,ez),('Z',ez,ex,ey),('z',-ez,-ex,ey)):
            if f in sauf or g(f) is None: continue
            s.pan(g(f),c+n-a-b,2*a,2*b,t=t)
        if col: s.solide(c,h,R)
    def tube(s,r,p,q,ra,n=8,rb=None):
        p,q=V(*p),V(*q); d=nor(q-p); u=nor(np.cross(d,V(.3,.2,1) if abs(d[2])<.9 else V(1,0,0))); w=np.cross(d,u); t=np.linspace(0,2*np.pi,n+1); N=u*np.cos(t)[:,None]+w*np.sin(t)[:,None]; rb=ra if rb is None else rb
        s.nappe(r,np.stack([p+N*ra,q+N*rb],1),n,1,N=np.stack([N,N],1))
    def boule(s,r,c,ra,n=8):
        t=np.linspace(0,2*np.pi,n+1); f=np.linspace(-np.pi/2,np.pi/2,n//2+1); N=np.stack([np.cos(t)[:,None]*np.cos(f),np.sin(t)[:,None]*np.cos(f),np.sin(f)+0*t[:,None]],-1); s.nappe(r,V(*c)+N*ra,n,n//2,N=N)
P={}; LAMP=[]
def fin(n,s): BO=s.ecrire(n); assert len(BO)<=16,(n,len(BO)); P[n]=BO
AL=(-3.66,-2.60),(2.60,3.66) # allees (bords)
# ---------- sol, gradins
s=S(); s.pan('moquette',(-X0,0,0),(2*X0,0,0),(0,Y0,0)); s.solide((0,Y0/2,-.25),(X0+.3,Y0/2+.3,.25))
for i in range(NR):
    z=SOL(i); fin_=YR(i+1) if i<NR-1 else LONG
    s.pan('moquette',(-X0,YR(i),z),(2*X0,0,0),(0,fin_-YR(i),0),dec=(0,YR(i)))
    if i: 
        s.pan('moquette',(-X0,YR(i),z-MONT),(2*X0,0,0),(0,0,MONT-.035)); s.bo('laiton',(0,YR(i)+.012,z-.012),(X0,.022,.016),sauf='xXz'); s.bo(1,(0,YR(i)-.004,z-.040),(X0,.006,.007),sauf='xXYZ')
        s.solide((0,(YR(i)+LONG)/2,z-MONT/2-.0),(X0+.1,(LONG-YR(i))/2,MONT/2))
fin('ci_sol',s)
s=S() # marches des allees + rampe invisible
for a,b in AL:
    m,h=(a+b)/2,(b-a)/2
    for i in range(1,NR):
        y,z=YR(i),SOL(i); s.bo({'Z':'moquette','':'moquette'},(m,y-.21,z-MONT/2-MONT/4),(h,.21,MONT/4),sauf='zY'); s.bo('laiton',(m,y-.42+.012,z-MONT/2-.010),(h+.004,.022,.014),sauf='z'); s.bo(1,(m,y-.42-.003,z-MONT/2-.036),(h,.006,.007),sauf='xXYZ')
    # rampe en trois morceaux par allee, qui suit le nez des marches
    y0,y1=YR(1)-.62,YR(NR-1)+.10; z0,z1=0.,SOL(NR-1); d=V(0,y1-y0,z1-z0); an=np.arctan2(d[2],d[1]); R=rx(an); L_=np.linalg.norm(d)/2; s.solide(V(m,(y0+y1)/2,(z0+z1)/2)-R@V(0,0,.10),(h-.02,L_,.10),R)
fin('ci_marches',s)
# ---------- murs de cote : vague de lames de noyer
def vague(y,z): return .10+.15*(.5+.5*np.sin(2*np.pi*y/7.5+.55*z+.8*np.sin(.7*z)))*(.35+.65*np.clip((z-.9)/2.5,0,1))
def mur(cote,demi):
    s=S(); sg=cote; ya,yb=(0.0,12.6) if demi==0 else (12.6,LONG); X=sg*X0
    fz=lambda y:0. if y<Y0 else SOL(min(NR-1,int((y-Y0)/PAS)))
    s.pan('tissu',(X,ya if sg>0 else yb,0),(0,(yb-ya)*(1 if sg>0 else -1)*-1 if 0 else 0,0),(0,0,HAUT)) if 0 else None
    o,U=((X,yb,0),(0,ya-yb,0)) if sg>0 else ((X,ya,0),(0,yb-ya,0)) 
    s.pan('tissu',o,U,(0,0,HAUT)); s.solide((X+sg*.25,(ya+yb)/2,HAUT/2),(.25,(yb-ya)/2+.01,HAUT/2)); s.solide((X-sg*.08,(ya+yb)/2,HAUT/2),(.09,(yb-ya)/2,HAUT/2))
    lamp=[3.2,8.2,13.2,18.2,23.0]; zz=np.linspace(.0,7.9,23); n=0
    for y in np.arange(ya+.09,yb-.05,.18):
        if min(abs(y-l) for l in lamp)<.40 or (demi==0 and sg>0 and y<0): continue
        b=fz(y-.1)+.30 if y>Y0 else .30; q=b+(zz/7.9)*(7.95-b); d=vague(y,q); d=np.where(q>7.6,d*np.clip((7.95-q)/.35,0,1)**.5+.02,d); e=.030
        x=X-sg*d; f=lambda yy,xx:np.stack([xx,np.full_like(q,yy),q],1)
        L_=np.stack([f(y-e,X+0*q),f(y-e,x),f(y+e,x),f(y+e,X+0*q)]) # 4 colonnes
        for a in range(3):
            s.nappe('noyer',L_[a:a+2] if sg<0 else L_[a:a+2][::-1],8,5,du=(n*3+a)%8,dv=n%5) ; 
        s.pan('laiton',(X-sg*d[0]-.0,y-e,q[0]+.002),(0,0,.05),(0,2*e,0)) if 0 else None
        n+=1
    # soubassement cuir + laiton, corniche lumineuse
    segs=[(ya,min(yb,Y0))] if ya<Y0 else []; segs+=[(max(ya,YR(i)),min(yb,YR(i+1) if i<NR-1 else LONG)) for i in range(NR) if YR(i)<yb and (YR(i+1) if i<NR-1 else LONG)>ya]
    for a,b in segs:
        z=fz(a+.01); 
        if b-a<.05: continue
        s.bo('metal',(X-sg*.10,(a+b)/2,z+.09),(.10,(b-a)/2,.09),sauf='z'); s.bo('laiton',(X-sg*.105,(a+b)/2,z+.19),(.105,(b-a)/2,.012),sauf='z')
    s.bo('laiton',(X-sg*.17,(ya+yb)/2,8.03),(.17,(yb-ya)/2,.05)); s.bo(1,(X-sg*.20,(ya+yb)/2,8.09),(.10,(yb-ya)/2,.012),sauf='z')
    for l in lamp: # appliques art deco
        if not ya<l<yb: continue
        z=fz(l)+2.45; s.bo('metal',(X-sg*.02,l,z+.2),(.03,.33,2.0)); s.bo('laiton',(X-sg*.055,l,z),(.012,.17,.62))
        for k in range(5): r=.17-.024*k; h=.16+.085*k; t=np.linspace(-np.pi/2,np.pi/2,9); N=np.stack([-sg*np.cos(t),np.sin(t),0*t],1); c=V(X-sg*.065,l,z); s.nappe('laiton' if k%2==0 else 1,np.stack([c+N*r+Z*-h,c+N*r+Z*h],1),8,1,N=np.stack([N,N],1),inv=sg<0)
        LAMP.append([X-sg*.45,l,z+.75,'applique']); LAMP.append([X-sg*.45,l,z-.75,'applique'])
    for y in ([5.7,10.7] if demi==0 else [15.7,20.7]): # enceintes
        R=rz(-sg*.0)@ry(sg*np.radians(14)); c=V(X-sg*.42,y,6.35); s.bo('metal',c,(.17,.26,.40),R); g=c-sg*R[:,0]*.172; s.bo('grille',g,(.006,.235,.375),R)
    fin('ci_mur_%s%d'%('g' if sg<0 else 'd',demi),s)
for c in(-1,1):
    for d in(0,1): mur(c,d)
# ---------- plafond etoile et voiles suspendus
s=S(); s.pan('ciel',(-X0,LONG,HAUT),(2*X0,0,0),(0,-LONG,0)); s.solide((0,LONG/2,HAUT+.2),(X0+.4,LONG/2+.3,.2))
for k in range(6):
    y0=4.4+3.45*k; u=np.linspace(-6.1,6.1,33); t=np.linspace(0,1,9); hh=lambda x,q:8.05+.42*np.cos(x/6.1*np.pi*1.5+k*.55)-.30*(2*q-1)**2*-1; 
    y=lambda q:y0+2.1*q+0*u; B=np.stack([np.stack([u,y(q),hh(u,q)-.25],1) for q in t],1); s.nappe('noyer',B,8,8,inv=True); s.nappe('metal',B+V(0,0,.09),8,4)
    for q in(0,1): e=np.stack([np.stack([u,y(q),hh(u,q)-.25],1),np.stack([u,y(q),hh(u,q)-.16],1)],1); s.nappe('laiton',e,8,1,inv=(q==1)) 
    for sx in(0,-1): e=np.stack([B[sx],B[sx]+V(0,0,.09)],1); s.nappe('laiton',e,8,1,inv=(sx==0))
    c=np.stack([np.stack([u,y0-.05+0*u,hh(u,0)-.17],1),np.stack([u,y0-.05+0*u,hh(u,0)-.135],1)],1); s.nappe(2,c,8,1)
    for x in(-4.6,-1.55,1.55,4.6): # spots
        z=8.05+.42*np.cos(x/6.1*np.pi*1.5+k*.55)-.25; s.tube('laiton',(x,y0+1.05,z-.045),(x,y0+1.05,z+.03),.085,12); s.pan(0,(x-.05,y0+1.10,z-.038),(.1,0,0),(0,-.1,0))
    LAMP.append([0,y0+1.05,7.3,'voile']); 
    for x in(-5.3,5.3): s.tube('metal',(x,y0+1.05,7.9),(x,y0+1.05,9),.008,5)
fin('ci_plafond',s)
# ---------- scene, cadre, rideaux
s=S(); s.pan('tissu',(X0,.0,0),(-2*X0,0,0),(0,0,HAUT)); s.solide((0,-.25,HAUT/2),(X0+.4,.25,HAUT/2))
t=np.linspace(0,1,41); fx=-X0+2*X0*t; fy=1.75+.75*np.sin(np.pi*t); H_=.72
s.nappe('noyer',np.stack([np.stack([fx,0*t+.02,0*t+H_],1),np.stack([fx,fy,0*t+H_],1)],1),6,1); a=np.stack([np.stack([fx,fy,0*t],1),np.stack([fx,fy,0*t+H_],1)],1); s.nappe('velours' if 0 else 'noyer',a,6,2,inv=True)
for z,r,m in((H_-.02,.045,'laiton'),(.05,.05,'laiton'),(H_-.11,.012,1)): 
    c=np.linspace(-np.pi/2,np.pi/2,6); g=np.stack([np.stack([fx,fy+r*np.cos(q),0*t+z+r*np.sin(q)],1) for q in c],1); s.nappe(m,g,8,5,inv=True)
for k in range(8): x=-X0+2*X0*(k+.5)/8; s.solide((x,.95+.375*np.sin(np.pi*(k+.5)/8),H_/2),(X0/8+.01,.95+.375*np.sin(np.pi*(k+.5)/8),H_/2))
CX,CZ0,CZ1=6.55,1.45,7.05 # ecran 13,1 x 5,57 legerement courbe
for sg in(-1,1): s.bo('laiton',(sg*(CX+.11),.62,(CZ0+CZ1)/2),(.09,.10,(CZ1-CZ0)/2+.2)); 
s.bo('laiton',(0,.62,CZ1+.11),(CX+.2,.10,.09)); s.bo('laiton',(0,.62,CZ0-.11),(CX+.2,.10,.09)); s.bo('metal',(0,.40,(CZ0+CZ1)/2),(CX+.05,.05,(CZ1-CZ0)/2+.05),sauf='y'); s.bo('metal',(0,.3,CZ0-.45),(CX+.3,.28,.32))
fin('ci_scene',s)
s=S(); u=np.linspace(CX,-CX,25); f=lambda z:np.stack([u,.46+.10*(u/CX)**2,0*u+z],1)
s.nappe('ecran',np.stack([f(CZ0),f(CZ1)],1),24,1,N=V(0,1,0)); 
fin('ci_ecran',s)
s=S() # rideaux de velours, plis serres, cantonniere en festons
def rideau(x0,x1,z0,z1,y,am,plis,larg=lambda z:1.):
    n=plis*8; q=np.linspace(0,1,n+1); zz=np.linspace(z0,z1,25); G=np.zeros((n+1,25,3)); c=x0 if abs(x0)>abs(x1) else x1
    for j,z in enumerate(zz):
        w=larg((z-z0)/(z1-z0)); x=c+((x0+(x1-x0)*q)-c)*w; ph=q*plis*2*np.pi; d=am*(np.sin(ph)+.28*np.sin(2.3*ph+1.7)+.15*np.sin(z*1.3+ph*.5)); G[:,j]=np.stack([x,y+d,0*x+z],1)
    s.nappe('velours',G,12,6,inv=True)
att=lambda v:.62+.38*np.abs(np.clip((v-.30)/.45,-.8,1))**1.3
for sg in(-1,1): 
    a,b=(sg*X0,sg*5.55); rideau(min(a,b),max(a,b),H_,8.6,1.05,.075,13,att); z=H_+.30*(8.6-H_); s.bo('laiton',(sg*(X0-.62),1.05,z),(.66,.14,.045)); s.boule('laiton',(sg*(X0-1.26),1.19,z-.05),.07,10)
n=7
for k in range(n): # festons
    x0=-X0+2*X0*k/n; w=2*X0/n; q=np.linspace(0,1,17); r=np.linspace(0,1,15); G=np.stack([np.stack([x0+w*q,1.22+.10*np.sin(np.pi*q)*(.3+v)+.035*np.sin(v*7*np.pi)*np.sin(np.pi*q),8.75-v*(.75+.80*np.sin(np.pi*q))],1) for v in r[::-1]],1); s.nappe('velours',G,8,7,inv=True)
    g=G[:,0]; s.nappe('laiton',np.stack([g+V(0,.012,-.10),g+V(0,.012,0)],1),16,1,inv=True)
    s.tube('velours',(x0,1.20,6.95),(x0,1.24,8.75),.05,10,rb=.13); s.boule('laiton',(x0,1.22,6.93),.065,10); s.tube('laiton',(x0,1.22,6.65),(x0,1.22,6.90),.055,10,rb=.03)
s.bo('laiton',(0,1.24,8.80),(X0,.10,.07)); fin('ci_rideaux',s)
# ---------- mur du fond, portes, cabine de projection
s=S(); PX=5.0; z=ZA; s.solide((0,LONG+.25,HAUT/2),(PX-1.02,.25,HAUT/2)); [s.solide((sg*(PX+1.02+X0+.4)/2,LONG+.25,HAUT/2),((X0+.4-PX-1.02)/2,.25,HAUT/2)) for sg in(-1,1)]; s.solide((0,LONG+.25,(ZA+2.25+HAUT)/2),(X0,.25,(HAUT-ZA-2.25)/2))
def fond(x0,x1,a,b,r='tissu'): s.pan(r,(x0,LONG,a),(x1-x0,0,0),(0,0,b-a)) if 0 else s.pan(r,(x1,LONG,a),(x0-x1,0,0),(0,0,b-a))
def fond(x0,x1,a,b,r='tissu'): s.pan(r,(x0,LONG,a),(x1-x0,0,0),(0,0,b-a))
for q0,q1,q2,q3 in((-X0,-PX-1.02,z,HAUT),(-PX+1.02,PX-1.02,z,HAUT),(PX+1.02,X0,z,HAUT),(-PX-1.02,-PX+1.02,z+2.25,HAUT),(PX-1.02,PX+1.02,z+2.25,HAUT)): fond(q0,q1,q2,q3)
for sg in(-1,1): # double porte capitonnee
    for x in(-1.09,1.09): s.bo('laiton',(sg*PX+x,LONG+.25,z+1.15),(.08,.33,1.15),sauf='z')
    s.bo('laiton',(sg*PX,LONG+.25,z+2.33),(1.17,.33,.08)); s.bo('metal',(sg*PX,LONG-.08,z+2.66),(.42,.06,.21),sauf='Y'); g=V(sg*PX-.38,LONG-.145,z+2.48); s.nappe('sortie',np.array([[g,g+V(0,0,.36)],[g+V(.76,0,0),g+V(.76,0,.36)]]),1,1,N=V(0,-1,0)); LAMP.append([sg*PX,LONG-.7,z+2.5,'sortie'])
s.bo('metal',(0,LONG-.06,z+3.45),(1.25,.07,.50),sauf='Y'); s.pan(1,(-1.05,LONG-.135,z+3.12),(2.1,0,0),(0,0,.66)); 
for x in(-1.15,0,1.15): s.bo('laiton',(x,LONG-.14,z+3.45),(.03,.03,.42))
s.tube('metal',(0.5,LONG-.42,z+3.40),(0.5,LONG-.10,z+3.42),.13,16); s.tube('laiton',(0.5,LONG-.46,z+3.40),(0.5,LONG-.40,z+3.40),.145,16); s.pan(0,(.41,LONG-.43,z+3.31),(.18,0,0),(0,0,.18))
g=V(-1.6,LONG-.03,z+2.30); s.nappe('plaque',np.array([[g,g+V(0,0,.40)],[g+V(3.2,0,0),g+V(3.2,0,.40)]]),1,1,N=V(0,-1,0))
for y in np.r_[np.arange(-3.6,-1.4,.18),np.arange(1.45,3.7,.18),np.arange(-7.5,-6.35,.18),np.arange(6.4,7.55,.18)]:
    s.bo('noyer',(y,LONG-.07,(z+.2+7.9)/2),(.03,.05+.03*np.sin(y*2.4),(7.9-z-.2)/2),sauf='Yz')
s.bo('laiton',(0,LONG-.10,8.03),(X0,.10,.05)); s.bo(1,(0,LONG-.12,8.09),(X0,.07,.012),sauf='z')
yb=ARR+.95 # muret arriere avec main courante
for a,b in((-X0+.2,AL[0][0]-.1),(AL[0][1]+.1,AL[1][0]-.1),(AL[1][1]+.1,X0-.2)):
    m,h=(a+b)/2,(b-a)/2; s.bo({'':'cuirm','Z':'noyer'},(m,yb,z+.50),(h,.08,.50),sauf='z',col=True); s.bo('laiton',(m,yb,z+1.02),(h+.02,.10,.02)); s.bo('laiton',(m,yb,z+.06),(h+.005,.086,.05),sauf='z')
fin('ci_fond',s)
# coque exterieure
s=S(); e=.5; LT=YF_; BB=-.75; HH=HAUT+.5
for f in((-X0-e,LT,0,0,-LT-e),(X0+e,-e,0,0,LT+e)): s.pan('pierre',(f[0],f[1],BB),(0,f[4],0),(0,0,HH-BB))
s.pan('pierre',(-X0-e,-e,BB),(2*X0+2*e,0,0),(0,0,HH-BB)); s.pan('platre',(-X0-e,-e,HH),(2*X0+2*e,0,0),(0,LT+e,0))
for sg in(-1,1): # pilastres, bandeaux et soubassement
    x=sg*(X0+e)
    for y in np.arange(1.2,LT-.5,4.0): s.bo('granit',(x+sg*.06,y,(HH+BB)/2),(.08,.28,(HH-BB)/2)); s.bo('laiton',(x+sg*.15,y,5.5),(.012,.10,3.0))
    s.bo('granit',(x+sg*.04,(LT-e)/2,-.15),(.05,(LT+e)/2,.60)); s.bo('laiton',(x+sg*.07,(LT-e)/2,HH-.12),(.08,(LT+e)/2,.10)); s.bo('laiton',(x+sg*.05,(LT-e)/2,.48),(.06,(LT+e)/2,.025))
s.bo('laiton',(0,-e-.05,HH-.12),(X0+e+.1,.08,.10)); s.bo('granit',(0,-e-.04,-.15),(X0+e,.05,.60)); fin('ci_coque',s)
exec(open('hall.py',encoding='utf8').read())
json.dump(P,open('boites_salle.json','w')); 
# ---------- plan : ou va chaque piece
F=[[n,0,0,0] for n in P if n!='ci_porte']
for i in range(NR):
    y,z=YR(i)+1.02,SOL(i)
    for x,n in((-6.26,2),(-4.64,2),(4.64,2),(6.26,2),(-1.215,3),(1.215,3)): F.append(['ci_f%d'%n,x,round(y,3),round(z,3)])
json.dump(dict(pieces=F,lampes=LAMP,sieges=0),open('plan.json','w')); print(len(F),'objets',len(LAMP),'lampes')

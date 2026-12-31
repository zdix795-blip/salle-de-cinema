"""Fauteuil de cinema : geometrie, depliage, matieres peintes au pixel. Avant = -y"""
import json,sys; sys.path.insert(0,'.'); from base3d import *; from PIL import Image
A=4096; C=[] # cartes : (m, n, mat, larg m, haut m, P, N, coutures)
def noeuds(h,r,k,div):
    a=np.linspace(0,np.pi/2,k+1); arc=r*(1-np.cos(a)); 
    g=np.r_[-h+arc,np.linspace(-h+r,h-r,div+1)[1:-1],(h-arc)[::-1]]; return g
def rbox(c,h,r,mat,R=None,div=(6,6,2),k=3,bombe=None,creux=None,piv=(0,0,0),cout=True,sauf=(),forme=None):
    """boite arrondie ; bombe={face:hauteur} ; creux={face:[(axe,pos,prof,larg)]}"""
    h=np.array(h,float); G=[noeuds(h[i],r,k,div[i]) for i in range(3)]; R=np.eye(3) if R is None else R
    for ax in range(3):
        for sg in(1,-1):
            f=('x','y','z')[ax]+('+' if sg>0 else '-')
            if f in sauf: continue
            a,b=[(1,2),(0,2),(0,1)][ax]; g=np.zeros((len(G[a]),len(G[b]),3)); g[...,a],g[...,b]=np.meshgrid(G[a],G[b],indexing='ij'); g[...,ax]=sg*h[ax]
            inn=np.clip(g,-(h-r),h-r); P=inn+r*nor(g-inn)
            qa,qb=np.clip(g[...,a]/h[a],-1,1),np.clip(g[...,b]/h[b],-1,1); w=(1-qa**4)*(1-qb**4)
            P[...,ax]+=sg*(bombe or {}).get(f,0)*w
            for (e,p,pr,la) in (creux or {}).get(f,[]): P[...,ax]-=sg*pr*np.exp(-((g[...,e]-p)/la)**2)*np.clip(3*w,0,1)
            if forme: P=forme(P)
            N=normales(P); mid=np.zeros(3); mid[ax]=sg
            if (N[N.shape[0]//2,N.shape[1]//2]@mid)<0: P,N=P[:,::-1],-N[:,::-1]
            P=(P-piv)@R.T+piv+np.array(c); N=N@R.T
            C.append([P,N,mat,cout])
def anneau(c,r0,r1,h,mat,n=20,R=None): # anneau rond dresse
    t=np.linspace(0,2*np.pi,n+1); s=np.linspace(0,2*np.pi,9); rm,rr=(r0+r1)/2,(r1-r0)/2
    P=np.stack([np.stack([(rm+rr*np.cos(q))*np.cos(t),(rm+rr*np.cos(q))*np.sin(t),h*np.sin(q)+0*t],-1) for q in s]); N=np.stack([np.stack([np.cos(q)*np.cos(t),np.cos(q)*np.sin(t),np.sin(q)+0*t],-1) for q in s])
    C.append([(P+c).swapaxes(0,1),N.swapaxes(0,1),mat,False])
def disque(c,r,mat,n=20,ax=2,creux=0.):
    t=np.linspace(0,2*np.pi,n+1); s=np.array([1e-4,.5,1.]); P=np.stack([np.stack([r*q*np.cos(t),r*q*np.sin(t),0*t-creux*(1-q)],-1) for q in s]).swapaxes(0,1)[:, :]; N=np.zeros_like(P); N[...,2]=1
    if ax==1: P=P@rx(np.pi/2).T; N=N@rx(np.pi/2).T
    if ax==-1: P=P@rx(-np.pi/2).T; N=N@rx(-np.pi/2).T
    C.append([P+c,N,mat,False])
def cylindre(c,r,h,mat,n=20):
    t=np.linspace(0,2*np.pi,n+1); P=np.stack([np.stack([r*np.cos(t),r*np.sin(t),0*t+z],-1) for z in(0,h)],1); N=np.stack([np.stack([np.cos(t),np.sin(t),0*t],-1)]*2,1); C.append([P+c,N,mat,False])
def jonc(pts,r,mat,ferme=True,n=5): # passepoil
    p=np.array(pts,float); q=np.r_[p[-1:],p,p[:1]] if ferme else np.r_[p[:1]*2-p[1:2],p,p[-1:]*2-p[-2:-1]]; T=nor(q[2:]-q[:-2]); 
    if ferme: p=np.r_[p,p[:1]]; T=np.r_[T,T[:1]]
    m=p.mean(0); U=nor((p-m)-np.sum((p-m)*T,1)[:,None]*T); W=np.cross(T,U); a=np.linspace(0,2*np.pi,n+1); N=U[:,None]*np.cos(a)[None,:,None]+W[:,None]*np.sin(a)[None,:,None]
    P=p[:,None]+r*N; g=np.cross(P[1,0]-P[0,0],P[0,1]-P[0,0]); 
    if g@N[0,0]<0: P,N=P[:,::-1],N[:,::-1]
    C.append([P,N,mat,False])
def tour(hx,hy,r,k=4,m=4): # contour arrondi
    L=[]
    for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for a in np.linspace(0,np.pi/2,k+1): t=a+q*np.pi/2; L.append((sx*(hx-r)+r*np.cos(t),sy*(hy-r)+r*np.sin(t)))
    return np.array(L)
CUIR,NOIR,CHROME,PLAST,LED,LAITON,PASSE=range(7)
def bras(x):
    rbox((x,-.02,.315),(.088,.40,.245),.045,CUIR,div=(2,7,4),k=3,bombe={'x+':.012,'x-':.012},creux={'x+':[(2,.13,.007,.012)],'x-':[(2,.13,.007,.012)],'y-':[(2,.13,.007,.012)]},sauf=('z-','z+'))
    rbox((x,-.02,.585),(.098,.415,.042),.036,NOIR,div=(3,9,1),k=3,bombe={'z+':.014},creux={'z+':[(1,-.165,.007,.010)]})
    z=.634; y=-.30
    anneau(V(x,y,z),.042,.053,.007,CHROME); disque(V(x,y,z-.004),.0465,PLAST,creux=.0)
    cylindre(V(x,y,z-.02),.052,.02,CHROME)
    rbox((x,-.429,.36),(.045,.004,.018),.003,LAITON,div=(1,1,1),k=1,cout=False,sauf=('y+',))
def siege():
    rbox((0,.02,.15),(.325,.33,.15),.02,PLAST,div=(1,1,1),k=2,cout=False,sauf=('z-','z+'))
    rbox((0,-.318,.022),(.29,.006,.007),.003,LED,div=(1,1,1),k=1,cout=False,sauf=('y+',))
    # assise : deux coussins, un creux au milieu
    T=rx(np.radians(-5))
    rbox((0,-.06,.385),(.315,.345,.105),.055,CUIR,R=T,div=(9,11,2),k=4,bombe={'z+':.034,'y-':.012},creux={'z+':[(1,-.09,.020,.016),(1,.12,.020,.016),(0,.0,.0,.02)]},sauf=('z-',))
    p=tour(.301,.331,.055); jonc(np.c_[p,np.full(len(p),.092)]@T.T+V(0,-.06,.385),.0065,PASSE)
    # repose-pieds replie
    rbox((0,-.395,.215),(.312,.036,.125),.028,CUIR,R=rx(np.radians(6)),div=(7,1,6),k=3,bombe={'y-':.018},creux={'y-':[(2,.0,.012,.012)]},sauf=('y+',))
    # dossier : six boudins, appui-tete, oreilles
    D=rx(np.radians(-15)); piv=V(0,.24,.46)
    def forme(P): Q=P.copy(); Q[...,1]-=.16*np.clip(np.abs(P[...,0])-.10,0,1)**1.35; return Q
    def dos(c,h,r,mat,**k): rbox(D@V(*c)+piv,h,r,mat,R=D,**k)
    dos((0,.0,.32),(.312,.075,.375),.055,CUIR,div=(9,1,30),k=4,bombe={'y-':.030},creux={'y-':[(2,z,.034,.017) for z in(-.255,-.135,-.015,.105,.225)]},forme=forme,sauf=('y+',))
    dos((0,-.018,.785),(.255,.070,.110),.060,CUIR,div=(8,1,5),k=4,bombe={'y-':.026,'z+':.01},forme=forme,sauf=('y+',))
    for sx in(-1,1): dos((sx*.272,-.055,.775),(.040,.095,.115),.036,NOIR,div=(1,2,3),k=3)
    dos((0,.085,.40),(.305,.035,.50),.032,NOIR,div=(3,1,5),k=3,bombe={'y+':.018},creux={'y+':[(2,.18,.006,.010)]},sauf=('y-',))
    q=D@V(0,.150,.62)+piv; rbox(q+V(0,-.012,0),(.055,.005,.030),.004,LAITON,R=D,div=(1,1,1),k=1,cout=False,sauf=('y-',))
def deplier():
    """range les cartes dans l'image 4096 ; echelle commune, petites pieces a la meme echelle"""
    I=[]
    for k,(P,N,mat,co) in enumerate(C):
        a=np.linalg.norm(np.diff(P,axis=0),axis=2).max(1); b=np.linalg.norm(np.diff(P,axis=1),axis=2).max(0); u=np.r_[0,np.cumsum(a)]; v=np.r_[0,np.cumsum(b)]; I.append((u,v))
    def essai(e):
        F=[]; 
        for k,(u,v) in enumerate(I):
            w,h=int(u[-1]*e)+13,int(v[-1]*e)+13; t=h>w; F.append((max(w,h),min(w,h),k,t))
        F.sort(key=lambda f:(-f[1],-f[0])); y=0; et=[] ; R={}
        for w,h,k,t in F:
            if w>A: return None
            for E in et:
                if E[2]+w<=A and h<=E[1]: R[k]=(E[2],E[0],w,h,t); E[2]+=w; break
            else:
                if y+h>A: return None
                et.append([y,h,w]); R[k]=(0,y,w,h,t); y+=h
        return R
    lo,hi=100,6000
    while hi-lo>5: m=(lo+hi)/2; lo,hi=(m,hi) if essai(m) else (lo,m)
    return lo,essai(lo),I
def main():
    siege(); n0=len(C); bras(-.405); n1=len(C); e,R,I=deplier(); print('cartes',len(C),'echelle',int(e),'px/m')
    # peinture
    rng=np.random.default_rng(1); T=1024; tm=.16 # tuile de cuir : 16 cm
    g1=cellules(T,T,64,2); g2=cellules(T,T,23,5); f=fbm2(T,T,6,5,3); grain=.00016*pas(g1,0,.32)+.00012*pas(g2,0,.12)+.00010*f
    U=fbm2(A,A,5,6,9)
    h=np.zeros((A,A),np.float32); alb=np.zeros((A,A,3),np.float32); ru=np.full((A,A),.6,np.float32); me=np.zeros((A,A),np.float32)
    MAT={CUIR:((.215,.020,.028),.42,0),NOIR:((.028,.026,.027),.46,0),CHROME:((.62,.62,.64),.16,1),PLAST:((.022,.022,.024),.5,0),LED:((.45,.75,1.),.5,0),LAITON:((.78,.56,.25),.26,1),PASSE:((.60,.43,.22),.45,0)}
    parts=[]
    for k,(P,N,mat,co) in enumerate(C):
        x,y,w,hh,t=R[k]; u,v=I[k]; a=(u*e+6); b=(v*e+6); col,r0,m0=MAT[mat]; yy,xx=np.mgrid[y:y+hh,x:x+w]; s=np.s_[y:y+hh,x:x+w]
        alb[s]=col; ru[s]=r0; me[s]=m0; W_,H_=(w,hh)
        if mat in(CUIR,NOIR):
            q=int(T/(tm*e)*1) or 1; f_=T/(tm*e); gi=grain[(yy*f_).astype(int)%T,(xx*f_).astype(int)%T]; h[s]=gi; us=U[s]
            alb[s]*=(1+.55*us+.30*(gi/.00025-.7))[...,None]; ru[s]+=.16*us-.05*(gi/.0003-.5)
            if co and min(w,hh)>.09*e: # double couture le long des bords
                d=np.minimum(np.minimum(xx-x-6,x+w-7-xx),np.minimum(yy-y-6,y+hh-7-yy))/e
                lon=np.where(np.minimum(xx-x,x+w-xx)<np.minimum(yy-y,y+hh-yy),yy,xx)/e
                for dd in(.026,.034):
                    fil=np.exp(-((d-dd)/.0011)**2)*(((lon/.0075)%1)<.70); h[s]+=.0007*fil-.0005*np.exp(-((d-dd)/.0024)**2); alb[s]=alb[s]*(1-fil[...,None])+np.array((.62,.45,.24))*fil[...,None]; ru[s]=ru[s]*(1-fil)+.7*fil
        elif mat==LAITON: h[s]=.00002*rng.normal(size=(1,w)); ru[s]+=.05*rng.random((hh,1))
        ua=np.stack(np.meshgrid(a,b,indexing='ij'),-1)
        if t: ua=ua[...,::-1]
        parts.append((P,N,(ua+V(x,y))/A))
    n=nrm(h,1/e,1/e); n[...,:2]=np.clip(n[...,:2],-1,1); n=nor(n)
    np.savez('tex/siege_brut.npz',alb=alb.clip(0,1).astype('f2'),n=((n*.5+.5)*255).astype('u1'),ru=ru.clip(.05,1).astype('f2'),me=me.astype('u1'))
    def piece(l,d=0.):
        m=M()
        for P,N,U in l:
            U4=np.stack([U[:-1,:-1],U[1:,:-1],U[1:,1:],U[:-1,1:]],2); m.cellules(P,N,U4)
        return m
    S,B=piece(parts[:n0]),piece(parts[n0:n1]); u=M(); u.ajoute(S); u.ajoute(B); u.ajoute(B,d=(.81,0,0)); u.ecrire('fauteuil')
    BO={}
    for n_ in(2,3):
        u=M()
        for i in range(n_):
            x=(i-(n_-1)/2)*.81; u.ajoute(S,d=(x,0,0)); u.ajoute(B,d=(x,0,0)); u.solide((x,-.03,.24),(.30,.37,.24)); u.solide((x,.37,.80),(.30,.10,.50),rx(np.radians(15)))
        u.ajoute(B,d=(((n_-1)/2+1)*.81,0,0))
        for i in range(n_+1): u.solide(((i-n_/2)*.81,-.02,.31),(.09,.40,.31))
        BO['ci_f%d'%n_]=u.ecrire('ci_f%d'%n_)
    json.dump(BO,open('boites_siege.json','w'))
main()

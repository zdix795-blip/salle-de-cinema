"""Outils communs : surfaces, cartes de matiere, ecriture des pieces"""
import numpy as np
V=lambda *a:np.array(a,float)
def nor(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def normales(P):
    a=np.gradient(P,axis=0); b=np.gradient(P,axis=1); return nor(np.cross(a,b))
class M:
    def __init__(s): s.t=[]; s.b=[]
    def cellules(s,P,N,U4): # P,N (n,m,3) ; U4 (n-1,m-1,4,2) coins (i,j),(i+1,j),(i+1,j+1),(i,j+1)
        q=np.stack([P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]],2); n=np.stack([N[:-1,:-1],N[1:,:-1],N[1:,1:],N[:-1,1:]],2)
        W=np.concatenate([q,n,U4],-1).reshape(-1,4,8); T=np.concatenate([W[:,[0,1,2]],W[:,[0,2,3]]]); 
        ar=np.linalg.norm(np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]),axis=1); s.t.append(T[ar>1e-9])
    def ajoute(s,o,R=None,d=(0,0,0)):
        for T in o.t:
            T=T.copy(); 
            if R is not None: T[...,:3]=T[...,:3]@R.T; T[...,3:6]=T[...,3:6]@R.T
            T[...,:3]+=d; s.t.append(T)
        for c,h,Q in o.b: Q=np.eye(3) if Q is None else np.array(Q); R_=np.eye(3) if R is None else R; s.b.append([(R_@np.array(c)+d).tolist(),h,(Q@R_.T).tolist()])
    def solide(s,c,h,R=None): s.b.append([list(map(float,c)),list(map(float,h)),None if R is None else np.array(R).T.tolist()])
    def tableau(s):
        T=np.concatenate(s.t); T[...,3:6]=nor(T[...,3:6]); g=np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]); f=(g*T[...,3:6].sum(1)).sum(1)<0; T[f]=T[f][:,[0,2,1]]; u,i=np.unique(T.reshape(-1,8).round(5),axis=0,return_inverse=True); return u,i.reshape(-1,3)
    def ecrire(s,nom,dos='out'):
        u,i=s.tableau(); assert len(u)<65000 and len(i)<65000,(nom,len(u),len(i)); np.save(f'{dos}/{nom}.npy',np.concatenate([u,np.zeros((0,8))])); np.savetxt(f'{dos}/{nom}.v',u,'%.5f'); np.savetxt(f'{dos}/{nom}.t',i,'%d'); print(nom,len(u),'pts',len(i),'tri',len(s.b),'boites'); return s.b
def fbm2(H,W,f,n=5,seed=0): # bruit raccordable
    r=np.random.default_rng(seed); o=np.zeros((H,W))
    y,x=np.meshgrid(np.arange(H)/H,np.arange(W)/W,indexing='ij')
    for k in range(n):
        F=f*2**k; g=r.random((F,F)); a,b=y*F,x*F; i,j=a.astype(int),b.astype(int); u,v=a-i,b-j; u=u*u*(3-2*u); v=v*v*(3-2*v); i1,j1=(i+1)%F,(j+1)%F
        o+=((g[i,j]*(1-v)+g[i,j1]*v)*(1-u)+(g[i1,j]*(1-v)+g[i1,j1]*v)*u-.5)*.5**k
    return o
def cellules(H,W,F,seed=0): # cuir : distance a la limite des cellules, raccordable
    r=np.random.default_rng(seed); g=r.random((F,F,2)); y,x=np.meshgrid(np.arange(H)/H*F,np.arange(W)/W*F,indexing='ij'); i,j=y.astype(int),x.astype(int); d1=np.full((H,W),9.); d2=d1.copy()
    for a in(-1,0,1):
        for b in(-1,0,1):
            p=g[(i+a)%F,(j+b)%F]; d=np.hypot(i+a+p[...,0]-y,j+b+p[...,1]-x); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); d1=np.minimum(d1,d)
    return d2-d1
def pas(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nrm(h,mx,my): # h en metres ; +v vers le bas de l'image
    return nor(np.stack([-(np.roll(h,-1,1)-np.roll(h,1,1))/(2*mx),-(np.roll(h,-1,0)-np.roll(h,1,0))/(2*my),np.ones_like(h)],-1))

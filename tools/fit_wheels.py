import json,numpy as np,subprocess,ast
from scipy.optimize import least_squares
out=subprocess.run(["python3","tools/find_wheels.py"],capture_output=True,text=True).stdout.splitlines()[:-1]
obs=[]
for l in out:
    f,r=l.split(" ",1);f=int(f)
    if f in(13,14,15,31,32,33):continue
    r=[b for b in ast.literal_eval(r) if b[3]-b[2]>55]
    big=sorted(r,key=lambda b:-b[4])[:2]
    for b in big:
        obs.append((f,b))
# units inch. car x forward, y left, z up
t=np.linspace(0,2*np.pi,48,endpoint=False)
def proj(p,f,front,side,r=None):
    F,D,H,pit,cx,cy,xf,hw,zw,R,da=p;R=R if r is None else r
    th=np.radians((f-5)*10+da)
    c=np.array([xf if front else xf-107.1,side*hw,zw])
    P=np.stack([c[0]+R*np.cos(t),np.full_like(t,c[1]),c[2]+R*np.sin(t)],1)
    # camera orbit: f=5 looks at left side (+y); increasing f moves to the rear
    d=np.array([-np.sin(th),np.cos(th),0]);C=D*d+np.array([0,0,H])
    fw=-d*np.cos(pit)+np.array([0,0,-np.sin(pit)]);rt=np.array([np.cos(th),np.sin(th),0])*-1
    up=np.cross(rt,fw);q=P-C;z=q@fw
    return cx+F*(q@rt)/z,cy-F*(q@up)/z
def bb(p,f,fr,s):
    x,y=proj(p,f,fr,s);return np.array([x.min(),x.max(),y.min(),y.max()])
def side(f):return 1 if (f<=13 or f>=33) else -1
def match(p):
    rows=[]
    for f,b in obs:
        best=min((True,False),key=lambda fr:abs(bb(p,f,fr,side(f))[:2].mean()-(b[0]+b[1])/2));rows.append((f,b,best))
    return rows
p=np.array([1500.,300.,45.,.05,640.,370.,53.,34.,12.6,9.,0.])
# choose handedness so front is left at f=5
print(bb(p,5,True,1),bb(p,5,False,1))
for it in range(6):
    rows=match(p)
    fun=lambda q:np.concatenate([bb(q,f,fr,side(f))-np.array(b[:4]) for f,b,fr in rows])
    s=least_squares(fun,p,loss="soft_l1",f_scale=2,x_scale=np.abs(p)+.1);p=s.x
e=fun(p).reshape(-1,4)
print(np.round(p,3),"rms",np.sqrt((e**2).mean()),"max",np.abs(e).max())
for (f,b,fr),q in zip(rows,e):
    if np.abs(q).max()>4:print(f,fr,np.round(q,1))
json.dump(list(p),open("frames/cam.json","w"))
print("---- steer")
def P3(q,pts,f):
    F,D,H,pit,cx,cy,xf,hw,zw,R,da=q;th=np.radians((f-5)*10+da)
    d=np.array([-np.sin(th),np.cos(th),0]);C=D*d+np.array([0,0,H]);fw=-d*np.cos(pit)+np.array([0,0,-np.sin(pit)]);rt=-np.array([np.cos(th),np.sin(th),0]);up=np.cross(rt,fw)
    w=pts-C;z=w@fw;return np.stack([cx+F*(w@rt)/z,cy-F*(w@up)/z],1)
def circ(q,f,fr,s,st):
    xf,hw,zw,R=q[6:10];return np.stack([(xf if fr else xf-107.1)+R*np.cos(t)*np.cos(st),s*hw+R*np.cos(t)*np.sin(st),zw+R*np.sin(t)],1)
fs=sorted({f for f,_ in obs});ix={f:i for i,f in enumerate(fs)}
def B(q,f,fr,st):
    x=P3(q,circ(q,f,fr,side(f),st if fr else 0),f);return np.array([x[:,0].min(),x[:,0].max(),x[:,1].min(),x[:,1].max()])
def fun2(z):
    q,s=z[:11],z[11:];return np.concatenate([B(q,f,fr,s[ix[f]])-np.array(b[:4]) for f,b,fr in rows]+[s*2])
z=np.concatenate([p,[-.25*np.sin(np.radians((f-5)*10)*2)*side(f)*0 + .01 for f in fs]])
best=None
for g in(.2,-.2):
    z0=z.copy();z0[11:]=[g*np.sign(np.sin(np.radians((f-5)*20))) for f in fs]
    s=least_squares(fun2,z0,loss="soft_l1",f_scale=1.5,x_scale=np.abs(z0)+.1)
    if best is None or s.cost<best.cost:best=s
z=best.x;e=fun2(z)[:4*len(rows)].reshape(-1,4);print("rms",np.sqrt((e**2).mean()),"max",np.abs(e).max(),np.round(z[:11],2))
print({f:round(np.degrees(z[11+i]),1) for f,i in ix.items()})
X0,Y0=120,160;T={}
seen={(f,fr) for f,b,fr in rows}
for f in range(1,37):
    if f in(13,14,15,31,32,33):T[f]=[];continue
    o=[]
    for fr in(False,True):
        if (f,fr) not in seen:continue
        c=np.array([z[6] if fr else z[6]-107.1,side(f)*z[7],z[8]]);st=z[11+ix[f]] if fr else 0;R=z[9]
        u=np.array([np.cos(st),np.sin(st),0])*R;v=np.array([0,0,R]);a=P3(z[:11],np.array([c-u,c+u,c-v,c+v]),f)
        U=(a[1]-a[0])/2;V=(a[2]-a[3])/2;U=U if U[0]>0 else -U;m=a.mean(0)-[X0,Y0]
        o.append([round(float(k),1) for k in(*m,*U,*V)])
    T[f]=o
json.dump([T[f] for f in range(1,37)],open("frames/wheels.json","w"));print(T[5],T[28])

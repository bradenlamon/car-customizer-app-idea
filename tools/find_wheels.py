import numpy as np
from PIL import Image
from scipy import ndimage as N
S="frames/"
L=lambda t,f:np.asarray(Image.open(S+f"{t}/{f:02d}.png").convert("RGBA")).astype(float)
box=[9999,9999,0,0]
for f in range(1,37):
    a,b=L("lxs",f),L("ex",f)
    al=a[...,3]>8;ys,xs=np.where(al&(a[...,:3].min(2)<235));box=[min(box[0],xs.min()),min(box[1],ys.min()),max(box[2],xs.max()),max(box[3],ys.max())]
    d=np.abs(a[...,:3]-b[...,:3]).sum(2)>45
    d=N.binary_closing(N.binary_opening(d,iterations=1),iterations=6)
    lab,n=N.label(d);o=[]
    for i,s in enumerate(N.find_objects(lab)):
        c=(lab[s]==i+1).sum()
        if c>250:o.append((s[1].start,s[1].stop,s[0].start,s[0].stop,int(c)))
    print(f,sorted(o))
print(box)

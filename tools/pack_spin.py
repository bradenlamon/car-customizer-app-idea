from PIL import Image
from concurrent.futures import ProcessPoolExecutor as E
O="car/"
def g(a):
    s,d=a;S=Image.new("RGBA",(6240,2232))
    for f in range(1,37):S.paste(Image.open(f"frames/{s}/{f:02d}.png").convert("RGBA").crop((120,160,1160,532)),((f-1)%6*1040,(f-1)//6*372))
    S.save(O+d+"-spin.webp",quality=84,method=3)
if __name__=="__main__":
    with E(4) as e:list(e.map(g,[("lxs","lxs"),("ex","ex"),("gt-line","gt"),("gt-line-turbo","gtt")]))

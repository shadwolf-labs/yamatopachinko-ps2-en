# ---- 60: highlighted labels, 12 plates 256x48 (4 states)
import sys as _s; _s.path.insert(0,'tools')
from picedit import Picture as _P
_p=_P('IMAGE.BIN',60)
_bg=set()
for k in range(12):
    x=(k%2)*256; y=(k//2)*48
    _bg|=set(_p.px[y:y+48,x+228:x+256].ravel().tolist())
WHITE=[252,251,252]
STATES={'A':[[198,81,218],[110,69,223],[55,68,224]],
        'B':[[172,75,222],[60,69,222],[117,143,131],[176,196,67]],
        'C':[[238,108,187],[239,156,124],[239,209,57],[239,229,30]],
        'D':[[239,135,153],[239,220,41],[239,248,8]]}
plates=[("Symbol Layout","A"),("Reach Study","A"),("Symbol Layout","B"),("Reach Study","B"),
        ("Symbol Layout","C"),("Reach Study","C"),("Symbol Layout","D"),("Reach Study","D"),
        ("Demos","A"),("Demos","C"),("Demos","B"),("Demos","D")]
ops=[]
for k,(word,st) in enumerate(plates):
    x=(k%2)*256; y=(k//2)*48
    ids=set(_p.px[y:y+48,x:x+228].ravel().tolist())
    m=[]
    for i in ids:
        if i in _bg: continue
        r,g,b=_p.palrgb[i].tolist()
        if r/max(g,1)>0.8 or b>g or r+g+b>500: m.append([r,g,b])
    ops.append(er([x,y+41,x+256,y+48],m,0,1)); ops.append(er([x,y,x+256,y+41],m,0,1))
    cols=STATES[st]; n=len(cols)
    base=x+7
    for j,c in enumerate(cols):
        ow=n-j+1 if j<n-1 else 1
        ow=[5,3,2,1][j] if n==4 else [5,3,1][j]
        ops.append(tx(word,[base-ow,y+1,x+255,y+46],28,WHITE,c,ow,"left"))
pic(60,"Study mode select: highlighted labels Symbol Layout / Reach Study / Demos (4 states each)",ops)

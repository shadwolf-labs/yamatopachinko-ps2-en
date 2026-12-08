# ---- 64: Reach Study option labels atlas
from PIL import ImageFont as _IF
_F={}
def _w(t,s):
    if s not in _F: _F[s]=_IF.truetype('tools/from_ps1/fonts/DejaVuSans-Bold.ttf',s)
    l,_,r,_=_F[s].getbbox(t); return r-l
WARN=[]
def _font(s):
    if s not in _F: _F[s]=_IF.truetype('tools/from_ps1/fonts/DejaVuSans-Bold.ttf',s)
    return _F[s]
def vbox(t,x0,y0,x1,y1,size,ow):
    """box whose vertical centring puts the baseline where 'Hg' would sit (consistent baselines)"""
    f=_font(size); _,tr,_,br=f.getbbox("Hg"); _,tt,_,bt=f.getbbox(t)
    top=y0+((y1-y0)-(br-tr)-2*ow)//2+ow+(tt-tr)
    a=max(y0,top-ow); b=min(y1,a+(bt-tt)+2*ow)
    return [x0,a,x1,b]
def shadowed(t,r,size,fg,ol,sh,ow=2,sd=2,al="center"):
    x0,y0,x1,y1=r
    bw=x1-x0-sd; need=_w(t,size)+2*ow
    if need>bw: WARN.append((t,round(bw/need,2)))
    return [tx(t,vbox(t,x0+sd,y0+sd,x1,y1,size,ow),size,sh,sh,ow,al,smooth=False),
            tx(t,vbox(t,x0,y0,x1-sd,y1-sd,size,ow),size,fg,ol,ow,al,smooth=False)]
W=[250,250,249]; OL=[2,93,93]; SH=[161,182,105]
items=[ # text, rect, size
 ("Spin start",[358,9,460,38],16),("(LCD)",[460,9,510,38],13),("(Mech)",[510,9,558,38],13),
 ("(SFX)",[558,9,591,38],12),("(LCD)",[591,9,640,38],13),
 ("On reach",[6,41,87,67],16),("(Mech)",[87,41,137,67],13),("(Lamp)",[137,41,186,67],13),
 ("Spin-start notice",[197,41,342,67],16),("Reach notice",[358,41,477,67],16),("Reach upgrade",[486,41,629,67],16),
 ("None",[7,72,64,96],16),("Rotary notice",[71,72,205,96],16),("Hold",[215,72,293,96],16),
 ("Golden Hold",[374,72,547,96],16),("Tim Swarm",[559,72,634,96],14),
 ("Mini Angel",[7,97,91,120],16),("Spin SFX",[102,97,170,120],15),("Delay",[170,97,217,120],15),("None",[218,97,261,120],15),
 ("Archangel Bellbell",[270,97,413,120],16),("Big Ben",[422,97,521,120],16),("Blue",[526,97,586,120],16),
 ("Rainbow Flash",[6,121,188,144],16),("Normal Reach",[198,121,330,144],16),("Sky Castle Reach",[341,121,480,144],16),("Slide Reach",[486,121,614,144],16),
 ("Blue Sky Reach",[6,145,175,168],16),("Winter Bell Reach",[182,145,366,168],16),("Chance Up Reach",[374,145,556,168],16),("Meteorite",[566,145,624,168],13),
 ("Sky Castle Reach: Devil",[5,169,186,192],16),("Big Spin All Sevens",[190,169,370,192],16),("Rotary All Sevens",[374,169,559,192],16),("Meteor",[566,169,625,192],15),
 ("Space Zero",[7,193,125,216],16),("1 Ship",[132,193,173,216],13),("5 Ships",[179,193,222,216],13),
 ("Angle Change: Fake",[230,193,388,216],13),("Yuki",[391,193,428,216],13),("Haguro",[431,193,479,216],13),("Gailer",[479,193,542,216],13),("Ozma",[543,193,594,216],13),
 ("BG Warp",[7,217,104,240],16),("Symbol Warp",[111,217,208,240],15),("Turret",[213,217,270,240],15),("Normal Premium",[278,217,448,240],16),("Warp Reach",[454,217,568,240],16),
 ("Space Zero Reach",[7,241,177,264],16),("Space Zero Reach: Warning",[182,241,365,264],13),("Yamato Cannon Reach",[374,241,474,264],12),("Single",[474,241,534,264],13),("Double",[555,241,602,264],13),
 ("Special Cut-in",[7,264,187,291],16),("Reach Type",[198,264,298,291],16),
 ("Tim & Shock Cannon",[77,297,241,319],15),
 ("Chain Notice",[5,321,94,348],15),("Shock Cannon",[96,321,227,344],16),("Chance Combo",[227,321,326,344],15),("Warp",[335,321,397,345],16),
 ("Countdown",[399,304,535,327],16),("Warp & Countdown",[406,327,557,351],13),("Chance & Countdown",[406,351,586,377],13),
]
ops=[clear(r) for _,r,_ in items]
ops+=[clear([546,262,622,296]),clear([540,296,618,334]),clear([0,291,72,318])]
for t,r,s in items: ops+=shadowed(t,r,s,W,OL,SH)
# あたり / はずれ (orange outline, pale green shadow), blue はずれ
ops+=shadowed("Hit",[546,262,622,296],26,W,[202,102,52],[172,206,177],2,3)
ops+=shadowed("Miss",[540,296,618,334],24,W,[202,102,52],[172,206,177],2,3)
ops+=[tx("Miss",[0,291,72,318],19,[19,60,150],[250,250,249],2,smooth=False)]
# orange button
ops+=[{"fill":[308,266,527,301],"color":[246,165,67]},
      tx("Start Reach Study",[308,266,527,301],20,[250,250,249],[185,21,186],2)]
# dim plate あたり / はずれ
PL=[[94,148,133],[217,234,217],[150,188,170],[120,167,148],[137,179,158],[103,156,134],[126,171,153],[142,183,162],[210,228,212],[97,167,139],[115,164,120],[107,171,136],[127,178,135],[142,198,173],[160,197,168]]
ops+=[er([100,346,196,381],PL,0,1),er([219,346,316,381],PL,0,1),
      tx("Hit",[122,346,206,380],24,[217,234,217],[94,148,133],2),
      tx("Miss",[222,346,306,380],24,[217,234,217],[94,148,133],2)]
pic(64,"Reach Study: option labels (notices, reach names, Hit/Miss, Start Reach Study)",ops)

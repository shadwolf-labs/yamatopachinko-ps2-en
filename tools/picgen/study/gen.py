# generates script/pictures/study.json
import json
SPEC=[]
def pic(n, note, ops): SPEC.append({"arc":"IMAGE.BIN","pic":n,"note":note,"ops":ops})
BAR=[91,62,101]; GREY=[178,186,191]; GREEN=[0,255,0]
def bar(x0,x1,word,y0=402,y1=431,size=19):
    return [{"fill":[x0,y0,x1,y1],"color":BAR},
            {"text":word,"box":[x0,y0+2,x1,y1-1],"size":size,"color":GREY,"align":"left"}]
def er(box,match,tol=60,grow=1): return {"erase":box,"match":match,"tol":tol,"grow":grow}
def tx(t,box,size,color,outline=None,ow=None,align="center",**k):
    o={"text":t,"box":box,"size":size,"color":color,"align":align}
    if outline: o["outline"]=outline; o["ow"]=ow or 1
    o.update(k); return o
def clear(box): return {"fill":box,"color":GREEN}

# ---- 58
TEAL=[[30,106,92],[152,229,176],[126,187,150],[38,112,94],[149,227,174],[118,196,152],[87,163,130],[67,132,80],[62,139,114],[50,118,86],[48,124,101],[60,124,82],[92,170,135],[102,180,141],[142,220,170],[78,155,125],[121,181,138],[54,131,108],[134,212,164],[72,146,113],[127,183,139],[125,203,158],[119,176,131],[82,153,95]]
ops=[er([96,26,428,54],[[244,244,244],[134,76,51]]),
     tx("Choose a mode to study",[96,27,428,54],21,[244,244,244],[134,76,51],2)]
for y,w in ((90,"Reach Study"),(170,"Symbol Layout"),(250,"Demos")):
    ops+=[er([144,y+39,356,y+50],TEAL,6,1), er([144,y-2,356,y+39],TEAL,6,2),
          tx(w,[146,y+1,356,y+43],28,[152,229,176],[30,106,92],3,"left")]
ops+=bar(174,238,"Select")+bar(297,360,"OK")+bar(420,483,"Back")
pic(58,"Study mode select: heading, Reach Study / Symbol Layout / Demos, button bar",ops)

# ---- 62
ops=[er([97,40,226,44],[[114,195,90],[104,156,70],[124,215,97]],4,0),er([97,15,226,40],[[250,250,250],[200,99,38]]),
     tx("Reach Study",[97,16,226,40],18,[250,250,250],[200,99,38],2,"left"),
     {"fill":[213,356,428,389],"color":[179,213,182]},
     tx("Start Reach Study",[213,356,428,389],22,[250,250,250],[29,100,82],2)]
ops+=bar(174,238,"Select")+bar(297,360,"OK")+bar(420,483,"Back")
pic(62,"Reach Study screen: heading, Start Reach Study button, button bar",ops)

for _f in ('gen2','gen3','gen4','gen5'):
    import os
    if os.path.exists('work/picprev/study/%s.py'%_f): exec(open('work/picprev/study/%s.py'%_f,encoding='utf-8').read())
print('WARN',globals().get('WARN'))

with open('script/pictures/study.json','w',encoding='utf-8') as f:
    f.write('[\n'+',\n'.join('  '+json.dumps(o,ensure_ascii=False) for o in SPEC)+'\n]\n')

# ---- 72: Reach Study info screen atlas
LB=[125,202,248]; DK=[8,25,44]; LSH=[59,94,116]
WH=[235,246,253]; BK=[4,11,19]; GSH=[116,117,117]
blue=[("Since jackpot",[0,0,107,25],14),("spins",[113,0,148,25],13),("Jackpots",[204,0,303,25],15),("Balls",[352,0,411,25],16),
      ("Reach:",[85,24,149,46],12),("Freq.:",[156,24,198,46],12),("Odds:",[220,24,264,46],12)]
white=[("Blue Sky Reach",[474,24,595,46],13),
       ("Normal Reach",[2,48,96,64],13),("Sky Castle Reach",[106,48,206,64],13),("Winter Bell Reach",[210,48,342,64],13),
       ("Chance Up Reach",[362,48,492,64],13),("Slide Reach",[514,48,600,64],13),
       ("Sky Castle Reach: Devil",[2,64,147,80],13),("Big Spin All Sevens",[153,64,286,80],13),("Rotary All Sevens",[306,64,456,80],13),("Warp Reach",[458,64,539,80],13),
       ("Space Zero Reach",[2,80,126,96],13),("Space Zero Reach: Warning",[2,96,209,112],13),
       ("Yamato Cannon Reach: Single",[1,112,179,128],13),("Yamato Cannon Reach: Double",[1,128,179,144],13)]
ops=[clear(r) for _,r,_ in blue+white]+[clear([306,0,323,25]),clear([330,0,348,25])]
for t,r,s in blue: ops+=shadowed(t,r,s,LB,DK,LSH,1,1)
for t,r,s in white: ops+=shadowed(t,r,s,WH,BK,GSH,1,1)
NEON=[[6,179,188],[251,251,250],[188,234,237],[121,215,219],[16,167,182],[19,174,189],[71,200,204]]
for y,w in ((82,"KAKUHEN"),(114,"JITAN")):
    ops+=[er([242,y,348,y+27],NEON,45,1),
          tx(w,[244,y+1,346,y+26],17,[251,251,250],[6,179,188],2)]
ops+=bar2(289,146,355,175,"Back",[91,62,102],[178,186,191])
pic(72,"Reach Study info: since jackpot / spins / jackpots / balls, reach names, KAKUHEN / JITAN, Back (the counters 回 and 発 are left blank)",ops)

# ---- 68: Demos screen labels
W68=[252,251,249]; O68=[2,94,93]; S68=[120,166,167]
it=[("Jackpot Round Demo",[7,40,186,69],17),("(Normal)",[192,40,305,69],17),
    ("Jackpot Round Demo",[7,72,186,101],17),("(Kakuhen)",[192,72,305,101],17),
    ("Idle Demo",[7,104,143,133],17),("Power Restore Screen",[151,104,317,133],17),
    ("Jackpot Round Demo",[215,208,395,237],17),("(All Bells)",[400,208,513,237],17)]
ops=[clear(r) for _,r,_ in it]
for t,r,s in it: ops+=shadowed(t,r,s,W68,O68,S68,2,2,"left")
ops+=[er([0,160,192,168],[[104,151,67],[108,174,81],[115,177,118]],8,0),er([0,136,192,160],[[252,251,249],[199,99,38]],60,1),
      tx("Demo Select",[1,136,192,160],18,[252,251,249],[199,99,38],2,"left")]
pic(68,"Demos: Jackpot Round Demo (Normal / Kakuhen / All Bells), Idle Demo, Power Restore Screen, heading Demo Select",ops)

# ---- 76: character select / name entry parts
GRN=[[56,146,79],[109,176,126],[162,203,171],[200,224,206],[69,153,91],[227,239,230],[240,246,241]]
B76=[90,63,100]; G76=[178,185,190]
ops=[{"fill":[152,4,489,28],"color":[254,254,254]}, tx("Choose a character",[152,4,489,28],20,[56,146,79]),
     {"fill":[80,36,424,60],"color":[254,254,254]}, tx("Enter your name",[80,36,424,60],20,[56,146,79])]
ops+=bar2(98,66,161,95,"OK",B76,G76)+bar2(162,66,227,95,"Back",B76,G76)+bar2(228,66,290,95,"Delete",B76,G76)
ops+=bar2(497,34,560,63,"Select",B76,G76)+bar2(436,99,560,128,"Input",B76,G76)
pic(76,"Character select / name entry: headings, button bar words (OK / Back / Delete / Select / Input)",ops)

# ---- 78 / 80: name-entry keyboards: only the tabs and OK (the kana/letter grid is left as is)
KW=[255,255,255]; KS=[185,159,189]
def kb(t,r,size=15):
    x0,y0,x1,y1=r
    return [tx(t,vbox(t,x0+1,y0+1,x1,y1,size,0),size,KS,smooth=False),
            tx(t,vbox(t,x0,y0,x1-1,y1-1,size,0),size,KW,smooth=False)]
def tabs(dy):
    rs=[("Hiragana",[48,3+dy,145,28+dy]),("Katakana",[176,3+dy,274,28+dy]),("ABC/Symbols",[303,3+dy,402,28+dy]),("OK",[479,194+dy,546,222+dy])]
    o=[clear(r) for _,r in rs]
    for t,r in rs: o+=kb(t,r,17)
    return o
pic(78,"Name entry keyboards (hiragana, katakana): tabs Hiragana / Katakana / ABC/Symbols and OK; grid untouched",tabs(0)+tabs(224))
pic(80,"Name entry keyboard (letters): tabs Hiragana / Katakana / ABC/Symbols and OK; grid untouched",tabs(0))

# ---- 82: Ranking/challenge data screen labels
def layered(t,r,size,fill,rings,al="center"):
    """rings: [(colour, ow), ...] outermost first; last ring is drawn with the fill"""
    x0,y0,x1,y1=r; o=[]
    need=_w(t,size)+2*rings[0][1]
    if need>x1-x0: WARN.append((t,round((x1-x0)/need,2)))
    for c,ow in rings[:-1]:
        o.append(tx(t,vbox(t,x0,y0,x1,y1,size,ow),size,c,c,ow,al,smooth=False))
    c,ow=rings[-1]
    o.append(tx(t,vbox(t,x0,y0,x1,y1,size,ow),size,fill,c,ow,al,smooth=False))
    return o
SA=[([7,121,99],4),([26,232,205],3),([32,108,163],1)]
SB=[([72,84,145],3)]
SC=[([47,95,104],5),([4,171,205],4)]
A82=[("Parlor",[32,7,128,42],18),("Model",[160,7,256,42],18),("Password",[289,7,384,42],16),
     ("Kakuhen Streak",[416,7,512,42],15),("Net Balls",[544,7,640,42],16),
     ("Elapsed Time",[32,55,128,90],14),("Max Dry Spell",[159,55,256,90],14),("Jackpot Spins",[288,55,382,90],14),
     ("Time",[386,55,480,90],18),("Rank",[543,55,640,90],18),
     ("Name",[0,102,80,136],18),("Spins",[1,152,96,187],18),("Rule",[0,191,78,236],18)]
B82=[("View Data",[256,192,369,224],15),("Go Play",[369,192,479,224],15),("Save",[479,192,595,224],16),("Quit",[95,225,208,257],16)]
C82=[("Save data?",[12,257,180,290],17),("Quit game?",[197,257,347,290],17)]
ops=[clear(r) for _,r,_ in A82+B82+C82]
for t,r,s in A82: ops+=layered(t,r,s,[250,250,250],SA)
for t,r,s in B82: ops+=layered(t,r,s,[247,249,247],SB)
for t,r,s in C82: ops+=layered(t,r,s,[250,250,250],SC)
ops+=bar2(364,226,428,255,"Select",[90,62,101],[178,184,189],18)+bar2(428,226,490,255,"OK",[90,62,101],[178,184,189])+bar2(490,226,552,255,"Back",[90,62,101],[178,184,189])
pic(82,"Ranking data screen: Parlor / Model / Password / Kakuhen Streak / Net Balls / Elapsed Time / Max Dry Spell / Jackpot Spins / Time / Rank / Name / Spins / Rule, View Data / Go Play / Save / Quit, Save data? / Quit game?, button bar",ops)

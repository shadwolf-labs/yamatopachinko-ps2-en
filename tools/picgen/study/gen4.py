# ---- 66: Symbol Layout button bar
B66=[89,62,100]; G66=[179,185,189]
def bar2(x0,y0,x1,y1,word,col,grey,size=19):
    return [{"fill":[x0,y0,x1,y1],"color":col},
            tx(word,[x0+3,y0+1,x1,y1],size,grey,align="left")]
ops=bar2(81,290,270,319,"Move Cursor",B66,G66)+bar2(315,290,440,319,"Spin Symbols",B66,G66)+bar2(490,290,556,319,"Back",B66,G66)
pic(66,"Symbol Layout: button bar (Move Cursor / Spin Symbols / Back)",ops)
# ---- 70: button bars
B70=[89,63,100]; G70=[178,184,189]
ops=bar2(289,2,355,31,"Back",B70,G70)
ops+=bar2(113,34,242,63,"Pick Symbol",B70,G70)+bar2(291,34,420,63,"Pick Position",B70,G70)+bar2(466,34,532,63,"Back",B70,G70)
pic(70,"Button bars: Back / Pick Symbol, Pick Position, Back",ops)

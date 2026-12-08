import sys
from PIL import Image
# zoom.py src out x0 y0 x1 y1 scale [grid]
src,out=sys.argv[1],sys.argv[2]
x0,y0,x1,y1,s=map(int,sys.argv[3:8])
im=Image.open(src).convert('RGBA').crop((x0,y0,x1,y1))
bg=Image.new('RGBA',im.size,(0,160,0,255)); bg.alpha_composite(im)
im=bg.resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
if len(sys.argv)>8:
    from PIL import ImageDraw
    d=ImageDraw.Draw(im); g=int(sys.argv[8])
    for x in range((x0//g+1)*g, x1, g): d.line([((x-x0)*s,0),((x-x0)*s,im.size[1])],fill=(255,0,255,255) if x%(g*5)==0 else (255,0,255,90))
    for y in range((y0//g+1)*g, y1, g): d.line([(0,(y-y0)*s),(im.size[0],(y-y0)*s)],fill=(255,0,255,255) if y%(g*5)==0 else (255,0,255,90))
im.save(out)

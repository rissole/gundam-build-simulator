"""Where the mast is worked from, first and proposed: python3 -B design/game/rig-redesign/mast_layout_pictures.py OUTPUT_FOLDER"""
import sys, math, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mast as M, mast_glove_pictures as Q
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; font=lambda n: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", n)
def person(at): x,f=at; return Q.faces(M.K and [(x+dx,f+df,h) for h in (0,1.45) for df in (-.14,.14) for dx in (-.22,.22)],(36,84,140))+Q.faces([(x+dx,f+df,h) for h in (1.5,1.75) for df in (-.11,.11) for dx in (-.11,.11)],(36,84,140))
def fix(fs): return [(q[0],q[1],q[2]) if len(q)>2 else q for q in fs]
def wedge(eye, aim):
    a=math.atan2(aim[1]-eye[1],aim[0]-eye[0]); out=[]
    pts=[(eye[0],eye[1],.03)]+[(eye[0]+3.4*math.cos(a+math.radians(t)),eye[1]+3.4*math.sin(a+math.radians(t)),.03) for t in range(-53,54,6)]
    return [([pts[0],pts[i],pts[i+1]],(250,214,120)) for i in range(1,len(pts)-1)]
def page(layout, title, name):
    M.LAYOUT=M.LAYOUTS[layout]; L=M.LAYOUT; B=2.35; lean=M.raising(B)[0]; bone=M.move(M.P.rotx(M.bone(),0,0,lean),(0,0,B))
    haul=M.RIG(B,lean)+M.cart(.05)+bone; oil=M.RIG(M.B2)+M.arm(M.ELBOW+["rams"],M.B2,100)
    eyeC=(*L["stand"],1.63); eyeP=(*L["press"],1.63); c=(*L["chain"][0],1.6); b=M.button("Up")
    size=(860,484); A=Q.shot(haul,eyeC,c,107,size); P=Q.shot(oil,eyeP,b,107,size)
    top=Q.shot(wedge(eyeP,b)+M.RIG(M.B2)+M.arm(M.ELBOW+["rams"],M.B2,100)+person(L["press"])+([] if L["press"]==L["stand"] else person(L["stand"])),(.45,.35,17),(.45,.352,0),33,(860,978))
    im=Image.new("RGB",(1760,1070),(248,247,243)); d=ImageDraw.Draw(im); d.text((14,12),title,fill=(30,34,40),font=font(34))
    for t,x,y,s in ((A,10,72,"Hauling the chain"),(P,10,566,"Pressing Up: the elbow moves"),(top,880,72,"From above; yellow is what you see")):
        im.paste(t,(x,y)); d.rectangle([x+8,y+8,x+20+d.textlength(s,font=font(24)),y+42],fill=(248,247,243)); d.text((x+14,y+11),s,fill=(30,34,40),font=font(24))
    im.save(os.path.join(OUT,name),quality=88)
page("front","Today: the arm is behind you","mast-layout-today.jpg"); page("side","Proposed: you face the arm from its side","mast-layout-proposed.jpg")

"""BresshSec motion identity. Render at user level with Pillow."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from pathlib import Path
import math, sys
N=48
W,H=320,256
S=3
def mix(a,b,x):
    return tuple(round(i+(j-i)*x) for i,j in zip(a,b))
def frames(name):
    if name=="tokyo":
        bg,a,b=(10,13,25),(93,213,255),(174,132,255)
    else:
        bg,a,b=(11,13,16),(255,179,73),(255,83,12)
    mask=Image.new("L",(W*S,H*S))
    draw=ImageDraw.Draw(mask)
    shapes=[[(0,1),(10,11),(10,45),(0,55)],
            [(4,0),(41,0),(52,10),(52,20),(42,30),(14,30),(14,21),(37,21),(42,16),(36,10),(14,10)],
            [(46,30),(52,36),(52,46),(41,56),(4,56),(14,46),(36,46),(42,41),(37,36),(14,36),(14,33),(43,33)]]
    for poly in shapes:
        draw.polygon([((108+2*x)*S,(41+2*y)*S) for x,y in poly],fill=255)
    letters={"B":[(0,0),(7,0),(9,2),(9,4),(7,6),(0,6),(7,6),(9,8),(9,10),(7,12),(0,12),(0,0)],
             "R":[(0,12),(0,0),(7,0),(9,2),(9,4),(7,6),(0,6),(5,6),(10,12)],
             "E":[(9,0),(0,0),(0,6),(8,6),(0,6),(0,12),(9,12)],
             "S":[(9,0),(2,0),(0,2),(0,4),(2,6),(7,6),(9,8),(9,10),(7,12),(0,12)],
             "H":[(0,0),(0,12),(0,6),(9,6),(9,0),(9,12)],
             "C":[(9,0),(2,0),(0,2),(0,10),(2,12),(9,12)]}
    for i,c in enumerate("BRESSHSEC"):
        draw.line([((75.5+i*20+x)*S,(180+y)*S) for x,y in letters[c]],fill=255,width=5,joint="curve")
    mask=mask.resize((W,H),Image.Resampling.LANCZOS)
    glow=mask.filter(ImageFilter.GaussianBlur(12))
    rim=mask.filter(ImageFilter.GaussianBlur(2))
    empty=Image.new("RGB",(W,H),bg)
    for i in range(N):
        t=i/N
        pulse=(1-math.cos(2*math.pi*t))/2
        base=Image.composite(Image.new("RGB",(W,H),mix(a,b,.55)),empty,glow.point(lambda x:x*(.10+.08*pulse)))
        base=Image.composite(Image.new("RGB",(W,H),a),base,rim.point(lambda x:x*.14))
        layer=Image.new("RGB",(W,H))
        pen=ImageDraw.Draw(layer)
        for k in range(W+H):
            pos=(k-130)/248
            shade=mix(a,b,min(1,max(0,pos)))
            hot=math.exp(-((pos-(t*1.65-.3))/.107)**2)
            pen.line([(k,0),(k-H,H)],fill=mix(shade,(238,252,255),hot*.85))
        pen.rectangle((0,166,W,204),fill=mix((205,214,228),(246,247,255),pulse))
        img=Image.composite(layer,base,mask)
        strip=ImageDraw.Draw(img)
        for x in range(108,213):
            ratio=(x-108)/104
            power=math.exp(-((ratio-(.5-.5*math.cos(2*math.pi*t)))/.13)**2)
            strip.point((x,218),mix(bg,mix(a,b,ratio),.18+.82*power))
        yield img

def render(name,target,preview=False):
    target=Path(target)
    target.mkdir(parents=True,exist_ok=True)
    stills=[]
    for i,img in enumerate(frames(name)):
        img.save(target/f"throbber-{i+1:04}.png")
        if preview:
            frame=Image.new("RGB",(640,360),img.getpixel((0,0)))
            frame.paste(img,(160,52))
            stills.append(frame)
    if preview:
        stills[0].save(target.parent/f"{name}-boot.gif",save_all=True,append_images=stills[1:],
                       duration=[50 if i%6==0 else 40 for i in range(N)],loop=0,disposal=1)
if __name__=="__main__":
    if len(sys.argv)<3 or sys.argv[1] not in ("tokyo","bressh"):
        sys.exit("python3 motion.py tokyo|bressh DIRECTORY [--preview]")
    render(sys.argv[1],sys.argv[2],"--preview" in sys.argv)

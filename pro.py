"""System details and truecolor Zsh prompt for Studio."""
import json, os, shutil, socket, subprocess as sp, sys, time, unicodedata
from pathlib import Path

dark="131622"
blue="83aaff"
cyan="77e4f7"
mauve="bb9af7"
ice="e0e6ff"
green="9ce4a0"
pink="f7768e"
clear="\033[0m"

def col(c,bg=False):
    return "\033["+("48" if bg else "38")+";2;"+";".join(str(x) for x in bytes.fromhex(c))+"m"

def clean(v):
    return "".join(ch for ch in str(v) if not unicodedata.category(ch).startswith("C"))
def cells(s):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in ("W","F") else 1 for c in s)
def clip(s,n):
    if n<=0: return ""
    if cells(s)<=n: return s
    out=""
    for ch in reversed(s):
        if cells(out+ch)>=n: break
        out=ch+out
    return "…"+out
def facts():
    data={}
    try:
        proc=sp.run(["fastfetch","--format","json","--structure","os:de:memory"],
                    timeout=2,capture_output=True,text=True,check=True)
        for obj in json.loads(proc.stdout):
            if isinstance(obj.get("result"),dict):
                data[obj["type"].lower()]=obj["result"]
    except (OSError,ValueError,sp.SubprocessError,KeyError,AttributeError,TypeError):
        pass
    def desc(k,default):
        d=data.get(k,{})
        return str(d.get("prettyName") or d.get("name") or d.get("processName") or default)+" "+str(d.get("version") or "")
    m=data.get("memory",{})
    mem="—"
    if m.get("total") and m.get("used") is not None:
        mem=f"{m['used']/2**30:.2f} / {m['total']/2**30:.2f} GiB"
    return [("OS",data.get("os",{}).get("prettyName") or "Linux"),("Kernel",os.uname().release),
            ("Desktop",desc("de",os.getenv("XDG_CURRENT_DESKTOP","XFCE"))),
            ("Memory",mem)]
def header(width,name,user,info):
    import banner
    name=name if banner.valid(name) else "ZSH"
    width=max(1,width-1)
    left=6*len(name)-1
    if width<left+26:
        return [col(mauve)+clip(name+"  "+clean(user),width)+clear,
                col(cyan)+clip(clean(info[0][1]),width)+clear]
    letters=[bytes.fromhex(banner.rows[ord(c)-65]) for c in name]
    shades=(cyan,"80ceff",blue,"a19fff",mauve)
    avail=width-left-5
    details=[col(mauve)+clip(clean(user),avail)]
    for key,value in info:
        details.append(col(cyan)+key.ljust(9)+col(ice)+clip(clean(value),avail-9))
    lines=[]
    for i,detail in enumerate(details):
        art=" ".join("".join("#" if letter[i] & bit else " " for bit in (16,8,4,2,1)) for letter in letters)
        lines.append(col(shades[i])+"\033[1m"+art+clear+col("586990")+"  │  "+detail+clear)
    return lines

if __name__=="__main__" and sys.argv[1:]==["header"]:
    import banner,getpass
    info=facts()
    print("\n".join(header(shutil.get_terminal_size().columns,banner.current(),
                           getpass.getuser()+"@"+socket.gethostname(),info)))

def git():
    for args in (["symbolic-ref","--short","-q","HEAD"],["rev-parse","--short","HEAD"]):
        try:
            r=sp.run(["git",*args],capture_output=True,timeout=.35,text=True,errors="replace")
            if r.returncode==0: return clean(r.stdout.strip())
        except (OSError,sp.SubprocessError): break
    return ""
def bar(width,cwd,branch,rc,duration,clock,env):
    width=max(1,width-1)
    if width<20: return col(blue)+clip(clean(cwd),width)+clear
    fonts=os.getenv("BT_GLYPHS","")
    forward,back=("\ue0b0","\ue0b2") if "power" in fonts else ("▶","◀")
    first,folder,branch_icon,clock_icon=("\uf17c","\uf07b ","\uf126 ","\uf017 ") if "icons" in fonts else ("◆","","git ","")
    left=[(" "+first+" ","315cb3",ice),(" "+folder+clip(clean(cwd),min(38,width//3))+" ",blue,dark)]
    if branch and width>=46: left.append((" "+branch_icon+clip(clean(branch),min(18,width//5))+" ",green,dark))
    if env and width>=88: left.append((" py "+clip(clean(env),12)+" ",cyan,dark))
    right=[(" ✓ " if rc==0 else f" × {rc} ","292e42",green if rc==0 else pink)]
    if duration>=1: right.append((f" {duration:.1f}s ",mauve,dark))
    right.append((" "+clock_icon+clock+" ","343951",ice))
    def size():
        return sum(cells(x[0])+1 for x in left+right)
    while size()>width-2 and len(right)>1: right.pop()
    while size()>width-2 and len(left)>1: left.pop()
    a=""
    for i,(text,bg,fg) in enumerate(left):
        a+=col(bg,True)+col(fg)+text+clear+col(bg)
        if i+1<len(left): a+=col(left[i+1][1],True)
        a+=forward+clear
    b=""
    for i,(text,bg,fg) in enumerate(right):
        if i: b+=col(right[i-1][1],True)
        b+=col(bg)+back+col(bg,True)+col(fg)+text+clear
    return a+col("48547b")+"─"*max(0,width-size())+clear+b
if __name__=="__main__" and len(sys.argv)==4 and sys.argv[1]=="bar":
        cwd=os.getcwd()
        home=str(Path.home())
        if cwd==home or cwd.startswith(home+"/"): cwd="~"+cwd[len(home):]
        if os.getenv("SSH_CONNECTION"): cwd="ssh "+socket.gethostname()+" "+cwd
        print(bar(shutil.get_terminal_size().columns,cwd,git(),int(sys.argv[2]),float(sys.argv[3].replace(",",".")),
                  time.strftime("%H:%M"),Path(os.getenv("VIRTUAL_ENV") or os.getenv("CONDA_DEFAULT_ENV","")).name))

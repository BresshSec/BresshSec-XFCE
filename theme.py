"""Switch an existing BresshSec Full installation, as the XFCE user."""
import json, os, re, sys, tempfile
from pathlib import Path
import full as f
import install

record = f.root/"appearance.json"
here = Path(__file__).resolve().parent
def read(p):
    if p.is_symlink() or (p.exists() and not p.is_file()):
        raise RuntimeError(f"Percorso non regolare: {p}")
    return p.read_text() if p.exists() else None

def write(p, value):
    if value is None:
        p.unlink(missing_ok=True)
        return
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False,mode="w",newline="\n",encoding="utf-8") as t:
        t.write(value)
    try:
        if p.exists():
            os.chmod(t.name,p.stat().st_mode & 0o777)
        os.replace(t.name,p)
    finally:
        Path(t.name).unlink(missing_ok=True)

def tint(text, colors):
    for a,b in colors.items():
        text=text.replace(a,b)
    return text

def plan(name,neon=False,previous=None):
    d=json.loads(f.state.read_text())
    night=name=="tokyo"
    accent="#7aa2f7" if night else "#ff8126"
    secondary="#bb9af7" if night else "#ffbf80"
    title="BresshTokyo" if night else "BresshCopper"
    assets={Path(k):v for k,v in d["assets"]}
    edits=[]
    props=[]
    def add(p,old,new,part=False):
        if new!=old:
            edits.append([str(p),old,new,part])
    def prop(ch,k,old,new):
        if old!=new:
            props.append([ch,k,old,new])
    theme=f.data/"icons"/title
    idx=assets[f.data/"icons/BresshSecFull/index.theme"]
    idx=idx.replace("Name=BresshSecFull","Name="+title).replace("Directories=scalable/places","Directories=scalable/places,scalable/apps")
    idx+="\n[scalable/apps]\nSize=32\nType=Scalable\nMinSize=8\nMaxSize=512\nContext=Applications\n"
    add(theme/"index.theme",None,idx)
    terminal=tint((here/"terminal.svg").read_text(),{"#ff8126":accent,"#ffbf80":secondary})
    for key in ("utilities-terminal","qterminal","org.lxqt.qterminal","xfce4-terminal","org.xfce.terminal","terminal"):
        add(theme/f"scalable/apps/{key}.svg",None,terminal)
    for p,original in assets.items():
        if p.parent.name=="places":
            folder=tint(original,{"#d8530a":"#565f89","#ffb670":"#bb9af7","#ff8126":accent,"#983700":"#414868"}) if night else original
            add(theme/"scalable/places"/p.name,None,folder)
    prop("xsettings",f.icons,"BresshSecFull",title)
    mark=f.root/"mark.svg"
    add(mark,assets[mark],assets[mark].replace("#ff710e",secondary if night else "#ff8126"))
    monitor=f.root/"status.py"
    metrics=assets[monitor].replace("#ff8126",accent).replace('+"   ".join','+"    ".join').replace('</span> {v}', '</span>  {v}')
    add(monitor,assets[monitor],metrics)
    css=d["style"].replace("padding: 0 4px","padding: 0 2px").replace("border-radius: 15px","border-radius: 13px")
    css+="\n"+(here/"fit.css").read_text()
    sizekey=d["key"].rsplit("/",1)[0]+"/icon-size"
    original=next((v[2] for v in (previous or {}).get("props",[]) if v[1]==sizekey),f.read(sizekey))
    prop(f.panel,sizekey,original,"22")
    if night:
        css=tint(css,{"#111419":"#1a1b26","#e6edf3":"#c0caf5","#38291f":"#292e42","#ff8126":accent,"#ff923f":secondary})
        q=f.data/"qterminal/color-schemes/BresshGraphite.colorscheme"
        palette="1a1b26 c0caf5 24283b e0e7ff 15161e f7768e 9ece6a e0af68 7aa2f7 bb9af7 7dcfff a9b1d6 565f89 ff899d b9f27c ffc777 89b4fa cba6f7 b4f9f8 c0caf5".split()
        colors=iter(",".join(str(i) for i in bytes.fromhex(x)) for x in palette)
        new=re.sub(r"(?m)^Color=.*$",lambda _: "Color="+next(colors),assets[q])
        add(q,assets[q],new)
        add(f.session.rc,install.prompt,install.prompt.replace("{208}BresshSec","{#bb9af7}Tokyo Night").replace("{208}","{#7aa2f7}").replace("{white}","{#c0caf5}"),True)
    if neon:
        light=(here/"neon.css").read_text()
        if night:
            light=tint(light,{"#111419":"#151824","#ff8126":"#7dd5ff","#ffbf80":"#c3a6ff","#e6edf3":"#c0caf5","#402b1f":"#282e48"})
        css+="\n"+light
    add(f.css,d["style"],css,True)
    wallpaper=here/("TokyoNight.png" if night else "BresshSec.png")
    if not wallpaper.is_file():
        raise RuntimeError("Sfondo mancante: "+str(wallpaper))
    for ch,k,_,val in json.loads((f.base/"active.json").read_text())["props"]:
        if ch=="xfce4-desktop" and k.endswith("/last-image"):
            prop(ch,k,val,str(wallpaper) if night else val)
    return dict(name=name,edits=edits,props=props,neon=neon)

def switch(name, quick=False):
    before=read(record)
    previous=json.loads(before) if before else {}
    if name=="toggle":
        name="bressh" if previous.get("name")=="tokyo" else "tokyo"
    neon=previous.get("neon",False)
    if name in ("neon","classic"):
        neon=name=="neon"
        name=previous.get("name","bressh")
    target=plan(name,neon,previous) if name!="restore" else {}
    files={}
    props={}
    for config,reverse in [(previous,True),(target,False)]:
        for path,old,new,part in config.get("edits",[]):
            p=Path(path)
            if p not in files:
                files[p]=[read(p)]*2
            value=files[p][1]
            if reverse:
                old,new=new,old
            if part and value and value.count(old)==1:
                files[p][1]=value.replace(old,new,1)
            elif not part and value==old:
                files[p][1]=new
            else:
                raise RuntimeError(f"Personalizzazione rilevata in {p}. Nessuna modifica applicata.")
        for ch,k,old,new in config.get("props",[]):
            if (ch,k) not in props:
                props[ch,k]=[f.read(k,ch)]*2
            if reverse:
                old,new=new,old
            if props[ch,k][1]!=old:
                raise RuntimeError("Valore modificato in XFCE: "+k+". Nessuna modifica applicata.")
            props[ch,k][1]=new
    done=[]
    try:
        for p,(old,new) in files.items():
            if old!=new and new is not None:
                write(p,new)
                done.append((write,(p,old)))
        for (ch,k),(old,new) in props.items():
            if old!=new:
                kind="uint" if k.endswith("/icon-size") else "string"
                f.setprop(k,new,kind,ch)
                done.append((f.setprop,(k,old,kind,ch)))
        for p,(old,new) in files.items():
            if old is not None and new is None:
                write(p,None)
                done.append((write,(p,old)))
        write(record,json.dumps(target) if target else None)
    except BaseException:
        for fn,args in reversed(done):
            try:
                fn(*args)
            except Exception as err:
                print("Ripristino parziale:",err,file=sys.stderr)
        raise
    if not quick:
        print("Tema:",name,"• Esci e rientra in XFCE per aggiornare palette e icone.")
    return name

def shortcuts(enable):
    import shlex
    rc=f.session.rc
    content=read(rc)
    if content is None:
        raise RuntimeError("File .zshrc assente.")
    script=shlex.quote(str(here/"switch.zsh"))
    block=f"\n# BresshSec quick switch\n[[ -r {script} ]] && source {script} --load\n"
    if enable:
        if not (here/"switch.zsh").is_file():
            raise RuntimeError("Manca switch.zsh.")
        if block not in content:
            if "# BresshSec quick switch" in content:
                raise RuntimeError("Controlla la vecchia configurazione quick switch in ~/.zshrc.")
            write(rc,content+block)
    elif block in content:
        write(rc,content.replace(block,"",1))

def quick_switch(action):
    import fcntl, subprocess
    with (f.root/"switch.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        name=switch(action,quick=True)
        try:
            subprocess.run(["xfce4-panel","--restart"],stdout=subprocess.DEVNULL,
                           check=True,timeout=5)
        except (OSError,subprocess.SubprocessError):
            print("Per aggiornare il pannello rientra in XFCE.",file=sys.stderr)
        print(name)

if __name__=="__main__":
    if os.geteuid()==0 or not os.getenv("DISPLAY"):
        sys.exit("Esegui in XFCE senza sudo.")
    os.umask(0o077)
    if not f.state.exists():
        sys.exit("Serve BresshSec Full attivo.")
    args=sys.argv[1:]
    try:
        if args in (["--enable"],["--disable"]):
            shortcuts(args[0]=="--enable")
        elif len(args)==1 and args[0] in ("neon","classic"):
            quick_switch(args[0])
        elif len(args)==2 and args[0]=="--quick" and args[1] in ("bressh","tokyo","toggle","neon","classic"):
            quick_switch(args[1])
        elif len(args)==1 and args[0] in ("bressh","tokyo","restore","toggle"):
            switch(args[0])
        else:
            sys.exit("python3 theme.py bressh | tokyo | toggle | neon | classic | restore")
    except (RuntimeError,OSError) as exc:
        sys.exit(str(exc))

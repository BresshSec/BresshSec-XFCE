"""BresshSec Full for Kali XFCE 4.20 / X11. No root privileges."""
import json, os, re, shutil, subprocess as sp, sys, time, shlex
from pathlib import Path
from contextlib import contextmanager
import session

here = Path(__file__).resolve().parent
cfg = Path(os.getenv("XDG_CONFIG_HOME") or Path.home()/".config")
data = Path(os.getenv("XDG_DATA_HOME") or Path.home()/".local/share")
base = Path.home()/".local/share/bresshsec-xfce"
root = base/"full"
state = root/"state.json"
panel = "xfce4-panel"
icons = "/Net/IconThemeName"
qfile = cfg/"qterminal.org/qterminal.ini"
css = cfg/"gtk-3.0/gtk.css"

def run(*a):
    return sp.check_output(a,text=True).rstrip("\n")

def xf(*args, ch=panel):
    return run("xfconf-query","-c",ch,*args)

def read(k,ch=panel):
    return xf("-p",k,ch=ch) if k in xf("-l",ch=ch).splitlines() else None

def setprop(k,value,kind="string",ch=panel):
    if value is None:
        xf("-p",k,"-r",ch=ch)
    elif read(k,ch) is None:
        xf("-p",k,"-n","-t",kind,"-s",str(value),ch=ch)
    else:
        xf("-p",k,"-s",str(value),ch=ch)

def ids(key):
    return [int(x) for x in xf("-p",key).splitlines() if x.strip().isdigit()]

def setids(key,values):
    if not values:
        raise RuntimeError("Elenco plugin vuoto")
    xf("-p",key,"-a",*(a for i in values for a in ("-t","int","-s",str(i))))

def find_panel():
    keys=xf("-l").splitlines()
    panels=[k[:-9] for k in keys if re.fullmatch(r"/panels/panel-\d+/position",k)
            and re.match(r"p=(2|6|9|11);",xf("-p",k))]
    if len(panels)!=1:
        raise RuntimeError("Serve un solo pannello superiore XFCE.")
    p=panels[0]
    plugins=ids(p+"/plugin-ids")
    if not plugins or len(set(plugins))!=len(plugins):
        raise RuntimeError("Elenco dei plugin non riconosciuto.")
    return p,plugins

def check():
    required=["xfconf-query","xfce4-panel","fastfetch","rofi","python3","pgrep"]
    missing=[x for x in required if not shutil.which(x)]
    if missing:
        raise RuntimeError("Comandi mancanti: "+", ".join(missing))
    if not Path("/usr/share/xfce4/panel/plugins/genmon.desktop").is_file():
        raise RuntimeError("Installa xfce4-genmon-plugin e riprova.")
    if not os.getenv("DISPLAY") or os.getenv("XDG_SESSION_TYPE","x11")!="x11":
        raise RuntimeError("Esegui nella sessione XFCE X11.")
    if not (base/"active.json").is_file():
        raise RuntimeError("Installa prima la base con python3 install.py.")
    if not session.rc.is_file() or session.rc.is_symlink() or any(p.is_symlink() for p in (qfile,css)):
        raise RuntimeError("Controlla .zshrc e i collegamenti simbolici delle configurazioni.")
    p,plugins=find_panel()
    print("Pannello:",p,"• plugin:",len(plugins),"• QTerminal:",qfile if qfile.exists() else "solo palette")
    if not read(icons,"xsettings"):
        raise RuntimeError("Tema icone XFCE non identificato.")
    for name in ("panel.css","folder.svg","mark.svg","status.py","BresshGraphite.colorscheme","extras.py","graphite.rasi","monogram.txt"):
        if not (here/name).is_file():
            raise RuntimeError("Manca "+name)
    return p,plugins

@contextmanager
def paused():
    def running():
        return sp.run(["pgrep","-u",str(os.getuid()),"-x","xfce4-panel"],stdout=sp.DEVNULL).returncode==0
    if not running():
        raise RuntimeError("Pannello non in esecuzione. Avvia xfce4-panel.")
    run("xfce4-panel","--quit")
    try:
        for i in range(60):
            if not running():
                break
            time.sleep(.1)
        else:
            raise RuntimeError("Pannello ancora attivo.")
        yield
    finally:
        if not running():
            sp.Popen(["xfce4-panel"],start_new_session=True,stdout=sp.DEVNULL,stderr=sp.DEVNULL,stdin=sp.DEVNULL)

def save(d):
    tmp=state.with_suffix(".tmp")
    tmp.write_text(json.dumps(d,indent=2))
    tmp.replace(state)

def change(d,key,value,kind="string",ch=panel):
    old=read(key,ch)
    if old!=value:
        d["changes"].append([key,old,value,kind,ch])
        save(d)
        setprop(key,value,kind,ch)

def create(d,path,content):
    if path.exists() or path.is_symlink():
        raise RuntimeError("File già presente: "+str(path))
    path.parent.mkdir(parents=True,exist_ok=True)
    d["assets"].append([str(path),content])
    save(d)
    with path.open("x") as f:
        f.write(content)

def palette(txt):
    section=re.search(r"(?ms)^\[General\]\n(.*?)(?=^\[|\Z)",txt)
    if not section:
        return txt
    head,body,tail=txt[:section.start(1)],section[1],txt[section.end(1):]
    for k,v in (("colorScheme","BresshGraphite"),("TerminalTransparency","10")):
        if re.search("^"+k+"=",body,re.M):
            body=re.sub("^"+k+"=.*$",k+"="+v,body,flags=re.M)
        else:
            body=k+"="+v+"\n"+body
    return head+body+tail

def assets(d):
    old=read(icons,"xsettings")
    if not re.fullmatch(r"[\w .+-]+",old) or old=="BresshSecFull":
        raise RuntimeError("Tema di partenza non valido.")
    theme=data/"icons/BresshSecFull"
    create(d,theme/"index.theme",f"[Icon Theme]\nName=BresshSecFull\nInherits={old},hicolor\nDirectories=scalable/places\n\n[scalable/places]\nSize=48\nType=Scalable\nMinSize=8\nMaxSize=512\nContext=Places\n")
    for name in ("folder","folder-open","inode-directory","folder-visiting"):
        create(d,theme/("scalable/places/"+name+".svg"),(here/"folder.svg").read_text())
    for name in ("status.py","mark.svg"):
        create(d,root/name,(here/name).read_text())
    create(d,data/"qterminal/color-schemes/BresshGraphite.colorscheme",(here/"BresshGraphite.colorscheme").read_text())
    for p,func in [(css,lambda x:x+d["style"]),(qfile,palette)]:
        if not p.is_file():
            print("Configurazione assente:",p)
            continue
        old=p.read_text()
        new=func(old)
        if old!=new:
            shutil.copy2(p,Path(d["backup"])/p.name)
            d["edited"].append(str(p))
            save(d)
            p.write_text(new)
    change(d,icons,"BresshSecFull","string","xsettings")

def legacy():
    version=run("dpkg-query","-W","-f=${Version}","xfce4-genmon-plugin")
    return sp.run(["dpkg","--compare-versions",version,"lt","4.2"]).returncode==0

def configure(d):
    p,items=find_panel()
    key=p+"/plugin-ids"
    if key!=d["key"] or items!=d["before"]:
        raise RuntimeError("Pannello cambiato. Riprovare.")
    names=[read(f"/plugins/plugin-{i}") for i in items]
    if None in names:
        raise RuntimeError("Impossibile leggere tutti i plugin.")
    for n,opt in (("whiskermenu","button-icon"),("applicationsmenu","button-icon")):
        if n in names:
            change(d,f"/plugins/plugin-{items[names.index(n)]}/"+opt,str(root/"mark.svg"))
            break
    else:
        print("Menu XFCE non riconosciuto. Icona invariata.")
    change(d,p+"/position","p=9;"+read(p+"/position").split(";",1)[1])
    change(d,p+"/size","38","uint")
    change(d,p+"/background-style","0","uint")
    used=[int(i) for i in re.findall(r"/plugins/plugin-(\d+)",xf("-l"))]
    i=max(used+items)+1
    while list((cfg/"xfce4/panel").glob(f"*-{i}*")):
        i+=1
    d["id"]=i
    save(d)
    plugin=f"/plugins/plugin-{i}"
    change(d,plugin,"genmon")
    command="python3 "+shlex.quote(str(root/"status.py"))
    if legacy():
        create(d,cfg/f"xfce4/panel/genmon-{i}.rc","Command="+command+"\nUseLabel=0\nUpdatePeriod=4000\n")
    else:
        change(d,plugin+"/command",command)
        change(d,plugin+"/use-label","false","bool")
        change(d,plugin+"/update-period","4000","int")
    slot=next((j for j,n in enumerate(names) if n in ("systray","statusnotifier","clock","pulseaudio","notification-plugin")),len(items))
    setids(key,items[:slot]+[i]+items[slot:])
    if len(ids(key))!=len(items)+1 or i not in ids(key):
        raise RuntimeError("Genmon non registrato.")

def undo(d):
    if d.get("id"):
        i=d["id"]
        items=ids(d["key"])
        if i in items:
            if read(f"/plugins/plugin-{i}")!="genmon":
                raise RuntimeError("ID del monitor riassegnato. Controlla il pannello.")
            setids(d["key"],[x for x in items if x!=i])
    for key,old,new,kind,ch in reversed(d["changes"]):
        if read(key,ch)==new:
            setprop(key,old,kind,ch)
    for name in d["edited"]:
        p=Path(name)
        if p.is_file() and not p.is_symlink():
            old=(Path(d["backup"])/p.name).read_text()
            txt=p.read_text()
            if p==css:
                p.write_text(txt.replace(d["style"],"",1))
            elif txt==palette(old):
                p.write_text(old)
            else:
                for k,v in (("colorScheme","BresshGraphite"),("TerminalTransparency","10")):
                    previous=re.search("^"+k+"=.*$",old,re.M)
                    txt=re.sub("^"+k+"="+v+r"(?:\n|\Z)",(lambda m: previous[0]+"\n" if previous else ""),txt,count=1,flags=re.M)
                p.write_text(txt)
    if d["newkey"] and session.key in session.xf("-l").splitlines() and session.xf("-p",session.key)==d["launcher"]:
        session.xf("-p",session.key,"-r")
    if d["newblock"] and session.rc.is_file() and not session.rc.is_symlink():
        content=session.rc.read_bytes()
        if d["block"].encode() in content:
            session.rc.write_bytes(content.replace(d["block"].encode(),b"",1))
    for name,content in reversed(d["assets"]):
        p=Path(name)
        if p.is_file() and not p.is_symlink() and p.read_text()==content:
            p.unlink()
    if state.exists():
        state.rename(Path(d["backup"])/"restored.json")
    print("Full disattivato. Backup:",d["backup"])

def apply():
    if state.exists():
        sys.exit("Full già attivo. Per ripristinare: python3 full.py --restore")
    p,items=check()
    backup=root/time.strftime("%Y%m%d-%H%M%S")
    backup.mkdir(mode=0o700,parents=True)
    shutil.copy2(session.rc,backup/"zshrc")
    d=dict(backup=str(backup),changes=[],assets=[],edited=[],before=items,key=p+"/plugin-ids",
           style="\n"+(here/"panel.css").read_text()+"\n",newkey=session.key not in session.xf("-l").splitlines(),
           launcher=session.launcher,newblock=session.block not in session.rc.read_bytes(),block=session.block.decode())
    with paused():
        save(d)
        try:
            assets(d)
            configure(d)
            session.apply(False)
        except BaseException:
            undo(d)
            raise
    print("Full applicato. Esci e rientra in XFCE. Backup:",backup)

if __name__=="__main__":
    if os.geteuid()==0:
        sys.exit("Esegui senza sudo.")
    os.umask(0o077)
    args=sys.argv[1:]
    if args==["--check"]:
        check()
    elif args==["--restore"]:
        if not state.is_file():
            sys.exit("Nessuna installazione Full attiva.")
        import theme
        if (root/"appearance.json").exists():
            theme.switch("restore")
        theme.shortcuts(False)
        with paused():
            undo(json.loads(state.read_text()))
    elif args==["--apply"]:
        apply()
    else:
        print("python3 full.py --check | --apply | --restore")

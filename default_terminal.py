"""Reversible per-user Studio default for XFCE."""
import json, os, re, shlex, shutil, subprocess as sp, sys, tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
config = Path(os.getenv("XDG_CONFIG_HOME") or Path.home()/".config")/"xfce4"
data = Path(os.getenv("XDG_DATA_HOME") or Path.home()/".local/share")
state = data/"bt-terminal/default.json"
channel = "xfce4-keyboard-shortcuts"
command = "/usr/bin/python3 " + str(root/"studio.py")

def read(path):
    if path.is_symlink():
        raise ValueError(f"Collegamento non modificato: {path}")
    return path.read_bytes().decode() if path.exists() else None

def write(path, content):
    if content is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(content.encode())
    temp=Path(tmp.name)
    try:
        if path.exists(): shutil.copymode(path,temp)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)

def direct(value):
    try: args=shlex.split(value)
    except ValueError: return False
    return len(args)==1 and Path(args[0]).name in {
        "qterminal","xfce4-terminal","x-terminal-emulator","kali-terminal"}

def panel(text):
    m=re.search(r"(?m)^\[Desktop Entry\]\r?\n",text)
    if not m: return text
    section=re.split(r"(?m)^\[",text[m.end():],1)[0]
    exe=re.search(r"(?m)^Exec=([^\r\n]*)",section)
    if not exe or not direct(exe[1]): return text
    a=m.end()+exe.start(1)
    return text[:a]+command+text[a+len(exe[1]):]

pattern=r"(?m)^[ \t]*TerminalEmulator[ \t]*=[^\r\n]*"
def preferred(text):
    key="TerminalEmulator=btpro"
    if re.search(pattern,text): return re.sub(pattern,key,text,count=1)
    return key+"\n"+text

def files():
    helper=data/"xfce4/helpers/btpro.desktop"
    app=data/"applications/btpro.desktop"
    common="[Desktop Entry]\nName=Tokyo Night Studio\nIcon=utilities-terminal\n"
    for path,new in [
        (helper,common+"Type=X-XFCE-Helper\nX-XFCE-Category=TerminalEmulator\n"
         f"X-XFCE-Commands={command};\nX-XFCE-CommandsWithParameter=qterminal -e %s;\n"),
        (app,common+f"Type=Application\nExec={command}\nTerminal=false\nCategories=System;TerminalEmulator;\n")]:
        old=read(path)
        if old is not None and old!=new:
            raise ValueError(f"File già in uso: {path}")
        yield path,old,new
    rc=config/"helpers.rc"
    old=read(rc)
    yield rc,old,preferred(old or "")
    for path in (config/"panel").glob("launcher-*/*.desktop"):
        if path.is_symlink(): continue
        old=read(path)
        if old: yield path,old,panel(old)

def shortcuts():
    output=sp.check_output(["xfconf-query","-c",channel,"-l","-v"],text=True)
    result={}
    for line in output.splitlines():
        pair=line.split(None,1)
        if len(pair)!=2: continue
        key,value=pair
        if not key.startswith("/commands/custom/"): continue
        combo=key.split("/")[-1].lower().replace("<primary>","<control>")
        if combo in ("<control><alt>t","<alt><control>t"):
            result[key]=value.strip()
    return result

def setkey(key,value):
    args=["xfconf-query","-c",channel,"-p",key]
    if value is None: args+=["-r"]
    elif key in shortcuts(): args+=["-s",value]
    else: args+=["-n","-t","string","-s",value]
    sp.run(args,check=True)

def restore(plan):
    keys=shortcuts() if plan["keys"] else {}
    for key,old in plan["keys"].items():
        if keys.get(key)==plan["command"]: setkey(key,old)
    for name,old,new in reversed(plan["files"]):
        path=Path(name)
        current=read(path)
        if current==new:
            write(path,old)
        elif current!=old:
            if path==config/"helpers.rc" and current and "TerminalEmulator=btpro" in current.splitlines():
                line=re.search(pattern,old or "")
                write(path,re.sub(r"(?m)^TerminalEmulator=btpro\r?\n?",
                      lambda _:line[0]+"\n" if line else "",current))
            elif current and plan["command"] in current:
                raise ValueError(f"File modificato successivamente, backup conservato: {path}")
    state.unlink(missing_ok=True)

def check():
    src="[Desktop Entry]\nExec=qterminal\n[Desktop Action test]\nExec=qterminal\n"
    assert panel(src)==src.replace("qterminal",command,1)
    assert not direct("qterminal -e top")
    assert not direct("firefox")
    assert preferred("WebBrowser=firefox\nTerminalEmulator=qterminal\n")=="WebBrowser=firefox\nTerminalEmulator=btpro\n"
    assert preferred("")=="TerminalEmulator=btpro\n"

def main(action):
    check()
    if action=="test":
        print("Test locali superati.")
        return
    if os.geteuid()==0 or not os.getenv("DISPLAY"):
        sys.exit("Esegui in XFCE senza sudo.")
    saved=read(state)
    if action=="restore":
        if saved: restore(json.loads(saved))
        print("Ripristino completato." if saved else "Nessuna modifica da ripristinare.")
        return
    if saved: sys.exit("Già configurato. Per riconfigurare usa prima restore.")
    if not re.fullmatch(r"[/A-Za-z0-9._+-]+",str(root)):
        sys.exit("Usa un percorso semplice come ~/BresshSec-XFCE.")
    for name in ("studio.py","pro.py","banner.py","pro.zsh"):
        if not (root/name).is_file(): sys.exit("File mancante: "+name)
    import gi
    gi.require_version("Gtk","3.0")
    gi.require_version("Vte","2.91")
    from gi.repository import Gtk,Vte
    sp.run(["zsh","-fn",str(root/"pro.zsh")],check=True)
    keys=shortcuts()
    changes={k:v for k,v in keys.items() if direct(v)}
    if not keys: changes["/commands/custom/<Primary><Alt>t"]=None
    for v in keys.values():
        if not direct(v) and "TerminalEmulator" not in v:
            print("Scorciatoia personalizzata conservata:",v)
    edits=[[str(p),a,b] for p,a,b in files() if a!=b]
    plan=dict(files=edits,keys=changes,command=command)
    write(state,json.dumps(plan))
    try:
        for name,old,new in edits: write(Path(name),new)
        for key in changes: setkey(key,command)
        if any(read(Path(n))!=new for n,old,new in edits):
            raise RuntimeError("Verifica dei file non riuscita.")
        after=shortcuts()
        if any(after.get(k)!=command for k in changes):
            raise RuntimeError("Verifica scorciatoia non riuscita.")
    except BaseException:
        restore(plan)
        raise
    print("Studio impostato come terminale XFCE. Backup:",state)

if __name__=="__main__":
    if len(sys.argv)!=2 or sys.argv[1] not in ("install","restore","test"):
        sys.exit("Uso: /usr/bin/python3 default_terminal.py install | restore | test")
    main(sys.argv[1])

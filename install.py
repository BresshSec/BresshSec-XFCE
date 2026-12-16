#!/usr/bin/env python3
"""BresshSec • XFCE. Eseguire come utente normale."""
import os, sys, json, shutil, subprocess, re, time
from pathlib import Path
home=Path.home()
cfg=Path(os.environ.get("XDG_CONFIG_HOME") or home/".config")
root=home/".local/share/bresshsec-xfce"
state=root/"active.json"
wall=root/"BresshSec.png"
z=home/".zshrc"
css=cfg/"gtk-3.0/gtk.css"
prompt="""
# BresshSec XFCE
PROMPT='%B%F{208}BresshSec%f%b %F{250}%n@%m%f %F{white}%~%f
%(?.%F{208}.%F{red})❯%f '
RPROMPT='%(?..%F{red}exit %?%f)'
"""
style="""
/* BresshSec XFCE */
.xfce4-panel.background { background-color: #15181d; color: #e6edf3; border-radius: 10px; }
.xfce4-panel button:hover, .xfce4-panel button:checked { background-image: none; background-color: #37302a; color: #ff8126; border-radius: 7px; }
"""
def xf(c,*a):
    return subprocess.check_output(["xfconf-query","-c",c,*a],text=True).rstrip("\n")
def save(d):
    tmp=state.with_suffix(".tmp")
    tmp.write_text(json.dumps(d))
    tmp.replace(state)
def restore(d):
    for c,k,old,new in reversed(d["props"]):
        now=xf(c,"-p",k)
        if now==new: xf(c,"-p",k,"-s",old)
        elif now!=old: print("Modifica successiva conservata:",k)
    for name,b,block,existed in d["files"]:
        p=Path(name)
        if not p.exists(): continue
        data=p.read_bytes()
        original=Path(b).read_bytes()
        updated=data.replace(block.encode(),b"",1)
        if data==original: continue
        if data==updated: print("Blocco modificato, verifica il backup:",b)
        elif not existed and not updated: p.unlink()
        else: p.write_bytes(updated)
    state.rename(Path(d["backup"])/"restored.json")
    print("Ripristino completato. Riapri la sessione XFCE.")
def install():
    if state.exists(): sys.exit("Tema già attivo. Usa prima --restore.")
    src=Path(__file__).with_name(wall.name)
    if not src.is_file(): sys.exit("Estrai anche il PNG accanto allo script.")
    desktop="xfce4-desktop"
    panel="xfce4-panel"
    keys=xf(desktop,"-l").splitlines()
    panels=xf(panel,"-l").splitlines()
    props=[]
    def change(c,k,v):
        old=xf(c,"-p",k)
        if old!=v: props.append([c,k,old,v])
    for k in keys:
        if k.startswith("/backdrop/") and k.endswith("/last-image"):
            change(desktop,k,str(wall))
    if not props: print("Sfondo invariato. Se necessario seleziona il PNG da Impostazioni desktop.")
    lengths=[k for k in panels if re.fullmatch(r"/panels/panel-\d+/length",k)]
    for k in lengths:
        if float(xf(panel,"-p",k))>=95:
            change(panel,k,"88")
            break
    else: print("Lunghezza pannello invariata.")
    backup=root/time.strftime("%Y%m%d-%H%M%S")
    backup.mkdir(parents=True,mode=0o700)
    files=[]
    for p,block in [(z,prompt),(css,style)]:
        if p.is_symlink(): sys.exit("File collegato, installazione annullata: "+str(p))
        data=p.read_bytes() if p.exists() else b""
        if block.encode() in data: sys.exit("Tema già presente in "+str(p))
        b=backup/p.name
        b.write_bytes(data)
        files.append([str(p),str(b),block,p.exists()])
    shutil.copyfile(src,wall)
    d=dict(backup=str(backup),files=files,props=props)
    save(d)
    try:
        for name,b,block,_ in files:
            p=Path(name)
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("ab") as f: f.write(block.encode())
        for c,k,old,new in props: xf(c,"-p",k,"-s",new)
    except BaseException:
        restore(d)
        raise
    print("Backup:",backup)
    print("Tema applicato. Riapri il terminale e rientra nella sessione XFCE per il pannello.")
if __name__=="__main__":
    if os.geteuid()==0 or not os.getenv("DISPLAY") or not shutil.which("xfconf-query"):
        sys.exit("Avvia dal terminale XFCE senza sudo.")
    os.umask(0o077)
    if sys.argv[1:]==["--restore"]:
        if not state.exists(): sys.exit("Nessuna installazione attiva.")
        restore(json.loads(state.read_text()))
    elif len(sys.argv)==1: install()
    else: sys.exit("python3 install.py [--restore]")

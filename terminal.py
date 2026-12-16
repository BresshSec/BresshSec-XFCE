"""Launch a separate QTerminal 2.4 profile without changing XFCE defaults."""
import os, sys, shutil, tempfile, subprocess as sp
from pathlib import Path
from contextlib import contextmanager
import banner

here=Path(__file__).resolve().parent
data=Path(os.environ.get("XDG_DATA_HOME") or Path.home()/".local/share")
launcher=data/"applications/bresshsec-terminal.desktop"
def desktop():
    def arg(path):
        value=str(path).replace("%","%%")
        for char in ('\\','"','\x60','$'):
            value=value.replace(char,"\\"+char)
        return '"'+value.replace("\\","\\\\")+'"'
    return ("[Desktop Entry]\nType=Application\nName=Bressh Terminal\n"
            "Comment=QTerminal e Zsh con profilo BresshSec\n"
            "Exec=/usr/bin/python3 "+arg(here/"terminal.py")+"\n"
            "Icon=utilities-terminal\nTerminal=false\nCategories=System;TerminalEmulator;\n")

def register(enable):
    if launcher.is_symlink() or (launcher.exists() and launcher.read_text()!=desktop()):
        raise RuntimeError("Esiste una voce diversa: "+str(launcher))
    if enable:
        launcher.parent.mkdir(exist_ok=True,parents=True)
        if not launcher.exists():
            with launcher.open("x") as f:
                f.write(desktop())
        print("Cerca Bressh Terminal in Rofi.")
    else:
        launcher.unlink(missing_ok=True)
        print("Voce del menu rimossa.")

transparency_file=banner.config.with_name("transparency")
def profile(font):
    percent=int(transparency_file.read_text().strip()) if transparency_file.exists() else 82
    if not 0<=percent<=95:
        raise RuntimeError("Percentuale non valida")
    return f"""[General]
colorScheme=BresshGraphite
fontFamily={font}
fontSize=11
TerminalMargin=15
TerminalTransparency={percent}
HistoryLimited=true
HistoryLimitedTo=20000
HideTabBarWithOneTab=true
MenuVisible=false
KeyboardCursorShape=2
KeyboardCursorBlink=false
showTerminalSizeHint=false
SaveSizeOnExit=true
ScrollbarPosition=2

[MainWindow]
size=@Size(1060 640)
"""

@contextmanager
def sandbox(font):
    with tempfile.TemporaryDirectory(prefix="bressh-terminal-") as tmp:
        folder=Path(tmp)
        ini=folder/"qterminal.org/qterminal.ini"
        ini.parent.mkdir()
        ini.write_text(profile(font))
        shutil.copyfile(here/"terminal.zsh",folder/".zshrc")
        env=dict(os.environ,ZDOTDIR=tmp,BRESSH_TERM_SESSION="1",SHELL="/usr/bin/zsh")
        env["BT_SAVED_XDG"]=os.environ.get("XDG_CONFIG_HOME","")
        env["XDG_CONFIG_HOME"]=tmp
        env.pop("BT_LOCAL_BANNER",None)
        if banner.current():
            env["BT_LOCAL_BANNER"]=str(here/"banner.py")
        yield ini,env

def main(args):
    if len(args)==2 and args[0]=="--transparency":
        if not args[1].isdigit() or not 0<=int(args[1])<=95:
            raise RuntimeError("Scegli una percentuale da 0 a 95.")
        transparency_file.parent.mkdir(parents=True,exist_ok=True)
        if transparency_file.is_symlink():
            raise RuntimeError("Percorso non regolare.")
        transparency_file.write_text(str(int(args[1]))+"\n")
        print("Trasparenza salvata. Apri una nuova finestra con bt.")
        return
    if len(args)==2 and args[0]=="--brand":
        banner.save(args[1])
        print("Profilo aggiornato. Apri una nuova finestra con bt.")
        return
    if args==["--remove"]:
        register(False)
        return
    if args not in ([],["--install"]):
        sys.exit("python3 terminal.py [--install | --remove]")
    for name in ("qterminal","zsh"):
        if not shutil.which(name):
            raise RuntimeError("Manca "+name)
    if not (data/"qterminal/color-schemes/BresshGraphite.colorscheme").exists():
        raise RuntimeError("Serve il profilo BresshSec Full attivo.")
    sp.run(["zsh","-fn",str(here/"terminal.zsh")],check=True)
    if args:
        register(True)
        return
    font="monospace"
    if shutil.which("fc-match"):
        for face in ("JetBrains Mono","Cascadia Mono","DejaVu Sans Mono"):
            if face in sp.check_output(["fc-match","-f","%{family}",face],text=True):
                font=face
                break
    with sandbox(font) as (ini,env):
        sp.run(["qterminal"],env=env,check=True)
if __name__=="__main__":
    if os.geteuid()==0:
        sys.exit("Avvia il terminale senza sudo.")
    try:
        main(sys.argv[1:])
    except (OSError,RuntimeError,sp.CalledProcessError) as e:
        sys.exit(str(e))

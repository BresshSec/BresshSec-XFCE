"""Optional BresshSec extras for a single XFCE display."""
import os, re, sys, shutil, subprocess as sp
from pathlib import Path

here = Path(__file__).resolve().parent
backup = Path.home()/".local/share/bresshsec-xfce/panel-position.txt"

def run(*cmd):
    if not shutil.which(cmd[0]):
        sys.exit("Comando mancante: " + cmd[0])
    return sp.check_output(cmd, text=True).strip()

def panel(undo=False):
    def xf(*args):
        return run("xfconf-query", "-c", "xfce4-panel", *args)
    if undo:
        if not backup.exists():
            sys.exit("Nessuna posizione salvata.")
        key, old, target = backup.read_text().splitlines()
        current = xf("-p", key)
        if current == target:
            xf("-p", key, "-s", old)
        elif current != old:
            sys.exit("Posizione modificata manualmente. Backup: " + str(backup))
        backup.unlink()
        print("Posizione ripristinata.")
        return
    if backup.exists():
        sys.exit("Backup presente. Usa prima: python3 extras.py restore")
    displays = run("xrandr", "--listactivemonitors").splitlines()[1:]
    if len(displays) != 1:
        sys.exit("Centratura disponibile solo con un monitor attivo.")
    geometry = re.search(r"(\d+)(?:/\d+)?x\d+(?:/\d+)?\+0\+0\b", displays[0])
    if not geometry:
        sys.exit("Geometria non riconosciuta. Pannello invariato.")
    matches = []
    for key in xf("-l").splitlines():
        if re.fullmatch(r"/panels/panel-\d+/position", key):
            old = xf("-p", key)
            if re.fullmatch(r"p=(6|11|2);x=-?\d+;y=-?\d+", old):
                matches.append((key, old))
    if len(matches) != 1:
        sys.exit("Pannello superiore non identificato in modo univoco. Nessuna modifica.")
    key, old = matches[0]
    target = f"p=11;x={int(geometry[1])//2};y=0"
    if old == target:
        print("Pannello già centrato.")
        return
    backup.parent.mkdir(parents=True, exist_ok=True)
    with backup.open("x") as f:
        f.write(f"{key}\n{old}\n{target}\n")
    xf("-p", key, "-s", target)
    print("Posizione impostata. Annulla con python3 extras.py restore")

def main(action):
    import json
    config = backup.parent/"full/appearance.json"
    settings = json.loads(config.read_text()) if config.exists() else {}
    look = settings.get("name","base")
    night = look == "tokyo"
    logo = {"tokyo":"night.txt","bressh":"bressh.txt","base":"monogram.txt"}[look]
    color = "38;2;122;162;247" if night else "38;2;255;129;38"
    if action=="info" and os.getenv("BRESSH_TERM_SESSION")=="1":
        return
    if action in ("center", "restore"):
        panel(action == "restore")
    elif action == "menu":
        if not shutil.which("rofi"):
            sys.exit("Installa rofi per il menu.")
        style = "night.rasi" if night else "graphite.rasi"
        if settings.get("neon"):
            style = "neon-"+look+".rasi"
        os.execlp("rofi","rofi","-show","drun","-theme",str(here/style),"-drun-display-format","{name}","-display-drun","Tokyo Night" if night else "BresshSec")
    elif action == "info":
        if not shutil.which("fastfetch"):
            sys.exit("Installa fastfetch per le informazioni di sistema.")
        os.execlp("fastfetch","fastfetch","--logo-type","file","--logo",str(here/logo),"--logo-color-1",color,"--logo-color-2","38;2;187;154;247","--logo-padding-right","4","--color-keys",color,"--structure","title:os:kernel:uptime:de:terminal:cpu:memory")
    else:
        sys.exit("python3 extras.py center | restore | menu | info")

if __name__ == "__main__":
    if os.geteuid() == 0:
        sys.exit("Esegui senza sudo.")
    main(sys.argv[1] if len(sys.argv)==2 else "")

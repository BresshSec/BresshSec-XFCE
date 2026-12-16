"""Optional XFCE shortcut and QTerminal greeting. Run as the desktop user."""
from pathlib import Path
import os, shlex, shutil, subprocess, sys

base = Path(__file__).resolve().parent
rc = Path.home()/".zshrc"
channel = "xfce4-keyboard-shortcuts"
key = "/commands/custom/<Super>space"
cmd = "python3 " + shlex.quote(str(base/"extras.py"))
launcher = cmd + " menu"
block = ("""
# >>> BresshSec QTerminal >>>
if [[ -o interactive && -t 1 && -r /proc/$PPID/comm && -z $SSH_CONNECTION ]]; then
    if [[ "$(< /proc/$PPID/comm)" == qterminal ]] && command -v fastfetch >/dev/null && [[ -f %s ]]; then
        %s info || :
    fi
fi
# <<< BresshSec QTerminal <<<
""" % (shlex.quote(str(base/"extras.py")),cmd)).encode()

def xf(*args):
    return subprocess.check_output(["xfconf-query","-c",channel,*args],text=True).strip()

def apply(undo):
    if rc.is_symlink() or not rc.is_file():
        sys.exit("Serve un file ~/.zshrc regolare.")
    data = rc.read_bytes()
    keys = xf("-l").splitlines()
    if undo:
        if key in keys and xf("-p",key)==launcher:
            xf("-p",key,"-r")
        if block in data:
            rc.write_bytes(data.replace(block,b"",1))
        elif b">>> BresshSec QTerminal" in data:
            print("Blocco personalizzato lasciato invariato in ~/.zshrc.")
        print("Ripristino completato. Tema base invariato.")
        return
    if not all(shutil.which(x) for x in ("rofi","fastfetch","python3")):
        sys.exit("Servono Rofi, Fastfetch e Python 3.")
    if not all((base/n).is_file() for n in ("extras.py","graphite.rasi","monogram.txt")):
        sys.exit("File mancanti. Aggiorna il clone completo.")
    if block not in data:
        if b">>> BresshSec QTerminal" in data:
            sys.exit("Blocco già personalizzato. Controlla ~/.zshrc.")
        with rc.open("ab") as f:
            f.write(block)
    print("Fastfetch configurato per le nuove shell Zsh avviate da QTerminal.")
    if key in keys and xf("-p",key)==launcher:
        print("Super + Spazio già configurato.")
        return
    if any(k.lower().endswith(("/<super>space","/<mod4>space")) for k in keys):
        print("Super + Spazio già assegnato in XFCE. Scorciatoia invariata.")
        return
    xf("-p",key,"-n","-t","string","-s",launcher)
    print("Rofi configurato su Super + Spazio.")

if __name__=="__main__":
    if os.geteuid()==0 or not os.getenv("DISPLAY"):
        sys.exit("Esegui in XFCE senza sudo.")
    if sys.argv[1:] not in ([],["--restore"]):
        sys.exit("python3 session.py [--restore]")
    apply(bool(sys.argv[1:]))

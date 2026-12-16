"""Set a local XFCE account avatar and keep a backup of the previous image."""
from pathlib import Path
import os, sys, shutil, tempfile, json
from gi.repository import Gio, GLib
import gi
gi.require_version("GdkPixbuf","2.0")
from gi.repository import GdkPixbuf
root=Path.home()/".local/share/bt-avatar"
face=Path.home()/".face"
state=root/"previous.json"
def account():
    dest="org.freedesktop.Accounts"
    interface=dest+".User"
    try:
        bus=Gio.bus_get_sync(Gio.BusType.SYSTEM,None)
        def call(path,api,method,params):
            return bus.call_sync(dest,path,api,method,params,None,Gio.DBusCallFlags.NONE,60000,None)
        uid=GLib.Variant("(x,)",(os.getuid(),))
        path=call("/org/freedesktop/Accounts",dest,"FindUserById",uid).unpack()[0]
        old=call(path,"org.freedesktop.DBus.Properties","Get",GLib.Variant("(ss)",(interface,"IconFile"))).unpack()[0]
    except GLib.Error:
        return None,None
    def update(value):
        call(path,interface,"SetIconFile",GLib.Variant("(s,)",(value,)))
    return old,update
def replace_face(src):
    with tempfile.NamedTemporaryFile(dir=face.parent,delete=False) as tmp:
        tmp.write(src.read_bytes())
    os.chmod(tmp.name,0o644)
    os.replace(tmp.name,face)
def main(arg):
    if face.exists() and not face.is_file():
        sys.exit("~/.face non è un file regolare. Nessuna modifica.")
    old,set_icon=account()
    if arg=="--restore":
        if not state.exists():
            sys.exit("Nessun backup.")
        saved=json.loads(state.read_text())
        if saved["account"] is not None:
            if not set_icon:
                sys.exit("AccountsService non disponibile, riprova dopo il login.")
            set_icon(saved["account"])
        if saved.get("link"):
            with tempfile.TemporaryDirectory(dir=face.parent) as tmp:
                link=Path(tmp)/"original"
                link.symlink_to(saved["link"])
                os.replace(link,face)
        elif saved["face"]:
            replace_face(root/"face.old")
        elif face.exists() and face.read_bytes()==(root/"chosen.png").read_bytes():
            face.unlink()
        state.unlink()
        return
    if state.exists():
        sys.exit("Avatar già applicato. Usa prima --restore.")
    img=GdkPixbuf.Pixbuf.new_from_file_at_scale(str(Path(arg).resolve()),256,256,True)
    root.mkdir(exist_ok=True,parents=True,mode=0o700)
    if face.exists():
        shutil.copyfile(face,root/"face.old")
    previous=old
    if old and Path(old).is_file():
        shutil.copyfile(old,root/"account.old")
        previous=str(root/"account.old")
    elif old:
        previous=""
    chosen=root/"chosen.png"
    img.savev(str(chosen),"png",[],[])
    state.write_text(json.dumps({"face":face.exists(),"link":os.readlink(face) if face.is_symlink() else None,"account":previous}))
    replace_face(chosen)
    if set_icon:
        set_icon(str(chosen))
    else:
        print("Aggiornato solo ~/.face. AccountsService non disponibile.")
    print("Blocca lo schermo per controllare l'avatar.")
if __name__=="__main__":
    if os.geteuid()==0 or len(sys.argv)!=2:
        sys.exit("Usa python3 avatar.py FILE.png oppure --restore, senza sudo.")
    main(sys.argv[1])

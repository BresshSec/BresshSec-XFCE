#!/usr/bin/env python3
"""BresshSec Plymouth two-step theme for Kali. Run with python3 -I."""
import hashlib, io, os, re, shutil, subprocess as sp, sys, tempfile, zipfile
from pathlib import Path
archive=Path(__file__).resolve().with_name("motion.zip")
themes=Path("/usr/share/plymouth/themes")
stock=themes/"spinner"
ledger=Path("/var/lib/bresshsec-plymouth")
prior=ledger/"previous"
drop=Path("/etc/default/grub.d/91-bresshsec-splash.cfg")
flag='GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT splash"\n'
tool="/usr/sbin/plymouth-set-default-theme"
digest="63da56010b965d4a19fe9061f154adfacf81de7803c78accfb4a527314487b9f"
def frames(name):
    raw=archive.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest:
        raise RuntimeError("Archivio motion.zip non integro")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        return {f"throbber-{i:04}.png":z.read(f"{name}/throbber-{i:04}.png") for i in range(1,49)}

def build(name,dest,final):
    if not (stock/"spinner.plymouth").is_file():
        raise RuntimeError("Installa plymouth-themes prima di proseguire.")
    for p in stock.glob("*.png"):
        if not p.name.startswith(("throbber-","animation-","progress-","watermark","background")):
            shutil.copyfile(p,dest/p.name)
    seq=frames(name)
    for k,data in seq.items():
        (dest/k).write_bytes(data)
    (dest/"animation-0001.png").write_bytes(seq["throbber-0001.png"])
    color="0x0a0d19" if name=="tokyo" else "0x0b0d10"
    text=f"""[Plymouth Theme]
Name=BresshSec {name}
Description=BresshSec light sweep
ModuleName=two-step

[two-step]
ImageDir={final}
HorizontalAlignment=0.5
VerticalAlignment=0.5
BackgroundStartColor={color}
BackgroundEndColor={color}

[boot-up]
UseFirmwareBackground=false
UseAnimation=true
UseEndAnimation=false

[shutdown]
UseAnimation=true
UseEndAnimation=false

[updates]
UseProgressBar=true

[system-upgrade]
UseProgressBar=true
"""
    (dest/(final.name+".plymouth")).write_text(text)
    (dest/".bresshsec-motion").write_text(digest)

def execute(*args):
    sp.run(args,check=True)
def current():
    name=sp.check_output([tool],text=True).strip()
    if not re.fullmatch(r"[a-zA-Z0-9._+-]+",name) or not (themes/name/(name+".plymouth")).is_file():
        raise RuntimeError("Tema precedente non identificato.")
    return name

def set_theme(name):
    execute(tool,"-R",name)
    if current()!=name:
        raise RuntimeError("Plymouth non ha confermato il tema.")
def check():
    print("Tema corrente:",current())
    print("Spinner:", "OK" if (stock/"spinner.plymouth").is_file() else "installa plymouth-themes")
    print("splash:", "OK" if splash() else "assente. Leggi la sezione GRUB del README.")
    print("Spazio libero in /boot:",shutil.disk_usage("/boot").free//1048576,"MiB")
    for mode in ("tokyo","bressh"):
        assert len(frames(mode))==48
    print("Animazioni integre.")
def splash():
    return "splash" in Path("/proc/cmdline").read_text().split()
def remove_flag():
    if (ledger/"added-splash").is_file():
        if drop.is_symlink() or (drop.exists() and drop.read_text()!=flag):
            raise RuntimeError("Configurazione GRUB modificata manualmente. Controlla "+str(drop))
        drop.unlink(missing_ok=True)
        try:
            execute("/usr/sbin/update-grub")
        except BaseException:
            drop.write_text(flag)
            raise
        (ledger/"added-splash").unlink()

def main(args):
    if args==["check"]:
        check()
        return
    if not args or args[0] not in ("tokyo","bressh","restore") or args[1:] not in ([],["--splash"]):
        sys.exit("boot.py check | tokyo | bressh | restore")
    if os.geteuid()!=0 or not sys.flags.isolated:
        sys.exit("Usa sudo python3 -I boot.py "+args[0])
    os.umask(0o022)
    old=current()
    if args[0]=="restore":
        if not prior.is_file():
            raise RuntimeError("Nessun tema precedente salvato.")
        original=prior.read_text().strip()
        if old not in ("bresshsec-tokyo","bresshsec-bressh",original):
            raise RuntimeError("Altro tema attivo. Ripristino automatico annullato.")
        set_theme(original)
        remove_flag()
        prior.unlink()
        print("Ripristinato:",original)
        return
    name=args[0]
    theme="bresshsec-"+name
    final=themes/theme
    need_flag=not splash() and not (ledger/"added-splash").exists()
    if need_flag:
        if "--splash" not in args:
            raise RuntimeError("splash assente. Nessuna modifica. Vedi README per GRUB.")
        if (not Path("/boot/grub/grub.cfg").is_file() or not Path("/usr/sbin/update-grub").is_file()
            or not drop.parent.is_dir() or drop.exists() or drop.is_symlink()):
            raise RuntimeError("GRUB non riconosciuto o file già presente.")
    if not Path("/usr/sbin/update-initramfs").is_file():
        raise RuntimeError("Serve initramfs-tools.")
    if final.is_symlink():
        raise RuntimeError("Directory tema non regolare.")
    if final.exists():
        if not (final/".bresshsec-motion").is_file() or (final/".bresshsec-motion").read_text()!=digest:
            raise RuntimeError("Nome tema già in uso.")
    else:
        with tempfile.TemporaryDirectory(dir=themes) as tmp:
            staging=Path(tmp)/"theme"
            staging.mkdir()
            build(name,staging,final)
            staging.rename(final)
    ledger.mkdir(mode=0o700,parents=True,exist_ok=True)
    if not prior.exists():
        if old.startswith("bresshsec-"):
            raise RuntimeError("Backup precedente mancante.")
        prior.write_text(old)
    elif old not in (prior.read_text().strip(),"bresshsec-tokyo","bresshsec-bressh"):
        raise RuntimeError("È attivo un tema di terze parti. Controlla il backup.")
    try:
        if need_flag:
            with drop.open("x") as out:
                out.write(flag)
            (ledger/"added-splash").touch()
            execute("/usr/sbin/update-grub")
        set_theme(theme)
    except BaseException:
        print("Errore. Tento di ripristinare",old,file=sys.stderr)
        try:
            if need_flag:
                remove_flag()
        finally:
            set_theme(old)
        raise
    print("Tema attivo:",theme,"• backup:",prior,"• visibile al prossimo avvio.")

if __name__=="__main__":
    os.environ["PATH"]="/usr/sbin:/usr/bin:/sbin:/bin"
    try:
        main(sys.argv[1:])
    except (OSError,RuntimeError,sp.SubprocessError) as e:
        sys.exit("Controllo necessario prima del riavvio: "+str(e))

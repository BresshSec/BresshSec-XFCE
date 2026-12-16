"""Offline Plymouth packaging and activation tests. Never writes to /boot."""
from pathlib import Path
from unittest.mock import patch
import tempfile, io, os
from PIL import Image, ImageChops
import boot

def test(root):
    root=Path(root)
    boot.themes=root/"themes"
    boot.stock=boot.themes/"spinner"
    boot.stock.mkdir(parents=True)
    boot.ledger=root/"ledger"
    boot.prior=boot.ledger/"previous"
    boot.drop=root/"splash.cfg"
    (boot.stock/"spinner.plymouth").touch()
    (boot.stock/"entry.png").touch()
    for name in ("bressh","tokyo"):
        seq=boot.frames(name)
        assert len(seq)==48 and len(set(seq.values()))>40
        gif=Image.open(Path(__file__).with_name(name+"-boot.gif"))
        assert gif.n_frames==48
        ms=0
        for i,raw in enumerate(seq.values()):
            frame=Image.open(io.BytesIO(raw))
            assert frame.size==(320,256)
            gif.seek(i)
            ms+=gif.info["duration"]
            reference=gif.convert("RGB").crop((160,52,480,308))
            diff=ImageChops.difference(frame,reference)
            assert all(sum(hist*j for j,hist in enumerate(ch.histogram()))/81920<3 for ch in diff.split())
        assert ms==2000
    calls=[]
    real=Path.is_file
    def exists(p):
        return p.as_posix()=="/usr/sbin/update-initramfs" or real(p)
    def activate(name):
        calls.append(name)
        if name=="bresshsec-bressh":
            raise RuntimeError("simulate initramfs failure")
    with patch.object(boot,"current",lambda:"spinner"),patch.object(boot,"splash",lambda:True),patch.object(boot,"set_theme",activate),patch.object(os,"geteuid",return_value=0,create=True),patch.object(Path,"is_file",exists),patch.object(boot,"sys") as system:
        system.flags.isolated=1
        mask=os.umask(0o022)
        try:
            boot.main(["tokyo"])
            assert boot.prior.read_text()=="spinner"
            assert (boot.themes/"bresshsec-tokyo/entry.png").exists()
            assert len(list((boot.themes/"bresshsec-tokyo").glob("throbber-*")))==48
            try:
                boot.main(["bressh"])
            except RuntimeError as err:
                assert "simulate" in str(err)
            assert calls==["bresshsec-tokyo","bresshsec-bressh","spinner"]
            boot.main(["restore"])
            assert not boot.prior.exists()
        finally:
            os.umask(mask)
    print("OK 96 frames, GIFs, two-step build, rollback, restore")
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        test(tmp)

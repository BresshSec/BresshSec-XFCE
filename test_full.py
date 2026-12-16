"""Offline tests, no access to the desktop."""
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch
import tempfile, json, shutil
import full as f
import status
import theme, install

def exercise(home, mode):
    home=Path(home)
    f.base=home
    f.root=home/"full"
    theme.record=f.root/"appearance.json"
    f.state=f.root/"state.json"
    f.cfg=home/"cfg"
    f.data=home/"data"
    f.css=home/"gtk.css"
    f.css.write_text("test\n")
    f.qfile=home/"qterminal.ini"
    original="[General]\ncolorScheme=Kali\nTerminalTransparency=5\n[Shortcuts]\nKeep=1\n"
    f.qfile.write_text(original)
    f.session.rc=home/"zshrc"
    f.session.rc.write_bytes(b"alias a=b\n"+(f.session.block if mode=="existing" else b""))
    if mode=="switch":
        f.session.rc.write_bytes(f.session.rc.read_bytes()+install.prompt.encode())
    oldrc=f.session.rc.read_bytes()
    f.session.base=home
    for name in ("extras.py","graphite.rasi","monogram.txt"):
        (home/name).touch()
    p="/panels/panel-1"
    key=p+"/plugin-ids"
    values={f.panel:{p+"/position":"p=11;x=960;y=0",key:"Value is an array with 3 items:\n\n1\n2\n3",p+"/size":"30",
                     "/plugins/plugin-1":"whiskermenu","/plugins/plugin-2":"tasklist","/plugins/plugin-3":"clock"},
            "xsettings":{f.icons:"Kali-Dark"}}
    original_panel=values[f.panel].copy()
    keys={} if mode!="existing" else {f.session.key:"occupied"}
    before=keys.copy()
    def mock(*a,ch=f.panel):
        m=values[ch]
        if a[0]=="-l":return "\n".join(m)
        k=a[1]
        if len(a)==2:return m[k]
        if "-a" in a:
            assert len(a[3:])%4==0
            m[k]="\n".join(a[6::4])
        elif "-r" in a:
            del m[k]
        elif mode=="fail" and k.endswith("update-period"):
            raise ValueError("simulated failure")
        else:
            m[k]=a[-1]
    def keyboard(*a):
        if a[0]=="-l":return "\n".join(keys)
        if len(a)==2:return keys[a[1]]
        if a[-1]=="-r":del keys[a[1]]
        else:keys[a[1]]=a[-1]
    with patch.object(f,"xf",mock),patch.object(f,"legacy",lambda: mode=="legacy"),patch.object(f,"check",f.find_panel),patch.object(f,"paused",nullcontext),patch.object(f.session,"xf",keyboard),patch.object(shutil,"which",return_value=True):
        try:
            f.apply()
        except ValueError as ex:
            assert mode=="fail" and str(ex)=="simulated failure"
        else:
            assert mode!="fail"
            if mode=="switch":
                keywall="/backdrop/screen0/monitor0/workspace0/last-image"
                values["xfce4-desktop"]={keywall:"original.png"}
                (home/"active.json").write_text(json.dumps({"props":[["xfce4-desktop",keywall,"kali.png","original.png"]]}))
                snapshot=f.session.rc.read_text(),f.css.read_text()
                theme.switch("bressh")
                assert values["xsettings"][f.icons]=="BresshCopper"
                theme.shortcuts(True)
                theme.shortcuts(True)
                assert f.session.rc.read_text().count("# BresshSec quick switch")==1
                assert theme.switch("toggle",quick=True)=="tokyo"
                assert "Tokyo Night" in f.session.rc.read_text()
                assert theme.switch("neon",quick=True)=="tokyo"
                assert "#7dd5ff" in f.css.read_text()
                assert values[f.panel][p+"/icon-size"]=="22"
                assert values["xfce4-desktop"][keywall].endswith("TokyoNight.png")
                theme.switch("tokyo")
                assert theme.switch("toggle",quick=True)=="bressh"
                assert "Quiet highlights" in f.css.read_text()
                theme.switch("classic",quick=True)
                assert "Quiet highlights" not in f.css.read_text()
                theme.shortcuts(False)
                assert values["xfce4-desktop"][keywall]=="original.png"
                assert f.session.rc.read_text()==snapshot[0]
                theme.switch("restore")
                assert (f.session.rc.read_text(),f.css.read_text())==snapshot
                assert values["xsettings"][f.icons]=="BresshSecFull"
                f.css.write_text("custom")
                try:
                    theme.switch("tokyo")
                    raise AssertionError("Should detect edited CSS")
                except RuntimeError:
                    assert f.css.read_text()=="custom" and not theme.record.exists()
                f.css.write_text(snapshot[1])
            assert f.ids(key)==[1,2,4,3] and "BresshGraphite" in f.qfile.read_text()
            assert f.session.rc.read_bytes().count(f.session.block)==1
            if mode=="existing":assert keys==before
            if mode=="manual":
                f.qfile.write_text(f.qfile.read_text()+"Extra=true\n")
                original+="Extra=true\n"
            f.undo(json.loads(f.state.read_text()))
        assert f.ids(key)==[1,2,3]
        assert f.session.rc.read_bytes()==oldrc and keys==before
        assert f.qfile.read_text()==original and f.css.read_text()=="test\n"
        assert not f.state.exists() and values["xsettings"][f.icons]=="Kali-Dark"
        assert all(v==original_panel[k] for k,v in values[f.panel].items() if k!=key)
        assert set(values[f.panel])==set(original_panel)

if __name__=="__main__":
    for m in ("fresh","existing","manual","fail","legacy","switch"):
        with tempfile.TemporaryDirectory() as h:
            exercise(h,m)
            print("OK",m)
    with patch.object(status,"sample",side_effect=[(100,50),(200,75)]),patch.object(status,"network",return_value=("192.0.2.1","NM")),patch.object(Path,"read_text",return_value="MemTotal: 100 kB\nMemAvailable: 45 kB"):
        out=status.line()
        assert "75%" in out and "55%" in out and "192.0.2.1" in out
        print("OK status")

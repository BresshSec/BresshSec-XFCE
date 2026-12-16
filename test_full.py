"""Offline tests, no access to the desktop."""
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch
import tempfile, json, shutil
import full as f
import status

def exercise(home, mode):
    home=Path(home)
    f.root=home/"full"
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
    for m in ("fresh","existing","manual","fail","legacy"):
        with tempfile.TemporaryDirectory() as h:
            exercise(h,m)
            print("OK",m)
    with patch.object(status,"sample",side_effect=[(100,50),(200,75)]),patch.object(status,"network",return_value=("192.0.2.1","NM")),patch.object(Path,"read_text",return_value="MemTotal: 100 kB\nMemAvailable: 45 kB"):
        out=status.line()
        assert "75%" in out and "55%" in out and "192.0.2.1" in out
        print("OK status")

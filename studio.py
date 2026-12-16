"""Tokyo Night Pro. A GTK3/VTE terminal with a scrollable ASCII header."""
import os,sys,shutil,subprocess as sp,tempfile,socket,getpass
from pathlib import Path
root=Path(__file__).resolve().parent
def opacity(value,composited):
    if not composited: return 1.0
    try: percent=int(value)
    except (ValueError,TypeError): percent=92
    return percent/100 if 1<=percent<=100 else 0.92

def start():
    if os.geteuid()==0 or not os.getenv("DISPLAY"):
        sys.exit("Avvia dalla sessione XFCE senza sudo.")
    try:
        import gi
        gi.require_version("Gtk","3.0")
        gi.require_version("Gdk","3.0")
        gi.require_version("Vte","2.91")
        from gi.repository import Gtk,Gdk,Vte,GLib,Pango
    except (ImportError,ValueError):
        sys.exit("Installa python3-gi gir1.2-gtk-3.0 gir1.2-vte-2.91")
    sp.run(["zsh","-fn",str(root/"pro.zsh")],check=True)
    fonts=""
    if shutil.which("fc-list"):
        for family,chars in (("power",("e0b0","e0b2")),("icons",("f17c","f07b","f126","f017"))):
            if all(sp.run(["fc-list",":charset="+ch],capture_output=True).stdout for ch in chars):
                fonts+=family
    user=getpass.getuser()+"@"+socket.gethostname()
    win=Gtk.Window()
    screen=win.get_screen()
    visual=screen.get_rgba_visual()
    if visual: win.set_visual(visual)
    win.set_name("studio")
    win.set_title(user+": ~")
    win.set_icon_name("utilities-terminal")
    area=win.get_display().get_primary_monitor() or win.get_display().get_monitor(0)
    dims=area.get_workarea()
    w=min(1420,int(dims.width*.81))
    h=min(900,int(dims.height*.83))
    win.set_default_size(w,h)
    win.set_position(Gtk.WindowPosition.CENTER)
    head=Gtk.HeaderBar()
    head.set_show_close_button(True)
    head.set_decoration_layout(":minimize,maximize,close")
    head.set_title(user+": "+os.getcwd().replace(str(Path.home()),"~",1))
    icon=Gtk.Image.new_from_icon_name("utilities-terminal",Gtk.IconSize.BUTTON)
    head.pack_start(icon)
    win.set_titlebar(head)
    alpha=opacity(os.getenv("BT_OPACITY"),screen.is_composited() and visual is not None)
    style=Gtk.CssProvider()
    style.load_from_data(b"""
    #studio { background: transparent; }
    #studio headerbar { background: #1b2034; color:#f0f3ff; border:1px solid #78adff;
       border-bottom:0; border-radius:12px 12px 0 0; min-height:38px; padding:0 12px; }
    #studio headerbar .title { font: bold 13pt Sans; }
    #studio headerbar button { background:transparent; color:#eff3ff; border:none; box-shadow:none; }
    #studio headerbar button:hover { background:#394568; }
    #studio #surface { background:rgba(15,18,34,%s); border:1px solid #78adff;
        border-top:0; border-radius:0 0 12px 12px; padding:14px 20px 16px; }
    #studio vte-terminal { padding:0; }
    """ % str(alpha).encode("ascii"))
    Gtk.StyleContext.add_provider_for_screen(screen,style,Gtk.STYLE_PROVIDER_PRIORITY_USER)
    box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
    box.set_name("surface")
    win.add(box)
    term=Vte.Terminal()
    term.set_scrollback_lines(20000)
    def color(value):
        c=Gdk.RGBA()
        c.parse(value)
        return c
    bg=color("#0f1222")
    bg.alpha=alpha
    term.set_colors(color("#eef0ff"),bg,[color("#"+v) for v in "15161e f7768e 9ece6a e0af68 7aa2f7 bb9af7 7dcfff c0caf5 565f89 ff899d b9f27c ffc777 89b4fa cba6f7 b4f9f8 f0f4ff".split()])
    term.set_color_cursor(color("#c7a6ff"))
    term.set_color_cursor_foreground(color("#101222"))
    term.set_cursor_shape(Vte.CursorShape.BLOCK)
    term.set_font(Pango.FontDescription("DejaVu Sans Mono "+str(max(11,min(16,round(w/93))))))
    box.pack_start(term,True,True,0)
    def keys(widget,event):
        both=Gdk.ModifierType.CONTROL_MASK|Gdk.ModifierType.SHIFT_MASK
        if event.state & both != both: return False
        key=Gdk.keyval_name(event.keyval).lower()
        if key=="c": term.copy_clipboard_format(Vte.Format.TEXT)
        elif key=="v": term.paste_clipboard()
        elif key=="n": sp.Popen([sys.executable,str(root/"studio.py")],env=dict(os.environ))
        elif key in ("plus","minus","equal","underscore"):
            term.set_font_scale(max(.6,min(1.7,term.get_font_scale()+(.1 if key in ("plus","equal") else -.1))))
        else: return False
        return True
    win.connect("key-press-event",keys)
    win.connect("destroy",lambda *_:Gtk.main_quit())
    term.connect("child-exited",lambda *_:win.destroy())
    term.connect("window-title-changed",lambda t:head.set_title(t.get_window_title() or user))
    win.show_all()
    term.grab_focus()
    with tempfile.TemporaryDirectory(prefix="studio-zsh-") as tmp:
        shutil.copyfile(root/"pro.zsh",Path(tmp)/".zshrc")
        env=dict(os.environ,ZDOTDIR=tmp,BT_SAVED_XDG=os.getenv("XDG_CONFIG_HOME",""),BRESSH_TERM_SESSION="1",
                 BT_PRO_FILE=str(root/"pro.py"),BT_GLYPHS=fonts,SHELL="/usr/bin/zsh",COLORTERM="truecolor",TERM="xterm-256color")
        ok,pid=term.spawn_sync(Vte.PtyFlags.DEFAULT,os.getcwd(),["/usr/bin/zsh","-i"],
                           [k+"="+v for k,v in env.items()],GLib.SpawnFlags.DEFAULT,None,None)
        if not ok: sys.exit("Impossibile avviare Zsh.")
        def close(widget,event):
            try:
                if os.tcgetpgrp(term.get_pty().get_fd())==pid: return False
            except (OSError,AttributeError): return False
            dlg=Gtk.MessageDialog(transient_for=win,modal=True,message_type=Gtk.MessageType.WARNING,
                                  buttons=Gtk.ButtonsType.YES_NO,text="Chiudere e interrompere il comando in corso?")
            dlg.set_default_response(Gtk.ResponseType.NO)
            answer=dlg.run()
            dlg.destroy()
            return answer!=Gtk.ResponseType.YES
        win.connect("delete-event",close)
        Gtk.main()

if __name__=="__main__":
    start()

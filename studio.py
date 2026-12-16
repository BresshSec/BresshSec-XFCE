"""Tokyo Night Pro. A GTK3/VTE terminal with a scalable, local system header."""
import os,sys,shutil,subprocess as sp,tempfile,socket,getpass
from pathlib import Path
from xml.sax.saxutils import escape
import pro,banner

root=Path(__file__).resolve().parent
def svg(name,user,info):
    def txt(x,y,value,fill,size=24,bold=False):
        return f'<text x="{x}" y="{y}" fill="{fill}" font-family="DejaVu Sans Mono,monospace" font-size="{size}" font-weight="{700 if bold else 400}">{escape(pro.clean(value))}</text>'
    name=name or "ZSH"
    width=max(1,len(name))
    logo='<rect x="6" y="130" width="286" height="50" rx="1" fill="#fcfcff"/>'
    logo+='<circle cx="34" cy="155" r="20" fill="#b00f1a"/><path d="M29 135 Q37 157 19 170 M39 135 Q31 157 49 170" stroke="white" fill="none" stroke-width="2.6"/>'
    # Fit the local wordmark to the badge, without embedding a company asset.
    logo+=f'<g transform="translate(61 172) scale({223/(width*36)} 1)"><text font-family="DejaVu Sans" font-size="46" font-weight="bold" letter-spacing="-2" fill="#060610">{escape(name)}</text></g>'
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="320" viewBox="0 0 1260 320">',logo,
         '<path d="M317 12V298 M360 39H510" stroke="#7199c2" stroke-width="1.5"/>',
         txt(361,25,user,"#c49bff",25,True)]
    icons=['M2 5h16v12H2z M7 21h6 M10 17v4','M3 3h16v16H3z M7 7h8v8H7z M0 7h3 M0 14h3 M19 7h3 M19 14h3 M7 0v3 M14 0v3 M7 19v3 M14 19v3',
        'M1 2h20v14H1z M7 20h8 M11 16v4','M1 2h21v17H1z M5 7l4 4-4 4 M12 15h5','M1 4l7 6-7 6 M10 16h10','M1 6h21v10H1z M5 9v4 M9 9v4 M13 9v4 M17 9v4 M3 16v3 M19 16v3']
    for i,(k,v) in enumerate(info):
        y=73+i*32
        out.append(f'<path d="{icons[i]}" transform="translate(361 {y-19})" fill="none" stroke="#7eeaff" stroke-width="2" stroke-linecap="round"/>')
        out.extend([txt(402,y,k,"#81eaff",24,True),txt(563,y,pro.clip(pro.clean(v),44),"#e8e7ff")])
    for i,c in enumerate(["83aaff","bd9bfa","7bdfff","8cf6a6","c4ef8c","ffa4bc","ff91a9","aebaff"]):
        out.append(f'<rect x="{361+i*54}" y="267" width="45" height="26" fill="#{c}"/>')
    return "".join(out)+"</svg>"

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
        gi.require_foreign("cairo")
        gi.require_version("Vte","2.91")
        from gi.repository import Gtk,Gdk,GdkPixbuf,Vte,GLib,Pango
    except (ImportError,ValueError):
        sys.exit("Installa python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-vte-2.91 librsvg2-common")
    sp.run(["zsh","-fn",str(root/"pro.zsh")],check=True)
    fonts=""
    if shutil.which("fc-list"):
        for family,chars in (("power",("e0b0","e0b2")),("icons",("f17c","f07b","f126","f017"))):
            if all(sp.run(["fc-list",":charset="+ch],capture_output=True).stdout for ch in chars):
                fonts+=family
    label=banner.current()
    info=pro.facts()
    info[3]=("Terminal","VTE "+ ".".join(str(f()) for f in (Vte.get_major_version,Vte.get_minor_version,Vte.get_micro_version)))
    info[4]=("Shell",sp.check_output(["zsh","--version"],text=True).split(" (")[0])
    user=getpass.getuser()+"@"+socket.gethostname()
    raw=svg(label,user,info).encode()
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
    art=Gtk.DrawingArea()
    pixels=[None]
    def paint(widget,cr):
        if pixels[0]:
            Gdk.cairo_set_source_pixbuf(cr,pixels[0],0,0)
            cr.paint()
        return False
    art.connect("draw",paint)
    box.pack_start(art,False,False,0)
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
    last=[0]
    def resize(widget,rect):
        width=max(300,min(rect.width-44,int(rect.height*1.72),1320))
        if last[0]==width: return
        last[0]=width
        loader=GdkPixbuf.PixbufLoader.new_with_type("svg")
        loader.set_size(width,round(width*320/1260))
        loader.write(raw)
        loader.close()
        pixels[0]=loader.get_pixbuf()
        art.set_size_request(-1,pixels[0].get_height())
        art.queue_draw()
    box.connect("size-allocate",resize)
    def keys(widget,event):
        both=Gdk.ModifierType.CONTROL_MASK|Gdk.ModifierType.SHIFT_MASK
        if event.state & both != both: return False
        key=Gdk.keyval_name(event.keyval).lower()
        if key=="c": term.copy_clipboard_format(Vte.Format.TEXT)
        elif key=="v": term.paste_clipboard()
        elif key=="h": art.set_visible(not art.get_visible())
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

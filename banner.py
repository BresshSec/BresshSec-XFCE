"""Local wordmark for the optional QTerminal profile."""
import os, re, shutil, sys
from pathlib import Path

config=Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")/"bt-terminal/wordmark"
rows="""0e111f1111 1e111e111e 0f1010100f 1e1111111e 1f101e101f 1f101e1010
0f1013110f 11111f1111 1f0404041f 070202120c 11121c1211 101010101f
111b151111 1119151311 0e1111110e 1e111e1010 0e1111150f 1e111e1211
0f100e011e 1f04040404 111111110e 1111110a04 1111151b11 110a040a11
110a040404 1f0204081f""".split()
ball=("    ▄█ ██ █▄    ","  ▄███ ██ ███▄  "," █████ ██ █████ ",
      " ████ ████ ████ "," ███ ██████ ███ ","  ▀ ████████ ▀  ","    ▀██████▀    ")
def valid(value):
    return bool(re.fullmatch("[A-Z]{1,14}",value))

def current():
    if not config.is_file():
        return ""
    value=config.read_text().strip()
    return value if valid(value) else ""

def save(value):
    if config.is_symlink():
        raise RuntimeError("Percorso collegato, operazione annullata.")
    if value=="--reset":
        config.unlink(missing_ok=True)
        return
    value=value.upper()
    if not valid(value):
        raise RuntimeError("Usa da 1 a 14 lettere A-Z.")
    config.parent.mkdir(parents=True,exist_ok=True)
    config.write_text(value+"\n")

def render(value,width):
    red,white,end="\033[38;2;232;52;64m","\033[38;2;233;239;255m","\033[0m"
    if width<20+8*len(value) and len(value)>7:
        return red+"● "+white+value+end
    out=[]
    for i,mark in enumerate(ball):
        line=[]
        if 1<=i<=5:
            for c in value:
                num=bytes.fromhex(rows[ord(c)-65])[i-1]
                line.append("".join(("█" if num&(16>>j) else " ")*n for j,n in enumerate((2,1,1,1,2))))
        out.append(" "+red+mark+white+"  "+" ".join(line)+end)
    return "\n".join(out)

if __name__=="__main__":
    label=current()
    if label:
        print(render(label,shutil.get_terminal_size().columns),flush=True)
        if shutil.which("fastfetch"):
            os.execlp("fastfetch","fastfetch","--logo","none","--color-keys","38;2;125;207;255",
                      "--color-title","38;2;187;154;247","--structure","break:title:os:kernel:de:terminal:shell:memory:colors:break")

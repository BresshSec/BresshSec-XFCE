"""Local read-only telemetry for XFCE Generic Monitor."""
import json, shutil, subprocess, time
from pathlib import Path
from ipaddress import IPv4Address

def sample():
    values = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    return sum(values), values[3]+values[4]

def network():
    addr, vpn = "—", "?"
    if shutil.which("ip"):
        try:
            routes = json.loads(subprocess.check_output(
                ["ip","-j","-4","route","show","default"], timeout=0.6, stderr=subprocess.DEVNULL))
            dev = min(routes, key=lambda route: route.get("metric",0))["dev"]
            data = json.loads(subprocess.check_output(
                ["ip","-j","-4","addr","show","dev",dev], timeout=0.6, stderr=subprocess.DEVNULL))
            addr = str(IPv4Address(next(a["local"] for a in data[0]["addr_info"] if a["scope"]=="global")))
        except (OSError,ValueError,KeyError,IndexError,StopIteration,subprocess.SubprocessError):
            pass
    if shutil.which("nmcli"):
        try:
            types = subprocess.check_output(["nmcli","-t","-f","TYPE","connection","show","--active"],
                                             timeout=0.8,text=True,stderr=subprocess.DEVNULL).splitlines()
            vpn = "NM" if "vpn" in types else "WG" if "wireguard" in types else "—"
        except (OSError,subprocess.SubprocessError):
            pass
    if vpn in ("?", "—") and any(n.name.startswith(("tun","tap","wg","ppp")) for n in Path("/sys/class/net").iterdir()):
        vpn = "TUN?"
    return addr,vpn

def line():
    total,idle=sample()
    time.sleep(.22)
    end,rest=sample()
    cpu=max(0,min(100,round(100*(1-(rest-idle)/max(1,end-total)))))
    mem={l.split(":")[0]:int(l.split()[1]) for l in Path("/proc/meminfo").read_text().splitlines() if l.startswith(("MemTotal:","MemAvailable:"))}
    ram=round(100*(1-mem["MemAvailable"]/mem["MemTotal"]))
    addr,vpn=network()
    items=[("CPU",f"{cpu}%"),("RAM",f"{ram}%"),("VPN",vpn),("IP",addr)]
    return "<txt>  "+"   ".join(f'<span foreground="#ff8126"><b>{k}</b></span> {v}' for k,v in items)+"  </txt>"

if __name__=="__main__":
    print(line())

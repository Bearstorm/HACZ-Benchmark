"""Ingress UI; one bounded offline job, explicit POST with CSRF nonce."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import html, json, pathlib, secrets, threading, subprocess, ipaddress
from urllib.parse import parse_qs

LOCK=threading.Lock()
NONCE=secrets.token_urlsafe(32)
STATE={"status":"idle"}
ROOT=pathlib.Path("/data")
def job(count, mode, sha, load):
    global STATE
    try:
        p=subprocess.run(["python3","/benchmark.py","--count",str(count),"--mode",mode,"--sha256",sha,"--load",str(load)],capture_output=True,text=True,timeout=100)
        STATE={"status":"complete","result":json.loads(p.stdout)} if p.returncode==0 else {"status":"failed","error":p.stderr[-1500:]}
    except Exception as e:
        STATE={"status":"failed","error":str(e)}
    finally:
        LOCK.release()

def network_job(target, capacity, percent, duration):
    global STATE
    try:
        p=subprocess.run(["python3","/network_test.py","--target",target,"--capacity",str(capacity),"--percent",str(percent),"--duration",str(duration)],capture_output=True,text=True,timeout=30)
        STATE={"status":"complete","result":json.loads(p.stdout)} if p.returncode==0 else {"status":"failed","error":p.stderr[-1500:]}
    except Exception as e:
        STATE={"status":"failed","error":str(e)}
    finally:
        LOCK.release()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404); return
        body='<!doctype html><html lang="sk"><meta charset="utf-8"><title>HACZ Benchmark</title><h1>HACZ Benchmark 0.1.0</h1><p>Offline test; vyžaduje /share/hacz-benchmark/suricata.rules.</p><form method="post" action="./"><input type="hidden" name="nonce" value="'+NONCE+'"><label>SHA-256 pravidiel <input name="sha" required pattern="[a-fA-F0-9]{64}"></label><label>Pakety <select name="count"><option>1000</option><option>10000</option><option>100000</option></select></label><select name="mode"><option>single</option><option>autofp</option></select><button>Spustiť offline test</button></form><h2>Sieťový test</h2><form method="post" action="./"><input type="hidden" name="nonce" value="'+NONCE+'"><input type="hidden" name="kind" value="network"><label>IP iperf3 servera <input name="target" required></label><label>Kapacita Mbit/s <select name="capacity"><option>100</option><option selected>1000</option><option>2500</option><option>10000</option></select></label><label>Záťaž siete <select name="percent"><option value="20">20 %</option><option value="50">50 %</option><option value="100">FULL</option></select></label><label>Sekundy <input name="duration" type="number" min="1" max="15" value="10"></label><label><input type="checkbox" name="confirm" value="yes" required> Súhlasím so sieťovou záťažou</label><button>Spustiť sieťový test</button></form><pre>'+html.escape(json.dumps(STATE,indent=2,ensure_ascii=False))+'</pre><a href="./">Obnoviť výsledok</a></html>'
        data=body.encode()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def do_POST(self):
        if self.path != "/": self.send_error(404); return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=2048: raise ValueError()
            p=parse_qs(self.rfile.read(n).decode(),strict_parsing=True)
            if not secrets.compare_digest(p["nonce"][0],NONCE): self.send_error(403); return
            if p.get("kind",["offline"])[0]=="network":
                target=str(ipaddress.IPv4Address(p["target"][0]))
                capacity=int(p["capacity"][0]); percent=int(p["percent"][0]); duration=int(p["duration"][0])
                if p.get("confirm",[""])[0]!="yes" or capacity not in (100,1000,2500,10000) or percent not in (20,50,100) or not 1<=duration<=15 or not any(ipaddress.IPv4Address(target) in ipaddress.IPv4Network(n) for n in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")): raise ValueError()
                if not LOCK.acquire(blocking=False): self.send_error(409,"Benchmark running"); return
                global STATE
                STATE={"status":"running","kind":"network"}
                threading.Thread(target=network_job,args=(target,capacity,percent,duration),daemon=True).start()
                self.send_response(303); self.send_header("Location","./"); self.end_headers(); return
            load=100; count=int(p["count"][0]); mode=p["mode"][0]; sha=p["sha"][0].lower()
            if load not in (20,50,100) or count not in (1000,10000,100000) or mode not in ("single","autofp") or len(sha)!=64 or any(x not in "0123456789abcdef" for x in sha): raise ValueError()
        except (ValueError,KeyError,UnicodeError):
            self.send_error(400); return
        if not pathlib.Path("/share/hacz-benchmark/suricata.rules").is_file(): self.send_error(409,"Rules missing"); return
        if not LOCK.acquire(blocking=False): self.send_error(409,"Benchmark running"); return
        STATE={"status":"running"}
        threading.Thread(target=job,args=(count,mode,sha,load),daemon=True).start()
        self.send_response(303); self.send_header("Location","./"); self.end_headers()

if __name__=="__main__":
    ThreadingHTTPServer(("0.0.0.0",8099),Handler).serve_forever()

"""Explicit LAN UDP throughput test; never runs automatically."""
import ipaddress
import json
import subprocess
import argparse

def run(target, capacity, percent, duration=10):
    ip=ipaddress.IPv4Address(target)
    if not any(ip in ipaddress.IPv4Network(n) for n in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")):
        raise ValueError("Only private LAN peers are allowed")
    if capacity not in (100,1000,2500,10000) or percent not in (20,50,100) or not 1<=duration<=15:
        raise ValueError("Invalid test bounds")
    rate=capacity*percent//100
    p=subprocess.run(["iperf3","-c",str(ip),"-u","-b",str(rate)+"M","-t",str(duration),"-l","1200","-J","--connect-timeout","3000"],capture_output=True,text=True,timeout=duration+10)
    data=json.loads(p.stdout)
    if p.returncode or data.get("error"):
        raise RuntimeError(data.get("error","iperf3 failed"))
    return {"target_mbps":rate,"capacity_mbps":capacity,"percent":percent,"duration":duration,"iperf3":data["end"]}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--target",required=True)
    p.add_argument("--capacity",type=int,required=True)
    p.add_argument("--percent",type=int,choices=[20,50,100],default=20)
    p.add_argument("--duration",type=int,default=10)
    a=p.parse_args()
    print(json.dumps(run(a.target,a.capacity,a.percent,a.duration)))

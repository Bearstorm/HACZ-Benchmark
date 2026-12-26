"""Bounded offline benchmark. No live capture or network transmission."""
import hashlib
import os
import math
import json
import pathlib
import resource
import subprocess
import tempfile
import time
from fixture import generate

ROOT = pathlib.Path("/data")
def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (60, 65))
    resource.setrlimit(resource.RLIMIT_AS, (3*1024**3, 3*1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE, (128*1024**2, 128*1024**2))

def run(count, expected_sha, mode="single", load=20):
    if load not in (20, 50, 100):
        raise ValueError("Invalid load")
    available = sorted(os.sched_getaffinity(0))
    cores = max(1, math.floor(len(available)*load/100))
    os.sched_setaffinity(0, available[:cores])
    if mode not in ("single", "autofp"):
        raise ValueError("Invalid run mode")
    version = subprocess.check_output(["suricata", "-V"], text=True).strip()
    if "7.0.10" not in version.split():
        raise ValueError("Required Suricata 7.0.10; found " + version)
    rules = pathlib.Path("/share/hacz-benchmark/suricata.rules")
    if not rules.is_file() or rules.stat().st_size > 128*1024**2:
        raise ValueError("Missing or oversized rules snapshot")
    if digest(rules) != expected_sha.lower():
        raise ValueError("Rules checksum mismatch")
    with tempfile.TemporaryDirectory(dir=ROOT) as d:
        work = pathlib.Path(d)
        pcap = work / "fixture.pcap"
        packets, octets = generate(pcap, count, 512)
        args = ["suricata", "-c", "/etc/suricata/suricata.yaml", "-S", str(rules), "-r", str(pcap), "-l", d, "--runmode", mode]
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        start = time.monotonic()
        with (work / "console.log").open("wb") as log:
            proc = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, timeout=60, preexec_fn=limits)
        elapsed = time.monotonic()-start
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu_seconds = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
        if proc.returncode:
            raise RuntimeError("Suricata failed: exit " + str(proc.returncode))
        # Confirm actual decoded packet count from EVE stats; fail closed if absent.
        stats = []
        with (work / "eve.json").open() as f:
            for line in f:
                event = json.loads(line)
                if event.get("event_type") == "stats":
                    stats.append(event.get("stats", {}).get("decoder", {}))
        if not stats or stats[-1].get("pkts") != packets:
            raise RuntimeError("Decoded packet count not verified")
        return {"version":version,"rules_sha256":expected_sha,"packets":packets,"frame_bytes":octets,"seconds":elapsed,"mbps":octets*8/elapsed/1e6,"pps":packets/elapsed,"mode":mode,"requested_load_percent":load,"allowed_logical_cpus":cores,"available_logical_cpus":len(available),"cpu_seconds":cpu_seconds,"cpu_core_percent":100*cpu_seconds/elapsed,"child_peak_rss_kib":after.ru_maxrss}

if __name__ == "__main__":
    # No automatic load generation. Explicit CLI invocation only.
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--count",type=int,required=True)
    p.add_argument("--sha256",required=True)
    p.add_argument("--mode",choices=["single","autofp"],default="single")
    p.add_argument("--load",type=int,choices=[20,50,100],default=20)
    a=p.parse_args()
    print(json.dumps(run(a.count,a.sha256,a.mode,a.load)),flush=True)

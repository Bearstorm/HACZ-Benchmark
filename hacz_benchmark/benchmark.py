import hashlib
import json
import pathlib
import resource
import subprocess
import time

# Fail closed: no benchmark until an explicitly supplied offline fixture
# and a verified rule snapshot are available.
ROOT = pathlib.Path("/data")
def main():
    version = subprocess.check_output(["suricata", "-V"], text=True).strip()
    if "7.0.10" not in version.split():
        raise SystemExit("Required Suricata 7.0.10; found " + version)
    print(json.dumps({"version": version, "status": "ready_for_fixture_validation"}), flush=True)
    # Development scaffold: deliberately no automatic load generation.
    while True:
        time.sleep(60)

if __name__ == "__main__":
    main()

# HACZ Benchmark 0.1.0 – development

Offline synthetic UDP PCAP benchmark. No live capture, packet injection, host networking or MQTT. Manual start only.

Place an authorized copy of the rules at `/share/hacz-benchmark/suricata.rules` and obtain its SHA-256 independently. The add-on mounts share read-only. Open HACZ Benchmark in HA, enter the hash, choose packet count and mode, and start. Refresh to see the result. No production rules are exported automatically.

Results include end-to-end offline throughput, decoded packet count, CPU time and child peak RSS. They do not measure live NIC loss or inline IPS throughput. Synthetic UDP is not representative of all application protocols. The 60-second engine timeout and process resource limits are safeguards, not a guarantee of zero host impact.

Development status: do not deploy until the current CI and ingress tests pass. Production rule import and HA host benchmark require separate verification.

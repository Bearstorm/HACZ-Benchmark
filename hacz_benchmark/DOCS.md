# HACZ Benchmark 0.1.0 – development

Offline synthetic UDP PCAP benchmark. No live capture, packet injection, host networking or MQTT. Manual start only.

Place an authorized copy of the rules at `/share/hacz-benchmark/suricata.rules` and obtain its SHA-256 independently. The add-on mounts share read-only. Open HACZ Benchmark in HA, enter the hash, choose packet count and mode, and start. Refresh to see the result. No production rules are exported automatically.

Results include end-to-end offline throughput, decoded packet count, CPU time and child peak RSS. They do not measure live NIC loss or inline IPS throughput. Synthetic UDP is not representative of all application protocols. The 60-second engine timeout and process resource limits are safeguards, not a guarantee of zero host impact.

Development status: do not deploy until the current CI and ingress tests pass. Production rule import and HA host benchmark require separate verification.

## LAN throughput test

Start an iperf3 server on an authorized separate LAN device (iperf3 -s). In the ingress UI enter its private IPv4 address, verified link capacity, 20/50/100 percent and duration (1–15 seconds). Explicitly confirm each run. UDP target bitrate is payload bitrate, not Ethernet wire rate; FULL may cause loss and disrupt other traffic. Start at 20 percent. The add-on uses bridge networking; confirm the actual route traverses the monitored eno1 interface before interpreting results. Compare production Suricata counters immediately before and after each run; automatic correlation is not implemented. Do not expose iperf3 to the internet. No test starts automatically.

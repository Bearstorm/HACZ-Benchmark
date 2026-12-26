# HACZ Benchmark 0.1.0 – development

Offline benchmark only. No live capture, packet injection, host networking, MQTT, or production configuration changes.

Before release: pin Suricata 7.0.10, verify identical rules by checksum, use a synthetic PCAP, enforce CPU/memory/time limits, and report decoded bytes, packets, elapsed time and exit status. Offline throughput is not live IDS/IPS throughput.

This scaffold is not installable until the Dockerfile and runner are implemented and tested.

FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends suricata iperf3 python3 ca-certificates && rm -rf /var/lib/apt/lists/*
COPY benchmark.py /benchmark.py
COPY fixture.py /fixture.py
COPY web.py /web.py
COPY network_test.py /network_test.py
COPY test_fixture.py /test_fixture.py
RUN python3 /test_fixture.py
CMD ["python3", "/web.py"]

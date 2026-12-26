FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends suricata python3 ca-certificates && rm -rf /var/lib/apt/lists/*
COPY benchmark.py /benchmark.py
COPY fixture.py /fixture.py
CMD ["python3", "/benchmark.py"]

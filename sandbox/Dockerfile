FROM ghcr.io/foundry-rs/foundry:latest

WORKDIR /workspace

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip nodejs npm \
    && pip3 install --break-system-packages slither-analyzer \
    && rm -rf /var/lib/apt/lists/*

ENTRYPOINT ["/bin/bash", "-c"]

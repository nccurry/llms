FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979

RUN apt-get update \
  && apt-get install -y --no-install-recommends bash ca-certificates curl git libfontconfig1 libgl1 libicu76 libssl3t64 libx11-6 libxcursor1 libxi6 libxinerama1 libxrandr2 libxrender1 util-linux xz-utils \
  && rm -rf /var/lib/apt/lists/* \
  && useradd --create-home --shell /bin/bash --uid 1000 developer

ENV LANG=C.UTF-8
USER developer

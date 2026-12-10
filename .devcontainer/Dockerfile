FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    CHROME=/usr/bin/chromium

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    ca-certificates \
    gnupg \
    ffmpeg \
    chromium \
    fonts-dejavu-core \
    fonts-noto-core \
    fonts-noto-cjk \
    fonts-liberation \
    procps \
    nano \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

RUN uv pip install --system --no-cache \
    Pillow \
    requests \
    numpy \
    scipy \
    opencv-python-headless \
    imageio \
    imageio-ffmpeg

RUN uv pip install --system --no-cache \
    kokoro-onnx \
    faster-whisper

WORKDIR /workspace

CMD ["sleep", "infinity"]

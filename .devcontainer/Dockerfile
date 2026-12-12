FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

# Pre-create the persist dir so a fresh named volume inherits vscode ownership.
RUN mkdir -p /home/vscode/.persist/gh \
    && chown -R vscode:vscode /home/vscode/.persist
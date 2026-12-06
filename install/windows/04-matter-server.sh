#!/usr/bin/env bash
# Run inside WSL Ubuntu: bash 04-matter-server.sh
# Prerequisite: 03-wsl-mirrored.ps1 has been run, followed by wsl --shutdown.
set -euo pipefail
sudo apt-get update
sudo apt-get install -y docker.io
sudo service docker start || true
sudo mkdir -p /opt/matter-data
sudo docker rm -f matter-server 2>/dev/null || true
sudo docker run -d --name matter-server --restart unless-stopped \
  --network=host \
  -v /opt/matter-data:/data \
  ghcr.io/home-assistant-libs/python-matter-server:stable
echo "Done. Matter integration URL for HA: ws://<PC_IP>:5580/ws"
echo "Note: WSL may shut down when no window is open; see install/windows/keep-wsl-awake.md"

#!/usr/bin/env bash
# 在 WSL Ubuntu 內執行：bash 04-matter-server.sh
# 前提：已執行 03-wsl-mirrored.ps1 並 wsl --shutdown 過。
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
echo "完成。HA 的 Matter 整合網址：ws://<PC_IP>:5580/ws"
echo "注意：WSL 沒有任何視窗開著時可能被關閉，見 install/windows/keep-wsl-awake.md"

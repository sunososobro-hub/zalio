[English](keep-wsl-awake.md)

# 讓 WSL 保持運作

WSL 在沒有任何行程/視窗時可能自動關閉，matter-server 容器會跟著停止，燈就不會動。

做法（擇一）：
- 開機後以排程工作（隱藏視窗）執行：`wsl -d Ubuntu -- sleep infinity`。
- 工作排程器：觸發條件「登入時」，動作 `wsl.exe -d Ubuntu -- sleep infinity`，勾選「隱藏」。
- 確認 Docker 服務會啟動：`wsl -d Ubuntu -u root -- service docker start`。

重開機後請檢查 `docker ps` 內 matter-server 是否在跑。

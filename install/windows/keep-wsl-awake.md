[繁體中文](keep-wsl-awake.zh-TW.md)

# Keep WSL running

WSL may shut itself down when no process or window is open; the matter-server container then stops and the light stops responding.

Options (pick one):
- After boot, run `wsl -d Ubuntu -- sleep infinity` as a scheduled task (hidden window).
- Task Scheduler: trigger "At log on", action `wsl.exe -d Ubuntu -- sleep infinity`, tick "Hidden".
- Make sure the Docker service starts: `wsl -d Ubuntu -u root -- service docker start`.

After a reboot, check with `docker ps` that matter-server is running.

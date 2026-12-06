[繁體中文](pitfalls.zh-TW.md)

# Pitfalls

1. **Matter pairing times out**: the Docker Desktop VM blocks mDNS, so containers cannot find Matter devices. Fix: run matter-server on docker.io inside WSL Ubuntu with `--network=host`, and set `networkingMode=mirrored` in `.wslconfig`.
2. **HA "Add shared device" only accepts an 8-digit PIN**: the code printed on the device is an 11-digit manual pairing code; convert it with `install/windows/pin-from-pairing-code.ps1`.
3. **mqtt_room has a 10-40 second delay**: `mqtt_room` polls about every 30 seconds. Use an mqtt `binary_sensor` instead (`value_template: "ON"`, `off_delay`); it turns ON as soon as a message arrives.
4. **Android BLE transmit power defaults to the lowest**: it reads 14-23 meters inside the room. Set Transmit power to High and Advertise mode to Low Latency.
5. **ESPresense smooths RSSI over 15 seconds**: it takes about 10 seconds to react when you enter. Set the RSSI smoothing window to 500 ms.
6. **Can't tell inside from outside at the doorway**: a single node cannot tell whether you are inside or outside the door. Put the ESP32 on the side of the room farthest from the door and limit the range with max distance.
7. **off_delay of 1 second flickers**: the light goes on, off, on within 3 seconds. Set off_delay to 5 seconds or more.

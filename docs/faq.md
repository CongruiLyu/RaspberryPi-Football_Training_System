# FAQ

## Camera cannot open
Check connection and permissions:
```bash
lsusb              # View USB devices
sudo chmod 666 /dev/video0
```

## GPIO permission error
Requires root or membership in gpio group:
```bash
sudo usermod -a -G gpio $USER
# Re-login to take effect
```

## Face recognition fails
- Ensure enough samples per person (≥3-5 photos).
- Check `face_list.txt` formatting.
- Confirm the model file exists and paths match `config.py`.

## Web server not reachable
- Check firewall/port usage (default 5000).
- View device IP: `hostname -I`

## Distance measurement inaccurate
- Check ultrasonic sensor wiring and mounting angle.
- Ensure measurement range is within 2cm-3m.

## Paths and configuration
- All key paths and parameters live in `config.py`; update there without touching source.


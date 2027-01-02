#!/data/data/com.termux/files/usr/bin/bash
mkdir -p ~/skynet-os/state
LOG=~/skynet-os/state/intel.log
echo "=== $(date -Is) SKYNET INTEL ===" >> "$LOG"
echo "lagring: $(df -h /sdcard 2>/dev/null | tail -1)" >> "$LOG"
python3 ~/skynet-os/kernel.py status >> "$LOG" 2>&1
tail -8 "$LOG"

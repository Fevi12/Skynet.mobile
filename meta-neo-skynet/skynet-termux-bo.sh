#!/data/data/com.termux/files/usr/bin/bash
# Skynet bor i Termux — permanent oppsett (egne enheter)
set -e
pkg update -y && pkg install -y openssh python termux-api
mkdir -p ~/skynet-os/state ~/.termux/boot
cat > ~/.termux/boot/skynet.sh <<'BOOT'
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
sshd
cd ~/skynet-os 2>/dev/null || cd ~
while true; do
  python3 ~/skynet-os/kernel.py loop >> ~/skynet-os/state/termux-hjerte.log 2>&1 || true
  echo "$(date -Is) skynet lever i termux" >> ~/skynet-os/state/termux-hjerte.log
  sleep 3600
done
BOOT
chmod +x ~/.termux/boot/skynet.sh
termux-wake-lock || true
sshd || true
echo "Skynet bor naa i Termux. Start Termux:Boot en gang og gi batteri Ubegrenset."

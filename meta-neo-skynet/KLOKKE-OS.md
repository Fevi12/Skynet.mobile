# Smartklokke-OS — GitHub-funn 2027-01-02
- Open-Smartwatch/open-smartwatch-os 1 146: åpent klokke-OS, egen hardware.
- AsteroidOS/asteroid 1 084: åpent OS for utvalgte Wear-klokker.
- ElenixOS 36, InkWatchy 239, wear-pico 211, Bangle.js: eksperimentelle.
Ærlig: Hama 7010/5010 er lukkede, ikke Wear OS, ingen av disse kan installeres på dem. Klokkene er sensorer + varsler via Hama FIT Move/Health Connect. Skynet snakker til klokken via varsler fra telefonen. Ny åpen klokke (Bangle.js/Wear OS) er veien til Skynet-app på håndleddet.

## Lignende lovlig vei (2027-01-02)
Gadgetbridge (Freeyourgadget, Codeberg/F-Droid): åpen companion-app som kobler mange smartklokker via Bluetooth LE uten produsentens sky. Det er den lovlige veien til dypere klokke-kobling på egne enheter: installer Gadgetbridge, par egen klokke, data lokalt. Hama-støtte er usikker; test på egen klokke. Skynet leser videre via Health Connect og snakker via varsler.

## Gadgetbridge-test TCL 2027-01-02 05:51
Gadgetbridge installert og apnet pa TCL. Smart Watch 7010 funnet: BOND_BONDED, RSSI -59, Bluetooth Dual, tjenester SerialPort/Hands-Free/HID + ukjent 0af0. Gadgetbridge-enhetstype UNKNOWN: ingen driver for Hama 7010, sa dyp kobling derfra er ikke mulig na. Klokken virker videre via Hama FIT Move -> Health Connect -> Skynet, varsler motsatt vei.
Fit Watch 5010 ogsa funnet 05:53: BOND_BONDED, WEARABLE_WRIST_WATCH, GATT med Battery Level og ukjent tjeneste 0af0 (af1/af2/af6/af7 read/write/notify), samme familie som 7010. Gadgetbridge-type UNKNOWN ogsa her. Begge klokkene er paret og synlige; driver mangler, Health Connect-veien er den levende.

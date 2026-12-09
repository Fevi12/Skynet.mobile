package no.skynet.mobile;

import android.Manifest;
import android.app.Activity;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothManager;
import android.bluetooth.le.BluetoothLeScanner;
import android.bluetooth.le.ScanCallback;
import android.bluetooth.le.ScanResult;
import android.bluetooth.le.ScanSettings;
import android.bluetooth.le.ScanRecord;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * Foreground-only, bounded BLE advertisement metadata audit.
 * No GATT connection, pairing, writes, raw payload capture, address display or persistence.
 */
public final class BluetoothAuditActivity extends Activity {
  private static final int REQUEST_PERMISSIONS = 7310;
  private static final long SCAN_WINDOW_MS = 10_000L;
  private static final int MAX_VISIBLE_GROUPS = 50;
  private final Handler handler = new Handler(Looper.getMainLooper());
  private final Map<String, Observation> observations = new LinkedHashMap<>();
  private BluetoothLeScanner scanner;
  private ScanCallback callback;
  private TextView output;
  private Button startButton;
  private boolean scanning = false;
  private boolean resultLimitReached = false;

  private static final class Observation {
    final String name;
    final String services;
    int strongestRssi;
    int sightings;

    Observation(String name, String services, int rssi) {
      this.name = name;
      this.services = services;
      this.strongestRssi = rssi;
      this.sightings = 1;
    }

    void update(int rssi) {
      strongestRssi = Math.max(strongestRssi, rssi);
      sightings++;
    }
  }

  private final Runnable stopTask = () -> stopScan("Skann avsluttet automatisk etter 10 sekunder.");

  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    getWindow().setStatusBarColor(0xff050c16);
    getWindow().setNavigationBarColor(0xff050c16);
    LinearLayout root = new LinearLayout(this);
    root.setOrientation(LinearLayout.VERTICAL);
    root.setPadding(24, 20, 24, 24);
    root.setBackgroundColor(0xff050c16);
    TextView title = new TextView(this);
    title.setText("SKYNET • BLE SIKKERHETSAUDIT");
    title.setTextColor(0xffffffff);
    title.setTextSize(21);
    root.addView(title);
    TextView note = new TextView(this);
    note.setText("Passiv BLE-kontroll i forgrunnen i maks 10 sekunder med lavt skanneforbruk. Viser mulige navnetreff for Xiaomi Smart Band 10 og Hama 5010/7010, annonserte tjeneste-ID-er og signalstyrke. Navnetreff er ikke identitetsbekreftelse. Ingen paring, GATT-tilkobling, skriving eller lagring. Klokker som skjuler navnet eller ikke annonserer, vises ikke.");
    note.setTextColor(0xffc5d0dc);
    note.setPadding(0, 16, 0, 16);
    root.addView(note);
    startButton = new Button(this);
    startButton.setText("Start 10-sekunders skann");
    startButton.setOnClickListener(v -> beginScan());
    root.addView(startButton);
    Button stop = new Button(this);
    stop.setText("Stopp skann");
    stop.setOnClickListener(v -> stopScan("Skann stoppet av bruker."));
    root.addView(stop);
    output = new TextView(this);
    output.setTextColor(0xffffffff);
    output.setTextSize(14);
    output.setPadding(0, 18, 0, 0);
    output.setText("Ingen skann er startet.");
    ScrollView scroll = new ScrollView(this);
    scroll.addView(output);
    root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
    setContentView(root);
  }

  private boolean hasScanPermission() {
    if (Build.VERSION.SDK_INT >= 31) {
      return checkSelfPermission(Manifest.permission.BLUETOOTH_SCAN) == PackageManager.PERMISSION_GRANTED;
    }
    return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED;
  }

  private boolean hasPermissions() {
    if (Build.VERSION.SDK_INT >= 31) {
      return checkSelfPermission(Manifest.permission.BLUETOOTH_SCAN) == PackageManager.PERMISSION_GRANTED
          && checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED;
    }
    return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED;
  }

  private void beginScan() {
    if (scanning) return;
    if (Build.VERSION.SDK_INT >= 31) {
      if (!hasPermissions()) {
        requestPermissions(new String[]{Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT}, REQUEST_PERMISSIONS);
        output.setText("Android-tillatelser må godkjennes før skann.");
        return;
      }
    } else if (!hasPermissions()) {
      requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION}, REQUEST_PERMISSIONS);
      output.setText("Android-posisjonstillatelse kreves av BLE-skanning på denne Android-versjonen.");
      return;
    }

    try {
      BluetoothManager manager = (BluetoothManager) getSystemService(BLUETOOTH_SERVICE);
      BluetoothAdapter adapter = manager == null ? null : manager.getAdapter();
      if (adapter == null || !adapter.isEnabled()) {
        output.setText("Bluetooth er utilgjengelig eller slått av. Slå på Bluetooth manuelt og prøv igjen.");
        return;
      }
      scanner = adapter.getBluetoothLeScanner();
      if (scanner == null) {
        output.setText("BLE-skanner er ikke tilgjengelig på enheten.");
        return;
      }

      observations.clear();
      resultLimitReached = false;
      callback = new ScanCallback() {
        @Override public void onScanResult(int callbackType, ScanResult result) {
          appendResult(result);
        }

        @Override public void onBatchScanResults(java.util.List<ScanResult> results) {
          for (ScanResult result : results) appendResult(result);
        }

        @Override public void onScanFailed(int errorCode) {
          runOnUiThread(() -> {
            if (output != null) output.append("\nSkann feilet. Android feilkode: " + errorCode);
            stopScan("Skann feilet.");
          });
        }
      };

      scanning = true;
      startButton.setEnabled(false);
      output.setText("Skanner passivt i maks 10 sekunder …\n");
      ScanSettings settings = new ScanSettings.Builder()
          .setScanMode(ScanSettings.SCAN_MODE_LOW_POWER)
          .setReportDelay(0L)
          .build();
      scanner.startScan(null, settings, callback);
      handler.postDelayed(stopTask, SCAN_WINDOW_MS);
    } catch (SecurityException e) {
      stopScan("Android nektet Bluetooth-tilgang. Kontroller tillatelsene i systeminnstillingene.");
    } catch (RuntimeException e) {
      stopScan("Kunne ikke starte BLE-skann. Kontroller Bluetooth og tillatelser, og prøv igjen.");
    }
  }

  private void appendResult(ScanResult result) {
    runOnUiThread(() -> {
      if (!scanning || result == null || output == null) return;
      String name = "ukjent";
      Set<String> uuids = new TreeSet<>();
      ScanRecord record = result.getScanRecord();
      if (record != null) {
        String advertisedName = record.getDeviceName();
        if (advertisedName != null && !advertisedName.trim().isEmpty()) {
          name = advertisedName.replaceAll("[\\r\\n\\t\\p{Cntrl}]", " ");
          if (name.length() > 40) name = name.substring(0, 40);
        }
        if (record.getServiceUuids() != null) {
          for (android.os.ParcelUuid uuid : record.getServiceUuids()) uuids.add(uuid.toString());
        }
      }

      if (!isPossibleTargetName(name)) return;

      String services = uuids.isEmpty() ? "ingen annonserte UUID-er" : uuids.toString();
      // Group only by public advertisement metadata. No Bluetooth address is read, shown or retained.
      String key = name + "|" + services;
      Observation item = observations.get(key);
      if (item == null) {
        if (observations.size() >= MAX_VISIBLE_GROUPS) {
          resultLimitReached = true;
          renderObservations();
          return;
        }
        item = new Observation(name, services, result.getRssi());
        observations.put(key, item);
      } else {
        item.update(result.getRssi());
      }
      renderObservations();
    });
  }

  private boolean isPossibleTargetName(String advertisedName) {
    String normalized = advertisedName.toLowerCase(Locale.ROOT).trim();
    return normalized.contains("smart band 10")
        || normalized.contains("mi band 10")
        || (normalized.contains("hama") && normalized.contains("5010"))
        || (normalized.contains("hama") && normalized.contains("7010"));
  }

  private void renderObservations() {
    StringBuilder text = new StringBuilder("Observerte annonsegrupper: ")
        .append(observations.size()).append("/").append(MAX_VISIBLE_GROUPS).append("\n\n");
    for (Observation item : observations.values()) {
      text.append(item.name)
          .append(" • sterkeste RSSI ").append(item.strongestRssi).append(" dBm")
          .append(" • observasjoner ").append(item.sightings)
          .append("\n").append(item.services).append("\n\n");
    }
    if (resultLimitReached) text.append("\nResultatgrense nådd; øvrige annonser er utelatt.\n");
    text.append("\nNavnematch er ikke identitetsbekreftelse. Bekreft modell i vendor-appen.\n");
    output.setText(text.toString());
  }

  private void stopScan(String message) {
    handler.removeCallbacks(stopTask);
    boolean wasScanning = scanning;
    if (wasScanning && scanner != null && callback != null) {
      try {
        // Permission may be revoked while the activity is visible; do not call stopScan without it.
        boolean stopPermissionGranted;
        if (Build.VERSION.SDK_INT >= 31) {
          stopPermissionGranted = checkSelfPermission(Manifest.permission.BLUETOOTH_SCAN)
              == PackageManager.PERMISSION_GRANTED;
        } else {
          stopPermissionGranted = checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
              == PackageManager.PERMISSION_GRANTED;
        }
        if (stopPermissionGranted) scanner.stopScan(callback);
      } catch (RuntimeException ignored) {
        // The platform may reject stopScan after permission revocation or a failed start.
      }
    }
    scanning = false;
    callback = null;
    scanner = null;
    if (startButton != null) startButton.setEnabled(true);
    if (wasScanning && output != null) output.append("\n" + message);
    else if (output != null && !message.startsWith("Skann stoppet av bruker.")) output.setText(message);
  }

  @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] results) {
    super.onRequestPermissionsResult(requestCode, permissions, results);
    if (requestCode == REQUEST_PERMISSIONS) {
      boolean granted = results.length > 0;
      for (int result : results) granted &= result == PackageManager.PERMISSION_GRANTED;
      if (granted) beginScan();
      else output.setText("Skann ikke startet: nødvendige Bluetooth-tillatelser ble avslått.");
    }
  }

  @Override protected void onPause() {
    stopScan("Skann stoppet fordi skjermen gikk i bakgrunnen.");
    super.onPause();
  }

  @Override protected void onDestroy() {
    stopScan("Skann stoppet fordi skjermen ble lukket.");
    super.onDestroy();
  }
}

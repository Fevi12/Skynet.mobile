package no.skynet.mobile;

import android.Manifest;
import android.app.Activity;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothManager;
import android.bluetooth.le.BluetoothLeScanner;
import android.bluetooth.le.ScanCallback;
import android.bluetooth.le.ScanResult;
import android.bluetooth.le.ScanRecord;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.Set;
import java.util.TreeSet;

/**
 * Foreground-only, bounded BLE advertisement metadata audit.
 * No GATT connection, pairing, writes, payload capture, address persistence or device control.
 */
public final class BluetoothAuditActivity extends Activity {
  private static final int REQUEST_PERMISSIONS = 7310;
  private static final long SCAN_WINDOW_MS = 10_000L;
  private final Handler handler = new Handler(Looper.getMainLooper());
  private BluetoothLeScanner scanner;
  private ScanCallback callback;
  private TextView output;
  private Button startButton;
  private boolean scanning = false;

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
    note.setText("Passiv annonseringskontroll i forgrunnen. Viser bare navn, tjeneste-UUID-er og signalstyrke. Ingen paring, GATT-tilkobling, skriving eller lagring.");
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
    BluetoothManager manager = (BluetoothManager) getSystemService(BLUETOOTH_SERVICE);
    BluetoothAdapter adapter = manager == null ? null : manager.getAdapter();
    if (adapter == null || !adapter.isEnabled()) {
      output.setText("Bluetooth er utilgjengelig eller slått av. Slå på Bluetooth manuelt og prøv igjen.");
      return;
    }
    try {
      scanner = adapter.getBluetoothLeScanner();
      if (scanner == null) {
        output.setText("BLE-skanner er ikke tilgjengelig på enheten.");
        return;
      }
      callback = new ScanCallback() {
        @Override public void onScanResult(int callbackType, ScanResult result) { appendResult(result); }
        @Override public void onBatchScanResults(java.util.List<ScanResult> results) {
          for (ScanResult result : results) appendResult(result);
        }
        @Override public void onScanFailed(int errorCode) {
          runOnUiThread(() -> output.append("\nSkann feilet. Android feilkode: " + errorCode));
          stopScan("Skann feilet.");
        }
      };
      scanner.startScan(callback);
      scanning = true;
      startButton.setEnabled(false);
      output.setText("Skanner passivt i maks 10 sekunder …\n");
      handler.postDelayed(stopTask, SCAN_WINDOW_MS);
    } catch (SecurityException e) {
      output.setText("Android nektet Bluetooth-tilgang. Kontroller tillatelsene i systeminnstillingene.");
    } catch (RuntimeException e) {
      output.setText("Kunne ikke starte BLE-skann: " + e.getClass().getSimpleName());
    }
  }

  private void appendResult(ScanResult result) {
    runOnUiThread(() -> {
      if (!scanning || result == null) return;
      String name = "ukjent";
      Set<String> uuids = new TreeSet<>();
      ScanRecord record = result.getScanRecord();
      if (record != null) {
        String advertisedName = record.getDeviceName();
        if (advertisedName != null && !advertisedName.trim().isEmpty()) name = advertisedName.replaceAll("[\\r\\n\\t]", " ");
        if (record.getServiceUuids() != null) {
          for (android.os.ParcelUuid uuid : record.getServiceUuids()) uuids.add(uuid.toString());
        }
      }
      String stamp = new SimpleDateFormat("HH:mm:ss", Locale.ROOT).format(new Date());
      String line = stamp + " • " + name + " • RSSI " + result.getRssi() + " dBm";
      if (!uuids.isEmpty()) line += " • UUID " + uuids;
      // Deliberately never display or persist Bluetooth MAC addresses or raw advertisement bytes.
      String current = output.getText().toString();
      if (!current.contains(line)) output.append(line + "\n");
    });
  }

  private void stopScan(String message) {
    handler.removeCallbacks(stopTask);
    if (scanning && scanner != null && callback != null) {
      try { scanner.stopScan(callback); } catch (SecurityException ignored) { }
    }
    scanning = false;
    callback = null;
    scanner = null;
    if (startButton != null) startButton.setEnabled(true);
    if (output != null) output.append("\n" + message);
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
}

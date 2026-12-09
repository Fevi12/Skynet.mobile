package no.skynet.mobile;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import androidx.activity.ComponentActivity;
import androidx.activity.result.ActivityResultLauncher;
import androidx.health.connect.client.HealthConnectClient;
import androidx.health.connect.client.PermissionController;
import androidx.health.connect.client.permission.HealthPermission;
import androidx.health.connect.client.records.ExerciseSessionRecord;
import androidx.health.connect.client.records.HeartRateRecord;
import androidx.health.connect.client.records.SleepSessionRecord;
import androidx.health.connect.client.records.StepsRecord;
import androidx.health.connect.client.request.AggregateRequest;
import androidx.health.connect.client.request.ReadRecordsRequest;
import androidx.health.connect.client.time.TimeRangeFilter;
import androidx.lifecycle.lifecycleScope;

import kotlin.Unit;
import kotlinx.coroutines.Dispatchers;
import kotlinx.coroutines.launch;
import kotlinx.coroutines.withContext;

import java.time.Instant;
import java.time.Duration;
import java.util.Set;
import java.util.HashSet;
import java.util.Locale;

public class WearableHealthActivity extends ComponentActivity {
    private static final int BG = Color.rgb(5, 12, 22);
    private static final int PANEL = Color.rgb(17, 29, 43);
    private static final Set<String> PERMISSIONS = new HashSet<String>() {{
        add(HealthPermission.getReadPermission(StepsRecord.class));
        add(HealthPermission.getReadPermission(HeartRateRecord.class));
        add(HealthPermission.getReadPermission(SleepSessionRecord.class));
        add(HealthPermission.getReadPermission(ExerciseSessionRecord.class));
    }};

    private TextView status;
    private ActivityResultLauncher<Set<String>> permissionLauncher;

    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        permissionLauncher = registerForActivityResult(
            PermissionController.createRequestPermissionResultContract(),
            granted -> {
                if (granted.containsAll(PERMISSIONS)) loadHealthSummary();
                else showStatus("Tilgang ble ikke gitt. SKYNET leser ingen helsedata uten tillatelse.");
            }
        );

        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(40, 32, 40, 48);
        content.setBackgroundColor(BG);
        TextView title = new TextView(this);
        title.setText("SKYNET • KLOKKEINTEGRASJON");
        title.setTextColor(Color.WHITE);
        title.setTextSize(22);
        content.addView(title);

        status = new TextView(this);
        status.setTextColor(Color.WHITE);
        status.setTextSize(15);
        status.setPadding(0, 28, 0, 28);
        status.setBackgroundColor(PANEL);
        content.addView(status, new LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        Button grant = new Button(this);
        grant.setText("Kontroller / gi Health Connect-tilgang");
        grant.setAllCaps(false);
        grant.setOnClickListener(v -> requestAccess());
        content.addView(grant);

        Button refresh = new Button(this);
        refresh.setText("Oppdater klokketøydata");
        refresh.setAllCaps(false);
        refresh.setOnClickListener(v -> loadHealthSummary());
        content.addView(refresh);

        ScrollView scroll = new ScrollView(this);
        scroll.addView(content);
        setContentView(scroll);

        int sdk = HealthConnectClient.getSdkStatus(this);
        if (sdk == HealthConnectClient.SDK_UNAVAILABLE) {
            showStatus("Health Connect er ikke tilgjengelig på denne enheten. Installer eller oppdater Health Connect, og prøv igjen. Ingen klokker er koblet til SKYNET ennå.");
        } else if (sdk == HealthConnectClient.SDK_UNAVAILABLE_PROVIDER_UPDATE_REQUIRED) {
            showStatus("Health Connect må oppdateres før SKYNET kan lese data.");
        } else {
            showStatus("Health Connect er tilgjengelig. Neste steg er å kontrollere dine tillatelser. Klokkene pares fortsatt i Mi Fitness og Hama FIT Move.");
            requestAccess();
        }
    }

    private void requestAccess() {
        if (HealthConnectClient.getSdkStatus(this) != HealthConnectClient.SDK_AVAILABLE) {
            showStatus("Health Connect er ikke klart. Oppdater eller installer tjenesten først.");
            return;
        }
        lifecycleScope.launch(Dispatchers.IO, (coroutineScope, continuation) -> {
            try {
                Set<String> granted = HealthConnectClient.getOrCreate(this).getPermissionController().getGrantedPermissions();
                withContext(Dispatchers.Main, (scope, cont) -> {
                    if (granted.containsAll(PERMISSIONS)) loadHealthSummary();
                    else permissionLauncher.launch(PERMISSIONS);
                    return Unit.INSTANCE;
                }, continuation);
            } catch (Exception error) {
                withContext(Dispatchers.Main, (scope, cont) -> {
                    showStatus("Kunne ikke kontrollere tillatelser: " + safeMessage(error));
                    return Unit.INSTANCE;
                }, continuation);
            }
            return Unit.INSTANCE;
        });
    }

    private void loadHealthSummary() {
        showStatus("Leser bare godkjente sammendrag fra de siste 7 dagene …");
        lifecycleScope.launch(Dispatchers.IO, (coroutineScope, continuation) -> {
            try {
                HealthConnectClient client = HealthConnectClient.getOrCreate(this);
                Set<String> granted = client.getPermissionController().getGrantedPermissions();
                if (!granted.containsAll(PERMISSIONS)) {
                    withContext(Dispatchers.Main, (scope, cont) -> {
                        showStatus("En eller flere tillatelser mangler. Trykk «Kontroller / gi Health Connect-tilgang».");
                        return Unit.INSTANCE;
                    }, continuation);
                    return Unit.INSTANCE;
                }
                Instant end = Instant.now();
                Instant start = end.minus(Duration.ofDays(7));
                TimeRangeFilter range = TimeRangeFilter.between(start, end);
                Long steps = client.aggregate(new AggregateRequest(
                    new HashSet<>(java.util.Collections.singletonList(StepsRecord.COUNT_TOTAL)), range
                )).get(StepsRecord.COUNT_TOTAL);
                int heart = client.readRecords(new ReadRecordsRequest<>(HeartRateRecord.class, range)).getRecords().size();
                int sleep = client.readRecords(new ReadRecordsRequest<>(SleepSessionRecord.class, range)).getRecords().size();
                int exercise = client.readRecords(new ReadRecordsRequest<>(ExerciseSessionRecord.class, range)).getRecords().size();
                String report = "Health Connect • siste 7 dager\n\n"
                    + "Skritt (aggregert): " + (steps == null ? 0 : steps) + "\n"
                    + "Pulsregistreringer: " + heart + "\n"
                    + "Søvnøkter: " + sleep + "\n"
                    + "Treningsøkter: " + exercise + "\n\n"
                    + "Datakilde: Health Connect. Tallene viser bare data som leverandørappene faktisk har delt og som du har godkjent. Dette bekrefter ikke direkte Bluetooth-status eller hvilken klokke som leverte hvert datapunkt.";
                withContext(Dispatchers.Main, (scope, cont) -> {
                    showStatus(report);
                    return Unit.INSTANCE;
                }, continuation);
            } catch (SecurityException denied) {
                withContext(Dispatchers.Main, (scope, cont) -> {
                    showStatus("Tilgang mangler eller ble trukket tilbake. Ingen data ble lest.");
                    return Unit.INSTANCE;
                }, continuation);
            } catch (Exception error) {
                withContext(Dispatchers.Main, (scope, cont) -> {
                    showStatus("Health Connect-lesing feilet: " + safeMessage(error));
                    return Unit.INSTANCE;
                }, continuation);
            }
            return Unit.INSTANCE;
        });
    }

    private void showStatus(String text) {
        if (status != null) status.setText(text);
    }

    private String safeMessage(Exception error) {
        String message = error.getMessage();
        return message == null ? error.getClass().getSimpleName() : message;
    }
}

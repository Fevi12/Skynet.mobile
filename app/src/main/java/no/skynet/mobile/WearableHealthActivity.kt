package no.skynet.mobile

import android.os.Bundle
import android.graphics.Color
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.activity.result.ActivityResultLauncher
import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.PermissionController
import androidx.health.connect.client.permission.HealthPermission
import androidx.health.connect.client.records.ExerciseSessionRecord
import androidx.health.connect.client.records.HeartRateRecord
import androidx.health.connect.client.records.SleepSessionRecord
import androidx.health.connect.client.records.StepsRecord
import androidx.health.connect.client.request.AggregateRequest
import androidx.health.connect.client.request.ReadRecordsRequest
import androidx.health.connect.client.time.TimeRangeFilter
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.Duration
import java.time.Instant

class WearableHealthActivity : ComponentActivity() {
    private val requiredPermissions = setOf(
        HealthPermission.getReadPermission(StepsRecord::class),
        HealthPermission.getReadPermission(HeartRateRecord::class),
        HealthPermission.getReadPermission(SleepSessionRecord::class),
        HealthPermission.getReadPermission(ExerciseSessionRecord::class)
    )

    private lateinit var permissionLauncher: ActivityResultLauncher<Set<String>>
    private lateinit var status: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(5, 12, 22)
        window.navigationBarColor = Color.rgb(5, 12, 22)

        permissionLauncher = registerForActivityResult(
            PermissionController.createRequestPermissionResultContract()
        ) { granted ->
            if (granted.containsAll(requiredPermissions)) loadHealthSummary()
            else showStatus("Tilgang ble ikke gitt. SKYNET leser ingen helsedata uten tillatelse.")
        }

        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(40, 32, 40, 48)
            setBackgroundColor(Color.rgb(5, 12, 22))
        }
        val title = TextView(this).apply {
            text = "SKYNET • KLOKKEINTEGRASJON"
            setTextColor(Color.WHITE)
            textSize = 22f
        }
        content.addView(title)

        status = TextView(this).apply {
            setTextColor(Color.WHITE)
            textSize = 15f
            setPadding(0, 28, 0, 28)
            setBackgroundColor(Color.rgb(17, 29, 43))
        }
        content.addView(status, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ))

        content.addView(Button(this).apply {
            text = "Kontroller / gi Health Connect-tilgang"
            isAllCaps = false
            setOnClickListener { requestAccess() }
        })
        content.addView(Button(this).apply {
            text = "Oppdater klokketøydata"
            isAllCaps = false
            setOnClickListener { loadHealthSummary() }
        })

        setContentView(ScrollView(this).apply { addView(content) })

        when (HealthConnectClient.getSdkStatus(this)) {
            HealthConnectClient.SDK_UNAVAILABLE ->
                showStatus("Health Connect er ikke tilgjengelig. Installer eller oppdater Health Connect. SKYNET har ikke bekreftet noen klokketøydata.")
            HealthConnectClient.SDK_UNAVAILABLE_PROVIDER_UPDATE_REQUIRED ->
                showStatus("Health Connect må oppdateres før SKYNET kan lese data.")
            else -> {
                showStatus("Health Connect er tilgjengelig. Kontroller tillatelsene for å fortsette. Klokkene pares fortsatt i Mi Fitness og Hama FIT Move.")
                requestAccess()
            }
        }
    }

    private fun requestAccess() {
        if (HealthConnectClient.getSdkStatus(this) != HealthConnectClient.SDK_AVAILABLE) {
            showStatus("Health Connect er ikke klart. Installer eller oppdater tjenesten først.")
            return
        }
        lifecycleScope.launch {
            try {
                val granted = withContext(Dispatchers.IO) {
                    HealthConnectClient.getOrCreate(this@WearableHealthActivity)
                        .permissionController.getGrantedPermissions()
                }
                if (granted.containsAll(requiredPermissions)) loadHealthSummary()
                else permissionLauncher.launch(requiredPermissions)
            } catch (error: Exception) {
                showStatus("Kunne ikke kontrollere tillatelser: ${safeMessage(error)}")
            }
        }
    }

    private fun loadHealthSummary() {
        showStatus("Leser bare godkjente sammendrag fra de siste 7 dagene …")
        lifecycleScope.launch {
            try {
                val report = withContext(Dispatchers.IO) {
                    val client = HealthConnectClient.getOrCreate(this@WearableHealthActivity)
                    val granted = client.permissionController.getGrantedPermissions()
                    if (!granted.containsAll(requiredPermissions)) {
                        return@withContext "En eller flere tillatelser mangler. Trykk «Kontroller / gi Health Connect-tilgang»."
                    }
                    val end = Instant.now()
                    val start = end.minus(Duration.ofDays(7))
                    val range = TimeRangeFilter.between(start, end)
                    val aggregate = client.aggregate(
                        AggregateRequest(
                            metrics = setOf(StepsRecord.COUNT_TOTAL),
                            timeRangeFilter = range
                        )
                    )
                    val steps = aggregate[StepsRecord.COUNT_TOTAL] ?: 0L
                    val heart = client.readRecords(
                        ReadRecordsRequest(
                            recordType = HeartRateRecord::class,
                            timeRangeFilter = range
                        )
                    ).records.size
                    val sleep = client.readRecords(
                        ReadRecordsRequest(
                            recordType = SleepSessionRecord::class,
                            timeRangeFilter = range
                        )
                    ).records.size
                    val exercise = client.readRecords(
                        ReadRecordsRequest(
                            recordType = ExerciseSessionRecord::class,
                            timeRangeFilter = range
                        )
                    ).records.size

                    "Health Connect • siste 7 dager\n\n" +
                        "Skritt (aggregert): $steps\n" +
                        "Pulsregistreringer: $heart\n" +
                        "Søvnøkter: $sleep\n" +
                        "Treningsøkter: $exercise\n\n" +
                        "Datakilde: Health Connect. Bare data som leverandørappene faktisk har delt og som du har godkjent, vises. Dette bekrefter ikke direkte Bluetooth-status eller hvilken klokke som leverte hvert datapunkt."
                }
                showStatus(report)
            } catch (_: SecurityException) {
                showStatus("Tilgang mangler eller ble trukket tilbake. Ingen data ble lest.")
            } catch (error: Exception) {
                showStatus("Health Connect-lesing feilet: ${safeMessage(error)}")
            }
        }
    }

    private fun showStatus(message: String) {
        if (::status.isInitialized) status.text = message
    }

    private fun safeMessage(error: Exception): String =
        error.message ?: error.javaClass.simpleName
}

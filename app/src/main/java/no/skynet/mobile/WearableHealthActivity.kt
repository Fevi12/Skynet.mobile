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
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.Duration
import java.time.Instant

class WearableHealthActivity : ComponentActivity() {
    private val stepsPermission = HealthPermission.getReadPermission(StepsRecord::class)
    private val heartPermission = HealthPermission.getReadPermission(HeartRateRecord::class)
    private val sleepPermission = HealthPermission.getReadPermission(SleepSessionRecord::class)
    private val exercisePermission = HealthPermission.getReadPermission(ExerciseSessionRecord::class)
    private val requestedPermissions by lazy {
        setOf(stepsPermission, heartPermission, sleepPermission, exercisePermission)
    }

    private lateinit var permissionLauncher: ActivityResultLauncher<Set<String>>
    private lateinit var status: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(5, 12, 22)
        window.navigationBarColor = Color.rgb(5, 12, 22)

        permissionLauncher = registerForActivityResult(
            PermissionController.createRequestPermissionResultContract()
        ) { granted ->
            if (granted.any { it in requestedPermissions }) loadHealthSummary()
            else showStatus("Ingen helsetilgang ble gitt. SKYNET leser ingen helsedata.")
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
            text = "Oppdater klokkedata"
            isAllCaps = false
            setOnClickListener { loadHealthSummary() }
        })

        setContentView(ScrollView(this).apply { addView(content) })

        when (HealthConnectClient.getSdkStatus(this)) {
            HealthConnectClient.SDK_UNAVAILABLE ->
                showStatus("Health Connect er ikke tilgjengelig. Installer eller oppdater Health Connect. SKYNET har ikke bekreftet noen klokketøydata.")
            HealthConnectClient.SDK_UNAVAILABLE_PROVIDER_UPDATE_REQUIRED ->
                showStatus("Health Connect må oppdateres før SKYNET kan lese data.")
            else ->
                showStatus("Health Connect er tilgjengelig. Trykk på tilgangsknappen for å velge datatyper. Klokkene pares fortsatt i Mi Fitness og Hama FIT Move.")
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
                if (granted.containsAll(requestedPermissions)) loadHealthSummary()
                else permissionLauncher.launch(requestedPermissions)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                showStatus("Kunne ikke kontrollere tillatelser: ${safeMessage(error)}")
            }
        }
    }

    private fun loadHealthSummary() {
        showStatus("Kontrollerer tillatelser og leser bare godkjente datatyper …")
        lifecycleScope.launch {
            try {
                val report = withContext(Dispatchers.IO) {
                    val client = HealthConnectClient.getOrCreate(this@WearableHealthActivity)
                    val granted = client.permissionController.getGrantedPermissions()
                    val hasAnyPermission = requestedPermissions.any { it in granted }
                    if (!hasAnyPermission) {
                        return@withContext "Ingen av datatypene er godkjent. Trykk på tilgangsknappen for å velge."
                    }

                    val end = Instant.now()
                    val start = end.minus(Duration.ofDays(7))
                    val range = TimeRangeFilter.between(start, end)
                    val lines = mutableListOf("Health Connect • siste 7 dager", "")

                    if (stepsPermission in granted) {
                        val aggregate = client.aggregate(
                            AggregateRequest(
                                metrics = setOf(StepsRecord.COUNT_TOTAL),
                                timeRangeFilter = range
                            )
                        )
                        val steps = aggregate[StepsRecord.COUNT_TOTAL] ?: 0L
                        lines.add("Skritt (aggregert): $steps")
                    } else {
                        lines.add("Skritt: ikke godkjent")
                    }

                    if (heartPermission in granted) {
                        val heart = client.readRecords(
                            ReadRecordsRequest(
                                recordType = HeartRateRecord::class,
                                timeRangeFilter = range
                            )
                        ).records.size
                        lines.add("Pulsregistreringer på første resultatside: $heart")
                    } else {
                        lines.add("Puls: ikke godkjent")
                    }

                    if (sleepPermission in granted) {
                        val sleep = client.readRecords(
                            ReadRecordsRequest(
                                recordType = SleepSessionRecord::class,
                                timeRangeFilter = range
                            )
                        ).records.size
                        lines.add("Søvnøkter på første resultatside: $sleep")
                    } else {
                        lines.add("Søvn: ikke godkjent")
                    }

                    if (exercisePermission in granted) {
                        val exercise = client.readRecords(
                            ReadRecordsRequest(
                                recordType = ExerciseSessionRecord::class,
                                timeRangeFilter = range
                            )
                        ).records.size
                        lines.add("Treningsøkter på første resultatside: $exercise")
                    } else {
                        lines.add("Trening: ikke godkjent")
                    }

                    lines.add("")
                    lines.add("Datakilde: Health Connect. Bare individuelt godkjente datatyper leses. Registreringstallene viser første resultatside, ikke nødvendigvis alle registreringer.")
                    lines.add("Dette bekrefter ikke direkte Bluetooth-status eller hvilken klokke som leverte hvert datapunkt.")
                    lines.joinToString("\n")
                }
                showStatus(report)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: SecurityException) {
                showStatus("Tilgang mangler eller ble trukket tilbake. Ingen videre data ble lest.")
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

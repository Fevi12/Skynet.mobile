package no.skynet.mobile;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.ScrollView;
import android.widget.TextView;

/**
 * Privacy rationale shown from the Health Connect permissions UI.
 * This activity describes the exact read-only scope currently implemented.
 */
public final class PermissionsRationaleActivity extends Activity {
  @Override protected void onCreate(Bundle state) {
    super.onCreate(state);
    getWindow().setStatusBarColor(Color.rgb(5, 12, 22));
    getWindow().setNavigationBarColor(Color.rgb(5, 12, 22));

    TextView message = new TextView(this);
    message.setTextColor(Color.WHITE);
    message.setTextSize(16);
    message.setGravity(Gravity.START);
    message.setPadding(48, 48, 48, 48);
    message.setText(
        "SKYNET Health Connect – personvern\n\n"
        + "SKYNET ber bare om lesetilgang til skritt, puls, søvnøkter og treningsøkter. "
        + "Du velger selv hvilke datatyper du vil tillate, og kan trekke tilbake tilgang i Health Connect når som helst.\n\n"
        + "Når du bruker klokkehelse-skjermen, leser SKYNET bare datatypene som fortsatt er godkjent. "
        + "Skritt vises som en aggregert sum for de siste sju dagene. Puls-, søvn- og treningsdata vises som antall "
        + "registreringer på første resultatside. Dette er ikke nødvendigvis fullstendige totaler.\n\n"
        + "Helseopplysninger skrives ikke til Health Connect av denne funksjonen. De sendes ikke til SKYNET-servere "
        + "eller andre enheter av denne adapteren. SKYNET bruker ikke disse opplysningene til annonsering. "
        + "Health Connect oppgir ikke nødvendigvis hvilken klokke som leverte hver registrering.\n\n"
        + "Bluetooth-skanneren er en separat, manuelt startet og tidsbegrenset funksjon. Den viser bare offentlig "
        + "annonserte navn og tjeneste-ID-er for mulige enhetsnavn. Den kobler ikke til, parer ikke, leser ikke "
        + "klokkesensorer og lagrer ikke Bluetooth-adresser.\n\n"
        + "Du kan bruke SKYNET uten å gi helsetilgang. Hvis du avslår eller trekker tilbake en tillatelse, "
        + "blir den aktuelle datatypen ikke lest. Kontakt prosjektets vedlikeholder via prosjektets GitHub-side "
        + "for spørsmål om denne funksjonen."
    );
    ScrollView scroll = new ScrollView(this);
    scroll.addView(message);
    setContentView(scroll);
  }
}

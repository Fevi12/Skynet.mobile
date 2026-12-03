package no.skynet.mobile;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.speech.SpeechRecognizer;
import android.os.Build;

/**
 * Transparent runtime self-report for the Android application.
 *
 * This reports declared software capabilities and Android service
 * availability. It does not claim subjective consciousness or hidden access.
 */
public final class SkynetSelfModel {
    // Runtime facts only; module gaps are stated explicitly.
    private SkynetSelfModel() {}

    public static String report(Context context) {
        Context app = context.getApplicationContext();
        String version = "ukjent";
        try {
            PackageInfo info = app.getPackageManager()
                .getPackageInfo(app.getPackageName(), 0);
            if (info.versionName != null) version = info.versionName;
        } catch (Exception ignored) {}

        boolean speechAvailable;
        try {
            speechAvailable = SpeechRecognizer.isRecognitionAvailable(app);
        } catch (Exception ignored) {
            speechAvailable = false;
        }

        return "SKYNET FUNKSJONELL SELVMODELL\n" +
            "Programvareversjon: " + version + "\n" +
            "Android SDK: " + Build.VERSION.SDK_INT + "\n" +
            "Stemmeinngang: " + (speechAvailable ? "systemtjeneste tilgjengelig" : "ikke tilgjengelig") + "\n" +
            "God's Eye: lokal nettverks- og lagringsstatus\n" +
            "HIVE på Android: separat lokal app-database; ikke koblet til Termux\n" +
            "PDF/lyd: lokal Termux-modul; lydtranskripsjon er ikke aktivert\n\n" +
            "BEGRENSNINGER\n" +
            "Ingen påstand om subjektiv bevissthet, følelser eller egen vilje.\n" +
            "Ingen skjult tilgang til filer, kamera eller mikrofon.\n" +
            "Mikrofon brukes bare ved en uttrykkelig stemmehandling.";
    }
}

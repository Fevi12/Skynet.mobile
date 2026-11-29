package no.skynet.mobile;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.speech.RecognizerIntent;

import java.util.Locale;

/**
 * Explicit, user-triggered entry points to Android's configured assistant
 * and speech recognizer. This class does not implement a hotword listener.
 */
public final class GoogleAssistantBridge {
    private GoogleAssistantBridge() {}

    public static boolean openSystemAssistant(Context context) {
        Intent intent = new Intent("android.intent.action.ASSIST");
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        try {
            context.startActivity(intent);
            return true;
        } catch (ActivityNotFoundException | SecurityException e) {
            return false;
        }
    }

    public static boolean startSpeechRecognition(Activity activity, int requestCode) {
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(
            RecognizerIntent.EXTRA_LANGUAGE_MODEL,
            RecognizerIntent.LANGUAGE_MODEL_FREE_FORM
        );
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "nb-NO");
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Snakk til SKYNET");
        intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3);
        try {
            activity.startActivityForResult(intent, requestCode);
            return true;
        } catch (ActivityNotFoundException | SecurityException e) {
            return false;
        }
    }

    public static String languageTag() {
        return Locale.forLanguageTag("nb-NO").toLanguageTag();
    }
}

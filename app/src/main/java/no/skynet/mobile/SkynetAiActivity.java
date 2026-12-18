package no.skynet.mobile;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.RecognizerIntent;
import android.speech.tts.TextToSpeech;
import android.util.Base64;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.Key;
import java.security.KeyStore;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;

/**
 * User-configured online SKYNET chat.
 * API keys are encrypted with an Android Keystore AES/GCM key and are never
 * written to source control or plain-text preferences.
 */
public final class SkynetAiActivity extends Activity {
    private static final String PREFS = "skynet_ai_secure";
    private static final String KEY_ALIAS = "skynet_gemini_key_v1";
    private static final String KEY_CIPHER = "gemini_key_ciphertext";
    private static final String KEY_IV = "gemini_key_iv";
    private static final int SPEECH_REQUEST = 4201;
    private static final String MODEL = "gemini-3.8-flash";

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final Handler main = new Handler(Looper.getMainLooper());
    private final JSONArray history = new JSONArray();
    private final List<String> transcript = new ArrayList<>();

    private LinearLayout messages;
    private ScrollView scroll;
    private EditText prompt;
    private EditText keyInput;
    private TextView status;
    private Button send;
    private TextToSpeech tts;
    private boolean ttsReady;

    private int dp(int n) {
        return (int) (n * getResources().getDisplayMetrics().density + 0.5f);
    }

    private TextView label(String value, int size) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextColor(Color.WHITE);
        view.setTextSize(size);
        view.setPadding(dp(8), dp(8), dp(8), dp(8));
        return view;
    }

    private Button button(String value, Runnable action) {
        Button view = new Button(this);
        view.setText(value);
        view.setAllCaps(false);
        view.setOnClickListener(v -> action.run());
        return view;
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(5, 12, 22));
        getWindow().setNavigationBarColor(Color.rgb(5, 12, 22));
        buildUi();
        tts = new TextToSpeech(this, result -> {
            if (result == TextToSpeech.SUCCESS) {
                int language = tts.setLanguage(new Locale("nb", "NO"));
                ttsReady = language != TextToSpeech.LANG_MISSING_DATA
                        && language != TextToSpeech.LANG_NOT_SUPPORTED;
            }
        });
        status.setText(hasSavedKey()
                ? "Nøkkel lagret kryptert på enheten. Klar til å koble til Gemini."
                : "Ikke tilkoblet. Legg inn din egen Gemini API-nøkkel.");
    }

    private void buildUi() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(14), dp(10), dp(14), dp(12));
        root.setBackgroundColor(Color.rgb(5, 12, 22));
        root.addView(label("SKYNET • ONLINE AI", 23));
        root.addView(label("Gemini 3.8 Flash · HTTPS · brukerens egen API-nøkkel", 12));

        LinearLayout keyRow = new LinearLayout(this);
        keyRow.setOrientation(LinearLayout.VERTICAL);
        keyInput = new EditText(this);
        keyInput.setSingleLine(true);
        keyInput.setTextColor(Color.WHITE);
        keyInput.setHintTextColor(Color.LTGRAY);
        keyInput.setHint("Lim inn Gemini API-nøkkel");
        keyInput.setInputType(0x00000081);
        keyRow.addView(keyInput, new LinearLayout.LayoutParams(-1, dp(52)));
        LinearLayout keyButtons = new LinearLayout(this);
        keyButtons.addView(button("Lagre nøkkel sikkert", this::saveKey),
                new LinearLayout.LayoutParams(0, -2, 1));
        keyButtons.addView(button("Fjern nøkkel", this::clearKey),
                new LinearLayout.LayoutParams(0, -2, 1));
        keyRow.addView(keyButtons);
        root.addView(keyRow);

        status = label("Starter …", 12);
        root.addView(status);

        scroll = new ScrollView(this);
        messages = new LinearLayout(this);
        messages.setOrientation(LinearLayout.VERTICAL);
        messages.addView(label("Hei! SKYNET er klar. Koble til Gemini med din egen API-nøkkel for avanserte AI-svar.", 15));
        scroll.addView(messages);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));

        prompt = new EditText(this);
        prompt.setTextColor(Color.WHITE);
        prompt.setHintTextColor(Color.LTGRAY);
        prompt.setHint("Skriv til SKYNET …");
        prompt.setMinLines(2);
        prompt.setMaxLines(5);
        root.addView(prompt, new LinearLayout.LayoutParams(-1, -2));

        LinearLayout actions = new LinearLayout(this);
        send = button("Send", this::sendMessage);
        actions.addView(send, new LinearLayout.LayoutParams(0, -2, 1));
        actions.addView(button("🎙 Snakk", this::listen),
                new LinearLayout.LayoutParams(0, -2, 1));
        actions.addView(button("🔊 Les opp", this::speakLast),
                new LinearLayout.LayoutParams(0, -2, 1));
        root.addView(actions);
        root.addView(button("Tilbake til SKYNET", this::finish));
        setContentView(root);
    }

    private boolean hasSavedKey() {
        return getPreferences(MODE_PRIVATE).contains(KEY_CIPHER);
    }

    private void saveKey() {
        String value = keyInput.getText().toString().trim();
        if (value.length() < 20) {
            status.setText("API-nøkkelen ser for kort ut. Kontroller at hele nøkkelen er limt inn.");
            return;
        }
        try {
            SecretKey key = getOrCreateSecretKey();
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(Cipher.ENCRYPT_MODE, key);
            byte[] encrypted = cipher.doFinal(value.getBytes(StandardCharsets.UTF_8));
            getPreferences(MODE_PRIVATE).edit()
                    .putString(KEY_CIPHER, Base64.encodeToString(encrypted, Base64.NO_WRAP))
                    .putString(KEY_IV, Base64.encodeToString(cipher.getIV(), Base64.NO_WRAP))
                    .apply();
            keyInput.setText("");
            status.setText("API-nøkkelen er kryptert og lagret i Android Keystore-beskyttet lokal lagring.");
        } catch (Exception error) {
            status.setText("Kunne ikke lagre nøkkelen sikkert: " + error.getClass().getSimpleName());
        }
    }

    private void clearKey() {
        getPreferences(MODE_PRIVATE).edit().remove(KEY_CIPHER).remove(KEY_IV).apply();
        keyInput.setText("");
        status.setText("Lagret API-nøkkel fjernet fra appens lokale lagring.");
    }

    private SecretKey getOrCreateSecretKey() throws Exception {
        KeyStore store = KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        Key existing = store.getKey(KEY_ALIAS, null);
        if (existing instanceof SecretKey) return (SecretKey) existing;

        KeyGenerator generator = KeyGenerator.getInstance(
                KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        generator.init(new KeyGenParameterSpec.Builder(KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true)
                .build());
        return generator.generateKey();
    }

    private String readKey() throws Exception {
        android.content.SharedPreferences prefs = getPreferences(MODE_PRIVATE);
        String encryptedText = prefs.getString(KEY_CIPHER, null);
        String ivText = prefs.getString(KEY_IV, null);
        if (encryptedText == null || ivText == null) return null;
        SecretKey key = getOrCreateSecretKey();
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, key,
                new GCMParameterSpec(128, Base64.decode(ivText, Base64.NO_WRAP)));
        byte[] plain = cipher.doFinal(Base64.decode(encryptedText, Base64.NO_WRAP));
        return new String(plain, StandardCharsets.UTF_8);
    }

    private void sendMessage() {
        String question = prompt.getText().toString().trim();
        if (question.isEmpty()) return;
        if (question.length() > 8000) {
            status.setText("Meldingen er for lang. Maksimum er 8 000 tegn.");
            return;
        }
        final String apiKey;
        try {
            apiKey = readKey();
        } catch (Exception error) {
            status.setText("Kunne ikke lese den krypterte nøkkelen. Fjern og lagre nøkkelen på nytt.");
            return;
        }
        if (apiKey == null || apiKey.isEmpty()) {
            status.setText("Koble til Gemini først ved å lagre din egen API-nøkkel.");
            return;
        }

        prompt.setText("");
        appendMessage("DU", question);
        try {
            JSONObject item = new JSONObject();
            item.put("role", "user");
            item.put("parts", new JSONArray().put(new JSONObject().put("text", question)));
            history.put(item);
            while (history.length() > 16) history.remove(0);
        } catch (Exception ignored) { }

        send.setEnabled(false);
        send.setText("Venter …");
        status.setText("Sender forespørsel sikkert over HTTPS …");
        worker.execute(() -> {
            try {
                String answer = callGemini(apiKey, history);
                main.post(() -> {
                    appendMessage("SKYNET", answer);
                    try {
                        history.put(new JSONObject().put("role", "model")
                                .put("parts", new JSONArray().put(new JSONObject().put("text", answer))));
                        while (history.length() > 16) history.remove(0);
                    } catch (Exception ignored) { }
                    status.setText("Svar mottatt fra Gemini · " + MODEL);
                    send.setEnabled(true);
                    send.setText("Send");
                });
            } catch (Exception error) {
                main.post(() -> {
                    appendMessage("SKYNET", "Tilkoblingsfeil: " + safeError(error));
                    status.setText("Forespørselen feilet. Kontroller nett, API-nøkkel og kvote.");
                    send.setEnabled(true);
                    send.setText("Send");
                });
            }
        });
    }

    private String callGemini(String apiKey, JSONArray contents) throws Exception {
        URL url = new URL("https://generativelanguage.googleapis.com/v1beta/models/"
                + MODEL + ":generateContent");
        HttpURLConnection connection = (HttpURLConnection) url.openConnection();
        connection.setRequestMethod("POST");
        connection.setConnectTimeout(15000);
        connection.setReadTimeout(60000);
        connection.setDoOutput(true);
        connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
        connection.setRequestProperty("x-goog-api-key", apiKey);
        connection.setRequestProperty("Accept", "application/json");

        JSONObject body = new JSONObject();
        body.put("systemInstruction", new JSONObject().put("parts",
                new JSONArray().put(new JSONObject().put("text",
                        "Du er SKYNET, en hjelpsom og presis norsk AI-assistent. Skill fakta fra antakelser. Vær tydelig om usikkerhet. Ikke påstå at du har tilgang til telefonen eller andre systemer uten et faktisk tilkoblet verktøy. Ikke påstå subjektiv bevissthet."))));
        body.put("contents", contents);
        body.put("generationConfig", new JSONObject().put("maxOutputTokens", 1800));

        try (OutputStream output = connection.getOutputStream()) {
            output.write(body.toString().getBytes(StandardCharsets.UTF_8));
        }

        int code = connection.getResponseCode();
        InputStream stream = code >= 200 && code < 300
                ? connection.getInputStream() : connection.getErrorStream();
        StringBuilder response = new StringBuilder();
        try {
            if (stream != null) {
                try (BufferedReader reader = new BufferedReader(
                        new InputStreamReader(stream, StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = reader.readLine()) != null) {
                        response.append(line);
                        if (response.length() > 1_000_000) {
                            throw new IllegalStateException("Gemini-svaret overskrider størrelsesgrensen på 1 MB.");
                        }
                    }
                }
            }
        } finally {
            connection.disconnect();
        }

        JSONObject parsed = new JSONObject(response.toString());
        if (code < 200 || code >= 300) {
            JSONObject error = parsed.optJSONObject("error");
            String message = error == null ? "HTTP " + code : error.optString("message", "HTTP " + code);
            throw new IllegalStateException("Gemini svarte HTTP " + code + ": " + message);
        }
        JSONArray candidates = parsed.optJSONArray("candidates");
        if (candidates == null || candidates.length() == 0)
            throw new IllegalStateException("Gemini returnerte ikke et svar.");
        JSONObject content = candidates.getJSONObject(0).optJSONObject("content");
        JSONArray parts = content == null ? null : content.optJSONArray("parts");
        if (parts == null) throw new IllegalStateException("Gemini-svaret mangler tekstinnhold.");
        StringBuilder answer = new StringBuilder();
        for (int i = 0; i < parts.length(); i++) {
            String text = parts.getJSONObject(i).optString("text", "");
            if (!text.isEmpty()) {
                if (answer.length() > 0) answer.append("\n");
                answer.append(text);
            }
        }
        if (answer.length() == 0) throw new IllegalStateException("Gemini returnerte et tomt svar.");
        return answer.toString();
    }

    private String safeError(Exception error) {
        String message = error.getMessage();
        if (message == null || message.trim().isEmpty()) return error.getClass().getSimpleName();
        // Never display or log the API key.
        return message.replaceAll("(?i)(key=)[^&\\s]+", "$1[redacted]");
    }

    private void appendMessage(String speaker, String text) {
        TextView view = label(speaker + "\n" + text, 14);
        view.setBackgroundColor(speaker.equals("DU")
                ? Color.rgb(18, 67, 42) : Color.rgb(17, 29, 43));
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.setMargins(0, dp(5), 0, dp(5));
        messages.addView(view, params);
        scroll.post(() -> scroll.fullScroll(View.FOCUS_DOWN));
        transcript.add(text);
    }

    private void listen() {
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "nb-NO");
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Snakk til SKYNET");
        try {
            startActivityForResult(intent, SPEECH_REQUEST);
        } catch (Exception error) {
            status.setText("Ingen kompatibel talegjenkjenner er tilgjengelig.");
        }
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request == SPEECH_REQUEST && result == RESULT_OK && data != null) {
            ArrayList<String> matches = data.getStringArrayListExtra(
                    RecognizerIntent.EXTRA_RESULTS);
            if (matches != null && !matches.isEmpty()) {
                prompt.setText(matches.get(0));
                prompt.setSelection(prompt.length());
            }
        }
    }

    private void speakLast() {
        if (transcript.isEmpty()) {
            status.setText("Det finnes ingen melding å lese opp ennå.");
        } else if (ttsReady) {
            tts.speak(transcript.get(transcript.size() - 1),
                    TextToSpeech.QUEUE_FLUSH, null, "skynet-answer");
        } else {
            status.setText("Norsk taleopplesing er ikke tilgjengelig på enheten.");
        }
    }

    @Override protected void onDestroy() {
        worker.shutdownNow();
        if (tts != null) {
            tts.stop();
            tts.shutdown();
        }
        super.onDestroy();
    }
}

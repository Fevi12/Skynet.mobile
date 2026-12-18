package no.skynet.mobile;

import android.app.Activity;
import android.content.Intent;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import android.net.Uri;
import android.os.Bundle;
import android.provider.OpenableColumns;
import android.widget.*;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;
import java.net.HttpURLConnection;
import java.net.URL;
import java.io.OutputStream;
import org.json.JSONArray;
import org.json.JSONObject;
import com.tom_roush.pdfbox.android.PDFBoxResourceLoader;
import com.tom_roush.pdfbox.pdmodel.PDDocument;
import com.tom_roush.pdfbox.text.PDFTextStripper;

/** User-selected, bounded PDF/text import and source-aware local search.
 * Data stays in this app's private SQLite database; it is not shared with Termux HIVE.
 */
public final class HiveActivity extends Activity {
    private static final int PICK_FILES = 7301;
    private static final int MAX_FILES = 50;
    private static final int MAX_BYTES = 40 * 1024 * 1024;
    private static final int MAX_PDF_PAGES = 2500;
    private Store store;
    private TextView status, results;
    private EditText query, serverUrl, serverToken;
    private CheckBox providerConsent, hiveContextConsent;

    private int dp(int value) {
        return (int)(value * getResources().getDisplayMetrics().density + .5f);
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        PDFBoxResourceLoader.init(getApplicationContext());
        store = new Store();
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(12), dp(16), dp(20));
        root.setBackgroundColor(0xff050c16);

        TextView title = new TextView(this);
        title.setText(R.string.hive_title);
        title.setTextColor(0xffffffff);
        title.setTextSize(23);
        root.addView(title);

        TextView note = new TextView(this);
        note.setText(R.string.hive_note);
        note.setTextColor(0xffb8c9dc);
        note.setPadding(0, dp(8), 0, dp(12));
        root.addView(note);

        TextView serverLabel = new TextView(this);
        serverLabel.setText(R.string.hive_server_label);
        serverLabel.setTextColor(0xff80d5ff);
        serverLabel.setTextSize(15);
        serverLabel.setPadding(0, dp(8), 0, dp(4));
        root.addView(serverLabel);

        serverUrl = new EditText(this);
        serverUrl.setSingleLine(true);
        serverUrl.setText(R.string.hive_server_url);
        serverUrl.setHint(R.string.hive_server_url_hint);
        serverUrl.setTextColor(0xffffffff);
        serverUrl.setHintTextColor(0xff9aabba);
        root.addView(serverUrl, new LinearLayout.LayoutParams(-1, dp(50)));

        serverToken = new EditText(this);
        serverToken.setSingleLine(true);
        serverToken.setInputType(android.text.InputType.TYPE_CLASS_TEXT |
            android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD);
        serverToken.setHint(R.string.hive_server_token_hint);
        serverToken.setTextColor(0xffffffff);
        serverToken.setHintTextColor(0xff9aabba);
        root.addView(serverToken, new LinearLayout.LayoutParams(-1, dp(50)));

        Button serverAsk = new Button(this);
        serverAsk.setText(R.string.hive_server_ask);
        serverAsk.setOnClickListener(v -> askServer());
        root.addView(serverAsk);

        providerConsent = new CheckBox(this);
        providerConsent.setText("Jeg samtykker til å sende spørsmålet til Gemini og OpenAI");
        providerConsent.setTextColor(0xffffcc80);
        providerConsent.setChecked(false);
        root.addView(providerConsent);

        hiveContextConsent = new CheckBox(this);
        hiveContextConsent.setText("Del også relevante private HIVE-utdrag med begge modellene");
        hiveContextConsent.setTextColor(0xffffcc80);
        hiveContextConsent.setChecked(false);
        root.addView(hiveContextConsent);

        Button compareModels = new Button(this);
        compareModels.setText("Sammenlign Gemini + OpenAI");
        compareModels.setOnClickListener(v -> compareWithModels());
        root.addView(compareModels);

        TextView localLabel = new TextView(this);
        localLabel.setText(R.string.hive_local_label);
        localLabel.setTextColor(0xff80d5ff);
        localLabel.setTextSize(15);
        localLabel.setPadding(0, dp(12), 0, dp(4));
        root.addView(localLabel);

        Button pick = new Button(this);
        pick.setText(R.string.hive_import_button);
        pick.setOnClickListener(v -> chooseFiles());
        root.addView(pick);

        query = new EditText(this);
        query.setSingleLine(true);
        query.setHint(R.string.hive_search_hint);
        query.setTextColor(0xffffffff);
        query.setHintTextColor(0xff9aabba);
        root.addView(query, new LinearLayout.LayoutParams(-1, dp(52)));

        Button search = new Button(this);
        search.setText(R.string.hive_search_button);
        search.setOnClickListener(v -> search());
        root.addView(search);

        status = new TextView(this);
        status.setTextColor(0xff80d5ff);
        status.setPadding(0, dp(12), 0, dp(8));
        root.addView(status);

        results = new TextView(this);
        results.setTextColor(0xffffffff);
        results.setTextSize(14);
        results.setTextIsSelectable(true);
        results.setPadding(dp(10), dp(10), dp(10), dp(10));
        results.setBackgroundColor(0xff111d2b);
        root.addView(results);

        Button back = new Button(this);
        back.setText(R.string.hive_back);
        back.setOnClickListener(v -> finish());
        root.addView(back);

        ScrollView scroll = new ScrollView(this);
        scroll.addView(root);
        setContentView(scroll);
        refreshCount();
    }

    private void askServer() {
        String endpoint = serverUrl.getText().toString().trim();
        while (endpoint.endsWith("/")) endpoint = endpoint.substring(0, endpoint.length() - 1);
        final String base = endpoint;
        final String token = serverToken.getText().toString().trim();
        final String question = query.getText().toString().trim();
        if (question.isEmpty()) {
            results.setText(R.string.hive_question_required);
            return;
        }
        if (token.isEmpty()) {
            results.setText(R.string.hive_token_required);
            return;
        }
        if (!"http://localhost:8766".equals(base) && !base.startsWith("https://")) {
            results.setText(R.string.hive_url_invalid);
            return;
        }
        status.setText(R.string.hive_connecting);
        new Thread(() -> {
            HttpURLConnection connection = null;
            try {
                connection = (HttpURLConnection) new URL(base + "/api/ask").openConnection();
                connection.setRequestMethod("POST");
                connection.setConnectTimeout(10000);
                connection.setReadTimeout(25000);
                connection.setDoOutput(true);
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                connection.setRequestProperty("Authorization", "Bearer " + token);
                JSONObject payload = new JSONObject();
                payload.put("question", question);
                byte[] body = payload.toString().getBytes(StandardCharsets.UTF_8);
                connection.setFixedLengthStreamingMode(body.length);
                try (OutputStream output = connection.getOutputStream()) {
                    output.write(body);
                    output.flush();
                }
                int code = connection.getResponseCode();
                InputStream stream = code < 400 ? connection.getInputStream() : connection.getErrorStream();
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                if (stream != null) {
                    try (InputStream input = stream) {
                        byte[] buffer = new byte[4096];
                        int read;
                        while ((read = input.read(buffer)) != -1) {
                            if (bytes.size() + read > 2 * 1024 * 1024) {
                                throw new java.io.IOException("HIVE-svaret overskred størrelsesgrensen.");
                            }
                            bytes.write(buffer, 0, read);
                        }
                    }
                }
                JSONObject response = new JSONObject(bytes.toString("UTF-8"));
                if (code < 200 || code >= 300) {
                    throw new java.io.IOException(response.optString("error", "HTTP " + code));
                }
                StringBuilder answer = new StringBuilder(response.optString("answer", "Ingen svartekst."));
                JSONArray evidence = response.optJSONArray("evidence");
                if (evidence != null) {
                    for (int i = 0; i < evidence.length(); i++) {
                        JSONObject item = evidence.optJSONObject(i);
                        if (item == null) continue;
                        JSONObject metadata = item.optJSONObject("metadata");
                        int page = metadata == null ? -1 : metadata.optInt("page", -1);
                        answer.append("\n\n[").append(item.optString("title", "Ukjent dokument"));
                        if (page > 0) answer.append(" · side ").append(page);
                        answer.append(" · linje ").append(item.optInt("line", -1)).append("]\n");
                        answer.append(item.optString("excerpt", ""));
                    }
                }
                final String rendered = answer.toString();
                runOnUiThread(() -> {
                    results.setText(rendered);
                    status.setText(R.string.hive_server_answer_status);
                });
            } catch (Exception error) {
                final String message = error.getMessage() == null ? "Tilkoblingen mislyktes." : error.getMessage();
                runOnUiThread(() -> {
                    results.setText(getString(R.string.hive_server_fetch_failed, message));
                    status.setText(R.string.hive_server_check_status);
                });
            } finally {
                if (connection != null) connection.disconnect();
            }
        }, "skynet-hive-client").start();
    }

    private void compareWithModels() {
        String endpoint = serverUrl.getText().toString().trim();
        while (endpoint.endsWith("/")) endpoint = endpoint.substring(0, endpoint.length() - 1);
        final String base = endpoint;
        final String token = serverToken.getText().toString().trim();
        final String question = query.getText().toString().trim();
        final boolean shareHive = hiveContextConsent != null && hiveContextConsent.isChecked();
        if (providerConsent == null || !providerConsent.isChecked()) {
            results.setText("Samtykke mangler. Kryss av for å sende spørsmålet til begge eksterne AI-leverandørene.");
            return;
        }
        if (question.isEmpty() || question.length() > 6000) {
            results.setText("Spørsmålet må inneholde 1–6000 tegn.");
            return;
        }
        if (token.isEmpty()) {
            results.setText(R.string.hive_token_required);
            return;
        }
        if (!"http://localhost:8766".equals(base) && !base.startsWith("https://")) {
            results.setText(R.string.hive_url_invalid);
            return;
        }
        // Consent is one-shot: the next request requires fresh user confirmation.
        providerConsent.setChecked(false);
        if (hiveContextConsent != null) hiveContextConsent.setChecked(false);
        status.setText("Sender forespørsel med uttrykkelig samtykke …");
        new Thread(() -> {
            HttpURLConnection connection = null;
            try {
                connection = (HttpURLConnection) new URL(base + "/api/ai/compare").openConnection();
                connection.setRequestMethod("POST");
                connection.setConnectTimeout(10000);
                connection.setReadTimeout(65000);
                connection.setDoOutput(true);
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                connection.setRequestProperty("Authorization", "Bearer " + token);
                JSONObject payload = new JSONObject();
                payload.put("question", question);
                payload.put("share_with_providers", true);
                payload.put("include_hive_evidence", shareHive);
                byte[] body = payload.toString().getBytes(StandardCharsets.UTF_8);
                connection.setFixedLengthStreamingMode(body.length);
                try (OutputStream output = connection.getOutputStream()) {
                    output.write(body);
                    output.flush();
                }
                int code = connection.getResponseCode();
                InputStream stream = code < 400 ? connection.getInputStream() : connection.getErrorStream();
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                if (stream != null) {
                    try (InputStream input = stream) {
                        byte[] buffer = new byte[4096];
                        int read;
                        while ((read = input.read(buffer)) != -1) {
                            if (bytes.size() + read > 2 * 1024 * 1024) {
                                throw new java.io.IOException("AI-svaret overskred størrelsesgrensen.");
                            }
                            bytes.write(buffer, 0, read);
                        }
                    }
                }
                JSONObject response = new JSONObject(bytes.toString("UTF-8"));
                if (code < 200 || code >= 300) {
                    throw new java.io.IOException(response.optString("error", "HTTP " + code));
                }
                JSONObject providers = response.optJSONObject("providers");
                StringBuilder rendered = new StringBuilder("SKYNET · MODELLSAMMENLIGNING\n");
                if (providers != null) {
                    for (String provider : new String[]{"gemini", "openai"}) {
                        JSONObject item = providers.optJSONObject(provider);
                        rendered.append("\n--- ").append(provider.toUpperCase(Locale.ROOT)).append(" ---\n");
                        if (item == null) {
                            rendered.append("Intet svar mottatt.\n");
                        } else if (item.has("error")) {
                            rendered.append("Feil: ").append(item.optString("error")).append("\n");
                        } else {
                            rendered.append(item.optString("text", "Tomt svar")).append("\n");
                        }
                    }
                }
                rendered.append("\nPrivat HIVE-kontekst delt: ").append(shareHive ? "JA" : "NEI");
                final String renderedText = rendered.toString();
                runOnUiThread(() -> {
                    results.setText(renderedText);
                    status.setText("Modellsammenligning fullført. Kontroller begge svarene.");
                });
            } catch (Exception error) {
                final String message = error.getMessage() == null ? "Tilkoblingen mislyktes." : error.getMessage();
                runOnUiThread(() -> {
                    results.setText("SKYNET AI-tilkobling feilet: " + message);
                    status.setText("Kontroller HIVE-serveren og tilkoblingen.");
                });
            } finally {
                if (connection != null) connection.disconnect();
            }
        }, "skynet-multimodel-client").start();
    }

    private void chooseFiles() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");
        intent.putExtra(Intent.EXTRA_MIME_TYPES,
            new String[]{"application/pdf", "text/plain", "text/markdown", "text/x-markdown"});
        intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        startActivityForResult(intent, PICK_FILES);
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != PICK_FILES || result != RESULT_OK || data == null) return;
        int count = 0, skipped = 0;
        if (data.getClipData() != null) {
            int total = Math.min(data.getClipData().getItemCount(), MAX_FILES);
            for (int i = 0; i < total; i++) {
                if (importOne(data.getClipData().getItemAt(i).getUri())) count++;
                else skipped++;
            }
            skipped += Math.max(0, data.getClipData().getItemCount() - MAX_FILES);
        } else if (data.getData() != null) {
            if (importOne(data.getData())) count++; else skipped++;
        }
        status.setText(getString(R.string.hive_import_result, count, skipped, store.count()));
    }

    private boolean importOne(Uri uri) {
        String name = displayName(uri);
        String lower = name.toLowerCase(Locale.ROOT);
        boolean pdf = lower.endsWith(".pdf");
        boolean textFile = lower.endsWith(".txt") || lower.endsWith(".md") ||
            lower.endsWith(".markdown");
        if (!pdf && !textFile) return false;
        try (InputStream in = getContentResolver().openInputStream(uri)) {
            if (in == null) return false;
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int read, total = 0;
            while ((read = in.read(buffer)) != -1) {
                total += read;
                if (total > MAX_BYTES) return false;
                out.write(buffer, 0, read);
            }
            byte[] bytes = out.toByteArray();
            if (pdf) return importPdf(name, bytes);
            String text = new String(bytes, StandardCharsets.UTF_8);
            if (text.trim().isEmpty()) return false;
            store.add(digest(name + "\n" + text), name, text);
            return true;
        } catch (Exception ignored) {
            return false;
        }
    }

    private boolean importPdf(String name, byte[] bytes) throws Exception {
        int imported = 0;
        try (PDDocument document = PDDocument.load(new ByteArrayInputStream(bytes))) {
            int pages = document.getNumberOfPages();
            if (pages < 1 || pages > MAX_PDF_PAGES) return false;
            PDFTextStripper stripper = new PDFTextStripper();
            for (int page = 1; page <= pages; page++) {
                stripper.setStartPage(page);
                stripper.setEndPage(page);
                String text = stripper.getText(document).trim();
                if (text.isEmpty()) continue;
                store.add(digest(name + "\n" + page + "\n" + text),
                    name + " · side " + page, text);
                imported++;
            }
        }
        return imported > 0;
    }

    private String displayName(Uri uri) {
        try (Cursor c = getContentResolver().query(uri,
                new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (c != null && c.moveToFirst()) return c.getString(0);
        } catch (Exception ignored) {}
        return "importert-dokument";
    }

    private String digest(String value) throws Exception {
        byte[] hash = MessageDigest.getInstance("SHA-256")
            .digest(value.getBytes(StandardCharsets.UTF_8));
        StringBuilder out = new StringBuilder();
        for (byte b : hash) out.append(String.format(Locale.ROOT, "%02x", b));
        return out.toString();
    }

    private void refreshCount() {
        status.setText(getString(R.string.hive_local_count, store.count()));
    }

    private void search() {
        String q = query.getText().toString().trim().toLowerCase(Locale.ROOT);
        if (q.isEmpty()) {
            results.setText(R.string.hive_search_term_required);
            return;
        }
        StringBuilder out = new StringBuilder();
        int hits = 0;
        for (Store.Source source : store.all()) {
            String[] lines = source.content.split("\\r?\\n");
            for (int i = 0; i < lines.length && hits < 50; i++) {
                if (lines[i].toLowerCase(Locale.ROOT).contains(q)) {
                    out.append("[").append(source.name).append("] linje ")
                        .append(i + 1).append("\n")
                        .append(lines[i].trim()).append("\n\n");
                    hits++;
                }
            }
            if (hits >= 50) break;
        }
        results.setText(hits == 0 ? getString(R.string.hive_no_matches) : out.toString());
        status.setText(getResources().getQuantityString(R.plurals.hive_search_result, hits, hits));
    }

    @Override protected void onDestroy() {
        if (store != null) store.close();
        super.onDestroy();
    }

    private final class Store extends SQLiteOpenHelper {
        Store() { super(HiveActivity.this, "skynet_hive_android.db", null, 1); }
        @Override public void onCreate(SQLiteDatabase db) {
            db.execSQL("CREATE TABLE sources (id TEXT PRIMARY KEY, name TEXT NOT NULL, content TEXT NOT NULL, imported_at INTEGER NOT NULL)");
        }
        @Override public void onUpgrade(SQLiteDatabase db, int oldVersion, int newVersion) {}
        void add(String id, String name, String content) {
            android.content.ContentValues values = new android.content.ContentValues();
            values.put("id", id);
            values.put("name", name);
            values.put("content", content);
            values.put("imported_at", System.currentTimeMillis());
            getWritableDatabase().insertWithOnConflict("sources", null, values,
                SQLiteDatabase.CONFLICT_IGNORE);
        }
        int count() {
            try (Cursor c = getReadableDatabase().rawQuery("SELECT COUNT(*) FROM sources", null)) {
                return c.moveToFirst() ? c.getInt(0) : 0;
            }
        }
        java.util.List<Source> all() {
            java.util.List<Source> rows = new java.util.ArrayList<>();
            try (Cursor c = getReadableDatabase().rawQuery(
                    "SELECT name,content FROM sources ORDER BY imported_at DESC", null)) {
                while (c.moveToNext()) rows.add(new Source(c.getString(0), c.getString(1)));
            }
            return rows;
        }
        final class Source {
            final String name, content;
            Source(String name, String content) { this.name = name; this.content = content; }
        }
    }
}

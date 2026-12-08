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
    private EditText query;

    private int dp(int value) {
        return (int)(value * getResources().getDisplayMetrics().density + .5f);
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        PDFBoxResourceLoader.init(getApplicationContext());
        store = new Store();
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(1);
        root.setPadding(dp(16), dp(12), dp(16), dp(20));
        root.setBackgroundColor(0xff050c16);

        TextView title = new TextView(this);
        title.setText("SKYNET HIVE // ANDROID");
        title.setTextColor(0xffffffff);
        title.setTextSize(23);
        root.addView(title);

        TextView note = new TextView(this);
        note.setText("Privat app-lokal kunnskapsbase. Velg PDF, TXT eller Markdown manuelt. Maks 50 filer per import, 40 MB per fil og 2500 PDF-sider. Hver PDF-side lagres med kildehenvisning. Skannede PDF-er uten tekstlag krever OCR. Denne databasen er foreløpig separat fra Termux HIVE.");
        note.setTextColor(0xffb8c9dc);
        note.setPadding(0, dp(8), 0, dp(12));
        root.addView(note);

        Button pick = new Button(this);
        pick.setText("Importer PDF / tekstfiler");
        pick.setOnClickListener(v -> chooseFiles());
        root.addView(pick);

        query = new EditText(this);
        query.setSingleLine(true);
        query.setHint("Søk i HIVE …");
        query.setTextColor(0xffffffff);
        query.setHintTextColor(0xff9aabba);
        root.addView(query, new LinearLayout.LayoutParams(-1, dp(52)));

        Button search = new Button(this);
        search.setText("Søk i kildene");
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
        back.setText("Tilbake");
        back.setOnClickListener(v -> finish());
        root.addView(back);

        ScrollView scroll = new ScrollView(this);
        scroll.addView(root);
        setContentView(scroll);
        refreshCount();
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
        status.setText("Importert: " + count + " · hoppet over: " + skipped +
            " · lokale kilder totalt: " + store.count());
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
        status.setText("Lokale HIVE-kilder: " + store.count() +
            " · lagres kun i SKYNET-appen");
    }

    private void search() {
        String q = query.getText().toString().trim().toLowerCase(Locale.ROOT);
        if (q.isEmpty()) {
            results.setText("Skriv et søkeord.");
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
        results.setText(hits == 0 ? "Ingen kildelinjer samsvarte." : out.toString());
        status.setText("Søket ga " + hits + " linjetreff · kildehenvisning beholdt");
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

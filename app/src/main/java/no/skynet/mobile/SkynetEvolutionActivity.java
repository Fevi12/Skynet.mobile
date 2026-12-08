package no.skynet.mobile;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import java.util.Locale;

/** Local adaptive scoring demo. Feedback is explicit and stored only in app-private preferences. */
public final class SkynetEvolutionActivity extends Activity {
    private static final String PREFS = "skynet_adaptive_policy";
    private static final String[] KEYS = {"relevance", "confidence", "freshness", "priority"};
    private final float[] weights = {.25f, .25f, .25f, .25f};
    private final float[] features = {.70f, .80f, .60f, .50f};
    private final SeekBar[] bars = new SeekBar[4];
    private SharedPreferences prefs;
    private TextView scoreView, statusView, weightsView;
    private int version = 1, feedbackCount = 0;

    private int dp(int value) {
        return (int)(value * getResources().getDisplayMetrics().density + .5f);
    }

    private TextView label(String text, int size) {
        TextView view = new TextView(this);
        view.setText(text);
        view.setTextColor(Color.WHITE);
        view.setTextSize(size);
        view.setPadding(dp(8), dp(8), dp(8), dp(8));
        return view;
    }

    private Button button(int title, Runnable action) {
        Button view = new Button(this);
        view.setText(title);
        view.setAllCaps(false);
        view.setOnClickListener(v -> action.run());
        return view;
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        version = prefs.getInt("version", 1);
        feedbackCount = prefs.getInt("feedback_count", 0);
        for (int i = 0; i < KEYS.length; i++) {
            weights[i] = prefs.getFloat("weight_" + KEYS[i], .25f);
        }
        normalize();

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(12), dp(16), dp(20));
        root.setBackgroundColor(Color.rgb(5, 12, 22));
        root.addView(label(getString(R.string.adaptive_title), 25));
        root.addView(label(getString(R.string.adaptive_subtitle), 13));
        root.addView(label(getString(R.string.adaptive_privacy), 13));

        int[] labels = {R.string.adaptive_relevance, R.string.adaptive_confidence,
                R.string.adaptive_freshness, R.string.adaptive_priority};
        for (int i = 0; i < KEYS.length; i++) {
            root.addView(label(getString(labels[i]), 14));
            SeekBar bar = new SeekBar(this);
            bar.setMax(100);
            bar.setProgress(Math.round(features[i] * 100));
            final int index = i;
            bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
                public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                    features[index] = progress / 100f;
                    updateScore();
                }
                public void onStartTrackingTouch(SeekBar seekBar) { }
                public void onStopTrackingTouch(SeekBar seekBar) { }
            });
            bars[i] = bar;
            root.addView(bar, new LinearLayout.LayoutParams(-1, dp(42)));
        }

        scoreView = label("", 26);
        root.addView(scoreView);
        weightsView = label("", 13);
        root.addView(weightsView);
        statusView = label("", 13);
        root.addView(statusView);

        root.addView(button(R.string.adaptive_positive, () -> learn(1f)));
        root.addView(button(R.string.adaptive_negative, () -> learn(0f)));
        root.addView(button(R.string.adaptive_reset, this::reset));
        root.addView(button(R.string.adaptive_back, this::finish));
        root.addView(label(getString(R.string.adaptive_limitations), 12));

        ScrollView scroll = new ScrollView(this);
        scroll.addView(root);
        setContentView(scroll);
        updateScore();
    }

    private float score() {
        float value = 0f;
        for (int i = 0; i < weights.length; i++) value += weights[i] * features[i];
        return value;
    }

    private void updateScore() {
        if (scoreView == null) return;
        scoreView.setText(getString(R.string.adaptive_score, score()));
        StringBuilder text = new StringBuilder();
        for (int i = 0; i < KEYS.length; i++) {
            if (i > 0) text.append("  •  ");
            text.append(KEYS[i]).append(": ")
                    .append(String.format(Locale.ROOT, "%.1f%%", weights[i] * 100f));
        }
        weightsView.setText(text.toString());
        statusView.setText(getString(R.string.adaptive_status, version, feedbackCount));
    }

    private void learn(float target) {
        float error = score() - target;
        for (int i = 0; i < weights.length; i++) {
            weights[i] = Math.max(.02f, Math.min(.85f,
                    weights[i] - .035f * error * features[i]));
        }
        normalize();
        version++;
        feedbackCount++;
        SharedPreferences.Editor edit = prefs.edit()
                .putInt("version", version)
                .putInt("feedback_count", feedbackCount)
                .putFloat("last_rating", target);
        for (int i = 0; i < KEYS.length; i++) {
            edit.putFloat("weight_" + KEYS[i], weights[i]);
        }
        edit.apply();
        updateScore();
    }

    private void normalize() {
        float total = 0f;
        for (float weight : weights) total += weight;
        if (total <= 0f) {
            for (int i = 0; i < weights.length; i++) weights[i] = .25f;
            return;
        }
        for (int i = 0; i < weights.length; i++) weights[i] /= total;
    }

    private void reset() {
        for (int i = 0; i < weights.length; i++) weights[i] = .25f;
        version = 1;
        feedbackCount = 0;
        prefs.edit().clear().apply();
        updateScore();
    }
}

package no.skynet.mobile;

import android.content.Intent;
import android.graphics.Color;
import android.os.Bundle;
import android.service.voice.VoiceInteractionSession;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

/**
 * Minimal, honest first system-assistant surface.
 * It does not claim to provide hotword detection or speech understanding;
 * those capabilities are deliberately separate follow-up integrations.
 */
public final class SkynetVoiceInteractionSession extends VoiceInteractionSession {
    public SkynetVoiceInteractionSession(android.content.Context context) {
        super(context);
    }

    @Override
    public View onCreateContentView() {
        LinearLayout panel = new LinearLayout(getContext());
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setGravity(Gravity.CENTER);
        panel.setPadding(32, 28, 32, 28);
        panel.setBackgroundColor(Color.rgb(7, 18, 32));

        TextView title = new TextView(getContext());
        title.setText("SKYNET");
        title.setTextColor(Color.WHITE);
        title.setTextSize(26);
        title.setGravity(Gravity.CENTER);
        panel.addView(title, new LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ));

        TextView status = new TextView(getContext());
        status.setText("Systemassistent er aktiv. Åpne SKYNET for å fortsette.");
        status.setTextColor(Color.LTGRAY);
        status.setTextSize(15);
        status.setGravity(Gravity.CENTER);
        status.setPadding(0, 18, 0, 22);
        panel.addView(status, new LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ));

        Button open = new Button(getContext());
        open.setText("Åpne SKYNET");
        open.setAllCaps(false);
        open.setOnClickListener(v -> {
            Intent launch = getContext().getPackageManager()
                .getLaunchIntentForPackage(getContext().getPackageName());
            if (launch != null) {
                launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                try {
                    getContext().startActivity(launch);
                    hide();
                } catch (SecurityException ignored) {
                    status.setText("Android blokkerte åpningen. Åpne SKYNET fra appikonet.");
                }
            } else {
                status.setText("Fant ikke SKYNETs startaktivitet.");
            }
        });
        panel.addView(open);
        return panel;
    }
}

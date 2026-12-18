package no.skynet.mobile;

import android.os.Bundle;
import android.service.voice.VoiceInteractionSession;
import android.service.voice.VoiceInteractionSessionService;

/** Creates the short-lived UI session requested by Android for SKYNET. */
public final class SkynetVoiceInteractionSessionService extends VoiceInteractionSessionService {
    @Override
    public VoiceInteractionSession onNewSession(Bundle args) {
        return new SkynetVoiceInteractionSession(this);
    }
}

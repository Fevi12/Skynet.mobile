package no.skynet.mobile;

import android.content.Context;

/**
 * Network publication remains disabled until authenticated TLS pairing,
 * credential revocation, and replay protection are implemented and tested.
 * Discovery of an advertised service is not authentication.
 */
public final class SkynetMeshAgent {
    public SkynetMeshAgent(Context context) {
        if (context == null) throw new IllegalArgumentException("Context is required");
    }
    public boolean start() { return false; }
    public void stop() { }
    public static String unavailableReason() {
        return "Nodepublisering er deaktivert til autentisert TLS-pairing og tilbakekalling er implementert.";
    }
}

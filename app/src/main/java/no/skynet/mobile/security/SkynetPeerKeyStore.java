package no.skynet.mobile.security;

import android.security.keystore.KeyProperties;
import android.security.keystore.KeyProtection;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.KeyStore;
import java.security.MessageDigest;
import java.util.Arrays;

import javax.crypto.Mac;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;

/**
 * Android Keystore-backed storage and HMAC operations for SKYNET peer keys.
 *
 * Keys must be imported only after a separately implemented, authenticated
 * peer-enrollment flow has verified both devices. This class never exports
 * key material. It does not implement pairing, networking, or key exchange.
 */
public final class SkynetPeerKeyStore {
    private static final String PROVIDER = "AndroidKeyStore";
    private static final String ALGORITHM = "HmacSHA256";
    private static final int MIN_KEY_BYTES = 32;
    private static final int MAX_KEY_BYTES = 64;

    private final KeyStore keyStore;

    public SkynetPeerKeyStore() throws GeneralSecurityException, IOException {
        keyStore = KeyStore.getInstance(PROVIDER);
        keyStore.load(null);
    }

    /**
     * Import a pairwise secret received through a verified enrollment channel.
     * The caller must erase its input buffer after this method returns.
     */
    public synchronized void importPeerKey(
            String peerId, String keyId, byte[] sharedSecret)
            throws GeneralSecurityException {
        validateIdentifier(peerId, "peerId");
        validateIdentifier(keyId, "keyId");
        if (sharedSecret == null
                || sharedSecret.length < MIN_KEY_BYTES
                || sharedSecret.length > MAX_KEY_BYTES) {
            throw new IllegalArgumentException("Peer key must contain 32 to 64 bytes");
        }

        String alias = aliasFor(peerId, keyId);
        if (keyStore.containsAlias(alias)) {
            throw new java.security.KeyStoreException(
                    "Peer key ID already exists; rotate using a new key ID");
        }
        byte[] temporary = sharedSecret.clone();
        try {
            SecretKey imported = new SecretKeySpec(temporary, ALGORITHM);
            KeyProtection protection = new KeyProtection.Builder(
                    KeyProperties.PURPOSE_SIGN | KeyProperties.PURPOSE_VERIFY)
                    .setDigests(KeyProperties.DIGEST_SHA256)
                    .build();
            keyStore.setEntry(
                    alias,
                    new KeyStore.SecretKeyEntry(imported),
                    protection);
        } finally {
            Arrays.fill(temporary, (byte) 0);
        }
    }

    public synchronized byte[] sign(
            String peerId, String keyId, byte[] message)
            throws GeneralSecurityException {
        if (message == null) {
            throw new IllegalArgumentException("message is required");
        }
        SecretKey key = getPeerKey(peerId, keyId);
        Mac mac = Mac.getInstance(ALGORITHM);
        mac.init(key);
        return mac.doFinal(message);
    }

    public synchronized boolean verify(
            String peerId, String keyId, byte[] message, byte[] signature)
            throws GeneralSecurityException {
        if (signature == null || signature.length != 32) {
            return false;
        }
        return MessageDigest.isEqual(sign(peerId, keyId, message), signature);
    }

    public synchronized boolean hasPeerKey(String peerId, String keyId)
            throws GeneralSecurityException {
        validateIdentifier(peerId, "peerId");
        validateIdentifier(keyId, "keyId");
        return keyStore.containsAlias(aliasFor(peerId, keyId));
    }

    public synchronized void removePeerKey(String peerId, String keyId)
            throws GeneralSecurityException {
        validateIdentifier(peerId, "peerId");
        validateIdentifier(keyId, "keyId");
        String alias = aliasFor(peerId, keyId);
        if (keyStore.containsAlias(alias)) {
            keyStore.deleteEntry(alias);
        }
    }

    private SecretKey getPeerKey(String peerId, String keyId)
            throws GeneralSecurityException {
        validateIdentifier(peerId, "peerId");
        validateIdentifier(keyId, "keyId");
        java.security.Key key = keyStore.getKey(aliasFor(peerId, keyId), null);
        if (!(key instanceof SecretKey)) {
            throw new java.security.KeyStoreException("Approved peer key is not enrolled");
        }
        return (SecretKey) key;
    }

    private static void validateIdentifier(String value, String field) {
        if (value == null || !value.matches("[A-Za-z0-9._:-]{1,128}")) {
            throw new IllegalArgumentException(field + " is invalid");
        }
    }

    private static String aliasFor(String peerId, String keyId)
            throws GeneralSecurityException {
        byte[] identity = (peerId + "\u0000" + keyId)
                .getBytes(StandardCharsets.UTF_8);
        byte[] digest = MessageDigest.getInstance("SHA-256").digest(identity);
        StringBuilder alias = new StringBuilder("skynet.peer.");
        for (byte value : digest) {
            alias.append(String.format("%02x", value & 0xff));
        }
        return alias.toString();
    }
}

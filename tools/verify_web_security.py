#!/usr/bin/env python3
"""Fail-fast security contract checks for the public SKYNET website."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def audit() -> list[str]:
    index = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    support = (ROOT / "docs" / "support.html").read_text(encoding="utf-8")
    failures: list[str] = []

    if "sessionStorage.getItem(K)" not in index:
        failures.append("Gemini API key must be read from tab-scoped sessionStorage.")
    if "sessionStorage.setItem(K" not in index:
        failures.append("Gemini API key must be saved only to tab-scoped sessionStorage.")
    if "sessionStorage.removeItem(K)" not in index:
        failures.append("The user must be able to clear the session-scoped Gemini API key.")
    if "localStorage.removeItem(K)" not in index:
        failures.append("Legacy persistent Gemini key copies must be removed during migration.")
    if "localStorage.getItem(K)" in index or "localStorage.setItem(K" in index:
        failures.append("Gemini API key must not be read from or written to persistent localStorage.")
    if "'x-goog-api-key'" not in index:
        failures.append("Gemini API key must be sent in the x-goog-api-key header.")
    if "generateContent?key=" in index:
        failures.append("Gemini API key must never be placed in a request URL.")
    if "gemini-3.8-flash" not in index:
        failures.append("The website must use the reviewed current Gemini default.")
    for retired_model in ("gemini-2.5-flash", "gemini-2.0-flash"):
        if retired_model in index:
            failures.append(f"The retired Gemini model {retired_model} must not remain selectable.")
    if "generationConfig:{temperature" in index or "generationConfig: {temperature" in index:
        failures.append("Do not send unsupported sampling parameters to the selected Gemini 3.x model.")
    if "releases/latest/download" in index:
        failures.append("The website must not point to an unverified hard-coded APK asset.")

    forbidden_support_markers = (
        'id="account"', "Kontonummer",
        "Omed Mushir Nadheer", "DNB",
    )
    for marker in forbidden_support_markers:
        if marker.casefold() in support.casefold():
            failures.append(f"Public support page contains disallowed personal payment detail marker: {marker}.")
    if "verifisert offentlig betalingsleverandør" not in support:
        failures.append("Support page must clearly state whether a verified payment channel exists.")

    return failures


if __name__ == "__main__":
    errors = audit()
    if errors:
        print("SKYNET website security contract FAILED:")
        for error in errors:
            print(f"- {error}")
        sys.exit(1)
    print("SKYNET website security contract: OK")

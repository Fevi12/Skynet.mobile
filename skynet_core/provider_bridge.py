"""Opt-in, bounded multi-provider adapter for SKYNET (Gemini + OpenAI).

No network calls occur at import time. Credentials are read from server-side
environment variables and are never returned, logged, or embedded in prompts.
"""
from __future__ import annotations

import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MAX_PROMPT_CHARS = 12_000
MAX_RESPONSE_BYTES = 1_000_000
MODELS = {
    "gemini": ("SKYNET_GEMINI_API_KEY", "SKYNET_GEMINI_MODEL", "gemini-2.5-flash"),
    "openai": ("SKYNET_OPENAI_API_KEY", "SKYNET_OPENAI_MODEL", "gpt-4.1-mini"),
}
_MODEL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,99}$")


class ProviderError(RuntimeError):
    """Safe provider error suitable for application logs and UI."""


def _extract_text(provider: str, data: dict[str, Any]) -> str:
    if provider == "openai":
        if isinstance(data.get("output_text"), str):
            return data["output_text"].strip()
        parts = []
        for item in data.get("output", []):
            if isinstance(item, dict):
                for part in item.get("content", []):
                    if isinstance(part, dict) and part.get("type") == "output_text":
                        value = part.get("text")
                        if isinstance(value, str):
                            parts.append(value)
        return "\n".join(parts).strip()

    parts = []
    for candidate in data.get("candidates", []):
        if not isinstance(candidate, dict):
            continue
        content = candidate.get("content", {})
        if isinstance(content, dict):
            for part in content.get("parts", []):
                if isinstance(part, dict) and isinstance(part.get("text"), str):
                    parts.append(part["text"])
    return "\n".join(parts).strip()


def call_provider(
    provider: str,
    prompt: str,
    *,
    timeout: int = 25,
    environ: dict[str, str] | None = None,
) -> dict[str, str]:
    """Call one configured provider with bounded input, output and timeout."""
    if provider not in MODELS:
        raise ValueError("provider must be 'gemini' or 'openai'")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > MAX_PROMPT_CHARS:
        raise ValueError(f"prompt must contain 1-{MAX_PROMPT_CHARS} characters")
    if not isinstance(timeout, int) or isinstance(timeout, bool) or not 1 <= timeout <= 60:
        raise ValueError("timeout must be an integer from 1 to 60 seconds")

    env = os.environ if environ is None else environ
    key_name, model_name, default_model = MODELS[provider]
    api_key = env.get(key_name, "").strip()
    model = env.get(model_name, default_model).strip()
    if not api_key:
        raise ProviderError(f"{provider} is not configured; set {key_name}")
    if not _MODEL_ID.fullmatch(model):
        raise ValueError("invalid model identifier")

    if provider == "openai":
        url = "https://api.openai.com/v1/responses"
        body = {"model": model, "input": prompt, "max_output_tokens": 1200}
        auth = {"Authorization": f"Bearer {api_key}"}
    else:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        body = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": 1200},
        }
        auth = {"x-goog-api-key": api_key}

    request = Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", **auth},
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ProviderError(f"{provider} response exceeded the size limit")
        data = json.loads(raw.decode("utf-8"))
    except HTTPError as exc:
        raise ProviderError(f"{provider} request failed (HTTP {exc.code})") from None
    except (URLError, TimeoutError, OSError):
        raise ProviderError(f"{provider} request failed (network or timeout)") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderError(f"{provider} returned invalid JSON") from None

    if not isinstance(data, dict):
        raise ProviderError(f"{provider} returned an invalid response")
    answer = _extract_text(provider, data)
    if not answer:
        raise ProviderError(f"{provider} returned no text (possibly blocked or safety-filtered)")
    return {"provider": provider, "model": model, "text": answer}


def compare_providers(
    prompt: str,
    *,
    timeout: int = 25,
    environ: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Query Gemini and OpenAI concurrently; preserve independent safe errors."""
    providers = ("gemini", "openai")

    def _worker(provider: str) -> tuple[str, dict[str, str]]:
        try:
            return provider, call_provider(
                provider, prompt, timeout=timeout, environ=environ
            )
        except (ProviderError, ValueError) as exc:
            return provider, {"provider": provider, "error": str(exc)}
        except Exception:
            # Do not leak SDK/transport exception text, headers, or credentials.
            return provider, {
                "provider": provider,
                "error": "provider request failed (unexpected internal error)",
            }

    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="skynet-provider") as pool:
        return dict(pool.map(_worker, providers))

import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from skynet_core.provider_bridge import (
    MAX_PROMPT_CHARS, MODELS, ProviderError, call_provider, compare_providers,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self, limit):
        return self.payload[:limit]


class ProviderBridgeTests(unittest.TestCase):
    def test_default_gemini_model_uses_supported_current_model(self):
        self.assertEqual(MODELS["gemini"][2], "gemini-3.8-flash")

    def test_missing_key_fails_without_network(self):
        with patch("skynet_core.provider_bridge.urlopen") as mocked:
            with self.assertRaises(ProviderError):
                call_provider("gemini", "hello", environ={})
            mocked.assert_not_called()

    def test_gemini_uses_header_auth_and_extracts_text(self):
        env = {"SKYNET_GEMINI_API_KEY": "secret", "SKYNET_GEMINI_MODEL": "gemini-test"}
        payload = {"candidates": [{"content": {"parts": [{"text": "hello"}]}}]}
        with patch("skynet_core.provider_bridge.urlopen", return_value=FakeResponse(payload)) as mocked:
            result = call_provider("gemini", "test", environ=env)
        request = mocked.call_args.args[0]
        self.assertIn(":generateContent", request.full_url)
        self.assertEqual(request.get_header("X-goog-api-key"), "secret")
        self.assertEqual(result["text"], "hello")
        self.assertEqual(mocked.call_args.kwargs["timeout"], 25)

    def test_openai_responses_output_text(self):
        env = {"SKYNET_OPENAI_API_KEY": "secret"}
        with patch("skynet_core.provider_bridge.urlopen",
                   return_value=FakeResponse({"output_text": "analysis"})):
            result = call_provider("openai", "test", environ=env)
        self.assertEqual(result["text"], "analysis")

    def test_rejects_unknown_provider_invalid_prompt_and_timeout(self):
        with self.assertRaises(ValueError):
            call_provider("other", "hello", environ={})
        for prompt in ("", "x" * (MAX_PROMPT_CHARS + 1)):
            with self.assertRaises(ValueError):
                call_provider("gemini", prompt, environ={"SKYNET_GEMINI_API_KEY": "x"})
        with self.assertRaises(ValueError):
            call_provider("gemini", "hello", timeout=0, environ={"SKYNET_GEMINI_API_KEY": "x"})

    def test_model_identifier_is_validated(self):
        with self.assertRaises(ValueError):
            call_provider("gemini", "hello", environ={
                "SKYNET_GEMINI_API_KEY": "secret",
                "SKYNET_GEMINI_MODEL": "../invalid",
            })

    def test_http_error_does_not_leak_key_or_response_body(self):
        env = {"SKYNET_OPENAI_API_KEY": "super-secret"}
        error = HTTPError("https://api.openai.com", 401, "unauthorized", {}, None)
        with patch("skynet_core.provider_bridge.urlopen", side_effect=error):
            with self.assertRaises(ProviderError) as caught:
                call_provider("openai", "hello", environ=env)
        self.assertNotIn("super-secret", str(caught.exception))

    def test_compare_reports_unconfigured_providers(self):
        result = compare_providers("hello", environ={})
        self.assertIn("error", result["openai"])
        self.assertIn("error", result["gemini"])

    def test_compare_calls_both_providers_and_preserves_results(self):
        def fake_call(provider, prompt, *, timeout, environ):
            return {"provider": provider, "text": f"{provider}:{prompt}"}

        with patch("skynet_core.provider_bridge.call_provider", side_effect=fake_call) as mocked:
            result = compare_providers("status", timeout=12, environ={"TEST": "1"})

        self.assertEqual(result["gemini"]["text"], "gemini:status")
        self.assertEqual(result["openai"]["text"], "openai:status")
        self.assertEqual(mocked.call_count, 2)

    def test_compare_sanitizes_unexpected_provider_errors(self):
        with patch("skynet_core.provider_bridge.call_provider", side_effect=RuntimeError("secret-token")):
            result = compare_providers("status", environ={})
        self.assertEqual(
            result["gemini"]["error"],
            "provider request failed (unexpected internal error)",
        )
        self.assertNotIn("secret-token", str(result))


if __name__ == "__main__":
    unittest.main()

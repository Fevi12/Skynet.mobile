"""Regression test for the public website's security contract."""
import subprocess
import sys
import unittest
from pathlib import Path


class WebsiteSecurityContractTests(unittest.TestCase):
    def test_public_website_security_contract(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, str(root / "tools" / "verify_web_security.py")],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("security contract: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()

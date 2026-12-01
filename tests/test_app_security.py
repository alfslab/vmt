import os
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


class ApplicationSecurityTests(unittest.TestCase):
    def test_cluster_authentication_fails_closed_without_secret(self):
        environment = {"AMT_REQUIRE_AUTH": "true"}
        with patch.dict(os.environ, environment, clear=False):
            os.environ.pop("AMT_ACCESS_TOKEN", None)
            app = AppTest.from_file(
                str(ROOT / "app.py"), default_timeout=15
            ).run()

        self.assertFalse(app.exception)
        self.assertTrue(
            any("not configured" in message.value for message in app.error)
        )


if __name__ == "__main__":
    unittest.main()

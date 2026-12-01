import os
import unittest
from unittest.mock import patch

from security import _env_flag


class SecurityConfigurationTests(unittest.TestCase):
    def test_boolean_environment_flag(self):
        for value in ("1", "true", "YES", "on"):
            with self.subTest(value=value), patch.dict(
                os.environ, {"AMT_TEST_FLAG": value}
            ):
                self.assertTrue(_env_flag("AMT_TEST_FLAG"))

        with patch.dict(os.environ, {"AMT_TEST_FLAG": "false"}):
            self.assertFalse(_env_flag("AMT_TEST_FLAG"))


if __name__ == "__main__":
    unittest.main()


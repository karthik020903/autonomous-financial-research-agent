import os
import unittest

from unittest.mock import patch

from app.config.env_validator import (
    EnvironmentValidator
)


class EnvironmentConfigurationTests(unittest.TestCase):

    def setUp(self):
        self.validator = EnvironmentValidator()

    def test_valid_configuration(self):

        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "test_key"},
            clear=True
        ):

            result = self.validator.validate()

            self.assertTrue(result["valid"])

    def test_missing_api_key(self):

        with patch.dict(
            os.environ,
            {},
            clear=True
        ):

            result = self.validator.validate()

            self.assertFalse(result["valid"])

            self.assertIn(
                "GEMINI_API_KEY",
                result["missing_variables"]
            )

    def test_empty_api_key(self):

        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": ""},
            clear=True
        ):

            result = self.validator.validate()

            self.assertFalse(result["valid"])

    def test_whitespace_api_key(self):

        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "   "},
            clear=True
        ):

            result = self.validator.validate()

            self.assertFalse(result["valid"])

    def test_optional_variables_not_required(self):

        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "test_key"},
            clear=True
        ):

            result = self.validator.validate()

            self.assertTrue(result["valid"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
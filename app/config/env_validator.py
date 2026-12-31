import os
from pathlib import Path

from dotenv import load_dotenv


class EnvironmentValidator:

    REQUIRED_VARIABLES = [
        "GEMINI_API_KEY",
    ]

    OPTIONAL_VARIABLES = [
        "SEC_USER_AGENT",
        "LOG_LEVEL",
    ]

    def __init__(self):

        self.project_root = (
            Path(__file__).resolve().parents[2]
        )

        load_dotenv(
            self.project_root / ".env"
        )

    def validate(self):

        missing = []

        for variable in self.REQUIRED_VARIABLES:

            value = os.getenv(variable)

            if not value or not value.strip():
                missing.append(variable)

        return {
            "valid": len(missing) == 0,
            "missing_variables": missing,
            "required_variables": self.REQUIRED_VARIABLES,
            "optional_variables": self.OPTIONAL_VARIABLES,
        }


if __name__ == "__main__":

    validator = EnvironmentValidator()

    result = validator.validate()

    if result["valid"]:

        print(
            "Environment configuration: VALID"
        )

    else:

        print(
            "Environment configuration: INVALID"
        )

        print(
            "Missing variables:",
            result["missing_variables"]
        )
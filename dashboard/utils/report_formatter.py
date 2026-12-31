import re


def format_research_report(text):

    if not isinstance(text, str):
        return ""

    # Remove accidental escaping of dollar signs
    text = text.replace(r"\$", "$")

    # Fix missing spacing around currency values
    text = re.sub(
        r"(\d)(billion|million)",
        r"\1 \2",
        text,
        flags=re.IGNORECASE
    )

    # Normalize excessive blank lines
    text = re.sub(
        r"\n{4,}",
        "\n\n\n",
        text
    )

    return text.strip()
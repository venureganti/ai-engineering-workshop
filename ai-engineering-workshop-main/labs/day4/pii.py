"""PII masking before logs and traces (deck slide 20). EXERCISE 3 is yours.

Mask email addresses, Indian mobile numbers, PAN and Aadhaar-format numbers. Use the same labels as the demo.
Test with fake data (data/seeded_pii.txt) and report what you missed, not only what you caught.
"""
import re


def mask(text: str) -> str:
    """EXERCISE 3: return the text with each personal identifier replaced by [EMAIL], [PHONE], [PAN] or [AADHAAR]."""
    # 1. Mask email addresses
    text = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[EMAIL]",
        text
    )

    # 2. Mask Aadhaar numbers (12 digits, optionally separated by spaces or hyphens)
    text = re.sub(
        r"(?<!\d)(?:\d{4}[\s-]?){2}\d{4}(?!\d)",
        "[AADHAAR]",
        text
    )

    # 3. Mask PAN numbers (5 letters + 4 digits + 1 letter)
    text = re.sub(
        r"\b[A-Z]{5}\d{4}[A-Z]\b",
        "[PAN]",
        text,
        flags=re.IGNORECASE
    )

    # 4. Mask Indian mobile numbers
    text = re.sub(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)",
        "[PHONE]",
        text
    )

    return text



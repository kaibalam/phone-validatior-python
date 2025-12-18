import re
from typing import Dict


class BaseValidator:
    country_code = None

    def normalize(self, number: str) -> str:
        """
        Normalize a phone number:
        1. Remove all non-digits
        2. Strip country code if present (e.g., 52 for Mexico)
        3. Return the remaining digits

        NOTE: Do NOT remove leading zeros - some numbers legitimately start with 0
        """
        # Remove non digits
        digits = re.sub(r"\D", "", number or "")

        # If starts with country code, strip it first
        if self.country_code and digits.startswith(self.country_code):
            digits = digits[len(self.country_code) :]

        return digits

    def validate(self, number: str) -> Dict:
        raise NotImplementedError()

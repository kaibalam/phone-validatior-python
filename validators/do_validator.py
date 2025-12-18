from .base_validator import BaseValidator


class DOValidator(BaseValidator):
    """Dominican Republic (DO) validator.
    Format: 10 digits (NANP member, 1 + NPA + NXX-XXXX)
    Cannot reliably distinguish mobile/fixed by prefix due to NANP overlays and portability.
    Note: No padding - must have exactly 10 digits.
    """

    country_code = "1"  # NANP code
    valid_length = 10

    def validate(self, number: str):
        n = self.normalize(number)
        res = dict(is_valid=False, type=None, normalized=n or None, reason=None)
        if not n:
            res["reason"] = "empty after normalization"
            return res
        # Strip leading 1 if present (NANP format)
        if len(n) == 11 and n.startswith(self.country_code):
            n = n[1:]
        # Strict length check - no padding
        if len(n) != self.valid_length:
            res["reason"] = f"invalid length {len(n)}, expected {self.valid_length}"
            return res
        # DO: cannot reliably distinguish mobile vs fixed - accept any 10-digit number
        res.update(
            {
                "is_valid": True,
                "type": None,  # Unknown - requires NPA-NXX database for reliability
                "reason": "valid 10-digit number (type unknown - mobile/fixed cannot be reliably determined)",
            }
        )
        return res

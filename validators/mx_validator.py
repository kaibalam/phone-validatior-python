from .base_validator import BaseValidator


class MXValidator(BaseValidator):
    """Mexico (MX) validator.
    Format: 10 digits (closed numbering plan since 2019).
    Cannot reliably distinguish mobile vs fixed - prefixes 044/045 were removed in 2019.
    Regional overlays and assignments make prefix-based detection unreliable.
    Note: No padding - must have exactly 10 digits.
    """

    country_code = "52"
    valid_length = 10

    def validate(self, number: str):
        n = self.normalize(number)
        res = dict(is_valid=False, type=None, normalized=n or None, reason=None)
        if not n:
            res["reason"] = "empty after normalization"
            return res
        # Strict length check - no padding
        if len(n) != self.valid_length:
            res["reason"] = f"invalid length {len(n)}, expected {self.valid_length}"
            return res
        # MX: cannot reliably distinguish mobile vs fixed after 2019 reform
        res.update(
            {
                "is_valid": True,
                "type": None,  # Unknown - historical prefixes (044/045) no longer valid
                "reason": "valid 10-digit number (type unknown - mobile/fixed cannot be reliably determined)",
            }
        )
        return res

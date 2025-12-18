from .base_validator import BaseValidator


class SVValidator(BaseValidator):
    """El Salvador (SV) validator.
    Format: 8 digits (NSN).
    Mobile: prefixes 5, 6, 7 (updated 2025 per SIGET)
    Fixed: prefixes 2, 4
    Note: No padding - must have exactly 8 digits.
    """

    country_code = "503"
    mobile_prefixes = ("5", "6", "7")  # Updated 2025 per SIGET
    fixed_prefixes = ("2", "4")
    valid_length = 8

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
        if n[0] in self.mobile_prefixes:
            res.update(
                {"is_valid": True, "type": "mobile", "reason": "valid mobile prefix"}
            )
            return res
        if n[0] in self.fixed_prefixes:
            res.update(
                {"is_valid": True, "type": "fixed", "reason": "valid fixed prefix"}
            )
            return res
        res["reason"] = f"unknown prefix {n[0]}"
        return res

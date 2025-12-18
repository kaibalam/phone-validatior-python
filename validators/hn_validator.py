from .base_validator import BaseValidator


class HNValidator(BaseValidator):
    """Honduras (HN) validator.
    Format: 8 digits (NSN).
    Mobile: prefixes 3, 7, 8, 9 (assigned by CONATEL)
    Fixed: prefix 2
    Note: No padding - must have exactly 8 digits.
    """

    country_code = "504"
    mobile_prefixes = ("3", "7", "8", "9")
    fixed_prefixes = ("2",)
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

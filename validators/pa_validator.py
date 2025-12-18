from .base_validator import BaseValidator


class PAValidator(BaseValidator):
    """Panamá (PA) validator.
    Format: 8 digits mobile (6xxx), 7 digits fixed (2, 3, 8)
    Mobile: 8 digits starting with 6
    Fixed: 7 digits starting with 2, 3, 8
    Note: No padding - strict length validation.
    """

    country_code = "507"
    mobile_prefixes = ("6",)
    fixed_prefixes = ("2", "3", "8")
    valid_length_mobile = 8
    valid_length_fixed = 7

    def validate(self, number: str):
        n = self.normalize(number)
        res = dict(is_valid=False, type=None, normalized=n or None, reason=None)
        if not n:
            res["reason"] = "empty after normalization"
            return res
        # Check for mobile (6xxx, 8 digits)
        if n[0] in self.mobile_prefixes:
            if len(n) != self.valid_length_mobile:
                res["reason"] = (
                    f"mobile requires {self.valid_length_mobile} digits, got {len(n)}"
                )
                return res
            res.update({"is_valid": True, "type": "mobile", "reason": "valid mobile"})
            return res
        # Check for fixed (2,3,8, 7 digits)
        if n[0] in self.fixed_prefixes:
            if len(n) != self.valid_length_fixed:
                res["reason"] = (
                    f"fixed requires {self.valid_length_fixed} digits, got {len(n)}"
                )
                return res
            res.update({"is_valid": True, "type": "fixed", "reason": "valid fixed"})
            return res
        res["reason"] = f"unknown prefix {n[0]}"
        return res

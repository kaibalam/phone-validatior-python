from .base_validator import BaseValidator


class COValidator(BaseValidator):
    """
    Colombian phone number validator per MinTIC (Ministerio de Tecnologías) rules.

    Rules:
    - Mobile: exactly 10 digits, 2-digit prefix 31-39 (300-399 area codes)
    - Fixed: exactly 10 digits, starts with 1 (direct lines in 1XX range)

    References:
    - ITU-T E.164 recommendation for Colombia: +57 (country code)
    - MinTIC numbering plan: NANP-influenced with 3-1X mobile and 1-XX fixed pattern
    - No zero-padding for incomplete numbers; invalid length is strictly rejected
    """

    country_code = "57"
    fixed_prefixes = ("1",)
    valid_length = 10

    def validate(self, number: str):
        """
        Validate a Colombian phone number.

        Args:
            number (str): Raw phone number (may include spaces, dashes, country code)

        Returns:
            dict: {
                "is_valid": bool,
                "type": "mobile"|"fixed"|None,
                "normalized": str or None,
                "reason": str or None (error message if invalid)
            }
        """
        n = self.normalize(number)
        res = dict(is_valid=False, type=None, normalized=n or None, reason=None)
        if not n:
            res["reason"] = "empty after normalization"
            return res
        if len(n) != self.valid_length:
            res["reason"] = f"invalid length {len(n)}, expected {self.valid_length}"
            return res
        # Check mobile: 2-digit prefix 31-39 (represents 300-399 ranges)
        two_digit_prefix = n[:2]
        if "31" <= two_digit_prefix <= "39":
            res.update(
                {
                    "is_valid": True,
                    "type": "mobile",
                    "reason": "valid mobile 2-digit prefix (31-39)",
                }
            )
            return res
        # Check fixed: starts with 1
        if n[0] in self.fixed_prefixes:
            res.update(
                {"is_valid": True, "type": "fixed", "reason": "valid fixed prefix (1)"}
            )
            return res
        res["reason"] = "unknown prefix"
        return res

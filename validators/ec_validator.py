from .base_validator import BaseValidator


class ECValidator(BaseValidator):
    """
    Ecuadorian phone number validator per ARCOTEL (Agencia de Regulación y Control
    de las Telecomunicaciones) rules.

    Rules:
    - Mobile: exactly 9 digits, starts with 9 (9X designation for cellular networks)
    - Fixed: exactly 9 digits, starts with 2, 3, or 4 (geographic area codes)

    References:
    - ITU-T E.164 recommendation for Ecuador: +593 (country code)
    - ARCOTEL numbering plan: 9-digit national numbers with first digit indicating type
    - No zero-padding for incomplete numbers; invalid length is strictly rejected
    """

    country_code = "593"
    mobile_prefixes = ("9",)
    fixed_prefixes = ("2", "3", "4")
    valid_length = 9

    def validate(self, number: str):
        """
        Validate an Ecuadorian phone number.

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
        if n[0] in self.mobile_prefixes:
            res.update(
                {
                    "is_valid": True,
                    "type": "mobile",
                    "reason": "valid mobile prefix (9)",
                }
            )
            return res
        if n[0] in self.fixed_prefixes:
            res.update(
                {
                    "is_valid": True,
                    "type": "fixed",
                    "reason": "valid fixed prefix (2/3/4)",
                }
            )
            return res
        res["reason"] = "unknown prefix"
        return res

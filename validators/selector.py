from typing import Optional
from .gt_validator import GTValidator
from .sv_validator import SVValidator
from .hn_validator import HNValidator
from .pa_validator import PAValidator
from .do_validator import DOValidator
from .mx_validator import MXValidator
from .co_validator import COValidator
from .ec_validator import ECValidator


_MAP = {
    "GT": GTValidator(),
    "SV": SVValidator(),
    "HN": HNValidator(),
    "PA": PAValidator(),
    "DO": DOValidator(),
    "MX": MXValidator(),
    "CO": COValidator(),
    "EC": ECValidator(),
}


def get_validator(country_code: str) -> Optional[object]:
    if not country_code:
        return None
    return _MAP.get(country_code.upper())

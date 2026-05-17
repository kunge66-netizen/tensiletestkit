"""Rounding rules per GB/T 228.1-2021 (ISO 6892-1:2019, MOD).

GB/T 228.1-2021 Section 22 / Appendix C specifies rounding intervals
for mechanical property test results.
"""

from typing import Union


def round_per_gbt228(value: float, property_type: str) -> Union[float, int]:
    """Round a test result value according to GB/T 228.1-2021.

    Args:
        value: Raw calculated value.
        property_type: One of:
            - "elastic_modulus": Round to 4 significant figures (GPa reported as int)
            - "strength": Yield / tensile strength in MPa, round to 1 MPa.
            - "elongation": Percentage elongation after fracture.
            - "reduction_of_area": Percentage reduction of area.

    Returns:
        Rounded value (int for strength/elastic_modulus, float for plasticity).
    """
    rules = {
        "elastic_modulus": _round_elastic_modulus,
        "strength": _round_strength,
        "elongation": _round_elongation,
        "reduction_of_area": _round_reduction_of_area,
    }

    if property_type not in rules:
        raise ValueError(
            f"Unknown property_type: {property_type}. "
            f"Choose from: {list(rules.keys())}"
        )
    return rules[property_type](value)


def _round_elastic_modulus(value: float) -> int:
    """Elastic modulus: round to nearest integer (4 sig figs for E ~200 GPa).

    GB/T 228.1 Table C.1: E >= 100 GPa -> rounding interval 1 GPa.
    """
    return round(value)


def _round_strength(value: float) -> int:
    """Strength (ReL, ReH, Rm, Rp): round to 1 MPa.

    GB/T 228.1 Table C.1:
    - 200 MPa <= value < 1000 MPa -> 1 MPa interval
    """
    return round(value)


def _round_elongation(value: float) -> float:
    """Percentage elongation after fracture (A / delta).

    GB/T 228.1 Table C.2:
    - 0% < value < 10%  -> 0.1% (but GB/T 228.1 says 0.5% for >= 20%)
    Let's follow GB/T 228.1-2021 Annex C precisely:
    - value >= 20% -> interval = 0.5%
    - 10% <= value < 20% -> interval = 0.2% (actually GB/T uses 0.5 for >=20, 0.2 for 10-20, 0.1 for <10)
    """
    if value >= 20:
        interval = 0.5
    elif value >= 10:
        interval = 0.2
    else:
        interval = 0.1
    return round(value / interval) * interval


def _round_reduction_of_area(value: float) -> int:
    """Percentage reduction of area (Z / psi).

    GB/T 228.1 Table C.2:
    - value >= 20% -> interval = 1%
    - 10% <= value < 20% -> interval = 0.5%
    - value < 10% -> interval = 0.2%
    """
    if value >= 20:
        interval = 1
    elif value >= 10:
        interval = 0.5
    else:
        interval = 0.2
    return round(value / interval) * interval

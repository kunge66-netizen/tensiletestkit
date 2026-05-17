"""TensileTestKit - Metal tensile test data processor per GB/T 228.1-2021.

Usage:
    from tensiletestkit import process

    result = process(
        diameter_measurements=[(9.92, 9.95), (9.89, 9.93), (9.91, 9.88)],
        gauge_length=50.0,
        elastic_data=[
            (7.0, 0.0213), (10.0, 0.0312), (13.0, 0.0407),
            (16.0, 0.0497), (19.0, 0.0589), (22.0, 0.0679),
        ],
        yield_load=27.579,
        max_load=42.200,
        final_gauge_length=67.03,
        neck_diameters=(6.03, 6.13),
    )
    print(result.report())
"""

from .calculator import TensileResult, process
from .rounding import round_per_gbt228
from .plot import plot_stress_strain

__version__ = "1.0.0"
__all__ = ["TensileResult", "process", "round_per_gbt228", "plot_stress_strain"]

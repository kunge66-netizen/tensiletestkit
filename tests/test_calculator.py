"""Tests for tensiletestkit calculator and rounding modules."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tensiletestkit import process, round_per_gbt228


class TestRounding:
    def test_strength_rounding(self):
        assert round_per_gbt228(357.3, "strength") == 357
        assert round_per_gbt228(546.7, "strength") == 547
        assert round_per_gbt228(187.5, "strength") == 188

    def test_elastic_modulus_rounding(self):
        assert round_per_gbt228(208.8, "elastic_modulus") == 209
        assert round_per_gbt228(209.2, "elastic_modulus") == 209

    def test_elongation_rounding(self):
        assert round_per_gbt228(34.06, "elongation") == 34.0
        assert round_per_gbt228(15.33, "elongation") == 15.4
        assert round_per_gbt228(8.76, "elongation") == 8.8

    def test_reduction_of_area_rounding(self):
        assert round_per_gbt228(62.38, "reduction_of_area") == 62
        assert round_per_gbt228(15.7, "reduction_of_area") == 15.5
        assert round_per_gbt228(8.3, "reduction_of_area") == 8.4


class TestProcess:
    def test_low_carbon_steel(self):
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

        assert result.valid

        # Dimensions
        assert abs(result.d_avg - 9.913) < 0.01
        assert abs(result.S0 - 77.18) < 0.1

        # Elastic modulus (within 5 GPa tolerance)
        assert abs(result.E - 209) <= 5

        # Strength
        assert result.ReL == 357
        assert result.Rm == 547

        # Plasticity
        assert result.delta == 34.0
        assert result.psi == 62

    def test_cast_iron(self):
        result = process(
            diameter_measurements=[],
            cast_iron=True,
            cast_iron_diameter=10.00,
            cast_iron_max_load=14.73,
        )

        assert result.valid
        assert abs(result.S0 - 78.54) < 0.1
        assert result.Rm == 188

    def test_invalid_data(self):
        result = process(
            diameter_measurements=[(0, 0)],
            gauge_length=0,
        )
        # Should not crash
        assert not result.valid or result.S0 == 0

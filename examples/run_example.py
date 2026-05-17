"""Demo script showing all TensileTestKit features.

Run: python examples/run_example.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tensiletestkit import process, plot_stress_strain


def main():
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)

    # ===== Low-carbon steel (Q235) =====
    print("=" * 52)
    print("  TensileTestKit - Full Demo")
    print("=" * 52)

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

    # ===== Stress-Strain Curve =====
    elastic_data = [
        (7.0, 0.0213), (10.0, 0.0312), (13.0, 0.0407),
        (16.0, 0.0497), (19.0, 0.0589), (22.0, 0.0679),
    ]

    img_path = plot_stress_strain(
        elastic_data=elastic_data,
        S0=result.S0,
        gauge_length=50.0,
        yield_stress=result.ReL,
        tensile_strength=result.Rm,
        output_path=str(output_dir / "stress_strain_curve.png"),
        title="Q235 Low-Carbon Steel - Stress-Strain Curve",
    )
    print(f"[Plot saved] {img_path}")

    # ===== Cast Iron =====
    result_ci = process(
        diameter_measurements=[],
        gauge_length=50.0,
        cast_iron=True,
        cast_iron_diameter=10.00,
        cast_iron_max_load=14.73,
    )
    print("\n--- 铸铁 (Cast Iron) ---")
    print(f"  原始截面积 S0        = {result_ci.S0:.2f} mm^2")
    print(f"  最大破坏力 F_b       = 14.73 kN")
    print(f"  极限强度 sigma_b     = {result_ci.Rm} MPa")

    # ===== Access individual values =====
    print("\n--- 编程访问示例 ---")
    print(f"  result.d_avg  = {result.d_avg:.3f} mm")
    print(f"  result.E      = {result.E} GPa")
    print(f"  result.ReL    = {result.ReL} MPa")
    print(f"  result.Rm     = {result.Rm} MPa")
    print(f"  result.delta  = {result.delta}%")
    print(f"  result.psi    = {result.psi}%")
    print(f"  result.valid  = {result.valid}")


if __name__ == "__main__":
    main()

"""Command-line interface for TensileTestKit.

Usage:
    tensile --help
    tensile example                         # Run with built-in example data
    tensile from-json examples/data.json    # Process data from JSON file
    tensile plot examples/data.json         # Generate stress-strain curve
"""

import argparse
import json
import sys
from pathlib import Path

from .calculator import process
from .plot import plot_stress_strain

EXAMPLE_DATA = {
    "diameter_measurements": [[9.92, 9.95], [9.89, 9.93], [9.91, 9.88]],
    "gauge_length": 50.0,
    "elastic_data": [
        [7.0, 0.0213], [10.0, 0.0312], [13.0, 0.0407],
        [16.0, 0.0497], [19.0, 0.0589], [22.0, 0.0679],
    ],
    "yield_load": 27.579,
    "max_load": 42.200,
    "final_gauge_length": 67.03,
    "neck_diameters": [6.03, 6.13],
    "cast_iron": {
        "diameter": 10.00,
        "max_load": 14.73,
    },
}


def cmd_example():
    """Run with built-in example data (low-carbon steel + cast iron)."""
    print("=" * 52)
    print("  TensileTestKit - 示例数据处理")
    print("=" * 52)

    # Low-carbon steel (Q235)
    d = EXAMPLE_DATA
    result = process(
        diameter_measurements=d["diameter_measurements"],
        gauge_length=d["gauge_length"],
        elastic_data=d["elastic_data"],
        yield_load=d["yield_load"],
        max_load=d["max_load"],
        final_gauge_length=d["final_gauge_length"],
        neck_diameters=tuple(d["neck_diameters"]),
    )
    print(result.report())

    # Cast iron
    ci = d["cast_iron"]
    result_ci = process(
        diameter_measurements=[],
        gauge_length=50.0,
        cast_iron=True,
        cast_iron_diameter=ci["diameter"],
        cast_iron_max_load=ci["max_load"],
    )
    print("--- 铸铁 ---")
    print(f"  原始截面积 S0       = {result_ci.S0:.2f} mm^2")
    print(f"  最大破坏力 F_b      = {ci['max_load']:.2f} kN")
    print(f"  极限强度 sigma_b    = {result_ci.Rm} MPa")


def cmd_from_json(filepath: str):
    """Process data from a JSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    result = process(
        diameter_measurements=data.get("diameter_measurements", []),
        gauge_length=data.get("gauge_length", 50.0),
        elastic_data=data.get("elastic_data"),
        yield_load=data.get("yield_load"),
        max_load=data.get("max_load"),
        final_gauge_length=data.get("final_gauge_length"),
        neck_diameters=tuple(data.get("neck_diameters", [])),
        cast_iron=data.get("cast_iron", False),
        cast_iron_diameter=data.get("cast_iron_diameter"),
        cast_iron_max_load=data.get("cast_iron_max_load"),
    )
    print(result.report())


def cmd_plot(filepath: str, output: str = None):
    """Generate a stress-strain curve plot."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Calculate S0 first
    all_d = []
    for pair in data.get("diameter_measurements", []):
        all_d.extend(pair)
    import math
    d_avg = sum(all_d) / len(all_d) if all_d else data.get("cast_iron_diameter", 10)
    S0 = math.pi * d_avg**2 / 4

    output_path = output or filepath.replace(".json", "_stress_strain.png")
    plot_stress_strain(
        elastic_data=data.get("elastic_data", []),
        S0=S0,
        gauge_length=data.get("gauge_length", 50.0),
        yield_stress=data.get("yield_load", 0) * 1000 / S0 if data.get("yield_load") else None,
        tensile_strength=data.get("max_load", 0) * 1000 / S0 if data.get("max_load") else None,
        output_path=output_path,
    )
    print(f"Stress-strain curve saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="TensileTestKit - 金属拉伸实验数据处理工具 (GB/T 228.1-2021)",
        prog="tensile",
    )
    sub = parser.add_subparsers(dest="command", help="Available commands")

    sub.add_parser("example", help="Run with built-in example data")

    p_json = sub.add_parser("from-json", help="Process data from JSON file")
    p_json.add_argument("file", help="Path to JSON data file")

    p_plot = sub.add_parser("plot", help="Generate stress-strain curve")
    p_plot.add_argument("file", help="Path to JSON data file")
    p_plot.add_argument("-o", "--output", help="Output image path", default=None)

    args = parser.parse_args()

    if args.command == "example":
        cmd_example()
    elif args.command == "from-json":
        cmd_from_json(args.file)
    elif args.command == "plot":
        cmd_plot(args.file, args.output)
    else:
        parser.print_help()
        print("\nTry: tensile example")


if __name__ == "__main__":
    main()

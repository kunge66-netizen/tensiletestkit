"""Stress-strain curve plotting with matplotlib."""

from typing import Optional


def plot_stress_strain(
    elastic_data: list,
    S0: float,
    gauge_length: float,
    yield_stress: Optional[float] = None,
    tensile_strength: Optional[float] = None,
    output_path: Optional[str] = None,
    title: str = "Stress-Strain Curve",
) -> str:
    """Plot stress-strain curve from elastic loading data.

    Args:
        elastic_data: List of (load_kN, deformation_mm) tuples.
        S0: Original cross-sectional area in mm^2.
        gauge_length: Original gauge length in mm.
        yield_stress: Yield strength in MPa (for annotation).
        tensile_strength: Tensile strength in MPa (for annotation).
        output_path: If provided, save to this path instead of showing.
        title: Plot title.

    Returns:
        Path to saved image, or empty string if displayed interactively.
    """
    import matplotlib
    if output_path:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    if not elastic_data or len(elastic_data) < 2:
        return ""

    loads = np.array([p[0] for p in elastic_data])  # kN
    deformations = np.array([p[1] for p in elastic_data])  # mm

    stress = loads * 1000 / S0  # MPa
    strain = deformations / gauge_length  # mm/mm

    # Linear fit for E
    coeffs = np.polyfit(strain, stress, 1)
    E_fit = coeffs[0] / 1000  # GPa
    stress_fit = np.polyval(coeffs, strain)

    fig, ax = plt.subplots(figsize=(10, 7))

    # Raw data and fit
    ax.plot(strain * 100, stress, "bo-", markersize=8, linewidth=1.5, label="Measured data")
    ax.plot(strain * 100, stress_fit, "r--", linewidth=1.5,
            label=f"Linear fit (E = {E_fit:.1f} GPa)")

    # Annotations
    if yield_stress:
        ax.axhline(y=yield_stress, color="orange", linestyle=":", linewidth=1.5,
                   label=f"Yield strength ReL = {yield_stress} MPa")
    if tensile_strength:
        ax.axhline(y=tensile_strength, color="green", linestyle=":", linewidth=1.5,
                   label=f"Tensile strength Rm = {tensile_strength} MPa")

    ax.set_xlabel("Strain (%)", fontsize=13)
    ax.set_ylabel("Stress (MPa)", fontsize=13)
    ax.set_title(title, fontsize=15, fontweight="bold")
    ax.legend(fontsize=11, loc="upper left")
    ax.grid(True, alpha=0.3)

    # Annotate data points
    for i, (s, e) in enumerate(zip(stress, strain)):
        ax.annotate(
            f"{loads[i]:.0f}kN",
            (e * 100, s),
            textcoords="offset points",
            xytext=(0, 12),
            ha="center",
            fontsize=9,
            color="gray",
        )

    fig.tight_layout()

    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return output_path
    else:
        plt.show()
        return ""

"""Core computation engine for tensile test data analysis."""

import math
from dataclasses import dataclass, field
from .rounding import round_per_gbt228


@dataclass
class TensileResult:
    """Complete results of a tensile test analysis."""

    # Raw inputs
    diameter_measurements: list = field(repr=False)
    gauge_length: float
    elastic_data: list = field(repr=False)
    yield_load: float
    max_load: float
    final_gauge_length: float
    neck_diameters: tuple

    # Calculated dimensions
    d_avg: float = 0.0
    S0: float = 0.0
    S_u: float = 0.0

    # Elastic modulus
    E_avg_method: float = 0.0
    E_fit_method: float = 0.0
    E: float = 0.0  # final rounded value

    # Strength
    ReL: float = 0.0
    Rm: float = 0.0

    # Plasticity
    delta: float = 0.0
    psi: float = 0.0

    # Metadata
    valid: bool = True
    errors: list = field(default_factory=list)

    def report(self) -> str:
        """Generate a formatted text report."""
        if not self.valid:
            return "ERROR: " + "; ".join(self.errors)

        return f"""\
{'='*52}
  金属材料拉伸实验数据处理报告 (GB/T 228.1-2021)
{'='*52}

[1] 试样尺寸
    平均直径 d_avg      = {self.d_avg:.3f} mm
    原始截面积 S0        = {self.S0:.2f} mm^2
    断后最小直径 d_u     = {sum(self.neck_diameters)/2:.2f} mm
    断口截面积 S_u       = {self.S_u:.2f} mm^2

[2] 弹性模量
    平均法 E             = {self.E_avg_method:.1f} GPa
    线性拟合法 E         = {self.E_fit_method:.1f} GPa
    最终取值 E           = {self.E} GPa (修约至4位有效数字)

[3] 强度指标 (修约至 1 MPa)
    下屈服载荷 F_eL      = {self.yield_load:.3f} kN
    下屈服强度 ReL       = {self.ReL} MPa
    最大载荷 F_m         = {self.max_load:.3f} kN
    抗拉强度 Rm          = {self.Rm} MPa
    屈强比 ReL/Rm       = {self.ReL/self.Rm:.3f}

[4] 塑性指标
    断后标距 L1          = {self.final_gauge_length:.2f} mm
    断后伸长率 delta     = {self.delta}% (修约至0.5%)
    断面收缩率 psi       = {self.psi}% (修约至1%)

{'='*52}
"""


def process(
    diameter_measurements: list,
    gauge_length: float = 50.0,
    elastic_data: list = None,
    yield_load: float = None,
    max_load: float = None,
    final_gauge_length: float = None,
    neck_diameters: tuple = None,
    cast_iron: bool = False,
    cast_iron_diameter: float = None,
    cast_iron_max_load: float = None,
) -> TensileResult:
    """Process tensile test raw data and return computed results.

    Args:
        diameter_measurements: List of (d1, d2) tuples per measurement position.
        gauge_length: Original gauge length L0 in mm.
        elastic_data: List of (load_kN, deformation_mm) tuples.
        yield_load: Lower yield load in kN (None for cast iron).
        max_load: Maximum load in kN.
        final_gauge_length: Post-fracture gauge length L1 in mm.
        neck_diameters: (d_0deg, d_90deg) at neck in mm.
        cast_iron: If True, use cast iron analysis (no yield).
        cast_iron_diameter: Cast iron specimen diameter in mm.
        cast_iron_max_load: Cast iron breaking load in kN.

    Returns:
        TensileResult with all computed values.
    """
    result = TensileResult(
        diameter_measurements=diameter_measurements,
        gauge_length=gauge_length,
        elastic_data=elastic_data or [],
        yield_load=yield_load or 0,
        max_load=max_load or 0,
        final_gauge_length=final_gauge_length or 0,
        neck_diameters=neck_diameters or (0, 0),
    )

    try:
        # --- Cross-sectional area ---
        if cast_iron and cast_iron_diameter:
            result.d_avg = cast_iron_diameter
            result.S0 = math.pi * cast_iron_diameter**2 / 4
        else:
            all_d = []
            for pair in diameter_measurements:
                all_d.extend(pair)
            result.d_avg = sum(all_d) / len(all_d)
            result.S0 = math.pi * result.d_avg**2 / 4

        if neck_diameters and all(d > 0 for d in neck_diameters):
            d_u_avg = sum(neck_diameters) / len(neck_diameters)
            result.S_u = math.pi * d_u_avg**2 / 4

        # --- Elastic modulus ---
        if elastic_data and len(elastic_data) >= 2:
            loads = [p[0] for p in elastic_data]
            deformations = [p[1] for p in elastic_data]
            dF = loads[1] - loads[0]  # assume equal increments
            L0 = gauge_length

            # Average method
            E_vals = []
            for i in range(len(deformations) - 1):
                dL = deformations[i + 1] - deformations[i]
                if dL > 0:
                    E_vals.append((dF * 1000 * L0) / (result.S0 * dL) / 1000)
            if E_vals:
                result.E_avg_method = sum(E_vals) / len(E_vals)

            # Linear fitting method
            n = len(loads)
            x_mean = sum(deformations) / n
            y_mean = sum(loads) / n
            ss_xx = sum((x - x_mean) ** 2 for x in deformations)
            ss_xy = sum(
                (deformations[i] - x_mean) * (loads[i] - y_mean) for i in range(n)
            )
            if ss_xx > 0:
                slope = ss_xy / ss_xx  # kN/mm
                result.E_fit_method = (slope * 1000 * L0) / result.S0 / 1000

            # Final E value (use linear fitting)
            result.E = round_per_gbt228(result.E_fit_method, "elastic_modulus")

        # --- Strength ---
        if cast_iron:
            load = cast_iron_max_load or max_load
            result.Rm = round_per_gbt228(load * 1000 / result.S0, "strength")
        else:
            if yield_load and yield_load > 0:
                result.ReL = round_per_gbt228(yield_load * 1000 / result.S0, "strength")
            if max_load and max_load > 0:
                result.Rm = round_per_gbt228(max_load * 1000 / result.S0, "strength")

        # --- Plasticity ---
        if final_gauge_length and final_gauge_length > 0:
            delta_raw = (final_gauge_length - gauge_length) / gauge_length * 100
            result.delta = round_per_gbt228(delta_raw, "elongation")

        if result.S_u > 0:
            psi_raw = (result.S0 - result.S_u) / result.S0 * 100
            result.psi = round_per_gbt228(psi_raw, "reduction_of_area")

    except Exception as e:
        result.valid = False
        result.errors.append(str(e))

    return result

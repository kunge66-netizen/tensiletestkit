# TensileTestKit

[English](#english) | [中文](#chinese)

---

## Chinese

**TensileTestKit** 是一个基于 **GB/T 228.1-2021**（ISO 6892-1:2019, MOD）的金属材料室温拉伸实验数据处理工具。

### 功能

- **弹性模量 E** — 平均法 + 线性拟合法，修约至 4 位有效数字
- **强度指标** — 下屈服强度 ReL、抗拉强度 Rm，修约至 1 MPa
- **塑性指标** — 断后伸长率 δ、断面收缩率 Ψ，按规范修约
- **应力-应变曲线** — matplotlib 绑图，含线性拟合线和强度参考线
- **铸铁支持** — 脆性材料仅计算极限强度 σb
- **CLI + Python API** — 命令行工具 + 编程接口

### 安装

```bash
pip install -e .
```

### 快速开始

**命令行：**
```bash
# 运行内置示例
tensile example

# 从 JSON 文件读取数据
tensile from-json examples/example_data.json

# 生成应力-应变曲线
tensile plot examples/example_data.json -o curve.png
```

**Python API：**
```python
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
print(f"E = {result.E} GPa, ReL = {result.ReL} MPa")
```

### 示例输出

```
====================================================
  金属材料拉伸实验数据处理报告 (GB/T 228.1-2021)
====================================================

[1] 试样尺寸
    平均直径 d_avg      = 9.913 mm
    原始截面积 S0        = 77.18 mm^2

[2] 弹性模量
    平均法 E             = 208.8 GPa
    线性拟合法 E         = 209.2 GPa
    最终取值 E           = 209 GPa

[3] 强度指标 (修约至 1 MPa)
    下屈服强度 ReL       = 357 MPa
    抗拉强度 Rm          = 547 MPa

[4] 塑性指标
    断后伸长率 delta     = 34.0%
    断面收缩率 psi       = 62%
```

### 运行测试

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

### 参考标准

- GB/T 228.1-2021 《金属材料 拉伸试验 第1部分：室温试验方法》

---

## English

**TensileTestKit** — A Python toolkit for processing metallic material tensile test data, conforming to **GB/T 228.1-2021** (modified from ISO 6892-1:2019).

### Features

- **Elastic modulus E** via average method and linear regression
- **Yield & tensile strength** (ReL, Rm) with standard-compliant rounding
- **Elongation (δ) & reduction of area (Ψ)** with proper rounding intervals
- **Stress-strain curve** plotting with matplotlib
- **Cast iron** support (brittle material, ultimate strength only)
- **CLI + Python API**

### Quick Start

```bash
pip install -e .
tensile example
tensile from-json examples/example_data.json
tensile plot examples/example_data.json -o curve.png
```

### License

MIT

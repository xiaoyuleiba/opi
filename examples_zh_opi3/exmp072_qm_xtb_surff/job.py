#!/usr/bin/env python3

"""
对水团簇中的苯酚做 QM/MM 几何优化：QM 区使用 GFN2-xTB，力场使用 SURFF。

使用 SURFF 无需预先准备力场参数：SURFF 在运行时为整个体系构建参数。只需指定 QM 方法
以及属于 QM 区（苯酚）的原子。该团簇的计算成本较低，数秒内就可完成整体优化。
"""

import shutil
import sys
from pathlib import Path

import numpy as np

from opi.core import Calculator
from opi.input.blocks import BlockQmmm
from opi.input.simple_keywords import Opt, Qmmm, Sqm
from opi.input.structures import Structure
from opi.output.core import Output

# > 原子 0–12 为苯酚，属于 QM 区
QM_ATOMS = list(range(13))


def run_exmp072(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(Qmmm.QM_SURFF, Sqm.GFN2_XTB, Opt.L_OPT)
    calc.input.add_blocks(BlockQmmm(qmatoms=QM_ATOMS, charge_total=0))
    calc.input.ncores = 1

    calc.write_input()
    calc.run()

    output = calc.get_output()
    if not output.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output.get_outfile()}")
        print(output.error_message())
        sys.exit(1)
    # << IF 语句结束

    # > 解析 JSON 文件
    output.parse()

    # > 性质文件仅包含 QM 区；完整的优化团簇结构在 job.xyz 中
    optimized = Structure.from_xyz(working_dir / "job.xyz")

    print(f"FINAL QM/MM ENERGY: {output.get_final_energy():.8f} Eh")
    print(f"Optimization steps: {len(output.results_properties.geometries)}")
    # > 苯酚羟基（H 为原子 7）到水分子氧原子的最短氢键
    for label, cluster in (("before", structure), ("after", optimized)):
        coordinates = cluster.get_coordinates()
        water_oxygens = [
            i for i, atom in enumerate(cluster.atoms) if i >= 13 and atom.element.value == "O"
        ]
        h_bond = min(np.linalg.norm(coordinates[i] - coordinates[7]) for i in water_oxygens)
        print(f"Shortest O-H...O(water) distance {label:6s}: {h_bond:.3f} A")

    return output


if __name__ == "__main__":
    run_exmp072()

#!/usr/bin/env python3

"""
用 Dewar–Healy–Stewart（DHS）方法寻找 SN2 反应 Cl- + CH3Br -> CH3Cl + Br- 的过渡态。

DHS 与 NEB 一样，都是双端方法。以反应物复合物和产物复合物为起点，将两个结构相向移动，
直到过渡态被夹在二者之间，再进行过渡态优化。NEB 优化一串图像，而 DHS 只移动两个结构。

DHS 需要充分收敛的端点，因此两个复合物均以优化后的结构提供。使用 GFN2-xTB 可降低计算
成本。此示例只用一个 CPU 核运行，以免启动并行进程的开销超过大量小型能量和梯度计算的用时。
"""

import shutil
import sys
from pathlib import Path

import numpy as np

from opi.core import Calculator
from opi.input.blocks import BlockDhs
from opi.input.simple_keywords import Dhs, Sqm
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp074(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 若未提供结构，从 inp.xyz 读取（复合物是阴离子）
    if structure is None:
        structure = Structure.from_xyz("inp.xyz", charge=-1, multiplicity=1)

    # > 产物结构须与输入文件位于同一目录
    shutil.copy(Path(__file__).parent / "prod.xyz", working_dir / "prod.xyz")

    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(Sqm.NATIVE_GFN2_XTB, Dhs.DHS_TS)
    calc.input.add_blocks(BlockDhs(product="prod.xyz"))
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

    # > 原子顺序：C、H、H、H、Cl、Br
    reactant = structure
    product = Structure.from_xyz(working_dir / "prod.xyz", charge=-1, multiplicity=1)
    ts_guess = Structure.from_xyz(working_dir / "job_DHS_TS.xyz", charge=-1, multiplicity=1)
    ts = output.get_structure()

    print(f"{'':20s} {'d(C-Cl) / A':>12s} {'d(C-Br) / A':>12s}")
    for label, struc in (
        ("Reactant complex", reactant),
        ("DHS TS candidate", ts_guess),
        ("Optimized TS", ts),
        ("Product complex", product),
    ):
        coordinates = struc.get_coordinates()
        d_c_cl = np.linalg.norm(coordinates[4] - coordinates[0])
        d_c_br = np.linalg.norm(coordinates[5] - coordinates[0])
        print(f"{label:20s} {d_c_cl:12.3f} {d_c_br:12.3f}")
    print(f"Energy of the TS: {output.get_final_energy():.8f} Eh")

    return output


if __name__ == "__main__":
    run_exmp074()

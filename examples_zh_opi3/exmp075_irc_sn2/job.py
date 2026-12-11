#!/usr/bin/env python3

"""
SN2 反应 Cl- + CH3Br -> CH3Cl + Br- 的内禀反应坐标（IRC）。

以过渡态为起点，沿最低能量路径向两个方向下坡。完整路径从 ORCA 写出的轨迹文件读取。
追踪这条路径可确认过渡态确实连接反应物复合物和产物复合物。
"""

import shutil
import sys
from pathlib import Path

import numpy as np

from opi.core import Calculator
from opi.input.blocks import BlockIrc
from opi.input.simple_keywords import Irc, Sqm
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp075(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 若未提供结构，从 inp.xyz 读取过渡态（阴离子）
    if structure is None:
        structure = Structure.from_xyz("inp.xyz", charge=-1, multiplicity=1)

    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(Sqm.NATIVE_GFN2_XTB, Irc.IRC)
    # > 向两个方向追踪路径（默认），每个方向最多 50 步
    calc.input.add_blocks(BlockIrc(direction="both", maxiter=50))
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

    # > 读取完整路径：从反向分支的终点到正向分支的终点
    path = Structure.from_trj_xyz(working_dir / "job_IRC_Full_trj.xyz", charge=-1, multiplicity=1)

    # > 原子顺序：C、H、H、H、Cl、Br
    print(f"{'IRC point':>10s} {'d(C-Cl) / A':>12s} {'d(C-Br) / A':>12s}")
    for index, point in enumerate(path):
        coordinates = point.get_coordinates()
        d_c_cl = np.linalg.norm(coordinates[4] - coordinates[0])
        d_c_br = np.linalg.norm(coordinates[5] - coordinates[0])
        print(f"{index:10d} {d_c_cl:12.3f} {d_c_br:12.3f}")

    return output


if __name__ == "__main__":
    run_exmp075()

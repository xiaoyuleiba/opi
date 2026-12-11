#!/usr/bin/env python3

"""
用解析 TD-DFT Hessian 求取 LiH 的激发态几何结构和频率。

ORCA 在 Tamm–Dancoff 近似下提供 TD-DFT 激发态的解析 Hessian。选定激发态后，先优化
其几何结构，再用解析方法计算谐振频率。对基态做相同的分析以供比较。
"""

import shutil
import sys
from pathlib import Path

import numpy as np

from opi.core import Calculator
from opi.input.blocks import BlockTddft
from opi.input.simple_keywords import BasisSet, Dft, Task
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp078(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> tuple[Output, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 1. 基态：几何优化和频率计算
    calc_gs = Calculator(basename="ground", working_dir=working_dir)
    calc_gs.structure = structure
    calc_gs.input.add_simple_keywords(Dft.PBE0, BasisSet.DEF2_SVP, Task.OPT, Task.FREQ)
    calc_gs.input.ncores = 1
    calc_gs.write_input()
    calc_gs.run()

    output_gs = calc_gs.get_output()
    if not output_gs.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_gs.get_outfile()}")
        print(output_gs.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_gs.parse()

    # > 2. 第一单重激发态：几何优化和解析 TDA Hessian
    calc_es = Calculator(basename="excited", working_dir=working_dir)
    calc_es.structure = structure
    calc_es.input.add_simple_keywords(Dft.PBE0, BasisSet.DEF2_SVP, Task.OPT, Task.FREQ)
    calc_es.input.add_blocks(BlockTddft(nroots=1, iroot=1))
    calc_es.input.ncores = 1
    calc_es.write_input()
    calc_es.run()

    output_es = calc_es.get_output()
    if not output_es.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_es.get_outfile()}")
        print(output_es.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_es.parse()

    # > 双原子分子的最后一个振动模式是伸缩振动
    for label, output in (("Ground state", output_gs), ("Excited state", output_es)):
        frequency = list(output.get_frequencies().values())[-1]
        coordinates = output.get_structure().get_coordinates()
        bond_length = np.linalg.norm(coordinates[1] - coordinates[0])
        print(
            f"{label:14s} r(Li-H) = {bond_length:.3f} A, "
            f"frequency = {frequency:7.1f} cm^-1, E = {output.get_final_energy():.8f} Eh"
        )

    return output_gs, output_es


if __name__ == "__main__":
    run_exmp078()

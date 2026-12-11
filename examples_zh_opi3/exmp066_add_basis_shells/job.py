#!/usr/bin/env python3
"""
示例：在 `%basis` 块中显式指定壳层，为某种元素添加基函数。

使用 `BlockBasis` 中的 `addgto` 扩展基组关键词指定的单元素基组。
新增的函数以 `BasisShell` 对象列表给出，每个对象指定角动量，以及各原始高斯函数的
指数和收缩系数。

示例在水分子的 HF/def2-SVP 计算中为氧原子各添加一个 s 型和 p 型弥散函数
（采用 aug-cc-pVDZ 的指数），并与未添加基函数的结果进行比较。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BasisShell, BlockBasis, NewBasis
from opi.input.simple_keywords import BasisSet, Method, Scf, Task
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.element import Element


def run_exmp066(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 1. 仅用 def2-SVP 基组进行基准计算
    calc_ref = Calculator(basename="job_ref", working_dir=working_dir)
    calc_ref.structure = structure
    calc_ref.input.add_simple_keywords(Scf.NOAUTOSTART, Method.HF, BasisSet.DEF2_SVP, Task.SP)

    calc_ref.write_input()
    calc_ref.run()

    output_ref = calc_ref.get_output()
    if not output_ref.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_ref.get_outfile()}")
        print(output_ref.error_message())
        sys.exit(1)
    # << IF 语句结束

    # > 解析 JSON 文件
    output_ref.parse()

    # > 2. 在相同的计算中为氧各加一个 s 型和 p 型弥散壳层。此处每个壳层
    # > 都是一个原始高斯函数，用（指数，收缩系数）给出。收缩壳层则包含
    # > 多个原始高斯函数。
    diffuse_shells = [
        BasisShell(angmom="s", primitives=[(0.07896, 1.0)]),
        BasisShell(angmom="p", primitives=[(0.06856, 1.0)]),
    ]
    # > `addgto` 将壳层加到关键词指定的基组上；`newgto` 会替换该基组
    block = BlockBasis(addgto=NewBasis(element=Element.OXYGEN, shells=diffuse_shells))
    print("BASIS BLOCK")
    print(block.format_orca())

    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(Scf.NOAUTOSTART, Method.HF, BasisSet.DEF2_SVP, Task.SP)
    calc.input.add_blocks(block)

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

    print("NUMBER OF BASIS FUNCTIONS (def2-SVP, def2-SVP + diffuse on O)")
    print(output_ref.get_nbf(), output.get_nbf())
    print("FINAL SINGLE POINT ENERGY (def2-SVP, def2-SVP + diffuse on O)")
    print(output_ref.get_final_energy(), output.get_final_energy())

    return output


if __name__ == "__main__":
    run_exmp066()

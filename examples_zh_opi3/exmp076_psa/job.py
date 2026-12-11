#!/usr/bin/env python3

"""
甲醇的极性表面积（PSA）。

极性表面积在根据 C-PCM 原子半径构建的分子空腔上计算。默认极性原子为 O、N 及与它们
相连的氢原子，但也可选择其他元素或原子。程序同时输出非极性表面积。两个数值均通过
`Output.get_polar_surface_area()` 从输出文件中读取。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockMethod, MethodPsa
from opi.input.simple_keywords import BasisSet, Method
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp076(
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
    calc.input.add_simple_keywords(Method.HF, BasisSet.DEF2_SVP)
    calc.input.add_blocks(BlockMethod(psa=MethodPsa(dopsa=True, printnonpsa=True)))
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

    psa = output.get_polar_surface_area()
    non_psa = output.get_polar_surface_area(nonpolar=True)
    print("Polar surface area per atom (A^2):")
    for index, area in psa.items():
        print(f"  {structure.atoms[index].element.value}{index:<3d} {area:10.3f}")
    print(f"Total PSA:     {sum(psa.values()):10.3f} A^2")
    print(f"Total non-PSA: {sum(non_psa.values()):10.3f} A^2")

    return output


if __name__ == "__main__":
    run_exmp076()

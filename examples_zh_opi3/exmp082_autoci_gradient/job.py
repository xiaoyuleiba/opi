#!/usr/bin/env python3

"""
使用 AUTOCI 模块计算氟化氢的解析 CCSD(T) 梯度。

AUTOCI 为多种 CI、耦合簇和微扰理论方法提供解析核梯度，可用于几何优化等任务。
由于这些方法计算开销较大，示例选用小分子。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.simple_keywords import BasisSet, Scf, Task, Wft
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp082(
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
    calc.input.add_simple_keywords(
        Wft.AUTOCI_CCSD_T, BasisSet.CC_PVDZ, Scf.VERYTIGHTSCF, Task.ENGRAD
    )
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

    print(f"CCSD(T) energy: {output.get_final_energy():.10f} Eh")
    print("CCSD(T) gradient (Eh/bohr):")
    gradient = output.get_gradient()
    for atom, i in zip(structure.atoms, range(0, len(gradient), 3)):
        x, y, z = gradient[i : i + 3]
        print(f"  {atom.element.value:2s} {x:14.8f} {y:14.8f} {z:14.8f}")

    return output


if __name__ == "__main__":
    run_exmp082()

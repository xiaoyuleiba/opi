#!/usr/bin/env python3

"""
使用 AUTOCI 模块计算氟化氢的 CCSD(T) NMR 屏蔽常数。

基于弛豫 CCSD(T) 密度计算 NMR 屏蔽常数。性质文件包含 Hartree–Fock 参考态和 CCSD(T)
的屏蔽常数，两组一并输出以供比较。精确的屏蔽常数需要比这个快速示例更大的基组及更严格
的收敛阈值。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockAutoCI
from opi.input.simple_keywords import Approximation, BasisSet, Property, Scf, Wft
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp083(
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
        Wft.AUTOCI_CCSD_T,
        Property.NMR,
        Approximation.NOFROZENCORE,
        BasisSet.PCSSEG_1,
        Scf.VERYTIGHTSCF,
    )
    calc.input.add_blocks(BlockAutoCI(density="relaxed"))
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

    # > 各原子核在 HF 参考态（"SCF"）以及 CCSD(T)（"AUTOCI"）下的各向同性屏蔽常数
    print(f"{'Method':8s} {'Nucleus':>8s} {'Isotropic shielding / ppm':>26s}")
    for shielding in output.get_chemical_shift():
        for nucleus, sigma in zip(shielding.nuc, shielding.siso):
            element = structure.atoms[nucleus].element.value
            print(f"{shielding.method:8s} {element + str(nucleus):>8s} {sigma:26.3f}")

    return output


if __name__ == "__main__":
    run_exmp083()

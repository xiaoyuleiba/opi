#!/usr/bin/env python3

"""
针对 N2，在 CASSCF 基础上应用多组态对密度泛函理论（MC-PDFT）。

CAS-DFT 方法利用同点对密度的密度泛函，为 CASSCF 波函数加入动态相关。为 CASSCF 计算
添加 CAS-DFT 泛函（`CasDft` 关键词组）即可选用这些方法。可用的方法包括转换型和复数
转换型 MC-PDFT 泛函、短程 DFT 和 CI-DFT 的各种形式。

此处的 CASSCF 对三个单重态和两个三重态做态平均，同时列出所有态的 MC-PDFT 能量以及
激发能。计算的最终能量仍是 CASSCF 能量；用 `Output.get_mcpdft_states()` 读取 MC-PDFT 能量。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockCasscf
from opi.input.simple_keywords import AuxBasisSet, BasisSet, CasDft, Scf
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_EV


def run_exmp089(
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
    calc.input.add_simple_keywords(Scf.TRAH, CasDft.CTPBE, BasisSet.CC_PVDZ, AuxBasisSet.AUTOAUX)
    calc.input.add_blocks(BlockCasscf(nel=6, norb=6, mult=[1, 3], nroots=[3, 2]))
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

    print(f"CASSCF(6,6) energy (state average): {output.get_final_energy():.8f} Eh")

    # > 各态的 MC-PDFT 能量及相对于最低能态的激发能
    states = output.get_mcpdft_states()
    lowest = min(state.energy for state in states)
    print("\nMC-PDFT (ctPBE) states")
    print(f"{'mult':>4s} {'root':>4s} {'energy / Eh':>16s} {'dE / eV':>8s}")
    for state in states:
        excitation = (state.energy - lowest) * AU_TO_EV
        print(f"{state.mult:4d} {state.root:4d} {state.energy:16.8f} {excitation:8.3f}")

    return output


if __name__ == "__main__":
    run_exmp089()

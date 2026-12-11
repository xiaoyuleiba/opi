#!/usr/bin/env python3

"""
用 CASSCF 线性响应（MC-RPA）计算 OH 自由基的激发能。

MC-RPA 以 CASSCF 波函数的线性响应计算激发态，并计入轨道弛豫。因而对大型开壳层分子，
也能用单个 CASSCF 参考态计算 UV/Vis 和 ECD 光谱。

OH 基态是二重简并的 X 2Pi 态，所以求出的第一根是其第二个分量，激发能约为 0 eV；
再下一根为 A 2Sigma+ 态。从性质文件的吸收光谱读取激发能。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockCasscf, BlockMcrpa
from opi.input.simple_keywords import Approximation, AuxBasisSet, BasisSet
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp093(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 若未提供结构，从 inp.xyz 读取（OH 为双重态自由基）
    if structure is None:
        structure = Structure.from_xyz("inp.xyz", charge=0, multiplicity=2)

    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(BasisSet.DEF2_SVP, AuxBasisSet.DEF2_JK, Approximation.RIJCOSX)
    # > 价层活性空间：O 2s、2p 和 sigma* 轨道，共 7 个电子
    calc.input.add_blocks(BlockCasscf(nel=7, norb=5, mult=2), BlockMcrpa(nroots=4))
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

    # > 第一项为长度表象
    spectrum = output.get_absorption_spectrum()[0]
    print(f"{'Root':>4s} {'Excitation energy / eV':>24s} {'Osc. strength':>14s}")
    for root, (energy, fosc) in enumerate(
        zip(spectrum.energies_ev, spectrum.oscillator_strengths), start=1
    ):
        print(f"{root:4d} {energy:24.3f} {fosc:14.6f}")

    return output


if __name__ == "__main__":
    run_exmp093()

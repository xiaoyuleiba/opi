#!/usr/bin/env python3

"""
以 F2 的 CASSCF 为参考态进行限制性活性空间 CI（RASCI）计算。

RASCI 模块可以以单个组态、RAS 或 ORMAS 空间为参考，对不同等级的激发执行一般的 CI 展开。
此处先对 sigma/sigma* 轨道对做 CASSCF（由 AVAS 给出初始轨道），再执行 MRCISD 型 RAS 展开。
计算单重态和三重态各根，并从性质文件的吸收光谱中读取跃迁数据。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import Avas, AvasSystem, BlockCasscf, BlockRasci, BlockScf
from opi.input.simple_keywords import BasisSet, Scf
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp092(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > sigma/sigma* 轨道对的 AVAS 初猜：两个氟原子的 2p_z（M_L = 0）轨道
    avas = Avas(system=[AvasSystem(shell=[2, 2], l=[1, 1], m_l=[0, 0], center=[0, 1])])

    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(BasisSet.CC_PVDZ, Scf.VERYTIGHTSCF)
    calc.input.add_blocks(
        BlockScf(avas=avas),
        BlockCasscf(nel=2, norb=2, mult=1, cistep="csfci", trafostep="exact"),
        # > 对三个单重态和三个三重态执行 MRCISD 型 RAS 展开
        BlockRasci(refs="RAS(14: 6 2 / 2 / 18 2)", mult=[1, 3], nroots=[3, 3], cistep="accci"),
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

    print(f"RASCI ground-state energy: {output.get_final_energy():.8f} Eh")
    # > 从单重基态出发的跃迁（第一项为长度表象）
    spectrum = output.get_absorption_spectrum()[0]
    print(f"{'Final mult.':>11s} {'Excitation energy / eV':>24s}")
    for (_, mult_final), energy in zip(spectrum.multiplicities, spectrum.energies_ev):
        print(f"{int(mult_final):11d} {energy:24.3f}")

    return output


if __name__ == "__main__":
    run_exmp092()

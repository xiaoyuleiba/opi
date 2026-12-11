#!/usr/bin/env python3

"""
计算隐式水（C-PCM）中水分子的 DLPNO-CCSD(T) 能量。

C-PCM 可与 (DLPNO-)CCSD 联用。溶剂与相关波函数之间的耦合有多种处理方案。最终能量
同时包含溶剂对参考态和相关能的影响。与气相计算比较即可得到溶剂化能。两次计算均使用
TightPNO/2026 阈值；对闭壳层分子而言，这些阈值比 TightPNO 更精确。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockCpcm
from opi.input.simple_keywords import (
    AuxBasisSet,
    BasisSet,
    Dlpno,
    Scf,
    SolvationModel,
    Solvent,
    Wft,
)
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_KCAL


def run_exmp081(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> tuple[Output, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 1. 气相 DLPNO-CCSD(T) 计算
    calc_gas = Calculator(basename="gas", working_dir=working_dir)
    calc_gas.structure = structure
    calc_gas.input.add_simple_keywords(
        Wft.DLPNO_CCSD_T,
        Dlpno.TIGHTPNO_2026,
        BasisSet.DEF2_SVP,
        AuxBasisSet.DEF2_SVP_C,
        Scf.TIGHTSCF,
    )
    calc_gas.input.ncores = 1
    calc_gas.write_input()
    calc_gas.run()

    output_gas = calc_gas.get_output()
    if not output_gas.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_gas.get_outfile()}")
        print(output_gas.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_gas.parse()

    # > 2. 用 PTES 方案进行水溶剂中的 DLPNO-CCSD(T) 计算
    calc_solv = Calculator(basename="cpcm", working_dir=working_dir)
    calc_solv.structure = structure
    calc_solv.input.add_simple_keywords(
        Wft.DLPNO_CCSD_T,
        Dlpno.TIGHTPNO_2026,
        BasisSet.DEF2_SVP,
        AuxBasisSet.DEF2_SVP_C,
        Scf.TIGHTSCF,
        SolvationModel.CPCM(Solvent.WATER),
    )
    calc_solv.input.add_blocks(BlockCpcm(cpcmccm=2))
    calc_solv.input.ncores = 1
    calc_solv.write_input()
    calc_solv.run()

    output_solv = calc_solv.get_output()
    if not output_solv.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_solv.get_outfile()}")
        print(output_solv.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_solv.parse()

    e_gas = output_gas.get_final_energy()
    e_solv = output_solv.get_final_energy()
    print(f"DLPNO-CCSD(T) energy, gas phase:  {e_gas:16.10f} Eh")
    print(f"DLPNO-CCSD(T) energy, C-PCM(water): {e_solv:16.10f} Eh")
    print(f"Solvation energy: {(e_solv - e_gas) * AU_TO_KCAL:.2f} kcal/mol")

    return output_gas, output_solv


if __name__ == "__main__":
    run_exmp081()

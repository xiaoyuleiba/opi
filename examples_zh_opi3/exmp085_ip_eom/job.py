#!/usr/bin/env python3

"""
用开壳层 IP-EOM-DLPNO-CCSD 计算 OH 自由基的电离能。

对于开壳层分子，IP-EOM-CCSD 可移除一个 α 或 β 电子，因此分别计算两种情况。采用
基于准限制性轨道的开壳层 DLPNO 方法。从性质文件读取电离能，等于电离态能量减去
DLPNO-CCSD 基态能量。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockMdci
from opi.input.simple_keywords import AuxBasisSet, BasisSet, Scf, ShellType, Wft
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_EV


def run_exmp085(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> dict[str, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 若未提供结构，从 inp.xyz 读取（OH 为双重态自由基）
    if structure is None:
        structure = Structure.from_xyz("inp.xyz", charge=0, multiplicity=2)

    outputs: dict[str, Output] = {}
    for spin in ("alpha", "beta"):
        calc = Calculator(basename=spin, working_dir=working_dir)
        calc.structure = structure
        calc.input.add_simple_keywords(
            ShellType.UHF,
            Wft.IP_EOM_DLPNO_CCSD,
            BasisSet.AUG_CC_PVDZ,
            AuxBasisSet.AUG_CC_PVDZ_C,
            Scf.TIGHTSCF,
        )
        # > 移除指定自旋的电子
        calc.input.add_blocks(
            BlockMdci(nroots=3, useqros=True, doalpha=spin == "alpha", dobeta=spin == "beta")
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
        output.parse()
        outputs[spin] = output

    for spin, output in outputs.items():
        energies = output.get_energies()
        e_ccsd = next(e for e in energies.values() if e.method.startswith("MDCI")).energy
        ionization_energy = (output.get_final_energy() - e_ccsd) * AU_TO_EV
        print(f"Lowest ionization energy ({spin} electron): {ionization_energy:6.2f} eV")

    return outputs


if __name__ == "__main__":
    run_exmp085()

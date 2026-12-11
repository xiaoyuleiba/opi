#!/usr/bin/env python3

"""
用 STEOM-CCSD 计算闭壳层和开壳层分子的激发能。

1. 对 CO 使用 DLPNO-STEOM-CCSD，即将 STEOM-CCSD 与 DLPNO 近似结合，需要辅助基组。
2. 对 NO 自由基，在 UHF 参考态的基础上用 STEOM-CCSD 计算氮和氧的 K 边芯激发。
   分别为两个自旋通道选择芯轨道，通过芯–价分离将激发限定为从芯轨道出发的跃迁。

从性质文件读取所请求各态的激发能。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockMdci
from opi.input.simple_keywords import (
    Approximation,
    AuxBasisSet,
    BasisSet,
    Miscellaneous,
    Scf,
    ShellType,
    Wft,
)
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_EV


def run_exmp084(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> dict[str, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 若未提供结构，从 inp.xyz 读取（CO）
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")
    # > NO 自由基为双重态
    radical = Structure.from_xyz(Path(__file__).parent / "no.xyz", charge=0, multiplicity=2)

    # > 1. 对闭壳层分子进行 DLPNO-STEOM-CCSD 计算
    calc_closed = Calculator(basename="closed_shell", working_dir=working_dir)
    calc_closed.structure = structure
    calc_closed.input.add_simple_keywords(
        Wft.STEOM_DLPNO_CCSD, BasisSet.DEF2_SVP, AuxBasisSet.AUTOAUX, Scf.TIGHTSCF
    )
    calc_closed.input.add_blocks(BlockMdci(nroots=3))
    calc_closed.input.ncores = 1
    calc_closed.write_input()
    calc_closed.run()

    output_closed = calc_closed.get_output()
    if not output_closed.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_closed.get_outfile()}")
        print(output_closed.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_closed.parse()

    # > 2. 对开壳层分子，在 UHF 参考态的基础上用 STEOM-CCSD 计算芯激发。
    # > 两个自旋通道均指定芯轨道 0（N 1s）和 1（O 1s）。
    calc_open = Calculator(basename="open_shell", working_dir=working_dir)
    calc_open.structure = radical
    calc_open.input.add_simple_keywords(
        ShellType.UHF,
        Wft.STEOM_CCSD,
        BasisSet.CC_PCVDZ,
        Scf.EXTREMESCF,
        Approximation.NOFROZENCORE,
        Miscellaneous.USESYM,
    )
    calc_open.input.add_blocks(
        BlockMdci(nroots=10, docvs=True, docore=True, coreorb={0: [0, 1], 1: [0, 1]})
    )
    calc_open.input.ncores = 1
    calc_open.write_input()
    calc_open.run()

    output_open = calc_open.get_output()
    if not output_open.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_open.get_outfile()}")
        print(output_open.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_open.parse()

    outputs = {"CO, DLPNO-STEOM-CCSD": output_closed, "NO, core STEOM-CCSD": output_open}
    for label, output in outputs.items():
        steom = output.results_properties.geometries[0].steom
        print(label)
        for root, energy in enumerate(steom.excitationenergies[0], start=1):
            print(f"  root {root}: {energy * AU_TO_EV:8.3f} eV")

    return outputs


if __name__ == "__main__":
    run_exmp084()

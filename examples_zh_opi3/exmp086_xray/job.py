#!/usr/bin/env python3

"""
用耦合簇方法模拟 CO 的 X 射线光谱。

1. 用 IP-EOM-DLPNO-CCSD 计算 X 射线光电子能谱（XPS）所需的芯电离能。
   将一个芯电子从分子中移除，分别针对 O 1s 和 C 1s 轨道各做一次计算。
2. 用 STEOM-CCSD 计算氧 K 边 X 射线吸收光谱（XAS）的芯激发能。
   将一个芯电子提升到未占据轨道，分子保持中性。

芯能级与价能级相差数百 eV。因此两种计算均使用芯–价分离直接求取芯激发或芯电离态，
且把芯电子纳入电子相关处理。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockMdci
from opi.input.simple_keywords import Approximation, AuxBasisSet, BasisSet, Scf, Wft
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_EV

# > 各吸收边对应的芯轨道索引
CORE_ORBITALS = {"O 1s": 0, "C 1s": 1}


def run_exmp086(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> dict[str, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    outputs: dict[str, Output] = {}

    # > 1. XPS：用 IP-EOM-DLPNO-CCSD 计算芯电离，每个芯轨道各做一次
    for edge, core_orbital in CORE_ORBITALS.items():
        calc = Calculator(basename=f"xps_{edge[0].lower()}1s", working_dir=working_dir)
        calc.structure = structure
        calc.input.add_simple_keywords(
            Wft.IP_EOM_DLPNO_CCSD,
            BasisSet.CC_PVDZ,
            AuxBasisSet.CC_PVDZ_C,
            Scf.EXTREMESCF,
            Approximation.NOFROZENCORE,
        )
        calc.input.add_blocks(
            BlockMdci(nroots=1, docvs=True, docore=True, coreorb={0: core_orbital})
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
        outputs[f"XPS {edge}"] = output

    # > 2. XAS：用 STEOM-CCSD 计算从 O 1s 轨道出发的芯激发
    calc = Calculator(basename="xas_o1s", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(
        Wft.STEOM_CCSD, BasisSet.CC_PCVDZ, Scf.EXTREMESCF, Approximation.NOFROZENCORE
    )
    calc.input.add_blocks(
        BlockMdci(
            nroots=3,
            followcis=True,
            dosimpledens=False,
            docvs=True,
            docore=True,
            coreorb={0: [0, 0]},
        )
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
    outputs["XAS O K-edge"] = output

    for edge in CORE_ORBITALS:
        output = outputs[f"XPS {edge}"]
        energies = output.get_energies()
        e_ccsd = next(e for e in energies.values() if e.method.startswith("MDCI")).energy
        ionization_energy = (output.get_final_energy() - e_ccsd) * AU_TO_EV
        print(f"XPS {edge} ionization energy: {ionization_energy:8.2f} eV")

    steom = outputs["XAS O K-edge"].results_properties.geometries[0].steom
    print("XAS O K-edge excitation energies:")
    for root, energy in enumerate(steom.excitationenergies[0], start=1):
        print(f"  root {root}: {energy * AU_TO_EV:8.2f} eV")

    return outputs


if __name__ == "__main__":
    run_exmp086()

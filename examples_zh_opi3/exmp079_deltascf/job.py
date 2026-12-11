#!/usr/bin/env python3

"""
用自旋纯化的 DeltaSCF 计算甲醛激发能。

DeltaSCF 通过将 SCF 收敛到不遵循构造原理的占据态来描述激发态，这个态通常对应电子能量的
鞍点。从基态轨道出发，根据轨道能量差选取能量最低的若干单激发。对每个激发做两次计算，
分别收敛到单激发的自旋混合占据态和对应的三重态。自旋混合态破坏了自旋对称性，因此用
自旋纯化公式求单重态能量：E(singlet) = 2 E(mixed) - E(triplet)。

占据情况以相对于前线轨道的位置给出，例如 HOMO→LUMO 对应 ``AlphaConf 0,1``，
HOMO-1→LUMO 对应 ``AlphaConf 0,1,1``。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockScf
from opi.input.simple_keywords import BasisSet, Dft, Scf, ShellType
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_EV

# > 计算的激发数
NROOTS = 3


def run_calc(
    basename: str,
    structure: Structure,
    working_dir: Path,
    *,
    multiplicity: int = 1,
    scf: BlockScf | None = None,
    moinp: Path | None = None,
) -> Output:
    calc = Calculator(basename=basename, working_dir=working_dir)
    calc.structure = Structure(atoms=structure.atoms, charge=0, multiplicity=multiplicity)
    calc.input.add_simple_keywords(Dft.PBE, BasisSet.DEF2_SVP, ShellType.UKS)
    if scf is not None:
        calc.input.add_simple_keywords(Scf.DELTASCF, Scf.FRSOSCF)
        calc.input.add_blocks(scf)
    if moinp is not None:
        calc.input.add_simple_keywords(Scf.MOREAD)
        calc.input.moinp = moinp
    calc.input.ncores = 4
    calc.write_input()
    calc.run()

    output = calc.get_output()
    if not output.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output.get_outfile()}")
        print(output.error_message())
        sys.exit(1)
    # << IF 语句结束
    output.parse()
    return output


def run_exmp079(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> list[tuple[str, float, float]]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 1. 基态
    output_gs = run_calc("gs", structure, working_dir)
    e_gs = output_gs.get_final_energy()
    gs_gbw = working_dir / "gs.gbw"

    # > 2. 选取轨道能差最小的单激发：占据轨道 (HOMO-i) →
    # > 虚轨道 (LUMO+j)，按轨道能量差排序
    mos = output_gs.get_mos()["alpha"]
    homo = output_gs.get_homo().index
    pairs = [
        (mos[a].orbitalenergy - mos[i].orbitalenergy, homo - i, a - homo - 1)
        for i in range(homo + 1)
        for a in range(homo + 1, len(mos))
    ]
    excitations = [(i, j) for _, i, j in sorted(pairs)[:NROOTS]]

    results = []
    for i, j in excitations:
        label = f"HOMO-{i}->LUMO+{j}"
        # > 3. 自旋混合态：将 α 电子从 HOMO-i 移到 LUMO+j
        alphaconf = [0] + [1] * i + [0] * j + [1]
        output_mixed = run_calc(
            f"mixed_{i}_{j}",
            structure,
            working_dir,
            scf=BlockScf(alphaconf=alphaconf, domom=False),
            moinp=gs_gbw,
        )

        # > 4. 三重态：按构造原理填充的三重态中，α 电子占据 LUMO，β 电子腾空 HOMO，
        # > 因此只需指定偏离该构型的占据变化
        scf_triplet = None
        if i > 0 or j > 0:
            scf_triplet = BlockScf(domom=False)
            if j > 0:
                scf_triplet.alphaconf = [0] + [0] * (j - 1) + [1]
            if i > 0:
                scf_triplet.betaconf = [0] + [1] * i
        output_triplet = run_calc(
            f"triplet_{i}_{j}",
            structure,
            working_dir,
            multiplicity=3,
            scf=scf_triplet,
            moinp=gs_gbw,
        )

        e_mixed = output_mixed.get_final_energy()
        e_triplet = output_triplet.get_final_energy()
        e_singlet = 2 * e_mixed - e_triplet
        results.append((label, (e_singlet - e_gs) * AU_TO_EV, (e_triplet - e_gs) * AU_TO_EV))

    print(f"{'Excitation':<18} {'Singlet / eV':>13} {'Triplet / eV':>13}")
    for label, singlet, triplet in results:
        print(f"{label:<18} {singlet:13.3f} {triplet:13.3f}")

    return results


if __name__ == "__main__":
    run_exmp079()

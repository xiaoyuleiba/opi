#!/usr/bin/env python3

"""
利用 CASSCF 轨道相关分析选择活性空间。

每次 CASSCF 计算结束后，ORCA 输出各活性轨道的单轨道熵以及各对活性轨道间的相互关联。
熵较大的轨道与活性空间内其余轨道强烈纠缠。熵接近零的轨道对静态相关没有贡献，可以移除。

对键长拉伸的 N2，流程如下：

1. 执行全价 CASSCF。对更大的体系，这一步的活性空间较大，可使用近似 CI 求解器。
2. 保留单轨道熵超过阈值的轨道。移除的轨道几乎都是双占据（改为非活性轨道）
   或接近空占据（改为虚轨道）。
3. 以第 1 步得到的轨道为初猜，在缩小后的活性空间中执行 CASSCF。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockCasscf
from opi.input.simple_keywords import BasisSet, Scf
from opi.input.structures import Structure
from opi.output.core import Output

# > 单轨道熵低于此阈值的轨道将从活性空间移除
ENTROPY_THRESHOLD = 0.1


def run_exmp088(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> tuple[Output, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 1. 全价 CASSCF(10,8)
    calc_large = Calculator(basename="cas_10_8", working_dir=working_dir)
    calc_large.structure = structure
    calc_large.input.add_simple_keywords(BasisSet.CC_PVDZ)
    calc_large.input.add_blocks(BlockCasscf(nel=10, norb=8, mult=1))
    calc_large.input.ncores = 1
    calc_large.write_input()
    calc_large.run()

    output_large = calc_large.get_output()
    if not output_large.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_large.get_outfile()}")
        print(output_large.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_large.parse()

    # > 2. 按单轨道熵选择活性轨道
    entropies = output_large.get_casscf_orbital_entropies()
    mutual_correlation = output_large.get_casscf_mutual_correlation()
    # > 活性轨道的自然占据数（第一个活性轨道排在
    # > 双占据的非活性轨道之后）
    occupations = [mo.occupancy for mo in output_large.get_mos()["mo"]]
    n_inactive = occupations.index(next(occ for occ in occupations if occ < 2.0))
    active_occupations = occupations[n_inactive : n_inactive + len(entropies)]

    print(f"{'Orbital':>7s} {'Occupation':>11s} {'Entropy':>9s} {'Max. mutual corr.':>18s}")
    for orbital, entropy in entropies.items():
        print(
            f"{orbital:7d} {active_occupations[orbital]:11.4f} {entropy:9.4f} "
            f"{mutual_correlation[orbital].max():18.4f}"
        )

    selected = [orbital for orbital, entropy in entropies.items() if entropy > ENTROPY_THRESHOLD]
    # > 被移除且占据数接近 2 的轨道变为非活性轨道，并从活性空间移除两个电子
    n_dropped_occupied = sum(
        1 for orbital in entropies if orbital not in selected and active_occupations[orbital] > 1.0
    )
    nel = 10 - 2 * n_dropped_occupied
    norb = len(selected)
    print(f"Selected orbitals {selected} -> CAS({nel},{norb})")

    # > 3. 以 CASSCF(10,8) 轨道为初猜，在选定的活性空间中执行 CASSCF。
    # > 自然轨道按占据数排序，所选轨道因此连续排列。
    calc_small = Calculator(basename=f"cas_{nel}_{norb}", working_dir=working_dir)
    calc_small.structure = structure
    calc_small.input.add_simple_keywords(BasisSet.CC_PVDZ, Scf.MOREAD)
    calc_small.input.moinp = working_dir / "cas_10_8.gbw"
    calc_small.input.add_blocks(BlockCasscf(nel=nel, norb=norb, mult=1))
    calc_small.input.ncores = 1
    calc_small.write_input()
    calc_small.run()

    output_small = calc_small.get_output()
    if not output_small.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_small.get_outfile()}")
        print(output_small.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_small.parse()

    print(f"CASSCF(10,8) energy:        {output_large.get_final_energy():.8f} Eh")
    print(f"CASSCF({nel},{norb}) energy:         {output_small.get_final_energy():.8f} Eh")

    return output_large, output_small


if __name__ == "__main__":
    run_exmp088()

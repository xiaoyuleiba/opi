#!/usr/bin/env python3

"""
用原子价轨道活性空间（AVAS）方法构造活性空间，再进行 CASSCF 计算。

AVAS 旋转初始轨道，使其与最小基组中的目标原子轨道尽可能重叠，再将重叠足够大的轨道
纳入活性空间。除非为 CASSCF 显式给出，否则 AVAS 自行确定活性电子数和活性轨道数。
这里展示两个典型应用：

1. 过渡金属配合物的 3d 壳层：选取金属所有 3d 轨道作为目标。对四面体 [CoCl4]2-，
   由此得到 CAS(7,5)，并对四重态配体场的各个电子态做态平均 CASSCF。
2. 有机分子的 π 体系：选取碳原子的 pz 轨道作为目标。对位于 xy 平面内的苯，
   由此得到 π 活性空间 CAS(6,6)。

根据 CASSCF 自然轨道的占据数识别 AVAS 所选的活性空间：活性轨道的占据数为分数。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import Avas, AvasSystem, BlockCasscf, BlockScf
from opi.input.simple_keywords import Avas as AvasKeyword
from opi.input.simple_keywords import BasisSet, Scf
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp087(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> tuple[Output, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 若未提供结构，从 inp.xyz 读取配合物 [CoCl4]2-；多重度为四
    if structure is None:
        structure = Structure.from_xyz("inp.xyz", charge=-2, multiplicity=4)
    benzene = Structure.from_xyz(Path(__file__).parent / "benzene.xyz")

    # > 1. 用简单关键词选择钴配合物的 3d 轨道
    calc_metal = Calculator(basename="cocl4", working_dir=working_dir)
    calc_metal.structure = structure
    calc_metal.input.add_simple_keywords(
        AvasKeyword.AVAS_VALENCE_D, BasisSet.DEF2_SVP, Scf.TIGHTSCF
    )
    # > 不指定 NEl 和 NOrb，由 AVAS 确定活性空间
    calc_metal.input.add_blocks(BlockCasscf(mult=4, nroots=10))
    calc_metal.input.ncores = 1
    calc_metal.write_input()
    calc_metal.run()

    output_metal = calc_metal.get_output()
    if not output_metal.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_metal.get_outfile()}")
        print(output_metal.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_metal.parse()

    # > 2. 苯的 π 轨道：六个碳原子（0–5）的 pz 轨道（Shell 2，L 1，M_L 0）
    avas = Avas(
        system=[AvasSystem(shell=[2] * 6, l=[1] * 6, m_l=[0] * 6, center=[0, 1, 2, 3, 4, 5])]
    )
    calc_pi = Calculator(basename="benzene", working_dir=working_dir)
    calc_pi.structure = benzene
    calc_pi.input.add_simple_keywords(BasisSet.DEF2_SVP)
    calc_pi.input.add_blocks(BlockScf(avas=avas), BlockCasscf(mult=1))
    calc_pi.input.ncores = 1
    calc_pi.write_input()
    calc_pi.run()

    output_pi = calc_pi.get_output()
    if not output_pi.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_pi.get_outfile()}")
        print(output_pi.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_pi.parse()

    # > 活性自然轨道的占据数为分数
    for label, output in (("[CoCl4]2- (3d)", output_metal), ("Benzene (pi)", output_pi)):
        active = [mo.occupancy for mo in output.get_mos()["mo"] if 0.0 < mo.occupancy < 2.0]
        print(f"{label:15s} AVAS active space: CAS({round(sum(active))},{len(active)})")
        print(f"{'':15s} natural occupations:", " ".join(f"{occ:.3f}" for occ in active))

    return output_metal, output_pi


if __name__ == "__main__":
    run_exmp087()

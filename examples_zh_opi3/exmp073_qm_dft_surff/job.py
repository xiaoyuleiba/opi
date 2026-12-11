#!/usr/bin/env python3

"""
对水团簇中的苯酚做 QM/MM 单点计算：QM 区使用 r2SCAN-3c，力场使用 SURFF。

设置与采用 GFN2-xTB 的 QM/MM 优化相同，但在 QM 区改用 DFT。周围水分子的点电荷
使 QM 区发生极化（静电嵌入）。输出包含 QM 区的 DFT 能量以及 QM/MM 总能量。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockQmmm
from opi.input.simple_keywords import Dft, Qmmm
from opi.input.structures import Structure
from opi.output.core import Output

# > 原子 0–12 为苯酚
QM_ATOMS = list(range(13))


def run_exmp073(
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
    calc.input.add_simple_keywords(Qmmm.QM_SURFF, Dft.R2SCAN_3C)
    calc.input.add_blocks(BlockQmmm(qmatoms=QM_ATOMS, charge_total=0))
    calc.input.ncores = 4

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

    # > 性质文件记录 QM 区在 MM 电荷场中的 DFT 能量，
    # > 以及 QM/MM 总能量
    dft_energy = output.results_properties.geometries[0].dft_energy
    print(f"QM energy (r2SCAN-3c, embedded): {dft_energy.finalen:.8f} Eh")
    print(f"FINAL QM/MM ENERGY:               {output.get_final_energy():.8f} Eh")
    dipole = output.get_dipole()[0]
    print(f"Dipole moment of the QM region:   {dipole.dipolemagnitude:.4f} a.u.")

    return output


if __name__ == "__main__":
    run_exmp073()

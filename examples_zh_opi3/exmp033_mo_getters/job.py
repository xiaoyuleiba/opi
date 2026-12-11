#!/usr/bin/env python3

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.simple_keywords import BasisSet, Dft, Scf, Task
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp033(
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
    calc.structure.charge = 1
    calc.structure.multiplicity = 2
    calc.input.add_simple_keywords(
        Scf.NOAUTOSTART,
        Dft.PBE0,
        BasisSet.DEF2_SVP,
        Task.SP,
    )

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

    # 检查 SCF 是否收敛
    if output.results_properties.geometries[0].single_point_data.converged:
        print("SCF CONVERGED")
    else:
        print("SCF DID NOT CONVERGE")
        sys.exit(1)

    print(output.get_hftype())
    print(output.get_nelectrons())
    output.get_mos()
    homo_data = output.get_homo()
    lumo_data = output.get_lumo()
    print(f"HOMO {homo_data.index}({homo_data.channel}) energy: {homo_data.orbitalenergy:.8f} Eh")
    print(f"LUMO {lumo_data.index}({lumo_data.channel}) energy: {lumo_data.orbitalenergy:.8f} Eh")
    # > 分别获取 α 和 β 轨道的能隙；限制性计算中后者为 None
    gap_alpha, gap_beta = output.get_hl_gap()
    print(f"HOMO-LUMO gap: alpha {gap_alpha:.2f} eV, beta {gap_beta:.2f} eV")

    return output


if __name__ == "__main__":
    run_exmp033()

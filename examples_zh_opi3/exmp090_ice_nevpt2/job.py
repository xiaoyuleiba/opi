#!/usr/bin/env python3

"""
以 ICE-CI 作为 N2 的 CASSCF 参考态 CI 求解器，再执行 NEVPT2。

活性空间较大时，精确 CASCI 的计算成本过高。迭代组态展开（ICE-CI）通过选态 CI 近似
求解，精度由阈值控制。随后可用该近似参考态进行完全内收缩 NEVPT2。

N2 的全价活性空间足够小，可以精确求解，因此此示例仅演示如何设置。对于更大的活性空间，
应先收敛 ICE-CASSCF，再基于所得轨道运行 NEVPT2。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockCasscf, CasscfCi, CasscfPtSettings
from opi.input.simple_keywords import BasisSet
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp090(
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
    calc.input.add_simple_keywords(BasisSet.CC_PVDZ)
    calc.input.add_blocks(
        BlockCasscf(
            nel=10,
            norb=8,
            mult=1,
            # > 用 ICE-CI 作 CI 求解器，并设置组态生成阈值 TGen
            cistep="ice",
            ci=CasscfCi(tgen=1e-4),
            # > 在 ICE 参考态基础上运行 FIC-NEVPT2
            ptmethod="fic_nevpt2",
            ptsettings=CasscfPtSettings(d4step="fly", casci_approx=True),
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

    # > 解析 JSON 文件
    output.parse()

    energies = output.get_energies()
    e_casscf = next(e for e in energies.values() if e.method == "CASSCF").energy
    print(f"ICE-CASSCF(10,8) energy: {e_casscf:.8f} Eh")
    print(f"FIC-NEVPT2 energy:       {output.get_final_energy():.8f} Eh")

    return output


if __name__ == "__main__":
    run_exmp090()

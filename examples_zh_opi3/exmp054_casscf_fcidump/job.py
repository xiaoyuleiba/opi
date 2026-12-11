#!/usr/bin/env python3

"""
将 CASSCF 计算的活性空间哈密顿量导出为 FCIDUMP 文件，供外部求解器读取。

1. 试运行：建立活性空间后立即导出积分，不优化轨道，也不求解 CI 问题。
   导出的积分以初始轨道为基准，报告的能量仅为芯能量。
2. 完整 CASSCF：导出优化后的 CASSCF 轨道基下的积分。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockCasscf, BlockOutput
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp054(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> dict[str, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    outputs: dict[str, Output] = {}

    # > 1. 试运行：只建立活性空间并导出积分
    calc = Calculator(basename="dryrun", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_blocks(BlockCasscf(nel=2, norb=2, dryrun=True))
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
    outputs["dry run"] = output

    # > 2. 执行完整 CASSCF，导出优化后的轨道基下的积分
    calc = Calculator(basename="casscf", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_blocks(BlockCasscf(nel=2, norb=2), BlockOutput(dumpactints=True))
    calc.input.ncores = 4
    calc.write_input()
    calc.run()

    output = calc.get_output()
    if not output.terminated_normally() or not output.casscf_converged():
        print(f"ORCA calculation failed, see output file: {output.get_outfile()}")
        print(output.error_message())
        sys.exit(1)
    # << IF 语句结束
    output.parse()
    outputs["CASSCF"] = output
    print(f"CASSCF energy: {output.get_final_energy():.8f} Eh")

    # > 解析 FCIDUMP 文件
    for label, output in outputs.items():
        fcidump = output.get_fcidump()
        print(f"{label}: FCIDUMP written to {fcidump.path}")
        print("hcore matrix")
        print(fcidump.hcore_matrix)
        print("ERI tensor")
        print(fcidump.eri_tensor)

    return outputs


if __name__ == "__main__":
    run_exmp054()

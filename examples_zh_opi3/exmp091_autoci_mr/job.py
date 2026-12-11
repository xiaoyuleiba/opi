#!/usr/bin/env python3

"""
在 N2 的 CASSCF 基础上，使用 AUTOCI 模块的多参考相关方法。

AUTOCI 提供内收缩多参考方法，以 CASSCF 的活性空间和各电子态为基础。以下两种方法
使用同一个 CAS(6,6)：

- RIC-MRCCSD：重整化内收缩多参考耦合簇。
- FIC-NEVPTX(SD)：计算至指定阶数的 NEVPT 微扰级数。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockAutoCI, BlockCasscf
from opi.input.simple_keywords import BasisSet
from opi.input.structures import Structure
from opi.output.core import Output

# > AUTOCI 多参考方法及用于选择该方法的 %autoci 块
METHODS = {
    "RIC-MRCCSD": BlockAutoCI(citype="RIC-MRCCSD"),
    "FIC-NEVPT6(SD)": BlockAutoCI(citype="FIC-NEVPTX(SD)", nevptorder=6),
}


def run_exmp091(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> dict[str, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    outputs: dict[str, Output] = {}
    for index, (method, block_autoci) in enumerate(METHODS.items()):
        calc = Calculator(basename=f"method{index}", working_dir=working_dir)
        calc.structure = structure
        calc.input.add_simple_keywords(BasisSet.CC_PVDZ)
        calc.input.add_blocks(BlockCasscf(nel=6, norb=6, mult=1), block_autoci)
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
        outputs[method] = output

    # > 各次计算中的 CASSCF 参考能量相同，取其最终能量，
    # > 因为后续运行 AUTOCI 时，ORCA 不保存参考态的各根能量。
    casscf = outputs["RIC-MRCCSD"].get_energies()
    e_casscf = next(e for e in casscf.values() if e.method == "CASSCF").finalenergy
    print(f"{'Method':16s} {'Energy / Eh':>16s} {'E(corr) / Eh':>14s}")
    print(f"{'CASSCF(6,6)':16s} {e_casscf:16.8f}")
    for method, output in outputs.items():
        energy = output.get_final_energy()
        print(f"{method:16s} {energy:16.8f} {energy - e_casscf:14.8f}")

    return outputs


if __name__ == "__main__":
    run_exmp091()

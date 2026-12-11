#!/usr/bin/env python3

"""
使用 COACH 泛函计算苯的电离势，比较 RIJCOSX 与 RIJK。

COACH 是含自身非局域校正和色散校正的长程分离杂化 meta-GGA 泛函。作为杂化泛函，
它需要计算库仑积分和交换积分。本示例用两种近似：RIJCOSX（库仑项用 RI，交换项用
球链近似）与 RIJK（两项都用 RI）。

两种近似均计算中性分子和阳离子。计时用于比较哪种近似在本体系上更快，总能量体现两者的
差异，而垂直电离势则说明这种差异在能量差中大体抵消。
"""

import shutil
import sys
import time
from pathlib import Path

from opi.core import Calculator
from opi.input.simple_keywords import Approximation, AuxBasisSet, BasisSet, Dft
from opi.input.structures import Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_EV

# > 积分近似及用于选择该近似的简单关键词
APPROXIMATIONS = {
    "RIJCOSX": [AuxBasisSet.DEF2_J, Approximation.RIJCOSX],
    "RIJK": [AuxBasisSet.DEF2_JK, Approximation.RIJK],
}


def run_exmp077(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> dict[str, tuple[Output, Output]]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")
    # > 阳离子几何结构与中性分子相同（垂直电离势），多重度为二
    cation = Structure(structure.atoms, charge=structure.charge + 1, multiplicity=2)

    outputs: dict[str, tuple[Output, Output]] = {}
    timings: dict[str, float] = {}
    for name, keywords in APPROXIMATIONS.items():
        pair = []
        timings[name] = 0.0
        for label, molecule in (("neutral", structure), ("cation", cation)):
            calc = Calculator(basename=f"{label}_{name.lower()}", working_dir=working_dir)
            calc.structure = molecule
            calc.input.add_simple_keywords(Dft.COACH, BasisSet.DEF2_TZVP, *keywords)
            calc.input.ncores = 4
            calc.write_input()

            start = time.perf_counter()
            calc.run()
            timings[name] += time.perf_counter() - start

            output = calc.get_output()
            if not output.terminated_normally():
                print(f"ORCA calculation failed, see output file: {output.get_outfile()}")
                print(output.error_message())
                sys.exit(1)
            # << IF 语句结束
            output.parse()
            pair.append(output)
        outputs[name] = (pair[0], pair[1])

    print(f"{'Approximation':13s} {'Time / s':>9s} {'E(neutral) / Eh':>17s} {'IP / eV':>9s}")
    ips: dict[str, float] = {}
    for name, (neutral, cation_output) in outputs.items():
        energy = neutral.get_final_energy()
        ips[name] = (cation_output.get_final_energy() - energy) * AU_TO_EV
        print(f"{name:13s} {timings[name]:9.1f} {energy:17.8f} {ips[name]:9.4f}")

    # > RIJK 相对于 RIJCOSX 的差异
    delta_e = outputs["RIJK"][0].get_final_energy() - outputs["RIJCOSX"][0].get_final_energy()
    print(f"Speed-up RIJK vs. RIJCOSX:        {timings['RIJCOSX'] / timings['RIJK']:.2f}")
    print(f"Energy difference RIJK - RIJCOSX: {delta_e * 1e6:.1f} uEh")
    print(f"IP difference RIJK - RIJCOSX:     {(ips['RIJK'] - ips['RIJCOSX']) * 1e3:.2f} meV")

    return outputs


if __name__ == "__main__":
    run_exmp077()

#!/usr/bin/env python3
"""
示例：用 `orca_mm` 生成 ORCA 力场文件（`*.ORCAFF.prms`），并运行 QM/MM 计算。

以 GFN2-xTB 部分电荷为基础，用 `orca_mm -makeff` 分别为溶质（甲醇）和溶剂（水）
生成简单力场。将水的力场复制三次（`-repeatff`），再与溶质力场合并（`-mergeff`），
模拟分子的溶剂化过程。生成 QM/MM 连接原子所需的溶质与氢原子成键的标准键长（`-getHDist`），
再将合并后的力场拆分回溶质和溶剂两部分（`-splitff`），演示逆向操作。

最后，用合并后的力场对溶剂化体系做 QM/MM 单点计算：甲醇用 HF/def2-SVP 描述，
水分子用力场描述。
"""

import copy
import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.execution.orca_mm import OrcaMmRunner
from opi.input.blocks import BlockQmmm
from opi.input.simple_keywords import BasisSet, Method, Qmmm
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp064(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 若未提供结构，从 inp.xyz 读取溶质结构
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")
    water = Structure.from_xyz(Path(__file__).parent / "water.xyz")

    # > `orca_mm` 从文件读取结构，因此将结构写入工作目录
    (working_dir / "solute.xyz").write_text(structure.to_xyz_block())
    (working_dir / "water.xyz").write_text(water.to_xyz_block())

    # > `orca_mm` 在 `working_dir` 内执行，相对路径以此目录为基准。
    # > `run_*` 方法在 `orca_mm` 执行失败时抛出 `OrcaMmError`，
    # > 成功时返回生成的文件路径。
    runner = OrcaMmRunner(working_dir=working_dir)

    # > 生成溶质原子与氢原子成键的标准键长（`orca_mm -getHDist`）。
    # > 可修改此文件并用它在 QM/MM 计算中定义连接原子。
    # > 先做这一步，因为带电荷计算的 `makeff` 会删除输入文件。
    h_dist = runner.run_get_h_dist("solute.xyz")
    print(f"Hydrogen distances: {h_dist.name}")

    # > 用 GFN2-xTB 部分电荷创建简单力场（`orca_mm -makeff`）。
    # > 注意：执行电荷计算时，`makeff` 会删除输入结构文件。
    solute_ff = runner.run_makeff(
        "solute.xyz",
        charge=structure.charge,
        multiplicity=structure.multiplicity,
        charge_option="XTB",
    )
    water_ff = runner.run_makeff("water.xyz", charge=0, multiplicity=1, charge_option="XTB")
    print(f"Solute force field:  {solute_ff.name}")
    print(f"Solvent force field: {water_ff.name}")

    # > 将溶剂力场复制三次（`orca_mm -repeatff`）。
    n_waters = 3
    solvent_ff = runner.run_repeatff(water_ff, n_waters)
    print(f"Repeated solvent force field: {solvent_ff.name}")

    # > 将溶质和溶剂合并为单一力场（`orca_mm -mergeff`）。
    # > 文件的排列顺序决定合并后力场中的原子顺序。
    merged_ff = runner.run_mergeff(solute_ff, solvent_ff)
    print(f"Merged force field: {merged_ff.name}")

    # > 将合并后的力场拆分回溶质和溶剂两部分（`orca_mm -splitff`）。
    # > 拆分点是后一部分首个原子的索引（从 1 开始）。
    split_ffs = runner.run_splitff(merged_ff, len(structure) + 1)
    print(f"Split force fields: {', '.join(path.name for path in split_ffs)}")

    # > 按照合并力场中的原子顺序构建溶剂化体系：
    # > 溶质在前，水分子在后；每个水分子平移 3 Å。
    solvated = structure
    for shift in ((3.0, 0.0, 0.0), (-3.0, 0.0, 0.0), (0.0, 0.0, 3.0))[:n_waters]:
        water_copy = copy.deepcopy(water)
        water_copy.set_coordinates(water_copy.get_coordinates() + shift)
        solvated = Structure.combine_molecules(solvated, water_copy)

    # > 用合并后的力场执行 QM/MM 单点计算。
    # > 溶质（原子索引从 0 开始）构成 QM 区，水分子构成 MM 区。
    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = solvated
    calc.input.add_simple_keywords(Qmmm.QMMM, Method.HF, BasisSet.DEF2_SVP)
    calc.input.add_blocks(
        BlockQmmm(qmatoms=list(range(len(structure))), orcafffilename=merged_ff.name)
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

    # > 最终能量为 QM/MM 总能量。
    # > 输出中的结构仅包含 QM 区。
    print("FINAL QM/MM ENERGY")
    print(output.get_final_energy())
    print("QM REGION")
    print(output.get_structure().to_xyz_block())

    return output


if __name__ == "__main__":
    run_exmp064()

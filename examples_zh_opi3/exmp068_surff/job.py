#!/usr/bin/env python3

"""
使用 SURFF 力场优化咖啡因的几何结构。

SURFF（Simple, Universal and Robust Force Field）覆盖全部元素，可根据原子连接关系和总电荷
自动生成参数，不需要参数文件或基组。建议与线性标度的优化器配合使用。

1. 从笛卡尔坐标开始优化。SURFF 根据坐标确定连接关系，并写入 mol 文件。
2. 从该 mol 文件开始优化。文件同时提供坐标和连接关系。
3. 优化严重变形的结构。若仅依据变形后的坐标，SURFF 会误判连接关系，为另一个分子构建
   力场，最终得到不同的结构。这里将第一次优化中确定的化学键与变形后的坐标一起写入
   新的 mol 文件，作为给定拓扑。因此仍使用咖啡因的力场，优化回到同一个极小点。
4. 对优化后的结构运行单点计算，提高输出详细程度，令 ORCA 输出 SURFF 的原子电荷。
   从 SURFF 写出的 mol 文件读取化学键及键类型。
"""

import copy
import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockSurff
from opi.input.simple_keywords import ForceField, Opt
from opi.input.structures import MolFile, Structure
from opi.output.core import Output
from opi.utils.units import AU_TO_KCAL


def run_surff(
    basename: str,
    structure: Structure | MolFile,
    working_dir: Path,
    topology: Path | None = None,
    optimize: bool = True,
) -> Output:
    calc = Calculator(basename=basename, working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(ForceField.SURFF)
    if optimize:
        calc.input.add_simple_keywords(Opt.L_OPT)
        if topology is not None:
            calc.input.add_blocks(BlockSurff(topofile=str(topology)))
    else:
        # > 只有提高输出详细程度时才会输出电荷
        calc.input.add_blocks(BlockSurff(printlevel="high"))
    calc.input.ncores = 1

    calc.write_input()
    calc.run()

    output = calc.get_output()
    if not output.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output.get_outfile()}")
        print(output.error_message())
        sys.exit(1)
    # << IF 语句结束

    # > 解析性质 JSON 文件。SURFF 不含轨道，因此无需 gbw JSON 文件
    output.parse(read_gbw_json=False)
    return output


def run_exmp068(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> dict[str, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    outputs: dict[str, Output] = {}

    # > 1. 从笛卡尔坐标开始优化，SURFF 会写出判定的拓扑
    outputs["xyz"] = run_surff("xyz", structure, working_dir)
    topology = outputs["xyz"].get_surff_topology_file()

    # > 2. 从 mol 文件开始优化；该文件包含坐标和连接关系
    outputs["mol"] = run_surff("mol", MolFile(topology), working_dir)

    # > 3. 严重变形的结构：所有坐标均拉伸 40 %
    distorted = copy.deepcopy(structure)
    for atom in distorted.atoms:
        atom.coordinates = atom.coordinates.coordinates * 1.4
    # > 将首次优化确定的化学键与变形后的坐标一同写入文件，作为拓扑输入
    bonds = outputs["xyz"].get_surff_bonds()
    topology_file = distorted.to_mol_file(working_dir / "distorted_topology.mol", bonds)
    outputs["distorted"] = run_surff(
        "distorted", distorted, working_dir, topology=Path(topology_file.file.name)
    )

    # > 4. 对优化后的结构做单点计算，输出 SURFF 电荷
    optimized = outputs["xyz"].get_structure()
    outputs["charges"] = run_surff("charges", optimized, working_dir, optimize=False)

    # > 所有优化都应收敛到与第一次优化相同的极小点
    reference_energy = outputs["xyz"].get_final_energy()
    print("\nOptimizations")
    print(f"{'start':<12s} {'energy / Eh':>14s} {'dE / kcal/mol':>14s} {'RMSD / Angst':>13s}")
    for label in ("xyz", "mol", "distorted"):
        energy = outputs[label].get_final_energy()
        rmsd = optimized.rmsd_kabsch(outputs[label].get_structure())
        delta = (energy - reference_energy) * AU_TO_KCAL
        print(f"{label:<12s} {energy:14.8f} {delta:14.4f} {rmsd:13.4f}")

    atoms = optimized.atoms
    charges = outputs["charges"].get_surff_charges()
    print("\nAtomic charges:")
    for i, (atom, charge) in enumerate(zip(atoms, charges)):
        print(f"{i:3d} {atom.element.value:2s} {charge:8.4f}")
    print("Bonds:")
    for bond in outputs["charges"].get_surff_bonds():
        atom1 = f"{atoms[bond.atom1].element.value}{bond.atom1}"
        atom2 = f"{atoms[bond.atom2].element.value}{bond.atom2}"
        print(f"{atom1:4s} {atom2:4s} {bond.type.name.lower()}")

    return outputs


if __name__ == "__main__":
    run_exmp068()

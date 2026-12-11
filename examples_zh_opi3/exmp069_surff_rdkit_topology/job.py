#!/usr/bin/env python3

"""
用 RDKit 构建 SURFF 力场所需的拓扑。

拓扑指定哪些原子相互成键，从而决定 SURFF 力场所描述的分子。可由 RDKit（例如基于 SMILES）
生成拓扑，并以 mol 文件传入 SURFF。

用三种拓扑设置优化同一个环己烯几何结构：

1. 使用 RDKit 给出的环己烯成键关系。优化后的结构仍是环己烯。
2. 使用 RDKit 给出的丁二烯和乙烯成键关系。两者是生成环己烯的 Diels–Alder 反应的反应物。
   此拓扑不包含反应中新形成的两根键，因此优化会使环状结构分离为两个分子。
3. 不提供拓扑。SURFF 从坐标确定连接关系，识别出环己烯。

RDKit 按相同的顺序为两个 SMILES 的原子编号，因此两种拓扑都能与同一组坐标匹配。
将 SURFF 使用的成键关系传回 RDKit，以统计各优化结构中的分子数。不同拓扑对应不同力场，
因此不比较其能量。
"""

import shutil
import sys
from pathlib import Path

import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem

from opi.core import Calculator
from opi.input.blocks import BlockGeom
from opi.input.simple_keywords import ForceField, Opt
from opi.input.structures import Bond, MolFile, Structure
from opi.output.core import Output


def run_surff_opt(basename: str, structure: Structure | MolFile, working_dir: Path) -> Output:
    calc = Calculator(basename=basename, working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(ForceField.SURFF, Opt.OPT)
    # > 将两个分子分开需要比默认设置更多的优化循环
    calc.input.add_blocks(BlockGeom(maxiter=300))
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


def run_exmp069(working_dir: Path = Path("RUN")) -> dict[str, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 环己烯的三维坐标由 RDKit 生成
    cyclohexene = Chem.AddHs(Chem.MolFromSmiles("C1C=CCCC1"))
    embed_params = AllChem.ETKDGv3()
    embed_params.randomSeed = 7
    AllChem.EmbedMolecule(cyclohexene, embed_params)
    structure = Structure.from_rdkitmol(cyclohexene)

    # > 丁二烯和乙烯采用相同的原子顺序；只需读取成键关系
    reactants = Chem.AddHs(Chem.MolFromSmiles("C=CC=C.C=C"))

    topologies = {
        "product": [Bond.from_rdkit(bond) for bond in cyclohexene.GetBonds()],
        "reactants": [Bond.from_rdkit(bond) for bond in reactants.GetBonds()],
    }

    # > Diels–Alder 反应中新形成的键
    product_pairs = {tuple(sorted((bond.atom1, bond.atom2))) for bond in topologies["product"]}
    reactant_pairs = {tuple(sorted((bond.atom1, bond.atom2))) for bond in topologies["reactants"]}
    formed_bonds = sorted(product_pairs - reactant_pairs)

    outputs: dict[str, Output] = {}
    # > 1. 和 2. 将 RDKit 生成的拓扑与坐标一同写为 mol 文件，
    # > 用这些文件作为输入结构
    for name, bonds in topologies.items():
        mol_file = structure.to_mol_file(working_dir / f"topology_{name}.mol", bonds)
        outputs[name] = run_surff_opt(name, mol_file, working_dir)
    # > 3. 不提供拓扑，由 SURFF 根据坐标确定连接关系
    outputs["automatic"] = run_surff_opt("automatic", structure, working_dir)

    print("Bonds formed in the Diels-Alder reaction:", formed_bonds)
    for name, output in outputs.items():
        optimized = output.get_structure()
        # > 将 SURFF 使用的成键关系传给 RDKit，识别各个分子
        mol = optimized.to_rdkitmol(optimized, bonds=output.get_surff_bonds())
        molecules = Chem.GetMolFrags(mol)
        distances = [
            np.linalg.norm(
                optimized.atoms[i].coordinates.coordinates
                - optimized.atoms[j].coordinates.coordinates
            )
            for i, j in formed_bonds
        ]
        print(
            f"{name:10s} molecules: {len(molecules)}"
            f" (atoms: {', '.join(str(len(molecule)) for molecule in molecules)}),"
            f" lengths of the formed bonds: {', '.join(f'{d:.2f}' for d in distances)} Angstrom"
        )

    return outputs


if __name__ == "__main__":
    run_exmp069()

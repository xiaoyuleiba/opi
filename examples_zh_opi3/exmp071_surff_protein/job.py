#!/usr/bin/env python3

"""
用简化任务接口与 SURFF 力场，优化一个含 1000 多个原子的小型蛋白质的氢原子位置。

实验测定的蛋白质结构通常缺少氢原子，所以要补上氢原子，固定重原子并弛豫氢原子位置。
SURFF 根据结构和总电荷自动构建力场参数，对于这种规模的体系也无需预先准备参数。
配合适用于大型体系的 L-BFGS 优化器，优化只需数秒。
"""

import sys
from pathlib import Path

from opi.input.structures import Structure
from opi.simple_tasks import OptResults, OptSettings, OptTask


def run_exmp071(structure: Structure | None = None, working_dir: Path = Path("RUN")) -> OptResults:
    # > 若未提供结构，从 inp.xyz 读取（中性蛋白质）
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 用 L-BFGS 优化器仅优化氢原子位置
    opt_task = OptTask("surff", task_settings=OptSettings(opt_h=True, lopt=True))
    opt_result = opt_task.run("job", structure, working_dir=working_dir, ncores=4)

    # > 检查 ORCA 计算是否正常结束，且优化是否收敛
    if not opt_result.status:
        print("Opt task failed")
        sys.exit(1)
    # << IF 语句结束

    energy, optimized = opt_result.primary_property
    print(f"Number of atoms: {len(optimized.atoms)}")
    print(f"FINAL SURFF ENERGY: {energy:.8f} Eh")

    return opt_result


if __name__ == "__main__":
    run_exmp071()

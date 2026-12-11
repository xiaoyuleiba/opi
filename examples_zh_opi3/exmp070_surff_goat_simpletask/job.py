#!/usr/bin/env python3

"""
用简化任务接口，在 SURFF 力场上用 GOAT 搜索布洛芬的构象。

简化任务只需指定计算方法和结构。SURFF 的计算成本较低，可在数秒内搜索柔性分子的构象。
为缩短示例运行时间，限制 GOAT 的迭代次数。最终构象集合以结构与对应能量的形式返回。
"""

import sys
from pathlib import Path

from opi.input.structures import Properties, Structure
from opi.simple_tasks import GoatSettings, GoatTask


def run_exmp070(
    structure: Structure | None = None, working_dir: Path = Path("RUN")
) -> tuple[list[Structure], list[Properties]]:
    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    goat_task = GoatTask("surff", task_settings=GoatSettings(goat_maxiter=16))
    goat_result = goat_task.run("job", structure, working_dir=working_dir, ncores=4)

    # > 检查 ORCA 计算是否正常结束
    if not goat_result.status:
        print("GOAT task failed")
        sys.exit(1)
    # << IF 语句结束

    structures, properties_list = goat_result.primary_property

    # > 构象集合按能量排序，第一个构象能量最低
    n_shown = min(5, len(structures))
    print(f"Lowest {n_shown} of {len(structures)} conformers:")
    for i, properties in enumerate(properties_list[:n_shown], start=1):
        print(
            f"Conformer {i}: {properties.energy_total:.8f} Eh"
            f"  ({properties.energy_relative:.2f} kcal/mol)"
        )

    return structures, properties_list


if __name__ == "__main__":
    run_exmp070()

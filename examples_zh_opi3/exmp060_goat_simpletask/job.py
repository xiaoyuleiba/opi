#!/usr/bin/env python3
import sys
from pathlib import Path

from opi.input.structures import Properties, Structure
from opi.simple_tasks import GoatSettings, GoatTask


def run_exmp060(
    structure: Structure | None = None, working_dir: Path = Path("RUN")
) -> tuple[list[Structure], list[Properties]]:

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    goat_settings = GoatSettings(goat_maxiter=16, goat_explore=True)
    goat_task = GoatTask("gfn2-xtb", task_settings=goat_settings)

    goat_result = goat_task.run("job", structure, working_dir=working_dir, ncores=4)

    # > 检查 ORCA 计算是否正常结束
    if not goat_result.status:
        print("GOAT task failed")
        sys.exit(1)

    structures, properties_list = goat_result.primary_property

    # > 输出读取的结构
    for structure, properties in zip(structures, properties_list):
        print(
            f"FINAL ENERGY: {properties.energy_total} Eh ({properties.energy_relative:.2f} kcal/mol)"
        )
        print(structure.to_xyz_block())

    return structures, properties_list


if __name__ == "__main__":
    run_exmp060()

#!/usr/bin/env python3
import sys
from pathlib import Path

from opi.input.simple_keywords import AtomicCharge
from opi.input.structures import Structure
from opi.simple_tasks import SinglePointResults, SinglePointTask


def run_exmp059(
    structure: Structure | None = None, working_dir: Path = Path("RUN")
) -> SinglePointResults:
    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 配置任务
    simple_task = SinglePointTask(
        method="b3lyp", basis_set="def2-svp", solvation_model="cpcm", solvent="water"
    )
    # > 可通过 kwargs 指定任务和计算方法各自的设置

    # > 如需进一步设置，可修改与任务关联的输入对象
    simple_task.input.add_simple_keywords(AtomicCharge.HIRSHFELD)

    # > 用给定的数据运行计算
    singlepoint_result = simple_task.run("job", structure, working_dir=working_dir)

    # > 检查 ORCA 计算是否正常结束
    # > 如未正常结束（例如 SCF 不收敛），则读取第一次运行的轨道重启计算
    # > 使用新的基名，否则 ORCA 会覆盖正在读取的轨道文件
    if not singlepoint_result.status:
        singlepoint_result = simple_task.run(
            "job_restart",
            structure,
            working_dir=working_dir,
            moinp=singlepoint_result.output.get_file(".gbw"),
        )

    if not singlepoint_result.status:
        print("SinglePoint task failed")
        sys.exit(1)

    # > 从 `TaskResults` 对象中提取主要结果；对单点计算而言是最终能量
    final_energy = singlepoint_result.final_energy

    print(f"Final single point energy: {final_energy: 10f} Eh")

    return singlepoint_result


if __name__ == "__main__":
    run_exmp059()

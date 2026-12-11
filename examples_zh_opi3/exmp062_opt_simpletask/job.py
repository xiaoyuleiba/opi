#!/usr/bin/env python3
import sys
from pathlib import Path

from opi.input.structures import Structure
from opi.simple_tasks import OptResults, OptSettings, OptTask
from opi.simple_tasks.method_settings import DftSettings


def run_exmp062(structure: Structure | None = None, working_dir: Path = Path("RUN")) -> OptResults:
    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 配置任务
    simple_task = OptTask(
        method="b3lyp",
        basis_set="def2-svp",
        solvation_model="cpcm",
        solvent="water",
        method_settings=DftSettings(scf_maxiter=150),
        task_settings=OptSettings(opt_threshold="tight"),
    )
    # > 可通过 kwargs 指定任务和计算方法各自的设置

    # > 用给定的数据运行计算
    opt_result = simple_task.run("job", structure, working_dir=working_dir)

    # > 检查 ORCA 计算是否正常结束
    if not opt_result.status:
        print("Opt task failed")
        sys.exit(1)

    # > 从 `OptResults` 对象中提取优化后的结构
    structure = opt_result.structure

    print("Optimized Structure:")
    print(structure.format_orca())

    return opt_result


if __name__ == "__main__":
    run_exmp062()

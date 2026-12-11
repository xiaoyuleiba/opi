#!/usr/bin/env python3
import sys
from pathlib import Path

from opi.input.structures import Structure
from opi.simple_tasks import NebResults, NebSettings, NebTask
from opi.utils.units import AU_TO_KCAL


def run_exmp067(
    reactant: Structure | None = None,
    product: Structure | None = None,
    working_dir: Path = Path("RUN"),
) -> NebResults:
    example_folder = Path(__file__).parent

    # > 若未提供结构，从 reac.xyz 和 prod.xyz 读取
    if reactant is None:
        reactant = Structure.from_xyz(example_folder / "reac.xyz")
    if product is None:
        product = Structure.from_xyz(example_folder / "prod.xyz")

    # > 配置任务：用爬山图像 NEB，在两个端点之间插入 8 个图像，
    # > 两个端点先分别优化
    neb_task = NebTask("gfn2-xtb", task_settings=NebSettings(nimages=8, preopt_ends=True))

    # > 每次运行时指定产物，因为它取决于具体反应，而非任务类型
    neb_result = neb_task.run("job", reactant, product=product, working_dir=working_dir)

    # > 检查 ORCA 计算是否正常结束，且 NEB 是否收敛
    if not neb_result.status:
        print("NEB task failed")
        sys.exit(1)

    # > 最低能量路径以结构列表和能量列表表示
    structures, energies = neb_result.primary_property

    print("Minimal energy pathway relative to the reactant:")
    for image, energy in enumerate(energies):
        print(f"IMAGE {image:2d}: {(energy - energies[0]) * AU_TO_KCAL:8.2f} kcal/mol")

    # > 能量最高的图像近似对应过渡态
    barrier = (neb_result.highest_energy - energies[0]) * AU_TO_KCAL
    print(f"Highest image: {neb_result.highest_image_index} ({barrier:.2f} kcal/mol)")
    print(neb_result.highest_structure.to_xyz_block())

    return neb_result


if __name__ == "__main__":
    run_exmp067()

#!/usr/bin/env python3
"""
示例：在 ORCA 和 PySCF 之间转换分子轨道。

ORCA -> PySCF：
    `mf = output.results_gbw[0].to_pyscf()` 根据 ORCA 计算的 gbw 数据创建 PySCF 平均场对象。
    该对象包含 ORCA 使用的结构、基组、有效芯势（ECP）及分子轨道，但尚未在 PySCF 中执行 SCF。

PySCF -> ORCA：
    `GbwResults.from_pyscf(mf).to_gbw_file(gbw_file)` 将 PySCF 的轨道写入 gbw 文件，
    ORCA 通过 `MORead` 将其读作 SCF 初猜。

本示例演示往返转换：先将 ORCA 计算的 BiH3 Hartree–Fock 轨道导入 PySCF，
重现 ORCA 的 SCF 能量，再在 PySCF 中运行 SCF。随后将 PySCF 的轨道转换回 ORCA；
ORCA 读取轨道后，SCF 立即收敛。Bi 所用的 ECP 随 def2-QZVPP 基组一并转换。

需要可选依赖 PySCF（`pip install "orca-pi[pyscf]"`）。
"""

import importlib.util
import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.simple_keywords import Approximation, BasisSet, Method, Scf, Task
from opi.input.structures import Structure
from opi.output.core import Output
from opi.output.models.json.gbw.gbw_results import GbwResults


def run_exmp065(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> Output:
    # > PySCF 是 OPI 的可选依赖；若未安装，在启动 ORCA 前退出
    if importlib.util.find_spec("pyscf") is None:
        print('This example requires PySCF: pip install "orca-pi[pyscf]"')
        sys.exit(1)
    # << IF 语句结束

    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 1. ORCA 计算
    calc = Calculator(basename="job", working_dir=working_dir)
    calc.structure = structure
    calc.input.add_simple_keywords(
        Scf.NOAUTOSTART,
        Method.HF,
        BasisSet.DEF2_QZVPP,
        Approximation.NORI,
        Scf.VERYTIGHTSCF,
        Task.SP,
    )
    calc.input.ncores = 4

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

    print("ORCA SCF ENERGY")
    print(output.get_final_energy())

    # > 2. ORCA -> PySCF：结构、基组、ECP 和轨道均来自
    # > gbw 数据。`results_gbw[0]` 对应计算的主 gbw 文件。
    # > 返回的是 Hartree–Fock 对象（`scf.RHF`、`scf.UHF` 或 `scf.ROHF`），
    # > 已设置 `mo_coeff`、`mo_occ` 和 `mo_energy`。如需计算 DFT，
    # > 请自行从 `mf.mol` 创建 Kohn–Sham 对象，并复制这些属性，
    # > 因为 gbw 数据不包含泛函信息。
    mf = output.results_gbw[0].to_pyscf()
    # > 计算 ORCA 轨道所对应的能量时，无需运行 SCF
    print("PYSCF ENERGY OF ORCA'S ORBITALS")
    print(mf.energy_tot())

    # > 用法与其他 PySCF 对象相同，例如以 ORCA 轨道为初猜运行 SCF
    mf.conv_tol = 1e-10
    mf.kernel(dm0=mf.make_rdm1())
    print("PYSCF SCF ENERGY")
    print(mf.e_tot)

    # > 3. PySCF -> ORCA：将平均场对象的轨道写入 gbw 文件。
    # > 可通过 `mo_coeff` 和 `mo_occ` 传入其他轨道，例如局域化轨道。
    # > 第二次计算在子目录中运行，gbw 文件也须在此目录内创建，
    # > 因为 ORCA 要求 `%moinp` 指定的文件位于其工作目录之内。
    moread_dir = working_dir / "moread"
    moread_dir.mkdir()
    gbw_file = GbwResults.from_pyscf(mf).to_gbw_file(moread_dir / "from_pyscf.gbw")
    # > ORCA 使用 `MORead` 和 `%moinp` 读取 gbw 文件
    calc_moread = Calculator(basename="job_moread", working_dir=moread_dir)
    calc_moread.structure = structure
    calc_moread.input.add_simple_keywords(
        Scf.NOAUTOSTART,
        Method.HF,
        BasisSet.DEF2_QZVPP,
        Approximation.NORI,
        Scf.VERYTIGHTSCF,
        Task.SP,
        Scf.MOREAD,
    )
    calc_moread.input.moinp = gbw_file
    calc_moread.input.ncores = 4

    calc_moread.write_input()
    calc_moread.run()

    output_moread = calc_moread.get_output()
    if not output_moread.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_moread.get_outfile()}")
        print(output_moread.error_message())
        sys.exit(1)
    # << IF 语句结束

    # > 解析 JSON 文件
    output_moread.parse()

    print("ORCA SCF ENERGY WITH PYSCF'S ORBITALS AS GUESS")
    print(output_moread.get_final_energy())

    return output_moread


if __name__ == "__main__":
    run_exmp065()

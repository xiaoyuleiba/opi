#!/usr/bin/env python3

"""
计算 RI-RPA 相关能及其 sigma 泛函校正，并在隐式溶剂中执行 RI-RPA 几何优化。

以同一 PBE 参考态为基础做两次单点计算：

1. RI-RPA：用精确交换能和随机相位近似的相关能替代 PBE 的交换–相关能。
2. 含 sigma 泛函校正的 RI-RPA：根据 RPA 响应矩阵的本征值计算相关能校正，
   校正参数针对选用的参考泛函拟合。

两种方法均需要辅助基组，以对相关部分作 RI 近似。

最后，采用包括溶剂效应的解析 RI-RPA 梯度，在隐式水溶剂（C-PCM）中以 RI-RPA 方法优化结构。
"""

import shutil
import sys
from pathlib import Path

from opi.core import Calculator
from opi.input.blocks import BlockMethod
from opi.input.simple_keywords import AuxBasisSet, BasisSet, Dft, Opt, SolvationModel, Solvent, Wft
from opi.input.structures import Structure
from opi.output.core import Output


def run_exmp080(
    structure: Structure | None = None, working_dir: Path | None = Path("RUN")
) -> tuple[Output, Output, Output]:
    # > 重新创建工作目录
    shutil.rmtree(working_dir, ignore_errors=True)
    working_dir.mkdir()

    # > 如未给定结构，则从 inp.xyz 读取
    if structure is None:
        structure = Structure.from_xyz("inp.xyz")

    # > 1. 在 PBE 参考态基础上计算 RI-RPA 相关能
    calc_rpa = Calculator(basename="rpa", working_dir=working_dir)
    calc_rpa.structure = structure
    calc_rpa.input.add_simple_keywords(
        Dft.PBE, Wft.RPAC, BasisSet.DEF2_SVP, AuxBasisSet.DEF2_J, AuxBasisSet.DEF2_SVP_C
    )
    calc_rpa.input.ncores = 4
    calc_rpa.write_input()
    calc_rpa.run()

    output_rpa = calc_rpa.get_output()
    if not output_rpa.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_rpa.get_outfile()}")
        print(output_rpa.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_rpa.parse()

    # > 2. 含 sigma 泛函校正的 RI-RPA；在 %method 块中选择
    calc_sigma = Calculator(basename="sigma", working_dir=working_dir)
    calc_sigma.structure = structure
    calc_sigma.input.add_simple_keywords(
        Dft.PBE, BasisSet.DEF2_SVP, AuxBasisSet.DEF2_J, AuxBasisSet.DEF2_SVP_C
    )
    calc_sigma.input.add_blocks(BlockMethod(dftrpac="rpa_sigma", sigma_dataset="PBE_S1"))
    calc_sigma.input.ncores = 4
    calc_sigma.write_input()
    calc_sigma.run()

    output_sigma = calc_sigma.get_output()
    if not output_sigma.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_sigma.get_outfile()}")
        print(output_sigma.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_sigma.parse()

    # > 相关能存储在性质 JSON 的 DFT 能量字段中；
    # > 用总能量减去相关能得到参考能量。
    dft_rpa = output_rpa.results_properties.geometries[0].dft_energy
    dft_sigma = output_sigma.results_properties.geometries[0].dft_energy
    e_ref = dft_rpa.finalen - dft_rpa.ecorr
    e_sigma = dft_sigma.ecorr - dft_rpa.ecorr

    print(f"Reference energy (PBE orbitals, exact exchange): {e_ref:16.10f} Eh")
    print(f"RPA correlation energy:                          {dft_rpa.ecorr:16.10f} Eh")
    print(f"RPA total energy:                                {dft_rpa.finalen:16.10f} Eh")
    print(f"Sigma-functional correction:                     {e_sigma:16.10f} Eh")
    print(f"RPA+sigma total energy:                          {dft_sigma.finalen:16.10f} Eh")

    # > 3. 在水（C-PCM）中进行 RI-RPA 几何优化
    calc_opt = Calculator(basename="opt", working_dir=working_dir)
    calc_opt.structure = structure
    calc_opt.input.add_simple_keywords(
        Dft.PBE,
        Wft.RPAC,
        BasisSet.DEF2_SVP,
        AuxBasisSet.DEF2_J,
        AuxBasisSet.DEF2_SVP_C,
        SolvationModel.CPCM(Solvent.WATER),
        Opt.OPT,
    )
    calc_opt.input.ncores = 4
    calc_opt.write_input()
    calc_opt.run()

    output_opt = calc_opt.get_output()
    if not output_opt.terminated_normally():
        print(f"ORCA calculation failed, see output file: {output_opt.get_outfile()}")
        print(output_opt.error_message())
        sys.exit(1)
    # << IF 语句结束
    output_opt.parse()

    print(
        f"RPA energy, optimized in water (C-PCM):          {output_opt.get_final_energy():16.10f} Eh"
    )
    print("Optimized structure:")
    print(output_opt.get_structure().to_xyz_block())

    return output_rpa, output_sigma, output_opt


if __name__ == "__main__":
    run_exmp080()

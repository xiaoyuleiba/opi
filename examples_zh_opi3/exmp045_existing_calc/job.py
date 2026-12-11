#!/usr/bin/env python3

import sys
from pathlib import Path

from opi.core import Calculator
from opi.output.core import Output


def run_exmp045() -> Output:
    # > 获取并解析已有计算的输出
    example_folder = Path(__file__).parent
    working_dir = example_folder / "RUN"

    # > 与 'RUN' 目录中的已有计算使用相同的基本名称
    calc = Calculator(basename="job", working_dir=working_dir)
    output = calc.get_output()

    # > 解析已保存的计算性质 JSON 文件
    output.parse(read_gbw_json=False)

    # > 根据性质 JSON 文件中的记录检查 ORCA 是否正常结束
    status = output.results_properties.calculation_status
    if status is None or status.status != "NORMAL TERMINATION":
        print("ORCA calculation did not terminate normally")
        sys.exit(1)

    # 检查 SCF 是否收敛
    if output.results_properties.geometries[0].single_point_data.converged:
        print("SCF CONVERGED")
    else:
        print("SCF DID NOT CONVERGE")
        sys.exit(1)

    print("FINAL SINGLE POINT ENERGY")
    print(output.get_final_energy())
    return output


if __name__ == "__main__":
    run_exmp045()

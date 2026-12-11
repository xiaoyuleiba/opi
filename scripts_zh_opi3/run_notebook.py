#!/usr/bin/env python3
"""
以无界面方式执行一个 Jupyter Notebook，报告是否运行至结束。

Notebook 在临时目录中运行，不在源文件旁写入结果。脚本使用当前 Python 环境，
默认使用非交互式 matplotlib 后端，并禁止 `pip` 访问软件包索引。Notebook 写入的
内容会随临时目录一并清除；这里只检查每个单元是否正常执行完毕。

每个 Notebook 的总实际耗时上限为 60 分钟，单个单元的上限为 45 分钟。
先触及哪项限制就按哪项停止。

示例
----
::

    scripts_zh_opi3/run_notebook.py docs/contents/notebooks/how_to_opi.ipynb
    scripts_zh_opi3/run_notebook.py how_to_opi --timeout 7200 --cell-timeout 3600

所有单元正常执行时退出状态为 0，否则为 1。
"""

from __future__ import annotations

import argparse
import os
import signal
import sys
import tempfile
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError, CellTimeoutError, DeadKernelError
from nbformat import NotebookNode

# > 可用文件路径指定 Notebook；对于文档自带的 Notebook，也可直接用不带扩展名的文件名。
# > 脚本旁的 `notebooks` 是符号链接，Notebook 的查找位置由它决定。
NOTEBOOKS_DIR = (Path(__file__).resolve().parent / "notebooks").resolve()


class NotebookTimeout(Exception):
    """Notebook 耗尽总耗时额度时抛出。"""


# > 整个 Notebook 的实际耗时上限，单位为秒。
DEFAULT_TIMEOUT = 60 * 60
# > 单个单元的实际耗时上限，单位为秒。
DEFAULT_CELL_TIMEOUT = 45 * 60


def resolve_notebook(name: str) -> Path:
    """
    将命令行参数解析为 Notebook 路径。

    Parameters
    ----------
    name : str
        Notebook 路径，或 `NOTEBOOKS_DIR` 中的 Notebook 名称。
    """
    candidates = (Path(name), (NOTEBOOKS_DIR / name).with_suffix(".ipynb"))
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise SystemExit(f"error: no such notebook: {name}")


def execute(notebook: Path, workdir: Path, timeout: int, cell_timeout: int, kernel: str) -> None:
    """
    在 `workdir` 中执行 Notebook，每执行一个代码单元就输出一行进度。

    单元未正常结束（包括触及任一时间限制）时，向外抛出 nbclient 对应的异常。

    Parameters
    ----------
    notebook : Path
        要执行的 Notebook。
    workdir : Path
        内核的工作目录。
    timeout : int
        整个 Notebook 的实际耗时上限，单位为秒。
    cell_timeout : int
        单个单元的实际耗时上限，单位为秒。
    kernel : str
        执行 Notebook 所用的 Jupyter 内核名称。
    """
    nb = nbformat.read(notebook, as_version=4)
    n_code_cells = sum(1 for cell in nb.cells if cell.cell_type == "code" and cell.source.strip())
    started = 0
    cell_start = 0.0
    # > 执行单元前先输出进度；该行在单元执行完后才换行。
    line_open = False

    def report_start(cell: NotebookNode, cell_index: int) -> None:
        nonlocal started, cell_start, line_open
        started += 1
        cell_start = time.monotonic()
        first_line = cell.source.strip().splitlines()[0]
        print(f"  [{started}/{n_code_cells}] {first_line[:70]}", end="", flush=True)
        line_open = True

    def report_end(cell: NotebookNode, cell_index: int, execute_reply: dict) -> None:
        nonlocal line_open
        print(f"  ({time.monotonic() - cell_start:.1f} s)", flush=True)
        line_open = False

    deadline = time.monotonic() + timeout
    # > 记录正在运行的单元是否因整个 Notebook 的时间额度耗尽而被截停。
    budget_bound = False

    def limit(cell: NotebookNode) -> int:
        """单元执行时间不得超过自身上限；如果整个 Notebook 的剩余时间更短，则采用剩余时间。"""
        nonlocal budget_bound
        remaining = deadline - time.monotonic()
        budget_bound = remaining < cell_timeout
        # > 务必大于零：nbclient 将零值或负值视为不设上限。
        return max(1, int(min(cell_timeout, remaining)))

    client = NotebookClient(
        nb,
        timeout=cell_timeout,
        timeout_func=limit,
        kernel_name=kernel,
        # > 遇到第一个失败的单元就停止，以免后续单元在错误状态下运行。
        allow_errors=False,
        resources={"metadata": {"path": str(workdir)}},
        on_cell_execute=report_start,
        on_cell_executed=report_end,
    )
    try:
        client.execute()
    except CellTimeoutError as exc:
        # > 单元超时是因为整个 Notebook 的剩余时间已耗尽。
        if budget_bound:
            raise NotebookTimeout(f"{exc}\nThe notebook ran out of its {timeout} s.") from exc
        raise
    finally:
        # > 单元超时或导致内核终止时，不会触发正常完成的回调。
        if line_open:
            print("  (did not finish)", flush=True)


def terminate(signum: int, frame: object) -> None:
    """将 SIGTERM 转为异常，以便清理临时目录。"""
    raise SystemExit(f"terminated by signal {signum}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "notebook",
        help="path to a notebook, or the name of one in scripts/notebooks/",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f"wall-clock limit for the whole notebook, in seconds (default: {DEFAULT_TIMEOUT})",
    )
    parser.add_argument(
        "-c",
        "--cell-timeout",
        type=int,
        default=DEFAULT_CELL_TIMEOUT,
        help=f"wall-clock limit for a single cell, in seconds (default: {DEFAULT_CELL_TIMEOUT})",
    )
    parser.add_argument(
        "-k",
        "--kernel",
        default="python3",
        help="Jupyter kernel to run the notebook with (default: python3)",
    )
    args = parser.parse_args(argv)

    notebook = resolve_notebook(args.notebook)

    # > 无界面运行：不使用 GUI 后端，也不会等待用户关闭绘图窗口。
    os.environ.setdefault("MPLBACKEND", "Agg")
    # > 离线运行：Notebook 的 `pip install --upgrade` 单元从已安装的
    # > `notebooks` 依赖组获取所需的包，不会超出 uv.lock 锁定的版本。
    # > 设置 `PIP_NO_INDEX=0` 可重新访问 PyPI。
    os.environ.setdefault("PIP_NO_INDEX", "1")
    # > 无论是 `sweep_notebooks.py` 还是批处理系统发出终止信号，都按清理流程退出。
    signal.signal(signal.SIGTERM, terminate)

    print(f"notebook : {notebook}")
    print(f"python   : {sys.executable}")
    print(f"timeout  : {args.timeout} s per notebook, {args.cell_timeout} s per cell")

    error: Exception | None = None
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=f"{notebook.stem}-") as workdir:
        print(f"workdir  : {workdir}\n")
        try:
            execute(notebook, Path(workdir), args.timeout, args.cell_timeout, args.kernel)
        except (CellExecutionError, CellTimeoutError, DeadKernelError, NotebookTimeout) as exc:
            error = exc
    duration = time.monotonic() - start

    if error is not None:
        print(f"\n{error}", file=sys.stderr)
        print(f"\nFAILED after {duration:.1f} s: {notebook.name}", file=sys.stderr)
        return 1

    print(f"\nOK in {duration:.1f} s: {notebook.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

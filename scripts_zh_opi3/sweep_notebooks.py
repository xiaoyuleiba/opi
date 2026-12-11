#!/usr/bin/env python3
"""
依次执行一组 Notebook。

每个 Notebook 都交给独立进程中的 `run_notebook.py`。即使内核崩溃或卡住并被终止，
也只影响该 Notebook，不影响其余任务。执行期间实时显示输出；最后逐项汇报结果，
整个进程的退出状态表明有无失败。

这里特意采用串行运行：许多文档 Notebook 会在运行环境中调用 `pip install`；
若并发向同一个环境安装软件包，可能损坏该环境。

示例
----
::

    scripts_zh_opi3/sweep_notebooks.py                  # 按下方白名单执行
    scripts_zh_opi3/sweep_notebooks.py how_to_opi led   # 按名称执行，不受白名单限制
    scripts_zh_opi3/sweep_notebooks.py 'extrapolate_*'  # 按通配模式筛选
    scripts_zh_opi3/sweep_notebooks.py '*'              # 执行所有 Notebook
    scripts_zh_opi3/sweep_notebooks.py --list           # 只列出待执行项

所有 Notebook 正常执行时退出状态为 0，否则为 1。
"""

from __future__ import annotations

import argparse
import contextlib
import fnmatch
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from run_notebook import DEFAULT_TIMEOUT, NOTEBOOKS_DIR

RUNNER = Path(__file__).resolve().parent / "run_notebook.py"

# > 不带参数运行时，按本列表的顺序执行；默认范围仅由这份白名单决定。
# > 不适合无人值守的 Notebook 不列入其中，例如需要 GPU、许可证，
# > 或运行时间超过批量检查所能承受的范围。如在命令行显式指定，
# > 则无论是否属于白名单，均会执行。
WHITELIST = (
    "adld_dftd4",
    "adld_hfld",
    "atomic_fukui_indices",
    "covaled_ethane",
    "how_to_opi",
    "ir_spectrum",
    "led",
    "ml_properties",
    "moplot",
    "nmr_spectrum",
    "redox",
    "uvvis_spectrum",
    "vcd_spectrum",
    "wb97m2",
)

# > 本脚本强制终止前，额外留给 Notebook 的宽限时间（秒）。
GRACE = 120
# > 向运行器发出停止请求后，留给它的清理时间（秒）。
TERM_GRACE = 30


def whitelisted() -> list[Path]:
    """将 `WHITELIST` 的条目解析为路径；白名单中任一文件不存在即报错。"""
    notebooks = []
    for name in WHITELIST:
        notebook = (NOTEBOOKS_DIR / name).with_suffix(".ipynb")
        if not notebook.is_file():
            raise SystemExit(f"error: whitelisted notebook does not exist: {name}")
        notebooks.append(notebook)
    return notebooks


def select(patterns: list[str]) -> list[Path]:
    """
    确定要执行哪些 Notebook。

    Parameters
    ----------
    patterns : list[str]
        Notebook 路径；也可给出名称或通配模式，与 `NOTEBOOKS_DIR` 中的
        Notebook 文件主名匹配。不指定时使用白名单。
    """
    if not patterns:
        return whitelisted()

    available = sorted(NOTEBOOKS_DIR.glob("*.ipynb"))

    selected: list[Path] = []
    for pattern in patterns:
        path = Path(pattern)
        if path.is_file():
            selected.append(path.resolve())
            continue
        matches = [notebook for notebook in available if fnmatch.fnmatch(notebook.stem, pattern)]
        if not matches:
            raise SystemExit(f"error: no notebook matches: {pattern}")
        selected += matches
    # > 按请求顺序保留 Notebook，但不重复执行。
    return list(dict.fromkeys(selected))


def stop(process: subprocess.Popen[bytes]) -> None:
    """
    终止超时的 Notebook 以及它启动的所有进程。

    先通知运行器退出，让它自行清理；此后若进程组中仍有内核或 ORCA 等进程，
    则强制终止。
    """
    # > 先只向运行器发送 SIGTERM，由运行器有序关闭内核
    # > 并清理临时目录，而不是让内核先收到终止信号。
    process.terminate()
    with contextlib.suppress(subprocess.TimeoutExpired):
        process.wait(timeout=TERM_GRACE)
    # > 进程组中残留的进程（例如内核或 ORCA）会被强制终止。
    with contextlib.suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)
    process.wait()


def run(notebook: Path, limit: int, options: list[str]) -> tuple[str, float]:
    """
    在独立进程中执行一个 Notebook。

    Parameters
    ----------
    notebook : Path
        要执行的 Notebook。
    limit : int
        Notebook 本身的实际耗时上限，单位为秒。本脚本另外等待 `GRACE` 秒后才介入。
    options : list[str]
        传给 `run_notebook.py` 的选项。

    Returns
    -------
    tuple[str, float]
        Notebook 的执行状态和耗时（秒）。
    """
    start = time.monotonic()
    # > 为它创建独立会话，以便需要时向整个进程组发送信号。
    process = subprocess.Popen(
        [sys.executable, str(RUNNER), str(notebook), *options], start_new_session=True
    )
    try:
        returncode = process.wait(timeout=limit + GRACE)
    except subprocess.TimeoutExpired:
        stop(process)
        print(
            f"\nSTOPPED: {notebook.name} outlasted its {limit} s "
            f"by more than the {GRACE} s of grace it is given.",
            file=sys.stderr,
            flush=True,
        )
        return "KILLED", time.monotonic() - start
    except KeyboardInterrupt:
        # > 子进程在独立会话中，不会自动收到 Ctrl-C。
        stop(process)
        raise
    return ("OK" if returncode == 0 else "FAILED"), time.monotonic() - start


def format_duration(seconds: float) -> str:
    """选用易读的单位显示耗时。"""
    if seconds < 60:
        return f"{seconds:.1f} s"
    minutes, second = divmod(int(seconds), 60)
    hour, minute = divmod(minutes, 60)
    return f"{hour}h {minute:02d}m" if hour else f"{minute}m {second:02d}s"


def report(results: list[tuple[Path, str, float]], total: float) -> None:
    """每个 Notebook 输出一行，并汇总各种执行状态的数量。"""
    width = max(len(notebook.stem) for notebook, _, _ in results)
    print("\n" + "=" * 72)
    for notebook, status, duration in results:
        print(f"  {status:<8} {notebook.stem:<{width}}  {format_duration(duration):>8}")
    print("-" * 72)

    counts = [
        f"{sum(1 for _, status, _ in results if status == name)} {label}"
        for name, label in (("OK", "ok"), ("FAILED", "failed"), ("KILLED", "killed"))
    ]
    print(f"  {len(results)} notebooks: {', '.join(counts)} -- {format_duration(total)} total")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "notebooks",
        nargs="*",
        help="paths, names or globs; without any, the whitelist at the top of this script runs",
    )
    parser.add_argument(
        "-l",
        "--list",
        action="store_true",
        help="print the notebooks that would run, and stop",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        help="wall-clock limit for a whole notebook, in seconds",
    )
    parser.add_argument(
        "-c",
        "--cell-timeout",
        type=int,
        help="wall-clock limit for a single cell, in seconds",
    )
    args = parser.parse_args(argv)

    notebooks = select(args.notebooks)
    if args.list:
        print("\n".join(notebook.stem for notebook in notebooks))
        return 0

    # > 时间限制由 `run_notebook.py` 处理；只转发明确指定的选项。
    options: list[str] = []
    if args.timeout is not None:
        options += ["--timeout", str(args.timeout)]
    if args.cell_timeout is not None:
        options += ["--cell-timeout", str(args.cell_timeout)]
    limit = args.timeout if args.timeout is not None else DEFAULT_TIMEOUT

    results: list[tuple[Path, str, float]] = []
    start = time.monotonic()
    for index, notebook in enumerate(notebooks, start=1):
        print(f"\n===== [{index}/{len(notebooks)}] {notebook.stem} =====", flush=True)
        status, duration = run(notebook, limit, options)
        results.append((notebook, status, duration))

    report(results, time.monotonic() - start)
    return 0 if all(status == "OK" for _, status, _ in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

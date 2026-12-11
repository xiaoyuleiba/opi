# 执行文档中的 Jupyter Notebook

本目录是 [OPI 3.0.0 上游 `scripts/`](https://github.com/faccts/opi/tree/v3.0.0/scripts) 的简体中文版。README、脚本注释和文档字符串已翻译；参数、执行逻辑、结果输出和查找路径与上游一致。仓库的 nox 会话继续调用英文原版 `scripts/`，不会自动切换到本目录。

这些脚本对 `docs/contents/notebooks/` 中的 Notebook 做**冒烟测试**：逐个执行单元，检查是否有异常，不验证结果的数值是否正确。每个 Notebook 都在独立的临时目录中运行，随后清除该目录中的生成文件。

这些不是 pytest 测试。除 `--help` 或 `--list` 等只查看信息的命令外，Notebook 会**实际运行计算**，需要安装 ORCA 7。会话启动时的 `uv sync` 需要网络，完整执行一轮可能耗时数小时。

| 入口 | 用途 |
|---|---|
| `scripts_zh_opi3/run_notebook.py` | 执行一个 Notebook |
| `scripts_zh_opi3/sweep_notebooks.py` | 逐个在独立进程中执行一组 Notebook 并汇总结果 |
| `nox -s notebooks` | 通过上游脚本执行指定的 Notebook；未指定则按白名单执行 |
| `nox -s all_notebooks` | 通过上游脚本执行全部 Notebook，不限于白名单 |

两个 nox 会话都不是默认会话，直接运行 `nox` 不会自动执行 Notebook。

本目录的 `notebooks` 符号链接保留上游目标 `../docs/contents/notebooks`。因此直接按名称、白名单或通配模式调用本目录的脚本，执行的仍是**上游英文 Notebook**。若要运行某个中文 Notebook，请显式提供其文件路径，例如：

```bash
python scripts_zh_opi3/run_notebook.py docs_zh_opi3/contents/notebooks/how_to_opi.ipynb
```

## 通过 nox 执行

`--` 后面的参数全部转发给上游的 `scripts/sweep_notebooks.py`：

```bash
uv run nox -s notebooks                    # 执行白名单
uv run nox -s notebooks -- --list           # 只列出待执行项，不执行
uv run nox -s notebooks -- how_to_opi       # 按名称指定一个 Notebook
uv run nox -s notebooks -- how_to_opi led   # 按给定顺序执行多个 Notebook
uv run nox -s notebooks -- 'extrapolate_*' # 加引号以免 shell 提前展开
uv run nox -s all_notebooks                # 执行所有 Notebook
uv run nox -s all_notebooks -- --list      # 只列出全部待执行项
```

可提供文件主名（如 `how_to_opi`，不带 `.ipynb`）或路径。显式指定的 Notebook 不受白名单限制。

`all_notebooks` 等价于 `notebooks -- '*'`：执行 `docs/contents/notebooks/` 中的每个 Notebook。未纳入白名单的 Notebook 可能会失败，其中有些还依赖 `notebooks` 组未包含的软件包；如果确实需要从 PyPI 安装，可按下文使用 `PIP_NO_INDEX=0`。

### 依赖与运行环境

会话将 OPI 和 `notebooks` 依赖组装进 `.nox/notebooks`，并用该环境执行 Notebook。依赖组包含 `nbclient`、`nbformat`、`nbconvert`、`ipykernel`，以及 uv 创建的环境通常不自带的 `pip`。还预装了白名单 Notebook 自行安装的 `matplotlib`、`numpy`、`pandas`、`py3dmol` 和 `seaborn`。

Notebook 自行安装的依赖也放在该环境。许多 Notebook 开头的单元类似：

```python
!{sys.executable} -m pip install --upgrade pandas py3Dmol matplotlib
```

`sys.executable` 指向运行 Jupyter 内核的解释器，即这个会话的 Python。因此，安装目标是 `.nox/notebooks/lib/python3.*/site-packages`，而不是个人 Python 环境。

白名单 Notebook 通常不会真的安装新版本。`run_notebook.py` 默认设置 `PIP_NO_INDEX=1`，阻止 `pip` 访问 PyPI；白名单 Notebook 所需包均已按 `uv.lock` 安装。若想测试更新的版本，请更新锁文件，例如 `uv lock --upgrade-package pandas`。

若依赖组缺少所需包，Notebook 可能在后续导入时才失败：`!` 执行的 shell 命令失败，本身不一定会使单元抛出异常。可把所需包加入依赖组，或允许这一次执行访问 PyPI：

```bash
PIP_NO_INDEX=0 uv run nox -s notebooks -- chemeleon_orca
```

手动安装的包不会长期保留。下次会话开始时，`uv sync` 会恢复锁定版本并清除锁文件不包含的包。

## 白名单

上游 `scripts/sweep_notebooks.py` 顶部的 `WHITELIST` 决定 nox 默认执行哪些 Notebook；直接调用中文脚本时，则使用中文脚本中的对应列表。需要 GPU、额外许可证或超出常规测试时间的 Notebook 不列入默认范围。`nox -s notebooks -- --list` 可列出白名单。若白名单中的文件不存在，脚本会报错，而不是静默跳过。

## 超时

每个 Notebook 的总实际耗时上限为 60 分钟，单个单元的耗时上限为 45 分钟，先触及哪项限制就按哪项停止。批量脚本另外等待 120 秒，再请求运行器停止；随后给它 30 秒清理，强制终止仍在运行的内核、ORCA 等进程。

```bash
uv run nox -s notebooks -- led --timeout 7200 --cell-timeout 3600
```

## 查看结果

执行时显示单元进度，结束时逐项汇总，例如：

```text
========================================================================
  OK       how_to_opi     5.1 s
  FAILED   led           1m 03s
  KILLED   redox         1h 02m
------------------------------------------------------------------------
  3 notebooks: 1 ok, 1 failed, 1 killed -- 1h 03m total
```

- `FAILED`：Notebook 执行失败。上方会给出错误；如果是单元抛出异常，后续单元不会在错误状态下继续运行。
- `KILLED`：运行超出 Notebook 的总时限及宽限时间，批量脚本发起终止。
- 只有所有 Notebook 的状态均为 `OK` 时退出状态才为 0；否则 nox 会话报告失败。

Notebook 特意串行执行，以免多个 Notebook 同时向同一 Python 环境运行 `pip install`，导致环境损坏。

## 不通过 nox

也可以在已安装 `notebooks` 依赖组的环境中单独调用：

```bash
python scripts_zh_opi3/sweep_notebooks.py --list
python scripts_zh_opi3/sweep_notebooks.py how_to_opi
python scripts_zh_opi3/run_notebook.py docs/contents/notebooks/how_to_opi.ipynb
python scripts_zh_opi3/run_notebook.py --help
```

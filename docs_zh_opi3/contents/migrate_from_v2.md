# 从 OPI 2 迁移到 OPI 3

OPI 3.0.0 需要 ORCA 7.0.0 或更高版本。若仍使用 ORCA 6.1.1，请继续使用 OPI 2。推荐将两个版本安装在独立的 Python 虚拟环境中，不要让 OPI 3 指向 ORCA 6.1.1 的二进制文件。

本页根据 [OPI 3.0.0 发布记录](https://github.com/faccts/opi/blob/v3.0.0/CHANGELOG.md#300---2026-12-08) 整理，重点列出旧脚本中容易漏改的地方。

| OPI 2 脚本中的写法或假设 | OPI 3 中应检查的变化 |
| --- | --- |
| `Output` 的 getter 用法不当时仍可期待 `None` | 调用不当会抛出异常，例如 `OpiOutputNotParsedError`、`OpiOutputIndexError` 或 `TypeError`。`None` 仍表示输出中没有该值。 |
| `get_hl_gap()` 返回单个能隙 | 现在返回分别在 α、β 轨道内求得的能隙（eV）；限制性计算返回 `(gap, None)`。 |
| 自定义块类继承 `Block` | 现在继承抽象基类 `BlockABC`；`Block` 用于创建任意块。 |
| OPI `v2.0.0` 发布版的 `Input.add_blocks()` 默认忽略重复添加的同名块 | OPI 3 默认合并同名块，后传入的非 `None` 值覆盖原值。OPI 2 中文归档所依据的后续提交也已采用合并行为。 |
| 用 `SimpleKeyword` 表示一个关键字 | 单个关键字现在由 `ORCAKeyword` 表示；`SimpleKeyword` 是各关键字组的集合。 |
| `Runner.run_orca()` 或 `run_orca_plot()` 使用 `silent` | 改用 `stdout` 和 `stderr`；`BaseRunner.run()` 返回 `RunResult`。 |
| `Solvation`、`Wft.HF` 或 `Wft.HF_3C` | 分别改为 `SolvationOption`、`Method.HF` 或 `Method.HF_3C`。 |
| `BlockFrag.xzyfraglib`；`BlockCis.saveunrnatorb`（也见 `BlockTddft`） | 分别改用 `xyzfraglib` 和 `unrelaxednatorb`；`BlockCasscf.printwf` 移入 CI 子块，成为 `CasscfCi.printwf`。 |
| 假定任意 `Structure` 已知电荷和多重度 | 二者未知时为 `None`；需要写入计算输入时请明确提供。 |

一些常用结果（如最终能量、梯度、结构及热化学）在 JSON 缺失或不全时可从 `.out` 回退解析。`strict=False` 能容忍个别字段校验失败，但不能替代对计算状态、收敛和结果完整性的检查。Hirshfeld 和 MBIS 数据的字段 `spin` 已改为 `atomicspin`。单位常数也已与 ORCA 一致；旧脚本换算出的数值末位可能因此变化。

## 新教程与示例入口

- 新增光谱教程：[UV/Vis](notebooks/uvvis_spectrum.ipynb)、[VCD](notebooks/vcd_spectrum.ipynb)、[NMR](notebooks/nmr_spectrum.ipynb)。
- `opi.simple_tasks` 提供一次调用即可执行常见工作的任务类：`SinglePointTask`、`OptTask`、`FreqTask`、`EngradTask`、`GoatTask`、`NebTask`。
- [中文计算示例索引](https://github.com/xiaoyuleiba/opi/tree/main/examples_zh_opi3) 包含 SURFF、DHS/IRC、TD-DFT Hessian、AUTOCI 和 MC-RPA 等用法。

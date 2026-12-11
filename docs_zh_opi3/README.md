# OPI 3 中文手册（ORCA 7）

本译本对应 [OPI v3.0.0](https://github.com/faccts/opi/tree/v3.0.0)，上游提交 `0b0220fbbdf18c3fc5574a0a2e6daa834cced5a1`。需要 ORCA 7.0.0 或更高版本，以及 Python 3.11 或更高版本。ORCA 6.1.1 用户请使用 [OPI 2 中文归档](../docs_zh_opi2/)。

## 内容

| 路径 | 内容 |
| --- | --- |
| [手册首页](index.md) | 6 份上游手册文档的中文译本，另附 [OPI 2 → 3 迁移说明](contents/migrate_from_v2.md) |
| [Notebook 教程](contents/notebooks/) | 22 份教程，含新版 UV/Vis、VCD 与 NMR 教程 |
| [教程脚本](contents/scripts/) | 14 份教程脚本，翻译说明、注释和文档字符串 |
| [计算示例](../examples_zh_opi3/) | 93 个示例及中文索引，保留上游配套输入和数据 |
| [Notebook 运行工具](../scripts_zh_opi3/) | 两个运行脚本与中文使用说明 |
| `contents/api/`（构建后生成） | 从 OPI 3 源码生成的 API 参考，复用 OPI 2 术语与译文，并补译部分新版接口；未命中的条目保留英文 |

未变化的上游段落尽量复用 OPI 2 中文译文。Notebook 只改 Markdown 说明，代码、现有输出及元数据与 OPI 3 上游一致。脚本保留可执行语句、运行时常量、计算参数及文件名；用于文档和帮助页的文档字符串可以显示中文。不把 OPI 2 的运行逻辑移植到 OPI 3。源代码许可、原始作者和引用沿用仓库的 [LICENSE](../LICENSE) 与 [CITATION.cff](../CITATION.cff)。

## 构建与检查

从 fork 的根目录执行：

```bash
cd docs_zh_opi3
make html
```

生成入口为 `_build/html/index.html`。同一目录也支持 `make singlehtml` 和 `make epub`。HTML 构建使用 Notebook 已保存的输出，不执行 ORCA。若在未来的 fork 主分支上构建此版本，请用发布译本的提交或在 OPI v3.0.0 工作树中复制本目录，以免 AutoAPI 使用更晚的源码。

### 构建 PDF（LuaLaTeX）

在 `docs_zh_opi3/` 中运行：

```bash
make pdf
```

`make latexpdf` 是同义命令，PDF 位于 `_build/latex/OPI-zh.pdf`。`make latex` 只生成 LaTeX 源码，不编译。构建需要 LuaLaTeX、latexmk、makeindex、CTeX、LuaTeX-ja、Fandol 和 DejaVu 字体，以及用于将 SVG 转成 PDF 的 Inkscape。macOS 上可使用完整的 [MacTeX](https://tug.org/mactex/)；如找不到 TeX 命令，请把 `/Library/TeX/texbin` 加入 `PATH`。默认会查找 `/Applications/Inkscape.app` 或 `PATH` 中的 `inkscape`，也可传入 `make pdf INKSCAPE=/path/to/inkscape`。

PDF 使用 Notebook 已保存的静态图片，不运行 ORCA，也不包含交互式分子查看器。此目标不会改变 Notebook 源文件。

### 完整性检查

在仓库根目录，从包含对应英文源树的提交运行：

```bash
python3 docs_zh_opi3/_tools/check_translation.py
python3 docs_zh_opi3/_tools/check_examples_translation.py
```

检查覆盖 Notebook 单元和元数据、受保护的公式及代码片段、Python AST 与配套数据；不启动 ORCA。API 参考并非逐项全译。

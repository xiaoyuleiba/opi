# ORCA Python 接口（OPI 3）示例

本目录是 [FACCTs OPI v3.0.0 示例](https://github.com/faccts/opi/tree/v3.0.0/examples)的简体中文译本，包含 93 个示例及配套输入文件。OPI 3 需要 ORCA 7.0.0 或更高版本。计算代码、运行时输出字符串和配套数据沿用上游；只翻译说明、注释和文档字符串。

这些示例有两个用途：

- **学习资源**：演示如何用 OPI 设置和运行典型 ORCA 计算。
- **集成测试**：上游测试套件（见 [`tests/examples`](../tests/examples/)）执行英文原版示例，验证 OPI 的基本功能与 ORCA 接口。中文副本可用来阅读和手动运行。

## 运行示例

从对应的示例目录运行：

```bash
python3 job.py
```

在该目录中运行可以让脚本按相对路径找到输入文件。各示例所需的 ORCA 及可选依赖与上游相同；例如，`exmp065_pyscf_roundtrip` 需要 PySCF。

## 维护译本

修改英文示例后，应更新相应测试并确认仍能通过，再同步译文。新增示例时，应更新下表，尽可能添加相应测试。请勿翻译诸如 ORCA 输入关键词、Python 标识符、文件名和运行时输出等需要和实际计算一致的内容。

## 示例列表

| 目录 | 内容 |
| --- | --- |
| [exmp001_scf](exmp001_scf/) | 执行 HF/def2-SVP 单点计算 |
| [exmp002_scf_ccsdt](exmp002_scf_ccsdt/) | 执行 CCSD(T)/def2-SVP 单点计算 |
| [exmp003_opt](exmp003_opt/) | 执行 wB97X-3c 几何优化 |
| [exmp004_freq](exmp004_freq/) | 执行 TPSS/def2-SVP 频率计算 |
| [exmp005_dft](exmp005_dft/) | 使用自定义 D3 参数执行 B3LYP-D3/def2-SVP 单点计算 |
| [exmp006_mp2](exmp006_mp2/) | 执行 MP2/def2-TZVP 单点计算 |
| [exmp007_cpcm](exmp007_cpcm/) | 采用水的 CPCM 隐式溶剂化模型，执行 BP86/def2-SVP 单点计算 |
| [exmp008_relativ_corr](exmp008_relativ_corr/) | 采用 ZORA 近似处理标量相对论效应，执行 BP86/SARC-ZORCA-SVP 计算 |
| [exmp009_rama](exmp009_rama/) | 使用 PBE0/def2-SVP 计算拉曼光谱 |
| [exmp010_uvvis](exmp010_uvvis/) | 使用 B3LYP/def2-TZVP + CPCM(Hexane) 执行 TD-DFT 计算 |
| [exmp011_epr](exmp011_epr/) | 使用 B3LYP/EPR-II 计算 EPR 性质 |
| [exmp012_nmr](exmp012_nmr/) | 使用 RI-MP2/pcSseg-2 计算 NMR 性质 |
| [exmp013_bs](exmp013_bs/) | 使用 B3LYP/SVP（B3LYP/G）执行破缺对称性计算 |
| [exmp014_led](exmp014_led/) | 使用 DLPNO-CCSD(T)/cc-pVDZ 执行 LED 分解，包括 ADLD 和 ADEX |
| [exmp015_pop_analysis](exmp015_pop_analysis/) | 获取 DSD-PBEP86/def2-SVP 的多种布居分析结果 |
| [exmp016_autoci](exmp016_autoci/) | 使用 AUTO-CI 执行 CISD/def2-SVP 单点计算 |
| [exmp017_roci](exmp017_roci/) | 执行 ROCIS 计算 |
| [exmp018_cipsi](exmp018_cipsi/) | 执行 ICE-CI 计算 |
| [exmp019_engrad](exmp019_engrad/) | 使用 r²SCAN-3c 计算能量和梯度 |
| [exmp020_smd](exmp020_smd/) | 执行 r²SCAN-3c+SMD(Water) 计算 |
| [exmp021_basis](exmp021_basis/) | 为氧添加弥散函数，执行 BP86/def2-SVP 能量计算 |
| [exmp022_scf_block](exmp022_scf_block/) | 执行 PBE0/def2-SVP 能量计算，并旋转初始 SCF 猜测轨道 |
| [exmp023_thermo](exmp023_thermo/) | 从频率计算中获取统计热力学校正 |
| [exmp024_blocks](exmp024_blocks/) | 演示输入块的使用 |
| [exmp025_goat](exmp025_goat/) | 执行 GOAT 构象搜索 |
| [exmp026_scan](exmp026_scan/) | 扫描键长、键角和二面角 |
| [exmp027_constraints](exmp027_constraints/) | 执行带约束的几何优化 |
| [exmp028_nevpt2](exmp028_nevpt2/) | 执行 NEVPT2 计算 |
| [exmp029_oomp2](exmp029_oomp2/) | 执行 OO-MP2 计算 |
| [exmp030_eom](exmp030_eom/) | 执行 EOM-CCSD 计算 |
| [exmp031_dlpno_ccsdt](exmp031_dlpno_ccsdt/) | 执行 DLPNO-CCSD(T) 计算 |
| [exmp032_fragbasis](exmp032_fragbasis/) | 为不同片段指定不同基组 |
| [exmp033_mo_getters](exmp033_mo_getters/) | 访问分子轨道数据 |
| [exmp034_strucfile](exmp034_strucfile/) | 通过外部文件向 ORCA 传递结构 |
| [exmp035_moplot](exmp035_moplot/) | 根据密度或分子轨道生成用于绘图的 Cube 文件 |
| [exmp036_solvator](exmp036_solvator/) | 运行 ORCA 自动溶剂化工作流 solvator |
| [exmp037_s2](exmp037_s2/) | 从非限制性计算中获取 S² 期望值 |
| [exmp038_integrals](exmp038_integrals/) | 从计算中获取积分 |
| [exmp039_neb](exmp039_neb/) | 使用 NEB 搜索过渡态 |
| [exmp040_xyzfraglib](exmp040_xyzfraglib/) | 使用外部片段库 frag_lib.xyz 分配片段 |
| [exmp041_graph](exmp041_graph/) | 输出可用计算结果的概览 |
| [exmp042_element](exmp042_element/) | 访问结构中各元素的原子序数 |
| [exmp043_dummy_atom](exmp043_dummy_atom/) | 执行包含虚原子的计算 |
| [exmp044_from_ase](exmp044_from_ase/) | 从 ASE Atoms 对象获取结构 |
| [exmp045_existing_calc](exmp045_existing_calc/) | 获取已有计算的结果 |
| [exmp046_server](exmp046_server/) | 演示如何通过 OpiServer 使用 ExtOpt 方法 |
| [exmp047_trj](exmp047_trj/) | 对多结构 XYZ 轨迹文件中的所有结构执行计算 |
| [exmp048_loc_gbw](exmp048_loc_gbw/) | 读取局域化分子轨道系数，并将积分变换到 LMO 基下 |
| [exmp049_arbitrary_block_variable](exmp049_arbitrary_block_variable/) | 在 SCF 块中使用任意块变量 |
| [exmp050_docker](exmp050_docker/) | 使用 DOCKER 在 SURFF 力场上对接两个水分子 |
| [exmp051_libxc](exmp051_libxc/) | 通过 method 块修改 DFT LibXC 参数 |
| [exmp052_densities](exmp052_densities/) | 执行 UHF 计算，并获取 AO 基下的密度和自旋密度 |
| [exmp053_opencosmors](exmp053_opencosmors/) | 运行 OpenCOSMO-RS 任务 |
| [exmp054_casscf_fcidump](exmp054_casscf_fcidump/) | 从 CASSCF 试运行和完整 CASSCF 计算中分别导出活性空间积分至 FCIDUMP 文件 |
| [exmp055_gfnff_fallback](exmp055_gfnff_fallback/) | 执行 GFN-FF 优化，并提取能量、梯度和结构 |
| [exmp056_optts_freq](exmp056_optts_freq/) | 执行 GFN2-xTB 过渡态优化和频率计算，并提取虚频 |
| [exmp057_to_ase](exmp057_to_ase/) | 将优化后的 Structure 转换为 ASE Atoms 对象 |
| [exmp058_write_gbw](exmp058_write_gbw/) | 根据已解析的输出数据写出 GBW 文件，并将其用作 SCF 初猜 |
| [exmp059_singlepoint_simpletask](exmp059_singlepoint_simpletask/) | 使用 `SinglePointTask` 执行采用 CPCM（水）的 B3LYP/def2-SVP 单点计算 |
| [exmp060_goat_simpletask](exmp060_goat_simpletask/) | 使用 `GoatTask` 在 GFN2-xTB 势能面上进行 GOAT 构象搜索 |
| [exmp061_freq_simpletask](exmp061_freq_simpletask/) | 使用 `FreqTask` 执行 TPSS/def2-SVP 频率计算 |
| [exmp062_opt_simpletask](exmp062_opt_simpletask/) | 使用 `OptTask` 执行采用 CPCM（水）的 B3LYP/def2-SVP 几何优化 |
| [exmp063_engrad_simpletask](exmp063_engrad_simpletask/) | 使用 `EngradTask` 以 r²SCAN-3c 计算能量和梯度 |
| [exmp064_orca_mm_forcefield](exmp064_orca_mm_forcefield/) | 用 `orca_mm` 生成、复制、合并和拆分 ORCA 力场文件，并运行 QM/MM 计算 |
| [exmp065_pyscf_roundtrip](exmp065_pyscf_roundtrip/) | 在 ORCA 与 PySCF 之间往返转换重元素 HF 波函数（BiH₃，含 ECP 的 def2-QZVPP），再以 PySCF 轨道作为 ORCA 的 SCF 初猜（需要 PySCF） |
| [exmp066_add_basis_shells](exmp066_add_basis_shells/) | 在 `%basis`（`addgto`）中通过 `BasisShell` 对象为水分子的氧各添加一个 s 型和 p 型弥散壳层 |
| [exmp067_neb_simpletask](exmp067_neb_simpletask/) | 用 `NebTask` 和 GFN2-xTB 执行乙烷内旋转的爬山图像 NEB 计算 |
| [exmp068_surff](exmp068_surff/) | 用 SURFF 力场分别从笛卡尔坐标、mol 文件、固定拓扑的变形几何结构出发优化咖啡因 |
| [exmp069_surff_rdkit_topology](exmp069_surff_rdkit_topology/) | 从相同几何结构出发，使用 RDKit 提供的不同拓扑做 SURFF 优化，分别得到环己烯或丁二烯与乙烯 |
| [exmp070_surff_goat_simpletask](exmp070_surff_goat_simpletask/) | 通过简化任务接口，在 SURFF 力场上用 GOAT 搜索布洛芬的构象 |
| [exmp071_surff_protein](exmp071_surff_protein/) | 通过简化任务接口与 SURFF 力场，优化一个含 1000 多个原子的蛋白质的氢原子位置 |
| [exmp072_qm_xtb_surff](exmp072_qm_xtb_surff/) | 对水团簇中的苯酚做 QM/SURFF 优化，在 QM 区使用 GFN2-xTB |
| [exmp073_qm_dft_surff](exmp073_qm_dft_surff/) | 对水团簇中的苯酚做 QM/SURFF 单点计算，在 QM 区使用 r²SCAN-3c |
| [exmp074_dhs_sn2](exmp074_dhs_sn2/) | 用 Dewar–Healy–Stewart（DHS）方法与 GFN2-xTB 寻找 SN2 反应 Cl⁻ + CH₃Br 的过渡态 |
| [exmp075_irc_sn2](exmp075_irc_sn2/) | 从 SN2 反应过渡态出发，沿内禀反应坐标（IRC）追踪至反应物和产物复合物 |
| [exmp076_psa](exmp076_psa/) | 计算甲醇的极性与非极性表面积 |
| [exmp077_coach](exmp077_coach/) | 使用 COACH 泛函分别以 RIJCOSX 和 RIJK 计算苯的垂直电离势 |
| [exmp078_tddft_hessian](exmp078_tddft_hessian/) | 优化 LiH 的第一激发态，并用解析 TD-DFT（TDA）Hessian 计算谐振频率 |
| [exmp079_deltascf](exmp079_deltascf/) | 用自旋纯化 DeltaSCF 计算甲醛最低单激发对应的单重态和三重态激发能 |
| [exmp080_rpa_sigma](exmp080_rpa_sigma/) | 计算 PBE 参考态上的 RI-RPA 相关能及其 sigma 泛函校正，并在 C-PCM（水）中以 RI-RPA 优化结构 |
| [exmp081_dlpno_ccsdt_cpcm](exmp081_dlpno_ccsdt_cpcm/) | 对水分子分别执行气相及 C-PCM（水）中的 DLPNO-CCSD(T) 单点计算 |
| [exmp082_autoci_gradient](exmp082_autoci_gradient/) | 用 AUTOCI 模块计算氟化氢的解析 CCSD(T) 梯度 |
| [exmp083_autoci_nmr](exmp083_autoci_nmr/) | 用 AUTOCI 模块计算氟化氢的 CCSD(T) NMR 屏蔽常数，并与 Hartree–Fock 结果比较 |
| [exmp084_steom](exmp084_steom/) | 用 DLPNO-STEOM-CCSD 计算 CO 激发能，用 UHF STEOM-CCSD 计算 NO 自由基的 K 边芯激发能 |
| [exmp085_ip_eom](exmp085_ip_eom/) | 用开壳层 IP-EOM-DLPNO-CCSD 计算 OH 自由基的 α 和 β 电离能 |
| [exmp086_xray](exmp086_xray/) | 用 IP-EOM-DLPNO-CCSD 和 STEOM-CCSD 计算 CO 的芯电离能（XPS）和芯激发能（XAS） |
| [exmp087_avas](exmp087_avas/) | 用 AVAS 构建 [CoCl₄]²⁻ 中 Co 的 3d 活性空间以及苯的 π 活性空间 |
| [exmp088_cas_entropy](exmp088_cas_entropy/) | 根据 CASSCF 单轨道熵和轨道间相互关联，选择键长拉伸的 N₂ 的活性空间 |
| [exmp089_casdft](exmp089_casdft/) | 以态平均 CASSCF 为基础，用多组态对密度泛函理论（MC-PDFT，ctPBE）计算 N₂ 的单重态和三重态 |
| [exmp090_ice_nevpt2](exmp090_ice_nevpt2/) | 以采用 ICE-CI 求解器的 CASSCF 为参考，计算 N₂ 的 FIC-NEVPT2 能量 |
| [exmp091_autoci_mr](exmp091_autoci_mr/) | 以 N₂ 的 CASSCF 为参考，用 AUTOCI 计算多参考相关方法的能量（RIC-MRCCSD、FIC-NEVPTX(SD)） |
| [exmp092_rasci](exmp092_rasci/) | 以 F₂ 的 CASSCF(2,2) 为参考，执行 MRCISD 型 RASCI 计算 |
| [exmp093_mcrpa](exmp093_mcrpa/) | 用 CASSCF 线性响应（MC-RPA）计算 OH 自由基的激发能 |

# 中性原子量子计算 技术全景图谱报告

> 生成日期：2026-03-04 | 方法论：Academic Origin Tracking (AOT)

---

## 一、赛道概述

中性原子量子计算是当前最具发展潜力的量子计算技术路线之一。该技术利用激光冷却并捕获的单个中性原子（如铷、铯、锶等）作为量子比特，通过光镊（Optical Tweezers）或光晶格（Optical Lattice）将原子精确排列成可编程阵列，利用 Rydberg 激发实现原子间强相互作用，从而执行量子逻辑门操作。

该赛道的核心优势在于：**超强可扩展性**（光镊可灵活调控大量原子）、**长相干时间**（秒级，远超超导路线）、**高并行性**（激光可同时操控多个原子）、以及**无需极端低温**（部分方案可室温运行）。自2023年以来，中性原子系统已突破千量子比特大关，并在纠错码和逻辑量子比特方面取得重要进展。

全球投资加速：2024年量子计算私人投资超$20亿，2025年前三季度达$37.7亿。中性原子赛道成为最受资本青睐的技术路线之一，QuEra 已达独角兽估值，Infleqtion 于2026年2月成为首家上市的中性原子量子计算公司。

---

## 二、技术路线划分

本图谱识别出 **3 条核心技术路线**（国内公司/学者按各自技术方案分散归入对应路线）：

### 1. Rydberg 光镊阵列路线
- **核心方案**：光镊捕获碱金属原子（铷/铯）+ Rydberg 激发实现两比特门
- **学术源头**：
  - Harvard 支线：Willis Lamb → Marlan Scully → Mikhail Lukin → QuEra
  - 法国支线：Cohen-Tannoudji/Aspect → Browaeys/Dalibard → Pasqal
  - 🇨🇳 中国支线：Zeilinger → 潘建伟 → 中科大 Rydberg 阵列世界纪录
- **代表公司**：QuEra ($247M+)、Pasqal (€100M+)、🇨🇳 不筹量子、两仪万象、原子矩阵等
- **关键突破**：2000年 Rydberg 量子门理论、2016年原子重排、2024年 2024 无缺陷阵列

### 2. JILA-Colorado 核自旋 & 冷原子路线
- **核心方案**：核自旋量子比特（Atom Computing）+ 冷原子芯片平台（Infleqtion）+ 冷原子干涉精密测量
- **代表公司**：Atom Computing ($272M)、Infleqtion ($550M+, IPO)、🇨🇳 中科酷原
- **学术源头**：John Hall (诺奖2005) → Jun Ye → Ben Bloom；Dana Anderson → Mark Saffman

### 3. MPQ-Bloch 光晶格路线
- **核心方案**：碱土金属锶原子 + 光晶格（非光镊）
- **代表公司**：planqc（€50M Series A）
- **学术源头**：T.W. Hänsch (诺奖2005) → Immanuel Bloch → Johannes Zeiher

> ⚠️ **重要说明**：国内公司不再按地域分组为「中国路线」，而是根据其核心技术方案归入对应的全球技术流派。例如：潘建伟团队（Rydberg 阵列）→ 路线1；中科酷原（冷原子干涉）→ 路线2。

---

## 三、全部节点清单

### 里程碑节点（红色）

| 名称 | 年份 | 简介 | 置信度 |
|------|------|------|--------|
| 1997 诺贝尔物理学奖 | 1997 | 激光冷却与捕获原子（Chu/Cohen-Tannoudji/Phillips） | 100% |
| Rydberg 量子门论文 | 2000 | Jaksch-Zoller-Lukin, PRL | 100% |
| 2018 诺贝尔物理学奖 | 2018 | 光镊（Ashkin） | 100% |
| 2022 诺贝尔物理学奖 | 2022 | 纠缠光子（Aspect/Clauser/Zeilinger） | 100% |
| 2022 Breakthrough Prize | 2022 | 光晶格钟（Jun Ye/Katori） | 100% |

### 核心人物节点（青色）

| 姓名 | 所属路线 | 身份 | 关键贡献 | 置信度 |
|------|----------|------|----------|--------|
| Willis Lamb | Rydberg 光镊 | 诺奖1955 | 量子电动力学实验验证 | 100% |
| Marlan Scully | Rydberg 光镊 | Texas A&M 教授 | 量子光学理论 | 95% |
| Peter Zoller | Rydberg 光镊 | Innsbruck 教授 | Rydberg 量子门理论 | 100% |
| Mikhail Lukin | Rydberg 光镊 | Harvard 教授 | QuEra 创始人 | 100% |
| Cohen-Tannoudji | Rydberg 光镊 | 诺奖1997 | 激光冷却 | 100% |
| Alain Aspect | Rydberg 光镊 | 诺奖2022 | Bell 不等式验证，Pasqal 创始人 | 100% |
| Jean Dalibard | Rydberg 光镊 | ENS/Collège de France | 磁光阱发明 | 95% |
| Philippe Grangier | Rydberg 光镊 | Institut d'Optique | 单光子实验 | 95% |
| Antoine Browaeys | Rydberg 光镊 | CNRS 研究主任 | Pasqal 创始人 | 100% |
| Thierry Lahaye | Rydberg 光镊 | CNRS 研究员 | Pasqal 创始人 | 95% |
| G.-O. Reymond | Rydberg 光镊 | Pasqal CEO | Pasqal CEO | 90% |
| Anton Zeilinger | Rydberg 光镊 | 诺奖2022 | 潘建伟导师 | 100% |
| 🇨🇳 潘建伟 | Rydberg 光镊 | 中科大/中科院 | 2024阵列世界纪录 | 100% |
| 🇨🇳 陆朝阳 | Rydberg 光镊 | 中科大 | 中性原子实验负责人 | 90% |
| 🇨🇳 钟翰森 | Rydberg 光镊 | 上海量子中心 | AI驱动原子重排 | 85% |
| 🇨🇳 陈文兰 | Rydberg 光镊 | 清华大学 | FPGA控制系统 | 80% |
| 🇨🇳 尤力 | Rydberg 光镊 | 清华大学 | Rydberg 阵列量子模拟 | 85% |
| 🇨🇳 李晓鹏 | Rydberg 光镊 | 复旦大学 | 不筹量子创始人 | 90% |
| John Hall | JILA 核自旋 | 诺奖2005 | 光学频率梳 | 100% |
| Jun Ye 叶军 | JILA 核自旋 | JILA/NIST 教授 | 世界最精确原子钟 | 100% |
| Dana Anderson | JILA 冷原子 | CU Boulder 教授 | Infleqtion 创始人 | 95% |
| Mark Saffman | JILA 冷原子 | Wisconsin 教授 | Rydberg 门实验先驱 | 95% |
| Ben Bloom | JILA 核自旋 | Atom Computing CEO | 核自旋量子比特 | 95% |
| T.W. Hänsch | MPQ 光晶格 | 诺奖2005 | 光学频率梳 | 100% |
| Immanuel Bloch | MPQ 光晶格 | MPQ 科学主任 | 光晶格量子模拟 | 100% |
| Johannes Zeiher | MPQ 光晶格 | planqc 创始人 | 量子多体系统实验 | 90% |

### 公司/机构节点（绿色）

| 公司 | 国家 | 路线 | 融资 | 估值/阶段 | 置信度 |
|------|------|------|------|-----------|--------|
| QuEra Computing | 🇺🇸 | Rydberg 光镊 | $247M+ | 独角兽 ~$1B+ | 100% |
| Pasqal | 🇫🇷 | Rydberg 光镊 | €100M+ | 冲击独角兽 | 100% |
| Atom Computing | 🇺🇸 | JILA 核自旋 | $272M | Series C | 100% |
| Infleqtion | 🇺🇸 | JILA 冷原子 | $550M+ | IPO (INFQ) | 100% |
| planqc | 🇩🇪 | MPQ 光晶格 | €50M | Series A | 100% |
| 中科酷原 CASCA | 🇨🇳 | JILA 冷原子 | ~1亿元 | 战略融资 | 90% |
| 不筹量子 BuChou | 🇨🇳 | Rydberg 光镊 | 数千万 | 天使轮 | 90% |
| 原子矩阵 MatriQ | 🇨🇳 | Rydberg 光镊 | 种子轮 | 早期 | 70% |
| 两仪万象 | 🇨🇳 | Rydberg 光镊 | 天使轮 | 早期 | 75% |
| 无量量子 | 🇨🇳 | Rydberg 光镊 | A轮 | 早期 | 70% |
| 旷潼量子 | 🇨🇳 | Rydberg 光镊 | 未公开 | 早期 | 65% |
| QUANTier | 🇭🇰 | Rydberg 光镊 | 早期 | 早期 | 70% |

---

## 四、关键发现

### 1. 诺奖密度极高
本赛道直接关联 **6 位诺奖得主**（Lamb 1955、Cohen-Tannoudji 1997、Ashkin 2018、Aspect/Zeilinger 2022、Hall/Hänsch 2005），是所有量子计算技术路线中诺奖密度最高的。

### 2. 师承网络密集
- **法国路线**师承最紧密：Cohen-Tannoudji → Dalibard → Lahaye → Pasqal；Aspect → Browaeys + Grangier → Reymond → Pasqal
- **Harvard 路线**跨大洲：Lamb (Yale) → Scully (Texas A&M) → Lukin (Harvard)，同时 Zoller (Innsbruck) 跨洋合作
- **JILA 路线**两条平行线：Hall → Ye → Bloom (Atom Computing) 和 Anderson → Saffman (Infleqtion)

### 3. 中国赛道爆发
2025-2026年是中国中性原子量子计算的密集融资期，7家创业公司中有5家在此期间完成融资。学术实力（2024无缺陷阵列世界纪录）开始向商业转化，但公司整体仍处早期（种子轮/天使轮/A轮）。

### 4. 关键人才流动
- Lukin 和 Browaeys **独立开发**原子重排技术（2016），分别导向 QuEra 和 Pasqal
- Saffman (JILA 路线) 实验验证了 Lukin (Harvard 路线) 的 Rydberg 理论
- 潘建伟从 Zeilinger (Vienna) 带回量子信息技术，在中科大建立了中国最强量子团队

### 5. 技术路线分化清晰
- **光镊 vs 光晶格**：主流（Harvard/法国/JILA）用光镊，planqc 独辟蹊径用光晶格
- **铷/铯 vs 锶**：前者用于 Rydberg 门，后者用于光晶格时钟转化
- **核自旋 vs 电子态**：Atom Computing 用核自旋比特（超长相干），其他多用电子态

---

## 五、图谱统计

| 指标 | 数值 |
|------|------|
| 总节点数 | 57 |
| 总边数 | 39 |
| 技术路线分组 | 3 |
| 时间线节点 | 8 |
| 里程碑节点 | 5 |
| 核心人物节点 | 26 |
| 公司/机构节点 | 12 |
| 路线注解节点 | 3 |
| 诺奖得主 | 6 |
| 跨流派连线 | 5 |

---

## 六、溯源验证表

> 以下表格列出关键师承/创办关系的信息来源，便于 spot-check 验证。

| 人物 | 关系声明 | Source 1 | Source 2 | 置信度 | 状态 |
|------|---------|----------|----------|--------|------|
| Lukin → Scully | PhD advisor (Texas A&M 1998) | OpenAlex Author Page | Harvard faculty bio | 100% | ✅ 已验证 |
| Zoller + Lukin | 合著 Rydberg 论文 PRL 2000 | PRL 原文 | OpenAlex citations | 100% | ✅ 已验证 |
| Aspect → Browaeys | PhD advisor (Institut d'Optique) | Nobel Prize bio | Pasqal 官网 | 100% | ✅ 已验证 |
| Dalibard → Cohen-Tannoudji | PhD advisor (ENS Paris 1986) | Collège de France bio | OpenAlex | 95% | ✅ 已验证 |
| Hall → Jun Ye | PhD advisor (CU Boulder) | Nobel Prize bio | JILA 官网 | 100% | ✅ 已验证 |
| Ye → Ben Bloom | PhD advisor (CU Boulder) | Atom Computing 官网 | LinkedIn | 95% | ✅ 已验证 |
| Anderson → Saffman | PhD advisor (CU Boulder) | UW-Madison faculty page | Infleqtion bio | 95% | ✅ 已验证 |
| Hänsch → Bloch | PhD advisor (LMU Munich 2000) | Nobel Prize bio | MPQ 官网 | 100% | ✅ 已验证 |
| Zeilinger → 潘建伟 | PhD advisor (Innsbruck 1999) | Nobel Prize bio | 中科大官网 | 100% | ✅ 已验证 |
| 李晓鹏 | PhD: 匹兹堡大学 / Postdoc: 马里兰 | 复旦大学官网简历 | 搜索结果 | 90% | ⚠️ 单源 |
| 陈文兰 → 两仪万象 | 可能关联（清华高研院） | 新闻报道 | 无第二源 | 75% | ❓ 待确认 |
| 尤力 | 海外师承未查证 | 清华大学官网 | 策略1-5未找到海外信息 | 85% | 🔍 孤儿 |
| 原子矩阵创始人 | 创始人信息未公开 | 融资新闻 | 无 | 70% | 🔍 孤儿 |
| 无量量子/旷潼量子 | 核心团队信息有限 | 工商信息 | 行业报道 | 65-70% | 🔍 孤儿 |

---

*本报告由 Technology Mapping Skill (AOT 方法论) 自动生成 | 更新日期：2026-03-04*

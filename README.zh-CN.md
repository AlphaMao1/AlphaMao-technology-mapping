# Technology Mapping

[English](README.md) | **简体中文**

**面向硬科技投资与前沿赛道研究的可审计技术源流与商业化图谱引擎（Agent Skill + 双模态渲染器）。**

MIT License · Python 3.10+ · Graphviz + Matplotlib

<p>
  <img src="./examples/exhibit_02_tech_mapping.png" alt="Magnetic Confinement Fusion Technology Map" width="100%">
</p>

## 为什么有用

研究核聚变、脑机接口、类脑计算、量子计算等硬科技赛道时，仅靠创投新闻往往只看到表层公司名单，看不清**“为什么分化出这些技术路线”**与**“核心工程团队到底从哪座实验室/大科学装置溢出”**。

本工具采用 **数据与视图严格分离** 架构：先通过多源逆向溯源形成唯一一份可审计的 `canonical JSON`，再按阅读场景一键渲染为**全景研究图（Graphviz Atlas）**或 **16:9 汇报泳道图（Slide Swimlane Matrix）**。

## 核心防幻觉与工程边界（Design Guardrails）

1. **关系强度与证据置信度双轴正交**：每条边同时记录 `relation_strength`（`tier1 | tier2 | tier3`，回答技术传承有多直接）与 `evidence_confidence`（`{level, score, source_refs}`，回答证据有多充分）；**无 `source_refs` 的节点或边禁止进入图谱**，`tier3` 普通引用留作审计但默认不渲染。
2. **三类硬科技传承载体全覆盖**：突破单一“查博士导师”的局限，同时覆盖学术师承（OpenAlex + Wikidata P184）、大科学工程/母体实验室成建制溢出（`lab` / `spun_off`）与产学研连续创业。
3. **单一数据源多视图选择**：`overview`、`vc`、`genealogy`、`china` 均由同一份 `*.techmap.json` 筛选渲染，绝不为不同汇报场合维护多套易漂移的重复事实；Wikidata 查询明确区分 `not_found` 与 `network_error`。

## 快速开始

### 1. 作为 Agent Skill 使用

通过 `skills.sh` 或任意 `SKILL.md` 宿主安装本仓库：

```bash
npx skills add AlphaMao1/AlphaMao-technology-mapping
```

随后提供目标前沿赛道关键词（如“磁约束核聚变”、“中性原子量子计算”）即可触发六阶段逆向溯源与出图流程。

### 2. 独立运行双模态渲染与学术查询脚本

```bash
# 结构化学术与师承查询（OpenAlex + Wikidata P184）
python -X utf8 scripts/academic_lookup.py "Dennis Whyte" --inst MIT --topic fusion

# 渲染全景研究图（Graphviz Atlas · SVG + PNG 视觉冷读 QA）
python -X utf8 scripts/render_techmap.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.svg \
  --qa-png output/demo.overview.qa.png

# 渲染 16:9 演示汇报泳道图（横轴路线 / 纵轴代际 / 消除交叉乱线）
python -X utf8 scripts/render_techmap_slide.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.slide.svg \
  --qa-png output/demo.overview.slide.qa.png
```

## 公开样例与目录结构

- `SKILL.md` — 完整 Agent 执行协议与溯源纪律
- `scripts/` — `academic_lookup.py`、`wikidata_client.py`、`render_techmap.py`、`render_techmap_slide.py` 及契约测试 `test_technology_mapping_contract.py`
- `references/` — 数据 Schema、双轴连接强度分级、VC 分析框架与视觉规范
- `examples/` — 磁约束核聚变、脑机接口、类脑计算公开研究图谱样例
- **在线交互图谱案例**：**[Robot Atlas · 机器人技术与公司图谱](https://alphamao1.github.io/robot-atlas/)**（[源码仓库](https://github.com/AlphaMao1/robot-atlas)）——收录 153 家公司、27 项技术主题与 350 条技术关联的二维交互全景图

## 对比与常见问题

| 方案 | 源流核验纪律 | 数据与视图分离 | 输出形态 |
| :--- | :--- | :--- | :--- |
| 通用大模型直接问答 | 易混杂推测与未核验关系 | 无结构化真源 | 纯文本 |
| 手工画 PPT 图谱 | 维护成本高、更新易漂移 | 多份汇报口径不一致 | 静态单页 |
| **Technology Mapping** | OpenAlex + Wikidata P184 核验，强度×置信度双轴隔离（无 `source_refs` 禁止入图） | 唯一 Canonical `*.techmap.json` | Graphviz 全景研究图 + 16:9 汇报泳道图 |

### 常见问题（FAQ）

- **支持哪些运行方式？** 既可作为 Claude Code / Codex / Antigravity 的 `SKILL.md` 使用，也可直接运行 `scripts/` 下的 Python 脚本独立渲染。
- **需要付费 API Key 吗？** 不需要，OpenAlex 与 Wikidata 均使用公开免费接口，渲染完全本地运行。
- **如何防止模型编造师承或孵化关系？** 校验器强制检查 `source_refs`，缺少一手出处的节点与边会被拒绝，弱引用默认不进入视图。

---

隶属 [investment-ai-lab](https://github.com/AlphaMao1/investment-ai-lab/blob/main/README.zh-CN.md) · 更多项目见 [github.com/AlphaMao1](https://github.com/AlphaMao1) · [MIT License](LICENSE)。

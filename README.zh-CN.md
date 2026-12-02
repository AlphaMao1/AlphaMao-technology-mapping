# Technology Mapping

[English](README.md) | **简体中文**

**看懂硬科技赛道的真实脉络——把零散论文、实验室与创业公司串成一张可核验的技术源流图谱。**

> **[在线交互案例：Robot Atlas 机器人图谱 →](https://alphamao1.github.io/robot-atlas/)** — 收录 153 家机器人与具身智能公司、27 个技术主题与 350 条核验关联。

<p>
  <img src="./examples/exhibit_02_tech_mapping.png" alt="磁约束核聚变技术源流图谱示例" width="100%">
</p>

*示例：磁约束核聚变赛道——看清各家创业团队从 MIT、国家实验室与大科学装置溢出后，如何分化出不同技术路线。*

## 为什么做这个工具

看未来科技与硬科技项目时（核聚变、机器人、脑机接口、类脑芯片、量子计算等），**团队往往是最核心的判断**。

一个团队未来能做什么，很大程度上取决于他们过去真正做过什么。他们出身哪座实验室、跟着谁做过工程装置，直接影响了**技术路线的选型与分化**，也往往决定了这家公司未来能站在产业链的什么位置。

但只看创投新闻，你只能拿到一份扁平的公司名单；如果靠人工去查，往往要在 Google Scholar、高校主页、学术会议和融资库之间来回翻找两三天，最后还只能画出一张难以更新的静态图。

**Technology Mapping** 把这套硬科技行研方法沉淀为可复用的 AI 溯源与出图流程：

- **双向溯源，不只顺藤摸瓜**——既从奠基论文与母体实验室正向追踪商业化溢出，也从近期融资公司与创始人反向追查真实师承、导师与母体工程装置。
- **看清路线分化与团队匹配度**——把论文、实验室/大科学装置、关键人物与创业公司放到同一张图里，一眼判断谁是真正适合做这条路线的团队。
- **查不到就诚实标注，绝不编造**——找不到一手公开出处的节点会被明确标为待核验孤立节点，而不是让 AI 脑补连线。
- **一份数据，两种交付形态**——同时生成适合深度研究的全景图谱（Research Atlas），以及可直接放进投委会/行研报告的 **16:9 汇报泳道图**。

## 快速开始

### 在 AI Agent 中使用

支持 Claude Code、Codex、Cursor 等任意兼容 `SKILL.md` 的 Agent：

```bash
npx skills add AlphaMao1/AlphaMao-technology-mapping
```

安装后直接告诉 Agent 你想研究的前沿赛道即可，例如：

> *“帮我梳理磁约束核聚变赛道的技术源流与商业化图谱，涵盖核心母体实验室、主要技术路线分化以及中美代表团队。”*

### 公开图谱样例

- **[Robot Atlas（在线交互图谱）](https://alphamao1.github.io/robot-atlas/)**（[源码仓库](https://github.com/AlphaMao1/robot-atlas)）——153 家公司、27 个技术主题、350 条关联
- [`examples/03_magnetic_confinement_fusion/`](examples/03_magnetic_confinement_fusion) — 磁约束核聚变源流与商业化图谱
- [`examples/04_brain_computer_interface/`](examples/04_brain_computer_interface) — 侵入式与非侵入式脑机接口路线分化
- [`examples/02_neuromorphic_computing/`](examples/02_neuromorphic_computing) — 类脑计算实验室与商业化项目梳理

---

## For AI Agents & Developers

### 核验纪律与工程架构

1. **关系强度与证据置信度正交隔离**：每条边分别记录 `relation_strength`（`tier1 | tier2 | tier3`，衡量技术传承直接程度）与 `evidence_confidence`（`{level, score, source_refs}`，衡量证据充分程度）。缺少 `source_refs` 的节点或边会被拒绝；弱引用（`tier3`）仅留作审计，不污染主图。
2. **三类硬科技传承载体**：除学术师承（OpenAlex + Wikidata P184）外，同时覆盖大科学装置/母体实验室成建制溢出（`lab` / `spun_off`）与产学研连续创业。
3. **单一真源多视图渲染**：`overview`、`vc`、`genealogy`、`china` 均由同一份 canonical `*.techmap.json` 筛选生成，避免不同汇报口径漂移；Wikidata 查询明确区分 `not_found` 与 `network_error`。

### 独立运行 Python CLI

需要 Python 3.10+、Graphviz 与 Matplotlib（无需付费 API Key，OpenAlex 与 Wikidata 均使用公开免费接口，渲染完全本地运行）：

```bash
# 结构化学术与师承查询（OpenAlex + Wikidata P184）
python -X utf8 scripts/academic_lookup.py "Dennis Whyte" --inst MIT --topic fusion

# 渲染全景研究图（Graphviz SVG + PNG 视觉冷读 QA）
python -X utf8 scripts/render_techmap.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.svg \
  --qa-png output/demo.overview.qa.png

# 渲染 16:9 汇报泳道图（横轴路线 / 纵轴代际）
python -X utf8 scripts/render_techmap_slide.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.slide.svg \
  --qa-png output/demo.overview.slide.qa.png
```

### 仓库结构

- `SKILL.md` — 完整六阶段 Agent 溯源协议与核验纪律
- `scripts/` — `academic_lookup.py`、`wikidata_client.py`、`render_techmap.py`、`render_techmap_slide.py` 与契约测试 `test_technology_mapping_contract.py`
- `references/` — Canonical JSON Schema、关系强度分级标准、VC 分析框架与视觉规范
- `examples/` — 核聚变、脑机接口、类脑计算等公开研究图谱

### 常见问题（FAQ）

- **支持哪些宿主？** Claude Code、OpenAI Codex、Cursor、Kiro 以及独立 Python CLI。
- **需要付费 API Key 吗？** 不需要，OpenAlex 与 Wikidata 均为公开免费接口，图谱渲染完全本地完成。
- **如何避免 AI 编造师承或孵化关系？** 校验器强制要求每条边与节点具备可核验的 `source_refs`，无出处的节点会诚实保留为孤立节点供人工核验。

---

隶属 [investment-ai-lab](https://github.com/AlphaMao1/investment-ai-lab/blob/main/README.zh-CN.md) · 更多开源投研工具见 [github.com/AlphaMao1](https://github.com/AlphaMao1) · [MIT License](LICENSE)。

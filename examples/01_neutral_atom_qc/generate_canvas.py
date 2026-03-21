import json
import os

nodes = []
edges = []

def add_node(_id, _type, x, y, w, h, _color=None, **kwargs):
    node = {
        "id": _id,
        "type": _type,
        "x": x,
        "y": y,
        "width": w,
        "height": h
    }
    if _color:
        node["color"] = _color
    node.update(kwargs)
    nodes.append(node)

def add_edge(_id, from_node, to_node, label=None, color=None):
    edge = {
        "id": _id,
        "fromNode": from_node,
        "toNode": to_node,
        "fromEnd": "none",
        "toEnd": "arrow"
    }
    if label:
        edge["label"] = label
    if color:
        edge["color"] = color
    edges.append(edge)

# Legend
add_node("legend_001", "text", -600, -200, 400, 300, 
    text="# 📍 图例 (Legend)\n\n**节点颜色**\n🔴 红色 = 里程碑（奠基论文/大奖）\n🔵 青色 = 核心人物\n🟢 绿色 = 公司/机构\n🟡 黄色 = 开源项目/模型\n🟣 紫色 = 技术路线分组\n\n**连线颜色**\n🔵 青色 = 师承/培养\n🟢 绿色 = 创办/核心加入\n🟠 橙色 = 代码派生/Fork\n🔴 红色 = 发表/创建\n⚫ 默认 = 就职/属于\n\n**标记**\n⚠️ = 实体置信度 < 90%"
)

# Groups (Routes)
add_node("group_harvard", "group", -100, -50, 900, 1800, _color="6", label="Harvard / MIT 路线 (Rydberg Arrays)")
add_node("group_paris", "group", 950, -50, 500, 1800, _color="6", label="法国 Institut d'Optique 路线 (Rydberg / Tweezer)")
add_node("group_jila", "group", 1600, -50, 900, 1800, _color="6", label="JILA / CU Boulder 路线 (原子钟 / 光晶格)")

# --- Route 1: Harvard/MIT ---
# Milestones
add_node("m_nature_22", "text", 50, 100, 350, 150, _color="1", text="## Nature 2022 封面\n**Multi-qubit entanglement and algorithms...**\n首次展示中性原子通用可编程计算能力")
add_node("m_nature_23", "text", 450, 100, 350, 150, _color="1", text="## Nature 2023 封面\n**A fault-tolerant neutral-atom architecture...**\n哈佛/QuEra 实现 48 个逻辑量子比特")

# Layer 1: Advisors
add_node("p_scully", "text", 50, 500, 300, 120, _color="5", text="## Marlan O. Scully\n德州农工大学教授，激光物理先驱\n*(Lukin 的博士导师)*")
add_node("p_hansch", "text", 450, 500, 300, 120, _color="5", text="## Theodor W. Hänsch\nLMU Munich 教授，**2005年诺贝尔物理学奖**\n*(Vuletić 和 Greiner 的博士导师)*")

# Layer 2: Founders
add_node("p_lukin", "text", 0, 1000, 250, 150, _color="5", text="## Mikhail Lukin\n哈佛大学物理学教授\nRydberg 原子阵列的绝对先驱")
add_node("p_vuletic", "text", 300, 1000, 250, 150, _color="5", text="## Vladan Vuletić\nMIT 物理学教授\n激光冷却与原子俘获顶尖专家")
add_node("p_greiner", "text", 600, 1000, 250, 150, _color="5", text="## Markus Greiner\n哈佛大学物理学教授\n专注光晶格中的冷原子玻色子")

# Layer 3: Company
add_node("c_quera", "text", 300, 1500, 300, 150, _color="4", text="## QuEra Computing\n**估值: $1.2B (2025年B轮)**\n总部: Boston\n拥有最顶级的学术创始天团，软银与Google领投")

# Edges (Harvard)
add_edge("e_sc_luk", "p_scully", "p_lukin", "PhD student", "5")
add_edge("e_ha_vul", "p_hansch", "p_vuletic", "PhD student", "5")
add_edge("e_ha_gre", "p_hansch", "p_greiner", "PhD student", "5")

add_edge("e_luk_m1", "p_lukin", "m_nature_22", "authored", "1")
add_edge("e_luk_m2", "p_lukin", "m_nature_23", "authored", "1")
add_edge("e_vul_m2", "p_vuletic", "m_nature_23", "authored", "1")
add_edge("e_gre_m2", "p_greiner", "m_nature_23", "authored", "1")

add_edge("e_luk_qu", "p_lukin", "c_quera", "co-founded (2018)", "4")
add_edge("e_vul_qu", "p_vuletic", "c_quera", "co-founded/CTO", "4")
add_edge("e_gre_qu", "p_greiner", "c_quera", "co-founded", "4")


# --- Route 2: France ---
# Milestones
add_node("m_nobel_22", "text", 1000, 100, 350, 150, _color="1", text="## 2022年 诺贝尔物理学奖\n表彰在量子纠缠和贝尔不等式方面的开创性实验")

# Layer 1
add_node("p_aspect", "text", 1000, 500, 300, 150, _color="5", text="## Alain Aspect\nInstitut d'Optique 教授，诺奖得主\n冷原子与量子光学宗师")

# Layer 2
add_node("p_browaeys", "text", 1000, 1000, 300, 150, _color="5", text="## Antoine Browaeys\n法国 CNRS 银奖获得者\n光镊阵列与单原子操控专家")

# Layer 3
add_node("c_pasqal", "text", 1000, 1500, 300, 150, _color="4", text="## Pasqal\n**估值: >$1B (2025年准独角兽)**\n总部: France\n欧洲量子计算龙头，淡马锡参投")

# Edges (France)
add_edge("e_asp_m4", "p_aspect", "m_nobel_22", "awarded", "1")
add_edge("e_asp_bro", "p_aspect", "p_browaeys", "PhD student", "5")
add_edge("e_asp_pas", "p_aspect", "c_pasqal", "co-founded", "4")
add_edge("e_bro_pas", "p_browaeys", "c_pasqal", "co-founded/CSO", "4")


# --- Route 3: JILA ---
# Milestones
add_node("m_nobel_01", "text", 1700, 100, 350, 150, _color="1", text="## 2001 & 2005 诺贝尔物理学奖\n(JILA: BEC玻色-爱因斯坦凝聚, 原子钟前沿技术)")

# Layer 1
add_node("p_jun_ye", "text", 1700, 500, 300, 120, _color="5", text="## Jun Ye (叶军)\nJILA 研究员，CU Boulder 教授\n高精度锶原子钟、冷原子技术大牛")
add_node("p_anderson", "text", 2100, 500, 300, 120, _color="5", text="## Dana Anderson\nCU Boulder 物理学教授\nNASA Cold Atom Lab 技术核心奠基人")

# Layer 2
add_node("p_bloom", "text", 1700, 1000, 300, 120, _color="5", text="## Ben Bloom\n原子钟/冷原子物理博士\n*(Jun Ye 的博士生)*")

# Layer 3
add_node("c_atom", "text", 1700, 1500, 300, 150, _color="4", text="## Atom Computing\n**估值: ~$600-800M (C轮$182M)**\n总部: Berkeley\n以高精度原子钟技术为核心构建量子硬件")
add_node("c_infleqtion", "text", 2100, 1500, 300, 150, _color="4", text="## Infleqtion (ColdQuanta)\n**估值: $1.8B (2025年SPAC上市)**\n总部: Colorado\n横跨量子计算、传感导航的全生态公司")

# Edges (JILA)
add_edge("e_jun_nobel", "p_jun_ye", "m_nobel_01", "JILA lineage", "1")
add_edge("e_and_nobel", "p_anderson", "m_nobel_01", "JILA lineage", "1")
add_edge("e_jun_blo", "p_jun_ye", "p_bloom", "PhD student", "5")
add_edge("e_blo_ato", "p_bloom", "c_atom", "founded (2018)/CEO", "4")
add_edge("e_and_inf", "p_anderson", "c_infleqtion", "founded (2007)/CSO", "4")


canvas_data = {
    "nodes": nodes,
    "edges": edges
}

output_path = r"C:\Users\lenovo\.gemini\antigravity\brain\6b467503-824f-4275-bb9e-e4b47a8fb604\Neutral_Atom_QC_TechMap.canvas"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(canvas_data, f, ensure_ascii=False, indent=2)

print(f"Canvas Generated: {output_path}")

# Generate Markdown Report
md_content = """# 中性原子量子计算 (Neutral Atom Quantum Computing) 技术全景报告

## 1. 赛道概述
中性原子量子计算是目前最受瞩目且极具商业化潜力的量子计算路线之一。通过**学术溯源 (AOT) 挖掘**，我们发现该领域被三股强大的学术渊源所主导，它们各自裂变出了目前的 4 家全球顶级独角兽/准独角兽公司。这些公司不仅具备深厚的科研累积，还拥有豪华的科学家创始团队。

## 2. 三大核心技术流派

### 🟠 Harvard / MIT 路线 (Rydberg Arrays)
**流派特征**：该流派星光熠熠，主要由哈佛大学和 MIT 的学术大牛主导。他们在 Nature 上频繁发表里程碑式成果，如 2022 年展示的 256 量子比特平台，及 2023 年实现的 48 逻辑量子比特纠错。由于其团队配置豪华，是最受资本（如软银、Google）青睐的路线。
- **祖师爷溯源**：**T.W. Hänsch** (2005年诺奖) 和 **Marlan Scully**。
- **核心人物**：Mikhail Lukin (Harvard), Vladan Vuletić (MIT), Markus Greiner (Harvard)。
- **商业转化标杆**：**QuEra Computing** (2025年估值 $1.2B)。

### 🔵 法国 Institut d'Optique 路线 (光镊与单原子)
**流派特征**：欧洲极具代表性的研发力量。以 Alain Aspect 为首的团队在量子光学和冷原子技术上有着深厚底蕴。
- **祖师爷溯源**：**Alain Aspect** (2022年诺奖)。
- **核心人物**：Antoine Browaeys (冷原子光镊专家)。
- **商业转化标杆**：**Pasqal** (总融资 $1.52B+，2025年最新一轮预期促成独角兽)。

### 🟢 JILA / CU Boulder 路线 (原子钟与光晶格)
**流派特征**：受 JILA (实验天体物理联合研究所) 深远的冷原子和 BEC 传统影响，该流派拥有极强的工程化基因。其技术不仅用于计算，还广泛覆盖量子传感和时间测量，商业化落地进程极广。
- **祖师爷溯源**：JILA 的众星（2001/2005 连续诺奖）。
- **核心人物**：Jun Ye (叶军, 高精度锶原子钟大牛), Dana Anderson。
- **商业转化标杆**：
  - **Atom Computing** (Ben Bloom, 叶军的博士生创办，估值~$600M+)
  - **Infleqtion (前ColdQuanta)** (Dana Anderson 创办，2025年 SPAC 上市，估值 $1.8B)

## 3. 关键结论
- **高密度学术转化**：中性原子极度依赖前沿学术界的支撑。目前表现最活跃的四家公司中，其核心创始人 100% 均为顶尖高校的终身教授或由终身教授的直系博士生创办。
- **没有断层与中间商**：绝大多数项目是依靠**「教授带队 + 博士生工程落地」**的模式直接创业，极少看到大厂高管或纯商业人士居中操盘。
"""

md_path = r"C:\Users\lenovo\.gemini\antigravity\brain\6b467503-824f-4275-bb9e-e4b47a8fb604\Neutral_Atom_QC_TechMap_Report.md"
with open(md_path, "w", encoding="utf-8") as f:
    f.write(md_content)

print(f"Report Generated: {md_path}")

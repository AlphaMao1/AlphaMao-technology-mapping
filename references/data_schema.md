# Canonical Tech Map Data Schema

唯一数据源是 UTF-8 JSON。所有渲染器（`render_techmap.py` 与 `render_techmap_slide.py`）均只读消费同一份 canonical JSON，绝不回写或复制事实。

## 顶层结构

```json
{
  "schema_version": "2.0",
  "topic": "技术主题",
  "subtitle": "可选副标题或物理/机制主线说明",
  "eras": [
    {"id": "founding", "label": "理论奠基\n(1950s–70s)"},
    {"id": "big_science", "label": "母体院所\n与大装置"},
    {"id": "commercial", "label": "商业化公司\n与核心班底"}
  ],
  "sources": {
    "SRC-001": {"title": "来源标题", "type": "university_or_lab", "url_or_locator": "..."}
  },
  "views": {
    "overview": {"include_profiles": ["overview"]},
    "vc": {"include_profiles": ["vc"]},
    "genealogy": {"include_profiles": ["genealogy"]},
    "china": {"include_profiles": ["china"]}
  },
  "groups": [
    {
      "id": "route-a",
      "label": "技术路线 A",
      "short_label": "路线 A",
      "mechanism": "底层物理/工程取舍一句话锚点",
      "color": "#0047AB",
      "highlight": true
    }
  ],
  "nodes": [],
  "edges": []
}
```

- 向后兼容：`schema_version` `"1.0"` 与 `"2.0"` 均合法；`eras` 与 `sources` 为可选增强块。
- `groups` 代表技术路线或源流学派；可在 `views` 中除必填四视图（`overview`、`vc`、`genealogy`、`china`）外按需增加汇报视图切片。

## Node

```json
{
  "id": "founder-a",
  "label": "Founder A\n机构 · 核心贡献",
  "slide_label": "Founder A\n机构 · 精炼定位",
  "node_type": "person_overseas",
  "group_id": "route-a",
  "era": "big_science",
  "year": "2018",
  "funding": "累计融资 40亿美元",
  "highlight": false,
  "order": 10,
  "profiles": ["overview", "vc", "genealogy"],
  "vc_tags": ["🏷️ 继承"],
  "evidence_confidence": {
    "level": "verified",
    "score": 0.95,
    "source_refs": ["SRC-001", "SRC-002"]
  }
}
```

支持 `node_type`：
- 人物：`person_overseas`、`person_china`
- 母体机构与装置：`lab`、`lab_overseas`、`lab_china`、`project`、`milestone`
- 概念机制：`tech_concept`
- 商业主体：`company_overseas`、`company_china`

## Edge

```json
{
  "id": "advisor-founder",
  "from": "advisor-a",
  "to": "founder-a",
  "relation_type": "mentorship",
  "label": "PhD advisor",
  "relation_strength": "tier1",
  "profiles": ["overview", "genealogy"],
  "evidence_confidence": {
    "level": "verified",
    "score": 0.96,
    "source_refs": ["SRC-001", "SRC-002"]
  }
}
```

- 边方向统一为上游/来源 `from` → 下游/承接者 `to`。
- `relation_strength`（`tier1 | tier2 | tier3`）与 `evidence_confidence`（`verified | high | medium | low` + `0..1` + `source_refs`）必须独立记录；顶层 `confidence` 禁止使用。
- Tier 3 保存在 canonical data 中供审计，渲染器自动过滤不画线。

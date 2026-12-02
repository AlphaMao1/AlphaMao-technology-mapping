# Technology Mapping

**English** | [简体中文](README.zh-CN.md)

**Auditable deep-tech lineage and commercialization mapping engine for frontier investment research (Agent Skill + Dual-Mode Renderer).**

MIT License · Python 3.10+ · Graphviz + Matplotlib

<p>
  <img src="./examples/exhibit_02_tech_mapping.png" alt="Magnetic Confinement Fusion Technology Map" width="100%">
</p>

## Why It Matters

When researching frontier sectors such as fusion energy, brain-computer interfaces, neuromorphic computing, or quantum computing, funding news alone hides **why competing technical routes diverged** and **which laboratories or national big-science facilities actually spawned the founding teams**.

This tool enforces **strict separation between canonical data and visual views**: multi-source reverse tracing produces a single auditable `*.techmap.json`, which renders cleanly into both a **full-resolution research atlas (Graphviz SVG)** and a **16:9 executive swimlane matrix (Matplotlib Slide SVG)**.

## Design Guardrails

1. **Orthogonal Strength vs. Confidence Axes**: Every edge separates `relation_strength` (`tier1 | tier2 | tier3` — how direct the technical lineage is) from `evidence_confidence` (`{level, score, source_refs}` — how verified the evidence is). **Nodes or edges without `source_refs` are rejected**; `tier3` citations remain for audit only and never clutter the graph.
2. **Three Hard-Tech Lineage Carriers**: Goes beyond PhD advisor lookups by covering academic mentorship (OpenAlex + Wikidata P184), national labs / big-science apparatus spin-offs (`lab` / `spun_off`), and industry-academia serial entrepreneurship.
3. **Single Canonical JSON, Multiple Views**: `overview`, `vc`, `genealogy`, and `china` are pure view selections over the same canonical graph — never duplicated fact sets. Wikidata lookups explicitly distinguish `not_found` from `network_error`.

## Quickstart

### 1. Use as an Agent Skill

Install via `skills.sh` or any `SKILL.md`-compatible agent host:

```bash
npx skills add AlphaMao1/AlphaMao-technology-mapping
```

Then provide a frontier technology keyword (e.g., *"magnetic confinement fusion"*, *"neutral-atom quantum computing"*) to run the 6-stage lineage tracing and rendering pipeline.

### 2. Run Academic Lookup & Dual-Mode Renderers Directly

```bash
# Structured academic & PhD advisor lookup (OpenAlex + Wikidata P184)
python -X utf8 scripts/academic_lookup.py "Dennis Whyte" --inst MIT --topic fusion

# Render full research atlas (Graphviz SVG + PNG visual QA)
python -X utf8 scripts/render_techmap.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.svg \
  --qa-png output/demo.overview.qa.png

# Render 16:9 slide swimlane matrix (horizontal routes, vertical generations, zero crossing clutter)
python -X utf8 scripts/render_techmap_slide.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.slide.svg \
  --qa-png output/demo.overview.slide.qa.png
```

## Repository Structure & Public Examples

- `SKILL.md` — Full agent tracing protocol and verification rules
- `scripts/` — `academic_lookup.py`, `wikidata_client.py`, `render_techmap.py`, `render_techmap_slide.py`, and contract tests (`test_technology_mapping_contract.py`)
- `references/` — Canonical data schema, connection-strength taxonomy, VC framework, and visual spec
- `examples/` — Public-domain maps for magnetic confinement fusion, brain-computer interfaces, and neuromorphic computing
- **Live Interactive Web Exhibit**: **[Robot Atlas](https://alphamao1.github.io/robot-atlas/)** ([source repository](https://github.com/AlphaMao1/robot-atlas)) — Interactive robotics & embodied-AI lineage map covering 153 companies, 27 technology themes, and 350 links

## Comparison & FAQ

| Approach | Lineage Verification | Data vs. View Separation | Output Modes |
| :--- | :--- | :--- | :--- |
| Ad-hoc LLM research | Unverified summaries, mixed confidence | Prose only | Plain text |
| Manual slide drawing | Time-intensive, breaks on updates | Duplicated facts per deck | Static slides |
| **Technology Mapping** | OpenAlex + Wikidata P184, orthogonal strength × confidence (`no source_refs, no node`) | Single canonical `*.techmap.json` | Graphviz Research Atlas SVG + 16:9 Slide Swimlane SVG |

### FAQ

- **Which agent hosts are supported?** Claude Code, OpenAI Codex, Antigravity, Cursor, and standalone Python execution (`scripts/render_techmap.py`).
- **Does it require paid API keys?** No — OpenAlex and Wikidata lookups use free public endpoints, and local Graphviz/Matplotlib rendering runs offline.
- **How does it prevent hallucinated company or advisor links?** Every node and edge requires verifiable `source_refs`; weak citations stay in audit metadata rather than entering the rendered graph.

---

Part of [investment-ai-lab](https://github.com/AlphaMao1/investment-ai-lab) · More projects at [github.com/AlphaMao1](https://github.com/AlphaMao1) · Released under the [MIT License](LICENSE).

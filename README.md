# Technology Mapping

**English** | [简体中文](README.zh-CN.md)

**Trace who built what in frontier hard-tech — turn scattered papers, labs, and spin-offs into a clear technical lineage map.**

> **[Explore a Live Example: Robot Atlas →](https://alphamao1.github.io/robot-atlas/)** — 153 robotics & embodied-AI companies, 27 technology themes, and 350 verified lineage links built with this methodology.

<p>
  <img src="./examples/exhibit_02_tech_mapping.png" alt="Magnetic Confinement Fusion Technology Lineage Map" width="100%">
</p>

*Example: Magnetic confinement fusion — tracing how teams spun out of MIT, national labs, and big-science facilities onto competing magnet and reactor routes.*

## Why This Exists

When evaluating frontier hard-tech — fusion energy, robotics, brain-computer interfaces, neuromorphic chips, or quantum computing — **team fit is usually the single most important question**.

What a team can build next is heavily shaped by what they actually built before. Their past lab, advisor, or engineering apparatus often explains **why they picked one technical route over another** — and where their company is likely to stand five years from now.

Funding news only gives you a flat list of startups. Putting the real picture together manually means days of jumping across Google Scholar, university pages, conference proceedings, and startup databases just to draw one brittle slide.

**Technology Mapping** turns that multi-day lookup into a structured, repeatable workflow:

- **Trace in both directions** — start from seminal papers and mother labs to see every spin-off, AND work backward from funded startups and founders to uncover their real academic and national-lab roots.
- **See why technical routes split** — connect papers, mother labs/apparatuses, key people, and commercial companies on one map so route divergence and team pedigree are obvious at a glance.
- **Flag gaps honestly instead of guessing** — if a founder's lineage cannot be verified from a real source, it is marked as an open node rather than filled in with AI guesswork.
- **One map, two formats** — generate both a full-resolution **Research Atlas** for deep study and a clean **16:9 Swimlane Slide** ready for investment committee decks.

## Quickstart

### Use with Your AI Agent

Install the skill into Claude Code, Codex, Cursor, or any `SKILL.md`-compatible agent:

```bash
npx skills add AlphaMao1/AlphaMao-technology-mapping
```

Then ask your agent to map a frontier sector — for example:

> *"Map the technical lineage and commercial spin-offs in magnetic confinement fusion, covering key mother labs, route branches, and both US and China teams."*

### Public Examples in This Repo

- **[Robot Atlas (Interactive Web Demo)](https://alphamao1.github.io/robot-atlas/)** ([repo](https://github.com/AlphaMao1/robot-atlas)) — 153 companies, 27 themes, 350 links
- [`examples/03_magnetic_confinement_fusion/`](examples/03_magnetic_confinement_fusion) — Magnetic confinement fusion lineage & commercialization
- [`examples/04_brain_computer_interface/`](examples/04_brain_computer_interface) — Invasive vs. non-invasive BCI technical branches
- [`examples/02_neuromorphic_computing/`](examples/02_neuromorphic_computing) — Neuromorphic computing labs and commercial spin-offs

---

## For AI Agents & Developers

### Verification Guardrails & Architecture

1. **Orthogonal Strength vs. Confidence Axes**: Every edge separates `relation_strength` (`tier1 | tier2 | tier3` — how direct the technical lineage is) from `evidence_confidence` (`{level, score, source_refs}` — how verified the evidence is). Nodes or edges without `source_refs` are rejected; weak `tier3` citations remain in audit metadata and do not clutter rendered maps.
2. **Three Hard-Tech Lineage Carriers**: Covers academic mentorship (OpenAlex + Wikidata P184), national labs and big-science apparatus spin-offs (`lab` / `spun_off`), and industry-academia serial entrepreneurship.
3. **Single Canonical Data, Multiple Views**: All views (`overview`, `vc`, `genealogy`, `china`) render from one canonical `*.techmap.json` rather than duplicated deck copies. Wikidata lookups explicitly distinguish `not_found` from `network_error`.

### Standalone Python CLI

Requires Python 3.10+, Graphviz, and Matplotlib (no paid API keys required — uses free OpenAlex and Wikidata endpoints, with offline local rendering):

```bash
# Structured academic & PhD advisor lookup (OpenAlex + Wikidata P184)
python -X utf8 scripts/academic_lookup.py "Dennis Whyte" --inst MIT --topic fusion

# Render full research atlas (Graphviz SVG + PNG visual QA)
python -X utf8 scripts/render_techmap.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.svg \
  --qa-png output/demo.overview.qa.png

# Render 16:9 executive swimlane slide (horizontal routes, vertical generations)
python -X utf8 scripts/render_techmap_slide.py assets/techmap_data_template.json \
  --view overview \
  --output-svg output/demo.overview.slide.svg \
  --qa-png output/demo.overview.slide.qa.png
```

### Repository Layout

- `SKILL.md` — 6-stage agent tracing protocol and verification rules
- `scripts/` — `academic_lookup.py`, `wikidata_client.py`, `render_techmap.py`, `render_techmap_slide.py`, and contract tests (`test_technology_mapping_contract.py`)
- `references/` — Canonical JSON schema, connection-strength taxonomy, VC analysis framework, and visual spec
- `examples/` — Public-domain lineage maps (fusion, BCI, neuromorphic computing)

### FAQ

- **Which agent hosts are supported?** Claude Code, OpenAI Codex, Cursor, Kiro, and standalone Python CLI execution.
- **Does it require paid API keys?** No — OpenAlex and Wikidata use public free endpoints, and Graphviz/Matplotlib rendering runs locally.
- **How does it prevent hallucinated advisor or spin-off links?** Validators enforce verifiable `source_refs` on every node and edge; unverified links are flagged as orphan nodes instead of silently fabricated.

---

Part of [investment-ai-lab](https://github.com/AlphaMao1/investment-ai-lab) · More open-source investment tools at [github.com/AlphaMao1](https://github.com/AlphaMao1) · [MIT License](LICENSE).

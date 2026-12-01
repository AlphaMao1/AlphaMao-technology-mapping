from __future__ import annotations

import argparse
import copy
import html
import json
import os
import shutil
import struct
from pathlib import Path
from typing import Any


NODE_STYLES = {
    "person_overseas": {
        "shape": "box",
        "fillcolor": "#FFFFFF",
        "border": "#475569",
        "accent": "#475569",
        "badge": "学者·海外",
        "penwidth": "1.2",
    },
    "person_china": {
        "shape": "box",
        "fillcolor": "#FFFFFF",
        "border": "#0F172A",
        "accent": "#0F172A",
        "badge": "学者·中国",
        "penwidth": "1.4",
    },
    "lab": {
        "shape": "box",
        "fillcolor": "#F8FAFC",
        "border": "#0F766E",
        "accent": "#0F766E",
        "badge": "母体院所/大装置",
        "penwidth": "1.5",
    },
    "lab_overseas": {
        "shape": "box",
        "fillcolor": "#F8FAFC",
        "border": "#0F766E",
        "accent": "#0F766E",
        "badge": "母体实验室·海外",
        "penwidth": "1.4",
    },
    "lab_china": {
        "shape": "box",
        "fillcolor": "#F0FDFA",
        "border": "#0F766E",
        "accent": "#0F766E",
        "badge": "国家院所/大装置",
        "penwidth": "1.6",
    },
    "company_overseas": {
        "shape": "box",
        "fillcolor": "#FFFFFF",
        "border": "#1E3A8A",
        "accent": "#1E3A8A",
        "badge": "商业公司·海外",
        "style": "filled,rounded",
        "penwidth": "1.5",
    },
    "company_china": {
        "shape": "box",
        "fillcolor": "#F8FAFF",
        "border": "#0047AB",
        "accent": "#0047AB",
        "badge": "商业公司·中国",
        "style": "filled,rounded",
        "penwidth": "1.7",
    },
    "milestone": {
        "shape": "box",
        "fillcolor": "#FFFBEB",
        "border": "#B45309",
        "accent": "#B45309",
        "badge": "关键里程碑/装置",
        "penwidth": "1.3",
    },
    "tech_concept": {
        "shape": "box",
        "fillcolor": "#F5F3FF",
        "border": "#5B21B6",
        "accent": "#5B21B6",
        "badge": "核心物理/路线机制",
        "penwidth": "1.3",
    },
    "project": {
        "shape": "box",
        "fillcolor": "#F8FAFC",
        "border": "#475569",
        "accent": "#475569",
        "badge": "代表工程/装置",
        "penwidth": "1.3",
    },
}

RELATION_COLORS = {
    "mentorship": "#0047AB",
    "founded": "#0F6E43",
    "lab": "#0F766E",
    "maintainer": "#B45309",
    "spun_off": "#0F6E43",
    "co_authored": "#B42318",
    "derived": "#475569",
    "inspired": "#6B7280",
    "employed": "#64748B",
    "evolution": "#334155",
}

STRENGTH_STYLES = {
    "tier1": {"style": "solid", "penwidth": "1.7", "weight": "3", "constraint": "true"},
    "tier2": {"style": "dashed", "penwidth": "1.1", "weight": "1", "constraint": "false"},
}

CONFIDENCE_BADGES = {
    "verified": "[多源核验]",
    "high": "[高可信]",
    "medium": "[单源]",
    "low": "[待核验]",
}

CONFIDENCE_LEVELS = {"verified", "high", "medium", "low"}
BUILTIN_VIEWS = {
    "overview": {"include_profiles": ["overview"]},
    "vc": {"include_profiles": ["vc"]},
    "genealogy": {"include_profiles": ["genealogy"]},
    "china": {"include_profiles": ["china"]},
}


class TechMapValidationError(ValueError):
    pass


class TechMapRenderBlocked(RuntimeError):
    pass


def load_data(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise TechMapValidationError(f"Cannot read canonical tech-map JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise TechMapValidationError("Canonical tech-map data must be a JSON object")
    return payload


def _validate_confidence(value: Any, location: str, errors: list[str]) -> None:
    if not isinstance(value, dict):
        errors.append(f"{location}.evidence_confidence: required object")
        return
    level = value.get("level")
    score = value.get("score")
    refs = value.get("source_refs")
    if level not in CONFIDENCE_LEVELS:
        errors.append(f"{location}.evidence_confidence.level: expected one of {sorted(CONFIDENCE_LEVELS)}")
    if not isinstance(score, (int, float)) or isinstance(score, bool) or not 0 <= score <= 1:
        errors.append(f"{location}.evidence_confidence.score: expected number from 0 to 1")
    if not isinstance(refs, list) or not refs or any(not isinstance(ref, str) or not ref.strip() for ref in refs):
        errors.append(f"{location}.evidence_confidence.source_refs: required non-empty string array")


def validate_canonical_data(data: dict[str, Any]) -> None:
    errors: list[str] = []
    for key in ("schema_version", "topic", "groups", "nodes", "edges"):
        if key not in data:
            errors.append(f"$.{key}: missing required key")
    if not isinstance(data.get("topic"), str) or not data.get("topic", "").strip():
        errors.append("$.topic: required non-empty string")

    groups = data.get("groups")
    if not isinstance(groups, list):
        errors.append("$.groups: required array")
        groups = []
    group_ids: set[str] = set()
    for index, group in enumerate(groups):
        location = f"$.groups[{index}]"
        if not isinstance(group, dict):
            errors.append(f"{location}: required object")
            continue
        group_id = group.get("id")
        if not isinstance(group_id, str) or not group_id.strip():
            errors.append(f"{location}.id: required non-empty string")
        elif group_id in group_ids:
            errors.append(f"{location}.id: duplicate {group_id}")
        else:
            group_ids.add(group_id)

    nodes = data.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        errors.append("$.nodes: required non-empty array")
        nodes = []
    node_ids: set[str] = set()
    for index, node in enumerate(nodes):
        location = f"$.nodes[{index}]"
        if not isinstance(node, dict):
            errors.append(f"{location}: required object")
            continue
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id.strip():
            errors.append(f"{location}.id: required non-empty string")
        elif node_id in node_ids:
            errors.append(f"{location}.id: duplicate {node_id}")
        else:
            node_ids.add(node_id)
        if node.get("node_type") not in NODE_STYLES:
            errors.append(f"{location}.node_type: unsupported {node.get('node_type')!r}")
        if not isinstance(node.get("label"), str) or not node.get("label", "").strip():
            errors.append(f"{location}.label: required non-empty string")
        if node.get("group_id") not in group_ids:
            errors.append(f"{location}.group_id: unknown group {node.get('group_id')!r}")
        profiles = node.get("profiles")
        if not isinstance(profiles, list) or not profiles:
            errors.append(f"{location}.profiles: required non-empty array")
        _validate_confidence(node.get("evidence_confidence"), location, errors)

    edges = data.get("edges")
    if not isinstance(edges, list):
        errors.append("$.edges: required array")
        edges = []
    edge_ids: set[str] = set()
    for index, edge in enumerate(edges):
        location = f"$.edges[{index}]"
        if not isinstance(edge, dict):
            errors.append(f"{location}: required object")
            continue
        edge_id = edge.get("id")
        if not isinstance(edge_id, str) or not edge_id.strip():
            errors.append(f"{location}.id: required non-empty string")
        elif edge_id in edge_ids:
            errors.append(f"{location}.id: duplicate {edge_id}")
        else:
            edge_ids.add(edge_id)
        if edge.get("from") not in node_ids or edge.get("to") not in node_ids:
            errors.append(f"{location}: from/to must reference existing nodes")
        if edge.get("relation_strength") not in {"tier1", "tier2", "tier3"}:
            errors.append(f"{location}.relation_strength: expected tier1, tier2, or tier3")
        if "confidence" in edge:
            errors.append(
                f"{location}.confidence: ambiguous field is forbidden; use relation_strength and evidence_confidence separately"
            )
        _validate_confidence(edge.get("evidence_confidence"), location, errors)

    views = data.get("views", BUILTIN_VIEWS)
    if not isinstance(views, dict):
        errors.append("$.views: expected object")
    else:
        for required_view in BUILTIN_VIEWS:
            if required_view not in views:
                errors.append(f"$.views.{required_view}: required view selection")
        for view_name, view_spec in views.items():
            location = f"$.views.{view_name}"
            if not isinstance(view_spec, dict):
                errors.append(f"{location}: required object")
                continue
            profiles = view_spec.get("include_profiles")
            if (
                not isinstance(profiles, list)
                or not profiles
                or any(not isinstance(profile, str) or not profile.strip() for profile in profiles)
            ):
                errors.append(f"{location}.include_profiles: required non-empty string array")

    if errors:
        raise TechMapValidationError("Canonical tech-map validation failed:\n- " + "\n- ".join(errors))


def select_view_data(
    data: dict[str, Any],
    view: str,
    *,
    group_filter: set[str] | None = None,
) -> dict[str, Any]:
    validate_canonical_data(data)
    views = data.get("views") or BUILTIN_VIEWS
    if view not in views:
        raise TechMapValidationError(f"Unknown view {view!r}; choose from {sorted(views)}")
    include_profiles = set(views[view].get("include_profiles") or [view])
    selected_nodes = [
        copy.deepcopy(node)
        for node in data["nodes"]
        if include_profiles.intersection(node.get("profiles") or [])
        and (group_filter is None or node.get("group_id") in group_filter)
    ]
    node_ids = {node["id"] for node in selected_nodes}
    selected_edges = [
        copy.deepcopy(edge)
        for edge in data["edges"]
        if edge["from"] in node_ids
        and edge["to"] in node_ids
        and edge["relation_strength"] in {"tier1", "tier2"}
        and (not edge.get("profiles") or include_profiles.intersection(edge["profiles"]))
    ]
    selected_group_ids = {node["group_id"] for node in selected_nodes}
    return {
        "schema_version": data["schema_version"],
        "topic": data["topic"],
        "subtitle": data.get("subtitle", ""),
        "eras": copy.deepcopy(data.get("eras") or []),
        "sources": copy.deepcopy(data.get("sources") or {}),
        "view": view,
        "groups": [copy.deepcopy(group) for group in data["groups"] if group["id"] in selected_group_ids],
        "nodes": selected_nodes,
        "edges": selected_edges,
    }


def find_graphviz_binary() -> str | None:
    executable = shutil.which("dot")
    if executable:
        return executable
    candidates = [
        Path(r"C:\Program Files\Graphviz\bin\dot.exe"),
        Path(r"C:\Program Files (x86)\Graphviz\bin\dot.exe"),
        Path(r"D:\Tools\Graphviz\bin\dot.exe"),
        Path(r"D:\Program Files\Graphviz\bin\dot.exe"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            os.environ["PATH"] = str(candidate.parent) + os.pathsep + os.environ.get("PATH", "")
            return str(candidate)
    return None


def validate_png(path: Path, *, min_width: int = 800, min_height: int = 600) -> dict[str, int]:
    if path.suffix.casefold() != ".png":
        raise TechMapValidationError("QA artifact must be PNG; HTML QA is not supported")
    payload = path.read_bytes() if path.is_file() else b""
    if len(payload) < 24 or not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        raise TechMapValidationError(f"PNG QA artifact is missing or invalid: {path}")
    width, height = struct.unpack(">II", payload[16:24])
    if width < min_width or height < min_height:
        raise TechMapValidationError(
            f"PNG QA artifact is too small for visual review: {width}x{height} < {min_width}x{min_height}"
        )
    return {"width": width, "height": height, "size_bytes": len(payload)}


def _compute_topological_ranks(selected: dict[str, Any]) -> tuple[dict[str, int], list[str]]:
    """Assign each node a vertical rank (0 = top/earliest, increasing downward)."""
    nodes = selected["nodes"]
    eras = selected.get("eras") or []
    era_index = {e["id"]: idx for idx, e in enumerate(eras) if isinstance(e, dict) and e.get("id")}
    if era_index and all(n.get("era") in era_index for n in nodes):
        used_idx = sorted({era_index[n["era"]] for n in nodes})
        remap = {old_i: new_i for new_i, old_i in enumerate(used_idx)}
        ranks = {n["id"]: remap[era_index[n["era"]]] for n in nodes}
        labels = [eras[old_i].get("label", eras[old_i]["id"]) for old_i in used_idx]
        return ranks, labels

    # Fallback: DAG topological longest-path depth + type hint
    type_base = {
        "tech_concept": 0,
        "person_overseas": 0,
        "person_china": 0,
        "lab": 1,
        "lab_overseas": 1,
        "lab_china": 1,
        "project": 1,
        "milestone": 1,
        "company_overseas": 2,
        "company_china": 2,
    }
    ranks: dict[str, int] = {n["id"]: type_base.get(n["node_type"], 1) for n in nodes}
    # Relax directed edges (from -> to implies rank[to] >= rank[from] + 1) up to N iterations
    n_limit = max(len(nodes), 1)
    for _ in range(n_limit):
        changed = False
        for edge in selected["edges"]:
            if edge.get("constraint") is False:
                continue
            u, v = edge["from"], edge["to"]
            if u in ranks and v in ranks and ranks[v] <= ranks[u]:
                ranks[v] = min(ranks[u] + 1, n_limit)
                changed = True
        if not changed:
            break

    distinct = sorted(set(ranks.values()))
    remap = {old_r: i for i, old_r in enumerate(distinct)}
    ranks = {nid: remap[r] for nid, r in ranks.items()}
    labels = [f"层级 {i + 1}" for i in range(len(distinct))]
    return ranks, labels


def _render_editorial_atlas_mpl(
    selected: dict[str, Any],
    view: str,
    output_svg: Path,
    qa_png: Path,
    *,
    font_cn: str = "STKaiti",
) -> None:
    """Self-contained Pure-Python Editorial Layered Atlas Renderer (Vector SVG + High-DPI PNG).

    Eliminates external Graphviz C-binary fragility while rendering crisp CJK typography,
    route cluster swimlanes, era/topological rank alignment, and non-overlapping edges.
    """
    import unicodedata
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.patches as mpatches
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise TechMapRenderBlocked(f"matplotlib is unavailable: {exc}") from exc

    def _wrap(s: str, max_u: float) -> str:
        cur, w = [], 0.0
        lines = []
        for ch in s.strip():
            cw = 2.0 if unicodedata.east_asian_width(ch) in {"W", "F"} else 1.05
            if cur and w + cw > max_u:
                lines.append("".join(cur))
                cur, w = [ch], cw
            else:
                cur.append(ch)
                w += cw
        if cur:
            lines.append("".join(cur))
        return "\n".join(lines[:2])

    plt.rcParams["font.sans-serif"] = [font_cn, "STKaiti", "KaiTi", "Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["axes.unicode_minus"] = False

    groups = selected["groups"]
    nodes = selected["nodes"]
    edges = selected["edges"]
    ranks, rank_labels = _compute_topological_ranks(selected)
    n_ranks = max(len(rank_labels), 1)
    n_groups = max(len(groups), 1)

    # Determine required width per group based on max side-by-side nodes in any rank
    slot_nodes: dict[tuple[str, int], list[dict[str, Any]]] = {}
    for node in nodes:
        slot_nodes.setdefault((node["group_id"], ranks[node["id"]]), []).append(node)
    for key in slot_nodes:
        slot_nodes[key].sort(key=lambda item: item.get("order", 50))

    card_w = 2.95
    card_gap_x = 0.22
    group_pad_x = 0.22
    group_gap_x = 0.28

    group_widths: list[float] = []
    for grp in groups:
        max_in_row = max((len(slot_nodes.get((grp["id"], r), [])) for r in range(n_ranks)), default=1)
        max_cols_in_grp = min(max(max_in_row, 1), 2)
        gw = 2 * group_pad_x + max_cols_in_grp * card_w + (max_cols_in_grp - 1) * card_gap_x
        group_widths.append(gw)

    # Compute row heights (allow vertical sub-stacking if >2 nodes in a single (group, rank))
    base_card_h = 1.18
    sub_gap_y = 0.14
    rank_gap_y = 0.56
    rank_heights: list[float] = []
    for r in range(n_ranks):
        max_sub_rows = 1
        for grp in groups:
            cnt = len(slot_nodes.get((grp["id"], r), []))
            sub_rows = (cnt + 1) // 2 if cnt > 1 else 1
            max_sub_rows = max(max_sub_rows, sub_rows)
        rh = max_sub_rows * base_card_h + (max_sub_rows - 1) * sub_gap_y + 0.24
        rank_heights.append(rh)

    left_rail_w = 1.35
    margin_x = 0.35
    header_h = 0.95
    cluster_hdr_h = 0.62
    footer_h = 0.52

    total_w = max(10.5, margin_x * 2 + left_rail_w + sum(group_widths) + group_gap_x * (n_groups - 1))
    total_h = max(
        6.8,
        header_h + cluster_hdr_h + sum(rank_heights) + rank_gap_y * (n_ranks - 1) + footer_h + 0.45,
    )

    fig, ax = plt.subplots(figsize=(total_w, total_h), facecolor="#FFFFFF")
    ax.set_xlim(0, total_w)
    ax.set_ylim(0, total_h)
    ax.axis("off")

    # Title & Subtitle
    subtitle = selected.get("subtitle") or f"视图: {view} ｜ 节点 {len(nodes)} · 传承关系 {len(edges)}"
    ax.text(
        margin_x, total_h - 0.38,
        selected["topic"],
        ha="left", va="center", fontsize=16.5, fontweight="bold", color="#0F172A",
    )
    ax.text(
        margin_x, total_h - 0.72,
        subtitle,
        ha="left", va="center", fontsize=10.8, color="#475569",
    )
    ax.plot([margin_x, total_w - margin_x], [total_h - 0.92, total_h - 0.92], color="#0F172A", lw=1.4)

    cluster_top = total_h - header_h - 0.12
    cluster_bot = footer_h + 0.12

    # Compute X start of each group
    group_x0: dict[str, float] = {}
    cur_x = margin_x + left_rail_w
    for grp, gw in zip(groups, group_widths):
        group_x0[grp["id"]] = cur_x
        is_hl_grp = bool(grp.get("highlight"))
        g_col = grp.get("color") or ("#0047AB" if is_hl_grp else "#CBD5E1")
        ax.add_patch(
            mpatches.FancyBboxPatch(
                (cur_x, cluster_bot),
                gw,
                cluster_top - cluster_bot,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor="#F8FAFC" if not is_hl_grp else "#F5F9FF",
                edgecolor=g_col,
                lw=1.5 if is_hl_grp else 1.0,
                zorder=1,
            )
        )
        # Cluster Header
        ax.plot([cur_x + 0.08, cur_x + gw - 0.08], [cluster_top - cluster_hdr_h, cluster_top - cluster_hdr_h], color="#E2E8F0", lw=0.9, zorder=2)
        ax.text(
            cur_x + gw / 2,
            cluster_top - (0.24 if grp.get("mechanism") else cluster_hdr_h / 2),
            grp.get("label", grp["id"]),
            ha="center", va="center", fontsize=11.5, fontweight="bold",
            color="#0047AB" if is_hl_grp else "#0F172A", zorder=3,
        )
        if grp.get("mechanism"):
            ax.text(
                cur_x + gw / 2,
                cluster_top - 0.47,
                grp["mechanism"],
                ha="center", va="center", fontsize=8.8, color="#475569", zorder=3,
            )
        cur_x += gw + group_gap_x

    # Compute Y spans of each rank and place node bounding boxes
    node_boxes: dict[str, tuple[float, float, float, float]] = {}
    cur_y_top = cluster_top - cluster_hdr_h - 0.16
    for r in range(n_ranks):
        rh = rank_heights[r]
        ry_bot = cur_y_top - rh

        # Left timeline/era badge
        ax.add_patch(
            mpatches.Rectangle(
                (margin_x, ry_bot + 0.08),
                left_rail_w - 0.22,
                rh - 0.16,
                facecolor="#F1F5F9",
                edgecolor="none",
                zorder=1,
            )
        )
        ax.plot([margin_x, margin_x], [ry_bot + 0.08, cur_y_top - 0.08], color="#0F172A", lw=2.2, zorder=2)
        ax.text(
            margin_x + (left_rail_w - 0.22) / 2,
            (cur_y_top + ry_bot) / 2,
            rank_labels[r],
            ha="center", va="center", fontsize=10.0, fontweight="bold", color="#1E293B",
            linespacing=1.25, zorder=3,
        )

        for grp, gw in zip(groups, group_widths):
            items = slot_nodes.get((grp["id"], r), [])
            if not items:
                continue
            gx0 = group_x0[grp["id"]]
            cols_here = 1 if len(items) == 1 else 2
            for idx, node in enumerate(items):
                sub_r = idx // cols_here
                sub_c = idx % cols_here
                row_cnt = min(cols_here, len(items) - sub_r * cols_here)
                row_total_w = row_cnt * card_w + (row_cnt - 1) * card_gap_x
                start_x = gx0 + (gw - row_total_w) / 2
                nx = start_x + sub_c * (card_w + card_gap_x)
                ny_top = cur_y_top - 0.12 - sub_r * (base_card_h + sub_gap_y)
                ny_bot = ny_top - base_card_h
                node_boxes[node["id"]] = (nx, ny_bot, card_w, base_card_h)

        cur_y_top = ry_bot - rank_gap_y

    # Draw Directed Edges (zorder=2 so cross-column curves stay cleanly behind opaque cards at zorder=4!)
    for edge in edges:
        u, v = edge["from"], edge["to"]
        if u not in node_boxes or v not in node_boxes:
            continue
        ux, uy, uw, uh = node_boxes[u]
        vx, vy, vw, vh = node_boxes[v]
        same_col = abs((ux + uw / 2) - (vx + vw / 2)) < 0.2
        start_pt = (ux + uw / 2, uy)
        end_pt = (vx + vw / 2, vy + vh)
        if uy < vy:
            start_pt = (ux + uw / 2, uy + uh)
            end_pt = (vx + vw / 2, vy)

        col = RELATION_COLORS.get(edge.get("relation_type"), "#64748B")
        is_t1 = edge["relation_strength"] == "tier1"
        ls = "-" if is_t1 else "--"
        lw = 1.45 if is_t1 else 1.0
        rad = 0.0 if same_col else 0.14
        ax.annotate(
            "",
            xy=end_pt,
            xytext=start_pt,
            arrowprops=dict(
                arrowstyle="-|>",
                color=col,
                lw=lw,
                ls=ls,
                mutation_scale=10,
                connectionstyle=f"arc3,rad={rad}",
            ),
            zorder=2 if not same_col else 3,
        )
        elbl = edge.get("label") or ""
        if same_col and elbl and abs(start_pt[1] - end_pt[1]) > 0.30:
            mx = (start_pt[0] + end_pt[0]) / 2
            my = (start_pt[1] + end_pt[1]) / 2
            ax.text(
                mx, my, elbl[:16],
                ha="center", va="center", fontsize=7.8, color="#475569",
                bbox=dict(boxstyle="round,pad=0.14", facecolor="#FFFFFF", edgecolor="#E2E8F0", lw=0.6),
                zorder=3.5,
            )

    # Draw Node Cards (zorder=4..5)
    for node in nodes:
        nx, ny, nw, nh = node_boxes[node["id"]]
        spec = NODE_STYLES[node["node_type"]]
        is_hl = bool(node.get("highlight"))
        fill = "#EEF4FF" if is_hl else spec["fillcolor"]
        ec = "#0047AB" if is_hl else spec["border"]
        acc = "#0047AB" if is_hl else spec["accent"]

        ax.add_patch(
            mpatches.FancyBboxPatch(
                (nx, ny), nw, nh,
                boxstyle="round,pad=0.01,rounding_size=0.04",
                facecolor=fill, edgecolor=ec, lw=1.8 if is_hl else 1.0, zorder=4,
            )
        )
        ax.plot([nx + 0.02, nx + 0.02], [ny + 0.05, ny + nh - 0.05], color=acc, lw=3.0 if is_hl else 2.0, zorder=5)

        conf_lvl = node["evidence_confidence"]["level"]
        meta_items = [spec["badge"], CONFIDENCE_BADGES.get(conf_lvl, conf_lvl)]
        if node.get("year"):
            meta_items.insert(1, str(node["year"]))
        if view == "vc" and node.get("vc_tags"):
            meta_items.append(" ".join(node["vc_tags"]))

        ax.text(
            nx + 0.11, ny + nh - 0.16,
            " · ".join(meta_items)[:34],
            ha="left", va="center", fontsize=7.6, color="#64748B", zorder=5,
        )

        raw_lines = [ln.strip() for ln in node["label"].splitlines() if ln.strip()]
        head = raw_lines[0] if raw_lines else node["id"]
        sub_lines = raw_lines[1:3]
        if node.get("funding") and len(sub_lines) < 2:
            f_str = str(node["funding"]).strip()
            if f_str and f_str not in sub_lines:
                sub_lines.append(f_str)

        ax.text(
            nx + 0.11, ny + nh - 0.44,
            _wrap(head, 36.0),
            ha="left", va="center", fontsize=9.8, fontweight="bold",
            color="#0047AB" if is_hl else "#0F172A", linespacing=1.12, zorder=5,
        )
        if sub_lines:
            wrapped_subs = "\n".join(_wrap(s, 40.0) for s in sub_lines[:2]).splitlines()[:3]
            ax.text(
                nx + 0.11, ny + 0.30,
                "\n".join(wrapped_subs),
                ha="left", va="center", fontsize=8.3, color="#334155",
                linespacing=1.18, zorder=5,
            )

    # Legend Footer
    legend = (
        "图例：  ── 实线箭头 = Tier 1 直接传承（师承 / 创办 / 母体衍生）    "
        "- - 虚线箭头 = Tier 2 强学术或技术派生    "
        "[多源核验] / [高可信] / [单源] = 独立证据等级（Tier 3 仅留档不画线）"
    )
    ax.text(margin_x, 0.22, legend, ha="left", va="center", fontsize=8.8, color="#64748B")

    output_svg.parent.mkdir(parents=True, exist_ok=True)
    qa_png.parent.mkdir(parents=True, exist_ok=True)
    fig.subplots_adjust(left=0.0, right=1.0, bottom=0.0, top=1.0)
    fig.savefig(output_svg, format="svg", facecolor="#FFFFFF")
    fig.savefig(qa_png, format="png", dpi=200, facecolor="#FFFFFF")
    plt.close(fig)


def render_techmap(
    data: dict[str, Any],
    view: str,
    output_svg: Path,
    qa_png: Path,
    *,
    group_filter: set[str] | None = None,
    engine: str = "auto",
) -> dict[str, Any]:
    if output_svg.suffix.casefold() != ".svg":
        raise TechMapValidationError("Final technology map must use .svg")
    if qa_png.suffix.casefold() != ".png":
        raise TechMapValidationError("Visual QA must use .png; HTML output is forbidden")

    selected = select_view_data(data, view, group_filter=group_filter)
    if not selected["nodes"]:
        raise TechMapValidationError(f"View {view!r} selected no nodes")

    dot_bin = find_graphviz_binary() if engine == "dot" else None
    if engine == "dot" and not dot_bin:
        raise TechMapRenderBlocked("Graphviz dot binary was explicitly requested (--engine dot) but not found")

    if engine == "dot" and dot_bin:
        import graphviz

        graph = graphviz.Digraph(
            name="TechnologyMap",
            engine="dot",
            graph_attr={"rankdir": "TB", "bgcolor": "#FFFFFF", "dpi": "200"},
        )
        for node in selected["nodes"]:
            graph.node(node["id"], node["label"], shape="box")
        for edge in selected["edges"]:
            graph.edge(edge["from"], edge["to"], label=edge.get("label", ""))
        output_svg.parent.mkdir(parents=True, exist_ok=True)
        qa_png.parent.mkdir(parents=True, exist_ok=True)
        output_svg.write_bytes(graph.pipe(format="svg"))
        qa_png.write_bytes(graph.pipe(format="png"))
    else:
        _render_editorial_atlas_mpl(selected, view, output_svg, qa_png)

    svg_bytes = output_svg.read_bytes()
    if b"<svg" not in svg_bytes[:1000]:
        raise TechMapValidationError("Rendered SVG cannot be reopened as SVG")
    png_info = validate_png(qa_png)
    return {
        "status": "passed",
        "engine": "dot" if (engine == "dot" and dot_bin) else "editorial_atlas",
        "view": view,
        "node_count": len(selected["nodes"]),
        "edge_count": len(selected["edges"]),
        "svg": str(output_svg),
        "qa_png": str(qa_png),
        "png": png_info,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Render canonical technology-map JSON to SVG plus PNG QA.")
    parser.add_argument("data", type=Path)
    parser.add_argument("--view", default="overview")
    parser.add_argument("--groups", default="", help="Optional comma-separated group IDs to include")
    parser.add_argument("--engine", choices=["auto", "editorial", "dot"], default="auto")
    parser.add_argument("--output-svg", type=Path, required=True)
    parser.add_argument("--qa-png", type=Path, required=True)
    args = parser.parse_args()
    gfilter = {g.strip() for g in args.groups.split(",") if g.strip()} or None
    try:
        result = render_techmap(
            load_data(args.data),
            args.view,
            args.output_svg,
            args.qa_png,
            group_filter=gfilter,
            engine=args.engine,
        )
    except (TechMapValidationError, TechMapRenderBlocked) as exc:
        print(json.dumps({"status": "blocked", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""16:9 Presentation-Adapted Swimlane Lineage Renderer for Technology Mapping.

Renders canonical `[topic].techmap.json` into a widescreen Swimlane Matrix
(Columns = Technical Routes, Rows = Historical / Value-Chain Layers) in Style A,
with smart CJK display-width wrapping so text NEVER overflows card borders.
"""

from __future__ import annotations

import argparse
import json
import unicodedata
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from render_techmap import (
    TechMapRenderBlocked,
    TechMapValidationError,
    load_data,
    select_view_data,
    validate_png,
)


STYLE_A = {
    "bg": "#FFFFFF",
    "mist": "#F8FAFC",
    "tint": "#EEF4FF",
    "ink": "#111827",
    "body": "#374151",
    "muted": "#6B7280",
    "line": "#D1D5DB",
    "line_soft": "#E5E7EB",
    "blue": "#0047AB",
    "teal": "#0F766E",
    "risk": "#B42318",
}

TYPE_ORDER = {
    "tech_concept": 0,
    "person_overseas": 1,
    "person_china": 1,
    "lab": 2,
    "lab_overseas": 2,
    "lab_china": 2,
    "project": 2,
    "milestone": 2,
    "company_overseas": 3,
    "company_china": 3,
}


def _disp_width(ch: str) -> float:
    if unicodedata.east_asian_width(ch) in {"W", "F"}:
        return 2.0
    return 1.05


def wrap_cjk_line(text: str, max_units: float) -> list[str]:
    """Wrap string within `max_units` without breaking English words/numbers mid-token."""
    import re
    tokens = re.findall(r"\$[^$]+\$|[A-Za-z0-9.+~/-]+|\s+|.", text.strip())
    out: list[str] = []
    cur: list[str] = []
    cur_w = 0.0
    for tok in tokens:
        if tok.isspace():
            if cur and not cur[-1].endswith(" "):
                cur.append(" ")
                cur_w += 0.8
            continue
        if tok.startswith("$") and tok.endswith("$"):
            # Math expression display width estimate
            clean_m = re.sub(r"\\[a-zA-Z]+|[{}^_]", "", tok[1:-1])
            tw = max(len(clean_m) * 1.05, 2.0)
        else:
            tw = sum(_disp_width(ch) for ch in tok)
        if cur and cur_w + tw > max_units:
            out.append("".join(cur).rstrip())
            cur = [tok]
            cur_w = tw
        else:
            cur.append(tok)
            cur_w += tw
    if cur:
        out.append("".join(cur).rstrip())
    return out or [""]


def wrap_block(lines: list[str], max_units: float, max_lines: int) -> list[str]:
    wrapped: list[str] = []
    for ln in lines:
        for sub in wrap_cjk_line(ln, max_units):
            wrapped.append(sub)
            if len(wrapped) >= max_lines:
                return wrapped
    return wrapped


def _default_era_for_node(node: dict[str, Any]) -> str:
    if node.get("era"):
        return str(node["era"])
    ntype = node.get("node_type", "")
    if ntype in {"tech_concept", "person_overseas", "person_china"}:
        return "upstream"
    if ntype in {"lab", "lab_overseas", "lab_china", "project", "milestone"}:
        return "midstream"
    return "downstream"


def _short_head(label: str) -> str:
    first = (label.splitlines() or [label])[0].strip()
    return first[:16]


def render_techmap_slide(
    data: dict[str, Any],
    view: str,
    output_svg: Path,
    qa_png: Path,
    *,
    group_filter: list[str] | None = None,
    font_cn: str = "STKaiti",
    figsize: tuple[float, float] = (12.2, 5.45),
    show_title: bool = False,
    dpi: int = 300,
) -> dict[str, Any]:
    if output_svg.suffix.casefold() != ".svg":
        raise TechMapValidationError("Slide tech-map vector output must use .svg")
    if qa_png.suffix.casefold() != ".png":
        raise TechMapValidationError("Slide tech-map raster QA output must use .png")

    gset = set(group_filter) if group_filter else None
    selected = select_view_data(data, view, group_filter=gset)
    if not selected["nodes"]:
        raise TechMapValidationError(f"View {view!r} selected no nodes")

    groups_map = {g["id"]: g for g in selected["groups"]}
    if group_filter:
        groups = [groups_map[gid] for gid in group_filter if gid in groups_map]
    else:
        groups = selected["groups"]
    if not groups:
        raise TechMapValidationError("No groups matched selection for slide rendering")

    raw_eras = selected.get("eras") or [
        {"id": "upstream", "label": "学术奠基\n与先驱"},
        {"id": "midstream", "label": "母体院所\n与大装置"},
        {"id": "downstream", "label": "衍生企业\n与核心班底"},
    ]
    node_by_id = {n["id"]: n for n in selected["nodes"]}
    for n in selected["nodes"]:
        n["_resolved_era"] = _default_era_for_node(n)

    used_eras = {n["_resolved_era"] for n in selected["nodes"]}
    eras = [e for e in raw_eras if e["id"] in used_eras]
    if not eras:
        eras = [{"id": "all", "label": "核心脉络"}]
        for n in selected["nodes"]:
            n["_resolved_era"] = "all"

    cross_sources: dict[str, list[str]] = {}
    for edge in selected["edges"]:
        src = node_by_id.get(edge["from"])
        dst = node_by_id.get(edge["to"])
        if not src or not dst:
            continue
        if src["group_id"] != dst["group_id"] and edge["relation_strength"] == "tier1":
            cross_sources.setdefault(dst["id"], []).append(_short_head(src["label"]))

    plt.rcParams["font.sans-serif"] = [font_cn, "STKaiti", "KaiTi", "华文楷体", "Microsoft YaHei", "SimHei"]
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=figsize, facecolor=STYLE_A["bg"])
    W, H = figsize
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    top_y = H - (0.50 if show_title else 0.05)
    if show_title:
        ax.text(
            0.08, H - 0.22,
            selected["topic"],
            ha="left", va="center", fontsize=14.0, fontweight="bold", color=STYLE_A["ink"],
        )

    left_rail_w = 1.24
    col_gap = 0.10
    n_cols = len(groups)
    avail_w = W - left_rail_w - 0.08 - col_gap * (n_cols - 1)
    col_w = avail_w / n_cols

    header_h = 0.56
    header_y0 = top_y - header_h
    body_top = header_y0 - 0.07
    body_bottom = 0.25
    n_rows = len(eras)
    row_gap = 0.12

    # Give bottom (commercial) row slightly more vertical room when it holds 3 cards!
    row_weights = []
    for era in eras:
        max_k = max(
            (
                len([n for n in selected["nodes"] if n["group_id"] == g["id"] and n["_resolved_era"] == era["id"]])
                for g in groups
            ),
            default=1,
        )
        row_weights.append(1.0 + 0.26 * max(0, max_k - 1))
    total_wt = sum(row_weights) or 1.0
    usable_body_h = body_top - body_bottom - row_gap * (n_rows - 1)
    row_heights = [usable_body_h * (wt / total_wt) for wt in row_weights]

    # Top-left corner header
    ax.add_patch(
        mpatches.Rectangle(
            (0.05, header_y0), left_rail_w - 0.11, header_h,
            facecolor=STYLE_A["mist"], edgecolor="none",
        )
    )
    ax.plot([0.05, left_rail_w - 0.06], [top_y, top_y], color=STYLE_A["ink"], lw=1.6)
    ax.text(
        0.05 + (left_rail_w - 0.11) / 2, header_y0 + header_h / 2,
        "代际层级\n↓ 源流演进",
        ha="center", va="center", fontsize=9.8, fontweight="bold", color=STYLE_A["muted"], linespacing=1.24,
    )

    # Column headers
    for ci, grp in enumerate(groups):
        x0 = left_rail_w + ci * (col_w + col_gap)
        is_focus_grp = bool(grp.get("highlight"))
        hdr_bg = STYLE_A["tint"] if is_focus_grp else STYLE_A["mist"]
        hdr_line = STYLE_A["blue"] if is_focus_grp else STYLE_A["ink"]
        ax.add_patch(mpatches.Rectangle((x0, header_y0), col_w, header_h, facecolor=hdr_bg, edgecolor="none"))
        ax.plot([x0, x0 + col_w], [top_y, top_y], color=hdr_line, lw=2.2 if is_focus_grp else 1.5)

        g_title = grp.get("short_label") or grp.get("label", grp["id"])
        g_mech = grp.get("mechanism", "")
        if g_mech:
            ax.text(
                x0 + col_w / 2, header_y0 + header_h * 0.67,
                g_title, ha="center", va="center",
                fontsize=10.8, fontweight="bold",
                color=STYLE_A["blue"] if is_focus_grp else STYLE_A["ink"],
            )
            ax.text(
                x0 + col_w / 2, header_y0 + header_h * 0.26,
                g_mech, ha="center", va="center",
                fontsize=8.5, color=STYLE_A["body"],
            )
        else:
            ax.text(
                x0 + col_w / 2, header_y0 + header_h / 2,
                g_title, ha="center", va="center",
                fontsize=10.8, fontweight="bold",
                color=STYLE_A["blue"] if is_focus_grp else STYLE_A["ink"],
            )

        ax.add_patch(
            mpatches.Rectangle(
                (x0, body_bottom), col_w, body_top - body_bottom,
                facecolor="#FCFDFF" if is_focus_grp else "#FFFFFF",
                edgecolor=STYLE_A["line_soft"], lw=0.6, zorder=0,
            )
        )

    cell_populated: dict[tuple[int, int], tuple[float, float]] = {}
    cur_ry_top = body_top
    for ri, (era, row_h) in enumerate(zip(eras, row_heights)):
        ry_top = cur_ry_top
        ry_bot = ry_top - row_h

        ax.add_patch(
            mpatches.Rectangle(
                (0.05, ry_bot), left_rail_w - 0.11, row_h,
                facecolor=STYLE_A["mist"], edgecolor="none",
            )
        )
        ax.plot([0.05, 0.05], [ry_bot, ry_top], color=STYLE_A["ink"], lw=2.0)
        era_lines = wrap_block(era.get("label", era["id"]).splitlines(), max_units=12.5, max_lines=3)
        ax.text(
            0.05 + (left_rail_w - 0.11) / 2, (ry_top + ry_bot) / 2,
            "\n".join(era_lines),
            ha="center", va="center", fontsize=9.6, fontweight="bold",
            color=STYLE_A["ink"], linespacing=1.24,
        )

        if ri < n_rows - 1:
            div_y = ry_bot - row_gap / 2
            ax.plot([left_rail_w, W - 0.06], [div_y, div_y], color=STYLE_A["line"], ls=":", lw=0.7, zorder=1)

        for ci, grp in enumerate(groups):
            x0 = left_rail_w + ci * (col_w + col_gap)
            cell_nodes = [
                n for n in selected["nodes"]
                if n["group_id"] == grp["id"] and n["_resolved_era"] == era["id"]
            ]
            cell_nodes.sort(key=lambda item: (item.get("order", 50), TYPE_ORDER.get(item["node_type"], 9)))
            if not cell_nodes:
                continue

            cell_populated[(ri, ci)] = (ry_top, ry_bot)
            k = len(cell_nodes)
            inner_pad = 0.045
            item_gap = 0.045 if k > 1 else 0.0
            usable_h = row_h - 2 * inner_pad - item_gap * (k - 1)
            card_h = usable_h / k

            for ni, node in enumerate(cell_nodes):
                cy_top = ry_top - inner_pad - ni * (card_h + item_gap)
                cy_bot = cy_top - card_h
                cx0 = x0 + 0.045
                cw = col_w - 0.09

                is_hl = bool(node.get("highlight"))
                ntype = node["node_type"]
                is_company = ntype.startswith("company")
                is_lab = ntype.startswith("lab") or ntype in {"project", "milestone"}

                if is_hl:
                    bg, ec, accent, lw = STYLE_A["tint"], STYLE_A["blue"], STYLE_A["blue"], 1.25
                elif is_company:
                    bg, ec, accent, lw = "#FFFFFF", STYLE_A["ink"], STYLE_A["ink"], 0.85
                elif is_lab:
                    bg, ec, accent, lw = STYLE_A["mist"], STYLE_A["line"], STYLE_A["teal"], 0.65
                else:
                    bg, ec, accent, lw = "#FFFFFF", STYLE_A["line"], STYLE_A["muted"], 0.65

                ax.add_patch(
                    mpatches.Rectangle(
                        (cx0, cy_bot), cw, card_h,
                        facecolor=bg, edgecolor=ec, lw=lw, zorder=2,
                        clip_on=True,
                    )
                )
                ax.plot([cx0, cx0], [cy_bot, cy_top], color=accent, lw=2.5 if is_hl else 1.8, zorder=3)

                # Calculate exact character wrapping capacity based on card width & font size
                head_fs = 9.4 if k <= 2 else 8.8
                sub_fs = 8.3 if k <= 2 else 7.9
                # At 9pt on a 12.2in figure, 1 inch holds ~15.5 display units (~7.7 CJK chars)
                usable_txt_w = max(cw - 0.13, 0.8)
                head_max_u = usable_txt_w * (142.0 / head_fs) * 0.96
                sub_max_u = usable_txt_w * (142.0 / sub_fs) * 0.96

                raw_lines = [
                    ln.strip()
                    for ln in (node.get("slide_label") or node["label"]).splitlines()
                    if ln.strip()
                ]
                head_raw = raw_lines[0] if raw_lines else node["id"]
                body_raw = list(raw_lines[1:])
                if node["id"] in cross_sources and len(body_raw) < 2:
                    srcs = "/".join(cross_sources[node["id"]][:1])
                    body_raw.append(f"→ 跨源: {srcs}")

                max_head_lines = 1 if card_h < 0.60 else 2
                head_wrapped = wrap_block([head_raw], max_units=head_max_u, max_lines=max_head_lines)
                if card_h >= 0.95:
                    rem_lines = 3 if len(head_wrapped) == 1 else 2
                elif card_h >= 0.54:
                    rem_lines = 2
                else:
                    rem_lines = 1
                sub_wrapped = wrap_block(body_raw, max_units=sub_max_u, max_lines=rem_lines) if body_raw else []

                if sub_wrapped:
                    head_y = cy_top - card_h * (0.24 if len(head_wrapped) == 1 else 0.30)
                    sub_y = cy_bot + card_h * (0.34 if len(sub_wrapped) >= 2 else 0.28)
                    ax.text(
                        cx0 + 0.07, head_y,
                        "\n".join(head_wrapped),
                        ha="left", va="center",
                        fontsize=head_fs, fontweight="bold",
                        color=STYLE_A["blue"] if is_hl else STYLE_A["ink"],
                        linespacing=1.12, zorder=4,
                    )
                    ax.text(
                        cx0 + 0.07, sub_y,
                        "\n".join(sub_wrapped),
                        ha="left", va="center",
                        fontsize=sub_fs, color=STYLE_A["body"],
                        linespacing=1.15, zorder=4,
                    )
                else:
                    ax.text(
                        cx0 + 0.07, (cy_top + cy_bot) / 2,
                        "\n".join(head_wrapped),
                        ha="left", va="center",
                        fontsize=head_fs, fontweight="bold",
                        color=STYLE_A["blue"] if is_hl else STYLE_A["ink"],
                        linespacing=1.15, zorder=4,
                    )

        cur_ry_top = ry_bot - row_gap

    # Vertical inheritance arrows
    for ci, grp in enumerate(groups):
        x_mid = left_rail_w + ci * (col_w + col_gap) + col_w / 2
        pop_rows = sorted(r for (r, c) in cell_populated if c == ci)
        for r_prev, r_next in zip(pop_rows, pop_rows[1:]):
            _, y_prev_bot = cell_populated[(r_prev, ci)]
            y_next_top, _ = cell_populated[(r_next, ci)]
            col = STYLE_A["blue"] if grp.get("highlight") else STYLE_A["muted"]
            ax.annotate(
                "",
                xy=(x_mid, y_next_top + 0.008),
                xytext=(x_mid, y_prev_bot - 0.008),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.2, mutation_scale=8.5),
                zorder=5,
            )

    legend_txt = (
        "图例编码：  [灰边] 理论先驱与领军学者    [青绿边灰底] 国家级院所与母体大装置    "
        "[炭黑框] 代表商业公司    [电光蓝高亮] 标的公司及直接传承主线"
    )
    ax.text(0.05, 0.09, legend_txt, ha="left", va="center", fontsize=8.8, color=STYLE_A["muted"])

    output_svg.parent.mkdir(parents=True, exist_ok=True)
    qa_png.parent.mkdir(parents=True, exist_ok=True)
    try:
        fig.subplots_adjust(left=0.0, right=1.0, bottom=0.0, top=1.0)
        fig.savefig(output_svg, format="svg", facecolor=STYLE_A["bg"])
        fig.savefig(qa_png, format="png", dpi=dpi, facecolor=STYLE_A["bg"])
    except Exception as exc:
        plt.close(fig)
        raise TechMapRenderBlocked(f"Slide swimlane render failed: {exc}") from exc
    plt.close(fig)

    if b"<svg" not in output_svg.read_bytes()[:1000]:
        raise TechMapValidationError("Rendered slide SVG cannot be reopened as SVG")
    png_info = validate_png(qa_png)
    return {
        "status": "passed",
        "mode": "slide_swimlane",
        "view": view,
        "group_count": len(groups),
        "era_count": len(eras),
        "node_count": len(selected["nodes"]),
        "svg": str(output_svg),
        "qa_png": str(qa_png),
        "png": png_info,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 16:9 PPT-adapted swimlane tech-map from canonical JSON.")
    parser.add_argument("data", type=Path)
    parser.add_argument("--view", default="overview")
    parser.add_argument("--groups", default="", help="Optional comma-separated group IDs in display order")
    parser.add_argument("--font-cn", default="STKaiti")
    parser.add_argument("--width", type=float, default=12.2)
    parser.add_argument("--height", type=float, default=5.45)
    parser.add_argument("--show-title", action="store_true")
    parser.add_argument("--output-svg", type=Path, required=True)
    parser.add_argument("--qa-png", type=Path, required=True)
    args = parser.parse_args()

    glist = [g.strip() for g in args.groups.split(",") if g.strip()] or None
    try:
        res = render_techmap_slide(
            load_data(args.data),
            args.view,
            args.output_svg,
            args.qa_png,
            group_filter=glist,
            font_cn=args.font_cn,
            figsize=(args.width, args.height),
            show_title=args.show_title,
        )
    except (TechMapValidationError, TechMapRenderBlocked) as exc:
        print(json.dumps({"status": "blocked", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

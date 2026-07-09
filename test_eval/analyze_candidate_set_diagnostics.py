#!/usr/bin/env python3
"""Summarize candidate-set diagnostics from point-goal metric.csv files.

The evaluator records these fields only for runs produced after the
candidate-set diagnostic patch. Older metric files are skipped gracefully.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path


METHOD_ORDER = [
    "baseline",
    "min_depth",
    "geometry_only",
    "geometry_progress",
    "dwa",
    "v1_depth_rerank",
    "safety_filter",
    "cbf_filter",
    "gated_progress",
    "v1e_control",
]

METHOD_LABELS = {
    "baseline": "NavDP",
    "min_depth": "Min-Depth Heuristic",
    "geometry_only": "Geometry-only Min-Risk",
    "geometry_progress": "Geometry-only Progress",
    "dwa": "DWA-style Reranker",
    "v1_depth_rerank": "V1 Depth Rerank",
    "safety_filter": "Safety Filter",
    "cbf_filter": "CBF-style Filter",
    "gated_progress": "Gated Progress",
    "v1e_control": "V1-E-Control",
}

DIAGNOSTIC_REQUIRED_FIELD = "safe_candidate_ratio_mean"


def as_float(row, key, default=0.0):
    value = row.get(key, "")
    if value in ("", None):
        return default
    try:
        return float(value)
    except ValueError:
        return default


def has_field(row, key):
    return key in row and row.get(key, "") not in ("", None)


def identify_method(name):
    if "emergency_control" in name:
        return "v1e_control"
    if "cbf_filter" in name:
        return "cbf_filter"
    if "_dwa_" in name:
        return "dwa"
    if "min_depth" in name:
        return "min_depth"
    if "geometry_progress" in name:
        return "geometry_progress"
    if "geometry_only" in name:
        return "geometry_only"
    if "safety_filter" in name:
        return "safety_filter"
    if "gated_progress" in name:
        return "gated_progress"
    if "depth_rerank_l2.00" in name:
        return "v1_depth_rerank"
    if "depth_rerank" in name:
        return "v1_depth_rerank"
    return "baseline"


def identify_scene(name):
    for prefix in ("hard", "easy"):
        for index in range(100):
            scene = f"{prefix}_{index}"
            if f"_{scene}" in name:
                return scene
    return "unknown"


def load_rows(root, suffix):
    records = []
    for metric_path in sorted(root.glob("pointgoal_*/metric.csv")):
        result_name = metric_path.parent.name
        if suffix and suffix not in result_name:
            continue
        scene = identify_scene(result_name)
        method = identify_method(result_name)
        with metric_path.open() as file:
            rows = list(csv.DictReader(file))
        for episode_index, row in enumerate(rows):
            row = dict(row)
            row["_scene"] = scene
            row["_method"] = method
            row["_episode"] = str(episode_index)
            row["_path"] = str(metric_path)
            records.append(row)
    return records


def mean(rows, key):
    if not rows:
        return None
    return sum(as_float(row, key) for row in rows) / len(rows)


def summarize(rows, valid_only=True):
    raw_count = len(rows)
    if valid_only:
        rows = [row for row in rows if as_float(row, "valid_episode", 1.0) >= 0.5]
    rows = [row for row in rows if has_field(row, DIAGNOSTIC_REQUIRED_FIELD)]
    count = len(rows)
    if count == 0:
        return {
            "episodes": 0,
            "raw_episodes": raw_count,
        }

    success = sum(as_float(row, "success") for row in rows)
    strict_success = sum(as_float(row, "strict_success") for row in rows)
    return {
        "episodes": count,
        "raw_episodes": raw_count,
        "success": success,
        "sr": success / count,
        "spl": mean(rows, "spl"),
        "strict_sr": strict_success / count,
        "selected_collision": mean(rows, "selected_collision_mean"),
        "critic_collision": mean(rows, "critic_collision_mean"),
        "critic_unsafe_rate": mean(rows, "critic_unsafe_rate"),
        "candidate_collision_min": mean(rows, "candidate_collision_min_mean"),
        "candidate_collision_mean": mean(rows, "candidate_collision_mean_mean"),
        "safe_candidate_ratio": mean(rows, "safe_candidate_ratio_mean"),
        "safe_candidate_ratio_min": mean(rows, "safe_candidate_ratio_min"),
        "no_safe_candidate_rate": mean(rows, "no_safe_candidate_rate"),
        "lateral_diversity": mean(rows, "candidate_lateral_diversity_mean"),
        "heading_diversity": mean(rows, "candidate_heading_diversity_mean"),
        "endpoint_spread": mean(rows, "candidate_endpoint_spread_mean"),
        "low_lateral_diversity_rate": mean(rows, "low_lateral_diversity_rate"),
        "low_heading_diversity_rate": mean(rows, "low_heading_diversity_rate"),
        "candidate_collapse_rate": mean(rows, "candidate_collapse_rate"),
        "emergency_episode_rate": (
            sum(1 for row in rows if as_float(row, "emergency_control_steps") > 0.0) / count
        ),
    }


def fmt(value):
    if value is None:
        return "-"
    if isinstance(value, int):
        return str(value)
    return f"{float(value):.4f}"


def write_report(records, output_path, suffix, valid_only, figure_path=None):
    by_method = defaultdict(list)
    by_method_outcome = defaultdict(list)
    missing_diag = 0
    for row in records:
        if not has_field(row, DIAGNOSTIC_REQUIRED_FIELD):
            missing_diag += 1
            continue
        by_method[row["_method"]].append(row)
        outcome = "success" if as_float(row, "success") >= 0.5 else "failure"
        by_method_outcome[(row["_method"], outcome)].append(row)

    lines = [
        "# Candidate-Set Diagnostics",
        "",
        f"- Suffix filter: `{suffix or '<none>'}`",
        f"- Valid-only summary: `{valid_only}`",
        f"- Rows read: `{len(records)}`",
        f"- Rows missing candidate diagnostics: `{missing_diag}`",
    ]
    if figure_path is not None:
        lines.append(f"- Figure: `{figure_path}`")
    lines.extend([
        "",
        "## Aggregate By Method",
        "",
        "| Method | Episodes | Success | SR | SPL | Strict SR | Critic Risk | Critic Unsafe | Safe Ratio | No Safe | Collapse | Lat. Div. | Head Div. |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for method in METHOD_ORDER:
        summary = summarize(by_method.get(method, []), valid_only=valid_only)
        if summary["episodes"] == 0:
            continue
        lines.append(
            f"| {METHOD_LABELS.get(method, method)}"
            f" | {summary['episodes']}"
            f" | {summary['success']:.0f}"
            f" | {fmt(summary['sr'])}"
            f" | {fmt(summary['spl'])}"
            f" | {fmt(summary['strict_sr'])}"
            f" | {fmt(summary['critic_collision'])}"
            f" | {fmt(summary['critic_unsafe_rate'])}"
            f" | {fmt(summary['safe_candidate_ratio'])}"
            f" | {fmt(summary['no_safe_candidate_rate'])}"
            f" | {fmt(summary['candidate_collapse_rate'])}"
            f" | {fmt(summary['lateral_diversity'])}"
            f" | {fmt(summary['heading_diversity'])}"
            " |"
        )

    lines.extend([
        "",
        "## Success vs Failure Diagnostics",
        "",
        "| Method | Outcome | Episodes | Critic Risk | Safe Ratio | No Safe | Collapse | Lat. Div. | Head Div. |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for method in METHOD_ORDER:
        for outcome in ("success", "failure"):
            rows = by_method_outcome.get((method, outcome), [])
            summary = summarize(rows, valid_only=valid_only)
            if summary["episodes"] == 0:
                continue
            lines.append(
                f"| {METHOD_LABELS.get(method, method)}"
                f" | {outcome}"
                f" | {summary['episodes']}"
                f" | {fmt(summary['critic_collision'])}"
                f" | {fmt(summary['safe_candidate_ratio'])}"
                f" | {fmt(summary['no_safe_candidate_rate'])}"
                f" | {fmt(summary['candidate_collapse_rate'])}"
                f" | {fmt(summary['lateral_diversity'])}"
                f" | {fmt(summary['heading_diversity'])}"
                " |"
            )

    lines.extend([
        "",
        "## How To Use This In The Paper",
        "",
        "- High `critic_unsafe_rate` with nonzero `safe_candidate_ratio` supports the critic-selection-error story.",
        "- High `no_safe_candidate_rate` or `candidate_collapse_rate` supports the candidate-set-collapse story.",
        "- Comparing success and failure rows helps show when reranking is sufficient and when emergency recovery is needed.",
    ])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n")
    return output_path


def collect_plot_data(records, valid_only=True):
    by_method = defaultdict(list)
    for row in records:
        if not has_field(row, DIAGNOSTIC_REQUIRED_FIELD):
            continue
        by_method[row["_method"]].append(row)

    labels = []
    safe_ratios = []
    critic_unsafe = []
    no_safe = []
    collapse = []
    for method in METHOD_ORDER:
        summary = summarize(by_method.get(method, []), valid_only=valid_only)
        if summary["episodes"] == 0:
            continue
        labels.append(METHOD_LABELS.get(method, method))
        safe_ratios.append(summary["safe_candidate_ratio"])
        critic_unsafe.append(summary["critic_unsafe_rate"])
        no_safe.append(summary["no_safe_candidate_rate"])
        collapse.append(summary["candidate_collapse_rate"])

    return labels, safe_ratios, critic_unsafe, no_safe, collapse


def write_svg_plot(output_path, labels, safe_ratios, critic_unsafe, no_safe, collapse):
    if not labels:
        return None

    series = [
        ("safe ratio", safe_ratios, "#4C78A8"),
        ("critic unsafe", critic_unsafe, "#F58518"),
        ("no safe", no_safe, "#E45756"),
        ("collapse", collapse, "#72B7B2"),
    ]
    group_width = 92
    bar_width = 16
    left = 70
    top = 30
    plot_height = 220
    label_height = 95
    legend_height = 30
    width = left + max(len(labels), 1) * group_width + 30
    height = top + plot_height + label_height + legend_height
    axis_bottom = top + plot_height

    def x_pos(group_index, bar_index):
        group_left = left + group_index * group_width + 9
        return group_left + bar_index * (bar_width + 4)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<line x1="{left}" y1="{axis_bottom}" x2="{width - 20}" y2="{axis_bottom}" stroke="#333" stroke-width="1"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{axis_bottom}" stroke="#333" stroke-width="1"/>',
    ]
    for tick in range(0, 6):
        value = tick / 5
        y = axis_bottom - value * plot_height
        lines.append(f'<line x1="{left - 4}" y1="{y:.1f}" x2="{width - 20}" y2="{y:.1f}" stroke="#ddd" stroke-width="1"/>')
        lines.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#333">{value:.1f}</text>')

    for group_index, label in enumerate(labels):
        for bar_index, (_, values, color) in enumerate(series):
            value = max(0.0, min(float(values[group_index] or 0.0), 1.0))
            bar_height = value * plot_height
            x = x_pos(group_index, bar_index)
            y = axis_bottom - bar_height
            lines.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_width}" height="{bar_height:.1f}" fill="{color}"/>')
        label_x = left + group_index * group_width + group_width / 2
        safe_label = label.replace("&", "&amp;")
        lines.append(
            f'<text x="{label_x:.1f}" y="{axis_bottom + 18}" text-anchor="end" '
            f'font-size="11" fill="#333" transform="rotate(-30 {label_x:.1f} {axis_bottom + 18})">{safe_label}</text>'
        )

    legend_y = height - 24
    legend_x = left
    for name, _, color in series:
        lines.append(f'<rect x="{legend_x}" y="{legend_y - 10}" width="12" height="12" fill="{color}"/>')
        lines.append(f'<text x="{legend_x + 16}" y="{legend_y}" font-size="12" fill="#333">{name}</text>')
        legend_x += 125
    lines.append('<text x="18" y="165" font-size="12" fill="#333" transform="rotate(-90 18 165)">episode-averaged rate</text>')
    lines.append("</svg>")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n")
    return output_path


def write_plot(records, output_path, valid_only=True):
    labels, safe_ratios, critic_unsafe, no_safe, collapse = collect_plot_data(
        records, valid_only=valid_only
    )
    if not labels:
        return None
    if output_path.suffix.lower() == ".svg":
        return write_svg_plot(output_path, labels, safe_ratios, critic_unsafe, no_safe, collapse)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as exc:
        fallback_path = output_path.with_suffix(".svg")
        print(f"Matplotlib unavailable ({exc}); writing SVG fallback: {fallback_path}")
        return write_svg_plot(fallback_path, labels, safe_ratios, critic_unsafe, no_safe, collapse)

    x = range(len(labels))
    width = 0.20
    fig, ax = plt.subplots(figsize=(max(7.0, len(labels) * 1.4), 4.0))
    ax.bar([v - 1.5 * width for v in x], safe_ratios, width, label="safe ratio")
    ax.bar([v - 0.5 * width for v in x], critic_unsafe, width, label="critic unsafe")
    ax.bar([v + 0.5 * width for v in x], no_safe, width, label="no safe")
    ax.bar([v + 1.5 * width for v in x], collapse, width, label="collapse")
    ax.set_ylim(0.0, 1.05)
    ax.set_ylabel("Episode-averaged rate")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=25, ha="right")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, ncol=2)
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="custom/output0.2step")
    parser.add_argument("--suffix", default="")
    parser.add_argument("--output", default="")
    parser.add_argument("--figure", default="")
    parser.add_argument("--raw", action="store_true", help="Do not filter invalid episodes.")
    args = parser.parse_args()

    root = Path(args.root)
    suffix_label = args.suffix or "all"
    output = Path(args.output) if args.output else Path(
        f"test_md/candidate_set_diagnostics_{suffix_label}.md"
    )
    figure = Path(args.figure) if args.figure else Path(
        f"test_md/figures/candidate_set_diagnostics_{suffix_label}.svg"
    )

    records = load_rows(root, args.suffix)
    if not records:
        raise SystemExit(f"No metric.csv rows found under {root} with suffix {args.suffix!r}")

    figure_path = write_plot(records, figure, valid_only=not args.raw)
    report_path = write_report(
        records,
        output,
        suffix=args.suffix,
        valid_only=not args.raw,
        figure_path=figure_path,
    )
    print(f"Wrote {report_path}")
    if figure_path is not None:
        print(f"Wrote {figure_path}")


if __name__ == "__main__":
    main()

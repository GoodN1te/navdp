#!/usr/bin/env python3
"""Generate review-oriented diagnostics from point-goal metric.csv files.

This script is intentionally post-hoc: it works with both old metric files
that only contain SR/SPL fields and newer metric files that include contact,
strict-success, rerank, and timing diagnostics.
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


def as_float(row, key, default=0.0):
    value = row.get(key, "")
    if value in ("", None):
        return default
    try:
        return float(value)
    except ValueError:
        return default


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
    return "baseline"


def identify_scene(name):
    for index in range(100):
        scene = f"hard_{index}"
        if f"_{scene}" in name:
            return scene
    for index in range(100):
        scene = f"easy_{index}"
        if f"_{scene}" in name:
            return scene
    return "unknown"


def load_results(root, suffix):
    results = {}
    for metric_path in sorted(root.glob("pointgoal_*/metric.csv")):
        result_name = metric_path.parent.name
        if suffix and suffix not in result_name:
            continue
        scene = identify_scene(result_name)
        method = identify_method(result_name)
        with metric_path.open() as file:
            rows = list(csv.DictReader(file))
        if rows:
            results[(scene, method)] = {
                "path": metric_path,
                "rows": rows,
                "name": result_name,
            }
    return results


def summarize_rows(rows, valid_only=False):
    raw_count = len(rows)
    if valid_only:
        rows = [row for row in rows if as_float(row, "valid_episode", 1.0) >= 0.5]
    count = len(rows)
    if count == 0:
        return {
            "episodes": 0,
            "raw_episodes": raw_count,
            "success": 0.0,
            "sr": 0.0,
            "spl": 0.0,
            "strict_success": None,
            "strict_sr": None,
            "strict_spl": None,
            "avg_control_steps": 0.0,
            "fast_fail_rate": 0.0,
            "timeout_rate": 0.0,
            "contact_rate": None,
            "emergency_episode_rate": 0.0,
            "emergency_success_rate": None,
            "avg_emergency_steps": 0.0,
            "rerank_switch_rate": None,
            "selected_collision_mean": None,
            "planning_time_mean": None,
        }

    success = [as_float(row, "success") for row in rows]
    spl = [as_float(row, "spl") for row in rows]
    control_steps = [as_float(row, "control_steps") for row in rows]
    emergency_steps = [as_float(row, "emergency_control_steps") for row in rows]
    emergency_rows = [row for row in rows if as_float(row, "emergency_control_steps") > 0]

    has_strict = "strict_success" in rows[0]
    has_contact = "contact_steps" in rows[0]
    has_rerank = "rerank_switch_steps" in rows[0]
    has_selected_collision = "selected_collision_mean" in rows[0]
    has_timing = "planning_time_mean" in rows[0]

    emergency_success_rate = None
    if emergency_rows:
        emergency_success_rate = sum(as_float(row, "success") for row in emergency_rows) / len(emergency_rows)

    return {
        "episodes": count,
        "raw_episodes": raw_count,
        "success": sum(success),
        "sr": sum(success) / count,
        "spl": sum(spl) / count,
        "strict_success": sum(as_float(row, "strict_success") for row in rows) if has_strict else None,
        "strict_sr": (
            sum(as_float(row, "strict_success") for row in rows) / count
            if has_strict
            else None
        ),
        "strict_spl": (
            sum(as_float(row, "strict_spl") for row in rows) / count
            if has_strict
            else None
        ),
        "avg_control_steps": sum(control_steps) / count,
        "fast_fail_rate": sum(step <= 40 for step in control_steps) / count,
        "timeout_rate": sum(step >= 580 for step in control_steps) / count,
        "contact_rate": (
            sum(as_float(row, "contact_steps") > 0 for row in rows) / count
            if has_contact
            else None
        ),
        "emergency_episode_rate": sum(step > 0 for step in emergency_steps) / count,
        "emergency_success_rate": emergency_success_rate,
        "avg_emergency_steps": sum(emergency_steps) / count,
        "rerank_switch_rate": (
            sum(as_float(row, "rerank_switch_steps") for row in rows)
            / max(sum(as_float(row, "rerank_steps") for row in rows), 1.0)
            if has_rerank
            else None
        ),
        "selected_collision_mean": (
            sum(as_float(row, "selected_collision_mean") for row in rows) / count
            if has_selected_collision
            else None
        ),
        "planning_time_mean": (
            sum(as_float(row, "planning_time_mean") for row in rows) / count
            if has_timing
            else None
        ),
    }


def fmt(value, digits=4):
    if value is None:
        return "-"
    return f"{value:.{digits}f}"


def method_sort_key(method):
    if method in METHOD_ORDER:
        return METHOD_ORDER.index(method)
    return len(METHOD_ORDER)


def pairwise_rows(results, reference_method, target_method, valid_only=True):
    lines = []
    rescue_total = 0
    hurt_total = 0
    for scene in sorted({scene for scene, _ in results}):
        ref = results.get((scene, reference_method))
        tgt = results.get((scene, target_method))
        if not ref or not tgt:
            continue
        rescues = []
        hurts = []
        for index, (ref_row, tgt_row) in enumerate(zip(ref["rows"], tgt["rows"])):
            if valid_only and (
                as_float(ref_row, "valid_episode", 1.0) < 0.5
                or as_float(tgt_row, "valid_episode", 1.0) < 0.5
            ):
                continue
            ref_success = as_float(ref_row, "success")
            tgt_success = as_float(tgt_row, "success")
            if ref_success < 0.5 and tgt_success >= 0.5:
                rescues.append(index)
            elif ref_success >= 0.5 and tgt_success < 0.5:
                hurts.append(index)
        rescue_total += len(rescues)
        hurt_total += len(hurts)
        if rescues or hurts:
            lines.append((scene, rescues, hurts))
    return rescue_total, hurt_total, lines


def write_report(results, output_path, valid_only):
    scenes = sorted({scene for scene, _ in results})
    methods = sorted({method for _, method in results}, key=method_sort_key)

    summaries = {
        method: summarize_rows(
            [row for scene in scenes if (scene, method) in results for row in results[(scene, method)]["rows"]],
            valid_only=valid_only,
        )
        for method in methods
    }

    lines = []
    lines.append("# Review-Oriented Experiment Diagnostics")
    lines.append("")
    lines.append(f"- Valid-only summary: `{valid_only}`")
    lines.append("- Fast failure is approximated by `control_steps <= 40`.")
    lines.append("- Timeout is approximated by `control_steps >= 580`.")
    lines.append("- Contact/strict metrics are shown only for metric files generated after contact logging was added.")
    lines.append("")

    lines.append("## Aggregate Diagnostics")
    lines.append("")
    lines.append(
        "| Method | Episodes | Success | SR | SPL | Strict SR | Fast Fail | Timeout | Contact | Emergency Ep. | Emergency Succ. | Avg Ctrl | Avg Emg | Rerank Switch | Sel. Coll. | Plan Time |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for method in methods:
        summary = summaries[method]
        lines.append(
            "| "
            + METHOD_LABELS.get(method, method)
            + f" | {summary['episodes']}"
            + f" | {summary['success']:.0f}"
            + f" | {fmt(summary['sr'])}"
            + f" | {fmt(summary['spl'])}"
            + f" | {fmt(summary['strict_sr'])}"
            + f" | {fmt(summary['fast_fail_rate'])}"
            + f" | {fmt(summary['timeout_rate'])}"
            + f" | {fmt(summary['contact_rate'])}"
            + f" | {fmt(summary['emergency_episode_rate'])}"
            + f" | {fmt(summary['emergency_success_rate'])}"
            + f" | {summary['avg_control_steps']:.1f}"
            + f" | {summary['avg_emergency_steps']:.1f}"
            + f" | {fmt(summary['rerank_switch_rate'])}"
            + f" | {fmt(summary['selected_collision_mean'])}"
            + f" | {fmt(summary['planning_time_mean'])}"
            + " |"
        )
    lines.append("")

    lines.append("## Per-Scene SR/SPL")
    lines.append("")
    header = "| Scene | " + " | ".join(METHOD_LABELS.get(method, method) for method in methods) + " |"
    lines.append(header)
    lines.append("|---" + "|---:" * len(methods) + "|")
    for scene in scenes:
        row = [scene]
        for method in methods:
            result = results.get((scene, method))
            if not result:
                row.append("-")
                continue
            summary = summarize_rows(result["rows"], valid_only=valid_only)
            row.append(f"{summary['success']:.0f}/{summary['episodes']} / {summary['spl']:.4f}")
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")

    lines.append("## Pairwise Rescue/Hurt Analysis")
    lines.append("")
    comparisons = [
        ("baseline", "v1_depth_rerank"),
        ("baseline", "v1e_control"),
        ("v1_depth_rerank", "v1e_control"),
    ]
    for reference, target in comparisons:
        if reference not in methods or target not in methods:
            continue
        rescue_total, hurt_total, detail_lines = pairwise_rows(
            results,
            reference,
            target,
            valid_only=valid_only,
        )
        lines.append(
            f"### {METHOD_LABELS.get(target, target)} vs {METHOD_LABELS.get(reference, reference)}"
        )
        lines.append("")
        lines.append(f"- Rescued episodes: `{rescue_total}`")
        lines.append(f"- Hurt episodes: `{hurt_total}`")
        if detail_lines:
            lines.append("")
            lines.append("| Scene | Rescue Episodes | Hurt Episodes |")
            lines.append("|---|---|---|")
            for scene, rescues, hurts in detail_lines:
                lines.append(f"| {scene} | {rescues} | {hurts} |")
        lines.append("")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n")
    return output_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="custom/output0.2step")
    parser.add_argument("--suffix", default="formal_hard10_e20_compare")
    parser.add_argument("--output", default="test_md/review_experiment_diagnostics.md")
    parser.add_argument("--raw", action="store_true", help="Use raw rows instead of valid-only rows.")
    args = parser.parse_args()

    results = load_results(Path(args.root), args.suffix)
    if not results:
        raise SystemExit(f"No metric.csv files found under {args.root} with suffix {args.suffix!r}")
    output_path = write_report(results, Path(args.output), valid_only=not args.raw)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()

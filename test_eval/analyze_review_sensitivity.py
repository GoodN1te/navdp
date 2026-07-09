#!/usr/bin/env python3
"""Summarize review-time hyperparameter sensitivity experiments."""

import argparse
import csv
from pathlib import Path

from analyze_review_metrics import identify_scene, summarize_rows


def fmt(value, digits=4):
    if value is None:
        return "-"
    return f"{value:.{digits}f}"


def load_rows(root, suffix):
    results = []
    for metric_path in sorted(root.glob("pointgoal_*/metric.csv")):
        name = metric_path.parent.name
        if suffix not in name:
            continue
        variant = name.split(suffix, 1)[-1].lstrip("_")
        if not variant:
            variant = "unknown"
        with metric_path.open() as file:
            rows = list(csv.DictReader(file))
        if rows:
            results.append(
                {
                    "scene": identify_scene(name),
                    "variant": variant,
                    "name": name,
                    "path": metric_path,
                    "rows": rows,
                }
            )
    return results


def write_report(results, output_path, valid_only):
    variant_rows = {}
    for result in results:
        variant_rows.setdefault(result["variant"], []).extend(result["rows"])

    lines = []
    lines.append("# Review Sensitivity Diagnostics")
    lines.append("")
    lines.append(f"- Valid-only summary: `{valid_only}`")
    lines.append("- Variants are read from the result suffix, so reruns with different scenes can be merged.")
    lines.append("")
    lines.append("## Aggregate Sensitivity")
    lines.append("")
    lines.append(
        "| Variant | Episodes | Success | SR | SPL | Strict SR | Fast Fail | Timeout | Contact | Emergency Ep. | Emergency Succ. | Avg Ctrl | Avg Emg | Plan Time |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for variant in sorted(variant_rows):
        summary = summarize_rows(variant_rows[variant], valid_only=valid_only)
        lines.append(
            f"| {variant}"
            f" | {summary['episodes']}"
            f" | {summary['success']:.0f}"
            f" | {summary['sr']:.4f}"
            f" | {summary['spl']:.4f}"
            f" | {fmt(summary['strict_sr'])}"
            f" | {summary['fast_fail_rate']:.4f}"
            f" | {summary['timeout_rate']:.4f}"
            f" | {fmt(summary['contact_rate'])}"
            f" | {summary['emergency_episode_rate']:.4f}"
            f" | {fmt(summary['emergency_success_rate'])}"
            f" | {summary['avg_control_steps']:.1f}"
            f" | {summary['avg_emergency_steps']:.1f}"
            f" | {fmt(summary['planning_time_mean'])}"
            " |"
        )

    lines.append("")
    lines.append("## Per-Scene SR/SPL")
    lines.append("")
    lines.append("| Variant | Scene | Episodes | Success | SR | SPL |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for result in sorted(results, key=lambda item: (item["variant"], item["scene"])):
        summary = summarize_rows(result["rows"], valid_only=valid_only)
        lines.append(
            f"| {result['variant']}"
            f" | {result['scene']}"
            f" | {summary['episodes']}"
            f" | {summary['success']:.0f}"
            f" | {summary['sr']:.4f}"
            f" | {summary['spl']:.4f}"
            " |"
        )

    lines.append("")
    lines.append("## Source Files")
    lines.append("")
    for result in sorted(results, key=lambda item: (item["variant"], item["scene"])):
        lines.append(f"- `{result['variant']}` `{result['scene']}`: `{result['path']}`")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n")
    return output_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="custom/output0.2step")
    parser.add_argument("--suffix", default="review_sensitivity_e5")
    parser.add_argument("--output", default="test_md/review_sensitivity_diagnostics.md")
    parser.add_argument("--raw", action="store_true", help="Use raw rows instead of valid-only rows.")
    args = parser.parse_args()

    results = load_rows(Path(args.root), args.suffix)
    if not results:
        raise SystemExit(f"No metric.csv files found under {args.root} with suffix {args.suffix!r}")
    output_path = write_report(results, Path(args.output), valid_only=not args.raw)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()

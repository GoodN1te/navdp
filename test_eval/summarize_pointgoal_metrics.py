#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path


def summarize_metric(path, valid_only=False):
    rows = list(csv.DictReader(path.open()))
    if not rows:
        return None
    original_count = len(rows)
    if valid_only and "valid_episode" in rows[0]:
        rows = [row for row in rows if float(row.get("valid_episode", 1.0)) >= 0.5]
        if not rows:
            return {
                "episodes": 0,
                "raw_episodes": original_count,
                "sr": 0.0,
                "spl": 0.0,
                "avg_distance": 0.0,
            }
    success = [float(row["success"]) for row in rows]
    spl = [float(row["spl"]) for row in rows]
    distance = [float(row["distance"]) for row in rows]
    return {
        "episodes": len(rows),
        "raw_episodes": original_count,
        "sr": sum(success) / len(success),
        "spl": sum(spl) / len(spl),
        "avg_distance": sum(distance) / len(distance),
    }


def parse_result_dir(path):
    name = path.parent.name
    prefix = "pointgoal_"
    if not name.startswith(prefix):
        return "unknown", "", "", name
    parts = name[len(prefix):].split("_")
    if parts[:2] == ["front", "high"]:
        camera = "front_high"
        rest = parts[2:]
    else:
        camera = parts[0]
        rest = parts[1:]
    scene_type = "_".join(rest[:2]) if len(rest) >= 2 else "_".join(rest)
    scene = "_".join(rest[2:4]) if len(rest) >= 4 else "_".join(rest[2:])
    method = "NavDP"
    if len(rest) > 4:
        method = "_".join(rest[4:])
    return method, camera, scene_type, scene


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        default="custom/output0.2step",
        help="Directory containing pointgoal result folders.",
    )
    parser.add_argument(
        "--valid-only",
        action="store_true",
        help="Only summarize rows with valid_episode >= 0.5 when that diagnostic column exists.",
    )
    args = parser.parse_args()

    root = Path(args.root)
    metric_paths = sorted(root.glob("pointgoal_*/metric.csv"))
    print("| Method | Camera | Scene Type | Scene | Episodes | SR | SPL | Avg. Distance |")
    print("|---|---|---|---|---:|---:|---:|---:|")
    for metric_path in metric_paths:
        summary = summarize_metric(metric_path, valid_only=args.valid_only)
        if summary is None:
            continue
        method, camera, scene_type, scene = parse_result_dir(metric_path)
        print(
            f"| {method} | {camera} | {scene_type} | {scene} | "
            f"{summary['episodes']} | {summary['sr']:.4f} | "
            f"{summary['spl']:.4f} | {summary['avg_distance']:.4f} |"
        )


if __name__ == "__main__":
    main()

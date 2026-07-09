#!/usr/bin/env python3
"""Download and install Scene-N1 InternScenes assets through hf-mirror.

This script is intentionally long-running friendly: run it inside tmux so it
survives SSH/VSCode disconnects. It uses the local HuggingFace token cache and
does not print token contents.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

from huggingface_hub import hf_hub_download


REPO_ID = "InternRobotics/Scene-N1"
ENDPOINT = "https://hf-mirror.com"

REMOTE_FILES = [
    "n1_eval_scenes/internscenes_commercial.tar.gz",
    "n1_eval_scenes/internscenes_home/Materials.tar.gz",
    "n1_eval_scenes/internscenes_home/layout.tar.gz",
    "n1_eval_scenes/internscenes_home/object.tar.gz",
    "n1_eval_scenes/internscenes_home/scenes_home.tar.gz",
]


class Tee:
    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.log_path.open("a", encoding="utf-8")

    def write(self, text: str) -> None:
        sys.__stdout__.write(text)
        self.file.write(text)
        self.file.flush()

    def flush(self) -> None:
        sys.__stdout__.flush()
        self.file.flush()


def log(message: str) -> None:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] {message}", flush=True)


def tar_check(path: Path) -> None:
    log(f"Validating archive: {path}")
    subprocess.run(["tar", "-tzf", str(path)], stdout=subprocess.DEVNULL, check=True)


def safe_backup(path: Path) -> None:
    if not path.exists() and not path.is_symlink():
        return
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = path.with_name(f"{path.name}.bak.{stamp}")
    log(f"Moving existing target to backup: {backup}")
    path.rename(backup)


def extract_archive(archive: Path, dest: Path) -> None:
    log(f"Extracting {archive} -> {dest}")
    with tarfile.open(archive, "r:gz") as tar:
        tar.extractall(dest)


def install_commercial(assets_dir: Path) -> None:
    archive = assets_dir / "n1_eval_scenes" / "internscenes_commercial.tar.gz"
    target = assets_dir / "internscenes_commercial"
    tmp = assets_dir / f".extract_internscenes_commercial_{dt.datetime.now():%Y%m%d_%H%M%S}"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    try:
        extract_archive(archive, tmp)
        extracted = tmp / "internscenes_commercial"
        if not (extracted / "scenes_commercial").is_dir():
            raise RuntimeError("commercial archive did not contain scenes_commercial/")
        safe_backup(target)
        extracted.rename(target)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


def install_home(assets_dir: Path) -> None:
    cache = assets_dir / "n1_eval_scenes" / "internscenes_home"
    target = assets_dir / "internscenes_home"
    tmp = assets_dir / f".extract_internscenes_home_{dt.datetime.now():%Y%m%d_%H%M%S}"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    try:
        for name in ["Materials.tar.gz", "layout.tar.gz", "object.tar.gz", "scenes_home.tar.gz"]:
            extract_archive(cache / name, tmp)
        if not (tmp / "scenes_home").is_dir():
            raise RuntimeError("home archives did not contain scenes_home/")
        safe_backup(target)
        tmp.rename(target)
        tmp = Path("")
    finally:
        if tmp and tmp.exists():
            shutil.rmtree(tmp)


def count_files(root: Path, scene_subdir: str) -> None:
    scene_root = root / scene_subdir
    scene_count = len(list(scene_root.glob("*_usd"))) if scene_root.is_dir() else 0
    usd_count = len(list(scene_root.glob("*_usd/start_result_navigation.usd"))) if scene_root.is_dir() else 0
    point_count = len(list(scene_root.glob("*_usd/pointgoal_start_goal_pairs.npy"))) if scene_root.is_dir() else 0
    image_count = len(list(scene_root.glob("*_usd/imagegoal_start_goal_pairs.npy"))) if scene_root.is_dir() else 0
    log(f"{root.name}: scene dirs={scene_count}, usd={usd_count}, pointgoal={point_count}, imagegoal={image_count}")


def download_and_validate(remote_file: str, assets_dir: Path, max_retries: int, retry_sleep: int, force_download: bool) -> Path:
    last_error: BaseException | None = None
    for attempt in range(1, max_retries + 1):
        try:
            log(f"Downloading {remote_file} (attempt {attempt}/{max_retries})")
            local_path = hf_hub_download(
                repo_id=REPO_ID,
                filename=remote_file,
                repo_type="dataset",
                endpoint=ENDPOINT,
                token=True,
                local_dir=str(assets_dir),
                force_download=force_download and attempt == 1,
            )
            log(f"Downloaded to {local_path}")
            tar_check(Path(local_path))
            return Path(local_path)
        except Exception as exc:
            last_error = exc
            log(f"Attempt {attempt}/{max_retries} failed for {remote_file}: {type(exc).__name__}: {exc}")
            if attempt >= max_retries:
                break
            log(f"Retrying {remote_file} after {retry_sleep}s")
            time.sleep(retry_sleep)
    raise RuntimeError(f"Failed to download and validate {remote_file} after {max_retries} attempts") from last_error


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--navdp-root", default="/home/zxs/hy/NavDP")
    parser.add_argument("--force-download", action="store_true")
    parser.add_argument("--max-retries", type=int, default=20)
    parser.add_argument("--retry-sleep", type=int, default=30)
    parser.add_argument("--skip-install", action="store_true")
    args = parser.parse_args()

    root = Path(args.navdp_root).resolve()
    assets_dir = root / "assets" / "scenes"
    log_dir = root / "test_md" / "logs"
    log_path = log_dir / "internscenes_download.log"
    sys.stdout = Tee(log_path)
    sys.stderr = sys.stdout

    log(f"Log file: {log_path}")
    log(f"Assets dir: {assets_dir}")
    log(f"HuggingFace endpoint: {ENDPOINT}")

    for remote_file in REMOTE_FILES:
        download_and_validate(
            remote_file=remote_file,
            assets_dir=assets_dir,
            max_retries=args.max_retries,
            retry_sleep=args.retry_sleep,
            force_download=args.force_download,
        )

    if args.skip_install:
        log("Skipping install step by request.")
        return 0

    install_commercial(assets_dir)
    install_home(assets_dir)

    count_files(assets_dir / "internscenes_commercial", "scenes_commercial")
    count_files(assets_dir / "internscenes_home", "scenes_home")
    log("InternScenes download and installation complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

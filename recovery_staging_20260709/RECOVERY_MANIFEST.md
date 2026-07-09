# NavDP Recovery Manifest

Created: 2026-07-09, Asia/Shanghai.

This directory is a non-destructive recovery staging area. Nothing here has
been merged into the project root automatically.

## Search Scope

Read-only searches were run over:

- `/home/zxs`
- `/home`
- `/tmp`
- `/mnt`
- `/media`
- `/opt`
- `/srv`
- `/var`
- common user cache/log locations including `.codex`, `.config`,
  `.vscode-server`, and Trash

Protected system directories may still be unreadable by the current user, but no
additional NavDP copy was found in accessible locations.

## Recovered From Codex Logs

The following files were reconstructed from Codex session outputs:

```text
from_codex_logs/latest/PROJECT_HANDOFF.md
from_codex_logs/latest/test_md/ACTIVE_STATUS.md
from_codex_logs/latest/test_md/CURRENT_RUN_COMMANDS.md
from_codex_logs/latest/paper/main.tex
from_codex_logs/latest/paper/README.md
from_codex_logs/latest/paper/references.bib
```

Line counts after extraction:

```text
PROJECT_HANDOFF.md                         170 lines
test_md/ACTIVE_STATUS.md                   292 lines
test_md/CURRENT_RUN_COMMANDS.md            256 lines
paper/main.tex                             500 lines
paper/README.md                             45 lines
paper/references.bib                        76 lines
```

The extracted `paper/main.tex` ends with `\end{document}`, so the paper source
appears complete.

Additional historical fragments were also saved:

```text
from_codex_logs/fragments/test_md/EXPERIMENT_LOG_20260707_lines_1_980.md
from_codex_logs/fragments/test_md/PAPER_STORY_AND_TABLES_20260708_lines_1_720.md
from_codex_logs/historical/paper_iros_safety_navdp/main.tex
from_codex_logs/historical/paper_iros_safety_navdp/README.md
from_codex_logs/historical/paper_iros_safety_navdp/references.bib
```

These are useful for reconstruction, but should not be treated as exact latest
full files without comparison.

## Direct Files Found Elsewhere

Accessible old NavDP tree:

```text
/home/zxs/zxs/NavDP
```

This tree is dated mostly 2026-06-11 and appears to be an older/original copy.
It contains:

```text
/home/zxs/zxs/NavDP/eval_pointgoal_wheeled.py
/home/zxs/zxs/NavDP/configs/
/home/zxs/zxs/NavDP/test_eval/
/home/zxs/zxs/NavDP/test_md/
/home/zxs/zxs/NavDP/utils_tasks/
/home/zxs/zxs/NavDP/assets/scenes/cluttered_easy/
/home/zxs/zxs/NavDP/assets/scenes/cluttered_hard/
```

Its `internscenes_home` and `internscenes_commercial` entries are symbolic links
to `/home/hello/data_generation/...`, which is not accessible on this machine.
Those links do not recover the downloaded InternScenes data.

## Not Found As Physical Files

No accessible physical copy was found for:

```text
/home/zxs/hy/NavDP/paper/
/home/zxs/hy/NavDP/paper_iros_safety_navdp/
backups/before_v3_20260707_105535/code_snapshot.tar.gz
backups/before_v3_20260707_105535/tracked_changes.patch
source_snapshot_20260708_123924_text*
commit a5c4f9844de8b3a8141f3026e46e72cb908c7d0e
```

Current `/home/zxs/hy/NavDP/.git` is an empty directory, so the July 8 backup
commit cannot be recovered through the current repository metadata.

## Likely Cause

The evidence points to `/home/zxs/hy/NavDP` being replaced, rolled back, or
partially emptied after the July 8 work. On July 8 Codex logs show a valid
repository with `paper_iros_safety_navdp/`, `PROJECT_HANDOFF.md`, and the
modified source files. The current root no longer contains those files and its
`.git/` has no objects or refs.

The InternScenes install failure explains the broken `assets/scenes/` state, but
does not by itself explain the missing source tree and empty `.git/`.

## Safe Next Step

Review this staging directory, then selectively merge recovered files into the
project root. Do not copy the whole old tree over the current root, because the
current root still contains valuable raw outputs under `custom/output0.2step/`.

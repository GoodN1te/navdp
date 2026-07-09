# Current NavDP Run Commands

This file records the current working commands for this server. Prefer this file over older quickstart notes that still use `/home/hello/data_generation/NavDP` as the host path.

## 1. Start NavDP Server

Run on the host machine, not inside Docker:

```bash
tmux new -s navdp_server
```

Inside the tmux session:

```bash
conda activate navdp
cd /home/zxs/hy/NavDP/baselines/navdp
python3 navdp_server.py \
  --port 8888 \
  --checkpoint /home/zxs/hy/NavDP/checkpoint/navdp-cross-modal.ckpt
```

Detach tmux:

```text
Ctrl+b
d
```

Important:

```text
Do not add a trailing slash after navdp-cross-modal.ckpt.
```

## 2. Enter Existing Evaluator Container

If `navdp_isaac` is already running:

```bash
docker exec -it navdp_isaac bash
```

Check dependencies inside the container:

```bash
/workspace/IsaacLab/_isaac_sim/python.sh -c "import omni.isaac.lab; import open3d; import casadi; print('deps ok')"
```

Check server port inside the container:

```bash
/workspace/IsaacLab/_isaac_sim/python.sh -c "import socket; s=socket.create_connection(('127.0.0.1', 8888), timeout=2); s.close(); print('server ok')"
```

## 3. Start New Evaluator Container

Use this if no evaluator container is running:

```bash
docker run --name navdp_isaac --entrypoint bash -it --runtime=nvidia --gpus all \
  --rm --network=host \
  -e ACCEPT_EULA=Y \
  -e PRIVACY_CONSENT=Y \
  -v /home/zxs/hy/NavDP:/workspace/NavDP \
  -v /home/zxs/hy/IsaacLab:/workspace/IsaacLab \
  navdp_isaaclab:4.2.0-ready
```

Inside the container:

```bash
cd /workspace/NavDP
mkdir -p /home/hello/data_generation
ln -sfn /workspace/NavDP /home/hello/data_generation/NavDP
```

## 4. Run Candidate-Set Diagnostics

Inside the evaluator container:

```bash
cd /workspace/NavDP
mkdir -p /home/hello/data_generation
ln -sfn /workspace/NavDP /home/hello/data_generation/NavDP

bash test_eval/run_pointgoal_candidate_diagnostics.sh
```

Default setting:

```text
Scenes: hard_2, hard_8, hard_9
Methods: v1_depth_rerank, v1e_control
Episodes per scene: 5
Total episodes: 30
```

Expected outputs:

```text
test_md/candidate_set_diagnostics_candidate_diag_e5.md
test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg
```

## 5. Run Review Baselines

Inside the evaluator container:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_review_baselines.sh
```

Default methods after 2026-07-08 baseline expansion:

```text
baseline
min_depth
geometry_only
geometry_progress
dwa
v1_depth_rerank
safety_filter
cbf_filter
v1e_control
```

Expected output:

```text
test_md/review_baselines_review_baselines_e10.md
```

## 6. Run Review Sensitivity

Inside the evaluator container:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_review_sensitivity.sh
```

Expected output:

```text
test_md/review_sensitivity_review_sensitivity_e5.md
```

## 7. Useful tmux Commands

```bash
tmux ls
tmux attach -t navdp_server
tmux attach -t candidate_diag
```

Detach from a tmux session:

```text
Ctrl+b
d
```

## 8. Install InternScenes Commercial + Home

Current status:

```text
assets/scenes/internscenes_commercial and assets/scenes/internscenes_home originally contained broken symlinks/placeholders.
Use the hf-mirror based script below; it keeps partial .incomplete downloads for resume and retries transient network failures.
```

Detached tmux download/install through the HuggingFace mirror:

```bash
cd /home/zxs/hy/NavDP
tmux new -d -s internscenes_download 'bash /home/zxs/hy/NavDP/test_eval/run_internscenes_download_tmux.sh'
```

Monitor:

```bash
tmux attach -t internscenes_download
tmux attach -t internscenes_download_retry
tail -f /home/zxs/hy/NavDP/test_md/logs/internscenes_download.log
```

If the original `internscenes_download` session is only preserving an old failure traceback, monitor `internscenes_download_retry`.

Detach without stopping download:

```text
Ctrl+b
d
```

This downloads and installs:

```text
n1_eval_scenes/internscenes_commercial.tar.gz
n1_eval_scenes/internscenes_home/Materials.tar.gz
n1_eval_scenes/internscenes_home/layout.tar.gz
n1_eval_scenes/internscenes_home/object.tar.gz
n1_eval_scenes/internscenes_home/scenes_home.tar.gz
```

Download source:

```text
https://hf-mirror.com/datasets/InternRobotics/Scene-N1
```

Expected archive locations:

```text
/home/zxs/hy/NavDP/assets/scenes/n1_eval_scenes/internscenes_commercial.tar.gz
/home/zxs/hy/NavDP/assets/scenes/n1_eval_scenes/internscenes_home/Materials.tar.gz
/home/zxs/hy/NavDP/assets/scenes/n1_eval_scenes/internscenes_home/layout.tar.gz
/home/zxs/hy/NavDP/assets/scenes/n1_eval_scenes/internscenes_home/object.tar.gz
/home/zxs/hy/NavDP/assets/scenes/n1_eval_scenes/internscenes_home/scenes_home.tar.gz
```

If the archive has already been copied to the server:

```bash
cd /home/zxs/hy/NavDP
bash test_eval/install_internscenes_commercial.sh
```

If the server later has internet access:

```bash
cd /home/zxs/hy/NavDP
DOWNLOAD=1 bash test_eval/install_internscenes_commercial.sh
```

After installation, the expected layout is:

```text
assets/scenes/internscenes_commercial/
├── Materials/
├── models/
└── scenes_commercial/
    └── <scene>_usd/
        ├── start_result_navigation.usd
        ├── pointgoal_start_goal_pairs.npy
        └── imagegoal_start_goal_pairs.npy
```

For evaluation, use:

```text
--scene_dir /workspace/NavDP/assets/scenes/internscenes_commercial
--scene_scale 0.01
```

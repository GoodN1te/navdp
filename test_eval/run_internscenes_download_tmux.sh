#!/usr/bin/env bash
set -u

cd /home/zxs/hy/NavDP || exit 1

python3 /home/zxs/hy/NavDP/test_eval/download_internscenes_n1.py --max-retries 50 --retry-sleep 60
status=$?

echo "InternScenes download script exited with status ${status}"
if [[ "${status}" -ne 0 ]]; then
    echo "Keeping this tmux window alive for debugging. Attach with:"
    echo "  tmux attach -t internscenes_download"
    sleep 86400
fi

exit "${status}"

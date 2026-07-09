#!/usr/bin/env bash
set -euo pipefail

NAVDP_ROOT="${NAVDP_ROOT:-/home/zxs/hy/NavDP}"
ASSETS_DIR="${ASSETS_DIR:-${NAVDP_ROOT}/assets/scenes}"
CACHE_DIR="${CACHE_DIR:-${ASSETS_DIR}/n1_eval_scenes}"
ARCHIVE="${ARCHIVE:-${CACHE_DIR}/internscenes_commercial.tar.gz}"
URL="${URL:-https://huggingface.co/datasets/InternRobotics/Scene-N1/resolve/main/n1_eval_scenes/internscenes_commercial.tar.gz}"
DOWNLOAD="${DOWNLOAD:-0}"

TARGET="${ASSETS_DIR}/internscenes_commercial"
TMP_DIR="${ASSETS_DIR}/.extract_internscenes_commercial_$(date +%Y%m%d_%H%M%S)"

mkdir -p "${CACHE_DIR}"

echo "NavDP root: ${NAVDP_ROOT}"
echo "Archive: ${ARCHIVE}"
echo "Target: ${TARGET}"

if [[ ! -f "${ARCHIVE}" ]]; then
    if [[ "${DOWNLOAD}" == "1" ]]; then
        echo "Archive not found. Downloading from HuggingFace..."
        wget -c -O "${ARCHIVE}" "${URL}"
    else
        cat <<EOF
Archive not found:
  ${ARCHIVE}

Download it on a machine with internet access:
  ${URL}

Then put it here:
  ${ARCHIVE}

After that, run:
  bash test_eval/install_internscenes_commercial.sh

If this server later has internet access, run:
  DOWNLOAD=1 bash test_eval/install_internscenes_commercial.sh
EOF
        exit 1
    fi
fi

echo "Checking archive..."
tar -tzf "${ARCHIVE}" >/dev/null

rm -rf "${TMP_DIR}"
mkdir -p "${TMP_DIR}"
echo "Extracting archive..."
tar -xzf "${ARCHIVE}" -C "${TMP_DIR}"

if [[ -d "${TMP_DIR}/internscenes_commercial" ]]; then
    EXTRACTED="${TMP_DIR}/internscenes_commercial"
else
    EXTRACTED="${TMP_DIR}"
fi

if [[ ! -d "${EXTRACTED}/scenes_commercial" ]]; then
    echo "ERROR: extracted data does not contain scenes_commercial/." >&2
    echo "Extracted top-level files:" >&2
    find "${TMP_DIR}" -maxdepth 2 -mindepth 1 -print >&2
    exit 1
fi

if [[ -e "${TARGET}" || -L "${TARGET}" ]]; then
    BACKUP="${TARGET}.bak.$(date +%Y%m%d_%H%M%S)"
    echo "Moving existing target to backup:"
    echo "  ${BACKUP}"
    mv "${TARGET}" "${BACKUP}"
fi

mkdir -p "$(dirname "${TARGET}")"
mv "${EXTRACTED}" "${TARGET}"
rm -rf "${TMP_DIR}"

echo "Validating installed data..."
SCENE_COUNT="$(find "${TARGET}/scenes_commercial" -maxdepth 1 -mindepth 1 -type d -name '*_usd' | wc -l)"
USD_COUNT="$(find "${TARGET}/scenes_commercial" -maxdepth 2 -type f -name 'start_result_navigation.usd' | wc -l)"
POINTGOAL_COUNT="$(find "${TARGET}/scenes_commercial" -maxdepth 2 -type f -name 'pointgoal_start_goal_pairs.npy' | wc -l)"
IMAGEGOAL_COUNT="$(find "${TARGET}/scenes_commercial" -maxdepth 2 -type f -name 'imagegoal_start_goal_pairs.npy' | wc -l)"

echo "Scene dirs: ${SCENE_COUNT}"
echo "USD files: ${USD_COUNT}"
echo "PointGoal episode files: ${POINTGOAL_COUNT}"
echo "ImageGoal episode files: ${IMAGEGOAL_COUNT}"
echo "Installed size:"
du -sh "${TARGET}"

echo "First installed scenes:"
find "${TARGET}/scenes_commercial" -maxdepth 1 -mindepth 1 -type d -name '*_usd' | sort | head -n 10

if [[ "${SCENE_COUNT}" -eq 0 || "${USD_COUNT}" -eq 0 || "${POINTGOAL_COUNT}" -eq 0 ]]; then
    echo "ERROR: installation looks incomplete." >&2
    exit 1
fi

echo "InternScenes-Commercial installation complete."

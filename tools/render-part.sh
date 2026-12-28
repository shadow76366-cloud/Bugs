#!/usr/bin/env bash
# Renders ONE part of a project: the frame range START..END (inclusive), video only.
# The audio is added later by tools/join.py, from the mixed file public/audio/<project>.wav.
#
# Required environment: PROJECT, INDEX, START, END   (INDEX = part number, from 1)
# Optional: CONCURRENCY (browser tabs, default 2), GL (default swangle), CRF (default 16),
#           SCALE (Remotion --scale, e.g. 0.5, for quick local tests only)
#
# Run from the repository root after: npm ci, npx remotion browser ensure,
# and the prepared files from tools/prepare.py (projects/<project>/final.json).
set -euo pipefail
: "${PROJECT:?set PROJECT}" "${INDEX:?set INDEX}" "${START:?set START}" "${END:?set END}"

part=$(printf "%02d" "$INDEX")
mkdir -p out/parts
args=(--props="projects/${PROJECT}/final.json" --frames="${START}-${END}"
      --muted --codec=h264 --crf="${CRF:-16}" --gl="${GL:-swangle}"
      --concurrency="${CONCURRENCY:-2}" --timeout=180000)
if [ -n "${SCALE:-}" ]; then args+=(--scale="$SCALE"); fi

echo "Rendering part ${part}: ${PROJECT} frames ${START}-${END} -> out/parts/part-${part}.mp4"
npx remotion render src/index.ts Final "out/parts/part-${part}.mp4" "${args[@]}"
ls -la "out/parts/part-${part}.mp4"

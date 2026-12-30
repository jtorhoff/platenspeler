#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ -d "venv" ]; then
  source venv/bin/activate
fi

log() { echo -e "\n➡️  $1\n"; }

# --- Build ---
log "Building Platenspeler..."
gftools builder sources/config.yaml
python sources/make_vf.py
python sources/trim_instances.py
python sources/add_optical_size.py
python sources/flag_overlaps.py

log "✅ Build complete!"

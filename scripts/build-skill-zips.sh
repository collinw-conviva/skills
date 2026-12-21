#!/usr/bin/env bash
# Build one upload-ready ZIP per skill: dist/<skill-name>.zip, with the skill
# folder at the root of the ZIP (what Claude's skill upload expects).
# Only skill content goes in. Left out: evals/, hidden files, caches, keys, .env files.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:-$root/dist}"
rm -rf "$out"; mkdir -p "$out"
out="$(cd "$out" && pwd)"   # absolute, because we cd below
cd "$root/skills"
for dir in */; do
  name="${dir%/}"
  [ -f "$name/SKILL.md" ] || { echo "skip $name: no SKILL.md"; continue; }
  zip -q -r "$out/$name.zip" "$name" \
    -x "$name/evals/*" "*/.*" "*/__pycache__/*" "*.pyc" "*.pem" "*.key" "*.p12" "*/.env*" "*/node_modules/*"
  echo "built $name.zip ($(unzip -Z1 "$out/$name.zip" | grep -vc '/$') files)"
done

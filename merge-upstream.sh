#!/usr/bin/env bash
# Merges upstream MeshCore into your PicoMesh clone and applies the pager fix-ups.
# Run it inside your PicoMesh working copy with a clean tree:  bash merge-upstream.sh pico-upstream-port.patch
set -e
PATCH="${1:-pico-upstream-port.patch}"
[ -f "$PATCH" ] || { echo "patch not found: $PATCH"; exit 1; }
git diff --quiet && git diff --cached --quiet || { echo "commit or stash your changes first"; exit 1; }

git remote get-url upstream >/dev/null 2>&1 || git remote add upstream https://github.com/meshcore-dev/MeshCore.git
git fetch upstream
git checkout -b merge-upstream

# one file conflicts as text: README.md. Keep your own.
git merge --no-commit --no-ff upstream/main || true
git checkout --ours README.md
git add README.md
if git diff --name-only --diff-filter=U | grep -q .; then
  echo "Unexpected conflicts besides README.md:"; git diff --name-only --diff-filter=U; exit 1
fi
git commit -m "Merge upstream MeshCore (README kept)"

git apply --check "$PATCH"
git apply "$PATCH"
git add -A
git commit -m "Pager UI: follow upstream's new UI contract (base class path, begin() arguments, ui_task in the variant, recently-heard list, float time zone)"
echo "Done. Review with 'git log --oneline -3', build with 'pio run -e Pico_companion_term', then merge the branch."

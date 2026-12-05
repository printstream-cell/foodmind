#!/usr/bin/env bash
# Push the prepared repository to GitHub in one shot.
#
#   ./scripts/push_to_github.sh <github-user> [repo-name]
#
# Requires an authenticated git remote (SSH key or `gh auth login` / PAT).
# The folder is already a git repo with 11 semantic commits on `main`.

set -euo pipefail

USER="${1:-}"
REPO="${2:-foodmind}"

if [ -z "$USER" ]; then
  echo "usage: $0 <github-user> [repo-name]" >&2
  exit 2
fi

cd "$(dirname "$0")/.."

git rev-parse --is-inside-work-tree >/dev/null 2>&1 || {
  echo "not a git repository" >&2; exit 1; }

if [ -n "$(git status --porcelain)" ]; then
  echo "⚠  working tree not clean — commit or stash first" >&2
  git status --short >&2
  exit 1
fi

echo "→ checking GitHub credentials"
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
  echo "  gh CLI authenticated; creating remote repo if needed"
  gh repo create "$USER/$REPO" --public --source=. --remote=origin --push \
    --description "FoodMind — an AI food-delivery health butler with dietary memory, dual GUI perception and cross-platform price comparison"
  echo "✅ https://github.com/$USER/$REPO"
  exit 0
fi

URL="git@github.com:$USER/$REPO.git"
echo "  no gh CLI session; using SSH remote $URL"
echo "  (create the empty repo first: https://github.com/new?name=$REPO)"
read -r -p "  press enter when the empty repo exists " _ || true

git remote remove origin 2>/dev/null || true
git remote add origin "$URL"
git push -u origin main
echo "✅ https://github.com/$USER/$REPO"

#!/bin/bash
# Commit this website and push it to github.com/theVoidborne/habit-updated.
# Run by the owner in Terminal. Safe to run again: it never force-pushes.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .git/config ] || git init -q -b main
git config core.hooksPath "/Users/pahulsingh/AI Workspace/.githooks"
git config user.name theVoidborne
git config user.email voidborne.dev@gmail.com
git remote get-url origin >/dev/null 2>&1 || git remote add origin github-aiworkspace:theVoidborne/habit-updated.git
grep -qx '.claude/' .git/info/exclude 2>/dev/null || { mkdir -p .git/info; echo '.claude/' >> .git/info/exclude; }

git add -A
if git diff --cached --quiet; then
  echo "No new changes to commit."
else
  git commit -q -m "${1:-Updated HABIT website}" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
fi
git push -u origin main
echo "Pushed: https://github.com/theVoidborne/habit-updated"

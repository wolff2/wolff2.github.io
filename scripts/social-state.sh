#!/usr/bin/env bash
set -euo pipefail
dir=.social-state
if [[ $1 == open ]]; then
  if git ls-remote --exit-code origin refs/heads/social-state >/dev/null; then
    git fetch --depth=1 origin refs/heads/social-state
    git worktree add --detach "$dir" FETCH_HEAD
  else
    [[ $? == 2 ]] || exit 1
    git worktree add --orphan -b social-state "$dir"
  fi
else
  cd "$dir"
  git add -- '*.jpg'
  if compgen -G '*.json' >/dev/null; then git add -- '*.json'; fi
  git diff --cached --quiet && exit 0
  git -c user.name=lumivexa-bot -c user.email=lumivexa-bot@users.noreply.github.com commit -qm 'Update public social assets and delivery ledger'
  git push origin HEAD:refs/heads/social-state
fi

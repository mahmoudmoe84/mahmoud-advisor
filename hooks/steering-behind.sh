#!/bin/sh
# SessionStart: one line when this folder loads older rules than the shared branch has. Silent otherwise, and in a
# project whose shared branch has no docs/agents/advisor.md. It compares with the last fetch and does not use the network.
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
for ref in origin/develop origin/HEAD; do
  git cat-file -e "$ref:docs/agents/advisor.md" 2>/dev/null || continue
  newer=$(git rev-list --count "HEAD..$ref" -- AGENTS.md CLAUDE.md docs/agents/advisor.md 2>/dev/null) || continue
  [ "${newer:-0}" -gt 0 ] || exit 0
  echo "This folder has old rules: $newer newer commits on $ref change AGENTS.md, CLAUDE.md or docs/agents/advisor.md. Read them now with 'git show $ref:AGENTS.md' and 'git show $ref:docs/agents/advisor.md', and follow them where they differ. Tell the user once, in one line, that a session in an up-to-date folder avoids this. Do not switch branches or change files for it."
  exit 0
done
exit 0

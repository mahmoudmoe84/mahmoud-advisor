#!/bin/sh
# SessionStart: one line when a file that steers agents is over its size. Silent otherwise, and in a project with no
# LEARNING.md. The size is 50 lines of text, and 1,000 for the coding standards, which only a reviewer reads. Empty
# lines are free, and a long line counts once for each 120 characters.
# LEARNING.md may hold a line with the sizes that the user accepted at the last prune, and the count of the records:
#   Pruned: 2026-12-23 AGENTS.md=62 docs/adr/=213
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null && [ -f LEARNING.md ] || exit 0
pruned=$(grep -m1 '^Pruned:' LEARNING.md)
accepted() { for p in $pruned; do case "$p" in "$1="*[0-9]) echo "${p##*=}"; return ;; esac; done; echo 0; }
over=
for f in AGENTS.md CLAUDE.md CODING_STANDARDS.md LEARNING.md; do
  [ -f "$f" ] || continue
  [ "$f" = CODING_STANDARDS.md ] && max=1000 || max=50
  now=$(awk 'NF { n += int((length($0) + 119) / 120) } END { print n + 0 }' "$f")
  [ "$now" -gt "$max" ] && [ "$now" -gt "$(accepted "$f")" ] && over="$over $f has $now lines, over $max;"
done
for p in $pruned; do
  case "$p" in */=*[0-9]) ;; *) continue ;; esac
  d=${p%=*}; was=${p##*=}; now=$(ls "$d" 2>/dev/null | grep -c '\.md$')
  [ "$now" -gt $((was + 15)) ] && over="$over $d has $((now - was)) new records;"
done
[ -z "$over" ] || echo "Steering files over their size:$over Ask the user once, in one line, if they want a pruning session now (the prune skill). Start it only after they say yes."
exit 0

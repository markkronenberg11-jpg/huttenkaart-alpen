#!/usr/bin/env bash
# Bijpraten: wat is er veranderd sinds de vorige keer? Zie logboek/README.md.
#   tools/recap.sh [--sinds JJJJ-MM-DD[THH:MM:SSZ]] [--niet-onthouden]
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

GH=${GH:-$(command -v gh || echo "$HOME/.local/bin/gh")}
MARK="$(git rev-parse --git-dir)/hk-recap-laatst"
SINDS="" ; ONTHOUD=1
while [ $# -gt 0 ]; do
  case "$1" in
    --sinds) SINDS="$2"; shift 2 ;;
    --niet-onthouden) ONTHOUD=0; shift ;;
    *) echo "Onbekende optie: $1" >&2; exit 1 ;;
  esac
done
[ -z "$SINDS" ] && [ -f "$MARK" ] && SINDS=$(cat "$MARK")
[ -z "$SINDS" ] && SINDS=$(date -u -d '7 days ago' +%Y-%m-%dT%H:%M:%SZ)
[[ "$SINDS" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] && SINDS="${SINDS}T00:00:00Z"
NU=$(date -u +%Y-%m-%dT%H:%M:%SZ)

echo "== Bijpraten sinds $SINDS (nu $NU) =="
git fetch -q --all --prune

echo; echo "== Nieuw op main =="
git log origin/main --since="$SINDS" --format='%h %ad %an: %s' --date=short || true

echo; echo "== Andere branches met nieuwe commits =="
for b in $(git for-each-ref --format='%(refname:short)' refs/remotes/origin | grep -v -e '^origin$' -e '^origin/HEAD$' -e '^origin/main$'); do
  n=$(git rev-list --count --since="$SINDS" "origin/main..$b")
  [ "$n" -gt 0 ] && echo "$b: $n nieuwe commit(s), laatste: $(git log -1 --format='%ad %an: %s' --date=short "$b")"
done || true

echo; echo "== Logboek: nieuwe of gewijzigde bestanden (alle branches) =="
git log --remotes --since="$SINDS" --name-only --diff-filter=AM --format= -- logboek/ \
  | { grep -v -e '^$' -e 'logboek/README.md' || true; } | sort -u | while read -r f; do
  b=$(git branch -r --contains "$(git log --remotes -1 --format=%H -- "$f")" | grep -v HEAD | head -1 | tr -d ' ')
  echo "$f  ($b)"
done

if [ -x "$GH" ] || command -v "$GH" >/dev/null; then
  echo; echo "== Pull requests bijgewerkt =="
  "$GH" pr list --state all --search "updated:>=$SINDS" --json number,title,state,author,headRefName \
    -q '.[] | "#\(.number) [\(.state)] \(.title) — \(.author.login) (\(.headRefName))"'
  echo; echo "== Issues bijgewerkt =="
  "$GH" issue list --state all --search "updated:>=$SINDS" --json number,title,state,labels \
    -q '.[] | "#\(.number) [\(.state)] \(.title) \([.labels[].name] | join(", "))"'
  echo; echo "== Reacties op issues en pull requests =="
  "$GH" api "repos/{owner}/{repo}/issues/comments?since=$SINDS&per_page=100" \
    -q '.[] | "\(.issue_url | split("/") | last) \(.user.login) \(.created_at[0:10]): \(.body | gsub("\n"; " ") | .[0:200])"'
  "$GH" api "repos/{owner}/{repo}/pulls/comments?since=$SINDS&per_page=100" \
    -q '.[] | "PR \(.pull_request_url | split("/") | last) \(.user.login) (\(.path)): \(.body | gsub("\n"; " ") | .[0:200])"'
else
  echo; echo "(gh niet gevonden: pull requests, issues en reacties overgeslagen)"
fi

if [ "$ONTHOUD" = 1 ]; then echo "$NU" > "$MARK"; echo; echo "(Volgende keer vanaf $NU.)"; fi

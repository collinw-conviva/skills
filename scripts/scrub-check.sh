#!/usr/bin/env bash
# Pre-publish scan for things that shouldn't be in a public repo.
# Usage: ./scripts/scrub-check.sh skills/SKILL-NAME
# Add your own terms (one per line) to scripts/private-terms.txt, which is gitignored,
# for customer names, internal product codenames and colleagues' names.
set -u
target="${1:-skills}"
here="$(cd "$(dirname "$0")" && pwd)"
found=0

check() {
  local label="$1" pattern="$2"
  local hits
  hits=$(grep -rInE "$pattern" "$target" --exclude-dir=.git 2>/dev/null)
  if [ -n "$hits" ]; then
    echo "== $label"
    echo "$hits"
    echo
    found=1
  fi
}

check "Possible secrets"        '(api[_-]?key|secret|token|password|passwd|bearer|client[_-]?secret)[[:space:]]*[:=][[:space:]]*["'"'"']?[A-Za-z0-9_./+-]{12,}'
check "Private key blocks"      'BEGIN [A-Z ]*PRIVATE KEY'
check "AWS-style keys"          'AKIA[0-9A-Z]{16}'
check "Long hex or base64 ids"  '\b[a-f0-9]{32,}\b'
check "Email addresses"         '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
check "IP addresses"            '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b'
check "Home-folder paths"       '(/Users/[A-Za-z]|/home/[A-Za-z]|C:\\\\Users\\\\)'
check "Internal tools links"    '(atlassian\.net|confluence|jira\.|slack\.com/archives|docs\.google\.com|drive\.google\.com|notion\.so|\.internal\b|\.corp\b|localhost)'
check "Account-style ids"       '\bc3\.[a-z0-9_-]+'

if [ -f "$here/private-terms.txt" ]; then
  while IFS= read -r term; do
    [ -z "$term" ] && continue
    case "$term" in \#*) continue;; esac
    check "Private term: $term" "$term"
  done < "$here/private-terms.txt"
fi

files=$(find "$target" -type f \( -name '.env*' -o -name '*.pem' -o -name '*.key' -o -name '*.p12' -o -name '.DS_Store' -o -path '*__pycache__*' \) 2>/dev/null)
if [ -n "$files" ]; then echo "== Files that shouldn't be published"; echo "$files"; echo; found=1; fi

if [ "$found" -eq 0 ]; then
  echo "No common patterns found in $target. Still read every file before publishing."
else
  echo "Review each hit above. Some may be fine (placeholders, public docs)."
  exit 1
fi

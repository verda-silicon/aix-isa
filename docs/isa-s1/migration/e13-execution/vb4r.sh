#!/bin/bash
# VB-4-R: the one corrective VB-4 execution authorized by the owner. Run once from the repository root:
#   bash docs/isa-s1/migration/e13-execution/vb4r.sh
# Every path is written literally (no variable holds more than one path). Every check prints PASS or FAIL with the
# observed value; the script exits 0 only if every check passes. It changes no file in the repository; reference
# contents are written to a temporary directory outside it.
set -u
CAND=154e9e37cb2150a087c09d99f285505fc68c88ca
fails=0
n=0
check() {  # check <name> <condition-exit-status> <observed>
  n=$((n+1))
  if [ "$2" -eq 0 ]; then echo "PASS $1 :: $3"; else echo "FAIL $1 :: $3"; fails=$((fails+1)); fi
}
TMP=$(mktemp -d /private/tmp/claude-501/s/849513448308/scratchpad/vb4r.XXXXXX)
echo "# VB-4-R  date $(date -u +%FT%TZ)  HEAD $(git rev-parse HEAD)  candidate $CAND"
echo "# bash $BASH_VERSION; $(command -v shasum) ; $(git --version)"

# 0. the candidate is the commit that VB-1..VB-3 ran on, and nothing but docs/ changed after it
git cat-file -e "$CAND^{commit}"; check "candidate-exists" $? "$CAND"
nd=$(git diff --name-only "$CAND" HEAD -- . ':!docs' | wc -l | tr -d ' ')
[ "$nd" = "0" ]; check "no-non-docs-change-after-candidate" $? "non-docs paths changed: $nd"
nw=$(git status --porcelain | wc -l | tr -d ' ')
[ "$nw" = "0" ]; check "worktree-clean" $? "porcelain lines: $nw"

# one file: <path> <expected-blob> <expected-sha256> <references...>
one() {
  p="$1"; blob="$2"; sha="$3"; shift 3
  test -f "$p"; check "exists:$p" $? "$(ls -l "$p" 2>&1)"
  sz=$(wc -c < "$p" | tr -d ' '); [ "$sz" -gt 0 ]; check "nonempty:$p" $? "bytes=$sz"
  h=$(shasum -a 256 "$p" | cut -d' ' -f1); [[ "$h" =~ ^[0-9a-f]{64}$ ]] && [ "$h" = "$sha" ]
  check "sha256:$p" $? "observed=$h expected=$sha"
  w=$(git hash-object "$p"); [ "$w" = "$blob" ]; check "worktree-blob:$p" $? "observed=$w expected=$blob"
  c=$(git rev-parse --verify -q "$CAND:$p"); [ "$c" = "$blob" ]; check "candidate-blob:$p" $? "observed=$c expected=$blob"
  for ref in "$@"; do
    r=$(git rev-parse --verify -q "$ref:$p"); [ -n "$r" ] && [ "$r" = "$blob" ]; check "ref-blob:$ref:$p" $? "observed=${r:-ABSENT} expected=$blob"
    out="$TMP/$(echo "$ref-$p" | tr '/' '_')"
    git show "$ref:$p" > "$out"; rc=$?
    rs=$(wc -c < "$out" | tr -d ' ')
    [ $rc -eq 0 ] && [ "$rs" -gt 0 ] && cmp -s "$p" "$out"; check "bytes-equal:$ref:$p" $? "git-show-exit=$rc ref-bytes=$rs worktree-bytes=$sz"
  done
}
one python/aix_isa/data/isa_encoding.json aab12627119ce745aa66f7ab26a3ad73fcae8af9 1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3 aaa21e95c8119733f217e9ca1db709bcc0a041a3 64b5e7dc3d90422b34edbf47ed4cb977540f7be4
one generated/aix_isa_pkg.sv 1866249896cbef749972566eda28a3cfd52819da 31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0 aaa21e95c8119733f217e9ca1db709bcc0a041a3 64b5e7dc3d90422b34edbf47ed4cb977540f7be4 6783f6a0d09ab365fc7d2baecf6a231d2621e703
one generated/aix_isa.h a72301c180eef9b37f5577a112f03c8012d11637 d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc aaa21e95c8119733f217e9ca1db709bcc0a041a3 64b5e7dc3d90422b34edbf47ed4cb977540f7be4 6783f6a0d09ab365fc7d2baecf6a231d2621e703

# the encoding source does not exist at the prior normative revision (S1-b added it); recorded, not compared
git cat-file -e 6783f6a0d09ab365fc7d2baecf6a231d2621e703:python/aix_isa/data/isa_encoding.json 2>/dev/null; e=$?
[ $e -ne 0 ]; check "absent-at-main:python/aix_isa/data/isa_encoding.json" $? "cat-file exit=$e (non-zero expected)"

# 3 preliminary + 5 per file x 3 + 2 per reference (2 for the encoding source, 3 per view) + 1 absence = 35
[ "$n" -eq 35 ]; check "checks-executed" $? "executed=$((n)) expected=35 before this check"
echo "# checks: $n ; failed: $fails"
[ "$fails" -eq 0 ] && echo "VB-4-R: PASS" || echo "VB-4-R: FAIL"
[ "$fails" -eq 0 ]

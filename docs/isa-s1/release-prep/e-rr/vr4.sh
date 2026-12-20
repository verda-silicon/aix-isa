#!/bin/bash
# VR-4 (E-RR / E14 validation request): encoding and generated-view correspondence. Derived from the reviewed
# VB-4-R script (docs/isa-s1/migration/e13-execution/vb4r.sh). Run once, from the repository root, on the VR-1 commit:
#   bash docs/isa-s1/release-prep/e-rr/vr4.sh <reviewed candidate commit, written literally>
# Every path is written literally (no variable holds more than one path). Every check prints PASS or FAIL with the
# observed value; the script exits 0 only if every check passes. It changes no file in the repository; reference
# contents are written to a temporary directory outside it.
set -u
CAND="${1:?usage: vr4.sh <reviewed candidate commit>}"
fails=0
n=0
check() {  # check <name> <condition-exit-status> <observed>
  n=$((n+1))
  if [ "$2" -eq 0 ]; then echo "PASS $1 :: $3"; else echo "FAIL $1 :: $3"; fails=$((fails+1)); fi
}
TMP=$(mktemp -d)
[ -n "$TMP" ] && [ -d "$TMP" ] || { echo "FAIL tmpdir :: mktemp failed"; echo "VR-4: FAIL"; exit 1; }   # ERV-R2-3
echo "# VR-4  date $(date -u +%FT%TZ)  HEAD $(git rev-parse HEAD)  candidate $CAND"
echo "# bash $BASH_VERSION; $(command -v shasum) ; $(git --version)"

# 0. HEAD is the VR-1 commit: it differs from the reviewed candidate in exactly the regenerated draft export
git cat-file -e "$CAND^{commit}"; check "candidate-exists" $? "$CAND"
chg=$(git diff --name-only "$CAND" HEAD | tr '\n' ' ')
[ "$chg" = "generated/draft/aix_isa_metadata.json " ]; check "only-draft-changed-since-candidate" $? "changed: [$chg]"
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
# ERV-R2-1: the reviewed, H-4-pinned inputs are the bytes at the candidate and at HEAD (literal blobs of revision 3;
# spec and consistency test re-pinned for aix-arch docs/165 EHW-1 to EHW-6; semantics and envelope test unchanged)
pin() {  # pin <path> <blob>
  for ref in "$CAND" HEAD; do
    b=$(git rev-parse --verify -q "$ref:$1"); [ -n "$b" ] && [ "$b" = "$2" ]; check "pinned-input:$ref:$1" $? "observed=${b:-ABSENT} expected=$2"
  done
}
pin spec/aix-isa-v0.1.md 1fc3bf85bdb09ba93573551a9a4029c2652ef221
pin python/aix_isa/data/isa_semantics.json b5cf11362c0115301cb334978224ae710aba3d40
pin tests/test_s1c_semantics.py ed098d40d7896e6e6c26c1bef96e75f5a65d2aff
pin tests/test_s1c_spec_consistency.py b12c6cdacbe7e3d41dabf5a26dd29cdaf82e5731

one python/aix_isa/data/isa_encoding.json aab12627119ce745aa66f7ab26a3ad73fcae8af9 1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3 01f24a3182ca15b6817c132b728851bd13aec800 aaa21e95c8119733f217e9ca1db709bcc0a041a3
one generated/aix_isa_pkg.sv 1866249896cbef749972566eda28a3cfd52819da 31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0 01f24a3182ca15b6817c132b728851bd13aec800 aaa21e95c8119733f217e9ca1db709bcc0a041a3
one generated/aix_isa.h a72301c180eef9b37f5577a112f03c8012d11637 d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc 01f24a3182ca15b6817c132b728851bd13aec800 aaa21e95c8119733f217e9ca1db709bcc0a041a3

# 3 preliminary + 4 pinned inputs x 2 commits + 5 per file x 3 + 2 per reference x 2 references x 3 files = 38
[ "$n" -eq 38 ]; check "checks-executed" $? "executed=$((n)) expected=38 before this check"
echo "# checks: $n ; failed: $fails"
[ "$fails" -eq 0 ] && echo "VR-4: PASS" || echo "VR-4: FAIL"
[ "$fails" -eq 0 ]

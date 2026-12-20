#!/bin/bash
# EV-4R (E16 revision 2 validation): encoding and generated-artifact identity. Derived from the reviewed and executed
# E15 WV-4 script (docs/isa-s1/release-prep/wf1/wv4.sh at d9b7f86), itself derived from the E14 VR-4 script; only the
# pins, references and labels differ, and the schema file is added to the identity checks (schema 0.2.0 unchanged).
# Run once, from the repository root, on the EV-1R commit:
#   bash docs/isa-s1/e16/ev4r.sh <reviewed candidate commit, written literally>
# Every path is written literally (no variable holds more than one path). Every check prints PASS or FAIL with the
# observed value; the script exits 0 only if every check passes. It changes no file in the repository; reference
# contents are written to a temporary directory outside it.
set -u
CAND="${1:?usage: ev4r.sh <reviewed candidate commit>}"
fails=0
n=0
check() {  # check <name> <condition-exit-status> <observed>
  n=$((n+1))
  if [ "$2" -eq 0 ]; then echo "PASS $1 :: $3"; else echo "FAIL $1 :: $3"; fails=$((fails+1)); fi
}
TMP=$(mktemp -d)
[ -n "$TMP" ] && [ -d "$TMP" ] || { echo "FAIL tmpdir :: mktemp failed"; echo "EV-4R: FAIL"; exit 1; }   # ERV-R2-3
echo "# EV-4R  date $(date -u +%FT%TZ)  HEAD $(git rev-parse HEAD)  candidate $CAND"
echo "# bash $BASH_VERSION; $(command -v shasum) ; $(git --version)"

# 0. HEAD is the EV-1R commit: it differs from the reviewed candidate in exactly the regenerated draft export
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
# The reviewed E16 inputs are the bytes at the candidate and at HEAD (literal blobs printed by apply_e16.py and apply_e16_r2b.py)
pin() {  # pin <path> <blob>
  for ref in "$CAND" HEAD; do
    b=$(git rev-parse --verify -q "$ref:$1"); [ -n "$b" ] && [ "$b" = "$2" ]; check "pinned-input:$ref:$1" $? "observed=${b:-ABSENT} expected=$2"
  done
}
pin spec/aix-isa-v0.1.md 8511158d3c6287a45750115bd073a7ae82b695f3
pin python/aix_isa/data/isa_semantics.json 34324811554ba977326f122b44f7af3f4f08685c
pin tests/test_s1c_semantics.py 869986aec2e372fa1d90dfdbfb7e699159852c57
pin tests/test_s1c_spec_consistency.py d4f54e56bcb8c87f7283245f770d63464011f20f

one python/aix_isa/data/isa_encoding.json aab12627119ce745aa66f7ab26a3ad73fcae8af9 1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3 d9b7f8666932d7f0e30aefdd03441d412280244c aaa21e95c8119733f217e9ca1db709bcc0a041a3
one generated/aix_isa_pkg.sv 1866249896cbef749972566eda28a3cfd52819da 31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0 d9b7f8666932d7f0e30aefdd03441d412280244c aaa21e95c8119733f217e9ca1db709bcc0a041a3
one generated/aix_isa.h a72301c180eef9b37f5577a112f03c8012d11637 d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc d9b7f8666932d7f0e30aefdd03441d412280244c aaa21e95c8119733f217e9ca1db709bcc0a041a3
one python/aix_isa/data/metadata.schema.json 830dc46bcfc6cd34f83c2beccfe353533d3c5097 b8b841a5b8f964e2a3741a22e898a03e83139ec2458223046ae5bf9ae1163942 d9b7f8666932d7f0e30aefdd03441d412280244c aaa21e95c8119733f217e9ca1db709bcc0a041a3

# 3 preliminary + 4 pinned inputs x 2 commits + 5 per file x 4 + 2 per reference x 2 references x 4 files = 47
[ "$n" -eq 47 ]; check "checks-executed" $? "executed=$((n)) expected=47 before this check"
echo "# checks: $n ; failed: $fails"
[ "$fails" -eq 0 ] && echo "EV-4R: PASS" || echo "EV-4R: FAIL"
[ "$fails" -eq 0 ]

#!/bin/bash
# EV-4E17 (E17 candidate validation): encoding and generated-artifact identity. Derived from the reviewed and executed
# M1 EV-4M script (docs/isa-s1/m1/ev4m.sh at 38c25e5, itself derived from e16/ev4r.sh); only the pins, references and
# labels differ. References are main 38c25e5 (v0.1.0-E16 with M1) and 46b8cee (v0.1.0-E16).
# Run once, from the repository root, on the EV-1E17 commit:
#   bash docs/isa-s1/e17/ev4e17.sh <reviewed candidate commit, written literally>
# Every path is written literally (no variable holds more than one path). Every check prints PASS or FAIL with the
# observed value; the script exits 0 only if every check passes. It changes no file in the repository; reference
# contents are written to a temporary directory outside it.
set -u
CAND="${1:?usage: ev4e17.sh <reviewed candidate commit>}"
fails=0
n=0
check() {  # check <name> <condition-exit-status> <observed>
  n=$((n+1))
  if [ "$2" -eq 0 ]; then echo "PASS $1 :: $3"; else echo "FAIL $1 :: $3"; fails=$((fails+1)); fi
}
TMP=$(mktemp -d)
[ -n "$TMP" ] && [ -d "$TMP" ] || { echo "FAIL tmpdir :: mktemp failed"; echo "EV-4E17: FAIL"; exit 1; }   # ERV-R2-3
echo "# EV-4E17  date $(date -u +%FT%TZ)  HEAD $(git rev-parse HEAD)  candidate $CAND"
echo "# bash $BASH_VERSION; $(command -v shasum) ; $(git --version)"

# 0. HEAD is the EV-1E17 commit: it differs from the reviewed candidate in exactly the regenerated draft export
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
# The reviewed E17 inputs are the bytes at the candidate and at HEAD (literal blobs printed by apply_e17.py)
pin() {  # pin <path> <blob>
  for ref in "$CAND" HEAD; do
    b=$(git rev-parse --verify -q "$ref:$1"); [ -n "$b" ] && [ "$b" = "$2" ]; check "pinned-input:$ref:$1" $? "observed=${b:-ABSENT} expected=$2"
  done
}
pin spec/aix-isa-v0.1.md dd488b85305da7abc9ddc84f44a94c800aa04c18
pin python/aix_isa/data/isa_semantics.json e384e931b06084dbd441be8c5407f1d80db2594b
pin tests/test_s1c_semantics.py a73a6b59dda779fb3703420b1cea91b3c7a7f501
pin tests/test_s1c_spec_consistency.py 88c8018545cb1a70c11767a11b931119e6fb0e62

one python/aix_isa/data/isa_encoding.json aab12627119ce745aa66f7ab26a3ad73fcae8af9 1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3 38c25e54dd966a5b16fd3072c020a301db2d2483 46b8ceefdca73dd6294efae8153d6ae19cf47aff
one generated/aix_isa_pkg.sv 1866249896cbef749972566eda28a3cfd52819da 31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0 38c25e54dd966a5b16fd3072c020a301db2d2483 46b8ceefdca73dd6294efae8153d6ae19cf47aff
one generated/aix_isa.h a72301c180eef9b37f5577a112f03c8012d11637 d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc 38c25e54dd966a5b16fd3072c020a301db2d2483 46b8ceefdca73dd6294efae8153d6ae19cf47aff
one python/aix_isa/data/metadata.schema.json 830dc46bcfc6cd34f83c2beccfe353533d3c5097 b8b841a5b8f964e2a3741a22e898a03e83139ec2458223046ae5bf9ae1163942 38c25e54dd966a5b16fd3072c020a301db2d2483 46b8ceefdca73dd6294efae8153d6ae19cf47aff

# 3 preliminary + 4 pinned inputs x 2 commits + 5 per file x 4 + 2 per reference x 2 references x 4 files = 47
[ "$n" -eq 47 ]; check "checks-executed" $? "executed=$((n)) expected=47 before this check"
echo "# checks: $n ; failed: $fails"
[ "$fails" -eq 0 ] && echo "EV-4E17: PASS" || echo "EV-4E17: FAIL"
[ "$fails" -eq 0 ]

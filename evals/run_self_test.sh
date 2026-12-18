#!/usr/bin/env bash
# prior-art self-test harness
set -u
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_DIR="$REPO_DIR/skills/prior-art"
VALIDATOR="${QUICK_VALIDATE:-$HOME/.agents/skills/skill-creator/scripts/quick_validate.py}"
PASS=0
FAIL=0

ok()   { PASS=$((PASS+1)); echo "  PASS  $1"; }
bad()  { FAIL=$((FAIL+1)); echo "  FAIL  $1"; }

echo "=============================================================="
echo " prior-art self-test"
echo "=============================================================="

echo ""
echo "[1/4] skill-creator quick_validate.py"
if [ -f "$VALIDATOR" ]; then
  if OUT="$(python3 "$VALIDATOR" "$SKILL_DIR" 2>&1)"; then
    ok "quick_validate.py passed: $OUT"
  else
    bad "quick_validate.py failed: $OUT"
  fi
else
  echo "  SKIP  quick_validate.py not found"
fi

echo ""
echo "[2/4] Required files check"
MISSING=0
for f in \
  "$REPO_DIR/README.md" \
  "$REPO_DIR/README-zh.md" \
  "$REPO_DIR/LICENSE" \
  "$REPO_DIR/.gitignore" \
  "$SKILL_DIR/SKILL.md" \
  "$SKILL_DIR/references/search-channels.md" \
  "$SKILL_DIR/scripts/vet_repo.py" \
  "$REPO_DIR/evals/trigger-eval-set.json" \
  "$REPO_DIR/evals/scripts/verify_scripts.py"; do
  if [ ! -s "$f" ]; then
    echo "    missing or empty: $f"
    MISSING=$((MISSING+1))
  fi
done
[ "$MISSING" -eq 0 ] && ok "all required files exist and are non-empty" || bad "$MISSING missing/empty files"

echo ""
echo "[3/4] Script verification (verify_scripts.py)"
if python3 "$REPO_DIR/evals/scripts/verify_scripts.py" >/dev/null 2>&1; then
  ok "verify_scripts.py: all function-point checks passed"
else
  bad "verify_scripts.py exited non-zero"
fi

echo ""
echo "[4/4] Trigger eval set JSON syntax check"
if python3 -c "import json; data=json.load(open('$REPO_DIR/evals/trigger-eval-set.json')); assert len(data) >= 5" >/dev/null 2>&1; then
  ok "trigger-eval-set.json is valid JSON with >= 5 queries"
else
  bad "trigger-eval-set.json failed validation"
fi

echo ""
echo "--------------------------------------------------------------"
echo "Summary: PASS=$PASS FAIL=$FAIL"
[ "$FAIL" -eq 0 ]

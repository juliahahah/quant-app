#!/bin/bash
set -e

echo "=== Project Initialization ==="
echo ""
echo "Working directory: $(pwd)"
echo ""

# --- Customize below for your project ---

# Node.js
if [ -f "package.json" ]; then
  echo "--- Node.js project ---"
  npm install
  npm test 2>&1 || echo "WARNING: Tests failed — fix before starting new work"
  echo ""
fi

# Python
if [ -f "requirements.txt" ]; then
  echo "--- Python project ---"
  pip install -r requirements.txt -q
  python -m pytest 2>&1 || echo "WARNING: Tests failed — fix before starting new work"
  echo ""
fi

# Rust
if [ -f "Cargo.toml" ]; then
  echo "--- Rust project ---"
  cargo build 2>&1 | tail -5
  cargo test 2>&1 | tail -20 || echo "WARNING: Tests failed — fix before starting new work"
  echo ""
fi

echo "=== Initialization Complete ==="
echo ""
echo "Next steps:"
echo "1. Read feature_list.json"
echo "2. Pick ONE unfinished feature (highest priority)"
echo "3. Implement only that feature"
echo "4. Run verification before claiming done"
echo "5. Complete the evaluator rubric self-check"

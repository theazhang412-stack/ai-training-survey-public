#!/usr/bin/env bash
set -euo pipefail

mkdir -p public
cp index.html public/index.html

cat > public/config.js <<EOF
window.API_BASE_URL = "${API_BASE_URL:-http://127.0.0.1:8000}";
EOF

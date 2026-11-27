#!/usr/bin/env bash
# 本地一键部署：生成页面 → 构建 → 推送 gh-pages 分支
# 用法：./deploy.sh
set -euo pipefail
cd "$(dirname "$0")"

python generate.py
mkdocs build --strict
mkdocs gh-deploy --force

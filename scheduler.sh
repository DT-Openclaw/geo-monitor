#!/bin/bash
# GEO 自动扫描定时任务 - 每15分钟运行

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🕐 开始定时扫描任务 - $(date)"

# 运行扫描
python3 geo_scan.py scan

# 检查是否需要更新版本
VERSION=$(python3 -c "import json; d=json.load(open('data/scan_history.json')); scans=d.get('scans',[]); print(scans[-1]['version'] if scans else '1.0.0')" 2>/dev/null || echo "1.0.0")

echo "✅ 扫描完成 - 版本: $VERSION - $(date)"

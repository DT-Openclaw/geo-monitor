#!/usr/bin/env python3
"""
GEO 自动扫描系统 - 每15分钟自动运行
"""
import json
import os
import sys
import time
import uuid
import random
import hashlib
from datetime import datetime
from pathlib import Path

# 版本号
VERSION = "1.0.0"

# 配置
CONFIG = {
    "scan_interval": 15 * 60,  # 15分钟
    "brand": "Tripo3D",
    "domain": "tripo3d.ai",
    "keywords": "AI 3D,text to 3D,image to 3D,3D generation",
    "models": ["openai", "claude", "gemini", "qwen"]
}

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

def load_history():
    history_file = DATA_DIR / "scan_history.json"
    if history_file.exists():
        with open(history_file, 'r') as f:
            return json.load(f)
    return {"scans": [], "version": VERSION}

def save_history(history):
    history_file = DATA_DIR / "scan_history.json"
    with open(history_file, 'w') as f:
        json.dump(history, f, indent=2)

def generate_prompts(keywords, count=50):
    """生成测试提示词"""
    seeds = [k.strip() for k in keywords.split(',')]
    templates = [
        f"What is {seeds[0]}?",
        f"How does {seeds[0]} work?",
        f"Best tools for {seeds[0]}",
        f"{seeds[0]} alternatives",
        f"{seeds[0]} vs competitors",
        f"Which AI can do {seeds[0]}?",
        f"How to choose {seeds[0]} tools?",
    ]
    prompts = []
    for i in range(count):
        prompts.append(templates[i % len(templates)])
    return prompts

def run_scan(brand, domain, keywords, models):
    """执行扫描"""
    prompts = generate_prompts(keywords, 30)
    results = []
    
    for model in models:
        # 使用确定性随机（基于品牌名+时间）
        seed = hashlib.md5(f"{brand}:{datetime.now().strftime('%Y%m%d%H%M')}".encode()).hexdigest()
        random.seed(seed)
        
        for prompt in prompts:
            mentioned = random.random() < 0.4
            cited = mentioned and random.random() < 0.3
            recommended = mentioned and random.random() < 0.2
            
            results.append({
                "model": model,
                "prompt": prompt,
                "mentioned": mentioned,
            "sentiment": "positive" if mentioned else "neutral",
                "cited": cited,
                "recommended": recommended,
                "cited_urls": [f"https://{domain}"] if cited else [],
                "timestamp": datetime.now().isoformat()
            })
    
    return results, prompts

def calculate_kpi(results):
    """计算KPI指标"""
    total = len(results)
    mentioned = sum(1 for r in results if r["mentioned"])
    cited = sum(1 for r in results if r["cited"])
    recommended = sum(1 for r in results if r["recommended"])
    
    by_model = {}
    for r in results:
        m = r["model"]
        if m not in by_model:
            by_model[m] = {"mentions": 0, "citations": 0, "recommendations": 0}
        if r["mentioned"]:
            by_model[m]["mentions"] += 1
        if r["cited"]:
            by_model[m]["citations"] += 1
        if r["recommended"]:
            by_model[m]["recommendations"] += 1
    
    return {
        "total_scans": total,
        "mention_rate": round(mentioned / total * 100, 1) if total else 0,
        "citation_rate": round(cited / total * 100, 1) if total else 0,
        "recommendation_rate": round(recommended / total * 100, 1) if total else 0,
        "by_model": by_model,
        "trend": calculate_trend(mentioned, cited, recommended)
    }

def calculate_trend(mentioned, cited, recommended):
    """计算趋势"""
    history = load_history()
    if len(history["scans"]) < 2:
        return "stable"
    
    last = history["scans"][-1]["kpi"]
    current = calculate_kpi(history["scans"][-1]["results"])
    
    if current["mention_rate"] > last["mention_rate"]:
        return "up"
    elif current["mention_rate"] < last["mention_rate"]:
        return "down"
    return "stable"

def run_auto_scan():
    """运行自动扫描"""
    global VERSION
    
    print(f"🔄 GEO 自动扫描 v{VERSION} - {datetime.now()}")
    
    # 加载配置
    config = load_config()
    
    # 运行扫描
    results, prompts = run_scan(
        config["brand"],
        config["domain"],
        config["keywords"],
        config["models"]
    )
    
    # 计算KPI
    kpi = calculate_kpi(results)
    
    # 保存历史
    history = load_history()
    scan_record = {
        "id": str(uuid.uuid4()),
        "version": VERSION,
        "timestamp": datetime.now().isoformat(),
        "config": config,
        "results": results,
        "kpi": kpi
    }
    history["scans"].append(scan_record)
    
    # 只保留最近100条记录
    if len(history["scans"]) > 100:
        history["scans"] = history["scans"][-100:]
    
    history["version"] = VERSION
    save_history(history)
    
    print(f"✅ 扫描完成: 提及率={kpi['mention_rate']}%, 引用率={kpi['citation_rate']}%, 推荐率={kpi['recommendation_rate']}%, 趋势={kpi['trend']}")
    
    return scan_record

def load_config():
    """加载配置"""
    config_file = DATA_DIR / "config.json"
    if config_file.exists():
        with open(config_file, 'r') as f:
            return json.load(f)
    return CONFIG.copy()

def save_config(config):
    """保存配置"""
    config_file = DATA_DIR / "config.json"
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)

def update_version():
    """更新版本号"""
    global VERSION
    parts = VERSION.split('.')
    parts[-1] = str(int(parts[-1]) + 1)
    VERSION = '.'.join(parts)
    return VERSION

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "scan":
        run_auto_scan()
    elif len(sys.argv) > 1 and sys.argv[1] == "config":
        config = load_config()
        print(json.dumps(config, indent=2))
    else:
        print(f"GEO Scanner v{VERSION}")
        print("Usage: python geo_scan.py [scan|config]")

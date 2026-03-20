#!/usr/bin/env python3
"""
GEO 监测 API 服务器
"""
import json
import os
from pathlib import Path
from flask import Flask, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DATA_DIR = Path(__file__).parent / "data"

def load_history():
    history_file = DATA_DIR / "scan_history.json"
    if history_file.exists():
        with open(history_file, 'r') as f:
            return json.load(f)
    return {"scans": [], "version": "1.0.0"}

def load_config():
    config_file = DATA_DIR / "config.json"
    if config_file.exists():
        with open(config_file, 'r') as f:
            return json.load(f)
    return {
        "brand": "Tripo3D",
        "domain": "tripo3d.ai",
        "keywords": "AI 3D,text to 3D,image to 3D,3D generation",
        "models": ["openai", "claude", "gemini"],
        "version": "1.0.0"
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def status():
    """获取当前状态"""
    history = load_history()
    config = load_config()
    
    if history["scans"]:
        latest = history["scans"][-1]
        return jsonify({
            "version": history.get("version", "1.0.0"),
            "lastUpdate": latest["timestamp"],
            "kpi": latest["kpi"],
            "by_model": latest["kpi"].get("by_model", {}),
            "config": config
        })
    else:
        return jsonify({
            "version": config.get("version", "1.0.0"),
            "lastUpdate": None,
            "kpi": {
                "mention_rate": 0,
                "citation_rate": 0,
                "recommendation_rate": 0,
                "total_scans": 0,
                "trend": "stable"
            },
            "by_model": {},
            "config": config
        })

@app.route('/api/history')
def history():
    """获取历史记录"""
    history = load_history()
    scans = history.get("scans", [])
    
    # 转换为前端需要的格式
    result = []
    for scan in scans[-20:]:  # 最近20条
        result.append({
            "version": scan.get("version", "1.0.0"),
            "time": scan["timestamp"][:16].replace("T", " "),
            "mention": scan["kpi"]["mention_rate"],
            "citation": scan["kpi"]["citation_rate"],
            "recommend": scan["kpi"]["recommendation_rate"],
            "trend": scan["kpi"]["trend"]
        })
    
    return jsonify(result)

@app.route('/api/config', methods=['GET', 'POST'])
def config():
    """获取或更新配置"""
    if app.request.method == 'POST':
        data = app.request.get_json()
        config_file = DATA_DIR / "config.json"
        with open(config_file, 'w') as f:
            json.dump(data, f, indent=2)
        return jsonify({"success": True})
    else:
        return jsonify(load_config())

if __name__ == '__main__':
    # 确保数据目录存在
    DATA_DIR.mkdir(exist_ok=True)
    
    # 初始化配置文件
    if not (DATA_DIR / "config.json").exists():
        with open(DATA_DIR / "config.json", 'w') as f:
            json.dump({
                "brand": "Tripo3D",
                "domain": "tripo3d.ai", 
                "keywords": "AI 3D,text to 3D,image to 3D,3D generation",
                "models": ["openai", "claude", "gemini"],
                "version": "1.0.0"
            }, f, indent=2)
    
    print("🚀 GEO API Server 启动...")
    print("📍 本地访问: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)

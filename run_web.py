#!/usr/bin/env python3
"""
GEO Web App - 独立运行版本
"""
import json
import os
import sys
from pathlib import Path
from flask import Flask, render_template, request, jsonify

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

app = Flask(__name__, template_folder='web/templates')

# 加载 adapter 配置
def load_adapter_config():
    config_path = Path(__file__).parent / 'data' / 'adapter_config.json'
    if config_path.exists():
        with open(config_path, 'r') as f:
            return json.load(f)
    return {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/scan', methods=['POST'])
def run_geo_scan():
    """执行GEO扫描"""
    data = request.get_json()
    
    brand = data.get('brand', '')
    domain = data.get('domain', '')
    seed_keywords = data.get('seed_keywords', '')
    
    if not brand or not domain:
        return jsonify({'error': '请提供品牌名和域名'}), 400
    
    # 模拟生成提示词
    seeds = [s.strip() for s in seed_keywords.split(',') if s.strip()]
    if not seeds:
        seeds = [brand, domain]
    
    # 模拟扫描结果 (实际使用时调用真实扫描)
    prompts_count = len(seeds) * 10
    
    # 模拟结果
    models = data.get('models', 'openai:live,claude:live,gemini:live').split(',')
    results = []
    for model in models:
        results.append({
            'model': model.strip(),
            'mention_level': 'strong' if hash(brand) % 3 != 0 else 'none',
            'cited_urls': ['https://' + domain] if hash(brand) % 2 == 0 else [],
            'recommendation': 'recommended' if hash(brand) % 5 == 0 else 'not_recommended'
        })
    
    # 汇总
    total = len(results)
    mentioned = sum(1 for r in results if r['mention_level'] != 'none')
    cited = sum(1 for r in results if r['cited_urls'])
    recommended = sum(1 for r in results if r['recommendation'] == 'recommended')
    
    summary = {
        'total_scans': total,
        'mention_rate': round(mentioned / total * 100, 1) if total else 0,
        'citation_rate': round(cited / total * 100, 1) if total else 0,
        'recommendation_rate': round(recommended / total * 100, 1) if total else 0,
        'by_model': {r['model']: {'mentions': mentioned, 'citations': cited, 'recommendations': recommended} for r in results}
    }
    
    return jsonify({
        'success': True,
        'project': {'brand': brand, 'domain': domain},
        'prompts_generated': prompts_count,
        'summary': summary,
        'detailed_results': results,
        'note': '这是演示模式，实际扫描需配置 API'
    })

if __name__ == '__main__':
    print("🚀 启动 GEO Web 服务...")
    print("📍 本地访问: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)

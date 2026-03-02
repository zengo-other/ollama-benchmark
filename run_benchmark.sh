#!/bin/bash
# Ollama 模型评估一键启动脚本

set -e

echo "========================================"
echo "  Ollama 模型评估工具"
echo "========================================"
echo ""

# 检查 Ollama 服务
echo "📡 检查 Ollama 服务..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "❌ Ollama 服务未运行"
    echo ""
    echo "请先启动 Ollama 服务："
    echo "  ollama serve"
    echo ""
    exit 1
fi

echo "✅ Ollama 服务正常"
echo ""

# 检查模型
echo "📦 已安装的模型："
ollama list
echo ""

# 安装 Python 依赖
echo "📥 检查 Python 依赖..."
pip install -q -r requirements.txt
echo "✅ 依赖已安装"
echo ""

# 运行评估
echo "🚀 开始评估..."
echo ""

python benchmark.py "$@"

# 生成分析报告
echo ""
echo "📊 生成分析报告..."
echo ""

python analyze.py

echo ""
echo "========================================"
echo "  ✅ 评估完成！"
echo "========================================"
echo ""
echo "结果文件:"
echo "  - results/summary_*.json  (原始数据)"
echo "  - results/report_*.txt    (分析报告)"
echo ""
echo "查看完整报告:"
echo "  cat results/report_*.txt"
echo ""

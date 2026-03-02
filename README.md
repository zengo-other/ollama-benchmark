# Ollama 模型评估工具

完整的 Ollama 模型性能评估框架，支持多维度能力测试、资源占用监控和性能对比分析。

## 📊 评估维度

### 1. 能力评估
- **推理能力**：逻辑推理、问题分析
- **数学能力**：计算、应用题、方程求解
- **代码能力**：代码生成、调试、优化
- **创意写作**：诗歌、命名、故事创作
- **知识问答**：百科知识、专业领域
- **多语言**：中英日等多语言理解与生成

### 2. 性能指标
- **生成速度**：tokens/second
- **响应延迟**：首 token 延迟
- **总耗时**：完整生成时间
- **成功率**：任务完成率

### 3. 资源占用
- **内存占用**：平均内存、峰值内存
- **CPU 使用**：平均 CPU、峰值 CPU
- **进程监控**：线程数、进程状态

---

## 🚀 快速开始

### 1. 环境准备

```bash
# 安装依赖
pip install -r requirements.txt

# 确保 Ollama 服务运行
ollama serve

# 查看已安装的模型
ollama list
```

### 2. 运行完整评估

```bash
# 评估所有模型（默认：qwen3:8b, qwen2.5:7b, dolphin-mistral:latest）
python benchmark.py

# 评估指定模型
python benchmark.py --models qwen3:8b qwen2.5:7b

# 使用自定义任务文件
python benchmark.py --tasks custom_tasks.json

# 指定输出目录
python benchmark.py --output my_results
```

### 3. 查看分析报告

```bash
# 生成分析报告
python analyze.py

# 指定结果目录
python analyze.py --results-dir my_results
```

### 4. 实时资源监控

```bash
# 持续监控（Ctrl+C 停止）
python monitor.py

# 监控 60 秒
python monitor.py --duration 60

# 保存监控数据
python monitor.py --duration 120 --output monitor_data.json

# 调整采样间隔（默认 1 秒）
python monitor.py --interval 0.5
```

---

## 📁 项目结构

```
ollama-benchmark/
├── benchmark.py          # 主评估脚本
├── analyze.py           # 结果分析脚本
├── monitor.py           # 资源监控脚本
├── tasks.json           # 测试任务集
├── requirements.txt     # Python 依赖
├── README.md            # 使用文档
├── benchmark.log        # 运行日志
└── results/             # 评估结果目录
    ├── qwen3_8b_*.json
    ├── qwen2.5_7b_*.json
    ├── dolphin-mistral_latest_*.json
    ├── summary_*.json
    └── report_*.txt
```

---

## 📝 任务文件格式

`tasks.json` 定义了所有测试任务，格式如下：

```json
{
  "tasks": [
    {
      "category": "推理能力",
      "tasks": [
        {
          "id": "reasoning_1",
          "prompt": "测试问题...",
          "expected_keywords": ["关键词1", "关键词2"],
          "max_tokens": 500
        }
      ]
    }
  ]
}
```

**字段说明：**
- `category`: 任务分类
- `id`: 任务唯一标识
- `prompt`: 输入提示词
- `expected_keywords`: 期望输出包含的关键词（用于质量评估）
- `expected_answer`: 期望答案（可选）
- `max_tokens`: 最大生成 token 数

---

## 📊 输出结果说明

### 1. 单个模型结果 (`qwen3_8b_*.json`)

```json
{
  "model": "qwen3:8b",
  "timestamp": "2026-03-02T10:30:00",
  "categories": [
    {
      "category": "推理能力",
      "tasks": [
        {
          "task_id": "reasoning_1",
          "prompt": "...",
          "response": "...",
          "metrics": {
            "total_time_s": 3.456,
            "first_token_latency_s": 0.234,
            "token_count": 150,
            "tokens_per_second": 43.40,
            "cpu_before_percent": 15.2,
            "cpu_after_percent": 85.3,
            "memory_before_mb": 2048,
            "memory_after_mb": 3200,
            "memory_delta_mb": 1152
          },
          "evaluation": {
            "length": 450,
            "word_count": 150,
            "keywords_found": ["关键词1"],
            "keywords_match_rate": 0.5
          }
        }
      ]
    }
  ]
}
```

### 2. 综合结果 (`summary_*.json`)

包含所有模型的完整评估数据，用于跨模型对比。

### 3. 分析报告 (`report_*.txt`)

**包含以下部分：**

1. **性能对比表格**
   - 成功率、平均耗时、首 token 延迟
   - 生成速度（tok/s）、内存占用、CPU 使用

2. **分类任务表现**
   - 各类别任务的成功率和性能指标

3. **资源占用分析**
   - 平均内存、峰值内存、CPU 使用率

4. **性能排名**
   - 生成速度排名
   - 响应速度排名
   - 内存效率排名
   - 综合得分排名

---

## 🎯 使用场景

### 场景 1：模型选型

快速对比多个模型在不同任务上的表现，选择最适合的模型。

```bash
python benchmark.py --models qwen3:8b llama3:8b mistral:7b
python analyze.py
```

### 场景 2：性能优化

评估模型在不同参数设置下的性能差异。

```bash
# 修改 tasks.json 中的 max_tokens
python benchmark.py --models qwen3:8b
```

### 场景 3：资源规划

了解模型的资源占用，规划服务器配置。

```bash
# 在评估时同时运行监控
python monitor.py --duration 600 --output resources.json &
python benchmark.py
```

### 场景 4：持续监控

评估生产环境中模型的资源消耗。

```bash
python monitor.py --interval 5 --output prod_monitor.json
```

---

## 📈 性能优化建议

### 1. 减少内存占用
- 使用量化模型（如 `qwen3:8b-q4` 代替 `qwen3:8b`）
- 减小 `max_tokens` 限制
- 单次运行评估单个模型

### 2. 提升生成速度
- 使用 GPU 加速（配置 `OLLAMA_NUM_GPU`）
- 调整并发参数（`OLLAMA_NUM_PARALLEL`）
- 选择较小的模型

### 3. 提高准确性
- 使用更大的模型
- 优化 prompt 设计
- 增加 `max_tokens` 上限

---

## 🛠 高级用法

### 自定义评估任务

编辑 `tasks.json`，添加新的任务类别：

```json
{
  "category": "医疗诊断",
  "tasks": [
    {
      "id": "medical_1",
      "prompt": "患者症状：发热、咳嗽、乏力。可能的疾病是什么？",
      "expected_keywords": ["感冒", "流感", "新冠"],
      "max_tokens": 800
    }
  ]
}
```

### 批量评估多个模型

```bash
# 评估所有 7B-8B 模型
python benchmark.py --models \
  qwen3:8b \
  qwen2.5:7b \
  llama3:8b \
  mistral:7b \
  gemma:7b
```

### 定时评估任务

使用 cron 定期运行评估：

```bash
# 每天凌晨 2 点运行评估
0 2 * * * cd /path/to/ollama-benchmark && python benchmark.py >> benchmark.log 2>&1
```

### 结果可视化

使用 Python 绘图库生成可视化报告：

```python
import json
import matplotlib.pyplot as plt

with open('results/summary_*.json') as f:
    data = json.load(f)

# 绘制性能对比图
# ...
```

---

## ⚠️ 注意事项

1. **Ollama 服务必须运行**
   ```bash
   ollama serve
   ```

2. **首次运行会下载模型**
   ```bash
   ollama pull qwen3:8b
   ```

3. **评估耗时较长**
   - 单个模型全部任务约 5-10 分钟
   - 3 个模型约 15-30 分钟

4. **资源占用**
   - 内存：每个模型约 4-6 GB
   - 磁盘：结果文件约 1-5 MB

5. **API 超时**
   - 默认超时 120 秒
   - 可在 `benchmark.py` 中调整 `timeout` 参数

---

## 📞 常见问题

### Q1: 无法连接到 Ollama API

**A:** 检查 Ollama 服务是否运行：
```bash
ps aux | grep ollama
curl http://localhost:11434/api/tags
```

### Q2: 内存不足

**A:** 减少并发评估的模型数量：
```bash
# 逐个评估
python benchmark.py --models qwen3:8b
python benchmark.py --models qwen2.5:7b
```

### Q3: 评估速度慢

**A:** 使用 GPU 加速：
```bash
# 配置 GPU
export OLLAMA_NUM_GPU=1
ollama serve
```

### Q4: 如何添加新模型

**A:** 先拉取模型，再添加到评估列表：
```bash
ollama pull new-model:latest
python benchmark.py --models new-model:latest
```

---

## 📚 参考资源

- Ollama 官方文档: https://github.com/ollama/ollama
- Ollama API 文档: https://github.com/ollama/ollama/blob/main/docs/api.md
- psutil 文档: https://psutil.readthedocs.io/

---

## 🔄 更新日志

**v1.0.0** (2026-03-02)
- 初始版本
- 支持多维度能力评估
- 实时资源监控
- 综合分析报告
- 支持自定义任务集

---

**当前安装的模型：**
- `qwen3:8b` (5.2 GB)
- `qwen2.5:7b` (4.7 GB)
- `dolphin-mistral:latest` (4.1 GB)

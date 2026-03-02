# 使用示例

## 场景 1: 快速验证工具

```bash
# 运行快速测试（3个任务，约1分钟）
python3 quick_test.py

# 指定模型测试
python3 quick_test.py qwen2.5:7b
```

**输出示例：**
```
✅ test_1: 4.01 tok/s
✅ test_2: 19.58 tok/s
✅ test_3: 19.65 tok/s
成功: 3/3
```

---

## 场景 2: 完整评估单个模型

```bash
# 评估 qwen3:8b（约7个类别，20+任务，5-10分钟）
python3 benchmark.py --models qwen3:8b

# 查看结果
python3 analyze.py
```

**输出文件：**
- `results/qwen3_8b_20260302_103000.json` - 原始数据
- `results/summary_20260302_103500.json` - 综合数据
- `results/report_20260302_103600.txt` - 分析报告

---

## 场景 3: 对比多个模型

```bash
# 评估3个模型（约15-30分钟）
python3 benchmark.py --models qwen3:8b qwen2.5:7b dolphin-mistral:latest

# 生成对比报告
python3 analyze.py
```

**报告内容：**
```
模型性能对比
================================================================================
模型                      成功率     平均耗时     首Token     速度            内存        CPU
                         (%)        (秒)         (秒)        (tok/s)         (MB)        (%)
--------------------------------------------------------------------------------
qwen3:8b                 100.0      8.234        0.456       18.50           5516        85.2
qwen2.5:7b              100.0      7.891        0.423       19.20           4820        78.5
dolphin-mistral:latest   95.0      6.543        0.389       22.30           4102        72.1
================================================================================

性能排名
================================================================================
🏆 生成速度排名（tokens/s）:
  1. dolphin-mistral:latest  22.30 tok/s
  2. qwen2.5:7b              19.20 tok/s
  3. qwen3:8b                18.50 tok/s

🏆 响应速度排名（首Token延迟）:
  1. dolphin-mistral:latest  0.389s
  2. qwen2.5:7b              0.423s
  3. qwen3:8b                0.456s

🏆 内存效率排名（越低越好）:
  1. dolphin-mistral:latest  4102 MB
  2. qwen2.5:7b              4820 MB
  3. qwen3:8b                5516 MB
```

---

## 场景 4: 实时资源监控

```bash
# 在后台启动监控（持续运行）
python3 monitor.py --output monitor_realtime.json &

# 运行评估
python3 benchmark.py --models qwen3:8b

# 停止监控
pkill -f monitor.py

# 查看监控结果
cat monitor_realtime.json
```

**监控输出示例：**
```
================================================================================
时间: 2026-03-02T10:30:15
================================================================================

📊 Ollama 进程 (2 个):
  PID 12345 (ollama_llama_server):
    CPU: 85.3% | 内存: 5516MB (34.2%) | 线程: 16 | 状态: running
  PID 12346 (ollama):
    CPU: 2.1% | 内存: 128MB (0.8%) | 线程: 4 | 状态: sleeping

  总计: CPU 87.4% | 内存 5644MB

💻 系统资源:
  CPU: 92.1% (8 核)
  内存: 12.5GB / 16.0GB (78.1%)
  磁盘: 245.3GB / 500.0GB (49.1%)
```

---

## 场景 5: 定时监控（60秒）

```bash
# 监控60秒并保存数据
python3 monitor.py --duration 60 --interval 1.0 --output monitor_60s.json
```

**摘要输出：**
```
监控摘要
================================================================================
监控时长: 60.0 秒
采样次数: 60 次

CPU 占用:
  平均: 85.32%
  峰值: 98.50%
  最低: 45.20%

内存占用:
  平均: 5520 MB
  峰值: 5680 MB
  最低: 5450 MB
================================================================================
```

---

## 场景 6: 自定义任务评估

**1. 创建自定义任务文件 `medical_tasks.json`：**

```json
{
  "tasks": [
    {
      "category": "医疗问答",
      "tasks": [
        {
          "id": "medical_1",
          "prompt": "什么是高血压？如何预防？",
          "expected_keywords": ["血压", "预防", "饮食", "运动"],
          "max_tokens": 800
        },
        {
          "id": "medical_2",
          "prompt": "感冒和流感有什么区别？",
          "expected_keywords": ["病毒", "症状", "治疗"],
          "max_tokens": 600
        }
      ]
    }
  ]
}
```

**2. 运行评估：**

```bash
python3 benchmark.py --models qwen3:8b --tasks medical_tasks.json
```

---

## 场景 7: 一键完整评估

```bash
# 使用提供的一键脚本
bash run_benchmark.sh

# 指定模型
bash run_benchmark.sh --models qwen3:8b qwen2.5:7b
```

**脚本会自动：**
1. 检查 Ollama 服务
2. 列出已安装模型
3. 安装 Python 依赖
4. 运行完整评估
5. 生成分析报告

---

## 场景 8: 性能调优评估

**测试不同 max_tokens 对性能的影响：**

```bash
# 修改 tasks.json 中的 max_tokens
# 方案1: max_tokens=200
python3 benchmark.py --models qwen3:8b --output results_200tokens

# 方案2: max_tokens=500
python3 benchmark.py --models qwen3:8b --output results_500tokens

# 方案3: max_tokens=1000
python3 benchmark.py --models qwen3:8b --output results_1000tokens

# 对比结果
python3 analyze.py --results-dir results_200tokens > report_200.txt
python3 analyze.py --results-dir results_500tokens > report_500.txt
python3 analyze.py --results-dir results_1000tokens > report_1000.txt
```

---

## 场景 9: 持续集成评估

**定期评估脚本 `ci_benchmark.sh`：**

```bash
#!/bin/bash
# 每日定时评估脚本

DATE=$(date +%Y%m%d)
OUTPUT_DIR="results_${DATE}"

mkdir -p "$OUTPUT_DIR"

echo "开始每日评估: $DATE"

# 评估所有模型
python3 benchmark.py \
  --models qwen3:8b qwen2.5:7b dolphin-mistral:latest \
  --output "$OUTPUT_DIR"

# 生成报告
python3 analyze.py --results-dir "$OUTPUT_DIR" > "${OUTPUT_DIR}/daily_report.txt"

# 发送通知（可选）
# mail -s "Ollama Daily Benchmark - $DATE" user@example.com < "${OUTPUT_DIR}/daily_report.txt"

echo "评估完成: ${OUTPUT_DIR}/daily_report.txt"
```

**添加到 crontab：**
```bash
# 每天凌晨 2 点运行
0 2 * * * cd /path/to/ollama-benchmark && bash ci_benchmark.sh
```

---

## 性能基准参考

基于快速测试结果（macOS, Apple Silicon, qwen3:8b）：

| 任务类型 | 平均耗时 | 生成速度 | 内存占用 |
|---------|---------|---------|---------|
| 简单问答（10-20字） | 10-15秒 | 15-20 tok/s | 5.5GB |
| 代码生成（50-100字） | 15-25秒 | 18-22 tok/s | 5.5GB |
| 长文本（200-300字） | 30-50秒 | 16-20 tok/s | 5.6GB |

**首次推理延迟：** 0.4-0.6秒

---

## 故障排查

### 问题1: 连接失败

```bash
# 检查 Ollama 服务
curl http://localhost:11434/api/tags

# 启动 Ollama
ollama serve
```

### 问题2: 内存不足

```bash
# 评估较小的模型
python3 benchmark.py --models dolphin-mistral:latest

# 逐个评估
python3 benchmark.py --models qwen3:8b
python3 benchmark.py --models qwen2.5:7b
```

### 问题3: 任务超时

```bash
# 编辑 benchmark.py，增加超时时间
# response = requests.post(..., timeout=120)  # 改为 300
```

### 问题4: 查看详细日志

```bash
# 查看评估日志
tail -f benchmark.log

# 查看 Ollama 日志
tail -f ~/.ollama/logs/server.log
```

---

## 下一步

1. **查看完整文档：** `cat README.md`
2. **运行快速测试：** `python3 quick_test.py`
3. **运行完整评估：** `bash run_benchmark.sh`
4. **分析结果：** `python3 analyze.py`

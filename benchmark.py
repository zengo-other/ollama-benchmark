#!/usr/bin/env python3
"""
Ollama 模型评估脚本
评估维度：准确性、速度、资源占用、输出质量
"""

import json
import time
import subprocess
import psutil
import os
from datetime import datetime
from typing import Dict, List, Any
import requests

class OllamaBenchmark:
    def __init__(self, models: List[str], output_dir: str = "results"):
        self.models = models
        self.output_dir = output_dir
        self.api_url = "http://localhost:11434/api/generate"

        os.makedirs(output_dir, exist_ok=True)

    def list_models(self) -> List[str]:
        """从 Ollama 获取已安装的模型列表"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=10)
            response.raise_for_status()
            data = response.json()
            models = [m["name"] for m in data.get("models", [])]
            print(f"发现 {len(models)} 个模型: {', '.join(models)}")
            return models
        except Exception as e:
            print(f"无法获取模型列表: {e}")
            return []

    def load_tasks(self, tasks_file: str = "tasks.json") -> Dict:
        """加载测试任务"""
        with open(tasks_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_ollama_process_stats(self) -> Dict[str, float]:
        """获取 Ollama 进程资源占用"""
        stats = {
            "cpu_percent": 0.0,
            "memory_mb": 0.0,
            "memory_percent": 0.0
        }

        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
            try:
                if 'ollama' in proc.info['name'].lower():
                    stats["cpu_percent"] += proc.info['cpu_percent'] or 0
                    if proc.info['memory_info']:
                        stats["memory_mb"] += proc.info['memory_info'].rss / 1024 / 1024
                        stats["memory_percent"] += proc.memory_percent()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        return stats

    def run_inference(self, model: str, prompt: str, max_tokens: int = 500) -> Dict[str, Any]:
        """运行单次推理并收集性能数据"""

        # 获取推理前的资源占用
        before_stats = self.get_ollama_process_stats()

        # 开始推理计时
        start_time = time.time()
        first_token_time = None
        response_text = ""
        token_count = 0

        try:
            # 调用 Ollama API
            response = requests.post(
                self.api_url,
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": True,
                    "options": {
                        "num_predict": max_tokens
                    }
                },
                stream=True,
                timeout=120
            )

            for line in response.iter_lines():
                if line:
                    data = json.loads(line)

                    # 记录首 token 时间
                    if first_token_time is None:
                        first_token_time = time.time()

                    # 累积响应文本
                    if 'response' in data:
                        response_text += data['response']
                        token_count += 1

                    # 检查是否完成
                    if data.get('done', False):
                        break

            end_time = time.time()

            # 获取推理后的资源占用
            after_stats = self.get_ollama_process_stats()

            # 计算性能指标
            total_time = end_time - start_time
            first_token_latency = (first_token_time - start_time) if first_token_time else 0
            tokens_per_second = token_count / total_time if total_time > 0 else 0

            return {
                "success": True,
                "response": response_text,
                "metrics": {
                    "total_time_s": round(total_time, 3),
                    "first_token_latency_s": round(first_token_latency, 3),
                    "token_count": token_count,
                    "tokens_per_second": round(tokens_per_second, 2),
                    "response_length": len(response_text),
                    "cpu_before_percent": round(before_stats["cpu_percent"], 2),
                    "cpu_after_percent": round(after_stats["cpu_percent"], 2),
                    "memory_before_mb": round(before_stats["memory_mb"], 2),
                    "memory_after_mb": round(after_stats["memory_mb"], 2),
                    "memory_delta_mb": round(after_stats["memory_mb"] - before_stats["memory_mb"], 2)
                }
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "response": "",
                "metrics": {}
            }

    def evaluate_response(self, response: str, task: Dict) -> Dict[str, Any]:
        """评估响应质量"""
        evaluation = {
            "length": len(response),
            "word_count": len(response.split()),
            "has_content": len(response.strip()) > 0
        }

        # 检查关键词
        if "expected_keywords" in task and task["expected_keywords"]:
            keywords_found = []
            for keyword in task["expected_keywords"]:
                if keyword.lower() in response.lower():
                    keywords_found.append(keyword)

            evaluation["keywords_found"] = keywords_found
            evaluation["keywords_total"] = len(task["expected_keywords"])
            evaluation["keywords_match_rate"] = len(keywords_found) / len(task["expected_keywords"]) if task["expected_keywords"] else 0

        # 检查期望答案
        if "expected_answer" in task:
            evaluation["answer_found"] = task["expected_answer"] in response

        return evaluation

    def benchmark_model(self, model: str, tasks_data: Dict) -> Dict[str, Any]:
        """评估单个模型"""
        print(f"\n{'='*60}")
        print(f"开始评估模型: {model}")
        print(f"{'='*60}")

        results = {
            "model": model,
            "timestamp": datetime.now().isoformat(),
            "categories": []
        }

        for category_data in tasks_data["tasks"]:
            category = category_data["category"]
            print(f"\n📂 测试类别: {category}")

            category_results = {
                "category": category,
                "tasks": []
            }

            for task in category_data["tasks"]:
                task_id = task["id"]
                prompt = task["prompt"]
                max_tokens = task.get("max_tokens", 500)

                print(f"  ⏳ {task_id}: {prompt[:50]}...")

                # 运行推理
                result = self.run_inference(model, prompt, max_tokens)

                if result["success"]:
                    # 评估响应
                    evaluation = self.evaluate_response(result["response"], task)

                    task_result = {
                        "task_id": task_id,
                        "prompt": prompt,
                        "response": result["response"],
                        "metrics": result["metrics"],
                        "evaluation": evaluation
                    }

                    print(f"    ✅ 完成 | 耗时: {result['metrics']['total_time_s']}s | "
                          f"速度: {result['metrics']['tokens_per_second']} tok/s | "
                          f"内存: {result['metrics']['memory_after_mb']:.0f}MB")
                else:
                    task_result = {
                        "task_id": task_id,
                        "prompt": prompt,
                        "error": result["error"],
                        "response": "",
                        "metrics": {},
                        "evaluation": {}
                    }
                    print(f"    ❌ 失败: {result['error']}")

                category_results["tasks"].append(task_result)

                # 任务间隔，避免过热
                time.sleep(2)

            results["categories"].append(category_results)

        return results

    def run_all_benchmarks(self):
        """运行所有模型的评估"""
        tasks_data = self.load_tasks()
        all_results = []

        print("\n" + "="*60)
        print("Ollama 模型评估开始")
        print(f"评估模型: {', '.join(self.models)}")
        print(f"任务类别: {len(tasks_data['tasks'])} 个")
        print("="*60)

        for model in self.models:
            results = self.benchmark_model(model, tasks_data)
            all_results.append(results)

            # 保存单个模型结果
            output_file = os.path.join(
                self.output_dir,
                f"{model.replace(':', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            )
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)

            print(f"\n✅ {model} 评估完成，结果保存到: {output_file}")

        # 保存综合结果
        summary_file = os.path.join(
            self.output_dir,
            f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, ensure_ascii=False, indent=2)

        print(f"\n{'='*60}")
        print(f"所有评估完成！综合结果: {summary_file}")
        print(f"{'='*60}\n")

        return all_results

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Ollama 模型评估工具")
    parser.add_argument(
        "--models",
        nargs="+",
        help="要评估的模型列表（默认: qwen3:8b qwen2.5:7b dolphin-mistral:latest）"
    )
    parser.add_argument(
        "--tasks",
        default="tasks.json",
        help="任务文件路径（默认: tasks.json）"
    )
    parser.add_argument(
        "--output",
        default="results",
        help="结果输出目录（默认: results）"
    )

    args = parser.parse_args()

    # 创建评估器（先用空列表，再获取模型）
    benchmark = OllamaBenchmark([], args.output)

    # 获取模型列表
    if args.models:
        models = args.models
    else:
        models = benchmark.list_models()
        if not models:
            print("未找到任何模型，请先用 `ollama pull` 下载模型或用 --models 指定")
            return

    benchmark.models = models

    # 运行评估
    benchmark.run_all_benchmarks()

if __name__ == "__main__":
    main()

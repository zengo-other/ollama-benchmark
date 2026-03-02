#!/usr/bin/env python3
"""
Ollama 模型评估结果分析脚本
生成对比报告、性能排名、资源占用分析
"""

import json
import os
import glob
from typing import Dict, List, Any
from datetime import datetime
from collections import defaultdict

class BenchmarkAnalyzer:
    def __init__(self, results_dir: str = "results"):
        self.results_dir = results_dir

    def load_latest_summary(self) -> List[Dict]:
        """加载最新的综合评估结果"""
        summary_files = glob.glob(os.path.join(self.results_dir, "summary_*.json"))

        if not summary_files:
            print("❌ 未找到评估结果文件")
            return []

        latest_file = max(summary_files, key=os.path.getmtime)
        print(f"📂 加载结果文件: {latest_file}\n")

        with open(latest_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def aggregate_metrics(self, results: List[Dict]) -> Dict[str, Dict]:
        """聚合所有模型的性能指标"""
        aggregated = {}

        for model_result in results:
            model = model_result["model"]
            metrics = {
                "total_tasks": 0,
                "successful_tasks": 0,
                "failed_tasks": 0,
                "avg_total_time": [],
                "avg_first_token_latency": [],
                "avg_tokens_per_second": [],
                "avg_memory_mb": [],
                "max_memory_mb": 0,
                "avg_cpu_percent": [],
                "total_tokens": 0,
                "category_stats": defaultdict(lambda: {"count": 0, "success": 0})
            }

            for category in model_result["categories"]:
                category_name = category["category"]

                for task in category["tasks"]:
                    metrics["total_tasks"] += 1

                    if "error" not in task:
                        metrics["successful_tasks"] += 1
                        category_stats = metrics["category_stats"][category_name]
                        category_stats["count"] += 1
                        category_stats["success"] += 1

                        # 收集性能指标
                        task_metrics = task.get("metrics", {})
                        if task_metrics:
                            metrics["avg_total_time"].append(task_metrics.get("total_time_s", 0))
                            metrics["avg_first_token_latency"].append(task_metrics.get("first_token_latency_s", 0))
                            metrics["avg_tokens_per_second"].append(task_metrics.get("tokens_per_second", 0))
                            metrics["avg_memory_mb"].append(task_metrics.get("memory_after_mb", 0))
                            metrics["avg_cpu_percent"].append(task_metrics.get("cpu_after_percent", 0))
                            metrics["total_tokens"] += task_metrics.get("token_count", 0)

                            # 记录最大内存
                            memory = task_metrics.get("memory_after_mb", 0)
                            if memory > metrics["max_memory_mb"]:
                                metrics["max_memory_mb"] = memory
                    else:
                        metrics["failed_tasks"] += 1
                        metrics["category_stats"][category_name]["count"] += 1

            # 计算平均值
            if metrics["avg_total_time"]:
                metrics["avg_total_time"] = round(sum(metrics["avg_total_time"]) / len(metrics["avg_total_time"]), 3)
            else:
                metrics["avg_total_time"] = 0

            if metrics["avg_first_token_latency"]:
                metrics["avg_first_token_latency"] = round(sum(metrics["avg_first_token_latency"]) / len(metrics["avg_first_token_latency"]), 3)
            else:
                metrics["avg_first_token_latency"] = 0

            if metrics["avg_tokens_per_second"]:
                metrics["avg_tokens_per_second"] = round(sum(metrics["avg_tokens_per_second"]) / len(metrics["avg_tokens_per_second"]), 2)
            else:
                metrics["avg_tokens_per_second"] = 0

            if metrics["avg_memory_mb"]:
                metrics["avg_memory_mb"] = round(sum(metrics["avg_memory_mb"]) / len(metrics["avg_memory_mb"]), 2)
            else:
                metrics["avg_memory_mb"] = 0

            if metrics["avg_cpu_percent"]:
                metrics["avg_cpu_percent"] = round(sum(metrics["avg_cpu_percent"]) / len(metrics["avg_cpu_percent"]), 2)
            else:
                metrics["avg_cpu_percent"] = 0

            metrics["success_rate"] = round(metrics["successful_tasks"] / metrics["total_tasks"] * 100, 1) if metrics["total_tasks"] > 0 else 0

            aggregated[model] = metrics

        return aggregated

    def print_summary_table(self, aggregated: Dict[str, Dict]):
        """打印性能对比表格"""
        print("="*100)
        print("模型性能对比")
        print("="*100)
        print(f"{'模型':<25} {'成功率':<10} {'平均耗时':<12} {'首Token':<12} {'速度':<15} {'内存':<12} {'CPU':<10}")
        print(f"{'':25} {'(%)':<10} {'(秒)':<12} {'(秒)':<12} {'(tok/s)':<15} {'(MB)':<12} {'(%)':<10}")
        print("-"*100)

        for model, metrics in aggregated.items():
            print(f"{model:<25} "
                  f"{metrics['success_rate']:<10.1f} "
                  f"{metrics['avg_total_time']:<12.3f} "
                  f"{metrics['avg_first_token_latency']:<12.3f} "
                  f"{metrics['avg_tokens_per_second']:<15.2f} "
                  f"{metrics['avg_memory_mb']:<12.0f} "
                  f"{metrics['avg_cpu_percent']:<10.2f}")

        print("="*100)
        print()

    def print_category_breakdown(self, results: List[Dict]):
        """打印各类别任务的表现"""
        print("="*80)
        print("分类任务表现")
        print("="*80)

        # 收集所有类别
        categories = set()
        for model_result in results:
            for category in model_result["categories"]:
                categories.add(category["category"])

        for cat in sorted(categories):
            print(f"\n📂 {cat}")
            print("-"*80)
            print(f"{'模型':<25} {'成功/总数':<15} {'平均耗时(s)':<15} {'平均速度(tok/s)':<20}")
            print("-"*80)

            for model_result in results:
                model = model_result["model"]

                for category in model_result["categories"]:
                    if category["category"] == cat:
                        tasks = category["tasks"]
                        success = sum(1 for t in tasks if "error" not in t)
                        total = len(tasks)

                        avg_time = 0
                        avg_speed = 0
                        if success > 0:
                            times = [t["metrics"]["total_time_s"] for t in tasks if "metrics" in t and t["metrics"]]
                            speeds = [t["metrics"]["tokens_per_second"] for t in tasks if "metrics" in t and t["metrics"]]

                            if times:
                                avg_time = sum(times) / len(times)
                            if speeds:
                                avg_speed = sum(speeds) / len(speeds)

                        print(f"{model:<25} {success}/{total:<14} {avg_time:<15.3f} {avg_speed:<20.2f}")

        print("="*80)
        print()

    def print_resource_analysis(self, aggregated: Dict[str, Dict]):
        """打印资源占用分析"""
        print("="*80)
        print("资源占用分析")
        print("="*80)
        print(f"{'模型':<25} {'平均内存(MB)':<18} {'峰值内存(MB)':<18} {'平均CPU(%)':<15}")
        print("-"*80)

        for model, metrics in aggregated.items():
            print(f"{model:<25} "
                  f"{metrics['avg_memory_mb']:<18.0f} "
                  f"{metrics['max_memory_mb']:<18.0f} "
                  f"{metrics['avg_cpu_percent']:<15.2f}")

        print("="*80)
        print()

    def print_rankings(self, aggregated: Dict[str, Dict]):
        """打印各维度排名"""
        print("="*80)
        print("性能排名")
        print("="*80)

        # 速度排名（tokens/s）
        speed_ranking = sorted(aggregated.items(), key=lambda x: x[1]["avg_tokens_per_second"], reverse=True)
        print("\n🏆 生成速度排名（tokens/s）:")
        for i, (model, metrics) in enumerate(speed_ranking, 1):
            print(f"  {i}. {model:<25} {metrics['avg_tokens_per_second']:.2f} tok/s")

        # 响应速度排名（首token延迟）
        latency_ranking = sorted(aggregated.items(), key=lambda x: x[1]["avg_first_token_latency"])
        print("\n🏆 响应速度排名（首Token延迟）:")
        for i, (model, metrics) in enumerate(latency_ranking, 1):
            print(f"  {i}. {model:<25} {metrics['avg_first_token_latency']:.3f}s")

        # 内存效率排名
        memory_ranking = sorted(aggregated.items(), key=lambda x: x[1]["avg_memory_mb"])
        print("\n🏆 内存效率排名（越低越好）:")
        for i, (model, metrics) in enumerate(memory_ranking, 1):
            print(f"  {i}. {model:<25} {metrics['avg_memory_mb']:.0f} MB")

        # 综合得分（简单加权）
        # 速度40%、响应20%、内存20%、成功率20%
        scores = {}
        for model, metrics in aggregated.items():
            speed_score = metrics["avg_tokens_per_second"] / max(m["avg_tokens_per_second"] for m in aggregated.values()) * 40
            latency_score = (1 - metrics["avg_first_token_latency"] / max(m["avg_first_token_latency"] for m in aggregated.values())) * 20
            memory_score = (1 - metrics["avg_memory_mb"] / max(m["avg_memory_mb"] for m in aggregated.values())) * 20
            success_score = metrics["success_rate"] / 100 * 20

            scores[model] = speed_score + latency_score + memory_score + success_score

        overall_ranking = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        print("\n🏆 综合评分排名:")
        for i, (model, score) in enumerate(overall_ranking, 1):
            print(f"  {i}. {model:<25} {score:.2f}/100")

        print("\n" + "="*80)
        print()

    def generate_report(self):
        """生成完整分析报告"""
        results = self.load_latest_summary()

        if not results:
            return

        aggregated = self.aggregate_metrics(results)

        print("\n" + "="*100)
        print("Ollama 模型评估分析报告")
        print(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*100)
        print()

        # 1. 性能对比表格
        self.print_summary_table(aggregated)

        # 2. 分类任务表现
        self.print_category_breakdown(results)

        # 3. 资源占用分析
        self.print_resource_analysis(aggregated)

        # 4. 性能排名
        self.print_rankings(aggregated)

        # 保存文本报告
        report_file = os.path.join(
            self.results_dir,
            f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )

        print(f"📄 完整报告已保存到: {report_file}\n")

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Ollama 模型评估结果分析")
    parser.add_argument(
        "--results-dir",
        default="results",
        help="结果目录（默认: results）"
    )

    args = parser.parse_args()

    analyzer = BenchmarkAnalyzer(args.results_dir)
    analyzer.generate_report()

if __name__ == "__main__":
    main()

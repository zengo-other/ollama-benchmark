#!/usr/bin/env python3
"""
快速测试脚本 - 验证评估工具是否正常工作
只运行少量任务，快速验证功能
"""

import json
import sys
from benchmark import OllamaBenchmark

# 创建测试任务集
test_tasks = {
    "tasks": [
        {
            "category": "基础测试",
            "tasks": [
                {
                    "id": "test_1",
                    "prompt": "1+1等于几？",
                    "expected_answer": "2",
                    "max_tokens": 100
                },
                {
                    "id": "test_2",
                    "prompt": "用一句话介绍自己。",
                    "expected_keywords": [],
                    "max_tokens": 200
                },
                {
                    "id": "test_3",
                    "prompt": "写一个Python函数计算两个数的和。",
                    "expected_keywords": ["def", "return"],
                    "max_tokens": 300
                }
            ]
        }
    ]
}

def main():
    print("="*60)
    print("快速测试 - 验证评估工具")
    print("="*60)
    print()

    # 使用第一个可用模型
    model = "qwen3:8b"

    if len(sys.argv) > 1:
        model = sys.argv[1]

    print(f"测试模型: {model}")
    print(f"测试任务: 3 个")
    print()

    # 保存临时任务文件
    with open("test_tasks_temp.json", "w", encoding="utf-8") as f:
        json.dump(test_tasks, f, ensure_ascii=False, indent=2)

    # 创建评估器
    benchmark = OllamaBenchmark([model], output_dir="test_results")

    # 运行评估
    results = benchmark.benchmark_model(model, test_tasks)

    # 打印结果摘要
    print("\n" + "="*60)
    print("测试结果摘要")
    print("="*60)

    success_count = 0
    total_count = 0

    for category in results["categories"]:
        for task in category["tasks"]:
            total_count += 1
            if "error" not in task:
                success_count += 1
                print(f"✅ {task['task_id']}: {task['metrics']['tokens_per_second']:.2f} tok/s")
            else:
                print(f"❌ {task['task_id']}: {task['error']}")

    print("="*60)
    print(f"成功: {success_count}/{total_count}")
    print()

    if success_count == total_count:
        print("🎉 测试通过！评估工具工作正常。")
        print()
        print("运行完整评估:")
        print("  python benchmark.py")
        print()
        return 0
    else:
        print("⚠️ 部分测试失败，请检查配置。")
        return 1

if __name__ == "__main__":
    sys.exit(main())

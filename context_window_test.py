#!/usr/bin/env python3
"""
上下文窗口大小测试
测试模型支持的最大上下文长度和长上下文理解能力
"""

import requests
import time
import json
from typing import Dict, List

class ContextWindowTester:
    def __init__(self, model: str, api_url: str = "http://localhost:11434/api/generate"):
        self.model = model
        self.api_url = api_url

    def generate_long_text(self, length: int) -> str:
        """生成指定长度的测试文本（中文）"""
        base_text = "这是一个用于测试上下文窗口大小的长文本段落。它包含了各种中文字符和标点符号，用来模拟真实的对话场景。"
        repeat_times = length // len(base_text) + 1
        full_text = (base_text * repeat_times)[:length]
        return full_text

    def test_context_length(self, prompt_length: int, timeout: int = 120) -> Dict:
        """测试指定长度的上下文"""
        print(f"  测试上下文长度: {prompt_length} 字符...", end=" ", flush=True)

        # 生成长文本
        long_text = self.generate_long_text(prompt_length)

        # 添加测试问题
        test_prompt = f"{long_text}\n\n根据上面的文本，请回答：文本中反复出现的主题是什么？请用一句话总结。"

        start_time = time.time()

        try:
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": test_prompt,
                    "stream": False,
                    "options": {
                        "num_predict": 100
                    }
                },
                timeout=timeout
            )

            elapsed = time.time() - start_time

            if response.status_code == 200:
                data = response.json()
                response_text = data.get("response", "")

                # 检查是否有有效响应
                if len(response_text) > 10:
                    print(f"✅ 成功 ({elapsed:.1f}s)")
                    return {
                        "success": True,
                        "length": prompt_length,
                        "time": elapsed,
                        "response": response_text[:100],
                        "error": None
                    }
                else:
                    print(f"⚠️ 响应过短")
                    return {
                        "success": False,
                        "length": prompt_length,
                        "time": elapsed,
                        "response": response_text,
                        "error": "响应过短"
                    }
            else:
                print(f"❌ HTTP {response.status_code}")
                return {
                    "success": False,
                    "length": prompt_length,
                    "time": elapsed,
                    "response": "",
                    "error": f"HTTP {response.status_code}"
                }

        except requests.Timeout:
            elapsed = time.time() - start_time
            print(f"⏱️ 超时 ({timeout}s)")
            return {
                "success": False,
                "length": prompt_length,
                "time": elapsed,
                "response": "",
                "error": "超时"
            }
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ {str(e)[:30]}")
            return {
                "success": False,
                "length": prompt_length,
                "time": elapsed,
                "response": "",
                "error": str(e)
            }

    def test_needle_in_haystack(self, context_length: int = 2000) -> Dict:
        """大海捞针测试：在长文本中找到特定信息"""
        print(f"\n🔍 大海捞针测试 (上下文长度: {context_length} 字符)")

        # 生成填充文本
        filler = self.generate_long_text(context_length - 200)

        # 在中间插入关键信息
        needle = "重要信息：魔法数字是 42，这是宇宙的终极答案。"
        full_text = filler[:len(filler)//2] + "\n" + needle + "\n" + filler[len(filler)//2:]

        # 提问
        prompt = f"{full_text}\n\n请问：文本中提到的魔法数字是多少？"

        print(f"  提问: 文本中的魔法数字是多少？")

        start_time = time.time()

        try:
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": 100
                    }
                },
                timeout=120
            )

            elapsed = time.time() - start_time

            if response.status_code == 200:
                data = response.json()
                response_text = data.get("response", "")

                # 检查是否正确回答
                found_answer = "42" in response_text

                if found_answer:
                    print(f"  ✅ 成功找到答案！({elapsed:.1f}s)")
                    print(f"  回答: {response_text[:150]}")
                else:
                    print(f"  ❌ 未找到正确答案 ({elapsed:.1f}s)")
                    print(f"  回答: {response_text[:150]}")

                return {
                    "success": found_answer,
                    "length": context_length,
                    "time": elapsed,
                    "response": response_text,
                    "correct": found_answer
                }
            else:
                print(f"  ❌ HTTP {response.status_code}")
                return {
                    "success": False,
                    "length": context_length,
                    "time": elapsed,
                    "response": "",
                    "correct": False,
                    "error": f"HTTP {response.status_code}"
                }

        except Exception as e:
            elapsed = time.time() - start_time
            print(f"  ❌ 错误: {str(e)[:50]}")
            return {
                "success": False,
                "length": context_length,
                "time": elapsed,
                "response": "",
                "correct": False,
                "error": str(e)
            }

    def run_full_test(self) -> Dict:
        """运行完整的上下文窗口测试"""
        print("="*80)
        print(f"上下文窗口测试 - {self.model}")
        print("="*80)

        # 测试不同长度
        test_lengths = [
            500,      # 短文本
            1000,     # 1K
            2000,     # 2K
            4000,     # 4K
            8000,     # 8K
            16000,    # 16K
            32000,    # 32K
        ]

        results = {
            "model": self.model,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "length_tests": [],
            "max_successful_length": 0,
            "needle_test": None
        }

        print("\n📏 长度测试:")

        # 逐步增加长度测试
        for length in test_lengths:
            result = self.test_context_length(length)
            results["length_tests"].append(result)

            if result["success"]:
                results["max_successful_length"] = length
            else:
                # 连续失败2次就停止
                if len(results["length_tests"]) > 1 and not results["length_tests"][-2]["success"]:
                    print(f"\n⚠️ 连续失败，停止测试")
                    break

            # 休息一下避免过载
            time.sleep(2)

        # 大海捞针测试（使用最大成功长度的一半）
        if results["max_successful_length"] > 0:
            needle_length = min(results["max_successful_length"] // 2, 8000)
            results["needle_test"] = self.test_needle_in_haystack(needle_length)

        # 总结
        print("\n" + "="*80)
        print("测试总结")
        print("="*80)
        print(f"最大成功长度: {results['max_successful_length']} 字符")
        print(f"成功测试数: {sum(1 for r in results['length_tests'] if r['success'])}/{len(results['length_tests'])}")

        if results["needle_test"]:
            print(f"大海捞针测试: {'✅ 通过' if results['needle_test']['correct'] else '❌ 失败'}")

        print("="*80)

        return results

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Ollama 上下文窗口测试")
    parser.add_argument(
        "--models",
        nargs="+",
        default=["qwen3:8b"],
        help="要测试的模型列表"
    )
    parser.add_argument(
        "--output",
        default="context_window_results.json",
        help="结果输出文件"
    )

    args = parser.parse_args()

    all_results = []

    for model in args.models:
        tester = ContextWindowTester(model)
        results = tester.run_full_test()
        all_results.append(results)

        print("\n")

    # 保存结果
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 结果已保存到: {args.output}")

    # 打印对比
    if len(all_results) > 1:
        print("\n" + "="*80)
        print("模型对比")
        print("="*80)
        print(f"{'模型':<25} {'最大上下文':<15} {'大海捞针':<15}")
        print("-"*80)
        for r in all_results:
            needle_status = "✅" if r.get("needle_test", {}).get("correct") else "❌"
            print(f"{r['model']:<25} {r['max_successful_length']:<15} {needle_status:<15}")
        print("="*80)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Ollama 进程实时资源监控脚本
监控 CPU、内存、磁盘 I/O 等资源占用
"""

import psutil
import time
import json
from datetime import datetime
from typing import Dict, List

class ResourceMonitor:
    def __init__(self, interval: float = 1.0, output_file: str = None):
        self.interval = interval
        self.output_file = output_file
        self.data_points = []

    def find_ollama_processes(self) -> List[psutil.Process]:
        """查找所有 Ollama 相关进程"""
        ollama_procs = []

        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                name = proc.info['name'].lower() if proc.info['name'] else ''
                cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''

                if 'ollama' in name or 'ollama' in cmdline.lower():
                    ollama_procs.append(proc)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        return ollama_procs

    def get_process_stats(self, proc: psutil.Process) -> Dict:
        """获取单个进程的资源占用"""
        try:
            with proc.oneshot():
                return {
                    "pid": proc.pid,
                    "name": proc.name(),
                    "cpu_percent": proc.cpu_percent(interval=0.1),
                    "memory_mb": proc.memory_info().rss / 1024 / 1024,
                    "memory_percent": proc.memory_percent(),
                    "num_threads": proc.num_threads(),
                    "status": proc.status()
                }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None

    def get_system_stats(self) -> Dict:
        """获取系统整体资源占用"""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        return {
            "cpu_percent": cpu_percent,
            "cpu_count": psutil.cpu_count(),
            "memory_total_gb": round(memory.total / 1024 / 1024 / 1024, 2),
            "memory_used_gb": round(memory.used / 1024 / 1024 / 1024, 2),
            "memory_percent": memory.percent,
            "disk_total_gb": round(disk.total / 1024 / 1024 / 1024, 2),
            "disk_used_gb": round(disk.used / 1024 / 1024 / 1024, 2),
            "disk_percent": disk.percent
        }

    def collect_snapshot(self) -> Dict:
        """收集一次完整的资源快照"""
        timestamp = datetime.now().isoformat()

        # 查找 Ollama 进程
        ollama_procs = self.find_ollama_processes()

        # 收集进程信息
        process_stats = []
        total_cpu = 0
        total_memory = 0

        for proc in ollama_procs:
            stats = self.get_process_stats(proc)
            if stats:
                process_stats.append(stats)
                total_cpu += stats["cpu_percent"]
                total_memory += stats["memory_mb"]

        # 系统信息
        system_stats = self.get_system_stats()

        return {
            "timestamp": timestamp,
            "process_count": len(process_stats),
            "processes": process_stats,
            "ollama_total_cpu": round(total_cpu, 2),
            "ollama_total_memory_mb": round(total_memory, 2),
            "system": system_stats
        }

    def print_snapshot(self, snapshot: Dict):
        """打印资源快照"""
        print(f"\n{'='*80}")
        print(f"时间: {snapshot['timestamp']}")
        print(f"{'='*80}")

        # Ollama 进程
        print(f"\n📊 Ollama 进程 ({snapshot['process_count']} 个):")
        if snapshot['processes']:
            for proc in snapshot['processes']:
                print(f"  PID {proc['pid']} ({proc['name']}):")
                print(f"    CPU: {proc['cpu_percent']:.1f}% | "
                      f"内存: {proc['memory_mb']:.0f}MB ({proc['memory_percent']:.1f}%) | "
                      f"线程: {proc['num_threads']} | "
                      f"状态: {proc['status']}")

            print(f"\n  总计: CPU {snapshot['ollama_total_cpu']:.1f}% | "
                  f"内存 {snapshot['ollama_total_memory_mb']:.0f}MB")
        else:
            print("  ⚠️  未找到运行中的 Ollama 进程")

        # 系统资源
        system = snapshot['system']
        print(f"\n💻 系统资源:")
        print(f"  CPU: {system['cpu_percent']:.1f}% ({system['cpu_count']} 核)")
        print(f"  内存: {system['memory_used_gb']:.2f}GB / {system['memory_total_gb']:.2f}GB ({system['memory_percent']:.1f}%)")
        print(f"  磁盘: {system['disk_used_gb']:.1f}GB / {system['disk_total_gb']:.1f}GB ({system['disk_percent']:.1f}%)")

    def monitor_continuous(self, duration: int = None):
        """持续监控资源占用"""
        print("="*80)
        print("Ollama 资源监控启动")
        if duration:
            print(f"监控时长: {duration} 秒")
        else:
            print("监控模式: 持续 (Ctrl+C 停止)")
        print(f"采样间隔: {self.interval} 秒")
        print("="*80)

        start_time = time.time()

        try:
            while True:
                # 收集数据
                snapshot = self.collect_snapshot()
                self.data_points.append(snapshot)

                # 打印信息
                self.print_snapshot(snapshot)

                # 检查是否超时
                if duration and (time.time() - start_time >= duration):
                    break

                # 等待下一次采样
                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\n\n⏹️  监控已停止")

        # 保存数据
        if self.output_file:
            self.save_data()

        # 打印统计摘要
        self.print_summary()

    def save_data(self):
        """保存监控数据到文件"""
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "data_points": self.data_points,
                "summary": self.calculate_summary()
            }, f, ensure_ascii=False, indent=2)

        print(f"\n💾 监控数据已保存到: {self.output_file}")

    def calculate_summary(self) -> Dict:
        """计算监控数据的统计摘要"""
        if not self.data_points:
            return {}

        cpu_values = [dp["ollama_total_cpu"] for dp in self.data_points]
        memory_values = [dp["ollama_total_memory_mb"] for dp in self.data_points]

        return {
            "duration_s": len(self.data_points) * self.interval,
            "samples": len(self.data_points),
            "cpu": {
                "avg": round(sum(cpu_values) / len(cpu_values), 2),
                "max": round(max(cpu_values), 2),
                "min": round(min(cpu_values), 2)
            },
            "memory_mb": {
                "avg": round(sum(memory_values) / len(memory_values), 2),
                "max": round(max(memory_values), 2),
                "min": round(min(memory_values), 2)
            }
        }

    def print_summary(self):
        """打印监控摘要"""
        summary = self.calculate_summary()

        if not summary:
            return

        print("\n" + "="*80)
        print("监控摘要")
        print("="*80)
        print(f"监控时长: {summary['duration_s']:.1f} 秒")
        print(f"采样次数: {summary['samples']} 次")
        print()
        print(f"CPU 占用:")
        print(f"  平均: {summary['cpu']['avg']:.2f}%")
        print(f"  峰值: {summary['cpu']['max']:.2f}%")
        print(f"  最低: {summary['cpu']['min']:.2f}%")
        print()
        print(f"内存占用:")
        print(f"  平均: {summary['memory_mb']['avg']:.0f} MB")
        print(f"  峰值: {summary['memory_mb']['max']:.0f} MB")
        print(f"  最低: {summary['memory_mb']['min']:.0f} MB")
        print("="*80)

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Ollama 资源监控工具")
    parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        help="采样间隔（秒，默认: 1.0）"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=None,
        help="监控时长（秒，默认: 持续监控）"
    )
    parser.add_argument(
        "--output",
        default=None,
        help="输出文件路径（JSON格式）"
    )

    args = parser.parse_args()

    monitor = ResourceMonitor(
        interval=args.interval,
        output_file=args.output
    )

    monitor.monitor_continuous(duration=args.duration)

if __name__ == "__main__":
    main()

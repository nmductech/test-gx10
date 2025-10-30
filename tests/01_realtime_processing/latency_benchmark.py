#!/usr/bin/env python3
"""
Latency Benchmark Test for ASUS GX10
Measures end-to-end latency for various input sizes and batch sizes
"""

import torch
import time
import numpy as np
import argparse
import sys
import os
from pathlib import Path
import statistics

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.benchmark import Benchmark
from utils.metrics import MetricsCollector


class LatencyBenchmark:
    """Latency benchmark for real-time inference"""
    
    def __init__(self, model_name="yolov8n", device="cuda"):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.model = None
        self.benchmark = Benchmark(warmup_iterations=10)
        
        print(f"Latency Benchmark")
        print(f"  Model: {model_name}")
        print(f"  Device: {self.device}")
    
    def load_model(self):
        """Load model"""
        print("\nLoading model...")
        try:
            from ultralytics import YOLO
            self.model = YOLO(self.model_name)
            
            if self.device == "cuda":
                self.model.to(self.device)
            
            print("✓ Model loaded")
        except ImportError:
            print("Error: ultralytics not installed")
            sys.exit(1)
    
    def benchmark_latency(self, input_size=(640, 640), batch_size=1, iterations=100):
        """
        Benchmark latency for given configuration
        
        Args:
            input_size: (height, width) tuple
            batch_size: Batch size
            iterations: Number of iterations
        """
        print(f"\nBenchmarking: {input_size} @ batch_size={batch_size}")
        
        # Create dummy input
        if batch_size == 1:
            dummy_input = np.random.randint(0, 255, 
                                           (input_size[0], input_size[1], 3),
                                           dtype=np.uint8)
        else:
            dummy_input = [np.random.randint(0, 255, 
                                            (input_size[0], input_size[1], 3),
                                            dtype=np.uint8) 
                          for _ in range(batch_size)]
        
        # Warmup
        print(f"  Warming up...")
        for _ in range(10):
            _ = self.model(dummy_input, verbose=False)
        
        # Benchmark
        if self.device == "cuda":
            torch.cuda.synchronize()
        
        latencies = []
        print(f"  Running {iterations} iterations...")
        
        for i in range(iterations):
            if self.device == "cuda":
                torch.cuda.synchronize()
            
            start = time.perf_counter()
            _ = self.model(dummy_input, verbose=False)
            
            if self.device == "cuda":
                torch.cuda.synchronize()
            
            end = time.perf_counter()
            latencies.append((end - start) * 1000)  # Convert to ms
            
            if (i + 1) % max(1, iterations // 10) == 0:
                print(f"    Progress: {i+1}/{iterations}")
        
        # Statistics
        avg_latency = statistics.mean(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        median_latency = statistics.median(latencies)
        p95_latency = np.percentile(latencies, 95)
        p99_latency = np.percentile(latencies, 99)
        std_dev = statistics.stdev(latencies)
        
        fps = 1000.0 / avg_latency
        
        print(f"\n  Results:")
        print(f"    Average Latency: {avg_latency:.2f}ms (FPS: {fps:.1f})")
        print(f"    Min Latency: {min_latency:.2f}ms")
        print(f"    Max Latency: {max_latency:.2f}ms")
        print(f"    Median Latency: {median_latency:.2f}ms")
        print(f"    P95 Latency: {p95_latency:.2f}ms")
        print(f"    P99 Latency: {p99_latency:.2f}ms")
        print(f"    Std Dev: {std_dev:.2f}ms")
        
        return {
            "input_size": input_size,
            "batch_size": batch_size,
            "iterations": iterations,
            "avg_latency_ms": avg_latency,
            "min_latency_ms": min_latency,
            "max_latency_ms": max_latency,
            "median_latency_ms": median_latency,
            "p95_latency_ms": p95_latency,
            "p99_latency_ms": p99_latency,
            "std_dev_ms": std_dev,
            "fps": fps,
            "latencies": latencies
        }
    
    def run_comprehensive_benchmark(self, iterations=100):
        """Run comprehensive latency benchmark"""
        
        # Test configurations
        configs = [
            # Common video resolutions
            {"input_size": (480, 640), "batch_size": 1},
            {"input_size": (720, 1280), "batch_size": 1},
            {"input_size": (1080, 1920), "batch_size": 1},
            
            # Standard inference sizes
            {"input_size": (640, 640), "batch_size": 1},
            {"input_size": (640, 640), "batch_size": 4},
            {"input_size": (640, 640), "batch_size": 8},
            
            # High resolution
            {"input_size": (1024, 1024), "batch_size": 1},
        ]
        
        results = []
        
        print(f"\n{'='*60}")
        print("COMPREHENSIVE LATENCY BENCHMARK")
        print(f"{'='*60}")
        
        for config in configs:
            result = self.benchmark_latency(
                input_size=config["input_size"],
                batch_size=config["batch_size"],
                iterations=iterations
            )
            results.append(result)
        
        # Summary
        self.print_summary(results)
        
        return results
    
    def print_summary(self, results):
        """Print summary table"""
        print(f"\n{'='*80}")
        print("LATENCY BENCHMARK SUMMARY")
        print(f"{'='*80}")
        print(f"{'Resolution':<15} {'Batch':<7} {'Avg (ms)':<10} {'FPS':<8} {'P95 (ms)':<10} {'P99 (ms)':<10}")
        print(f"{'-'*80}")
        
        for result in results:
            res_str = f"{result['input_size'][1]}x{result['input_size'][0]}"
            print(f"{res_str:<15} "
                  f"{result['batch_size']:<7} "
                  f"{result['avg_latency_ms']:<10.2f} "
                  f"{result['fps']:<8.1f} "
                  f"{result['p95_latency_ms']:<10.2f} "
                  f"{result['p99_latency_ms']:<10.2f}")
        
        print(f"{'='*80}")
        
        # Evaluation
        print(f"\nPERFORMANCE EVALUATION:")
        
        # Find best FPS
        best_fps = max(r['fps'] for r in results)
        best_config = next(r for r in results if r['fps'] == best_fps)
        
        print(f"\nBest Performance:")
        print(f"  Configuration: {best_config['input_size'][1]}x{best_config['input_size'][0]} "
              f"@ batch_size={best_config['batch_size']}")
        print(f"  FPS: {best_fps:.1f}")
        print(f"  Latency: {best_config['avg_latency_ms']:.2f}ms")
        
        # Real-time capability
        realtime_configs = [r for r in results if r['fps'] >= 30]
        print(f"\nReal-Time Capable (≥30 FPS): {len(realtime_configs)}/{len(results)} configs")
        
        # High performance
        high_perf_configs = [r for r in results if r['fps'] >= 60]
        print(f"High Performance (≥60 FPS): {len(high_perf_configs)}/{len(results)} configs")
        
        print(f"{'='*80}\n")
    
    def save_results(self, results, output_dir="results/01_realtime"):
        """Save results"""
        import json
        
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/latency_benchmark_{timestamp}.json"
        
        # Remove raw latencies for smaller file
        results_to_save = []
        for r in results:
            r_copy = r.copy()
            r_copy.pop('latencies', None)
            results_to_save.append(r_copy)
        
        with open(output_file, 'w') as f:
            json.dump({
                "model": self.model_name,
                "device": self.device,
                "timestamp": timestamp,
                "results": results_to_save
            }, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Latency Benchmark Test")
    parser.add_argument("--model", default="yolov8n.pt", help="Model to use")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"], help="Device")
    parser.add_argument("--iterations", type=int, default=100, help="Iterations per test")
    parser.add_argument("--save", action="store_true", help="Save results")
    
    args = parser.parse_args()
    
    benchmark = LatencyBenchmark(model_name=args.model, device=args.device)
    benchmark.load_model()
    results = benchmark.run_comprehensive_benchmark(iterations=args.iterations)
    
    if args.save:
        benchmark.save_results(results)


if __name__ == "__main__":
    main()


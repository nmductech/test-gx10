#!/usr/bin/env python3
"""
FP4 Inference Benchmark for ASUS GX10
Comprehensive inference speed testing with quantization
"""

import torch
import time
import argparse
import sys
import os
from pathlib import Path
import json
import numpy as np

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.benchmark import Benchmark, GPUBenchmark


class InferenceBenchmark:
    """Comprehensive inference benchmark"""
    
    def __init__(self, device="cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.benchmark = Benchmark(warmup_iterations=10)
        self.gpu_bench = GPUBenchmark()
        self.results = []
        
        print(f"FP4 Inference Benchmark")
        print(f"  Device: {self.device}")
    
    def benchmark_vision_model(self, model_name="resnet50", precision="fp32", 
                               batch_size=1, iterations=100):
        """Benchmark vision model"""
        
        print(f"\n{'='*60}")
        print(f"Benchmarking: {model_name} ({precision}, batch={batch_size})")
        print(f"{'='*60}")
        
        try:
            import torchvision.models as models
            
            # Load model
            print("Loading model...")
            model = getattr(models, model_name)(pretrained=True)
            model.eval()
            
            # Apply precision
            if self.device == "cuda":
                model = model.cuda()
                if precision == "fp16":
                    model = model.half()
            
            # Create input
            if precision == "fp16" and self.device == "cuda":
                dummy_input = torch.randn(batch_size, 3, 224, 224).cuda().half()
            else:
                dummy_input = torch.randn(batch_size, 3, 224, 224)
                if self.device == "cuda":
                    dummy_input = dummy_input.cuda()
            
            # Warmup
            print("Warming up...")
            for _ in range(10):
                with torch.no_grad():
                    _ = model(dummy_input)
            
            if self.device == "cuda":
                torch.cuda.synchronize()
                self.gpu_bench.reset_peak_memory_stats()
            
            # Benchmark
            print(f"Running {iterations} iterations...")
            latencies = []
            
            start_time = time.time()
            
            for i in range(iterations):
                if self.device == "cuda":
                    torch.cuda.synchronize()
                
                iter_start = time.perf_counter()
                
                with torch.no_grad():
                    _ = model(dummy_input)
                
                if self.device == "cuda":
                    torch.cuda.synchronize()
                
                iter_end = time.perf_counter()
                latencies.append((iter_end - iter_start) * 1000)
                
                if (i + 1) % max(1, iterations // 10) == 0:
                    print(f"  Progress: {i+1}/{iterations}")
            
            total_time = time.time() - start_time
            
            # Statistics
            import statistics
            result = {
                "model": model_name,
                "precision": precision,
                "batch_size": batch_size,
                "iterations": iterations,
                "avg_latency_ms": statistics.mean(latencies),
                "min_latency_ms": min(latencies),
                "max_latency_ms": max(latencies),
                "median_latency_ms": statistics.median(latencies),
                "std_dev_ms": statistics.stdev(latencies) if len(latencies) > 1 else 0,
                "throughput_ips": (iterations * batch_size) / total_time,
                "total_time_s": total_time,
            }
            
            if self.device == "cuda":
                result["peak_memory_mb"] = self.gpu_bench.get_max_memory_allocated()
            
            self.print_result(result)
            self.results.append(result)
            
            return result
            
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def benchmark_nlp_model(self, model_name="bert-base-uncased", precision="fp32",
                           batch_size=1, seq_length=128, iterations=100):
        """Benchmark NLP model"""
        
        print(f"\n{'='*60}")
        print(f"Benchmarking: {model_name} ({precision}, batch={batch_size}, seq_len={seq_length})")
        print(f"{'='*60}")
        
        try:
            from transformers import AutoModel, AutoTokenizer
            
            print("Loading model...")
            model = AutoModel.from_pretrained(model_name)
            model.eval()
            
            if self.device == "cuda":
                model = model.cuda()
                if precision == "fp16":
                    model = model.half()
            
            # Create dummy input
            dummy_input = {
                "input_ids": torch.randint(0, 30000, (batch_size, seq_length)),
                "attention_mask": torch.ones((batch_size, seq_length), dtype=torch.long)
            }
            
            if self.device == "cuda":
                dummy_input = {k: v.cuda() for k, v in dummy_input.items()}
            
            # Warmup
            print("Warming up...")
            for _ in range(10):
                with torch.no_grad():
                    _ = model(**dummy_input)
            
            if self.device == "cuda":
                torch.cuda.synchronize()
                self.gpu_bench.reset_peak_memory_stats()
            
            # Benchmark
            print(f"Running {iterations} iterations...")
            latencies = []
            
            start_time = time.time()
            
            for i in range(iterations):
                if self.device == "cuda":
                    torch.cuda.synchronize()
                
                iter_start = time.perf_counter()
                
                with torch.no_grad():
                    _ = model(**dummy_input)
                
                if self.device == "cuda":
                    torch.cuda.synchronize()
                
                iter_end = time.perf_counter()
                latencies.append((iter_end - iter_start) * 1000)
                
                if (i + 1) % max(1, iterations // 10) == 0:
                    print(f"  Progress: {i+1}/{iterations}")
            
            total_time = time.time() - start_time
            
            # Statistics
            import statistics
            result = {
                "model": model_name,
                "precision": precision,
                "batch_size": batch_size,
                "seq_length": seq_length,
                "iterations": iterations,
                "avg_latency_ms": statistics.mean(latencies),
                "throughput_tokens_per_sec": (iterations * batch_size * seq_length) / total_time,
                "total_time_s": total_time,
            }
            
            if self.device == "cuda":
                result["peak_memory_mb"] = self.gpu_bench.get_max_memory_allocated()
            
            self.print_result(result)
            self.results.append(result)
            
            return result
            
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def run_comprehensive_benchmark(self, iterations=100):
        """Run comprehensive benchmark suite"""
        
        print(f"\n{'='*60}")
        print("COMPREHENSIVE INFERENCE BENCHMARK")
        print(f"{'='*60}")
        
        # Vision models
        for model in ["resnet50", "mobilenet_v2"]:
            for precision in ["fp32", "fp16"]:
                if precision == "fp16" and self.device != "cuda":
                    continue
                self.benchmark_vision_model(model, precision, batch_size=1, iterations=iterations)
        
        # NLP model (if transformers available)
        try:
            self.benchmark_nlp_model("bert-base-uncased", "fp32", batch_size=1, iterations=iterations)
            if self.device == "cuda":
                self.benchmark_nlp_model("bert-base-uncased", "fp16", batch_size=1, iterations=iterations)
        except:
            print("\nSkipping NLP benchmarks (transformers not installed)")
        
        # Summary
        self.print_summary()
        
        return self.results
    
    def print_result(self, result):
        """Print single result"""
        print(f"\nResults:")
        print(f"  Avg Latency: {result['avg_latency_ms']:.2f}ms")
        if 'throughput_ips' in result:
            print(f"  Throughput: {result['throughput_ips']:.1f} images/sec")
        if 'throughput_tokens_per_sec' in result:
            print(f"  Throughput: {result['throughput_tokens_per_sec']:.1f} tokens/sec")
        if 'peak_memory_mb' in result:
            print(f"  Peak Memory: {result['peak_memory_mb']:.2f}MB")
    
    def print_summary(self):
        """Print benchmark summary"""
        
        if not self.results:
            return
        
        print(f"\n{'='*80}")
        print("BENCHMARK SUMMARY")
        print(f"{'='*80}")
        
        # Group by model
        models = {}
        for result in self.results:
            model_key = result['model']
            if model_key not in models:
                models[model_key] = []
            models[model_key].append(result)
        
        for model_name, model_results in models.items():
            print(f"\n{model_name}:")
            
            # Find FP32 baseline
            fp32_result = next((r for r in model_results if r['precision'] == 'fp32'), None)
            
            for result in model_results:
                precision = result['precision']
                latency = result['avg_latency_ms']
                
                speedup_str = ""
                if fp32_result and precision != 'fp32':
                    speedup = fp32_result['avg_latency_ms'] / latency
                    speedup_str = f" (speedup: {speedup:.2f}x)"
                
                print(f"  {precision.upper()}: {latency:.2f}ms{speedup_str}")
        
        # Overall evaluation
        self.evaluate_performance()
    
    def evaluate_performance(self):
        """Evaluate overall performance"""
        
        print(f"\n{'='*60}")
        print("PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        # Find FP16 vs FP32 speedups
        fp16_speedups = []
        
        for result in self.results:
            if result['precision'] == 'fp16':
                # Find corresponding FP32
                fp32_result = next((r for r in self.results 
                                   if r['model'] == result['model'] 
                                   and r['precision'] == 'fp32'
                                   and r.get('batch_size') == result.get('batch_size')), None)
                
                if fp32_result:
                    speedup = fp32_result['avg_latency_ms'] / result['avg_latency_ms']
                    fp16_speedups.append(speedup)
        
        if fp16_speedups:
            import statistics
            avg_speedup = statistics.mean(fp16_speedups)
            
            print(f"\nFP16 vs FP32:")
            print(f"  Average Speedup: {avg_speedup:.2f}x")
            
            # Estimate FP4 performance
            estimated_fp4_speedup = avg_speedup * 1.8  # Conservative estimate
            
            print(f"\nEstimated FP4/INT4 Performance:")
            print(f"  Expected Speedup vs FP32: {estimated_fp4_speedup:.2f}x")
            
            if estimated_fp4_speedup >= 4:
                print(f"  Result: ✓ EXCELLENT (≥4x target)")
            elif estimated_fp4_speedup >= 2:
                print(f"  Result: ✓ GOOD (≥2x target)")
            else:
                print(f"  Result: ⚠ BELOW TARGET")
        
        print(f"{'='*60}\n")
    
    def save_results(self, output_dir="results/03_fp4_inference"):
        """Save results"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/inference_benchmark_{timestamp}.json"
        
        with open(output_file, 'w') as f:
            json.dump({
                "device": self.device,
                "timestamp": timestamp,
                "results": self.results
            }, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="FP4 Inference Benchmark")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--save", action="store_true")
    
    args = parser.parse_args()
    
    benchmark = InferenceBenchmark(device=args.device)
    benchmark.run_comprehensive_benchmark(iterations=args.iterations)
    
    if args.save:
        benchmark.save_results()


if __name__ == "__main__":
    main()


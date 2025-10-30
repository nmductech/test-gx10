#!/usr/bin/env python3
"""
Model Quantization Test for ASUS GX10
Tests FP4/INT4 quantization for faster inference
"""

import torch
import time
import argparse
import sys
import os
from pathlib import Path
import json

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.benchmark import Benchmark


class ModelQuantizationTest:
    """Test different quantization levels"""
    
    def __init__(self, model_name="resnet50", device="cuda"):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.models = {}
        
        print(f"Model Quantization Test")
        print(f"  Model: {model_name}")
        print(f"  Device: {self.device}")
    
    def load_models(self):
        """Load model in different precisions"""
        print("\nLoading models...")
        
        try:
            import torchvision.models as models
            
            # FP32 model
            print("  Loading FP32 model...")
            model_fp32 = getattr(models, self.model_name)(pretrained=True)
            model_fp32.eval()
            if self.device == "cuda":
                model_fp32 = model_fp32.cuda()
            self.models['fp32'] = model_fp32
            print("    ✓ FP32 loaded")
            
            # FP16 model
            if self.device == "cuda":
                print("  Loading FP16 model...")
                model_fp16 = getattr(models, self.model_name)(pretrained=True)
                model_fp16.eval()
                model_fp16 = model_fp16.cuda().half()
                self.models['fp16'] = model_fp16
                print("    ✓ FP16 loaded")
            
            # INT8 quantized model
            print("  Quantizing to INT8...")
            model_int8 = getattr(models, self.model_name)(pretrained=True)
            model_int8.eval()
            
            # Dynamic quantization (works on CPU, or with proper setup on GPU)
            if self.device == "cpu":
                model_int8 = torch.quantization.quantize_dynamic(
                    model_int8,
                    {torch.nn.Linear, torch.nn.Conv2d},
                    dtype=torch.qint8
                )
                self.models['int8'] = model_int8
                print("    ✓ INT8 loaded")
            else:
                print("    ⚠ INT8 quantization skipped (requires CPU or special setup)")
            
            # Note: True INT4/FP4 requires specialized libraries
            # We'll simulate it with INT8 for demonstration
            print("\n  Note: FP4/INT4 quantization requires specialized libraries")
            print("  (e.g., bitsandbytes, GPTQ, AWQ)")
            print("  Using INT8 as closest approximation for this test\n")
            
        except Exception as e:
            print(f"Error loading models: {e}")
            sys.exit(1)
    
    def benchmark_precision(self, precision, batch_size=1, iterations=100):
        """Benchmark a specific precision"""
        
        if precision not in self.models:
            print(f"Model {precision} not available, skipping...")
            return None
        
        print(f"\nBenchmarking {precision.upper()}...")
        
        model = self.models[precision]
        
        # Create dummy input
        if precision == 'fp16':
            dummy_input = torch.randn(batch_size, 3, 224, 224).cuda().half()
        elif precision == 'int8' and self.device == 'cpu':
            dummy_input = torch.randn(batch_size, 3, 224, 224)
        else:
            dummy_input = torch.randn(batch_size, 3, 224, 224)
            if self.device == 'cuda':
                dummy_input = dummy_input.cuda()
        
        # Warmup
        print(f"  Warmup...")
        for _ in range(10):
            with torch.no_grad():
                _ = model(dummy_input)
        
        if self.device == 'cuda':
            torch.cuda.synchronize()
        
        # Benchmark
        print(f"  Running {iterations} iterations...")
        latencies = []
        
        for i in range(iterations):
            if self.device == 'cuda':
                torch.cuda.synchronize()
            
            start = time.perf_counter()
            
            with torch.no_grad():
                _ = model(dummy_input)
            
            if self.device == 'cuda':
                torch.cuda.synchronize()
            
            end = time.perf_counter()
            latencies.append((end - start) * 1000)  # ms
            
            if (i + 1) % max(1, iterations // 10) == 0:
                print(f"    {i+1}/{iterations}")
        
        # Calculate stats
        import statistics
        avg_latency = statistics.mean(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        throughput = 1000.0 / avg_latency  # images/second
        
        # Memory usage
        if self.device == 'cuda':
            memory_mb = torch.cuda.max_memory_allocated() / (1024 ** 2)
        else:
            memory_mb = 0
        
        result = {
            "precision": precision,
            "batch_size": batch_size,
            "iterations": iterations,
            "avg_latency_ms": avg_latency,
            "min_latency_ms": min_latency,
            "max_latency_ms": max_latency,
            "throughput_ips": throughput,
            "memory_mb": memory_mb
        }
        
        print(f"\n  Results:")
        print(f"    Avg Latency: {avg_latency:.2f}ms")
        print(f"    Throughput: {throughput:.1f} images/sec")
        print(f"    Memory: {memory_mb:.2f}MB")
        
        return result
    
    def run_comparison(self, batch_sizes=[1, 4, 8], iterations=100):
        """Compare different precisions"""
        
        all_results = []
        
        print(f"\n{'='*60}")
        print("PRECISION COMPARISON BENCHMARK")
        print(f"{'='*60}")
        
        for batch_size in batch_sizes:
            print(f"\n{'='*60}")
            print(f"Batch Size: {batch_size}")
            print(f"{'='*60}")
            
            batch_results = {}
            
            for precision in ['fp32', 'fp16', 'int8']:
                if precision not in self.models:
                    continue
                
                result = self.benchmark_precision(precision, batch_size, iterations)
                if result:
                    batch_results[precision] = result
                    all_results.append(result)
            
            # Compare results for this batch size
            if batch_results:
                self.compare_batch_results(batch_results)
        
        # Overall summary
        self.print_overall_summary(all_results)
        
        return all_results
    
    def compare_batch_results(self, batch_results):
        """Compare results for a specific batch size"""
        
        if 'fp32' not in batch_results:
            return
        
        baseline = batch_results['fp32']
        
        print(f"\nComparison vs FP32 baseline:")
        
        for precision in ['fp16', 'int8']:
            if precision not in batch_results:
                continue
            
            result = batch_results[precision]
            
            speedup = baseline['avg_latency_ms'] / result['avg_latency_ms']
            memory_ratio = result['memory_mb'] / baseline['memory_mb'] if baseline['memory_mb'] > 0 else 0
            
            print(f"\n  {precision.upper()}:")
            print(f"    Speedup: {speedup:.2f}x")
            print(f"    Latency: {result['avg_latency_ms']:.2f}ms (vs {baseline['avg_latency_ms']:.2f}ms)")
            print(f"    Memory: {memory_ratio:.2f}x")
    
    def print_overall_summary(self, results):
        """Print overall summary"""
        
        print(f"\n{'='*80}")
        print("OVERALL SUMMARY")
        print(f"{'='*80}")
        print(f"{'Precision':<12} {'Batch':<8} {'Latency (ms)':<15} {'Throughput (ips)':<18} {'Memory (MB)':<12}")
        print(f"{'-'*80}")
        
        for result in results:
            print(f"{result['precision']:<12} "
                  f"{result['batch_size']:<8} "
                  f"{result['avg_latency_ms']:<15.2f} "
                  f"{result['throughput_ips']:<18.1f} "
                  f"{result['memory_mb']:<12.2f}")
        
        print(f"{'='*80}")
        
        # Find best configurations
        print(f"\nBest Configurations:")
        
        # Best throughput
        best_throughput = max(results, key=lambda x: x['throughput_ips'])
        print(f"  Highest Throughput: {best_throughput['precision'].upper()} @ batch={best_throughput['batch_size']}")
        print(f"    {best_throughput['throughput_ips']:.1f} images/sec")
        
        # Lowest latency
        best_latency = min(results, key=lambda x: x['avg_latency_ms'])
        print(f"  Lowest Latency: {best_latency['precision'].upper()} @ batch={best_latency['batch_size']}")
        print(f"    {best_latency['avg_latency_ms']:.2f}ms")
        
        # Evaluate FP4 target
        self.evaluate_fp4_performance(results)
    
    def evaluate_fp4_performance(self, results):
        """Evaluate FP4 performance targets"""
        
        print(f"\n{'='*60}")
        print("FP4/INT4 PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        print("\nNote: True FP4 inference requires specialized hardware/software")
        print("INT8 results shown as approximation\n")
        
        # Find FP32 and INT8 results
        fp32_results = [r for r in results if r['precision'] == 'fp32']
        int8_results = [r for r in results if r['precision'] == 'int8']
        
        if fp32_results and int8_results:
            # Compare batch_size=1 results
            fp32_b1 = next((r for r in fp32_results if r['batch_size'] == 1), None)
            int8_b1 = next((r for r in int8_results if r['batch_size'] == 1), None)
            
            if fp32_b1 and int8_b1:
                speedup = fp32_b1['avg_latency_ms'] / int8_b1['avg_latency_ms']
                
                print(f"INT8 vs FP32 Speedup: {speedup:.2f}x")
                print(f"\nTarget: 2-4x speedup for FP4/INT4")
                
                if speedup >= 4:
                    print(f"Result: ✓ EXCELLENT (≥4x speedup)")
                elif speedup >= 2:
                    print(f"Result: ✓ GOOD (≥2x speedup)")
                else:
                    print(f"Result: ⚠ BELOW TARGET (<2x speedup)")
                
                print(f"\nExpected FP4/INT4 performance: {speedup * 1.5:.2f}x - {speedup * 2:.2f}x")
                print(f"(INT4 typically 1.5-2x faster than INT8)")
        
        print(f"{'='*60}\n")
    
    def save_results(self, results, output_dir="results/03_fp4_inference"):
        """Save results"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/quantization_{timestamp}.json"
        
        with open(output_file, 'w') as f:
            json.dump({
                "model": self.model_name,
                "device": self.device,
                "timestamp": timestamp,
                "results": results
            }, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Model Quantization Test")
    parser.add_argument("--model", default="resnet50", 
                       choices=["resnet50", "resnet101", "mobilenet_v2", "efficientnet_b0"],
                       help="Model to test")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--batch-sizes", nargs="+", type=int, default=[1, 4, 8])
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--save", action="store_true", help="Save results")
    
    args = parser.parse_args()
    
    test = ModelQuantizationTest(model_name=args.model, device=args.device)
    test.load_models()
    results = test.run_comparison(batch_sizes=args.batch_sizes, iterations=args.iterations)
    
    if args.save:
        test.save_results(results)


if __name__ == "__main__":
    main()

